"""Merge feature-population full-text audit batches; compute direct-comparison rates (§3.4).
K = D1+D2+P+N ; direct = (D1+D2)/K ; non-separable = (P+N)/K ; none-found = N/K ;
bounds incl. U: [(D1+D2)/(K+U), (D1+D2+U)/(K+U)].

Papers coded in more than one batch are resolved claim by claim with ledger/ft_feature_resolution.tsv
(no automatic first-row rule; an unresolved duplicate stops the script).
Strata (analysis_plan §3): main = eligible 'yes', layer peer_reviewed, full text read; reported separately:
eligible preprints and other layers, eligible papers read from the abstract only, and 'uncertain' papers."""
import glob, pandas as pd, numpy as np
R = "/home/ubuntu/rba-experiments3/results/tables"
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

# --- access and strata
src = Pr.fulltext_source.fillna("").str.lower()
Pr["access"] = np.where(src.str.contains("abstract") | src.str.startswith("none"), "abstract_only", "full_text")
def stratum(r):
    if r.eligible_feature == "uncertain": return "uncertain"
    if r.eligible_feature != "yes": return "excluded"
    if r.layer != "peer_reviewed": return "preprint_or_other"
    return "main" if r.access == "full_text" else "abstract_only"
Pr["stratum"] = Pr.apply(stratum, axis=1)
Cr = Cr.merge(Pr[["key", "stratum", "layer", "access"]], on="key", how="left")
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
rows = [rates(main, "claims: main (eligible, peer-reviewed, full text)"),
        rates(Cr[Cr.stratum == "preprint_or_other"], "claims: eligible preprints and other layers (separate)"),
        rates(Cr[Cr.stratum == "abstract_only"], "claims: eligible peer-reviewed, abstract only (separate)"),
        rates(Cr[Cr.stratum.isin(["main", "preprint_or_other", "abstract_only"])], "claims: all eligible (sensitivity)"),
        rates(Cr[Cr.stratum == "uncertain"], "claims: uncertain-eligibility papers (separate)")]
for code, g in main.groupby("code"): rows.append(rates(g, f"code {code}"))
pd.DataFrame(rows).to_csv(f"{R}/ablation_rates.tsv", sep="\t", index=False)
# paper-level: at least one / all judgeable claims direct (main stratum)
pl = []
for k, g in main[main.evidence_code.isin(["D1", "D2", "P", "N"])].groupby("key"):
    d = g.evidence_code.isin(["D1", "D2"]); pl.append(dict(key=k, n=len(g), any_direct=bool(d.any()), all_direct=bool(d.all())))
pl = pd.DataFrame(pl); pl.to_csv(f"{R}/ablation_paper_level.tsv", sep="\t", index=False)
# claims with a secondary factorial flag (exclusive coding keeps D1 first; plan §4)
d2 = Cr[Cr.d2_flag.str.lower() == "yes"][["key", "method_name", "claim_id", "evidence_code", "stratum", "component", "comparison_description", "panels"]]
d2.to_csv(f"{R}/ablation_d2_flag.tsv", sep="\t", index=False)
print(pd.DataFrame(rows).round(3).to_string(index=False))
print("papers by stratum:", Pr.stratum.value_counts().to_dict(), "| raw rows:", len(P), "resolved:", len(Pr))
print("paper-level (main) any direct:", pl.any_direct.mean().round(3), "all direct:", pl.all_direct.mean().round(4), "n=", len(pl))
