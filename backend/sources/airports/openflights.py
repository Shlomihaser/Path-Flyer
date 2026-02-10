from typing import Iterator, Type

import pandas as pd

from models.airport import Airport
from schemas.airport import Airport as AirportSchema
from schemas.settings import settings
from sources.base import DataSource

COLUMNS = [
    'airport_id', 'name', 'municipality', 'country', 'iata_code', 'ident',
    'latitude', 'longitude', 'altitude', 'timezone_offset', 'dst',
    'timezone', 'type', 'csv_source'
]


class OpenFlightsSource(DataSource):
    """OpenFlights.org data source adapter."""
    
    name = "openflights"
    entity = "airports"
    url = settings.OPENFLIGHTS_CSV_URL
    chunk_size = 5000

    def fetch(self) -> Iterator[pd.DataFrame]:
        return pd.read_csv(
            self.url,
            names=COLUMNS,
            chunksize=self.chunk_size,
            na_values=['\\N', '']
        )

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.astype(object).where(pd.notnull(df), None)
        
        df = df[df['iata_code'].notna() & df['ident'].notna()]
        
        df['iso_country'] = df['country']
        # TODO: Map country names to ISO codes using pycountry library
        # OpenFlights uses full names ("Germany") while OurAirports uses ISO ("DE")
        df['type'] = df['type'].fillna('airport')
        df['source'] = self.name
        
        return df[['ident', 'name', 'type', 'latitude', 'longitude', 'iso_country', 'municipality', 'iata_code', 'source']]

    def get_schema(self) -> Type:
        return AirportSchema

    def get_model(self) -> Type:
        return Airport
