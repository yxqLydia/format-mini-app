import os
import uuid
from datetime import datetime, timedelta
from typing import Optional
from sqlalchemy.orm import Session
from fastapi import UploadFile
from app.models.file import FileRecord
from app.config import settings


class FileService:
    @staticmethod
    def generate_file_id() -> str:
        return str(uuid.uuid4())

    @staticmethod
    async def save_upload_file(
        db: Session,
        user_id: int,
        file: UploadFile,
        is_result: bool = False
    ) -> FileRecord:
        file_id = FileService.generate_file_id()
        file_format = file.filename.split('.')[-1].lower() if '.' in file.filename else ''

        upload_dir = settings.UPLOAD_DIR
        if not os.path.exists(upload_dir):
            os.makedirs(upload_dir)

        file_path = os.path.join(upload_dir, f"{file_id}.{file_format}")

        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)

        file_size = os.path.getsize(file_path)

        expire_at = None
        if is_result:
            expire_at = datetime.now() + timedelta(hours=settings.RESULT_EXPIRE_HOURS)

        file_record = FileRecord(
            file_id=file_id,
            user_id=user_id,
            file_name=file.filename,
            file_size=file_size,
            file_path=file_path,
            file_format=file_format,
            is_result=1 if is_result else 0,
            expire_at=expire_at
        )

        db.add(file_record)
        db.commit()
        db.refresh(file_record)

        return file_record

    @staticmethod
    def get_file_by_id(db: Session, file_id: str) -> Optional[FileRecord]:
        return db.query(FileRecord).filter(FileRecord.file_id == file_id).first()

    @staticmethod
    def delete_file(db: Session, file_id: str) -> bool:
        file_record = FileService.get_file_by_id(db, file_id)
        if not file_record:
            return False

        if os.path.exists(file_record.file_path):
            os.remove(file_record.file_path)

        db.delete(file_record)
        db.commit()
        return True

    @staticmethod
    def cleanup_expired_files(db: Session):
        now = datetime.now()
        expired_files = db.query(FileRecord).filter(
            FileRecord.expire_at.isnot(None),
            FileRecord.expire_at < now
        ).all()

        for file_record in expired_files:
            if os.path.exists(file_record.file_path):
                os.remove(file_record.file_path)
            db.delete(file_record)

        db.commit()
        return len(expired_files)

    @staticmethod
    def get_file_size_mb(file_size: int) -> float:
        return file_size / (1024 * 1024)
