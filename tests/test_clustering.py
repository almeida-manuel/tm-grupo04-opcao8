import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from clustering.clustering import ClusterComparison


def test_evaluate_adds_ari_and_nmi_against_true_labels_excluding_noise():
    X = np.array([
        [0.0, 0.0], [0.0, 0.1],
        [5.0, 5.0], [5.0, 5.1],
        [10.0, 10.0], [10.0, 10.1],
    ])
    comparison = ClusterComparison(
        X,
        coords=X,
        true_labels=['a', 'a', 'b', 'b', 'c', 'c'],
    )
    comparison.labels = {'test': np.array([0, 0, 1, 1, -1, -1])}

    result = comparison.evaluate().loc['test']

    assert result['ARI'] == pytest.approx(1.0)
    assert result['NMI'] == pytest.approx(1.0)
    assert result['Noise (%)'] == 33


def test_true_labels_must_match_number_of_samples():
    X = np.zeros((3, 2))

    with pytest.raises(ValueError, match='1D sequence with 3 labels'):
        ClusterComparison(X, true_labels=['a', 'b'])


def test_evaluate_reports_dbcv_for_density_models_not_kmeans():
    X = np.array([
        [0.0, 0.0], [0.0, 0.1], [0.1, 0.0], [0.1, 0.1],
        [5.0, 5.0], [5.0, 5.1], [5.1, 5.0], [5.1, 5.1],
        [10.0, 10.0], [10.0, 10.1],
    ], dtype=np.float32)
    comparison = ClusterComparison(X, coords=X)
    comparison.labels = {
        'KMeans': np.array([0, 0, 0, 0, 1, 1, 1, 1, 2, 2]),
        'DBSCAN': np.array([0, 0, 0, 0, 1, 1, 1, 1, -1, -1]),
    }

    result = comparison.evaluate()

    assert np.isnan(result.loc['KMeans', 'DBCV'])
    assert -1 <= result.loc['DBSCAN', 'DBCV'] <= 1
