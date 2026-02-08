import pandas as pd
import urllib.error
from typing import Iterator

from config.logging import logger

def fetch_csv_in_chunks(url: str, chunk_size: int = 10000) -> Iterator[pd.DataFrame]:
    logger.info(f"Streaming CSV data from: {url}")
    
    try:
        with pd.read_csv(url, chunksize=chunk_size) as reader:
            for i, chunk in enumerate(reader):
                logger.debug(f"Yielding chunk {i} with {len(chunk)} rows")
                yield chunk
                
        logger.info(f"Finished streaming all chunks from {url}")
        
    except urllib.error.URLError as e:
        logger.error(f"Network error - Could not reach URL: {e}")
    except pd.errors.EmptyDataError:
        logger.error(f"The downloaded CSV file from {url} is empty!")
    except pd.errors.ParserError as e:
        logger.error(f"Failed to parse CSV data from {url}: {e}")
    except Exception as e:
        logger.error(f"Unexpected error fetching CSV: {e}")
