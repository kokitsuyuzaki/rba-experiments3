"""Manuscript figures 1-8 in the Genome Biology format used by ../rba-experiments:
180 mm wide, Okabe-Ito colours, PNG 600 dpi + SVG + PDF, lowercase bold panel labels,
plain-language labels (no internal experiment names). Source data per panel are written to
manuscript/tables/figure_source_data/fig<N>_<panel>.tsv.

    /data/conda/envs/rba3-py/bin/python -I scripts/figures/make_manuscript_figs.py
"""
from pathlib import Path
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt

R = Path(__file__).resolve().parents[2]; T = R / "results/tables"
FIG = R / "manuscript/figures"; SRC = R / "manuscript/tables/figure_source_data"
FIG.mkdir(parents=True, exist_ok=True); SRC.mkdir(parents=True, exist_ok=True)
MM = 1 / 25.4; W = 180 * MM
C = {"blue": "#0072B2", "orange": "#E69F00", "green": "#009E73", "purple": "#CC79A7", "sky": "#56B4E9",
     "verm": "#D55E00", "yellow": "#F0E442", "grey": "#7F7F7F", "lgrey": "#CFCFCF", "black": "#000000"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7, "axes.titlesize": 7.5, "axes.labelsize": 7,
                     "xtick.labelsize": 6.5, "ytick.labelsize": 6.5, "legend.fontsize": 6.5, "axes.linewidth": 0.6,
                     "xtick.major.width": 0.6, "ytick.major.width": 0.6, "xtick.major.size": 2.5, "ytick.major.size": 2.5,
                     "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False, "hatch.linewidth": 0.5,
                     "axes.titlelocation": "left"})
RES = {"cellcall": "CellCall", "icellnet": "ICELLNET", "hpmr": "HPMR", "celltalkdb": "CellTalkDB", "cellchatdb": "CellChatDB",
       "CellChatDB_v1": "CellChatDB", "LIANA_cellphonedb": "CellPhoneDB", "LIANA_consensus": "LIANA consensus",
       "SCSR_LRdb_v1": "SingleCellSignalR"}


def label(ax, s, dx=-0.12, dy=1.04):
    ax.text(dx, dy, s, transform=ax.transAxes, fontsize=9, fontweight="bold", va="bottom", ha="left")


def save(fig, n):
    w = fig.get_size_inches()[0]; assert w <= W + 1e-6
    for e in ("png", "svg", "pdf"):
        fig.savefig(FIG / f"fig{n}.{e}", dpi=600 if e == "png" else None)
    plt.close(fig); print(f"fig{n}: {w / MM:.0f} x {fig.get_size_inches()[1] / MM:.0f} mm")


def src(df, name, **kw):
    df.to_csv(SRC / f"{name}.tsv", sep="\t", **kw)


def lims(*arrs, pad=0.12):
    """Common axis range covering every finite point (and 0), with a margin."""
    v = np.concatenate([np.asarray(a, float).ravel() for a in arrs]); v = v[np.isfinite(v)]
    lo, hi = min(v.min(), 0.0), max(v.max(), 0.0); m = (hi - lo) * pad
    return (lo - m, hi + m)


# ---------------- Figure 1: how comparisons handle the ligand-receptor list ----------------
def fig1():
    P = pd.read_csv(T / "ledger/ft_between_papers_resolved.tsv", sep="\t", dtype=str)
    bc = pd.read_csv(T / "between_counts.tsv", sep="\t"); bc = bc[(bc.stratum == "main") & (bc.origin == "all")].set_index("input_layer")
    ab = P.fulltext_source.fillna("").str.contains("abstract", case=False)
    assert not (ab & (P.origin != "search_and_screening")).any()
    flow = pd.DataFrame([("Search records", 3806), ("Screened (title/abstract)", 1471),
                         ("From screening:\nfull text read", int(((P.origin == "search_and_screening") & ~ab).sum())),
                         ("From screening:\nabstract only", int(((P.origin == "search_and_screening") & ab).sum())),
                         ("From the component papers\n(cross-check): full text read", int((P.origin != "search_and_screening").sum())),
                         ("Eligible", int((P.eligible_between == "yes").sum())),
                         ("Peer-reviewed, published\nversion read in full", int((P.stratum == "main").sum()))], columns=["stage", "n"])
    bc["panels_partial_or_superset"] = bc.panels_partial_some_native + bc.panels_one_side_superset
    order = ["unknown", "gene_restriction_only", "H_pre", "N_native", "mixed_H_and_P", "partial_or_superset", "shared_some_rest_unknown", "N_and_H_side_by_side", "P_post"]
    lab = {"N_native": "Native lists", "partial_some_native": "Partly shared", "H_pre": "Shared list before running",
           "P_post": "Restricted to common\nset afterwards", "mixed_H_and_P": "Mixed within panel",
           "N_and_H_side_by_side": "Native and shared\nside by side", "unknown": "Not stated in the\nmaterial checked",
           "gene_restriction_only": "Genes restricted;\npair list not stated", "partial_or_superset": "Partly shared",
           "shared_some_rest_unknown": "Shared for some methods;\nothers not stated"}
    nm = {"not_stated": "Stated in no panel", "shared_pre_all": "Shared before running,\nall panels", "shared_pre_stated": "Shared before running;\nother panels not stated",
          "shared_post_or_mixed": "Shared, with restriction\nafter running or mixed", "native_or_partial": "Native, or shared for\nsome methods only",
          "native_and_shared_panels": "Native and shared,\nin different panels", "side_by_side": "Native and shared,\nsame comparison"}
    LY = [("scRNA", "single-cell input", C["blue"]), ("spatial", "spatial input", C["orange"])]
    pc = pd.DataFrame({ly: [int(bc.loc[ly, f"panels_{k}"]) for k in order] for ly, *_ in LY}, index=[lab[k].replace("\n", " ") for k in order])
    pl = pd.DataFrame({ly: [int(bc.loc[ly, f"papers_{k}"]) for k in nm] for ly, *_ in LY}, index=[v.replace("\n", " ") for v in nm.values()])
    src(flow.assign(stage=flow.stage.str.replace("\n", " ")), "fig1_a", index=False); src(pc.rename_axis("handling"), "fig1_b"); src(pl.rename_axis("paper_class"), "fig1_c")
    fig, ax = plt.subplots(1, 3, figsize=(W, 92 * MM), layout="constrained", gridspec_kw={"width_ratios": [0.9, 1.15, 1.15]})
    a = ax[0]; y = np.arange(len(flow))[::-1]
    a.barh(y, flow.n, color=C["sky"], height=0.6); a.set_xscale("log"); a.set_yticks(y, flow.stage)
    for yi, v in zip(y, flow.n): a.text(v * 1.1, yi, f"{v:,}", va="center")
    a.set_xlim(5, 3e4); a.set_xlabel("records (log scale)"); a.set_title("Papers comparing\nmethods"); label(a, "a", dx=-1.25)
    for a, tab, keys, names, ttl, xl, dx in [(ax[1], pc, order, lab, "Handling of the list,\nper panel", "comparison panels", -1.0), (ax[2], pl, list(nm), nm, "Per paper", "papers", -1.05)]:
        y = np.arange(len(keys))[::-1]
        for i, (ly, lname, col) in enumerate(LY):
            n_ = int(bc.loc[ly, "n_panels" if a is ax[1] else "n_papers"])
            a.barh(y + 0.19 - 0.38 * i, tab[ly].values, height=0.36, color=col, label=f"{lname}: {n_}", edgecolor="white", linewidth=0.5)
            for yi, v in zip(y + 0.19 - 0.38 * i, tab[ly].values): a.text(v + tab.values.max() * 0.02, yi, str(v), va="center", fontsize=5.8)
        a.set_yticks(y, [names[k] for k in keys]); a.set_xlim(0, 1.2 * tab.values.max()); a.set_xlabel(xl); a.set_title(ttl); label(a, "b" if a is ax[1] else "c", dx=dx)
    h_, l_ = ax[1].get_legend_handles_labels(); h2, l2 = ax[2].get_legend_handles_labels()
    fig.legend(h_ + h2, [f"{x} panels" for x in l_] + [f"{x} papers" for x in l2], loc="outside lower center", ncol=4, fontsize=5.8, title="Inference input of the compared methods (main analysis); a paper is counted in each layer in which it has a panel", title_fontsize=5.8)
    save(fig, 1)


# ---------------- Figure 2: reruns and reaggregation ----------------
def fig2():
    liu = pd.read_csv(T / "liu2022_A3_des_reagg.tsv", sep="\t"); cc = pd.read_csv(T / "cellcall_tableS3_reagg.tsv", sep="\t")
    rep = pd.concat([pd.DataFrame({"case": "Distance enrichment, 16 tools (Liu et al.)", "reported": liu.des_released, "recomputed": liu.des_reagg}),
                     pd.DataFrame({"case": "Literature support rate, 5 tools (CellCall)", "reported": cc.reported_rate_pct / 100, "recomputed": cc.support_rate_pct / 100})])
    cr = pd.read_csv(T / "pilot_db_cross.tsv", sep="\t")
    src(rep, "fig2_a", index=False); src(cr, "fig2_b", index=False)
    sd = pd.read_csv(T / "r185_sctensor2019_rerun.tsv", sep="\t"); sd = sd[sd.ranks == "2,3,4"]; assert len(sd) == 20
    smin, smed, smax = int(sd.n_lr_union.min()), float(sd.n_lr_union.median()), int(sd.n_lr_union.max()); n_all14 = int((sd.n_tableS2_in_union == 14).sum())
    rows = [("SingleCellSignalR: measurable", 3), ("scTensor: measurable", 84), ("SingleCellSignalR: selected", 2),
            ("scTensor: selected (20 seeds)", smed), ("SingleCellSignalR: published", 2), ("scTensor: published", 14)]
    fc = pd.DataFrame(rows, columns=["stage", "n_pairs"]); fc["min"] = fc.n_pairs; fc["max"] = fc.n_pairs
    fc.loc[3, ["min", "max"]] = [smin, smax]; fc["note"] = ""; fc.loc[3, "note"] = f"median over 20 seeds; all 14 published pairs selected in {n_all14} of 20 seeds"
    src(fc, "fig2_c", index=False)
    fig, ax = plt.subplots(1, 3, figsize=(W, 64 * MM), layout="constrained", gridspec_kw={"width_ratios": [1, 1, 1.25]})
    a = ax[0]
    for (cs, g), col, mk in zip(rep.groupby("case", sort=False), [C["blue"], C["orange"]], ["o", "s"]):
        a.scatter(g.reported, g.recomputed, s=16, color=col, marker=mk, label=cs, edgecolor="white", linewidth=0.5, zorder=3)
    lo, hi = lims(rep.reported, rep.recomputed, pad=0.06); a.plot([lo, hi], [lo, hi], color=C["grey"], lw=0.6, ls="--"); a.set_xlim(lo, hi); a.set_ylim(lo, hi)
    a.set_xlabel("published value"); a.set_ylabel("recomputed from released data"); a.set_title("Recomputed tables")
    a.legend(loc="upper left", fontsize=5.5, handletextpad=0.2, labels=["Distance enrichment,\n16 tools (Liu et al.)", "Literature support,\n5 tools (CellCall)"]); label(a, "a", dx=-0.3)
    a = ax[1]; pn = ["liu999", "common_h", "union", "union_h"]; x = np.arange(4); g = cr[cr.list_a == "full"].set_index("panel").loc[pn]
    a.bar(x - 0.18, g.N_gap, 0.34, color=C["blue"], label="each method's own list")
    a.bar(x + 0.18, g.H_gap, 0.34, color=C["orange"], hatch="////", edgecolor="white", label="shared list (569 pairs)")
    a.axhline(0, color=C["black"], lw=0.6); a.set_xticks(x, ["original\npanel\n(999)", "original,\nrestricted\n(153)", "full\npanel\n(2,099)", "full,\nrestricted\n(211)"], fontsize=5.2)
    a.set_ylabel("CellChat − SingleCellSignalR\n(distance enrichment score)"); a.set_title("Two-method difference")
    a.legend(loc="upper right", fontsize=5.8); a.set_ylim(*lims(g.N_gap, g.H_gap, [0.42], pad=0.05)); label(a, "b", dx=-0.42)
    a = ax[2]; y = np.arange(len(rows))[::-1]
    a.barh(y, [r[1] for r in rows], color=[C["blue"] if "Signal" in r[0] else C["orange"] for r in rows], height=0.6)
    a.errorbar([smed], [y[3]], xerr=[[smed - smin], [smax - smed]], color=C["black"], lw=0.8, capsize=2)
    for i, (yi, r) in enumerate(zip(y, rows)): a.text((smax if i == 3 else r[1]) + 1.5, yi, f"{smin}–{smax}" if i == 3 else str(r[1]), va="center")
    a.set_yticks(y, [r[0] for r in rows]); a.set_xlabel("ligand–receptor pairs"); a.set_xlim(0, 125)
    a.set_title("Pairs behind published lists")
    a.text(0.99, 0.02, "measurable by both: 2\nchance of ≥1 shared pair\nwhen 2 and 14 pairs are\ndrawn at random\n(simulation): 0.22", transform=a.transAxes, ha="right", va="bottom", fontsize=6, color=C["grey"])
    label(a, "c", dx=-0.9)
    save(fig, 2)


# ---------------- Figure 3: the testis literature benchmark ----------------
def fig3():
    t = pd.read_csv(T / "tx1_auc_primary.tsv", sep="\t")
    g = t[(t.score_col == "lrscore") & (t.tf_term == "none") & (t.eval_set == "orig") & (t.resource != "common_H")]
    w = g.pivot(index="resource", columns="supplemented", values="auc").rename(columns={False: "as_distributed", True: "evaluated_pairs_added"})
    L = pd.read_csv(T / "leakage_ledger.tsv", sep="\t")
    src(L, "fig3_a", index=False); src(w, "fig3_b")
    fig, ax = plt.subplots(1, 2, figsize=(W, 62 * MM), layout="constrained", gridspec_kw={"width_ratios": [1.9, 1]})
    a = ax[0]; papers = [("CellCall2021", "CellCall (2021)"), ("DeepCCI2023", "DeepCCI (2023)"), ("TFActProfiler2026", "TFActProfiler (2026)")]
    routes = [("A", "labels\nreused for\ntraining"), ("B", "labels and\ninputs from\none source"), ("C", "evaluated\npairs chosen\nfrom outputs"),
              ("D_listed", "evaluated\npairs already\nin the list"), ("D_common", "one list\ngiven to\nall methods"), ("D_added", "evaluated\npairs added\nto lists")]
    NR = len(routes)
    col = {"confirmed": C["verm"], "unresolved": C["lgrey"], "ruled_out": C["green"]}
    FACT = {"D_listed", "D_common"}   # facts about the lists that are not themselves an addition of evaluated pairs
    for i, (p, _) in enumerate(papers):
        for j, (r, _) in enumerate(routes):
            s = L[(L.paper_id == p) & (L.exposure_route == r)].status; st = s.iloc[0] if len(s) else "not_assessed"
            a.add_patch(plt.Rectangle((j, 2 - i), 0.94, 0.9, facecolor=(C["blue"] if (r in FACT and st == "confirmed") else col.get(st, "white")), edgecolor=C["lgrey"], lw=0.5))
            a.text(j + 0.47, 2 - i + 0.45, st.replace("_", " "), ha="center", va="center", fontsize=5.6, color="white" if st == "confirmed" else C["black"])
    a.set_xlim(0, NR); a.set_ylim(0, 3); a.set_xticks(np.arange(NR) + 0.47, [r[1] for r in routes], fontsize=5.8); a.xaxis.tick_top()
    a.set_yticks(np.arange(3) + 0.45, [p[1] for p in papers][::-1]); a.tick_params(length=0)
    [a.spines[s].set_visible(False) for s in ("left", "bottom")]
    a.set_title("Could the evidence depend on the methods' inputs?", pad=34); label(a, "a", dx=-0.3, dy=1.28)
    a = ax[1]
    for _, r in w.iterrows():
        a.plot([0, 1], [r.as_distributed, r.evaluated_pairs_added], color=C["blue"], lw=0.7, alpha=0.8, marker="o", ms=3, mec="white", mew=0.4)
    a.axhline(0.5, color=C["grey"], lw=0.6, ls=":")
    a.set_xticks([0, 1], ["list as\ndistributed", "evaluated pairs\nadded"]); a.set_xlim(-0.3, 1.3)
    a.set_ylabel("AUROC (no transcription-factor term)"); a.set_title("Adding the evaluated\npairs (13 lists)"); label(a, "b", dx=-0.3)
    save(fig, 3)


# ---------------- Figure 4: evidence for component claims ----------------
AZ = {"A": "Scoring of LR expression", "B": "Group summary of expression", "C": "Multimer and cofactor handling", "D": "Cell-type specificity",
      "E": "Null model, test or speed-up", "F": "Extension of the LR list", "G": "Prediction of new LR pairs", "H": "Proximity or contact only",
      "I": "Spatial restriction of candidates", "J": "Distance weight or co-expression", "K": "Neighbourhood composition",
      "L": "Transport, diffusion or competition", "M": "Deconvolution or mixing", "N": "Receptor-to-TF path", "O": "Target genes or response",
      "P": "Feedback or relay", "Q": "Single cells or subpopulations", "R": "Tensor or many-to-many", "S": "Network or hierarchy",
      "T": "Graph or deep-learning model", "U": "Differences between conditions", "V": "Time or pseudotime", "W": "Direction or causal constraint",
      "X": "Multimodal inputs or histology", "Y": "Special molecules or species", "Z": "Consensus or integration"}


def fig4():
    r = pd.read_csv(T / "ablation_rates.tsv", sep="\t")
    c = r[r.subset.str.startswith("code ")].copy(); c["code"] = c.subset.str[-1]; c["category"] = c.code.map(AZ)
    c["direct_share"] = c.D1 / c.K; c = c.sort_values("direct_share")
    tot = r[r.subset.str.startswith("claims: main")].iloc[0]
    src(c.drop(columns=["code"]), "fig4_a", index=False); src(tot.to_frame().T, "fig4_b", index=False)
    fig, ax = plt.subplots(1, 2, figsize=(W, 112 * MM), layout="constrained", gridspec_kw={"width_ratios": [1.5, 1]})
    a = ax[0]; y = np.arange(len(c)); left = np.zeros(len(c))
    for k, col, hatch, lab in [("D1", C["blue"], None, "switched off, all else fixed"), ("P", C["orange"], "////", "confounded comparison"), ("N", C["lgrey"], None, "no comparison found")]:
        v = (c[k] / c.K).values; a.barh(y, v, left=left, color=col, hatch=hatch, height=0.72, label=lab, edgecolor="white", linewidth=0.5); left += v
    for yi, kk in zip(y, c.K): a.text(1.01, yi, str(kk), va="center", fontsize=6, color=C["grey"])
    a.text(1.01, len(c) - 0.2, "claims", fontsize=6, color=C["grey"])
    a.set_yticks(y, c.category); a.set_xlim(0, 1.1); a.set_xlabel("share of judgeable claims")
    a.legend(loc="upper center", bbox_to_anchor=(0.3, -0.1), ncol=3); a.set_title("By kind of component"); label(a, "a", dx=-0.55, dy=1.0)
    a = ax[1]
    m = [("Switched off,\nall else fixed", tot.direct, (tot.direct_lo, tot.direct_hi)), ("... and outcome matches\nthe claimed benefit", tot.direct_with_matching_endpoint, None),
         ("... and evidence independent\nof the inputs", tot.direct_with_independent_truth, None), ("Confounded or none", tot.nonseparable, None), ("No comparison found", tot.none_found, None)]
    yy = np.arange(len(m))[::-1]
    for yi, (lab, v, b) in zip(yy, m):
        a.barh(yi, v, color=C["blue"] if yi >= 2 else C["lgrey"], height=0.6)
        if b: a.hlines(yi, b[0], b[1], color=C["black"], lw=1)
        a.text(max(v, b[1] if b else 0) + 0.02, yi, f"{v:.2f}", va="center")
    a.set_yticks(yy, [x[0] for x in m]); a.set_xlim(0, 1); a.set_xlabel(f"share of {int(tot.K):,}\njudgeable claims")
    a.set_title("All claims"); label(a, "b", dx=-0.75, dy=1.0)
    save(fig, 4)


# ---------------- Figure 5: component gains under native and shared lists ----------------
def fig5():
    pf = pd.read_csv(T / "pilot_db_feature.tsv", sep="\t")
    pname = {"liu999": "original panel (999)", "union": "full panel (2,099)", "union_h": "full panel, shared pairs (211)", "common_h": "original panel,\nshared pairs (153)"}
    pts = pd.DataFrame({"panel": pf.panel.map(pname).fillna(pf.panel), "gain_own_list": pf.dN, "gain_shared_list": pf.dH})
    d = pd.read_csv(T / "tx1_db_feature_primary.tsv", sep="\t"); d = d[(d.score_col == "lrscore") & (d.tf_net == "TFActProfiler")].copy()
    lab = {(True, "orig"): "added; as in released code", (True, "fixed_path"): "added; fixed set with TF path", (True, "fixed159"): "added; 159 labelled pairs",
           (False, "orig"): "not added; as in released code", (False, "fixed_path"): "not added; fixed set with TF path", (False, "fixed159"): "not added; 159 labelled pairs"}
    d["condition"] = [lab[(str(s) == "True", e)] for s, e in zip(d.supplemented, d.eval_set)]
    d = d.sort_values(["supplemented", "eval_set"])
    src(pts, "fig5_a", index=False); src(d[["condition", "dN_median", "dN_min", "dN_max"]], "fig5_b", index=False)
    fig, ax = plt.subplots(1, 2, figsize=(W, 66 * MM), layout="constrained", gridspec_kw={"width_ratios": [1, 1.25]})
    a = ax[0]; a.scatter(pts.gain_own_list, pts.gain_shared_list, s=22, color=C["blue"], edgecolor="white", zorder=3)
    for _, r in pts.iterrows():
        left = r.gain_own_list > 0.15
        a.annotate(r.panel.replace(", shared", ",\nshared") if left else r.panel, (r.gain_own_list, r.gain_shared_list), xytext=(5, -5) if left else (3, 3),
                   textcoords="offset points", fontsize=6, ha="right" if left else "left", va="top" if left else "baseline", bbox=dict(fc="white", ec="none", pad=0.6) if left else None, zorder=4)
    lim = lims(pts.gain_own_list, pts.gain_shared_list); a.plot(lim, lim, ls="--", color=C["grey"], lw=0.6); a.axhline(0, color=C["lgrey"], lw=0.6); a.axvline(0, color=C["lgrey"], lw=0.6)
    a.set_xlim(lim); a.set_ylim(lim); a.set_xlabel("gain with each method's own list"); a.set_ylabel("gain with the shared list")
    a.set_title("CellChat: trimean vs mean"); label(a, "a", dx=-0.3)
    a = ax[1]; y = np.arange(len(d))
    a.hlines(y, d.dN_min, d.dN_max, color=C["blue"], lw=1.5, alpha=0.5); a.scatter(d.dN_median, y, color=C["blue"], s=18, zorder=3, edgecolor="white")
    a.axvline(0, color=C["black"], lw=0.6); a.axvspan(-0.02, 0.02, color=C["lgrey"], alpha=0.5, lw=0)
    a.set_yticks(y, d.condition); a.set_xlabel("gain in AUROC from the\ntranscription-factor term\n(dot: median of 13 lists; bar: range)")
    a.set_title("Transcription-factor term"); a.set_ylabel("evaluated pairs in lists; evaluation set"); label(a, "b", dx=-1.1)
    save(fig, 5)


# ---------------- Figure 6: three components against matched controls ----------------
def fig6():
    sp = pd.read_csv(T / "sp1_spatial.tsv", sep="\t").groupby(["task", "condition"]).value.mean().reset_index()
    mx = pd.read_csv(T / "mx1_multimer.tsv", sep="\t"); mx = mx[mx.variant.isin(["OFF", "ON_min"]) & (mx.thr == 0.10)]
    ctl = pd.read_csv(T / "mx1_matched_control.tsv", sep="\t"); ctl = ctl[ctl.thr == 0.10]
    rows = []
    for nm, suf in [("main", ""), ("≥50 cells (post hoc)", "_S1"), ("generic response removed (post hoc)", "_S2")]:
        q = pd.read_csv(T / f"cx1_concordance{suf}.tsv", sep="\t"); q = q[(q.status == "ok") & (q.scope == "native")]
        for (res, rule), g in q.groupby(["resource", "rule"]): rows.append(dict(analysis=nm, resource=RES.get(res, res), rule=rule, mean=g.concordance.mean(), n=len(g)))
    cx = pd.DataFrame(rows)
    src(sp, "fig6_a", index=False); src(pd.concat([mx.assign(kind="rule"), ctl.assign(kind="random_thinning_control")]), "fig6_b", index=False); src(cx, "fig6_c", index=False)
    fig, ax = plt.subplots(1, 3, figsize=(W, 72 * MM), layout="constrained", gridspec_kw={"width_ratios": [1.15, 0.9, 1.1]})
    a = ax[0]; tasks = ["celltype_pair", "pair_x_LR", "within_pair_LR_rank"]
    conds = [("base", "cell-type frequency", C["lgrey"], None), ("LR", "LR expression", C["blue"], None), ("prox", "distance only", C["orange"], "////"),
             ("LR_prox", "LR × distance", C["green"], None), ("local", "local co-expression", C["purple"], "...")]
    x = np.arange(3); w = 0.16
    for i, (cn, ln, col, h) in enumerate(conds):
        v = [sp[(sp.task == t) & (sp.condition == cn)].value.iloc[0] for t in tasks]
        a.bar(x + (i - 2) * w, v, w * 0.92, color=col, hatch=h, edgecolor="white", linewidth=0.3, label=ln)
    a.axhline(0, color=C["black"], lw=0.6); a.axhline(0.5, color=C["grey"], lw=0.6, ls=":")
    a.set_xticks(x, ["cell-type pairs\n(Spearman)", "pair × LR\n(AUROC)", "LR order within\npair (AUROC)"])
    a.set_title("Spatial proximity (one section)"); a.legend(fontsize=6, ncol=2, loc="upper center", bbox_to_anchor=(0.5, -0.2)); label(a, "a", dx=-0.2)
    a = ax[1]; Ks = [50, 100, 250]; x = np.arange(3)
    off = [mx[(mx.K == k) & (mx.variant == "OFF")].des.iloc[0] for k in Ks]; on = [mx[(mx.K == k) & (mx.variant == "ON_min")].des.iloc[0] for k in Ks]
    a.bar(x - 0.22, off, 0.2, color=C["blue"], label="any subunit")
    a.bar(x, on, 0.2, color=C["orange"], hatch="////", edgecolor="white", linewidth=0.3, label="all subunits")
    for i, k in enumerate(Ks):
        g = ctl[ctl.K == k].des; a.vlines(x[i] + 0.22, g.min(), g.max(), color=C["black"], lw=1); a.scatter([x[i] + 0.22], [g.mean()], color=C["black"], s=10, zorder=3)
    a.scatter([], [], color=C["black"], s=10, label="random removal\n(mean, range; 20 seeds)")
    a.axhline(0, color=C["black"], lw=0.6); a.set_xticks(x, [f"top {k}" for k in Ks]); a.set_ylabel("distance enrichment score")
    a.set_title("Multimer rule"); a.legend(fontsize=6, ncol=1, loc="upper center", bbox_to_anchor=(0.5, -0.12)); label(a, "b", dx=-0.32)
    a = ax[2]; res = ["CellChatDB", "CellPhoneDB", "LIANA consensus", "SingleCellSignalR"]; an = list(dict.fromkeys(cx.analysis))
    x = np.arange(len(res)); w = 0.8 / 6; k = 0
    for ai, nm in enumerate(an):
        for rule, col, h in [("OFF", C["blue"], None), ("ON", C["orange"], "////")]:
            v = [cx[(cx.analysis == nm) & (cx.resource == r_) & (cx.rule == rule)]["mean"] for r_ in res]
            v = [s.iloc[0] if len(s) else np.nan for s in v]
            a.bar(x - 0.4 + w * (k + 0.5), v, w * 0.9, color=col, hatch=h, edgecolor="white", linewidth=0.3, alpha=[1, 0.7, 0.45][ai],
                  label=f"{'any' if rule == 'OFF' else 'all'} subunits; {nm.replace(' (post hoc)', '*')}"); k += 1
    a.axhline(0.5, color=C["grey"], lw=0.6, ls=":"); a.set_ylim(0.45, 0.58)
    a.set_xticks(x, ["CellChat\nDB", "CellPhone\nDB", "LIANA\nconsens.", "SingleCell\nSignalR"]); a.set_ylabel("cell types ordered correctly\n(mean over cytokines)")
    a.set_title("Receptor vs cytokine response"); a.legend(fontsize=5.5, ncol=1, loc="upper center", bbox_to_anchor=(0.5, -0.2)); label(a, "c", dx=-0.3)
    save(fig, 6)


# ---------------- Figure 7: what the benchmarks reward ----------------
def fig7():
    from scipy.stats import spearmanr
    cov = pd.read_csv(T / "tx1_resource_coverage_key.tsv", sep="\t").set_index("resource")
    t = pd.read_csv(T / "tx1_auc_primary.tsv", sep="\t"); t = t[(t.score_col == "lrscore") & (t.resource != "common_H") & (t.tf_term == "none")]
    ES = [("orig", "as in released code (467–3,284 pairs per list)", C["blue"], "o"),
          ("fixed159", "fixed: 159 labelled pairs", C["orange"], "s"), ("fixed_path", "fixed: 101 pairs with a TF path", C["green"], "D")]
    rows, stats = [], []
    for es, _, _, _ in ES:
        nat = t[(t.eval_set == es) & ~t.supplemented].set_index("resource").auc; sup = t[(t.eval_set == es) & t.supplemented].set_index("resource").auc
        d = cov.join(nat.rename("auc_as_distributed")).join(sup.rename("auc_pairs_added")).reset_index()
        d["abs_change_vs_cellcall"] = (d.auc_as_distributed - d.set_index("resource").loc["cellcall", "auc_as_distributed"]).abs()
        d["eval_set"] = es; rows.append(d)
        o = d[d.resource != "cellcall"]
        stats.append(dict(eval_set=es, median_as_distributed=d.auc_as_distributed.median(), median_pairs_added=d.auc_pairs_added.median(),
                          spearman_coverage_auc=spearmanr(d.labelled_coverage, d.auc_as_distributed).statistic,
                          spearman_distance_change=spearmanr(o.jaccard_distance_to_cellcall, o.abs_change_vs_cellcall).statistic,
                          n_lists_coverage=len(d), n_lists_distance=len(o)))
    a_df = pd.concat(rows, ignore_index=True); st = pd.DataFrame(stats).set_index("eval_set")
    pf = pd.read_csv(T / "pilot_db_feature.tsv", sep="\t")
    tf = pd.read_csv(T / "tx1_db_feature_primary.tsv", sep="\t"); tf = tf[(tf.score_col == "lrscore") & (tf.tf_net == "TFActProfiler")]
    cx = pd.read_csv(T / "cx1_concordance.tsv", sep="\t"); cx = cx[cx.status == "ok"]
    w = cx.pivot_table(index=["scope", "resource"], columns="rule", values="concordance", aggfunc="mean"); w["d"] = w.ON - w.OFF
    dH_cx = w.loc["common", "d"].mean()   # 0 by construction: the 25 cytokines in the shared scope have no multi-subunit receptor
    c_rows = [dict(component="CellChat trimean", case=r.panel, gain_own=r.dN, gain_shared=r.dH) for r in pf.itertuples()]
    c_rows += [dict(component="transcription-factor term", case=f"{'added' if s_ else 'not added'} / {e}", gain_own=r.dN_median, gain_shared=r.dH) for r, s_, e in zip(tf.itertuples(), tf.supplemented, tf.eval_set)]
    c_rows += [dict(component="multimer rule (cytokine)", case=RES.get(res, res), gain_own=w.loc[("native", res), "d"], gain_shared=dH_cx) for res in w.loc["native"].index]
    c_df = pd.DataFrame(c_rows)
    c_df = c_df[c_df.gain_shared.notna()].reset_index(drop=True)   # released-code set, pairs not added: the 10-pair list leaves one class only
    # Which cases estimate the effect of the component with the evaluation set held fixed?
    c_df["comparison"] = "evaluation set fixed"
    tfm = c_df.component == "transcription-factor term"
    c_df.loc[tfm & c_df.case.str.startswith("not added"), "comparison"] = "shared list of 10 pairs"
    c_df.loc[tfm & c_df.case.str.startswith("added"), "comparison"] = "lists identical after the addition (fixed set)"
    c_df.loc[tfm & c_df.case.str.endswith("/ orig"), "comparison"] = c_df.loc[tfm & c_df.case.str.endswith("/ orig"), "comparison"] + "; evaluation set changes with the term"
    c_df.loc[tfm & (c_df.case == "added / orig"), "comparison"] = "gains differ after the addition; evaluation set changes with the term"
    c_df.loc[c_df.component == "multimer rule (cytokine)", "comparison"] = "shared-list gain zero by construction"
    src(a_df, "fig7_ab", index=False); src(st.reset_index(), "fig7_ab_stats", index=False); src(c_df, "fig7_c", index=False)
    fig, ax = plt.subplots(1, 3, figsize=(W, 78 * MM), layout="constrained")
    a = ax[0]; hs = []
    for es, lab, col, mk in ES:
        d = a_df[a_df.eval_set == es]
        hs.append(a.scatter(d.labelled_coverage, d.auc_as_distributed, color=col, marker=mk, s=16, edgecolor="white", zorder=3,
                  label=f"{lab}: ρ = {st.loc[es, 'spearman_coverage_auc']:.2f} (a), {st.loc[es, 'spearman_distance_change']:.2f} (b)"))
        a.scatter([1.04 + 0.025 * [e for e, *_ in ES].index(es)] * len(d), d.auc_pairs_added, facecolor="none", edgecolor=col, marker=mk, s=14, lw=0.7, zorder=3)
    a.axhline(0.5, color=C["grey"], lw=0.6, ls=":"); a.axvline(1.0, color=C["lgrey"], lw=0.5)
    a.text(1.065, 0.31, "pairs\nadded", ha="center", fontsize=6, color=C["grey"])
    a.set_xlim(0.1, 1.12); a.set_ylim(0.15, 0.88)
    a.set_xlabel("fraction of the 159 labelled pairs in the list"); a.set_ylabel("AUROC (no transcription-factor term)"); a.set_title("Coverage and\nperformance")
    label(a, "a", dx=-0.28)
    fig.legend(handles=hs, loc="outside lower left", ncol=1, fontsize=5.8,
               title="Evaluated pairs (filled: list as distributed; open: evaluated pairs added to every list); Spearman ρ, single dataset", title_fontsize=5.8, alignment="left")
    a = ax[1]
    for es, lab, col, mk in ES:
        d = a_df[(a_df.eval_set == es) & (a_df.resource != "cellcall")]
        a.scatter(d.jaccard_distance_to_cellcall, d.abs_change_vs_cellcall, color=col, marker=mk, s=16, edgecolor="white", zorder=3)
    a.set_xlabel("fraction of pairs not shared with CellCall's list"); a.set_ylabel("|AUROC − AUROC with CellCall's list|")
    a.set_title("Distance between lists\n(12 lists; CellCall's own excluded)"); label(a, "b", dx=-0.3)
    a = ax[2]
    for g_, col, mk in [("CellChat trimean", C["blue"], "o"), ("transcription-factor term", C["orange"], "s"), ("multimer rule (cytokine)", C["green"], "D")]:
        m_ = (c_df.component == g_) & (c_df.comparison == "evaluation set fixed"); o_ = (c_df.component == g_) & ~m_.reindex(c_df.index) & (c_df.component == g_)
        if m_.any(): a.scatter(c_df.gain_own[m_], c_df.gain_shared[m_], color=col, marker=mk, s=18, edgecolor="white", zorder=3, label=g_)
        if o_.any(): a.scatter(c_df.gain_own[o_], c_df.gain_shared[o_], facecolor="none", edgecolor=col, marker=mk, s=16, lw=0.8, zorder=3,
                               label=("transcription-factor term (shared-list\ngain not interpretable)" if g_.startswith("transcription") else "multimer rule (zero by construction)"))
    lim = lims(c_df.gain_own, c_df.gain_shared); a.plot(lim, lim, ls="--", color=C["grey"], lw=0.6); a.axhline(0, color=C["lgrey"], lw=0.6); a.axvline(0, color=C["lgrey"], lw=0.6)
    a.set_xlim(lim); a.set_ylim(lim); a.set_xlabel("gain with each method's own list"); a.set_ylabel("gain with a shared list")
    a.set_title("Component gains,\nall cases"); a.legend(loc="upper center", bbox_to_anchor=(0.5, -0.24), fontsize=5.3, ncol=1, title="filled: both gains on a fixed evaluation set", title_fontsize=5.3); label(a, "c", dx=-0.3)
    save(fig, 7)


# ---------------- Figure 8: evaluation labels in a model input (code audit of one further comparison) ----------------
def fig8():
    """Reruns of the released code only (fourth check). Lines join runs with the same seed; values from other sources
    (published table, released result files) are drawn in a separate panel and are not joined to the reruns."""
    ab = pd.read_csv(T / "grail_ablation_arms.tsv", sep="\t"); ab = ab[ab.epoch_kind == "selected_by_released_rule"]
    A = [("released_spatial_only", "one type\n(article's\ncontrol)"), ("released_dual_edges", "two types:\nlabel (as\nreleased)"),
         ("retrain_zero_input", "two types:\nall zero"), ("retrain_shuffled_input", "two types:\npermuted")]
    a_df = ab[ab.arm.isin([k for k, _ in A])][["arm", "seed", "n_edge_types", "n_params", "validation_section", "n_eval_edges", "positive_rate", "auroc_input_as_run"]].rename(columns={"auroc_input_as_run": "auroc"})
    a_df["source"] = "rerun of the released ablation script (30 epochs)"
    bm = pd.read_csv(T / "grail_benchmark_rerun_all_methods.tsv", sep="\t"); bm = bm[bm["mode"].isin(["asis", "zeros"])]
    B = [("asis", "grail_heart", "proposed:\nlabel (as\nreleased)"), ("zeros", "grail_heart", "proposed:\nall zero"),
         ("asis", "mlp", "MLP"), ("asis", "graphsage", "Graph-\nSAGE"), ("asis", "single_task_gat", "single-\ntask GAT"), ("asis", "gcn", "GCN")]
    b_df = pd.concat([bm[(bm["mode"] == m) & (bm.method == me)] for m, me, _ in B])[["mode", "method", "seed", "test_section", "n_eval_edges", "positive_rate", "lr_auroc"]].rename(columns={"lr_auroc": "auroc"})
    b_df["source"] = "rerun of the released benchmark script (30 epochs)"
    rr = pd.read_csv(T / "grail_reported_vs_released.tsv", sep="\t")
    c_df = pd.DataFrame([dict(value=0.9425, label="published table,\nproposed method", source="article (reported)"),
                         dict(value=0.942547, label="released final-\nmodel test file", source="released file"),
                         dict(value=0.976531, label="released benchmark\nfile, proposed method", source="released file")])
    assert abs(rr.select_dtypes("number").sub(0.942547).abs().min().min()) < 1e-5 and abs(rr.select_dtypes("number").sub(0.976531).abs().min().min()) < 1e-5
    src(a_df, "fig8_a", index=False); src(b_df, "fig8_b", index=False); src(c_df.assign(label=c_df.label.str.replace("\n", " ")), "fig8_c", index=False)
    fig, ax = plt.subplots(1, 3, figsize=(W, 82 * MM), layout="constrained", gridspec_kw={"width_ratios": [1.0, 1.45, 0.7]}, sharey=True)
    a = ax[0]; w = a_df.pivot(index="seed", columns="arm", values="auroc")[[k for k, _ in A]]
    for sd, r in w.iterrows():
        a.plot([1, 2, 3], r.values[1:], color=C["lgrey"], lw=0.6, zorder=1)          # the three two-type arms of one seed
    for i, (k, _) in enumerate(A):
        a.scatter([i] * len(w), w[k], color=[C["grey"], C["verm"], C["blue"], C["sky"]][i], marker="osDv"[i], s=14, edgecolor="white", linewidth=0.4, zorder=3)
        a.hlines(w[k].mean(), i - 0.28, i + 0.28, color=C["black"], lw=1.0, zorder=4)
    a.axvline(0.5, color=C["lgrey"], lw=0.5, ls=":"); a.axhline(0.5, color=C["grey"], lw=0.6, ls=":")
    a.set_xticks(range(4), [l for _, l in A], fontsize=5.6); a.set_ylabel("AUROC on the per-edge labels"); a.set_ylim(0.42, 1.01)
    a.set_title("Ablation script: validation\nsection LV, 8 seeds"); label(a, "a", dx=-0.24)
    a = ax[1]; v = b_df.assign(k=b_df["mode"] + "/" + b_df.method).pivot(index="seed", columns="k", values="auroc")[[f"{m}/{me}" for m, me, _ in B]]
    for sd, r in v.iterrows():
        a.plot([0, 1], r.values[:2], color=C["lgrey"], lw=0.6, zorder=1)             # the two arms of the proposed model, same seed
    cols = [C["verm"], C["blue"], C["grey"], C["grey"], C["grey"], C["grey"]]
    for i in range(len(B)):
        a.scatter([i] * len(v), v.iloc[:, i], color=cols[i], marker="sDoooo"[i], s=14, edgecolor="white", linewidth=0.4, zorder=3)
        a.hlines(v.iloc[:, i].mean(), i - 0.28, i + 0.28, color=C["black"], lw=1.0, zorder=4)
    a.axhline(0.5, color=C["grey"], lw=0.6, ls=":"); a.axvline(1.5, color=C["lgrey"], lw=0.5, ls=":")
    a.set_xticks(range(len(B)), [l for *_, l in B], fontsize=5.6)
    a.set_title("Benchmark script: test section RA, 4 seeds\n(comparators do not read the edge type)"); label(a, "b", dx=-0.1)
    a = ax[2]
    a.scatter(range(3), c_df.value, marker="x", color=C["black"], s=20, lw=0.8, zorder=3)
    a.axhline(0.5, color=C["grey"], lw=0.6, ls=":"); a.set_xlim(-0.6, 2.6)
    a.set_xticks(range(3), ["published\ntable", "final-\nmodel\nfile", "bench-\nmark\nfile"], fontsize=5.6)
    a.set_title("Proposed method,\nnot our runs"); label(a, "c", dx=-0.1)
    save(fig, 8)


if __name__ == "__main__":
    for f in (fig1, fig2, fig3, fig4, fig5, fig6, fig7, fig8): f()
