from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy import func, case, extract
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import SubscriptionTask, Customer, MonthlyReport, ProductCategory, Agency, Contact
from app.models import CustomerContactHistory
from app.models.subscription_task import TaskTypeEnum
from app.schemas.report import MonthlyReportCreate, MonthlyReportOut

router = APIRouter(prefix="/api/statistics", tags=["통계"])


@router.get("/summary")
def get_summary(
    product_line: str = Query(None),
    db: Session = Depends(get_db),
):
    """요약 현황 (F-06-01): 상품별·약정별·연도별 집계."""
    base_query = db.query(SubscriptionTask)
    if product_line:
        base_query = base_query.filter(SubscriptionTask.product_line == product_line)

    # 상품별 유치 고객수·회선수
    by_product = (
        base_query
        .join(ProductCategory, ProductCategory.product_category_id == SubscriptionTask.product_category_id)
        .filter(SubscriptionTask.task_type.in_([TaskTypeEnum.SETUP, TaskTypeEnum.ADD]))
        .with_entities(
            ProductCategory.category_name,
            func.count(func.distinct(SubscriptionTask.customer_id)).label("customer_count"),
            func.sum(SubscriptionTask.line_count).label("line_count"),
        )
        .group_by(ProductCategory.category_name)
        .all()
    )

    # 약정별 비중
    by_contract = (
        base_query
        .filter(SubscriptionTask.task_type == TaskTypeEnum.SETUP)
        .with_entities(
            SubscriptionTask.contract_period,
            func.count(func.distinct(SubscriptionTask.customer_id)).label("customer_count"),
            func.sum(SubscriptionTask.line_count).label("line_count"),
        )
        .group_by(SubscriptionTask.contract_period)
        .all()
    )

    # 연도별 추이
    by_year = (
        base_query
        .with_entities(
            extract("year", SubscriptionTask.task_date).label("year"),
            SubscriptionTask.task_type,
            func.count(func.distinct(SubscriptionTask.customer_id)).label("customer_count"),
            func.sum(SubscriptionTask.line_count).label("line_count"),
        )
        .group_by("year", SubscriptionTask.task_type)
        .order_by("year")
        .all()
    )

    return {
        "by_product": [
            {"category_name": r.category_name, "customer_count": r.customer_count, "line_count": r.line_count}
            for r in by_product
        ],
        "by_contract": [
            {"contract_period": r.contract_period, "customer_count": r.customer_count, "line_count": r.line_count}
            for r in by_contract
        ],
        "by_year": [
            {"year": int(r.year), "task_type": r.task_type, "customer_count": r.customer_count, "line_count": r.line_count}
            for r in by_year
        ],
    }


@router.get("/monthly-trends")
def get_monthly_trends(
    year: int = Query(...),
    product_line: str = Query(None),
    db: Session = Depends(get_db),
):
    """월별 가입 현황 (F-06-02)."""
    query = (
        db.query(
            extract("month", SubscriptionTask.task_date).label("month"),
            SubscriptionTask.task_type,
            func.count(func.distinct(SubscriptionTask.customer_id)).label("customer_count"),
            func.sum(SubscriptionTask.line_count).label("line_count"),
        )
        .filter(extract("year", SubscriptionTask.task_date) == year)
    )
    if product_line:
        query = query.filter(SubscriptionTask.product_line == product_line)

    rows = (
        query
        .group_by("month", SubscriptionTask.task_type)
        .order_by("month")
        .all()
    )

    return {
        "year": year,
        "trends": [
            {
                "month": int(r.month),
                "task_type": r.task_type,
                "customer_count": r.customer_count,
                "line_count": r.line_count,
            }
            for r in rows
        ],
    }


@router.get("/industry-distribution")
def get_industry_distribution(
    product_line: str = Query(None),
    db: Session = Depends(get_db),
):
    """업종별 현황 (F-06-04)."""
    query = (
        db.query(
            Customer.industry,
            func.count(Customer.customer_id).label("customer_count"),
        )
        .filter(Customer.data_deleted == False)
    )
    if product_line:
        query = query.filter(Customer.product_line == product_line)

    rows = query.group_by(Customer.industry).order_by(func.count(Customer.customer_id).desc()).all()
    return {
        "distribution": [
            {"industry": r.industry or "미분류", "customer_count": r.customer_count}
            for r in rows
        ]
    }


@router.get("/sales-ranking")
def get_sales_ranking(
    date_from: str = Query(None),
    date_to: str = Query(None),
    product_line: str = Query(None),
    db: Session = Depends(get_db),
):
    """영업 유치 랭킹 (F-06-05): 대리점별 + EICN 영업사원별."""
    from app.models.customer_contact_history import ContactRoleEnum

    base_filter = [SubscriptionTask.task_type.in_([TaskTypeEnum.SETUP, TaskTypeEnum.ADD])]
    if date_from:
        base_filter.append(SubscriptionTask.task_date >= date_from)
    if date_to:
        base_filter.append(SubscriptionTask.task_date <= date_to)
    if product_line:
        base_filter.append(SubscriptionTask.product_line == product_line)

    # 대리점별 랭킹
    agency_rows = (
        db.query(
            Agency.agency_name,
            func.sum(SubscriptionTask.line_count).label("total_lines"),
        )
        .join(Agency, Agency.agency_id == SubscriptionTask.agency_id)
        .filter(*base_filter)
        .group_by(Agency.agency_name)
        .order_by(func.sum(SubscriptionTask.line_count).desc())
        .all()
    )

    # EICN 영업사원별 랭킹 (현재 담당자 기준)
    sales_rows = (
        db.query(
            Contact.name,
            func.sum(SubscriptionTask.line_count).label("total_lines"),
        )
        .join(CustomerContactHistory, CustomerContactHistory.customer_id == SubscriptionTask.customer_id)
        .join(Contact, Contact.contact_id == CustomerContactHistory.contact_id)
        .filter(
            CustomerContactHistory.role == ContactRoleEnum.EICN_SALES,
            CustomerContactHistory.ended_at.is_(None),
            *base_filter,
        )
        .group_by(Contact.name)
        .order_by(func.sum(SubscriptionTask.line_count).desc())
        .all()
    )

    total_agency = sum(r.total_lines for r in agency_rows) or 1
    total_sales = sum(r.total_lines for r in sales_rows) or 1

    return {
        "agency_ranking": [
            {
                "rank": i + 1,
                "agency_name": r.agency_name,
                "total_lines": r.total_lines,
                "ratio": round(r.total_lines / total_agency * 100, 2),
            }
            for i, r in enumerate(agency_rows)
        ],
        "sales_ranking": [
            {
                "rank": i + 1,
                "name": r.name,
                "total_lines": r.total_lines,
                "ratio": round(r.total_lines / total_sales * 100, 2),
            }
            for i, r in enumerate(sales_rows)
        ],
    }


# ── 월별 보고 이력 (F-06-07) ──────────────────────────────────────
@router.get("/monthly-reports", response_model=list[MonthlyReportOut])
def list_monthly_reports(
    year: int = Query(None),
    product_line: str = Query(None),
    db: Session = Depends(get_db),
):
    query = db.query(MonthlyReport)
    if year:
        query = query.filter(MonthlyReport.report_month.like(f"{year}-%"))
    if product_line:
        query = query.filter(MonthlyReport.product_line == product_line)
    return query.order_by(MonthlyReport.report_month.desc()).all()


@router.post("/monthly-reports", response_model=MonthlyReportOut)
def save_monthly_report(body: MonthlyReportCreate, db: Session = Depends(get_db)):
    """월별 보고 메모 저장 (F-06-02): UPSERT (report_month + product_line)."""
    existing = (
        db.query(MonthlyReport)
        .filter(
            MonthlyReport.report_month == body.report_month,
            MonthlyReport.product_line == body.product_line,
        )
        .first()
    )
    if existing:
        for field, value in body.model_dump(exclude={"report_month", "product_line"}).items():
            if value is not None:
                setattr(existing, field, value)
        db.commit()
        db.refresh(existing)
        return existing
    else:
        obj = MonthlyReport(**body.model_dump())
        db.add(obj)
        db.commit()
        db.refresh(obj)
        return obj
