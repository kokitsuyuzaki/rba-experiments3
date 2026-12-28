# 引用点検レポート（manuscript.md 英語版）

点検日: 2026-12-28。対象: `manuscript/manuscript.md` と `manuscript/references.bib`。原稿は未編集。
一次資料はすべてローカルのもの（`/data/rba3/raw/literature/`、`/data/rba3/src/`、`/data/rba3/raw/zenodo/`）。Web は未使用。
判定: SUPPORTED / PARTLY / NOT SUPPORTED / CANNOT VERIFY。

## 1. 引用箇所ごとの判定

| 行番号 | 引用キー | 主張（要約） | 判定 | 根拠（原文の短い引用と位置） | 備考 |
|---|---|---|---|---|---|
| 44 | li2026review; cesaro2025review | 数十の計算手法が相互作用を間接的に推定する | CANNOT VERIFY | 両レビューの全文がローカルにない（ft/ を title/DOI で全文検索したが該当なし） | 一般的記述で、引用の位置づけとしては妥当と思われる |
| 59 | liana2022 | リストを変えると、手法を変えるのと同程度に予測が変わる（複数手法×複数リスト） | SUPPORTED | PMC9184522 Results「Overlap of predictions」: 手法違いの Jaccard 中央値 0.080（0.045–0.112）、資源違い 0.119（0.085–0.132）。「both the choice of method and the resource can have a considerable impact」。16 資源×7 手法 | 「同程度」は妥当。資源側がやや重なりが高い（Fig. 5） |
| 60 | ku2026spatial | 各手法の固有リストと共通リストの両方で報告し、順位が変わる | PARTLY | PMC13174004 Results「native-DB」「common-DB」の2設定で報告（確認）。順位については「CellNEST (75.7%), SpaCCI (75.7%), COMMOT (72.0%)…」が native、common では「SpaCCI and SpaTalk achieved the highest average F1 scores (both 61.0%)」。Discussion「database harmonization does not uniformly improve precision–recall balance」 | 「rankings shift」という明示の文はない。上位手法が入れ替わるという内容は読み取れる。「手法の順位が変わる」と言い切るのは解釈。表現を「上位の手法が入れ替わった」程度にするか、Fig. 3/S35 の順位を直接確認するとよい |
| 67 | dacrema2019progress | 各研究の評価を保ったまま、比較が落としていたものを足して再分析した | CANNOT VERIFY | 全文がローカルにない | 文献の既知の内容（再現性と単純ベースラインとの比較）と整合するが、本点検では確認できない |
| 94 | cellcall2021 | CellCall の 1,141 ペアが他の4手法にも共通リストとして使われた | SUPPORTED | PMC8421219 Methods: 「the 1,141 L–R interactions from the dataset embedded in CellCall were used for the other four methods」 | |
| 97 | cellchat2021 | CellChat は、競合手法が複合体の一部サブユニットだけを検出した予測を、CellChat 自身のデータベースに基づき偽陽性と数えた | SUPPORTED | PMC7889871 Methods: 「false positive interactions are defined by the interactions with multi-subunits that are partially identified by iTALK and SingleCellSignalR. The ground truth … is based on our curated CellChatDB」 | |
| 97 | cellchat2021 | その偽陽性率の分母は書かれていない | SUPPORTED | 本文「the average rate of false positive interactions … 10.6% and 14.3%」。Suppl. Fig. 10 の凡例は「We compute the percentage of false positive interactions」とあるのみで分母の定義なし（MOESM1 l.484–490） | 監査所見。論文側に分母の記述は見つからない |
| 97 | cellchat2021 | 平均した4データセットは独立でなく、一方が他方の部分集合 | PARTLY | 本文は「the same four mouse skin datasets」。SI の統計記載に「E14.5 dataset」と「DC_Placode」（E14.5 の空間的に共局在する4細胞集団）の両方が現れる（MOESM1 l.218, 504） | 論文自身は「部分集合」と明言していない。DC_Placode が E14.5 の部分集合である点は読み取れる。4つの内訳の特定は未確認 |
| 100 | esiccc2023 | 13 のリストを3手法で順位付けした枠組みで、精度ラベルは各手法の予測ペアにのみ付くため、リストを変えると採点対象も変わる | PARTLY | PMC10691505 Results「CCCbank … 13 LR databases」「Fig. 11B … RNAMagnet, CellChat, and scSeqComm … each equipped with different databases」。ラベル付けは Methods「if the CAGE expressions of ligand … and receptor … are both >10 TPM, … labeled as a positive sample」。コード `SunXQlab_ESICCC/Step5_BenchBasedCAGEProteomic/ScriptForCAGE.R` L53–99 で `result$label` を各手法の予測行（`result`）に付与 | 3手法×13 リストの全組合せを順位付けしたかは本文から確認できない（Fig. 11B の中身は図）。ラベルが予測ペアのみに付く点は論文本文には書かれておらず、コードで確認した |
| 102 | dcjcomm2024 | 本文は、共通リストで全手法の検出ペアが増えたと述べるが、補足表では2手法で減少または不変 | PARTLY | 本文 l.497「when using the DcjComm-DB database instead of their default databases on Guerrero, Joost, and Wang datasets, all the above methods detect more L-R pairs and significant pathways (Additional file 2: Table S10)」。Table S10: DcjComm は LR 数・経路数とも不変（969/4803、114/4567、319/5580）、CellCall の Wang 経路数も不変（1656→1656）。Table S11: CellCall の Deng LR 数 23→15（減少）、DcjComm は不変 | 「減少または不変の2手法」は DcjComm（不変、S10 と S11）と CellCall（S11 で減少、S10 では Wang 経路数が不変）で成立。ただし該当の本文文（S10、3データセット）の範囲では減少はなく、DcjComm の不変のみ。減少は S11（Deng）。本文の Deng の段落には「all other methods except for the CellCall method detect more pathways」とも書かれている。参照する表（S10 と S11）を明記すると正確 |
| 106 | sctensor2023 | scTensor は複数のパターンに分解し、比較手法は1相互作用につき1スコアなので、同一条件で比較できない | SUPPORTED | PMC10631077 Methods: 「Because tensor decomposition is an unsupervised learning methods, we cannot distinguish which CaHs are enriched within the ground truth CCIs in advance … we used the combination of CaHs from scTensor and ground truth CCIs with the maximum metrics values」 | 「比較できない」は著者らの解釈。論文は「同一条件で比較できない」とは書いていないが、事実関係は一致 |
| 106 | sctensor2023 | 2023年の論文は、真のパターンごとに最も近い scTensor パターンを対応づけ、そう述べている | SUPPORTED | 同上（最大の評価値を与える CaH と真の CCI の組合せを使う） | 「closest」は「最大の指標値」に相当 |
| 115 | liu2022 | 空間ベンチマークの16ツール全ての distance enrichment score | SUPPORTED | PMC9575221 Abstract: 「apply an evaluation workflow to 16 cell-cell interaction tools」（15 ツール + LR product ベースライン） | 再集計が一致した点は本稿自身の結果 |
| 117 | cellcall2021 | 5 ツールの文献支持数、Fisher 検定 p 値（CellPhoneDB 0.396、CellChat 0.586 と報告） | SUPPORTED | Results「CellPhoneDB (81.48%, Fisher's exact test P = 0.396), CellChat (78.57%, … P = 0.586)」。Table S3（xls）は159行、PMID 列に「no」が80行で、支持ありは79。再計算値は CellPhoneDB 0.586、CellChat 0.396（`results/tables/cellcall_tableS3_reagg.tsv`） | 取り違えの記述は妥当（報告値と再計算値の入れ替わり） |
| 122 | scsr2020 | SingleCellSignalR は、予測と scTensor の予測が例示データで共通ペアを持たなかったと報告 | SUPPORTED | PMC7261168 Discussion: 「We found two reliable LR pairs whereas scTensor returned 14 pairs, none in common, see Supplementary Table S2」 | 「242 遺伝子」は本稿自身の所見で、論文に記載なし |
| 133 | liu2022 | Methods に、CellChat のデータベースが各手法のリストに置き換えられたと書かれている | PARTLY | PMC9575221 Methods: 「For the rest of the tools, we simply replaced their original databases by the CellChatDB to guarantee the comparability」。ただし CellCall、Connectome、NicheNet、scMLnet は「kept their original databases, and only selected interactions common in CellChat」 | SingleCellSignalR は「the rest」に含まれ置換対象なので、本稿の使い方では成立。ただし「each method's own list」を置換したという一般化は4ツールには当てはまらない |
| 133（l.131-132） | liu2022 | 距離濃縮スコアが高いほど、予測が空間的に近い細胞種の間に多く落ちる | PARTLY | Methods「we defined the distance enrichment score (DES) to quantify the consistency between excepted and observed spatial distance tendencies. The higher DES indicates the better consistency」 | DES は、近距離型と遠距離型の両方の既知ペアの期待順と観測順の一致度（GSEA 型）。本稿の説明は近距離側のみで、遠距離側が抜けている |
| 157 | cellcall2021 | 5ツールのうち少なくとも1つが予測したペアだけを文献検索し、159ペア、うち79が支持 | SUPPORTED | Table S3（xls）: 159 行、各ツール列の合計は CellChat 42、SingleCellSignalR 70、iTALK 63、CellPhoneDB 54、CellCall 47。PMID が「no」は80行で、支持は79 | 「予測されたペアのみを調べた」は Table S3 の構成から確認できる（本文は「the curated literature related to these intercellular communications」） |
| 160 | deepcci2023 | 同じ159ペア・同一ラベル・同一の CellCall 列を報告し、自手法と2つの新比較手法を、その集合内でのみ採点 | SUPPORTED | PMC10558043 Results「see Supplementary Data S6 for details」。Data S6（csv）は159行、literature 列の合計は79。CellCall Table S3 と突合: 159/159 行が一致、CellCall 列 159/159 一致、ラベル 159/159 一致。新比較手法は CytoTalk と NATMI | 突合は本点検で再実行した |
| 161 | tfactprofiler2026 | リストにキュレーション済み相互作用が欠けている場合は補われたと記載 | SUPPORTED | PMC13575427 Methods: 「Several downloaded resources lacked literature-curated ST-to-SSC interactions and were therefore supplemented with these interactions to enable evaluation」。13 資源（HPMR … consensus）を列挙 | |
| 161–162 | tfactprofiler2026 | 公開コードは評価対すべてを13リスト全てに追加し、ラベルファイルにないペアを未支持として採点 | SUPPORTED（コード） | `/data/rba3/raw/zenodo/tfactprofiler_20779282/supplement.py` L668「resource_for_run = pd.concat([resource_df…, prior_lr_pairs])」、L673–676「B = pd.merge(…, how="outer")」「B["literature"] … .fillna(0.0)」 | 論文本文には書かれておらず、コードで確認した所見 |
| 206 | cellchat2021 | CellChat は各細胞種の発現を Tukey の trimean（四分位の頑健な平均）で要約 | SUPPORTED | PMC7889871 Methods/Note: 「trimean (i.e., the method used in CellChat)」。コード `R/modeling.R` L8「By default = "triMean"」 | 「Tukey の」「四分位」は一般的な説明で、論文には明示されていない |
| 246 | oesinghaus2025cytokine | 12 ドナー、90 サイトカインで刺激した末梢血細胞のトランスクリプトーム | CANNOT VERIFY（本文）／数値は整合 | プレプリントの本文がローカルにない。公開データ: `theislab_HumanCytokineDict/annotations/donor_metadata.xlsx` は12行、`cytokine_info.xlsx` の suggested_order は90行、`parse_cytokine_deg_censored.csv` のサイトカインは90種 | 数値は公開物と整合 |
| 280 | liana2022 | 共通データで、リストは手法と同程度に重要 | SUPPORTED | 59行目と同じ | |
| 281 | ku2026spatial | 空間手法の順位が共通リストで変わる | PARTLY | 60行目と同じ | |
| 375 | liu2022 | 腸サンプル A3、単一細胞データ、対応する空間切片、著者らのスコア関数を使用 | SUPPORTED | PMC9575221 Methods: 「Two samples (A3: GSM4797918, A4: GSM4797919)」。A3 の GEO は l.434 の GSM4797918 と一致 | Zenodo 7125650 は論文に記載がなく未確認（liu2022_zenodo は別途ローカルにある） |
| 380 | oesinghaus2025cytokine | 公開 pseudobulk、12 ドナー | CANNOT VERIFY（本文）／整合 | `/data/rba3/raw/cytokine_dict/pseudobulks_20260203.zip`（2,090 ファイル）、ドナー12 | 20 細胞種・78 サイトカインは本稿自身の選択 |
| 387 | sctensor2023 | 公開コードを変更せず30設定で実行、scTensor を5回実行し再構成誤差最小を採用（原著どおり）、1,000 回置換の比較手法4つは未実行 | PARTLY | 論文: 「30 datasets with an E10 threshold」（細胞種 3/5/10/20/30 × 2 様式 × 3 CCI 種 = 30）。コード `synthetic_datasets/src/sctensor.R` L40–41: `NMF(…, runtime=5, rank.method="rss", …)`。`num.perm=1000` は cabelloaguilar.R、labelpermutation.R、halpern.R 等に存在 | 「5回実行して最小誤差を採用」は `runtime=5` で NMF を5回走らせる記述に対応するが、最小誤差の選択は NMF 関数の既定動作で、論文本文には書かれていない。「（1–5 パターン）」は論文の「1, 3, or 5」で、「1–5」は粗い要約（1, 3, 5 の3値） |
| 436 | oesinghaus2025cytokine | 同論文とともに公開された pseudobulk | CANNOT VERIFY（本文）／整合 | 上と同じ | |

## 2. 参考文献エントリの突合（front matter との照合）

照合できたもの（タイトル、著者、年、雑誌、巻号、DOI が一致）:
scsr2020, cellchat2021, cellcall2021, deepcci2023（著者15名の順序も一致）, tfactprofiler2026（2026-09-15、54巻17号）, liu2022, liana2022, esiccc2023（Genome Res 2023-10）, dcjcomm2024, sctensor2023, ku2026spatial（27巻）。

照合できなかったもの（全文なし）: li2026review, cesaro2025review, dacrema2019progress, oesinghaus2025cytokine（theislab リポジトリの README の書誌と、タイトル・DOI・著者がおおむね一致。bioRxiv の DOI 形式が 10.64898/ なのは README と同じ）。

本文で未引用のエントリ: sctensor2019, scsdne2025, spahcc2026, scseqcommdiff2025（pandoc は引用されたものだけ出力するので、本文に出ないのは問題ない。補足側で使っていなければ削除可）。

## 3. 修正が必要・推奨の項目

1. 行 60・281（ku2026spatial）: 「rankings shift」は論文に明示の文がない。native と common で上位手法が入れ替わる内容は読み取れるので、「最良手法が入れ替わった」へ表現を弱めるか、図で順位を確認する。
2. 行 102（dcjcomm2024）: 「減少または不変の2手法」は表をまたいで成立する（DcjComm は不変、CellCall は S11 の Deng で減少）。該当文の範囲（S10）に減少はないので、表 S10 と S11 を区別して書くと正確。
3. 行 133（liu2022）: 「CellChat のデータベースが各手法のリストに置き換えられた」は、CellCall、Connectome、NicheNet、scMLnet には当てはまらない（元のデータベースを CellChat と共通の部分に絞った）。「ほとんどの手法で」とするか、SingleCellSignalR に限定して書く。
4. 行 130–132（liu2022）: DES の説明は近距離側のみ。遠距離側（既知の遠距離ペアが遠い細胞種間に落ちること）も含めた説明にするのが正確。
5. 行 100（esiccc2023）: 「13 リストを3手法で」は Fig. 11B の内容を図から確認していない。ラベルが予測ペアのみに付く点は論文本文になくコード由来なので、コードに基づく所見と分かる書き方にするとよい。
6. 行 387（sctensor2023）: 「1–5 パターン」は論文では 1, 3, 5 の3値。「5回実行して最小誤差」は論文本文に記述がなくコード（`runtime=5`）由来。
7. 検証不能: li2026review, cesaro2025review, dacrema2019progress は全文がローカルにない。oesinghaus2025cytokine の本文も同様（数値のみ公開データで整合）。入手できれば再確認する。
