from typing import Iterator, Type

import pandas as pd

from models.airport import Airport
from schemas.airport import Airport as AirportSchema
from schemas.settings import settings
from sources.base import DataSource


class OurAirportsSource(DataSource):
    """OurAirports.com data source adapter."""
    
    name = "ourairports"
    entity = "airports"
    url = settings.AIRPORTS_CSV_URL
    chunk_size = 5000
    
    def fetch(self) -> Iterator[pd.DataFrame]:
        return pd.read_csv(self.url, chunksize=self.chunk_size)
    
    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.astype(object).where(pd.notnull(df), None)
        
        df = df.rename(columns={
            'latitude_deg': 'latitude',
            'longitude_deg': 'longitude',
        })
        
        df = df[df['iata_code'].notna()]
        df['source'] = self.name
        
        return df
    
    def get_schema(self) -> Type:
        return AirportSchema
    
    def get_model(self) -> Type:
        return Airport
