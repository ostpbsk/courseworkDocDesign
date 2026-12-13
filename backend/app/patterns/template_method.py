from abc import ABC, abstractmethod
from collections import defaultdict
from decimal import Decimal
from sqlalchemy import func, select
from app.models import Movement, PriceHistory, Product, utcnow
from app.validation import DomainError, day_bounds, parse_date


class ReportTemplate(ABC):
    def generate(self, session, params):
        filters = self.validate(params)
        rows = self.collect(session, filters)
        return {'type': self.kind, 'filters': {k: v.isoformat() if hasattr(v, 'isoformat') else v for k, v in filters.items()}, 'rows': rows, 'totals': self.summarize(rows)}

    @abstractmethod
    def validate(self, params):
        raise NotImplementedError

    @abstractmethod
    def collect(self, session, filters):
        raise NotImplementedError

    @abstractmethod
    def summarize(self, rows):
        raise NotImplementedError


def inventory_rows(session, as_of):
    _, end = day_bounds(as_of)
    quantity_query = select(func.coalesce(func.sum(Movement.delta), 0)).where(Movement.product_id == Product.id, Movement.created_at < end).correlate(Product).scalar_subquery()
    price_query = select(PriceHistory.price).where(PriceHistory.product_id == Product.id, PriceHistory.effective_at < end).order_by(PriceHistory.effective_at.desc(), PriceHistory.id.desc()).limit(1).correlate(Product).scalar_subquery()
    query = select(Product.id, Product.sku, Product.name, quantity_query.label('quantity'), price_query.label('price')).where(Product.created_at < end).order_by(Product.sku)
    rows = []
    for row in session.execute(query):
        quantity = int(row.quantity)
        price = row.price
        rows.append({'product_id': row.id, 'sku': row.sku, 'name': row.name, 'quantity': quantity, 'price': str(price), 'value': str(price * quantity)})
    return rows


class StockReport(ReportTemplate):
    kind = 'stock'

    def validate(self, params):
        as_of = parse_date(params.get('as_of', utcnow().date().isoformat()))
        if as_of > utcnow().date():
            raise DomainError('Дата звіту не може бути у майбутньому.')
        return {'as_of': as_of}

    def collect(self, session, filters):
        return [{k: row[k] for k in ('product_id', 'sku', 'name', 'quantity')} for row in inventory_rows(session, filters['as_of'])]

    def summarize(self, rows):
        return {'products': len(rows), 'quantity': sum(row['quantity'] for row in rows)}


class ValuationReport(StockReport):
    kind = 'valuation'

    def collect(self, session, filters):
        return inventory_rows(session, filters['as_of'])

    def summarize(self, rows):
        return {**super().summarize(rows), 'value': str(sum((Decimal(row['value']) for row in rows), Decimal('0.00')))}


class DynamicsReport(ReportTemplate):
    kind = 'dynamics'

    def validate(self, params):
        start = parse_date(params.get('from'), 'Початкова дата')
        end = parse_date(params.get('to'), 'Кінцева дата')
        if start > end or end > utcnow().date():
            raise DomainError('Перевірте діапазон дат.')
        product_id = params.get('product_id')
        if product_id:
            try:
                product_id = int(product_id)
                if product_id < 1:
                    raise ValueError
            except (ValueError, TypeError):
                raise DomainError('Невідомий товар.') from None
        return {'from': start, 'to': end, 'product_id': product_id or None}

    def collect(self, session, filters):
        start, _ = day_bounds(filters['from'])
        _, end = day_bounds(filters['to'])
        query = select(Movement).where(Movement.created_at >= start, Movement.created_at < end).order_by(Movement.created_at, Movement.id)
        if filters['product_id']:
            if not session.get(Product, filters['product_id']):
                raise DomainError('Товар не знайдено.', 404)
            query = query.where(Movement.product_id == filters['product_id'])
        days = defaultdict(lambda: {'receipt': 0, 'shipment': 0, 'write_off': 0, 'net': 0})
        for movement in session.scalars(query):
            day = movement.created_at.date().isoformat()
            days[day][movement.kind] += movement.quantity
            days[day]['net'] += movement.delta
        return [{'date': day, **values} for day, values in sorted(days.items())]

    def summarize(self, rows):
        return {key: sum(row[key] for row in rows) for key in ('receipt', 'shipment', 'write_off', 'net')}


REPORTS = {'stock': StockReport(), 'valuation': ValuationReport(), 'dynamics': DynamicsReport()}
