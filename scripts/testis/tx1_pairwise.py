"""Testis benchmark, post hoc diagnostic: the change of the AUROC after adding the labelled pairs, split by pairwise
rank comparisons and by the number of original methods (k) that selected each pair.

Base condition as in tx1_explain.py (no TF term, lrscore, matching by composition key, pairs without output tied at one
floor, fixed 159 labelled pairs, 13 lists). Nothing is rerun. k comes from the original study's selection columns, so this
describes how the evaluated pairs were chosen; it is not an independent measure of prediction performance, and
"not supported by the literature" is not treated as a true negative.

For each list: every one of the 79 x 80 = 6,320 (supported, unsupported) comparisons gets 1 (supported ranked higher),
0.5 (tie) or 0. AUROC = sum / 6,320. The difference after - before is summed inside cells defined by (k of the supported
pair, k of the unsupported pair) and divided by 6,320, so the cells add up to the change of the AUROC of that list.
The additive split uses the arithmetic mean over the 13 lists (a median does not decompose).

Outputs (results/tables)
  tx1_k_only.tsv              AUROC of k alone as a score, and counts by k and support
  tx1_pairwise_cells.tsv      per list and per (k_supported, k_unsupported) cell: comparisons, points before / after, contribution
  tx1_pairwise_groups.tsv     (win rate = points / comparisons inside the group; for all comparisons it is the AUROC) per list and for the mean of lists: four groups (several / one) x (several / one) and the total
  tx1_pairwise_same_k.tsv     only comparisons with the same k on both sides (denominator = their number)
Usage: python -I scripts/testis/tx1_pairwise.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from paths import TABLES as T, PLOT
import tx1_score as S
from tx1_explain import read_labels, read_scores, auc_tied_floor, RES


def win_matrix(lab, scores):
    """79 x 80 matrix of points: 1 supported above unsupported, 0.5 tie, 0 below. Missing output = one common floor."""
    s = scores.reindex(lab.key).astype(float)
    s = s.fillna((s.min() if s.notna().any() else 0.0) - 1.0).values
    p, n = s[lab.pos.values], s[~lab.pos.values]
    return (p[:, None] > n[None, :]) * 1.0 + (p[:, None] == n[None, :]) * 0.5


def group_name(kp, kn):
    return f"supported: {'several methods' if kp >= 2 else 'one method'}; unsupported: {'several methods' if kn >= 2 else 'one method'}"


def main():
    lab = read_labels()
    before = {r: read_scores(PLOT / "tx1_scores" / f"liana_{r}_supp0.tsv") for r in RES}
    after = {r: read_scores(PLOT / "tx1_scores_norm" / f"liana_{r}_supp1.tsv") for r in RES}
    kp, kn = lab.n_methods[lab.pos].values, lab.n_methods[~lab.pos].values
    n_all = len(kp) * len(kn)
    assert n_all == 6320

    # k alone as a score
    counts = lab.groupby(["n_methods", "pos"]).size().unstack(fill_value=0).rename(columns={True: "n_supported", False: "n_unsupported"}).reset_index()
    counts["auroc_of_k_alone_all_159"] = S.auroc(lab.pos.astype(int).values, lab.n_methods.values.astype(float))
    counts["note"] = "k = number of the five original methods that selected the pair; diagnostic of how the evaluated pairs were chosen"
    counts.to_csv(T / "tx1_k_only.tsv", sep="\t", index=False)

    cells, groups, samek = [], [], []
    KP, KN = np.meshgrid(kp, kn, indexing="ij")
    for r in RES:
        wb, wa = win_matrix(lab, before[r]), win_matrix(lab, after[r])
        auc_b, auc_a = wb.sum() / n_all, wa.sum() / n_all
        assert abs(auc_b - auc_tied_floor(lab.key.tolist(), lab.pos, before[r])) < 1e-12
        assert abs(auc_a - auc_tied_floor(lab.key.tolist(), lab.pos, after[r])) < 1e-12
        tot = 0.0
        for a in sorted(set(kp)):
            for b in sorted(set(kn)):
                m = (KP == a) & (KN == b)
                c = (wa[m].sum() - wb[m].sum()) / n_all; tot += c
                cells.append(dict(resource=r, k_supported=a, k_unsupported=b, n_comparisons=int(m.sum()), points_before=wb[m].sum(), points_after=wa[m].sum(),
                                  contribution_to_auroc_change=c, group=group_name(a, b)))
        assert abs(tot - (auc_a - auc_b)) < 1e-12                       # the cells add up to the change of this list
        m = KP == KN
        samek.append(dict(resource=r, n_comparisons=int(m.sum()), auroc_before=wb[m].sum() / m.sum(), auroc_after=wa[m].sum() / m.sum()))
        groups.append(dict(resource=r, group="all comparisons", n_comparisons=n_all, auroc_before=auc_b, auroc_after=auc_a, contribution_to_auroc_change=auc_a - auc_b))
    C = pd.DataFrame(cells); C.to_csv(T / "tx1_pairwise_cells.tsv", sep="\t", index=False)
    G = pd.concat([pd.DataFrame(groups), C.groupby(["resource", "group"], as_index=False).agg(n_comparisons=("n_comparisons", "sum"), points_before=("points_before", "sum"),
                   points_after=("points_after", "sum"), contribution_to_auroc_change=("contribution_to_auroc_change", "sum"))], ignore_index=True)
    chk = G[G.group != "all comparisons"].groupby("resource").contribution_to_auroc_change.sum() - G[G.group == "all comparisons"].set_index("resource").contribution_to_auroc_change
    assert chk.abs().max() < 1e-12
    G["points_before"] = G.points_before.fillna(G.auroc_before * G.n_comparisons); G["points_after"] = G.points_after.fillna(G.auroc_after * G.n_comparisons)
    G["win_rate_before"] = G.points_before / G.n_comparisons; G["win_rate_after"] = G.points_after / G.n_comparisons
    G = G.drop(columns=["auroc_before", "auroc_after"])
    mean = G.groupby("group", as_index=False).agg(n_comparisons=("n_comparisons", "first"), win_rate_before=("win_rate_before", "mean"), win_rate_after=("win_rate_after", "mean"),
                                                  contribution_to_auroc_change=("contribution_to_auroc_change", "mean"),
                                                  n_lists_positive=("contribution_to_auroc_change", lambda x: int((x > 1e-12).sum())),
                                                  n_lists_negative=("contribution_to_auroc_change", lambda x: int((x < -1e-12).sum())))
    mean.insert(0, "resource", "arithmetic mean of 13 lists")
    med = pd.DataFrame([dict(resource="median of 13 lists (main analysis; not additive)", group="all comparisons", n_comparisons=n_all,
                             win_rate_before=G[G.group == "all comparisons"].win_rate_before.median(), win_rate_after=G[G.group == "all comparisons"].win_rate_after.median())])
    G = pd.concat([mean, med, G], ignore_index=True)
    G["denominator"] = n_all
    G.to_csv(T / "tx1_pairwise_groups.tsv", sep="\t", index=False)
    K = pd.DataFrame(samek); K["change"] = K.auroc_after - K.auroc_before
    K = pd.concat([pd.DataFrame([dict(resource="arithmetic mean of 13 lists", n_comparisons=int(K.n_comparisons.iloc[0]), auroc_before=K.auroc_before.mean(),
                                      auroc_after=K.auroc_after.mean(), change=K.change.mean())]), K], ignore_index=True)
    K["n_lists_up"] = int((K.change[1:] > 1e-12).sum()); K["n_lists_down"] = int((K.change[1:] < -1e-12).sum())
    K["note"] = "comparisons restricted to a supported and an unsupported pair selected by the same number of original methods; the denominator is their number"
    K.to_csv(T / "tx1_pairwise_same_k.tsv", sep="\t", index=False)
    print(counts.to_string()); print(mean.to_string()); print(med.to_string()); print(K.head(1).to_string())


if __name__ == "__main__":
    main()
