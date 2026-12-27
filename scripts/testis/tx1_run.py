"""TX1: TF term ON/OFF x LR resource x prior-pair supplementation x evaluation set, ST->SSC literature labels.
Re-implements the scoring in TFActProfiler Zenodo supplement.py (L628-744) and varies only the pre-specified factors
(docs/amendments.md A003). Output: results/tables/tx1_auc.tsv, results/plot_data/tx1_scores/*.tsv"""
import os, sys, warnings, numpy as np, pandas as pd, anndata as ad, networkx as nx, liana as li, decoupler as dc
from concurrent.futures import ProcessPoolExecutor
from sklearn.metrics import roc_curve, auc
warnings.filterwarnings("ignore")
P = "/data/rba3/processed/tx1"; R = "/home/ubuntu/rba-experiments3"
RES = ['cellcall','cellchatdb','cellinker','cellphonedb','celltalkdb','connectomedb2020','consensus','embrace',
       'guide2pharma','hpmr','icellnet','italk','lrdb']
SRC, TGT = "ST", "SSC"

def softmax(x):
    x = np.asarray(x, dtype=np.float64); e = np.exp(x - np.nanmax(x)); return e / np.nansum(e)

def load_prior():
    t = pd.read_csv(f"{R}/results/tables/source/cellcall2021_tableS3.tsv", sep="\t")
    p = pd.DataFrame({"LR": t.lr, "literature": t.literature_supported.astype(int)})
    p[["ligand", "receptor"]] = p.LR.str.split("-", n=1, expand=True)
    return p

def resources():
    rs = {r: li.rs.select_resource(r)[["ligand", "receptor"]].drop_duplicates() for r in RES}
    keys = [set(zip(d.ligand, d.receptor)) for d in rs.values()]
    common = set.intersection(*keys)
    rs["common_H"] = pd.DataFrame(sorted(common), columns=["ligand", "receptor"])
    return rs

def tf_stats(adata, net):
    a = adata.copy()
    dc.mt.ulm(data=a, net=net)
    sc_ = dc.pp.get_obsm(adata=a, key="score_ulm")
    T = dc.tl.rankby_group(adata=sc_, groupby="celltype", reference="rest", method="t-test_overestim_var")
    T = T[T["group"] == TGT][["name", "stat"]].rename(columns={"name": "TF"}).reset_index(drop=True)
    return T

def tf_paths(G, receptors, tfs):
    rows = []
    for r in receptors:
        sp = nx.single_source_shortest_path(G, r) if r in G else {}
        for tf in tfs:
            if tf in sp:
                path = sp[tf]; m = [G[u][v].get("mor", 0) for u, v in zip(path[:-1], path[1:])]
                tot = 0 if any(x == 0 for x in m) else (1 if len(m) == 0 else int(np.prod(m)))
                rows.append((r, tf, tot))
    return pd.DataFrame(rows, columns=["receptor_complex", "TF", "total_effect"])

def run_liana(job):
    name, res_df, supp, score_col = job
    a = ad.read_h5ad(f"{P}/cellcall_example.h5ad")
    prior = load_prior()
    res = pd.concat([res_df, prior[["ligand", "receptor"]]], ignore_index=True).drop_duplicates() if supp else res_df
    li.mt.rank_aggregate(a, groupby="celltype", resource=res, expr_prop=0.01, verbose=False, use_raw=True, seed=1337)
    A = a.uns["liana_res"].copy()
    A["LR"] = A.ligand_complex.astype(str) + "-" + A.receptor_complex.astype(str)
    B = A[(A.source == SRC) & (A.target == TGT)].copy()
    return name, supp, len(res), B

def aucv(y, s):
    y = np.asarray(y).astype(int)
    if y.min() == y.max(): return np.nan
    f, t, _ = roc_curve(y, s, pos_label=1); return float(auc(f, t))

def main():
    os.makedirs(f"{R}/results/plot_data/tx1_scores", exist_ok=True)
    prior = load_prior(); rs = resources()
    pd.DataFrame([(k, len(v)) for k, v in rs.items()], columns=["resource", "n_pairs"]).to_csv(f"{P}/resource_sizes.tsv", sep="\t", index=False)
    a = ad.read_h5ad(f"{P}/cellcall_example.h5ad")
    a_tf = a.copy(); a_tf.X = a.raw.X
    nets = {"TFActProfiler": pd.read_csv("/data/rba3/src/HikaruSugimoto_tfactprofiler/example/TFactprofiler_all.csv"),
            "CollecTRI": pd.read_csv(f"{P}/collectri.tsv", sep="\t")[["source", "target", "weight"]]}
    TF = {k: tf_stats(a_tf, v) for k, v in nets.items()}
    for k, v in TF.items(): v.to_csv(f"{P}/tf_stat_{k}.tsv", sep="\t", index=False)
    pkn = pd.read_csv(f"{P}/pkn_omnipath.tsv", sep="\t")
    G = nx.DiGraph(); [G.add_edge(s, t, mor=int(m)) for s, t, m in pkn.itertuples(index=False)]
    jobs = [(k, v, s, "lrscore") for k, v in rs.items() for s in (True, False)]
    with ProcessPoolExecutor(max_workers=8) as ex:
        outs = list(ex.map(run_liana, jobs))
    rows = []
    for name, supp, n_res, B in outs:
        B.to_csv(f"{R}/results/plot_data/tx1_scores/liana_{name}_supp{int(supp)}.tsv", sep="\t", index=False)
        for score_col in ["lrscore", "lr_means"]:
            # --- original code path (E1 orig): outer join with prior, unsurveyed -> 0, missing score -> min
            Bo = pd.merge(B, prior[["LR", "literature"]], on="LR", how="outer")
            mn = Bo[score_col].min(skipna=True) if Bo[score_col].notna().any() else 0.0
            Bo[score_col] = Bo[score_col].fillna(mn); Bo["literature"] = Bo.literature.fillna(0)
            Bo["receptor_complex"] = Bo.receptor_complex.fillna(Bo.LR.str.split("-", n=1).str[1])
            base = {"orig": Bo[["LR", "literature", score_col]].rename(columns={score_col: "score"})}
            tfsc = {}
            paths = {}
            for k, T in TF.items():
                pt = tf_paths(G, list(dict.fromkeys(map(str, Bo.receptor_complex.unique()))), set(map(str, T.TF)))
                o = pt.merge(T, on="TF").merge(Bo, on="receptor_complex")
                o["score"] = 1e6 * softmax(o.total_effect * o.stat) * o[score_col]
                o = o[["LR", "literature", "score"]].drop_duplicates().groupby(["LR", "literature"], as_index=False).score.mean()
                tfsc[k] = o; paths[k] = set(o.LR)
            lab = prior.set_index("LR").literature
            path_both = set.intersection(*paths.values()) & set(lab.index)
            def fixed(df, keep):
                s = df.set_index("LR").score.reindex(sorted(keep))
                return pd.DataFrame({"LR": s.index, "literature": lab.reindex(s.index).values, "score": s.fillna(df.score.min()).values})
            conds = {("none", "orig"): base["orig"]}
            for k in TF: conds[(k, "orig")] = tfsc[k]
            for k, df in [("none", base["orig"])] + list(tfsc.items()):
                conds[(k, "fixed159")] = fixed(df, set(lab.index))
                conds[(k, "fixed_path")] = fixed(df, path_both)
            for (tf, ev), df in conds.items():
                rows.append(dict(resource=name, supplemented=supp, n_resource_pairs=n_res, score_col=score_col, tf_term=tf, eval_set=ev,
                                 n_eval=len(df), n_pos=int(df.literature.sum()), auc=aucv(df.literature, df.score),
                                 n_labelled_scored=int(B.LR.isin(lab.index).sum())))
    out = pd.DataFrame(rows); out.to_csv(f"{R}/results/tables/tx1_auc.tsv", sep="\t", index=False)
    print(out.groupby(["supplemented", "score_col", "eval_set", "tf_term"]).auc.median().unstack().round(3).to_string())

if __name__ == "__main__":
    main()
