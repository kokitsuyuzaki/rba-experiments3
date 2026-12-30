"""Tests of the helper functions used in the GRAIL-Heart label-route audit (no torch needed)."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts' / 'grail'))
import grail_common as gc  # noqa: E402


def _labels(n=400, p=0.9, seed=0):
    rng = np.random.default_rng(seed)
    y = (rng.random(n) < p).astype(np.uint8)
    y[0], y[1] = 0, 1          # both classes present
    return y


def test_diagnostic_is_one_when_edge_type_equals_labels():
    y = _labels()
    assert gc.diagnostic_auroc(y.copy(), y) == 1.0


def test_diagnostic_is_half_when_edge_type_all_zero():
    y = _labels()
    assert gc.diagnostic_auroc(gc.zero_edge_type(y), y) == 0.5


def test_diagnostic_is_zero_when_inverted():
    y = _labels()
    assert gc.diagnostic_auroc(1 - y, y) == 0.0


def test_auroc_hand_example_with_ties():
    # positives: 0.9, 0.5 ; negatives: 0.5, 0.1 -> pairs: (0.9>0.5) 1, (0.9>0.1) 1, (0.5=0.5) 0.5, (0.5>0.1) 1 -> 3.5/4
    assert gc.auroc([1, 1, 0, 0], [0.9, 0.5, 0.5, 0.1]) == pytest.approx(0.875)


def test_auroc_undefined_with_one_class():
    assert np.isnan(gc.auroc([1, 1, 1], [0.1, 0.2, 0.3]))


def test_auprc_hand_example():
    # ranked labels 1,0,1 -> AP = (1/1 + 2/3)/2
    assert gc.auprc([1, 0, 1], [0.9, 0.8, 0.7]) == pytest.approx((1 + 2 / 3) / 2)
    # constant score -> AP equals the positive rate
    assert gc.auprc([1, 0, 1, 1], [0.5] * 4) == pytest.approx(0.75)


def test_auroc_auprc_agree_with_sklearn():
    sk = pytest.importorskip('sklearn.metrics')
    rng = np.random.default_rng(1)
    y = _labels(seed=1)
    s = np.round(rng.random(len(y)), 1)        # many ties
    assert gc.auroc(y, s) == pytest.approx(sk.roc_auc_score(y, s))
    assert gc.auprc(y, s) == pytest.approx(sk.average_precision_score(y, s))


def test_shuffle_preserves_positive_rate_per_section_and_changes_order():
    y = np.r_[_labels(300, 0.9, 2), _labels(200, 0.5, 3)]
    sec = np.r_[np.zeros(300, int), np.ones(200, int)]
    sh = gc.shuffle_within_section(y, sec, seed=7)
    for s in (0, 1):
        assert sh[sec == s].sum() == y[sec == s].sum()
    assert not np.array_equal(sh, y)
    assert np.array_equal(sh, gc.shuffle_within_section(y, sec, seed=7))   # reproducible
    assert 0.3 < gc.diagnostic_auroc(sh, y) < 0.7                         # no longer the answer


def test_label_hash_unchanged_by_input_manipulation_and_sensitive_to_change():
    y = _labels()
    h = gc.label_sha256(y)
    gc.zero_edge_type(y)
    gc.shuffle_within_section(y, np.zeros(len(y), int), seed=1)
    assert gc.label_sha256(y) == h
    assert gc.label_sha256(y.astype(float)) == h          # dtype-independent
    y2 = y.copy()
    y2[5] = 1 - y2[5]
    assert gc.label_sha256(y2) != h
    assert gc.label_sha256(y[::-1]) != h                  # order-sensitive


def test_identity_rate():
    assert gc.identity_rate([1, 0, 1, 1], [1, 0, 0, 1]) == 0.75
    with pytest.raises(ValueError):
        gc.identity_rate([1, 0], [1, 0, 1])


def test_lr_edge_labels_rule():
    # 3 spots, genes L, R, Z ; edges 0->1, 1->0, 0->2
    x = np.array([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.05, 2.0]])
    ei = np.array([[0, 1, 0], [1, 0, 2]])
    lab, n = gc.lr_edge_labels(x, ei, ['L', 'R', 'Z'], ['L', 'Q'], ['R', 'Z'], threshold=0.1)
    assert n == 1                                  # pair Q-Z has a missing gene
    assert lab.tolist() == [1, 0, 0]               # 0->2: receptor 0.05 is not above 0.1
    lab0, _ = gc.lr_edge_labels(x, ei, ['L', 'R', 'Z'], ['L'], ['R'], threshold=0.0)
    assert lab0.tolist() == [1, 0, 1]
    # wrong column order changes which genes are read
    wrong, _ = gc.lr_edge_labels(x, ei, ['R', 'L', 'Z'], ['L'], ['R'], threshold=0.1)
    assert wrong.tolist() == [0, 1, 0]
