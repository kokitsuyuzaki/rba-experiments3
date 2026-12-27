"""Core metrics for the RBA3/4 audit (instruction §6, §7.4, §8.2B, §9).

All functions return float('nan') / None for undefined quantities; they never
substitute zero for an undefined value.
"""
from __future__ import annotations
import math
from itertools import combinations
from typing import Iterable, Mapping, Sequence

NA = float("nan")


def is_na(x) -> bool:
    return x is None or (isinstance(x, float) and math.isnan(x))


# ---------------------------------------------------------------- DB sets (§9.1)
def jaccard_distance(a: Iterable, b: Iterable) -> float:
    a, b = set(a), set(b)
    u = a | b
    if not u:
        return NA
    return 1 - len(a & b) / len(u)


def coverage(db: Iterable, positives: Iterable) -> float:
    db, g = set(db), set(positives)
    return NA if not g else len(g & db) / len(g)


def recall_decomposition(G, E, Q) -> dict:
    """|G∩Q|/|G| = |G∩E|/|G| × |G∩Q|/|G∩E| (requires Q ⊆ E)."""
    G, E, Q = set(G), set(E), set(Q)
    assert Q <= E, "selected set must be a subset of scorable set"
    if not G:
        return {"coverage": NA, "conditional_recall": NA, "recall": NA}
    cov = len(G & E) / len(G)
    cond = NA if not (G & E) else len(G & Q) / len(G & E)
    return {"coverage": cov, "conditional_recall": cond, "recall": len(G & Q) / len(G)}


# ---------------------------------------------------------------- gaps (§9.2)
def gap_decomposition(S: Mapping) -> dict:
    """S keys: ('A','a'), ('B','a'), ('A','b'), ('B','b'); optional ('A','h'), ('B','h')."""
    out = {}
    if ("A", "a") in S and ("B", "b") in S:
        out["N_gap"] = S["A", "a"] - S["B", "b"]
    full = all(k in S for k in [("A", "a"), ("B", "a"), ("A", "b"), ("B", "b")])
    if full:
        out["gap_a"] = S["A", "a"] - S["B", "a"]
        out["gap_b"] = S["A", "b"] - S["B", "b"]
        out["M_gap"] = (out["gap_a"] + out["gap_b"]) / 2
        out["D_gap"] = out["N_gap"] - out["M_gap"]
        out["I"] = out["gap_a"] - out["gap_b"]
    if ("A", "h") in S and ("B", "h") in S:
        out["H_gap"] = S["A", "h"] - S["B", "h"]
        if "N_gap" in out:
            out["change"] = out["H_gap"] - out["N_gap"]
    return out


# ---------------------------------------------------------------- leakage (§6.2)
def reuse_range(statuses: Sequence[str]) -> dict:
    """statuses per unique evaluation unit: confirmed / ruled_out / unresolved / not_applicable."""
    s = [x for x in statuses if x != "not_applicable"]
    n = len(s)
    if n == 0:
        return {"n": 0, "lower": NA, "upper": NA, "unknown": NA, "all_unknown": False}
    c = s.count("confirmed"); u = s.count("unresolved")
    return {"n": n, "lower": c / n, "upper": (c + u) / n, "unknown": u / n, "all_unknown": u == n}


def reuse_range_by_id(records: Iterable[tuple]) -> dict:
    """records: (unit_id, status). Duplicate evidence rows for one unit collapse:
    confirmed > unresolved > ruled_out."""
    rank = {"confirmed": 3, "unresolved": 2, "ruled_out": 1, "not_applicable": 0}
    best = {}
    for uid, st in records:
        if uid not in best or rank[st] > rank[best[uid]]:
            best[uid] = st
    return reuse_range(list(best.values()))


# ---------------------------------------------------------------- multimer (§7.4)
def multimer_scores(lig_mean: float, rec_means: Sequence[float], rec_pos: Sequence[float],
                    thr: float = 0.10, lig_pos: float = 1.0) -> dict:
    """Common implementation. OFF: product over expanded pairs, max within parent.
    ON-max / ON-min: require every subunit detection rate > thr."""
    off = max(lig_mean * r for r in rec_means)
    ok = lig_pos > thr and all(p > thr for p in rec_pos)
    return {"off": off,
            "on_all_max": lig_mean * max(rec_means) if ok else 0.0,
            "on_all_min": lig_mean * min(rec_means) if ok else 0.0}


def coexpression_rate(cells: Sequence[Sequence[float]]) -> float:
    if not cells:
        return NA
    return sum(all(v > 0 for v in c) for c in cells) / len(cells)


# ---------------------------------------------------------------- rank agreement (§9.1)
def rank_concordance(pred: Sequence[float], obs: Sequence[float]) -> float:
    num = den = 0.0
    for i, j in combinations(range(len(pred)), 2):
        if obs[i] == obs[j]:
            continue
        den += 1
        d = (pred[i] - pred[j]) * (obs[i] - obs[j])
        num += 1.0 if d > 0 else (0.5 if d == 0 else 0.0)
    return NA if den == 0 else num / den


# ---------------------------------------------------------------- response quantity (§8.2B)
def response_quantity(vectors: Sequence[Sequence[float]]) -> float:
    n = len(vectors)
    p = len(vectors[0]) if n else 0
    if n < 2 or p == 0:
        return NA
    tot = sum(sum(a * b for a, b in zip(vectors[i], vectors[j])) for i, j in combinations(range(n), 2))
    return tot / (p * n * (n - 1) / 2)


# ---------------------------------------------------------------- effects (§9.3, §5.4)
def two_factor(M00, M10, M01, M11) -> dict:
    return {"A_given_B0": M10 - M00, "A_given_B1": M11 - M01,
            "B_given_A0": M01 - M00, "B_given_A1": M11 - M10,
            "interaction": M11 - M10 - M01 + M00}


def delta(on, off, higher_is_better=True):
    return (on - off) if higher_is_better else (off - on)


def db_feature(cells: Mapping, eval_hashes: Mapping | None = None, feature_code: str | None = None) -> dict:
    """cells: {('N',0),('N',1),('H',0),('H',1)} -> score. Refuses on missing cell,
    mismatched evaluation set, or feature F (the DB itself)."""
    if feature_code == "F":
        raise ValueError("feature F is the LR resource itself; use X contrast, not DB×feature")
    keys = [("N", 0), ("N", 1), ("H", 0), ("H", 1)]
    missing = [k for k in keys if k not in cells or is_na(cells[k])]
    if missing:
        raise ValueError(f"missing cells {missing}")
    if eval_hashes is not None and len({eval_hashes[k] for k in keys}) != 1:
        raise ValueError("evaluation sets differ across cells")
    dN = cells["N", 1] - cells["N", 0]
    dH = cells["H", 1] - cells["H", 0]
    return {"dN": dN, "dH": dH, "dH_minus_dN": dH - dN}


# ---------------------------------------------------------------- verdict (plan §8)
def verdict(gap_orig: float, gap_new: float, delta_: float, ci: tuple | None = None) -> str:
    if is_na(gap_orig) or is_na(gap_new):
        return "undeterminable"
    s = 1 if gap_orig >= 0 else -1
    g0, g1 = abs(gap_orig), s * gap_new
    if g1 < -delta_:
        if ci is not None and max(s * c for c in ci) >= 0:
            return "undeterminable"
        return "reversed"
    if abs(g1) <= delta_:
        return "equivalent"
    if g0 <= delta_:
        return "maintained"
    if g1 < 0.8 * g0:
        return "reduced"
    if g1 > 1.25 * g0:
        return "enlarged"
    return "maintained"


def interval_class(lo, hi, delta_) -> str:
    if is_na(lo) or is_na(hi):
        return "not_measurable"
    if lo > delta_:
        return "improved"
    if hi < -delta_:
        return "worsened"
    if -delta_ <= lo and hi <= delta_:
        return "equivalent"
    return "inconclusive"


def auroc(y, s) -> float:
    """AUROC with ties counted 0.5 (Mann-Whitney). NaN if all labels identical."""
    import numpy as np
    from scipy.stats import rankdata
    y = np.asarray(y, dtype=float); s = np.asarray(s, dtype=float)
    npos = int((y == 1).sum()); nneg = int((y == 0).sum())
    if npos == 0 or nneg == 0: return float("nan")
    r = rankdata(s)
    return float((r[y == 1].sum() - npos * (npos + 1) / 2) / (npos * nneg))
