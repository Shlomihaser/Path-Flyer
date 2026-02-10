from typing import Iterator, Type
import re

import pandas as pd
import requests
from bs4 import BeautifulSoup

from models.airline import Airline
from schemas.airline import Airline as AirlineSchema
from sources.base import DataSource
from config.logging import logger
from services.iata import search_iata_code
import time


class AVCodesAirlinesSource(DataSource):
    """AVCodes airline data source adapter (scrapes by country)."""
    
    name = "avcodes"
    entity = "airlines"
    search_url = "https://www.avcodes.co.uk/airlcodesearch.asp"
    result_url = "https://www.avcodes.co.uk/airlcoderes.asp"
    chunk_size = 500
    conflict_columns = ['icao_code']

    def _get_countries(self, session: requests.Session) -> list[str]:
        """Get list of countries from the search form."""
        response = session.get(self.search_url, timeout=30)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        country_select = soup.find('select', {'name': 'country'})
        if not country_select:
            return []
        
        countries = []
        for option in country_select.find_all('option'):
            value = option.get('value')
            if value and value != 'None':
                countries.append(value)
        
        return countries

    def _parse_results(self, html: str, country: str) -> list[dict]:
        """Parse airline data from results HTML."""
        soup = BeautifulSoup(html, 'html.parser')
        airlines = []
        
        # Each <main class="form-result"> contains one airline
        mains = soup.find_all('main', class_='form-result')
        
        for main in mains:
            # Check if it's current data (not historical)
            warning = main.find('p', class_='text-warning')
            if not warning or 'Current' not in warning.get_text():
                continue
            
            # Find the table
            table = main.find('table')
            if not table:
                continue
            
            rows = table.find_all('tr')
            if len(rows) < 4:
                continue
            
            # Row 0: airline name
            name = rows[0].find('td').get_text(strip=True) if rows[0].find('td') else None
            
            # Row 3: IATA, ICAO, Callsign
            iata = icao = None
            cells = rows[3].find_all('td')
            
            for cell in cells:
                text = cell.get_text(separator=' ').strip()
                if 'IATA Code:' in text:
                    parts = text.split('IATA Code:')
                    if len(parts) > 1 and parts[1].strip():
                        iata = parts[1].strip().split()[0]
                if 'ICAO Code:' in text:
                    parts = text.split('ICAO Code:')
                    if len(parts) > 1 and parts[1].strip():
                        icao = parts[1].strip().split()[0]
            
            if iata:
                # Validate against official IATA database
                logger.debug(f"Validating IATA code {iata} for airline '{name}'...")
                iata_results = search_iata_code(iata)
                time.sleep(0.5)  # Rate limit
                
                if iata_results:
                    # TRUST IATA: Overwrite our scraped data with official IATA data
                    # Use the first result (or best match if multiple logic needed, but for now first)
                    best_match = iata_results[0]
                    name = best_match['company']
                    country = best_match['country']
                    iata = best_match['iata_code']
                    # We might get a different ICAO from IATA search, let's use it if available
                    if best_match.get('icao_code'):
                        icao = best_match['icao_code']
                    
                    logger.debug(f"Verified IATA: {name} ({iata}) - {country}")
                    
                    # Only adding if IATA verification succeeded
                    airlines.append({
                        'name': name,
                        'iata_code': iata,
                        'icao_code': icao,
                        'country': country,
                        'source': self.name
                    })
                else:
                    logger.info(f"IATA code {iata} not found in official registry. Skipping airline.")
            else:
                # Skip airlines without IATA code entirely
                continue
        
        return airlines

    def fetch(self) -> Iterator[pd.DataFrame]:
        session = requests.Session()
        session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        
        # Get countries list (this also sets cookies)
        countries = self._get_countries(session)
        logger.info(f"AVCodes: Found {len(countries)} countries")
        
        all_data = []
        for i, country in enumerate(countries):
            logger.info(f"AVCodes: Processing country {i+1}/{len(countries)}: {country}")
            
            try:
                response = session.post(
                    self.result_url,
                    data={'country': country},
                    timeout=30
                )
                response.raise_for_status()
                
                airlines = self._parse_results(response.text, country)
                all_data.extend(airlines)
                
            except Exception as e:
                logger.debug(f"Failed to fetch {country}: {e}")
                continue
        
        logger.info(f"AVCodes: Collected {len(all_data)} airlines")
        
        if all_data:
            df = pd.DataFrame(all_data)
            for i in range(0, len(df), self.chunk_size):
                yield df.iloc[i:i + self.chunk_size]

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        return df[['name', 'iata_code', 'icao_code', 'country', 'source']]

    def get_schema(self) -> Type:
        return AirlineSchema

    def get_model(self) -> Type:
        return Airline
