from pydantic import BaseModel, field_validator
from typing import Optional
from datetime import date, datetime


class TaskCreate(BaseModel):
    customer_id: int
    task_type: str               # 개통 / 추가 / 해지
    product_category_id: int
    product_line: str            # Lite / Pro
    contract_period: Optional[str] = None
    line_count: int
    agency_id: Optional[int] = None
    close_reason_id: Optional[int] = None
    task_date: date
    education_date: Optional[date] = None
    sales_rep: Optional[str] = None
    ops_processed: bool = False
    memo: Optional[str] = None
    visited_proposal: bool = False
    visited_education: bool = False
    visited_action: bool = False
    api_yn: bool = False
    bot_yn: bool = False
    # 담당자 변경 정보 (Step 4)
    eicn_contact_id: Optional[int] = None
    lgu_contact_id: Optional[int] = None
    customer_contact_id: Optional[int] = None

    @field_validator("line_count")
    @classmethod
    def line_count_positive(cls, v: int) -> int:
        if v <= 0:
            raise ValueError("line_count must be greater than 0")
        return v

    @field_validator("close_reason_id")
    @classmethod
    def close_reason_required_for_close(cls, v, info):
        if info.data.get("task_type") == "해지" and v is None:
            raise ValueError("close_reason_id is required for 해지 task")
        return v


class TaskUpdate(BaseModel):
    product_category_id: Optional[int] = None
    product_line: Optional[str] = None
    contract_period: Optional[str] = None
    line_count: Optional[int] = None
    agency_id: Optional[int] = None
    close_reason_id: Optional[int] = None
    task_date: Optional[date] = None
    education_date: Optional[date] = None
    sales_rep: Optional[str] = None
    ops_processed: Optional[bool] = None
    memo: Optional[str] = None
    visited_proposal: Optional[bool] = None
    visited_education: Optional[bool] = None
    visited_action: Optional[bool] = None
    api_yn: Optional[bool] = None
    bot_yn: Optional[bool] = None


class OpsProcessedUpdate(BaseModel):
    ops_processed: bool


class TaskOut(BaseModel):
    task_id: int
    customer_id: int
    task_type: str
    product_category_id: int
    product_line: str
    contract_period: Optional[str]
    line_count: int
    agency_id: Optional[int]
    close_reason_id: Optional[int]
    task_date: date
    education_date: Optional[date]
    sales_rep: Optional[str]
    ops_processed: bool
    memo: Optional[str]
    visited_proposal: bool
    visited_education: bool
    visited_action: bool
    api_yn: bool
    bot_yn: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TaskListItem(BaseModel):
    task_id: int
    customer_id: int
    company_name: Optional[str] = None  # joined
    task_type: str
    product_line: str
    line_count: int
    sales_rep: Optional[str]
    task_date: date
    ops_processed: bool

    class Config:
        from_attributes = True
