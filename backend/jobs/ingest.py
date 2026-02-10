from sqlalchemy.dialects.postgresql import insert

from config.logging import logger
from services.db import get_session
from sources.registry import SOURCES


def run_ingestion() -> None:
    """Run ingestion pipeline for all registered sources."""
    
    logger.info("Starting Data Ingestion Pipeline...")
    
    with get_session() as db:
        for source in SOURCES:
            logger.info(f"Processing source: {source.name} ({source.entity})")
            
            Model = source.get_model()
            Schema = source.get_schema()
            
            total_saved = 0
            
            for i, chunk_df in enumerate(source.fetch()):
                chunk_df = source.transform(chunk_df)
                
                batch_data = []
                
                for _, row in chunk_df.iterrows():
                    try:
                        validated = Schema(**row.to_dict())
                        batch_data.append(validated.model_dump())
                    except Exception as e:
                        logger.debug(f"Validation failed for row: {e}")
                
                if batch_data:
                    try:
                        stmt = insert(Model).values(batch_data)
                        stmt = stmt.on_conflict_do_nothing(index_elements=source.conflict_columns)
                        result = db.execute(stmt)
                        db.commit()
                        total_saved += result.rowcount
                    except Exception as e:
                        logger.error(f"Failed to save batch: {e}")
                        db.rollback()
                
                logger.info(f"Chunk {i+1}: Processed {len(batch_data)} {source.entity}.")
            
            logger.info(f"Completed {source.name}: {total_saved} new {source.entity} inserted.")
    
    logger.info("Data Ingestion Pipeline Complete.")
