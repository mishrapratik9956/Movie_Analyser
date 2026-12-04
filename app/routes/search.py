from fastapi import APIRouter, Query, Request

from src.analyser.wiki import search_movies

router = APIRouter(prefix="/api", tags=["search"])


@router.get("/search")
async def search(request: Request, q: str = Query(min_length=1, max_length=100)):
    return {"results": await search_movies(request.app.state.http, q.strip())}