"""MX1 control (A004 step 3 of §7.4): OFF scores with multimer parents randomly thinned to the number that pass ON_min
in each cell-type pair (same K). Separates 'fewer multimer candidates' from 'which multimers / chain combination'."""
import io, contextlib, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx1
REPO = Path(__file__).resolve().parents[2]
etr = mx1.etr

def main():
    d_rat = pd.read_csv("/data/rba3/processed/liuA3_drat/union_seed1.tsv", sep="\t", index_col=0)
    d_rat = d_rat[~d_rat.index.duplicated()].rename(columns={"pathway_name": "pathway", "annotation": "ip_type"})
    meta_st = pd.read_csv(mx1.A3 / "data/processed/st_meta.tsv", sep="\t", header=None, index_col=0); meta_st.columns = ["celltype"]
    pos = pd.read_csv(mx1.A3 / "data/processed/st_coord.tsv", sep="\t", index_col=0)
    with contextlib.redirect_stdout(io.StringIO()):
        dt = etr.generate_ct_distype(etr.cal_ct_avg_dis(meta_st, pos, nspot_cutoff=0))
    rev = pd.Series(dt.values, index=["|".join(i.split("|")[::-1]) for i in dt.index]); dt = pd.concat([dt, rev]); dt = dt[~dt.index.duplicated()]
    keys = sorted({"|".join(sorted(k.split("|"))) for k in dt.index if k.split("|")[0] != k.split("|")[1]})
    rows = []
    for thr in [0.10, 0.05, 0.20]:
        S = pd.read_csv(f"/data/rba3/runs/mx1/scores_thr{thr}.tsv.gz", sep="\t")
        for K in [50, 100, 250]:
            for seed in range(1, 21):
                rng = np.random.default_rng(seed); res = {}
                for k in keys:
                    a, b = k.split("|")
                    g = S[((S.sender == a) & (S.receiver == b)) | ((S.sender == b) & (S.receiver == a))]
                    off = g[g.OFF > 0].groupby("ip").agg(score=("OFF", "max"), ptype=("ptype", "first"))
                    n_on_multi = g[(g.ON_min > 0) & (g.ptype != "monomer")].ip.nunique()
                    multi = off[off.ptype != "monomer"].index.to_numpy()
                    keep = set(rng.choice(multi, size=min(n_on_multi, len(multi)), replace=False)) if len(multi) else set()
                    off = off[(off.ptype == "monomer") | off.index.isin(keep)].sort_values("score", ascending=False)
                    res[k] = list(off.index[:K])
                with contextlib.redirect_stdout(io.StringIO()):
                    es, _ = etr.generate_ES_dic_with_cumsum(d_rat, {"t": res}, dt)
                v = es["t"]["all"]
                rows.append(dict(thr=thr, K=K, seed=seed, des=float(np.mean(v)) if v else np.nan))
    out = pd.DataFrame(rows); out.to_csv(REPO / "results/tables/mx1_matched_control.tsv", sep="\t", index=False)
    print(out.groupby(["thr", "K"]).des.describe()[["mean", "min", "max"]].round(3).to_string())

if __name__ == "__main__":
    main()
