from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum
from datetime import datetime
import enum
from app.database import Base


class AgencyTypeEnum(str, enum.Enum):
    AGENCY = "대리점"
    LG = "LG"
    DIRECT = "자체"


class Agency(Base):
    __tablename__ = "agency"

    agency_id = Column(Integer, primary_key=True, index=True)
    agency_name = Column(String(100), nullable=False, unique=True, index=True)
    agency_type = Column(Enum(AgencyTypeEnum), default=AgencyTypeEnum.AGENCY)
    contact = Column(String(100))  # 담당자명
    phone = Column(String(20))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
