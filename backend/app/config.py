from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # 应用配置
    APP_NAME: str = "格式转换服务"
    DEBUG: bool = True

    # 数据库
    DB_HOST: str = "localhost"
    DB_PORT: int = 3306
    DB_USER: str = "root"
    DB_PASSWORD: str = ""
    DB_NAME: str = "format_conversion"

    # 文件存储
    UPLOAD_DIR: str = "./uploads"
    MAX_FILE_SIZE: int = 50 * 1024 * 1024  # 50MB

    # 微信小程序配置
    WECHAT_APP_ID: str = ""
    WECHAT_APP_SECRET: str = ""
    WECHAT_MOCK_MODE: bool = True  # 开发阶段使用 mock 模式，上线前改为 False

    # 服务器地址（用于生成可访问的文件 URL）
    SERVER_URL: str = "http://172.16.30.4:8000"

    # 转换配置
    RESULT_EXPIRE_HOURS: int = 24

    class Config:
        env_file = ".env"


settings = Settings()


def get_database_url() -> str:
    return f"mysql+pymysql://{settings.DB_USER}:{settings.DB_PASSWORD}@{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}"