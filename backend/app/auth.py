from datetime import datetime, timedelta, timezone
from functools import wraps
import jwt
from flask import current_app, g, request
from app.models import User
from app.validation import DomainError


def issue_token(user):
    now = datetime.now(timezone.utc)
    return jwt.encode({'sub': str(user.id), 'iat': now, 'exp': now + timedelta(hours=8)}, current_app.config['JWT_SECRET'], algorithm='HS256')


def require_auth(admin=False):
    def decorator(function):
        @wraps(function)
        def wrapped(*args, **kwargs):
            header = request.headers.get('Authorization', '')
            if not header.startswith('Bearer '):
                raise DomainError('Увійдіть до системи.', 401)
            try:
                claims = jwt.decode(header[7:], current_app.config['JWT_SECRET'], algorithms=['HS256'], options={'require': ['sub', 'exp', 'iat']})
                user = g.db.get(User, int(claims['sub']))
            except (jwt.InvalidTokenError, ValueError, TypeError):
                raise DomainError('Сесію завершено. Увійдіть повторно.', 401) from None
            if user is None or not user.active:
                raise DomainError('Обліковий запис недоступний.', 401)
            if admin and user.role != 'admin':
                raise DomainError('Недостатньо прав.', 403)
            g.user = user
            return function(*args, **kwargs)
        return wrapped
    return decorator
