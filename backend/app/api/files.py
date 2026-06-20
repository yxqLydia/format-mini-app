from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.services.file_service import FileService
from app.config import settings
import os

router = APIRouter(prefix="/api/files", tags=["文件"])


MEDIA_TYPES = {
    "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "pdf": "application/pdf",
    "txt": "text/plain; charset=utf-8",
    "html": "text/html; charset=utf-8",
    "jpg": "image/jpeg",
    "jpeg": "image/jpeg",
    "png": "image/png",
}

AVATAR_DIR = os.path.join(settings.UPLOAD_DIR, "avatars")


@router.get("/download-avatar/{filename}")
def download_avatar(filename: str):
    """下载用户头像"""
    file_path = os.path.join(AVATAR_DIR, filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="头像不存在")
    ext = os.path.splitext(filename)[1].lstrip(".")
    return FileResponse(
        path=file_path,
        filename=filename,
        media_type=MEDIA_TYPES.get(ext, "image/jpeg")
    )


@router.get("/download/{file_id}")
@router.get("/download/{file_id}/{filename}")
def download_file(file_id: str, filename: str = None, db: Session = Depends(get_db)):
    file_record = FileService.get_file_by_id(db, file_id)
    
    if not file_record:
        raise HTTPException(status_code=404, detail="文件不存在")
    
    if not os.path.exists(file_record.file_path):
        raise HTTPException(status_code=404, detail="文件已被删除")
    
    return FileResponse(
        path=file_record.file_path,
        filename=file_record.file_name,
        media_type=MEDIA_TYPES.get(file_record.file_format, "application/octet-stream")
    )
