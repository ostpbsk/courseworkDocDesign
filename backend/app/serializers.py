from decimal import Decimal


def date_string(value):
    return value.isoformat(timespec='seconds') + 'Z' if value else None


def user_json(user):
    return {'id': user.id, 'username': user.username, 'role': user.role, 'active': user.active, 'created_at': date_string(user.created_at)}


def partner_json(partner):
    return {key: getattr(partner, key) for key in ('id', 'name', 'kind', 'email', 'phone', 'address', 'active')}


def product_json(product):
    return {
        'id': product.id, 'sku': product.sku, 'name': product.name, 'quantity': product.quantity,
        'min_stock': product.min_stock, 'price': str(product.price), 'supplier_id': product.supplier_id,
        'supplier_name': product.supplier.name, 'active': product.active,
        'low_stock': product.active and product.quantity <= product.min_stock,
        'value': str(product.price * product.quantity), 'created_at': date_string(product.created_at),
    }


def movement_json(movement):
    return {
        'id': movement.id, 'product_id': movement.product_id, 'partner_id': movement.partner_id,
        'kind': movement.kind, 'quantity': movement.quantity, 'delta': movement.delta,
        'balance_after': movement.balance_after, 'unit_price': str(movement.unit_price),
        'total': str(movement.unit_price * movement.quantity), 'product_name': movement.product_name,
        'product_sku': movement.product_sku, 'partner_name': movement.partner_name,
        'operator_name': movement.operator_name, 'note': movement.note, 'created_at': date_string(movement.created_at),
        'document_id': movement.document.id if movement.document else None,
        'document_number': movement.document.number if movement.document else None,
    }


def document_json(document):
    return {'id': document.id, 'number': document.number, 'kind': document.kind, 'title': document.title, 'created_at': date_string(document.created_at), 'movement': movement_json(document.movement)}


def notification_json(notification):
    return {'id': notification.id, 'product_id': notification.product_id, 'message': notification.message, 'created_at': date_string(notification.created_at), 'read_at': date_string(notification.read_at), 'resolved_at': date_string(notification.resolved_at)}
