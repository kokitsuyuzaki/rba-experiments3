#!/usr/bin/env python3
"""Liu et al. 2022 (Genome Biol) — reaggregate DES for intestine A3 from the released
tool_res_dic using the authors' own ES function, and compare with the released ES pickle.

Run: /data/conda/envs/rba3-py/bin/python -I scripts/liu2022_reagg.py
Out: results/tables/liu2022_A3_des_reagg.tsv
"""
import pickle, sys, math
from pathlib import Path
import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
Z = Path("/data/rba3/raw/liu2022_zenodo/extract/laputaliu-CCI_evaluation-8630647")
sys.path.insert(0, str(Z / "scripts"))
import matplotlib
matplotlib.use("Agg")
import extract_tool_results as etr  # authors' code (Zenodo v1.0)

A3 = Z / "example_data/ST_A3_GSM4797918"


def load_inputs():
    d_rat = pd.read_csv(A3 / "data/ip_dis_sinkhorn2/ip_distance_all.tsv", sep="\t", index_col=0)
    meta = pd.read_csv(A3 / "data/processed/st_meta.tsv", sep="\t", header=None, index_col=0)
    meta.columns = ["celltype"]
    pos = pd.read_csv(A3 / "data/processed/st_coord.tsv", sep="\t", index_col=0)
    avg = etr.cal_ct_avg_dis(meta, pos, nspot_cutoff=0)
    distype = etr.generate_ct_distype(avg)
    # Released ES matches tool cell-type-pair keys irrespective of order (verified: exact match).
    rev = pd.Series(distype.values, index=["|".join(i.split("|")[::-1]) for i in distype.index])
    distype = pd.concat([distype, rev])
    distype = distype[~distype.index.duplicated()]
    return d_rat, distype


def des_summary(es_dic):
    """Per tool: mean ES over all cell-type pairs (the authors' 'avg' DES)."""
    return {t: (float(np.mean(v["all"])) if len(v["all"]) else math.nan, len(v["all"])) for t, v in es_dic.items()}


def main():
    d_rat, distype = load_inputs()
    with open(A3 / "evaluation_result/pkl/tool_res_dic.pkl", "rb") as f:
        res = pickle.load(f)
    with open(A3 / "evaluation_result/pkl/tool_ES_dic_sinkhorn2.pkl", "rb") as f:
        es_released = pickle.load(f)
    import io, contextlib
    with contextlib.redirect_stdout(io.StringIO()):
        es_new, _ = etr.generate_ES_dic_with_cumsum(d_rat, res, distype)
    a, b = des_summary(es_new), des_summary(es_released)
    rows = []
    for t in sorted(set(a) | set(b)):
        rows.append({"dataset": "Human_intestine_A3", "tool": t,
                     "des_reagg": a.get(t, (math.nan, 0))[0], "n_ctp_reagg": a.get(t, (math.nan, 0))[1],
                     "des_released": b.get(t, (math.nan, 0))[0], "n_ctp_released": b.get(t, (math.nan, 0))[1],
                     "n_ip_total": sum(len(v) for v in res.get(t, {}).values()),
                     "provenance": "reaggregated"})
    df = pd.DataFrame(rows)
    df["abs_diff"] = (df.des_reagg - df.des_released).abs()
    df.to_csv(REPO / "results/tables/liu2022_A3_des_reagg.tsv", sep="\t", index=False)
    print(df.sort_values("des_released", ascending=False).to_string())
    print("near/far pairs:", distype.value_counts().to_dict(), "| d_rat rows:", len(d_rat))
    # data structure note
    t0 = next(iter(res)); print("example keys:", t0, list(res[t0])[:3], list(res[t0].values())[0][:3])


if __name__ == "__main__":
    main()
