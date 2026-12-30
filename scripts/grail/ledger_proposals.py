"""Proposed corrections to the literature ledger for PMID 42656714 (GRAIL-Heart) and the three
records kept separately for this paper: (i) sharing of the pair table among methods,
(ii) whether the evaluated set is fixed, (iii) whether evaluation labels enter the model input.
The ledger tables themselves are not edited here.

Run: /data/conda/envs/rba3-py/bin/python -I scripts/grail/ledger_proposals.py
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from grail_common import REPO, TABLES

L = REPO / 'results' / 'tables' / 'ledger'
PANELS = 'ledger/ft_between_panels_resolved.tsv (Supplementary Table S3)'
SCOPE = 'ledger/recheck3/scope_audit_2.tsv'
CLAIMS = 'ledger/ft_feature_claims_resolved.tsv (Supplementary Table S7)'
FPAPERS = 'ledger/ft_feature_papers_resolved.tsv (Supplementary Table S6)'
P17 = 'Table17/Fig3A-B'


def current(file, key_col, key, field):
    d = pd.read_csv(L / file, sep='\t', dtype=str)
    d = d[(d.pmid == '42656714') & (d[key_col] == key)]
    if field not in d.columns or d.empty:
        return 'column absent'
    v = d.iloc[0][field]
    return '' if pd.isna(v) else v


def main():
    g = pd.read_csv(TABLES / 'grail_graphs.tsv', sep='\t').set_index('region')
    arms = pd.read_csv(TABLES / 'grail_benchmark_arms.tsv', sep='\t')
    abl = pd.read_csv(TABLES / 'grail_ablation_arms.tsv', sep='\t')
    abl = abl[abl.epoch_kind == 'selected_by_released_rule']
    resc = pd.read_csv(TABLES / 'grail_baseline_rescoring.tsv', sep='\t')

    def bm(mode_text, variant):
        d = arms[(arms.training_input.str.startswith(mode_text)) & (arms.variant == variant)]
        return f'{d.auroc.mean():.3f} (range {d.auroc.min():.3f}-{d.auroc.max():.3f}, {d.seed.nunique()} seeds)'

    def ab(arm, col='auroc_input_as_run'):
        d = abl[abl.arm == arm]
        return f'{d[col].mean():.3f} (range {d[col].min():.3f}-{d[col].max():.3f}, {d.seed.nunique()} seeds)'

    cp = resc[(resc.baseline.str.startswith('cellphonedb')) & (resc.metric == 'AUROC')].iloc[0]
    cc = resc[(resc.baseline.str.startswith('cellchat')) & (resc.metric == 'AUROC')].iloc[0]
    rows = []

    def add(kind, table, key, field, cur, proposed, basis, verified):
        rows.append(dict(kind=kind, ledger_table=table, key=key, field=field, current_value=cur, proposed_value=proposed,
                         basis=basis, verification_status=verified))

    # --- three separate records
    add('separate record', 'new columns (all three tables that carry this paper)', P17, '(i) pair table shared among methods',
        'candidate_lr_pre=same_all',
        'same table object in the released scripts: it builds the labels, is passed to the CellPhoneDB-style and CellChat-style rules, and (as labels / edge type) reaches the proposed model; the four neural baselines receive no pair list. Effective use differs: the two rules look up columns of the test section with the first section\'s gene names '
        f'({int(cp.n_pairs_matched_first_sample_names)} pairs matched by name against {int(cp.n_pairs_matched_own_names)} with the section\'s own names; RA shares 522 of 2,000 gene names with AX and 6 columns hold the same gene).',
        'grail_code_evidence.tsv (benchmark script rows); grail_gene_order.tsv; grail_baseline_rescoring.tsv', 'code read and rerun; the rerun reproduces the two rule-based rows of the released file exactly, and that file agrees with the published comparator rows after rounding')
    add('separate record', 'new columns', P17, '(ii) evaluated set fixed',
        'eval_set_post=fixed_external',
        f'inside the benchmark script: yes, every method is scored on all {int(g.loc["RA", "n_edges"])} edges of one test section (RA; {int(g.loc["RA", "n_edges"] - g.loc["RA", "n_positive_thr0p1"])} negative). Across the rows of the published table: not confirmed. The row of the proposed method (0.9425, 0.9999, 0.9994, 0.9997) agrees after rounding or truncation with the final-model test file; if one whole rebuilt section was evaluated, the accuracy, precision and recall of that file are consistent with the SP section only '
        f'({int(g.loc["SP", "n_edges"])} edges, {int(g.loc["SP", "n_edges"] - g.loc["SP", "n_positive_thr0"])} negative); the benchmark file has 0.9765 for the proposed method. The set is not external: labels are computed from the same pair table and the section\'s own expression.',
        'grail_reported_vs_released.tsv; grail_run_identification.tsv', 'reaggregated from released files and arithmetic on rerun edge counts; weights of the 0.9425 run not available')
    add('separate record', 'new columns', P17 + '; Table7 (claim 42656714-1)', '(iii) evaluation labels enter the model input',
        'not recorded as a separate column (circular_truth=yes in the claims table)',
        'yes for the proposed model in all three released code paths (edge type = label at training and at validation/test; identity rate 1.0 measured immediately before forward and inside the attention layer; attention parameters are indexed by it). No for MLP, GCN, GraphSAGE and single-task GAT (they do not read the edge type). For the two expression rules the score is a function of the same expression and pair table as the label '
        f'(CellPhoneDB-style rule with the section\'s own gene names: AUROC {cp.rerun_test_sample_own_gene_names:.3f}).',
        'grail_minimal_check.tsv; grail_code_evidence.tsv; grail_ablation_arms.tsv; grail_benchmark_arms.tsv', 'rerun (small graph and full sections)')

    # --- panel table
    for table, keycol, file in ((PANELS, 'panel_id', 'ft_between_panels_resolved.tsv'), (SCOPE, 'panel_id', 'recheck3/scope_audit_2.tsv')):
        add('correction', table, P17, 'eval_set_post', current(file, keycol, P17, 'eval_set_post'),
            'not fixed_external. Suggested: a value meaning "internal rule-derived labels; fixed inside the released script; identity across the published rows not confirmed" (new value), or per_method with a note if the vocabulary stays closed',
            'see record (ii)', 'as record (ii)')
        add('correction', table, P17, 'candidate_lr_pre', current(file, keycol, P17, 'candidate_lr_pre'),
            'same_all can stay only in the nominal sense (one table object in the code); add the note of record (i) that the rule-based baselines apply it to mismatched columns and that the origin of the published proposed-method row is not identified',
            'see record (i)', 'as record (i)')
        add('correction', table, P17, 'per_method_inputs', current(file, keycol, P17, 'per_method_inputs'),
            'GRAIL-Heart=pair table enters as edge type, which equals the evaluation label, at training and test (published value agrees with the final-model test file; run not identified);CellPhoneDB-style and CellChat-style rules (authors\' re-implementations)=same pair table, columns looked up with the first section\'s gene names;MLP, GCN, GraphSAGE, Single-Task GAT=no pair list and no edge type (trained on the same labels)',
            'grail_code_evidence.tsv', 'code read; rerun')
    add('correction', PANELS, P17, 'ground_truth_source', current('ft_between_panels_resolved.tsv', 'panel_id', P17, 'ground_truth_source'),
        'per spot-spot edge of the k=6 spatial graph: positive if at least one pair of the OmniPath-derived table (22,234 pairs) has ligand > 0.1 in the source spot and receptor > 0.1 in the target spot among the section\'s 2,000 variable genes; not a per-pair external truth; '
        f'positive rate per section {g.positive_rate_thr0p1.min():.4f}-{g.positive_rate_thr0p1.max():.4f}',
        'grail_code_evidence.tsv; grail_graphs.tsv', 'code read; rerun')
    add('correction', PANELS, P17, 'evaluation_type', current('ft_between_panels_resolved.tsv', 'panel_id', P17, 'evaluation_type'),
        'not a literature-based truth; labels are generated by an expression rule from the shared pair table (use the vocabulary item for internally derived labels, or add one)', 'as above', 'code read')
    add('correction', PANELS, P17, 'reported_numbers', current('ft_between_panels_resolved.tsv', 'panel_id', P17, 'reported_numbers'),
        'add: the GRAIL-Heart value 0.9425 agrees after rounding with the final-model test file (consistent with SP only if one whole rebuilt section was evaluated); the released benchmark file gives 0.9765 for GRAIL-Heart (comparator rows consistent with RA); comparator values agree with the benchmark file after rounding',
        'grail_reported_vs_released.tsv', 'reaggregated')
    add('correction', PANELS, P17, 'dataset', current('ft_between_panels_resolved.tsv', 'panel_id', P17, 'dataset'),
        'benchmark script: four sections of Heart Cell Atlas v2 Visium (train AX, LA, LV; test RA); proposed-method row of the published table: agrees with the final-model test file; run, weights and split not identified',
        'grail_run_identification.tsv', 'comparator rows consistent with RA (exact agreement of the rule-based rows); proposed-method row consistent with SP only under the assumption of one whole section; not identified')
    add('correction', PANELS, 'Table19', 'notes (add)', current('ft_between_panels_resolved.tsv', 'panel_id', 'Table19', 'notes'),
        'the GRAIL-Heart time 0.11 s agrees after rounding with the benchmark file (0.1077 s), while the accuracy row of the same method in the benchmarking table agrees after rounding with the final-model test file',
        'grail_reported_vs_released.tsv', 'reaggregated')

    # --- claims table
    c1 = '42656714-1'
    add('correction', CLAIMS, c1, 'comparison_description', current('ft_feature_claims_resolved.tsv', 'claim_id', c1, 'comparison_description'),
        'one edge type (edge type clamped to 0) against two edge types where the second type is the evaluation label itself; no edges are added (same k=6 spatial edges in both settings)',
        'grail_code_evidence.tsv; grail_minimal_check.tsv', 'code read; rerun')
    add('correction', CLAIMS, c1, 'evaluation', current('ft_feature_claims_resolved.tsv', 'claim_id', c1, 'evaluation'),
        'AUROC/AUPRC on the validation section (LV; also used to select the epoch; no separate test); labels = per-edge expression rule from the pair table; the 5% detection filter described in the article is not part of the released label code',
        'grail_code_evidence.tsv; grail_run_identification.tsv', 'code read; validation section inferred from file order and model size, AUROC not reproduced to the digit')
    add('correction', CLAIMS, c1, 'evidence_code / new flag', current('ft_feature_claims_resolved.tsv', 'claim_id', c1, 'evidence_code'),
        'keep circular_truth=yes and add label_in_input=yes. Whether D1 stands is a codebook decision: the on/off switch exists, but switching it on gives the model the evaluation label. Measured (rerun, validation LV): released two-type setting '
        f'{ab("released_dual_edges")}; released one-type setting {ab("released_spatial_only")}; two types retrained with all-zero input {ab("retrain_zero_input")}; two types retrained with permuted input {ab("retrain_shuffled_input")}; two-type model with zeros at inference only {ab("released_dual_edges", "auroc_input_zeros")}',
        'grail_ablation_arms.tsv', 'rerun (30 epochs as released; seed-to-seed spread is large)')
    for cid in ('42656714-2', '42656714-3', '42656714-5'):
        add('correction', CLAIMS, cid, 'evaluation / new flag', current('ft_feature_claims_resolved.tsv', 'claim_id', cid, 'evaluation'),
            'same wording fix as claim 1 (validation section, rule-derived labels, no 5% filter in the released label code); label_in_input=yes in every arm of these ablations (all use two edge types)',
            'grail_code_evidence.tsv', 'code read')
    c6 = '42656714-6'
    add('correction', CLAIMS, c6, 'comparison_description / reported_values', current('ft_feature_claims_resolved.tsv', 'claim_id', c6, 'comparison_description'),
        'add: the GRAIL-Heart value 0.942 agrees after rounding with the final-model test file and not with the benchmark file (whether it was scored on the same edges as the comparator rows is not confirmed), and only the proposed model reads the edge type (= label); the encoder contrast is confounded with the edge-type input and possibly with a difference between runs. Benchmark script rerun (test RA): GRAIL-Heart as released '
        f'{bm("edge type = label", "input_as_run")}; retrained with all-zero edge type {bm("edge type all zeros", "input_as_run")}; zeros at inference only {bm("edge type = label", "input_zeros")}',
        'grail_benchmark_arms.tsv; grail_reported_vs_released.tsv', 'rerun; reaggregated')
    add('correction', FPAPERS, '42656714', 'notes', current('ft_feature_papers_resolved.tsv', 'pmid', '42656714', 'notes'),
        'replace "L-R edges in the graph encode the same database" by: the edge type given to the model equals the evaluation label on every edge (identity rate 1.0 measured); no L-R edges are added to the graph; ablations ran on 3 sections (2 training, 1 validation)',
        'grail_minimal_check.tsv; grail_code_evidence.tsv', 'rerun')
    df = pd.DataFrame(rows)
    df.to_csv(TABLES / 'grail_ledger_proposals.tsv', sep='\t', index=False)
    print(df[['kind', 'key', 'field', 'current_value']].to_string())


if __name__ == '__main__':
    main()
