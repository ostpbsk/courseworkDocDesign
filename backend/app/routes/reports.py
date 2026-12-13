from flask import Blueprint, g, jsonify, request
from app.auth import require_auth
from app.patterns.template_method import REPORTS
from app.validation import DomainError

bp = Blueprint('reports', __name__, url_prefix='/api/reports')


@bp.get('/<kind>')
@require_auth()
def report(kind):
    if kind not in REPORTS:
        raise DomainError('Невідомий тип звіту.', 404)
    return jsonify(REPORTS[kind].generate(g.db, request.args))
