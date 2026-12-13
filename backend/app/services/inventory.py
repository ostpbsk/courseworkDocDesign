from sqlalchemy import select
from app.models import Movement, Partner, PriceHistory, Product, utcnow
from app.patterns.factory_method import CREATORS
from app.patterns.observer import LowStockObserver, StockSubject
from app.patterns.strategy import STRATEGIES
from app.validation import DomainError, boolean, choice, integer, money, text


class InventoryService:
    def __init__(self, session):
        self.session = session
        self.stock_subject = StockSubject()
        self.stock_subject.attach(LowStockObserver())

    def get_product(self, product_id):
        product = self.session.scalar(select(Product).where(Product.id == product_id).with_for_update())
        if product is None:
            raise DomainError('Товар не знайдено.', 404)
        return product

    def supplier(self, supplier_id, existing_id=None):
        partner = self.session.get(Partner, supplier_id)
        if not partner or partner.kind not in ('supplier', 'both') or (not partner.active and supplier_id != existing_id):
            raise DomainError('Оберіть активного постачальника.')
        return partner

    def create_product(self, data, user):
        supplier_id = integer(data, 'supplier_id', 'Постачальник', 1)
        self.supplier(supplier_id)
        quantity = integer(data, 'quantity', 'Початковий залишок', default=0)
        now = utcnow()
        product = Product(
            sku=text(data, 'sku', 'Артикул', 80).upper(),
            name=text(data, 'name', 'Назва'),
            quantity=0,
            min_stock=integer(data, 'min_stock', 'Мінімальний залишок', default=0),
            price=money(data), supplier_id=supplier_id, active=True, created_at=now,
        )
        self.session.add(product)
        self.session.flush()
        self.session.add(PriceHistory(product_id=product.id, price=product.price, effective_at=now))
        if quantity:
            self.record({'product_id': product.id, 'kind': 'receipt', 'quantity': quantity, 'partner_id': supplier_id, 'note': 'Початковий залишок'}, user, product=product)
        else:
            self.stock_subject.notify(self.session, product)
        return product

    def update_product(self, product_id, data):
        product = self.get_product(product_id)
        if 'quantity' in data and data['quantity'] != product.quantity:
            raise DomainError('Залишок змінюється лише через рух товарів.')
        supplier_id = integer(data, 'supplier_id', 'Постачальник', 1)
        self.supplier(supplier_id, product.supplier_id)
        price = money(data)
        active = boolean(data, 'active', product.active)
        if not active and product.quantity:
            raise DomainError('Архівувати можна лише товар з нульовим залишком.')
        product.name = text(data, 'name', 'Назва')
        product.sku = text(data, 'sku', 'Артикул', 80).upper()
        product.supplier_id = supplier_id
        product.min_stock = integer(data, 'min_stock', 'Мінімальний залишок')
        product.active = active
        if product.price != price:
            product.price = price
            self.session.add(PriceHistory(product_id=product.id, price=price, effective_at=utcnow()))
        self.stock_subject.notify(self.session, product)
        return product

    def record(self, data, user, product=None):
        kind = choice(data, 'kind', STRATEGIES, 'Тип руху')
        quantity = integer(data, 'quantity', 'Кількість', 1)
        if product is None:
            product = self.get_product(integer(data, 'product_id', 'Товар', 1))
        if not product.active:
            raise DomainError('Товар архівовано.')
        partner_id = data.get('partner_id')
        partner = None
        if partner_id is not None and partner_id != '':
            partner_id = integer(data, 'partner_id', 'Контрагент', 1)
            partner = self.session.get(Partner, partner_id)
            if partner is None:
                raise DomainError('Контрагента не знайдено.', 404)
        note = text(data, 'note', 'Примітка', 1000, required=False)
        strategy = STRATEGIES[kind]
        strategy.validate(partner, note)
        delta = strategy.delta(quantity)
        balance = product.quantity + delta
        if balance < 0:
            raise DomainError(f'Недостатньо товару. Доступно: {product.quantity} шт.', 409)
        if balance > 2147483647:
            raise DomainError('Перевищено максимальний залишок.')
        product.quantity = balance
        movement = Movement(
            product_id=product.id, partner_id=partner.id if partner else None,
            user_id=user.id, kind=kind, quantity=quantity, delta=delta, balance_after=balance,
            unit_price=product.price, product_name=product.name, product_sku=product.sku,
            partner_name=partner.name if partner else '', operator_name=user.username, note=note, created_at=utcnow(),
        )
        self.session.add(movement)
        self.session.flush()
        self.session.add(CREATORS[kind].create(movement))
        self.stock_subject.notify(self.session, product)
        self.session.flush()
        return movement
