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
