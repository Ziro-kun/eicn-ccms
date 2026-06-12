from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.database import Base


class ContactRoleEnum(str, enum.Enum):
    EICN_SALES = "EICN영업"
    LG_SALES = "LG영업"
    CUSTOMER = "고객사담당"


class Contact(Base):
    __tablename__ = "contact"

    contact_id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, index=True)
    phone = Column(String(20))
    email = Column(String(100), index=True)
    role = Column(Enum(ContactRoleEnum), nullable=False)
    org_name = Column(String(100))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    contact_histories = relationship(
        "CustomerContactHistory", back_populates="contact", cascade="all, delete-orphan"
    )
