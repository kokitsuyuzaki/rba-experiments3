"""Testis benchmark, post hoc: what the rise of the AUROC after adding the labelled pairs consists of.
Base condition: no TF term, lrscore, matching by composition key, pairs without output tied at one floor, 159 labelled pairs.
Nothing is rerun here. The saved outputs are joined and only the rows that are scored are varied.

Outputs (results/tables)
  tx1_output_join.tsv        per list: rows before, rows kept with identical score, rows new after addition, and whether the
                             scores after addition restricted to the list's own pairs reproduce the AUROC before addition
  tx1_absent_pairs.tsv       all 159 labelled pairs: output after addition or not, original methods that selected the pair,
                             fraction of sender / receiver cells expressing each side, stage at which the pair drops out
  tx1_evalset_posthoc.tsv    scored rows varied (all 159; pairs with output; leave one original method out; selected by at
                             least n original methods; selected by exactly one): counts, medians over 13 lists, gains / losses
  tx1_evalset_posthoc_lists.tsv   the same per list
  tx1_coverage_correlation_containment.tsv   coverage counted by containment (both directions) against the AUROC
  tx1_evalset_overlap.tsv    the 101 pairs with a TF path and the 101 pairs selected by one method only are different sets
Usage: python -I scripts/testis/tx1_explain.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from paths import DATA, TABLES as T, PLOT
import tx1_score as S

TOOLS = ["CellChat", "SingleCellSignalR", "iTALK", "CellPhoneDB", "CellCall"]
RES = ['cellcall', 'cellchatdb', 'cellinker', 'cellphonedb', 'celltalkdb', 'connectomedb2020', 'consensus', 'embrace',
       'guide2pharma', 'hpmr', 'icellnet', 'italk', 'lrdb']
EXPR_PROP, SRC, TGT = 0.01, "ST", "SSC"


def read_labels():
    t = pd.read_csv(T / "source/cellcall2021_tableS3.tsv", sep="\t")
    t["key"] = [S.pair_key(*S.split_label(x)) for x in t.lr]
    t["pos"] = t.literature_supported.astype(bool)
    t["n_methods"] = t[TOOLS].astype(int).sum(axis=1)
    assert len(t) == 159 and t.key.is_unique and t.pos.sum() == 79 and (t.n_methods >= 1).all()
    return t


def read_scores(path):
    b = pd.read_csv(path, sep="\t")
    b["key"] = [S.pair_key(l, r) for l, r in zip(b.ligand_complex, b.receptor_complex)]
    assert b.key.is_unique, path
    return b.set_index("key").lrscore


def auc_tied_floor(keys, pos, scores):
    """AUROC on the given labelled pairs; a pair without a score gets one common value below every score."""
    s = scores.reindex(keys).astype(float)
    floor = (s.min() if s.notna().any() else 0.0) - 1.0
    return S.auroc(np.asarray(pos, dtype=int), s.fillna(floor).values)


def evaluation_sets(lab, with_output):
    sets = {"all 159 labelled pairs": lab.key.tolist(), "pairs with output after addition": [k for k in lab.key if k in with_output]}
    for t in TOOLS:
        sets[f"union of the other four methods (without {t})"] = lab.key[(lab[[x for x in TOOLS if x != t]].astype(int).sum(axis=1) > 0)].tolist()
    for n in range(1, 6):
        sets[f"selected by at least {n} of the five methods"] = lab.key[lab.n_methods >= n].tolist()
    sets["selected by exactly one method"] = lab.key[lab.n_methods == 1].tolist()
    return sets


def main():
    lab = read_labels(); posd = dict(zip(lab.key, lab.pos))
    L = pd.read_csv(PLOT / "tx1_lists.tsv.gz", sep="\t"); L = L[L.supplement == "none"]
    own = {r: {S.pair_key(l, rc) for l, rc in zip(g.ligand, g.receptor)} for r, g in L.groupby("resource")}
    before = {r: read_scores(PLOT / "tx1_scores" / f"liana_{r}_supp0.tsv") for r in RES}
    after = {r: read_scores(PLOT / "tx1_scores_norm" / f"liana_{r}_supp1.tsv") for r in RES}
    prim = pd.read_csv(T / "tx1_auc_primary.tsv", sep="\t")
    prim = prim[(prim.eval_set == "fixed159") & (prim.tf_term == "none") & (prim.score_col == "lrscore")].set_index(["resource", "supplement"]).auc
    labset = set(lab.key); ref = after[RES[0]].reindex([k for k in lab.key if k in after[RES[0]].index])

    join = []
    for r in RES:
        a, b = before[r], after[r]
        kept = a.index.intersection(b.index); new = b.index.difference(a.index)
        la = b.reindex([k for k in lab.key if k in b.index])
        restricted = la[[k in own[r] for k in la.index]]                 # scores after addition, the list's own pairs only
        auc_b, auc_a, auc_r = (auc_tied_floor(lab.key.tolist(), lab.pos, x) for x in (a, b, restricted))
        join.append(dict(resource=r, rows_before=len(a), rows_before_present_after=len(kept), rows_score_identical=int((a[kept].values == b[kept].values).sum()),
                         rows_new_after=len(new), rows_new_labelled=int(sum(k in labset for k in new)), labelled_with_output_before=int(sum(k in a.index for k in lab.key)),
                         labelled_with_output_after=len(la), labelled_scores_after_same_as_first_list=bool(la.equals(ref)),
                         auc_before=auc_b, auc_after=auc_a, auc_after_restricted_to_own_pairs=auc_r, restricted_reproduces_before=bool(abs(auc_r - auc_b) < 1e-12),
                         restricted_scores_equal_before=bool(restricted.sort_index().equals(a.reindex([k for k in lab.key if k in a.index]).sort_index())),
                         auc_before_saved_table=prim[(r, "none")], auc_after_saved_table=prim[(r, "normalized")]))
    J = pd.DataFrame(join); J.to_csv(T / "tx1_output_join.tsv", sep="\t", index=False)
    assert np.allclose(J.auc_before, J.auc_before_saved_table, atol=1e-12) and np.allclose(J.auc_after, J.auc_after_saved_table, atol=1e-12)

    # why a labelled pair has no output after addition: gene in the data, expressing fraction in sender / receiver
    import anndata as ad, scipy.sparse as sp
    a = ad.read_h5ad(DATA / "processed/tx1/cellcall_example.h5ad"); r_ = a.raw.to_adata() if a.raw is not None else a
    X = r_.X.tocsc() if sp.issparse(r_.X) else sp.csc_matrix(r_.X); col = {g: i for i, g in enumerate(r_.var_names)}
    ct = a.obs.celltype.astype(str).values
    def frac(genes, group):
        v = []
        for g in genes:
            if g not in col: return np.nan
            v.append(float((X[:, col[g]].toarray().ravel()[ct == group] > 0).mean()))
        return min(v)
    with_output = set(ref.index); rows = []
    for _, q in lab.iterrows():
        lg, rc = q.key; pl, pr = frac(lg, SRC), frac(rc, TGT)
        stage = ("ligand gene not in the data" if np.isnan(pl) else "receptor gene not in the data" if np.isnan(pr) else
                 "ligand expressed in fewer than 1% of sender cells" if pl < EXPR_PROP else
                 "receptor expressed in fewer than 1% of receiver cells" if pr < EXPR_PROP else "passes the expression filter")
        rows.append(dict(pair=q.lr, literature_supported=bool(q.pos), selected_by="|".join(t for t in TOOLS if int(q[t])), n_methods=int(q.n_methods),
                         n_lists_holding_pair=int(sum(q.key in own[r] for r in RES)), output_after_addition=q.key in with_output,
                         ligand_fraction_sender=pl, receptor_fraction_receiver=pr,
                         receptor_cells_receiver=int(round(pr * (ct == TGT).sum())) if not np.isnan(pr) else np.nan, n_receiver_cells=int((ct == TGT).sum()), stage=stage))
    Ab = pd.DataFrame(rows); Ab.to_csv(T / "tx1_absent_pairs.tsv", sep="\t", index=False)
    assert ((Ab.stage == "passes the expression filter") == Ab.output_after_addition).all(), "the expression rule does not explain the absent pairs"

    sets = evaluation_sets(lab, with_output); per, summ = [], []
    for name, keys in sets.items():
        pos = [posd[k] for k in keys]; npos = int(sum(pos)); nneg = len(keys) - npos
        ind = auc_tied_floor(keys, pos, pd.Series(1.0, index=list(with_output))) if npos and nneg else np.nan
        d = []
        for r in RES:
            if npos and nneg:
                b, a_ = auc_tied_floor(keys, pos, before[r]), auc_tied_floor(keys, pos, after[r])
            else: b = a_ = np.nan
            per.append(dict(evaluation_set=name, resource=r, n=len(keys), supported=npos, unsupported=nneg, auc_before=b, auc_after=a_, change=a_ - b)); d.append((b, a_))
        d = np.array(d); ch = d[:, 1] - d[:, 0]
        summ.append(dict(evaluation_set=name, chosen="reported set" if name.startswith("all") else "post hoc, from the outputs" if "output" in name else "post hoc, from the original selection columns",
                         n=len(keys), supported=npos, unsupported=nneg, auc_before_median=np.nanmedian(d[:, 0]) if npos and nneg else np.nan,
                         auc_after_median=np.nanmedian(d[:, 1]) if npos and nneg else np.nan, paired_change_median=np.nanmedian(ch) if npos and nneg else np.nan,
                         n_lists_up=int((ch > 0).sum()) if npos and nneg else np.nan, n_lists_down=int((ch < 0).sum()) if npos and nneg else np.nan, n_lists_equal=int((ch == 0).sum()) if npos and nneg else np.nan, auc_output_indicator_after=ind))
    pd.DataFrame(summ).to_csv(T / "tx1_evalset_posthoc.tsv", sep="\t", index=False)
    pd.DataFrame(per).to_csv(T / "tx1_evalset_posthoc_lists.tsv", sep="\t", index=False)

    # sensitivity: coverage counted by containment in either direction against the AUROC without addition (main analysis: exact composition)
    from scipy.stats import spearmanr
    cov = pd.read_csv(T / "tx1_resource_coverage_key.tsv", sep="\t"); pa = pd.read_csv(T / "tx1_auc_primary.tsv", sep="\t")
    pa = pa[(pa.tf_term == "none") & (pa.score_col == "lrscore") & (pa.supplement == "none") & (pa.resource != "common_H")]; cc_ = []
    for ev in ["orig", "fixed159", "fixed_path"]:
        d = cov.merge(pa[pa.eval_set == ev][["resource", "auc"]], on="resource"); assert len(d) == 13
        for lbl, col in [("same composition (main analysis)", "n_labelled_key"), ("list entry is part of the label", "n_label_contains_list_entry"),
                         ("label is part of the list entry", "n_list_entry_contains_label")]:
            cc_.append(dict(eval_set=ev, coverage_definition=lbl, n_lists=13, n_lists_count_differs_from_main=int((d[col] != d.n_labelled_key).sum()),
                            spearman_coverage_auc=spearmanr(d[col], d.auc).statistic))
    pd.DataFrame(cc_).to_csv(T / "tx1_coverage_correlation_containment.tsv", sep="\t", index=False); print(pd.DataFrame(cc_).round(3).to_string(index=False))

    f101 = set(pd.read_csv(T / "tx1_fixed101_pairs.tsv", sep="\t").LR); one = set(lab.lr[lab.n_methods == 1])
    pd.DataFrame([dict(set_a="pairs with a path to a transcription factor", n_a=len(f101), set_b="pairs selected by exactly one method", n_b=len(one),
                       n_both=len(f101 & one), n_a_only=len(f101 - one), n_b_only=len(one - f101), identical=f101 == one,
                       supported_a=int(lab[lab.lr.isin(f101)].pos.sum()), supported_b=int(lab[lab.lr.isin(one)].pos.sum()))]).to_csv(T / "tx1_evalset_overlap.tsv", sep="\t", index=False)
    with pd.option_context("display.width", 250, "display.max_columns", 30, "display.max_colwidth", 60):
        print(J[["resource", "rows_before", "rows_score_identical", "rows_new_after", "rows_new_labelled", "labelled_with_output_after", "restricted_reproduces_before"]].to_string(index=False))
        print(J[["rows_before", "rows_before_present_after", "rows_score_identical", "rows_new_after", "rows_new_labelled"]].sum().to_dict())
        print(Ab[~Ab.output_after_addition].groupby(["stage", "selected_by", "literature_supported"]).size())
        print(Ab[~Ab.output_after_addition].assign(rec=lambda d: d.pair.str.split("-").str[1]).groupby("rec").agg(n=("pair", "size"), cells=("receptor_cells_receiver", "max"), lists=("n_lists_holding_pair", "max")))
        print(pd.DataFrame(summ).round(6).to_string(index=False)); print(pd.read_csv(T / "tx1_evalset_overlap.tsv", sep="\t").to_string(index=False))


if __name__ == "__main__":
    main()
