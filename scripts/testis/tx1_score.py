"""Scoring functions for the testis literature benchmark (amendment A014). Pure functions, tested in tests/test_scoring.py.

Two matchings of a prediction to a labelled pair
  string   the pair name as written (ligand-receptor; the label table writes a complex as "FZD3,LRP5", LIANA as "FZD3_LRP5")
  key      (sorted ligand subunits, sorted receptor subunits): direction and composition kept, separator and order ignored
Two treatments of a labelled pair that has no score
  orig_code   the A003 implementation: outer join, missing LR score := minimum of the output (as in the released code),
              and the receptor of an unpredicted labelled pair filled from the label, so that the TF coefficient is
              applied to those rows as well (unpredicted pairs can be ranked among themselves; this fill was ours)
  released_code  the released code: no such fill; an unpredicted labelled pair is absent from the TF evaluation
  floor_tied  every pair without a score in that condition gets one common value below every scored pair, assigned at the
              last step and without using the labels
Masks (per labelled pair and run): not_in_list / in_list_no_output / output_no_tf_path / scored.
"""
import re
import numpy as np, pandas as pd

SEP = re.compile(r"[,_+&]")


def subunits(x):
    return tuple(sorted(p for p in SEP.split(str(x).strip()) if p))


def pair_key(ligand, receptor):
    """Direction kept (ligand side, receptor side); composition kept as a sorted tuple per side."""
    return (subunits(ligand), subunits(receptor))


def key_str(k):
    return "+".join(k[0]) + ">" + "+".join(k[1])


def split_label(lr):
    lig, rec = str(lr).split("-", 1)
    return lig, rec


def liana_form(x):
    """A complex as LIANA writes it: subunits joined by '_' in the order given."""
    return "_".join(p for p in SEP.split(str(x).strip()) if p)


def label_contains_entry(label_key, list_key):
    """Containment, direction 1: same ligand/receptor sides, every subunit of the LIST ENTRY is among the LABEL's subunits
    on that side (a label 'WNT3 > FZD3+LRP5' counts as listed if the list holds 'WNT3 > FZD3'). The entry is a part of the label."""
    return set(list_key[0]) <= set(label_key[0]) and set(list_key[1]) <= set(label_key[1])


def entry_contains_label(label_key, list_key):
    """Containment, direction 2: every subunit of the LABEL is among the LIST ENTRY's subunits on that side (a label
    'TGFB1 > TGFBR1' counts as listed if the list holds 'TGFB1 > TGFBR1+TGFBR2'). The label is a part of the entry.
    This is the direction of the count of 153 for the DeepCCI list."""
    return set(label_key[0]) <= set(list_key[0]) and set(label_key[1]) <= set(list_key[1])


contains_subunits = label_contains_entry      # earlier name, kept for the saved tests


def softmax(x):
    x = np.asarray(x, dtype=np.float64); e = np.exp(x - np.nanmax(x)); return e / np.nansum(e)


def auroc(y, s):
    """Mann-Whitney AUROC with ties counted one half. nan if one class is absent."""
    y = np.asarray(y).astype(int); s = np.asarray(s, dtype=float)
    pos, neg = s[y == 1], s[y == 0]
    if len(pos) == 0 or len(neg) == 0: return np.nan
    r = pd.Series(np.concatenate([pos, neg])).rank(method="average").values
    return float((r[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


def auroc_ceiling(n_pos, n_pos_scored):
    """Upper bound when every unscored pair is tied at the floor: an unscored positive beats no negative."""
    return 0.5 + n_pos_scored / (2.0 * n_pos)


def attach_ids(B, labels, matching):
    """Give every output row and every label an id under the chosen matching. Returns (B with 'pid', labels with 'pid')."""
    B = B.copy(); labels = labels.copy()
    if matching == "string":
        B["pid"] = B.ligand_complex.astype(str) + "-" + B.receptor_complex.astype(str)
        labels["pid"] = labels.LR.astype(str)
    elif matching == "key":
        B["pid"] = [key_str(pair_key(l, r)) for l, r in zip(B.ligand_complex, B.receptor_complex)]
        labels["pid"] = [key_str(pair_key(*split_label(x))) for x in labels.LR]
    else:
        raise ValueError(matching)
    assert not labels.pid.duplicated().any(), "two labels map to one id"
    if B.pid.duplicated().any():      # two output rows with one composition (subunit order): keep the row with the larger LR score
        B = B.sort_values([c for c in ("lrscore", "lr_means") if c in B.columns]).drop_duplicates("pid", keep="last")
    return B, labels


def tf_score(B, paths, tfstat, score_col):
    """TF term of the released code: score = 1e6 * softmax(total_effect * stat) * LR score, mean over TFs per pair.
    B needs pid, receptor_complex and score_col; rows whose receptor has no path are absent from the result."""
    o = paths.merge(tfstat, on="TF").merge(B[["pid", "receptor_complex", score_col]], on="receptor_complex")
    if not len(o): return pd.Series(dtype=float)
    o["score"] = 1e6 * softmax(o.total_effect * o.stat) * o[score_col]
    return o[["pid", "score"]].drop_duplicates().groupby("pid").score.mean()


def score_orig_code(B, labels, score_col, paths=None, tfstat=None, fill_receptor=True):
    """Outer join of output and labels, missing LR score := minimum of the output (released code).
    fill_receptor=True  the A003 implementation: a labelled pair without output also gets its receptor from the label,
                        so the TF term is applied to it (this line is ours, not the released code's)
    fill_receptor=False the released code: a labelled pair without output has no receptor and drops out of the TF evaluation
    Returns a frame pid, literature, score (TF: only pairs with a path)."""
    Bo = pd.merge(B[["pid", "receptor_complex", score_col]], labels[["pid", "literature", "receptor"]], on="pid", how="outer")
    mn = Bo[score_col].min(skipna=True) if Bo[score_col].notna().any() else 0.0
    Bo[score_col] = Bo[score_col].fillna(mn); Bo["literature"] = Bo.literature.fillna(0)
    if fill_receptor: Bo["receptor_complex"] = Bo.receptor_complex.fillna(Bo.receptor)
    if paths is None:
        return Bo[["pid", "literature"]].assign(score=Bo[score_col].values)
    s = tf_score(Bo[Bo.receptor_complex.notna()], paths, tfstat, score_col)
    return Bo.drop_duplicates("pid").set_index("pid").loc[s.index, ["literature"]].assign(score=s.values).reset_index()


def fixed_orig_code(df, labels, keep):
    """Fixed evaluation set as at A003: pairs absent from df get df's minimum."""
    keep = sorted(keep); s = df.set_index("pid").score.reindex(keep)
    return pd.DataFrame({"pid": keep, "literature": labels.set_index("pid").literature.reindex(keep).values, "score": s.fillna(df.score.min()).values})


def fixed_floor_tied(B, labels, keep, score_col, in_list, paths=None, tfstat=None, nopath="floor"):
    """Fixed evaluation set with one tied floor for every pair that has no score in this condition.
    The score is computed from output rows only; the floor is assigned last; labels are not used.
    nopath: 'floor' = an output whose receptor has no TF path is unscored under the TF term (tied at the floor);
            'tier'  = such outputs form one tied tier above the pairs without output and below every TF-scored pair.
    in_list: set of pids present in the list given to the method. Returns frame with pid, literature, score, mask."""
    keep = sorted(keep)
    out = B.set_index("pid")[score_col]
    s = out if paths is None else tf_score(B, paths, tfstat, score_col)
    v = s.reindex(keep)
    mask = np.where(v.notna(), "scored", np.where(pd.Index(keep).isin(out.index), "output_no_tf_path",
                    np.where(pd.Index(keep).isin(list(in_list)), "in_list_no_output", "not_in_list")))
    lo = (np.nanmin(v.values) if v.notna().any() else 0.0)
    floor = lo - 2.0 * (abs(lo) + 1.0); tier = lo - 1.0 * (abs(lo) + 1.0)
    sc = v.values.copy()
    sc[mask != "scored"] = floor
    if nopath == "tier": sc[mask == "output_no_tf_path"] = tier
    return pd.DataFrame({"pid": keep, "literature": labels.set_index("pid").literature.reindex(keep).values, "score": sc, "mask": mask})
