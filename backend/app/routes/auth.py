from flask import Blueprint, g, jsonify
from sqlalchemy import select
from werkzeug.security import check_password_hash
from app.auth import issue_token, require_auth
from app.models import User
from app.routes import body
from app.serializers import user_json
from app.validation import DomainError, text

bp = Blueprint('auth', __name__, url_prefix='/api/auth')


@bp.post('/login')
def login():
    data = body()
    username = text(data, 'username', 'Логін', 80).lower()
    password = text(data, 'password', 'Пароль', 128)
    user = g.db.scalar(select(User).where(User.username == username))
    if not user or not user.active or not check_password_hash(user.password_hash, password):
        raise DomainError('Неправильний логін або пароль.', 401)
    return jsonify(token=issue_token(user), user=user_json(user))


@bp.get('/me')
@require_auth()
def me():
    return jsonify(user_json(g.user))
