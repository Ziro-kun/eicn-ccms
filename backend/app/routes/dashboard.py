from fastapi import APIRouter, Depends
from sqlalchemy import func, case, and_
from sqlalchemy.orm import Session
from datetime import date
from dateutil.relativedelta import relativedelta

from app.database import get_db
from app.models import Customer, SubscriptionTask, PBXSet, Line
from app.models.subscription_task import TaskTypeEnum
from app.services.line_count import get_active_lines_subquery

router = APIRouter(prefix="/api/dashboard", tags=["대시보드"])


@router.get("/summary")
def get_summary(db: Session = Depends(get_db)):
    """현황 요약 카드 (F-01-01): 고객수, 실사용회선, 이번달 task 건수."""
    today = date.today()
    month_start = today.replace(day=1)

    # 전체 고객수 (data_deleted 무관)
    total_customers = db.query(func.count(Customer.customer_id)).scalar()
    active_customers = (
        db.query(func.count(Customer.customer_id))
        .filter(Customer.data_deleted == False)
        .scalar()
    )

    # 실사용회선 합계 (전체)
    active_lines_sq = get_active_lines_subquery(db)
    total_active_lines = (
        db.query(func.coalesce(func.sum(active_lines_sq.c.active_lines), 0)).scalar()
    )

    # Lite / Pro 구분 고객수
    lite_customers = (
        db.query(func.count(Customer.customer_id))
        .filter(Customer.product_line == "Lite", Customer.data_deleted == False)
        .scalar()
    )
    pro_customers = (
        db.query(func.count(Customer.customer_id))
        .filter(Customer.product_line == "Pro", Customer.data_deleted == False)
        .scalar()
    )

    # 이번달 task 건수
    monthly_tasks = (
        db.query(SubscriptionTask.task_type, func.count(SubscriptionTask.task_id))
        .filter(SubscriptionTask.task_date >= month_start)
        .group_by(SubscriptionTask.task_type)
        .all()
    )
    monthly_by_type = {row[0]: row[1] for row in monthly_tasks}

    # 미완료 task 건수
    incomplete_count = (
        db.query(func.count(SubscriptionTask.task_id))
        .filter(SubscriptionTask.ops_processed == False)
        .scalar()
    )

    return {
        "total_customers": total_customers,
        "active_customers": active_customers,
        "lite_customers": lite_customers,
        "pro_customers": pro_customers,
        "total_active_lines": total_active_lines,
        "monthly_setup": monthly_by_type.get(TaskTypeEnum.SETUP, 0),
        "monthly_add": monthly_by_type.get(TaskTypeEnum.ADD, 0),
        "monthly_close": monthly_by_type.get(TaskTypeEnum.CLOSE, 0),
        "incomplete_tasks": incomplete_count,
    }


@router.get("/incomplete-tasks")
def get_incomplete_tasks(db: Session = Depends(get_db)):
    """미완료 Task 알림 목록 (F-01-02)."""
    rows = (
        db.query(
            SubscriptionTask.task_id,
            SubscriptionTask.task_type,
            SubscriptionTask.task_date,
            SubscriptionTask.sales_rep,
            Customer.company_name,
            Customer.customer_id,
        )
        .join(Customer, Customer.customer_id == SubscriptionTask.customer_id)
        .filter(SubscriptionTask.ops_processed == False)
        .order_by(SubscriptionTask.task_date.asc())
        .all()
    )

    return {
        "count": len(rows),
        "tasks": [
            {
                "task_id": r.task_id,
                "task_type": r.task_type,
                "task_date": r.task_date.isoformat(),
                "sales_rep": r.sales_rep,
                "company_name": r.company_name,
                "customer_id": r.customer_id,
            }
            for r in rows
        ],
    }


@router.get("/expiring-contracts")
def get_expiring_contracts(db: Session = Depends(get_db)):
    """약정 만료 예정 고객 (1개월 이내) (F-01-03)."""
    today = date.today()
    one_month_later = today + relativedelta(months=1)

    contract_months = {
        "1년": 12,
        "2년": 24,
        "3년": 36,
    }

    results = []
    for period, months in contract_months.items():
        rows = (
            db.query(
                SubscriptionTask.task_id,
                SubscriptionTask.task_date,
                SubscriptionTask.contract_period,
                SubscriptionTask.sales_rep,
                Customer.company_name,
                Customer.customer_id,
            )
            .join(Customer, Customer.customer_id == SubscriptionTask.customer_id)
            .filter(
                SubscriptionTask.task_type == TaskTypeEnum.SETUP,
                SubscriptionTask.contract_period == period,
            )
            .all()
        )
        for r in rows:
            expiry = r.task_date + relativedelta(months=months)
            if today <= expiry <= one_month_later:
                results.append(
                    {
                        "task_id": r.task_id,
                        "company_name": r.company_name,
                        "customer_id": r.customer_id,
                        "sales_rep": r.sales_rep,
                        "contract_period": r.contract_period,
                        "setup_date": r.task_date.isoformat(),
                        "expiry_date": expiry.isoformat(),
                    }
                )

    results.sort(key=lambda x: x["expiry_date"])
    return {"count": len(results), "contracts": results}


@router.get("/pbx-usage")
def get_pbx_usage(db: Session = Depends(get_db)):
    """PBX세트별 사용률 (F-01-04)."""
    rows = (
        db.query(
            PBXSet.pbx_set_id,
            PBXSet.set_name,
            PBXSet.product_line,
            PBXSet.capacity,
            func.count(Line.line_id).label("used_count"),
        )
        .outerjoin(Line, and_(Line.pbx_set_id == PBXSet.pbx_set_id, Line.is_closed == False))
        .filter(PBXSet.is_active == True)
        .group_by(PBXSet.pbx_set_id, PBXSet.set_name, PBXSet.product_line, PBXSet.capacity)
        .all()
    )

    return {
        "pbx_sets": [
            {
                "pbx_set_id": r.pbx_set_id,
                "set_name": r.set_name,
                "product_line": r.product_line,
                "capacity": r.capacity,
                "used_count": r.used_count,
                "usage_rate": round(r.used_count / r.capacity * 100, 1) if r.capacity > 0 else 0,
            }
            for r in rows
        ]
    }
