#!/usr/bin/env python3
"""Build canonical LR tables for the pilot (CellChatDB.human v1.0.0, SCSR LRdb v1.0.0) and
the common exact-monomer intersection h (plan §6).

Canonical key: (species, frozenset ligand subunits, frozenset receptor subunits, direction L->R).
Run: /data/conda/envs/rba3-py/bin/python -I scripts/build_pilot_dbs.py
Out: /data/rba3/processed/db/{cellchat_v1,scsr_v1,common_mono_cc_scsr}.tsv + results/tables/resources.tsv rows
"""
import hashlib, json
from pathlib import Path
import pandas as pd
import rdata

REPO = Path(__file__).resolve().parents[1]
RAW = Path("/data/rba3/raw/db")
OUT = Path("/data/rba3/processed/db"); OUT.mkdir(parents=True, exist_ok=True)


def subunits(name, complex_df):
    if name in complex_df.index:
        return tuple(sorted(s for s in complex_df.loc[name].tolist() if isinstance(s, str) and s))
    return (name,)


def canon(df):
    df = df.copy()
    df["key"] = df.lig_sub.str.replace(",", "+") + ">" + df.rec_sub.str.replace(",", "+")
    df["is_monomer"] = ~df.lig_sub.str.contains(",") & ~df.rec_sub.str.contains(",")
    return df


def h(df):
    return hashlib.sha256("\n".join(sorted(df.key)).encode()).hexdigest()[:16]


def main():
    cc = rdata.read_rda(str(RAW / "cellchat/CellChatDB.human_v1.0.0.rda"))["CellChatDB.human"]
    inter, cplx = cc["interaction"], cc["complex"]
    a = pd.DataFrame({
        "db": "cellchat_v1.0.0", "interaction_name": inter.interaction_name.values,
        "interaction_name_2": inter.interaction_name_2.values, "pathway_name": inter.pathway_name.values,
        "annotation": inter.annotation.values, "ligand_raw": inter.ligand.values, "receptor_raw": inter.receptor.values,
        "lig_sub": [",".join(subunits(x, cplx)) for x in inter.ligand],
        "rec_sub": [",".join(subunits(x, cplx)) for x in inter.receptor],
        "has_cofactor": [any(isinstance(inter[c].iloc[i], str) and inter[c].iloc[i] != "" for c in
                             ["agonist", "antagonist", "co_A_receptor", "co_I_receptor"]) for i in range(len(inter))]})
    a = canon(a)
    s = rdata.read_rda(str(RAW / "scsr/LRdb_bioc3.11_v1.0.0.rda"))["LRdb"]
    b = pd.DataFrame({"db": "scsr_LRdb_v1.0.0", "ligand_raw": s.ligand.values, "receptor_raw": s.receptor.values,
                      "lig_sub": s.ligand.values, "rec_sub": s.receptor.values, "source": s.source.values})
    b = canon(b)
    b["interaction_name"] = b.lig_sub + "_" + b.rec_sub
    b["interaction_name_2"] = b.lig_sub + " - " + b.rec_sub
    b["pathway_name"] = "SCSR_" + b.lig_sub  # one pseudo-pathway per ligand (CellChat requires pathway_name)
    b["annotation"] = "SCSR"
    a_mono = a[a.is_monomer]
    common = sorted(set(a_mono.key) & set(b.key))
    hdf = a_mono[a_mono.key.isin(common)].drop_duplicates("key").assign(db="common_mono_cc_scsr")
    for name, df in [("cellchat_v1", a), ("cellchat_v1_mono", a_mono), ("scsr_v1", b), ("common_mono_cc_scsr", hdf)]:
        df.to_csv(OUT / f"{name}.tsv", sep="\t", index=False)
    a_keys, b_keys = set(a.key), set(b.key)
    summ = [{"db_id": n, "n_rows": len(d), "n_unique_keys": d.key.nunique(), "n_monomer_keys": d[d.is_monomer].key.nunique(),
             "keys_sha16": h(d.drop_duplicates("key"))} for n, d in
            [("cellchat_v1.0.0", a), ("cellchat_v1.0.0_mono", a_mono), ("scsr_LRdb_v1.0.0", b), ("common_mono_cc_scsr", hdf)]]
    summ.append({"db_id": "jaccard_distance(a_mono,b)", "n_rows": None,
                 "n_unique_keys": round(1 - len(set(a_mono.key) & b_keys) / len(set(a_mono.key) | b_keys), 4)})
    summ.append({"db_id": "reverse_direction_only(a_mono,b)", "n_rows": None,
                 "n_unique_keys": len({k for k in a_mono.key if ">".join(k.split(">")[::-1]) in b_keys and k not in b_keys})})
    pd.DataFrame(summ).to_csv(REPO / "results/tables/pilot_db_summary.tsv", sep="\t", index=False)
    print(pd.DataFrame(summ).to_string())


if __name__ == "__main__":
    main()
