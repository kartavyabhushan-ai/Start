import asyncio
import json
import logging
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from src.core.redis_client import get_redis_client

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="ScalpX WebSocket Server")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"Client connected. Total: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
        logger.info(f"Client disconnected. Total: {len(self.active_connections)}")

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except Exception as e:
                logger.error(f"Error broadcasting to client: {e}")

manager = ConnectionManager()

async def redis_pubsub_listener():
    """Listens to Redis Pub/Sub channels and broadcasts to WebSocket clients."""
    # We use a separate async redis client for the listener
    import redis.asyncio as aioredis
    from src.core.config import settings

    redis = aioredis.from_url(settings.redis_url, decode_responses=True)
    pubsub = redis.pubsub()
    await pubsub.subscribe("channel:terminal")

    logger.info("Listening to Redis Pub/Sub channel 'channel:terminal'")

    try:
        while True:
            message = await pubsub.get_message(ignore_subscribe_messages=True, timeout=1.0)
            if message:
                await manager.broadcast(message['data'])
            await asyncio.sleep(0.01)
    except asyncio.CancelledError:
        logger.info("Pub/Sub listener cancelled")
    except Exception as e:
        logger.error(f"Pub/Sub listener error: {e}")
    finally:
        await pubsub.close()
        await redis.close()

@app.on_event("startup")
async def startup_event():
    # Start the redis listener as a background task
    asyncio.create_task(redis_pubsub_listener())

@app.websocket("/ws/v1/terminal")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # Keep connection open and handle client subscriptions
            data = await websocket.receive_text()
            try:
                payload = json.loads(data)
                if payload.get("action") == "subscribe":
                    logger.info(f"Client subscribed to: {payload.get('topics')}")
            except json.JSONDecodeError:
                pass
    except WebSocketDisconnect:
        manager.disconnect(websocket)
