from sqlalchemy import Column, BigInteger, String, DateTime, DECIMAL, Integer, Enum, ForeignKey, Boolean, SmallInteger
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
from pydantic import BaseModel, Field

Base = declarative_base()

class Customer(Base):
    __tablename__='customers'

    id = Column(BigInteger, primary_key=True)
    name = Column(String(120), nullable=False)
    email = Column(String(180), nullable=False, unique=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    orders = relationship("Order", back_populates="customer")

class Product(Base):
    __tablename__='products'

    id = Column(BigInteger, primary_key=True)
    name = Column(String(160), nullable=False)
    price = Column(DECIMAL(10,2), nullable=False)
    stock = Column(Integer, nullable=False)
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    order_items = relationship("OrderItem", back_populates="product")
    inventory_events = relationship("InventoryEvent", back_populates="product")

class Order(Base):
    __tablename__='orders'

    id = Column(BigInteger, primary_key=True)
    customer_id = Column(BigInteger, ForeignKey('customers.id'), nullable=False)
    status = Column(Enum('paid', 'created','cancelled'), nullable=False)
    total_amount = Column(DECIMAL(12,2), nullable=False, default=0)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    customer = relationship("Customer", back_populates="orders")
    order_items = relationship("OrderItem", back_populates="order")

class OrderItem(Base):
    __tablename__='order_items'

    id = Column(BigInteger, primary_key=True)
    order_id = Column(BigInteger, ForeignKey('orders.id'), nullable=False)
    product_id = Column(BigInteger, ForeignKey('products.id'), nullable=False)
    quantity = Column(Integer, nullable=False)
    unit_price = Column(DECIMAL(10,2), nullable=False)

    order = relationship("Order", back_populates="order_items")
    product = relationship("Product", back_populates="order_items")
  

class InventoryEvent(Base):
    __tablename__='inventory_events'

    id = Column(BigInteger, primary_key=True)
    product_id = Column(BigInteger, ForeignKey('products.id'), nullable=False)
    change_amount = Column(Integer, nullable=False)
    reason = Column(String(120), nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    product = relationship("Product", back_populates="inventory_events")

class OrderRequestItem(BaseModel):
    product_id: int = Field(description="Id of product")
    qty: int = Field(..., ge=1, description="Quantity to purchase (>= 1)")

class OrderRequest(BaseModel):
    order_items: list[OrderRequestItem] = Field(...,description="Items and quantity to order")

