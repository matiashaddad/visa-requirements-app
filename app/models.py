from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime
from .database import Base

class VisaQuery(Base):
    __tablename__ = "visa_queries"

    id = Column(Integer, primary_key=True, index=True)
    passport_country = Column(String, index=True)
    destination_country = Column(String, index=True)
    purpose = Column(String, index=True)
    result_status = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
