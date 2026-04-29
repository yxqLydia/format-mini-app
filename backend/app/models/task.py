from sqlalchemy import Column, Integer, String, DateTime, Enum, Float, func
import enum
from app.core.database import Base


class TaskStatus(str, enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class ConvertTask(Base):
    __tablename__ = "convert_tasks"

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(String(64), unique=True, index=True, nullable=False)
    user_id = Column(Integer, index=True, nullable=False)
    source_format = Column(String(16), nullable=False)
    target_format = Column(String(16), nullable=False)
    source_file_id = Column(Integer, nullable=False)
    result_file_id = Column(Integer, nullable=True)
    status = Column(Enum(TaskStatus), default=TaskStatus.PENDING)
    credit_cost = Column(Integer, default=0)
    error_message = Column(String(512), nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    completed_at = Column(DateTime, nullable=True)