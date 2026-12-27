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
