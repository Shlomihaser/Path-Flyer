from services.db import init_db
from jobs.ingest_airports import ingest_airports

if __name__ == "__main__":
    init_db()
    ingest_airports()