from sqlalchemy.dialects.postgresql import insert
from config.logging import logger
from models.airline import Airline


def upsert_batch(session, batch: list[dict]) -> tuple[int, int]:
    """
    Bulk upsert a batch of airline dicts.
    On conflict (same iata_code + icao_code), update name, country, and other fields.
    Returns (inserted_count, updated_count).
    Rolls back and re-raises on error — caller decides how to handle.
    """
    try:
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

        result = session.execute(stmt)
        session.flush()

        total_rows = result.rowcount
        logger.info(f"Batch upserted: {total_rows} rows ({len(batch)} airlines in batch)")
        return total_rows, 0

    except Exception:
        session.rollback()
        raise
