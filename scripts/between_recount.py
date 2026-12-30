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
import glob
import numpy as np, pandas as pd
R = "/home/ubuntu/rba-experiments3/results/tables"; K = f"{R}/ledger/recheck"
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
sup = np.where(Q.reaudited, Q.supp_checked_now.replace({"not_retrievable": "no"}), sup)
NOLIST = ["unknown", "gene_restriction_only"]
Q["unknown_scope"] = np.where(Q.db_setting_std.isin(NOLIST), pd.Series(sup, index=Q.index).map({"yes": "checked_main_and_supp", "no": "supp_not_checked", "unknown": "supp_check_not_recorded"}), None)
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
P.to_csv(f"{R}/ledger/ft_between_papers_resolved.tsv", sep="\t", index=False)
Q.to_csv(f"{R}/ledger/ft_between_panels_resolved.tsv", sep="\t", index=False)
E[["pmid", "layer", "version_class", "stratum", "origin"]].to_csv(f"{R}/ledger/ft_between_papers_strata.tsv", sep="\t", index=False)

rows, pcs = [], []
for st in ["main", "published_unverified", "preprint_or_other", "abstract_only", "all_eligible"]:
    qs = Q if st == "all_eligible" else Q[Q.stratum == st]
    for ly in ["scRNA", "spatial", "bulk", "unclear", "all_layers"]:
        for og in ["all", "search_and_screening", "crosscheck_from_component_audit"]:
            q = qs if ly == "all_layers" else qs[qs.input_layer == ly]
            q = q if og == "all" else q[q.origin == og]
            if not len(q): continue
            pc = q.groupby("pmid").db_setting_std.apply(cls)
            r = dict(stratum=st, input_layer=ly, origin=og, n_papers=q.pmid.nunique(), n_panels=len(q))
            for k in ["unknown", "gene_restriction_only", "H_pre", "N_native", "mixed_H_and_P", "partial_some_native", "shared_some_rest_unknown", "one_side_superset", "N_and_H_side_by_side", "P_post"]: r[f"panels_{k}"] = int((q.db_setting_std == k).sum())
            nl = q[q.db_setting_std.isin(NOLIST)]; r["panels_no_list_stated"] = len(nl)
            for k in ["checked_main_and_supp", "supp_not_checked", "supp_check_not_recorded", "abstract_only"]: r[f"no_list_{k}"] = int((nl.unknown_scope == k).sum())
            r["panels_reaudited"] = int(q.reaudited.sum()); r["panels_changed_by_reaudit"] = int((q.db_setting_std != q.db_setting_before_reaudit).sum())
            for k in ["not_stated", "shared_pre_all", "shared_pre_stated", "shared_post_or_mixed", "native_or_partial", "native_and_shared_panels", "side_by_side"]: r[f"papers_{k}"] = int((pc == k).sum())
            rows.append(r)
            if og == "all" and st != "all_eligible": pcs.append(pc.rename("paper_db_class").reset_index().assign(stratum=st, input_layer=ly))
out = pd.DataFrame(rows)
out.to_csv(f"{R}/between_counts.tsv", sep="\t", index=False)
pd.concat(pcs).to_csv(f"{R}/ledger/ft_between_paper_dbclass.tsv", sep="\t", index=False)
Po.groupby(["eligible_between", "layer"]).size().rename("n_papers").reset_index().to_csv(f"{R}/between_omission_summary.tsv", sep="\t", index=False)
ch = Q[Q.db_setting_std != Q.db_setting_before_reaudit][["pmid", "panel_id", "stratum", "input_layer", "methods_compared", "db_setting_before_reaudit", "db_setting_std", "per_method_inputs", "gene_set_restriction", "candidate_lr_pre", "eval_set_post", "strict_reason", "strict_evidence_location", "strict_evidence_quote", "strict_sources_checked"]]
ch.to_csv(f"{R}/between_reaudit_changes.tsv", sep="\t", index=False)
print("re-audited panels:", int(Q.reaudited.sum()), "| changed:", len(ch), "|", pd.crosstab(ch.db_setting_before_reaudit, ch.db_setting_std).to_string())
print("search-and-screening records:", len(P0), "| abstract only:", int(P0.fulltext_source.fillna('').str.contains('abstract', case=False).sum()),
      "| cross-check candidates:", len(Po), Po.eligible_between.value_counts().to_dict())
print("eligible papers by stratum:", E.stratum.value_counts().to_dict(), "| by origin:", E.origin.value_counts().to_dict())
with pd.option_context("display.width", 250, "display.max_columns", 40):
    print(out[(out.origin == "all") & (out.stratum == "main")].drop(columns=["origin", "stratum"]).set_index("input_layer").T.to_string())
    print(out[(out.stratum == "main") & (out.input_layer == "all_layers")].set_index("origin").drop(columns=["stratum", "input_layer"]).T.to_string())
