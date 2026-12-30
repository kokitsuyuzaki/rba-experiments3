"""Testis benchmark, amendment A014 (post hoc): re-score the saved LIANA outputs.

Conditions, each with its own name (the A003 result is kept as it was and reproduced first):
  supplement  none | as_run (labelled pairs added as written in the label table; A003 runs) | normalized (added in
              LIANA's notation; rerun by tx1_rerun_norm.py)
  matching    string | key   (see tx1_score.py)
  missing     orig_code (A003 implementation) | released_code (eval_set orig only) | floor_tied | floor_tied_nopath_tier
  eval_set    orig (released-code set; orig_code only) | fixed159 | fixed101 (the 101 labelled pairs with a path to a
              transcription factor in both networks, as defined by the A003 run)
  tf_term     none | TFActProfiler | CollecTRI
Outputs (results/tables): tx1_rescore_auc.tsv, tx1_rescore_delta.tsv, tx1_rescore_summary.tsv, (results/plot_data) tx1_masks.tsv.gz,
  tx1_wnt_pairs.tsv, tx1_fixed101_sets.tsv, tx1_ceiling_check.tsv
Usage: python -I scripts/testis/tx1_rescore.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, networkx as nx
from paths import DATA, TABLES, PLOT
import tx1_score as S

RES = ['cellcall', 'cellchatdb', 'cellinker', 'cellphonedb', 'celltalkdb', 'connectomedb2020', 'consensus', 'embrace',
       'guide2pharma', 'hpmr', 'icellnet', 'italk', 'lrdb', 'common_H']
SUPP = {"none": ("tx1_scores", 0), "as_run": ("tx1_scores", 1), "normalized": ("tx1_scores_norm", 1)}
WNT = ["WNT3-FZD3,LRP5", "WNT6-FZD3,LRP5", "WNT3-FZD3,LRP6", "WNT6-FZD3,LRP6"]


def labels():
    t = pd.read_csv(TABLES / "source/cellcall2021_tableS3.tsv", sep="\t")
    p = pd.DataFrame({"LR": t.lr, "literature": t.literature_supported.astype(int)})
    p["ligand"], p["receptor"] = zip(*map(S.split_label, p.LR))
    return p


def tf_paths(G, receptors, tfs):
    rows = []
    for r in receptors:
        sp = nx.single_source_shortest_path(G, r) if r in G else {}
        for tf in tfs:
            if tf in sp:
                path = sp[tf]; m = [G[u][v].get("mor", 0) for u, v in zip(path[:-1], path[1:])]
                rows.append((r, tf, 0 if any(x == 0 for x in m) else (1 if len(m) == 0 else int(np.prod(m)))))
    return pd.DataFrame(rows, columns=["receptor_complex", "TF", "total_effect"])


def main():
    lab0 = labels()
    TF = {k: pd.read_csv(DATA / f"processed/tx1/tf_stat_{k}.tsv", sep="\t") for k in ["TFActProfiler", "CollecTRI"]}
    pkn = pd.read_csv(DATA / "processed/tx1/pkn_omnipath.tsv", sep="\t")
    G = nx.DiGraph(); [G.add_edge(s, t, mor=int(m)) for s, t, m in pkn.itertuples(index=False)]
    lists = pd.read_csv(PLOT / "tx1_lists.tsv.gz", sep="\t")
    old = pd.read_csv(TABLES / "tx1_auc.tsv", sep="\t")
    cache = {}
    def paths_for(recs, k):
        need = [r for r in recs if (r, k) not in cache]
        for r in need: cache[(r, k)] = tf_paths(G, [r], set(map(str, TF[k].TF)))
        return pd.concat([cache[(r, k)] for r in recs], ignore_index=True) if len(recs) else tf_paths(G, [], set())

    rows, masks, wnt, f101 = [], [], [], []
    for supp, (d, flag) in SUPP.items():
        for name in RES:
            B0 = pd.read_csv(PLOT / d / f"liana_{name}_supp{flag}.tsv", sep="\t")
            L = lists[(lists.resource == name) & (lists.supplement == supp)]
            for matching in ["string", "key"]:
                B, lab = S.attach_ids(B0, lab0, matching)
                inlist = ({f"{l}-{r}" for l, r in zip(L.ligand, L.receptor)} if matching == "string"
                          else {S.key_str(S.pair_key(l, r)) for l, r in zip(L.ligand, L.receptor)})
                lr2pid = dict(zip(lab.LR, lab.pid))
                for q in WNT:                                    # the four complex pairs: what went in and what came out
                    pid = lr2pid[q]; lig, rec = S.split_label(q)
                    inj = L[(L.ligand == lig) & L.receptor.map(lambda x: S.subunits(x) == S.subunits(rec))].receptor.tolist()
                    hit = B[B.pid == pid]
                    reason = ("scored" if len(hit) else "not in the list given" if not inj else
                              "in the list as '%s'; no row with this name in the output (matched by composition under key matching)" % inj[0]
                              if matching == "string" and S.liana_form(rec) in inj else
                              "in the list as '%s', a single gene name LIANA does not find in the data; no output" % inj[0]
                              if all("," in x for x in inj) else "in the list; no output for this cell-type pair")
                    wnt.append(dict(resource=name, supplement=supp, matching=matching, label_pair=q, form_in_list="|".join(inj) or "absent",
                                    n_output_rows=len(hit), lrscore=hit.lrscore.iloc[0] if len(hit) else np.nan,
                                    lr_means=hit.lr_means.iloc[0] if len(hit) else np.nan, status=reason))
                for sc in ["lrscore", "lr_means"]:
                    recs_o = list(dict.fromkeys(map(str, pd.concat([B.receptor_complex, lab.receptor]).unique())))
                    P = {k: paths_for(recs_o, k) for k in TF}
                    base = S.score_orig_code(B, lab, sc)
                    tfs = {k: S.score_orig_code(B, lab, sc, P[k], TF[k]) for k in TF}
                    all159 = set(lab.pid)
                    p101 = set.intersection(*[set(v.pid) for v in tfs.values()]) & all159
                    if sc == "lrscore":
                        f101.append(dict(resource=name, supplement=supp, matching=matching, n=len(p101), pairs="|".join(sorted(lab[lab.pid.isin(p101)].LR))))
                    conds = {("none", "orig", "orig_code"): base}
                    for k in TF: conds[(k, "orig", "orig_code")] = tfs[k]
                    conds[("none", "orig", "released_code")] = base
                    for k in TF: conds[(k, "orig", "released_code")] = S.score_orig_code(B, lab, sc, P[k], TF[k], fill_receptor=False)
                    for k, df in [("none", base)] + list(tfs.items()):
                        conds[(k, "fixed159", "orig_code")] = S.fixed_orig_code(df, lab, all159)
                        conds[(k, "fixed101", "orig_code")] = S.fixed_orig_code(df, lab, p101)
                        for ev, keep in [("fixed159", all159), ("fixed101", p101)]:
                            for miss, npth in [("floor_tied", "floor"), ("floor_tied_nopath_tier", "tier")]:
                                if k == "none" and npth == "tier": continue
                                conds[(k, ev, miss)] = S.fixed_floor_tied(B, lab, keep, sc, inlist, None if k == "none" else P[k],
                                                                          None if k == "none" else TF[k], nopath=npth)
                    for (tf, ev, miss), df in conds.items():
                        y = df.literature.astype(int).values
                        r = dict(resource=name, list_group="common_10" if name == "common_H" else "own_13", supplement=supp, matching=matching,
                                 missing=miss, score_col=sc, tf_term=tf, eval_set=ev, n_list_pairs=len(L), n_output=len(B), n_eval=len(df),
                                 n_pos=int(y.sum()), auc=S.auroc(y, df.score))
                        if "mask" in df:
                            scd = (df["mask"] == "scored").values
                            r.update(n_pos_scored=int((scd & (y == 1)).sum()), n_neg_scored=int((scd & (y == 0)).sum()),
                                     ceiling=S.auroc_ceiling(int(y.sum()), int((scd & (y == 1)).sum())),
                                     **{f"n_{m}": int((df["mask"] == m).sum()) for m in ["not_in_list", "in_list_no_output", "output_no_tf_path", "scored"]})
                            if sc == "lrscore" and ev == "fixed159" and miss == "floor_tied":
                                masks.append(df.assign(resource=name, supplement=supp, matching=matching, tf_term=tf)[
                                    ["resource", "supplement", "matching", "tf_term", "pid", "literature", "mask"]])
                        rows.append(r)
    A = pd.DataFrame(rows)

    # 1. the A003 table is reproduced by (string, orig_code) on the A003 runs
    m = A[(A.matching == "string") & (A.missing == "orig_code") & (A.supplement != "normalized")].copy()
    m["supplemented"] = m.supplement == "as_run"; m["eval_old"] = m.eval_set.replace({"fixed101": "fixed_path"})
    j = old.merge(m, left_on=["resource", "supplemented", "score_col", "tf_term", "eval_set"],
                  right_on=["resource", "supplemented", "score_col", "tf_term", "eval_old"], suffixes=("_old", ""))
    assert len(j) == len(old) and np.allclose(j.auc_old, j.auc, equal_nan=True, atol=1e-12) and (j.n_eval_old == j.n_eval).all(), "A003 table not reproduced"
    # 2. no floor-tied score exceeds its ceiling; the ceiling formula uses the labels only to count
    fl = A[A.missing == "floor_tied"]
    assert (fl.auc <= fl.ceiling + 1e-12).all()
    # 3. the 101-pair set is the same in every A003 run under string matching
    F = pd.DataFrame(f101); ref = set(F[(F.matching == "string") & (F.supplement == "none")].pairs.iloc[0].split("|"))
    F["n_shared_with_A003_set"] = [len(ref & set(p.split("|"))) for p in F.pairs]
    F["same_as_A003_set"] = [set(p.split("|")) == ref for p in F.pairs]

    A.to_csv(TABLES / "tx1_rescore_auc.tsv", sep="\t", index=False)
    pd.concat(masks).to_csv(PLOT / "tx1_masks.tsv.gz", sep="\t", index=False)
    pd.DataFrame(wnt).to_csv(TABLES / "tx1_wnt_pairs.tsv", sep="\t", index=False)
    F.drop(columns="pairs").to_csv(TABLES / "tx1_fixed101_sets.tsv", sep="\t", index=False)
    pd.DataFrame({"LR": sorted(ref)}).to_csv(TABLES / "tx1_fixed101_pairs.tsv", sep="\t", index=False)

    # within-list TF difference first, then the median over the 13 lists; the common list separately
    key = ["resource", "list_group", "supplement", "matching", "missing", "score_col", "eval_set"]
    W = A.pivot_table(index=key, columns="tf_term", values="auc").reset_index()
    # floor_tied_nopath_tier has no 'none' row of its own: its reference is the floor_tied 'none' score
    ref_none = W[W.missing == "floor_tied"].set_index([c for c in key if c != "missing"])["none"]
    t = W.missing == "floor_tied_nopath_tier"
    W.loc[t, "none"] = ref_none.reindex(pd.MultiIndex.from_frame(W.loc[t, [c for c in key if c != "missing"]])).values
    for k in TF: W[f"dTF_{k}"] = W[k] - W["none"]
    W.to_csv(TABLES / "tx1_rescore_delta.tsv", sep="\t", index=False)
    g = W.groupby(["list_group", "supplement", "matching", "missing", "score_col", "eval_set"])
    Sm = g.agg(n_lists=("resource", "size"), auc_none_median=("none", "median"), auc_none_min=("none", "min"), auc_none_max=("none", "max"),
               **{f"{a}_{k}": (f"dTF_{k}", f) for k in TF for a, f in [("dTF_median", "median"), ("dTF_min", "min"), ("dTF_max", "max")]},
               **{f"n_dTF_pos_{k}": (f"dTF_{k}", lambda s: int((s > 0.02).sum())) for k in TF},
               **{f"n_dTF_neg_{k}": (f"dTF_{k}", lambda s: int((s < -0.02).sum())) for k in TF}).reset_index()
    Sm.to_csv(TABLES / "tx1_rescore_summary.tsv", sep="\t", index=False)
    c = A[(A.missing == "floor_tied") & (A.supplement == "none") & (A.score_col == "lrscore") & (A.eval_set == "fixed159") & (A.tf_term == "TFActProfiler")]
    cc = c.merge(A[(A.missing == "orig_code")], on=["resource", "supplement", "matching", "score_col", "eval_set", "tf_term"], suffixes=("", "_orig_code"))
    cn = A[(A.missing == "floor_tied") & (A.tf_term == "none")][["resource", "supplement", "matching", "score_col", "eval_set", "n_pos_scored", "n_neg_scored", "ceiling"]]
    cc = cc.merge(cn, on=["resource", "supplement", "matching", "score_col", "eval_set"], suffixes=("", "_any_output"))
    cc[["resource", "matching", "n_pos_scored_any_output", "n_neg_scored_any_output", "ceiling_any_output", "n_pos_scored", "n_neg_scored", "ceiling",
        "auc", "auc_orig_code"]].to_csv(TABLES / "tx1_ceiling_check.tsv", sep="\t", index=False)
    pd.set_option("display.width", 250)
    print(Sm[(Sm.score_col == "lrscore") & (Sm.eval_set != "orig")].round(4).to_string(index=False))


if __name__ == "__main__":
    main()
