"""Merge feature-population full-text audit batches; compute direct-comparison rates (§3.4).
K = D1+D2+P+N ; direct = (D1+D2)/K ; non-separable = (P+N)/K ; none-found = N/K ;
bounds incl. U: [(D1+D2)/(K+U), (D1+D2+U)/(K+U)]. Claims of eligible_feature=='yes' papers form the main analysis;
'uncertain' papers go to a separate table."""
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
P.to_csv(f"{R}/ledger/ft_feature_papers.tsv", sep="\t", index=False); C.to_csv(f"{R}/ledger/ft_feature_claims.tsv", sep="\t", index=False)
elig = set(P[P.eligible_feature == "yes"].key); unc = set(P[P.eligible_feature == "uncertain"].key)
def rates(df, label):
    n = df.evidence_code.value_counts()
    D1, D2, Pn, N, U, X = (int(n.get(k, 0)) for k in ["D1", "D2", "P", "N", "U", "X"])
    K = D1 + D2 + Pn + N
    f = lambda a, b: a / b if b else np.nan
    return dict(subset=label, n_claims=len(df), D1=D1, D2=D2, P=Pn, N=N, U=U, X=X, K=K,
                direct=f(D1 + D2, K), nonseparable=f(Pn + N, K), none_found=f(N, K),
                direct_lo=f(D1 + D2, K + U), direct_hi=f(D1 + D2 + U, K + U),
                direct_with_matching_endpoint=f(((df.evidence_code.isin(["D1", "D2"])) & (df.endpoint_matches_claim.str.lower() == "yes")).sum(), K),
                direct_with_independent_truth=f(((df.evidence_code.isin(["D1", "D2"])) & (df.independent_truth.str.lower() == "yes")).sum(), K))
main = C[C.key.isin(elig)]
rows = [rates(main, "claims: eligible papers"), rates(C[C.key.isin(unc)], "claims: uncertain-eligibility papers (separate)")]
for code, g in main.groupby("code"): rows.append(rates(g, f"code {code}"))
pd.DataFrame(rows).to_csv(f"{R}/ablation_rates.tsv", sep="\t", index=False)
# paper-level: at least one / all eligible claims direct
pl = []
for k, g in main[main.evidence_code.isin(["D1", "D2", "P", "N"])].groupby("key"):
    d = g.evidence_code.isin(["D1", "D2"]); pl.append(dict(key=k, n=len(g), any_direct=bool(d.any()), all_direct=bool(d.all())))
pl = pd.DataFrame(pl); pl.to_csv(f"{R}/ablation_paper_level.tsv", sep="\t", index=False)
print(pd.DataFrame(rows).round(3).to_string(index=False))
print("papers:", P.eligible_feature.value_counts().to_dict(), "| paper-level any direct:", pl.any_direct.mean().round(3), "all direct:", pl.all_direct.mean().round(3), "n=", len(pl))
