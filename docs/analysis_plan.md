# 解析計画（正本）— RBA3/4 統合: CCI推定の後ろ向きベンチマーク監査

- 固定日: 2026-12-27（結果閲覧前。閲覧済み結果: なし。既知の数値は §2 に列挙した原著報告値と指示書の値のみ）
- 正本: 本ファイル + `config/primary.yaml`。変更は `docs/amendments.md` に日付・理由・閲覧済み結果とともに記録する。
- 外部事前登録ではない。ローカルgitコミットで固定時点を残すのみ。
- 指示書原本: `seed/rba-experiments3_CCI_Integrated_ClaudeCode.md`（SHA-256 は `seed/v1/manifest.json`）。本計画は指示書 §1–12 を実行可能な規則に落としたもの。矛盾時は指示書を優先し、差分を amendments に記録。

## 1. 問いと推定対象

| 問い | 推定対象 | 分母 |
|---|---|---|
| Q1 手法間の差 | N_gap, gap_a, gap_b, M_gap, D_gap, I, H_gap, change（§9.2 式）。被覆・検出数・重複・順位 | 手法間比較母集団の (論文, パネル, 比較条件) 単位。パネル単位と比較条件単位を併記 |
| Q2 評価の独立性 | 経路A直接再利用率の識別範囲 [c/n,(c+u)/n]、不明率 u/n、B出典重複率、C自己参照率、遮断前後 loss | 経路A流入先ごとの評価単位 n。n=0→NA、全件不明→「全件不明」 |
| Q3 手法内の増分 | Δ=M(ON)−M(OFF)、2要因 M11−M10−M01+M00、直接比較率 (D1+D2)/K と下限・上限 | 要素母集団の適格主張 K=D1+D2+P+N（U別掲、X除外） |
| Q4 両者の関係 | ΔN, ΔH, ΔH−ΔN、遮断前後の Δ 差 | 4セル（N0,N1,H0,H1）が同一評価集合で揃う (手法, 要素, 課題) |

パッケージ比較（標準設定）とアルゴリズム比較（共通DB・共通出力数）を区別して記録する。

## 2. 既知の数値（照合用。再計算値に流用しない）

| 原著 | 報告値 | 用途 |
|---|---|---|
| SingleCellSignalR 2020 Table S2 | SCSR 2ペア 対 scTensor 14ペア、共通0 | R185 行照合 |
| SingleCellSignalR 2020 Fig. 1C | 50.2%（分母要復元） | DB重複の版・分母照合 |
| CellCall 2021 Fig. 6 | AUC 0.731 対 0.725 | 共通候補での差の変化 |
| CellChat 2021 補図10 | SingleCellSignalR 10.6%, iTALK 14.3% 部分検出 | 複合体の部分検出率の復元 |
| SpaHCC 2026 S11 | 平均AUROC 0.695 / 0.917 / 0.523 | 標本別再集計 |
| Giotto 2021 Fig. 5c–d | AUC 0.43 | ラベル生成手順の復元 |

## 3. 文献探索と採否

- 検索期間: 出版開始〜2026-12-27（実行日。原稿完成前に更新し search_log に追記）。
- 検索先: PubMed, Europe PMC, Crossref, OpenAlex, bioRxiv/medRxiv, 引用元/引用先, GitHub, Zenodo。総説照合: Li 2026 Nat Methods, Cesaro 2025 BiB, CCC-Catalog, awesome-cell-cell-communication。
- 検索式: 指示書 §3.1 の手法間比較式（Q1/Q2）と、比較語・LR語を必須としない要素探索式（Q3）を別実行。全文で without / w/o / remove / variant / sensitivity / incremental / baseline / permutation / ablation を検索。
- 手法間比較母集団: scRNA-seq 由来の方向付きLR媒介CCIを、同一課題で複数手法により実測比較した原著（新手法論文内の比較含む）。空間を推定入力に使うものは別層 `layer=spatial`。応用のみ・機能一覧のみ・LR未使用は除外。
- 要素母集団: CCIを直接推定・解析する査読済み手法論文で、操作可能な工夫の利点を主張したもの。LR交換が定義できない場合はDB条件を非該当とし要素評価は継続。
- 層: peer_reviewed（主集計）/ preprint / abstract / implementation_only / related（近接・構造・発現予測・可視化・DB・基盤）。版違い・後続版は名寄せ。
- 両母集団の件数は合算しない。

## 4. 判定コード（固定）

- アブレーション証拠: D1 / D2 / P（内訳: confounded / vs_other_method / case_only）/ N / U（内訳: pending / inaccessible / ambiguous）/ X。主集計で D1 と D2 が両方あれば D1、D2 は副フラグ。
- 独立フラグ: no_experiment, not_separable, metric_mismatch, circular_truth。評価対象一致 `endpoint_match` と独立性 `endpoint_independent` を別列。
- パネルのDB設定: native_db / pre_harmonized / post_restricted / both / partial / unknown。
- 情報経路: A/B/C/D を `exposure_route`、各評価単位に confirmed / ruled_out / unresolved / not_applicable。
- 再現判定: reproduced / partial / discrepant / materials_only / not_executable。
- 主張判定: maintained / enlarged / reduced / equivalent / reversed / undeterminable。
- 実装: native / patched / common。由来: reported / digitized / reaggregated / rerun / reimplemented。

## 5. 実験条件（指示書 §5.2）

R（原著再現）, N（入力統一・固有DB）, P（事後制限; `p_mode=filter_selected|rerank_all`）, H（事前統一）, X（DB交換 2×2）, T（出力数統一: 固定K・共通上位割合）, L（経路遮断）。列: db_condition, selection_rule, blocked_route, feature_code, feature_state, ablation_evidence を独立に持つ。

## 6. 共通DBの構築規則

- 標準キー: (種, リガンド必須サブユニット集合, 受容体必須サブユニット集合, 方向)。遺伝子IDは NCBI Gene ID（マウスはマウスID、種間はHGNC/MGIオルソログ表を版固定）。
- 主解析 h = 比較手法が共通して表現できる**厳密な単量体LRの積集合**。複合体を扱える手法群では必須成分保存の別解析 h_complex。
- 感度: 各固有DBへの相互交換（X）、構造上扱える和集合、事前指定の第三者DB（OmniPath consensus, LIANA resource の版固定）。
- 集合段階: raw → id_mapped → measurable → injected → post_filter → scored → selected。各段階のハッシュ。
- 交換の検証: 互いに素な2つの小表で旧候補混入なしを確認してから完全交換と認定。

## 7. 評価

- 主解析は原著の指標・集計法を再現。その上で全手法・全条件共通の固定評価リストで再計算。採択済み出力の交差で評価集合を作らない。
- 二値・独立正負例が揃う場合: AP（第一）、AUROC、precision@K, recall@K。AUPRC台形とAPを区別。同順位は平均順位（AUROC）/ 境界同点は等分（top-K）。全件同一ラベルのAUROC=NA。
- 陽性のみ: 既知陽性回収率、文献支持率（明記）。
- 正解なし: 件数、Jaccard、方向別一意検出、上位K重複、共通スコアのSpearman、反復安定性。空/空, 片側空, 失敗, 測定不能, 非収載を区別。
- 回収分解: |G∩E|/|G| × |G∩Q|/|G∩E|。候補内陽性0→条件付き回収NA。
- DB距離: 1−Jaccard（同一ID・方向・複合体規則）。
- 連続応答: 比較群内順位一致度（実測異なる対: 正1, 同点0.5, 逆0; 実測同点除外; 全同点NA; 予測全同点→0.5）。刺激・試料ごとに等重み。
- 受信応答量（§8.2B）: Σ_{i<j}⟨v_i,v_j⟩ / (p·n(n−1)/2)、n<2 or p=0 → NA。

## 8. 統計

- 区間: 95%、対応付きブロックブートストラップ 2,000回（ブロック=試料/ドナー/研究）。独立単位 < 5 では点ごとの値のみ表示し区間を出さない。
- 多重性: 確認的仮説（重点Ⅰ空間, Ⅱ下流, Ⅲ多量体の主効果 Δ の3つ＋各 ΔH−ΔN）は Holm。探索は検定族を明示して BH。
- 実用差（暫定、根拠: 順位一致度の解像度と原著差の大きさ）: 順位一致度・AUROC 絶対差 0.02（感度 0.01, 0.05）。AP は陽性率で正規化した差 0.02×(1−π)（感度 ×0.5, ×2.5）。件数・Jaccard は判定なしの記述のみ。他指標は導入時に amendments で固定してから計算。
- 5区分: 改善（区間下限 > +δ）/ 悪化（上限 < −δ）/ 同等（区間 ⊂ [−δ,+δ]）/ 判断保留（境界をまたぐ）/ 実測不能。区間がない場合は点推定で「点推定のみ」と付記し区分は保留。
- 主張判定規則（Q1 優位幅）: 原著 gap の符号を正に揃え、再計算 gap' について: 逆転 = gap' < −δ（区間あれば上限 < 0 も要求）; 同等 = |gap'| ≤ δ; 縮小 = δ < gap' < 0.8·gap; 維持 = 0.8·gap ≤ gap' ≤ 1.25·gap; 拡大 = gap' > 1.25·gap; 判断不能 = 計算不能・再現不能。原著差 ≤ δ のときは比率判定をせず 同等/逆転/維持 のみ。脱落による繰り上がりは逆転に数えない。
- 許容誤差（再現）: 整数・ID集合は厳密一致。連続値は原著の表示桁の丸め幅 ±0.5 ulp、図読み取り値は軸レンジの ±1%、確率的手法は同一設定 5 seed の範囲。ROC AUC は ±0.005。
- 欠測: 片側欠測をゼロで補わない。算出不能 ≠ 効果ゼロ。
- 感度分析: 研究・ドナー・系列の leave-one-out、DB版、候補数、陽性率、閾値（検出率 10% を主、5%/20% 感度）、上位K（主: 原著K、感度 100/250/500）。

## 9. 重点実験の固定事項

- Ⅲ多量体（共通実装）: OFF=全成分直積を通常ペアとして採点し親内最大値。ON=全成分が検出率 > 10% を満たし、各側最小平均発現の積。非負値。測定範囲外=欠測、測定済み不通過=0。
- Ⅰ空間: 4条件（基準, LR, 近接, LR+近接）同一学習器・同一分割。単純な発現積・距離順位・距離重み付き積を必ず含める。
- Ⅱ下流: LRのみ, 下流のみ, LR+下流, LR+置換下流（次数・発現整合置換）。逆問題と順問題を分ける。
- Human Cytokine Dictionary: 12ドナー確認時、固定3分割（ドナーID昇順に 1–4, 5–8, 9–12 を順に評価群）。

## 10. 事例選択

- 対象は第3節母集団から原著対応性 → 比較可能性 → 独立データの有無 → 資源の順で選ぶ。効果・逆転可能性・特定手法への有利不利で選ばない。
- 先行事例（指示書 §2.3）: SingleCellSignalR Table S2、CellCall Table S3、scSDNE Fig. 5。並行照合: Giotto Fig. 5c–d, SpaHCC S11, scSeqCommDiff Fig. 2, CellChat 補図10・17, scTensor Fig. 3, TFActProfiler Fig. 2G–H。
- 試走: 2手法×2DB と 同一手法の 2DB×要素ON/OFF。既定の代替: Liuら ヒト腸管A3 例。

## 11. 計算資源

- 32 CPU / 248 GB RAM / L40S 1枚 / /data 約 598 GB 空き。並列 ≤ 16 コア、ジョブあたり RAM ≤ 64 GB、GPU は `/data/rba/locks/gpu.lock` を取得して使用。他プロジェクトのジョブは停止しない。
- データルート `RBA3_DATA_ROOT=/data/rba3`。`RBA4_DATA_ROOT` は存在しない（2026-12-27 確認）。
