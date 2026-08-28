"""Signal collection layer (Phase 1)."""

from app.collectors.registry import (
    all_collectors,
    available_platforms,
    get_collector,
)

__all__ = ["all_collectors", "get_collector", "available_platforms"]
