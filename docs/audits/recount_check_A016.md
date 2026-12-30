**この点検は AI エージェントが行ったものであり、独立した人による査読・検算ではない。**

# A016 数値点検（99a71c8 以降に変更された記述と、精巣ベンチマークの順位比較による分解）

- 実施日: 2026-12-30（09:40–10:00 UTC ごろ）。
- 対象: `git diff 99a71c8` で変更のあった `manuscript/manuscript.md`、`manuscript_jp.md`、`figure_legends.md`、`figure_legends_jp.md`、`supplementary_methods.md` の記述と、`manuscript.md` の「To see which rank comparisons carry the rise」の段落およびその日本語版。
- 方法: 既存のファイルは編集していない。解析スクリプトは再実行していない。GPU は使っていない。自作の点検コードは `/tmp/claude-1000/s/632949861234/scratchpad/verify5/`（`testis.py`、`lit.py`、`grail.py`、`grail2.py`、`enjp.py`、`prov.py`、`rows.py`、`built.py`、`built2.py`）にあり、`/data/conda/envs/rba3-py/bin/python -I` で実行した。既存の `scripts/` のコードは読んだだけで、import していない。
- 分類: 一致 / 不一致 / 数え方による差 / 確認不能。数値を合わせるための調整はしていない。

## 0. 点検中に原稿が書き換わったこと（重要）

点検の途中（09:58:15 UTC）に、`manuscript.md`、`manuscript_jp.md`、`figure_legends.md`、`figure_legends_jp.md` が別の作業で更新された。以下の結果は、更新後の状態（sha256 の先頭: manuscript.md `7009de7b0168cc29`、manuscript_jp.md `07236fe9bd262bbd`、figure_legends.md `857b420a30bedb51`、figure_legends_jp.md `ba797d40288f499f`、supplementary_methods.md `01f190f6e2e90dc3`）に対して取り直したものである。この時点で `manuscript.docx`（09:54:04）と `manuscript_jp.docx`（09:55:09）は原稿より古く、第 6 項の不一致はここから生じている。この後に原稿がさらに変わった場合、本点検はその変更を含まない。

## 集計

| 分類 | 件数 |
|---|---|
| 一致 | 56 |
| 不一致 | 2（どちらもビルド済み docx が原稿より古いこと。数値そのものの食い違いはなし） |
| 数え方による差 | 4 |
| 確認不能 | 2 |

第 4 項（由来の書き方の残り）は上の件数には含めず、別に一覧にした（残っている箇所 5 種類、履歴として意図的に残っているもの 1 種類）。

## 1. 精巣ベンチマークの分解（13 件、すべて一致）

`results/tables/source/cellcall2021_tableS3.tsv`（159 対、選択列 5 本）と、`results/plot_data/tx1_scores/liana_<list>_supp0.tsv`（追加前）および `results/plot_data/tx1_scores_norm/liana_<list>_supp1.tsv`（追加後）の `lrscore` から、有理数（Fraction）で再計算した。対の照合は組成キー、出力のない対は共通の床値で同順位とした。

| # | 記述 | 再計算値 | 分類 |
|---|---|---|---|
| T1 | 選択数だけをスコアにした AUROC 0.73（補足方法 0.726） | 0.726187 | 一致 |
| T2 | 79 × 80 = 6,320 通り | 79、80、6,320 | 一致 |
| T3 | 13 リストの平均 0.633 → 0.767（+0.134） | 0.633228 → 0.767089（+0.133861） | 一致 |
| T4 | 中央値 0.64 → 0.77（補足方法 0.637 → 0.767） | 0.636551 → 0.767089 | 一致 |
| T5 | 複数手法 対 1 手法: 3,128 通り、+0.140 | 3,128、+0.139764（勝率 0.668 → 0.950、13 リストで正） | 一致 |
| T6 | 逆向き: 396 通り、−0.019 | 396、−0.019304（0.497 → 0.189、13 リストで負） | 一致 |
| T7 | 複数 対 複数: 552 通り、−0.005 | 552、−0.004990（0.592 → 0.534、正 2 / 負 11） | 一致 |
| T8 | 1 手法 対 1 手法: 2,244 通り、+0.018 | 2,244、+0.018391（0.619 → 0.671、正 10 / 負 2、変化なし 1） | 一致 |
| T9 | 四つの寄与の和が各リストの変化に等しい | 13 リストすべてで有理数として厳密に等しい。平均の和 0.133861 | 一致 |
| T10 | 同じ選択数どうし 2,423 通り、0.615 → 0.657、上昇 9 / 低下 4 | 2,423、0.615226 → 0.657037、9 / 4 | 一致 |
| T11 | `tx1_pairwise_groups.tsv`、`tx1_pairwise_same_k.tsv`、`tx1_pairwise_cells.tsv`、`tx1_k_only.tsv` | 再計算との最大差 2.8e−17。cells の和は各リストの変化に一致（208 行） | 一致 |
| T12 | `table_S80`–`S83.tsv` | それぞれ上の 4 表とバイト単位で同一 | 一致 |
| T13 | 補足方法の表（勝率、+0.1398 / −0.0193 / −0.0050 / +0.0184 / +0.1339、k ごとの対数 33/68、13/5、16/5、17/2） | すべて再計算と一致 | 一致 |

## 2. 文献の件数（9 件、すべて一致）

`ledger/ft_feature_papers_resolved.tsv`（336 行）と `ft_feature_claims_resolved.tsv`（1,471 行）から再集計した。判定できる主張は D1・D2・P・N、直接は D1・D2 とした。

| # | 記述 | 再集計値 | 分類 |
|---|---|---|---|
| L1 | 主解析 195 報、983 件 | stratum = main: 195 記録、983 件 | 一致 |
| L2 | 著者受理稿で読んだもの 6 報 | main のうち version_read = author_manuscript: 6 | 一致 |
| L3 | 先にプレプリントで読み、後で刊行版と照合 3 報 | main のうち version_read = preprint かつ published_checked_posthoc = True: 3 | 一致 |
| L4 | 276 記録、290 / 1,215（23.9%） | 276、1,378 件中 判定可 1,215、直接 290（0.2387） | 一致 |
| L5 | 261 研究、270 / 1,133（23.8%） | study_id 261 個。区分の順（main → 査読済みだがプレプリントのみ → プレプリント・その他 → 抄録のみ）で最上位の記録を自分で選び直しても、version_role = representative でも 261 記録、判定可 1,133、直接 270（0.2383）。同じ区分に 2 記録ある研究は 1 つ（S17、プレプリント 2 件） | 一致 |
| L6 | 主解析 221 / 906 | 221 / 906（0.2439） | 一致 |
| L7 | 57 = プレプリント 55 + その他 2、286 件中 24.1%、56 研究で 24.6% | 55 + 2、69 / 286 = 0.2413、56 研究、`ablation_rates.tsv` の 69 / 281 = 0.2456 | 一致 |
| L8 | 抄録のみ 20 報、59 件、判定可 0 | 20、59、0 | 一致 |
| L9 | `ablation_rates.tsv` の該当行（main、preprints and other、all eligible、one record per study） | n_papers、n_claims、D1、K、direct がすべて再集計と一致 | 一致 |

## 3. コード監査の節（一致 29、数え方による差 2、確認不能 2）

再実行の値は保存済みの表（`grail_ablation_arms.tsv` の epoch_kind = selected_by_released_rule・auroc_input_as_run、`grail_benchmark_arms.tsv`、`grail_benchmark_rerun_all_methods.tsv`）から集計し直した。公開ファイルの値は、読み取り専用の clone（`/data/rba3/src/recheck3_scope/42656714/code`、HEAD = b876f4c）の `outputs/ablation/combined_results.csv`、`outputs/benchmark_final/benchmark_results_20260111_073044.csv`、`outputs/final_model/test_metrics.yaml` を直接読んで確かめた。

| # | 記述 | 値と出所 | 分類 |
|---|---|---|---|
| G1 | ラベルを辺の種類に: 0.81（0.68〜0.89）、8 シード | 0.8121（0.6751〜0.8917）、8 | 一致 |
| G2 | すべて 0 の入力で学習: 0.72（0.62〜0.80） | 0.7180（0.6218〜0.7959） | 一致 |
| G3 | 一種類のモデル: 0.70（0.56〜0.81） | 0.6984（0.5578〜0.8094） | 一致 |
| G4 | ラベルの設定が 8 シードすべてで最高 | 並べ替え入力の条件を含む 4 条件の中でも 8 / 8 | 一致 |
| G5 | ベンチマーク、公開のまま: 0.94（0.87〜0.99）、4 シード | 0.9449（0.8723〜0.9894）、4 | 一致 |
| G6 | すべて 0 で学習: 0.65（0.50〜0.73） | 0.6457（0.4985〜0.7258） | 一致 |
| G7 | 比較手法 4 種の平均 0.81〜0.84 | GCN 0.8056、single-task GAT 0.8303、GraphSAGE 0.8396、MLP 0.8409 | 一致 |
| G8 | 個々の実行では 0.79〜0.88（09:58 の版で追加） | 最小 0.7937（MLP、シード 123）、最大 0.8818（MLP、シード 42） | 一致 |
| G9 | 推論時だけ 0: 0.63（補足方法 0.629、0.450〜0.774） | 0.6289（0.4496〜0.7745） | 一致 |
| G10 | 4 シードのどれでも 5 モデル中 1 位、すべて 0 では最下位 | 公開のまま: 4 / 4 で 1 位。すべて 0: 4 / 4 で 5 位 | 一致 |
| G11 | 比較手法の値は二つの条件で同じ（補足方法は「小数第 4 位まで等しい」） | 条件間の差の最大は 2.2e−7。小数第 4 位までは等しいが、ビット単位では同一でない。本文の「同じ」は補足方法の書き方より強い | 数え方による差 |
| G12 | パラメータ差 2,304（1,469,683,770 と 1,469,686,074） | 1,469,686,074 − 1,469,683,770 = 2,304。clone の combined_results.csv の n_params とも一致 | 一致 |
| G13 | 右心房 45,568 辺、陰性 302 | `grail_graphs.tsv`: 45,568 − 45,266 = 302 | 一致 |
| G14 | SP 54,974 辺、陰性 6 | 54,974 − 54,968 = 6 | 一致 |
| G15 | 左心室 63,688 辺（96.8% が陽性） | 63,688、0.96780 | 一致 |
| G16 | 共通の遺伝子名 522、同じ列 6 | `grail_gene_order.tsv` の RA 行: 522、6 | 一致 |
| G17 | 陽性の割合 97%〜99.99% | 6 切片で 0.96780（LV）〜0.99989（SP） | 一致 |
| G18 | 全陽性の参照: 正解率 0.99989、F1 0.99995、ファイルは 0.99936 と 0.99968、AUROC 0.5 対 0.94（補足方法 0.999891、0.999945、0.999363、0.999682、0.999993） | 54,968 / 54,974 = 0.9998909、F1 = 0.9999454。yaml: 0.9993633、0.9996816、AUROC 0.9425469、AUPRC 0.9999932。`grail2_all_positive_reference.tsv`（= table_S84）とも一致 | 一致 |
| G19 | 0.9425 / 0.942547 / 0.9765 | 表の reported_value 0.9425、yaml 0.9425468758、benchmark csv 0.9765306358 | 一致 |
| G20 | 0.586 と 0.862 が公開ファイルと丸めの範囲で一致。再実行 0.62 と 0.88 | csv: 0.5861481、0.8619513。シード 42（clone の config の seed）の再実行: 0.6206、0.8835 | 一致 |
| G21 | 規則ベースの 2 手法 0.62 と 0.43 → 1.00 と 0.77（補足方法 0.6241、0.4294、1.000、0.772） | `grail_baseline_rescoring.tsv`: 0.624118 → 1.000000、0.429385 → 0.772472。公開のままの再実行は csv の値と全桁一致 | 一致 |
| G22 | 掲載表の比較手法 6 行が比較用スクリプトの結果ファイルと一致 | `grail_reported_vs_released.tsv`: 6 手法 × 4 指標がすべて丸めで一致 | 一致 |
| G23 | 6 切片のどれか 1 枚の全辺で評価したと仮定すると、整合するのは SP だけ | 自作の整数探索: yaml の正解率・適合率・再現率を 1e−12 で再現する (TP, FP, FN) は SP の (54,938, 5, 30) だけ。他の 5 切片には解がない | 一致 |
| G24 | 補足方法の表の残りの行（0.706、0.713、0.698、0.694、0.584（0.470〜0.675）、0.841 / 0.840 / 0.830 / 0.806） | 0.7061（0.5966〜0.7790）、0.7128（0.5770〜0.7868）、0.6982（0.5999〜0.7730）、0.6936、0.5836（0.4704〜0.6746）、0.8409 / 0.8396 / 0.8303 / 0.8056 | 一致 |
| G25 | 図 8 の元データ `fig8_a.tsv`（32 行）、`fig8_b.tsv`（24 行）、`fig8_c.tsv`（3 行） | a、b は元の表との差 0。c は 0.9425、0.942547、0.976531 | 一致 |
| G26 | 30 エポック、8 シードと 4 シード、公開のシード | clone: `ablation_study.py` の既定 30、`configs/ablation.yaml` の seed 42。表のシード数 8 と 4 | 一致 |
| G27 | 「最終モデルの 200 エポックの学習」 | clone の `configs/default.yaml` は n_epochs: 200。一方、`grail_run_identification.tsv` によれば論文の表は 125 エポック、公開ログは 84 と 125 エポック。200 は設定ファイルの値であり、論文や公開ログの値ではない | 数え方による差 |
| G28 | `main_audit_table.tsv` 13 行目の数値（0.81 対 0.72、0.94 対 0.65、0.81-0.84、0.942547、0.9765、0.62 / 0.43 → 1.00 / 0.77） | 上の再集計と一致 | 一致 |
| G29 | 公開チェックポイントは SP で 0.8755、どの切片でも 0.9425 にならない | `grail_run_identification.tsv`、`grail_saved_weights_arms.tsv` の値と一致（表との照合のみ。推論は再実行していない） | 一致 |
| G30 | 凡例「点線は AUROC 0.5」（09:58 の版で追加） | `fig8.png` を目視。3 パネルとも 0.5 に点線がある | 一致 |
| G31 | 公開ファイルの値（表の released_value 列） | clone の 3 ファイルを直接読んだ値と一致 | 一致 |
| G32 | 再実行の AUROC そのもの（学習のやり直し） | GPU の学習が必要で、指示により実行していない。保存済みの表の集計だけを確かめた | 確認不能 |
| G33 | 論文の掲載値（0.586、0.862、0.9425、0.624、0.429 など）が論文の表にそのとおり載っていること | 論文本文は今回開いていない。`grail_reported_vs_released.tsv` の reported_value 列との一致だけを確かめた | 確認不能 |

## 4. 由来の書き方の一貫性（全一覧）

対象: `manuscript/*.md`、`table_S3`・`S7`・`S71`・`S79`・`S85`、`results/tables/main_audit_table.tsv`、`ledger/recheck4/code_audit_overrides.tsv`、`results/tables/grail_*.tsv`、`scripts/grail/ledger_proposals.py`。語句の検索（another run、different section、different edges、not across、identif、came from、equals、SP、0.9425、旧カテゴリ名など）に加え、PMID 42656714 の行を全文で読んだ。

### 4a. 意図した状態になっている箇所

- `manuscript.md` 第 8 節、`manuscript_jp.md` 第 8 節、両方の図 8 凡例、限界の項（`manuscript.md` 620 行付近「could not be identified」）、`supplementary_methods.md` 451 行と 489–491 行: 掲載値の由来は「確定していない」、SP は「1 枚の全辺で評価したという仮定のもとで整合」、「別々の辺で採点されたとは結論しない」。台帳の 4 項目は別々に書かれている。旧文（「equals a result file of another run」「is a coincidence」）は残っていない。
- `code_audit_overrides.tsv`（= `table_S79.tsv`、バイト単位で同一）: 2 行目 `eval_set_post = fixed_in_released_script`、8 行目「fixed inside the released benchmark script」、9 行目 `eval_set_identity_across_published_rows = not_confirmed` が別の行になっている。5、6、22 行目は「agrees after rounding」「not identified」「not confirmed」。
- `table_S3.tsv` 294 行目、`table_S7.tsv` 61–69 行目、`main_audit_table.tsv` 13 行目、`grail_run_identification.tsv`（= `table_S71.tsv`）1、2、9 行目の結論: いずれも「仮定のもとで整合」「not identified」。
- 旧カテゴリ値 `fixed_in_released_script_not_across_published_rows`: 現行の値としては、指定されたどのファイルにも残っていない。

### 4b. 履歴として意図的に残っている箇所

- `manuscript/tables/table_S85.tsv`（= `ledger/recheck4/code_audit_overrides_history.tsv`）の `value_fourth_check` 列: 2 行目「another run and test section than the comparator rows」、3 行目「equals the final-model test file, whose counts fit section SP only」、4 行目「not fixed across the rows of the published table (proposed-method row from another run and section)」、6 行目 `fixed_in_released_script_not_across_published_rows`、7 行目「equals the released final-model test file」、8 行目「equals the released benchmark file」。四度目の点検の値を記録する列であり、`reason` 列に撤回したことが書かれている。指定外だが `docs/amendments.md` 191 行と 237 行にも旧カテゴリ名が経過として出てくる。

### 4c. 断定または結合した書き方が残っている箇所

1. `results/tables/grail_before_after_rows.tsv` 2 行目（生成元 `scripts/grail/before_after_rows.py` 14 行目）、after 列: 「fixed in the released script, not across the published rows; labels are a per-edge expression rule」。スクリプト内で固定という事実と、掲載表の行の間のことが一つの項目に結合され、「行の間では固定でない」と断定している。意図した状態は「行の間で同じかどうかは確認できていない」を別項目にすること。
2. 「i.e. the benchmark-script model」（実行時間の行が比較用スクリプトのモデルに由来すると断定）:
   - `results/tables/ledger/recheck4/code_audit_overrides.tsv` 11 行目、`manuscript/tables/table_S79.tsv` 11 行目: 「The GRAIL-Heart time agrees with the released benchmark file, i.e. the benchmark-script model, while its accuracy row …」
   - `manuscript/tables/table_S3.tsv` 295 行目（notes）、`results/tables/ledger/ft_between_panels_resolved.tsv` 295 行目: 同文。
   - `manuscript/tables/table_S85.tsv` 8 行目の `value_current` 列（現行値の側）: 同文。
   - `results/tables/grail_ledger_proposals.tsv` 15 行目、`scripts/grail/ledger_proposals.py` 97 行目: 「the GRAIL-Heart time 0.11 s equals the benchmark file (0.1077 s), i.e. the benchmark-script model」。ここでは「equals」も残っている（0.11 と 0.1077 は丸めで一致するだけで、`grail_reported_vs_released.tsv` では切り捨てでは不一致）。
3. `results/tables/grail_ledger_proposals.tsv` 2 行目、`scripts/grail/ledger_proposals.py` 61 行目、verification_status: 「that this script produced the published comparator rows is supported by exact agreement of the two rule-based rows with the released file」。全桁の一致は再実行と公開ファイルの間のもので、掲載表とは丸めの範囲の一致である。掲載表の比較手法の行をこのスクリプトが出した、という由来の主張になっている。
4. `results/tables/grail_ledger_proposals.tsv` 5 行目と 8 行目、`scripts/grail/ledger_proposals.py` 76 行目: 提案値が「internal rule-derived labels; fixed inside the released script; identity across the published rows not confirmed」を一つの値にまとめる案のままである。断定ではないが、「別々の項目」という意図した状態とは形が異なる。
5. `results/tables/grail_run_identification.tsv` 4 行目、`manuscript/tables/table_S71.tsv` 4 行目、status 列: 「public checkpoint = weights behind the top-level file (rerun agreement)」。SP 1 切片での AUROC の一致（差 0.0e+00）から重みを等号で同定している。同じ表の 1、2 行目は「1 枚の全辺で評価したと仮定すると」と条件を付けているのに、この行には条件がない。

### 4d. 由来の主張ではないが気づいた古い記述

- `manuscript/tables/table_S3.tsv` 294 行目、`ft_between_panels_resolved.tsv` 294 行目の notes: 「Truth = the curated DB GRAIL-Heart is trained on.」はコード監査前の注記のままで、同じ行の `ground_truth_source`（辺ごとの発現規則であり、対ごとの外部の正解ではない）と合わない。同じ行の `per_method_inputs` も監査前の文のままである。
- `results/tables/grail_before_after_rows.tsv` 5 行目、kind 列: 掲載値 0.9425 と公開ファイルの比較が「reproduction of an original analysis (released file)」に分類されている。note 列は「run, weights and split not identified」で、分類名のほうが強い。

## 5. 英語版と日本語版（2 件、一致）

| # | 対象 | 結果 | 分類 |
|---|---|---|---|
| E1 | `manuscript.md` と `manuscript_jp.md`: 第 8 節の 7 段落、精巣の分解の段落、195 報の文、276 記録の文（結果と方法）、考察、限界、方法の GRAIL-Heart の文 | 数字はすべて一致。機械的な比較で出た差は、英語の数詞（two、three、four、six、one half）と日本語の数字表記の違いだけ | 一致 |
| E2 | `figure_legends.md` と `figure_legends_jp.md` の図 8 | 63,688、8、2,304、45,568、302、4、0.9425、0.942547、0.9765、0.5 が一致 | 一致 |

## 6. ビルド済みファイル（一致 3、不一致 2、数え方による差 2）

| # | 対象 | 結果 | 分類 |
|---|---|---|---|
| B1 | `manuscript.docx`（09:54:04）を pandoc で平文に変換。第 8 節の数値、精巣の分解、文献件数の文字列 43 個 | すべてある（アポストロフィが曲線の引用符になる違いだけ） | 一致 |
| B2 | `manuscript_jp.docx`（09:55:09）。同じ 43 個 | すべてある | 一致 |
| B3 | `supplementary_tables.xlsx`（09:54:03）の Table S3、S7、S71、S79〜S85 | 行数は対応する tsv と同じ。旧カテゴリ名と「another run」は S85（履歴）だけにある | 一致 |
| B4 | `manuscript.docx` が原稿より古い | 下の「不一致の詳細」1 | 不一致 |
| B5 | `manuscript_jp.docx` が原稿より古い | 下の「不一致の詳細」2 | 不一致 |
| B6 | xlsx のシート数「85」 | シートは 86 枚（Index 1 枚 + Table S1〜S85 の 85 枚、番号の欠けなし）。索引 tsv は 85 行 | 数え方による差 |
| B7 | docx 内の図 8 の説明文 | 本文はあり、画像も 8 枚ある。平文への変換では「Figure 8 |」「図 8 |」の接頭部が出ない。図 1〜7 も同じ | 数え方による差 |

## 不一致の詳細

1. **`manuscript/manuscript.docx`（09:54:04）が `manuscript.md`・`figure_legends.md`（09:58:15）より古い。** 原稿にあって docx にない文:
   - `manuscript.md` 479 行: 「The public data hold six heart sections, which we rebuilt into graphs with the released code.」
   - `manuscript.md` 491 行: 「The same section selects the epoch, so these are validation values and not test values.」
   - `manuscript.md` 496 行: 「had means between 0.81 and 0.84 (single runs 0.79 to 0.88)」。0.79 と 0.88 は `grail_benchmark_rerun_all_methods.tsv` の最小 0.7937、最大 0.8818 と一致しており、原稿の数値自体は正しい。
   - `figure_legends.md` 156 行: 「The dotted line marks an AUROC of 0.5.」
   - docx に残っている旧文の例: 「gave 0.81 to 0.84」「the reruns below did not reproduce them」。第 8 節の 6 段落のうち 2 段落だけが現行の原稿と同一。
2. **`manuscript/manuscript_jp.docx`（09:55:09）が `manuscript_jp.md`・`figure_legends_jp.md`（09:58:15）より古い。** 原稿にあって docx にない文:
   - `manuscript_jp.md` 434 行: 「公開データには心臓の切片が 6 枚あり、公開コードでそれぞれをグラフに再構築した。」
   - `manuscript_jp.md` 450 行: 「平均は 0.81〜0.84 だった（個々の実行では 0.79〜0.88）。」
   - `figure_legends_jp.md` 122 行: 「点線は AUROC 0.5 を示す。」

どちらも docx を作り直せば解消する種類の不一致である。`manuscript.pdf`（09:54）と `manuscript_jp.pdf`（09:55）も原稿より古いが、中身は点検していない。数値どうしの食い違い（原稿と表、英語と日本語、表と再計算）は見つからなかった。

## 点検していないこと

- 再実行の学習そのもの、公開チェックポイントでの推論（G29、G32）。
- 論文本文の掲載値（G33）。
- 補足方法の変更されていない文（公開チェックポイントの 6 切片をまとめた 0.861 / 0.773 / 0.689、46 辺のグラフなど）。
- `scripts/grail2/`、`/data/rba3/runs/grail_A016`、`results/tables/grail2_*.tsv` のうち `grail2_all_positive_reference.tsv` 以外（未完の作業として対象外）。
- PDF の中身、図 1〜7。
