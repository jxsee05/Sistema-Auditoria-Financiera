"""Reproducible M0/M1/M2 feature ablation on IBM AML, PaySim and ULB.

Labels are excluded from model fitting and used only for post-hoc evaluation.
History-dependent features are computed in chronological order using past rows.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import time
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.metrics import average_precision_score, precision_score, recall_score, f1_score, roc_auc_score
from sklearn.preprocessing import StandardScaler

SEEDS = range(42, 52)
CHUNK_SIZE = 100_000
N_ESTIMATORS = 200
CONTAMINATION = 0.05


def norm(value: str) -> str:
    return re.sub(r"[^a-z0-9]", "", str(value).lower())


def find_col(columns, *names):
    by_norm = {norm(c): c for c in columns}
    return next((by_norm[norm(n)] for n in names if norm(n) in by_norm), None)


def read_csv_bounded(path: Path, max_rows: int | None, seed: int) -> pd.DataFrame:
    """Chunked CSV reader; optional uniform reservoir-by-random-priority sample."""
    header = pd.read_csv(path, nrows=0).columns.tolist()
    label = find_col(header, "Class", "isFraud", "Is Laundering")
    if label is None:
        raise ValueError(f"No se reconoce la etiqueta de {path.name}: {header}")
    keep = {
        "timestamp", "time", "step", "amount", "amountpaid", "amountreceived",
        "paymentcurrency", "receivingcurrency", "currency", "nameorig", "namedest",
        "account", "account1", "frombank", "tobank", "oldbalanceorg",
        "newbalanceorig", "oldbalancedest", "newbalancedest",
        *(f"v{i}" for i in range(1, 29)),
    }
    usecols = [c for c in header if norm(c) in keep or c == label]
    rng = np.random.default_rng(seed)
    reservoir = None
    seen = 0
    for chunk in pd.read_csv(path, usecols=usecols, chunksize=CHUNK_SIZE, low_memory=False):
        if max_rows is None:
            reservoir = chunk if reservoir is None else pd.concat([reservoir, chunk], ignore_index=True)
            continue
        # Independent random priorities produce a uniform sample over the entire file.
        keys = rng.random(len(chunk))
        chunk = chunk.copy()
        chunk["__sample_key"] = keys
        if reservoir is not None:
            chunk = pd.concat([reservoir, chunk], ignore_index=True)
        reservoir = chunk.nsmallest(max_rows, "__sample_key").reset_index(drop=True)
        seen += len(keys)
    if reservoir is None or reservoir.empty:
        raise ValueError(f"CSV vacío: {path}")
    if "__sample_key" in reservoir:
        reservoir = reservoir.drop(columns="__sample_key")
    return reservoir.reset_index(drop=True)


def past_novelty(origins: np.ndarray, values: np.ndarray, order: np.ndarray) -> np.ndarray:
    out = np.zeros(len(origins), dtype=np.int8)
    history: dict[str, set[str]] = {}
    for i in np.argsort(order, kind="stable"):
        origin, value = str(origins[i]), str(values[i])
        seen = history.setdefault(origin, set())
        out[i] = int(value not in seen)
        seen.add(value)
    return out


def past_pair_features(origins: np.ndarray, destinations: np.ndarray, order: np.ndarray):
    novel = np.zeros(len(origins), dtype=np.int8)
    count = np.zeros(len(origins), dtype=np.int32)
    history: dict[tuple[str, str], int] = {}
    for i in np.argsort(order, kind="stable"):
        pair = (str(origins[i]), str(destinations[i]))
        count[i] = history.get(pair, 0)
        novel[i] = int(count[i] == 0)
        history[pair] = int(count[i]) + 1
    return novel, count


def prepare(path: Path, max_rows: int | None):
    raw = read_csv_bounded(path, max_rows, 2026)
    cols = raw.columns.tolist()
    label_col = find_col(cols, "Class", "isFraud", "Is Laundering")
    y = (pd.to_numeric(raw[label_col], errors="coerce").fillna(0).to_numpy() > 0).astype(int)
    x = pd.DataFrame(index=raw.index)

    amount = find_col(cols, "Amount")
    amount_paid = find_col(cols, "Amount Paid")
    amount_received = find_col(cols, "Amount Received")
    amount_col = amount or amount_paid or amount_received
    if amount_col:
        amount_values = pd.to_numeric(raw[amount_col], errors="coerce").fillna(0).clip(lower=0)
        x["amount"] = amount_values
        x["log_amount"] = np.log1p(amount_values)
    if amount_paid and amount_received:
        paid = pd.to_numeric(raw[amount_paid], errors="coerce").fillna(0).clip(lower=0)
        received = pd.to_numeric(raw[amount_received], errors="coerce").fillna(0).clip(lower=0)
        x["paid_received_log_ratio"] = np.log1p(paid) - np.log1p(received)

    time_col = find_col(cols, "Timestamp", "Time", "step")
    if time_col:
        if norm(time_col) == "timestamp":
            dt = pd.to_datetime(raw[time_col], errors="coerce", utc=True)
            x["hour"] = dt.dt.hour.fillna(0)
            x["weekday"] = dt.dt.dayofweek.fillna(0)
            order = dt.astype("int64").where(dt.notna(), np.arange(len(raw))).to_numpy()
        else:
            t = pd.to_numeric(raw[time_col], errors="coerce").fillna(0)
            # PaySim's step and ULB's Time are elapsed-time indices, not
            # clock-hour / weekday fields. Preserve elapsed time as a feature
            # without inventing calendar semantics.
            x["elapsed_time"] = t
            order = t.to_numpy()
    else:
        order = np.arange(len(raw))

    # PaySim account balance context.
    for alias, feature in [
        ("oldbalanceOrg", "origin_balance_before"), ("newbalanceOrig", "origin_balance_after"),
        ("oldbalanceDest", "destination_balance_before"), ("newbalanceDest", "destination_balance_after"),
    ]:
        c = find_col(cols, alias)
        if c:
            x[feature] = pd.to_numeric(raw[c], errors="coerce").fillna(0)

    # ULB/Worldline anonymized principal components.
    for c in cols:
        if re.fullmatch(r"V\d+", str(c), flags=re.I):
            x[c.upper()] = pd.to_numeric(raw[c], errors="coerce").fillna(0)

    # Identify transaction counterparties.
    if find_col(cols, "From Bank") and find_col(cols, "To Bank"):
        origin = raw[find_col(cols, "From Bank")].astype(str) + ":" + raw[find_col(cols, "Account")].astype(str)
        destination = raw[find_col(cols, "To Bank")].astype(str) + ":" + raw[find_col(cols, "Account.1")].astype(str)
    else:
        origin_col = find_col(cols, "nameOrig", "Account")
        dest_col = find_col(cols, "nameDest", "Account.1")
        origin = raw[origin_col].astype(str) if origin_col else None
        destination = raw[dest_col].astype(str) if dest_col else None
    counterparties = origin is not None and destination is not None

    # M1: currency features, when the source dataset actually contains currency.
    pay_currency = find_col(cols, "Payment Currency", "currency")
    receive_currency = find_col(cols, "Receiving Currency")
    currency_available = bool(pay_currency or receive_currency)
    currency_features = []
    if pay_currency and receive_currency:
        x["currency_mismatch"] = raw[pay_currency].astype(str).ne(raw[receive_currency].astype(str)).astype(int)
        currency_features.append("currency_mismatch")
    if currency_available and origin is not None:
        c = pay_currency or receive_currency
        x["currency_novel_for_origin"] = past_novelty(
            origin.to_numpy(), raw[c].fillna("UNKNOWN").astype(str).to_numpy(), order
        )
        currency_features.append("currency_novel_for_origin")

    # M2: recipient novelty and prior pair frequency.
    beneficiary_features = []
    beneficiary_available = counterparties
    if counterparties:
        new, prior = past_pair_features(origin.to_numpy(), destination.to_numpy(), order)
        x["new_beneficiary"] = new
        x["origin_destination_prior_count"] = prior
        beneficiary_features = ["new_beneficiary", "origin_destination_prior_count"]

    x = x.replace([np.inf, -np.inf], np.nan).fillna(0)

    # A feature can be constant in a particular sample (especially when
    # transactions are sampled). Remove constants and synchronize the feature
    # groups before constructing M0/M1/M2.
    variable_columns = set(x.columns[x.nunique(dropna=False) > 1])
    x = x.loc[:, [c for c in x.columns if c in variable_columns]]
    currency_features = [c for c in currency_features if c in variable_columns]
    beneficiary_features = [c for c in beneficiary_features if c in variable_columns]
    excluded = set(currency_features + beneficiary_features)
    base_features = [c for c in x.columns if c not in excluded]
    metadata = {
        "rows": len(x), "positive": int(y.sum()), "label": label_col,
        "currency_available": currency_available,
        "beneficiary_available": beneficiary_available,
        "base_features": base_features, "currency_features": currency_features,
        "beneficiary_features": beneficiary_features,
    }
    x["__order"] = order
    x["__row"] = np.arange(len(x))
    return x, y, metadata


def metrics_at_k(y, scores, k):
    k = min(max(int(k), 1), len(y))
    selected = np.argsort(scores, kind="stable")[-k:]
    pred = np.zeros(len(y), dtype=int)
    pred[selected] = 1
    return {
        "k": k,
        "precision_at_k": precision_score(y, pred, zero_division=0),
        "recall_at_k": recall_score(y, pred, zero_division=0),
        "f1_at_k": f1_score(y, pred, zero_division=0),
        "true_positives_at_k": int(y[selected].sum()),
    }


def run_dataset(path: Path, output: Path, max_rows: int | None) -> pd.DataFrame:
    frame, y, meta = prepare(path, max_rows)
    ordered = frame.sort_values("__order", kind="stable")
    y = y[ordered["__row"].to_numpy()]
    ordered = ordered.drop(columns=["__order", "__row"]).reset_index(drop=True)
    split = int(len(ordered) * 0.70)
    if split < 100 or len(ordered) - split < 50:
        raise ValueError(f"{path.name}: muestra insuficiente para split temporal 70/30.")
    y_test = y[split:]
    if np.unique(y_test).size < 2:
        raise ValueError(f"{path.name}: el bloque de prueba no contiene ambas clases.")

    base = meta["base_features"]
    variants = {"M0": base}
    if meta["currency_available"] and meta["currency_features"]:
        variants["M1"] = base + meta["currency_features"]
        if meta["beneficiary_features"]:
            variants["M2"] = base + meta["currency_features"] + meta["beneficiary_features"]
    elif meta["beneficiary_features"]:
        # PaySim has no currency fields; compare M0 directly with beneficiary M2.
        variants["M2"] = base + meta["beneficiary_features"]

    # Validate feature references before pandas column selection.
    for model_name, feature_list in variants.items():
        missing = [feature for feature in feature_list if feature not in ordered.columns]
        if missing:
            raise RuntimeError(
                f"{model_name}: faltan características tras el preprocesamiento: {missing}"
            )
        if not feature_list:
            raise ValueError(f"{model_name}: no quedaron características variables.")

    records = []
    for variant, features in variants.items():
        X_train = ordered.loc[:split - 1, features].astype(float)
        X_test = ordered.loc[split:, features].astype(float)
        for seed in SEEDS:
            scaler = StandardScaler()
            started = time.perf_counter()
            train_scaled = scaler.fit_transform(X_train)
            test_scaled = scaler.transform(X_test)
            detector = IsolationForest(
                n_estimators=N_ESTIMATORS, contamination=CONTAMINATION,
                random_state=seed, n_jobs=-1,
            )
            detector.fit(train_scaled)
            scores = -detector.decision_function(test_scaled)
            elapsed = time.perf_counter() - started
            record = {
                "dataset": path.stem, "variant": variant, "seed": seed,
                "n_features": len(features), "n_train": len(X_train), "n_test": len(X_test),
                "n_positive_test": int(y_test.sum()),
                "roc_auc": roc_auc_score(y_test, scores),
                "pr_auc": average_precision_score(y_test, scores),
                "fit_score_seconds": elapsed,
                "features": json.dumps(features, ensure_ascii=False),
            }
            ks = sorted(set([50, 100, 200, max(1, math.ceil(.01 * len(y_test))),
                             max(1, math.ceil(.05 * len(y_test)))]))
            for k in ks:
                for key, value in metrics_at_k(y_test, scores, k).items():
                    record[f"{key}_{k}"] = value
            records.append(record)

    output.mkdir(parents=True, exist_ok=True)
    runs = pd.DataFrame(records)
    runs.to_csv(output / f"{path.stem}_ablation_runs.csv", index=False)
    summary = runs.groupby(["dataset", "variant"]).agg(
        roc_auc_mean=("roc_auc", "mean"), roc_auc_sd=("roc_auc", "std"),
        pr_auc_mean=("pr_auc", "mean"), pr_auc_sd=("pr_auc", "std"),
        runtime_mean_s=("fit_score_seconds", "mean"),
        runtime_sd_s=("fit_score_seconds", "std"),
    ).reset_index()
    summary.to_csv(output / f"{path.stem}_ablation_summary.csv", index=False)
    (output / f"{path.stem}_metadata.json").write_text(json.dumps({
        **meta, "seed_values": list(SEEDS), "train_fraction": .70,
        "n_estimators": N_ESTIMATORS, "contamination": CONTAMINATION,
        "split": "chronological 70/30", "labels_used_for_training": False,
    }, indent=2, ensure_ascii=False), encoding="utf-8")
    return runs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    parser.add_argument("--output-dir", type=Path, default=Path("reports/ablation"))
    parser.add_argument("--max-rows", type=int, default=None,
                        help="Uniform random row cap; omit for the complete CSV.")
    parser.add_argument("--datasets", nargs="+", default=[
        "HI-Small_Trans.csv", "paysim.csv", "creditcard.csv"
    ])
    args = parser.parse_args()
    results = []
    for name in args.datasets:
        path = args.data_dir / name
        print(f"[RUN] {path}")
        result = run_dataset(path, args.output_dir, args.max_rows)
        results.append(result)
        print(result.groupby("variant")[["roc_auc", "pr_auc", "fit_score_seconds"]].mean())
    pd.concat(results, ignore_index=True).to_csv(
        args.output_dir / "all_datasets_ablation_runs.csv", index=False
    )


if __name__ == "__main__":
    main()
