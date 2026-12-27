#!/usr/bin/env python3
"""R185 (SingleCellSignalR 2020 Table S2 vs scTensor): row-level DB membership,
and reconstruction of Fig. 1C (50.2%) / Table 1 (scTensor DB size 34,449).

Run: /data/conda/envs/rba3-py/bin/python -I scripts/r185_membership.py
Outputs: results/tables/r185_tableS2_rows.tsv, results/tables/r185_db_overlap.tsv
"""
import sqlite3, sys
from pathlib import Path
import pandas as pd
import rdata

REPO = Path(__file__).resolve().parents[1]
RAW = Path("/data/rba3/raw/db")
ORG = {"3.8.2": RAW / "orgdb/3.8.2/org.Hs.eg.sqlite", "3.10.0": RAW / "orgdb/3.10.0/org.Hs.eg.sqlite"}
LRB = {v: RAW / f"lrbase_bioc/{v}/LRBase.Hsa.eg.db.sqlite" for v in ["1.0.0", "1.1.0", "1.2.0"]}
# LRBase version -> contemporaneous org.Hs.eg.db used for ID mapping
LRB_ORG = {"1.0.0": "3.8.2", "1.1.0": "3.8.2", "1.2.0": "3.10.0"}


def orgmaps(path):
    c = sqlite3.connect(path)
    g = pd.read_sql("select g._id, g.gene_id, i.symbol from genes g join gene_info i on g._id=i._id", c)
    al = pd.read_sql("select g.gene_id, a.alias_symbol from genes g join alias a on g._id=a._id", c)
    sym2id = dict(zip(g.symbol, g.gene_id))
    id2sym = dict(zip(g.gene_id, g.symbol))
    alias = al.groupby("alias_symbol").gene_id.apply(lambda s: sorted(set(s))).to_dict()
    return sym2id, id2sym, alias


def lrbase(v):
    c = sqlite3.connect(LRB[v])
    d = pd.read_sql("select * from DATA", c)
    meta = dict(c.execute("select NAME, VALUE from METADATA").fetchall())
    return d, meta


def main():
    lrdb = rdata.read_rda(str(RAW / "scsr/LRdb_bioc3.11_v1.0.0.rda"))["LRdb"]
    scsr_pairs = set(zip(lrdb.ligand, lrdb.receptor))
    s2 = pd.read_csv(REPO / "results/tables/source/scsr2020_tableS2.tsv", sep="\t")
    maps = {k: orgmaps(p) for k, p in ORG.items()}
    rows, overlap = [], []
    for v in LRB:
        d, meta = lrbase(v)
        sym2id, id2sym, alias = maps[LRB_ORG[v]]
        d["L"] = d.GENEID_L.astype(str); d["R"] = d.GENEID_R.astype(str)
        pairs_id = set(zip(d.L, d.R))
        src = d.groupby(["L", "R"]).SOURCEDB.apply(lambda s: ",".join(sorted(set(s)))).to_dict()
        # --- Table 1 / Fig 1C reconstruction
        lr_sym = {(id2sym.get(a), id2sym.get(b)) for a, b in pairs_id}
        unmapped = sum(1 for a, b in pairs_id if a not in id2sym or b not in id2sym)
        undirected_id = {frozenset(p) for p in pairs_id}
        scsr_id = {(sym2id.get(a), sym2id.get(b)) for a, b in scsr_pairs}
        scsr_unmapped = sum(1 for a, b in scsr_id if a is None or b is None)
        scsr_id = {p for p in scsr_id if None not in p}
        inter_dir = scsr_id & pairs_id
        inter_und = {frozenset(p) for p in scsr_id} & undirected_id
        overlap.append({
            "lrbase_version": v, "orgdb": LRB_ORG[v], "rows": len(d), "unique_directed_pairs": len(pairs_id),
            "unique_undirected_pairs": len(undirected_id), "pairs_with_unmapped_id": unmapped,
            "sourcedb_counts": d.SOURCEDB.value_counts().to_dict(),
            "scsr_pairs": len(scsr_pairs), "scsr_symbol_unmapped": scsr_unmapped,
            "scsr_in_lrbase_directed": len(inter_dir), "scsr_in_lrbase_undirected": len({frozenset(p) for p in scsr_id} & undirected_id),
            "frac_of_scsr_directed": len(inter_dir) / len(scsr_pairs),
            "frac_of_scsr_undirected": len(inter_und) / len(scsr_pairs),
            "jaccard_undirected": len(inter_und) / len({frozenset(p) for p in scsr_id} | undirected_id),
            "metadata": "; ".join(f"{k}={meta[k]}" for k in sorted(meta)),
        })
        # --- row level
        for _, r in s2.iterrows():
            L, R = r.ligand_original, r.receptor_original
            Li, Ri = sym2id.get(L), sym2id.get(R)
            rows.append({
                "tool": r.tool, "row": r.row, "ligand": L, "receptor": R, "lrbase_version": v,
                "ligand_id": Li, "receptor_id": Ri,
                "ligand_alias_ids": ",".join(alias.get(L, [])) if Li is None else "",
                "receptor_alias_ids": ",".join(alias.get(R, [])) if Ri is None else "",
                "in_scsr_LRdb_LtoR": (L, R) in scsr_pairs, "in_scsr_LRdb_RtoL": (R, L) in scsr_pairs,
                "in_lrbase_LtoR": (Li, Ri) in pairs_id, "in_lrbase_RtoL": (Ri, Li) in pairs_id,
                "lrbase_sourcedb": src.get((Li, Ri), src.get((Ri, Li), "")),
            })
    rows = pd.DataFrame(rows)
    rows.to_csv(REPO / "results/tables/r185_tableS2_rows.tsv", sep="\t", index=False)
    ov = pd.DataFrame(overlap)
    ov.to_csv(REPO / "results/tables/r185_db_overlap.tsv", sep="\t", index=False)
    with pd.option_context("display.width", 250, "display.max_columns", 30):
        print(ov.drop(columns=["metadata"]).T)
        print(rows[rows.lrbase_version == "1.1.0"][["tool", "ligand", "receptor", "in_scsr_LRdb_LtoR", "in_scsr_LRdb_RtoL", "in_lrbase_LtoR", "in_lrbase_RtoL", "lrbase_sourcedb"]])
        print(rows.groupby(["lrbase_version", "tool"])[["in_scsr_LRdb_LtoR", "in_lrbase_LtoR", "in_lrbase_RtoL"]].sum())


if __name__ == "__main__":
    main()
