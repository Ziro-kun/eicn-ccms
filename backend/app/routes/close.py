from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy import func, case, and_
from sqlalchemy.orm import Session
from datetime import date, timedelta

from app.database import get_db
from app.models import SubscriptionTask, Customer
from app.models.subscription_task import TaskTypeEnum

router = APIRouter(prefix="/api/close", tags=["해지 관리"])


@router.get("/closed-customers")
def list_closed_customers(
    close_reason_id: int = Query(None),
    product_line: str = Query(None),
    ops_processed: bool = Query(None),
    date_from: str = Query(None),
    date_to: str = Query(None),
    db: Session = Depends(get_db),
):
    """해지 고객 목록 조회 (F-05-01)."""
    from app.models import CloseReason

    query = (
        db.query(
            SubscriptionTask.task_id,
            SubscriptionTask.task_date,
            SubscriptionTask.line_count,
            SubscriptionTask.ops_processed,
            SubscriptionTask.sales_rep,
            SubscriptionTask.close_reason_id,
            Customer.customer_id,
            Customer.company_name,
            Customer.industry,
            Customer.product_line,
        )
        .join(Customer, Customer.customer_id == SubscriptionTask.customer_id)
        .filter(SubscriptionTask.task_type == TaskTypeEnum.CLOSE)
    )

    if close_reason_id:
        query = query.filter(SubscriptionTask.close_reason_id == close_reason_id)
    if product_line:
        query = query.filter(Customer.product_line == product_line)
    if ops_processed is not None:
        query = query.filter(SubscriptionTask.ops_processed == ops_processed)
    if date_from:
        query = query.filter(SubscriptionTask.task_date >= date_from)
    if date_to:
        query = query.filter(SubscriptionTask.task_date <= date_to)

    rows = query.order_by(SubscriptionTask.task_date.desc()).all()
    return {
        "count": len(rows),
        "tasks": [
            {
                "task_id": r.task_id,
                "customer_id": r.customer_id,
                "company_name": r.company_name,
                "industry": r.industry,
                "product_line": r.product_line,
                "close_date": r.task_date.isoformat(),
                "line_count": r.line_count,
                "close_reason_id": r.close_reason_id,
                "ops_processed": r.ops_processed,
                "sales_rep": r.sales_rep,
            }
            for r in rows
        ],
    }


@router.get("/deletion-candidates")
def get_deletion_candidates(db: Session = Depends(get_db)):
    """개인정보 삭제 대상 자동 추출 (F-05-02).

    조건:
    - data_deleted = false
    - 실사용회선 = 0 (전체해지)
    - 최종 해지일로부터 1개월 경과
    """
    cutoff = date.today() - timedelta(days=30)

    # 실사용회선 집계 서브쿼리
    active_lines_sq = (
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
            func.max(
                case(
                    (SubscriptionTask.task_type == TaskTypeEnum.CLOSE, SubscriptionTask.task_date),
                    else_=None,
                )
            ).label("last_close_date"),
        )
        .group_by(SubscriptionTask.customer_id)
        .subquery()
    )

    rows = (
        db.query(
            Customer.customer_id,
            Customer.company_name,
            Customer.data_deleted,
            active_lines_sq.c.active_lines,
            active_lines_sq.c.last_close_date,
        )
        .join(active_lines_sq, active_lines_sq.c.customer_id == Customer.customer_id)
        .filter(
            Customer.data_deleted == False,
            active_lines_sq.c.active_lines == 0,
            active_lines_sq.c.last_close_date <= cutoff,
        )
        .all()
    )

    today = date.today()
    return {
        "count": len(rows),
        "candidates": [
            {
                "customer_id": r.customer_id,
                "company_name": r.company_name,
                "data_deleted": r.data_deleted,
                "last_close_date": r.last_close_date.isoformat() if r.last_close_date else None,
                "days_elapsed": (today - r.last_close_date).days if r.last_close_date else None,
            }
            for r in rows
        ],
    }


@router.patch("/{customer_id}/mark-deleted")
def mark_data_deleted(customer_id: int, db: Session = Depends(get_db)):
    """개인정보 삭제 완료 처리 (F-05-03): data_deleted = true."""
    customer = db.query(Customer).filter(Customer.customer_id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="고객사를 찾을 수 없습니다.")
    if customer.data_deleted:
        raise HTTPException(status_code=409, detail="이미 삭제 처리된 고객사입니다.")

    customer.data_deleted = True
    db.commit()
    return {"customer_id": customer_id, "message": "개인정보 삭제 완료 처리되었습니다."}
