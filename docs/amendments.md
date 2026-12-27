# 計画変更記録

| 日付 | 変更 | 理由 | 閲覧済み結果 |
|---|---|---|---|
| 2026-12-27 | 初版固定（analysis_plan.md, config/primary.yaml） | — | なし |
| 2026-12-27 | 付録ブロックの4空白→TAB 正規化を seed_check.py に追加 | 貼付でTABが4空白に変換されていた。原本は無改変で保存 | 付録の行数のみ（21/194/433） |
| 2026-12-27 | 追加実験 TX1（下記）を事前固定 | TFActProfiler コード監査で評価集合の不一致を確認したため | TX1 の結果なし（原著コードと公開値のみ） |
| 2026-12-27 | between 母集団の db_setting に標準化列 db_setting_std を追加（both→mixed_H_and_P の再コード） | 判定者間で both の用法が不一致 | 全文監査の集計（設定別件数） |

## A003 2026-12-27 追加実験 TX1（結果を見る前に固定）: ST→SSC 文献ラベルでの TF 項 ON/OFF × 資源 × 評価集合
- 目的: TFActProfiler Fig.2G–H（主張: TF 活性の付加で AUC 改善）と CellCall/DeepCCI 系の評価設計について、(a) 評価集合の固定、(b) 評価対の資源への投入（経路D）、(c) 未調査対の陰性扱い（経路C）を個別に操作し、TF 項の増分がどう変わるかを測る。原著の再現ではなく再実装（provenance=reimplemented）。
- データ: CellCall 同梱 example_Data（366 細胞; ST/SSC/SPGing/SPGed; TPM→log1p）。原著は全データ（細胞型注釈非公開）であり、数値を原著と混ぜない。
- ラベル: CellCall Table S3 の 159 LR（文献支持 79）。TFActProfiler の lr_prior2.csv と同一かは未解決。
- 推定: LIANA 2.1.2 rank_aggregate（expr_prop=0.01）, ST→SSC。スコア列 lrscore（主）, lr_means（副）。
- 因子: 資源 13（TFActProfiler と同じ一覧）＋共通集合 H（13 資源すべてに含まれる LR）; 評価対投入 {あり（原著コード）, なし}; TF 項 {なし, TFActProfiler（GitHub example/TFactprofiler_all.csv）, CollecTRI（decoupler 取得）}; 評価集合 {orig: 原著コードと同じ（outer join・未調査=陰性・TF 条件は経路のある受容体のみ）, fixed: 159 ラベル対のみ・全条件で同一・未測定は最小値}。
- TF 項の式は原著コードどおり score = 1e6·softmax(total_effect·stat)·LRscore を受容体経路ごとに平均。PKN は OmniPath（現行版）の有向・符号付き相互作用で代替（原著の ppi_omnipath.csv 非公開）。
- 主要量: 各条件の AUROC、ΔTF = AUC(TF) − AUC(TFなし)。DB×要素: ΔN（固有資源）, ΔH（共通集合）, ΔH−ΔN。評価集合 orig と fixed での ΔTF の差。
- 統計: 単一データセット（独立単位 1）のため点推定のみ。159 対の LR ブートストラップは参考値として別掲（独立単位ではない）。δ=0.02。
