import itertools
import string
import time
import requests
from datetime import datetime
from bs4 import BeautifulSoup
from typing import Dict, List
from config.logging import logger


IATA_URL = "https://www.iata.org/en/publications/directories/code-search/?airline.search="

def search_iata_code(code: str) -> List[Dict[str, str]]:
    """
    Search IATA code against official IATA database.
    """
    url = f"{IATA_URL}{code}"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }

    max_retries = 2
    for attempt in range(max_retries + 1):
        try:
            response = requests.get(url, headers=headers, timeout=30)
    
            if response.status_code == 404:
                return [] 
            if response.status_code in (403, 429):
                raise requests.exceptions.HTTPError(f"Critical Access Error {response.status_code}: {response.reason}")
            
            response.raise_for_status() 

            try:
                soup = BeautifulSoup(response.text, 'html.parser')
                results = []
                tables = soup.find_all('table', class_='datatable')
                
                for table in tables:
                    rows = table.find_all('tr')[1:]
                    for row in rows:
                        cells = row.find_all('td')
                            
                        if len(cells) < 3:
                            continue
                            
                        company = cells[0].get_text(strip=True)
                        country = cells[1].get_text(strip=True)
                        iata = cells[2].get_text(strip=True)

                        if not iata:
                            continue

                        results.append({
                            'company': company,
                            'country': country,
                            'iata_code': iata,
                            'icao_code': None,
                            'logo_url': None,
                            'site_url': None,
                            'is_active': True,
                            'last_updated': datetime.utcnow()
                        })
                return results

            except (AttributeError, IndexError) as parse_err:
                logger.critical(f"Scraper Layout Layout Mismatch for code {code}: {parse_err}")
                raise parse_err

        except (requests.exceptions.ConnectionError, requests.exceptions.Timeout, requests.exceptions.ChunkedEncodingError) as e:
            if attempt < max_retries:
                time.sleep(2 * (attempt + 1)) 
                continue
            else:
                logger.error(f"Network error scraping {code} after {max_retries} retries: {e}")
                return [] 
        except requests.exceptions.HTTPError as e:
            if response.status_code >= 500:
                if attempt < max_retries:
                    time.sleep(2 * (attempt + 1))
                    continue
            logger.error(f"HTTP Error scraping {code}: {e}")
            raise e 

    return []
