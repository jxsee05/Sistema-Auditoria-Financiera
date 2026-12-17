"""Pruebas de integración de la API.

`api` arranca con base en memoria y sin tocar `data/auditoria.db`.
"""

from __future__ import annotations

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.api import main as api_main
from app.db.modelos import Base
from app.db.sesion import obtener_sesion


@pytest.fixture()
def bd() -> Iterator[Session]:
    """Sesión sobre SQLite en memoria con el esquema completo."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    sesion = sessionmaker(bind=engine)()
    try:
        yield sesion
    finally:
        sesion.close()
        engine.dispose()


@pytest.fixture()
def api(bd: Session, monkeypatch) -> Iterator[TestClient]:
    """Cliente de prueba con la sesión en memoria inyectada.

    RF-16: arranca con bootstrap del primer administrador y login, de
    modo que todas las pruebas existentes corren con rol administrador.
    """
    monkeypatch.setattr(api_main, "crear_bd", lambda: None)
    api_main.app.dependency_overrides[obtener_sesion] = lambda: bd
    with TestClient(api_main.app) as cliente:
        bootstrap = cliente.post(
            "/auth/usuarios",
            json={
                "nombre_usuario": "admin",
                "password": "clave-de-prueba",
                "rol": "administrador",
            },
        )
        assert bootstrap.status_code == 201, bootstrap.text
        login = cliente.post(
            "/auth/login",
            json={"nombre_usuario": "admin", "password": "clave-de-prueba"},
        )
        assert login.status_code == 200, login.text
        cliente.headers.update(
            {"Authorization": f"Bearer {login.json()['token']}"}
        )
        yield cliente
    api_main.app.dependency_overrides.clear()
