from sqlalchemy import (
    Column, Integer, String, Enum as SQLEnum, DateTime, ForeignKey, DECIMAL, Text
)
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime
import enum

Base = declarative_base()

# ---------------- ENUMS ---------------- #
class OrderStatus(enum.Enum):
    pending = "pending"
    shipped = "shipped"
    completed = "completed"
    cancelled = "cancelled"

class PaymentMethod(enum.Enum):
    credit_card = "credit_card"
    debit_card = "debit_card"
    upi = "upi"
    paypal = "paypal"
    cod = "cod"

class PaymentStatus(enum.Enum):
    pending = "pending"
    completed = "completed"
    failed = "failed"


# ---------------- TABLES ---------------- #
class Customer(Base):
    __tablename__ = "Customer"

    customer_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    phone = Column(String(15))
    email = Column(String(100))
    address = Column(String(255))

    orders = relationship("Orders", back_populates="customer", cascade="all, delete-orphan")


class Product(Base):
    __tablename__ = "Product"

    product_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    price = Column(DECIMAL(10, 2))
    color = Column(String(45))
    description = Column(String(200))

    order_items = relationship("OrderItem", back_populates="product")


class Orders(Base):
    __tablename__ = "Orders"

    order_id = Column(Integer, primary_key=True, autoincrement=True)
    customer_id = Column(Integer, ForeignKey("Customer.customer_id", ondelete="CASCADE"), nullable=False)
    order_date = Column(DateTime, default=datetime.utcnow)
    status = Column(SQLEnum(OrderStatus), default=OrderStatus.pending, nullable=False)
    notes = Column(String(200))
    total_amount = Column(DECIMAL(10, 2))

    customer = relationship("Customer", back_populates="orders")
    order_items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")
    payments = relationship("Payment", back_populates="order", cascade="all, delete-orphan")


class OrderItem(Base):
    __tablename__ = "OrderItem"

    order_item_id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(Integer, ForeignKey("Orders.order_id", ondelete="CASCADE"), nullable=False)
    product_id = Column(Integer, ForeignKey("Product.product_id", ondelete="CASCADE"), nullable=False)
    quantity = Column(Integer, nullable=False)
    agreed_price = Column(DECIMAL(10, 2))
    color = Column(String(50))
    size = Column(String(50))
    notes = Column(Text)

    order = relationship("Orders", back_populates="order_items")
    product = relationship("Product", back_populates="order_items")


class Payment(Base):
    __tablename__ = "Payment"

    payment_id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(Integer, ForeignKey("Orders.order_id", ondelete="CASCADE"), nullable=False)
    payment_date = Column(DateTime, default=datetime.utcnow)
    amount = Column(DECIMAL(10, 2))
    method = Column(SQLEnum(PaymentMethod))
    status = Column(SQLEnum(PaymentStatus), default=PaymentStatus.pending)
    notes = Column(Text)

    order = relationship("Orders", back_populates="payments")