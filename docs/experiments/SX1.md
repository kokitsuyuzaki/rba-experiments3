# SX1: scTensor 2023 シミュレーションの再実行（再現性のみ）

- 目的: 原著 Fig. 3a（E10、30 設定）の AUCPR の傾向が、公開コードを無改変で再実行して再現されるかを見る（A010 により再現性の報告に限定）。
- 実行: rikenbit/scTensor-experiments（be6b57c）を `/data/rba3/runs/sx1/` にコピーし、330 ジョブ（scTensor 5 回 × 30 設定 + 比較手法）がすべて ok、失敗 0。scTensor は 5 回中の再構成誤差最小を採用（公開コードの設定）。並べ替え検定を使う4手法は計算時間のため未実行。
- 評価: `scripts/sctensor_exp/sx1_eval.R` → `results/tables/sx1_sctensor_eval.tsv`。解釈するのは scheme `a_original`（真パターンごとに CaH の AUCPR 最大値）のみ。b, c, c2, c3 は表に残すが解釈しない（A010）。

## 結果（a_original、AUCPR、真パターン平均→設定ごと）

| 構造 | scTensor 平均（範囲） | 最良の比較手法 平均 | scTensor 1位の設定数 |
|---|---|---|---|
| many-to-many | 0.407（0.118–0.895） | 0.050（Cabello-Aguilar / labelpermutation2） | 15/15 |
| one-to-one | 0.442（0.198–0.689） | 0.442（Halpern） | 8/15 |

- 原著本文: one-to-one では scTensor が最高、Halpern が平均で2位。many-to-many では scTensor が平均で上回る。
- 判定: many-to-many の傾向は再現。one-to-one の順序（scTensor > Halpern）は再現されず、平均は同値（差 ±0.02 以内）。Halpern は 1 パターンの設定で強い（0.56–0.93）。
- MCC: 比較手法の二値判定は並べ替え検定に依存するため算出しておらず、比較しない。
- 環境差: R 4.4.3、nnTensor 1.4.0（原著実験と異なる）、scTensor 2.4.0 は 2021-10-26 の Bioconductor コミットから別ライブラリに導入。シミュレーションは各設定1回。
