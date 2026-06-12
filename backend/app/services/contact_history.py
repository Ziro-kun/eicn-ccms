"""담당자 변경 이력 관리."""
from datetime import date
from sqlalchemy.orm import Session
from app.models.customer_contact_history import CustomerContactHistory, ContactRoleEnum


def _close_current(db: Session, customer_id: int, role: ContactRoleEnum) -> None:
    """해당 role의 현재 담당자(ended_at IS NULL) 종료 처리."""
    db.query(CustomerContactHistory).filter(
        CustomerContactHistory.customer_id == customer_id,
        CustomerContactHistory.role == role,
        CustomerContactHistory.ended_at.is_(None),
    ).update({"ended_at": date.today()}, synchronize_session=False)


def set_contact(
    db: Session,
    customer_id: int,
    role: ContactRoleEnum,
    contact_id: int,
) -> CustomerContactHistory:
    """
    담당자 설정:
    - 기존 현재 담당자 ended_at = today
    - 신규 이력 INSERT (ended_at = None)
    """
    _close_current(db, customer_id, role)
    new_history = CustomerContactHistory(
        customer_id=customer_id,
        contact_id=contact_id,
        role=role,
        started_at=date.today(),
        ended_at=None,
    )
    db.add(new_history)
    return new_history


def get_current_contacts(db: Session, customer_id: int) -> list[CustomerContactHistory]:
    """현재 담당자 목록 (ended_at IS NULL)."""
    return (
        db.query(CustomerContactHistory)
        .filter(
            CustomerContactHistory.customer_id == customer_id,
            CustomerContactHistory.ended_at.is_(None),
        )
        .all()
    )
