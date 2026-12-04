import logging

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from src.analyser.movie import MovieAnalysis, analyze_movie

log = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["analysis"])
_cache: dict[str, MovieAnalysis] = {}  # saves tokens when the same movie is opened twice


class AnalyzeRequest(BaseModel):
    description: str = Field(min_length=3, max_length=3000)


@router.post("/analyze", response_model=MovieAnalysis)
async def analyze(req: AnalyzeRequest):
    text = req.description.strip()
    if text in _cache:
        return _cache[text]
    try:
        result = await analyze_movie(text)
    except Exception:
        log.exception("Movie analysis failed")
        raise HTTPException(502, "The AI analysis failed. Please try again.") from None
    if len(_cache) >= 100:
        _cache.pop(next(iter(_cache)))
    _cache[text] = result
    return result