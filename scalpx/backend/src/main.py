from fastapi import FastAPI
from src.db.session import engine, Base
from src.db.models import *
from src.api import auth
from src.api import universe

app = FastAPI(title="ScalpX API", version="1.0.0")

# Setup DB structure
Base.metadata.create_all(bind=engine)

app.include_router(auth.router, prefix="/api/v1")
app.include_router(universe.router, prefix="/api/v1")

@app.get("/")
def read_root():
    return {"status": "ok", "message": "ScalpX API is running"}
