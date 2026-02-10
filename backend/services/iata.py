import requests
from datetime import datetime
from bs4 import BeautifulSoup
from typing import Dict

IATA_URL = "https://www.iata.org/en/publications/directories/code-search/?airline.search="

def search_iata_code(code: str) -> list[Dict[str, str]]:
    """
    Search IATA code against official IATA database.
    Returns a list of dictionaries with airline details.
    Dictionary keys: 'company', 'country', 'iata_code', 'icao_code',
                     'logo_url', 'site_url', 'is_active', 'last_updated'.
    Raises on network or parsing errors — caller decides how to handle.
    """
    url = f"{IATA_URL}{code}"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }

    response = requests.get(url, headers=headers, timeout=30)
    response.raise_for_status()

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
