# SX1: scTensor 2023 シミュレーションの再実行（再現性のみ）

- 目的: 原著 Fig. 3a（E10、30 設定）の AUCPR の傾向が、公開コードの再実行で再現されるかを見る（A010 により再現性の報告に限定）。
- 実行: rikenbit/scTensor-experiments（be6b57c）を `/data/rba3/runs/sx1/` にコピーし、シミュレーションと分解を無改変で実行。330 ジョブすべて ok、失敗 0。scTensor は 5 回中の再構成誤差最小を採用（公開コードの設定）。並べ替え検定を使う4手法は計算時間のため未実行。分解は R 4.4.3・nnTensor 1.4.0・scTensor 2.4.0（別ライブラリ）。
- 評価（A011）: 原著の評価スクリプト `src/roc_auc_bin_f.R`（`ROC_AUC_BIN_F` / `ROC_AUC_BIN_F_sctensor` / `ROCAUCF2` / `AUCPR`）を `/data/rba3/runs/sx1_origeval/` で保存済み出力に無改変で適用。nnTensor 1.4.0 では `recTensor` がスカラー core で `idx = seq_along(dim(S))` = 長さ 0 となり停止するため、評価段階のみ当時版 nnTensor 1.1.5（2021-09-03; `/data/rba3/rlib/r44_nntensor115`）を使用。集計は原著の `aggregateAUCPR_eachCCI`（`scripts/sctensor_exp/sx1_origeval_aggregate.R` → `results/tables/sx1_origeval_aucpr.tsv`）。
- 原著の作図経路: Snakefile `syn_plot_aucpr_e10_merge` → `src/plot_aucpr_merge.R` → `Plot_AUCPR_Merge` → `aggregateAUCPR_merge` → `aggregateAUCPR_eachCCI`。値は真のパターンごと（`AUCPR()` で小数第2位に丸め、NaN 除外）で、`geom_boxplot` の箱は中央値と四分位。算術平均ではない。
- 再実装との照合: `scripts/sctensor_exp/sx1_eval.R`（ROCR、丸めなし、定数スコアは陽性率、単一ラベルは NA）の a_original を小数第2位に丸めると、原著コードの値と全パターンで一致（`scripts/sctensor_exp/sx1_summary.py` が検査）。NaN は 0。
- 解釈するのは a_original のみ。b, c, c2, c3 は表に残すが解釈しない（A010）。正解との対応付け（a）と、正解を使わない成分選択（c2, c3）は別物。

## 結果（a_original、AUCPR）

主たる単位は原著図と同じ真のパターン（構造ごと 45）。設定内平均→15 設定等重みは感度解析。各設定はシミュレーション 1 回で、45 パターンは独立反復ではない。

| 構造 | 手法 | パターン平均（丸めあり） | パターン平均（丸めなし） | 設定平均（丸めなし） | 首位の設定数 |
|---|---|---|---|---|---|
| many-to-many | scTensor | 0.335 | 0.334 | 0.407 | 15/15 |
| many-to-many | 最良の比較手法（Cabello-Aguilar = labelpermutation2） | 0.050 | 0.050 | 0.050 | 0 |
| one-to-one | scTensor | 0.446 | 0.446 | 0.442 | 8/15 |
| one-to-one | Halpern | 0.310 | 0.309 | 0.442 | 7/15 |

- one-to-one の Halpern は真のパターン数 1・3・5 で平均 0.808・0.311・0.207、scTensor は 0.415・0.473・0.437。設定等重みでは 1 パターン設定の比重が 1/3（パターン等重みでは 5/45）になるため、一対一の平均は感度解析で小数第2位まで同じになる（丸めなし: scTensor 0.4417、Halpern 0.4423）。
- 判定: 原著図と同じ単位では、再実行できた4対照の範囲で平均順（scTensor > Halpern > 他）は原著本文の記述（one-to-one で scTensor 最高・Halpern 平均2位、many-to-many で scTensor が上回る）と整合。旧版の「一対一は再現されなかった」は設定等重み平均に基づくもので、撤回して感度解析として別掲。
- MCC: 比較手法の二値判定は並べ替え検定に依存するため算出せず、比較しない。
- 環境差: R 4.4.3、nnTensor 1.4.0（分解）、評価段階のみ nnTensor 1.1.5。シミュレーションは各設定 1 回。
