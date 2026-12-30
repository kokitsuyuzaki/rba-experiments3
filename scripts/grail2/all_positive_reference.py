"""Reference values for a predictor that calls every edge positive, per rebuilt section, next to the released
final-model test file. No model is run. Under the ASSUMPTION that one of the six rebuilt sections was evaluated on all its
edges, only SP is consistent with the accuracy, precision and recall of that file; the run, weights and split are not identified.
AUPRC here is the step-wise average precision of scikit-learn (the function the released code calls); for a constant score
it equals the positive rate. Usage: python -I scripts/grail2/all_positive_reference.py"""
import os
from pathlib import Path
import pandas as pd, yaml

REPO = Path(os.environ.get("RBA3_REPO", "/home/ubuntu/rba-experiments3")); DATA = Path(os.environ.get("RBA3_DATA_ROOT", "/data/rba3"))
T = REPO / "results" / "tables"


def all_positive(n_edges, n_negative):
    p = (n_edges - n_negative) / n_edges
    return dict(accuracy=p, precision=p, recall=1.0, f1=2 * p / (1 + p), auroc=0.5, auprc_average_precision=p)


def main():
    g = pd.read_csv(T / "grail_graphs.tsv", sep="\t")
    f = DATA / "runs/grail_A015/code/outputs/final_model/test_metrics.yaml"
    m = yaml.safe_load(open(f))
    rows = []
    for r in g.itertuples():
        a = all_positive(r.n_edges, r.n_edges - r.n_positive_thr0p1)
        rows.append(dict(section=r.region, n_edges=r.n_edges, n_negative=r.n_edges - r.n_positive_thr0p1, predictor="every edge called positive (reference, no model)", **a,
                         provenance="arithmetic on rebuilt edge counts (labels at threshold 0.1)"))
    rows.append(dict(section="not identified (consistent with SP only if one whole rebuilt section was evaluated)", predictor="released final-model test file",
                     accuracy=m["val_accuracy"], precision=m["val_precision"], recall=m["val_recall"], f1=m["val_f1"], auroc=m["val_auroc"],
                     auprc_average_precision=m["val_auprc"], provenance="released file outputs/final_model/test_metrics.yaml at b876f4c"))
    d = pd.DataFrame(rows); sp = d[d.section == "SP"].iloc[0]
    d["accuracy_minus_all_positive_SP"] = d.accuracy - sp.accuracy; d["f1_minus_all_positive_SP"] = d.f1 - sp.f1
    d.to_csv(T / "grail2_all_positive_reference.tsv", sep="\t", index=False)
    print(d[["section", "n_edges", "n_negative", "accuracy", "f1", "auroc", "auprc_average_precision"]].to_string())


if __name__ == "__main__":
    main()
