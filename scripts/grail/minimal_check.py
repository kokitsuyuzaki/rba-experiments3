"""Minimal verification of the label -> edge type -> model route in the released GRAIL-Heart code.

A small graph that contains both classes is cut from one section. Immediately before
`forward` (forward pre-hook) and inside the attention layer (`message`), the input edge type
and the evaluation target are captured and compared (values, order, identity rate).
The diagnostic control scores edges by the captured edge type alone; this is NOT a
trained-model performance (the models here are untrained, seed 42).

Run: /data/conda/envs/rba3-grail/bin/python -I scripts/grail/minimal_check.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch

sys.path.insert(0, str(Path(__file__).parent))
from grail_common import CODE, RUN, TABLES, label_sha256, identity_rate, diagnostic_auroc

sys.path.insert(0, str(CODE))
sys.path.insert(0, str(CODE / 'src'))
import ablation_study as AB  # noqa: E402  (released code, working copy)
import benchmark_comparison as BM  # noqa: E402
from grail_heart.training.trainer import GRAILHeartTrainer  # noqa: E402
from torch_geometric.loader import DataLoader  # noqa: E402
from torch_geometric.utils import subgraph  # noqa: E402

DEVICE = 'cuda' if torch.cuda.is_available() else 'cpu'


def small_graph(region='LV', n_neg=15, n_extra=150):
    g = torch.load(RUN / 'graphs' / f'{region}.pt', weights_only=False)
    neg = (g.lr_labels < 0.5).nonzero().flatten()[:n_neg]
    nodes = torch.unique(torch.cat([g.edge_index[:, neg].flatten(), torch.arange(n_extra)]))
    ei, _, emask = subgraph(nodes, g.edge_index, relabel_nodes=True, num_nodes=g.num_nodes, return_edge_mask=True)
    from torch_geometric.data import Data
    d = Data(x=g.x[nodes], edge_index=ei, edge_weight=g.edge_weight[emask], pos=g.pos[nodes], y=g.y[nodes],
             num_nodes=len(nodes))
    d.lr_labels = g.lr_labels[emask].clone()
    d.edge_type = (d.lr_labels > 0.5).long()      # same statement as ablation_study.py:884
    return d


class Capture:
    """Records what the model receives right before forward and inside the first attention layer."""

    def __init__(self, model):
        self.rec = {}
        self.h = model.register_forward_pre_hook(self.pre)
        layer = [m for m in model.modules() if m.__class__.__name__ == 'EdgeTypeGATConv'][0]
        orig = layer.message
        cap = self

        def message(*a, **k):
            cap.rec['message_edge_type'] = k['edge_type'].detach().cpu().numpy().copy()
            cap.rec['att_src_rows'] = int(layer.att_src.shape[0])
            return orig(*a, **k)
        layer.message = message
        self.layer = layer

    def pre(self, module, args):
        b = args[0]
        self.rec['forward_edge_type'] = b.edge_type.detach().cpu().numpy().copy()
        if hasattr(b, 'lr_labels') and b.lr_labels is not None:
            self.rec['forward_lr_labels'] = b.lr_labels.detach().cpu().numpy().copy()
        self.rec['forward_edge_index_sha'] = label_sha256(b.edge_index.detach().cpu().numpy().astype(np.int64).view(np.uint8))


def describe(route, setting, cap, fixed_labels, fixed_hash, edge_index_sha, auroc_reported_by_code):
    et = cap.rec['forward_edge_type']
    E = len(fixed_labels)
    msg = cap.rec['message_edge_type']
    lab_now = cap.rec.get('forward_lr_labels', None)
    return dict(
        route=route, setting=setting, n_edges=E,
        n_positive_labels=int(fixed_labels.sum()), positive_rate=float(fixed_labels.mean()),
        labels_sha256_fixed=fixed_hash,
        labels_sha256_at_forward=label_sha256(lab_now) if lab_now is not None else 'not an attribute on this route (target is derived from edge_type)',
        edge_order_unchanged=cap.rec['forward_edge_index_sha'] == edge_index_sha,
        edge_type_n_ones_at_forward=int((et == 1).sum()), edge_type_n_zeros_at_forward=int((et == 0).sum()),
        identity_rate_edge_type_vs_labels=identity_rate(et, fixed_labels),
        first20_edge_type=''.join(str(int(v)) for v in et[:20]),
        first20_labels=''.join(str(int(v)) for v in fixed_labels[:20]),
        attention_edge_type_len=len(msg), attention_n_self_loops_type0=len(msg) - E,
        identity_rate_attention_edge_type_vs_labels=identity_rate(msg[:E], fixed_labels),
        attention_param_rows=cap.rec['att_src_rows'],
        diagnostic_auroc_edge_type_as_score=diagnostic_auroc(et, fixed_labels),
        auroc_of_untrained_model_as_computed_by_released_code=auroc_reported_by_code,
        note='diagnostic control only; model untrained (seed 42); not a model performance',
    )


def main():
    lr = pd.read_csv(CODE / 'data' / 'lr_database_cache.csv')
    g = small_graph()
    fixed = g.lr_labels.numpy().astype(np.uint8).copy()
    fixed_hash = label_sha256(fixed)
    ei_sha = label_sha256(g.edge_index.numpy().astype(np.int64).view(np.uint8))
    assert 0 < fixed.sum() < len(fixed)
    rows = []
    cfg = AB.load_config(str(CODE / 'configs' / 'ablation.yaml'))
    exp = AB.AblationExperiment(cfg, RUN / 'minimal_check_out', DEVICE)

    # Route 1: ablation_study.py (Table 7 code path)
    for settings in AB.AblationExperiment.ABLATION_CONFIGS['edge_types']:
        c = exp.create_ablation_config('edge_types', settings)
        AB.set_seed(42)
        model = exp._create_model_with_jk(g.x.shape[1], c['model'], int(g.y.max()) + 1, len(lr), 'cat').to(DEVICE)
        cap = Capture(model)
        m = exp.evaluate(model, DataLoader([g], batch_size=1, shuffle=False), c['model'], c['model']['tasks'])
        rows.append(describe('ablation_study.py evaluate()', settings['name'], cap, fixed, fixed_hash, ei_sha, m.get('lr_auroc')))
        del model
        torch.cuda.empty_cache()

    # Route 2: benchmark_comparison.py (Table 17 code path, GRAIL-Heart only)
    bcfg = AB.load_config(str(CODE / 'configs' / 'default.yaml'))
    runner = BM.BenchmarkRunner(bcfg, RUN / 'minimal_check_out', DEVICE)
    BM.set_seed(42)
    mc = bcfg['model']
    model = BM.GRAILHeart(n_genes=g.x.shape[1], hidden_dim=mc.get('hidden_dim', 256), n_gat_layers=mc.get('n_gat_layers', 3),
                          n_heads=mc.get('n_heads', 8), n_edge_types=mc.get('n_edge_types', 2),
                          n_cell_types=int(g.y.max()) + 1, n_lr_pairs=len(lr), use_inverse_modelling=False).to(DEVICE)
    cap = Capture(model)
    m = runner.evaluate_method('grail_heart', model, DataLoader([g], batch_size=1, shuffle=False), [])
    rows.append(describe('benchmark_comparison.py evaluate_method(grail_heart)', 'as released', cap, fixed, fixed_hash, ei_sha, m.get('lr_auroc')))

    # Route 3: train.py / trainer (final-model code path): target is derived from the input edge type
    g3 = g.clone()
    del g3.lr_labels
    cap.rec.clear()
    with torch.no_grad():
        model.eval()
        b = next(iter(DataLoader([g3], batch_size=1))).to(DEVICE)
        model(b, run_inverse=False)
        tgt = GRAILHeartTrainer._prepare_targets(None, b, {})['lr_targets'].cpu().numpy()
    r = describe('train.py + trainer._prepare_targets()', 'as released', cap, fixed, fixed_hash, ei_sha, 'NA')
    r['identity_rate_trainer_target_vs_input_edge_type'] = identity_rate(tgt, cap.rec['forward_edge_type'])
    rows.append(r)
    del model
    torch.cuda.empty_cache()

    assert label_sha256(g.lr_labels.numpy()) == fixed_hash
    df = pd.DataFrame(rows)
    df['provenance'] = 'rerun (released code, untrained weights, 1 small graph cut from the LV section)'
    df.to_csv(TABLES / 'grail_minimal_check.tsv', sep='\t', index=False)
    print(df.T.to_string())


if __name__ == '__main__':
    main()
