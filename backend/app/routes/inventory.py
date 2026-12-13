from flask import Blueprint, g, jsonify, request
from sqlalchemy import select, or_
from sqlalchemy.orm import selectinload
from app.auth import require_auth
from app.models import Movement, Product
from app.routes import body
from app.serializers import movement_json, product_json
from app.services.inventory import InventoryService
from app.validation import choice, day_bounds, integer, parse_date

bp = Blueprint('inventory', __name__, url_prefix='/api')


@bp.get('/products')
@require_auth()
def products():
    query = select(Product).options(selectinload(Product.supplier)).order_by(Product.name, Product.id)
    search = request.args.get('q', '').strip()
    if search:
        query = query.where(or_(Product.name.contains(search, autoescape=True), Product.sku.contains(search, autoescape=True)))
    if request.args.get('active') == 'true':
        query = query.where(Product.active.is_(True))
    if request.args.get('low_stock') == 'true':
        query = query.where(Product.active.is_(True), Product.quantity <= Product.min_stock)
    return jsonify([product_json(product) for product in g.db.scalars(query)])


@bp.get('/products/<int:product_id>')
@require_auth()
def product(product_id):
    item = g.db.get(Product, product_id)
    if item is None:
        from app.validation import DomainError
        raise DomainError('Товар не знайдено.', 404)
    return jsonify(product_json(item))


@bp.post('/products')
@require_auth(admin=True)
def create_product():
    item = InventoryService(g.db).create_product(body(), g.user)
    g.db.commit()
    return jsonify(product_json(item)), 201


@bp.put('/products/<int:product_id>')
@require_auth(admin=True)
def update_product(product_id):
    item = InventoryService(g.db).update_product(product_id, body())
    g.db.commit()
    return jsonify(product_json(item))


@bp.get('/movements')
@require_auth()
def movements():
    query = select(Movement).options(selectinload(Movement.document)).order_by(Movement.created_at.desc(), Movement.id.desc())
    params = request.args
    if params.get('kind'):
        query = query.where(Movement.kind == choice(params, 'kind', ('receipt', 'shipment', 'write_off'), 'Тип руху'))
    if params.get('product_id'):
        query = query.where(Movement.product_id == integer(params, 'product_id', 'Товар', 1))
    if params.get('from'):
        start, _ = day_bounds(parse_date(params['from']))
        query = query.where(Movement.created_at >= start)
    if params.get('to'):
        _, end = day_bounds(parse_date(params['to']))
        query = query.where(Movement.created_at < end)
    return jsonify([movement_json(item) for item in g.db.scalars(query)])


@bp.post('/movements')
@require_auth()
def record_movement():
    item = InventoryService(g.db).record(body(), g.user)
    g.db.commit()
    return jsonify(movement_json(item)), 201
