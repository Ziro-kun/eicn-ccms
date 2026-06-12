from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import ProductCategory, CloseReason, Agency, Contact, PBXSet, AddonMaster
from app.schemas.settings import (
    ProductCategoryCreate, ProductCategoryUpdate, ProductCategoryOut,
    CloseReasonCreate, CloseReasonUpdate, CloseReasonOut,
    AgencyCreate, AgencyUpdate, AgencyOut,
    AddonMasterCreate, AddonMasterOut,
    PBXSetCreate, PBXSetUpdate, PBXSetOut,
)
from app.schemas.contact import ContactCreate, ContactUpdate, ContactOut

router = APIRouter(prefix="/api/settings", tags=["설정"])


# ── 상품구분 (F-07-01) ──────────────────────────────────────────
@router.get("/product-categories", response_model=list[ProductCategoryOut])
def list_product_categories(db: Session = Depends(get_db)):
    return db.query(ProductCategory).order_by(ProductCategory.category_name).all()


@router.post("/product-categories", response_model=ProductCategoryOut, status_code=201)
def create_product_category(body: ProductCategoryCreate, db: Session = Depends(get_db)):
    if db.query(ProductCategory).filter(ProductCategory.category_name == body.category_name).first():
        raise HTTPException(status_code=409, detail="이미 존재하는 상품구분명입니다.")
    obj = ProductCategory(**body.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.put("/product-categories/{category_id}", response_model=ProductCategoryOut)
def update_product_category(category_id: int, body: ProductCategoryUpdate, db: Session = Depends(get_db)):
    obj = db.query(ProductCategory).filter(ProductCategory.product_category_id == category_id).first()
    if not obj:
        raise HTTPException(status_code=404, detail="상품구분을 찾을 수 없습니다.")
    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(obj, field, value)
    db.commit()
    db.refresh(obj)
    return obj


# ── 해지사유 (F-07-02) ──────────────────────────────────────────
@router.get("/close-reasons", response_model=list[CloseReasonOut])
def list_close_reasons(db: Session = Depends(get_db)):
    return db.query(CloseReason).order_by(CloseReason.sort_order, CloseReason.reason_name).all()


@router.post("/close-reasons", response_model=CloseReasonOut, status_code=201)
def create_close_reason(body: CloseReasonCreate, db: Session = Depends(get_db)):
    if db.query(CloseReason).filter(CloseReason.reason_name == body.reason_name).first():
        raise HTTPException(status_code=409, detail="이미 존재하는 해지사유입니다.")
    obj = CloseReason(**body.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.put("/close-reasons/{reason_id}", response_model=CloseReasonOut)
def update_close_reason(reason_id: int, body: CloseReasonUpdate, db: Session = Depends(get_db)):
    obj = db.query(CloseReason).filter(CloseReason.close_reason_id == reason_id).first()
    if not obj:
        raise HTTPException(status_code=404, detail="해지사유를 찾을 수 없습니다.")
    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(obj, field, value)
    db.commit()
    db.refresh(obj)
    return obj


# ── 부가상품 (F-07-03) ──────────────────────────────────────────
@router.get("/addons", response_model=list[AddonMasterOut])
def list_addons(db: Session = Depends(get_db)):
    return db.query(AddonMaster).order_by(AddonMaster.sort_order).all()


@router.post("/addons", response_model=AddonMasterOut, status_code=201)
def create_addon(body: AddonMasterCreate, db: Session = Depends(get_db)):
    obj = AddonMaster(**body.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


# ── 대리점 (F-07-04) ──────────────────────────────────────────
@router.get("/agencies", response_model=list[AgencyOut])
def list_agencies(db: Session = Depends(get_db)):
    return db.query(Agency).filter(Agency.is_active == True).order_by(Agency.agency_name).all()


@router.post("/agencies", response_model=AgencyOut, status_code=201)
def create_agency(body: AgencyCreate, db: Session = Depends(get_db)):
    if db.query(Agency).filter(Agency.agency_name == body.agency_name).first():
        raise HTTPException(status_code=409, detail="이미 존재하는 대리점명입니다.")
    obj = Agency(**body.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.put("/agencies/{agency_id}", response_model=AgencyOut)
def update_agency(agency_id: int, body: AgencyUpdate, db: Session = Depends(get_db)):
    obj = db.query(Agency).filter(Agency.agency_id == agency_id).first()
    if not obj:
        raise HTTPException(status_code=404, detail="대리점을 찾을 수 없습니다.")
    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(obj, field, value)
    db.commit()
    db.refresh(obj)
    return obj


# ── 담당자 (F-07-05) ──────────────────────────────────────────
@router.get("/contacts", response_model=list[ContactOut])
def list_contacts(role: str = None, db: Session = Depends(get_db)):
    query = db.query(Contact).filter(Contact.is_active == True)
    if role:
        query = query.filter(Contact.role == role)
    return query.order_by(Contact.name).all()


@router.post("/contacts", response_model=ContactOut, status_code=201)
def create_contact(body: ContactCreate, db: Session = Depends(get_db)):
    obj = Contact(**body.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.put("/contacts/{contact_id}", response_model=ContactOut)
def update_contact(contact_id: int, body: ContactUpdate, db: Session = Depends(get_db)):
    obj = db.query(Contact).filter(Contact.contact_id == contact_id).first()
    if not obj:
        raise HTTPException(status_code=404, detail="담당자를 찾을 수 없습니다.")
    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(obj, field, value)
    db.commit()
    db.refresh(obj)
    return obj


# ── PBX세트 (F-07-06) ──────────────────────────────────────────
@router.get("/pbx-sets")
def list_pbx_sets(db: Session = Depends(get_db)):
    from sqlalchemy import func, and_
    from app.models import Line

    rows = (
        db.query(
            PBXSet,
            func.count(Line.line_id).label("used_count"),
        )
        .outerjoin(Line, and_(Line.pbx_set_id == PBXSet.pbx_set_id, Line.is_closed == False))
        .group_by(PBXSet.pbx_set_id)
        .order_by(PBXSet.set_name)
        .all()
    )
    return [
        {
            **{c.name: getattr(r.PBXSet, c.name) for c in PBXSet.__table__.columns},
            "used_count": r.used_count,
            "usage_rate": round(r.used_count / r.PBXSet.capacity * 100, 1)
            if r.PBXSet.capacity > 0
            else 0,
        }
        for r in rows
    ]


@router.post("/pbx-sets", status_code=201)
def create_pbx_set(body: PBXSetCreate, db: Session = Depends(get_db)):
    if db.query(PBXSet).filter(PBXSet.set_name == body.set_name).first():
        raise HTTPException(status_code=409, detail="이미 존재하는 PBX세트명입니다.")
    data = body.model_dump()
    # NumberRange 리스트를 dict 리스트로 변환 (JSON 저장)
    data["number_ranges"] = [r.model_dump() for r in body.number_ranges]
    obj = PBXSet(**data)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return {"pbx_set_id": obj.pbx_set_id, "message": "PBX세트가 등록되었습니다."}


@router.put("/pbx-sets/{pbx_set_id}")
def update_pbx_set(pbx_set_id: int, body: PBXSetUpdate, db: Session = Depends(get_db)):
    obj = db.query(PBXSet).filter(PBXSet.pbx_set_id == pbx_set_id).first()
    if not obj:
        raise HTTPException(status_code=404, detail="PBX세트를 찾을 수 없습니다.")
    data = body.model_dump(exclude_unset=True)
    if "number_ranges" in data and data["number_ranges"] is not None:
        data["number_ranges"] = [r.model_dump() for r in body.number_ranges]
    for field, value in data.items():
        setattr(obj, field, value)
    db.commit()
    db.refresh(obj)
    return {"message": "PBX세트가 수정되었습니다."}
