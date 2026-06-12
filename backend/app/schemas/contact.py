from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime, date


class ContactCreate(BaseModel):
    name: str
    phone: Optional[str] = None
    email: Optional[str] = None
    role: str  # EICN영업 / LG영업 / 고객사담당
    org_name: Optional[str] = None
    is_active: bool = True


class ContactUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    org_name: Optional[str] = None
    is_active: Optional[bool] = None


class ContactOut(BaseModel):
    contact_id: int
    name: str
    phone: Optional[str]
    email: Optional[str]
    role: str
    org_name: Optional[str]
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CustomerContactHistoryOut(BaseModel):
    history_id: int
    customer_id: int
    contact_id: int
    role: str
    started_at: date
    ended_at: Optional[date]
    contact_name: Optional[str] = None  # joined

    class Config:
        from_attributes = True
