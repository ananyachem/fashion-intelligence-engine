# Architecture

## System Overview

Dango Closet Fashion Intelligence Engine is a FastAPI + Next.js decision system. It ingests fashion signals, scores trends, validates whether those trends are supported by reliable sources, and gives an operator a review workflow for turning opportunities into print-on-demand product briefs.

## Ingestion

Collectors live in `backend/app/collectors/` and share the `BaseCollector` contract:

- `collect()` attempts configured live ingestion.
- `sample()` returns deterministic demo data.
- `run()` stamps each signal with provenance: `live`, `fallback`, or `sample`.
- `STRICT_LIVE=true` prevents failed live sources from silently substituting samples.

Current collector families:

- Google Trends via `pytrends` when available
- Reddit OAuth when credentials are configured
- Fashion RSS and Google News RSS
- Public web-search based marketplace/social discovery
- Bundled sample data for reproducible demos

## Provenance

Every normalized signal keeps raw metadata including `_provenance`. The validation engine uses this to distinguish live data from sample/fallback data. UI badges and settings dashboards expose live/fallback collector health so operators can see data quality before acting.

## Scoring

`backend/app/pipeline/trend_engine.py` computes relative trend scores from:

- recent engagement velocity
- growth versus previous window
- search/discovery interest
- cross-platform presence
- inverse marketplace competition density

Scores are normalized within the current dataset. They are ranking signals, not sales forecasts.

## Validation

`backend/app/pipeline/validation.py` creates a `TrendValidation` verdict for each trend:

- `validated`: enough volume, platform breadth, and live-data share
- `emerging`: promising but not yet fully corroborated
- `unconfirmed`: mostly fallback/sample or insufficient live support
- `noise`: too little evidence or single-platform support

The opportunity engine skips `noise` trends and discounts unconfirmed ideas.

## Opportunity Review

Operators interact with opportunities through `frontend/app/opportunities/page.tsx` and `backend/app/api/routes/opportunities.py`.

Supported actions:

- review
- shortlist
- approve
- reject
- convert to product brief

Decision state is stored in `OpportunityDecision`, separate from generated opportunity scores. This keeps regenerated analytics outputs separate from human review history.

## Product Briefs

`backend/app/pipeline/product_generator.py` converts an opportunity into a deterministic Printify-style brief:

- blank product
- print method and placement
- design prompt
- Shopify description
- social hooks
- SEO keywords
- rough POD unit economics

These are operator-review artifacts, not automated Shopify publication.

## API / Backend

Core routes:

- `POST /api/run`: run the full pipeline
- `GET /api/opportunities`: ranked opportunities
- `GET /api/opportunities/{id}/evidence`: supporting signals and limitations
- `POST /api/opportunities/{id}/decision`: review/shortlist/approve/reject
- `POST /api/opportunities/{id}/convert`: create a product brief
- `GET /api/collectors/health`: latest collector provenance status
- `GET /api/validation/summary`: validation verdict counts
- `GET /health`: process health
- `GET /ready`: database readiness

Unexpected server errors are logged and returned as safe generic messages. Query/body validation is handled by FastAPI/Pydantic.

## UI

The Next.js dashboard includes:

- overview metrics and charts
- trend explorer
- per-style demographic insights
- opportunity review workflow
- product/design briefs
- signal browser
- collector reliability and validation status

The UI is operational rather than marketing-oriented: tables, evidence panels, retry states, empty states, and direct operator actions are prioritized.

## Orchestration

`backend/app/pipeline/orchestrator.py` runs:

1. collect
2. normalize
3. extract attributes
4. rebuild graph
5. compute trends
6. validate trends
7. generate opportunities
8. generate product briefs
9. analyze competitors

Celery worker/beat are included for scheduled production execution. Local demo can run synchronously through `python cli.py run` or `make demo`.

## Deployment

The stack can run through Docker Compose:

- PostgreSQL
- Redis
- FastAPI backend
- Celery worker
- Celery beat
- Next.js frontend

`docker-compose.prod.yml` adds production defaults: JSON logging, restart policies, `STRICT_LIVE=true`, and configurable CORS. Public deployment is prepared but no live URL is claimed without credentials.

## Failure Handling

- Collector failures are recorded in `CollectorRun`.
- Strict-live mode avoids fake live data.
- API errors are returned with safe messages.
- Frontend pages expose loading, empty, error, and retry states.
- Validation statuses prevent unsupported recommendations from being presented as facts.

## Known Gaps

- No Alembic migrations yet; `create_all` is suitable for demo but not full SaaS migration management.
- No tenant isolation or user authentication.
- No Shopify sales/ad/conversion feedback loop.
- Scraping-based sources can be blocked; official APIs should replace them for production-grade third-party ingestion.
