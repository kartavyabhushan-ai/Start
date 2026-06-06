from typing import Optional
from sqlalchemy.orm import Session
from src.db.models import BrokerSession
from src.core.redis_client import redis_client
from src.core.config import settings
import requests
from datetime import datetime, timezone

class BrokerAuthService:
    def __init__(self, db: Session):
        self.db = db

    def get_session(self, broker_name: str) -> Optional[BrokerSession]:
        return self.db.query(BrokerSession).filter(BrokerSession.broker_name == broker_name).first()

    def get_upstox_login_url(self) -> str:
        client_id = settings.upstox_api_key
        redirect_uri = settings.upstox_redirect_uri
        return f"https://api.upstox.com/v2/login/authorization/dialog?response_type=code&client_id={client_id}&redirect_uri={redirect_uri}"

    def exchange_upstox_code(self, code: str) -> dict:
        url = "https://api.upstox.com/v2/login/authorization/token"
        headers = {
            'accept': 'application/json',
            'Content-Type': 'application/x-www-form-urlencoded',
        }
        data = {
            'code': code,
            'client_id': settings.upstox_api_key,
            'client_secret': settings.upstox_api_secret,
            'redirect_uri': settings.upstox_redirect_uri,
            'grant_type': 'authorization_code',
        }

        response = requests.post(url, headers=headers, data=data)
        response.raise_for_status()
        token_data = response.json()

        self._update_session("upstox", token_data)
        return {"status": "success", "message": "Upstox authentication successful"}

    def _update_session(self, broker_name: str, token_data: dict):
        # We assume the standard OAuth response for upstox includes 'access_token'
        access_token = token_data.get('access_token')

        # Upstox doesn't typically provide a refresh token for daily logins, but we handle it if present

        session = self.get_session(broker_name)
        if not session:
            session = BrokerSession(broker_name=broker_name)
            self.db.add(session)

        session.access_token = access_token
        session.status = "CONNECTED"
        # Optional: set expiry
        session.updated_at = datetime.now(timezone.utc)
        self.db.commit()

        # Cache in Redis
        if access_token:
            redis_client.set(f"broker_token:{broker_name}", access_token, ex=86400) # 1 day expiry
            redis_client.set(f"broker_status:{broker_name}", "CONNECTED")

    def get_status(self, broker_name: str) -> str:
        # Check redis first
        status = redis_client.get(f"broker_status:{broker_name}")
        if status:
            return status

        session = self.get_session(broker_name)
        return session.status if session else "DISCONNECTED"
