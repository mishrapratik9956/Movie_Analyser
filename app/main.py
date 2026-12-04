from contextlib import asynccontextmanager
from pathlib import Path

import httpx
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.routes import analysis, search, trending
from src.analyser.movie import get_chain

BASE = Path(__file__).parent


@asynccontextmanager
async def lifespan(app: FastAPI):
    get_chain()  # fail fast if GROQ_API_KEY is missing
    async with httpx.AsyncClient(
        timeout=10,
        follow_redirects=True,
        headers={"User-Agent": "ReelSense/1.0 (local learning project)"},  # Wikimedia asks for one
    ) as client:
        app.state.http = client
        yield


app = FastAPI(title="ReelSense", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")
for module in (analysis, search, trending):
    app.include_router(module.router)


@app.get("/")
async def index():
    return FileResponse(BASE / "templates" / "index.html")