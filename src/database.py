import psycopg
from settings import Settings
from pathlib import Path


def get_connection(settings: Settings):
    return psycopg.connect(
        host=settings.postgres_db_host,
        port=settings.postgres_db_port,
        dbname=settings.postgres_db,
        user=settings.postgres_user,
        password=settings.postgres_password,
    )


def initialize_database(settings: Settings):
    schema_path = Path(__file__).with_name("schema.sql")
    schema = schema_path.read_text()

    with get_connection(settings) as conn:
        conn.execute(schema)
