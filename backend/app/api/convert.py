from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, BackgroundTasks
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.services.convert_service import ConvertService
from app.services.file_service import FileService
from app.services.credit_service import CreditService
from app.services.task_processor import TaskProcessor
from app.schemas.convert import (
    ConvertTypesResponse,
    ConvertExecuteRequest,
    ConvertExecuteResponse,
    ConvertResultResponse,
    ConvertTaskResponse
)
from app.models.task import TaskStatus
from app.models.file import FileRecord
from app.config import settings

router = APIRouter(prefix="/api/convert", tags=["文件转换"])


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
    user_id: int,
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

    success = CreditService.consume_credit(
        db,
        user_id,
        estimated_credits,
        f"{request.source_format} → {request.target_format} 转换"
    )

    if not success:
        raise HTTPException(status_code=400, detail="积分不足")

    task = ConvertService.create_task(
        db,
        user_id=user_id,
        source_format=request.source_format,
        target_format=request.target_format,
        source_file_id=file_record.id,
        credit_cost=estimated_credits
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
        task_dict = {
            "id": task.id,
            "task_id": task.task_id,
            "source_format": task.source_format,
            "target_format": task.target_format,
            "status": task.status,
            "credit_cost": task.credit_cost,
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
