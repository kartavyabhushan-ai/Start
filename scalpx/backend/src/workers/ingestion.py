import time
import logging
from datetime import datetime, timezone
from src.core.redis_client import redis_client
from src.db.session import SessionLocal
from src.db.models import MarketTick

logger = logging.getLogger(__name__)

def ingest_ticks_worker():
    """
    Reads from Redis Stream `stream:ticks` and persists to TimescaleDB.
    Runs continuously.
    """
    logger.info("Starting Ingestion Worker...")

    # Create consumer group if not exists
    try:
        redis_client.xgroup_create("stream:ticks", "ingestion_group", id="0", mkstream=True)
    except Exception as e:
        if "BUSYGROUP" not in str(e):
            logger.error(f"Error creating consumer group: {e}")

    db = SessionLocal()

    while True:
        try:
            # Read messages, block for 1000ms
            messages = redis_client.xreadgroup("ingestion_group", "consumer-1", {"stream:ticks": ">"}, count=100, block=1000)

            if not messages:
                continue

            ticks_to_insert = []
            msg_ids_to_ack = []

            for stream_name, msg_list in messages:
                for msg_id, data in msg_list:
                    # Data comes from Redis as dict of strings, so we parse it
                    try:
                        tick = MarketTick(
                            time=datetime.fromtimestamp(int(data["timestamp"]) / 1000.0, tz=timezone.utc),
                            instrument_key=data["instrument_key"],
                            ltp=float(data.get("ltp", 0)),
                            volume=int(data.get("volume", 0)),
                            bid_1=float(data.get("bid_1", 0)),
                            ask_1=float(data.get("ask_1", 0)),
                            bid_qty_1=int(data.get("bid_qty_1", 0)),
                            ask_qty_1=int(data.get("ask_qty_1", 0)),
                        )
                        ticks_to_insert.append(tick)
                        msg_ids_to_ack.append(msg_id)
                    except Exception as e:
                        logger.error(f"Error parsing tick data: {e}, Data: {data}")

            if ticks_to_insert:
                db.bulk_save_objects(ticks_to_insert)
                db.commit()
                redis_client.xack("stream:ticks", "ingestion_group", *msg_ids_to_ack)
                logger.info(f"Persisted {len(ticks_to_insert)} ticks to TimescaleDB")

        except Exception as e:
            logger.error(f"Ingestion worker error: {e}")
            db.rollback()
            time.sleep(1)

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    ingest_ticks_worker()
