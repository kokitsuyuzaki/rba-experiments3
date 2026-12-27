"""CX1 (docs/amendments.md A005): receptor-based prediction of cell-type responsiveness to cytokines,
evaluated on held-out donors of the Human Cytokine Dictionary (pseudobulks). Resource x multimer rule (OFF/ON).
Cell types: fine level only (coarse B_cell, Mono, CD4_T_cell, CD8_T_cell overlap with fine types and are excluded)."""
import sys, glob, re, numpy as np, pandas as pd, anndata as ad, liana as li
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(REPO / "scripts"))
from rba3.metrics import rank_concordance
PB = Path("/data/rba3/processed/cytokine_dict/pseudobulks"); OUT = Path("/data/rba3/runs/cx1"); OUT.mkdir(parents=True, exist_ok=True)
FINE = ["Naive_B_cell", "Intermediate_B_cell", "Plasmablast", "CD14_Mono", "CD16_Mono", "CD4_Memory_T_cell_", "CD4_Naive_T_cell_",
        "CD8_Memory_T_cell", "CD8_Naive_T_cell", "Treg", "MAIT", "NKT", "NK_CD56hi", "NK_CD56low", "ILC", "cDC", "pDC", "HSPC", "Granulocyte", "Platelet"]
FOLDS = [[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]]
THR = 0.10

def resources():
    cc = pd.read_csv("/data/rba3/processed/db/cellchat_v1.tsv", sep="\t")
    out = {"CellChatDB_v1": [(l, frozenset(r.split(","))) for l, r in zip(cc.lig_sub, cc.rec_sub) if "," not in l]}
    sc = pd.read_csv("/data/rba3/processed/db/scsr_v1.tsv", sep="\t")
    out["SCSR_LRdb_v1"] = [(l, frozenset([r])) for l, r in zip(sc.ligand_raw, sc.receptor_raw)]
    for nm in ["cellphonedb", "consensus"]:
        d = li.rs.select_resource(nm)
        out[f"LIANA_{nm}"] = [(l, frozenset(r.split("_"))) for l, r in zip(d.ligand, d.receptor) if "_" not in l]
    return out

def dense(x):
    return np.asarray(x.toarray() if hasattr(x, "toarray") else x, dtype=float)

_CACHE = {}
def load_ct(ct, cond):
    if (ct, cond) in _CACHE: return _CACHE[(ct, cond)]
    _CACHE[(ct, cond)] = _load(ct, cond); return _CACHE[(ct, cond)]

def _load(ct, cond):
    f = PB / f"pbulk_{ct}_{cond}.h5ad"
    if not f.exists(): return None
    a = ad.read_h5ad(f); a.X = dense(a.X); a.layers["psbulk_props"] = dense(a.layers["psbulk_props"]); a.uns = {}; a.var = a.var[[]]; a.obs["dnum"] = a.obs.donor.str.replace("Donor", "").astype(int)
    return a

def main(mode="main", min_cells=0):
    info = pd.read_excel("/data/rba3/src/theislab_HumanCytokineDict/annotations/cytokine_info.xlsx", sheet_name="all_cytokines")
    info = info[info.parse_cytokine == True]
    cyt2gene = dict(zip(info.name, info.gene))
    files = sorted(glob.glob(str(PB / "pbulk_*.h5ad")))
    conds = sorted({re.sub(r"^pbulk_(" + "|".join(map(re.escape, FINE)) + r")_", "", Path(f).stem) for f in files if any(Path(f).stem.startswith(f"pbulk_{c}_") for c in FINE)})
    conds = [c for c in conds if c not in ("PBS", "PBS_by_well") and c in cyt2gene]
    res = resources()
    # PBS per cell type
    pbs = {ct: load_ct(ct, "PBS") for ct in FINE}
    pbs = {k: v for k, v in pbs.items() if v is not None}
    genes = list(pbs[next(iter(pbs))].var_names)
    lr_genes = {g for r in res.values() for l, rs in r for g in {l, *rs}}
    rows, pred_rows = [], []
    for fi, ev in enumerate(FOLDS):
        trn = [d for d in range(1, 13) if d not in ev]
        cpm = lambda a, ds: (a[a.obs.dnum.isin(ds)].X / a[a.obs.dnum.isin(ds)].obs.psbulk_counts.values[:, None] * 1e6)
        mean = pd.DataFrame({ct: np.asarray(cpm(a, trn)).mean(axis=0) for ct, a in pbs.items()}, index=genes)
        det = pd.DataFrame({ct: np.asarray(a[a.obs.dnum.isin(trn)].layers["psbulk_props"]).mean(axis=0) for ct, a in pbs.items()}, index=genes)
        keep = (mean > 1).all(axis=1).values & ~np.isin(np.array(genes), list(lr_genes))
        eg_idx = np.where(keep)[0]
        DIFF, GEN = {}, {}
        for ct, a0 in pbs.items():
            for cyt in conds:
                a1 = load_ct(ct, cyt)
                if a1 is None: continue
                vd = {}
                for d in ev:
                    s_ = a1[a1.obs.dnum == d]; p_ = a0[a0.obs.dnum == d]
                    if s_.n_obs == 0 or p_.n_obs == 0: continue
                    if min(s_.obs.psbulk_n_cells.values[0], p_.obs.psbulk_n_cells.values[0]) < min_cells: continue
                    ls = np.log2(s_.X[0, eg_idx] / s_.obs.psbulk_counts.values[0] * 1e6 + 1)
                    lp = np.log2(p_.X[0, eg_idx] / p_.obs.psbulk_counts.values[0] * 1e6 + 1)
                    vd[d] = ls - lp
                if vd: DIFF[(fi, ct, cyt)] = vd
            for d in ev:
                vv = [DIFF[(fi, ct, c)][d] for c in conds if (fi, ct, c) in DIFF and d in DIFF[(fi, ct, c)]]
                if vv: GEN[(fi, ct, d)] = np.mean(vv, axis=0)
        for cyt in conds:
            lig = cyt2gene[cyt]
            # observed response per cell type (held-out donors)
            resp = {}
            for ct, a0 in pbs.items():
                vd = DIFF.get((fi, ct, cyt))
                if vd is None: continue
                vs = [v - GEN[(fi, ct, d)] if mode == "S2" else v for d, v in vd.items()]
                if len(vs) >= 2:
                    V = np.vstack(vs); n = len(vs); G = V @ V.T
                    resp[ct] = (G.sum() - np.trace(G)) / 2 / (len(eg_idx) * n * (n - 1) / 2)
            if len(resp) < 3: continue
            cts = sorted(resp)
            for rname, pairs in res.items():
                cplx = sorted({r for l, r in pairs if l == lig}, key=lambda s: sorted(s))
                common = None
                for scope in ["native", "common"]:
                    if scope == "common":
                        sets = [{r for l, r in p if l == lig} for p in res.values()]
                        cplx_s = sorted(set.intersection(*sets), key=lambda s: sorted(s)) if all(sets) else []
                    else:
                        cplx_s = cplx
                    cplx_s = [c for c in cplx_s if all(g in mean.index for g in c)]
                    for rule in ["OFF", "ON"]:
                        if not cplx_s:
                            rows.append(dict(fold=fi + 1, cytokine=cyt, ligand=lig, resource=rname, scope=scope, rule=rule, n_complex=0, n_ct=len(cts), concordance=np.nan, status="no_receptor_in_resource"))
                            continue
                        sc = []
                        for ct in cts:
                            best = 0.0
                            for c in cplx_s:
                                m = np.array([mean.at[g, ct] for g in c]); p = np.array([det.at[g, ct] for g in c]) > THR
                                v = (m[p].max() if p.any() else 0.0) if rule == "OFF" else (m.min() if p.all() else 0.0)
                                best = max(best, v)
                            sc.append(best)
                        conc = rank_concordance(sc, [resp[c] for c in cts])
                        rows.append(dict(fold=fi + 1, cytokine=cyt, ligand=lig, resource=rname, scope=scope, rule=rule, n_complex=len(cplx_s),
                                         multi_subunit=any(len(c) > 1 for c in cplx_s), n_ct=len(cts), concordance=conc, status="ok"))
                        for ct, s_ in zip(cts, sc): pred_rows.append(dict(fold=fi + 1, cytokine=cyt, resource=rname, scope=scope, rule=rule, cell_type=ct, score=s_, response=resp[ct]))
        print("fold", fi + 1, "done; eval genes", len(eg_idx), flush=True)
    R = pd.DataFrame(rows); R["analysis"] = mode
    suf = "" if mode == "main" else f"_{mode}"
    R.to_csv(REPO / f"results/tables/cx1_concordance{suf}.tsv", sep="\t", index=False)
    pd.DataFrame(pred_rows).assign(analysis=mode).to_csv(OUT / f"predictions{suf}.tsv.gz", sep="\t", index=False)
    ok = R[R.status == "ok"]
    print(ok.groupby(["scope", "resource", "rule"]).concordance.agg(["mean", "count"]).round(3).to_string())

if __name__ == "__main__":
    m = sys.argv[1] if len(sys.argv) > 1 else "main"
    main(m, 0 if m == "main" else 50)
