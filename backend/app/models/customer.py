from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.database import Base


class ProductLineEnum(str, enum.Enum):
    LITE = "Lite"
    PRO = "Pro"


class Customer(Base):
    __tablename__ = "customer"

    customer_id = Column(Integer, primary_key=True, index=True)
    company_name = Column(String(255), nullable=False, index=True)
    company_id = Column(String(50), unique=True, nullable=False, index=True)
    industry = Column(String(100))
    product_line = Column(Enum(ProductLineEnum), nullable=False)
    data_path = Column(String(500))
    data_deleted = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    subscription_tasks = relationship(
        "SubscriptionTask", back_populates="customer", cascade="all, delete-orphan"
    )
    lines = relationship("Line", back_populates="customer")
    contact_histories = relationship(
        "CustomerContactHistory", back_populates="customer", cascade="all, delete-orphan"
    )
