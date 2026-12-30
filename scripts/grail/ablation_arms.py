"""Rerun of the edge-type ablation of the released GRAIL-Heart code (ablation_study.py, the
code path of the paper's edge-type ablation table) plus input-side controls.

The released training/evaluation loop is used unchanged (subclass adds measurements only):
  released_spatial_only   n_edge_types=1, edge type clamped to 0 in training and validation
  released_dual_edges     n_edge_types=2, edge type = evaluation label in training and validation
  retrain_zero_input      n_edge_types=2, edge type all zeros from training time on
  retrain_shuffled_input  n_edge_types=2, edge type permuted within each section from training time on
For every epoch, the model is additionally evaluated with the same weights on (a) the input
as run, (b) edge type all zeros, (c) edge type permuted within the section. (b) and (c) on a
model trained with labels as input are inference-only changes (distribution shift), which
is a different quantity from the retrained arms.
Evaluation labels are copied once and fixed by sha256; only the input side is changed.

Run: /data/conda/envs/rba3-grail/bin/python -I scripts/grail/ablation_arms.py [seed ...]
"""
import sys
import copy
from pathlib import Path

import numpy as np
import pandas as pd
import torch

sys.path.insert(0, str(Path(__file__).parent))
from grail_common import CODE, RUN, TABLES, label_sha256, identity_rate, shuffle_within_section

sys.path.insert(0, str(CODE))
sys.path.insert(0, str(CODE / 'src'))
import ablation_study as AB  # noqa: E402
from torch_geometric.loader import DataLoader  # noqa: E402

DEVICE = 'cuda' if torch.cuda.is_available() else 'cpu'
OUT = RUN / 'ablation_arms'
OUT.mkdir(parents=True, exist_ok=True)
SHUFFLE_SEEDS = [1, 2, 3]


class AuditExperiment(AB.AblationExperiment):
    """Adds per-epoch measurements; training and model selection are the released ones."""

    def start(self, fixed_labels, fixed_hash):
        self.fixed_labels = fixed_labels
        self.fixed_hash = fixed_hash
        self.records = []

    def _score(self, model, batch, edge_type):
        b = batch.clone()
        b.edge_type = edge_type
        with torch.no_grad():
            out = model(b, run_inverse=False)
        m = AB.compute_lr_metrics_safe(out['lr_scores'].cpu(), torch.tensor(self.fixed_labels, dtype=torch.float))
        return m['auroc'], m['auprc']

    def evaluate(self, model, data_loader, model_config, active_tasks):
        metrics = super().evaluate(model, data_loader, model_config, active_tasks)
        if len(data_loader.dataset) != 1 or len(data_loader.dataset[0].lr_labels) != len(self.fixed_labels):
            return metrics                      # only the validation loader is measured
        n_types = model_config.get('n_edge_types', 2)
        model.eval()
        batch = next(iter(data_loader)).to(self.device)
        assert label_sha256(batch.lr_labels.cpu().numpy()) == self.fixed_hash
        as_run = batch.edge_type.clamp(0, n_types - 1)
        rec = dict(epoch=len(self.records), val_loss=metrics.get('val_loss'),
                   released_code_lr_auroc=metrics.get('lr_auroc'), released_code_lr_auprc=metrics.get('lr_auprc'),
                   recon_r2=metrics.get('recon_r2'),
                   input_identity_rate_with_labels=identity_rate(as_run.cpu().numpy(), self.fixed_labels))
        rec['auroc_input_as_run'], rec['auprc_input_as_run'] = self._score(model, batch, as_run)
        rec['auroc_input_zeros'], rec['auprc_input_zeros'] = self._score(model, batch, torch.zeros_like(as_run))
        if n_types > 1:
            lab_as_input = torch.tensor(self.fixed_labels, dtype=torch.long, device=as_run.device)
            rec['auroc_input_labels'], rec['auprc_input_labels'] = self._score(model, batch, lab_as_input)
            for s in SHUFFLE_SEEDS:
                sh = shuffle_within_section(self.fixed_labels, np.zeros(len(self.fixed_labels), dtype=int), s)
                a, p = self._score(model, batch, torch.tensor(sh, dtype=torch.long, device=as_run.device))
                rec[f'auroc_input_shuffled_s{s}'] = a
                rec[f'auprc_input_shuffled_s{s}'] = p
        self.records.append(rec)
        return metrics


def with_edge_type(graphs, mode, seed=20261230):
    out = []
    for i, g in enumerate(graphs):
        h = g.clone()
        lab = (g.lr_labels > 0.5).long()
        if mode == 'zeros':
            h.edge_type = torch.zeros_like(lab)
        elif mode == 'shuffled':
            h.edge_type = torch.tensor(shuffle_within_section(lab.numpy(), np.zeros(len(lab), dtype=int), seed + i), dtype=torch.long)
        assert torch.equal(h.lr_labels, g.lr_labels)
        out.append(h)
    return out


def main():
    seeds = [int(s) for s in sys.argv[1:]] or [42]
    config = AB.load_config(str(CODE / 'configs' / 'ablation.yaml'))
    data_dir = CODE / 'data'
    lr = AB.get_omnipath_lr_database(cache_path=data_dir / 'lr_database_cache.csv')
    train_graphs, val_graphs, n_cell_types = AB.load_data(config, data_dir, lr)
    regions = [g.region for g in train_graphs] + [g.region for g in val_graphs]
    print('train/val regions', regions, 'n_cell_types', n_cell_types, flush=True)
    fixed = val_graphs[0].lr_labels.numpy().astype(np.uint8).copy()
    fixed_hash = label_sha256(fixed)
    ref = pd.read_csv(TABLES / 'grail_graphs.tsv', sep='\t').set_index('region')
    assert fixed_hash == ref.loc[val_graphs[0].region, 'labels_sha256_thr0p1']

    arms = [
        ('released_spatial_only', {'name': 'spatial_only', 'n_edge_types': 1}, 'asis'),
        ('released_dual_edges', {'name': 'dual_edges', 'n_edge_types': 2}, 'asis'),
        ('retrain_zero_input', {'name': 'dual_edges', 'n_edge_types': 2}, 'zeros'),
        ('retrain_shuffled_input', {'name': 'dual_edges', 'n_edge_types': 2}, 'shuffled'),
    ]
    summary_path = TABLES / 'grail_ablation_arms.tsv'
    rows = pd.read_csv(summary_path, sep='\t').to_dict('records') if summary_path.exists() else []
    for seed in seeds:
        for arm, settings, mode in arms:
            if any(r['arm'] == arm and r['seed'] == seed for r in rows):
                continue
            exp = AuditExperiment(copy.deepcopy(config), OUT / 'released_outputs', DEVICE)
            exp.start(fixed, fixed_hash)
            cfg = exp.create_ablation_config('edge_types', settings)
            cfg['hardware']['seed'] = seed
            tg = train_graphs if mode == 'asis' else with_edge_type(train_graphs, mode)
            vg = val_graphs if mode == 'asis' else with_edge_type(val_graphs, mode)
            best = exp.run_single_experiment(config=cfg, experiment_name=f'edge_types/{arm}', train_graphs=tg,
                                             val_graphs=vg, lr_pairs_df=lr, n_cell_types=n_cell_types)
            ep = pd.DataFrame(exp.records)
            ep.to_csv(OUT / f'epochs_{arm}_seed{seed}.tsv', sep='\t', index=False)
            assert label_sha256(val_graphs[0].lr_labels.numpy()) == fixed_hash
            sel = ep.iloc[int(best['epoch'])]
            last = ep.iloc[-1]
            for which, r in (('selected_by_released_rule', sel), ('last', last)):
                row = dict(arm=arm, seed=seed, n_edge_types=settings['n_edge_types'], training_input=mode,
                           train_sections='+'.join(g.region for g in train_graphs), validation_section=val_graphs[0].region,
                           n_eval_edges=len(fixed), positive_rate=float(fixed.mean()), labels_sha256=fixed_hash,
                           epoch_kind=which, epoch=int(r['epoch']), n_epochs_run=len(ep), n_params=best.get('n_params'),
                           released_code_lr_auroc=best.get('lr_auroc') if which == 'selected_by_released_rule' else r['released_code_lr_auroc'])
                for k in ep.columns:
                    if k.startswith(('auroc_', 'auprc_', 'input_identity', 'recon_r2', 'val_loss')):
                        row[k] = r[k]
                sh = [c for c in ep.columns if c.startswith('auroc_input_shuffled_s')]
                row['auroc_input_shuffled_mean'] = float(np.mean([r[c] for c in sh])) if sh else np.nan
                row['provenance'] = 'rerun (released loop; public data; 30 epochs as in the released configuration)'
                rows.append(row)
            pd.DataFrame(rows).to_csv(summary_path, sep='\t', index=False)
            print(pd.DataFrame(rows).tail(2).T.to_string(), flush=True)
            del exp
            torch.cuda.empty_cache()


if __name__ == '__main__':
    main()
