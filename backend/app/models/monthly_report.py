from sqlalchemy import Column, Integer, String, DateTime, Text, UniqueConstraint
from datetime import datetime
from app.database import Base


class MonthlyReport(Base):
    __tablename__ = "monthly_report"

    report_id = Column(Integer, primary_key=True, index=True)
    report_month = Column(String(7), nullable=False)   # YYYY-MM
    product_line = Column(String(10), nullable=False)  # Lite / Pro
    memo_new = Column(Text)
    memo_add = Column(Text)
    memo_close = Column(Text)
    memo_educated = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint("report_month", "product_line", name="uq_monthly_report"),
    )
