from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class LineOut(BaseModel):
    line_id: int
    customer_id: int
    subscription_task_id: Optional[int]
    pbx_set_id: Optional[int]
    phone_number: str
    trunk_no: Optional[str]
    billing_account: Optional[str]
    setup_date: Optional[datetime]
    close_date: Optional[datetime]
    is_closed: bool
    lg_charge: Optional[int]
    commission_rate: Optional[int]
    actual_commission: Optional[int]
    normal_charge: Optional[int]
    billing_start_month: Optional[str]
    close_charge_apply_date: Optional[datetime]
    charge_applied: bool
    addon_recording: bool
    addon_ivr: bool
    addon_counsel_app: bool
    addon_ipt: bool
    addon_talk_counsel: bool
    addon_ars_simple: bool
    addon_pg: bool
    addon_cafe24: bool
    addon_shoplinker: bool
    addon_acs: bool
    memo: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ExtensionSearchResult(BaseModel):
    input_number: str
    normalized: str
    matched: bool
    set_name: Optional[str] = None
    product_line: Optional[str] = None
    trunk_no: Optional[str] = None
    pbx: Optional[str] = None
    server: Optional[str] = None
    set_no: Optional[str] = None
    spec: Optional[str] = None
    rack_no: Optional[str] = None
    matched_range: Optional[str] = None
