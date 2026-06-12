from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Line(Base):
    __tablename__ = "line"

    line_id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customer.customer_id"), nullable=False, index=True)
    subscription_task_id = Column(Integer, ForeignKey("subscription_task.task_id"))
    pbx_set_id = Column(Integer, ForeignKey("pbx_set.pbx_set_id"))
    phone_number = Column(String(20), unique=True, nullable=False, index=True)  # 070번호
    trunk_no = Column(String(50))
    billing_account = Column(String(100))
    setup_date = Column(DateTime)
    close_date = Column(DateTime)
    is_closed = Column(Boolean, default=False, index=True)

    # 청구 정보
    lg_charge = Column(Integer)  # U+청구액
    commission_rate = Column(Integer)  # EICN수수료율
    actual_commission = Column(Integer)  # 실제수수료
    normal_charge = Column(Integer)  # U+정상요금
    billing_start_month = Column(String(7))  # YYYY-MM 최초계산서발행월
    close_charge_apply_date = Column(DateTime)  # 해지과금반영일
    charge_applied = Column(Boolean, default=False)  # 반영여부

    # 부가상품 boolean
    addon_recording = Column(Boolean, default=False)
    addon_ivr = Column(Boolean, default=False)
    addon_counsel_app = Column(Boolean, default=False)
    addon_ipt = Column(Boolean, default=False)
    addon_talk_counsel = Column(Boolean, default=False)
    addon_ars_simple = Column(Boolean, default=False)
    addon_pg = Column(Boolean, default=False)
    addon_cafe24 = Column(Boolean, default=False)
    addon_shoplinker = Column(Boolean, default=False)
    addon_acs = Column(Boolean, default=False)

    memo = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    customer = relationship("Customer", back_populates="lines")
    subscription_task = relationship("SubscriptionTask", back_populates="lines")
    pbx_set = relationship("PBXSet", back_populates="lines")
