"""Inference-only comparison with the publicly available GRAIL-Heart checkpoint
(stripped checkpoint distributed with the public demo space; whether it is the model
behind the article's values is not established).

Same weights, six sections, labels fixed by sha256 (rule of train.py: threshold 0.0):
  (a) input as in the released pipeline (edge type = label)
  (b) edge type all zeros
  (c) edge type permuted within the section (positive rate kept), 3 permutations
These are inference-only changes: they include the distribution shift of a model trained
with labels as input and are not estimates of a model retrained without them.

Run: /data/conda/envs/rba3-grail/bin/python -I scripts/grail/saved_weights_arms.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sklearn.metrics import roc_auc_score, average_precision_score, accuracy_score, f1_score

sys.path.insert(0, str(Path(__file__).parent))
from grail_common import CODE, RUN, RAW, TABLES, REGIONS, label_sha256, identity_rate, shuffle_within_section

sys.path.insert(0, str(CODE / 'src'))
from grail_heart.models.grail_heart import GRAILHeart  # noqa: E402
from grail_heart.training.trainer import GRAILHeartTrainer  # noqa: E402

DEVICE = 'cuda' if torch.cuda.is_available() else 'cpu'
CKPT = RAW / 'hf' / 'space' / 'model' / 'best.pt'


def load_model():
    """Architecture inferred from the state dict as in enhanced_inference.py:111-206 (weights_only=True here)."""
    ck = torch.load(CKPT, map_location='cpu', weights_only=True)
    sd = ck['model_state_dict']
    n_edge_types, n_heads, _ = sd['gat.layers.0.gat.att_src'].shape
    n_layers = len({int(k.split('.')[2]) for k in sd if k.startswith('gat.layers.')})
    enc0, enc1 = sd['gene_encoder.encoder.0.weight'], sd['gene_encoder.encoder.4.weight']
    n_cell_types = sd['multimodal_encoder.cell_type_encoder.embedding.weight'].shape[0]
    fate_key = 'inverse_module.cell_fate_head.fate_classifier.4.weight'
    model = GRAILHeart(
        n_genes=enc0.shape[1], hidden_dim=sd['gat.jk_proj.weight'].shape[0], n_gat_layers=n_layers, n_heads=n_heads,
        n_cell_types=n_cell_types, n_edge_types=n_edge_types, encoder_dims=[enc0.shape[0], enc1.shape[0]], dropout=0.2,
        use_spatial=True, use_variational=False, tasks=['lr', 'reconstruction', 'cell_type'], n_lr_pairs=None,
        use_inverse_modelling=True, n_fates=sd[fate_key].shape[0] if fate_key in sd else n_cell_types,
        n_pathways=sd['inverse_module.lr_target_decoder.pathway_gene_matrix'].shape[0] if 'inverse_module.lr_target_decoder.pathway_gene_matrix' in sd else 20,
        n_mechano_pathways=sd['inverse_module.mechano_module.pathway_gene_mask'].shape[0] if 'inverse_module.mechano_module.pathway_gene_mask' in sd else 8,
        pathway_gene_mask=None, mechano_gene_mask=None, mechano_pathway_names=None, decoder_type='residual')
    res = model.load_state_dict(sd, strict=False)
    info = dict(checkpoint_epoch=ck.get('epoch'), n_params=sum(p.numel() for p in model.parameters()),
                n_state_tensors=len(sd), missing_keys=len(res.missing_keys), unexpected_keys=len(res.unexpected_keys),
                n_edge_types=int(n_edge_types), n_heads=int(n_heads), n_gat_layers=n_layers)
    print(info, res.missing_keys[:5], res.unexpected_keys[:5])
    return model.to(DEVICE).eval(), info


def score(model, g, edge_type, run_inverse):
    b = g.clone().to(DEVICE)
    b.edge_type = edge_type.to(DEVICE)
    with torch.no_grad():
        out = model(b, run_inverse=run_inverse)
    return torch.sigmoid(out['lr_scores'].float()).cpu().numpy()


def main():
    model, info = load_model()
    rows = []
    pooled = {}
    for region in REGIONS:
        g = torch.load(RUN / 'graphs' / f'{region}.pt', weights_only=False)
        fixed = g.lr_labels_thr0.numpy().astype(np.uint8).copy()
        h = label_sha256(fixed)
        lab_in = torch.tensor(fixed, dtype=torch.long)
        g.edge_type = lab_in.clone()                       # train.py:199
        b = g.clone()
        tgt = GRAILHeartTrainer._prepare_targets(None, b, {})['lr_targets'].numpy()
        assert identity_rate(tgt, fixed) == 1.0            # released target == input edge type
        variants = [('a_input_as_released', lab_in), ('b_input_zeros', torch.zeros_like(lab_in))]
        for s in (1, 2, 3):
            variants.append((f'c_input_shuffled_s{s}', torch.tensor(shuffle_within_section(fixed, np.zeros(len(fixed), dtype=int), s), dtype=torch.long)))
        for tag, et in variants:
            sc = score(model, g, et, run_inverse=True)
            pred = (sc > 0.5).astype(int)
            rows.append(dict(section=region, variant=tag, n_eval_edges=len(fixed), positive_rate=float(fixed.mean()),
                             n_negative=int((fixed == 0).sum()), labels_sha256=h,
                             input_identity_rate_with_labels=identity_rate(et.numpy(), fixed),
                             input_positive_rate=float(et.float().mean()),
                             auroc=roc_auc_score(fixed, sc), auprc=average_precision_score(fixed, sc),
                             accuracy=accuracy_score(fixed, pred), f1=f1_score(fixed, pred, zero_division=0)))
            pooled.setdefault(tag, []).append((fixed, sc))
        assert label_sha256(g.lr_labels_thr0.numpy()) == h
    for tag, parts in pooled.items():
        y = np.concatenate([p[0] for p in parts])
        s = np.concatenate([p[1] for p in parts])
        pred = (s > 0.5).astype(int)
        rows.append(dict(section='all six pooled', variant=tag, n_eval_edges=len(y), positive_rate=float(y.mean()),
                         n_negative=int((y == 0).sum()), labels_sha256=label_sha256(y),
                         auroc=roc_auc_score(y, s), auprc=average_precision_score(y, s),
                         accuracy=accuracy_score(y, pred), f1=f1_score(y, pred, zero_division=0)))
    df = pd.DataFrame(rows)
    base = df[df.variant == 'a_input_as_released'].set_index('section')
    df['auroc_change_vs_a'] = df['auroc'] - df['section'].map(base['auroc'])
    df['auprc_change_vs_a'] = df['auprc'] - df['section'].map(base['auprc'])
    for k, v in info.items():
        df[k] = v
    df['weights'] = 'public demo-space checkpoint (sha256 bf5a7eeb...71a72); link to the article values not established'
    df['kind'] = 'inference-only change (same weights)'
    df['provenance'] = 'rerun (public checkpoint, released model code, public data)'
    df.to_csv(TABLES / 'grail_saved_weights_arms.tsv', sep='\t', index=False)
    pd.set_option('display.width', 250)
    print(df[['section', 'variant', 'n_eval_edges', 'n_negative', 'auroc', 'auprc', 'accuracy', 'f1', 'auroc_change_vs_a']].to_string())


if __name__ == '__main__':
    main()
