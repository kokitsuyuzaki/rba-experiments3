# 障害台帳

| ID | 日付 | 対象 | 内容 | 試した復旧 | 次のコマンド | 状態 |
|---|---|---|---|---|---|---|
| B001 | 2026-12-27 | Liu2022 | sc_counts.tsv が GitHub/Zenodo ともに LFS ポインタで欠落 | Zenodo v1.0 zip 確認 | GEO GSE158702 から再構築（必要時） | 回避（sc_norm で実行可能なツールのみ） |
| B002 | 2026-12-27 | 文献取得 | Europe PMC supplementaryFiles が一部PMCで HTML を返す（PMC12072665, PMC10558043, PMC7889871） | 出版社サイトから直接取得（PLOS 成功） | CellChat 補足は Springer static-content から取得 | 一部未解決 |
| B004 | 2026-12-28 | ESICCC2023 Fig. 11 | 共通評価リストでの再計算に必要な入力が揃わない: FANTOM5 CAGE（Ramilowski 2015 ExpressionGenes.txt）は fantom.gsc.riken.jp が応答せず（タイムアウト）、proteomics（Rieckmann 2017 proteinGroups.txt）・PBMC 細胞型注釈・CCCbank の 13 DB 変換済み表は ESICCC リポジトリに含まれない。Fig. 11 の再計算スクリプトと数値表もない | FANTOM5 への HEAD 要求（20 s タイムアウト）、ESICCC b6f40b2 の Step5 を読んだ | FANTOM5 の再試行、CCCbank の DB 表の入手 | 未解決（コード読解による照合のみ） |

## B003 scSDNE Fig.5 再実行の入力不足（2026-12-27）
- GSE167297_RAW.tar（sha256 d53bc4f1…）は 5 患者 14 試料のカウント行列のみで細胞型注釈なし。scSDNE リポジトリの data.zip は Git LFS ポインタ（実体 921 MB, oid c382491c…）で取得不可。文献ラベル（Fig.5D ROC）非公開。
- scSDNE 本体は DeepSEM による GRN 推定（GPU 学習）を前提とする（tutorials/demo.ipynb）。
- 対応: 5B/5C の件数照合は、事前指定マーカーによる線維芽細胞・マクロファージ注釈を作り直したうえで実行可能だが、原著注釈との一致は保証されない（provenance=rerun, implementation=patched と明記）。5D の AUC は再現不能（ラベル非公開）として記録。優先度は CellCall/R185/Liu の後。
