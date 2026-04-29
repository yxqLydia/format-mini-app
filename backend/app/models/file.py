from sqlalchemy import Column, Integer, String, DateTime, BigInteger, func
from app.core.database import Base


class FileRecord(Base):
    __tablename__ = "files"

    id = Column(Integer, primary_key=True, index=True)
    file_id = Column(String(64), unique=True, index=True, nullable=False)
    user_id = Column(Integer, index=True, nullable=False)
    file_name = Column(String(256), nullable=False)
    file_size = Column(BigInteger, nullable=False)
    file_path = Column(String(512), nullable=False)
    file_format = Column(String(16), nullable=False)
    is_result = Column(Integer, default=0)  # 0: 源文件, 1: 结果文件
    expire_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, server_default=func.now())