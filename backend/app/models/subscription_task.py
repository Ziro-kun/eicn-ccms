from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, Enum, Date
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.database import Base


class TaskTypeEnum(str, enum.Enum):
    SETUP = "개통"
    ADD = "추가"
    CLOSE = "해지"


class ContractPeriodEnum(str, enum.Enum):
    NONE = "무약정"
    ONE_YEAR = "1년"
    TWO_YEAR = "2년"
    THREE_YEAR = "3년"


class ProductLineEnum(str, enum.Enum):
    LITE = "Lite"
    PRO = "Pro"


class SubscriptionTask(Base):
    __tablename__ = "subscription_task"

    task_id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customer.customer_id"), nullable=False, index=True)
    task_type = Column(Enum(TaskTypeEnum), nullable=False, index=True)
    product_category_id = Column(
        Integer, ForeignKey("product_category.product_category_id"), nullable=False
    )
    product_line = Column(Enum(ProductLineEnum), nullable=False)
    contract_period = Column(Enum(ContractPeriodEnum))
    line_count = Column(Integer, nullable=False)
    agency_id = Column(Integer, ForeignKey("agency.agency_id"))
    close_reason_id = Column(Integer, ForeignKey("close_reason.close_reason_id"))
    task_date = Column(Date, nullable=False, index=True)
    education_date = Column(Date)  # 상품완료 교육날짜
    sales_rep = Column(String(100))  # EICN 영업담당자명 (표시용)
    ops_processed = Column(Boolean, default=False, index=True)
    memo = Column(Text)

    # 영업 활동 boolean
    visited_proposal = Column(Boolean, default=False)   # 제안방문
    visited_education = Column(Boolean, default=False)  # 교육방문
    visited_action = Column(Boolean, default=False)     # 조치방문
    api_yn = Column(Boolean, default=False)
    bot_yn = Column(Boolean, default=False)  # Pro 전용

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    customer = relationship("Customer", back_populates="subscription_tasks")
    product_category = relationship("ProductCategory")
    agency = relationship("Agency")
    close_reason = relationship("CloseReason")
    lines = relationship("Line", back_populates="subscription_task")
