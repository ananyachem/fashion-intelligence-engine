"""SQLAlchemy ORM models for the Fashion Intelligence Engine.

Importing this package registers every table on the shared Base metadata.
"""
from app.models.signal import FashionSignal, RawSignal
from app.models.attributes import AIAttributes
from app.models.graph import KnowledgeGraphEdge, KnowledgeGraphNode
from app.models.trend import TrendScore
from app.models.opportunity import Opportunity
from app.models.product import Product
from app.models.competitor import Competitor

__all__ = [
    "RawSignal",
    "FashionSignal",
    "AIAttributes",
    "KnowledgeGraphNode",
    "KnowledgeGraphEdge",
    "TrendScore",
    "Opportunity",
    "Product",
    "Competitor",
]
