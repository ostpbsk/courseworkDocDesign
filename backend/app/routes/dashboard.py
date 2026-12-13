from decimal import Decimal
from flask import Blueprint, g, jsonify
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.auth import require_auth
from app.models import Movement, Notification, Product
from app.serializers import movement_json, notification_json

bp = Blueprint('dashboard', __name__, url_prefix='/api/dashboard')


@bp.get('')
@require_auth()
def dashboard():
    products = list(g.db.scalars(select(Product).where(Product.active.is_(True))))
    movements = list(g.db.scalars(select(Movement).options(selectinload(Movement.document)).order_by(Movement.created_at.desc(), Movement.id.desc()).limit(8)))
    notifications = list(g.db.scalars(select(Notification).where(Notification.resolved_at.is_(None)).order_by(Notification.created_at.desc())))
    return jsonify({
        'products': len(products), 'units': sum(item.quantity for item in products),
        'value': str(sum((item.price * item.quantity for item in products), Decimal('0.00'))),
        'low_stock': sum(item.quantity <= item.min_stock for item in products),
        'unread': sum(item.read_at is None for item in notifications),
        'movements': [movement_json(item) for item in movements],
        'notifications': [notification_json(item) for item in notifications[:6]],
    })
