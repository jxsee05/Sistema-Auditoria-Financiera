"""Cliente HTTP de la API FastAPI para la interfaz Streamlit (RNF-05).

La interfaz nunca toca la base de datos directamente: consume la API
(arquitectura del Documento de Requisitos §2.2). La URL base se
configura con la variable de entorno `API_URL` (RNF-09).

Las funciones lanzan `ErrorAPI` con el mensaje en español que devolvió
la API; las páginas lo muestran con `st.error`.

Se añadió (RF-16) soporte de sesión de token Bearer para que la
interfaz pueda autenticarse contra la API sin necesidad de tocar código.
"""

from __future__ import annotations

import os

import requests

URL_BASE = os.getenv("API_URL", "http://127.0.0.1:8000")

# ---------------------------------------------------------------------------
# RF-16: sesión de token (opcional; si no se setting, la API acepta
# todas las peticiones tal como antes, para no romper el flujo existente).
# ---------------------------------------------------------------------------

_token: str | None = None  # noqa: E704  (módulo-level, controlado por Inicio.py)


def fijar_token(token: str) -> None:
    """Establece el token Bearer que se adjuntará a todas las peticiones."""
    global _token
    _token = token


def _obtener_token() -> str | None:
    return _token


# ---------------------------------------------------------------------------
# Aviso fijo de RN-03 mostrado en toda la interfaz.
# ---------------------------------------------------------------------------

AVISO_RN03 = (
    "Una alerta NO es prueba de fraude: requiere revisión de un auditor (RN-03)."
)


class ErrorAPI(Exception):
    """Error de comunicación o de negocio devuelto por la API."""


def _traducir(respuesta: requests.Response) -> ErrorAPI:
    try:
        detalle = respuesta.json().get("detail", respuesta.text)
    except ValueError:
        detalle = respuesta.text or f"HTTP {respuesta.status_code}"
    return ErrorAPI(str(detalle))


def _get(ruta: str, **params) -> dict | list:
    try:
        headers = {}
        if _token:
            headers["Authorization"] = f"Bearer {_token}"
        respuesta = requests.get(f"{URL_BASE}{ruta}", params=params, timeout=30, headers=headers)
    except requests.ConnectionError as error:
        raise ErrorAPI(
            "No se pudo conectar con la API. Ejecute "
            "`uvicorn app.api.main:app --reload` o `docker compose up`."
        ) from error
    if not respuesta.ok:
        raise _traducir(respuesta)
    return respuesta.json()


def _post(ruta: str, cuerpo: dict) -> dict | list:
    try:
        headers = {}
        if _token:
            headers["Authorization"] = f"Bearer {_token}"
        respuesta = requests.post(f"{URL_BASE}{ruta}", json=cuerpo, timeout=60, headers=headers)
    except requests.ConnectionError as error:
        raise ErrorAPI(
            "No se pudo conectar con la API. Ejecute "
            "`uvicorn app.api.main:app --reload` o `docker compose up`."
        ) from error
    if not respuesta.ok:
        raise _traducir(respuesta)
    return respuesta.json()


def _get_texto(ruta: str, **params) -> str:
    """GET que devuelve el cuerpo como texto (CSV, RF-13)."""
    try:
        headers = {}
        if _token:
            headers["Authorization"] = f"Bearer {_token}"
        respuesta = requests.get(f"{URL_BASE}{ruta}", params=params, timeout=30, headers=headers)
    except requests.ConnectionError as error:
        raise ErrorAPI(
            "No se pudo conectar con la API. Ejecute "
            "`uvicorn app.api.main:app --reload` o `docker compose up`."
        ) from error
    if not respuesta.ok:
        raise _traducir(respuesta)
    return respuesta.text


# ---------------------------------------------------------------------------
# Simulador (RF-01 a RF-03)
# ---------------------------------------------------------------------------

def crear_cliente(nombre: str, banco: str, moneda: str, saldo: float,
                  segmento: str | None = None) -> dict:
    return _post(
        "/simulador/clientes",
        {
            "nombre_simulado": nombre,
            "segmento": segmento or None,
            "cuentas": [
                {"banco": banco, "moneda": moneda, "saldo_inicial": saldo}
            ],
        },
    )


def listar_clientes() -> list[dict]:
    return _get("/simulador/clientes")


def registrar_transaccion(origen_id: int, destino_id: int, monto: float,
                          moneda: str, canal: str, fecha_hora: str) -> dict:
    return _post(
        "/simulador/transacciones",
        {
            "cuenta_origen_id": origen_id,
            "cuenta_destino_id": destino_id,
            "monto": monto,
            "moneda": moneda,
            "canal": canal,
            "fecha_hora": fecha_hora,
        },
    )


def generar_lote(cantidad: int, inicio: str, fin: str, tasa: float,
                 semilla: int, canal: str, tipologia: str = "monto_atipico") -> dict:
    return _post(
        "/simulador/lotes",
        {
            "cantidad": cantidad,
            "inicio": inicio,
            "fin": fin,
            "tasa_anomalias": tasa,
            "semilla": semilla,
            "canal": canal,
            "tipologia": tipologia,
        },
    )


def historial(limite: int = 200) -> list[dict]:
    return _get("/simulador/transacciones", limite=limite)


# ---------------------------------------------------------------------------
# Detección (RF-07, RF-08, RF-10, RF-12)
# ---------------------------------------------------------------------------

def ejecutar_deteccion(**filtros) -> dict:
    return _post("/deteccion/ejecutar", filtros)


def listar_ejecuciones() -> list[dict]:
    return _get("/deteccion/ejecuciones")


def listar_alertas(ejecucion_id: int) -> list[dict]:
    return _get("/deteccion/alertas", ejecucion_id=ejecucion_id)


def dashboard(ejecucion_id: int | None = None) -> dict:
    params = {"ejecucion_id": ejecucion_id} if ejecucion_id else {}
    return _get("/deteccion/dashboard", **params)


# ---------------------------------------------------------------------------
# Auditoría (RF-11)
# ---------------------------------------------------------------------------

def revisar_alerta(alerta_id: int, auditor: str, decision: str,
                   comentario: str | None, segundos: int | None) -> dict:
    return _post(
        f"/auditoria/alertas/{alerta_id}/revisiones",
        {
            "auditor": auditor,
            "decision": decision,
            "comentario": comentario or None,
            "segundos_revision": segundos,
        },
    )


def historial_revisiones(alerta_id: int) -> list[dict]:
    return _get(f"/auditoria/alertas/{alerta_id}/revisiones")


def exportar_alertas(ejecucion_id: int) -> str:
    """CSV de las alertas de la ejecución para descarga (RF-13)."""
    return _get_texto("/deteccion/alertas/exportar", ejecucion_id=ejecucion_id)


# ---------------------------------------------------------------------------
# Evaluación (RF-14, RF-15)
# ---------------------------------------------------------------------------

def evaluar(ejecucion_id: int) -> dict:
    """Métricas del detector y de las líneas base (RF-14)."""
    return _post("/evaluacion/ejecutar", {"ejecucion_id": ejecucion_id})


def operativa(ejecucion_id: int, tasa_base: float | None = None) -> dict:
    """Indicadores operativos: % a revisar, tiempo y reducción (RF-15)."""
    params: dict = {"ejecucion_id": ejecucion_id}
    if tasa_base is not None:
        params["tasa_base"] = tasa_base
    return _get("/evaluacion/operativa", **params)
