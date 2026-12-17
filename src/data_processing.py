"""
Carga, validación y preparación de datos transaccionales.

El sistema acepta tres datasets con estructuras distintas y las normaliza a un
esquema común:

    transaction_id | timestamp | amount | transaction_type | channel |
    account_id | is_anomaly | anomaly_score | risk_level

`anomaly_score` y `risk_level` los genera el modelo (ver alerts.py) y nunca
deben usarse como variables de entrada.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any

import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# Configuración de los datasets soportados
# ---------------------------------------------------------------------------
# label: columna de referencia. Se usa SOLO para evaluación, jamás como
# variable predictora.


@dataclass(frozen=True)
class DatasetConfig:
    name: str
    label_column: str | None
    id_column: str | None
    timestamp_column: str | None
    amount_column: str
    type_column: str | None = None
    account_column: str | None = None
    channel_column: str | None = None


DATASET_CONFIGS: dict[str, DatasetConfig] = {
    "creditcard": DatasetConfig(
        name="Credit Card Fraud Detection (ULB/Worldline)",
        label_column="Class",
        id_column=None,
        timestamp_column="Time",
        amount_column="Amount",
    ),
    "paysim": DatasetConfig(
        name="PaySim (dinero móvil)",
        label_column="isFraud",
        id_column="nameOrig",
        timestamp_column="step",
        amount_column="amount",
        type_column="type",
        account_column="nameOrig",
    ),
    "ibm_aml": DatasetConfig(
        name="IBM Transactions for AML",
        label_column="Is Laundering",
        id_column=None,
        timestamp_column="Timestamp",
        amount_column="Amount Received",
        type_column="Payment Currency",
        account_column="From Account",
    ),
}


@dataclass
class ValidationReport:
    """Resultado de la validación de un dataset cargado."""

    ok: bool
    n_rows: int
    n_cols: int
    missing_required: list[str] = field(default_factory=list)
    duplicates: int = 0
    null_counts: dict[str, int] = field(default_factory=dict)
    negative_amounts: int = 0
    label_present: bool = False
    label_distribution: dict[str, int] = field(default_factory=dict)
    messages: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "ok": self.ok,
            "n_rows": self.n_rows,
            "n_cols": self.n_cols,
            "missing_required": self.missing_required,
            "duplicates": self.duplicates,
            "null_counts": self.null_counts,
            "negative_amounts": self.negative_amounts,
            "label_present": self.label_present,
            "label_distribution": self.label_distribution,
            "messages": self.messages,
        }


# ---------------------------------------------------------------------------
# Carga y validación
# ---------------------------------------------------------------------------

def load_dataset(source) -> pd.DataFrame:
    """Carga un dataset desde una ruta local o un archivo subido (file-like).

    - `source`: str/Path (ruta) o archivo binario abierto (p. ej. el
      `UploadedFile` de Streamlit).
    - Detecta el separador CSV (`,` `;` tab) y distingue CSV de Excel.
    """
    import csv as _csv

    # --- Archivo subido (file-like) ---
    if hasattr(source, "read"):
        # Rebobinar: el stream puede haberse consumido en una ejecución previa
        if getattr(source, "seekable", lambda: False)():
            source.seek(0)
        name = str(getattr(source, "name", "") or "").lower()
        if name.endswith((".xlsx", ".xls")):
            return pd.read_excel(source)

        head = source.read(64 * 1024)
        if getattr(source, "seekable", lambda: False)():
            source.seek(0)
        if isinstance(head, bytes):
            head = head.decode("utf-8", errors="replace")
        delimiter = ","
        try:
            delimiter = _csv.Sniffer().sniff(head, delimiters=",;\t|").delimiter
        except _csv.Error:
            pass
        return pd.read_csv(source, sep=delimiter, low_memory=False)

    # --- Ruta local ---
    path = str(source)
    if path.lower().endswith((".xlsx", ".xls")):
        return pd.read_excel(path)
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        head = fh.read(64 * 1024)
    delimiter = ","
    try:
        delimiter = _csv.Sniffer().sniff(head, delimiters=",;\t|").delimiter
    except _csv.Error:
        pass
    return pd.read_csv(path, sep=delimiter, low_memory=False)


def validate_dataset(df: pd.DataFrame, config: DatasetConfig) -> ValidationReport:
    """Comprueba columnas requeridas, duplicados, nulos e importes inválidos."""
    required = [c for c in (config.amount_column,) if c]
    missing = [c for c in required if c not in df.columns]

    report = ValidationReport(
        ok=not missing,
        n_rows=len(df),
        n_cols=df.shape[1],
        missing_required=missing,
    )

    if missing:
        report.messages.append(
            f"Faltan columnas requeridas: {', '.join(missing)}. "
            "Verifica que hayas seleccionado el dataset correcto."
        )
        return report

    report.duplicates = int(df.duplicated().sum())
    if report.duplicates:
        report.messages.append(f"Se detectaron {report.duplicates} registros duplicados.")

    nulls = df.isna().sum()
    report.null_counts = {c: int(v) for c, v in nulls.items() if v > 0}

    amounts = pd.to_numeric(df[config.amount_column], errors="coerce")
    report.negative_amounts = int((amounts < 0).sum())
    if report.negative_amounts:
        report.messages.append(
            f"{report.negative_amounts} importes negativos o inválidos."
        )

    if config.label_column and config.label_column in df.columns:
        report.label_present = True
        dist = df[config.label_column].value_counts(dropna=False)
        report.label_distribution = {str(k): int(v) for k, v in dist.items()}
    else:
        report.messages.append(
            "No se encontró la columna de referencia; "
            "la evaluación con métricas no estará disponible."
        )

    if report.duplicates == 0 and report.negative_amounts == 0:
        report.messages.append("Validación completada sin errores críticos.")

    return report


# ---------------------------------------------------------------------------
# Normalización al esquema común
# ---------------------------------------------------------------------------

def to_common_schema(df: pd.DataFrame, config: DatasetConfig) -> pd.DataFrame:
    """Mapea las columnas reales del dataset al esquema común del sistema."""
    out = pd.DataFrame(index=df.index)

    out["transaction_id"] = (
        df[config.id_column].astype(str)
        if config.id_column and config.id_column in df.columns
        else [f"TX-{i:07d}" for i in range(1, len(df) + 1)]
    )

    if config.timestamp_column and config.timestamp_column in df.columns:
        ts = df[config.timestamp_column]
        # PaySim usa "step" (hora simulada); se conserva como numérico.
        out["timestamp"] = pd.to_datetime(ts, errors="coerce")
        out["step"] = pd.to_numeric(ts, errors="coerce")
    else:
        out["timestamp"] = pd.NaT
        out["step"] = np.nan

    out["amount"] = pd.to_numeric(df[config.amount_column], errors="coerce")

    out["transaction_type"] = (
        df[config.type_column].astype("object")
        if config.type_column and config.type_column in df.columns
        else "desconocido"
    )

    out["channel"] = (
        df[config.channel_column].astype("object")
        if config.channel_column and config.channel_column in df.columns
        else "desconocido"
    )

    out["account_id"] = (
        df[config.account_column].astype(str)
        if config.account_column and config.account_column in df.columns
        else "desconocido"
    )

    # Etiqueta de referencia: solo para evaluación, nunca como predictor.
    if config.label_column and config.label_column in df.columns:
        out["is_anomaly"] = pd.to_numeric(
            df[config.label_column], errors="coerce"
        ).fillna(0).astype(int)
    else:
        out["is_anomaly"] = pd.NA

    # Se conservan las columnas V1..V28 de creditcard.csv para el modelado.
    extra = [c for c in df.columns if c not in _mapped_source_columns(config)]
    if extra:
        out = pd.concat([out, df[extra].reset_index(drop=True)], axis=1)

    return out


def _mapped_source_columns(config: DatasetConfig) -> set[str]:
    cols = {config.amount_column}
    for c in (
        config.id_column,
        config.timestamp_column,
        config.type_column,
        config.account_column,
        config.channel_column,
        config.label_column,
    ):
        if c:
            cols.add(c)
    return cols


# ---------------------------------------------------------------------------
# Limpieza
# ---------------------------------------------------------------------------

def clean(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int]]:
    """Elimina duplicados e importes inválidos. Devuelve (datos, conteos).

    Los duplicados se detectan sobre todas las columnas excepto el
    `transaction_id` generado, que es único por construcción.
    """
    stats: dict[str, int] = {}
    out = df.copy()

    subset = [c for c in out.columns if c != "transaction_id"]
    before = len(out)
    out = out.drop_duplicates(subset=subset, keep="first")
    stats["duplicados_quitados"] = before - len(out)

    invalid = out["amount"].isna() | (out["amount"] < 0)
    stats["importes_invalidos"] = int(invalid.sum())
    out = out.loc[~invalid].copy()

    out = out.reset_index(drop=True)
    return out, stats


def prepare_features(
    df: pd.DataFrame, label_column: str = "is_anomaly"
) -> tuple[pd.DataFrame, pd.Series | None]:
    """Construye la matriz de entrada del modelo y la serie de etiquetas.

    - One-hot de variables categóricas bajas dimensionalidad.
    - Descarta identificadores y la columna de etiqueta.
    """
    feature_cols = [
        c
        for c in ("amount", "step", "transaction_type", "channel")
        if c in df.columns
    ]
    # Columnas numéricas adicionales (p. ej. V1..V28 de creditcard.csv)
    numeric_extra = [
        c
        for c in df.columns
        if c not in feature_cols + [label_column, "transaction_id", "timestamp", "is_anomaly"]
        and pd.api.types.is_numeric_dtype(df[c])
    ]

    X = df[feature_cols + numeric_extra].copy()

    cat_cols = [c for c in ("transaction_type", "channel") if c in X.columns]
    for col in cat_cols:
        # Solo se codifican categorías frecuentes para no explotar en cardinalidad
        top = X[col].value_counts().head(20).index
        X[col] = X[col].where(X[col].isin(top), "otro")
    if cat_cols:
        X = pd.get_dummies(X, columns=cat_cols, drop_first=True, dtype=float)

    y = None
    if label_column in df.columns and df[label_column].notna().any():
        y = df[label_column].astype(int)

    # Imputación simple de numéricos con la mediana
    X = X.fillna(X.median(numeric_only=True))
    return X, y


def timed(fn, *args, **kwargs):
    """Ejecuta una función y devuelve (resultado, segundos_transcurridos)."""
    start = time.perf_counter()
    result = fn(*args, **kwargs)
    return result, time.perf_counter() - start
