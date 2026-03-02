import time
import json
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import OperationalError
from config.logging import logger
from models.airline import Airline


def upsert_batch(session, batch: list[dict]) -> tuple[int, int]:
    """
    Bulk upsert a batch of airline dicts.
    On conflict (same iata_code + icao_code), update name, country, and other fields.
    Returns (inserted_count, updated_count).
    """
    stmt = insert(Airline).values(batch)

    stmt = stmt.on_conflict_do_update(
        constraint='uq_airline_codes',
        set_={
            'name': stmt.excluded.name,
            'country': stmt.excluded.country,
            'is_active': stmt.excluded.is_active,
            'last_updated': stmt.excluded.last_updated,
        }
    )

    try:
        try:
            result = session.execute(stmt)
            session.flush()
        except OperationalError as e:
            logger.warning(f"Database operational error: {e}. Retrying once...")
            session.rollback()
            time.sleep(1)
            result = session.execute(stmt)
            session.flush()

        return result.rowcount, 0

    except Exception as e:
        logger.error(f"Failed to upsert batch of {len(batch)} items: {e}")
        # Build a safe string representation of the batch for logging
        try:
            import json
            # Convert datetime objects to string for JSON serialization
            safe_batch = json.dumps(batch, default=str, indent=2)
            logger.error(f"Failed Batch Content:\n{safe_batch}")
        except Exception:
            logger.error(f"Could not serialize failed batch. Raw: {batch}")
        raise e
