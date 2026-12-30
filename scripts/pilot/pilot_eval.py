#!/usr/bin/env python3
"""Pilot evaluation on Liu A3: selection -> tool_res_dic -> DES (authors' ES function).

Panels:
  liu999   : the released d_rat list (CellChatDB-derived, 999 pairs) = Liu's original evaluation panel
  common_h : d_rat rows whose (monomeric) pair lies in h = CellChatDB_mono ∩ SCSR LRdb (same for all cells)
  union    : d_rat recomputed (authors' Sinkhorn functions, seed 1) for CellChatDB ∪ SCSR LRdb pairs measurable in ST
  union_h  : union rows in h
Run: /data/conda/envs/rba3-py/bin/python -I scripts/pilot/pilot_eval.py
Out: results/tables/pilot_runs.tsv, results/tables/pilot_db_cross.tsv, results/tables/pilot_db_feature.tsv
"""
import os as _os; _REPO = _os.environ.get("RBA3_REPO", "/home/ubuntu/rba-experiments3"); _DATA = _os.environ.get("RBA3_DATA_ROOT", "/data/rba3")  # configurable roots
import io, contextlib, hashlib, pickle, sys
from pathlib import Path
import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))
from rba3.metrics import gap_decomposition, db_feature, jaccard_distance  # noqa: E402

Z = Path(f"{_DATA}/raw/liu2022_zenodo/extract/laputaliu-CCI_evaluation-8630647")
sys.path.insert(0, str(Z / "scripts"))
import matplotlib; matplotlib.use("Agg")  # noqa: E401
import extract_tool_results as etr  # noqa: E402

A3 = Z / "example_data/ST_A3_GSM4797918"
RUNS = Path(f"{_DATA}/runs")
DB = Path(f"{_DATA}/processed/db")

RUNSPEC = {  # run_id: (method, db_condition, db_id, feature_state)
    "pilotA3_cc_native_triMean": ("CellChat", "N", "cellchat_v1.0.0", "triMean"),
    "pilotA3_cc_native_mean": ("CellChat", "N", "cellchat_v1.0.0", "mean"),
    "pilotA3_cc_common_triMean": ("CellChat", "H", "common_mono_cc_scsr", "triMean"),
    "pilotA3_cc_common_mean": ("CellChat", "H", "common_mono_cc_scsr", "mean"),
    "pilotA3_cc_scsrdb_triMean": ("CellChat", "X", "scsr_LRdb_v1.0.0", "triMean"),
    "pilotA3_cc_ccmono_triMean": ("CellChat", "N_mono", "cellchat_v1.0.0_mono", "triMean"),  # added 2026-12-29: same input as SCSR on a
    "pilotA3_scsr_native": ("SingleCellSignalR", "N", "scsr_LRdb_v1.0.0", "default"),
    "pilotA3_scsr_ccmono": ("SingleCellSignalR", "X", "cellchat_v1.0.0_mono", "default"),
    "pilotA3_scsr_common": ("SingleCellSignalR", "H", "common_mono_cc_scsr", "default"),
}


def ip_name(lig, rec_list):
    return f"{lig} - {rec_list[0]}" if len(rec_list) == 1 else f"{lig} - ({'+'.join(rec_list)})"


def selected(run_id, ct_keys):
    """Liu's selection rules, pooled over both directions of each cell-type pair."""
    meth = RUNSPEC[run_id][0]
    d = RUNS / run_id
    if meth == "CellChat":
        x = pd.read_csv(d / "cellchat_long.tsv", sep="\t")
        x = x[x.pval < 0.05]
        x["ip"] = x.interaction_name_2.str.strip()
    else:
        x = pd.read_csv(d / "scsr_long.tsv", sep="\t")
        x = x[x.LRscore > 0.6]
        x["ip"] = x.ligand + " - " + x.receptor
    x["ctp"] = x.sender + "|" + x.receiver
    res = {}
    for k in ct_keys:
        a, b = k.split("|")
        res[k] = sorted(set(x.loc[x.ctp.isin([f"{a}|{b}", f"{b}|{a}"]), "ip"]))
    return res, x


def des(tool_res, d_rat, distype):
    with contextlib.redirect_stdout(io.StringIO()):
        es, _ = etr.generate_ES_dic_with_cumsum(d_rat, {"t": tool_res}, distype)
    v = es["t"]["all"]
    return float(np.mean(v)) if v else float("nan"), len(v)


def main():
    d_rat = pd.read_csv(A3 / "data/ip_dis_sinkhorn2/ip_distance_all.tsv", sep="\t", index_col=0)
    meta = pd.read_csv(A3 / "data/processed/st_meta.tsv", sep="\t", header=None, index_col=0); meta.columns = ["celltype"]
    pos = pd.read_csv(A3 / "data/processed/st_coord.tsv", sep="\t", index_col=0)
    with contextlib.redirect_stdout(io.StringIO()):
        dt = etr.generate_ct_distype(etr.cal_ct_avg_dis(meta, pos, nspot_cutoff=0))
    rev = pd.Series(dt.values, index=["|".join(i.split("|")[::-1]) for i in dt.index])
    dt = pd.concat([dt, rev]); dt = dt[~dt.index.duplicated()]
    with open(A3 / "evaluation_result/pkl/tool_res_dic.pkl", "rb") as f:
        released = pickle.load(f)
    ct_keys = list(released["cc"].keys())
    h = pd.read_csv(DB / "common_mono_cc_scsr.tsv", sep="\t")
    h_ips = set(h.lig_sub + " - " + h.rec_sub)
    U = Path(f"{_DATA}/processed/liuA3_drat/union_seed1.tsv")
    panels = {"liu999": d_rat, "common_h": d_rat[d_rat.index.isin(h_ips)]}
    if U.exists():  # d_rat recomputed with the authors' functions over CellChatDB(multi_split) U SCSR LRdb (scripts/pilot/drat_union.py)
        du = pd.read_csv(U, sep="\t", index_col=0); du = du[~du.index.duplicated()]
        panels["union"] = du.rename(columns={"pathway_name": "pathway", "annotation": "ip_type"})[["d_ori", "d_shu", "d_rat", "p_val", "pathway", "ip_type"]]
        panels["union_h"] = panels["union"][panels["union"].index.isin(h_ips)]
    rows, sels = [], {}
    for rid, (meth, cond, dbid, feat) in RUNSPEC.items():
        if not (RUNS / rid / "DONE").exists():
            rows.append({"run_id": rid, "method": meth, "db_condition": cond, "db_id": dbid, "feature_state": feat, "status": "not_done"})
            continue
        res, x = selected(rid, ct_keys)
        sels[rid] = {(k, ip) for k, v in res.items() for ip in v}
        inj = {l for l in (RUNS / rid / "injected_raw_keys.txt").read_text().splitlines() if l.strip()}  # one key per line; keys may contain spaces
        r = {"run_id": rid, "method": meth, "db_condition": cond, "db_id": dbid, "feature_state": feat,
             "status": "done", "n_injected": len(inj), "n_selected_events": len(sels[rid]),
             "n_selected_ips": len({ip for _, ip in sels[rid]}),
             "selected_sha16": hashlib.sha256("\n".join(sorted(f"{k}\t{i}" for k, i in sels[rid])).encode()).hexdigest()[:16]}
        for pn, pdf in panels.items():
            r[f"des_{pn}"], r[f"n_ctp_{pn}"] = des(res, pdf, dt)
            r[f"panel_size_{pn}"] = len(pdf)
        rows.append(r)
    runs = pd.DataFrame(rows)
    # released Liu outputs (R condition reference) on the same panels
    for tool, meth in [("cc", "CellChat"), ("scr", "SingleCellSignalR")]:
        r = {"run_id": f"liu_released_{tool}", "method": meth, "db_condition": "R", "db_id": "liu_released",
             "feature_state": "default", "status": "released", "n_selected_events": sum(len(v) for v in released[tool].values())}
        for pn, pdf in panels.items():
            r[f"des_{pn}"], r[f"n_ctp_{pn}"] = des(released[tool], pdf, dt)
        rows.append(r)
        sels[f"liu_released_{tool}"] = {(k, ip) for k, v in released[tool].items() for ip in v}
    runs = pd.DataFrame(rows)
    runs.to_csv(REPO / "results/tables/pilot_runs.tsv", sep="\t", index=False)
    # rerun vs released agreement
    agree = []
    for a, b in [("pilotA3_cc_native_triMean", "liu_released_cc"), ("pilotA3_scsr_ccmono", "liu_released_scr")]:
        if a in sels and b in sels:
            agree.append({"rerun": a, "released": b, "n_rerun": len(sels[a]), "n_released": len(sels[b]),
                          "n_common": len(sels[a] & sels[b]), "jaccard_distance": jaccard_distance(sels[a], sels[b])})
    print(pd.DataFrame(agree).to_string())
    # 2x2 decomposition (A = CellChat, B = SCSR; a = CellChatDB, b = SCSR LRdb; h = common mono)
    get = lambda rid, pn: runs.set_index("run_id").loc[rid, f"des_{pn}"] if rid in set(runs.run_id) else np.nan
    cross = []
    # list_a = "full": A runs on full CellChatDB, B on its monomer subset (B cannot represent complexes) -> the four cells
    #   do not share inputs, so M_gap / D_gap / I are not a strict 2x2 decomposition and are set to NA.
    # list_a = "mono": both A and B run on the CellChatDB monomer subset -> strict 2x2 (N_gap then refers to A on the subset).
    for pn in panels:
        for la, aa in [("full", "pilotA3_cc_native_triMean"), ("mono", "pilotA3_cc_ccmono_triMean")]:
            S = {("A", "a"): get(aa, pn), ("B", "a"): get("pilotA3_scsr_ccmono", pn),
                 ("A", "b"): get("pilotA3_cc_scsrdb_triMean", pn), ("B", "b"): get("pilotA3_scsr_native", pn),
                 ("A", "h"): get("pilotA3_cc_common_triMean", pn), ("B", "h"): get("pilotA3_scsr_common", pn)}
            S = {k: v for k, v in S.items() if pd.notna(v)}
            g = gap_decomposition(S); strict = la == "mono"
            if not strict:
                for k in ["gap_a", "M_gap", "D_gap", "I"]: g[k] = np.nan
            cross.append({"panel": pn, "list_a": la, "strict_2x2": strict, **{f"S_{k[0]}{k[1]}": v for k, v in S.items()}, **g,
                          "note": ("A and B both on CellChatDB monomer subset" if strict else
                                   "A on full CellChatDB, B on its monomer subset: native gap only; decomposition NA")})
    cross = pd.DataFrame(cross)
    cross.to_csv(REPO / "results/tables/pilot_db_cross.tsv", sep="\t", index=False)
    feat = []
    for pn in panels:
        cells = {("N", 1): get("pilotA3_cc_native_triMean", pn), ("N", 0): get("pilotA3_cc_native_mean", pn),
                 ("H", 1): get("pilotA3_cc_common_triMean", pn), ("H", 0): get("pilotA3_cc_common_mean", pn)}
        try:
            out = db_feature(cells)
        except ValueError as e:
            out = {"error": str(e)}
        feat.append({"panel": pn, "method": "CellChat", "feature_code": "B", "on": "triMean", "off": "mean",
                     **{f"S_{k[0]}{k[1]}": v for k, v in cells.items()}, **out})
    feat = pd.DataFrame(feat)
    feat.to_csv(REPO / "results/tables/pilot_db_feature.tsv", sep="\t", index=False)
    with pd.option_context("display.width", 250, "display.max_columns", 40):
        print(runs.drop(columns=[c for c in runs.columns if c.startswith("panel_size")]).to_string())
        print(cross.drop(columns="note").to_string()); print(feat.to_string())


if __name__ == "__main__":
    main()
