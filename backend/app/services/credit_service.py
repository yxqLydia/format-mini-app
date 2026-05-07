from sqlalchemy.orm import Session
from app.models.user import User
from app.models.credit import CreditLog, CreditChangeType
from typing import List, Optional


class CreditService:
    @staticmethod
    def get_balance(db: Session, user_id: int) -> int:
        user = db.query(User).filter(User.id == user_id).first()
        return user.credit_balance if user else 0

    @staticmethod
    def add_credit(
        db: Session,
        user_id: int,
        amount: int,
        change_type: CreditChangeType,
        description: str = None
    ) -> bool:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return False

        user.credit_balance += amount
        
        log = CreditLog(
            user_id=user_id,
            change_type=change_type,
            amount=amount,
            balance_after=user.credit_balance,
            description=description
        )
        
        db.add(log)
        db.commit()
        return True

    @staticmethod
    def consume_credit(
        db: Session,
        user_id: int,
        amount: int,
        description: str = None
    ) -> bool:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return False

        if user.free_conversions_left > 0:
            user.free_conversions_left -= 1
            db.commit()
            return True

        if user.credit_balance < amount:
            return False

        user.credit_balance -= amount
        
        log = CreditLog(
            user_id=user_id,
            change_type=CreditChangeType.CONSUME,
            amount=-amount,
            balance_after=user.credit_balance,
            description=description
        )
        
        db.add(log)
        db.commit()
        return True

    @staticmethod
    def get_credit_history(
        db: Session,
        user_id: int,
        limit: int = 50,
        offset: int = 0
    ) -> List[CreditLog]:
        return db.query(CreditLog).filter(
            CreditLog.user_id == user_id
        ).order_by(
            CreditLog.created_at.desc()
        ).limit(limit).offset(offset).all()

    @staticmethod
    def calculate_credit_cost(
        source_format: str,
        target_format: str,
        file_size: int
    ) -> int:
        base_cost = CreditService._get_base_cost(source_format, target_format)
        
        file_size_mb = file_size / (1024 * 1024)
        
        if file_size_mb <= 2:
            return base_cost
        
        extra_mb = file_size_mb - 2
        extra_cost = int(extra_mb / 2) + (1 if extra_mb % 2 > 0 else 0)
        
        return base_cost + extra_cost

    @staticmethod
    def _get_base_cost(source_format: str, target_format: str) -> int:
        low_cost_pairs = [
            ('md', 'txt'), ('txt', 'md'),
            ('md', 'html'), ('html', 'md')
        ]
        
        medium_cost_pairs = [
            ('md', 'docx'), ('md', 'pdf'),
            ('docx', 'txt'), ('docx', 'pdf'),
            ('jpg', 'pdf'), ('png', 'pdf'), ('jpeg', 'pdf')
        ]
        
        pair = (source_format.lower(), target_format.lower())
        
        if pair in low_cost_pairs:
            return 1
        elif pair in medium_cost_pairs:
            return 2
        else:
            return 5
