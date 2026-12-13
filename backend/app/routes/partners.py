from flask import Blueprint, g, jsonify
from sqlalchemy import select
from app.auth import require_auth
from app.models import Partner, Product
from app.routes import body
from app.serializers import partner_json
from app.validation import DomainError, boolean, choice, text

bp = Blueprint('partners', __name__, url_prefix='/api/partners')


def apply_fields(partner, data):
    kind = choice(data, 'kind', ('supplier', 'customer', 'both'), 'Тип контрагента')
    if partner.id and kind == 'customer' and g.db.scalar(select(Product.id).where(Product.supplier_id == partner.id).limit(1)):
        raise DomainError('Контрагент прив’язаний до товарів як постачальник.')
    partner.name = text(data, 'name', 'Назва')
    partner.kind = kind
    partner.email = text(data, 'email', 'Email', 180, required=False)
    partner.phone = text(data, 'phone', 'Телефон', 60, required=False)
    partner.address = text(data, 'address', 'Адреса', 255, required=False)
    partner.active = boolean(data, 'active', True)


@bp.get('')
@require_auth()
def partners():
    return jsonify([partner_json(item) for item in g.db.scalars(select(Partner).order_by(Partner.name))])


@bp.post('')
@require_auth(admin=True)
def create_partner():
    item = Partner()
    apply_fields(item, body())
    g.db.add(item)
    g.db.commit()
    return jsonify(partner_json(item)), 201


@bp.put('/<int:partner_id>')
@require_auth(admin=True)
def update_partner(partner_id):
    item = g.db.get(Partner, partner_id)
    if not item:
        raise DomainError('Контрагента не знайдено.', 404)
    apply_fields(item, body())
    g.db.commit()
    return jsonify(partner_json(item))
