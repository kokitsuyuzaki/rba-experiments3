"""Between-method comparison population: paper-level list-handling classes and counts by stratum (analysis_plan §3).
Main = eligible, peer-reviewed, full text read. Eligible preprints / other layers and abstract-only records are
reported separately. Writes ledger/ft_between_paper_dbclass.tsv (all eligible; class rule below) and
between_counts.tsv (panel and paper counts per stratum).
Paper class: not_stated = no panel states the handling; native_and_harmonized_reported = at least one panel shows
native and shared results side by side; harmonized_only = stated panels are all shared before running, restricted
afterwards or a mixture of the two; native_or_partial_only = stated panels are all native or partly shared;
harmonized_and_native_panels = otherwise (both kinds, in different panels)."""
import pandas as pd, numpy as np
R = "/home/ubuntu/rba-experiments3/results/tables"
P = pd.read_csv(f"{R}/ledger/ft_between_papers.tsv", sep="\t", dtype=str)
Q = pd.read_csv(f"{R}/ledger/ft_between_panels.tsv", sep="\t", dtype=str)
assert not P.pmid.duplicated().any()
H = {"H_pre", "P_post", "mixed_H_and_P"}; N = {"N_native", "partial_some_native"}
def cls(s):
    s = set(s) - {"unknown"}
    if not s: return "not_stated"
    if "N_and_H_side_by_side" in s: return "native_and_harmonized_reported"
    if s <= H: return "harmonized_only"
    if s <= N: return "native_or_partial_only"
    return "harmonized_and_native_panels"
E = P[P.eligible_between == "yes"].copy()
E["access"] = np.where(E.fulltext_source.fillna("").str.contains("abstract", case=False), "abstract_only", "full_text")
E["stratum"] = np.where(E.layer != "peer_reviewed", "preprint_or_other", np.where(E.access == "full_text", "main", "abstract_only"))
E[["pmid", "layer", "access", "stratum"]].to_csv(f"{R}/ledger/ft_between_papers_strata.tsv", sep="\t", index=False)
Qe = Q[Q.pmid.isin(E.pmid)].merge(E[["pmid", "stratum"]], on="pmid")
pc = Qe.groupby("pmid").db_setting_std.apply(cls).rename("paper_db_class").reset_index()
pc.to_csv(f"{R}/ledger/ft_between_paper_dbclass.tsv", sep="\t", index=False)
pc = pc.merge(E[["pmid", "stratum"]], on="pmid")
rows = []
for st, lab in [("main", "main"), ("preprint_or_other", "preprint_or_other"), ("abstract_only", "abstract_only"), (None, "all_eligible")]:
    e = E if st is None else E[E.stratum == st]; q = Qe if st is None else Qe[Qe.stratum == st]; p = pc if st is None else pc[pc.stratum == st]
    r = dict(stratum=lab, n_papers=len(e), n_panels=len(q))
    for k, v in q.db_setting_std.value_counts().items(): r[f"panels_{k}"] = int(v)
    for k, v in p.paper_db_class.value_counts().items(): r[f"papers_{k}"] = int(v)
    rows.append(r)
out = pd.DataFrame(rows).fillna(0)
out.to_csv(f"{R}/between_counts.tsv", sep="\t", index=False)
print(out.T.to_string())
