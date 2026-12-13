from flask import Blueprint, g, jsonify
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.auth import require_auth
from app.models import Document, Movement
from app.serializers import document_json
from app.validation import DomainError

bp = Blueprint('documents', __name__, url_prefix='/api/documents')


@bp.get('')
@require_auth()
def documents():
    query = select(Document).options(selectinload(Document.movement).selectinload(Movement.document)).order_by(Document.id.desc())
    return jsonify([document_json(item) for item in g.db.scalars(query)])


@bp.get('/<int:document_id>')
@require_auth()
def document(document_id):
    item = g.db.get(Document, document_id)
    if not item:
        raise DomainError('Документ не знайдено.', 404)
    return jsonify(document_json(item))
