
import time
from typing import Iterator, List, Dict, Any
from config.logging import logger
from repositories.airline_repository import upsert_batch
from scrapers.iata import search_iata_code, IATA_URL, IATA_CODES
from sources.base import DataSource
from schemas.airline import Airline
from services.db import get_session


IATA_CODES = [
    f"{c1}{c2}" 
    for c1, c2 in itertools.product(string.ascii_uppercase + string.digits, repeat=2) 
    if not (c1.isdigit() and c2.isdigit())
]

class IataAirlineSource(DataSource[Airline]):
    """
    IATA Official Website Scraper Source.
    Iterates through all 2-char IATA codes and scrapes data.
    """
    name = "iata_official"
    entity = "airlines"
    url = None
    
    REQUEST_DELAY_SECONDS = 0.5

    def extract(self) -> Iterator[List[Dict[str, Any]]]:
        """
        Implementation of Extract.
        Yields raw results (list of dicts) for each IATA code.
        """        
        logger.info(f"Starting IATA code population. Codes to check: {len(IATA_CODES)}")
        
        for i, code in enumerate(IATA_CODES):
            time.sleep(self.REQUEST_DELAY_SECONDS)
            results = search_iata_code(code)
            if results:
                yield results 

    def transform(self, raw_data: List[Dict[str, Any]]) -> List[Airline]:
        """
        Implementation of Transform.
        Cleans data and converts it into strict Airline Pydantic models.
        """
        if not raw_data:
             return []
        
        valid_models = []
        for item in raw_data:
            # Mapping: 'company' -> 'name'. The scraper returns 'company'.
            # We can do minimal cleaning here before Pydantic validation.
            name = item.get('company')
            iata = item.get('iata_code') if item.get('iata_code') else None
            icao = item.get('icao_code')
            country = item.get('country')
            
            # Check if iata is strict requirement? Airline model says Optional but logic suggests we need it.
            # If iata is missing, it might be junk data.
            if not iata:
                    logger.warning(f"Skipping item with missing IATA code: {item}")
                    continue

            # Create the Pydantic model
            # Note: source='iata_official' is our hardcoded source
            airline = Airline(
                name=name,
                iata_code=iata,
                icao_code=icao,
                country=country,
                source=self.name,
                is_active=True
            )
            valid_models.append(airline)
            
        return valid_models

    def load(self, items: List[Airline]) -> None:
        """
        Implementation of Load.
        Takes a list of Airline models and upserts to the database.
        """
        if not items:
            return
            
        # Convert Pydantic models back to dicts for the repository
        # The repository expects a list of dicts for bulk insert
        data_dicts = [item.model_dump() for item in items]

        with get_session() as session:
            upsert_batch(session, data_dicts)
