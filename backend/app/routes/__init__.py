from flask import request
from app.validation import DomainError


def body():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise DomainError('Очікується JSON-об’єкт.')
    return data
