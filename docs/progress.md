# 進捗

## 2026-12-27 セッション1
### 完了
- 作業先確認・計画固定（docs/analysis_plan.md, config/primary.yaml）・台帳検算 `21 194 433`（seed/v1）。
- §10 手計算テスト 14 件合格（tests/test_metrics.py）。
- 環境: rba3-py, rba3-r（CellChat v1.0.0 をタグからビルド、NMF 0.28）。rba3-r36（Bioc 3.9: scTensor 1.0.12 + LRBase.Hsa 1.1.0）作成中。
- **R185 SingleCellSignalR Table S2**: 画像から転記。scTensor 14 行は SCSR LRdb に 0/14、LRBase 1.1/1.2 に 14/14（1.0.0 は 6/14）。SCSR 2 行中 PTN–PTPRZ1 のみ両DB登録。Fig.1C 50.2%・Table 1 34,449 は厳密再現せず（版未同定）。
- **CellCall Table S3**: 選択数・支持率は厳密一致。Fisher p は CPDB/CellChat が本文と入れ替わり。比較は事前統一（CellCall 1,141 LR）。評価ラベルは予測和集合のみの事後文献キュレーション（経路C）。
- **Liu2022**: A3 DES を配布出力から厳密再現。パイロット: CellChat 再実行が配布と完全一致。SCSR 配布結果は固有 LRdb の実行と完全一致（Methods の CellChatDB 置換と不一致）。配布出力の DB 準拠はデータセットにより異なる（SCSR, CytoTalk）。
- パイロット 2×2（CellChat × SCSR, CellChatDB × SCSR LRdb, 共通 h）と CellChat 群代表値（triMean/mean）× DB を実行（results/tables/pilot_*.tsv）。DES の共通 h パネルは退化（153 行）→ 和集合 d_rat を計算中。
- 文献検索（docs/search_log.tsv）、TA スクリーニング 1,471 件（docs/eligibility.md）。

### 実行中
- 和集合 d_rat（/data/rba3/logs/drat_union_seed1.log）。
- between 母集団 105 件の全文監査（5 バッチ, results/tables/ledger/ft_between/）。
- rba3-r36 環境作成。

## 次の作業
1. d_rat 完了後: `python -I scripts/pilot/pilot_eval.py` に union パネルを追加して 2×2 と ΔN/ΔH を再計算。
2. rba3-r36 完成後: `scripts/rr`相当で `Rscript scripts/r185/sctensor_2019.R /data/rba3/runs/r185_sctensor2019 20`（r36 の Rscript を使う）。
3. feature 母集団 341 件の全文監査（アブレーション D1/D2/P/N/U/X）。
4. CellCall 再実行（ヒト精巣データ）、scSDNE Fig.5 再実行（GSE167297）。
