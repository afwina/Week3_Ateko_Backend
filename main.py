from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text, select, func, desc
from db import get_db
from models import Product, Customer, Order, OrderRequest, OrderItem
from typing import Optional
from datetime import datetime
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

@app.get("/products/cursor/created_at")
def list_products_cursor(
    limit: int = Query(20, ge=1, le=100),
    cursor: datetime = Query,
    db : Session = Depends(get_db)
):
    q = db.query(Product)

    q = q.filter(Product.created_at > cursor)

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

# Part 2.4 - POST /orders
@app.post("/orders/{customer_id}")
def order(
    customer_id: int,
    body: OrderRequest,
    db : Session = Depends(get_db)
):
    c = db.query(Customer).filter(Customer.id == customer_id).one_or_none() 
    if not c:
        raise HTTPException(status_code=404, detail="customer not found")

    o = Order()
    o.status = "created"
    o.customer_id = customer_id
    db.add(o)
    db.flush()

    total_amount = 0
    order_items = []
    for i in body.order_items:
        p = db.query(Product).filter(Product.id == i.product_id).one_or_none()
        if not p:
            db.rollback()
            raise HTTPException(status_code=404, detail="product not found")

        if p.stock < i.qty:
            db.rollback()
            raise HTTPException(status_code=409, detail="insufficient stock")
        
        if not p.is_active:
            db.rollback()
            raise HTTPException(status_code=409, detail="product not active")

        oi = OrderItem()
        oi.order_id = o.id
        oi.product_id = p.id
        oi.quantity = i.qty
        oi.unit_price = p.price
        db.add(oi)

        p.stock -= i.qty
        db.add(p)

        total_amount += oi.unit_price * oi.quantity
        order_items.append( {
            "product_id": int(p.id),
            "quantity": int(i.qty), 
            "unit_price": float(oi.unit_price),
            "remaining_stock": int(p.stock)
        })

    o.total_amount = total_amount
    db.add(o)

    db.commit()
    db.refresh(p)

    return {
        "customer_id": customer_id,
        "order_id": o.id,
        "total_amount": total_amount,
        "order_items": order_items
    }
    
# Part 2.5 - GET /orders/{order_id}
@app.get("/orders/{order_id}")
def order(
    order_id: int,
    db : Session = Depends(get_db)
):
    o = db.query(Order).filter(Order.id == order_id).one_or_none()
    if not o:
        db.rollback()
        raise HTTPException(status_code=404, detail="order not found")
    
    o.customer
    o.order_items
    return o
    
# Part 3 Analytics
@app.get("/analytics/top-products/orm")
def order(
    db : Session = Depends(get_db)
):
    stmt = select(OrderItem.product_id, func.sum(OrderItem.quantity).label("total_quantity_sold")).group_by(OrderItem.product_id).subquery()
    stmt2 = select(Product.id, Product.name, Product.price, stmt.c.total_quantity_sold, (stmt.c.total_quantity_sold * Product.price).label("total_revenue")).join(stmt, stmt.c.product_id == Product.id).order_by(desc("total_revenue")).limit(5)
    res = db.execute(stmt2).mappings()
    return {"top_products":res.all()
    }

@app.get("/analytics/top-products/sql")
def order(
    db : Session = Depends(get_db)
):
    sql = text("""
        SELECT p.id, p.name, p.price, oi.total_quantity_sold, (oi.total_quantity_sold * p.price) as total_revenue FROM 
        (
            SELECT product_id, SUM(quantity) as total_quantity_sold 
            FROM order_items 
            GROUP BY product_id 
        ) oi 
        JOIN products p ON oi.product_id = p.id 
        ORDER BY total_revenue DESC 
        LIMIT 5"""
    )
    rows = db.execute(sql).mappings().all()
    return {"top_products": rows}