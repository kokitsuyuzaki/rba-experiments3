"""Helpers for the GRAIL-Heart (PMID 42656714) label-route audit. No torch dependency.

Evaluation labels are always copied once, hashed (sha256) and never modified; only the
model input (edge type) is manipulated.
"""
import hashlib
import os
from pathlib import Path

import numpy as np

REPO = Path(os.environ.get('RBA3_REPO', '/home/ubuntu/rba-experiments3'))
DATA = Path(os.environ.get('RBA3_DATA_ROOT', '/data/rba3'))
RUN = DATA / 'runs' / 'grail_A015'
CODE = RUN / 'code'            # working copy of the released code (commit b876f4c)
RAW = DATA / 'raw' / 'grail_A015'
TABLES = REPO / 'results' / 'tables'
REGIONS = ['AX', 'LA', 'LV', 'RA', 'RV', 'SP']


def label_sha256(labels) -> str:
    """sha256 of a label array after casting to uint8 (order-sensitive)."""
    a = np.ascontiguousarray(np.asarray(labels).astype(np.uint8))
    return hashlib.sha256(a.tobytes()).hexdigest()


def identity_rate(a, b) -> float:
    """Fraction of positions where two equally long arrays agree."""
    a = np.asarray(a).ravel()
    b = np.asarray(b).ravel()
    if a.shape != b.shape:
        raise ValueError('shape mismatch')
    return float((a == b).mean())


def auroc(labels, scores) -> float:
    """AUROC with average ranks for ties (Mann-Whitney). NaN if one class is absent."""
    y = np.asarray(labels).astype(bool).ravel()
    s = np.asarray(scores, dtype=float).ravel()
    n1 = int(y.sum())
    n0 = int((~y).sum())
    if n1 == 0 or n0 == 0:
        return float('nan')
    order = np.argsort(s, kind='mergesort')
    ranks = np.empty(len(s), dtype=float)
    ss = s[order]
    # average ranks for ties
    bounds = np.flatnonzero(np.r_[True, ss[1:] != ss[:-1], True])
    for lo, hi in zip(bounds[:-1], bounds[1:]):
        ranks[order[lo:hi]] = 0.5 * (lo + hi - 1) + 1.0
    return float((ranks[y].sum() - n1 * (n1 + 1) / 2.0) / (n1 * n0))


def auprc(labels, scores) -> float:
    """Average precision (step-wise, thresholds at distinct scores), as in scikit-learn."""
    y = np.asarray(labels).astype(bool).ravel()
    s = np.asarray(scores, dtype=float).ravel()
    if y.sum() == 0:
        return float('nan')
    order = np.argsort(-s, kind='mergesort')
    ys = y[order]
    ss = s[order]
    last = np.r_[ss[1:] != ss[:-1], True]       # last index of each tie block
    tp = np.cumsum(ys)[last]
    n = (np.flatnonzero(last) + 1)
    precision = tp / n
    recall = tp / y.sum()
    return float(np.sum(np.diff(np.r_[0.0, recall]) * precision))


def diagnostic_auroc(edge_type, labels) -> float:
    """Diagnostic control: use the edge type itself as the score. Not a model performance.

    Equals 1.0 when edge type == labels and 0.5 when the edge type is constant.
    """
    return auroc(labels, np.asarray(edge_type, dtype=float))


def zero_edge_type(edge_type):
    return np.zeros_like(np.asarray(edge_type))


def shuffle_within_section(edge_type, section, seed: int):
    """Permute edge-type values within each section (graph); positive rate per section kept."""
    et = np.asarray(edge_type).copy()
    sec = np.asarray(section)
    rng = np.random.default_rng(seed)
    for s in np.unique(sec):
        idx = np.flatnonzero(sec == s)
        et[idx] = et[idx][rng.permutation(len(idx))]
    return et


def lr_edge_labels(x, edge_index, gene_names, ligands, receptors, threshold: float):
    """Independent re-derivation of the released label rule.

    An edge (i -> j) is positive if, for at least one database pair (L, R) with both genes
    among the columns, x[i, L] > threshold and x[j, R] > threshold. If a gene name occurs
    more than once, the last column wins (same as the dict comprehension in the released code).
    """
    x = np.asarray(x)
    g2i = {g: i for i, g in enumerate(gene_names)}
    src, dst = np.asarray(edge_index)
    lab = np.zeros(src.shape[0], dtype=bool)
    n_pairs_used = 0
    for lig, rec in zip(ligands, receptors):
        if lig in g2i and rec in g2i:
            n_pairs_used += 1
            lab |= (x[src, g2i[lig]] > threshold) & (x[dst, g2i[rec]] > threshold)
    return lab.astype(np.uint8), n_pairs_used
