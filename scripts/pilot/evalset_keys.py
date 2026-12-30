#!/usr/bin/env python3
"""Liu A3 (post hoc, amendment A014): evaluation-side keys built independently of the prediction side.

A013 matched "by key" through one name -> {keys of any list} map, so an evaluation row and a prediction with the same
displayed name but different genes still matched. Here the two sides get their keys from their own sources:
  evaluation side   released 999-pair panel: ligand / receptor columns of the table Liu et al. used to compute the
                    distances (cci_database/cc_ip_multi_split.tsv); recomputed 2,099-pair panel: the genes our distance
                    computation used (the same table plus SingleCellSignalR pairs)
  prediction side   CellChat: the list given to that run, ligand and receptor each expanded through CellChat's complex
                    table (key column of the list tables); released CellChat output: CellChat v1.0.0 by displayed name;
                    SingleCellSignalR: its input genes
A key is 'sorted ligand subunits > sorted receptor subunits' (direction kept). A displayed name that maps to several
keys on the prediction side is recorded as ambiguous and all its keys are kept as separate predictions.
Named conditions (the A013 name-based results are kept and reproduced):
  matching   name (displayed name, as in the original code) | key
  exclusion  none | name_not_in_either_list (A013: 196 names) | key_not_in_either_list (composition in neither list)
  tail       10% of the evaluation set | size of the unreduced panel
  panel      original_999 | recomputed_2099 ; plus the panels restricted afterwards to shared pairs (by name / by key)
Outputs (results/tables): pilot_keys_scores.tsv, pilot_keys_gaps.tsv, pilot_keys_sets.tsv, pilot_keys_name_vs_composition.tsv,
  pilot_keys_excluded.tsv, pilot_keys_ambiguous.tsv, pilot_keys_matching.tsv, pilot_keys_summary.tsv,
  pilot_keys_trimean.tsv (CellChat trimean vs mean under the same matching and exclusion rules)
Run: python -I scripts/pilot/evalset_keys.py   (RBA3_REPO / RBA3_DATA_ROOT override the locations)
"""
import contextlib, io, os, pickle, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import DATA, TABLES as T
from evalset_sensitivity import es, tails, des, three_groups, RUN  # scoring functions checked against the authors' code

Z = DATA / "raw/liu2022_zenodo/extract/laputaliu-CCI_evaluation-8630647"
A3 = Z / "example_data/ST_A3_GSM4797918"; RUNS = DATA / "runs"; DB = DATA / "processed/db"
# the two CellChat runs with the mean as group summary (same lists as cc_full and cc_h), added so that the trimean-vs-mean
# comparison is scored with the same matching and exclusion rules as everything else
RUN_ALL = dict(RUN, cc_full_mean="pilotA3_cc_native_mean", cc_h_mean="pilotA3_cc_common_mean")


def mk(lig, rec):
    """Key from subunit lists: direction kept, subunits sorted within each side."""
    f = lambda x: "+".join(sorted(p for p in str(x).replace("+", ",").split(",") if p))
    return f(lig) + ">" + f(rec)


def norm_key(k):
    l, r = k.split(">"); return mk(l, r)


def des_key(panel, k, pred_keys, near, far, row_key):
    """Key matching: a panel row is hit only if its own key (evaluation side) is among the predicted keys."""
    return des(panel, k, pred_keys, near, far, hitmap={n: {row_key[n]} for n in panel.index})


def main():
    sys.path.insert(0, str(Z / "scripts")); import matplotlib; matplotlib.use("Agg")
    import extract_tool_results as etr
    cc = pd.read_csv(DB / "cellchat_v1.tsv", sep="\t"); sc = pd.read_csv(DB / "scsr_v1.tsv", sep="\t"); h = pd.read_csv(DB / "common_mono_cc_scsr.tsv", sep="\t")
    for t in (cc, sc, h): t["key"] = t.key.map(norm_key)
    cc["name"] = cc.interaction_name_2.str.strip(); h["name"] = h.interaction_name_2.str.strip()
    cc_keys, sc_keys, h_keys = set(cc.key), set(sc.key), set(h.key)
    cc_names = set(cc.name); sc_names = set(sc.ligand_raw + " - " + sc.receptor_raw); h_raw = set(h.lig_sub + " - " + h.rec_sub)
    cc_name2keys = cc.groupby("name").key.agg(lambda s: sorted(set(s))).to_dict()

    # evaluation side
    liu = pd.read_csv(Z / "cci_database/cc_ip_multi_split.tsv", sep="\t", index_col=0)
    assert liu.interaction_name_2.is_unique
    liu_key = {n: mk(l, r) for n, l, r in zip(liu.interaction_name_2, liu.ligand, liu.receptor)}
    scu = sc.drop_duplicates("key"); sc_rows = {l + " - " + r: mk(l, r) for l, r in zip(scu.lig_sub, scu.rec_sub)}
    union_key = dict(liu_key); [union_key.setdefault(n, k) for n, k in sc_rows.items()]      # as in drat_union.panel_table: Liu's row wins
    d999 = pd.read_csv(A3 / "data/ip_dis_sinkhorn2/ip_distance_all.tsv", sep="\t", index_col=0)
    du = pd.read_csv(DATA / "processed/liuA3_drat/union_seed1.tsv", sep="\t", index_col=0); du = du[~du.index.duplicated()]
    panels = {"original_999": (d999, liu_key), "recomputed_2099": (du, union_key)}
    for pn, (p, rk) in panels.items(): assert all(n in rk for n in p.index), pn

    # cell-type pair classes (as at A013)
    meta = pd.read_csv(A3 / "data/processed/st_meta.tsv", sep="\t", header=None, index_col=0); meta.columns = ["celltype"]
    pos = pd.read_csv(A3 / "data/processed/st_coord.tsv", sep="\t", index_col=0)
    with contextlib.redirect_stdout(io.StringIO()):
        avg = etr.cal_ct_avg_dis(meta, pos, nspot_cutoff=0); dt = etr.generate_ct_distype(avg)
    lo, hi = three_groups(avg.values); near0 = set(avg.index[avg.values <= lo]); far0 = set(avg.index[avg.values >= hi])
    assert near0 == set(dt.index[dt == 0]) and far0 == set(dt.index[dt == 1])
    rv = lambda s: {x for i in s for x in (i, "|".join(i.split("|")[::-1]))}
    near, far = rv(near0), rv(far0)

    # prediction side
    released = pickle.load(open(A3 / "evaluation_result/pkl/tool_res_dic.pkl", "rb")); ct_keys = list(released["cc"].keys())
    pn_, pk_, amb = {}, {}, []
    pn_["released_cc"] = {k: set(v) for k, v in released["cc"].items()}
    pk_["released_cc"] = {k: {x for i in v for x in cc_name2keys.get(i, [])} for k, v in released["cc"].items()}
    assert all(i in cc_name2keys for v in released["cc"].values() for i in v)
    for n, ks in cc_name2keys.items():
        if len(ks) > 1: amb.append(dict(side="prediction", source="CellChat v1.0.0 displayed name", name=n, keys=";".join(ks),
                                        in_released_predictions=any(n in v for v in released["cc"].values())))
    pn_["released_scsr"] = {k: set(v) for k, v in released["scr"].items()}
    pk_["released_scsr"] = {k: {mk(*i.split(" - ")) for i in v} for k, v in released["scr"].items()}
    for tag, tab in [("cc_full", cc), ("cc_mono", cc[cc.is_monomer]), ("cc_b", sc), ("cc_h", h), ("cc_full_mean", cc), ("cc_h_mean", h)]:
        m = tab.groupby("interaction_name").key.agg(lambda s: sorted(set(s)))
        assert (m.map(len) == 1).all(), tag
        x = pd.read_csv(RUNS / RUN_ALL[tag] / "cellchat_long.tsv", sep="\t"); x = x[x.pval < 0.05].copy()
        x["ip"] = x.interaction_name_2.str.strip(); x["key"] = x.interaction_name.map(m.map(lambda v: v[0])); assert x.key.notna().all(), tag
        x["ctp"] = x.sender + "|" + x.receiver
        pn_[tag] = {k: set(x[x.ctp.isin([k, "|".join(k.split("|")[::-1])])].ip) for k in ct_keys}
        pk_[tag] = {k: set(x[x.ctp.isin([k, "|".join(k.split("|")[::-1])])].key) for k in ct_keys}
    for tag in ["scsr_b", "scsr_mono", "scsr_h"]:
        x = pd.read_csv(RUNS / RUN[tag] / "scsr_long.tsv", sep="\t"); x = x[x.LRscore > 0.6].copy()
        x["ip"] = x.ligand + " - " + x.receptor; x["key"] = [mk(l, r) for l, r in zip(x.ligand, x.receptor)]; x["ctp"] = x.sender + "|" + x.receiver
        pn_[tag] = {k: set(x[x.ctp.isin([k, "|".join(k.split("|")[::-1])])].ip) for k in ct_keys}
        pk_[tag] = {k: set(x[x.ctp.isin([k, "|".join(k.split("|")[::-1])])].key) for k in ct_keys}

    # A. same displayed name, different composition (evaluation side vs CellChat)
    rel_cc_names = set().union(*pn_["released_cc"].values()); nvc = []
    for pn, (p, rk) in panels.items():
        for n in p.index:
            if n in cc_name2keys and rk[n] not in cc_name2keys[n]:
                nvc.append(dict(panel=pn, name=n, evaluation_key=rk[n], cellchat_keys=";".join(cc_name2keys[n]),
                                evaluation_key_in_cellchat=rk[n] in cc_keys, evaluation_key_in_scsr=rk[n] in sc_keys,
                                in_released_cellchat_predictions=n in rel_cc_names))
    NVC = pd.DataFrame(nvc)

    # B. exclusions
    cc_by_lig = {}
    for k in cc_keys:
        l, r = k.split(">"); cc_by_lig.setdefault(l, []).append(set(r.split("+")))
    excl_rows, sets_rows, score_rows = [], [], []
    for pn, (p, rk) in panels.items():
        ex_name = [n for n in p.index if n not in cc_names and n not in sc_names]
        ex_key = [n for n in p.index if rk[n] not in cc_keys and rk[n] not in sc_keys]
        k0 = int(len(p) * 0.1); s0, l0 = tails(p, k0)
        for n in sorted(set(ex_name) | set(ex_key)):
            l, r = rk[n].split(">")
            par = [f"{l}>{'+'.join(sorted(c))}" for c in cc_by_lig.get(l, []) if set(r.split("+")) < c]
            excl_rows.append(dict(panel=pn, name=n, evaluation_key=rk[n], excluded_by_name=n in ex_name, excluded_by_key=n in ex_key,
                                  n_parent_complexes_by_genes=len(par), parent_complexes_by_genes=";".join(sorted(par)),
                                  in_short_tail=n in s0.index, in_long_tail=n in l0.index))
        red_n = p[~p.index.isin(ex_name)]; red_k = p[~p.index.isin(ex_key)]
        ph_n = p[p.index.isin(h_raw)]; ph_k = p[[rk[n] in h_keys for n in p.index]]
        sets = {("none", "10%"): (p, k0),
                ("name_not_in_either_list", "10%"): (red_n, int(len(red_n) * 0.1)), ("name_not_in_either_list", "unreduced size"): (red_n, k0),
                ("key_not_in_either_list", "10%"): (red_k, int(len(red_k) * 0.1)), ("key_not_in_either_list", "unreduced size"): (red_k, k0),
                ("restricted_to_shared_by_name", "10%"): (ph_n, int(len(ph_n) * 0.1)), ("restricted_to_shared_by_key", "10%"): (ph_k, int(len(ph_k) * 0.1))}
        for (exn, tl), (pp, k) in sets.items():
            sets_rows.append(dict(panel=pn, exclusion=exn, tail=tl, n_pairs=len(pp), tail_k=k,
                                  rows_only_in_name_version=len(set(ph_n.index) - set(ph_k.index)) if exn.startswith("restricted") else np.nan,
                                  rows_only_in_key_version=len(set(ph_k.index) - set(ph_n.index)) if exn.startswith("restricted") else np.nan))
            for tag in pn_:
                vn, n = des(pp, k, pn_[tag], near, far); vk, _ = des_key(pp, k, pk_[tag], near, far, rk)
                score_rows.append(dict(panel=pn, exclusion=exn, tail=tl, n_pairs=len(pp), tail_k=k, run=tag, DES_name=vn, DES_key=vk, n_celltype_pairs=n))
    S = pd.DataFrame(score_rows); E = pd.DataFrame(excl_rows); SR = pd.DataFrame(sets_rows)
    mrows = []      # panel rows matched at evaluation (any cell-type pair), by name and by key
    for pn, (p, rk) in panels.items():
        for tag in pn_:
            names = set().union(*pn_[tag].values()); keys = set().union(*pk_[tag].values())
            bn = {n for n in p.index if n in names}; bk = {n for n in p.index if rk[n] in keys}
            mrows.append(dict(panel=pn, run=tag, panel_rows=len(p), selected_names=len(names), selected_keys=len(keys), rows_matched_by_name=len(bn),
                              rows_matched_by_key=len(bk), matched_by_name_only=len(bn - bk), matched_by_key_only=len(bk - bn)))
    pd.DataFrame(mrows).to_csv(T / "pilot_keys_matching.tsv", sep="\t", index=False)

    gap = []
    for (pn, exn, tl), g in S.groupby(["panel", "exclusion", "tail"], sort=False):
        for mt in ["name", "key"]:
            v = g.set_index("run")[f"DES_{mt}"]
            r = dict(panel=pn, exclusion=exn, tail=tl, n_pairs=int(g.n_pairs.iloc[0]), tail_k=int(g.tail_k.iloc[0]), matching=mt,
                     released_cellchat=v["released_cc"], released_scsr=v["released_scsr"], released_gap=v["released_cc"] - v["released_scsr"],
                     native_gap_full=v["cc_full"] - v["scsr_b"], shared_gap=v["cc_h"] - v["scsr_h"], strict_native_gap=v["cc_mono"] - v["scsr_b"],
                     gap_within_list_a=v["cc_mono"] - v["scsr_mono"], gap_within_list_b=v["cc_b"] - v["scsr_b"])
            r["strict_method_part"] = (r["gap_within_list_a"] + r["gap_within_list_b"]) / 2; r["strict_list_part"] = r["strict_native_gap"] - r["strict_method_part"]
            r["list_effect_cellchat"] = v["cc_mono"] - v["cc_b"]; r["list_effect_scsr"] = v["scsr_mono"] - v["scsr_b"]
            r["sign_reversal_native_to_shared"] = bool(np.sign(r["native_gap_full"]) != np.sign(r["shared_gap"]))
            r["sign_reversal_strict_native_to_shared"] = bool(np.sign(r["strict_native_gap"]) != np.sign(r["shared_gap"]))
            gap.append(r)
    G = pd.DataFrame(gap)

    # CellChat trimean vs mean, own list (N) and shared list (H), on every evaluation set and under both matchings
    tri = []
    for (pn, exn, tl), g in S.groupby(["panel", "exclusion", "tail"], sort=False):
        for mt in ["name", "key"]:
            v = g.set_index("run")[f"DES_{mt}"]
            r = dict(panel=pn, exclusion=exn, tail=tl, n_pairs=int(g.n_pairs.iloc[0]), tail_k=int(g.tail_k.iloc[0]), matching=mt,
                     own_trimean=v["cc_full"], own_mean=v["cc_full_mean"], shared_trimean=v["cc_h"], shared_mean=v["cc_h_mean"])
            r["gain_own_list"] = r["own_trimean"] - r["own_mean"]; r["gain_shared_list"] = r["shared_trimean"] - r["shared_mean"]
            r["shared_minus_own"] = r["gain_shared_list"] - r["gain_own_list"]
            r["sign_differs"] = bool(np.sign(r["gain_own_list"]) != np.sign(r["gain_shared_list"]))
            tri.append(r)
    TR = pd.DataFrame(tri)
    kn = TR.pivot_table(index=["panel", "exclusion", "tail"], columns="matching", values=["own_trimean", "own_mean", "shared_trimean", "shared_mean", "gain_own_list", "gain_shared_list"], sort=False)
    for c in ["own_trimean", "own_mean", "shared_trimean", "shared_mean", "gain_own_list", "gain_shared_list"]:
        TR[f"{c}_key_minus_name"] = [kn.loc[(a, b, c_), (c, "key")] - kn.loc[(a, b, c_), (c, "name")] for a, b, c_ in zip(TR.panel, TR.exclusion, TR["tail"])]
    TR.to_csv(T / "pilot_keys_trimean.tsv", sep="\t", index=False)
    # the name-matched rows reproduce the earlier trimean table
    pf = pd.read_csv(T / "pilot_db_feature.tsv", sep="\t").set_index("panel")
    for old_p, (pn, exn) in {"liu999": ("original_999", "none"), "common_h": ("original_999", "restricted_to_shared_by_name"),
                             "union": ("recomputed_2099", "none"), "union_h": ("recomputed_2099", "restricted_to_shared_by_name")}.items():
        n = TR[(TR.panel == pn) & (TR.exclusion == exn) & (TR["tail"] == "10%") & (TR.matching == "name")].iloc[0]
        assert abs(n.gain_own_list - pf.dN[old_p]) < 1e-12 and abs(n.gain_shared_list - pf.dH[old_p]) < 1e-12, old_p

    # reproduce the A013 name-based table
    old = pd.read_csv(T / "pilot_evalset_gaps.tsv", sep="\t"); old = old[old.matching == "name"]
    mp = {"all pairs": ("none", "10%"), "outputable pairs, tail 10%": ("name_not_in_either_list", "10%"),
          "outputable pairs, tail size fixed": ("name_not_in_either_list", "unreduced size"), "shared pairs (after running)": ("restricted_to_shared_by_name", "10%")}
    for _, o in old.iterrows():
        exn, tl = mp[o.eval_set]; n = G[(G.panel == o.panel) & (G.exclusion == exn) & (G["tail"] == tl) & (G.matching == "name")].iloc[0]
        for c in ["released_gap", "native_gap_full", "shared_gap", "strict_native_gap", "strict_method_part", "strict_list_part"]:
            assert abs(n[c] - o[c]) < 1e-12, (o.panel, o.eval_set, c)

    # shared list: displayed name vs gene names, with the duplicate rule
    cm = cc[cc.is_monomer & cc.key.isin(set(cc[cc.is_monomer].key) & sc_keys)].copy(); cm["raw"] = cm.lig_sub + " - " + cm.rec_sub
    first = cm.drop_duplicates("key")
    e9 = E[E.panel == "original_999"]
    summ = [("original panel: rows", len(d999)),
            ("original panel: displayed name in CellChat but composition differs", int((NVC.panel == "original_999").sum())),
            ("... of these, displayed name among the released CellChat predictions", int(NVC[NVC.panel == "original_999"].in_released_cellchat_predictions.sum())),
            ("recomputed panel: displayed name in CellChat but composition differs", int((NVC.panel == "recomputed_2099").sum())),
            ("original panel: names in neither list (exclusion by name)", int(e9.excluded_by_name.sum())),
            ("original panel: composition in neither list", int(e9.excluded_by_key.sum())),
            ("original panel: excluded by name and by composition", int((e9.excluded_by_name & e9.excluded_by_key).sum())),
            ("original panel: excluded by composition only", int((~e9.excluded_by_name & e9.excluded_by_key).sum())),
            ("original panel: excluded by name only", int((e9.excluded_by_name & ~e9.excluded_by_key).sum())),
            ("original panel: name-excluded rows whose genes are a ligand and a proper subset of a CellChat receptor complex", int((e9.excluded_by_name & (e9.n_parent_complexes_by_genes > 0)).sum())),
            ("original panel: name-excluded rows with no such complex", int((e9.excluded_by_name & (e9.n_parent_complexes_by_genes == 0)).sum())),
            ("original panel: name-excluded rows with several such complexes", int((e9.excluded_by_name & (e9.n_parent_complexes_by_genes > 1)).sum())),
            ("recomputed panel: names in neither list", int(E[E.panel == "recomputed_2099"].excluded_by_name.sum())),
            ("recomputed panel: composition in neither list", int(E[E.panel == "recomputed_2099"].excluded_by_key.sum())),
            ("shared single-protein rows before removing duplicate keys", len(cm)),
            ("... displayed name differs from gene names", int((cm.name != cm.raw).sum())),
            ("shared pairs after keeping the first row per key", len(first)),
            ("... displayed name differs from gene names", int((first.name != first.raw).sum())),
            ("CellChat displayed names with several keys", sum(len(v) > 1 for v in cc_name2keys.values()))]
    for pn in panels:
        for exn in ["restricted_to_shared_by_name", "restricted_to_shared_by_key"]:
            summ.append((f"{pn}: rows, {exn}", int(SR[(SR.panel == pn) & (SR.exclusion == exn)].n_pairs.iloc[0])))
    summ = pd.DataFrame(summ, columns=["quantity", "n"])
    summ.to_csv(T / "pilot_keys_summary.tsv", sep="\t", index=False)
    S.to_csv(T / "pilot_keys_scores.tsv", sep="\t", index=False); G.to_csv(T / "pilot_keys_gaps.tsv", sep="\t", index=False)
    SR.to_csv(T / "pilot_keys_sets.tsv", sep="\t", index=False); NVC.to_csv(T / "pilot_keys_name_vs_composition.tsv", sep="\t", index=False)
    E.to_csv(T / "pilot_keys_excluded.tsv", sep="\t", index=False); pd.DataFrame(amb).to_csv(T / "pilot_keys_ambiguous.tsv", sep="\t", index=False)
    with pd.option_context("display.width", 250, "display.max_columns", 30, "display.float_format", "{:.6f}".format):
        print(summ.to_string(index=False))
        print(G[["panel", "exclusion", "tail", "n_pairs", "tail_k", "matching", "released_gap", "native_gap_full", "shared_gap", "strict_native_gap",
                 "strict_method_part", "strict_list_part", "sign_reversal_native_to_shared"]].to_string(index=False))
        print(TR[["panel", "exclusion", "tail", "matching", "own_trimean", "own_mean", "shared_trimean", "shared_mean", "gain_own_list", "gain_shared_list", "sign_differs", "own_trimean_key_minus_name"]].to_string(index=False))
        print(e9[e9.excluded_by_name & (e9.n_parent_complexes_by_genes == 0)].name.tolist())


if __name__ == "__main__":
    main()
