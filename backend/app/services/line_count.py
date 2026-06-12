"""실사용회선 집계 — 저장값 아닌 동적 집계값."""
from sqlalchemy import func, case
from sqlalchemy.orm import Session
from app.models.subscription_task import SubscriptionTask, TaskTypeEnum


def get_active_lines_subquery(db: Session):
    """customer_id별 실사용회선 서브쿼리."""
    return (
        db.query(
            SubscriptionTask.customer_id,
            func.coalesce(
                func.sum(
                    case(
                        (SubscriptionTask.task_type.in_([TaskTypeEnum.SETUP, TaskTypeEnum.ADD]),
                         SubscriptionTask.line_count),
                        (SubscriptionTask.task_type == TaskTypeEnum.CLOSE,
                         -SubscriptionTask.line_count),
                        else_=0,
                    )
                ),
                0,
            ).label("active_lines"),
        )
        .group_by(SubscriptionTask.customer_id)
        .subquery()
    )


def get_active_lines_for_customer(db: Session, customer_id: int) -> int:
    """특정 고객사의 실사용회선 수 반환."""
    result = (
        db.query(
            func.coalesce(
                func.sum(
                    case(
                        (SubscriptionTask.task_type.in_([TaskTypeEnum.SETUP, TaskTypeEnum.ADD]),
                         SubscriptionTask.line_count),
                        (SubscriptionTask.task_type == TaskTypeEnum.CLOSE,
                         -SubscriptionTask.line_count),
                        else_=0,
                    )
                ),
                0,
            )
        )
        .filter(SubscriptionTask.customer_id == customer_id)
        .scalar()
    )
    return result or 0
