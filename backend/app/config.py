import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import URL, create_engine, event
from sqlalchemy.orm import sessionmaker


ROOT = Path(__file__).resolve().parents[1]


def make_engine(database_url=None):
    load_dotenv(ROOT / '.env')
    url = database_url or os.getenv('DATABASE_URL')
    if url and url.startswith('sqlite:'):
        engine = create_engine(url)

        @event.listens_for(engine, 'connect')
        def enable_foreign_keys(connection, record):
            cursor = connection.cursor()
            cursor.execute('PRAGMA foreign_keys=ON')
            cursor.close()

        return engine
    if url:
        raise RuntimeError('DATABASE_URL призначений лише для локальної SQLite демонстрації.')
    keys = ('DB_HOST', 'DB_PORT', 'DB_NAME', 'DB_USER', 'DB_PASSWORD', 'DB_SSL_CA')
    missing = [key for key in keys if not os.getenv(key)]
    if missing:
        raise RuntimeError('Відсутні параметри .env: ' + ', '.join(missing))
    ca = Path(os.environ['DB_SSL_CA'])
    if not ca.is_absolute():
        ca = ROOT / ca
    if not ca.is_file():
        raise RuntimeError(f'Не знайдено сертифікат AWS RDS: {ca}')
    url = URL.create('mysql+pymysql', username=os.environ['DB_USER'], password=os.environ['DB_PASSWORD'], host=os.environ['DB_HOST'], port=int(os.environ['DB_PORT']), database=os.environ['DB_NAME'], query={'charset': 'utf8mb4'})
    return create_engine(url, pool_pre_ping=True, pool_recycle=1800, isolation_level='READ COMMITTED', connect_args={'ssl_ca': str(ca), 'ssl_verify_cert': True, 'ssl_verify_identity': True, 'connect_timeout': 10})


def make_session_factory(engine):
    return sessionmaker(bind=engine, expire_on_commit=False)
