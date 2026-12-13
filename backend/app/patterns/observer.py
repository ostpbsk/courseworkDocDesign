from abc import ABC, abstractmethod
from sqlalchemy import select
from app.models import Notification, utcnow


class StockObserver(ABC):
    @abstractmethod
    def update(self, session, product):
        raise NotImplementedError


class StockSubject:
    def __init__(self):
        self.observers = []

    def attach(self, observer):
        self.observers.append(observer)

    def detach(self, observer):
        self.observers.remove(observer)

    def notify(self, session, product):
        for observer in self.observers:
            observer.update(session, product)


class LowStockObserver(StockObserver):
    def update(self, session, product):
        existing = session.scalars(select(Notification).where(
            Notification.product_id == product.id,
            Notification.resolved_at.is_(None),
        )).all()
        if product.active and product.quantity <= product.min_stock:
            message = f'{product.name} ({product.sku}): залишок {product.quantity} шт., мінімум {product.min_stock} шт.'
            if not existing:
                session.add(Notification(product_id=product.id, message=message))
            else:
                for notification in existing:
                    if notification.message != message:
                        notification.message = message
                        notification.read_at = None
        else:
            for notification in existing:
                notification.resolved_at = utcnow()
