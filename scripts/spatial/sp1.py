"""SP1 (docs/amendments.md A006): proximity vs LR on one ST section (Liu A3). Spatial-consistency truth only."""
import sys, numpy as np, pandas as pd
from pathlib import Path
from scipy.stats import spearmanr
from scipy.spatial.distance import cdist
REPO = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(REPO / "scripts"))
from rba3.metrics import auroc
D = Path("/data/rba3/src/wanglabtongji_CCI/example_data/ST_A3_GSM4797918/data/processed")

def main():
    X = pd.read_csv(D / "st_norm.tsv", sep="\t", index_col=0)
    meta = pd.read_csv(D / "st_meta.tsv", sep="\t", header=None, index_col=0)[1]
    xy = pd.read_csv(D / "st_coord.tsv", sep="\t", index_col=0)[["pixel_x", "pixel_y"]]
    sp = [s for s in X.columns if s in meta.index and s in xy.index]; X = X[sp]; meta = meta[sp]; xy = xy.loc[sp]
    cc = pd.read_csv("/data/rba3/processed/db/cellchat_v1.tsv", sep="\t")
    lr = sorted({(l, r) for l, r in zip(cc.lig_sub, cc.rec_sub) if "," not in l and "," not in r and l in X.index and r in X.index})
    Dm = cdist(xy.values, xy.values); nn = np.sort(Dm + np.eye(len(sp)) * 1e12, axis=1)[:, 0]; rad = np.median(nn) * 1.5
    med_x = xy.pixel_x.median(); halves = {1: (xy.pixel_x <= med_x).values, 2: (xy.pixel_x > med_x).values}
    types = sorted(meta.unique())
    out = []
    for pred_h, eval_h in [(1, 2), (2, 1)]:
        def stats(h):
            m = halves[h]; idx = np.where(m)[0]; t = meta.values[idx]
            return idx, t
        pi, pt = stats(pred_h); ei, et = stats(eval_h)
        Xv = X.values; gi = {g: k for k, g in enumerate(X.index)}
        mean = {ty: Xv[:, pi[pt == ty]].mean(axis=1) for ty in types if (pt == ty).sum() > 0}
        freq = {ty: (pt == ty).mean() for ty in types}
        dab = {}
        for a in types:
            for b in types:
                ia, ib = pi[pt == a], pi[pt == b]
                if a != b and len(ia) and len(ib): dab[(a, b)] = Dm[np.ix_(ia, ib)].mean()
        sigma = np.median(list(dab.values()))
        rows = []
        for (a, b), d in dab.items():
            ia_p, ib_p = pi[pt == a], pi[pt == b]; ia_e, ib_e = ei[et == a], ei[et == b]
            if len(ia_e) == 0 or len(ib_e) == 0: continue
            nb_p = Dm[np.ix_(ia_p, ib_p)] <= rad; nb_e = Dm[np.ix_(ia_e, ib_e)] <= rad
            for l, r in lr:
                L_p, R_p = Xv[gi[l], ia_p], Xv[gi[r], ib_p]; L_e, R_e = Xv[gi[l], ia_e], Xv[gi[r], ib_e]
                prod_e = np.outer(L_e, R_e)
                if nb_e.sum() < 3: truth = np.nan
                else:
                    allm = prod_e.mean(); truth = float(prod_e[nb_e].mean() > allm) if allm > 0 else np.nan
                lrs = mean[a][gi[l]] * mean[b][gi[r]]
                loc = np.outer(L_p, R_p)[nb_p].mean() if nb_p.sum() else 0.0
                rows.append(dict(sender=a, receiver=b, ligand=l, receptor=r, truth=truth, base=freq[a] * freq[b], LR=lrs, prox=-d,
                                 LR_prox=lrs * np.exp(-d / sigma), local=loc))
        E = pd.DataFrame(rows); E["pred_half"] = pred_h; out.append(E)
    E = pd.concat(out, ignore_index=True)
    E.to_csv("/data/rba3/runs/sp1_events.tsv.gz", sep="\t", index=False)
    conds = ["base", "LR", "prox", "LR_prox", "local"]
    res = []
    for h, g in E.groupby("pred_half"):
        g = g.dropna(subset=["truth"])
        ct = g.groupby(["sender", "receiver"]).agg(pos=("truth", "mean"), **{c: (c, "mean") for c in conds})
        for c in conds:
            res.append(dict(pred_half=h, task="celltype_pair", condition=c, metric="spearman", value=spearmanr(ct[c], ct.pos).statistic if ct[c].nunique() > 1 else np.nan, n=len(ct)))
            res.append(dict(pred_half=h, task="pair_x_LR", condition=c, metric="AUROC", value=auroc(g.truth.values, g[c].values), n=len(g)))
            w = [auroc(x.truth.values, x[c].values) for _, x in g.groupby(["sender", "receiver"]) if 0 < x.truth.sum() < len(x)]
            res.append(dict(pred_half=h, task="within_pair_LR_rank", condition=c, metric="mean AUROC", value=float(np.nanmean(w)), n=len(w)))
    R = pd.DataFrame(res); R.to_csv(REPO / "results/tables/sp1_spatial.tsv", sep="\t", index=False)
    print("events", len(E), "evaluable", E.truth.notna().sum(), "positive rate", round(E.truth.mean(), 3), "LR pairs", len({(a, b) for a, b in zip(E.ligand, E.receptor)}))
    print(R.pivot_table(index=["task", "condition"], columns="pred_half", values="value").assign(mean=lambda d: d.mean(axis=1)).round(3).to_string())

if __name__ == "__main__":
    main()
