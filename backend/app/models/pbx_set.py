from sqlalchemy import Column, Integer, String, Boolean, DateTime, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class PBXSet(Base):
    __tablename__ = "pbx_set"

    pbx_set_id = Column(Integer, primary_key=True, index=True)
    set_name = Column(String(50), unique=True, nullable=False, index=True)
    product_line = Column(String(10), nullable=False)  # Lite / Pro
    capacity = Column(Integer, nullable=False)
    trunk_no = Column(String(50))
    pbx = Column(String(50))
    server = Column(String(100))
    set_no = Column(String(50))
    spec = Column(String(100))
    rack_no = Column(String(50))

    # 번호 대역 JSON: [{"prefix":"5109","start":4000,"end":4999}, ...]
    number_ranges = Column(JSON, nullable=False)

    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    lines = relationship("Line", back_populates="pbx_set")
