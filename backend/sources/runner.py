import time

from config.logging import logger
from sources.base import DataSource

class SourceRunner:
    """
    Runner for executing any DataSource (Scraper, CSV, etc.).
    Handles the details of extraction, transforming, buffering, and loading.
    """
    
    def __init__(self, source: DataSource, batch_size: int = 50, progress_interval: int = 50):
        self.source = source
        self.batch_size = batch_size
        self.progress_interval = progress_interval
        
        self.total_processed = 0
        self.loaded_count = 0
        self.error_count = 0 
        
    def run(self) -> None:
        """
        Execute the ETL pipeline for the source.
        """
        logger.info(f"Starting ETL pipeline for source: {self.source.name}")
        start_time = time.time()
        
        buffer = []
        
        # Step 1: Extracts
        results = self.source.extract()
        
        for result in results:
            self.total_processed += len(result)

            # Step 2: Transform
            models = self.source.transform(result)
            if models:
                buffer.extend(models)

            # Step 3: Load
            if len(buffer) >= self.batch_size:
                self.source.load(buffer)
                self.loaded_count += len(buffer)
                buffer = [] 
            
            if self.total_processed % self.progress_interval == 0:
                logger.info(f"Progress: Extracted {self.total_processed} | Loaded {self.loaded_count}")

        if buffer: # Load remaining items
            self.source.load(buffer)
            self.loaded_count += len(buffer)
            
        end_time = time.time()
        duration = end_time - start_time
        
        logger.info("=" * 60)
        logger.info(f"RUN COMPLETE: {self.source.name}")
        logger.info(f"  Duration: {duration:.2f}s")
        logger.info(f"  Total Extracted: {self.total_processed}")
        logger.info(f"  Total Loaded: {self.loaded_count}")
        logger.info(f"  Errors: {self.error_count}")
        logger.info("=" * 60)
            

