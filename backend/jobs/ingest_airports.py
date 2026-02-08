import pandas as pd

from config.logging import logger
from models.settings import settings

from services.csv_fetcher import fetch_csv_in_chunks
from services.db import SessionLocal
from schemas.airport import Airport as AirportSchema
from models.airport import Airport

def ingest_airports():
    logger.info("Starting Airports Ingestion Job...")
    
    db = SessionLocal()
    

    total_processed = 0
    total_saved = 0
    
    csv_stream = fetch_csv_in_chunks(settings.AIRPORTS_CSV_URL, chunk_size=5000)
    
    for i, chunk_df in enumerate(csv_stream):
        chunk_df = chunk_df.astype(object).where(pd.notnull(chunk_df), None)
        
        batch_objects = []
        
        for index, row in chunk_df.iterrows():
            if not row.get('iata_code'):
                continue

            try:
                pydantic_model = AirportSchema(**row.to_dict())
                
                orm_model = Airport(**pydantic_model.model_dump())
                batch_objects.append(orm_model)

            except Exception:
                pass
        
        
        if batch_objects:
            try:
                db.bulk_save_objects(batch_objects)
                db.commit()
                total_saved += len(batch_objects)
            except Exception as e:
                logger.error(f"Failed to save batch: {e}")
                db.rollback()
        
        row_count = len(chunk_df)
        total_processed += row_count
        logger.info(f"Chunk {i+1}: Processed {row_count} rows. Saved {len(batch_objects)} new airports.")

    db.close()
    logger.info(f"Job Complete. Total Valid Airports in DB: {total_saved}")
