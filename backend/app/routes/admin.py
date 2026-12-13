from flask import Blueprint, g, jsonify
from sqlalchemy import select
from werkzeug.security import generate_password_hash
from app.auth import require_auth
from app.models import User
from app.routes import body
from app.serializers import user_json
from app.validation import DomainError, boolean, choice, text

bp = Blueprint('admin', __name__, url_prefix='/api/admin/users')


def password_hash(data):
    password = text(data, 'password', 'Пароль', 128)
    if len(password) < 10:
        raise DomainError('Пароль повинен містити не менше 10 символів.')
    return generate_password_hash(password)


@bp.get('')
@require_auth(admin=True)
def users():
    return jsonify([user_json(item) for item in g.db.scalars(select(User).order_by(User.username))])


@bp.post('')
@require_auth(admin=True)
def create_user():
    data = body()
    item = User(username=text(data, 'username', 'Логін', 80).lower(), password_hash=password_hash(data), role=choice(data, 'role', ('admin', 'employee'), 'Роль'), active=True)
    g.db.add(item)
    g.db.commit()
    return jsonify(user_json(item)), 201


@bp.put('/<int:user_id>')
@require_auth(admin=True)
def update_user(user_id):
    item = g.db.get(User, user_id)
    if not item:
        raise DomainError('Користувача не знайдено.', 404)
    data = body()
    active = boolean(data, 'active', item.active)
    role = choice(data, 'role', ('admin', 'employee'), 'Роль')
    if item.id == g.user.id and (not active or role != 'admin'):
        raise DomainError('Не можна деактивувати власний обліковий запис або забрати власні права адміністратора.')
    item.active = active
    item.role = role
    if data.get('password'):
        item.password_hash = password_hash(data)
    g.db.commit()
    return jsonify(user_json(item))
