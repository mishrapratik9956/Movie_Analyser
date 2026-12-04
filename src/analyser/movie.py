import inspect
import os
from functools import lru_cache
from typing import Optional

from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from pydantic import BaseModel, Field

load_dotenv()


class MovieAnalysis(BaseModel):
    title: str = Field(description="Movie title, or state that it cannot be identified")
    release_year: Optional[int] = Field(default=None, description="Movie release year if identifiable")
    genre: list[str] = Field(description="Movie genres")
    rating: float = Field(ge=0, le=10, description="AI-estimated movie rating out of 10")
    director: Optional[str] = Field(default=None, description="Director name if reliably identifiable")
    cast: list[str] = Field(description="Main actors, only if reliably identifiable")
    summary: str = Field(description="A concise summary of the movie story")
    characters: list[str] = Field(description="Important characters mentioned or identifiable")
    strengths: list[str] = Field(description="Positive aspects of the movie")
    weaknesses: list[str] = Field(description="Potential weaknesses or limitations")
    verdict: str = Field(description="Final opinion about the movie")


# inspect.cleandoc strips the indentation your original triple-quoted prompt was sending to the model
SYSTEM = inspect.cleandoc("""
    You are an expert movie analyst and film critic.

    Analyze the movie description provided by the user.

    Rules:
    1. Identify the movie title if possible.
    2. Identify its genre.
    3. Provide an estimated rating between 0 and 10.
    4. Identify the director and cast only if reliably identifiable.
    5. Summarize the story in simple language.
    6. Identify important characters.
    7. Mention strengths and weaknesses.
    8. Provide a final verdict.

    IMPORTANT:
    - Never invent actors, directors, or release years.
    - If information is unavailable, use null or an empty list.
    - The rating is your subjective AI estimate, NOT an actual IMDb rating.
    - Base your analysis on the supplied description.
""")
HUMAN = "Analyze the following movie description:\n\n{movie_description}"


@lru_cache(maxsize=1)
def get_chain():
    """Built lazily so a missing key gives a clear error instead of an import-time crash."""
    key = os.getenv("GROQ_API_KEY")
    if not key:
        raise RuntimeError("GROQ_API_KEY is missing. Add it to your .env file.")
    llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0, api_key=key)
    prompt = ChatPromptTemplate.from_messages([("system", SYSTEM), ("human", HUMAN)])
    return prompt | llm.with_structured_output(MovieAnalysis)


async def analyze_movie(movie_description: str) -> MovieAnalysis:
    return await get_chain().ainvoke({"movie_description": movie_description})