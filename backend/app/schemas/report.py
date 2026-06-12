from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class MonthlyReportCreate(BaseModel):
    report_month: str   # YYYY-MM
    product_line: str   # Lite / Pro
    memo_new: Optional[str] = None
    memo_add: Optional[str] = None
    memo_close: Optional[str] = None
    memo_educated: Optional[str] = None


class MonthlyReportOut(BaseModel):
    report_id: int
    report_month: str
    product_line: str
    memo_new: Optional[str]
    memo_add: Optional[str]
    memo_close: Optional[str]
    memo_educated: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
