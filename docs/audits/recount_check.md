# 再集計・改訂原稿の独立点検（recount_check）

> **履歴**: 本ファイルは A011 時点（コミット 8bc366f より前の作業状態）の原稿と表を点検した記録である。A012 の修正後の値（主解析 195 報・906 主張・24.5%、比較論文 136 報など）は対象にしていない。修正後の点検は `recount_check_A012.md` を参照。

点検対象: manuscript/manuscript.md（英語・原本）、figure_legends.md、supplementary_methods.md（言及のみ）。
方法: results/tables/ の表から自前コード（`/data/conda/envs/rba3-py/bin/python -I`、リポジトリのスクリプトは未使用。定義の確認に between_recount.py の docstring のみ参照）で再計算。ファイルは書き換えていない。
判定: MATCH / MISMATCH / CANNOT CHECK。

## Part A 数値の再計算

### A1 文献: 比較論文（ft_between_papers / panels / strata / between_counts）

| # | 原稿の値 | 再計算値 | 判定 |
|---|---|---|---|
| 1 | 探索 105 / 全文 92 / 抄録のみ 13 | 105 / 92 / 13 | MATCH |
| 2 | 適格 78（不確実 20・除外 7） | 78 / 20 / 7 | MATCH |
| 3 | 主層 63 報（適格 & peer_reviewed & 非抄録のみ） | 63 | MATCH |
| 4 | プレプリント 14・抄録のみ 1 | 14 / 1（63+14+1=78） | MATCH |
| 5 | 主層パネル 342 | 342 | MATCH |
| 6 | 記載なし 115（34%） | 115（33.6%） | MATCH |
| 7 | 実行前共有 99 | H_pre = 99 | MATCH |
| 8 | 固有 66 | N_native = 66 | MATCH |
| 9 | 並置 7 | 7 | MATCH |
| 10 | 論文: 記載なし 23 | 23 | MATCH |
| 11 | 共有のみ 22 | 22（ただし分類 harmonized_only は H_pre・P_post・混在を含む。B1-3 参照） | MATCH |
| 12 | 固有+共有を同一比較で 3 | 3 | MATCH |
| 13 | 全適格 143/401 パネル | 143/401 | MATCH |
| 14 | 全適格 29/78 論文 | 29/78 | MATCH |

between_counts.tsv の各列も自前集計と一致。

### A2 文献: 構成要素論文（ft_feature_*, ablation_*）

| # | 原稿の値 | 再計算値 | 判定 |
|---|---|---|---|
| 15 | 重複 4 件統合後 337 報 | 行数 337、文字列キーの重複 0。ただし MultiSP が 2 行（キー CCI113 と 41650976、同一論文、同一 batch10、CCI113 行は n_claims=0・notes に「same paper as 41650976」）。実質の固有論文は 336 | MISMATCH（337 vs 336） |
| 16 | 適格 277 | 行数 277。MultiSP の重複行を除くと 276（ablation_rates.tsv の「all eligible」行は 276 報で、原稿と食い違う） | MISMATCH（277 vs 276） |
| 17 | 不確実 38 / 除外 22 | 38 / 22 | MATCH |
| 18 | 主解析 202 報 | 論文表の主層は 202 行だが、請求を持つのは 201 報（CCI113 行が空）。ablation_rates.tsv・ablation_paper_level.tsv も 201 | MISMATCH（202 vs 201） |
| 19 | 請求 1,018 | 1,018 | MATCH |
| 20 | X 72 / U 7 / K = 939 | 72 / 7 / 939 | MATCH |
| 21 | 直接 243（25.9%） | 243（25.88%）、D2 = 0 | MATCH |
| 22 | 境界 25.7–26.4% | 25.69–26.43% | MATCH |
| 23 | P 433（46%）/ N 263（28%） | 433（46.1%）/ 263（28.0%） | MATCH |
| 24 | 直接かつ終点一致 16% / 直接かつ独立な真値 10% | 151/939 = 16.1% / 98/939 = 10.4% | MATCH |
| 25 | 論文水準 200 報、1 件以上直接 57%、全件直接 0.5% | 200 / 57.0% / 0.5%（1 報） | MATCH |
| 26 | プレプリント等 55 報、判定可能 277 請求中 24% | 55 / 66/277 = 23.8% | MATCH |
| 27 | 抄録のみ 20 報・59 請求・全て U | 20 / 59 / 全て U | MATCH |
| 28 | d2_flag 10 請求・5 報 | 10 / 5 | MATCH |
| 29 | 生請求 1,485 行 − 解決の drop 14 = 解決後 1,471 | 1,485 − 14 = 1,471、キー集合が完全一致 | MATCH |
| 30 | 解決後に論文キー重複なし | 文字列キーは重複 0。ただし #15 のとおり同一論文が別キーで残っている（DOI/PMCID の重複は 0、seed_id CCI113 が 2 行） | MATCH（文字列キーとしては。実質は #15 の通り） |

追加所見: dominoSignal の 40654902 は DOI が 10.1101/2025.05.02…（bioRxiv）なのに layer = peer_reviewed。刊行版とのマッチング（notes）の可能性があるが、41746282（同 seed_id CCI073、別 DOI）と同一研究の二重計上である可能性が残る。同様に、同一手法名でプレプリントと査読版が両方入る組が約 15 組あり（DIISCO, FastCCC, GITIII, MDIC3 ほか）、「337 報」は研究数ではない可能性がある。

### A3 精巣再実装（tx1_auc, tx1_db_feature, fig7_ab, fig7_ab_stats）

条件: score_col=lrscore, tf_term=none, resource≠common_H（13 リスト）。「追加なし」= supplemented False、「追加あり」= True。

| # | 原稿の値 | 再計算値 | 判定 |
|---|---|---|---|
| 31 | 中央値 orig 0.359 → 0.673 | 0.3587 → 0.6730 | MATCH |
| 32 | fixed159 0.621 → 0.733 | 0.6206 → 0.7334 | MATCH |
| 33 | fixed_path 0.607 → 0.714 | 0.6067 → 0.7139 | MATCH |
| 34 | orig の n_eval 範囲 467–3,288 | 467–3,288 | MATCH |
| 35 | Spearman（ラベル付き被覆率 対 AUROC、追加なし）0.894 / 0.724 / 0.713 | 0.894 / 0.724 / 0.713 | MATCH |
| 36 | 12 リスト（CellCall 除く）Jaccard 距離 対 \|AUROC − CellCall\| 0.622 / 0.238 / 0.280 | 0.622 / 0.238 / 0.280 | MATCH |
| 37 | 支持−非支持の被覆率差 対 AUROC（orig）0.12 | 0.1154（→0.12） | MATCH |
| 38 | TF 項 dN 中央値 fixed159 +0.0768 → −0.0203 | +0.0768 → −0.0203 | MATCH |
| 39 | fixed_path −0.0025 → −0.0769 | −0.0025 → −0.0769 | MATCH |
| 40 | orig +0.0062 → −0.0325 | +0.0062 → −0.0325 | MATCH |
| 41 | CellCall リスト orig の評価対ペア数 691（TF 項なし）/ 355（あり） | 691 / 355 | MATCH |
| 42 | 被覆率・Jaccard 距離そのもの | tx1_resource_coverage.tsv の値を入力として使用。元のリスト（LIANA 配布物）が手元にないため独立再計算はしていない | CANNOT CHECK |

補足: CellCall のリスト規模は原稿本文で「1,141 pairs」（CellCall 論文）、表では 1,123（追加なし）/ 1,130（追加あり）。出典が違うので矛盾ではないが、読者には 3 つの数が見える（B2-3）。

### A4 Liu A3（pilot_db_cross, pilot_runs）

| # | 原稿の値 | 再計算値 | 判定 |
|---|---|---|---|
| 43 | 全パネル（union, list_a=full）N_gap +0.199、H_gap −0.277 | +0.1986 / −0.2769 | MATCH |
| 44 | 厳密版（list_a=mono）gap_a +0.031、gap_b +0.008、M_gap +0.019 | 0.0310 / 0.0080 / 0.0195 | MATCH |
| 45 | union_h N_gap +0.131、H_gap +0.124（211 対） | 0.1310 / 0.1236 / 211 | MATCH |
| 46 | common_h N_gap −0.199、H_gap −0.243（153 対） | −0.1987 / −0.2427 / 153 | MATCH |
| 47 | list_a=full の M_gap・D_gap は NA | 全 4 パネルで NA（gap_a・I も NA） | MATCH |

共有リスト 569 対は pilot_runs の n_injected = 569 と一致。

### A5 scTensor（sx1_sctensor_eval, scheme a_original）

丸めは 2 桁・四捨五入（half up）。各構造 45 パターン、15 設定。

| # | 原稿の値 | 再計算値（丸めなし / 丸めあり / 設定平均） | 判定 |
|---|---|---|---|
| 48 | 1 対 1 scTensor 0.446 / 0.446 / 0.442 | 0.4464 / 0.4458 / 0.4417 | MATCH |
| 49 | 1 対 1 Halpern 0.309 / 0.310 / 0.442 | 0.3086 / 0.3096 / 0.4423 | MATCH |
| 50 | 多対多 scTensor 0.334 / 0.335 / 0.407 | 0.3342 / 0.3347 / 0.4067 | MATCH |
| 51 | 多対多の最良比較手法 0.050 | 0.0498（cabelloaguilar と labelpermutation2、設定平均も 0.0497） | MATCH |
| 52 | Halpern 1 対 1、真パターン数 1/3/5 で 0.808 / 0.311 / 0.207 | 0.8084 / 0.3113 / 0.2071 | MATCH |
| 53 | scTensor が 1 位の設定: 多対多 15/15、1 対 1 8/15 | 15/15（厳密に上回る）、8/15 | MATCH |

注: 設定平均では 1 対 1 の Halpern（0.4423）が scTensor（0.4417）をわずかに上回る。原稿の「等しい（0.44 each）」は妥当だが、8/15 の勝敗数と合わせると「scTensor が第 1」とは言えない状態。

### A6 サイトカイン（cx1_concordance）

| # | 原稿の値 | 再計算値 | 判定 |
|---|---|---|---|
| 54 | scope=common かつ status=ok は全行 multi_subunit=False、サイトカイン 25 | 600 行全て False、25 種 | MATCH |
| 55 | ON − OFF の差が厳密に 0 | fold×cytokine×resource の 300 組で最大絶対差 0.0 | MATCH |

### A7 要旨

| # | 原稿の値 | 再計算値 | 判定 |
|---|---|---|---|
| 56 | 250 語以下（太字ラベル除く） | 250 語（空白区切り） | MATCH（上限ちょうど。1 語足すと超過） |

### 集計

MATCH 52、MISMATCH 3（#15, #16, #18。すべて同一原因: MultiSP の二重行）、CANNOT CHECK 1（#42）。

MISMATCH の修正案: 原稿・図 4 凡例・補足の「337 / 277 / 202 報」を「336 / 276 / 201 報」に改めるか、MultiSP の CCI113 行を ft_feature_resolution.tsv で drop して表側を直す（ablation_rates.tsv は既に 201/276 で、原稿と表が食い違っている）。

## Part B 初見の読者としての点検

読者像: 本研究を知らない計算生物学者。本文のみを読み、他ファイルは開かない。

### B1 各節で (i) 固定した入力 (ii) 数値の評価対ペア集合 (iii) 制限が実行前か後か が分かるか

| 節 | (i) 固定入力 | (ii) 評価対集合 | (iii) 実行前/後 | 総評 |
|---|---|---|---|---|
| 1 文献＋scTensor | 文献は明確（母集団・層・コード規則）。scTensor は「30 設定・比較手法 4」と書かれるが、同じ段落で「比較手法 4」「8 手法中 4」の関係が Methods/Limitations まで分からない | 文献は「パネル」「論文」の単位が明確。scTensor は「45 パターン」。単位は書かれているが、真のパターンごとに scTensor 側の最良パターンを選ぶ（真値を使った選択）ことが、比較手法（1 スコア）との非対称性として数値の直後に書かれていない | 該当は主に文献分類。ここでは「実行後に共通集合へ制限」を「単離する」方法に数える（後述 B2-1） | 部分的に可 |
| 2 再実行 | SingleCellSignalR 例: 遺伝子 242 個・版は明確。Liu: 試料 1 つ・両リスト・共有 569 対は明確 | 4 つのパネル（999 / 2,099 / 153 / 211）があるが、本文では「full panel」「Liu et al.'s original panel」「one full panel and another」（5 節）と呼び方が揺れる | 「共有リストを実行前に与える」と「実行後に評価を制限する」の区別は明確で良い。ただし 1 節冒頭と矛盾（B2-1） | 概ね可 |
| 3 精巣 | データ（CellCall 同梱 366 細胞）、ラベル 159、13 リスト、現行ネットワークは明確。ただし 13 リストは LIANA 配布物と Methods にしかない | 3 つの評価集合（orig 467–3,288 / 159 / 101）は定義されているが、「追加なしの固定集合」ではリストに無い対が最下位スコアとされ、AUROC は被覆率に機械的に依存する点が 3 節本文に出ない（7 節で初出） | 「追加」は実行前の介入、固定集合は実行後の評価制限。これが 3 節で明示されていない。また「これは結果の計算前に指定した」と書きつつ、固定集合は Limitations で「全結果を見た後に追加」と書かれ、矛盾（B2-4） | 不可（要修正） |
| 4 構成要素主張 | 母集団・層は明確 | 単位は「請求」で、論文内クラスタを無視した割合。論文水準の値は併記あり | 該当なし | 概ね可 |
| 5 成分利得 | trimean: パネル名が曖昧。TF 項: リスト 13、追加の有無、評価集合の 3 水準は分かる | 「one full panel and another」がどのパネルか不明（数値表では liu999=原著パネルと union=全パネルの利得）。「共有対に制限したパネルで利得は小さい」は 211 対のみ、153 対では +0.195/+0.151（表 pilot_db_feature）で、非記載 | 追加は実行前、固定集合は後 | 不可（パネル名・省略） |
| 6 対照実験 | 試料 1（A3）、434 スポット、サイトカイン 3 分割。入力は概ね明確 | 「上位 50/100/250」「20 細胞型」「25 種 vs 78 種」の絞り込みが本文からは見えにくい（Methods に 78 種、7 節に 25 種） | 事後の感度分析 2 つは明記され良い | 概ね可 |
| 7 / 図 7 | 精巣再実装の結果のみ。「単一データセット・13 リスト」と明記 | 3 評価集合ごとの相関、被覆率の定義（159 ラベル対のうちリストに含まれる割合）は書かれている | 固定集合の追加は事後と Limitations にしかなく、本文 7 節では不明 | 概ね可だが事後性が不明 |

### B2 曖昧・誤読されうる文、過大表現（具体）

1. **1 節冒頭「Only the second and third isolate the algorithm」**（実行前共有と、固有リスト実行後に共通集合へ制限する方式の 2 つ）と、2 節「Restricting the evaluation to shared pairs after running is not the same as giving both methods a shared list before running」・Limitations「we do not use such a restriction alone to separate the algorithm from the list」が矛盾。実行後制限が算法を単離するとの主張になっており、過大表現。「Only the second ... isolates ...; the third does so only when each method's score does not depend on the rest of the list」等に直す必要。
2. **2 節「given the same list, the two methods hardly differed on this panel, and the native difference came almost entirely from the lists」**: 直後に「共有リスト h では −0.277」とあり、同じリストを与えても差は +0.031 / +0.008 / −0.277 と大きく動く。M_gap 0.019 は a と b だけの平均で、h を含めると「方法部分」は一定でない。「almost entirely」「hardly differed」は a・b の 2 リストに限った記述だと明記すべき。また 0.019 は事前に決めた ±0.02 の境界のすぐ内側で、閾値判定に頼れない。
3. **1 節「22 used shared lists only」**と**「shared list was given before running in 99 panels」**: 前者の論文分類（harmonized_only）は H_pre に加え P_post（実行後に制限）と混在パネルを含む。読者は「共有=実行前」と読むので、22 報の中身が過大に見える。パネルの数え方（H_pre 99）と論文の分類が異なる定義を使っていることを本文で言う必要がある。パネル数 342 は論文ごとの数が不均等（最大 7）で独立単位でもない。
4. **3 節「This was specified before any result was computed」**（再実装）と、Limitations「the fixed evaluation sets shown in Fig. 7 were added after all results had been seen」の矛盾。要旨の「0.62 から 0.73」は固定集合（159 ラベル対）の値で、事後の追加分析に基づく。本文の 3 節にも要旨にも「事後」の表記がない。
5. **要旨「the third paper's code added every evaluated pair to every list, which alone raised the median AUROC from 0.62 to 0.73」**: 数値は著者の再実装（366 細胞の同梱データ、現行ネットワーク、LIANA のリスト）の結果であり、第 3 論文自体の結果ではない。「in our reimplementation」を要旨に入れるべき。また「追加なし」では欠けたリスト対が最下位スコアになるため、159 ラベル対の AUROC は定義上リストの被覆率に依存する。0.62→0.73 は「追加の効果」と「欠測対の扱い」が混ざった値であり、「alone」は強い。
6. **7 節「it ... did not (Spearman 0.12)」**: n=13 の 0.12 は「関連なし」の証拠ではなく、検出力のない結果。さらに、被覆率を使った 0.89 も、被覆率の高いリスト（CellCall 由来リスト）と他との差、リスト規模、ラベルの出所（CellCall 予測対）が絡むため、「coverage shapes the score」まで言えるのは精巣 1 データ内の観察に留まる。**「The farther a list was from CellCall's own list, ..., the larger the change」**: 12 点の ρ は 0.62 / 0.24 / 0.28 で、後 2 つは n=12 では 0 と区別できない（概算 p≈0.45）。「0.24 and 0.28 on the fixed sets」を傾向として併記する書き方は強い。相関はリーク（ラベル再利用）の証拠でないと明記されており、これは良い。
7. **要旨・結論「Reported gains ... often cannot be credited to the algorithmic component」**: 取り上げた事例は少数の主要事例で、「often」の根拠になる代表性は述べられていない（「frequently cited nine panels」の選定基準も本文にない。1 節）。
8. **1 節 scTensor 段落**: 「mean AUPR was highest for scTensor」は、真のパターンごとに scTensor の最良一致パターンを選ぶ（真値を使った選択）条件下の比較で、比較手法は 1 スコア。本文は「共通尺度での優位ではない」と先に述べていて良いが、数値（0.33 対 0.05）の直後に再度明記がない。45 パターンを独立でないと書く点は良いが、その後も 45 パターン平均を第一の結果として使う。1 対 1 では設定平均で Halpern が僅かに上（0.4423 対 0.4417）、8/15 勝のみで、「scTensor が最良」とは言い難い。
9. **5 節「by 0.075 on one full panel and 0.035 on another」**: 0.075 は liu999（Liu らの原パネル）、0.035 は union（全パネル）。「one full panel」は誤称。2 節の呼称とも不一致。また、「共有対に制限したパネルでは利得は小さい（−0.011、−0.024）」は union_h のみ。common_h では +0.195（固有）/ +0.151（共有）で、省略されている。2 節の「制限は設計に依存する」という主張を自ら支持する例なので、載せるべき。
10. **5 節「its median gain in AUROC ... fell from +0.077 to −0.020 ...; only the first changed sign」**: 「only the first」が何を指すか（159 ペア）。範囲（−0.0 ± 0.02 の許容幅との関係）が文中にない。±0.02 の「意味のある差なし」基準で見ると、fixed_path の −0.003 は無差、−0.077 は有意差。基準の適用が文から読めない。
11. **4 節「Only 16% were direct tests whose outcome measured the benefit claimed」**: 分母が 939 請求か直接 243 かが読みにくい（表では 939）。**「The 55 eligible preprints gave ... (24% of 277 judgeable claims)」**: 直前の「277 eligible」（論文数）と数字が偶然一致し、混同する。さらに「preprints」は他の層 6 報も含む。
12. **2 節 SingleCellSignalR「so the observed absence of overlap says nothing about the algorithms」**: ランダム選択モデルで共有対が出る確率 0.22 は、無重複が 78% の確率で偶然起こりうることを示すのみ。「nothing」は言い過ぎで、「は算法の違いの証拠にならない」程度。また要旨の「the list explained」は「入力遺伝子の被覆と一覧の構成」を指しており、「list」だけでは遺伝子数 242 の影響が見えない。
13. **2 節「Reaggregating ... reproduced them exactly in every case」**: 直後に「距離を対称にして初めて一致」と「p 値 2 件が入れ替わりに見える」とあり、「exactly」と矛盾しやすい（変更を加えたうえでの一致）。
14. **6 節「An evaluation that rewards closeness, such as the distance enrichment score of Section 2, would reverse the sign of the distance term」**: 未検証の予測が断定形。「would」を「may」にするか、検証を示す。
15. **要旨「two such components added no more than matched controls」**: 3 成分を検証し 2 成分を挙げる。多量体規則 top 50 では 0.082 が対照平均 0.042 より高く（範囲内）、「no more than」は範囲内という意味で、平均との差は読み手に誤解を与える。
16. **「13 lists」の二重使用**: 1 節の ESICCC 枠組み（13 リストを 3 手法と組合せ）と 3 節の TFActProfiler（13 リスト）。読者は同一物と思いうる。
17. **Methods の版情報**: 「nnTensor 1.0.1」（再実行段落）と「分解 nnTensor 1.4.0・評価 1.1.5」（scTensor 段落）が並び、どちらがどの実験か本文から分からない。
18. **Section 6 サイトカイン**: 本文「20 細胞型」、表の行ごとの n_ct は 18–19。Methods「78 種」、7 節「25 種」の関係は書かれているが、結果段落（90 種、20 細胞型）では 3 つの絞込みが一続きに見える。

### B3 内部コード名・ファイルパス・関数名

- 本文（manuscript.md）に TX1, SX1, CX1, MX1, SP1, R185 等の内部コード名は **なし**（grep 確認）。ただしファイル名の記載が 2 件: 補足情報節の `supplementary_methods.pdf`、`supplementary_tables.xlsx`（ファイル名）。CLAUDE.md の「本文・図表にファイル名を書かない」に抵触しうる。補足ファイルは「Additional file 1/2」だけで足りる。
- Availability の `rba-experiments3` リポジトリ名と URL は内部名の露出だが、公開リポジトリ参照としては必要。要判断（内部ラベルではなく実在リポジトリ名）。
- figure_legends.md の冒頭説明（凡例本体の前）に `manuscript/figures/`、`manuscript/tables/figure_source_data/fig<N>_<panel>.tsv`、`scripts/figures/make_manuscript_figs.py` というパスとスクリプト名。凡例本文には無いが、投稿用に使うファイルなら冒頭ブロックは除去が必要。
- 「Additional file 3」: CLAUDE.md は 3 ファイル（Methods PDF / Figures PDF / Tables XLSX）とするが、原稿は 2 ファイル（Methods と Tables）で、手順書と食い違い。意図なら問題なし。
- 「sample A3」はデータセット名（Liu らの試料名）で、内部コードではない。

### B4 最重要の読者側問題（5 件）

1. 1 節冒頭の「第 2・第 3 の方式が算法を単離する」と 2 節・Limitations の「実行後制限は単離しない」が矛盾（B2-1）。
2. 3 節の「計算前に指定」と Limitations の「固定評価集合は全結果を見た後に追加」が矛盾し、要旨の 0.62→0.73（固定集合）が事後分析であることがどこにも書かれていない。さらに「our reimplementation」でなく第 3 論文のコードの効果のように読める（B2-4, B2-5）。
3. 2 節の「同じリストなら両手法はほぼ差がない」は、共有リストでは −0.277 になる結果と衝突し、方法部分が定数に見える（B2-2）。
4. 5 節のパネル名が不正確（「one full panel」）で、共有対制限パネルの一方（common_h：+0.195/+0.151）が省略され、自説（制限は設計に依存する）の反例になる値を隠す形になっている（B2-9）。
5. 論文数 337/277/202 が MultiSP の二重行で過大（実質 336/276/201）。表（ablation_rates.tsv は 201/276）と原稿が不一致（Part A #15/#16/#18）。
