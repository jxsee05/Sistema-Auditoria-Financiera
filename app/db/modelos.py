"""Modelo de datos del sistema (Documento de Requisitos §7).

Ocho tablas:

    clientes, cuentas, lotes, transacciones,
    verdad_referencia, ejecuciones_modelo, alertas, revisiones

Reglas del proyecto aplicadas aquí:
    - RNF-02: `verdad_referencia` se define en este módulo pero SOLO debe
      ser consultada desde `app/evaluacion/`. El detector y la interfaz de
      auditoría nunca la leen.
    - RN-01: una transacción exige cuenta de origen distinta del destino
      y monto mayor que cero (restricciones a nivel de esquema).
    - RN-04: el histórico es de solo agregación; `revisiones` siempre
      agrega filas nuevas, nunca sobreescribe.

Convenciones: nombres en español sin tildes ni ñ (AGENTS.md).
"""

from __future__ import annotations

import enum
from datetime import datetime

from sqlalchemy import (
    JSON,
    CheckConstraint,
    DateTime,
    Enum as SAEnum,
    Float,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Base declarativa de todos los modelos."""


# ---------------------------------------------------------------------------
# Enums (valores guardados en la columna, no los nombres)
# ---------------------------------------------------------------------------

def _valores(enum_cls: type[enum.Enum]) -> list[str]:
    return [m.value for m in enum_cls]


class ModoLote(str, enum.Enum):
    """Origen de las transacciones de un lote (RF-05, RN-05)."""

    manual = "manual"
    escenario = "escenario"
    importado = "importado"


class OrigenDato(str, enum.Enum):
    """Origen de cada transacción del histórico (RF-05, RN-05)."""

    manual = "manual"
    simulado = "simulado"
    importado = "importado"


class EstadoAlerta(str, enum.Enum):
    """Ciclo de vida de una alerta (RF-11)."""

    pendiente = "pendiente"
    confirmada = "confirmada"
    descartada = "descartada"


class DecisionRevision(str, enum.Enum):
    """Decisión del auditor al revisar una alerta (RF-11)."""

    confirmada = "confirmada"
    descartada = "descartada"


class Rol(str, enum.Enum):
    """Roles de acceso al sistema (RF-16)."""

    operador = "operador"          # opera el simulador
    auditor = "auditor"            # detecta, revisa y evalúa
    administrador = "administrador"  # todo, incluida la gestión de usuarios


def columna_enum(tipo: type[enum.Enum], length: int = 20):
    """Tipo Enum portable (guarda strings, funciona en SQLite y PostgreSQL)."""
    return SAEnum(
        tipo,
        native_enum=False,
        length=length,
        values_callable=_valores,
    )


# ---------------------------------------------------------------------------
# Simulador (RF-01 a RF-06)
# ---------------------------------------------------------------------------

class Cliente(Base):
    """Cliente simulado del sistema (RF-01)."""

    __tablename__ = "clientes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre_simulado: Mapped[str] = mapped_column(String(100), nullable=False)
    segmento: Mapped[str | None] = mapped_column(String(50))
    fecha_alta: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=func.now()
    )

    cuentas: Mapped[list["Cuenta"]] = relationship(back_populates="cliente")


class Cuenta(Base):
    """Cuenta bancaria simulada (RF-01)."""

    __tablename__ = "cuentas"
    __table_args__ = (
        CheckConstraint("saldo_inicial >= 0", name="ck_cuentas_saldo"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    cliente_id: Mapped[int] = mapped_column(
        ForeignKey("clientes.id"), nullable=False, index=True
    )
    banco: Mapped[str] = mapped_column(String(50), nullable=False)
    moneda: Mapped[str] = mapped_column(String(3), nullable=False)
    saldo_inicial: Mapped[float] = mapped_column(
        Numeric(14, 2), nullable=False, default=0
    )
    identificador_externo: Mapped[str | None] = mapped_column(String(50), nullable=True)
    fecha_apertura: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=func.now()
    )

    cliente: Mapped[Cliente] = relationship(back_populates="cuentas")


class Lote(Base):
    """Lote de transacciones generado o importado en una operación (RF-05).

    `parametros` guarda la configuración del escenario (JSON) y `semilla`
    la semilla fija, para cumplir RNF-01: mismos parámetros → mismo lote.
    """

    __tablename__ = "lotes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    creado_en: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=func.now()
    )
    modo: Mapped[str] = mapped_column(columna_enum(ModoLote), nullable=False)
    parametros: Mapped[dict | None] = mapped_column(JSON)
    semilla: Mapped[int | None] = mapped_column(Integer)
    tiene_etiquetas: Mapped[bool] = mapped_column(default=False)


class Transaccion(Base):
    """Transacción del histórico, de solo agregación (RN-04).

    Cada fila registra su `lote_id` y su `origen_dato`
    (manual, simulado o importado) según RF-05.
    """

    __tablename__ = "transacciones"
    __table_args__ = (
        # RN-01
        CheckConstraint(
            "cuenta_origen_id <> cuenta_destino_id",
            name="ck_transacciones_origen_distinto",
        ),
        CheckConstraint("monto > 0", name="ck_transacciones_monto_positivo"),
        {"sqlite_autoincrement": True},
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    fecha_hora: Mapped[datetime] = mapped_column(DateTime, nullable=False, index=True)
    cuenta_origen_id: Mapped[int] = mapped_column(
        ForeignKey("cuentas.id"), nullable=False, index=True
    )
    cuenta_destino_id: Mapped[int] = mapped_column(
        ForeignKey("cuentas.id"), nullable=False, index=True
    )
    monto: Mapped[float] = mapped_column(Numeric(14, 2), nullable=False)
    moneda: Mapped[str] = mapped_column(String(3), nullable=False)
    canal: Mapped[str] = mapped_column(String(30), nullable=False)
    tipo_operacion: Mapped[str | None] = mapped_column(String(30))
    lote_id: Mapped[int] = mapped_column(
        ForeignKey("lotes.id"), nullable=False, index=True
    )
    origen_dato: Mapped[str] = mapped_column(
        columna_enum(OrigenDato), nullable=False
    )


# ---------------------------------------------------------------------------
# Evaluación (RNF-02: acceso restringido)
# ---------------------------------------------------------------------------

class VerdadReferencia(Base):
    """Etiquetas de verdad de las anomalías inyectadas (RF-04, RN-02).

    SOLO la genera el inyector de anomalías y SOLO la lee el módulo
    `app/evaluacion/` (RNF-02). El detector y la interfaz de auditoría
    nunca deben consultar esta tabla.
    """

    __tablename__ = "verdad_referencia"

    transaccion_id: Mapped[int] = mapped_column(
        ForeignKey("transacciones.id"), primary_key=True
    )
    es_anomalia: Mapped[bool] = mapped_column(nullable=False)
    tipologia: Mapped[str | None] = mapped_column(String(50))
    lote_id: Mapped[int] = mapped_column(
        ForeignKey("lotes.id"), nullable=False, index=True
    )


# ---------------------------------------------------------------------------
# Detección (RF-07 a RF-10)
# ---------------------------------------------------------------------------

class EjecucionModelo(Base):
    """Ejecución del detector con versión, parámetros y rango (RF-10, RNF-04)."""

    __tablename__ = "ejecuciones_modelo"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    fecha: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=func.now()
    )
    version_modelo: Mapped[str] = mapped_column(String(50), nullable=False)
    parametros: Mapped[dict | None] = mapped_column(JSON)
    rango_inicio: Mapped[datetime | None] = mapped_column(DateTime)
    rango_fin: Mapped[datetime | None] = mapped_column(DateTime)
    n_transacciones: Mapped[int | None] = mapped_column(Integer)


class Alerta(Base):
    """Alerta priorizada por riesgo 0–100 (RF-08, RF-09, RN-03).

    `explicacion` guarda las variables que más contribuyen con su valor,
    valor típico y desviación (RF-09).
    """

    __tablename__ = "alertas"
    __table_args__ = (
        CheckConstraint("riesgo >= 0 AND riesgo <= 100", name="ck_alertas_riesgo"),
        UniqueConstraint(
            "ejecucion_id", "transaccion_id", name="uq_alertas_ejecucion_transaccion"
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    ejecucion_id: Mapped[int] = mapped_column(
        ForeignKey("ejecuciones_modelo.id"), nullable=False, index=True
    )
    transaccion_id: Mapped[int] = mapped_column(
        ForeignKey("transacciones.id"), nullable=False, index=True
    )
    riesgo: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False)
    explicacion: Mapped[dict | None] = mapped_column(JSON)
    estado: Mapped[str] = mapped_column(
        columna_enum(EstadoAlerta), nullable=False, default=EstadoAlerta.pendiente.value
    )


class Revision(Base):
    """Decisión del auditor sobre una alerta (RF-11, RN-04).

    Las revisiones solo se agregan: nunca se sobrescriben.
    `segundos_revision` mide el tiempo de revisión (RF-15).
    """

    __tablename__ = "revisiones"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    alerta_id: Mapped[int] = mapped_column(
        ForeignKey("alertas.id"), nullable=False, index=True
    )
    auditor: Mapped[str] = mapped_column(String(100), nullable=False)
    decision: Mapped[str] = mapped_column(
        columna_enum(DecisionRevision), nullable=False
    )
    comentario: Mapped[str | None] = mapped_column(Text)
    fecha: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=func.now()
    )
    segundos_revision: Mapped[int | None] = mapped_column(Integer)


# ---------------------------------------------------------------------------
# Seguridad (RF-16)
# ---------------------------------------------------------------------------

class Usuario(Base):
    """Usuario del sistema con rol (RF-16).

    `hash_password` guarda el resultado de PBKDF2-SHA256 con salt
    aleatorio; la contraseña en claro nunca se almacena.
    """

    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre_usuario: Mapped[str] = mapped_column(
        String(50), nullable=False, unique=True, index=True
    )
    hash_password: Mapped[str] = mapped_column(String(200), nullable=False)
    rol: Mapped[str] = mapped_column(columna_enum(Rol), nullable=False)
    fecha_creacion: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=func.now()
    )
