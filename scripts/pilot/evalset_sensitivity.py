#!/usr/bin/env python3
"""Liu A3: sensitivity of the distance enrichment score (DES) to the evaluation candidates (post hoc, amendment A013).

Predictions are fixed (released predictions and saved outputs of our runs); only the evaluation set changes.
1. Names of the evaluation panel that neither method can output: not in CellChat v1.0.0 `interaction_name_2` and not
   in SingleCellSignalR LRdb `ligand - receptor`. They are regenerated from the CellChat table by splitting every
   receptor complex into ligand-subunit names; all parent candidates are kept. Decided without any prediction.
2. DES on (i) the panel as released, (ii) the panel without those names with each tail = 10% of the remaining pairs,
   (iii) the same with the tail size of the unreduced panel. Tails are re-ranked after exclusion.
3. The same three evaluation sets for every saved run (native, strict 2x2, shared list), on the released 999-pair panel
   and on the recomputed 2,099-pair panel. Within a comparison all methods and lists are scored on the same set.
4. Matching by displayed name (as in the original code) next to matching by a key that keeps direction and complex
   composition (ligand>receptor subunits).
The scoring function below is an independent re-implementation; it is checked against the authors' function, and the
near/far cell-type classes are checked against an exact minimum within-group-sum-of-squares split into 3 groups.
Run: /data/conda/envs/rba3-py/bin/python -I scripts/pilot/evalset_sensitivity.py
"""
import os as _os; _REPO = _os.environ.get("RBA3_REPO", "/home/ubuntu/rba-experiments3"); _DATA = _os.environ.get("RBA3_DATA_ROOT", "/data/rba3")  # configurable roots
import contextlib, io, itertools, pickle, re, sys
from pathlib import Path
import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]; T = REPO / "results/tables"
Z = Path(f"{_DATA}/raw/liu2022_zenodo/extract/laputaliu-CCI_evaluation-8630647")
A3 = Z / "example_data/ST_A3_GSM4797918"; RUNS = Path(f"{_DATA}/runs"); DB = Path(f"{_DATA}/processed/db")
RUN = {"cc_full": "pilotA3_cc_native_triMean", "cc_mono": "pilotA3_cc_ccmono_triMean", "cc_b": "pilotA3_cc_scsrdb_triMean",
       "cc_h": "pilotA3_cc_common_triMean", "scsr_b": "pilotA3_scsr_native", "scsr_mono": "pilotA3_scsr_ccmono", "scsr_h": "pilotA3_scsr_common"}


def es(rank, weights, hits):
    """Weighted running-sum statistic of Liu et al. (cal_es_score): signed extreme of the cumulative sum."""
    w = np.asarray(weights, float); m = np.array([r in hits for r in rank], bool)
    ws, us = w[m].sum(), w[~m].sum()
    c = np.cumsum(np.where(m, w / (ws if ws != 0 else 1), -w / (us if us != 0 else 1)))
    return c.max() if c.max() > -c.min() else c.min()


def tails(panel, k):
    s = panel.sort_values(by=["d_rat", "p_val"]).iloc[:k]
    l = panel.sort_values(by=["d_rat", "p_val"], ascending=[False, True]).iloc[:k]
    return s, l


def des(panel, k, res, near, far, hitmap=None):
    """Mean statistic over near (short tail) and far (long tail) cell-type pairs. res: {ct pair: set of names or keys}.
    hitmap: None = a row is hit if its name is predicted; else {row name: set of keys}, hit if any key is predicted."""
    s, l = tails(panel, k); out = []
    for ctp, pred in res.items():
        tl = s if ctp in near else l if ctp in far else None
        if tl is None: continue
        hits = set(pred) if hitmap is None else {n for n in tl.index if hitmap.get(n, set()) & pred}
        out.append(es(list(tl.index), 1 - tl.p_val.values, hits))
    return float(np.mean(out)), len(out)


def three_groups(v):
    """Exact split of sorted values into 3 contiguous groups minimising the within-group sum of squares."""
    o = np.sort(v); n = len(o); best = None
    for i, j in itertools.combinations(range(1, n), 2):
        ss = sum(((g - g.mean()) ** 2).sum() for g in (o[:i], o[i:j], o[j:]))
        if best is None or ss < best[0]: best = (ss, o[i - 1], o[j])
    return best[1], best[2]  # near if <= first, far if >= second


def main():
    sys.path.insert(0, str(Z / "scripts")); import matplotlib; matplotlib.use("Agg")
    import extract_tool_results as etr
    cc = pd.read_csv(DB / "cellchat_v1.tsv", sep="\t"); sc = pd.read_csv(DB / "scsr_v1.tsv", sep="\t"); h = pd.read_csv(DB / "common_mono_cc_scsr.tsv", sep="\t")
    cc_names = set(cc.interaction_name_2.str.strip()); sc_names = set(sc.ligand_raw + " - " + sc.receptor_raw); outputable = cc_names | sc_names
    parents = {}
    for n in sorted(cc_names):
        m = re.match(r"^(.*) - \((.*)\)$", n)
        if m:
            for r in m.group(2).split("+"): parents.setdefault(f"{m.group(1)} - {r}", []).append(n)
    # name -> keys (direction and complex composition kept); a displayed name of CellChat or a raw name of either list
    name2key = {}
    for n, k in zip(cc.interaction_name_2.str.strip(), cc.key): name2key.setdefault(n, set()).add(k)
    for n, k in zip(sc.ligand_raw + " - " + sc.receptor_raw, sc.key): name2key.setdefault(n, set()).add(k)
    for n, k in zip(h.lig_sub + " - " + h.rec_sub, h.key): name2key.setdefault(n, set()).add(k)
    in2key = {}  # per run: the interaction name of the list that run received -> key (names repeat across lists with other keys)
    for tag, tab in [("cc_full", cc), ("cc_mono", cc[cc.is_monomer]), ("cc_b", sc), ("cc_h", h)]:
        m = {}
        for n, k in zip(tab.interaction_name, tab.key): m.setdefault(n, set()).add(k)
        assert all(len(v) == 1 for v in m.values()), f"{tag}: interaction_name maps to several keys"
        in2key[tag] = {n: next(iter(v)) for n, v in m.items()}
    h_keys = set(h.key); h_raw = set(h.lig_sub + " - " + h.rec_sub)

    # cell-type pair classes
    meta = pd.read_csv(A3 / "data/processed/st_meta.tsv", sep="\t", header=None, index_col=0); meta.columns = ["celltype"]
    pos = pd.read_csv(A3 / "data/processed/st_coord.tsv", sep="\t", index_col=0)
    with contextlib.redirect_stdout(io.StringIO()):
        avg = etr.cal_ct_avg_dis(meta, pos, nspot_cutoff=0); dt = etr.generate_ct_distype(avg)
    lo, hi = three_groups(avg.values)
    near0 = set(avg.index[avg.values <= lo]); far0 = set(avg.index[avg.values >= hi])
    assert near0 == set(dt.index[dt == 0]) and far0 == set(dt.index[dt == 1]), "k-means classes differ from the exact 3-group split"
    rv = lambda s: {x for i in s for x in (i, "|".join(i.split("|")[::-1]))}
    near, far = rv(near0), rv(far0)

    released = pickle.load(open(A3 / "evaluation_result/pkl/tool_res_dic.pkl", "rb")); ct_keys = list(released["cc"].keys())
    preds_name, preds_key, info = {}, {}, []
    for tag, tool in [("released_cc", "cc"), ("released_scsr", "scr")]:
        preds_name[tag] = {k: set(v) for k, v in released[tool].items()}
        preds_key[tag] = {k: set().union(*[name2key.get(i, set()) for i in v]) if v else set() for k, v in released[tool].items()}
    for tag, rid in RUN.items():
        d = RUNS / rid
        if tag.startswith("cc"):
            x = pd.read_csv(d / "cellchat_long.tsv", sep="\t"); x = x[x.pval < 0.05].copy(); x["ip"] = x.interaction_name_2.str.strip(); x["key"] = x.interaction_name.map(in2key[tag]); assert x.key.notna().all(), tag
        else:
            x = pd.read_csv(d / "scsr_long.tsv", sep="\t"); x = x[x.LRscore > 0.6].copy(); x["ip"] = x.ligand + " - " + x.receptor; x["key"] = x.ligand + ">" + x.receptor
        x["ctp"] = x.sender + "|" + x.receiver; pn, pk = {}, {}
        for k in ct_keys:
            a, b = k.split("|"); sub = x[x.ctp.isin([f"{a}|{b}", f"{b}|{a}"])]
            pn[k], pk[k] = set(sub.ip), set(sub.key)
        preds_name[tag], preds_key[tag] = pn, pk
        inj = [l for l in (d / "injected_raw_keys.txt").read_text().splitlines() if l.strip()]
        info.append(dict(run=tag, run_id=rid, n_injected_keys=len(set(inj)), n_selected_names=x.ip.nunique(), n_selected_keys=x.key.nunique()))
    n_near = sum(k in near for k in ct_keys); n_far = sum(k in far for k in ct_keys)

    d999 = pd.read_csv(A3 / "data/ip_dis_sinkhorn2/ip_distance_all.tsv", sep="\t", index_col=0)
    du = pd.read_csv(f"{_DATA}/processed/liuA3_drat/union_seed1.tsv", sep="\t", index_col=0); du = du[~du.index.duplicated()]
    panels = {"original_999": d999, "recomputed_2099": du}
    excl_rows, set_rows, score_rows, match_rows = [], [], [], []
    excl = {}
    for pn, p in panels.items():
        ex = [i for i in p.index if i not in outputable]; excl[pn] = set(ex)
        assert all(i in parents for i in ex), f"{pn}: an excluded name is not a ligand x receptor-subunit split"
        k0 = int(len(p) * 0.1); s0, l0 = tails(p, k0)
        for i in ex:
            excl_rows.append(dict(panel=pn, name=i, n_parent_candidates=len(parents[i]), parent_candidates=";".join(parents[i]),
                                  in_short_tail=i in s0.index, in_long_tail=i in l0.index))
        red = p[~p.index.isin(ex)]
        sets = {"all pairs": (p, k0), "outputable pairs, tail 10%": (red, int(len(red) * 0.1)), "outputable pairs, tail size fixed": (red, k0)}
        # shared-pair panels (restriction after running), kept as before
        ph = p[p.index.isin(h_raw)]; sets["shared pairs (after running)"] = (ph, int(len(ph) * 0.1))
        for sn, (pp, k) in sets.items():
            set_rows.append(dict(panel=pn, eval_set=sn, n_pairs=len(pp), tail_k=k, n_excluded=len(p) - len(pp), excluded_in_short_tail=int(sum(i in s0.index for i in ex)) if "outputable" in sn else 0,
                                 excluded_in_long_tail=int(sum(i in l0.index for i in ex)) if "outputable" in sn else 0, n_near_celltype_pairs=n_near, n_far_celltype_pairs=n_far))
            hm = {n: name2key.get(n, set()) for n in pp.index}
            for tag in preds_name:
                v, n = des(pp, k, preds_name[tag], near, far); vk, _ = des(pp, k, preds_key[tag], near, far, hitmap=hm)
                score_rows.append(dict(panel=pn, eval_set=sn, tail_k=k, run=tag, DES_name_match=v, DES_key_match=vk, n_celltype_pairs=n))
        # matching counts on the whole panel
        for tag in preds_name:
            names = set().union(*preds_name[tag].values()); keys = set().union(*preds_key[tag].values())
            match_rows.append(dict(panel=pn, run=tag, panel_rows=len(p), rows_with_key=int(sum(bool(name2key.get(n)) for n in p.index)),
                                   selected_names=len(names), rows_matched_by_name=int(sum(n in names for n in p.index)),
                                   selected_keys=len(keys), rows_matched_by_key=int(sum(bool(name2key.get(n, set()) & keys) for n in p.index)),
                                   shared_rows_by_name=int(sum(n in h_raw for n in p.index)), shared_rows_by_key=int(sum(bool(name2key.get(n, set()) & h_keys) for n in p.index)),
                                   shared_rows_matched_by_name=int(sum((n in h_raw) and (n in names) for n in p.index)),
                                   shared_rows_matched_by_key=int(sum(bool(name2key.get(n, set()) & h_keys & keys) for n in p.index))))
    # check against the authors' function on the released panel and predictions
    with contextlib.redirect_stdout(io.StringIO()):
        dtt = pd.concat([dt, pd.Series(dt.values, index=["|".join(i.split("|")[::-1]) for i in dt.index])]); dtt = dtt[~dtt.index.duplicated()]
        ref, _ = etr.generate_ES_dic_with_cumsum(d999, {"cc": released["cc"], "scr": released["scr"]}, dtt)
    S = pd.DataFrame(score_rows)
    for tool, tag in [("cc", "released_cc"), ("scr", "released_scsr")]:
        mine = S[(S.panel == "original_999") & (S.eval_set == "all pairs") & (S.run == tag)].DES_name_match.iloc[0]
        assert abs(mine - np.mean(ref[tool]["all"])) < 1e-12, (tool, mine, np.mean(ref[tool]["all"]))
    # gaps
    gap_rows = []
    for (pn, sn), g in S.groupby(["panel", "eval_set"], sort=False):
        for mt in ["DES_name_match", "DES_key_match"]:
            v = g.set_index("run")[mt]
            r = dict(panel=pn, eval_set=sn, tail_k=int(g.tail_k.iloc[0]), matching=mt.replace("DES_", "").replace("_match", ""),
                     released_cellchat=v["released_cc"], released_scsr=v["released_scsr"], released_gap=v["released_cc"] - v["released_scsr"],
                     native_gap_full=v["cc_full"] - v["scsr_b"], shared_gap=v["cc_h"] - v["scsr_h"],
                     strict_native_gap=v["cc_mono"] - v["scsr_b"], gap_within_list_a=v["cc_mono"] - v["scsr_mono"], gap_within_list_b=v["cc_b"] - v["scsr_b"])
            r["strict_method_part"] = (r["gap_within_list_a"] + r["gap_within_list_b"]) / 2; r["strict_list_part"] = r["strict_native_gap"] - r["strict_method_part"]
            r["list_effect_cellchat"] = v["cc_mono"] - v["cc_b"]; r["list_effect_scsr"] = v["scsr_mono"] - v["scsr_b"]
            r["cellchat_full_minus_mono"] = v["cc_full"] - v["cc_mono"]
            r["sign_reversal_native_to_shared"] = bool(np.sign(r["native_gap_full"]) != np.sign(r["shared_gap"]))
            r["sign_reversal_strict_native_to_shared"] = bool(np.sign(r["strict_native_gap"]) != np.sign(r["shared_gap"]))
            gap_rows.append(r)
    G = pd.DataFrame(gap_rows)
    E = pd.DataFrame(excl_rows); SR = pd.DataFrame(set_rows); MR = pd.DataFrame(match_rows).merge(pd.DataFrame(info), on="run", how="left")
    # shared list: displayed name differs from the raw gene names
    hh = h.assign(displayed=h.interaction_name_2.str.strip(), raw=h.lig_sub + " - " + h.rec_sub); diff = hh[hh.displayed != hh.raw]
    D = diff[["interaction_name", "displayed", "raw", "key"]].copy()
    for pn, p in panels.items():
        D[f"raw_name_in_{pn}"] = D.raw.isin(p.index); D[f"displayed_name_in_{pn}"] = D.displayed.isin(p.index)
    cch = set().union(*preds_name["cc_h"].values()); D["selected_by_cellchat_shared_run"] = D.displayed.isin(cch)
    summ = [dict(quantity="names of the original panel", n=len(d999)), dict(quantity="original panel: names in the CellChat list", n=int(d999.index.isin(cc_names).sum())),
            dict(quantity="original panel: names in the SingleCellSignalR list", n=int(d999.index.isin(sc_names).sum())),
            dict(quantity="original panel: names in neither list (excluded)", n=len(excl["original_999"])),
            dict(quantity="original panel: excluded names with several parent complexes", n=int((E[E.panel == "original_999"].n_parent_candidates > 1).sum())),
            dict(quantity="recomputed panel: names in neither list (excluded)", n=len(excl["recomputed_2099"])),
            dict(quantity="excluded names in both panels", n=len(excl["original_999"] & excl["recomputed_2099"])),
            dict(quantity="excluded names only in the original panel", n=len(excl["original_999"] - excl["recomputed_2099"])),
            dict(quantity="excluded names only in the recomputed panel", n=len(excl["recomputed_2099"] - excl["original_999"])),
            dict(quantity="original-panel excluded names absent from the recomputed panel", n=len(excl["original_999"] - set(du.index))),
            dict(quantity="released CellChat predictions (cell-type pair x name)", n=sum(len(v) for v in released["cc"].values())),
            dict(quantity="released SingleCellSignalR predictions (cell-type pair x name)", n=sum(len(v) for v in released["scr"].values())),
            dict(quantity="released CellChat predictions with an excluded name", n=sum(i in excl["original_999"] for v in released["cc"].values() for i in v)),
            dict(quantity="released SingleCellSignalR predictions with an excluded name", n=sum(i in excl["original_999"] for v in released["scr"].values() for i in v)),
            dict(quantity="near cell-type pairs", n=n_near), dict(quantity="far cell-type pairs", n=n_far),
            dict(quantity="shared list: pairs whose CellChat displayed name differs from the gene names", n=len(D))]
    S.to_csv(T / "pilot_evalset_scores.tsv", sep="\t", index=False); G.to_csv(T / "pilot_evalset_gaps.tsv", sep="\t", index=False)
    E.to_csv(T / "pilot_evalset_excluded.tsv", sep="\t", index=False); SR.to_csv(T / "pilot_evalset_sets.tsv", sep="\t", index=False)
    MR.to_csv(T / "pilot_evalset_matching.tsv", sep="\t", index=False); D.to_csv(T / "pilot_shared_name_mismatch.tsv", sep="\t", index=False)
    pd.DataFrame(summ).to_csv(T / "pilot_evalset_summary.tsv", sep="\t", index=False)
    with pd.option_context("display.width", 260, "display.max_columns", 40, "display.float_format", "{:.6f}".format):
        print(pd.DataFrame(summ).to_string()); print(SR.to_string())
        print(G[G.matching == "name"].drop(columns=["matching"]).T.to_string())
        print(G[G.matching == "key"][["panel", "eval_set", "released_gap", "native_gap_full", "shared_gap", "strict_native_gap", "strict_method_part", "strict_list_part"]].to_string())
        print(MR.to_string())


if __name__ == "__main__":
    main()
