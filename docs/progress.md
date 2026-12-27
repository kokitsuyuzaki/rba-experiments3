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

### 追加完了（同日後半）
- R185 時代再現: scTensor 1.0.12/LRBase 1.1.0/nnTensor 1.0.1 で Table S2 の 14 行を既定 report 出力の部分集合として回収（3/20 seed で全 14）。SCSR 再実行で SCSR 2 行を完全再現。段階分解・帰無（P(≥1)=0.22）。
- CellCall 再実行（c40f1e6, 同梱 366 細胞）: 47 中 39 一致、余分なし。
- 評価ラベルの流通: DeepCCI Data S6 = CellCall Table S3（159/159）。TFActProfiler コード監査（評価対を全資源に投入、未調査=陰性、TF 有無で評価集合が異なる）。`results/tables/leakage_ledger.tsv`。
- TX1（事前固定 A003）: 評価対投入で AUC 中央値 0.36→0.67、TF 項の増分は設計で符号反転。
- パイロット union d_rat パネル: native で +0.199 → 共通 h で −0.277（union_h では +0.131→+0.124）。
- between 全文監査 105 件・401 パネル（docs/eligibility.md）。
- 図 1–4 草稿（results/figures, plot_data）、原稿草稿 manuscript/paper.qmd（`scripts/build_manuscript.sh` で PDF）。

### 実行中
- feature 母集団 341 件の全文監査（12 バッチ中 01–09 実行中, results/tables/ledger/ft_feature/）。

## 次の作業
1. feature バッチ 10–12 を起動（BRIEF: /data/rba3/processed/lit/ft/BRIEF_feature.md）。全バッチ完了後に統合し (D1+D2)/K と識別範囲、分類別集計、Fig.1 に feature 側を追加。
2. 並行照合: Giotto Fig5c–d, SpaHCC S11, scSeqCommDiff Fig2, CellChat 補図 10/17, scTensor Fig3。
3. scSDNE（B003）: 注釈再構成方針の決定後に再実行。
4. 重点実験 I（空間近傍）、III（多量体; §7.4 の共通実装）を CellChat/Liu A3 と同じ基盤で実装。
5. 原稿の Q3 節と Fig.5–6、補足表。
