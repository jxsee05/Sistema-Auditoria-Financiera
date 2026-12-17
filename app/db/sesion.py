"""Sesión y creación del esquema de la base de datos (RNF-07).

SQLite por defecto (`data/auditoria.db`, fuera de Git). La URL se puede
sobreescribir con la variable de entorno `DATABASE_URL` (RNF-09: sin
secretos en el repositorio).
"""

from __future__ import annotations

import os
from collections.abc import Iterator

from sqlalchemy import create_engine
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


def obtener_sesion() -> Iterator[Session]:
    """Dependencia de FastAPI: sesión por petición (la usará S1)."""
    sesion = SessionLocal()
    try:
        yield sesion
    finally:
        sesion.close()
