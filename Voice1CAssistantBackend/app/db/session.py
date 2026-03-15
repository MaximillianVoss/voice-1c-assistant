from __future__ import annotations

from collections.abc import Generator
from functools import lru_cache

from pgvector.psycopg import register_vector
from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import get_settings


class Base(DeclarativeBase):
    pass


@lru_cache
def get_engine():
    settings = get_settings()
    engine = create_engine(
        settings.sqlalchemy_database_uri,
        future=True,
        pool_pre_ping=True,
    )

    @event.listens_for(engine, "connect")
    def _register_vector(dbapi_connection, _connection_record) -> None:
        try:
            register_vector(dbapi_connection)
        except Exception:
            pass

    return engine


SessionLocal = sessionmaker(
    bind=get_engine(),
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
)


def get_db() -> Generator[Session, None, None]:
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def init_db() -> None:
    from app.db.models import KnowledgeChunk, KnowledgeDocument  # noqa: F401

    engine = get_engine()
    with engine.begin() as connection:
        connection.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
    Base.metadata.create_all(bind=engine)


def is_database_available() -> bool:
    try:
        with get_engine().connect() as connection:
            connection.execute(text("SELECT 1"))
        return True
    except Exception:
        return False
