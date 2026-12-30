"""Values before and after the fourth check, side by side, with the kind of each value.
'before' is read from the tables at the base commit (git show a55f8bf:...) where a table existed, otherwise it is the
statement in the earlier manuscript. Nothing is typed in that a table holds. Output: results/tables/recheck4_before_after.tsv
Usage: python -I scripts/checks/recheck4_before_after.py"""
import io, os, subprocess, sys
import pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from paths import REPO, TABLES as T
BASE = "a55f8bf"


def old(rel, **kw):
    out = subprocess.run(["git", "-C", str(REPO), "show", f"{BASE}:results/tables/{rel}"], capture_output=True, text=True, check=True).stdout
    return pd.read_csv(io.StringIO(out), sep="\t", **kw)


rows = []
def add(topic, quantity, before, after, kind, note=""):
    rows.append(dict(topic=topic, quantity=quantity, before=before, after=after, changed=str(before) != str(after), kind=kind, note=note))

REP, REIMP, POST, CNT = "reproduction of an original analysis", "reimplementation (unchanged main result)", "post hoc analysis (new)", "count corrected"
# literature counts
b0 = old("between_counts.tsv"); b1 = pd.read_csv(T / "between_counts.tsv", sep="\t")
g = lambda b, st: b[(b.stratum == st) & (b.input_layer == "all_layers") & (b.origin == "all")].iloc[0]
add("comparison papers", "eligible records, all strata", int(g(b0, "all_eligible").n_papers), int(g(b1, "all_eligible").n_papers), CNT)
add("comparison papers", "studies among them (versions counted once)", int(g(b0, "all_eligible").n_studies), int(g(b1, "all_eligible").n_studies), CNT,
    "before: records minus earlier versions within a stratum; after: one record per study in the aggregate")
add("comparison papers", "main analysis: papers / studies", f"{int(g(b0, 'main').n_papers)} / {int(g(b0, 'main').n_studies)}", f"{int(g(b1, 'main').n_papers)} / {int(g(b1, 'main').n_studies)}", CNT)
P = pd.read_csv(T / "ledger/ft_between_papers_resolved.tsv", sep="\t", dtype=str); Q = pd.read_csv(T / "ledger/ft_between_panels_resolved.tsv", sep="\t", dtype=str)
t = P[P.pmid.isin(Q[(Q.scope_rechecked == "True") & (Q.supp_read == "yes")].pmid)]
vc = lambda s: ", ".join(f"{k} {v}" for k, v in s.value_counts().items())
add("comparison papers", "supplement check of the 25 papers read in the third pass (paper table)", vc(t.supp_checked_first_reading), vc(t.supp_checked_final), CNT,
    "before: one column holding the first reading; after: first reading and final status in separate columns")
# containment
c0 = old("tx1_resource_coverage_key.tsv").set_index("resource"); c1 = pd.read_csv(T / "tx1_resource_coverage_key.tsv", sep="\t").set_index("resource")
for r in c1.index:
    add("testis: labelled pairs counted as in a list", f"{r}: containment count", int(c0.n_labelled_subunit_containment[r]),
        f"{int(c1.n_label_contains_list_entry[r])} (list entry part of label) / {int(c1.n_list_entry_contains_label[r])} (label part of list entry)", CNT,
        f"same composition: {int(c1.n_labelled_key[r])} (unchanged; used for all main results)")
# testis main result and its decomposition
s0 = old("tx1_steps.tsv"); s1 = pd.read_csv(T / "tx1_steps.tsv", sep="\t")
k = lambda s, p: s[(s.eval_set == "fixed159") & s.step.str.startswith("4") & (s.pairs == p)].auc_no_tf_median.iloc[0]
add("testis: AUROC without the transcription-factor term, 159 pairs", "median of 13 lists, before -> after the addition",
    f"{k(s0, 'not added'):.6f} -> {k(s0, 'added'):.6f}", f"{k(s1, 'not added'):.6f} -> {k(s1, 'added'):.6f}", REIMP, "recomputed by an independent script")
E = pd.read_csv(T / "tx1_evalset_posthoc.tsv", sep="\t")
for _, e in E.iterrows():
    if e.evaluation_set.startswith("all 159") or pd.isna(e.auc_before_median): continue
    add("testis: outputs fixed, scored pairs varied", f"{e.evaluation_set} ({int(e.supported)} supported / {int(e.unsupported)} unsupported)", "not computed",
        f"{e.auc_before_median:.6f} -> {e.auc_after_median:.6f}; lists up/down/equal {int(e.n_lists_up)}/{int(e.n_lists_down)}/{int(e.n_lists_equal)}", POST, e.chosen)
J = pd.read_csv(T / "tx1_output_join.tsv", sep="\t"); A = pd.read_csv(T / "tx1_absent_pairs.tsv", sep="\t")
add("testis: join of outputs", "rows before the addition present afterwards with identical score / new rows / new rows that are labelled pairs", "not computed",
    f"{J.rows_score_identical.sum()} of {J.rows_before.sum()} / {J.rows_new_after.sum()} / {J.rows_new_labelled.sum()}", POST)
add("testis: join of outputs", "lists whose AUROC before the addition is reproduced by restricting the scores after the addition to their own pairs", "not computed", f"{int(J.restricted_reproduces_before.sum())} of {len(J)}", POST)
add("testis: labelled pairs without output after the addition", "number; supported among them; stage", "not computed",
    f"{int((~A.output_after_addition).sum())}; {int(A[~A.output_after_addition].literature_supported.sum())}; {'; '.join(sorted(set(A[~A.output_after_addition].stage)))}", POST)
add("testis: output indicator", "AUROC of 'has output' after the addition, 159 pairs", "not computed", f"{E[E.evaluation_set.str.startswith('all 159')].auc_output_indicator_after.iloc[0]:.3f}", POST)
d = pd.read_csv(T / "tx1_db_feature_primary.tsv", sep="\t"); d = d[(d.score_col == "lrscore") & (d.tf_net == "TFActProfiler") & (d.supplemented == True)].set_index("eval_set")
add("Fig. 7c: transcription-factor term after the addition", "statement in text and legend", "all lists give identical results after the addition",
    f"identical on the fixed sets only; released-code set: own pairs {d.dN_median['orig']:.3f}, common pairs {d.dH['orig']:.3f}", "wording corrected (values unchanged)")
# trimean
tr = pd.read_csv(T / "pilot_keys_trimean.tsv", sep="\t"); pf = pd.read_csv(T / "pilot_db_feature.tsv", sep="\t").set_index("panel")
for pn, lab, oldp in [("original_999", "original panel (999 pairs)", "liu999"), ("recomputed_2099", "full panel (2,099 pairs)", "union")]:
    x = tr[(tr.panel == pn) & (tr.exclusion == "none")].set_index("matching")
    add("intestinal sample: CellChat trimean minus mean", f"{lab}: gain with own list / with shared list", f"by name {pf.dN[oldp]:+.4f} / {pf.dH[oldp]:+.4f}; by key not computed",
        f"by name {x.gain_own_list['name']:+.4f} / {x.gain_shared_list['name']:+.4f}; by key {x.gain_own_list['key']:+.4f} / {x.gain_shared_list['key']:+.4f}", POST,
        f"own-list trimean score changes by {x.own_trimean_key_minus_name['key']:+.5f} from the matching alone")
w = tr[~tr.exclusion.str.startswith("restricted")]
add("intestinal sample: CellChat trimean minus mean", "whole-panel evaluation sets x matching with own-list gain > 0 and shared-list gain < 0", "2 of 2 (name, two panels)",
    f"{int(((w.gain_own_list > 0) & (w.gain_shared_list < 0)).sum())} of {len(w)}", POST, f"smallest own-list gain by key {w[w.matching == 'key'].gain_own_list.min():.4f}")
extra = T / "grail_before_after_rows.tsv"          # rows written by the GRAIL-Heart audit summary, if present
out = pd.DataFrame(rows)
if extra.exists(): out = pd.concat([out, pd.read_csv(extra, sep="\t")], ignore_index=True)
out.to_csv(T / "recheck4_before_after.tsv", sep="\t", index=False)
with pd.option_context("display.width", 250, "display.max_colwidth", 70): print(out[["topic", "quantity", "before", "after", "kind"]].to_string(index=False))
