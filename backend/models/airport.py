from sqlalchemy import Column, String, Float, Integer
from services.db import Base

class Airport(Base):
    """
    SQLAlchemy model representing the 'airports' table in Postgres.
    """
    __tablename__ = 'airports'

    id = Column(Integer, primary_key=True, index=True)
    ident = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    type = Column(String, nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    iso_country = Column(String, nullable=False)
    municipality = Column(String, nullable=True)
    iata_code = Column(String, unique=True, index=True, nullable=False) # Important for routing queries
