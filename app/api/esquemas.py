"""Esquemas de entrada y salida de la API (Pydantic).

Tipos laxos en montos e ids: las reglas de negocio (RN-01 a RN-05) se
validan en `app/simulador/` para responder mensajes en español (RNF-05).
"""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict


# ---------------------------------------------------------------------------
# RF-01: clientes y cuentas
# ---------------------------------------------------------------------------

class CuentaEntrada(BaseModel):
    banco: str
    moneda: str
    saldo_inicial: float = 0.0


class ClienteEntrada(BaseModel):
    nombre_simulado: str
    segmento: str | None = None
    cuentas: list[CuentaEntrada]


class CuentaSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    cliente_id: int
    banco: str
    moneda: str
    saldo_inicial: float
    fecha_apertura: datetime


class ClienteSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre_simulado: str
    segmento: str | None
    fecha_alta: datetime
    cuentas: list[CuentaSalida] = []


# ---------------------------------------------------------------------------
# RF-02: transacción manual
# ---------------------------------------------------------------------------

class TransaccionEntrada(BaseModel):
    cuenta_origen_id: int
    cuenta_destino_id: int
    monto: float
    moneda: str
    canal: str
    fecha_hora: datetime
    tipo_operacion: str | None = None


class TransaccionSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    fecha_hora: datetime
    cuenta_origen_id: int
    cuenta_destino_id: int
    monto: float
    moneda: str
    canal: str
    tipo_operacion: str | None
    lote_id: int
    origen_dato: str


# ---------------------------------------------------------------------------
# RF-03: generación de lotes por escenario
# ---------------------------------------------------------------------------

class EscenarioEntrada(BaseModel):
    cantidad: int
    inicio: datetime
    fin: datetime
    tasa_anomalias: float = 0.05
    semilla: int = 42
    canal: str = "web"
    tipo_operacion: str = "transferencia"
    tipologia: str = "monto_atipico"


class LoteSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    creado_en: datetime
    modo: str
    parametros: dict | None
    semilla: int | None
    n_transacciones: int = 0
    n_anomalias: int = 0
