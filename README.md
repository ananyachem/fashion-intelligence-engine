# Fashion Intelligence Engine

An AI system that predicts **emerging** fashion trends and recommends which apparel
products to design and sell *before* they saturate — a simplified WGSN / Heuritech /
Pinterest-Trends + marketplace-intelligence hybrid.

> It does not answer "what is popular now?" — it answers
> **"what is about to become popular, and what should I design in the next 2–6 weeks?"**

Everything is modeled as a unified **fashion signal** (a keyword, post, product
listing, search query, or news mention) flowing through a layered pipeline.

## Architecture

```
DATA SOURCES → COLLECTION → NORMALIZATION → AI ATTRIBUTE EXTRACTION
   → FASHION SIGNAL DB → KNOWLEDGE GRAPH → TREND DETECTION
   → OPPORTUNITY SCORING → AI PRODUCT GENERATOR → DASHBOARD
```

| Phase | Module | What it does |
|------|--------|--------------|
| 1 Collection | `app/collectors/*` | Modular collectors (Google Trends, Pinterest, Reddit, news, Amazon, AliExpress, TikTok, Instagram) emitting raw signals. Live or bundled-sample mode. |
| 2 Normalization | `app/pipeline/normalize.py` | Unifies signals, dedupes (content hash), scores engagement, assigns category. |
| 3 AI Extraction | `app/pipeline/extract.py` | Structured apparel attributes via OpenAI, with a deterministic heuristic fallback. |
| 4 Knowledge Graph | `app/pipeline/knowledge_graph.py` | Co-occurrence graph of colors/fabrics/styles/aesthetics/products (PostgreSQL adjacency). **The differentiator.** |
| 5 Trend Detection | `app/pipeline/trend_engine.py` | Velocity, growth, novelty, cross-platform & cluster trend scores. |
| 6 Opportunity Engine | `app/pipeline/opportunity_engine.py` | High-growth × low-competition × early-stage product opportunities (top 50). |
| 7 Product Generator | `app/pipeline/product_generator.py` | Launch-ready product briefs (copy, specs, manufacturing, marketing). |
| 8 Dashboard | `frontend/` | Next.js 15 analytics UI. |
| 9 Competitors | `app/pipeline/competitors.py` | SHEIN / Cider / Princess Polly / Edikted / Zara intelligence. |

## Tech stack

**Backend:** FastAPI · SQLAlchemy 2 · PostgreSQL (SQLite for dev) · Redis · Celery · OpenAI · Pandas · BeautifulSoup
**Frontend:** Next.js 15 · TypeScript · TailwindCSS · Recharts

## Key design choices

- **Runs fully offline.** With no `OPENAI_API_KEY`, AI extraction + product
  generation use a deterministic heuristic engine. With
  `ENABLE_LIVE_COLLECTORS=false` (default), collectors emit realistic bundled
  sample signals. So `python cli.py run` works with zero external setup.
- **SQLite by default, Postgres-ready.** Switch by setting `DATABASE_URL`.
- **Resilient collectors.** Retries + automatic fallback to samples on failure;
  rate-limit-friendly; each collector is an independent unit added in one place
  (`app/collectors/registry.py`).

---

## Quick start (no Docker, no API keys)

```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env

python cli.py run          # collect → analyze → opportunities → products → report
uvicorn app.main:app --reload   # API at http://localhost:8000/docs
```

In another terminal:

```bash
cd frontend
npm install
cp .env.local.example .env.local
npm run dev                # dashboard at http://localhost:3000
```

Click **Run AI analysis** in the top bar to run the full pipeline from the UI.

## Run with Docker (Postgres + Redis + Celery)

```bash
export OPENAI_API_KEY=sk-...        # optional
docker compose up --build
# dashboard → http://localhost:3000 , API → http://localhost:8000/docs
```

The Celery beat schedule runs the full pipeline daily at 06:00 UTC.

## Going live

1. Set `OPENAI_API_KEY` for richer attribute extraction + product copy.
2. Set `ENABLE_LIVE_COLLECTORS=true`.
3. Reddit + fashion-news RSS work out of the box (public). Google Trends uses
   `pytrends`. Amazon/AliExpress/Pinterest/TikTok/Instagram have clearly marked
   integration points in their collectors — wire in the official APIs there.

## Useful API endpoints

| Method | Path | Description |
|---|---|---|
| POST | `/api/run` | Run the full pipeline |
| POST | `/api/collect` | Collect raw signals only |
| GET | `/api/overview` | Dashboard metrics |
| GET | `/api/trends?level=cluster` | Trend scores |
| GET | `/api/opportunities` | Ranked top-50 opportunities |
| GET | `/api/products` | AI-generated product designs |
| GET | `/api/graph` | Knowledge graph (nodes + edges) |
| GET | `/api/competitors` | Competitor intelligence |
