"""Testis benchmark (A014): tables of the primary conditions in the layout the figures read.
Primary: matching by composition key; labelled pairs added in LIANA's notation (rerun); on the fixed sets every pair
without a score tied at one floor (floor_tied); the released-code evaluation set ('orig') follows the released code (missing = released_code).
The A003 tables (tx1_auc.tsv, tx1_delta.tsv, tx1_db_feature.tsv, tx1_resource_coverage.tsv) are left as they were.
Outputs: tx1_auc_primary.tsv, tx1_db_feature_primary.tsv, tx1_resource_coverage_key.tsv, tx1_steps.tsv, tx1_coverage_correlation.tsv
Usage: python -I scripts/testis/tx1_primary.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from scipy.stats import spearmanr
from paths import TABLES as T, PLOT
import tx1_score as S

A = pd.read_csv(T / "tx1_rescore_auc.tsv", sep="\t")
prim = A[(A.matching == "key") & A.supplement.isin(["none", "normalized"]) &
         (((A.eval_set == "orig") & (A.missing == "released_code")) | ((A.eval_set != "orig") & (A.missing == "floor_tied")))].copy()
prim["supplemented"] = prim.supplement == "normalized"; prim["eval_set"] = prim.eval_set.replace({"fixed101": "fixed_path"})
prim.to_csv(T / "tx1_auc_primary.tsv", sep="\t", index=False)
k = ["resource", "supplemented", "score_col", "eval_set"]
w = prim.pivot_table(index=k, columns="tf_term", values="auc").reset_index(); rows = []
for (s, sc, ev), g in w.groupby(["supplemented", "score_col", "eval_set"]):
    nat = g[g.resource != "common_H"]; h = g[g.resource == "common_H"]
    for tf in ["TFActProfiler", "CollecTRI"]:
        d = nat[tf] - nat["none"]; dH = float((h[tf] - h["none"]).iloc[0])
        rows.append(dict(supplemented=s, score_col=sc, eval_set=ev, tf_net=tf, n_native=len(d), dN_median=d.median(), dN_min=d.min(), dN_max=d.max(),
                         n_native_positive=int((d > 0.02).sum()), n_native_negative=int((d < -0.02).sum()), dH=dH, dH_minus_dN_median=dH - d.median(),
                         auc_none_median=nat["none"].median(), auc_none_min=nat["none"].min(), auc_none_max=nat["none"].max(), auc_tf_median=nat[tf].median()))
pd.DataFrame(rows).to_csv(T / "tx1_db_feature_primary.tsv", sep="\t", index=False)

# coverage of the 159 labelled pairs by each list, under three definitions
lab = pd.read_csv(T / "source/cellcall2021_tableS3.tsv", sep="\t"); lab["pos"] = lab.literature_supported.astype(bool)
lab["key"] = [S.pair_key(*S.split_label(x)) for x in lab.lr]
L = pd.read_csv(PLOT / "tx1_lists.tsv.gz", sep="\t"); L = L[L.supplement == "none"]
ks = {r: {S.pair_key(l, rc) for l, rc in zip(g.ligand, g.receptor)} for r, g in L.groupby("resource")}
ss = {r: set(g.ligand + "-" + g.receptor) for r, g in L.groupby("resource")}
old = pd.read_csv(T / "tx1_resource_coverage.tsv", sep="\t").set_index("resource"); cov = []
for r in old.index:
    inkey = lab.key.isin(ks[r]); instr = lab.lr.isin(ss[r]); sub = lab.key.map(lambda q: any(S.label_contains_entry(q, x) for x in ks[r])); sup = lab.key.map(lambda q: any(S.entry_contains_label(q, x) for x in ks[r]))
    cov.append(dict(resource=r, n_pairs=len(ks[r]), jaccard_distance_to_cellcall=1 - len(ks[r] & ks["cellcall"]) / len(ks[r] | ks["cellcall"]),
                    labelled_coverage=inkey.mean(), positive_coverage=inkey[lab.pos].mean(), negative_coverage=inkey[~lab.pos].mean(),
                    n_labelled_exact_string=int(instr.sum()), n_labelled_key=int(inkey.sum()), n_label_contains_list_entry=int(sub.sum()), n_list_entry_contains_label=int(sup.sum()),
                    coverage_list_entry_contains_label=sup.mean()))
cov = pd.DataFrame(cov); cov.to_csv(T / "tx1_resource_coverage_key.tsv", sep="\t", index=False)
assert np.allclose(cov.n_labelled_exact_string / 159, old.labelled_coverage.values)

# effect of each step on the no-TF AUROC and on the TF difference (13 lists; within-list difference first)
D = pd.read_csv(T / "tx1_rescore_delta.tsv", sep="\t"); D = D[(D.score_col == "lrscore") & (D.list_group == "own_13")]
steps = [("1 first run: names as written, first implementation for pairs without output", "string", "orig_code", "none", "as_run"),
         ("2 missing pairs tied at the floor", "string", "floor_tied", "none", "as_run"),
         ("3 + matching by composition (saved outputs)", "key", "floor_tied", "none", "as_run"),
         ("4 + pairs added in LIANA's notation (rerun)", "key", "floor_tied", "none", "normalized")]
out = []
for ev in ["fixed159", "fixed101"]:
    for name, m, miss, s0, s1 in steps:
        for tag, s in [("not added", s0), ("added", s1)]:
            g = D[(D.matching == m) & (D.missing == miss) & (D.supplement == s) & (D.eval_set == ev)]
            out.append(dict(eval_set=ev, step=name, pairs=tag, n_lists=len(g), auc_no_tf_median=g["none"].median(), auc_no_tf_min=g["none"].min(), auc_no_tf_max=g["none"].max(),
                            all_lists_equal=bool(np.isclose(g["none"].min(), g["none"].max())), dTF_median=g.dTF_TFActProfiler.median(), dTF_min=g.dTF_TFActProfiler.min(),
                            dTF_max=g.dTF_TFActProfiler.max(), n_dTF_above_margin=int((g.dTF_TFActProfiler > 0.02).sum()), n_dTF_below_margin=int((g.dTF_TFActProfiler < -0.02).sum()),
                            dTF_median_CollecTRI=g.dTF_CollecTRI.median()))
pd.DataFrame(out).to_csv(T / "tx1_steps.tsv", sep="\t", index=False)

# coverage vs AUROC (no TF term), lists as distributed
cr = []
for lbl, tab, covt in [("first run (names as written)", pd.read_csv(T / "tx1_auc.tsv", sep="\t"), old.reset_index()), ("corrected (composition key, tied floor)", prim, cov)]:
    t = tab[(tab.score_col == "lrscore") & (tab.resource != "common_H") & (tab.tf_term == "none") & (~tab.supplemented.astype(bool))]
    for ev in ["orig", "fixed159", "fixed_path"]:
        d = covt.merge(t[t.eval_set == ev][["resource", "auc"]], on="resource"); o = d[d.resource != "cellcall"]
        ch = (o.auc - d.set_index("resource").auc["cellcall"]).abs()
        cr.append(dict(version=lbl, eval_set=ev, n_lists=len(d), spearman_coverage_auc=spearmanr(d.labelled_coverage, d.auc).statistic,
                       spearman_posneg_coverage_gap_auc=spearmanr(d.positive_coverage - d.negative_coverage, d.auc).statistic,
                       spearman_distance_change=spearmanr(o.jaccard_distance_to_cellcall, ch).statistic))
pd.DataFrame(cr).to_csv(T / "tx1_coverage_correlation.tsv", sep="\t", index=False)
with pd.option_context("display.width", 250, "display.max_columns", 30):
    print(pd.DataFrame(out).round(4).to_string(index=False)); print(pd.DataFrame(cr).round(3).to_string(index=False))
    f = pd.DataFrame(rows); print(f[(f.score_col == "lrscore") & (f.tf_net == "TFActProfiler")].round(4).to_string(index=False))
    print(cov[["resource", "n_labelled_exact_string", "n_labelled_key", "n_label_contains_list_entry", "n_list_entry_contains_label"]].to_string(index=False))
