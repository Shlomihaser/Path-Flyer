from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field


class Airline(BaseModel):
    """Pydantic schema for airline validation."""
    
    name: str
    iata_code: Optional[str] = None
    icao_code: Optional[str] = None
    country: Optional[str] = None
    source: str
    logo_url: Optional[str] = None
    site_url: Optional[str] = None
    is_active: bool = True
    last_updated: datetime = Field(default_factory=datetime.utcnow)
