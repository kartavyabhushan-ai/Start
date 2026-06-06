from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from src.db.session import get_db
from src.services.broker_auth import BrokerAuthService

router = APIRouter(prefix="/auth/broker", tags=["Broker Auth"])

class CodeExchangeRequest(BaseModel):
    code: str

@router.get("/status/{broker_name}")
def get_broker_status(broker_name: str, db: Session = Depends(get_db)):
    auth_service = BrokerAuthService(db)
    status = auth_service.get_status(broker_name)
    return {"broker": broker_name, "status": status}

@router.get("/login-url/{broker_name}")
def get_login_url(broker_name: str, db: Session = Depends(get_db)):
    auth_service = BrokerAuthService(db)
    if broker_name.lower() == "upstox":
        return {"url": auth_service.get_upstox_login_url()}
    raise HTTPException(status_code=400, detail="Broker not supported")

@router.post("/callback/{broker_name}")
def handle_callback(broker_name: str, request: CodeExchangeRequest, db: Session = Depends(get_db)):
    auth_service = BrokerAuthService(db)
    if broker_name.lower() == "upstox":
        try:
            return auth_service.exchange_upstox_code(request.code)
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))
    raise HTTPException(status_code=400, detail="Broker not supported")
