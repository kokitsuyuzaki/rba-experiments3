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

## A015（追加検証）で加えた表と列
- `tx1_resource_coverage_key.tsv`: 包含を二方向に分けた。`n_label_contains_list_entry`（リストの項目がラベル付き対の一部。旧 `n_labelled_subunit_containment`）、`n_list_entry_contains_label`（ラベル付き対がリストの項目の一部。DeepCCI の 153 と同じ向き）、`coverage_list_entry_contains_label`。主結果は `n_labelled_key`（同じ構成）。
- `tx1_output_join.tsv`: リストごとに、追加前の出力行、追加後にも存在しスコアが一致した行、新規行、新規行のうちラベル付き対、追加後のスコアを元の収載対に絞ったときの AUROC と追加前の AUROC。
- `tx1_absent_pairs.tsv`: 159 対それぞれの選択手法、送り手・受け手での発現割合、追加後の出力の有無、落ちた段階。
- `tx1_evalset_posthoc.tsv` / `tx1_evalset_posthoc_lists.tsv`: 出力を固定し採点する対だけを変えた事後解析（集合ごとの陽陰数、13 リストの中央値、増減件数、出力の有無だけの AUROC）。集合は独立な反復ではない。
- `tx1_evalset_overlap.tsv`: TF 経路のある 101 対と 1 手法のみ選択の 101 対の重なり。
- `tx1_coverage_correlation_containment.tsv`: 含有を包含で数えたときの含有率と AUROC の Spearman。
- `pilot_keys_trimean.tsv`: CellChat の trimean と mean（固有・共通リスト）を、評価集合ごとに表示名とキーの両方で採点した値と改善、キーと表示名の差。`pilot_keys_scores.tsv` / `pilot_keys_matching.tsv` に `cc_full_mean`、`cc_h_mean` の行が加わった。
- `between_counts.tsv`: `n_studies` は集計対象ごとに決める（その集計に含まれる記録の `study_id` の種類数）。`n_records_not_representative_here` はその集計で代表にならない記録の数。`n_panels_one_record_per_study` は代表記録のパネル数。
- `ledger/ft_between_papers_resolved.tsv`: `supp_checked` を `supp_checked_first_reading`（初回の記録）に改名し、`supp_checked_final` と `supp_checked_final_source`（どの段階で確定したか）を加えた。
- `db_setting_std` の `H_pre`: 論文または公開資料に「同じリストを全手法に与えた」と記載があることを表す。実際に投入された対の一致は `injected_pairs_identity` に別に記録する。
- `recheck4_before_after.tsv`: 今回の確認の前後の値と、値の種類（原著の再現、再実装、事後解析）。
- `scripts/checks/RBA3_a55f8bf_check.py`: 依頼に添付された独立検算スクリプト（標準ライブラリのみ）。`tests/test_recheck4.py` が表との一致を確かめる。

## A016 で加えた表と列
- `tx1_k_only.tsv`: 原著の 5 手法の選択数 k ごとの支持あり・なしの対の数と、k だけを答えにした AUROC。
- `tx1_pairwise_cells.tsv`: リスト × (支持あり側の k, 支持なし側の k) ごとの順位比較の数、追加前後の勝ち点、AUROC 差への寄与（6,320 で割った値）。
- `tx1_pairwise_groups.tsv`: 四区分（複数 / 単独 × 複数 / 単独）と全体。`win_rate_*` は区分内の勝ち点 ÷ 比較数（全体では AUROC）。先頭に 13 リストの算術平均と、主解析の中央値（分解しない）の行。
- `tx1_pairwise_same_k.tsv`: k が同じ対どうしの比較だけ（分母はその数 2,423）。
- `ablation_rates.tsv` の行 `claims: all eligible, one record per study ...`: 対象の全層を、各研究の最上位の層の記録 1 件で数えた感度分析。
- `grail2_all_positive_reference.tsv`: 切片ごとに、すべての辺を陽性と答える参照の指標（モデルは使わない）と、公開の最終モデルのテスト値ファイル。`auprc_average_precision` は scikit-learn の平均適合率。
- `ledger/recheck4/code_audit_overrides.tsv` の新しい項目 `eval_set_identity_across_published_rows`（掲載表の行の間で採点した辺が同じかどうか。`not_confirmed`）。`eval_set_post` の値は `fixed_in_released_script`。
- `ledger/recheck4/code_audit_overrides_history.tsv`: A015 時点の値（`value_fourth_check`）と現行の値（`value_current`）、変更の種類と理由。

