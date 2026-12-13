from abc import ABC, abstractmethod
from app.validation import DomainError


class MovementStrategy(ABC):
    @abstractmethod
    def delta(self, quantity):
        raise NotImplementedError

    @abstractmethod
    def validate(self, partner, note):
        raise NotImplementedError


class ReceiptStrategy(MovementStrategy):
    def delta(self, quantity):
        return quantity

    def validate(self, partner, note):
        if not partner or not partner.active or partner.kind not in ('supplier', 'both'):
            raise DomainError('Для надходження оберіть активного постачальника.')


class ShipmentStrategy(MovementStrategy):
    def delta(self, quantity):
        return -quantity

    def validate(self, partner, note):
        if not partner or not partner.active or partner.kind not in ('customer', 'both'):
            raise DomainError('Для відвантаження оберіть активного контрагента.')


class WriteOffStrategy(MovementStrategy):
    def delta(self, quantity):
        return -quantity

    def validate(self, partner, note):
        if partner is not None:
            raise DomainError('Для списання контрагент не потрібний.')
        if not note:
            raise DomainError('Вкажіть причину списання.')


STRATEGIES = {
    'receipt': ReceiptStrategy(),
    'shipment': ShipmentStrategy(),
    'write_off': WriteOffStrategy(),
}
