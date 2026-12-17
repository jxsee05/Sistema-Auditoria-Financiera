"""Endpoints de autenticación y gestión de usuarios (RF-16).

- `POST /auth/login`: devuelve un token firmado (8 h).
- `POST /auth/usuarios`: crea usuarios; con la tabla vacía hace el
  bootstrap del primer administrador sin contraseña predefinida, y a
  partir de ahí exige rol administrador.
- `GET /auth/yo`: perfil del token actual.

Los mensajes de error están en español (RNF-05).
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.esquemas import LoginEntrada, LoginSalida, UsuarioEntrada, UsuarioSalida
from app.api.seguridad import (
    CUALQUIER_ROL,
    crear_token,
    hash_password,
    verificar_password,
)
from app.db.modelos import Rol, Usuario
from app.db.sesion import obtener_sesion

router = APIRouter(prefix="/auth", tags=["auth"])

_ROLES_VALIDOS = {rol.value for rol in Rol}


@router.post("/login", response_model=LoginSalida)
def iniciar_sesion(
    datos: LoginEntrada,
    sesion: Session = Depends(obtener_sesion),
) -> LoginSalida:
    """Devuelve un token firmado para el usuario y contraseña dados."""
    usuario = sesion.scalar(
        select(Usuario).where(Usuario.nombre_usuario == datos.nombre_usuario)
    )
    if usuario is None or not verificar_password(
        datos.password, usuario.hash_password
    ):
        raise HTTPException(
            status_code=401, detail="Credenciales inválidas."
        )

    return LoginSalida(
        token=crear_token(usuario.nombre_usuario, usuario.rol),
        nombre_usuario=usuario.nombre_usuario,
        rol=usuario.rol,
    )


@router.post("/usuarios", status_code=201, response_model=UsuarioSalida)
def crear_usuario(
    datos: UsuarioEntrada,
    authorization: str | None = Header(None),
    sesion: Session = Depends(obtener_sesion),
) -> UsuarioSalida:
    """Crea un usuario (RF-16).

    Con la tabla vacía crea el primer administrador (bootstrap, sin
    contraseña predefinida); después solo un administrador puede crear
    usuarios.
    """
    if datos.rol not in _ROLES_VALIDOS:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Rol inválido: '{datos.rol}'. "
                f"Roles válidos: {', '.join(sorted(_ROLES_VALIDOS))}."
            ),
        )
    if not datos.nombre_usuario.strip() or not datos.password:
        raise HTTPException(
            status_code=400,
            detail="El usuario y la contraseña no pueden estar vacíos.",
        )

    hay_usuarios = (sesion.scalar(select(func.count(Usuario.id))) or 0) > 0

    if not hay_usuarios:
        # Bootstrap: el primer usuario debe ser administrador.
        if datos.rol != Rol.administrador.value:
            raise HTTPException(
                status_code=400,
                detail="El primer usuario del sistema debe ser administrador.",
            )
    else:
        # A partir de aquí, solo un administrador crea usuarios.
        from app.api.seguridad import _payload_autorizado

        payload = _payload_autorizado(authorization)
        if payload.get("r") != Rol.administrador.value:
            raise HTTPException(
                status_code=403,
                detail="Solo un administrador puede crear usuarios.",
            )

    usuario = Usuario(
        nombre_usuario=datos.nombre_usuario.strip(),
        hash_password=hash_password(datos.password),
        rol=datos.rol,
    )
    sesion.add(usuario)
    try:
        sesion.flush()
    except IntegrityError as error:
        sesion.rollback()
        raise HTTPException(
            status_code=400,
            detail=f"Ya existe el usuario '{datos.nombre_usuario}'.",
        ) from error

    return UsuarioSalida(
        id=usuario.id,
        nombre_usuario=usuario.nombre_usuario,
        rol=usuario.rol,
    )


@router.get("/yo", response_model=UsuarioSalida)
def usuario_actual(
    payload: dict = Depends(CUALQUIER_ROL),
    sesion: Session = Depends(obtener_sesion),
) -> UsuarioSalida:
    """Perfil del usuario del token actual."""
    usuario = sesion.scalar(
        select(Usuario).where(Usuario.nombre_usuario == payload["u"])
    )
    if usuario is None:
        raise HTTPException(status_code=401, detail="El usuario ya no existe.")
    return UsuarioSalida(
        id=usuario.id,
        nombre_usuario=usuario.nombre_usuario,
        rol=usuario.rol,
    )
