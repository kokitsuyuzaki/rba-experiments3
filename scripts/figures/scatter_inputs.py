"""Inputs for the required scatter plots (§10/§11): resource distance and labelled-pair coverage per TX1 resource."""
import sys, pandas as pd, liana as li
sys.path.insert(0, "/home/ubuntu/rba-experiments3/scripts/testis")
from tx1_run import RES, load_prior
R = "/home/ubuntu/rba-experiments3"
pr = load_prior(); lab = set(zip(pr.ligand, pr.receptor)); pos = set(zip(pr[pr.literature == 1].ligand, pr[pr.literature == 1].receptor))
rs = {r: set(zip(*li.rs.select_resource(r)[["ligand", "receptor"]].drop_duplicates().T.values)) for r in RES}
ref = rs["cellcall"]; rows = []
for r, s in rs.items():
    rows.append(dict(resource=r, n_pairs=len(s), jaccard_distance_to_cellcall=1 - len(s & ref) / len(s | ref),
                     labelled_coverage=len(s & lab) / len(lab), positive_coverage=len(s & pos) / len(pos),
                     negative_coverage=len((s & lab) - pos) / len(lab - pos)))
pd.DataFrame(rows).to_csv(f"{R}/results/tables/tx1_resource_coverage.tsv", sep="\t", index=False)
print(pd.DataFrame(rows).round(3).to_string(index=False))
