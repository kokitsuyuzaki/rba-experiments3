"""Small positive and negative examples for the scoring functions themselves (amendment A014):
missing-pair masks, alternative notations of a complex, same name with another composition, direction."""
import sys
from pathlib import Path
import numpy as np, pandas as pd, pytest
R = Path(__file__).resolve().parents[1]
for p in ("scripts", "scripts/testis", "scripts/pilot"): sys.path.insert(0, str(R / p))
import tx1_score as S
from evalset_sensitivity import des, tails
from evalset_keys import mk, des_key, norm_key


# ---------- keys ----------
def test_key_ignores_separator_and_order_but_not_direction_or_composition():
    assert S.pair_key("WNT3", "FZD3,LRP5") == S.pair_key("WNT3", "LRP5_FZD3")           # two notations of one complex
    assert S.pair_key("WNT3", "FZD3_LRP5") != S.pair_key("WNT3", "FZD3_LRP6")           # other composition
    assert S.pair_key("WNT3", "FZD3") != S.pair_key("WNT3", "FZD3_LRP5")                # subunit is not the complex
    assert S.pair_key("A", "B") != S.pair_key("B", "A")                                 # direction
    assert mk("CDH1", "ITGB1,ITGA1") == mk("CDH1", "ITGA1+ITGB1") == norm_key("CDH1>ITGB1+ITGA1")
    assert mk("CDH1", "ITGA1,ITGB1") != mk("CDH1", "ITGA2,ITGB1") and mk("A", "B") != mk("B", "A")


def test_subunit_containment_is_looser_than_exact_key():
    lab = S.pair_key("WNT3", "FZD3,LRP5")
    assert S.contains_subunits(lab, S.pair_key("WNT3", "FZD3")) and lab != S.pair_key("WNT3", "FZD3")
    assert not S.contains_subunits(lab, S.pair_key("WNT3", "FZD3_LRP6"))                # LRP6 is not in the label
    assert not S.contains_subunits(lab, S.pair_key("FZD3", "WNT3"))                     # direction


# ---------- testis scoring ----------
def _toy():
    lab = pd.DataFrame({"LR": ["L1-R1", "L2-R2", "L3-R3", "L4-R4", "L5-RA,RB", "L6-R6"], "literature": [1, 0, 1, 0, 1, 0]})
    lab["ligand"], lab["receptor"] = zip(*map(S.split_label, lab.LR))
    B = pd.DataFrame({"ligand_complex": ["L1", "L2", "L5", "L9"], "receptor_complex": ["R1", "R2", "RB_RA", "R9"], "lrscore": [0.9, 0.5, 0.7, 0.8]})
    # receptors of unpredicted pairs differ in their TF coefficient: R3 (a positive) is strongly favoured
    paths = pd.DataFrame({"receptor_complex": ["R1", "R2", "R3", "R4", "R6"], "TF": ["T"] * 5, "total_effect": [1] * 5})
    paths = pd.concat([paths.assign(TF="T1"), paths.assign(TF="T2")]); tf = pd.DataFrame({"TF": ["T1", "T2"], "stat": [1.0, 0.5]})
    paths.loc[(paths.receptor_complex == "R3"), "total_effect"] = 5
    return lab, B, paths, tf


def test_string_matching_misses_the_complex_and_key_matching_finds_it():
    lab, B, _, _ = _toy()
    Bs, ls = S.attach_ids(B, lab, "string"); Bk, lk = S.attach_ids(B, lab, "key")
    assert not Bs.pid.isin(ls[ls.LR == "L5-RA,RB"].pid).any()
    assert Bk.pid.isin(lk[lk.LR == "L5-RA,RB"].pid).sum() == 1


def test_masks_and_tied_floor():
    lab, B, paths, tf = _toy(); B, lab = S.attach_ids(B, lab, "key")
    inlist = set(B.pid) | {lab.pid[2]}                                       # L3-R3 was in the list but gave no output
    f = S.fixed_floor_tied(B, lab, set(lab.pid), "lrscore", inlist).set_index("pid")
    assert f.loc[lab.pid[2], "mask"] == "in_list_no_output" and f.loc[lab.pid[3], "mask"] == "not_in_list" and f.loc[lab.pid[0], "mask"] == "scored"
    un = f[f["mask"] != "scored"]; assert un.score.nunique() == 1 and un.score.iloc[0] < f[f["mask"] == "scored"].score.min()
    g = S.fixed_floor_tied(B, lab, set(lab.pid), "lrscore", inlist, paths, tf).set_index("pid")
    assert g.loc[lab.pid[4], "mask"] == "output_no_tf_path"                 # the complex has an output but no path
    assert g[g["mask"] != "scored"].score.nunique() == 1                    # unpredicted pairs stay tied under the TF term
    t = S.fixed_floor_tied(B, lab, set(lab.pid), "lrscore", inlist, paths, tf, nopath="tier").set_index("pid")
    assert t[t["mask"] == "scored"].score.min() > t.loc[lab.pid[4], "score"] > t[t["mask"].isin(["not_in_list", "in_list_no_output"])].score.max()


def test_floor_never_exceeds_ceiling_but_released_code_path_can():
    lab, B, paths, tf = _toy(); B, lab = S.attach_ids(B, lab, "key")
    f = S.fixed_floor_tied(B, lab, set(lab.pid), "lrscore", set(B.pid), paths, tf)
    y = f.literature.values; p = int(((f["mask"] == "scored") & (y == 1)).sum())
    assert S.auroc(y, f.score) <= S.auroc_ceiling(int(y.sum()), p) + 1e-12
    o = S.fixed_orig_code(S.score_orig_code(B, lab, "lrscore", paths, tf), lab, set(lab.pid))
    # counter-example: the released-code path ranks the unpredicted positive L3-R3 above unpredicted negatives through its TF coefficient
    s = o.set_index("pid").score
    assert s[lab.pid[2]] > s[lab.pid[3]] and s[lab.pid[2]] > s[lab.pid[5]]
    assert S.auroc(o.literature, o.score) > S.auroc_ceiling(int(y.sum()), p)


def test_labels_do_not_enter_the_scores():
    lab, B, paths, tf = _toy(); B, lab = S.attach_ids(B, lab, "key")
    a = S.fixed_floor_tied(B, lab, set(lab.pid), "lrscore", set(B.pid), paths, tf)
    lab2 = lab.assign(literature=1 - lab.literature)
    b = S.fixed_floor_tied(B, lab2, set(lab.pid), "lrscore", set(B.pid), paths, tf)
    assert (a.score.values == b.score.values).all() and (a["mask"].values == b["mask"].values).all()


def test_auroc_ties_and_bounds():
    assert S.auroc([1, 0], [1, 1]) == 0.5 and S.auroc([1, 0], [2, 1]) == 1.0 and np.isnan(S.auroc([1, 1], [1, 2]))
    assert S.auroc_ceiling(79, 14) == pytest.approx(0.58861, abs=1e-5) and S.auroc_ceiling(79, 0) == 0.5


# ---------- distance enrichment score ----------
def _panel():
    names = [f"L{i} - R{i}" for i in range(20)]
    return pd.DataFrame({"d_rat": np.linspace(0.5, 1.5, 20), "p_val": np.linspace(0.01, 0.5, 20)}, index=names)


def test_des_same_name_other_composition_is_a_hit_by_name_only():
    p = _panel(); near, far = {"a|b"}, {"c|d"}
    row_key = {n: mk(*n.split(" - ")) for n in p.index}
    row_key["L0 - R0"] = mk("L0", "RX")                                      # evaluation side: other receptor under the same name
    pred_name = {"a|b": {"L0 - R0", "L1 - R1"}}; pred_key = {"a|b": {mk("L0", "R0"), mk("L1", "R1")}}
    vn, _ = des(p, 4, pred_name, near, far); vk, _ = des_key(p, 4, pred_key, near, far, row_key)
    vk_same, _ = des_key(p, 4, pred_key, near, far, {n: mk(*n.split(" - ")) for n in p.index})
    assert vn == pytest.approx(vk_same) and vk != pytest.approx(vn)
    one, _ = des_key(p, 4, {"a|b": {mk("L1", "R1")}}, near, far, row_key); assert vk == pytest.approx(one)   # the mismatched row adds nothing


def test_des_direction_and_complex_order():
    p = _panel(); near, far = {"a|b"}, set(); rk = {n: mk(*n.split(" - ")) for n in p.index}
    hit, _ = des_key(p, 4, {"a|b": {mk("L0", "R0")}}, near, far, rk); rev, _ = des_key(p, 4, {"a|b": {mk("R0", "L0")}}, near, far, rk)
    none, _ = des_key(p, 4, {"a|b": set()}, near, far, rk)
    assert rev == pytest.approx(none) and hit != pytest.approx(none)
    rk["L0 - R0"] = mk("L0", "RB,RA"); a, _ = des_key(p, 4, {"a|b": {mk("L0", "RA+RB")}}, near, far, rk); assert a == pytest.approx(hit)


def test_tails_are_ranked_after_exclusion():
    p = _panel(); s, l = tails(p, 3); red = p.drop(index=s.index[0]); s2, _ = tails(red, 3)
    assert s.index[0] not in s2.index and len(s2) == 3 and s2.index[-1] not in s.index


def test_released_code_drops_unpredicted_pairs_from_the_tf_evaluation():
    lab, B, paths, tf = _toy(); B, lab = S.attach_ids(B, lab, "key")
    rel = S.score_orig_code(B, lab, "lrscore", paths, tf, fill_receptor=False); a003 = S.score_orig_code(B, lab, "lrscore", paths, tf)
    assert lab.pid[2] not in set(rel.pid) and lab.pid[2] in set(a003.pid)          # L3-R3: no output
    assert set(rel.pid) == {lab.pid[0], lab.pid[1]}                                # outputs with a TF path only
    none = S.score_orig_code(B, lab, "lrscore")
    assert set(none.pid) >= set(lab.pid) and none.set_index("pid").score[lab.pid[2]] == B.lrscore.min()
