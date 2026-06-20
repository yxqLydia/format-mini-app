import os
from datetime import datetime, timedelta
from app.core.convert_engine import engine
from app.core.database import SessionLocal
from app.models.task import TaskStatus
from app.models.file import FileRecord
from app.services.convert_service import ConvertService
from app.services.credit_service import CreditService
from app.config import settings


class TaskProcessor:
    @staticmethod
    def process_convert_task(task_id: str):
        # 后台任务需要自己创建独立的 db session，不能复用请求中的 session
        db = SessionLocal()
        try:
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
                # 转换失败：退还扣除的积分/免费次数（幂等）
                CreditService.refund_for_task(db, task.user_id, task.credit_cost, task.task_id)
                ConvertService.update_task_status(
                    db, task_id, TaskStatus.FAILED, error_message=error_msg
                )
                return False
        except Exception as e:
            db.rollback()
            # 异常失败同样退还
            try:
                task = ConvertService.get_task_by_id(db, task_id)
                if task:
                    CreditService.refund_for_task(db, task.user_id, task.credit_cost, task.task_id)
            except Exception:
                pass
            ConvertService.update_task_status(
                db, task_id, TaskStatus.FAILED, error_message=str(e)
            )
            return False
        finally:
            db.close()
