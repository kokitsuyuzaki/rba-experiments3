"""Merge feature-population full-text audit batches; compute direct-comparison rates (§3.4).
K = D1+D2+P+N ; direct = (D1+D2)/K ; non-separable = (P+N)/K ; none-found = N/K ;
bounds incl. U: [(D1+D2)/(K+U), (D1+D2+U)/(K+U)].

Papers coded in more than one batch are resolved claim by claim with ledger/ft_feature_resolution.tsv
(no automatic first-row rule; an unresolved duplicate stops the script).
Strata (analysis_plan §3): main = eligible 'yes', layer peer_reviewed, full text read; reported separately:
eligible preprints and other layers, eligible papers read from the abstract only, and 'uncertain' papers."""
import os as _os; _REPO = _os.environ.get("RBA3_REPO", "/home/ubuntu/rba-experiments3"); _DATA = _os.environ.get("RBA3_DATA_ROOT", "/data/rba3")  # configurable roots
import glob, pandas as pd, numpy as np
R = f"{_REPO}/results/tables"
P = pd.concat([pd.read_csv(f, sep="\t", dtype=str).assign(batch=f.split("/")[-1][:7]) for f in sorted(glob.glob(f"{R}/ledger/ft_feature/batch*_papers.tsv"))], ignore_index=True)
C = pd.concat([pd.read_csv(f, sep="\t", dtype=str).assign(batch=f.split("/")[-1][:7]) for f in sorted(glob.glob(f"{R}/ledger/ft_feature/batch*_claims.tsv"))], ignore_index=True)
C["evidence_code"] = C.evidence_code.str.strip().str.upper(); C["code"] = C.code.str.strip().str.upper()
P["key"] = P.pmid.fillna("").where(P.pmid.fillna("") != "", P.doi.fillna("")); P.loc[P.key == "", "key"] = P.loc[P.key == "", "seed_id"].fillna("")
C["key"] = C.pmid.fillna("")
_m = {(b, m): k for b, m, k in zip(P.batch, P.method_name, P.key)}
C.loc[C.key == "", "key"] = [_m.get((b, m), "") for b, m in zip(C.loc[C.key == "", "batch"], C.loc[C.key == "", "method_name"])]
assert (C.key == "").sum() == 0, C[C.key == ""][["batch", "method_name"]]
# raw merged ledgers (Additional file 2, S6/S7 as coded)
P.to_csv(f"{R}/ledger/ft_feature_papers.tsv", sep="\t", index=False); C.to_csv(f"{R}/ledger/ft_feature_claims.tsv", sep="\t", index=False)

# --- resolve papers coded in several batches
res = pd.read_csv(f"{R}/ledger/ft_feature_resolution.tsv", sep="\t", dtype=str)
# rows recorded under another key for the same paper (alias), and layer corrections from the DOI
ra = res[res.level == "alias"]; rl = res[res.level == "layer"]
assert all(P.loc[P.key == k, "n_claims"].astype(int).eq(0).all() and (C.key == k).sum() == 0 for k in ra.key)
P = P[~P.key.isin(set(ra.key))].copy()
res = res[res.level.isin(["paper", "claim"])]
dupkeys = set(P.key[P.key.duplicated(keep=False)])
assert dupkeys == set(res.key), f"unresolved duplicates: {dupkeys ^ set(res.key)}"
rp = res[res.level == "paper"]; rc = res[res.level == "claim"]
drop_p = set(zip(rp[rp.action == "drop"].key, rp[rp.action == "drop"].batch))
Pr = P[[(k, b) not in drop_p for k, b in zip(P.key, P.batch)]].copy()
assert not Pr.key.duplicated().any()
Pr.loc[Pr.key == "42332551", "eligible_feature"] = "uncertain"   # CAGNet, see resolution table
for k, new in zip(rl.key, rl.action):   # action = corrected layer
    assert (Pr.key == k).sum() == 1; Pr.loc[Pr.key == k, "layer"] = new
Cd = C[C.key.isin(dupkeys)]
listed = set(zip(rc.key, rc.batch, rc.claim_id))
assert set(zip(Cd.key, Cd.batch, Cd.claim_id)) == listed, "every claim of a duplicated paper must be listed in the resolution table"
drop_c = set(zip(rc[rc.action == "drop"].key, rc[rc.action == "drop"].batch, rc[rc.action == "drop"].claim_id))
Cr = C[[(k, b, i) not in drop_c for k, b, i in zip(C.key, C.batch, C.claim_id)]].copy()
# Two batches numbered their claims independently. A claim kept from the second batch whose number collides with a
# different claim kept from the first batch gets a new number (A013); the original number is kept in claim_id_as_coded.
Cr["claim_id_as_coded"] = Cr.claim_id
for k, g in Cr[Cr.claim_id.duplicated(keep=False)].groupby("key"):
    nxt = max(int(i.rsplit("-", 1)[1]) for i in Cr.loc[Cr.key == k, "claim_id"]) + 1
    for idx in g[g.claim_id.duplicated(keep="first")].index:
        assert g.loc[g.claim_id == Cr.loc[idx, "claim_id"], "component"].nunique() > 1, "identical claims must be merged in the resolution table, not renumbered"
        Cr.loc[idx, "claim_id"] = f"{k}-{nxt}"; nxt += 1
assert not Cr.claim_id.duplicated().any()

# --- post hoc rechecks against the primary sources (A012): evidence codes and the version that was read
K = f"{R}/ledger/recheck"
d1 = pd.read_csv(f"{K}/d1_recheck.tsv", sep="\t", dtype=str); ver = pd.read_csv(f"{K}/version_check.tsv", sep="\t", dtype=str)
ver = ver[ver.population == "feature"]
Cr["evidence_code_as_coded"] = Cr.evidence_code; Cr["d2_flag_as_coded"] = Cr.d2_flag; Cr["crossed_with"] = ""; Cr["recheck_note"] = ""
assert not d1.claim_id.duplicated().any() and set(d1.claim_id) <= set(Cr.claim_id)
CROSS = {"41451540": "lr_pair_dataset"}   # CELLetter predicts LR pairs; its four labelled LR-pair sets are training and test data
for r in d1.itertuples():
    m = Cr.claim_id == r.claim_id; assert m.sum() == 1 and Cr.loc[m, "evidence_code"].item() == r.code_before
    if r.verified_in_source != "yes":
        if r.code_after != r.code_before or r.d2_flag_after != r.d2_flag_before: Cr.loc[m, "recheck_note"] = "change proposed but not verified in the source; code kept"
        continue
    if r.code_after != r.code_before:
        Cr.loc[m, "evidence_code"] = r.code_after; Cr.loc[m, "d2_flag"] = np.nan
        Cr.loc[m, "p_subtype"] = "parameter_sensitivity" if r.code_after == "P" else np.nan
        Cr.loc[m, "recheck_note"] = "recoded after rereading: parameter sensitivity or replicate runs, not removal of the component"
    elif r.d2_flag_after == "yes":
        Cr.loc[m, "d2_flag"] = "yes"; Cr.loc[m, "crossed_with"] = CROSS.get(r.key, r.crossed_with)
# A013: single-claim rechecks named by a reader (files ledger/recheck2/*_<claim>.tsv with evidence_code_old/new and reason)
import glob as _glob
for f in sorted(_glob.glob(f"{R}/ledger/recheck2/*_[0-9]*_[0-9]*.tsv")) + sorted(_glob.glob(f"{R}/ledger/recheck3/*_[0-9]*_[0-9]*.tsv")):
    for r in pd.read_csv(f, sep="\t", dtype=str).itertuples():
        m = Cr.claim_id == r.claim_id; assert m.sum() == 1 and Cr.loc[m, "evidence_code"].item() == r.evidence_code_old, r.claim_id
        Cr.loc[m, "evidence_code"] = r.evidence_code_new; Cr.loc[m, "d2_flag"] = np.nan
        for col in ["endpoint_matches_claim", "independent_truth", "circular_truth"]: Cr.loc[m, col] = getattr(r, col)
        Cr.loc[m, "p_subtype"] = (getattr(r, "p_subtype", None) or "confounded_ablation") if r.evidence_code_new == "P" else np.nan
        Cr.loc[m, "recheck_note"] = ("recoded after rereading (third pass): " if "recheck3" in f else "recoded after rereading (second pass): ") + r.reason
v_ok = set(ver[ver.status == "confirmed"].key); v_un = set(ver[ver.status == "unverified_published"].key)
for r in ver[ver.status == "not_in_published"].itertuples():   # found in the preprint only; supplement of the published version not read
    m = Cr.claim_id == r.item_id; assert m.sum() == 1
    Cr.loc[m, "evidence_code"] = "U"; Cr.loc[m, "u_reason"] = "inaccessible"; Cr.loc[m, "d2_flag"] = np.nan
    Cr.loc[m, "recheck_note"] = "comparison reported in the preprint is absent from the published main text; published supplement not read"

# --- access, version read and strata
src = Pr.fulltext_source.fillna("").str.lower()
Pr["access"] = np.where(src.str.contains("abstract") | src.str.startswith("none"), "abstract_only", "full_text")
Pr["version_read"] = np.select([Pr.access == "abstract_only", src.str.contains("preprint|biorxiv|arxiv|research square|medrxiv"), src.str.contains("author manuscript")],
                               ["abstract_or_none", "preprint", "author_manuscript"], default="published")
Pr["published_checked_posthoc"] = Pr.key.isin(v_ok)
assert v_un <= set(Pr[(Pr.version_read == "preprint")].key)
def stratum(r):
    if r.eligible_feature == "uncertain": return "uncertain"
    if r.eligible_feature != "yes": return "excluded"
    if r.layer != "peer_reviewed": return "preprint_or_other"
    if r.access != "full_text": return "abstract_only"
    if r.version_read == "preprint" and not r.published_checked_posthoc: return "published_unverified"
    return "main"
Pr["stratum"] = Pr.apply(stratum, axis=1)
_pub = set(Pr[Pr.layer == "peer_reviewed"].method_name.fillna("").str.lower()) - {""}
Pr["same_method_has_peer_reviewed_record"] = (Pr.layer != "peer_reviewed") & Pr.method_name.fillna("").str.lower().isin(_pub)   # versions kept as separate records, never summed across strata
Cr = Cr.merge(Pr[["key", "stratum", "layer", "access", "version_read"]], on="key", how="left")
_n = Cr.groupby("key").size()
# A014: versions of one study
import sys as _sys, os as _os; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from versions import study_roles
_vr = study_roles("component", Pr.set_index("key").stratum)
Pr["study_id"] = Pr.key.map(_vr.study_id); Pr["version_role"] = Pr.key.map(_vr.version_role)
Cr["study_id"] = Cr.key.map(_vr.study_id); Cr["version_role"] = Cr.key.map(_vr.version_role)
Pr["n_claims"] = Pr.key.map(_n).fillna(0).astype(int)   # recounted from the resolved claims, so that a renumbered claim is not lost
from overrides import apply as _ov
_e0 = Cr.evidence_code.copy(); Cr = _ov(Cr, "claims", "pmid", "claim_id"); assert (Cr.evidence_code == _e0).all()   # evidence codes are not touched
Pr = _ov(Pr, "papers", "pmid", None)
Pr.to_csv(f"{R}/ledger/ft_feature_papers_resolved.tsv", sep="\t", index=False)
Cr.to_csv(f"{R}/ledger/ft_feature_claims_resolved.tsv", sep="\t", index=False)

def rates(df, label):
    n = df.evidence_code.value_counts()
    D1, D2, Pn, N, U, X = (int(n.get(k, 0)) for k in ["D1", "D2", "P", "N", "U", "X"])
    K = D1 + D2 + Pn + N
    f = lambda a, b: a / b if b else np.nan
    return dict(subset=label, n_papers=df.key.nunique(), n_claims=len(df), D1=D1, D2=D2, P=Pn, N=N, U=U, X=X, K=K,
                direct=f(D1 + D2, K), nonseparable=f(Pn + N, K), none_found=f(N, K),
                direct_lo=f(D1 + D2, K + U), direct_hi=f(D1 + D2 + U, K + U),
                direct_with_matching_endpoint=f(((df.evidence_code.isin(["D1", "D2"])) & (df.endpoint_matches_claim.str.lower() == "yes")).sum(), K),
                direct_with_independent_truth=f(((df.evidence_code.isin(["D1", "D2"])) & (df.independent_truth.str.lower() == "yes")).sum(), K),
                d2_flag_yes=int((df.d2_flag.str.lower() == "yes").sum()))
main = Cr[Cr.stratum == "main"]
# A016: all eligible strata with one record per study (versions of one study are not counted twice)
from versions import representatives as _reps
_elig = Pr[Pr.stratum.isin(["main", "published_unverified", "preprint_or_other", "abstract_only"])]
_n_st, _rep_all = _reps(Pr.set_index("key")[["study_id", "stratum", "version_role"]], _elig.key)
assert _n_st == _elig.study_id.nunique() == len(_rep_all)
rows = [rates(main, "claims: main (eligible, peer-reviewed, full text)"),
        rates(Cr[Cr.stratum == "preprint_or_other"], "claims: eligible preprints and other layers (separate)"),
        rates(Cr[(Cr.stratum == "preprint_or_other") & (Cr.version_role != "earlier_version_same_stratum")], "claims: eligible preprints and other layers, one record per study (latest version)"),
        rates(Cr[(Cr.stratum == "preprint_or_other") & (Cr.version_role == "representative")], "claims: eligible preprints and other layers, studies with no version in a higher stratum"),
        rates(Cr[Cr.stratum == "published_unverified"], "claims: peer-reviewed, only a preprint read, published version not obtained (separate)"),
        rates(Cr[Cr.stratum.isin(["main", "published_unverified"])], "claims: main plus published-unverified (sensitivity)"),
        rates(main.assign(evidence_code=main.evidence_code_as_coded), "claims: main, evidence codes as first coded (before the recheck)"),
        rates(Cr[Cr.stratum == "abstract_only"], "claims: eligible peer-reviewed, abstract only (separate)"),
        rates(Cr[Cr.stratum.isin(["main", "published_unverified", "preprint_or_other", "abstract_only"])], "claims: all eligible (sensitivity)"),
        rates(Cr[Cr.key.isin(_rep_all)], "claims: all eligible, one record per study (the record in the highest stratum; sensitivity)"),
        rates(Cr[Cr.stratum == "uncertain"], "claims: uncertain-eligibility papers (separate)")]
for code, g in main.groupby("code"): rows.append(rates(g, f"code {code}"))
pd.DataFrame(rows).to_csv(f"{R}/ablation_rates.tsv", sep="\t", index=False)
# paper-level: at least one / all judgeable claims direct (main stratum)
pl = []
for k, g in main[main.evidence_code.isin(["D1", "D2", "P", "N"])].groupby("key"):
    d = g.evidence_code.isin(["D1", "D2"]); pl.append(dict(key=k, n=len(g), any_direct=bool(d.any()), all_direct=bool(d.all())))
pl = pd.DataFrame(pl); pl.to_csv(f"{R}/ablation_paper_level.tsv", sep="\t", index=False)
# claims with a secondary factorial flag (exclusive coding keeps D1 first; plan §4)
d2 = Cr[Cr.d2_flag.str.lower() == "yes"][["key", "method_name", "claim_id", "evidence_code", "stratum", "crossed_with", "d2_flag_as_coded", "component", "comparison_description", "panels"]]
d2 = d2.merge(d1[["claim_id", "decision_reason", "quote"]], on="claim_id", how="left")
assert (d2.crossed_with != "").all(), d2[d2.crossed_with == ""].claim_id.tolist()
d2.to_csv(f"{R}/ablation_d2_flag.tsv", sep="\t", index=False)
rc_ = Cr[(Cr.evidence_code != Cr.evidence_code_as_coded) | (Cr.recheck_note != "")][["key", "method_name", "claim_id", "stratum", "evidence_code_as_coded", "evidence_code", "recheck_note", "component", "comparison_description"]]
rc_.to_csv(f"{R}/ablation_recheck_changes.tsv", sep="\t", index=False)
print("d2 flags (main):", d2[d2.stratum == "main"].crossed_with.value_counts().to_dict(), "papers", d2[d2.stratum == "main"].key.nunique(), "| recoded claims:", int((Cr.evidence_code != Cr.evidence_code_as_coded).sum()))
print(pd.DataFrame(rows).round(3).to_string(index=False))
print("papers by stratum:", Pr.stratum.value_counts().to_dict(), "| raw rows:", len(P), "resolved:", len(Pr))
print("paper-level (main) any direct:", pl.any_direct.mean().round(3), "all direct:", pl.all_direct.mean().round(4), "n=", len(pl))
