from app.core.database import engine, Base
from app.models.user import User
from app.models.credit import CreditLog
from app.models.task import ConvertTask
from app.models.file import FileRecord


def init_db():
    Base.metadata.create_all(bind=engine)
    print("数据库表创建完成")


if __name__ == "__main__":
    init_db()