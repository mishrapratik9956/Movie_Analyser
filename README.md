# 🎬 ReelSense — AI Movie Analyser

ReelSense is a FastAPI web app that analyses movies with an LLM. Search for a film (or describe a plot you half-remember), pick a poster, and get a structured breakdown: genres, an AI-estimated rating, cast, summary, strengths, weaknesses, and a final verdict. A built-in voice assistant lets you search by speaking and have the analysis read aloud.

<!-- Add a screenshot here: ![ReelSense screenshot](docs/screenshot.png) -->

## Features

- **Movie search** with posters and summaries, powered by Wikipedia (no API key needed)
- **Popular picks shelf** on the home page, with 3D tilt posters
- **AI analysis** with structured output (title, year, genres, rating, director, cast, summary, characters, strengths, weaknesses, verdict) using Groq and LangChain
- **Describe-a-plot mode**: paste a vague plot description and let the AI identify and analyse the film
- **Voice assistant**: speak your search with the mic button, and have results and analyses read aloud
- Cinematic UI with an animated rating ring, spotlight cursor and a slide-in analysis panel
- Respects `prefers-reduced-motion`

## Tech stack

| Layer | Tools |
|---|---|
| Backend | FastAPI, Uvicorn, httpx |
| AI | LangChain, `langchain-groq` (model: `openai/gpt-oss-120b`), Pydantic structured output |
| Movie data | Wikipedia public API |
| Frontend | Vanilla HTML, CSS and JavaScript, Web Speech API |

## Project structure

```
MovieAnalyser/
├── app/
│   ├── main.py              # FastAPI app, startup, static files
│   ├── routes/
│   │   ├── analysis.py      # POST /api/analyze
│   │   ├── search.py        # GET  /api/search
│   │   └── trending.py      # GET  /api/trending
│   ├── static/              # style.css, script.js
│   └── templates/           # index.html
├── src/
│   └── analyser/
│       ├── movie.py         # LLM prompt, schema and analyze_movie()
│       └── wiki.py          # Wikipedia search + popular films
├── requirements.txt
└── .env.example
```

## Getting started

### 1. Prerequisites

- Python 3.10 or newer
- A free [Groq API key](https://console.groq.com/keys)

### 2. Install

```bash
git clone <your-repo-url>
cd MovieAnalyser

python -m venv .venv
# Windows:        .venv\Scripts\activate
# macOS / Linux:  source .venv/bin/activate

pip install -r requirements.txt
```

Using [uv](https://docs.astral.sh/uv/)? Run `uv sync` (or `uv pip install -r requirements.txt`) instead.

### 3. Configure

Copy `.env.example` to `.env` and add your key:

```env
GROQ_API_KEY=your_groq_api_key_here
```

> `.env` is git-ignored. Never commit your real key.

### 4. Run

From the project root:

```bash
uvicorn app.main:app --reload
```

Open <http://127.0.0.1:8000>. Interactive API docs are at <http://127.0.0.1:8000/docs>.

## API

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | The web app |
| `GET` | `/api/trending` | Curated list of popular films |
| `GET` | `/api/search?q=<text>` | Search films by title or plot keywords |
| `POST` | `/api/analyze` | Analyse a movie description with the AI |

Example:

```bash
curl -X POST http://127.0.0.1:8000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"description": "Inception (2010). A thief who steals secrets through dreams is hired to plant an idea."}'
```

## Voice assistant

Voice features use your browser's Web Speech API:

- **Voice input** (the mic button) works in Chrome and Edge and needs an internet connection. In other browsers the mic button is hidden.
- **Read aloud** uses your system's text-to-speech voices.
- After a spoken search, the assistant announces the results, and opening a movie reads the analysis automatically.

## Good to know

- **The rating is an AI estimate**, not an IMDb or audience score.
- The home shelf is a curated list, because Wikipedia has no trending-films feed. Edit the `POPULAR` list in `src/analyser/wiki.py` to change it.
- Analyses are cached in memory (last 100) to save tokens, and reset when the server restarts.
- The AI is told not to invent cast, directors or years, but LLMs can still make mistakes. Verify important details.

## Troubleshooting

| Problem | Fix |
|---|---|
| `GROQ_API_KEY is missing` on startup | Create `.env` in the project root with your key |
| `ModuleNotFoundError: src` or `app` | Run `uvicorn` from the project root, not from inside `app/` |
| Old styling after an update | Hard-refresh the browser (Ctrl+Shift+R) |
| Mic button missing | Use Chrome or Edge |
| "Could not reach Wikipedia" | Check your internet connection |

## Roadmap ideas

- Watchlist saved in the browser
- Compare two movies side by side
- "Surprise me" random pick
- Streaming AI responses

## License

Add a license of your choice (for example MIT) before publishing.