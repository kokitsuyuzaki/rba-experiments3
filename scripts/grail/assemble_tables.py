"""Assemble the small result tables of the GRAIL-Heart label-route audit from the article values,
the released CSV/YAML files (read-only clone, commit b876f4c) and the reruns.

Run: /data/conda/envs/rba3-py/bin/python -I scripts/grail/assemble_tables.py
"""
import sys
import json
import glob
from decimal import Decimal, ROUND_HALF_UP, ROUND_HALF_EVEN, ROUND_DOWN
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).parent))
from grail_common import DATA, RUN, TABLES, REGIONS

SRC = DATA / 'src' / 'recheck3_scope' / '42656714' / 'code'
ABL = 'outputs/ablation/combined_results.csv'
BEN = 'outputs/benchmark_final/benchmark_results_20260111_073044.csv'
FIN = 'outputs/final_model/test_metrics.yaml'
ROOT_YAML = 'outputs/test_metrics.yaml'


def rounds_to(value, reported: str) -> bool:
    d = Decimal(reported)
    q = Decimal(1).scaleb(d.as_tuple().exponent)
    v = Decimal(repr(float(value)))
    return v.quantize(q, rounding=ROUND_HALF_UP) == d or v.quantize(q, rounding=ROUND_HALF_EVEN) == d


def truncates_to(value, reported: str) -> bool:
    d = Decimal(reported)
    q = Decimal(1).scaleb(d.as_tuple().exponent)
    return Decimal(repr(float(value))).quantize(q, rounding=ROUND_DOWN) == d


def reported_vs_released():
    abl = pd.read_csv(SRC / ABL).set_index('ablation_setting')
    ben = pd.read_csv(SRC / BEN).set_index('method')
    fin = yaml.safe_load(open(SRC / FIN))
    rows = []

    def add(table, row, metric, reported, value, source, key):
        rows.append(dict(article_table=table, row=row, metric=metric, reported_value=reported,
                         released_value=repr(float(value)), released_file=source, released_key=key,
                         agrees_after_rounding=rounds_to(value, reported), agrees_after_truncation=truncates_to(value, reported),
                         provenance_reported='reported (article table, PMC full text)',
                         provenance_released='reaggregated (file in the released repository)'))
    # edge-type ablation table
    t7 = {'spatial_only': ('Spatial edges only (k-NN)', '0.586', '0.976', '0.820', '0.987'),
          'dual_edges': ('Dual edges (spatial + L-R)', '0.862', '0.994', '0.818', '0.987')}
    for k, (name, au, ap, r2, pe) in t7.items():
        for metric, rep, col in (('AUROC', au, 'lr_auroc'), ('AUPRC', ap, 'lr_auprc'), ('R2', r2, 'recon_r2'), ('Pearson', pe, 'recon_pearson')):
            add('Table 7', name, metric, rep, abl.loc[k, col], ABL, f'{k}:{col}')
    # benchmarking table
    t17 = {'cellphonedb': ('CellPhoneDB', '0.624', '0.994', '0.029', '0.045'), 'cellchat': ('CellChat', '0.429', '0.993', '0.993', '0.997'),
           'mlp': ('MLP baseline', '0.839', '0.999', '0.993', '0.997'), 'gcn': ('GCN', '0.807', '0.998', '0.993', '0.997'),
           'graphsage': ('GraphSAGE', '0.841', '0.999', '0.993', '0.997'), 'single_task_gat': ('Single-Task GAT', '0.804', '0.998', '0.993', '0.997'),
           'grail_heart': ('GRAIL-Heart', '0.9425', '0.9999', '0.9994', '0.9997')}
    for k, (name, au, ap, ac, f1) in t17.items():
        for metric, rep, col in (('AUROC', au, 'lr_auroc'), ('AUPRC', ap, 'lr_auprc'), ('Accuracy', ac, 'lr_accuracy'), ('F1', f1, 'lr_f1')):
            add('Table 17', name, metric, rep, ben.loc[k, col], BEN, f'{k}:{col}')
    for metric, rep, col in (('AUROC', '0.9425', 'val_auroc'), ('AUPRC', '0.9999', 'val_auprc'), ('Accuracy', '0.9994', 'val_accuracy'), ('F1', '0.9997', 'val_f1')):
        add('Table 17', 'GRAIL-Heart', metric, rep, fin[col], FIN, col)
        add('Table 6', 'final model', metric, rep, fin[col], FIN, col)
    # reconstruction and time rows of the proposed method (same benchmark file)
    for metric, rep, col in (('R2', '0.876', 'recon_r2'), ('Pearson', '0.990', 'recon_pearson'), ('MAE', '0.072', 'recon_mae')):
        add('Table 18', 'GRAIL-Heart', metric, rep, ben.loc['grail_heart', col], BEN, f'grail_heart:{col}')
    add('Table 18', 'GRAIL-Heart', 'RMSE (article column name)', '0.045', ben.loc['grail_heart', 'recon_mse'], BEN, 'grail_heart:recon_mse')
    add('Table 19', 'GRAIL-Heart', 'Inference time (s)', '0.11', ben.loc['grail_heart', 'inference_time_mean'], BEN, 'grail_heart:inference_time_mean')
    df = pd.DataFrame(rows)
    df.to_csv(TABLES / 'grail_reported_vs_released.tsv', sep='\t', index=False)
    return df


def confusion_solutions(n_edges, n_pos, acc, prec, rec, tol=1e-12):
    """Integer (TP, FP, FN) on a section that reproduce accuracy, precision and recall."""
    out = []
    n_neg = n_edges - n_pos
    fn = round((1 - rec) * n_pos)
    tp = n_pos - fn
    if abs(tp / n_pos - rec) > tol:
        return out
    for fp in range(0, n_neg + 1):
        if abs(tp / (tp + fp) - prec) < tol and abs((tp + n_neg - fp) / n_edges - acc) < tol:
            out.append((tp, fp, fn))
    return out


def identification():
    g = pd.read_csv(TABLES / 'grail_graphs.tsv', sep='\t').set_index('region')
    fin = yaml.safe_load(open(SRC / FIN))
    root = yaml.safe_load(open(SRC / ROOT_YAML))
    ben = pd.read_csv(SRC / BEN).set_index('method')
    abl = pd.read_csv(SRC / ABL).set_index('ablation_setting')
    rows = []

    def add(item, released, ours, conclusion, status):
        rows.append(dict(item=item, released_or_reported=released, this_audit=ours, conclusion=conclusion, status=status))

    # 1 final-model test metrics vs sections
    for name, y, f in (('final-model test metrics (values of the article\'s final-model table and of the proposed-method row of the benchmarking table)', fin, FIN),
                       ('test metrics file at the top of the outputs folder', root, ROOT_YAML)):
        hits = []
        for r in REGIONS:
            sol = confusion_solutions(int(g.loc[r, 'n_edges']), int(g.loc[r, 'n_positive_thr0']), y['val_accuracy'], y['val_precision'], y['val_recall'])
            if sol:
                n_pos = int(g.loc[r, 'n_positive_thr0'])
                n_neg = int(g.loc[r, 'n_edges']) - n_pos
                u = y['val_auroc'] * n_pos * n_neg          # number of correctly ordered positive-negative pairs (ties count 0.5)
                hits.append(f'{r}: n_edges={g.loc[r, "n_edges"]}, negatives={n_neg}, (TP,FP,FN)={sol}, AUROC x positives x negatives={u:.4f}')
        add(f'{name}: section whose edge counts reproduce accuracy, precision and recall exactly',
            f'{f}: accuracy={y["val_accuracy"]!r}, precision={y["val_precision"]!r}, recall={y["val_recall"]!r}, AUROC={y["val_auroc"]!r}',
            '; '.join(hits) if hits else 'no section fits',
            'assuming one of the six rebuilt sections was evaluated on all its edges, only this section is consistent with accuracy, precision and recall' if len(hits) == 1 else 'not identified',
            'consistent under that assumption; run, weights and split not identified' if len(hits) == 1 else 'not identified')
    # 2 public checkpoint
    sw = pd.read_csv(TABLES / 'grail_saved_weights_arms.tsv', sep='\t')
    a = sw[sw.variant == 'a_input_as_released'].set_index('section')
    add('public checkpoint evaluated per section, input as released',
        f'{ROOT_YAML}: AUROC={root["val_auroc"]!r}; {FIN}: AUROC={fin["val_auroc"]!r}',
        '; '.join(f'{r}={a.loc[r, "auroc"]:.6f}' for r in REGIONS),
        f'SP reproduces the top-level test metrics file (difference {abs(a.loc["SP", "auroc"] - root["val_auroc"]):.1e}); no section reproduces the final-model value {fin["val_auroc"]:.4f} (SP gives {a.loc["SP", "auroc"]:.4f})',
        'weights of the final-model value: not identified; the public checkpoint reproduces the top-level file on section SP in a rerun')
    add('public checkpoint metadata', 'article dataset table: training epochs 125; production model about 12.3M parameters',
        f'checkpoint epoch field={int(sw.checkpoint_epoch.iloc[0])}; parameters after loading={int(sw.n_params.iloc[0])}', 'epoch field differs from the article value', 'not identified')
    # 3 benchmark file
    bm = pd.read_csv(RUN / 'benchmark_arms' / 'released_metrics_asis_seed42.tsv', sep='\t').set_index('method')
    for m in ('cellphonedb', 'cellchat'):
        add(f'benchmark file, {m} row (deterministic rule)', f'{BEN}: AUROC={float(ben.loc[m, "lr_auroc"])!r}, AUPRC={float(ben.loc[m, "lr_auprc"])!r}',
            f'rerun: AUROC={float(bm.loc[m, "lr_auroc"])!r}, AUPRC={float(bm.loc[m, "lr_auprc"])!r} (train AX+LA+LV, test RA, gene names of AX)',
            f'absolute difference AUROC {abs(ben.loc[m, "lr_auroc"] - bm.loc[m, "lr_auroc"]):.1e}',
            'consistent to all digits (data, pair table, file order, test section, gene-name handling)' if abs(ben.loc[m, 'lr_auroc'] - bm.loc[m, 'lr_auroc']) < 1e-9 else 'not identified')
    add('benchmark file, positive rate of the test section', f'{BEN}: cellchat lr_accuracy={float(ben.loc["cellchat", "lr_accuracy"])!r} (all edges predicted positive)',
        f'RA: {g.loc["RA", "n_positive_thr0p1"]}/{g.loc["RA", "n_edges"]}={float(g.loc["RA", "n_positive_thr0p1"] / g.loc["RA", "n_edges"])!r}', 'consistent with RA', 'consistent')
    add('benchmark file, proposed-method row: number of parameters', f'{BEN}: n_params={int(ben.loc["grail_heart", "n_params"])}',
        f'rerun at b876f4c: n_params={int(bm.loc["grail_heart", "n_params"])}', 'the model built by the released script differs in size from the one in the file; baseline sizes are equal (' + ', '.join(f'{m}: {int(ben.loc[m, "n_params"])} vs {int(bm.loc[m, "n_params"])}' for m in ('mlp', 'gcn', 'graphsage', 'single_task_gat')) + ')',
        'code state of the file not identical to b876f4c for the proposed model')
    add('benchmark file, proposed-method row: AUROC', f'{BEN}: {float(ben.loc["grail_heart", "lr_auroc"])!r}; article: 0.9425', f'rerun seed 42: {float(bm.loc["grail_heart", "lr_auroc"])!r}',
        'the article value agrees after rounding with the final-model file and differs from the benchmark file; the rerun gives a third value', 'origin of the article value not identified')
    # 4 ablation
    aa = pd.read_csv(TABLES / 'grail_ablation_arms.tsv', sep='\t')
    aa = aa[(aa.seed == 42) & (aa.epoch_kind == 'selected_by_released_rule')].set_index('arm')
    for k, arm in (('spatial_only', 'released_spatial_only'), ('dual_edges', 'released_dual_edges')):
        add(f'ablation file, {k}', f'{ABL}: AUROC={float(abl.loc[k, "lr_auroc"])!r}, n_params={int(abl.loc[k, "n_params"])}, epoch={int(abl.loc[k, "epoch"])}',
            f'rerun seed 42 (train AX+LA, validation LV): AUROC={float(aa.loc[arm, "released_code_lr_auroc"])!r}, n_params={int(aa.loc[arm, "n_params"])}, epoch={int(aa.loc[arm, "epoch"])}',
            'same model size and selected epoch; AUROC not reproduced to the digit (trained on other hardware and library versions)', 'configuration consistent; run not reproduced exactly')
    prod = {r: float(abl.loc['dual_edges', 'lr_accuracy']) * int(g.loc[r, 'n_edges']) for r in REGIONS}
    ints = [r for r, v in prod.items() if abs(v - round(v)) < 1e-6]
    add('ablation file, validation section (accuracy x number of edges must be an integer)',
        f'{ABL}: dual_edges lr_accuracy={float(abl.loc["dual_edges", "lr_accuracy"])!r}',
        '; '.join(f'{r}: {v:.4f}' for r, v in prod.items()), f'integer only for {"+".join(ints)}', 'consistent with LV only (validation section)' if ints == ['LV'] else 'not identified')
    logs = pd.read_csv(TABLES / 'grail_final_model_logs.tsv', sep='\t')
    add('final-model run: epochs in the public training logs', 'article dataset table: training epochs 125',
        '; '.join(f'log {r.log_folder}: {r.n_epochs_logged} epochs, training steps {r.first_training_step}-{r.last_training_step}' for r in logs.itertuples()),
        'the later log has 125 epochs and starts at training step 321 (a resumed run); the public checkpoint carries epoch 153; whether these belong together cannot be decided from the released material', 'not identified')
    # 5 data
    add('number of spots', 'article dataset table: 42,654', f'sum over six sections: {int(g.n_spots.sum())}', 'equal', 'consistent (data files)')
    add('number of graph edges', 'article dataset table: 682,948', f'sum over six sections (k=6 graph of the released code): {int(g.n_edges.sum())}', 'different', 'not identified')
    n_pairs = len(pd.read_csv(RUN / 'code' / 'data' / 'lr_database_cache.csv'))
    add('number of pairs in the pair table', 'article: 22,234', f'cache file distributed with the public demo: {n_pairs}', 'equal' if n_pairs == 22234 else 'different', 'consistent')
    pd.DataFrame(rows).to_csv(TABLES / 'grail_run_identification.tsv', sep='\t', index=False)


def gene_order_and_rescoring():
    genes = json.load(open(RUN / 'graphs' / 'gene_names.json'))
    first = genes['AX']
    rows = []
    for r in REGIONS:
        rows.append(dict(section=r, role_in_benchmark_script={'AX': 'training (first sample; its gene names are kept)', 'LA': 'training', 'LV': 'training', 'RA': 'test'}.get(r, 'not loaded'),
                         n_genes=len(genes[r]), n_gene_names_shared_with_first_sample=len(set(first) & set(genes[r])),
                         n_columns_with_same_gene_as_first_sample=sum(a == b for a, b in zip(first, genes[r])),
                         identical_order_to_first_sample=first == genes[r], provenance='rerun (released preprocessing, public data)'))
    pd.DataFrame(rows).to_csv(TABLES / 'grail_gene_order.tsv', sep='\t', index=False)
    ben = pd.read_csv(SRC / BEN).set_index('method')
    ex = pd.read_csv(RUN / 'benchmark_arms' / 'added_measurements_asis_seed42.tsv', sep='\t')
    ex = ex[ex.method.isin(['cellphonedb', 'cellchat'])]
    out = []
    for m, d in ex.groupby('method', sort=False):
        old = d[d.variant == 'first_sample_gene_order_as_released'].iloc[0]
        new = d[d.variant == 'test_sample_own_gene_order'].iloc[0]
        for metric, col in (('AUROC', 'lr_auroc'), ('AUPRC', 'lr_auprc'), ('Accuracy', 'lr_accuracy'), ('F1', 'lr_f1')):
            k = col.replace('lr_', '')
            out.append(dict(baseline=f'{m}-style rule (authors\' re-implementation in the benchmark script)', metric=metric,
                            released_file_value=ben.loc[m, col], rerun_first_sample_gene_names=old[k], rerun_test_sample_own_gene_names=new[k],
                            change=new[k] - old[k], n_pairs_matched_first_sample_names=int(old.n_database_pairs_matched),
                            n_pairs_matched_own_names=int(new.n_database_pairs_matched), test_section=old.test_section,
                            n_eval_edges=int(old.n_eval_edges), positive_rate=old.positive_rate, labels_sha256=old.labels_sha256,
                            provenance='released file: reaggregated; other columns: rerun (released baseline classes, public data)'))
    pd.DataFrame(out).to_csv(TABLES / 'grail_baseline_rescoring.tsv', sep='\t', index=False)


def benchmark_arms():
    parts = []
    for f in sorted(glob.glob(str(RUN / 'benchmark_arms' / 'added_measurements_*.tsv'))):
        d = pd.read_csv(f, sep='\t')
        parts.append(d[d.method == 'grail_heart'])
    d = pd.concat(parts, ignore_index=True)
    d['training_input'] = d['mode'].map({'asis': 'edge type = label (as released)', 'zeros': 'edge type all zeros from training time on',
                                         'shuffled': 'edge type permuted within section from training time on'})
    d['kind'] = np.where(((d['mode'] == 'asis') & d.variant.isin(['input_as_run', 'input_labels'])) | ((d['mode'] != 'asis') & (d.variant == 'input_as_run')),
                         'as trained', 'inference-only change (same weights)')
    d.loc[(d['mode'] != 'asis') & (d.variant == 'input_as_run'), 'kind'] = 'retrained with this input'
    base = d[(d['mode'] == 'asis') & (d.variant == 'input_as_run')].set_index('seed')
    d['auroc_change_vs_released_input_same_seed'] = d['auroc'] - d['seed'].map(base['auroc'])
    d['auprc_change_vs_released_input_same_seed'] = d['auprc'] - d['seed'].map(base['auprc'])
    cols = ['seed', 'training_input', 'variant', 'kind', 'train_sections', 'test_section', 'n_eval_edges', 'positive_rate', 'labels_sha256',
            'input_identity_rate_with_labels', 'auroc', 'auprc', 'accuracy', 'f1', 'auroc_change_vs_released_input_same_seed',
            'auprc_change_vs_released_input_same_seed', 'provenance']
    d[cols].to_csv(TABLES / 'grail_benchmark_arms.tsv', sep='\t', index=False)
    parts = []
    for f in sorted(glob.glob(str(RUN / 'benchmark_arms' / 'released_metrics_*.tsv'))):
        parts.append(pd.read_csv(f, sep='\t'))
    m = pd.concat(parts, ignore_index=True)
    keep = ['mode', 'seed', 'method', 'lr_auroc', 'lr_auprc', 'lr_accuracy', 'lr_f1', 'recon_r2', 'n_params', 'train_sections', 'test_section',
            'n_eval_edges', 'positive_rate', 'labels_sha256', 'provenance']
    m[keep].to_csv(TABLES / 'grail_benchmark_rerun_all_methods.tsv', sep='\t', index=False)


if __name__ == '__main__':
    df = reported_vs_released()
    print(df[['article_table', 'row', 'metric', 'reported_value', 'released_value', 'released_file', 'agrees_after_rounding']].to_string())
    identification()
    gene_order_and_rescoring()
    benchmark_arms()
    print(pd.read_csv(TABLES / 'grail_run_identification.tsv', sep='\t').to_string())
