import uuid
from datetime import datetime
from sqlalchemy.orm import Session
from typing import Optional, List
from app.models.task import ConvertTask, TaskStatus
from app.models.file import FileRecord
from app.services.credit_service import CreditService
from app.services.file_service import FileService


class ConvertService:
    @staticmethod
    def generate_task_id() -> str:
        return str(uuid.uuid4())

    @staticmethod
    def create_task(
        db: Session,
        user_id: int,
        source_format: str,
        target_format: str,
        source_file_id: int,
        credit_cost: int
    ) -> ConvertTask:
        task_id = ConvertService.generate_task_id()
        
        task = ConvertTask(
            task_id=task_id,
            user_id=user_id,
            source_format=source_format,
            target_format=target_format,
            source_file_id=source_file_id,
            credit_cost=credit_cost,
            status=TaskStatus.PENDING
        )
        
        db.add(task)
        db.commit()
        db.refresh(task)
        
        return task

    @staticmethod
    def get_task_by_id(db: Session, task_id: str) -> Optional[ConvertTask]:
        return db.query(ConvertTask).filter(ConvertTask.task_id == task_id).first()

    @staticmethod
    def update_task_status(
        db: Session,
        task_id: str,
        status: TaskStatus,
        result_file_id: int = None,
        error_message: str = None
    ) -> bool:
        task = ConvertService.get_task_by_id(db, task_id)
        if not task:
            return False

        task.status = status
        if result_file_id:
            task.result_file_id = result_file_id
        if error_message:
            task.error_message = error_message
        if status == TaskStatus.COMPLETED or status == TaskStatus.FAILED:
            task.completed_at = datetime.now()

        db.commit()
        return True

    @staticmethod
    def get_user_tasks(
        db: Session,
        user_id: int,
        limit: int = 50,
        offset: int = 0
    ) -> List[ConvertTask]:
        return db.query(ConvertTask).filter(
            ConvertTask.user_id == user_id
        ).order_by(
            ConvertTask.created_at.desc()
        ).limit(limit).offset(offset).all()

    @staticmethod
    def estimate_credit_cost(
        db: Session,
        source_format: str,
        target_format: str,
        file_id: str
    ) -> int:
        file_record = FileService.get_file_by_id(db, file_id)
        if not file_record:
            return 0

        return CreditService.calculate_credit_cost(
            source_format,
            target_format,
            file_record.file_size
        )

    @staticmethod
    def get_supported_conversions():
        return [
            {"source": "md", "target": "docx", "name": "Markdown → Word"},
            {"source": "md", "target": "pdf", "name": "Markdown → PDF"},
            {"source": "md", "target": "txt", "name": "Markdown → TXT"},
            {"source": "md", "target": "html", "name": "Markdown → HTML"},
            {"source": "pdf", "target": "docx", "name": "PDF → Word"},
            {"source": "pdf", "target": "jpg", "name": "PDF → 图片"},
            {"source": "docx", "target": "pdf", "name": "Word → PDF"},
            {"source": "docx", "target": "txt", "name": "Word → TXT"},
            {"source": "jpg", "target": "pdf", "name": "图片 → PDF"},
            {"source": "png", "target": "pdf", "name": "图片 → PDF"},
        ]
