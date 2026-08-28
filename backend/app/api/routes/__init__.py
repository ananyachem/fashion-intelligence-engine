"""API route modules."""

from fastapi import APIRouter

from app.api.routes import (
    competitors,
    graph,
    insights,
    opportunities,
    pipeline,
    products,
    signals,
    system,
    trends,
)

api_router = APIRouter()
api_router.include_router(pipeline.router, tags=["pipeline"])
api_router.include_router(signals.router, prefix="/signals", tags=["signals"])
api_router.include_router(trends.router, prefix="/trends", tags=["trends"])
api_router.include_router(graph.router, prefix="/graph", tags=["graph"])
api_router.include_router(insights.router, prefix="/insights", tags=["insights"])
api_router.include_router(
    opportunities.router, prefix="/opportunities", tags=["opportunities"]
)
api_router.include_router(products.router, prefix="/products", tags=["products"])
api_router.include_router(
    competitors.router, prefix="/competitors", tags=["competitors"]
)
api_router.include_router(system.router, tags=["system"])
