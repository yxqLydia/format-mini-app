from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class FileUploadResponse(BaseModel):
    file_id: str
    file_name: str
    file_size: int
    file_format: str


class FileInfo(BaseModel):
    file_id: str
    file_name: str
    file_size: int
    file_format: str
    download_url: Optional[str]
    expire_at: Optional[datetime]

    class Config:
        from_attributes = True