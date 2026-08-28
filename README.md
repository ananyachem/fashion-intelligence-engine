# Fashion Intelligence Engine

### Decision support for Dango Closet

[![CI](https://github.com/ananyachem/fashion-intelligence-engine/actions/workflows/ci.yml/badge.svg)](https://github.com/ananyachem/fashion-intelligence-engine/actions/workflows/ci.yml)

I designed and built this end-to-end decision platform for Dango Closet, an early-stage print-on-demand apparel venture. It turns noisy fashion signals into ranked, evidence-backed opportunities an operator can review, approve, reject, and convert into production-ready design briefs.

The goal is practical: help a small operator decide **what to design next, who it is for, and what evidence supports the decision**—without presenting a trend score as a guaranteed sales forecast.

## What I Built

- A multi-source ingestion layer for search, social, news, marketplace, and community signals, with every record labeled as `live`, `fallback`, or `sample`.
- A normalization and attribute-extraction pipeline for products, colors, fabrics, patterns, and aesthetics.
- Deterministic trend scoring, cross-platform corroboration, and a knowledge graph for identifying related fashion signals.
- A human-in-the-loop opportunity workflow: review, shortlist, approve, reject, and convert.
- Product briefs with art prompts, blank-product guidance, placement, copy, palettes, and rough unit economics.
- A reproducible local demo, automated backend and frontend checks, Docker configuration, health/readiness endpoints, and structured logs.

## Product Workflow

```mermaid
flowchart LR
    A["Fashion signals"] --> B["Normalize + deduplicate"]
    B --> C["Extract attributes"]
    C --> D["Score + validate trends"]
    D --> E["Rank opportunities"]
    E --> F["Operator review"]
    F --> G["Product brief"]
```

An operator can inspect the evidence behind a recommendation before acting on it. Analytics outputs and human decisions are stored separately, so rerunning the pipeline does not erase review history.

## Interface

### Opportunity review

![Ranked fashion opportunities with supporting evidence, limitations, and operator actions](docs/screenshots/opportunity-review.png)

### Data reliability

![Collector provenance, validation status, engine mode, and active data sources](docs/screenshots/settings-reliability.png)

<details>
<summary><strong>View the generated product-brief gallery</strong></summary>

![Generated apparel design briefs with prompts, product guidance, and unit economics](docs/screenshots/design-briefs.png)

</details>

## System Design

| Stage | Implementation | Output |
|---|---|---|
| Collection | `backend/app/collectors/*` | Raw signals with source provenance |
| Normalization | `backend/app/pipeline/normalize.py` | Deduplicated fashion signals |
| Attribute extraction | `backend/app/pipeline/extract.py` | Product, color, fabric, pattern, and aesthetic metadata |
| Knowledge graph | `backend/app/pipeline/knowledge_graph.py` | Co-occurrence relationships across attributes |
| Trend scoring | `backend/app/pipeline/trend_engine.py` | Relative scores, growth signals, and trend stages |
| Validation | `backend/app/pipeline/validation.py` | `validated`, `emerging`, `unconfirmed`, or `noise` verdicts |
| Opportunity ranking | `backend/app/pipeline/opportunity_engine.py` | Ranked concepts with evidence and limitations |
| Operator workflow | `backend/app/api/routes/opportunities.py` | Review state and conversion actions |
| Product briefs | `backend/app/pipeline/product_generator.py` | Apparel specifications, prompts, copy, and economics |

More detail is available in [ARCHITECTURE.md](ARCHITECTURE.md).

## Design Decisions

- **Evidence before recommendation.** Each opportunity exposes corroborating platforms, provenance, supporting signals, and limitations.
- **Honest fallback behavior.** Failed collectors are labeled as fallback data; `STRICT_LIVE=true` prevents substitution in production.
- **Human control.** The system supports decisions—it does not publish products or make commercial claims automatically.
- **Reproducible without private keys.** Bundled sample data and deterministic extraction make the complete workflow reviewable offline.
- **Optional AI enrichment.** When an OpenAI key is configured, the same pipeline can use model-assisted attribute extraction; otherwise it remains deterministic.

## Tech Stack

| Layer | Technologies |
|---|---|
| Backend | Python, FastAPI, SQLAlchemy 2, Pydantic |
| Data | SQLite locally, PostgreSQL-ready, Redis, Celery |
| Intelligence | Deterministic scoring, knowledge graphs, optional OpenAI enrichment |
| Frontend | Next.js 15, TypeScript, React 19, Tailwind CSS, Recharts |
| Delivery | Docker Compose, GitHub Actions, structured logging, health/readiness checks |

## Run Locally

The portfolio demo requires no private API keys. It creates an isolated Python environment, loads reproducible sample data, and starts both applications:

```bash
make demo
```

Then open:

- Dashboard: http://localhost:3000
- API documentation: http://localhost:8000/docs
- Health check: http://localhost:8000/health
- Readiness check: http://localhost:8000/ready

Press `Ctrl+C` in the same terminal to stop the demo.

### Docker

```bash
cp backend/.env.example backend/.env
docker compose up --build
```

For production-oriented defaults:

```bash
docker compose -f docker-compose.yml -f docker-compose.prod.yml up --build -d
```

## Test

```bash
make test
```

The automated checks cover backend opportunity generation, validation behavior, product-brief generation, web-result parsing, the Next.js production build, and TypeScript.

## Configuration

| Variable | Purpose |
|---|---|
| `DATABASE_URL` | SQLite locally or PostgreSQL in a deployed environment |
| `REDIS_URL` | Redis connection for background work |
| `OPENAI_API_KEY` | Optional model-assisted extraction; deterministic fallback when unset |
| `ENABLE_LIVE_COLLECTORS` | Enables configured network collectors |
| `STRICT_LIVE` | Prevents sample fallback when a live collector fails |
| `REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET` | Optional Reddit OAuth credentials |
| `CORS_ORIGINS` | Allowed frontend origins |
| `LOG_FORMAT` | Local text logs or production JSON logs |
| `BACKEND_URL` | Frontend proxy target for backend requests |

## Current Boundaries

- Trend scores rank the collected dataset; they are not sales or demand guarantees.
- The prototype does not ingest Shopify sales, conversion, ad-spend, or revenue data, so it does not claim commercial lift.
- Product briefs remain operator-review artifacts and are not published automatically.
- SQLite is intended for the local demo. A multi-user deployment should use PostgreSQL, migrations, authentication, and tenant isolation.
- Third-party coverage depends on source availability and configured credentials; official APIs should replace scraping-based adapters for production use.
