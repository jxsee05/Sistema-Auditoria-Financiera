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
    # RF-04: casos parecidos en lo normal y parámetros de la tipología.
    proporcion_noche: float = 0.15
    proporcion_monto_alto: float = 0.05
    parametros_tipologia: dict | None = None


class LoteSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    creado_en: datetime
    modo: str
    parametros: dict | None
    semilla: int | None
    n_transacciones: int = 0
    n_anomalias: int = 0


# ---------------------------------------------------------------------------
# RF-07 / RF-08: detección
# ---------------------------------------------------------------------------

class DeteccionEntrada(BaseModel):
    """Filtro (lote o rango) más parámetros del modelo (RF-07)."""

    lote_id: int | None = None
    rango_inicio: datetime | None = None
    rango_fin: datetime | None = None
    semilla: int = 42
    n_estimators: int = 200
    contamination: float = 0.05
    k_alertas: int = 50
    ventana_velocidad_min: int = 60


class EjecucionSalida(BaseModel):
    ejecucion_id: int
    version_modelo: str
    n_transacciones: int
    n_alertas: int
    rango_inicio: datetime | None
    rango_fin: datetime | None


class EjecucionDetalleSalida(BaseModel):
    """RF-10: cada ejecución consultable con versión, parámetros y rango."""

    ejecucion_id: int
    fecha: datetime
    version_modelo: str
    parametros: dict | None
    rango_inicio: datetime | None
    rango_fin: datetime | None
    n_transacciones: int | None
    n_alertas: int


class AlertaSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ejecucion_id: int
    transaccion_id: int
    riesgo: float
    estado: str
    explicacion: dict | None = None


# ---------------------------------------------------------------------------
# RF-11: revisión del auditor
# ---------------------------------------------------------------------------

class RevisionEntrada(BaseModel):
    auditor: str
    decision: str  # "confirmada" | "descartada"
    comentario: str | None = None
    segundos_revision: int | None = None


class RevisionSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    alerta_id: int
    auditor: str
    decision: str
    comentario: str | None
    fecha: datetime
    segundos_revision: int | None


# ---------------------------------------------------------------------------
# RF-14: evaluación del detector
# ---------------------------------------------------------------------------

class EvaluacionEntrada(BaseModel):
    ejecucion_id: int


class EvaluacionSalida(BaseModel):
    """Métricas del detector y de las líneas base (RF-14)."""

    ejecucion_id: int
    lote_id: int
    version_modelo: str
    version_actual: str
    version_coincide: bool
    parametros: dict
    n_transacciones: int
    n_anomalias: int
    detector: dict
    linea_base_monto: dict
    linea_base_reglas: dict
    recall_por_tipologia: dict
    alertas_guardadas_coinciden: bool
    aviso: str | None = None


# ---------------------------------------------------------------------------
# RF-15: indicadores operativos de la auditoría
# ---------------------------------------------------------------------------

class OperativaSalida(BaseModel):
    ejecucion_id: int
    tasa_base: float
    n_transacciones: int
    k_alertas: int
    tp_detector: int
    pct_transacciones_a_revisar: float
    tiempo_revision_promedio_seg: float | None
    esfuerzo_muestreo: float
    reduccion_vs_muestreo: float | None
    nota: str | None = None


# ---------------------------------------------------------------------------
# RF-12: dashboard
# ---------------------------------------------------------------------------

class DashboardSalida(BaseModel):
    indicadores: dict
    distribucion_riesgo: list[dict]
    alertas_por_canal: dict
    alertas_por_hora: dict


# ---------------------------------------------------------------------------
# RF-16: autenticación y roles
# ---------------------------------------------------------------------------

class LoginEntrada(BaseModel):
    nombre_usuario: str
    password: str


class LoginSalida(BaseModel):
    token: str
    nombre_usuario: str
    rol: str


class UsuarioEntrada(BaseModel):
    nombre_usuario: str
    password: str
    rol: str


class UsuarioSalida(BaseModel):
    id: int
    nombre_usuario: str
    rol: str
