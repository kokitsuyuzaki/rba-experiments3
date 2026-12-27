"""MX1 (docs/amendments.md A004): multimer handling variants on Liu A3, evaluated by DES (union panel)."""
import io, contextlib, sys
from pathlib import Path
import numpy as np, pandas as pd
REPO = Path(__file__).resolve().parents[2]
Z = Path("/data/rba3/raw/liu2022_zenodo/extract/laputaliu-CCI_evaluation-8630647"); sys.path.insert(0, str(Z / "scripts"))
import matplotlib; matplotlib.use("Agg")
import extract_tool_results as etr
A3 = Z / "example_data/ST_A3_GSM4797918"
OUT = Path("/data/rba3/runs/mx1"); OUT.mkdir(parents=True, exist_ok=True)

def load():
    x = pd.read_csv(A3 / "data/processed/sc_norm.tsv", sep="\t", index_col=0)
    meta = pd.read_csv(A3 / "data/processed/sc_meta.tsv", sep="\t", header=None, index_col=0)[1]
    meta = meta.reindex(x.columns)
    mean = pd.DataFrame({c: x.loc[:, meta == c].mean(axis=1) for c in meta.unique()}).clip(lower=0)
    det = pd.DataFrame({c: (x.loc[:, meta == c] > 0).mean(axis=1) for c in meta.unique()})
    return mean, det

def parents():
    db = pd.read_csv("/data/rba3/processed/db/cellchat_v1.tsv", sep="\t")
    db["L"] = db.lig_sub.str.split(","); db["R"] = db.rec_sub.str.split(",")
    db["ptype"] = np.select([(db.L.str.len() == 1) & (db.R.str.len() == 1), (db.L.str.len() > 1) & (db.R.str.len() > 1), db.L.str.len() > 1],
                            ["monomer", "both_multimer", "ligand_multimer"], "receptor_multimer")
    return db[["interaction_name_2", "L", "R", "ptype"]].rename(columns={"interaction_name_2": "ip"}).assign(ip=lambda d: d.ip.str.strip())

AGG = {"max": np.max, "min": np.min, "geo": lambda v: float(np.exp(np.mean(np.log(v)))) if np.all(np.asarray(v) > 0) else 0.0, "arith": np.mean}

def score(L, R, s, r, mean, det, thr, variant):
    """mean/det: dict gene -> dict celltype -> value (precomputed for speed)."""
    if any(g not in mean for g in L) or any(g not in mean for g in R): return np.nan  # outside measured range -> missing
    ml = np.array([mean[g][s] for g in L]); mr = np.array([mean[g][r] for g in R])
    pl = np.array([det[g][s] > thr for g in L]); pr = np.array([det[g][r] > thr for g in R])
    a = ml[pl]; b = mr[pr]
    if variant == "OFF":
        return float(a.max() * b.max()) if a.size and b.size else 0.0
    if variant == "ON_lig":
        return float(ml.min() * b.max()) if pl.all() and b.size else 0.0
    if variant == "ON_rec":
        return float(a.max() * mr.min()) if pr.all() and a.size else 0.0
    f = AGG[variant[3:]]
    return float(f(ml) * f(mr)) if pl.all() and pr.all() else 0.0

VARIANTS = ["OFF", "ON_min", "ON_max", "ON_geo", "ON_arith", "ON_lig", "ON_rec"]

def main():
    mean_df, det_df = load(); P = parents(); cts = list(mean_df.columns)
    need = sorted({g for l in P.L for g in l} | {g for l in P.R for g in l})
    need = [g for g in need if g in mean_df.index]
    mean = mean_df.loc[need].to_dict(orient="index"); det = det_df.loc[need].to_dict(orient="index")
    d_rat = pd.read_csv("/data/rba3/processed/liuA3_drat/union_seed1.tsv", sep="\t", index_col=0)
    d_rat = d_rat[~d_rat.index.duplicated()].rename(columns={"pathway_name": "pathway", "annotation": "ip_type"})
    meta_st = pd.read_csv(A3 / "data/processed/st_meta.tsv", sep="\t", header=None, index_col=0); meta_st.columns = ["celltype"]
    pos = pd.read_csv(A3 / "data/processed/st_coord.tsv", sep="\t", index_col=0)
    with contextlib.redirect_stdout(io.StringIO()):
        dt = etr.generate_ct_distype(etr.cal_ct_avg_dis(meta_st, pos, nspot_cutoff=0))
    rev = pd.Series(dt.values, index=["|".join(i.split("|")[::-1]) for i in dt.index]); dt = pd.concat([dt, rev]); dt = dt[~dt.index.duplicated()]
    keys = [k for k in dt.index if k.split("|")[0] < k.split("|")[1] or k.split("|")[0] == k.split("|")[1]]
    keys = sorted({"|".join(sorted(k.split("|"))) for k in dt.index if k.split("|")[0] != k.split("|")[1]})
    rows = []
    for thr in [0.10, 0.05, 0.20]:
        S = []
        for _, p in P.iterrows():
            for s in cts:
                for r in cts:
                    S.append({"ip": p.ip, "ptype": p.ptype, "sender": s, "receiver": r, **{v: score(p.L, p.R, s, r, mean, det, thr, v) for v in VARIANTS}})
        S = pd.DataFrame(S); S.to_csv(OUT / f"scores_thr{thr}.tsv.gz", sep="\t", index=False)
        mono = S[S.ptype == "monomer"]
        assert all(np.allclose(mono[v].fillna(-1), mono["OFF"].fillna(-1)) for v in VARIANTS if v not in ("OFF",)), "monomer scores changed"
        assert (S.ON_min.fillna(0) <= S.OFF.fillna(0) + 1e-12).all()
        for K in [50, 100, 250]:
            sel = {}
            for v in VARIANTS:
                res = {}
                for k in keys:
                    a, b = k.split("|")
                    g = S[((S.sender == a) & (S.receiver == b)) | ((S.sender == b) & (S.receiver == a))]
                    g = g[g[v] > 0].groupby("ip")[v].max().sort_values(ascending=False)
                    res[k] = list(g.index[:K])
                sel[v] = res
                with contextlib.redirect_stdout(io.StringIO()):
                    es, _ = etr.generate_ES_dic_with_cumsum(d_rat, {"t": res}, dt)
                vv = es["t"]["all"]
                ev = {(k, ip) for k, l in res.items() for ip in l}
                rows.append(dict(thr=thr, K=K, variant=v, des=float(np.mean(vv)) if vv else np.nan, n_ctp=len(vv), n_events=len(ev)))
            off = {(k, ip) for k, l in sel["OFF"].items() for ip in l}; on = {(k, ip) for k, l in sel["ON_min"].items() for ip in l}
            pt = S.drop_duplicates("ip").set_index("ip").ptype
            for name, st in [("OFF_only", off - on), ("ON_only", on - off), ("both", off & on)]:
                c = pd.Series([pt[ip] for _, ip in st]).value_counts()
                rows.append(dict(thr=thr, K=K, variant=f"overlap_{name}", n_events=len(st), **{f"n_{t}": int(c.get(t, 0)) for t in ["monomer", "ligand_multimer", "receptor_multimer", "both_multimer"]}))
    out = pd.DataFrame(rows); out.to_csv(REPO / "results/tables/mx1_multimer.tsv", sep="\t", index=False)
    print(out[out.variant.isin(VARIANTS)].pivot_table(index=["thr", "K"], columns="variant", values="des").round(3).to_string())
    print(out[out.variant.str.startswith("overlap")].to_string(index=False))

if __name__ == "__main__":
    main()
