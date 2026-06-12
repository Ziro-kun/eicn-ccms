from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class CustomerCreate(BaseModel):
    company_name: str
    company_id: str
    industry: Optional[str] = None
    product_line: str  # Lite / Pro
    data_path: Optional[str] = None
    eicn_contact_id: Optional[int] = None
    lgu_contact_id: Optional[int] = None
    customer_contact_id: Optional[int] = None


class CustomerUpdate(BaseModel):
    company_name: Optional[str] = None
    industry: Optional[str] = None
    product_line: Optional[str] = None
    data_path: Optional[str] = None


class CustomerOut(BaseModel):
    customer_id: int
    company_name: str
    company_id: str
    industry: Optional[str]
    product_line: str
    data_path: Optional[str]
    data_deleted: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CustomerListItem(BaseModel):
    customer_id: int
    company_name: str
    company_id: str
    industry: Optional[str]
    product_line: str
    data_deleted: bool
    active_lines: int = 0
    created_at: datetime

    class Config:
        from_attributes = True
