from datetime import datetime, timezone
from sqlalchemy import Boolean, CheckConstraint, Column, DateTime, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.dialects.mysql import DATETIME
from sqlalchemy.orm import DeclarativeBase, relationship


def utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def timestamp_type():
    return DateTime().with_variant(DATETIME(fsp=6), 'mysql')


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    username = Column(String(80), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False)
    active = Column(Boolean, nullable=False, default=True)
    created_at = Column(timestamp_type(), nullable=False, default=utcnow)
    __table_args__ = (CheckConstraint("role IN ('admin', 'employee')", name='ck_user_role'),)


class Partner(Base):
    __tablename__ = 'partners'
    id = Column(Integer, primary_key=True)
    name = Column(String(180), nullable=False)
    kind = Column(String(20), nullable=False)
    email = Column(String(180), nullable=False, default='')
    phone = Column(String(60), nullable=False, default='')
    address = Column(String(255), nullable=False, default='')
    active = Column(Boolean, nullable=False, default=True)
    __table_args__ = (CheckConstraint("kind IN ('supplier', 'customer', 'both')", name='ck_partner_kind'),)


class Product(Base):
    __tablename__ = 'products'
    id = Column(Integer, primary_key=True)
    sku = Column(String(80), nullable=False, unique=True)
    name = Column(String(180), nullable=False)
    quantity = Column(Integer, nullable=False, default=0)
    min_stock = Column(Integer, nullable=False, default=0)
    price = Column(Numeric(14, 2), nullable=False)
    supplier_id = Column(Integer, ForeignKey('partners.id'), nullable=False)
    active = Column(Boolean, nullable=False, default=True)
    created_at = Column(timestamp_type(), nullable=False, default=utcnow)
    supplier = relationship('Partner')
    __table_args__ = (
        CheckConstraint('quantity >= 0', name='ck_product_quantity'),
        CheckConstraint('min_stock >= 0', name='ck_product_min_stock'),
        CheckConstraint('price >= 0', name='ck_product_price'),
    )


class PriceHistory(Base):
    __tablename__ = 'price_history'
    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False, index=True)
    price = Column(Numeric(14, 2), nullable=False)
    effective_at = Column(timestamp_type(), nullable=False, default=utcnow, index=True)
    product = relationship('Product')


class Movement(Base):
    __tablename__ = 'movements'
    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False, index=True)
    partner_id = Column(Integer, ForeignKey('partners.id'), nullable=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    kind = Column(String(20), nullable=False)
    quantity = Column(Integer, nullable=False)
    delta = Column(Integer, nullable=False)
    balance_after = Column(Integer, nullable=False)
    unit_price = Column(Numeric(14, 2), nullable=False)
    product_name = Column(String(180), nullable=False)
    product_sku = Column(String(80), nullable=False)
    partner_name = Column(String(180), nullable=False, default='')
    operator_name = Column(String(80), nullable=False)
    note = Column(Text, nullable=False, default='')
    created_at = Column(timestamp_type(), nullable=False, default=utcnow, index=True)
    product = relationship('Product')
    partner = relationship('Partner')
    operator = relationship('User')
    document = relationship('Document', back_populates='movement', uselist=False)
    __table_args__ = (
        CheckConstraint("kind IN ('receipt', 'shipment', 'write_off')", name='ck_movement_kind'),
        CheckConstraint('quantity > 0', name='ck_movement_quantity'),
        CheckConstraint('balance_after >= 0', name='ck_movement_balance'),
    )


class Document(Base):
    __tablename__ = 'documents'
    id = Column(Integer, primary_key=True)
    movement_id = Column(Integer, ForeignKey('movements.id'), nullable=False, unique=True)
    number = Column(String(40), nullable=False, unique=True)
    kind = Column(String(30), nullable=False)
    title = Column(String(100), nullable=False)
    created_at = Column(timestamp_type(), nullable=False, default=utcnow)
    movement = relationship('Movement', back_populates='document')


class Notification(Base):
    __tablename__ = 'notifications'
    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False, index=True)
    message = Column(String(350), nullable=False)
    created_at = Column(timestamp_type(), nullable=False, default=utcnow)
    read_at = Column(timestamp_type(), nullable=True)
    resolved_at = Column(timestamp_type(), nullable=True)
    product = relationship('Product')
