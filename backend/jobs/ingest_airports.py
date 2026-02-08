from config.settings import settings
from config.logging import logger

from services.csv_fetcher import fetch_csv_in_chunks
    
def ingest_airports():
    logger.info("Starting Airports Ingestion Job...")
    
    total_processed = 0
    
    csv_stream = fetch_csv_in_chunks(settings.AIRPORTS_CSV_URL, chunk_size=50000)
    
    for i, chunk_df in enumerate(csv_stream):
        # In the future:
        # 1. Clean data: chunk_df = clean_data(chunk_df)
        # 2. Save data: db.save(chunk_df)
        
        row_count = len(chunk_df)
        total_processed += row_count
        logger.info(f"Processed chunk {i+1} with {row_count} rows. Total: {total_processed}")

    logger.info(f"Job Complete. Total airports processed: {total_processed}")
