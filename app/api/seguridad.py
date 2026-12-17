"""Autenticación y control de acceso por roles (RF-16).

Criterio de aceptación:
    Cada rol (operador de simulación, auditor, administrador) solo
    accede a sus funciones.

Diseño (sin dependencias nuevas, solo librería estándar):

- Contraseñas: PBKDF2-SHA256 con salt aleatorio (`hashlib`).
- Token: payload JSON firmado con HMAC-SHA256 (`hmac`, `base64`).
  El secreto viene de la variable de entorno `SECRETO_TOKEN` (regla 6:
  nada de secretos en el repositorio); si no existe, se genera uno
  aleatorio por proceso y los tokens caducan al reiniciar la API.
- Errores en español (RNF-05): 401 sin token o token inválido/expirado,
  403 con rol insuficiente.

Los guards se declaran como dependencias de FastAPI en cada router
(`ROL_OPERADOR`, `ROL_AUDITOR`, `CUALQUIER_ROL`).
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import secrets
import time

from fastapi import Header, HTTPException

from app.db.modelos import Rol

# Duración del token (8 horas).
EXPIRACION_SEGUNDOS = 8 * 60 * 60

# Iteraciones de PBKDF2 (coste alto pero apto para SQLite en local).
_ITERACIONES = 200_000

# Secreto de firma: de entorno o aleatorio por proceso (ver docstring).
_SECRETO = os.getenv("SECRETO_TOKEN", "").encode() or secrets.token_bytes(32)


# ---------------------------------------------------------------------------
# Contraseñas
# ---------------------------------------------------------------------------

def hash_password(password: str) -> str:
    """PBKDF2-SHA256 con salt aleatorio: `pbkdf2$<salt>$<hash>`."""
    salt = secrets.token_hex(16)
    digesto = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), bytes.fromhex(salt), _ITERACIONES
    )
    return f"pbkdf2${salt}${digesto.hex()}"


def verificar_password(password: str, almacenado: str) -> bool:
    """Compara en tiempo constante la contraseña contra el hash."""
    try:
        algoritmo, salt, digesto = almacenado.split("$")
        if algoritmo != "pbkdf2":
            return False
        calculado = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), bytes.fromhex(salt), _ITERACIONES
        )
    except (ValueError, TypeError):
        return False
    return hmac.compare_digest(calculado.hex(), digesto)


# ---------------------------------------------------------------------------
# Tokens firmados (HMAC-SHA256)
# ---------------------------------------------------------------------------

def _codificar(datos: dict) -> str:
    crudo = json.dumps(datos, separators=(",", ":"), ensure_ascii=False)
    return base64.urlsafe_b64encode(crudo.encode("utf-8")).decode().rstrip("=")


def _firma(texto: str) -> str:
    digesto = hmac.new(_SECRETO, texto.encode("utf-8"), hashlib.sha256).digest()
    return base64.urlsafe_b64encode(digesto).decode().rstrip("=")


def crear_token(
    nombre_usuario: str,
    rol: str,
    expiracion: float | None = None,
) -> str:
    """Firma un token con `usuario`, `rol` y fecha de expiración."""
    payload = {
        "u": nombre_usuario,
        "r": rol,
        "e": expiracion
        if expiracion is not None
        else time.time() + EXPIRACION_SEGUNDOS,
    }
    texto = _codificar(payload)
    return f"{texto}.{_firma(texto)}"


def verificar_token(token: str) -> dict | None:
    """Devuelve el payload si la firma es válida y no caducó; si no, None."""
    try:
        texto, firma = token.split(".")
    except ValueError:
        return None
    if not hmac.compare_digest(_firma(texto), firma):
        return None
    try:
        # Añade el relleno base64 que se quitó al codificar.
        crudo = base64.urlsafe_b64decode(texto + "=" * (-len(texto) % 4))
        payload = json.loads(crudo)
    except (ValueError, TypeError):
        return None
    if float(payload.get("e", 0)) < time.time():
        return None
    return payload


# ---------------------------------------------------------------------------
# Dependencias FastAPI
# ---------------------------------------------------------------------------

def _payload_autorizado(authorization: str | None) -> dict:
    """Valida la cabecera Authorization y devuelve el payload o 401/403."""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="Autenticación requerida: falta el token Bearer.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    payload = verificar_token(authorization.removeprefix("Bearer ").strip())
    if payload is None:
        raise HTTPException(
            status_code=401,
            detail="Token inválido o expirado: inicie sesión de nuevo.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return payload


def requiere_rol(*roles: str):
    """Dependencia que exige uno de los `roles` dados (RF-16)."""

    def dependencia(authorization: str | None = Header(None)) -> dict:
        payload = _payload_autorizado(authorization)
        if payload.get("r") not in roles:
            raise HTTPException(
                status_code=403,
                detail=(
                    f"Rol '{payload.get('r')}' sin permiso para esta "
                    f"operación; se requiere: {', '.join(roles)}."
                ),
            )
        return payload

    return dependencia


# Dependencias reutilizadas por los routers.
CUALQUIER_ROL = requiere_rol(
    Rol.operador.value, Rol.auditor.value, Rol.administrador.value
)
ROL_OPERADOR = requiere_rol(Rol.operador.value, Rol.administrador.value)
ROL_AUDITOR = requiere_rol(Rol.auditor.value, Rol.administrador.value)
