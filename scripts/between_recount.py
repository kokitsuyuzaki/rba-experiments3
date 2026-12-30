"""Between-method comparison population: resolved ledgers, strata, input layers and list-handling classes.

Inputs
  ledger/ft_between_papers.tsv, ft_between_panels.tsv      records found through the search and screening (as coded)
  ledger/recheck/omission_batch*_{papers,panels}.tsv        post hoc cross-check (A012): component papers recorded as compared
                                                            with other methods but absent from the ledger above
  ledger/recheck/between_modality.tsv, between_paper_scope.tsv   inference input per panel; what was read
  ledger/recheck/version_check.tsv                           published version checked or not
Rules (analysis_plan §3)
  stratum (paper): main = eligible, peer reviewed, full text read, and the version read is the published one (or the
    published version was checked afterwards); published_unverified = peer reviewed but only a preprint was read;
    preprint_or_other; abstract_only.
  input layer (panel): scRNA (scRNA, simulated_scRNA; primary layer of the plan), spatial (spatial, simulated_spatial,
    mixed; separate layer), bulk, unclear. A paper is counted in every layer in which it has a panel.
  paper class within a layer, from its panels there:
    not_stated            no panel states the handling in the materials checked
    side_by_side          a panel reports native and shared lists for the same comparison
    shared_pre_all        every panel: shared list given before running
    shared_pre_stated     stated panels all shared before running; other panels, or other methods of a panel, not stated
    shared_post_or_mixed  stated panels are shared lists and include a restriction after running or a mixture
    native_or_partial     stated panels all native or partly shared
    native_and_shared_panels   both kinds, in different panels (a panel stated for some methods only is not the native kind)
Outputs: ledger/ft_between_papers_resolved.tsv, ft_between_panels_resolved.tsv, ft_between_paper_dbclass.tsv,
  ledger/ft_between_papers_strata.tsv, between_counts.tsv (long: stratum x layer x origin), between_omission_summary.tsv."""
import os as _os; _REPO = _os.environ.get("RBA3_REPO", "/home/ubuntu/rba-experiments3"); _DATA = _os.environ.get("RBA3_DATA_ROOT", "/data/rba3")  # configurable roots
import glob
import numpy as np, pandas as pd
R = f"{_REPO}/results/tables"; K = f"{R}/ledger/recheck"
rd = lambda f: pd.read_csv(f, sep="\t", dtype=str)
P0, Q0 = rd(f"{R}/ledger/ft_between_papers.tsv"), rd(f"{R}/ledger/ft_between_panels.tsv")
assert not P0.pmid.duplicated().any() and not Q0.duplicated(["pmid", "panel_id"]).any()
mod, sc, ver = rd(f"{K}/between_modality.tsv"), rd(f"{K}/between_paper_scope.tsv"), rd(f"{K}/version_check.tsv")
Po = pd.concat([rd(f) for f in sorted(glob.glob(f"{K}/omission_batch*_papers.tsv"))], ignore_index=True)
Qo = pd.concat([rd(f) for f in sorted(glob.glob(f"{K}/omission_batch*_panels.tsv"))], ignore_index=True)
assert not Po.pmid.duplicated().any() and not (set(Po.pmid) & set(P0.pmid)) and not Qo.duplicated(["pmid", "panel_id"]).any()

# ---- papers
P0 = P0.merge(sc[["pmid", "supp_checked", "version_read", "scope_read"]], on="pmid", how="left").assign(origin="search_and_screening")
Po = Po.assign(origin="crosscheck_from_component_audit", batch="omission")
Po["supp_checked"] = np.where(Po.scope_read.fillna("").str.startswith("full_text+supplement"), "yes", "no")
P = pd.concat([P0, Po], ignore_index=True)
vr, fs = P.version_read.fillna("").str.lower(), P.fulltext_source.fillna("").str.lower()
P["version_class"] = np.select([fs.str.contains("abstract") | vr.str.startswith("abstract"), vr.str.startswith(("preprint", "conference")), vr.str.startswith("published")],
                               ["abstract", "preprint", "published"], default="unrecorded")
m = P.version_class == "unrecorded"      # records without a version note: classify from the source field
P.loc[m, "version_class"] = np.where(fs[m].str.contains("biorxiv|preprint|research square|arxiv"), "preprint", "published")
vb = ver[ver.population == "between"]
checked = set(vb[vb.status == "confirmed"].key); unver = set(vb[vb.status == "unverified_published"].key)
P["published_checked_posthoc"] = P.pmid.isin(checked)
def stratum(r):
    if r.eligible_between != "yes": return "uncertain" if r.eligible_between == "uncertain" else "excluded"
    if r.layer != "peer_reviewed": return "preprint_or_other"
    if r.version_class == "abstract": return "abstract_only"
    if r.version_class == "preprint" and not r.published_checked_posthoc: return "published_unverified"
    return "main"
P["stratum"] = P.apply(stratum, axis=1)
# A014: versions of one study (records are kept; a study is counted once within a stratum)
import sys as _sys, os as _os; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from versions import study_roles, representatives
_vr = study_roles("comparison", P.drop_duplicates("pmid").set_index("pmid").stratum)
P["study_id"] = P.pmid.map(_vr.study_id); P["version_role"] = P.pmid.map(_vr.version_role)
assert unver <= set(P[P.stratum.isin(["published_unverified", "preprint_or_other"])].pmid), unver

# ---- panels
Q0 = Q0.merge(mod, on=["pmid", "panel_id"], how="left")
assert Q0[Q0.pmid.isin(P0[P0.eligible_between == "yes"].pmid)].input_modality.notna().all()
Qo = Qo.merge(Po[["pmid", "supp_checked"]], on="pmid")
Qo["unknown_scope"] = np.where(Qo.db_setting_std == "unknown", np.where(Qo.supp_checked == "yes", "checked_main_and_supp", "supp_not_checked"), None)
Q = pd.concat([Q0, Qo.drop(columns="supp_checked")], ignore_index=True)
LAYER = {"scRNA": "scRNA", "simulated_scRNA": "scRNA", "spatial": "spatial", "simulated_spatial": "spatial", "mixed": "spatial", "bulk": "bulk", "multiomics": "unclear", "unclear": "unclear"}
Q["input_layer"] = Q.input_modality.map(LAYER)
E = P[P.eligible_between == "yes"]
Q = Q[Q.pmid.isin(E.pmid)].merge(P[["pmid", "stratum", "origin"]], on="pmid")
assert Q.input_layer.notna().all() and Q.db_setting_std.notna().all()
assert set(E.pmid) == set(Q.pmid), set(E.pmid) ^ set(Q.pmid)

# ---- shared-list re-audit (A013): pair list before inference, gene restriction and evaluation set kept apart
AU = pd.concat([rd(f) for f in sorted(glob.glob(f"{R}/ledger/recheck2/shared_audit_*.tsv"))], ignore_index=True)
assert not AU.duplicated(["pmid", "panel_id"]).any()
need = Q[~Q.db_setting_std.isin(["N_native", "unknown"])]
assert set(zip(need.pmid, need.panel_id)) == set(zip(AU.pmid, AU.panel_id)), "every panel coded as shared, partial, mixed or side by side must be re-audited"
STRICT = {"N_native", "H_pre", "P_post", "mixed_H_and_P", "partial_some_native", "shared_some_rest_unknown", "one_side_superset", "N_and_H_side_by_side", "gene_restriction_only", "unknown"}
assert set(AU.db_setting_strict) <= STRICT, set(AU.db_setting_strict) - STRICT
AU = AU.rename(columns={"evidence_location": "strict_evidence_location", "evidence_quote": "strict_evidence_quote", "sources_checked": "strict_sources_checked"})
Q = Q.merge(AU.drop(columns=["methods_compared", "db_setting_std", "changed"]), on=["pmid", "panel_id"], how="left")
Q["db_setting_before_reaudit"] = Q.db_setting_std
Q["db_setting_std"] = Q.db_setting_strict.fillna(Q.db_setting_std)
Q["reaudited"] = Q.db_setting_strict.notna()
# scope of the material behind a panel without a stated pair list: supplement checked / not checked / not recorded
sup = Q.pmid.map(P.set_index("pmid").supp_checked).fillna("unknown")
sup = pd.Series(np.where(Q.reaudited, Q.supp_checked_now.replace({"not_retrievable": "no"}), sup), index=Q.index)
NOLIST = ["unknown", "gene_restriction_only"]

# ---- A014: papers with no stated list and no recorded supplement check: supplement and code obtained where possible
SC = pd.concat([rd(f) for f in sorted(glob.glob(f"{R}/ledger/recheck3/scope_audit_*.tsv"))], ignore_index=True)
assert not SC.duplicated(["pmid", "panel_id"]).any() and set(SC.db_setting_strict) <= STRICT, set(SC.db_setting_strict) - STRICT
# a command line that passes no list is not a statement that the method's own list was used: SRTsim stays 'rest not stated'
srt = (SC.pmid == "36869394") & (SC.db_setting_strict == "partial_some_native")
SC.loc[srt, "db_setting_strict"] = "shared_some_rest_unknown"; SC.loc[srt, "candidate_lr_pre"] = "same_some_rest_not_stated"
SC.loc[srt, "strict_reason"] = SC.loc[srt, "strict_reason"].fillna("") + " [Coded 'rest not stated': the released call of the other method passes no list, which is not a statement of the list used.]"
SCi = SC.set_index(["pmid", "panel_id"]); qi = pd.MultiIndex.from_frame(Q[["pmid", "panel_id"]]); hit = qi.isin(SCi.index)
assert hit.sum() == len(SC), "a rechecked panel is not in the ledger"
assert Q.loc[hit, "db_setting_std"].isin(NOLIST).all(), "the scope recheck covers only panels without a stated list"
Q["scope_rechecked"] = hit; Q["db_setting_before_scope_recheck"] = Q.db_setting_std
for c_new, c_old in [("db_setting_strict", "db_setting_std"), ("gene_set_restriction", "gene_set_restriction"), ("candidate_lr_pre", "candidate_lr_pre"), ("eval_set_post", "eval_set_post"),
                     ("per_method_inputs", "per_method_inputs"), ("strict_reason", "strict_reason"), ("strict_evidence_location", "strict_evidence_location"),
                     ("strict_evidence_quote", "strict_evidence_quote"), ("sources_checked", "strict_sources_checked")]:
    Q.loc[hit, c_old] = SCi[c_new].reindex(qi[hit]).values
for c in ["supp_read", "code_read"]: Q[c] = None; Q.loc[hit, c] = SCi[c].reindex(qi[hit]).values
Q.loc[hit, "db_setting_strict"] = Q.loc[hit, "db_setting_std"]
sup[hit] = Q.loc[hit, "supp_read"].map({"yes": "yes", "none_exists": "none", "not_applicable": "none", "not_retrievable": "no"}).fillna("no")
# ---- A014: side-by-side panels: what the paper reports vs what released material demonstrates; truth source vs fixed evaluation set
SB = rd(f"{R}/ledger/recheck3/side_by_side_evidence.tsv").set_index(["pmid", "panel_id"]); hb = qi.isin(SB.index); assert hb.sum() == len(SB)
assert (Q.loc[hb, "db_setting_std"] == "N_and_H_side_by_side").all()
for c in ["injected_pairs_identity", "truth_independent_of_outputs", "eval_set_fixed_across_methods", "fig_specific_script", "run_conditions"]:
    Q[c] = None; Q.loc[hb, c] = SB[c].reindex(qi[hb]).str.split(" ").str[0].str.rstrip(";,").values
Q.loc[hb, "side_by_side_evidence"] = (SB.injected_evidence.fillna("") + " | evaluation set: " + SB.eval_set_evidence.fillna("")).reindex(qi[hb]).values
# ESICCC Fig. 11: no script for the figure is released; the evaluation code of the main benchmark scores each method's own predicted rows.
# The evaluation set of the figure itself is therefore not stated (it was 'fixed_external', which no source supports).
es = hb & (Q.pmid == "37827697"); assert es.sum() == 2
Q.loc[es, "eval_set_post"] = "not_stated"
Q["unknown_scope"] = np.where(Q.db_setting_std.isin(NOLIST), sup.map({"yes": "checked_main_and_supp", "none": "no_supplement_exists", "no": "supp_not_checked", "unknown": "supp_check_not_recorded"}), None)
Q.loc[Q.db_setting_std.isin(NOLIST) & (Q.stratum == "abstract_only"), "unknown_scope"] = "abstract_only"
assert Q[Q.db_setting_std.isin(NOLIST)].unknown_scope.notna().all()

HS, NS = {"H_pre", "P_post", "mixed_H_and_P"}, {"N_native", "partial_some_native", "shared_some_rest_unknown", "one_side_superset"}
def cls(s):
    full = set(s).copy(); full = {("unknown" if x == "gene_restriction_only" else x) for x in full}; s = full - {"unknown"}
    if not s: return "not_stated"
    if "N_and_H_side_by_side" in s: return "side_by_side"
    if s == {"H_pre"}: return "shared_pre_all" if "unknown" not in full else "shared_pre_stated"
    # a panel in which the list is stated for some methods only does not show that the others used their own list:
    # beside shared panels it counts as "others not stated", never as the native side
    s2 = s - {"shared_some_rest_unknown"}
    if s2 and s2 != s and s2 <= HS: return "shared_pre_stated" if s2 == {"H_pre"} else "shared_post_or_mixed"
    if s <= HS: return "shared_post_or_mixed"
    if s <= NS: return "native_or_partial"
    return "native_and_shared_panels"
# supplement check per paper: the first reading and the state after the later passes are separate columns
def _final(g):
    third = set(g.supp_read.dropna()); second = set(g.loc[g.reaudited & ~g.scope_rechecked, "supp_checked_now"].dropna())
    if "yes" in third: return "yes", "third pass (supplement and code)"
    if third & {"none_exists", "not_applicable"}: return "no_supplement_exists", "third pass (supplement and code)"
    if "yes" in second: return "yes", "second reading"
    if "partial" in second: return "partial", "second reading"
    if "not_retrievable" in third or "not_retrievable" in second: return "not_retrievable", "third pass (supplement and code)" if "not_retrievable" in third else "second reading"
    return None, None
_f = {pm: _final(g) for pm, g in Q.groupby("pmid")}
P = P.rename(columns={"supp_checked": "supp_checked_first_reading"})
P["supp_checked_final"] = [(_f.get(pm, (None, None))[0] or a) for pm, a in zip(P.pmid, P.supp_checked_first_reading)]
P["supp_checked_final_source"] = [(_f.get(pm, (None, None))[1] or ("first reading" if isinstance(a, str) else None)) for pm, a in zip(P.pmid, P.supp_checked_first_reading)]
_t = P[P.pmid.isin(Q[Q.scope_rechecked & (Q.supp_read == "yes")].pmid)]
print("third pass read the supplement of", len(_t), "papers; first-reading status:", _t.supp_checked_first_reading.value_counts().to_dict(), "| final:", _t.supp_checked_final.value_counts().to_dict())
assert (_t.supp_checked_final == "yes").all()
from overrides import apply as _ov
_n0 = Q.db_setting_std.copy(); Q = _ov(Q, "panels", "pmid", "panel_id"); assert (Q.db_setting_std == _n0).all()   # the list codes are not touched
P.to_csv(f"{R}/ledger/ft_between_papers_resolved.tsv", sep="\t", index=False)
Q.to_csv(f"{R}/ledger/ft_between_panels_resolved.tsv", sep="\t", index=False)
E[["pmid", "layer", "version_class", "stratum", "origin"]].to_csv(f"{R}/ledger/ft_between_papers_strata.tsv", sep="\t", index=False)

rows, pcs = [], []
_META = P.drop_duplicates("pmid").set_index("pmid")[["study_id", "version_role", "stratum"]].copy()
for st in ["main", "published_unverified", "preprint_or_other", "abstract_only", "all_eligible"]:
    qs = Q if st == "all_eligible" else Q[Q.stratum == st]
    for ly in ["scRNA", "spatial", "bulk", "unclear", "all_layers"]:
        for og in ["all", "search_and_screening", "crosscheck_from_component_audit"]:
            q = qs if ly == "all_layers" else qs[qs.input_layer == ly]
            q = q if og == "all" else q[q.origin == og]
            if not len(q): continue
            pc = q.groupby("pmid").db_setting_std.apply(cls)
            r = dict(stratum=st, input_layer=ly, origin=og, n_papers=q.pmid.nunique(), n_panels=len(q))
            # study and representative version are decided for THIS aggregate: one record per study_id among the records in q,
            # the one in the highest stratum, and within a stratum the latest version. Within one stratum this equals
            # "records minus earlier versions"; across strata it also removes the versions that have a record in a higher stratum.
            _m = _META.reindex(q.pmid.unique()); r["n_studies"], _rep = representatives(_META, q.pmid)
            r["n_records_not_representative_here"] = int(len(_m) - len(_rep))
            r["n_records_with_version_in_higher_stratum"] = int((_m.version_role == "version_in_higher_stratum").sum())
            r["n_panels_one_record_per_study"] = int(q.pmid.isin(_rep).sum())
            if st != "all_eligible" and ly == "all_layers" and og == "all": assert r["n_studies"] == int((_m.version_role != "earlier_version_same_stratum").sum())
            for k in ["unknown", "gene_restriction_only", "H_pre", "N_native", "mixed_H_and_P", "partial_some_native", "shared_some_rest_unknown", "one_side_superset", "N_and_H_side_by_side", "P_post"]: r[f"panels_{k}"] = int((q.db_setting_std == k).sum())
            nl = q[q.db_setting_std.isin(NOLIST)]; r["panels_no_list_stated"] = len(nl)
            for k in ["checked_main_and_supp", "no_supplement_exists", "supp_not_checked", "supp_check_not_recorded", "abstract_only"]: r[f"no_list_{k}"] = int((nl.unknown_scope == k).sum())
            r["panels_reaudited"] = int(q.reaudited.sum()); r["panels_changed_by_reaudit"] = int((q.db_setting_before_scope_recheck != q.db_setting_before_reaudit).sum())
            r["panels_scope_rechecked"] = int(q.scope_rechecked.sum()); r["panels_changed_by_scope_recheck"] = int((q.db_setting_std != q.db_setting_before_scope_recheck).sum())
            ns = q[q.pmid.isin(pc.index[pc == "not_stated"])].groupby("pmid").unknown_scope.agg(lambda s: set(s))
            r["not_stated_papers_supp_checked_all_panels"] = sum(bool((lambda s: s <= {"checked_main_and_supp"})(s)) for s in ns)
            r["not_stated_papers_no_supplement_exists"] = sum(bool((lambda s: s <= {"checked_main_and_supp", "no_supplement_exists"} and "no_supplement_exists" in s)(s)) for s in ns)
            r["not_stated_papers_supp_not_checked_some_panel"] = sum(bool((lambda s: "supp_not_checked" in s)(s)) for s in ns)
            r["not_stated_papers_check_not_recorded_some_panel"] = sum(bool((lambda s: "supp_check_not_recorded" in s and "supp_not_checked" not in s)(s)) for s in ns)
            for k in ["not_stated", "shared_pre_all", "shared_pre_stated", "shared_post_or_mixed", "native_or_partial", "native_and_shared_panels", "side_by_side"]: r[f"papers_{k}"] = int((pc == k).sum())
            rows.append(r)
            if og == "all" and st != "all_eligible": pcs.append(pc.rename("paper_db_class").reset_index().assign(stratum=st, input_layer=ly))
out = pd.DataFrame(rows)
out.to_csv(f"{R}/between_counts.tsv", sep="\t", index=False)
pd.concat(pcs).to_csv(f"{R}/ledger/ft_between_paper_dbclass.tsv", sep="\t", index=False)
Po.groupby(["eligible_between", "layer"]).size().rename("n_papers").reset_index().to_csv(f"{R}/between_omission_summary.tsv", sep="\t", index=False)
ch2 = Q[Q.db_setting_std != Q.db_setting_before_scope_recheck][["pmid", "panel_id", "stratum", "input_layer", "methods_compared", "db_setting_before_scope_recheck", "db_setting_std", "per_method_inputs", "candidate_lr_pre", "eval_set_post", "supp_read", "code_read", "strict_reason", "strict_evidence_location", "strict_evidence_quote", "strict_sources_checked"]]
ch2.to_csv(f"{R}/between_scope_recheck_changes.tsv", sep="\t", index=False)
print("scope recheck: panels", int(Q.scope_rechecked.sum()), "| changed:", len(ch2), ch2.db_setting_std.value_counts().to_dict())
ch = Q[Q.db_setting_before_scope_recheck != Q.db_setting_before_reaudit].assign(db_setting_std=lambda d: d.db_setting_before_scope_recheck)[["pmid", "panel_id", "stratum", "input_layer", "methods_compared", "db_setting_before_reaudit", "db_setting_std", "per_method_inputs", "gene_set_restriction", "candidate_lr_pre", "eval_set_post", "strict_reason", "strict_evidence_location", "strict_evidence_quote", "strict_sources_checked"]]
ch.to_csv(f"{R}/between_reaudit_changes.tsv", sep="\t", index=False)
print("re-audited panels:", int(Q.reaudited.sum()), "| changed:", len(ch), "|", pd.crosstab(ch.db_setting_before_reaudit, ch.db_setting_std).to_string())
print("search-and-screening records:", len(P0), "| abstract only:", int(P0.fulltext_source.fillna('').str.contains('abstract', case=False).sum()),
      "| cross-check candidates:", len(Po), Po.eligible_between.value_counts().to_dict())
print("eligible papers by stratum:", E.stratum.value_counts().to_dict(), "| by origin:", E.origin.value_counts().to_dict())
with pd.option_context("display.width", 250, "display.max_columns", 40):
    print(out[(out.origin == "all") & (out.stratum == "main")].drop(columns=["origin", "stratum"]).set_index("input_layer").T.to_string())
    print(out[(out.stratum == "main") & (out.input_layer == "all_layers")].set_index("origin").drop(columns=["stratum", "input_layer"]).T.to_string())
