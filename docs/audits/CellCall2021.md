# CellCall2021 — CellCall (Zhang et al., NAR 2021, doi:10.1093/nar/gkab638)

- PMC8421219。補足 `Supplementary Tables.xls`（Table S3: 159 行）。
- 比較設定（Methods 原文）: 「All the methods were applied ... using their own default parameters ... the 1,141 L–R interactions from the dataset embedded in CellCall were used for the other four methods」→ **DB条件 = 事前統一（pre_harmonized, H）**。ただし CellCall は L–R–TF 軸を使うため、他手法に与えたのは LR 部分のみ（下流情報は CellCall 固有）。
- 評価ラベル: 著者による文献キュレーション（規則 i–iii）。対象は 5 手法の選択結果の和集合 159 ペアのみ → 経路C「予測後に選ばれた候補だけの文献調査」に該当。未選択ペアは調査されていない。

## 独立再集計（2026-12-27, scripts/cellcall_tableS3.py）
- 選択数・支持数・支持率: 5 手法とも報告値と厳密一致（47/41, 54/44, 42/33, 63/35, 70/22）。
- Fisher p（CellCall 対 各法）: iTALK 3.7e-4, SCSR 1.55e-9 は一致。**CellPhoneDB 0.586 / CellChat 0.396 と再計算され、本文（CellPhoneDB 0.396 / CellChat 0.586）と入れ替わっている** → 判定「差異あり」。理由は推測しない。
- 二値スコアでの AUC（和集合上）: 0.722 / 0.716 / 0.653 / 0.547 / 0.339 で報告 AUC（0.731/0.725/0.680/0.691/0.586）より低い → Fig. 6C は連続スコアを用いたと考えられる。未選択ペアのスコアの扱い（ROC の分母）は未確認 → 再実行で復元する。
- 和集合 159 のうち 101 は単独手法の選択。SCSR 単独 65 中 20、iTALK 単独 32 中 11 が支持。

## 次
- 原データ（ref 42 ヒト精巣 scRNA-seq）と CellCall 同梱 1,141 LR を取得し、5 手法を再実行して Fig. 6C ROC を復元。共通候補内の TF項 ON/OFF（CellCall の下流乗数=1）。DeepCCI（04）・TFActProfiler との標本・文献の共通性を実測。

## 再実行（2026-12-27）
- CellCall commit c40f1e6（2021-07-07, 出版前最後）。環境パッチ: NAMESPACE の enrichplot::plot_grid → cowplot::plot_grid（作図のみ, patches/CellCall2021/README.md）。
- 入力: パッケージ同梱 example_Data（366 細胞, ST/SSC/SPGing/SPGed の 4 型, Wang 2018 精巣由来と README 記載）。原著 Fig.6 は 15 細胞型の全データで実行されており、入力が異なる。README 既定パラメータ（TransCommuProfile: pValueCor 0.05, CorValue 0.1, p.adjust 0.05, median, probs 0.75, weighted, IS_core TRUE）。
- ST→SSC で expr_l_r>0 は 39 対。Table S3 の CellCall 選択 47 対のうち 39 対と一致し、余分はゼロ。欠けた 8 対（AMH–BMPR1B, BMP8B–BMPR1A/1B/2, EFNB1/2–EPHB4/6）は全データとの差による可能性があるが、確認できない（推定で埋めない）。
- 159 行の文献ラベルに対する再実行連続スコアの AUC = 0.677（原著本文 0.731）。非選択行は同点 0 のため原著 ROC とは比較不能。`results/tables/cellcall_rerun_example.tsv`、図元 `results/plot_data/cellcall_tableS3_with_rerun_score.tsv`。
- 監査上の主要点は不変: (i) 比較は CellCall の 1,141 LR を他 4 手法へ事前投入（H）、(ii) 正解は各手法選択の和集合に対する事後文献キュレーション（経路C; 非選択の LR は評価対象外）、(iii) Fisher p の CPDB/CellChat 入れ替わり。

## 評価標本・ラベルの他論文での再利用（2026-12-27）
- DeepCCI（2023, Data S6）: 159 行・79 正例・CellCall 列が Table S3 と完全一致。他手法列は DeepCCI 側で再実行（iTALK 22, SCSR 93, CellChat 49 等）だが評価行は CellCall 論文の 5 手法和集合に固定。
- TFActProfiler（2026, Fig.2G–H）: "Following prior work [CellCall, VGAE-CCI]"。prior ファイル（LR, literature）は非公開。詳細 docs/audits/TFActProfiler2026.md。
- 台帳: results/tables/leakage_ledger.tsv
