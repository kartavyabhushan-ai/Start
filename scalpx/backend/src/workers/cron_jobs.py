import logging
from src.db.session import SessionLocal
from src.services.universe import UniverseService

logger = logging.getLogger(__name__)

def run_nightly_eod_job():
    logger.info("Running nightly EOD job...")
    db = SessionLocal()
    try:
        # 1. Fetch EOD data from Upstox Historical API
        # 2. Persist to historical_eod table
        # 3. Recalculate dynamic universe
        universe_service = UniverseService(db)
        if universe_service.get_config().mode == "DYNAMIC_TOP100":
            universe_service.generate_dynamic_universe()
        logger.info("Nightly EOD job completed.")
    except Exception as e:
        logger.error(f"Error in nightly EOD job: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    run_nightly_eod_job()
