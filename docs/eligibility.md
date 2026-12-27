# 採否フロー（2026-12-27 時点）

1. 検索（docs/search_log.tsv）: between 式 581 PMID、feature 式 3,724 PMID（PubMed / Europe PMC TITLE_ABS）。和集合 3,806。
2. 機械的プレスクリーン（scripts/lit_abstracts.py; 判定ではなく優先度付け）: between 式の全件 + (CCI語 ∧ (開発語 ∨ 比較語) ∧ 非レビュー) + タイトルにCCI語 → スクリーニング母集団 1,471。残り 2,335 は未読（限界として記録。全文監査の引用追跡で補う）。
3. タイトル・抄録の一次スクリーニング（4 分割、AIエージェント、`results/tables/screening_ta.tsv`）:
   - between: yes 44 / uncertain 61 / no 1,366
   - feature: yes 188 / uncertain 86 / no 1,197
   - 手順の注意: 各分割で明白な応用論文はタイトル+キーワード走査で no とした（エージェント報告）。独立したヒト査読ではない。
4. 初期台帳との照合: seed の DOI 186 件中 128 件が検索ヒットに含まれ、127 件が母集団内（feature=yes 112 / uncertain 13 / no 2）。母集団外の seed 59 件は全文監査候補へ直接追加する（seed は探索の起点）。この一致率は網羅率ではない。
5. 次: between yes/uncertain 105 件と feature yes/uncertain 274 件 + seed 59 件の全文確認（本文・Methods・補足・コード）。層（peer_reviewed / preprint 等）と版の名寄せ。
