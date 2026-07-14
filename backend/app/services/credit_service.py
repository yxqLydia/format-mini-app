from sqlalchemy.orm import Session
from sqlalchemy import func as sql_func
from app.models.user import User
from app.models.credit import CreditLog, CreditChangeType
from datetime import datetime, timedelta
from typing import List, Optional, Tuple


class CreditService:
    # 每日上限配置
    SHARE_REWARD_DAILY_LIMIT = 3
    SHARE_REWARD_AMOUNT = 1
    INVITE_REWARD_AMOUNT = 2
    CHECKIN_REWARD_AMOUNT = 1
    CHECKIN_BONUS_AMOUNT = 3
    CHECKIN_BONUS_DAYS = 7

    @staticmethod
    def get_free_conversions_left(db: Session, user_id: int) -> int:
        user = db.query(User).filter(User.id == user_id).first()
        return user.free_conversions_left if user else 0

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
    def refund_for_task(
        db: Session,
        user_id: int,
        credit_cost: int,
        task_id: str
    ) -> bool:
        """转换失败时退还。credit_cost>0 表示当时扣的是积分，退还积分；
        ==0 表示当时用的是免费次数，退还免费次数。幂等：同一任务不重复退。"""
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return False

        # 幂等：该任务已退过则跳过
        already = db.query(CreditLog).filter(
            CreditLog.user_id == user_id,
            CreditLog.change_type == CreditChangeType.REFUND,
            CreditLog.description.like(f"%{task_id}%")
        ).first()
        if already:
            return False

        if credit_cost > 0:
            # 退还积分并记一条流水
            user.credit_balance += credit_cost
            log = CreditLog(
                user_id=user_id,
                change_type=CreditChangeType.REFUND,
                amount=credit_cost,
                balance_after=user.credit_balance,
                description=f"转换失败退还(任务{task_id})"
            )
            db.add(log)
            db.commit()
        else:
            # 当时用的是免费次数，还回一次（不产生积分流水，但记录退还以保证幂等）
            user.free_conversions_left += 1
            log = CreditLog(
                user_id=user_id,
                change_type=CreditChangeType.REFUND,
                amount=0,
                balance_after=user.credit_balance,
                description=f"转换失败退还免费次数(任务{task_id})"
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
            ('doc', 'docx'),
            ('pdf', 'docx'),
            ('jpg', 'pdf'), ('png', 'pdf'), ('jpeg', 'pdf'),
            ('jpg', 'docx'), ('png', 'docx'), ('jpeg', 'docx'),
            ('svg', 'png')
        ]

        pair = (source_format.lower(), target_format.lower())

        if pair in low_cost_pairs:
            return 1
        elif pair in medium_cost_pairs:
            return 2
        else:
            return 5

    # ── 分享奖励 ──

    @staticmethod
    def claim_share_reward(db: Session, user_id: int) -> Tuple[bool, str, int]:
        """分享奖励：每日上限3次，每次1积分"""
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return False, "用户不存在", 0

        today = datetime.now().date()
        today_count = db.query(CreditLog).filter(
            CreditLog.user_id == user_id,
            CreditLog.change_type == CreditChangeType.SHARE_REWARD,
            sql_func.date(CreditLog.created_at) == today
        ).count()

        if today_count >= CreditService.SHARE_REWARD_DAILY_LIMIT:
            return False, f"今日分享奖励已达上限({CreditService.SHARE_REWARD_DAILY_LIMIT}次)", 0

        CreditService.add_credit(
            db, user_id, CreditService.SHARE_REWARD_AMOUNT,
            CreditChangeType.SHARE_REWARD,
            description=f"分享奖励(今日第{today_count + 1}次)"
        )
        new_balance = CreditService.get_balance(db, user_id)
        return True, "分享奖励领取成功", new_balance

    # ── 邀请奖励 ──

    @staticmethod
    def claim_invite_reward(db: Session, inviter_id: int, new_user_id: int) -> Tuple[bool, str]:
        """邀请奖励：被邀请人完成1次转换后，双方各得2积分"""
        inviter = db.query(User).filter(User.id == inviter_id).first()
        new_user = db.query(User).filter(User.id == new_user_id).first()
        if not inviter or not new_user:
            return False, "用户不存在"

        if new_user.invited_by != inviter_id:
            return False, "邀请关系不匹配"

        # 检查邀请人是否已经领取过这个新用户的邀请奖励
        already_claimed = db.query(CreditLog).filter(
            CreditLog.user_id == inviter_id,
            CreditLog.change_type == CreditChangeType.INVITE_REWARD,
            CreditLog.description.like(f"%邀请用户{new_user_id}%")
        ).first()
        if already_claimed:
            return False, "该邀请奖励已领取"

        # 检查被邀请人是否至少完成过1次转换
        conversions = db.query(CreditLog).filter(
            CreditLog.user_id == new_user_id,
            CreditLog.change_type == CreditChangeType.CONSUME
        ).count()
        free_used_before = 5 - new_user.free_conversions_left
        if conversions == 0 and free_used_before == 0:
            return False, "被邀请人尚未完成任何转换"

        # 双方各得积分
        CreditService.add_credit(
            db, inviter_id, CreditService.INVITE_REWARD_AMOUNT,
            CreditChangeType.INVITE_REWARD,
            description=f"邀请用户{new_user_id}奖励"
        )
        CreditService.add_credit(
            db, new_user_id, CreditService.INVITE_REWARD_AMOUNT,
            CreditChangeType.INVITE_REWARD,
            description=f"被用户{inviter_id}邀请奖励"
        )
        return True, "邀请奖励领取成功，双方各得2积分"

    @staticmethod
    def try_award_invite_on_first_conversion(db: Session, new_user: User) -> None:
        """新用户首次完成扣费转换后，自动给双方发放邀请奖励。
        已发放过则跳过（幂等），无 inviter 也跳过。"""
        if not new_user or not new_user.invited_by:
            return
        CreditService.claim_invite_reward(db, new_user.invited_by, new_user.id)


    # ── 每日签到 ──

    @staticmethod
    def get_checkin_status(db: Session, user_id: int) -> dict:
        """获取签到状态：今日是否已签到、连续签到天数"""
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return {"error": "用户不存在"}

        today = datetime.now().date()
        today_checkin = db.query(CreditLog).filter(
            CreditLog.user_id == user_id,
            CreditLog.change_type.in_([CreditChangeType.DAILY_CHECKIN, CreditChangeType.CHECKIN_BONUS]),
            sql_func.date(CreditLog.created_at) == today
        ).first()

        # 计算连续签到天数（从昨天往前数）
        consecutive_days = 0
        check_date = today - timedelta(days=1)
        while True:
            checkin_log = db.query(CreditLog).filter(
                CreditLog.user_id == user_id,
                CreditLog.change_type == CreditChangeType.DAILY_CHECKIN,
                sql_func.date(CreditLog.created_at) == check_date
            ).first()
            if checkin_log:
                consecutive_days += 1
                check_date -= timedelta(days=1)
            else:
                break

        # 如果今天已签到，连续天数+1
        checked_in_today = today_checkin is not None
        if checked_in_today:
            consecutive_days += 1

        return {
            "checked_in_today": checked_in_today,
            "consecutive_days": consecutive_days,
            "bonus_threshold": CreditService.CHECKIN_BONUS_DAYS,
            "can_get_bonus": consecutive_days + (0 if checked_in_today else 1) >= CreditService.CHECKIN_BONUS_DAYS
        }

    @staticmethod
    def daily_checkin(db: Session, user_id: int) -> Tuple[bool, str, int, int]:
        """每日签到：每天1积分，连续7天额外3积分。返回 (成功, 消息, 新余额, 连续天数)"""
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return False, "用户不存在", 0, 0

        status = CreditService.get_checkin_status(db, user_id)
        if status.get("error"):
            return False, status["error"], 0, 0

        if status["checked_in_today"]:
            return False, "今日已签到", CreditService.get_balance(db, user_id), status["consecutive_days"]

        # 基础签到奖励
        CreditService.add_credit(
            db, user_id, CreditService.CHECKIN_REWARD_AMOUNT,
            CreditChangeType.DAILY_CHECKIN,
            description="每日签到"
        )

        consecutive_days = status["consecutive_days"] + 1  # 加上今天这次

        # 连续7天额外奖励
        if consecutive_days >= CreditService.CHECKIN_BONUS_DAYS and consecutive_days % CreditService.CHECKIN_BONUS_DAYS == 0:
            CreditService.add_credit(
                db, user_id, CreditService.CHECKIN_BONUS_AMOUNT,
                CreditChangeType.CHECKIN_BONUS,
                description=f"连续签到{CreditService.CHECKIN_BONUS_DAYS}天奖励"
            )

        new_balance = CreditService.get_balance(db, user_id)
        return True, "签到成功", new_balance, consecutive_days
