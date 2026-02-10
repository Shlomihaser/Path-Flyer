from datetime import datetime
from sqlalchemy import Column, String, Integer, Boolean, DateTime, UniqueConstraint

from services.db import Base


class Airline(Base):
    """Airlines table."""
    
    __tablename__ = 'airlines'
    __table_args__ = (
        UniqueConstraint('iata_code', 'icao_code', name='uq_airline_codes', postgresql_nulls_not_distinct=True),
    )

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    iata_code = Column(String, index=True, nullable=True)
    icao_code = Column(String, index=True, nullable=True)
    country = Column(String, nullable=True)
    source = Column(String, nullable=False)
    logo_url = Column(String, nullable=True)
    site_url = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
    last_updated = Column(DateTime, default=datetime.utcnow)
