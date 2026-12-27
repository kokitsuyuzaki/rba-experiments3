# 採否フロー（2026-12-27 時点）

1. 検索（docs/search_log.tsv）: between 式 581 PMID、feature 式 3,724 PMID（PubMed / Europe PMC TITLE_ABS）。和集合 3,806。
2. 機械的プレスクリーン（scripts/lit_abstracts.py; 判定ではなく優先度付け）: between 式の全件 + (CCI語 ∧ (開発語 ∨ 比較語) ∧ 非レビュー) + タイトルにCCI語 → スクリーニング母集団 1,471。残り 2,335 は未読（限界として記録。全文監査の引用追跡で補う）。
3. タイトル・抄録の一次スクリーニング（4 分割、AIエージェント、`results/tables/screening_ta.tsv`）:
   - between: yes 44 / uncertain 61 / no 1,366
   - feature: yes 188 / uncertain 86 / no 1,197
   - 手順の注意: 各分割で明白な応用論文はタイトル+キーワード走査で no とした（エージェント報告）。独立したヒト査読ではない。
4. 初期台帳との照合: seed の DOI 186 件中 128 件が検索ヒットに含まれ、127 件が母集団内（feature=yes 112 / uncertain 13 / no 2）。母集団外の seed 59 件は全文監査候補へ直接追加する（seed は探索の起点）。この一致率は網羅率ではない。
5. 次: between yes/uncertain 105 件と feature yes/uncertain 274 件 + seed 59 件の全文確認（本文・Methods・補足・コード）。層（peer_reviewed / preprint 等）と版の名寄せ。

## between 母集団の全文監査（2026-12-27, AI 支援・5 バッチ）
- 105 件 → eligible yes 78 / uncertain 20 / no 7。全文: PMC XML 72, bioRxiv 16, 出版社 HTML 4, 抄録のみ 13。
- 適格 78 件のパネル 401: DB 設定 unknown 143, H_pre 120, N_native 73, mixed_H_and_P 32, partial_some_native 20, N_and_H_side_by_side 7, P_post 6。
- 論文単位（results/tables/ledger/ft_between_paper_dbclass.tsv）: どのパネルにも DB 設定の記述なし 29/78、統一条件のみ 28、固有/部分のみ 11、統一と固有のパネルが併存 7、同一比較で固有と統一を並べて報告 3。
- 再コード: 'both' のうち一部手法を事前置換・他を事後制限したもの（Liu2022, BulkSignalR）は mixed_H_and_P に統一（recode_note 列）。
- 手作業監査との照合: SCSR2020 Fig2G=H、CellCall=H（CellCall 1,141 LR）、Liu2022=mixed は手作業結果と一致。独立したヒトによる二重判定ではない。
