"""Movie lookup via Wikipedia's public API. No API key needed."""
import asyncio
import re
import time
from urllib.parse import quote

import httpx
from fastapi import HTTPException

API = "https://en.wikipedia.org/w/api.php"
REST = "https://en.wikipedia.org/api/rest_v1/page/summary/"
# A real film article opens with "<Title> is a 2021 American ... film"
IS_FILM = re.compile(r"\b(?:is|was) an? [^.]{0,140}?\b(?:film|movie)\b", re.I)
NOT_FILM_TITLE = re.compile(
    r"^lists? of|soundtrack|\bin film\b|franchise|\((?:character|album|song|video game|TV[^)]*|comics?)\)|cast members", re.I)
YEAR = re.compile(r"\b(18|19|20)\d{2}\b")

# Wikipedia has no "trending films" feed, so the home shelf is a curated list of popular titles.
POPULAR = [
    "Inception", "Interstellar_(film)", "The_Dark_Knight", "Parasite_(2019_film)", "Oppenheimer_(film)",
    "Dune_(2021_film)", "Everything_Everywhere_All_at_Once", "Spider-Man:_Into_the_Spider-Verse",
    "The_Shawshank_Redemption", "Pulp_Fiction", "Fight_Club", "The_Godfather", "Whiplash_(2014_film)",
    "Mad_Max:_Fury_Road", "Joker_(2019_film)", "La_La_Land", "3_Idiots", "RRR_(film)", "Dangal_(film)",
    "Barbie_(film)",
]
_cache: dict = {"at": 0.0, "items": []}


def _clean_title(title: str) -> str:
    return re.sub(r"\s*\([^)]*film[^)]*\)$", "", title)


def _year(*texts: str):
    for t in texts:
        m = YEAR.search(t or "")
        if m:
            return int(m.group())
    return None


def _item(title: str, text: str, hint: str, poster) -> dict:
    return {"id": title, "title": _clean_title(title), "year": _year(title, hint, text[:200]),
            "overview": text[:1200], "poster": poster, "rating": 0}


async def search_movies(client: httpx.AsyncClient, q: str) -> list[dict]:
    params = {
        "action": "query", "generator": "search", "gsrsearch": f"{q} film", "gsrlimit": 20,
        "prop": "pageimages|extracts", "piprop": "thumbnail", "pithumbsize": 342, "pilicense": "any",  # "any" includes (non-free) posters
        "exintro": 1, "explaintext": 1, "exlimit": "max", "format": "json", "formatversion": 2,
    }
    try:
        r = await client.get(API, params=params)
        r.raise_for_status()
    except httpx.HTTPError:
        raise HTTPException(502, "Could not reach Wikipedia. Check your internet connection.") from None
    pages = sorted(r.json().get("query", {}).get("pages", []), key=lambda p: p.get("index", 99))
    return [
        _item(p["title"], p.get("extract", ""), "", (p.get("thumbnail") or {}).get("source"))
        for p in pages
        if IS_FILM.search(p.get("extract", "")[:400]) and not NOT_FILM_TITLE.search(p["title"])
    ][:18]


async def _summary(client: httpx.AsyncClient, page: str):
    try:
        r = await client.get(REST + quote(page, safe="_(),:-"))
        r.raise_for_status()
        d = r.json()
    except (httpx.HTTPError, ValueError):
        return None
    return _item(d.get("title", page.replace("_", " ")), d.get("extract", ""), d.get("description", ""),
                 (d.get("thumbnail") or {}).get("source"))


async def popular_movies(client: httpx.AsyncClient) -> list[dict]:
    if _cache["items"] and time.time() - _cache["at"] < 86400:
        return _cache["items"]
    results = await asyncio.gather(*(_summary(client, p) for p in POPULAR))
    items = [i for i in results if i]
    if items:
        _cache.update(at=time.time(), items=items)
    return items