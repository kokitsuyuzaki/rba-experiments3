"""TX1 inputs: CellCall example data -> h5ad; OmniPath signed directed PKN; CollecTRI net. Cached under /data/rba3/processed/tx1."""
import os, subprocess, pandas as pd, numpy as np, anndata as ad, decoupler as dc, omnipath as op
out = "/data/rba3/processed/tx1"; os.makedirs(out, exist_ok=True)
tsv = f"{out}/cellcall_example_tpm.tsv"
if not os.path.exists(tsv):
    subprocess.run(["/home/ubuntu/rba-experiments3/scripts/rr", "-e",
        f'e<-new.env(); load("/data/rba3/src/ShellyCoder_cellcall/inst/extdata/example_Data.Rdata", envir=e); write.table(e$in.content, "{tsv}", sep="\\t", quote=FALSE)'], check=True)
x = pd.read_csv(tsv, sep="\t", index_col=0)
a = ad.AnnData(X=x.T.values.astype(np.float32), obs=pd.DataFrame(index=x.columns), var=pd.DataFrame(index=x.index))
a.obs["celltype"] = pd.Categorical(a.obs_names.str.replace(r"^\d+_", "", regex=True))
a.X = np.log1p(a.X); a.raw = a.copy()
a.write_h5ad(f"{out}/cellcall_example.h5ad")
print(a, a.obs.celltype.value_counts().to_dict())
if not os.path.exists(f"{out}/pkn_omnipath.tsv"):
    it = op.interactions.OmniPath.get(genesymbols=True, directed=True)
    it = it[it.consensus_direction == True]
    mor = np.where(it.consensus_stimulation & ~it.consensus_inhibition, 1, np.where(it.consensus_inhibition & ~it.consensus_stimulation, -1, 0))
    pkn = pd.DataFrame({"source": it.source_genesymbol, "target": it.target_genesymbol, "mor": mor}).drop_duplicates(["source", "target"])
    pkn.to_csv(f"{out}/pkn_omnipath.tsv", sep="\t", index=False); print("pkn", len(pkn), pkn.mor.value_counts().to_dict())
if not os.path.exists(f"{out}/collectri.tsv"):
    c = dc.op.collectri(organism="human"); c.to_csv(f"{out}/collectri.tsv", sep="\t", index=False); print("collectri", len(c))
