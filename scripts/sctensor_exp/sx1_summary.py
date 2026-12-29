"""SX1 summary (scheme a_original only; A010/A011).
Inputs: results/tables/sx1_sctensor_eval.tsv (reimplemented evaluation, unrounded) and
results/tables/sx1_origeval_aucpr.tsv (original evaluation code; per true pattern, rounded to 2 decimals, NaN dropped).
Reports, per structure and method: mean over the 45 true patterns (unit of the original Fig. 3a; primary),
with and without rounding, and the mean over the 15 settings after averaging within each setting (sensitivity),
plus means by number of true patterns and the number of settings in which each method ranks first.
The 45 patterns come from one simulation per setting and are not independent replicates.
Writes results/tables/sx1_summary.tsv and prints the check original == round(reimplemented, 2)."""
import pandas as pd, numpy as np
T = "/home/ubuntu/rba-experiments3/results/tables"
d = pd.read_csv(f"{T}/sx1_sctensor_eval.tsv", sep="\t"); d = d[d.scheme == "a_original"].copy()
o = pd.read_csv(f"{T}/sx1_origeval_aucpr.tsv", sep="\t")
name = {"sctensor": "scTensor"}
o["method"] = o.method.replace(name)
o["structure"] = o.CCI_Complexity.map({"OnetoOne": "one_to_one", "ManytoMany": "many_to_many"})
o["sample"] = o.Celltypes.astype(str) + "Celltypes_" + o.CCIPatterns.astype(str) + "CCIPatterns_" + o.CCI_Complexity
o["pattern"] = o.Replicates.astype(int)
m = d.merge(o[["sample", "method", "pattern", "AUCPR"]], on=["sample", "method", "pattern"], how="outer", indicator=True)
assert (m._merge == "both").all(), m[m._merge != "both"]
m["round_reimpl"] = np.floor(m.aucpr * 100 + 0.5) / 100
print("patterns:", len(m), "| max |original - round(reimplemented)|:", (m.AUCPR - m.round_reimpl).abs().max())
rows = []
for (st, me), g in m.groupby(["structure", "method"]):
    r = dict(structure=st, method=me, n_settings=g["sample"].nunique(), n_patterns=len(g),
             pattern_mean_original=g.AUCPR.mean(), pattern_mean_unrounded=g.aucpr.mean(),
             setting_mean_original=g.groupby("sample").AUCPR.mean().mean(), setting_mean_unrounded=g.groupby("sample").aucpr.mean().mean())
    for k, gg in g.groupby("n_patterns"): r[f"mean_unrounded_{k}pattern"] = gg.aucpr.mean()
    rows.append(r)
S = pd.DataFrame(rows)
sm = m.groupby(["structure", "sample", "method"]).aucpr.mean().unstack("method")
first = sm.idxmax(axis=1).groupby(level="structure").value_counts().rename("n_settings_first").reset_index()
S = S.merge(first.rename(columns={"level_1": "method"}) if "level_1" in first else first, on=["structure", "method"], how="left").fillna({"n_settings_first": 0})
S.to_csv(f"{T}/sx1_summary.tsv", sep="\t", index=False)
with pd.option_context("display.width", 250, "display.max_columns", 30):
    print(S.round(4).to_string(index=False))
