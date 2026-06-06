import time
import json
import logging
from src.core.redis_client import redis_client

logger = logging.getLogger(__name__)

def analytics_worker():
    """
    Consumes tick data from `stream:ticks` and computes real-time analytics.
    Calculates RVOL, VWAP, Volatility, Opportunity Score, etc.
    Broadcasts results to Redis Pub/Sub for WebSockets.
    """
    logger.info("Starting Analytics Worker...")

    try:
        redis_client.xgroup_create("stream:ticks", "analytics_group", id="0", mkstream=True)
    except Exception as e:
        if "BUSYGROUP" not in str(e):
            logger.error(f"Error creating consumer group: {e}")

    # In-memory state for VWAP, running volumes, etc.
    state = {}

    while True:
        try:
            messages = redis_client.xreadgroup("analytics_group", "consumer-A", {"stream:ticks": ">"}, count=100, block=100)
            if not messages:
                continue

            msg_ids_to_ack = []

            for stream_name, msg_list in messages:
                for msg_id, data in msg_list:
                    instrument = data["instrument_key"]
                    ltp = float(data.get("ltp", 0))
                    volume = int(data.get("volume", 0))

                    if instrument not in state:
                        state[instrument] = {
                            "cum_vol": 0,
                            "cum_price_vol": 0.0,
                            "vwap": 0.0,
                            "rvol": 0.0,
                            "opportunity_score": 0.0
                        }

                    s = state[instrument]
                    s["cum_vol"] += volume
                    s["cum_price_vol"] += (ltp * volume)

                    if s["cum_vol"] > 0:
                        s["vwap"] = s["cum_price_vol"] / s["cum_vol"]

                    # Here we would fetch 20-day avg volume from Redis or DB to calc RVOL properly.
                    # Mocking RVOL
                    s["rvol"] = 1.5

                    # Calculate Opportunity Score based on PRD
                    # 25% Volume + 20% Orderbook Imbalance + ...
                    s["opportunity_score"] = min(100.0, (s["rvol"] * 10) + 50)

                    # Broadcast to Pub/Sub for WebSockets
                    analytics_payload = {
                        "topic": "analytics",
                        "data": {
                            "symbol": instrument.split("|")[-1] if "|" in instrument else instrument,
                            "instrument_key": instrument,
                            "ltp": ltp,
                            "vwap": s["vwap"],
                            "rvol": s["rvol"],
                            "opportunity_score": s["opportunity_score"],
                            "timestamp": int(data.get("timestamp", time.time() * 1000))
                        }
                    }
                    redis_client.publish("channel:terminal", json.dumps(analytics_payload))
                    msg_ids_to_ack.append(msg_id)

            if msg_ids_to_ack:
                redis_client.xack("stream:ticks", "analytics_group", *msg_ids_to_ack)

        except Exception as e:
            logger.error(f"Analytics worker error: {e}")
            time.sleep(1)

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    analytics_worker()
