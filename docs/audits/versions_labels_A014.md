# A014 点検メモ: 同一研究の版・DeepCCI の収載数・CellCall の文言（2026-12-30）

点検者は AI エージェント（Claude）であり、独立したヒトの査読者ではない。既存ファイルは変更していない。
判定は台帳の欄、キャッシュ済み全文（`/data/rba3/raw/literature/ft/`）、PubMed / Europe PMC の書誌、公開リストのファイルに基づく。
リポジトリのコードは実行していない（`.rda` は Python の rdata で読んだだけ）。不明は不明のまま残した。

出力: `results/tables/ledger/recheck3/` の `version_groups.tsv`、`version_claim_concordance.tsv`、`version_counts.tsv`、
`label_listing_by_definition.tsv`、`label_listing_pairs.tsv`。

## A. 同一研究の版

### A1. STARComm（PMID 43134888 と 40832247）
- 同一研究の二つの版と確認した。bioRxiv v1（2025-08-11、10.1101/2025.08.07.669133）と Research Square v1（2026-11-23、10.21203/rs.3.rs-11434726/v1）。
  根拠: 手法名とコードリポジトリが同じ、bioRxiv の著者 10 名全員が Research Square 版にいる（1 名追加）、報告値が同じ
  （ARI 0.40・SD 0.13、0.7 対 0.20/0.01/0.01、12.63 秒、Moran I 0.94）、両側の台帳 notes が同一研究と記載。題名は書き換えられている。
- 本文は版の間で変わっている（キャッシュ済み全文で確認）。したがって判定の不一致の一部は版の内容の違いである。
- 主張の対応（成分側、A = Research Square 6 件、B = bioRxiv 5 件）:

| A | B | 判定 A / B | 一致 | 備考 |
|---|---|---|---|---|
| -1 ExpressionOnly との比較 | -1 の一部 | D1 / P（交絡） | 不一致 | 基準法の記述が版で異なる（A: STARComm と同じビン化・z スコア・Leiden。B: z スコア、UMAP、UMAP 座標でのクラスタリング）。各判定は自版の記述に沿う。正解の独立性・循環性の欄は逆（yes,no / no,yes）で、これは未解決 |
| -4 COMMOT・SpatialDM との比較 | -1 の一部 | P / P | 一致 | 内訳（他手法 / 交絡）と正解の欄は不一致・未解決 |
| -2 TACIT 閾値 | -2 | D1 / N | 不一致 | A には 8 種の代替二値化との比較（補足図 1e）があり、B の本文には無い。版の内容の違い。統合後の判定は未解決（どの版を代表とするかが計画に無い） |
| -3 KDE（帯域幅） | -3 | D1 / N | 不一致・未解決 | 両版とも帯域幅の感度のみで、KDE を外した条件は無い（両 notes に記載）。A012 の規則（パラメータ比較のみは直接でない）では A の D1 は自身の notes と合わない。P か N かは未解決 |
| -5 速度 | -4 | P / P | 一致 | |
| -6 テンソル表現（seed 由来） | なし | X / – | 対応なし | |
| なし | -5 GVHD 転帰との関連 | – / P（事例のみ） | 対応なし | A では未記録 |

- 比較パネル（A 5、B 4）: ARI（A の 1 パネル = B の 2 パネル）、Moran I、実行時間の 3 組が対応し、`db_setting_std` は全て unknown で一致。
  A の実データ 2 パネル（Xenium、MERSCOPE）は B に対応なし（B の版に同じ比較があるかは未確認）。

### A2. 他の版の組（全層）
- 同一研究の版（プレプリント → 刊行、または二つのプレプリント）は 18 組（`group_type = same_study_versions`）:
  Scriabin、NeuronChat、exFINDER、LIANA+Tensor-cell2cell、spacia、FastCCC、SpaceBF、SigXTalk、dominoSignal、GITIII、scRICH、DIISCO、
  CrossExpression、MetaLigand、QuadST、Lignature、STARComm、Lopez ら（無名、除外 / 保留層）。
- 同じ層の中に二つの版があるのは STARComm のみ（プレプリント層、両側）。主解析の層の中に版の重複は無い。
- 成分側プレプリント層 57 記録のうち 14 記録は、主解析（13）または刊行版未確認の層（1: spacia）にある研究の前の版。ほかに 2 記録
  （CrossExpression、LIANA+Tensor-cell2cell）は刊行版が保留層にある。`same_method_has_peer_reviewed_record` = True の 18 件
  （プレプリント層 16 + 除外層 2）と整合する。STARComm の組はこの列では拾われない。
- 比較側プレプリント層 32 記録のうち 9 記録は主解析（8）または刊行版未確認（1）の研究の前の版。
- 層をまたぐ 14 組（成分側）のうち、判定コードの内訳が二つの記録で同じなのは 2 組のみ（exFINDER、MetaLigand）。D1 の合計は両側とも 20、主張数は 80 対 77。
  spacia は両記録とも bioRxiv v4、dominoSignal・SpaceBF・scRICH はプレプリント記録も刊行版本文から判定されており、同じ本文を二度判定して内訳が異なる。
  主張単位の照合はしていない（STARComm のみ実施）。どちらが正しいかは判定していない。
- 同じ手法名の別論文（プロトコル、解説、後続版・拡張; `same_method_other_article`、17 系統）は別の研究として扱い、件数には合算していない。
  計画の「後続版は名寄せ」がこれらを 1 件に数える意味かは計画文からは決まらない。手法名で束ねると主解析は成分側 195 → 186、比較側 101 → 97 系統。

### A3. 件数（表から再計算）
- 検算値は再現した: 成分側 主解析 195 報 / 983 主張 / D1 221（K = 906）、プレプリント層 57 記録 / 311 主張（D1 70、K 286）。比較側 主解析 101、プレプリント等 32（98 パネル）。
- 研究単位:

| 側 | 層 | 記録 | 研究 | 主張・パネル | 統合後 |
|---|---|---|---|---|---|
| 成分 | 主解析 | 195 | 195 | 983 | 983（D1 221、変化なし） |
| 成分 | 刊行版未確認 | 4 | 4 | 25 | 25 |
| 成分 | プレプリント等 | 57 | 56 | 311 | 305–307（STARComm の統合方法で変わる）。D1 67–70 / K 281 = 23.8–24.9%（現行 70/286 = 24.5%） |
| 成分 | 抄録のみ | 20 | 20 | 59 | 59 |
| 比較 | 主解析 | 101 | 101 | 426 | 426 |
| 比較 | 刊行版未確認 | 2 | 2 | 7 | 7 |
| 比較 | プレプリント等 | 32 | 31 | 98 | 93–95 |
| 比較 | 抄録のみ | 1 | 1 | 2 | 2 |

- 各研究を最上位の層で 1 回だけ数える場合（層の順は本点検の便宜上の規則）: 成分側プレプリント層は 42 研究（43 記録、231 主張、D1 50/209 = 23.9%。
  STARComm を 1 回にすると 225–227 主張、D1 47–50 / 204 = 23.0–24.5%）。比較側は 22 研究（23 記録、69 パネル。STARComm を 1 回にすると 64–66）。
- 主解析の見出しの数値（195 / 983 / 221、24.4%、比較側 101）は版の統合で変わらない。

## B. DeepCCI のリストへの収載数（159 対）

用いたファイル: クローン内 `Interaction_model/LRDB/LRDB.human.rda`（interaction 5,127 行、complex 157 行。interaction_name・ligand・receptor 列は
論文の Supplementary Data 1 と同一）、CellCall の `inst/extdata/new_ligand_receptor_TFs.txt`（一意 1,141 対）、`cellcall2021_tableS3.tsv`。

| 定義 | DeepCCI | CellCall |
|---|---|---|
| (i) 文字列一致（変換なし。DeepCCI は名前の区切りが `_`） | 0 | 159 |
| (i) リガンド列 + "-" + 受容体列 と一致 | 102 | 159 |
| (i) 区切り文字のみ正規化した一致（従来の「完全一致 106」） | 106（正例 47、負例 59） | 159 |
| (ii) 方向とサブユニット集合のキー一致 | 106（47、59） | 159 |
| (iii) サブユニット包含・同一行・全受容体サブユニット（従来の 153 の定義） | 153（78、75） | 159 |
| (iii) 同一行・いずれかの受容体サブユニット | 153 | 159 |
| (iii) 遺伝子が別々の行にあってもよい | 159 | 159 |

- 検算値 153（包含）と 106（文字列）は再現した。含まれない 6 対も従来と同じ（WNT5B-FZD5/7/10、IL13-IL2RG、VEGFA-EGFR、VEGFA-PDGFRA）。
- 153 のうち 47 対（正例 31、負例 16）は、DeepCCI のリストでは追加のサブユニットをもつ行の一部としてだけ現れる
  （例: CTF1-IL6ST は CTF1 –（LIFR+IL6ST）の行のみ）。同じ対として収載されているのは 106 対。
- CellCall のリストはどの定義でも 159/159。ただし公開ファイルは論文より後のコミット（2023）である（従来の注記どおり）。

## C. CellCall の文言

原著（Zhang et al., Nucleic Acids Res 2021、キャッシュ済み全文）の該当箇所:
- Results: "CellCall, CellPhoneDB, CellChat, iTALK and SingleCellSignalR identified 47, 54, 42, 63 and 70 intercellular communications from Sertoli cells to SSCs by their own default cut-offs, respectively (see Supplementary Table S3 and Supplementary Materials for details). In the curated literature related to these intercellular communications, over 87% of CellCall-identified intercellular communications (41/47) have been reported to be involved in spermatogenesis"
- Methods: "The rules of literature curation are as follows: (i) the ligand and/or receptor has been mentioned to be expressed in testicular cells; (ii) the receptor has been reported to be located in SSCs and (iii) the L–R interaction has been reported to be related to spermatogenesis."
- Methods: "Meanwhile, the 1,141 L–R interactions from the dataset embedded in CellCall were used for the other four methods."
- Table S3 の題（既存監査の記録による）: "Table S3.Literature curated of the inferred intercellular communications"

読み取れること:
- 文献を調べた対象は、五つのツールが既定の閾値で選んだ対（"these intercellular communications"、"the inferred intercellular communications"）。
  原著は「和集合」とも「それ以外は調べていない」とも書いていない。Table S3 が 159 行で、全行が少なくとも一つのツールに選ばれ（どれにも選ばれない行は 0、
  一つだけに選ばれた行は 101）、和集合にあたることはファイルからの確認である。
- 正負は対ごとに文献で決められた（規則 i–iii。三つすべてが必要かは明記なし）。Table S3 に明示のラベル列は無く、「PMID 列が "no" でない = 支持あり」（79/159）は
  本監査の読み方で、報告値（41/47 など）と一致する。
- つまり手法の出力が決めたのは「どの対を調べるか」であり、ラベルの値ではない。ROC での未選択対の扱いは原著に記載がない。

原稿の該当文と指摘（行番号は現行ファイル）:

| 箇所 | 現行の文 | 指摘 |
|---|---|---|
| manuscript.md 24（要旨） | its labels covered only pairs the first paper's methods had predicted | 正確。「first paper's methods」は同論文で比べた五つのツールの意 |
| manuscript.md 238、523; supplementary_methods.md 144 | a truth defined from the methods' own outputs / truth defined from the methods' outputs | 不正確になりうる。ラベルが出力から導かれたと読める。経路名を「評価する対が手法の出力から選ばれた」に |
| manuscript.md 243–244 | CellCall built the benchmark by searching the literature only for the pairs that at least one of five tools had predicted: 159 pairs, 79 of them judged supported | 実質は正確。「only」と和集合は Table S3 からの確認であり原著の明記ではない。その旨を添える |
| manuscript.md 244–245 | Pairs that no tool predicted were never examined, so the truth was defined from the methods' outputs. | 不正確。(a)「never examined」は原著に無く、整理表に無いことしか分からない。(b) ラベルが出力から定義されたと読める |
| manuscript.md 249 | Its own list contains 153 of the 159 pairs. | 定義に依存。同じ対としては 106、複合体の一部としての包含を含めて 153 |
| manuscript.md 255 | Whether labels were reused for training could not be resolved for any of the three papers. | 再利用を主張してはいないが、疑いを示唆しうる。どの論文も再利用を述べていないこと、CellCall に学習モデルの記述が無いこと、DeepCCI が述べる学習ラベルは 3 手法の有意判定であることを添える |
| manuscript.md 383 | they are not evidence that labels were reused for training | 問題なし（否定の明記） |
| manuscript.md 410–411 | the testis benchmark was defined from one paper's predictions, reused without change | 不正確。「予測から定義」はラベルが予測由来と読める。「変更なしに再利用」をファイルで確認できたのは DeepCCI のみ |
| manuscript.md 425–426（提言 3） | do not search the literature only for predicted pairs | 問題なし |
| supplementary_methods.md 167–168 | CellCall's 159 literature-curated pairs (79 supported) | 問題なし |
| manuscript_jp.md 28 | その正解ラベルは最初の論文の手法が予測した対にしか付いておらず | 正確 |
| manuscript_jp.md 219、459 | 正解が手法自身の出力から定義されていること / 手法の出力から定義された正解 | 英語版と同じ指摘 |
| manuscript_jp.md 224–226 | どのツールも予測しなかった対は調べられていないので、正解は手法の出力から定義されたことになる。 | 英語版 244–245 と同じ指摘 |
| manuscript_jp.md 229 | DeepCCI 自身のリストは 159 対のうち 153 対を含む。 | 英語版 249 と同じ |
| manuscript_jp.md 233–234 | ラベルが学習に再利用されたかどうかは、三つの論文のいずれでも確かめられなかった。 | 英語版 255 と同じ |
| manuscript_jp.md 347 | ラベルが学習に再利用された証拠ではない | 問題なし |
| manuscript_jp.md 372 | 精巣のベンチマークは一つの論文の予測から定義され、変更なしに再利用され | 英語版 410–411 と同じ |

学習への再利用を断定する文は三つのファイルに無い。

## 修正案（原稿は未変更）
1. 244–245 行: "Pairs that no tool selected are not in the curated table, so the methods' outputs determined which pairs were evaluated; whether a pair counted as supported was decided from the literature, pair by pair."
   日本語: 「どのツールも選ばなかった対は整理表に無い。したがって、どの対を評価するかは手法の出力で決まり、支持の有無は対ごとに文献で決められた。」
2. 経路名（238、523、補足 144、日本語 219、459）: "an evaluated set chosen from the methods' own outputs" /「評価する対が手法自身の出力から選ばれていること」。
3. 410–411 行: "the evaluated pairs of the testis benchmark were fixed by what five tools selected in one paper, were reused without change in a second paper, and were finally combined with code that adds them to every list" /
   「精巣のベンチマークで評価する対は一つの論文で五つのツールが選んだ対で決まり、二つ目の論文で変更なしに再利用され、…」。
4. 243–244 行に "(Supplementary Table S3: 159 pairs, each selected by at least one tool)" を添える。
5. 249 行: "Its own list contains 106 of the 159 pairs as the same entry and 47 more only as part of an entry with additional receptor or ligand subunits (153 in total)."
   日本語も同様。
6. 255 行: "None of the three papers states that labels were used for training; CellCall describes no trained model, and the training labels DeepCCI describes are significance calls of three methods. Beyond these statements this could not be checked."
7. 299 行と補足方法 96–97 行: プレプリント層 57 記録は 56 研究（STARComm が二つの版で入り、判定が食い違う: D1 3 件対 0 件）で、14 記録は査読済みの層にある研究の前の版であることを明記。
   除いた場合 50/209 = 23.9%。88 行と補足 73 行の比較側「31 preprints」も 30 研究（9 記録は査読済み層の研究の前の版）。
8. 493 行「Preprints and published versions of the same method are separate records」に、同一研究の二つのプレプリント（STARComm）が同じ層に入っていることを追記するか、台帳で一方を alias にする。
   どちらの版を残すかは計画に規定が無く、本点検では決めていない。
