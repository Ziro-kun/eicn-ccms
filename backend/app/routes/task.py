from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from datetime import date as date_type

from app.database import get_db
from app.models import Customer, SubscriptionTask
from app.models.customer_contact_history import ContactRoleEnum
from app.schemas.task import TaskCreate, TaskUpdate, TaskOut, TaskListItem, OpsProcessedUpdate
from app.services.contact_history import set_contact

router = APIRouter(prefix="/api/tasks", tags=["Task 처리"])


@router.get("/customer-search")
def search_customer_for_task(keyword: str = Query(..., min_length=1), db: Session = Depends(get_db)):
    """Task 등록 Step 1: 고객사 검색 (F-02-02)."""
    customers = (
        db.query(Customer)
        .filter(
            (Customer.company_name.ilike(f"%{keyword}%"))
            | (Customer.company_id.ilike(f"%{keyword}%"))
        )
        .filter(Customer.data_deleted == False)
        .limit(20)
        .all()
    )
    return {
        "customers": [
            {
                "customer_id": c.customer_id,
                "company_name": c.company_name,
                "company_id": c.company_id,
                "industry": c.industry,
                "product_line": c.product_line,
            }
            for c in customers
        ]
    }


@router.get("/", response_model=dict)
def list_tasks(
    task_type: str = Query(None),
    ops_processed: bool = Query(None),
    sales_rep: str = Query(None),
    product_line: str = Query(None),
    date_from: str = Query(None),
    date_to: str = Query(None),
    db: Session = Depends(get_db),
):
    """Task 목록 조회 (F-02-01)."""
    query = (
        db.query(
            SubscriptionTask.task_id,
            SubscriptionTask.customer_id,
            SubscriptionTask.task_type,
            SubscriptionTask.product_line,
            SubscriptionTask.line_count,
            SubscriptionTask.sales_rep,
            SubscriptionTask.task_date,
            SubscriptionTask.ops_processed,
            Customer.company_name,
        )
        .join(Customer, Customer.customer_id == SubscriptionTask.customer_id)
    )

    if task_type:
        query = query.filter(SubscriptionTask.task_type == task_type)
    if ops_processed is not None:
        query = query.filter(SubscriptionTask.ops_processed == ops_processed)
    if sales_rep:
        query = query.filter(SubscriptionTask.sales_rep.ilike(f"%{sales_rep}%"))
    if product_line:
        query = query.filter(SubscriptionTask.product_line == product_line)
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
                "task_type": r.task_type,
                "product_line": r.product_line,
                "line_count": r.line_count,
                "sales_rep": r.sales_rep,
                "task_date": r.task_date.isoformat(),
                "ops_processed": r.ops_processed,
            }
            for r in rows
        ],
    }


@router.post("/", status_code=201)
def create_task(body: TaskCreate, db: Session = Depends(get_db)):
    """Task 최종 저장 (F-02-07): task INSERT + 담당자 이력 + data_path 업데이트."""
    customer = db.query(Customer).filter(Customer.customer_id == body.customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="고객사를 찾을 수 없습니다.")

    task = SubscriptionTask(
        customer_id=body.customer_id,
        task_type=body.task_type,
        product_category_id=body.product_category_id,
        product_line=body.product_line,
        contract_period=body.contract_period,
        line_count=body.line_count,
        agency_id=body.agency_id,
        close_reason_id=body.close_reason_id,
        task_date=body.task_date,
        education_date=body.education_date,
        sales_rep=body.sales_rep,
        ops_processed=body.ops_processed,
        memo=body.memo,
        visited_proposal=body.visited_proposal,
        visited_education=body.visited_education,
        visited_action=body.visited_action,
        api_yn=body.api_yn,
        bot_yn=body.bot_yn,
    )
    db.add(task)

    # Step 4: 담당자 변경 이력 처리
    if body.eicn_contact_id:
        set_contact(db, body.customer_id, ContactRoleEnum.EICN_SALES, body.eicn_contact_id)
    if body.lgu_contact_id:
        set_contact(db, body.customer_id, ContactRoleEnum.LG_SALES, body.lgu_contact_id)
    if body.customer_contact_id:
        set_contact(db, body.customer_id, ContactRoleEnum.CUSTOMER, body.customer_contact_id)

    db.commit()
    db.refresh(task)
    return {"task_id": task.task_id, "message": "Task가 등록되었습니다."}


@router.get("/{task_id}", response_model=TaskOut)
def get_task(task_id: int, db: Session = Depends(get_db)):
    """Task 상세 조회 (F-02-08)."""
    task = db.query(SubscriptionTask).filter(SubscriptionTask.task_id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task를 찾을 수 없습니다.")
    return task


@router.put("/{task_id}", response_model=TaskOut)
def update_task(task_id: int, body: TaskUpdate, db: Session = Depends(get_db)):
    """Task 수정 (F-02-08)."""
    task = db.query(SubscriptionTask).filter(SubscriptionTask.task_id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task를 찾을 수 없습니다.")

    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(task, field, value)

    db.commit()
    db.refresh(task)
    return task


@router.patch("/{task_id}/ops-processed")
def toggle_ops_processed(task_id: int, body: OpsProcessedUpdate, db: Session = Depends(get_db)):
    """운영처리 완료 여부 단독 토글 (F-02-08 목록 바로 변경)."""
    task = db.query(SubscriptionTask).filter(SubscriptionTask.task_id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task를 찾을 수 없습니다.")

    task.ops_processed = body.ops_processed
    db.commit()
    return {"task_id": task_id, "ops_processed": task.ops_processed}
