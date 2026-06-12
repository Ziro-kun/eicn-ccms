from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy import func, and_
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Line, PBXSet, Customer
from app.schemas.line import LineOut, ExtensionSearchResult

router = APIRouter(prefix="/api/lines", tags=["회선 관리"])


@router.get("/extension-search")
def search_extension(number: str = Query(..., description="070 내선번호 (하이픈 유무 무관)"),
                     db: Session = Depends(get_db)):
    """내선번호 조회 (F-04-03): PBX세트 number_ranges JSON 매칭."""
    # 정규화: 하이픈·공백 제거, 숫자만 추출
    normalized = "".join(c for c in number if c.isdigit())
    # 070 접두사 제거하여 로컬번호만 추출
    local = normalized.lstrip("070").lstrip("0") if normalized.startswith("070") else normalized

    pbx_sets = db.query(PBXSet).filter(PBXSet.is_active == True).all()

    for pbx in pbx_sets:
        for rng in (pbx.number_ranges or []):
            prefix = str(rng.get("prefix", ""))
            start = int(rng.get("start", 0))
            end = int(rng.get("end", 0))
            full_start = prefix + str(start)
            full_end = prefix + str(end)

            target = prefix + local if not normalized.startswith(prefix) else normalized
            if full_start <= target <= full_end:
                return ExtensionSearchResult(
                    input_number=number,
                    normalized=normalized,
                    matched=True,
                    set_name=pbx.set_name,
                    product_line=pbx.product_line,
                    trunk_no=pbx.trunk_no,
                    pbx=pbx.pbx,
                    server=pbx.server,
                    set_no=pbx.set_no,
                    spec=pbx.spec,
                    rack_no=pbx.rack_no,
                    matched_range=f"{prefix}{start}~{prefix}{end}",
                )

    return ExtensionSearchResult(
        input_number=number,
        normalized=normalized,
        matched=False,
    )


@router.get("/pbx-usage")
def get_pbx_usage(db: Session = Depends(get_db)):
    """PBX세트 현황 집계 (F-04-02)."""
    rows = (
        db.query(
            PBXSet.pbx_set_id,
            PBXSet.set_name,
            PBXSet.product_line,
            PBXSet.capacity,
            PBXSet.trunk_no,
            PBXSet.pbx,
            PBXSet.server,
            PBXSet.number_ranges,
            func.count(Line.line_id).label("used_count"),
        )
        .outerjoin(Line, and_(Line.pbx_set_id == PBXSet.pbx_set_id, Line.is_closed == False))
        .filter(PBXSet.is_active == True)
        .group_by(
            PBXSet.pbx_set_id,
            PBXSet.set_name,
            PBXSet.product_line,
            PBXSet.capacity,
            PBXSet.trunk_no,
            PBXSet.pbx,
            PBXSet.server,
            PBXSet.number_ranges,
        )
        .all()
    )

    return {
        "pbx_sets": [
            {
                "pbx_set_id": r.pbx_set_id,
                "set_name": r.set_name,
                "product_line": r.product_line,
                "capacity": r.capacity,
                "trunk_no": r.trunk_no,
                "pbx": r.pbx,
                "server": r.server,
                "number_ranges": r.number_ranges,
                "used_count": r.used_count,
                "usage_rate": round(r.used_count / r.capacity * 100, 1) if r.capacity > 0 else 0,
            }
            for r in rows
        ]
    }


@router.get("/")
def list_lines(
    pbx_set_id: int = Query(None),
    is_closed: bool = Query(None),
    keyword: str = Query(None),
    db: Session = Depends(get_db),
):
    """회선 목록 조회 (F-04-01)."""
    query = (
        db.query(
            Line.line_id,
            Line.phone_number,
            Line.is_closed,
            Line.setup_date,
            Line.close_date,
            Line.pbx_set_id,
            Customer.customer_id,
            Customer.company_name,
        )
        .join(Customer, Customer.customer_id == Line.customer_id)
    )

    if pbx_set_id is not None:
        query = query.filter(Line.pbx_set_id == pbx_set_id)
    if is_closed is not None:
        query = query.filter(Line.is_closed == is_closed)
    if keyword:
        query = query.filter(
            (Line.phone_number.ilike(f"%{keyword}%"))
            | (Customer.company_name.ilike(f"%{keyword}%"))
        )

    rows = query.order_by(Line.phone_number.asc()).all()
    return {
        "count": len(rows),
        "lines": [
            {
                "line_id": r.line_id,
                "phone_number": r.phone_number,
                "is_closed": r.is_closed,
                "setup_date": r.setup_date.isoformat() if r.setup_date else None,
                "close_date": r.close_date.isoformat() if r.close_date else None,
                "pbx_set_id": r.pbx_set_id,
                "customer_id": r.customer_id,
                "company_name": r.company_name,
            }
            for r in rows
        ],
    }


@router.get("/{line_id}")
def get_line(line_id: int, db: Session = Depends(get_db)):
    """회선 상세 조회 (F-04-02)."""
    line = (
        db.query(Line)
        .filter(Line.line_id == line_id)
        .first()
    )
    if not line:
        raise HTTPException(status_code=404, detail="회선을 찾을 수 없습니다.")
    return line
