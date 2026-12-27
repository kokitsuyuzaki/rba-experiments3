"""R185 stages (measurable / scored / selected) and overlap null for SCSR vs scTensor on GermMale."""
import pandas as pd, numpy as np, sqlite3, glob
rng = np.random.default_rng(1)
run = "/data/rba3/runs/r185_sctensor2019"
data_genes = set(pd.read_csv(f"{run}/GermMale_counts_symbol.tsv", sep="\t", index_col=0).index)
con = sqlite3.connect("/data/conda/envs/rba3-r36/lib/R/library/org.Hs.eg.db/extdata/org.Hs.eg.sqlite")
sym = dict(con.execute("select g.gene_id, s.symbol from genes g join gene_info s on g._id=s._id").fetchall())
lb = sqlite3.connect(glob.glob("/data/conda/envs/rba3-r36/lib/R/library/LRBase.Hsa.eg.db/extdata/*.sqlite")[0])
lrb = {(sym.get(str(a), str(a)), sym.get(str(b), str(b))) for a, b in lb.execute("select GENEID_L, GENEID_R from DATA")}
scsr_db = pd.read_csv("/data/rba3/processed/db/scsr_v1.tsv", sep="\t")
sdb = set(zip(scsr_db.ligand_raw, scsr_db.receptor_raw))
entrez_genes = data_genes - {"LOC646029", "NR2F2", "PRNP", "RNASE1", "SGMS1-AS1", "TIMP1", "TNNI3"}
sc = pd.read_csv("/data/rba3/runs/r185_scsr_germmale/scsr_scored.tsv", sep="\t")
pt = pd.read_csv(f"{run}/patterns.tsv", sep="\t")
s2 = pd.read_csv("results/tables/source/scsr2020_tableS2.tsv", sep="\t")
T_sct = set(zip(s2[s2.tool.str.contains("scTensor")].ligand_original, s2[s2.tool.str.contains("scTensor")].receptor_original))
T_scsr = set(zip(s2[~s2.tool.str.contains("scTensor")].ligand_original, s2[~s2.tool.str.contains("scTensor")].receptor_original))
rows = []
def add(tool, stage, S, note=""):
    rows.append(dict(tool=tool, stage=stage, n=len(S), in_scsr_LRdb=len(S & sdb), in_LRBase110=len(S & lrb), note=note))
    return S
m_scsr = add("SingleCellSignalR", "measurable", {p for p in sdb if p[0] in data_genes and p[1] in data_genes}, "both genes in data")
m_sct = add("scTensor", "measurable", {p for p in lrb if p[0] in entrez_genes and p[1] in entrez_genes}, "both genes in Entrez rows")
for it in ["paracrine"]:  # autocrine mode errors in SCSR 1.18 on an empty cluster pair (run_info.txt)
    g = sc[sc.int_type == it]
    add("SingleCellSignalR", f"scored_{it}", set(zip(g.ligand, g.receptor)))
    add("SingleCellSignalR", f"selected_{it}_LRscore>0.5", set(zip(g[g.LRscore > 0.5].ligand, g[g.LRscore > 0.5].receptor)))
sel_sct = {}
for s, g in pt[pt.ranks == "2,3,4"].groupby("seed"):
    S = set()
    for v in g.lr.dropna():
        for p in v.split(";"):
            a, b = p.split("_"); S.add((sym.get(a, a), sym.get(b, b)))
    sel_sct[s] = S
add("scTensor", "selected_report_seed6", sel_sct[6], "union over selected core elements")
add("TableS2", "scTensor_rows", T_sct); add("TableS2", "SingleCellSignalR_rows", T_scsr)
st = pd.DataFrame(rows); st.to_csv("results/tables/r185_stages.tsv", sep="\t", index=False); print(st.to_string(index=False))
# overlap null: draw random subsets of each tool's measurable set with the observed selection sizes; expected shared pairs (direction-insensitive)
def und(S): return {tuple(sorted(p)) for p in S}
A, B = und(m_scsr), und(m_sct)
nA, nB = len(T_scsr), len(T_sct)
LA, LB = sorted(A), sorted(B)
sims = np.array([len({LA[i] for i in rng.choice(len(LA), nA, replace=False)} & {LB[i] for i in rng.choice(len(LB), nB, replace=False)}) for _ in range(20000)])
common = A & B
null = pd.DataFrame([dict(measurable_scsr=len(A), measurable_sct=len(B), measurable_common=len(common), n_sel_scsr=nA, n_sel_sct=nB,
        null_mean_shared=sims.mean(), null_p_shared_ge1=(sims >= 1).mean(), observed_shared=len(und(T_scsr) & und(T_sct)))])
null.to_csv("results/tables/r185_overlap_null.tsv", sep="\t", index=False); print(null.T.to_string())
