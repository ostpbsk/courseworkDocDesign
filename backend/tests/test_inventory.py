from datetime import datetime, timedelta
from decimal import Decimal
import pytest
from sqlalchemy import create_engine, select, event
from sqlalchemy.orm import Session
from app.models import Base, Document, Movement, Notification, Partner, PriceHistory, Product, User, utcnow
from app.patterns.template_method import REPORTS
from app.services.inventory import InventoryService
from app.validation import DomainError


@pytest.fixture
def db():
    engine = create_engine('sqlite:///:memory:')

    @event.listens_for(engine, 'connect')
    def foreign_keys(connection, record):
        connection.execute('PRAGMA foreign_keys=ON')

    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add_all([User(id=1, username='admin', password_hash='test', role='admin'), Partner(id=1, name='Supplier', kind='supplier'), Partner(id=2, name='Customer', kind='customer')])
        session.commit()
        yield session
    engine.dispose()


def product(service, db, quantity=10, price='12.50', min_stock=3):
    item = service.create_product({'sku': 'ABC-001', 'name': 'Test product', 'supplier_id': 1, 'quantity': quantity, 'min_stock': min_stock, 'price': price}, db.get(User, 1))
    db.commit()
    return item


def move(service, db, item, kind, quantity, partner_id=None, note=''):
    result = service.record({'product_id': item.id, 'kind': kind, 'quantity': quantity, 'partner_id': partner_id, 'note': note}, db.get(User, 1))
    db.commit()
    return result


def test_registration_and_initial_document(db):
    service = InventoryService(db)
    item = product(service, db)
    movement = db.scalar(select(Movement))
    document = db.scalar(select(Document))
    assert item.quantity == 10
    assert movement.delta == 10
    assert movement.unit_price == Decimal('12.50')
    assert document.number == f'IN-{movement.id:06d}'
    assert db.scalar(select(PriceHistory)).price == Decimal('12.50')


def test_all_movement_strategies_and_document_types(db):
    service = InventoryService(db)
    item = product(service, db)
    incoming = move(service, db, item, 'receipt', 7, 1)
    outgoing = move(service, db, item, 'shipment', 4, 2)
    written = move(service, db, item, 'write_off', 2, None, 'Damaged')
    assert (incoming.delta, outgoing.delta, written.delta) == (7, -4, -2)
    assert item.quantity == 11
    assert (incoming.document.kind, outgoing.document.kind, written.document.kind) == ('receipt_invoice', 'shipment_invoice', 'write_off_act')


def test_insufficient_stock_rolls_back(db):
    service = InventoryService(db)
    item = product(service, db, quantity=2)
    with pytest.raises(DomainError) as error:
        service.record({'product_id': item.id, 'kind': 'shipment', 'quantity': 3, 'partner_id': 2}, db.get(User, 1))
    db.rollback()
    assert error.value.status == 409
    assert item.quantity == 2
    assert len(db.scalars(select(Movement)).all()) == 1
    assert len(db.scalars(select(Document)).all()) == 1


@pytest.mark.parametrize('kind,partner,note', [('receipt', 2, ''), ('shipment', 1, ''), ('write_off', None, ''), ('write_off', 1, 'Reason')])
def test_partner_and_reason_validation(db, kind, partner, note):
    service = InventoryService(db)
    item = product(service, db)
    with pytest.raises(DomainError):
        service.record({'product_id': item.id, 'kind': kind, 'quantity': 1, 'partner_id': partner, 'note': note}, db.get(User, 1))
    db.rollback()
    assert item.quantity == 10


def test_low_stock_lifecycle(db):
    service = InventoryService(db)
    item = product(service, db)
    move(service, db, item, 'shipment', 7, 2)
    notification = db.scalar(select(Notification))
    assert notification.resolved_at is None
    notification.read_at = utcnow()
    db.commit()
    move(service, db, item, 'write_off', 1, None, 'Damaged')
    assert len(db.scalars(select(Notification)).all()) == 1
    assert notification.read_at is None
    move(service, db, item, 'receipt', 6, 1)
    assert notification.resolved_at is not None
    move(service, db, item, 'shipment', 5, 2)
    assert len(db.scalars(select(Notification)).all()) == 2


def test_historical_stock_and_prices(db):
    service = InventoryService(db)
    item = product(service, db, quantity=10)
    historical = utcnow() - timedelta(days=2)
    item.created_at = historical
    db.scalar(select(PriceHistory)).effective_at = historical
    db.scalar(select(Movement)).created_at = historical
    db.commit()
    move(service, db, item, 'shipment', 4, 2)
    service.update_product(item.id, {'name': item.name, 'sku': item.sku, 'supplier_id': 1, 'min_stock': 3, 'price': '20.00', 'active': True})
    db.commit()
    old = REPORTS['valuation'].generate(db, {'as_of': historical.date().isoformat()})
    now = REPORTS['valuation'].generate(db, {'as_of': utcnow().date().isoformat()})
    assert old['totals']['quantity'] == 10
    assert old['totals']['value'] == '125.00'
    assert now['totals']['quantity'] == 6
    assert now['totals']['value'] == '120.00'
    assert REPORTS['stock'].generate(db, {'as_of': historical.date().isoformat()})['rows'][0]['quantity'] == 10
    dynamics = REPORTS['dynamics'].generate(db, {'from': historical.date().isoformat(), 'to': utcnow().date().isoformat()})
    assert dynamics['totals'] == {'receipt': 10, 'shipment': 4, 'write_off': 0, 'net': 6}


def test_archive_and_price_history(db):
    service = InventoryService(db)
    item = product(service, db, quantity=0)
    assert db.scalar(select(Notification)).resolved_at is None
    service.update_product(item.id, {'name': item.name, 'sku': item.sku, 'supplier_id': 1, 'min_stock': 0, 'price': '12.50', 'active': False})
    db.commit()
    assert not item.active
    assert db.scalar(select(Notification)).resolved_at is not None
    assert len(db.scalars(select(PriceHistory)).all()) == 1
    with pytest.raises(DomainError):
        service.record({'product_id': item.id, 'kind': 'receipt', 'quantity': 1, 'partner_id': 1}, db.get(User, 1))


@pytest.mark.parametrize('quantity', [0, -1, 1.5, True, 'abc'])
def test_invalid_movement_quantity(db, quantity):
    service = InventoryService(db)
    item = product(service, db)
    with pytest.raises(DomainError):
        service.record({'product_id': item.id, 'kind': 'receipt', 'quantity': quantity, 'partner_id': 1}, db.get(User, 1))
