import json
import logging
import time
import threading
import websocket
from src.core.redis_client import redis_client
from src.core.config import settings

# Usually upstox returns protobufs. For this implementation we'll mock the protobuf decoding
# to a JSON structure to keep the focus on architecture.
# In a real setup, we'd compile the Upstox MarketDataFeed.proto.

logger = logging.getLogger(__name__)

class UpstoxMarketDataClient:
    def __init__(self, access_token: str, instrument_keys: list[str]):
        self.access_token = access_token
        self.instrument_keys = instrument_keys
        self.ws = None
        self.is_connected = False

    def get_ws_url(self):
        # We would fetch the actual authorized WS URL from upstox API first.
        # This is simplified.
        return "wss://api.upstox.com/v2/feed/market-data-feed"

    def on_message(self, ws, message):
        # Decode protobuf message here.
        # We will simulate a decoded dictionary to feed into Redis Streams.

        # Simulated decoded data:
        # data = {
        #     "timestamp": int(time.time() * 1000),
        #     "instrument_key": "NSE_EQ|INE467B01029", # TCS
        #     "ltp": 3500.5,
        #     "volume": 12500,
        #     "bid_1": 3500.0,
        #     "ask_1": 3501.0,
        #     "bid_qty_1": 100,
        #     "ask_qty_1": 150
        # }

        # Push to Redis Stream 'stream:ticks'
        # redis_client.xadd("stream:ticks", data)
        pass

    def on_error(self, ws, error):
        logger.error(f"WebSocket error: {error}")

    def on_close(self, ws, close_status_code, close_msg):
        logger.warning("WebSocket closed. Attempting reconnect in 5s...")
        self.is_connected = False
        time.sleep(5)
        self.start()

    def on_open(self, ws):
        logger.info("WebSocket connected. Subscribing to instruments...")
        self.is_connected = True

        # Subscribe request
        req = {
            "guid": "sub_1",
            "method": "sub",
            "data": {
                "mode": "full",
                "instrumentKeys": self.instrument_keys
            }
        }
        ws.send(json.dumps(req).encode('utf-8'))

    def start(self):
        # Fetch actual URL with token
        headers = {'Authorization': f'Bearer {self.access_token}'}

        # Mocking for architectural completion:
        # self.ws = websocket.WebSocketApp(
        #     self.get_ws_url(),
        #     header=headers,
        #     on_open=self.on_open,
        #     on_message=self.on_message,
        #     on_error=self.on_error,
        #     on_close=self.on_close
        # )

        # thread = threading.Thread(target=self.ws.run_forever, kwargs={"sslopt": {"cert_reqs": ssl.CERT_NONE}})
        # thread.daemon = True
        # thread.start()
        pass
