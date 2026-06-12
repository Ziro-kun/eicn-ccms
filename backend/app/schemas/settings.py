from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime


# 상품구분
class ProductCategoryCreate(BaseModel):
    category_name: str
    product_line: str  # Lite / Pro
    is_active: bool = True


class ProductCategoryUpdate(BaseModel):
    category_name: Optional[str] = None
    product_line: Optional[str] = None
    is_active: Optional[bool] = None


class ProductCategoryOut(BaseModel):
    product_category_id: int
    category_name: str
    product_line: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# 해지사유
class CloseReasonCreate(BaseModel):
    reason_name: str
    product_line: Optional[str] = None  # Lite / Pro / 공통
    is_active: bool = True
    sort_order: int = 0


class CloseReasonUpdate(BaseModel):
    reason_name: Optional[str] = None
    product_line: Optional[str] = None
    is_active: Optional[bool] = None
    sort_order: Optional[int] = None


class CloseReasonOut(BaseModel):
    close_reason_id: int
    reason_name: str
    product_line: Optional[str]
    is_active: bool
    sort_order: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# 대리점
class AgencyCreate(BaseModel):
    agency_name: str
    agency_type: str = "대리점"  # 대리점 / LG / 자체
    contact: Optional[str] = None
    phone: Optional[str] = None
    is_active: bool = True


class AgencyUpdate(BaseModel):
    agency_name: Optional[str] = None
    agency_type: Optional[str] = None
    contact: Optional[str] = None
    phone: Optional[str] = None
    is_active: Optional[bool] = None


class AgencyOut(BaseModel):
    agency_id: int
    agency_name: str
    agency_type: str
    contact: Optional[str]
    phone: Optional[str]
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# 부가상품
class AddonMasterCreate(BaseModel):
    addon_name: str
    product_line: Optional[str] = None  # Lite / Pro / 공통
    col_name: Optional[str] = None
    is_active: bool = True
    sort_order: int = 0


class AddonMasterOut(BaseModel):
    addon_id: int
    addon_name: str
    product_line: Optional[str]
    col_name: Optional[str]
    is_active: bool
    sort_order: int

    class Config:
        from_attributes = True


# PBX세트
class NumberRange(BaseModel):
    prefix: str
    start: int
    end: int


class PBXSetCreate(BaseModel):
    set_name: str
    product_line: str  # Lite / Pro
    capacity: int
    trunk_no: Optional[str] = None
    pbx: Optional[str] = None
    server: Optional[str] = None
    set_no: Optional[str] = None
    spec: Optional[str] = None
    rack_no: Optional[str] = None
    number_ranges: list[NumberRange]
    is_active: bool = True


class PBXSetUpdate(BaseModel):
    capacity: Optional[int] = None
    trunk_no: Optional[str] = None
    pbx: Optional[str] = None
    server: Optional[str] = None
    set_no: Optional[str] = None
    spec: Optional[str] = None
    rack_no: Optional[str] = None
    number_ranges: Optional[list[NumberRange]] = None
    is_active: Optional[bool] = None


class PBXSetOut(BaseModel):
    pbx_set_id: int
    set_name: str
    product_line: str
    capacity: int
    trunk_no: Optional[str]
    pbx: Optional[str]
    server: Optional[str]
    set_no: Optional[str]
    spec: Optional[str]
    rack_no: Optional[str]
    number_ranges: Any
    is_active: bool
    used_count: int = 0
    usage_rate: float = 0.0

    class Config:
        from_attributes = True
