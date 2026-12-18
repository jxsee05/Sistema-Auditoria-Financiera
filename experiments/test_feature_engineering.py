from __future__ import annotations

import numpy as np
import pandas as pd

from experiments.run_feature_ablation import past_novelty, past_pair_features, prepare


def test_beneficiary_features_use_only_past_transactions():
    origins = np.array(["A", "A", "A", "A"])
    destinations = np.array(["B", "B", "C", "B"])
    order = np.array([1, 2, 3, 4])
    new, counts = past_pair_features(origins, destinations, order)
    assert new.tolist() == [1, 0, 1, 0]
    assert counts.tolist() == [0, 1, 0, 2]


def test_currency_novelty_uses_origin_history():
    origins = np.array(["A", "A", "A", "B"])
    currencies = np.array(["USD", "USD", "EUR", "USD"])
    order = np.array([1, 2, 3, 4])
    assert past_novelty(origins, currencies, order).tolist() == [1, 0, 1, 1]


def test_prepare_removes_constant_beneficiary_features_from_metadata(tmp_path):
    # Every origin-destination pair is unique, so novelty is always 1 and
    # previous-pair count is always 0. Both features should be removed safely.
    sample = pd.DataFrame({
        "step": [1, 2, 3, 4, 5, 6],
        "type": ["TRANSFER"] * 6,
        "amount": [10, 20, 30, 40, 50, 60],
        "nameOrig": [f"origin-{i}" for i in range(6)],
        "nameDest": [f"dest-{i}" for i in range(6)],
        "oldbalanceOrg": [100, 90, 80, 70, 60, 50],
        "newbalanceOrig": [90, 70, 50, 30, 10, 0],
        "oldbalanceDest": [0, 0, 0, 0, 0, 0],
        "newbalanceDest": [10, 20, 30, 40, 50, 60],
        "isFraud": [0, 0, 0, 0, 1, 0],
    })
    path = tmp_path / "paysim.csv"
    sample.to_csv(path, index=False)

    features, _, metadata = prepare(path, max_rows=None)

    assert "new_beneficiary" not in features.columns
    assert "origin_destination_prior_count" not in features.columns
    assert metadata["beneficiary_features"] == []
    assert all(name in features.columns for name in metadata["base_features"])
