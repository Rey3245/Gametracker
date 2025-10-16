from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
from datetime import datetime, timezone
from bson import ObjectId

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

app = FastAPI(title="GameTracker API")
api = APIRouter(prefix="/api")

class GameBase(BaseModel):
    title: str
    genre: str
    platform: str
    cover_url: Optional[str] = None
    completed: bool = False
    notes: Optional[str] = None

class GameCreate(GameBase): ...
class GameUpdate(BaseModel):
    title: Optional[str] = None
    genre: Optional[str] = None
    platform: Optional[str] = None
    cover_url: Optional[str] = None
    completed: Optional[bool] = None
    notes: Optional[str] = None

class Game(GameBase):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(alias="id")

class ReviewBase(BaseModel):
    game_id: str
    rating: int = Field(ge=1, le=5)
    comment: Optional[str] = None

class ReviewCreate(ReviewBase): ...
class ReviewUpdate(BaseModel):
    rating: Optional[int] = Field(default=None, ge=1, le=5)
    comment: Optional[str] = None

class Review(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(alias="id")
    game_id: str
    rating: int
    comment: Optional[str] = None
    created_at: datetime

class Stats(BaseModel):
    total_games: int
    completed_games: int
    avg_rating: float
    genres: dict
    platforms: dict

@api.get("/")
async def root():
    return {"message": "GameTracker API ready"}

app.include_router(api)
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
