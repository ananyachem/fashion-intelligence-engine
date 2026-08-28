"""AI-generated product endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Product
from app.pipeline.product_generator import generate_products
from app.schemas import ProductOut

router = APIRouter()


@router.get("", response_model=list[ProductOut])
def list_products(
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    stmt = select(Product).order_by(Product.created_at.desc()).limit(limit)
    return db.scalars(stmt).all()


@router.get("/{product_id}", response_model=ProductOut)
def get_product(product_id: str, db: Session = Depends(get_db)):
    product = db.get(Product, product_id)
    if not product:
        raise HTTPException(404, "product not found")
    return product


@router.post("/generate", response_model=list[ProductOut])
def generate(top_n: int = Query(15, ge=1, le=50), db: Session = Depends(get_db)):
    """(Re)generate product designs for the top opportunities."""
    generate_products(db, top_n=top_n)
    return db.scalars(
        select(Product).order_by(Product.created_at.desc()).limit(top_n)
    ).all()
