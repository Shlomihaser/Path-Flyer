from typing import Optional

from pydantic import BaseModel, field_validator


class Airport(BaseModel):
    """Pydantic schema for airport validation."""
    
    ident: str
    name: str
    type: str
    latitude: float
    longitude: float
    iso_country: str
    municipality: Optional[str] = None
    iata_code: str
    source: str
    
    @field_validator('latitude')
    @classmethod
    def validate_latitude(cls, v):
        if not (-90 <= v <= 90):
            raise ValueError('Latitude must be between -90 and 90')
        return v

    @field_validator('longitude')
    @classmethod
    def validate_longitude(cls, v):
        if not (-180 <= v <= 180):
            raise ValueError('Longitude must be between -180 and 180')
        return v
