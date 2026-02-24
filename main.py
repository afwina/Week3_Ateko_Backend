from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
from db import get_db
from models import Product
from typing import Optional

app = FastAPI(title="Week 3: Track A - Ateko")

# Part 1.1 - GET /products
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
    rows = q.all()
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
            for r in rows
        ]
    }

# Part 1.2 - Offset-Based Pagination
@app.get("/products/paged")
def list_products_paged(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db : Session = Depends(get_db)
):
    q = db.query(Product)

    rows = q.order_by(Product.id).offset(offset).limit(limit).all()
    total = len(rows)

    return {
        "meta":{"total": total, "limit":limit, "offset":offset},
        "products": [
            {
                "id": r.id,
                "name": r.name,
                "price": float(r.price),
                "stock": int(r.stock),
                "is_active": int(r.is_active),
                "created_at": r.created_at
            }
            for r in rows
        ]
    }

# Part 1.3 - Cursor-Based Pagination
@app.get("/products/cursor")
def list_products_cursor(
    limit: int = Query(20, ge=1, le=100),
    cursor: int  = Query(0, ge=0),
    db : Session = Depends(get_db)
):
    q = db.query(Product)

    q = q.filter(Product.id > cursor)

    rows = q.order_by(Product.id).limit(limit).all()
    total = len(rows)

    return {
        "meta":{"total": total, "limit":limit, "cursor":cursor},
        "products": [
            {
                "id": r.id,
                "name": r.name,
                "price": float(r.price),
                "stock": int(r.stock),
                "is_active": int(r.is_active),
                "created_at": r.created_at
            }
            for r in rows
        ]
    }