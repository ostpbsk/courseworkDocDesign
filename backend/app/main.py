import os
import click
from flask import Flask, g, jsonify
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, OperationalError
from werkzeug.exceptions import HTTPException
from werkzeug.security import generate_password_hash
from app.config import make_engine, make_session_factory
from app.models import Base, User
from app.validation import DomainError
from app.routes import admin, auth, dashboard, documents, inventory, notifications, partners, reports


def create_app(database_url=None, jwt_secret=None):
    app = Flask(__name__)
    engine = make_engine(database_url)
    session_factory = make_session_factory(engine)
    secret = jwt_secret or os.getenv('JWT_SECRET', '')
    if len(secret) < 32 or secret == 'replace-with-a-long-random-secret':
        raise RuntimeError('Задайте випадковий JWT_SECRET довжиною від 32 символів у .env.')
    app.config.update(JWT_SECRET=secret, MAX_CONTENT_LENGTH=1024 * 1024)
    app.extensions['warehouse_engine'] = engine
    app.extensions['warehouse_session_factory'] = session_factory

    for module in (admin, auth, dashboard, documents, inventory, notifications, partners, reports):
        app.register_blueprint(module.bp)

    @app.before_request
    def open_session():
        g.db = session_factory()

    @app.teardown_request
    def close_session(error):
        session = g.pop('db', None)
        if session is not None:
            session.close()

    @app.errorhandler(DomainError)
    def domain_error(error):
        g.db.rollback()
        return jsonify(error=str(error)), error.status

    @app.errorhandler(IntegrityError)
    def integrity_error(error):
        g.db.rollback()
        return jsonify(error='Дані конфліктують з існуючим записом або порушують обмеження БД. Перевірте унікальність артикула та логіна.'), 409

    @app.errorhandler(OperationalError)
    def database_error(error):
        g.db.rollback()
        app.logger.error('Database operation failed: %s', type(error).__name__)
        return jsonify(error='База даних недоступна або операцію перервано. Спробуйте ще раз.'), 503

    @app.errorhandler(HTTPException)
    def http_error(error):
        return jsonify(error=error.description), error.code

    @app.errorhandler(Exception)
    def unexpected_error(error):
        if g.get('db') is not None:
            g.db.rollback()
        app.logger.error('Unexpected error: %s', type(error).__name__)
        return jsonify(error='Внутрішня помилка сервера.'), 500

    @app.get('/api/health')
    def health():
        g.db.execute(select(1))
        return jsonify(status='ok')

    @app.cli.command('init-db')
    def init_db():
        Base.metadata.create_all(engine)
        click.echo('Database schema initialized.')

    @app.cli.command('create-admin')
    @click.option('--username', prompt=True)
    @click.password_option()
    def create_admin(username, password):
        username = username.strip().lower()
        if not username or len(username) > 80 or len(password) < 10 or len(password) > 128 or password != password.strip():
            raise click.ClickException('Login: 1–80 characters. Password: 10–128 characters, without leading or trailing spaces.')
        with session_factory.begin() as session:
            if session.scalar(select(User).where(User.username == username)):
                raise click.ClickException('Username already exists.')
            session.add(User(username=username, password_hash=generate_password_hash(password), role='admin', active=True))
        click.echo('Administrator created.')

    return app
