from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
from db import get_db
from models import Product
from typing import Optional

app = FastAPI(title="Week 3: Track A - Ateko")

# Part 1 - Product APIs
@app.get("/products")
def list_products(
    active_only: bool = True,
    min_price: Optional[float] = Query(None, description="Min price"),
    max_price: Optional[float] = Query(None, description="Max price"),
    db : Session = Depends(get_db)
):
    q = db.query(Product)

    if active_only:
        q = q.filter(Product.is_active == True)
    if min_price is not None:
        q = q.filter(Product.price >= min_price)
    if max_price is not None:
        q = q.filter(Product.price <= max_price)

    total = q.count()
    return {
        "meta":{"total":total},
        "products": [
            {
                "id": r.id,
                "name": r.name,
                "price": float(r.price),
                "stock": int(r.stock),
                "is_active": int(r.is_active),
                "created_at": r.created_at
            }
            for r in q
        ]
    }