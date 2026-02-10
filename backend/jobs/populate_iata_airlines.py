
import string
import itertools
import time
from config.logging import logger
from services.iata import search_iata_code
from services.db import get_session
from repositories.airline_repository import upsert_batch


def generate_iata_codes():
    """Generate all possible 2-character IATA codes (alphanumeric)."""
    chars = string.ascii_uppercase + string.digits
    for c1, c2 in itertools.product(chars, repeat=2):
        yield f"{c1}{c2}"


def populate_airlines():
    codes = list(generate_iata_codes())
    total = len(codes)
    saved_count = 0
    updated_count = 0
    skipped_count = 0
    error_count = 0

    logger.info(f"Starting IATA code population. Total codes to check: {total} (AA..99)")

    BATCH_SIZE = 50
    PROGRESS_INTERVAL = 50

    with get_session() as session:
        batch = []

        for i, code in enumerate(codes):
            time.sleep(0.5)

            try:
                results = search_iata_code(code)
            except Exception as e:
                logger.error(f"Error scraping IATA code {code}: {e}")
                error_count += 1
                continue

            if not results:
                skipped_count += 1
            else:
                for r in results:
                    batch.append({
                        'name': r['company'],
                        'country': r['country'],
                        'iata_code': r['iata_code'],
                        'icao_code': r['icao_code'],
                        'logo_url': r['logo_url'],
                        'site_url': r['site_url'],
                        'is_active': r['is_active'],
                        'last_updated': r['last_updated'],
                        'source': 'iata_official'
                    })

                if len(batch) >= BATCH_SIZE:
                    try:
                        s, u = upsert_batch(session, batch)
                        saved_count += s
                        updated_count += u
                        batch = []
                    except Exception as e:
                        logger.error(f"DB error upserting batch: {e}")
                        error_count += 1
                        break

            if (i + 1) % PROGRESS_INTERVAL == 0:
                logger.info(f"Progress: {i+1}/{total} codes checked ({((i+1)/total*100):.1f}%) | Saved: {saved_count} | Updated: {updated_count} | Skipped: {skipped_count} | Errors: {error_count}")

        # Flush remaining batch
        if batch:
            try:
                s, u = upsert_batch(session, batch)
                saved_count += s
                updated_count += u
            except Exception as e:
                logger.error(f"DB error upserting final batch: {e}")
                error_count += 1

        session.commit()

    # End Summary
    logger.info("=" * 60)
    logger.info("POPULATION COMPLETE")
    logger.info(f"  Total codes checked : {total}")
    logger.info(f"  Airlines saved (new): {saved_count}")
    logger.info(f"  Airlines updated    : {updated_count}")
    logger.info(f"  Codes skipped (empty): {skipped_count}")
    logger.info(f"  Errors              : {error_count}")
    logger.info("=" * 60)


if __name__ == "__main__":
    populate_airlines()
