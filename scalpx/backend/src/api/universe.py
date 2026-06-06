from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from src.db.session import get_db
from src.services.universe import UniverseService

router = APIRouter(prefix="/universe", tags=["Universe"])

class ModeUpdateRequest(BaseModel):
    mode: str

@router.get("/")
def get_universe(db: Session = Depends(get_db)):
    svc = UniverseService(db)
    config = svc.get_config()
    return {"mode": config.mode, "active_symbols": config.active_symbols}

@router.post("/mode")
def set_universe_mode(request: ModeUpdateRequest, db: Session = Depends(get_db)):
    svc = UniverseService(db)
    try:
        config = svc.set_mode(request.mode)
        return {"mode": config.mode, "active_symbols": config.active_symbols}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
