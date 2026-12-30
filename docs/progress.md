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

## 2026-12-27 後半の完了
- feature 全文監査 12 バッチ完了・統合（`ledger/ft_feature_{papers,claims}.tsv`, `ablation_rates.tsv`, `ablation_paper_level.tsv`）。適格 281 / 不確定 38 / 除外 22。K=1,234、(D1+D2)/K=0.26 [0.25, 0.30]、(P+N)/K=0.74、N/K=0.27、独立評価付き直接比較 0.11、D2=0。Fig.5。
- 照合 9 対象（`collation_panels.tsv` 36 行, `docs/audits/collation_notes.md`）。scTensor 2023 評価コードの正解依存の出力選択を主担当がコードで確認。
- MX1 + 同数間引き対照（`docs/experiments/MX1.md`）、SP1（A006, `docs/experiments/SP1.md`）、CX1（A005 + 事後 A007, `docs/experiments/CX1.md`）。Fig.6。
- 原稿: Q3 節、重点実験節、要旨更新。`manuscript/build/paper.pdf` ビルド可。

## 2026-12-29 A012 原稿・集計整合性の修正（未コミット→ローカルコミット）
- 比較論文: 該当 136 報（検索 78 + 成分論文からの照合 58）、主解析 101 報。scRNA 層 60 報 229 パネル（記載なし 60 パネル・22 報）、空間層 52 報 187 パネル（記載なし 97 パネル・29 報）。
- 成分主張: 主解析 195 報 983 主張、K=906、直接 222（24.5%、24.3–25.1%）。D1 17 件を再判定、D2 副フラグ 8 報 15 件。刊行版未確認 4 報は別層。
- Liu A3: 厳密 2×2 のみ分解（0.358 = 0.019 + 0.339）。DES の同等性判定は削除。
- 再生成: `between_recount.py` → `merge_feature_audit.py` → `pilot/input_key_check.py` → `figures/make_manuscript_figs.py` → `manuscript/build_supplementary_tables.py` → `build_manuscript.sh` / `build_manuscript_jp.sh` → `manuscript/check_numbers.py` → pytest。
- 残る未確認: spacia・DeepCOLOR・CellPhoneDB v5/v2.0 の刊行版、原資料で確認できなかった D1 候補 7 件、記載なしパネルの補足（主解析 162 中 111）、照合で加えた 58 報の境界例。

## 次の作業
1. 必須散布図（漏洩×性能、介入、DB距離×|change|、ΔN×ΔH の全事例版）と主監査表・補足表。
2. 照合対象の再実行（ESICCC Fig11 の共通評価リストでの再計算、DcjComm 表 S10/S11 の N/H 比較の再集計）。
3. scSDNE（B003）、ICELLNET（§8.2A）、合成実験（§8.2D）、scTensor 原著シミュレーションの再実行（§8.2C, oracle 選択を外した評価）。
4. SP1 の置換対照、MX1 の細胞内共検出規則、CX1 のドナー×細胞数を揃えた対照。
5. README・`docs/progress_table.md`・最終報告。

## 2026-12-30 A013: 再監査・感度分析（基準 9bc8c54）
- 共通リスト判定の読み直し（217 パネル、46 変更）、経路 D の分割、Giotto D1 → P、SpiderNet の ID 重複解消、Liu A3 の評価候補の感度分析、キー照合、Fig. 7c の区別。詳細は `docs/amendments.md` A013。
- 主な値: 単一細胞層の記載なし 68/229 パネル・23/60 報、併記 3/60（構成は入れ替わり）。空間層の記載なし 107/187 パネル・33/52 報。直接率 24.4%（221/906）。Liu A3 の符号反転は六つの評価集合すべてで維持。
- 点検: `docs/audits/recount_check_A013.md`（数値、AI エージェント）、`docs/audits/reader_check_A013.md`（初見読者、AI エージェント）。pytest 23 件、check_numbers 問題 0、seed_check `21 194 433`。
- 未確認: 多くの論文で補足・比較コード未入手、TFActProfiler のラベルファイル非公開、CellChat 表示名の不一致は 26 対（依頼文の検算値は 27）。
- push していない（明示の依頼待ち）。

## 2026-12-30 A014: 再監査と修正（基準 cab9413）
- 精巣: 予測のない対を同順位の最低値に固定、構成キーで照合、LIANA 表記で追加して再実行。TF 項の +0.077 → −0.020 の符号反転は当方の最初の実装（受容体の補完）による人工物で、主結果は −0.010 → −0.054（159 対）、−0.030 → −0.077（101 対）。追加の効果は 0.64 → 0.77。
- Liu A3: 評価側キーを独立に構築。固有 → 共通の符号反転はパネル全体の評価集合すべてで維持。
- 文献: 31 報・93 パネルの補足とコードを確認し 23 パネル変更。単一細胞の記載なし 66/229 パネル・22/60 報、空間 86/187 パネル・24/52 報。併記 3/60 は論文の記述に基づく（投入対の同一性は未実証）。版の整理（STARComm）。
- 記録: `docs/amendments.md` A014、`docs/audits/recheck_protocol.md` 追補 2、`docs/audits/side_by_side_A014.md`、`docs/audits/versions_labels_A014.md`。
- push していない（明示の依頼待ち）。

## 2026-12-30 A015: 追加検証と原稿修正（基準 a55f8bf）
- GRAIL-Heart（PMID 42656714、公開コード b876f4c）: 評価ラベルが `edge_type` として提案モデルの入力に入ることをコードと実測で確認。再実行（30 エポック）で、ラベル入力 0.81 に対し全 0 で再学習 0.72（成分除去の経路、8 シード）、0.94 に対し 0.65（比較の経路、4 シード）。掲載値 0.9425 の実行は特定できず、寄与は未測定。比較手法 2 種は列名の対応を直すと 0.62 → 1.00、0.43 → 0.77。詳細は `docs/audits/grail_heart_A015.md`。
- 精巣: 追加前の 19,047 行のスコアは追加後も全件一致、新規 870 行はすべて評価対象。未出力 20 対は受け手細胞での発現割合 1% 未満。採点集合の感度分析（2 手法以上の 58 対では中央値が下がる）。
- 包含の二方向、CellChat mean 2 実行のキー照合での再採点、集計対象ごとの研究数（全層 136 記録 = 126 研究）、補足確認の初回と最終の列。
- 記録: `docs/amendments.md` A015。補足表は 79 表。
- push していない（明示の依頼待ち）。

## 2026-12-30 A016: 追加検証と改稿（基準 15d4b37）、著者通読版
- 精巣: AUROC の変化を 6,320 通りの順位比較で分解（13 リストの平均 0.633 → 0.767、複数手法の支持あり × 単独の支持なしの寄与 +0.140）。主解析の中央値は不変。
- 文献: 要素の主張の全層の感度分析（276 記録 290/1,215、261 研究 270/1,133）。主解析 221/906 は不変。
- GRAIL-Heart: Results 第 8 節と図 8 に分離。A015 の再実行に版と限界を明示。掲載値の由来の断定を削除し、台帳を同期（履歴は補足表 S85）。
- 補足表は 85 表、図は 8 枚。
- 実行中: `scripts/grail2/`（乱数消費の確認、遺伝子列をそろえた対照、全 1 入力）。別エージェントの作業で、未コミット。結果は原稿に未反映。

### 次の作業
- 上の実行が終わったら、結果を検証して第 8 節・図 8・補足・A016 に反映する。
- 著者の判断待ち: 主張 42656714-1 の D1 を維持するか。

