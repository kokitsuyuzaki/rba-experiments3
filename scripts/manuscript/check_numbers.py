#!/usr/bin/env python3
"""Check that the counts quoted in the manuscripts come from the final tables.
For each quantity the value is computed from results/tables and must occur in the English and Japanese manuscript
sources and in the text of the generated DOCX files; values of earlier versions must not occur.
Run after build_manuscript.sh / build_manuscript_jp.sh. Exit code 1 on any mismatch."""
import re, subprocess, sys
from pathlib import Path
import pandas as pd
R = Path(__file__).resolve().parents[2]; T = R / "results/tables"; M = R / "manuscript"
ar = pd.read_csv(T / "ablation_rates.tsv", sep="\t").set_index("subset"); m = ar.loc["claims: main (eligible, peer-reviewed, full text)"]
pl = pd.read_csv(T / "ablation_paper_level.tsv", sep="\t")
d2 = pd.read_csv(T / "ablation_d2_flag.tsv", sep="\t"); d2 = d2[d2.stratum == "main"]
bc = pd.read_csv(T / "between_counts.tsv", sep="\t"); bc = bc[(bc.stratum == "main") & (bc.origin == "all")].set_index("input_layer")
bp = pd.read_csv(T / "ledger/ft_between_papers_resolved.tsv", sep="\t", dtype=str)
fp = pd.read_csv(T / "ledger/ft_feature_papers_resolved.tsv", sep="\t", dtype=str)
cr = pd.read_csv(T / "pilot_db_cross.tsv", sep="\t"); u = cr[cr.panel == "union"].set_index("list_a")
f = lambda x: f"{int(x):,}"; pct = lambda x, d=1: f"{100 * x:.{d}f}%"
sc, sp = bc.loc["scRNA"], bc.loc["spatial"]
want = {
    "component papers, main": f((fp.stratum == "main").sum()), "component claims, main": f(m.n_claims), "judgeable claims K": f(m.K),
    "direct claims": f(m.D1 + m.D2), "direct rate": pct(m.direct), "direct lower bound": pct(m.direct_lo), "direct upper bound": pct(m.direct_hi),
    "confounded claims": f(m.P), "no-comparison claims": f(m.N), "papers with judgeable claims": f(len(pl)),
    "flagged factorial claims": f(len(d2)), "between: eligible": f((bp.eligible_between == "yes").sum()), "between: main papers": f((bp.stratum == "main").sum()),
    "between: cross-check candidates": f((bp.origin != "search_and_screening").sum()),
    "single-cell layer papers": f(sc.n_papers), "single-cell layer panels": f(sc.n_panels), "single-cell not-stated panels": f(sc.panels_unknown),
    "single-cell not-stated papers": f(sc.papers_not_stated), "spatial layer papers": f(sp.n_papers), "spatial layer panels": f(sp.n_panels),
    "spatial not-stated panels": f(sp.panels_unknown), "spatial not-stated papers": f(sp.papers_not_stated),
    "strict starting difference": f"{u.loc['mono', 'N_gap']:.3f}", "method part": f"{u.loc['mono', 'M_gap']:.3f}", "list part": f"{u.loc['mono', 'D_gap']:.3f}",
    "native difference": f"{u.loc['full', 'N_gap']:.3f}", "shared-list difference": f"{abs(u.loc['full', 'H_gap']):.3f}",
    "CellChat full minus subset": f"{abs(u.loc['full', 'S_Aa'] - u.loc['mono', 'S_Aa']):.3f}",
}
stale = ["939", "930 claims", "930 件", "1,018", "1,008", "0.180", "25.9%", "25.7%", "26.2%", "63 peer", "63 報", "342", "199 eligible", "199 報"]
def text_of(p):
    if p.suffix == ".docx": return subprocess.run(["/data/conda/envs/rba3-doc/bin/pandoc", str(p), "-t", "plain", "--wrap=none"], capture_output=True, text=True, check=True).stdout
    return p.read_text()
bad = 0
for name in ["manuscript.md", "manuscript_jp.md", "manuscript.docx", "manuscript_jp.docx"]:
    tx = re.sub(r"\s+", " ", text_of(M / name)); body = tx.split("## References")[0].split("References ")[0] if name.endswith(".md") else tx
    for k, v in want.items():
        if v not in tx: print(f"MISSING {name}: {k} = {v}"); bad += 1
    for s in stale:
        if s in body.split("Additional file")[0] if False else s in tx.split("Availability of data")[0]: print(f"STALE   {name}: '{s}'"); bad += 1
ab = (M / "manuscript.md").read_text(); a = ab[ab.index("**Background.**"):]; a = a[:a.index("## Keywords")] if "## Keywords" in a else a
n = len(re.sub(r"\*\*\w+\.\*\*", "", a).split()); print("abstract words:", n); bad += n > 250
print("quantities checked:", len(want), "| problems:", bad); sys.exit(1 if bad else 0)
