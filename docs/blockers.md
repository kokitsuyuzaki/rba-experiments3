# 障害台帳

| ID | 日付 | 対象 | 内容 | 試した復旧 | 次のコマンド | 状態 |
|---|---|---|---|---|---|---|
| B001 | 2026-12-27 | Liu2022 | sc_counts.tsv が GitHub/Zenodo ともに LFS ポインタで欠落 | Zenodo v1.0 zip 確認 | GEO GSE158702 から再構築（必要時） | 回避（sc_norm で実行可能なツールのみ） |
| B002 | 2026-12-27 | 文献取得 | Europe PMC supplementaryFiles が一部PMCで HTML を返す（PMC12072665, PMC10558043, PMC7889871） | 出版社サイトから直接取得（PLOS 成功） | CellChat 補足は Springer static-content から取得 | 一部未解決 |
