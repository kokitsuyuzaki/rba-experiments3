# Data dictionary (results/tables)

| file | grain | key columns |
|---|---|---|
| seed/v1/{cases,methods,features}.tsv | seed ledger (instruction appendix) | record_id / id / feature_id; `current_*` start as unverified |
| source/scsr2020_tableS2.tsv | Table S2 row | tool,row; provenance=digitized |
| source/cellcall2021_tableS3.tsv | Table S3 LR row | lr; per-method 0/1; PMID; provenance=reported |
| r185_tableS2_rows.tsv | Table S2 row × LRBase version | in_scsr_LRdb_*, in_lrbase_*, lrbase_sourcedb |
| r185_db_overlap.tsv | LRBase version | sizes, overlap with SCSR LRdb under several denominators |
| cellcall_tableS3_reagg.tsv | method | n_selected, n_supported, rate, Fisher p (recomputed) vs reported |
| liu2022_A3_des_reagg.tsv | tool | DES recomputed vs released |
| liu2022_released_db_conformity.tsv | dataset × tool | exact/subunit/outside CellChatDB counts of released predictions |
| pilot_db_summary.tsv | DB | sizes, key hashes, Jaccard distance |
| pilot_runs.tsv | run | method, db_condition (R/N/H/X), db_id, feature_state, n_injected, n_selected, DES per panel |
| pilot_db_cross.tsv | panel | S_{method}{db}, N_gap, gap_a, gap_b, M_gap, D_gap, I, H_gap, change (§9.2) |
| pilot_db_feature.tsv | panel × feature | S_N0,S_N1,S_H0,S_H1, dN, dH, dH_minus_dN (§5.4) |
| search_hits.tsv / screening_prescreen.tsv / screening_ta.tsv | record | query, flags, TA screening calls |
| ledger/papers.tsv, ledger/panels.tsv | paper / panel | hand-curated audit ledger |
| ledger/ft_between/*, ledger/ft_feature/* | paper / panel / claim | full-text audit outputs (AI-assisted, verified by sampling) |
| collation_panels.tsv | paper × panel × comparison condition | paper_id, panel, db_setting (native_db/pre_harmonized/post_restricted/mixed_H_and_P/partial_some_native/N_and_H_side_by_side/unknown), denominator, claim_type, truth_independence; notes in docs/audits/collation_notes.md |

Conventions: `db_condition` ∈ {R,N,P,H,X,T,L}; `ablation_evidence` ∈ {D1,D2,P,N,U,X}; `provenance` ∈ {reported,digitized,reaggregated,rerun,reimplemented}; `implementation` ∈ {native,patched,common}. NA never replaced by 0.

## A014 で追加した表
- `tx1_rescore_auc.tsv`: 精巣の再採点。1 行 = リスト × 追加（supplement）× 照合（matching）× 欠測の扱い（missing）× スコア × TF 項 × 評価集合。`n_pos_scored` / `n_neg_scored` はスコアのある正例・負例、`ceiling` は同順位固定での AUROC の上限、`n_not_in_list` / `n_in_list_no_output` / `n_output_no_tf_path` は欠測マスクの件数。
- `tx1_rescore_delta.tsv` / `tx1_rescore_summary.tsv`: TF 項の差（リスト内）とその要約。13 リストと共通リストは `list_group` で分ける。
- `tx1_steps.tsv`: 修正の各段階（1 最初の実行、2 同順位固定、3 キー照合、4 LIANA 表記で追加）の中央値。
- `tx1_auc_primary.tsv` / `tx1_db_feature_primary.tsv` / `tx1_resource_coverage_key.tsv`: 主条件を図の読む形に並べた表。A003 の `tx1_auc.tsv` などは上書きしない。
- `tx1_ceiling_check.tsv` / `tx1_wnt_pairs.tsv` / `tx1_coverage_correlation.tsv` / `tx1_fixed101_sets.tsv` / `tx1_fixed101_pairs.tsv`: 天井値の検算、WNT 4 対の投入表記・出力件数・脱落理由、相関、101 対集合の同一性。
- `results/plot_data/tx1_masks.tsv.gz`: 対ごとの欠測マスク。`tx1_lists.tsv.gz`: 各実行に投入したリスト。`tx1_scores_norm/`: LIANA 表記で追加した再実行の出力。
- `pilot_keys_*.tsv`: 腸管試料。評価側キーを独立に作った採点（scores, gaps, sets）、同名異構成（name_vs_composition）、除外行と親複合体（excluded）、複数キーをもつ表示名（ambiguous）、一致行数（matching）、件数（summary）。
- `between_scope_recheck_changes.tsv`: 三度目の確認で変更した 23 パネル。パネル表の追加列: `scope_rechecked`, `db_setting_before_scope_recheck`, `supp_read`, `code_read`, `injected_pairs_identity`, `truth_independent_of_outputs`, `eval_set_fixed_across_methods`, `fig_specific_script`, `run_conditions`, `side_by_side_evidence`。
- `ledger/recheck3/`: `scope_audit_*.tsv`（範囲の確認）、`side_by_side_evidence.tsv`、`version_groups.tsv`（`study_id`, `group_type`）、`version_claim_concordance.tsv`、`version_counts.tsv`、`label_listing_by_definition.tsv` / `label_listing_pairs.tsv`。論文表・主張表の追加列: `study_id`, `version_role`。
