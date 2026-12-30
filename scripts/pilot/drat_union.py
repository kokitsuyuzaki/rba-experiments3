#!/usr/bin/env python3
"""Compute Liu's d_rat / p_val (authors' compare_gene_distance) for an arbitrary LR panel on A3 ST data.

Usage: python -I scripts/pilot/drat_union.py --panel {check20|union} --procs 16 --seed 1
Out:   /data/rba3/processed/liuA3_drat/<panel>_seed<seed>.tsv
Note:  the original script uses `random`/numpy shuffles without a seed; we seed per LR pair.
"""
import os as _os; _REPO = _os.environ.get("RBA3_REPO", "/home/ubuntu/rba-experiments3"); _DATA = _os.environ.get("RBA3_DATA_ROOT", "/data/rba3")  # configurable roots
import argparse, hashlib, random, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import pandas as pd

Z = Path(f"{_DATA}/raw/liu2022_zenodo/extract/laputaliu-CCI_evaluation-8630647")
sys.path.insert(0, str(Z / "scripts"))
import prepare_ip_dis_sinkhorn2 as pid  # noqa: E402  authors' code
import ot  # noqa: E402
class _OTShim:  # env patch: POT>=0.9 sinkhorn2 returns a scalar; the authors' code indexes [0] (POT 0.7/0.8 behaviour)
    def __getattr__(self, k):
        return getattr(ot, k)

    @staticmethod
    def sinkhorn2(*a, **k):
        return np.atleast_1d(ot.sinkhorn2(*a, **k))


pid.ot, pid.np, pid.pd, pid.random = _OTShim(), np, pd, random  # module expects these as globals from __main__

A3 = Z / "example_data/ST_A3_GSM4797918/data/processed"
DB = Path(f"{_DATA}/processed/db")
OUT = Path(f"{_DATA}/processed/liuA3_drat"); OUT.mkdir(parents=True, exist_ok=True)
G = {}


def init(count_df, pos_df, seed):
    G.update(count=count_df, pos=pos_df, seed=seed)


def one(ip):
    s = int(hashlib.sha256(f"{G['seed']}|{ip}".encode()).hexdigest()[:8], 16)
    random.seed(s); np.random.seed(s % (2**32))
    return pid.compare_gene_distance(ip, G["count"], G["pos"], reg=0.001, iternum=500, shuffle_num=500)


def panel_table(name):
    cc = pd.read_csv(Z / "cci_database/cc_ip_multi_split.tsv", sep="\t", index_col=0)
    cc = cc[["pathway_name", "annotation", "interaction_name_2", "ligand", "receptor"]].copy()
    cc["source_db"] = "cellchat"
    if name == "check20":
        d = pd.read_csv(Z / "example_data/ST_A3_GSM4797918/data/ip_dis_sinkhorn2/ip_distance_all.tsv", sep="\t")
        return cc[cc.interaction_name_2.isin(d.ip.head(20))]
    b = pd.read_csv(DB / "scsr_v1.tsv", sep="\t").drop_duplicates("key")
    sb = pd.DataFrame({"pathway_name": "SCSR", "annotation": "SCSR", "interaction_name_2": b.lig_sub + " - " + b.rec_sub,
                       "ligand": b.lig_sub, "receptor": b.rec_sub, "source_db": "scsr"})
    u = pd.concat([cc, sb[~sb.interaction_name_2.isin(cc.interaction_name_2)]], ignore_index=True)
    return u.drop_duplicates("interaction_name_2")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--panel", default="check20"); ap.add_argument("--procs", type=int, default=16)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    tab = panel_table(a.panel)
    genes = sorted({g for _, r in tab.iterrows() for g in [r.ligand] + r.receptor.split(",")})
    count_df = pid.data_prepare(str(A3 / "st_counts.tsv"), genes, min_spot=5)
    pos_df = pd.read_csv(A3 / "st_coord.tsv", sep="\t", index_col=0)
    allg = set(count_df.index)
    ok = tab.apply(lambda r: r.ligand in allg and all(x in allg for x in r.receptor.split(",")), axis=1)
    ips = list(tab.loc[ok, "interaction_name_2"])
    print(f"panel {a.panel}: {len(tab)} pairs, {len(ips)} measurable in ST", flush=True)
    with ProcessPoolExecutor(a.procs, initializer=init, initargs=(count_df, pos_df, a.seed)) as ex:
        res = [r for r in ex.map(one, ips, chunksize=4) if r.count(None) == 0]
    df = pd.DataFrame(res, columns=["ip", "d_ori", "d_shu", "d_rat", "p_val"])
    df = df.merge(tab.rename(columns={"interaction_name_2": "ip"})[["ip", "pathway_name", "annotation", "source_db"]], on="ip")
    df.to_csv(OUT / f"{a.panel}_seed{a.seed}.tsv", sep="\t", index=False)
    print(df.shape)


if __name__ == "__main__":
    main()
