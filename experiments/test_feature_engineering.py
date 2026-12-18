from __future__ import annotations

import numpy as np

from experiments.run_feature_ablation import _past_novelty, _past_pair_features


def test_beneficiary_features_use_only_past_transactions():
    origins = np.array(["A", "A", "A", "A"])
    destinations = np.array(["B", "B", "C", "B"])
    order = np.array([1, 2, 3, 4])
    new, counts = _past_pair_features(origins, destinations, order)
    assert new.tolist() == [1, 0, 1, 0]
    assert counts.tolist() == [0, 1, 0, 2]


def test_currency_novelty_uses_origin_history():
    origins = np.array(["A", "A", "A", "B"])
    currencies = np.array(["USD", "USD", "EUR", "USD"])
    order = np.array([1, 2, 3, 4])
    assert _past_novelty(origins, currencies, order).tolist() == [1, 0, 1, 1]
