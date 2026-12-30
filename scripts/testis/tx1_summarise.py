"""TX1 summary: Delta_TF per resource/condition; DB x feature (dN = native resources, dH = common_H)."""
import os as _os; _REPO = _os.environ.get("RBA3_REPO", "/home/ubuntu/rba-experiments3"); _DATA = _os.environ.get("RBA3_DATA_ROOT", "/data/rba3")  # configurable roots
import pandas as pd, numpy as np
R = f"{_REPO}"
t = pd.read_csv(f"{R}/results/tables/tx1_auc.tsv", sep="\t")
k = ["resource", "supplemented", "score_col", "eval_set"]
w = t.pivot_table(index=k, columns="tf_term", values="auc").reset_index()
n = t.pivot_table(index=k, columns="tf_term", values="n_eval").reset_index()
for tf in ["TFActProfiler", "CollecTRI"]:
    w[f"dTF_{tf}"] = w[tf] - w["none"]
    w[f"n_eval_{tf}"] = n[tf].values
w["n_eval_none"] = n["none"].values
w.to_csv(f"{R}/results/tables/tx1_delta.tsv", sep="\t", index=False)
rows = []
for (s, sc, ev), g in w.groupby(["supplemented", "score_col", "eval_set"]):
    nat = g[g.resource != "common_H"]; h = g[g.resource == "common_H"]
    for tf in ["TFActProfiler", "CollecTRI"]:
        d = nat[f"dTF_{tf}"]
        dH = float(h[f"dTF_{tf}"].iloc[0]) if len(h) else np.nan
        rows.append(dict(supplemented=s, score_col=sc, eval_set=ev, tf_net=tf, n_native=len(d), dN_median=d.median(), dN_min=d.min(), dN_max=d.max(),
                         n_native_positive=int((d > 0.02).sum()), n_native_negative=int((d < -0.02).sum()), dH=dH, dH_minus_dN_median=dH - d.median(),
                         auc_none_median=nat["none"].median(), auc_tf_median=nat[tf].median()))
s = pd.DataFrame(rows); s.to_csv(f"{R}/results/tables/tx1_db_feature.tsv", sep="\t", index=False)
print(s[s.score_col == "lrscore"].round(3).to_string(index=False))
