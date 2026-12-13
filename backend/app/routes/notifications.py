from flask import Blueprint, g, jsonify
from sqlalchemy import select
from app.auth import require_auth
from app.models import Notification, utcnow
from app.serializers import notification_json
from app.validation import DomainError

bp = Blueprint('notifications', __name__, url_prefix='/api/notifications')


@bp.get('')
@require_auth()
def notifications():
    query = select(Notification).order_by(Notification.resolved_at.is_not(None), Notification.created_at.desc())
    return jsonify([notification_json(item) for item in g.db.scalars(query)])


@bp.patch('/<int:notification_id>/read')
@require_auth()
def read_notification(notification_id):
    item = g.db.get(Notification, notification_id)
    if not item:
        raise DomainError('Сповіщення не знайдено.', 404)
    item.read_at = utcnow()
    g.db.commit()
    return jsonify(notification_json(item))
