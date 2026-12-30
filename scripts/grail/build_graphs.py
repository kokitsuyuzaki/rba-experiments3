"""Build the six Heart Cell Atlas v2 Visium graphs with the released GRAIL-Heart code
(working copy of commit b876f4c) and record edge labels, hashes and gene orders.

Run with: /data/conda/envs/rba3-grail/bin/python scripts/grail/build_graphs.py
Labels: rule of ablation_study.py / benchmark_comparison.py (threshold 0.1) and of
train.py (threshold 0.0). Graphs are saved for the later steps.
"""
import sys
import json

import numpy as np
import pandas as pd
import torch

sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent))
from grail_common import CODE, RUN, RAW, TABLES, REGIONS, label_sha256, lr_edge_labels, identity_rate

sys.path.insert(0, str(CODE / 'src'))
from grail_heart.data import SpatialTranscriptomicsDataset, SpatialGraphBuilder  # noqa: E402

OUT = RUN / 'graphs'
OUT.mkdir(parents=True, exist_ok=True)


def released_labels(graph, gene_names, lr_pairs_df, thr):
    """Verbatim logic of ablation_study.py:861-881 / benchmark_comparison.py:853-873."""
    gene_to_idx = {g: idx for idx, g in enumerate(gene_names)}
    n_edges = graph.edge_index.shape[1]
    lr_labels = torch.zeros(n_edges, dtype=torch.float)
    for _, row in lr_pairs_df.iterrows():
        ligand = row['ligand']
        receptor = row['receptor']
        if ligand in gene_to_idx and receptor in gene_to_idx:
            lig_idx = gene_to_idx[ligand]
            rec_idx = gene_to_idx[receptor]
            source_cells = graph.edge_index[0]
            target_cells = graph.edge_index[1]
            lig_expr = graph.x[source_cells, lig_idx] > thr
            rec_expr = graph.x[target_cells, rec_idx] > thr
            lr_mask = lig_expr & rec_expr
            lr_labels[lr_mask] = 1.0
    return lr_labels


def main():
    lr = pd.read_csv(CODE / 'data' / 'lr_database_cache.csv')
    builder = SpatialGraphBuilder(method='knn', k=6)
    rows = []
    genes = {}
    for region in REGIONS:
        f = CODE / 'data' / 'HeartCellAtlasv2' / f'visium-OCT_{region}_raw.h5ad'
        torch.manual_seed(0)
        np.random.seed(0)
        ds = SpatialTranscriptomicsDataset(data_path=f, n_top_genes=2000, normalize=True, log_transform=True)
        graph = builder.build_from_dataset(ds)
        graph.region = region
        lab01 = released_labels(graph, ds.gene_names, lr, 0.1)
        lab00 = released_labels(graph, ds.gene_names, lr, 0.0)
        # independent re-derivation (numpy)
        chk01, n_used = lr_edge_labels(graph.x.numpy(), graph.edge_index.numpy(), ds.gene_names,
                                       lr['ligand'].tolist(), lr['receptor'].tolist(), 0.1)
        graph.edge_type = (lab01 > 0.5).long()
        graph.lr_labels = lab01
        graph.lr_labels_thr0 = lab00
        torch.save(graph, OUT / f'{region}.pt')
        genes[region] = list(ds.gene_names)
        rows.append(dict(
            region=region, file=f.name, n_spots=int(graph.x.shape[0]), n_genes=int(graph.x.shape[1]),
            n_edges=int(graph.edge_index.shape[1]),
            n_cell_type_codes=int(ds.n_cell_types) if ds.n_cell_types is not None else 'NA',
            n_db_pairs_with_both_genes=n_used,
            positive_rate_thr0p1=float(lab01.mean()), n_positive_thr0p1=int(lab01.sum()),
            positive_rate_thr0=float(lab00.mean()), n_positive_thr0=int(lab00.sum()),
            labels_sha256_thr0p1=label_sha256(lab01.numpy()), labels_sha256_thr0=label_sha256(lab00.numpy()),
            independent_rederivation_identity_thr0p1=identity_rate(chk01, lab01.numpy().astype(np.uint8)),
            n_duplicated_gene_names=int(len(ds.gene_names) - len(set(ds.gene_names))),
            provenance='rerun (released data-loading code, public HCA v2 Visium files, LR cache from the public demo space)',
        ))
        print(rows[-1], flush=True)
    json.dump(genes, open(OUT / 'gene_names.json', 'w'))
    pd.DataFrame(rows).to_csv(TABLES / 'grail_graphs.tsv', sep='\t', index=False)


if __name__ == '__main__':
    main()
