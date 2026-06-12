from sqlalchemy import Column, Integer, ForeignKey, DateTime, Enum, Date
from sqlalchemy.orm import relationship
from datetime import datetime, date
import enum
from app.database import Base


class ContactRoleEnum(str, enum.Enum):
    EICN_SALES = "EICN영업"
    LG_SALES = "LG영업"
    CUSTOMER = "고객사담당"


class CustomerContactHistory(Base):
    __tablename__ = "customer_contact_history"

    history_id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customer.customer_id"), nullable=False, index=True)
    contact_id = Column(Integer, ForeignKey("contact.contact_id"), nullable=False)
    role = Column(Enum(ContactRoleEnum), nullable=False)
    started_at = Column(Date, default=date.today, nullable=False)
    ended_at = Column(Date)  # NULL = 현재 담당자
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    customer = relationship("Customer", back_populates="contact_histories")
    contact = relationship("Contact", back_populates="contact_histories")
