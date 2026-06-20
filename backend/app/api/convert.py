from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, BackgroundTasks
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.core.database import get_db
from app.services.convert_service import ConvertService
from app.services.file_service import FileService
from app.services.credit_service import CreditService
from app.services.task_processor import TaskProcessor
from app.models.user import User
from app.schemas.convert import (
    ConvertTypesResponse,
    ConvertExecuteRequest,
    ConvertExecuteResponse,
    ConvertResultResponse,
    ConvertTaskResponse
)
from app.models.task import TaskStatus
from app.models.file import FileRecord
from app.models.credit import CreditLog, CreditChangeType
from app.config import settings
from datetime import timedelta
import os
import uuid

router = APIRouter(prefix="/api/convert", tags=["文件转换"])


class TextConvertRequest(BaseModel):
    user_id: int
    content: str
    target_format: str


@router.post("/text", response_model=ConvertExecuteResponse)
def convert_from_text(
    request: TextConvertRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """将文本内容（MD）保存为文件后执行转换"""
    content_bytes = request.content.encode('utf-8')
    if len(content_bytes) > settings.MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="内容过长")

    upload_dir = settings.UPLOAD_DIR
    if not os.path.exists(upload_dir):
        os.makedirs(upload_dir)

    file_id = str(uuid.uuid4())
    file_path = os.path.join(upload_dir, f"{file_id}.md")
    with open(file_path, "wb") as f:
        f.write(content_bytes)

    from app.models.file import FileRecord as FR
    from datetime import datetime
    file_record = FR(
        file_id=file_id,
        user_id=request.user_id,
        file_name="input.md",
        file_size=len(content_bytes),
        file_path=file_path,
        file_format="md",
        is_result=0
    )
    db.add(file_record)
    db.commit()
    db.refresh(file_record)

    estimated_credits = CreditService.calculate_credit_cost("md", request.target_format, len(content_bytes))

    free_before = CreditService.get_free_conversions_left(db, request.user_id)
    success = CreditService.consume_credit(
        db, request.user_id, estimated_credits,
        f"md → {request.target_format} 转换"
    )
    if not success:
        raise HTTPException(status_code=400, detail="积分不足")
    actual_credit_cost = 0 if free_before > 0 else estimated_credits

    task = ConvertService.create_task(
        db,
        user_id=request.user_id,
        source_format="md",
        target_format=request.target_format,
        source_file_id=file_record.id,
        credit_cost=actual_credit_cost
    )

    background_tasks.add_task(TaskProcessor.process_convert_task, task.task_id)

    return {
        "task_id": task.task_id,
        "estimated_credits": estimated_credits,
        "status": task.status
    }


@router.get("/types", response_model=ConvertTypesResponse)
def get_convert_types():
    conversions = ConvertService.get_supported_conversions()
    
    types = []
    for conv in conversions:
        types.append({
            "source_format": conv["source"],
            "target_format": conv["target"],
            "display_name": conv["name"],
            "credit_cost": CreditService._get_base_cost(conv["source"], conv["target"])
        })
    
    return {"types": types}


@router.post("/upload")
async def upload_file(
    user_id: int = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    if file.size > settings.MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"文件大小超过限制 ({settings.MAX_FILE_SIZE / 1024 / 1024}MB)"
        )
    
    file_record = await FileService.save_upload_file(db, user_id, file, is_result=False)
    
    return {
        "file_id": file_record.file_id,
        "file_name": file_record.file_name,
        "file_size": file_record.file_size,
        "file_format": file_record.file_format
    }


@router.post("/execute", response_model=ConvertExecuteResponse)
def execute_conversion(
    request: ConvertExecuteRequest,
    user_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    estimated_credits = ConvertService.estimate_credit_cost(
        db,
        request.source_format,
        request.target_format,
        request.file_id
    )

    file_record = FileService.get_file_by_id(db, request.file_id)
    if not file_record:
        raise HTTPException(status_code=404, detail="文件不存在")

    free_before = CreditService.get_free_conversions_left(db, user_id)
    success = CreditService.consume_credit(
        db,
        user_id,
        estimated_credits,
        f"{request.source_format} → {request.target_format} 转换"
    )

    if not success:
        raise HTTPException(status_code=400, detail="积分不足")
    actual_credit_cost = 0 if free_before > 0 else estimated_credits

    # 自动触发邀请奖励（被邀请人首次扣费转换时）
    if actual_credit_cost > 0:
        user = db.query(User).filter(User.id == user_id).first()
        if user and user.invited_by:
            CreditService.try_award_invite_on_first_conversion(db, user)

    task = ConvertService.create_task(
        db,
        user_id=user_id,
        source_format=request.source_format,
        target_format=request.target_format,
        source_file_id=file_record.id,
        credit_cost=actual_credit_cost
    )

    background_tasks.add_task(TaskProcessor.process_convert_task, task.task_id)

    return {
        "task_id": task.task_id,
        "estimated_credits": estimated_credits,
        "status": task.status
    }


@router.get("/result/{task_id}", response_model=ConvertResultResponse)
def get_conversion_result(task_id: str, db: Session = Depends(get_db)):
    task = ConvertService.get_task_by_id(db, task_id)
    
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    response = {
        "task_id": task.task_id,
        "status": task.status,
        "error_message": task.error_message
    }
    
    if task.status == TaskStatus.COMPLETED and task.result_file_id:
        result_file = db.query(FileRecord).filter(
            FileRecord.id == task.result_file_id
        ).first()
        
        if result_file:
            response["result_file_id"] = result_file.file_id
            response["download_url"] = f"/api/files/download/{result_file.file_id}"
    
    return response


@router.get("/history")
def get_conversion_history(
    user_id: int,
    limit: int = 50,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    tasks = ConvertService.get_user_tasks(db, user_id, limit, offset)

    result = []
    for task in tasks:
        payment_type = "free"
        actual_credit_cost = 0
        if task.credit_cost > 0 and task.created_at:
            description = f"{task.source_format} → {task.target_format} 转换"
            credit_log = db.query(CreditLog).filter(
                CreditLog.user_id == user_id,
                CreditLog.change_type == CreditChangeType.CONSUME,
                CreditLog.amount == -task.credit_cost,
                CreditLog.description == description,
                CreditLog.created_at >= task.created_at - timedelta(seconds=30),
                CreditLog.created_at <= task.created_at + timedelta(seconds=30)
            ).first()
            if credit_log:
                payment_type = "credits"
                actual_credit_cost = abs(credit_log.amount)

        task_dict = {
            "id": task.id,
            "task_id": task.task_id,
            "source_format": task.source_format,
            "target_format": task.target_format,
            "status": task.status,
            "credit_cost": actual_credit_cost,
            "payment_type": payment_type,
            "created_at": task.created_at,
            "completed_at": task.completed_at,
            "result_file_id": None
        }
        if task.result_file_id:
            result_file = db.query(FileRecord).filter(
                FileRecord.id == task.result_file_id
            ).first()
            if result_file:
                task_dict["result_file_id"] = result_file.file_id
        result.append(task_dict)

    return {"tasks": result}
