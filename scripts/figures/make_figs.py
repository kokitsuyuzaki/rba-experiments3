"""Main figures (static PDF+PNG) and their plot data. Run: /data/conda/envs/rba3-py/bin/python -I scripts/figures/make_figs.py"""
from pathlib import Path
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
R = Path(__file__).resolve().parents[2]; T = R / "results/tables"; F = R / "results/figures"; D = R / "results/plot_data"
F.mkdir(parents=True, exist_ok=True); D.mkdir(parents=True, exist_ok=True)
C1, C2, C3, C4 = "#257de0", "#f47230", "#00b894", "#6a4ce2"; INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
                     "grid.linewidth": 0.6, "axes.axisbelow": True, "legend.frameon": False, "axes.titlesize": 9, "axes.titleweight": "bold",
                     "axes.titlelocation": "left"})
def save(fig, name):
    fig.tight_layout(); [fig.savefig(F / f"{name}.{e}", dpi=300) for e in ("pdf", "png")]; plt.close(fig)

# ---------------- Fig 1: audit scope (between-methods population) ----------------
def fig1():
    P = pd.read_csv(T / "ledger/ft_between_papers.tsv", sep="\t", dtype=str)
    N = pd.read_csv(T / "ledger/ft_between_panels.tsv", sep="\t", dtype=str)
    cls = pd.read_csv(T / "ledger/ft_between_paper_dbclass.tsv", sep="\t", dtype=str)
    flow = pd.DataFrame([("Search hits (union of PMIDs)", 3806), ("Title/abstract screening pool", 1471),
                         ("Between-methods: full text assessed", len(P)), ("Between-methods: eligible", int((P.eligible_between == "yes").sum()))],
                        columns=["stage", "n"])
    el = set(P[P.eligible_between == "yes"].pmid); Ne = N[N.pmid.isin(el)]
    order = ["N_native", "partial_some_native", "H_pre", "P_post", "mixed_H_and_P", "N_and_H_side_by_side", "unknown"]
    lab = {"N_native": "Native DB", "partial_some_native": "Partly harmonised", "H_pre": "Pre-harmonised (H)", "P_post": "Post-restricted (P)",
           "mixed_H_and_P": "Mixed H and P", "N_and_H_side_by_side": "Native and H reported", "unknown": "Not stated"}
    pc = Ne.db_setting_std.value_counts().reindex(order).fillna(0).astype(int)
    pl = cls.paper_db_class.value_counts()
    flow.to_csv(D / "fig1a_flow.tsv", sep="\t", index=False); pc.rename("n_panels").to_csv(D / "fig1b_panels_db_setting.tsv", sep="\t")
    pl.rename("n_papers").to_csv(D / "fig1c_papers_db_class.tsv", sep="\t")
    fig, ax = plt.subplots(1, 3, figsize=(11, 3.2), gridspec_kw={"width_ratios": [1.1, 1.2, 1.1]})
    a = ax[0]; a.barh(flow.stage[::-1], flow.n[::-1], color=C1, height=0.6); a.set_xscale("log"); a.set_title("A  Selection\n(between-methods population)")
    for i, v in enumerate(flow.n[::-1]): a.text(v * 1.08, i, f"{v:,}", va="center", color=INK)
    a.set_xlabel("records (log scale)"); a.grid(axis="y", visible=False)
    a = ax[1]; a.barh([lab[k] for k in order][::-1], pc.values[::-1], color=[C1 if k != "unknown" else "#9c9c9c" for k in order][::-1], height=0.6)
    for i, v in enumerate(pc.values[::-1]): a.text(v + 2, i, str(v), va="center", color=INK)
    a.set_title(f"B  DB setting per panel\n(n={pc.sum()} panels, {len(el)} papers)"); a.set_xlabel("panels"); a.grid(axis="y", visible=False)
    nm = {"not_stated": "No panel states DB", "harmonized_only": "Harmonised only", "native_or_partial_only": "Native / partial only",
          "harmonized_and_native_panels": "Both kinds of panel", "native_and_harmonized_reported": "Same comparison, N and H"}
    k = list(nm)
    a = ax[2]; v = pl.reindex(k).fillna(0).astype(int).values
    a.barh([nm[x] for x in k][::-1], v[::-1], color=[C2 if x == "native_and_harmonized_reported" else ("#9c9c9c" if x == "not_stated" else C1) for x in k][::-1], height=0.6)
    for i, x in enumerate(v[::-1]): a.text(x + 0.5, i, str(x), va="center", color=INK)
    a.set_title(f"C  Papers by DB control\n(n={len(el)})"); a.set_xlabel("papers"); a.grid(axis="y", visible=False)
    save(fig, "fig1_scope")

# ---------------- Fig 2: reproduction and DB harmonisation ----------------
def fig2():
    liu = pd.read_csv(T / "liu2022_A3_des_reagg.tsv", sep="\t")
    cc = pd.read_csv(T / "cellcall_tableS3_reagg.tsv", sep="\t")
    rep = pd.concat([pd.DataFrame({"case": "Liu 2022 A3 DES (16 tools + baseline)", "reported": liu.des_released, "reproduced": liu.des_reagg, "provenance": "reaggregated"}),
                     pd.DataFrame({"case": "CellCall Table S3 support rate (%)", "reported": cc.reported_rate_pct / 100, "reproduced": cc.support_rate_pct / 100, "provenance": "reaggregated"})])
    rep.to_csv(D / "fig2a_reported_vs_reproduced.tsv", sep="\t", index=False)
    cr = pd.read_csv(T / "pilot_db_cross.tsv", sep="\t"); cr.to_csv(D / "fig2b_pilot_gap.tsv", sep="\t", index=False)
    st = pd.read_csv(T / "r185_stages.tsv", sep="\t"); st.to_csv(D / "fig2c_r185_stages.tsv", sep="\t", index=False)
    fig, ax = plt.subplots(1, 3, figsize=(11, 3.4))
    a = ax[0]
    for (cs, g), col, mk in zip(rep.groupby("case"), [C2, C1], ["s", "o"]):
        a.scatter(g.reported, g.reproduced, s=22, color=col, marker=mk, label=cs, edgecolor="white", linewidth=0.8, zorder=3)
    lo, hi = -0.7, 1.0; a.plot([lo, hi], [lo, hi], color=INK2, lw=0.8, ls="--"); a.set_xlim(lo, hi); a.set_ylim(lo, hi)
    a.set_xlabel("reported / released value"); a.set_ylabel("reproduced value"); a.set_title("A  Public tables re-aggregated"); a.legend(loc="lower right", fontsize=6.5)
    a = ax[1]; pn = ["liu999", "union", "union_h"]; x = np.arange(len(pn)); g = cr.set_index("panel").loc[pn]
    a.bar(x - 0.18, g.N_gap, 0.34, color=C1, label="native DBs (N_gap)"); a.bar(x + 0.18, g.H_gap, 0.34, color=C2, label="common DB h (H_gap)")
    a.axhline(0, color=INK2, lw=0.8); a.set_xticks(x, ["Liu\n999 pairs", "union\n2,099", "union∩h\n211"])
    a.set_ylabel("DES gap, CellChat − SCSR"); a.set_title("B  Method gap, native vs common DB"); a.legend(fontsize=6.5, loc="upper right"); a.grid(axis="x", visible=False)
    a.text(0.01, 0.02, "Liu A3, one sample: point estimates", transform=a.transAxes, ha="left", va="bottom", color=INK2, fontsize=6.5)
    a = ax[2]
    rows = [("SCSR measurable", 3), ("scTensor measurable", 84), ("SCSR selected", 2), ("scTensor selected (seed 6)", 19), ("Table S2 SCSR rows", 2), ("Table S2 scTensor rows", 14)]
    st2 = st.set_index(["tool", "stage"])
    shared = [("measurable", 2)]
    y = np.arange(len(rows))[::-1]
    a.barh(y, [r[1] for r in rows], color=[C1 if "SCSR" in r[0] else C2 for r in rows], height=0.6)
    for yi, r in zip(y, rows): a.text(r[1] + 1, yi, str(r[1]), va="center", color=INK)
    a.set_yticks(y, [r[0] for r in rows]); a.set_xlabel("LR pairs"); a.grid(axis="y", visible=False)
    a.set_title("C  R185 (Table S2) stages")
    a.set_xlim(0, 120); a.text(0.98, 0.55, "shared measurable pairs: 2\nnull P(≥1 shared selected) = 0.22\nobserved shared: 0", transform=a.transAxes, ha="right", va="center", fontsize=6.5, color=INK2)
    save(fig, "fig2_reproduction_db")

# ---------------- Fig 3: evaluation information (Sertoli->SSC family) ----------------
def fig3():
    t = pd.read_csv(T / "tx1_auc.tsv", sep="\t")
    g = t[(t.score_col == "lrscore") & (t.tf_term == "none") & (t.eval_set == "orig") & (t.resource != "common_H")]
    w = g.pivot(index="resource", columns="supplemented", values="auc").rename(columns={False: "native", True: "eval_pairs_added"})
    w.to_csv(D / "fig3b_tx1_supplementation.tsv", sep="\t")
    L = pd.read_csv(T / "leakage_ledger.tsv", sep="\t")
    L.to_csv(D / "fig3a_leakage_ledger.tsv", sep="\t", index=False)
    fig, ax = plt.subplots(1, 2, figsize=(9.5, 3.3), gridspec_kw={"width_ratios": [1.2, 1]})
    a = ax[0]; papers = ["CellCall2021", "DeepCCI2023", "TFActProfiler2026"]; routes = ["A", "B", "C", "D"]
    col = {"confirmed": C2, "unresolved": "#c8c8c8", "ruled_out": C3}
    for i, p in enumerate(papers):
        for j, r in enumerate(routes):
            s = L[(L.paper_id == p) & (L.exposure_route == r)].status
            st = s.iloc[0] if len(s) else "not_assessed"
            a.add_patch(plt.Rectangle((j, len(papers) - 1 - i), 0.92, 0.88, color=col.get(st, "white"), ec=GRID))
            a.text(j + 0.46, len(papers) - 1 - i + 0.44, st.replace("_", " "), ha="center", va="center", fontsize=6.5, color=INK)
    a.set_xlim(0, 4); a.set_ylim(0, 3); a.set_xticks(np.arange(4) + 0.46, ["A direct reuse", "B source overlap", "C circular truth", "D coverage"])
    a.set_yticks(np.arange(3) + 0.44, papers[::-1]); a.grid(False); [a.spines[s].set_visible(False) for s in ("left", "bottom")]
    a.set_title("A  Exposure routes, ST→SSC benchmark (159 LR)")
    a = ax[1]
    for k, r in w.iterrows(): a.plot([0, 1], [r.native, r.eval_pairs_added], color=C1, lw=1, alpha=0.8, marker="o", ms=4, mec="white")
    a.set_xticks([0, 1], ["resource as\ndistributed", "evaluation pairs\nadded (as in code)"]); a.set_xlim(-0.3, 1.3)
    a.set_ylabel("AUROC (lrscore, no TF term)"); a.set_title("B  Route D: evaluated pairs added")
    a.text(0.02, 0.98, "TX1 reimplementation; CellCall 366-cell subset", transform=a.transAxes, va="top", fontsize=6.5, color=INK2)
    save(fig, "fig3_evaluation_information")

# ---------------- Fig 4: does the component increment depend on the DB? ----------------
def fig4():
    pf = pd.read_csv(T / "pilot_db_feature.tsv", sep="\t")
    pts = pd.DataFrame({"case": "CellChat trimean vs mean (Liu A3 DES), panel " + pf.panel, "dN": pf.dN, "dH": pf.dH})
    pts.to_csv(D / "fig4a_dN_dH.tsv", sep="\t", index=False)
    d = pd.read_csv(T / "tx1_db_feature.tsv", sep="\t"); d = d[d.score_col == "lrscore"]; d.to_csv(D / "fig4b_tx1_dTF.tsv", sep="\t", index=False)
    fig, ax = plt.subplots(1, 2, figsize=(9.5, 3.4))
    a = ax[0]; a.scatter(pts.dN, pts.dH, s=36, color=C1, edgecolor="white", zorder=3)
    for _, r in pts.iterrows(): a.annotate(r.case.split("panel ")[1], (r.dN, r.dH), xytext=(4, 3), textcoords="offset points", fontsize=6.5, color=INK)
    lim = (-0.15, 0.22); a.plot(lim, lim, ls="--", color=INK2, lw=0.8); a.axhline(0, color=GRID); a.axvline(0, color=GRID); a.set_xlim(lim); a.set_ylim(lim)
    a.set_xlabel("ΔN (increment under native DB)"); a.set_ylabel("ΔH (increment under common DB h)"); a.set_title("A  CellChat trimean vs mean: ΔN vs ΔH")
    a.text(0.98, 0.02, "one sample; point estimates\ncommon_h panel degenerate (153 rows)", transform=a.transAxes, ha="right", va="bottom", fontsize=6.5, color=INK2)
    a = ax[1]; d = d[d.tf_net == "TFActProfiler"]
    lab = {("True", "orig"): "pairs added, as coded", ("True", "fixed_path"): "pairs added, fixed set", ("True", "fixed159"): "pairs added, 159 labelled",
           ("False", "orig"): "native, as coded", ("False", "fixed_path"): "native, fixed set", ("False", "fixed159"): "native, 159 labelled"}
    d["lab"] = [lab[(str(s), e)] for s, e in zip(d.supplemented, d.eval_set)]
    d = d.sort_values(["supplemented", "eval_set"]); y = np.arange(len(d))
    a.hlines(y, d.dN_min, d.dN_max, color=C1, lw=2, alpha=0.5); a.scatter(d.dN_median, y, color=C1, s=28, zorder=3, edgecolor="white")
    a.axvline(0, color=INK2, lw=0.8); a.axvspan(-0.02, 0.02, color=GRID, alpha=0.6, lw=0)
    a.set_yticks(y, d.lab); a.set_xlabel("ΔTF = AUROC(TFActProfiler term) − AUROC(none)"); a.grid(axis="y", visible=False)
    a.set_title("B  TF-term increment by evaluation design")
    a.text(0.98, 1.0, "dot: median of 13 resources; bar: range", transform=a.transAxes, ha="right", va="bottom", fontsize=6.5, color=INK2)
    save(fig, "fig4_db_dependence")

if __name__ == "__main__":
    fig1(); fig2(); fig3(); fig4(); print("ok")
