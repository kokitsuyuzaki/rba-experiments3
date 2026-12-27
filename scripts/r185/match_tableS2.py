"""R185: compare scTensor 1.0.12 report-selected LR pairs (GermMale) with Table S2 scTensor rows."""
import sqlite3, sys, pandas as pd, glob
run = "/data/rba3/runs/r185_sctensor2019"
og = glob.glob("/data/conda/envs/rba3-r36/lib/R/library/org.Hs.eg.db/extdata/org.Hs.eg.sqlite")[0]
con = sqlite3.connect(og)
sym = dict(con.execute("select g.gene_id, s.symbol from genes g join gene_info s on g._id=s._id").fetchall())
s2 = pd.read_csv("results/tables/source/scsr2020_tableS2.tsv", sep="\t")
s2t = s2[s2.tool.str.contains("scTensor")]
target = set(zip(s2t.ligand_original, s2t.receptor_original))
pt = pd.read_csv(f"{run}/patterns.tsv", sep="\t")
rows = []
for (rk, seed), g in pt.groupby(["ranks", "seed"]):
    allp, top = set(), set()
    for _, r in g.iterrows():
        prs = [] if pd.isna(r.lr) else r.lr.split(";")
        for p in prs:
            l, rr = p.split("_")
            allp.add((sym.get(l, l), sym.get(rr, rr)))
    rows.append(dict(ranks=rk, seed=seed, n_core_selected=len(g), n_lr_union=len(allp),
                     n_tableS2_in_union=len(target & allp), tableS2_missing=";".join(sorted(f"{a}-{b}" for a, b in target - allp)),
                     extra=len(allp - target)))
out = pd.DataFrame(rows)
out.to_csv("results/tables/r185_sctensor2019_rerun.tsv", sep="\t", index=False)
print(out.groupby("ranks")[["n_core_selected", "n_lr_union", "n_tableS2_in_union", "extra"]].describe().T.to_string())
print(out.head(3).to_string())
