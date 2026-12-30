"""Rows on the GRAIL-Heart code audit for the before/after table (results/tables/grail_before_after_rows.tsv),
computed from the saved rerun tables. Usage: python -I scripts/grail/before_after_rows.py, then scripts/checks/recheck4_before_after.py"""
import os, sys
import pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from paths import TABLES as T
a = pd.read_csv(T / "grail_ablation_arms.tsv", sep="\t"); a = a[a.epoch_kind == "selected_by_released_rule"]
b = pd.read_csv(T / "grail_benchmark_arms.tsv", sep="\t"); r = pd.read_csv(T / "grail_baseline_rescoring.tsv", sep="\t").set_index(["baseline", "metric"])
mr = lambda s: f"{s.mean():.3f} ({s.min():.3f} to {s.max():.3f}; {len(s)} seeds)"
g = lambda arm: a[a.arm == arm].auroc_input_as_run
bb = lambda ti, v: b[(b.training_input.str.startswith(ti)) & (b.variant == v)].auroc
NEW = "post hoc analysis (new), rerun"; REL = "reproduction of an original analysis (released file)"
rows = [
    ("GRAIL-Heart ledger", "evaluation set of the benchmarking panel", "fixed_external", "fixed in the released script (whether the published rows were scored on the same edges is not confirmed and is recorded separately); labels are a per-edge expression rule", "ledger code corrected", "released code at one commit"),
    ("GRAIL-Heart ledger", "evaluation labels in the model input", "not recorded", "yes for the proposed model; no for the four neural baselines", "new record", "identity rate 1.0 before the forward call"),
    ("GRAIL-Heart: reported vs released", "ablation AUROC, one / two edge types", "0.586 / 0.862 (article)", "0.586148 / 0.861951 (released file)", REL, ""),
    ("GRAIL-Heart: reported vs released", "benchmark AUROC of the proposed method", "0.9425 (article)", "0.97653 (released benchmark file); 0.942547 (released final-model test file)", "comparison of a reported value with released files (run not identified)", "the published value agrees after rounding with the final-model file, not with the benchmark file; run, weights and split not identified"),
    ("GRAIL-Heart: ablation script rerun", "AUROC with edge type = label (as released)", "not computed", mr(g("released_dual_edges")), NEW, "validation section 63,688 edges"),
    ("GRAIL-Heart: ablation script rerun", "AUROC, one edge type (as released)", "not computed", mr(g("released_spatial_only")), NEW, ""),
    ("GRAIL-Heart: ablation script rerun", "AUROC, two edge types retrained with all-zero input", "not computed", mr(g("retrain_zero_input")), NEW, "blocked from training"),
    ("GRAIL-Heart: ablation script rerun", "AUROC, label-trained weights with zeros at inference", "not computed", mr(a[a.arm == "released_dual_edges"].auroc_input_zeros), NEW, "inference-only change; includes distribution shift"),
    ("GRAIL-Heart: benchmark script rerun", "AUROC of the proposed model as released", "not computed", mr(bb("edge type = label", "input_as_run")), NEW, "test section 45,568 edges, 302 negative"),
    ("GRAIL-Heart: benchmark script rerun", "AUROC of the proposed model retrained with all-zero edge type", "not computed", mr(bb("edge type all zeros", "input_as_run")), NEW, "blocked from training"),
    ("GRAIL-Heart: benchmark script rerun", "AUROC, label-trained weights with zeros at inference", "not computed", mr(bb("edge type = label", "input_zeros")), NEW, "inference-only change"),
]
for bl, short in [("cellphonedb", "CellPhoneDB-style rule"), ("cellchat", "CellChat-style rule")]:
    x = r.loc[[i for i in r.index if i[0].startswith(bl) and i[1] == "AUROC"][0]]
    rows.append(("GRAIL-Heart: rule-based comparators", f"{short}: AUROC with the first section's gene names -> the test section's own", f"{x.released_file_value:.4f} (released file)",
                 f"{x.rerun_first_sample_gene_names:.4f} -> {x.rerun_test_sample_own_gene_names:.4f}", NEW, "authors' re-implementation, not the original tool"))
d = pd.DataFrame(rows, columns=["topic", "quantity", "before", "after", "kind", "note"]); d["changed"] = True
d[["topic", "quantity", "before", "after", "changed", "kind", "note"]].to_csv(T / "grail_before_after_rows.tsv", sep="\t", index=False)
