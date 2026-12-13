from abc import ABC, abstractmethod
from app.models import Document


class DocumentProduct(ABC):
    @abstractmethod
    def build(self, movement):
        raise NotImplementedError


class ReceiptInvoice(DocumentProduct):
    def build(self, movement):
        return Document(movement_id=movement.id, number=f'IN-{movement.id:06d}', kind='receipt_invoice', title='Прибуткова накладна', created_at=movement.created_at)


class ShipmentInvoice(DocumentProduct):
    def build(self, movement):
        return Document(movement_id=movement.id, number=f'OUT-{movement.id:06d}', kind='shipment_invoice', title='Видаткова накладна', created_at=movement.created_at)


class WriteOffAct(DocumentProduct):
    def build(self, movement):
        return Document(movement_id=movement.id, number=f'ACT-{movement.id:06d}', kind='write_off_act', title='Акт списання', created_at=movement.created_at)


class DocumentCreator(ABC):
    @abstractmethod
    def create_product(self):
        raise NotImplementedError

    def create(self, movement):
        return self.create_product().build(movement)


class ReceiptCreator(DocumentCreator):
    def create_product(self):
        return ReceiptInvoice()


class ShipmentCreator(DocumentCreator):
    def create_product(self):
        return ShipmentInvoice()


class WriteOffCreator(DocumentCreator):
    def create_product(self):
        return WriteOffAct()


CREATORS = {
    'receipt': ReceiptCreator(),
    'shipment': ShipmentCreator(),
    'write_off': WriteOffCreator(),
}
