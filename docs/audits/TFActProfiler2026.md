# TFActProfiler2026 — Sugimoto et al., NAR 2026 (doi:10.1093/nar/gkag897, PMC13575427)

全手法と同じ規則で監査する（開発関与の有無は本人確認前に確定しない。動機を推測しない）。

## 資料
- 本文 XML（Europe PMC）。補足は Europe PMC で HTTP 500（未取得）。GitHub HikaruSugimoto/tfactprofiler 213e0d7（例題のみ、ベンチマークコードなし）。Zenodo 20779282 `supplement.py`（md5 a38b6e24…）にベンチマーク全体のコード。
- 入力 `GSE106487_RAW/cellclass.csv`、`lr_prior2.csv`、`database/ppi_omnipath.csv` は非公開。

## Fig. 2G–H（ST→SSC 文献 LR の回収）
- 主張: "augmentation with TF activities estimated by TFActProfiler consistently improved the AUC relative to both (i) LR inference without TF activity information and (ii) ... CollecTRI"（Results）。"To isolate the contribution of downstream TF activity"（Methods）。
- コード（supplement.py L628–744）:
  1. 13 資源それぞれに **評価用 LR 全対（prior_lr_pairs）を追加**してから LIANA rank_aggregate（L668）。本文は「欠けている資源に補った」と記すが、コードは全資源に追加。
  2. ST→SSC の結果と prior を outer join し、**prior にない対は literature=0（陰性）**（L673–676）。未調査対を陰性扱い。
  3. TF 条件は受容体→TF の経路がある LR のみ（inner join, L719–721）で AUC を計算。**TF なし条件（B 全体）と TF あり条件（out1）で評価集合が異なる**。
- アブレーション判定: TF ON/OFF は同一手法内の比較だが評価対象の LR 集合が同時に変化 → **P（confounded_ablation）**。D1 ではない。
- 経路: B（CellCall と同一標本・同系ラベル）、C（未調査を陰性）、D（評価対を全資源へ投入）。A は未解決。
- 再実行: cellclass/lr_prior2/ppi_omnipath 非公開のため原著再現は不能。再構成（GSE106487 の細胞型注釈、CellCall Table S3 を prior とみなす, OmniPath 現行版）での TF ON/OFF を同一評価集合で行う計画（provenance=reimplemented, 原著値と混ぜない）。

## TX1 再実装の結果（2026-12-27, docs/amendments.md A003 で事前固定）
- 表: `results/tables/tx1_auc.tsv`（全条件）, `tx1_delta.tsv`（ΔTF）, `tx1_db_feature.tsv`（ΔN/ΔH）。スコア: `results/plot_data/tx1_scores/`。
- データは CellCall 同梱の 366 細胞（4 型）で原著の全データではない。PKN は OmniPath 現行版。ラベルは CellCall Table S3。**原著値の再現ではない**。
- lrscore, 13 資源の中央値:
  - 原著コード経路（評価対を全資源に投入・未調査=陰性・TF 条件は経路のある受容体のみ）: AUC TF なし 0.673 → TFActProfiler 0.638（ΔTF 中央値 −0.033, 13 資源中 12 で < −0.02）、CollecTRI 0.637。
  - 評価集合を固定（fixed_path: 両 TF 網で経路がある 159 ラベル対, 全条件同一）: ΔTF −0.077（全資源同値）。
  - 評価対を投入しない（固有資源の被覆のまま）: orig ΔTF +0.006、fixed159 ΔTF +0.077（10/13 で > +0.02）。
  - 評価対の投入だけで TF なし AUC 中央値 0.359 → 0.673（経路D の効果が TF 項の増分より大きい）。
- 評価対を全資源へ投入すると、対ごとのスコア（LRscore）は資源に依存しないため、fixed 集合では 13 資源の AUC・ΔTF が同一になる（資源比較は被覆の比較に帰着）。
- 共通集合 H（13 資源すべてに含まれる LR）は 10 対のみで退化。ΔH は参考値に留める（事前規則どおり除外はしないが解釈しない）。
- 結論（この再実装の範囲）: TF 項の増分の符号は、評価対の投入と評価集合の定義で反転する。原著 Fig.2H の「一貫した改善」は、TF 有無で評価集合が異なる設計に依存している可能性がある（原著データ・PKN 非公開のため確認不能）。原著判定は P（confounded_ablation）のまま。
