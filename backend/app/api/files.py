from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.services.file_service import FileService
import os

router = APIRouter(prefix="/api/files", tags=["文件"])


@router.get("/download/{file_id}")
def download_file(file_id: str, db: Session = Depends(get_db)):
    file_record = FileService.get_file_by_id(db, file_id)
    
    if not file_record:
        raise HTTPException(status_code=404, detail="文件不存在")
    
    if not os.path.exists(file_record.file_path):
        raise HTTPException(status_code=404, detail="文件已被删除")
    
    return FileResponse(
        path=file_record.file_path,
        filename=file_record.file_name,
        media_type='application/octet-stream'
    )
