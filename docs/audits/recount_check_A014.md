本報告は AI エージェント（Claude）が作成した数値検算であり、独立した人間の査読者による確認ではない。

# 数値検算 A014（原稿の最新改稿で変わった数値）

- 実施日: 2026-12-30
- 方法: `results/tables/` と `results/plot_data/` の表から、検算者自身の短いコード（pandas）で再計算した。`scripts/manuscript/check_numbers.py` は使っていない。
- 対象: `manuscript/manuscript.md`（英語）、`manuscript_jp.md`、`figure_legends.md`、`figure_legends_jp.md`、`supplementary_methods.md`。
- 判定: 一致 / 不一致 / 検証不能。丸めは原稿の桁数で比べた。
- テスト: `pytest -q tests/` は 42 passed。

## 1. 検算表

### A. 比較台帳

| 項目 | 原稿の値 | 再計算値 | 元の表 | 判定 |
|---|---|---|---|---|
| 単一細胞層の論文数 / パネル数 | 60 / 229 | 60 / 229 | ft_between_panels_resolved（stratum=main, input_layer=scRNA） | 一致 |
| 記載なし（単一細胞） | 66（29%） | 66（28.8%） | 同上 db_setting_std=unknown | 一致 |
| 実行前共通 / 固有 | 69 / 70 | 69 / 70 | 同上 H_pre / N_native | 一致 |
| 一部手法のみ共通 / 一部共通 / 一方だけ統合 / 併記 | 11 / 8 / 1 / 4 | 11 / 8 / 1 / 4 | 同上 | 一致 |
| どのパネルにも記載なしの論文（単一細胞） | 22 | 22（パネルから再集計。dbclass 表も 22） | panels_resolved, ft_between_paper_dbclass | 一致 |
| 全パネル実行前共通 / 記載パネルは共通で他は記載なし / 併記論文 | 13 / 6 / 3 | 13 / 6 / 3 | 同上 | 一致 |
| 空間層の論文数 / パネル数 | 52 / 187 | 52 / 187 | panels_resolved（spatial） | 一致 |
| 記載なし（空間）と遺伝子制限のみ | 86（46%）、うち 2 | unknown 84 + gene_restriction_only 2 = 86（46.0%） | 同上 | 一致 |
| どのパネルにも記載なしの論文（空間）/ 併記論文 | 24 / 1 | 24 / 1 | 同上 | 一致 |
| 混合パネル（空間） | 38 | 38（mixed_H_and_P） | 同上 | 一致 |
| 記載なし 152 パネルの内訳 | 読んだ 118、存在しない 10、読んでいない 14、記録なし 10 | 118 / 10 / 14 / 10（計 152） | 同上 unknown_scope。between_counts の層別値の和とも一致 | 一致 |
| 記載なし論文の補足資料 | 単一細胞 18 + 4（22 報）、空間 21 + 3（24 報） | 18 + 4、21 + 3 | 同上（論文ごとに集計） | 一致 |
| 三度目の確認: 論文数 / パネル数 / 変更 | 31 / 93 / 23 | 31 / 93 / 23 | panels_resolved（scope_rechecked）、between_scope_recheck_changes | 一致 |
| 変更後のコード別 | 6 / 6 / 5 / 3 / 2 / 1 | H_pre 6、mixed 6、shared_some 5、partial 3、one_side 2、N_native 1 | 同上 | 一致 |
| この確認の前の記載なし論文 | 23 と 33 | 23 と 33（db_setting_before_scope_recheck で復元） | panels_resolved | 一致 |
| 補足: 全パネルで補足資料確認済みだった論文 | 10 と 10 | 10 と 10（再確認の対象外で、全パネル checked_main_and_supp） | 同上 | 一致 |
| 補足: 補足資料を読んだ論文 / 存在しない論文 | 25 / 5 | 25 / 5（残る 1 報は supp_read=not_applicable） | 同上 supp_read | 一致 |
| 補足: 「もう 1 報はパネルの一部で補足資料なし」 | 1 報、一部のパネル | 該当の 1 報（PMID 41125721）は 5 パネルすべてで supp_read=not_applicable、unknown_scope=no_supplement_exists。「一部」を示す列はない | 同上 | 検証不能 |
| 補足: 比較スクリプトが見つかった論文 | 11 | 11（全パネル yes が 10、一部 yes が 1） | 同上 code_read | 一致 |
| 補足: 変更 23 パネルの論文数 | 12 報 | **10 報**（空間 9 報 21 パネル、単一細胞 1 報 2 パネル） | between_scope_recheck_changes、panels_resolved | **不一致** |
| 補足: 図 1c の論文分類（単一細胞 / 空間） | 13/7、6/4、0/4、14/10、2/2、3/1 | 13/7、6/4、0/4、14/10、2/2、3/1 | ft_between_paper_dbclass、fig1_c.tsv | 一致 |
| 補足: 二度目の読み直し後の値（13 / 20 / 1 パネル） | 13 / 20 / 1 | 13 / 20 / 1（三度目の前のコードで復元、主解析の全層） | panels_resolved | 一致 |
| プレプリント層 | プレプリント 31 + その他 1 | 31 + 1（計 32 記録、31 研究） | ft_between_papers_resolved | 一致 |
| 同一研究の二つの版 | 2 | 2（study_id S17） | 同上 | 一致 |
| 「主解析の論文の先行版」 | 9 | version_in_higher_stratum は 9。ただし相手が main の層にあるのは **8**、残る 1（PMID 37781617）の相手は published_unverified（PMID 39227721） | 同上、version_groups | **不一致（本文の表現）**。補足の「査読済みの層の論文の先行版 9」は一致 |
| 選別 105 / 全文 92 / 抄録 13 / 該当 78 / 99 / 58 / 136 / 101 | 同左 | 同左 | ft_between_papers_resolved | 一致 |

### B. 要素の主張

| 項目 | 原稿の値 | 再計算値 | 元の表 | 判定 |
|---|---|---|---|---|
| 主解析の論文数 / 主張数 | 195 / 983 | 195 / 983 | ft_feature_papers_resolved、ft_feature_claims_resolved | 一致 |
| 直接の検証 | 221 / 906 = 24.4% | 221 / 906 = 24.39%（X 70、U 7 を除く） | claims_resolved。ablation_rates とも一致 | 一致 |
| 判定できる主張をもつ論文 | 194 | 194 | claims_resolved | 一致 |
| プレプリント記録 / 研究数 | 57 / 56 | 57 / 56 | papers_resolved | 一致 |
| 査読済み群の論文の先行版 | 14 | 14（相手が main 13、published_unverified 1） | papers_resolved（study_id） | 一致（補足の表現）。本文 329 行の「上で数えた論文」は主解析だけを指すと読むと 13 |
| プレプリント全記録の割合 | 24%（286 件） | 69 / 286 = 24.1% | claims_resolved | 一致 |
| 研究ごとに 1 記録 | 25%（69 / 281 = 24.6%） | 69 / 281 = 24.56% | 同上 | 一致 |
| 14 件を除く | 24%（49 / 204） | 49 / 204 = 24.02% | 同上 | 一致 |
| 補足: 311 主張、先行版 14、適格性不明の論文の版 2 | 311 / 14 / 2 | 311 / 14 / 2（S13 と S04。相手は uncertain） | papers_resolved、version_groups | 一致 |
| 補足: 4 報 25 主張、20 報 59 主張、276 報 | 同左 | 同左 | 同上、ablation_rates | 一致 |

### C. 精巣の再実装

主条件は matching=key、score=lrscore、TF=TFActProfiler、own_13、固定集合は floor_tied、公開コードの集合は released_code、追加は none と normalized。

| 項目 | 原稿の値 | 再計算値 | 元の表 | 判定 |
|---|---|---|---|---|
| 転写因子の項なしの中央値（159 対） | 0.64 → 0.77 | 0.6366 → 0.7671 | tx1_rescore_auc | 一致 |
| 同（101 対） | 0.61 → 0.71 | 0.6067 → 0.7139 | 同上 | 一致 |
| 同（公開コードの集合） | 0.38 → 0.71 | 0.3786 → 0.7104 | 同上 | 一致 |
| 採点される対の数 | 467〜3,284 | 467〜3,284（追加なし、項なし） | 同上 n_eval | 一致 |
| TF の項の変化（追加なし、159 対） | −0.010（−0.044〜+0.024） | −0.0097（−0.0445〜+0.0236） | rescore_auc からリストごとの差を再計算。tx1_db_feature_primary、fig5_b とも一致 | 一致 |
| 同（101 対） | −0.030 | −0.0305 | 同上 | 一致 |
| 追加後 | −0.054 と −0.077、全リスト同一 | −0.0540 と −0.0769、13 リストで同一 | 同上 | 一致 |
| 最初の実行 | +0.077 | +0.0768（string、orig_code、追加なし） | tx1_rescore_auc、tx1_steps | 一致 |
| 予測のない対を同順位にした場合 | −0.006 | −0.0055 | 同上 | 一致 |
| 支持ありの対のうち予測があった数と上限 | 14 / 79、上限 0.59、以前の値 0.71 | ICELLNET: 14 対、上限 0.5886、以前 0.7115 | tx1_ceiling_check | 一致 |
| CellCall のリストで採点される対 | 687 と 355 | 687 と 355 | tx1_rescore_auc n_eval | 一致 |
| 公開コードの集合での変化 | +0.223 と −0.069 | +0.2234 と −0.0693 | 同上 | 一致 |
| 共通の対 | 10 | 10 | 同上 n_list_pairs（common_10） | 一致 |
| Spearman（網羅率） | 0.91、0.12、0.89、0.71 | 0.905、0.121、0.889、0.713 | rescore_auc と tx1_resource_coverage_key から再計算。tx1_coverage_correlation、fig7_ab とも一致 | 一致 |
| Spearman（距離） | 0.64、0.53、0.28 | 0.636、0.531、0.280 | 同上（fig7_ab.tsv からも同値） | 一致 |
| 図 7c の事例数 | 13、うち 4 が評価集合固定、9 がその他、4 のうち 2 で符号が異なる | 13 / 4 / 9 / 2 | fig7_c.tsv | 一致 |
| 補足: 上限 | 0.589 / 0.614 / 0.633 / 0.500 | 0.5886 / 0.6139 / 0.6329 / 0.5000（ceiling_any_output の列） | tx1_ceiling_check | 一致（注 1） |
| 補足: 最初の実装の値 | 0.711 / 0.681 / 0.700 / 0.671 | 0.7115 / 0.6805 / 0.7002 / 0.6710 | 同上 auc_orig_code | 一致 |
| 補足: 上限を超える値がない | なし | floor_tied の 1,008 行で 0 件 | tx1_rescore_auc | 一致 |
| 補足: 段階ごとの中央値 | 0.621/0.733、0.637/0.733（0.733〜0.767）、0.637/0.767 | 0.6206/0.7334、0.6366/0.7334（0.7334〜0.7671）、0.6366/0.7671 | tx1_steps、rescore_auc | 一致 |
| 補足: TF の項（159 対） | +0.077/−0.020、−0.006/−0.020、−0.010/−0.054 | +0.0768/−0.0203、−0.0055/−0.0203、−0.0097/−0.0540 | 同上 | 一致 |
| 補足: TF の項（101 対） | −0.003/−0.077、−0.030/−0.077、−0.030/−0.077 | 段階 1: −0.0025/−0.0769、段階 2: −0.0305/−0.0769、段階 3: −0.0305/−0.0769、段階 4: −0.0305/−0.0769 | tx1_steps（fixed101） | 一致（−0.0025063 は −0.003 に丸まる） |
| 生の出力からの再計算（159 対、同順位の下限） | 表の値 | ICELLNET 0.553165 / 0.568592、CellPhoneDB 0.553956 / 0.577532、CellCall 0.757595 / 0.713133、LRdb 0.702057 / 0.688291（項なし / 項あり）。追加後は 4 リストとも 0.767089 / 0.713133。表と小数 6 桁まで一致 | results/plot_data/tx1_scores、tx1_scores_norm（AUROC は検算者の実装） | 一致 |

注 1: 補足で示す上限 0.614（HPMR）と 0.633（CellPhoneDB）は「出力のある対」で数えた上限である。補足の同じ段落の規則（項を使うときは経路のない出力も採点なしに扱う）で数えると 0.601 と 0.608 になる。どちらでも最初の実装の値は上限を超えており、結論は変わらない。どちらの上限かを書くと誤解がない。

### D. 腸管試料

| 項目 | 原稿の値 | 再計算値 | 元の表 | 判定 |
|---|---|---|---|---|
| 構成が異なる名前 / 公開予測に含まれる数 | 15 / 6 | 15 / 6 | pilot_keys_name_vs_composition、pilot_keys_summary | 一致 |
| TNFSF10 と CDH1 の例 | TNFRSF10B と TNFRSF10A、ITGA1+ITGB1 と ITGA2+ITGB1 | 同左 | pilot_keys_name_vs_composition | 一致 |
| 原著パネルの固有の差（キー / 名前） | 0.264 / 0.281 | 0.264 / 0.281 | pilot_keys_gaps | 一致 |
| 196 個を除いた後（キー） | 0.228 と 0.132 | 0.228 と 0.132（名前では 0.243 と 0.143） | 同上 | 一致 |
| 遺伝子で定義した除外 | 204 行、795 行が残る、0.239 と 0.127 | 204 / 795 / 0.239（端 79）/ 0.127（端 99） | pilot_keys_gaps、pilot_keys_excluded | 一致 |
| 全パネル（キー） | 0.157、−0.285、0.345 = 0.013 + 0.332 | 0.157、−0.285、0.345 = 0.013 + 0.332 | pilot_keys_gaps | 一致 |
| 順序の逆転 | パネル全体の評価集合すべてで逆転、限定パネルではなし | 全体の 20 行（両照合）すべて逆転、限定の 8 行は逆転なし | 同上 | 一致 |
| 限定パネルの行数 | 153 と 211 | 153 と 211（名前でもキーでも） | pilot_keys_summary | 一致 |
| 名前照合の値（0.243/0.143、0.077/0.044/0.033、0.199/0.162/0.176、−0.277/−0.235/−0.407、0.019/0.013/0.041、0.339/0.333/0.312） | 同左 | 同左 | pilot_keys_gaps（name の行）、pilot_evalset_gaps | 一致 |
| 補足: 照合された行 | 名前 92、キー 99、SingleCellSignalR 108 | 92 / 99 / 108 | pilot_keys_matching | 一致 |
| 補足: 共通リストの作成 | 570 行、27、569 対、26 | 570 / 27 / 569 / 26 | pilot_keys_summary | 一致 |
| 補足: 親複合体をたどれる名前 | 196 のうち 192、残る 4 つの名前 | 192、CDH1 - ITGA1、CSPG4 - ITGA2、ITGA9 - ITGB1、ITGA9 - VCAM1 | pilot_keys_excluded | 一致 |
| 補足: 構成だけで除外 | 8 | 8 | 同上 | 一致 |
| 補足: 親が複数 39、短い端 11、長い端 16 | 39 / 11 / 16 | 39 / 11 / 16 | 同上 | 一致 |

### E. DeepCCI

| 項目 | 原稿の値 | 再計算値 | 元の表 | 判定 |
|---|---|---|---|---|
| 同じ構成 / より多いサブユニットの項目の一部 / 計 | 106 + 47 = 153（159 対中） | キー一致 106、包含のみ 47、計 153 | recheck3/label_listing_pairs、label_listing_by_definition | 一致 |

### F. 整合性

| 項目 | 原稿の値 | 再計算値 | 元の表 | 判定 |
|---|---|---|---|---|
| 英語要旨の語数 | 250 語以内 | 空白区切りで 253。見出し 3 語（Background. / Results. / Conclusions.）を除くと 250 | manuscript.md 13–27 行 | 見出しを数えるなら **不一致（3 語超過）**、数えなければ一致 |
| 英語と日本語の数値 | 同じ値 | 数値の出現数を比べ、差は英語で綴った数（Seventy、Twenty-four、Fifteen）だけ | manuscript.md、manuscript_jp.md | 一致 |
| 図の説明の英語と日本語 | 同じ値 | 差は英語版 8 行の 600 dpi と 180 mm だけ | figure_legends.md、figure_legends_jp.md | 一致 |
| 表 S1 の精巣と腸管の行 | 0.64→0.77、0.38→0.71、−0.010 / −0.054、+0.077 / −0.020、+0.199 → −0.277、0.358 = 0.019 + 0.339、+0.157 → −0.285、0.345 = 0.013 + 0.332、153 と 211 | 上の再計算値と同じ。table_S1.tsv は main_audit_table.tsv と同一 | main_audit_table.tsv | 一致 |
| 古い値の残り | なし | 指定の 20 文字列は 5 ファイルのどこにもない | grep | 一致 |
| 内部コード名（TX1、SX1、CX1、MX1、SP1、R185、A0xx） | なし | 5 ファイルのどこにもない（補足にも A0xx、TX1 はない） | grep | 一致 |
| ファイル名とパス | 本文と図の説明に書かない | 下の「不一致」4〜5 を参照 | grep | 不一致（軽微） |

### G. テスト

`/data/conda/envs/rba3-py/bin/python -I -m pytest -q tests/` は 42 passed。

## 2. 不一致

1. `manuscript/supplementary_methods.md:76-77` 「Twenty-three panels of 12 papers were recoded」。表では 23 パネルは **10 報**（PMID 36690742、36869394、37827697、37848426、38940134、39639035、40481363、41501529、41875947、42656714）。正しい値は 10。
2. `manuscript/manuscript.md:88-89` 「9 are earlier versions of papers in the main analysis」、`manuscript/manuscript_jp.md:89` 「9 報は主解析に含まれる論文の先行版」。表では相手が主解析にあるのは **8**。残る 1（PMID 37781617）の相手は、プレプリントしか読めなかった査読済み論文（published_unverified、PMID 39227721）。「査読済みの群の論文の先行版が 9」と書くか、「主解析の論文の先行版が 8」とする。補足 `supplementary_methods.md:103-105` の表現（peer-reviewed stratum、9）は表と一致する。
3. `manuscript/manuscript.md:13-27` 英語要旨は見出し 3 語を含めて 253 語、除いて 250 語。雑誌が見出しを数える場合は 3 語超過。
4. `manuscript/manuscript.md:646` と `manuscript/manuscript_jp.md:557` にファイル名 `supplementary_tables.xlsx` がある（Supplementary information の節）。
5. `manuscript/figure_legends.md:6` と `manuscript/figure_legends_jp.md:4-5` の前書きにパス `scripts/figures/make_manuscript_figs.py`、`manuscript/tables/figure_source_data/`、ファイル名 `figure_legends.md` がある。組版に入らない前書きであれば問題ない。

## 3. 表現の注意（数値は表と一致）

- `manuscript/manuscript.md:329` 「14 are earlier versions of papers counted above」、`manuscript_jp.md:295-296`。14 のうち主解析（上で数えた 195 報）に相手があるのは 13、1 はプレプリントしか読めなかった査読済み 4 報の一つ（PMID 39227721）。補足 131 行の「peer-reviewed group」の表現なら 14 で正しい。
- `manuscript/supplementary_methods.md:222-223` 上限 0.614 と 0.633 は「出力のある対」で数えた値。同じ段落の規則（経路のない出力も採点なし）では 0.601 と 0.608（注 1）。
- 表 S1（`main_audit_table.tsv`）の source 列に `docs/audits/...` のパス、case 列に `Liu2022-pilot` がある。補足表だが、図表に内部名とパスを書かない規則に触れる可能性がある。

## 4. 検証不能

- `manuscript/supplementary_methods.md:76` 「one more has none for part of its panels」。台帳では該当の 1 報（PMID 41125721）の 5 パネルすべてが supp_read=not_applicable、unknown_scope=no_supplement_exists で、「一部のパネル」を示す記録がない。
- 図 1c の 3 報について「公開コードや入力から対の同一性を確認できなかった」という記述、および本文の定性的な記述（原著コードの挙動など）は、数値の表からは再計算できない。今回の対象外とした。
- 再確認で「補足資料を読んだ」「スクリプトが見つかった」の値は台帳の記録を数えたもので、資料そのものは読み直していない。

## 5. 件数

- 検算表の行数: 81
- 一致: 76
- 不一致: 3（変更パネルの論文数 12 → 10、「主解析の論文の先行版 9」→ 8、本文と図の説明のファイル名とパス）
- 数え方に依存: 1（英語要旨 253 語または 250 語）
- 検証不能: 1（ほかに対象外とした定性的記述）
- テスト: 42 passed
