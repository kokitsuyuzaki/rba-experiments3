#!/usr/bin/env python3
"""CellCall 2021 Table S3 independent reaggregation (Fig. 6A-B) and binary-score AUC check (Fig. 6C).

Run: /data/conda/envs/rba3-py/bin/python -I scripts/cellcall_tableS3.py
Out: results/tables/cellcall_tableS3_reagg.tsv
"""
from pathlib import Path
import pandas as pd
from scipy.stats import fisher_exact

REPO = Path(__file__).resolve().parents[1]
x = pd.read_csv(REPO / "results/tables/source/cellcall2021_tableS3.tsv", sep="\t")
M = ["CellCall", "CellPhoneDB", "CellChat", "iTALK", "SingleCellSignalR"]
REP = {"CellCall": (47, 87.23, None, 0.731), "CellPhoneDB": (54, 81.48, 0.396, 0.725),
       "CellChat": (42, 78.57, 0.586, 0.680), "iTALK": (63, 55.56, 3.7e-4, 0.691),
       "SingleCellSignalR": (70, 31.43, 1.5e-9, 0.586)}
G = x.literature_supported
P, N = int(G.sum()), int((~G).sum())
cc = x.CellCall == 1
rows = []
for m in M:
    sel = x[m] == 1
    tp, fp = int((sel & G).sum()), int((sel & ~G).sum())
    if m == "CellCall":
        p = None
    else:
        p = fisher_exact([[int((cc & G).sum()), int((cc & ~G).sum())], [tp, fp]])[1]
    tpr, fpr = tp / P, fp / N
    rows.append({"method": m, "n_selected": int(sel.sum()), "n_supported": tp,
                 "support_rate_pct": round(100 * tp / sel.sum(), 2), "fisher_p_vs_CellCall": p,
                 "reported_n": REP[m][0], "reported_rate_pct": REP[m][1], "reported_p": REP[m][2],
                 "binary_auc_on_union": (tpr + 1 - fpr) / 2, "reported_auc": REP[m][3],
                 "universe": f"union of 5 tools' selections (n={len(x)}; labelled supported={P})"})
out = pd.DataFrame(rows)
out.to_csv(REPO / "results/tables/cellcall_tableS3_reagg.tsv", sep="\t", index=False)
print(out.drop(columns="universe").to_string())
# exclusivity of labelled universe
print("pairs selected by exactly k tools:", x[M].sum(axis=1).value_counts().sort_index().to_dict())
print("supported among single-tool pairs, by tool:")
one = x[x[M].sum(axis=1) == 1]
print(one.groupby(one[M].idxmax(axis=1)).literature_supported.agg(["sum", "count"]))
