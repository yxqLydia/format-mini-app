from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from app.models.task import TaskStatus


class ConvertType(BaseModel):
    source_format: str
    target_format: str
    display_name: str
    credit_cost: int


class ConvertTypesResponse(BaseModel):
    types: List[ConvertType]


class ConvertExecuteRequest(BaseModel):
    source_format: str = Field(..., description="源文件格式，如 md, pdf, docx")
    target_format: str = Field(..., description="目标文件格式，如 docx, pdf, txt")
    file_id: str = Field(..., description="已上传文件的 ID")


class ConvertExecuteResponse(BaseModel):
    task_id: str
    estimated_credits: int
    status: TaskStatus


class ConvertResultResponse(BaseModel):
    task_id: str
    status: TaskStatus
    result_file_id: Optional[str] = None
    download_url: Optional[str] = None
    error_message: Optional[str] = None


class ConvertTaskResponse(BaseModel):
    id: int
    task_id: str
    source_format: str
    target_format: str
    status: TaskStatus
    credit_cost: int
    result_file_id: Optional[int] = None
    created_at: datetime
    completed_at: Optional[datetime]

    class Config:
        from_attributes = True