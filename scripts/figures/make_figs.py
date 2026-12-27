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
    a.set_yticks(y, d.lab); a.set_xlabel("ΔTF = AUROC(TFActProfiler term) − AUROC(none)\ndot: median of 13 resources; bar: range"); a.grid(axis="y", visible=False)
    a.set_title("B  TF-term increment by evaluation design")
    save(fig, "fig4_db_dependence")

# ---------------- Fig 5: within-method component evidence (feature population) ----------------
AZ = {"A": "LR expression scoring", "B": "Group representative", "C": "Multimer / cofactor", "D": "Cell-type specificity", "E": "Null / test / speed-up",
      "F": "Resource extension", "G": "Novel LR prediction", "H": "Proximity / contact only", "I": "Spatial candidate restriction", "J": "Distance weight / co-expression",
      "K": "Neighbourhood composition", "L": "Transport / diffusion / competition", "M": "Deconvolution / mixing", "N": "Receptor→TF path", "O": "Target genes / response",
      "P": "Feedback / relay", "Q": "Single cell / subpopulation", "R": "Tensor / many-to-many", "S": "Network / hierarchy", "T": "Graph / deep model",
      "U": "Condition / individual differences", "V": "Time / pseudotime", "W": "Direction / causal constraint", "X": "Multimodal / histology",
      "Y": "Special molecules / species", "Z": "Consensus / integration"}
def fig5():
    r = pd.read_csv(T / "ablation_rates.tsv", sep="\t")
    c = r[r.subset.str.startswith("code ")].copy(); c["code"] = c.subset.str[-1]; c["label"] = [f"{k}  {AZ[k]}" for k in c.code]
    c.to_csv(D / "fig5_ablation_by_code.tsv", sep="\t", index=False)
    tot = r[r.subset == "claims: eligible papers"].iloc[0]
    fig, ax = plt.subplots(1, 2, figsize=(11, 5.6), gridspec_kw={"width_ratios": [1.7, 1]})
    a = ax[0]; c = c.iloc[::-1]; y = np.arange(len(c))
    parts = [("D1", C1, "D1 direct ablation"), ("P", C2, "P confounded / other methods / case"), ("N", "#9c9c9c", "N none found")]
    left = np.zeros(len(c))
    for k, col, lab in parts:
        v = (c[k] / c.K).values; a.barh(y, v, left=left, color=col, height=0.7, label=lab, edgecolor="white", linewidth=1); left += v
    for yi, (_, rr) in zip(y, c.iterrows()): a.text(1.01, yi, f"K={rr.K}", va="center", fontsize=6.5, color=INK2)
    a.set_yticks(y, c.label, fontsize=7); a.set_xlim(0, 1.12); a.set_xlabel("share of determinable claims (K = D1+D2+P+N)")
    a.legend(loc="upper center", bbox_to_anchor=(0.45, -0.07), ncol=3, fontsize=7); a.grid(axis="y", visible=False)
    a.set_title(f"A  Evidence per claim by component category (D2 = 0)")
    a = ax[1]
    m = [("Direct (D1+D2)/K", tot.direct, (tot.direct_lo, tot.direct_hi)), ("Direct with matching endpoint", tot.direct_with_matching_endpoint, None),
         ("Direct with independent truth", tot.direct_with_independent_truth, None), ("Non-separable (P+N)/K", tot.nonseparable, None), ("None found N/K", tot.none_found, None)]
    yy = np.arange(len(m))[::-1]
    for yi, (lab, v, b) in zip(yy, m):
        a.barh(yi, v, color=C1 if "Direct" in lab else "#9c9c9c", height=0.6)
        if b: a.hlines(yi, b[0], b[1], color=INK, lw=1.5)
        a.text(max(v, b[1] if b else 0) + 0.02, yi, f"{v:.2f}" + (f" [{b[0]:.2f}, {b[1]:.2f}]" if b else ""), va="center", fontsize=7, color=INK)
    a.set_yticks(yy, [x[0] for x in m], fontsize=7); a.set_xlim(0, 1); a.set_xlabel("share of K"); a.grid(axis="y", visible=False)
    a.set_title(f"B  All eligible claims (K={int(tot.K)}, U={int(tot.U)})")
    a.text(0.98, 0.02, "bar on direct: bounds with U\nAI-assisted single-pass coding", transform=a.transAxes, ha="right", va="bottom", fontsize=6.5, color=INK2)
    save(fig, "fig5_component_evidence")

# ---------------- Fig 6: focus experiments (spatial, multimer, receiver response) ----------------
def fig6():
    sp = pd.read_csv(T / "sp1_spatial.tsv", sep="\t").groupby(["task", "condition"]).value.mean().reset_index()
    sp.to_csv(D / "fig6a_sp1.tsv", sep="\t", index=False)
    mx = pd.read_csv(T / "mx1_multimer.tsv", sep="\t"); mx = mx[mx.variant.isin(["OFF", "ON_min"]) & (mx.thr == 0.10)]
    ctl = pd.read_csv(T / "mx1_matched_control.tsv", sep="\t"); ctl = ctl[ctl.thr == 0.10]
    mx.to_csv(D / "fig6b_mx1.tsv", sep="\t", index=False); ctl.to_csv(D / "fig6b_mx1_control.tsv", sep="\t", index=False)
    fig, ax = plt.subplots(1, 3, figsize=(12, 4.3))
    a = ax[0]; tasks = ["celltype_pair", "pair_x_LR", "within_pair_LR_rank"]; conds = ["base", "LR", "prox", "LR_prox", "local"]
    cols = {"base": "#9c9c9c", "LR": C1, "prox": C2, "LR_prox": C3, "local": C4}
    x = np.arange(len(tasks)); w = 0.16
    for i, cnd in enumerate(conds):
        v = [sp[(sp.task == t) & (sp.condition == cnd)].value.iloc[0] for t in tasks]
        a.bar(x + (i - 2) * w, v, w * 0.92, color=cols[cnd], label=cnd.replace("_", "+"))
    a.axhline(0, color=INK2, lw=0.8); a.axhline(0.5, color=INK2, lw=0.6, ls=":")
    a.set_xticks(x, ["cell-type pair\n(Spearman)", "pair × LR\n(AUROC)", "LR rank within pair\n(mean AUROC)"]); a.grid(axis="x", visible=False)
    a.set_title("A  SP1: proximity vs LR (one ST section)"); a.legend(fontsize=6.5, ncol=5, loc="upper center", bbox_to_anchor=(0.5, -0.2))
    a.text(0.98, 0.98, "truth = spatial consistency", transform=a.transAxes, ha="right", va="top", fontsize=6.5, color=INK2)
    a = ax[1]; Ks = [50, 100, 250]; x = np.arange(3)
    off = [mx[(mx.K == k) & (mx.variant == "OFF")].des.iloc[0] for k in Ks]; on = [mx[(mx.K == k) & (mx.variant == "ON_min")].des.iloc[0] for k in Ks]
    a.bar(x - 0.22, off, 0.2, color=C1, label="OFF (any subunit)"); a.bar(x, on, 0.2, color=C2, label="ON (all subunits, min)")
    for i, k in enumerate(Ks):
        g = ctl[ctl.K == k].des; a.vlines(x[i] + 0.22, g.min(), g.max(), color=INK2, lw=1.5); a.scatter([x[i] + 0.22], [g.mean()], color=INK2, s=18, zorder=3)
    a.scatter([], [], color=INK2, s=18, label="matched random thinning (20 seeds)")
    a.axhline(0, color=INK2, lw=0.8); a.set_xticks(x, [f"K={k}" for k in Ks]); a.set_ylabel("DES (Liu A3, union panel)"); a.grid(axis="x", visible=False)
    a.set_title("B  MX1: multimer rule vs matched control"); a.legend(fontsize=6.5, ncol=2, loc="upper center", bbox_to_anchor=(0.5, -0.1))
    a = ax[2]
    rows = []
    for nm, suf in [("main", ""), ("S1 ≥50 cells", "_S1"), ("S2 generic-adjusted", "_S2")]:
        f = T / f"cx1_concordance{suf}.tsv"
        if not f.exists(): continue
        q = pd.read_csv(f, sep="\t"); q = q[(q.status == "ok") & (q.scope == "native")]
        for (res, rule), g in q.groupby(["resource", "rule"]): rows.append(dict(analysis=nm, resource=res, rule=rule, mean=g.concordance.mean(), n=len(g)))
    cx = pd.DataFrame(rows); cx.to_csv(D / "fig6c_cx1.tsv", sep="\t", index=False)
    res = sorted(cx.resource.unique()); an = list(dict.fromkeys(cx.analysis)); x = np.arange(len(res)); w = 0.8 / (2 * len(an))
    k = 0
    for ai, nm in enumerate(an):
        for rule, col in [("OFF", C1), ("ON", C2)]:
            v = [cx[(cx.analysis == nm) & (cx.resource == r_) & (cx.rule == rule)]["mean"].iloc[0] for r_ in res]
            a.bar(x - 0.4 + w * (k + 0.5), v, w * 0.9, color=col, alpha=[1, 0.65, 0.35][ai], label=f"{rule}, {nm}"); k += 1
    a.axhline(0.5, color=INK2, lw=0.8, ls=":"); a.set_ylim(0.45, 0.58)
    a.set_xticks(x, [r_.replace("LIANA_", "").replace("_v1", "") for r_ in res], fontsize=7); a.set_ylabel("rank concordance (mean over cytokines)")
    a.set_title("C  CX1: receptor score vs held-out response"); a.legend(fontsize=6, ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.1)); a.grid(axis="x", visible=False)
    save(fig, "fig6_focus_experiments")

# ---------------- Fig 7: required scatter plots ----------------
def fig7():
    cov = pd.read_csv(T / "tx1_resource_coverage.tsv", sep="\t").set_index("resource")
    t = pd.read_csv(T / "tx1_auc.tsv", sep="\t"); t = t[(t.score_col == "lrscore") & (t.eval_set == "orig") & (t.resource != "common_H")]
    nat = t[(t.tf_term == "none") & (~t.supplemented)].set_index("resource").auc
    sup = t[(t.tf_term == "none") & (t.supplemented)].set_index("resource").auc
    a_df = cov.join(nat.rename("auc_native")).join(sup.rename("auc_supplemented")).reset_index()
    a_df["abs_change_vs_cellcall"] = (a_df.auc_native - a_df.set_index("resource").loc["cellcall", "auc_native"]).abs()
    a_df.to_csv(D / "fig7ab_tx1_coverage_distance.tsv", sep="\t", index=False)
    pf = pd.read_csv(T / "pilot_db_feature.tsv", sep="\t")
    tf = pd.read_csv(T / "tx1_db_feature.tsv", sep="\t"); tf = tf[(tf.score_col == "lrscore") & (tf.tf_net == "TFActProfiler")]
    cx = pd.read_csv(T / "cx1_concordance.tsv", sep="\t"); cx = cx[cx.status == "ok"]
    w = cx.pivot_table(index=["scope", "resource"], columns="rule", values="concordance", aggfunc="mean"); w["d"] = w.ON - w.OFF
    dH_cx = w.loc["common", "d"].mean()
    c_rows = [dict(case="CellChat trimean (Liu A3 DES), " + r.panel, dN=r.dN, dH=r.dH) for r in pf.itertuples()]
    c_rows += [dict(case=f"TF term (TX1), {'added' if s_ else 'native'} / {e}", dN=r.dN_median, dH=r.dH) for r, s_, e in zip(tf.itertuples(), tf.supplemented, tf.eval_set)]
    c_rows += [dict(case=f"multimer ON (CX1), {res}", dN=w.loc[("native", res), "d"], dH=dH_cx) for res in w.loc["native"].index]
    c_df = pd.DataFrame(c_rows); c_df.to_csv(D / "fig7c_dN_dH_all.tsv", sep="\t", index=False)
    pc = pd.read_csv(T / "cx1_concordance.tsv", sep="\t"); pc = pc[(pc.status == "ok") & (pc.scope == "native") & (pc.resource == "CellChatDB_v1")]
    d_df = pc.groupby(["cytokine", "rule", "multi_subunit"]).concordance.mean().unstack("rule").reset_index(); d_df.to_csv(D / "fig7d_cx1_per_cytokine.tsv", sep="\t", index=False)
    fig, ax = plt.subplots(1, 4, figsize=(14, 3.7))
    a = ax[0]
    for _, r in a_df.iterrows():
        a.plot([r.labelled_coverage, 1.0], [r.auc_native, r.auc_supplemented], color=GRID, lw=0.8, zorder=1)
    a.scatter(a_df.labelled_coverage, a_df.auc_native, color=C1, s=26, edgecolor="white", zorder=3, label="resource as distributed")
    a.scatter([1.0] * len(a_df), a_df.auc_supplemented, color=C2, s=26, edgecolor="white", zorder=3, label="evaluated pairs added")
    a.set_xlabel("labelled pairs present in resource (route D coverage)"); a.set_ylabel("AUROC (TX1, lrscore, no TF)")
    a.set_title("A  Leakage × performance"); a.legend(fontsize=6.5, loc="lower right")
    a = ax[1]; a.scatter(a_df.jaccard_distance_to_cellcall, a_df.abs_change_vs_cellcall, color=C1, s=26, edgecolor="white", zorder=3)
    for _, r in a_df.iterrows():
        if r.resource in ("cellcall", "icellnet", "hpmr", "celltalkdb", "cellchatdb"): a.annotate(r.resource, (r.jaccard_distance_to_cellcall, r.abs_change_vs_cellcall), xytext=(3, 3), textcoords="offset points", fontsize=6, color=INK)
    pg = pd.read_csv(T / "pilot_db_cross.tsv", sep="\t").set_index("panel")
    for pn, mk in [("liu999", "s"), ("union", "D")]:
        a.scatter([0.85], [abs(pg.loc[pn, "change"])], color=C2, marker=mk, s=26, edgecolor="white", zorder=3, label=f"pilot gap change, {pn}")
    a.set_xlabel("Jaccard distance between resources"); a.set_ylabel("|change in result|"); a.set_title("B  DB distance × |change|"); a.legend(fontsize=6.5, loc="upper left")
    a = ax[2]; grp = c_df.case.str.split(" \\(").str[0]
    for g_, col, mk in [("CellChat trimean", C1, "o"), ("TF term", C2, "s"), ("multimer ON", C3, "D")]:
        m_ = grp == g_; a.scatter(c_df.dN[m_], c_df.dH[m_], color=col, marker=mk, s=28, edgecolor="white", zorder=3, label=g_)
    lim = (-0.15, 0.22); a.plot(lim, lim, ls="--", color=INK2, lw=0.8); a.axhline(0, color=GRID); a.axvline(0, color=GRID); a.set_xlim(lim); a.set_ylim(lim)
    a.set_xlabel("ΔN (native resources)"); a.set_ylabel("ΔH (common resource)"); a.set_title("C  ΔN × ΔH, all cases"); a.legend(fontsize=6.5, loc="upper left")
    a = ax[3]
    for ms, col, lab in [(False, C1, "single-subunit receptors only"), (True, C2, "≥1 multi-subunit receptor")]:
        m_ = d_df.multi_subunit == ms; a.scatter(d_df.OFF[m_], d_df.ON[m_], color=col, s=18, edgecolor="white", zorder=3, label=lab)
    a.plot([0.3, 0.75], [0.3, 0.75], ls="--", color=INK2, lw=0.8); a.set_xlim(0.3, 0.75); a.set_ylim(0.3, 0.75)
    a.set_xlabel("concordance, multimer rule OFF"); a.set_ylabel("concordance, multimer rule ON"); a.set_title("D  Intervention (cytokine stimulation)")
    a.legend(fontsize=6.5, loc="upper left"); a.text(0.98, 0.02, "CX1, CellChatDB, per cytokine", transform=a.transAxes, ha="right", va="bottom", fontsize=6.5, color=INK2)
    save(fig, "fig7_required_scatters")

if __name__ == "__main__":
    fig1(); fig2(); fig3(); fig4(); fig5(); fig6(); fig7(); print("ok")
