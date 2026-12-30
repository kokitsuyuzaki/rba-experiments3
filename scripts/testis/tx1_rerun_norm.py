"""Testis benchmark, amendment A014: rerun LIANA with the labelled pairs added to each list in LIANA's own notation
(a receptor complex written 'FZD3,LRP5' in the label table is added as 'FZD3_LRP5'). The A003 runs, which added the
pairs as written, are kept unchanged in results/plot_data/tx1_scores/. Also writes the list given to every run
(results/plot_data/tx1_lists.tsv.gz) so that 'not in the list' and 'in the list but no output' can be told apart.
Usage: python -I scripts/testis/tx1_rerun_norm.py   (RBA3_REPO / RBA3_DATA_ROOT override the locations)"""
import os, sys, warnings
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pandas as pd, anndata as ad, liana as li
from concurrent.futures import ProcessPoolExecutor
from paths import DATA, TABLES, PLOT
from tx1_score import liana_form, split_label
warnings.filterwarnings("ignore")
RES = ['cellcall', 'cellchatdb', 'cellinker', 'cellphonedb', 'celltalkdb', 'connectomedb2020', 'consensus', 'embrace',
       'guide2pharma', 'hpmr', 'icellnet', 'italk', 'lrdb']
SRC, TGT = "ST", "SSC"


def labels():
    t = pd.read_csv(TABLES / "source/cellcall2021_tableS3.tsv", sep="\t")
    p = pd.DataFrame({"LR": t.lr, "literature": t.literature_supported.astype(int)})
    p["ligand"], p["receptor"] = zip(*map(split_label, p.LR))
    return p


def resources():
    rs = {r: li.rs.select_resource(r)[["ligand", "receptor"]].drop_duplicates() for r in RES}
    common = set.intersection(*[set(zip(d.ligand, d.receptor)) for d in rs.values()])
    rs["common_H"] = pd.DataFrame(sorted(common), columns=["ligand", "receptor"])
    return rs


def run(job):
    name, res_df, add = job
    a = ad.read_h5ad(DATA / "processed/tx1/cellcall_example.h5ad")
    res = pd.concat([res_df, add], ignore_index=True).drop_duplicates()
    li.mt.rank_aggregate(a, groupby="celltype", resource=res, expr_prop=0.01, verbose=False, use_raw=True, seed=1337)
    A = a.uns["liana_res"].copy(); A["LR"] = A.ligand_complex.astype(str) + "-" + A.receptor_complex.astype(str)
    return name, res, A[(A.source == SRC) & (A.target == TGT)].copy()


def main():
    out = PLOT / "tx1_scores_norm"; out.mkdir(exist_ok=True)
    lab = labels(); rs = resources()
    asrun = lab[["ligand", "receptor"]]
    norm = pd.DataFrame({"ligand": lab.ligand.map(liana_form), "receptor": lab.receptor.map(liana_form)})
    lists = []
    for k, v in rs.items():
        lists.append(v.assign(resource=k, supplement="none"))
        lists.append(pd.concat([v, asrun], ignore_index=True).drop_duplicates().assign(resource=k, supplement="as_run"))
        lists.append(pd.concat([v, norm], ignore_index=True).drop_duplicates().assign(resource=k, supplement="normalized"))
    pd.concat(lists).to_csv(PLOT / "tx1_lists.tsv.gz", sep="\t", index=False)
    with ProcessPoolExecutor(max_workers=8) as ex:
        for name, res, B in ex.map(run, [(k, v, norm) for k, v in rs.items()]):
            B.to_csv(out / f"liana_{name}_supp1.tsv", sep="\t", index=False); print(name, len(res), len(B), flush=True)


if __name__ == "__main__":
    main()
