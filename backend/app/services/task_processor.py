import os
from sqlalchemy.orm import Session
from app.core.convert_engine import engine
from app.models.task import TaskStatus
from app.services.convert_service import ConvertService
from app.services.file_service import FileService
from app.models.file import FileRecord
from fastapi import UploadFile
from datetime import datetime, timedelta
from app.config import settings


class TaskProcessor:
    @staticmethod
    def process_convert_task(db: Session, task_id: str):
        task = ConvertService.get_task_by_id(db, task_id)
        if not task:
            return False

        ConvertService.update_task_status(db, task_id, TaskStatus.PROCESSING)

        source_file = db.query(FileRecord).filter(
            FileRecord.id == task.source_file_id
        ).first()

        if not source_file:
            ConvertService.update_task_status(
                db, task_id, TaskStatus.FAILED, error_message="源文件不存在"
            )
            return False

        output_dir = settings.UPLOAD_DIR
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

        output_filename = f"{task.task_id}.{task.target_format}"
        output_path = os.path.join(output_dir, output_filename)

        success, error_msg = engine.convert(
            task.source_format,
            task.target_format,
            source_file.file_path,
            output_path
        )

        if success:
            result_file = FileRecord(
                file_id=f"result_{task.task_id}",
                user_id=task.user_id,
                file_name=f"converted.{task.target_format}",
                file_size=os.path.getsize(output_path),
                file_path=output_path,
                file_format=task.target_format,
                is_result=1,
                expire_at=datetime.now() + timedelta(hours=settings.RESULT_EXPIRE_HOURS)
            )
            db.add(result_file)
            db.commit()
            db.refresh(result_file)

            ConvertService.update_task_status(
                db, task_id, TaskStatus.COMPLETED, result_file_id=result_file.id
            )
            return True
        else:
            ConvertService.update_task_status(
                db, task_id, TaskStatus.FAILED, error_message=error_msg
            )
            return False
