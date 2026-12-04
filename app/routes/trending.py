from fastapi import APIRouter, Request

from src.analyser.wiki import popular_movies

router = APIRouter(prefix="/api", tags=["trending"])


@router.get("/trending")
async def trending(request: Request):
    return {"results": await popular_movies(request.app.state.http)}