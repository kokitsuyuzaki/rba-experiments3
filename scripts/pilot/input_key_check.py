#!/usr/bin/env python3
"""Reconcile the ligand-receptor inputs of the intestinal-sample runs (post hoc check, amendment A012).
1. For every pair of runs that should have received the same list, compare the normalized key sets
   (ligand subunits > receptor subunits) actually injected (runs/<run_id>/injected_raw_keys.txt).
2. Describe the evaluation panels: the candidate table for the recomputed distance ratios is the CellChat table
   distributed by Liu et al. (cc_ip_multi_split.tsv) extended with SingleCellSignalR's LRdb pairs; compare it with the
   union of the lists actually injected, and count the pairs with a computable distance ratio.
Writes results/tables/pilot_input_keys.tsv (run pairs) and results/tables/pilot_panel_definitions.tsv."""
import os as _os; _REPO = _os.environ.get("RBA3_REPO", "/home/ubuntu/rba-experiments3"); _DATA = _os.environ.get("RBA3_DATA_ROOT", "/data/rba3")  # configurable roots
from pathlib import Path
import pandas as pd
RUNS = Path(f"{_DATA}/runs"); DB = Path(f"{_DATA}/processed/db"); T = Path(f"{_REPO}/results/tables")
Z = Path(f"{_DATA}/raw/liu2022_zenodo/extract/laputaliu-CCI_evaluation-8630647")
keys = lambda r: set((RUNS / r / "injected_raw_keys.txt").read_text().split("\n")) - {""}
pairs = [("CellChat list, single-protein subset (list a, strict)", "pilotA3_cc_ccmono_triMean", "pilotA3_scsr_ccmono"),
         ("SingleCellSignalR LRdb (list b)", "pilotA3_cc_scsrdb_triMean", "pilotA3_scsr_native"),
         ("shared single-protein pairs (h)", "pilotA3_cc_common_triMean", "pilotA3_scsr_common"),
         ("CellChat list: full (CellChat) vs single-protein subset (SingleCellSignalR); not identical input", "pilotA3_cc_native_triMean", "pilotA3_scsr_ccmono")]
rows = []
for lab, a, b in pairs:
    A, B = keys(a), keys(b)
    rows.append(dict(list=lab, run_cellchat=a, run_scsr=b, n_cellchat=len(A), n_scsr=len(B), n_both=len(A & B),
                     only_cellchat=len(A - B), only_scsr=len(B - A), identical=A == B))
K = pd.DataFrame(rows); K.to_csv(T / "pilot_input_keys.tsv", sep="\t", index=False); print(K.to_string(index=False))

cc = pd.read_csv(DB / "cellchat_v1.tsv", sep="\t"); mono = pd.read_csv(DB / "cellchat_v1_mono.tsv", sep="\t")
sc = pd.read_csv(DB / "scsr_v1.tsv", sep="\t"); h = pd.read_csv(DB / "common_mono_cc_scsr.tsv", sep="\t")
liu_cc = pd.read_csv(Z / "cci_database/cc_ip_multi_split.tsv", sep="\t", index_col=0)
liu_d = pd.read_csv(Z / "example_data/ST_A3_GSM4797918/data/ip_dis_sinkhorn2/ip_distance_all.tsv", sep="\t")
un = pd.read_csv(f"{_DATA}/processed/liuA3_drat/union_seed1.tsv", sep="\t")
name2key = dict(zip(cc.interaction_name_2, cc.key)); name2key.update(dict(zip(sc.interaction_name_2, sc.key)))
cand = set(liu_cc.interaction_name_2) | set(sc.interaction_name_2)
inj_names = set(cc.interaction_name_2) | set(sc.interaction_name_2)
hk = set(h.key)
D = [("SingleCellSignalR LRdb, rows", len(sc)), ("SingleCellSignalR LRdb, unique pairs (key)", sc.key.nunique()),
     ("CellChat v1.0.0 human, rows", len(cc)), ("CellChat v1.0.0 human, unique keys", cc.key.nunique()),
     ("CellChat single-protein subset, unique keys", mono.key.nunique()),
     ("shared single-protein pairs h, unique keys", len(hk)),
     ("Liu-distributed CellChat table (cc_ip_multi_split), unique names", liu_cc.interaction_name_2.nunique()),
     ("Liu-distributed CellChat names absent from the CellChat list we injected", len(set(liu_cc.interaction_name_2) - set(cc.interaction_name_2))),
     ("injected CellChat names absent from the Liu-distributed table", len(set(cc.interaction_name_2) - set(liu_cc.interaction_name_2))),
     ("candidate table for recomputed distance ratios (Liu CellChat table + LRdb), unique names", len(cand)),
     ("union of the names actually injected (CellChat list + LRdb)", len(inj_names)),
     ("candidate names not in the injected union", len(cand - inj_names)), ("injected names not in the candidate table", len(inj_names - cand)),
     ("original panel: pairs with a released distance ratio (Liu et al.)", liu_d.ip.nunique()),
     ("original panel restricted afterwards to h (released distance ratios)", sum(name2key.get(n) in hk for n in set(liu_d.ip))),
     ("full panel: candidate pairs with a computable recomputed distance ratio (seed 1)", un.ip.nunique()),
     ("full panel restricted afterwards to h (recomputed distance ratios)", sum(name2key.get(n) in hk for n in set(un.ip))),
     ("full-panel pairs whose name is in the injected union", len(set(un.ip) & inj_names))]
P = pd.DataFrame(D, columns=["quantity", "n"]); P.to_csv(T / "pilot_panel_definitions.tsv", sep="\t", index=False); print(P.to_string(index=False))
