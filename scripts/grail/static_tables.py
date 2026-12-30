"""Code-evidence table (file, line, verbatim quote; verified against the read-only clone) and
comparison of the values reported in the article with the values in the released CSV/YAML files
of GRAIL-Heart (commit b876f4c).

Run: /data/conda/envs/rba3-py/bin/python -I scripts/grail/static_tables.py
"""
import sys
import csv
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from grail_common import DATA, TABLES

SRC = DATA / 'src' / 'recheck3_scope' / '42656714' / 'code'
A, B, T, TR, G, M = ('ablation_study.py', 'benchmark_comparison.py', 'train.py',
                     'src/grail_heart/training/trainer.py', 'src/grail_heart/models/gat_layers.py',
                     'src/grail_heart/models/grail_heart.py')
ABL, BEN, FIN, MOD = 'edge-type ablation script', 'benchmark script', 'final-model training script', 'model (all paths)'

EVIDENCE = [
    # path, step, file, line, quote, what it shows
    (ABL, 'label rule', A, 877, "lig_expr = graph.x[source_cells, lig_idx] > 0.1", 'ligand column of the source spot above 0.1'),
    (ABL, 'label rule', A, 878, "rec_expr = graph.x[target_cells, rec_idx] > 0.1", 'receptor column of the target spot above 0.1'),
    (ABL, 'label rule', A, 881, "lr_labels[lr_mask] = 1.0", 'inside the loop over database pairs: an edge becomes positive if at least one pair meets the condition; the label is per spot-spot edge, not per ligand-receptor pair'),
    (ABL, 'label copied to input', A, 884, "graph.edge_type = (lr_labels > 0.5).long()", 'binary label copied into the edge type'),
    (ABL, 'label kept as target', A, 886, "graph.lr_labels = lr_labels", 'the same array is the target'),
    (ABL, 'graph edges', A, 854, "graph = graph_builder.build_from_dataset(ds)", 'graph built without an lr_edges argument: only k-nearest-neighbour spatial edges exist; the two settings differ in the edge type values, not in the edge set'),
    (ABL, 'settings', A, 231, "{'name': 'spatial_only', 'n_edge_types': 1},", 'setting with one edge type'),
    (ABL, 'settings', A, 232, "{'name': 'dual_edges', 'n_edge_types': 2},  # baseline", 'setting with two edge types'),
    (ABL, 'input at training', A, 419, "batch.edge_type = batch.edge_type.clamp(0, n_edge_types - 1)", 'with one edge type every value becomes 0; with two the labels are left as they are'),
    (ABL, 'input at validation', A, 632, "batch.edge_type = batch.edge_type.clamp(0, n_edge_types - 1)", 'same at validation'),
    (ABL, 'forward at validation', A, 634, "outputs = model(batch, run_inverse=False)", 'the batch holding edge_type is passed to the model'),
    (ABL, 'target at validation', A, 640, "all_lr_targets.append(batch.lr_labels.cpu())", 'scored against lr_labels'),
    (ABL, 'loss target', A, 571, "lr_targets = batch.lr_labels", 'training loss uses the same labels'),
    (ABL, 'files', A, 838, "for f in h5ad_files[:3]:", 'three files are loaded'),
    (ABL, 'split', A, 900, "val_graphs = all_graphs[-1:]", 'last loaded file is the validation graph; no separate test graph'),
    (ABL, 'epoch selection', A, 476, "if val_metrics.get('val_loss', float('inf')) < best_val_loss:", 'reported metrics are those of the epoch with the lowest validation reconstruction loss on the same graph'),
    (MOD, 'model reads edge type', M, 255, "edge_type = data.edge_type if hasattr(data, 'edge_type') else None", 'forward reads data.edge_type'),
    (MOD, 'passed to attention stack', M, 269, "z_gat = self.gat(z, edge_index, edge_type, edge_weight)", 'edge type goes into the graph attention stack'),
    (MOD, 'passed to each layer', G, 401, "x = layer(x, edge_index, edge_type, edge_weight)", 'every layer receives it'),
    (MOD, 'attention parameters per type', G, 62, "self.att_src = nn.Parameter(torch.Tensor(n_edge_types, heads, out_channels))", 'one attention vector per edge type'),
    (MOD, 'attention indexed by edge type', G, 181, "att_src = self.att_src[edge_type]  # [E, H, C]", 'attention coefficients depend on the edge type of each edge'),
    (MOD, 'attention indexed by edge type', G, 182, "att_dst = self.att_dst[edge_type]  # [E, H, C]", 'same for the target side'),
    (MOD, 'self loops', G, 161, "loop_type = torch.zeros(num_nodes, dtype=torch.long, device=edge_type.device)", 'added self loops get type 0'),
    (BEN, 'files', B, 830, "for f in h5ad_files[:4]:  # Limit for benchmark speed", 'four files are loaded (three in the ablation script)'),
    (BEN, 'gene names kept from first sample', B, 847, "gene_names = ds.gene_names", 'under "if gene_names is None": only the first sample\'s gene names are kept'),
    (BEN, 'label uses each sample\'s own columns', B, 853, "gene_to_idx = {g: idx for idx, g in enumerate(ds.gene_names)}", 'labels are built with the current sample\'s gene order'),
    (BEN, 'label rule', B, 873, "lr_labels[lr_mask] = 1.0", 'same rule as in the ablation script'),
    (BEN, 'label copied to input', B, 876, "graph.edge_type = (lr_labels > 0.5).long()", 'binary label copied into the edge type'),
    (BEN, 'label kept as target', B, 877, "graph.lr_labels = lr_labels", 'the same array is the target'),
    (BEN, 'graph edges', B, 849, "graph = graph_builder.build_from_dataset(ds)", 'same: spatial edges only'),
    (BEN, 'proposed model has edge types', B, 753, "n_edge_types=model_config.get('n_edge_types', 2),", 'the proposed model is built with two edge types; lines 225-478 (MLP, GCN, GraphSAGE, single-task GAT classes) contain no reference to edge_type'),
    (BEN, 'split', B, 891, "test_graphs = all_graphs[-1:]", 'last loaded file is the test graph'),
    (BEN, 'forward at test (proposed model)', B, 612, "outputs = model(batch, run_inverse=False)", 'the proposed model receives the batch holding edge_type'),
    (BEN, 'target at test', B, 630, "all_lr_targets.append(batch.lr_labels.cpu().numpy() if torch.is_tensor(batch.lr_labels) else batch.lr_labels)", 'scored against lr_labels'),
    (BEN, 'baselines get first sample\'s names', B, 601, "outputs = model.predict(batch, gene_names)", 'expression-rule baselines index the test sample\'s columns with the first sample\'s gene names'),
    (BEN, 'baseline column lookup', B, 102, "gene_to_idx = {g: i for i, g in enumerate(gene_names)}", 'column positions come from the gene names passed in'),
    (BEN, 'same pair table for both baselines', B, 721, "model = CellPhoneDBBaseline(lr_pairs_df)", 'the pair table used for the labels is also the baselines\' pair table'),
    (FIN, 'label rule and input', T, 196, "edge_type[lr_mask] = 1", 'edge type set from the expression condition (threshold 0.0)'),
    (FIN, 'input', T, 199, "graph.edge_type = edge_type", 'stored as model input'),
    (FIN, 'target derived from input', TR, 305, "targets['lr_targets'] = (data.edge_type == 1).float()", 'the target is computed from the input edge type itself'),
    (FIN, 'forward at validation/test', TR, 248, "outputs = self.model(data, run_inverse=self.use_inverse_modelling)", 'model receives the same data object'),
    (FIN, 'split', T, 211, "indices = torch.randperm(n_graphs).tolist()", 'whole graphs are split at random (70/15/15 of the number of graphs)'),
    (FIN, 'test metrics', T, 443, "test_metrics = trainer.validate(test_loader)", 'written to test_metrics.yaml with keys named val_*'),
]


def main():
    rows = []
    for path, step, f, line, quote, shows in EVIDENCE:
        text = (SRC / f).read_text().splitlines()[line - 1]
        ok = quote in text
        if not ok:
            raise SystemExit(f'quote not found at {f}:{line}: {quote!r} vs {text!r}')
        rows.append(dict(code_path=path, step=step, file=f, line=line, quote=quote, shows=shows,
                         commit='b876f4c', quote_verified_at_line=ok))
    with open(TABLES / 'grail_code_evidence.tsv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), delimiter='\t')
        w.writeheader()
        w.writerows(rows)
    # other uses of edge_type_embed (defined but not used in message)
    n_embed_uses = sum('edge_type_embed' in l for l in (SRC / G).read_text().splitlines())
    print('rows', len(rows), 'edge_type_embed lines in gat_layers.py:', n_embed_uses)


if __name__ == '__main__':
    main()
