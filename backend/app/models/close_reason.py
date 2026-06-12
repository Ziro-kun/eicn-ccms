from sqlalchemy import Column, Integer, String, Boolean, DateTime
from datetime import datetime
from app.database import Base


class CloseReason(Base):
    __tablename__ = "close_reason"

    close_reason_id = Column(Integer, primary_key=True, index=True)
    reason_name = Column(String(100), nullable=False, unique=True, index=True)
    product_line = Column(String(10))  # Lite / Pro / 공통
    is_active = Column(Boolean, default=True)
    sort_order = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
