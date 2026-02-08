from services.db import init_db
from jobs.ingest import run_ingestion

if __name__ == "__main__":
    init_db()
    run_ingestion()