from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy import func, case
from sqlalchemy.orm import Session, outerjoin

from app.database import get_db
from app.models import Customer, SubscriptionTask, Line, CustomerContactHistory, Contact
from app.models.subscription_task import TaskTypeEnum
from app.models.customer_contact_history import ContactRoleEnum
from app.schemas.customer import CustomerCreate, CustomerUpdate, CustomerOut
from app.services.line_count import get_active_lines_subquery, get_active_lines_for_customer
from app.services.contact_history import set_contact, get_current_contacts

router = APIRouter(prefix="/api/customers", tags=["고객사 관리"])


@router.get("/")
def list_customers(
    keyword: str = Query(None),
    product_line: str = Query(None),
    status: str = Query(None),
    db: Session = Depends(get_db),
):
    """고객사 목록 조회 (F-03-01): 실사용회선 집계 포함."""
    active_lines_sq = get_active_lines_subquery(db)

    query = (
        db.query(
            Customer.customer_id,
            Customer.company_name,
            Customer.company_id,
            Customer.industry,
            Customer.product_line,
            Customer.data_deleted,
            Customer.created_at,
            func.coalesce(active_lines_sq.c.active_lines, 0).label("active_lines"),
        )
        .outerjoin(active_lines_sq, active_lines_sq.c.customer_id == Customer.customer_id)
    )

    if keyword:
        query = query.filter(
            (Customer.company_name.ilike(f"%{keyword}%"))
            | (Customer.company_id.ilike(f"%{keyword}%"))
        )
    if product_line:
        query = query.filter(Customer.product_line == product_line)
    if status == "운영중":
        query = query.filter(
            Customer.data_deleted == False,
            func.coalesce(active_lines_sq.c.active_lines, 0) > 0,
        )
    elif status == "전체해지":
        query = query.filter(
            func.coalesce(active_lines_sq.c.active_lines, 0) == 0
        )

    rows = query.order_by(Customer.company_name.asc()).all()
    return {
        "count": len(rows),
        "customers": [
            {
                "customer_id": r.customer_id,
                "company_name": r.company_name,
                "company_id": r.company_id,
                "industry": r.industry,
                "product_line": r.product_line,
                "data_deleted": r.data_deleted,
                "active_lines": r.active_lines,
                "created_at": r.created_at.isoformat(),
            }
            for r in rows
        ],
    }


@router.post("/", status_code=201)
def create_customer(body: CustomerCreate, db: Session = Depends(get_db)):
    """고객사 신규 등록 (F-03-03): customer INSERT + 초기 담당자 이력 INSERT."""
    existing = db.query(Customer).filter(Customer.company_id == body.company_id).first()
    if existing:
        raise HTTPException(status_code=409, detail=f"회사ID '{body.company_id}'가 이미 존재합니다.")

    customer = Customer(
        company_name=body.company_name,
        company_id=body.company_id,
        industry=body.industry,
        product_line=body.product_line,
        data_path=body.data_path,
    )
    db.add(customer)
    db.flush()  # customer_id 생성

    if body.eicn_contact_id:
        set_contact(db, customer.customer_id, ContactRoleEnum.EICN_SALES, body.eicn_contact_id)
    if body.lgu_contact_id:
        set_contact(db, customer.customer_id, ContactRoleEnum.LG_SALES, body.lgu_contact_id)
    if body.customer_contact_id:
        set_contact(db, customer.customer_id, ContactRoleEnum.CUSTOMER, body.customer_contact_id)

    db.commit()
    db.refresh(customer)
    return {"customer_id": customer.customer_id, "message": "고객사가 등록되었습니다."}


@router.get("/{customer_id}")
def get_customer(customer_id: int, db: Session = Depends(get_db)):
    """고객사 상세 조회 (F-03-02): 4탭 데이터 전부 반환."""
    customer = db.query(Customer).filter(Customer.customer_id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="고객사를 찾을 수 없습니다.")

    # Task 이력 + 실사용회선 집계
    tasks = (
        db.query(SubscriptionTask)
        .filter(SubscriptionTask.customer_id == customer_id)
        .order_by(SubscriptionTask.task_date.desc())
        .all()
    )
    active_lines = get_active_lines_for_customer(db, customer_id)

    # 담당자 이력 (contact 조인)
    history_rows = (
        db.query(CustomerContactHistory, Contact.name.label("contact_name"))
        .join(Contact, Contact.contact_id == CustomerContactHistory.contact_id)
        .filter(CustomerContactHistory.customer_id == customer_id)
        .order_by(CustomerContactHistory.started_at.desc())
        .all()
    )

    # 회선 목록
    lines = db.query(Line).filter(Line.customer_id == customer_id).all()

    return {
        "customer": {
            "customer_id": customer.customer_id,
            "company_name": customer.company_name,
            "company_id": customer.company_id,
            "industry": customer.industry,
            "product_line": customer.product_line,
            "data_path": customer.data_path,
            "data_deleted": customer.data_deleted,
            "created_at": customer.created_at.isoformat(),
            "updated_at": customer.updated_at.isoformat(),
            "active_lines": active_lines,
        },
        "contact_history": [
            {
                "history_id": h.CustomerContactHistory.history_id,
                "contact_id": h.CustomerContactHistory.contact_id,
                "contact_name": h.contact_name,
                "role": h.CustomerContactHistory.role,
                "started_at": h.CustomerContactHistory.started_at.isoformat(),
                "ended_at": h.CustomerContactHistory.ended_at.isoformat()
                if h.CustomerContactHistory.ended_at
                else None,
                "is_current": h.CustomerContactHistory.ended_at is None,
            }
            for h in history_rows
        ],
        "tasks": [
            {
                "task_id": t.task_id,
                "task_type": t.task_type,
                "product_line": t.product_line,
                "line_count": t.line_count,
                "task_date": t.task_date.isoformat(),
                "ops_processed": t.ops_processed,
                "sales_rep": t.sales_rep,
            }
            for t in tasks
        ],
        "lines": [
            {
                "line_id": l.line_id,
                "phone_number": l.phone_number,
                "is_closed": l.is_closed,
                "setup_date": l.setup_date.isoformat() if l.setup_date else None,
            }
            for l in lines
        ],
    }


@router.put("/{customer_id}")
def update_customer(customer_id: int, body: CustomerUpdate, db: Session = Depends(get_db)):
    """고객사 정보 수정."""
    customer = db.query(Customer).filter(Customer.customer_id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="고객사를 찾을 수 없습니다.")

    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(customer, field, value)

    db.commit()
    db.refresh(customer)
    return {"message": "고객사 정보가 수정되었습니다."}


@router.post("/{customer_id}/contacts")
def change_contact(
    customer_id: int,
    role: str = Query(...),
    contact_id: int = Query(...),
    db: Session = Depends(get_db),
):
    """담당자 변경 (F-03-04): 이력 자동 기록."""
    customer = db.query(Customer).filter(Customer.customer_id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="고객사를 찾을 수 없습니다.")

    try:
        role_enum = ContactRoleEnum(role)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"유효하지 않은 role: {role}")

    set_contact(db, customer_id, role_enum, contact_id)
    db.commit()
    return {"message": "담당자가 변경되었습니다."}
