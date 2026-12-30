"""Rerun of the released benchmark script (benchmark_comparison.py, the code path of the
comparator rows of the paper's benchmarking table) with measurements added.

mode asis      released behaviour (GRAIL-Heart receives edge type = evaluation label)
mode zeros     edge type all zeros in training and test graphs (blocked from training time on)
mode shuffled  edge type permuted within each section in training and test graphs
In every mode all methods are run in the released order with the released seed handling,
so that the random-number sequence before GRAIL-Heart training is the same.
Added measurements (no change to training):
  * GRAIL-Heart, same weights: input as run / all zeros / labels / permuted within section
  * CellPhoneDB-style and CellChat-style baselines re-scored with the test sample's own
    gene order (the released call passes the first sample's gene names)
Evaluation labels are copied once and fixed by sha256.

Run: /data/conda/envs/rba3-grail/bin/python -I scripts/grail/benchmark_arms.py MODE [SEED]
"""
import sys
import json
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sklearn.metrics import roc_auc_score, average_precision_score, f1_score, accuracy_score

sys.path.insert(0, str(Path(__file__).parent))
from grail_common import CODE, RUN, TABLES, label_sha256, identity_rate, shuffle_within_section

sys.path.insert(0, str(CODE))
sys.path.insert(0, str(CODE / 'src'))
import benchmark_comparison as BM  # noqa: E402
import yaml  # noqa: E402

DEVICE = 'cuda' if torch.cuda.is_available() else 'cpu'
OUT = RUN / 'benchmark_arms'
OUT.mkdir(parents=True, exist_ok=True)


def metrics(labels, scores):
    pred = (scores > 0.5).astype(int)
    return dict(auroc=roc_auc_score(labels, scores), auprc=average_precision_score(labels, scores),
                accuracy=accuracy_score(labels, pred), f1=f1_score(labels, pred, zero_division=0))


def main():
    mode = sys.argv[1]
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 42
    config = yaml.safe_load(open(CODE / 'configs' / 'default.yaml'))
    config['hardware']['seed'] = seed
    BM.set_seed(config['hardware']['seed'])
    train_graphs, test_graphs, lr, gene_names, n_cell_types = BM.load_data(config, CODE / 'data')
    test_region = test_graphs[0].region
    own_genes = json.load(open(RUN / 'graphs' / 'gene_names.json'))
    assert list(test_graphs[0].gene_names) == own_genes[test_region]
    assert list(gene_names) == own_genes[train_graphs[0].region]
    fixed = test_graphs[0].lr_labels.numpy().astype(np.uint8).copy()
    fixed_hash = label_sha256(fixed)
    ref = pd.read_csv(TABLES / 'grail_graphs.tsv', sep='\t').set_index('region')
    assert fixed_hash == ref.loc[test_region, 'labels_sha256_thr0p1']

    if mode != 'asis':
        for i, g in enumerate(train_graphs + test_graphs):
            lab = (g.lr_labels > 0.5).long()
            if mode == 'zeros':
                g.edge_type = torch.zeros_like(lab)
            elif mode == 'shuffled':
                g.edge_type = torch.tensor(shuffle_within_section(lab.numpy(), np.zeros(len(lab), dtype=int), 20261230 + i), dtype=torch.long)
    input_identity = identity_rate(test_graphs[0].edge_type.numpy(), fixed)

    runner = BM.BenchmarkRunner(config, OUT / f'released_outputs_{mode}_seed{seed}', DEVICE)
    extra = []
    orig_eval = runner.evaluate_method
    common = dict(mode=mode, seed=seed, train_sections='+'.join(g.region for g in train_graphs), test_section=test_region,
                  n_eval_edges=len(fixed), positive_rate=float(fixed.mean()), labels_sha256=fixed_hash)

    def evaluate_method(method_name, model, test_loader, gene_names_arg):
        m = orig_eval(method_name, model, test_loader, gene_names_arg)
        batch = next(iter(test_loader))
        assert label_sha256(batch.lr_labels.numpy()) == fixed_hash
        if method_name in ('cellphonedb', 'cellchat'):
            for tag, names in (('first_sample_gene_order_as_released', list(gene_names_arg)),
                               ('test_sample_own_gene_order', own_genes[test_region])):
                s = model.predict(batch, names)['lr_scores']
                extra.append(dict(common, method=method_name, variant=tag, **metrics(fixed, s),
                                  n_database_pairs_matched=sum((a in set(names)) and (b in set(names)) for a, b in zip(lr['ligand'], lr['receptor'])),
                                  frac_score_positive=float((s > 0).mean())))
        elif method_name == 'grail_heart':
            model.eval()
            b = batch.to(DEVICE)
            lab_in = torch.tensor(fixed, dtype=torch.long, device=DEVICE)
            variants = [('input_as_run', b.edge_type), ('input_zeros', torch.zeros_like(lab_in)), ('input_labels', lab_in)]
            for s in (1, 2, 3):
                sh = shuffle_within_section(fixed, np.zeros(len(fixed), dtype=int), s)
                variants.append((f'input_shuffled_s{s}', torch.tensor(sh, dtype=torch.long, device=DEVICE)))
            for tag, et in variants:
                bb = b.clone()
                bb.edge_type = et
                with torch.no_grad():
                    sc = torch.sigmoid(model(bb, run_inverse=False)['lr_scores']).cpu().numpy()
                extra.append(dict(common, method=method_name, variant=tag, **metrics(fixed, sc),
                                  input_identity_rate_with_labels=identity_rate(et.cpu().numpy(), fixed)))
        return m

    runner.evaluate_method = evaluate_method
    res = runner.run_benchmarks(methods=list(BM.BenchmarkRunner.METHODS.keys()), train_graphs=train_graphs,
                                test_graphs=test_graphs, lr_pairs_df=lr, gene_names=gene_names, n_cell_types=n_cell_types)
    assert label_sha256(test_graphs[0].lr_labels.numpy()) == fixed_hash
    for k, v in common.items():
        res[k] = v
    res['training_input_identity_rate_with_labels_test_section'] = input_identity
    res['provenance'] = 'rerun (released script, public data, 30 epochs as released)'
    res.to_csv(OUT / f'released_metrics_{mode}_seed{seed}.tsv', sep='\t', index=False)
    ex = pd.DataFrame(extra)
    ex['provenance'] = 'rerun (released script with added measurements)'
    ex.to_csv(OUT / f'added_measurements_{mode}_seed{seed}.tsv', sep='\t', index=False)
    print(res.to_string())
    print(ex.to_string())


if __name__ == '__main__':
    main()
