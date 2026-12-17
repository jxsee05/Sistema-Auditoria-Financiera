"""API FastAPI del sistema (punto de entrada S0).

Arranque local:  uvicorn app.api.main:app --reload
El esquema de la base de datos se crea al iniciar.
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routers.simulador import router as router_simulador
from app.api.routers.deteccion import router as router_deteccion
from app.api.routers.auditoria import router as router_auditoria
from app.api.routers.evaluacion import router as router_evaluacion
from app.api.routers.auth import router as router_auth
from app.db.sesion import crear_bd


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    """Al arrancar: crea las tablas del esquema si no existen (RF-16: usuarios)."""
    crear_bd()
    yield


app = FastAPI(
    title="Sistema de Auditoría Financiera",
    description=(
        "Simulador de transacciones bancarias integrado con un módulo de "
        "detección de anomalías para el apoyo a la auditoría digital. "
        "Prototipo académico: las alertas requieren revisión humana y no "
        "constituyen prueba de fraude (RN-03)."
    ),
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(router_simulador)
app.include_router(router_deteccion)
app.include_router(router_auditoria)
app.include_router(router_evaluacion)
app.include_router(router_auth)


@app.get("/health")
def health() -> dict[str, str]:
    """Verificación de que la API está viva (S0)."""
    return {"estado": "ok", "servicio": "api-auditoria"}
