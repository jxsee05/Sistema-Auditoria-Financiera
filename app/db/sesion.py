"""Sesión y creación del esquema de la base de datos (RNF-07).

SQLite por defecto (`data/auditoria.db`, fuera de Git). La URL se puede
sobreescribir con la variable de entorno `DATABASE_URL` (RNF-09: sin
secretos en el repositorio).
"""

from __future__ import annotations

import os
from collections.abc import Iterator

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from app.db.modelos import Base

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///data/auditoria.db")

_ESQLITE = DATABASE_URL.startswith("sqlite")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if _ESQLITE else {},
    future=True,
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def crear_bd() -> None:
    """Crea las ocho tablas del esquema si no existen (criterio de S0)."""
    Base.metadata.create_all(engine)
    # RF-06: Migración idempotente para la columna tiene_etiquetas en lotes.
    # create_all no añade columnas a tablas existentes en SQLite;
    # ejecutamos ALTER TABLE si la columna aún no existe.
    from sqlalchemy import inspect as sq_inspect
    inspector = sq_inspect(engine)
    if "lotes" in inspector.get_table_names():
        cols = {c["name"] for c in inspector.get_columns("lotes")}
        if "tiene_etiquetas" not in cols:
            with engine.connect() as conn:
                conn.execute(text("ALTER TABLE lotes ADD COLUMN tiene_etiquetas BOOLEAN NOT NULL DEFAULT FALSE"))
                conn.commit()


def obtener_sesion() -> Iterator[Session]:
    """Dependencia de FastAPI: sesión por petición (la usará S1)."""
    sesion = SessionLocal()
    try:
        yield sesion
    finally:
        sesion.close()
