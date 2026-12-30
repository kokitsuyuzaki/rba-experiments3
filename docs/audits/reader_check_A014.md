本報告は、初見の読者役を務めた AI エージェントが作成したものであり、独立したヒトの査読者による点検ではない。

# 初見読者点検 A014

- 読んだもの: `manuscript/manuscript.md`（EN）、`manuscript/manuscript_jp.md`（JP）、`manuscript/figure_legends.md`、`manuscript/figure_legends_jp.md`、`manuscript/supplementary_methods.md`（Supp）、図 1・3・5・7（PNG を画像として閲覧）、`docs/writing/writing_guidelines_ja.md`（末尾の適用例は除く）。
- 読んでいないもの: スクリプト、表、`docs/amendments.md`、git 履歴。したがって数値の正否は判定しておらず、「文章と図の中で整合するか」だけを見た。図からの読み取り値は目視で、誤差は ±0.01 程度ある。
- 行番号は各ファイルの現在の行番号。EN = manuscript.md、JP = manuscript_jp.md。

## 依頼の個別の問いへの短い答え

- (b) 「転写因子の項による改善の符号が、評価対象の対を追加したかどうかで変わる」「その事例を根拠に要素の改善は符号を変えうる」と述べる、または含意する文は、Abstract、Background、Discussion、Conclusions のいずれにも残っていない。最も近いのは次の 3 か所で、いずれも根拠は trimean の 1 事例だけになっている（S1 参照）。
  - Discussion EN 447–448: "Third, it shows that the gain from a component can change sign with the list, so a component tested under one list has not been tested in general."
  - Results 5 の見出し EN 342: "The gain from a component depends on the list and on the evaluated pairs"（図 5 の凡例の題も同文）
  - Results 5 の EN 364–366 には "+0.223 without the addition and −0.069 with it" が残るが、「要素と評価する対を混ぜている」と明記されており、主張としては使われていない。
- (e) 独立したヒトの査読と書かれているのに実際はそうでない箇所は、見つからなかった。ただし、AI エージェントの読みに基づく記述であることが Results からはわからない箇所が複数ある（S9）。
- (f) 本文と凡例の文面に内部コード名は見つからなかった。ファイル名とパスに関する指摘は m12 にまとめた。

---

## Must fix（矛盾、または読者が結論を確認できない箇所）

### M1. 固有と共通の結果を併記した単一細胞の論文数が、本文は 3 報、Supp は 4 報と読める
- EN 104–106: "3 papers reported native and shared results for the same comparison. For none of the three could we confirm, from released code or input files, that the pairs actually given to the methods were identical"
- Supp 90–93: "For the four single-cell panels coded side by side ... this could not be confirmed for any of them (no script for the panel is released in three papers; in the fourth the framework's package converts one database differently per method ...)"
- 問題: Supp は「3 報 + 4 つ目」と書いており、4 報と読める。本文と図 1c は 3 報 4 パネルである。4 パネルが 3 報にどう分かれるのかがわからない。
- 修正案（Supp）: "The four panels belong to three papers. For three panels (two papers) no script is released; for the fourth panel (the third paper) ..." のように、パネル数と論文数を対応させて書く。4 つ目のパネルの論文が論文単位では「同じ比較で併記」に数えられていないなら、本文 105 行の "none of the three" との関係も一文で示す。

### M2. Supp S2 に、三度目の確認より前の論文分類の件数が注記なしで残っている
- Supp 52–54: "Paper classes separate a list shared before running in every panel (12 and 5 papers in the two layers), shared before running in the stated panels with other panels not stated (6 and 3), and sharing that includes a restriction after running or a mixture (0 and 2)."
- Supp 82–84、本文 EN 103–104、図 1c: 13 と 7、6 と 4、0 と 4。
- 問題: 同じ分類に二組の数があり、前者がいつの時点の値かは書かれていない。
- 修正案: 52–54 行の括弧内の数を削るか、"(before the third pass: 12 and 5 ...; final counts below)" と明記する。

### M3. 三度目の確認の件数が、読者には突き合わせられない
- Supp 72–74: "23 single-cell and 33 spatial papers ... for 10 and 10 of them the supplement had been recorded as checked for every panel. For the other 31 papers (93 panels) ..." 計算すると 23 + 33 − 10 − 10 = 36 で、31 にならない。両層に属する論文の重複によると推測できるが、書かれていない。
- Supp 76–81: "Twenty-three panels of 12 papers were recoded"。一方、記載なしの論文は 23 → 22、33 → 24 で、合計 10 しか減っていない。12 報の判定が変わったのなら少なくとも 12 減るはずだが、なぜ 10 なのかがわからない（バルク・不明のパネルか、「遺伝子の制限のみ」への変更か）。
- EN 119–121: "(23 and 33 papers stated the list in no panel before this pass)"。どちらの数がどの層かが書かれていない。
- 修正案: EN は "(before this pass, 23 single-cell and 33 spatial papers; 31 distinct papers after excluding those whose supplement had already been checked for every panel)"。Supp には、重複のない論文数と、12 報のうち「どのパネルにも記載なし」から外れた論文の数を層ごとに一文で示す。

### M4. 転写因子の項の修正後の値が −0.006 と −0.010 の二つあり、違いの説明がない
- EN 356: "its median change over the 13 lists was −0.010 on the 159 labelled pairs"
- EN 361–362: "With those pairs tied, the same runs gave −0.006 (Additional file 1)."
- 問題: 読者は「同順位にすると −0.006」と「主結果 −0.010」のどちらが正しい値か迷う。Supp 233–235 を読んで初めて、−0.006 は保存済み出力で同順位化だけを行った値、−0.010 はさらに遺伝子構成での照合と再実行を加えた値だとわかる。
- 修正案: "With those pairs tied and nothing else changed, the same runs gave −0.006; matching by gene composition and rerunning with the pairs added in the method's notation gave the −0.010 reported above." JP 323 行も同様にする。

### M5. 図 3a の「確認」のマスが本文と対応しない（4 か所）
- 図 3a の DeepCCI 行 "evaluated pairs already in the list: confirmed" に対し、EN 273–274 は "contains 106 of the 159 pairs as an entry of the same composition and 47 more only inside an entry with additional subunits (153 in all)" と書く。6 対はどちらの意味でも含まれず、47 対は緩い意味でしか含まれないのに、図は CellCall（159 対すべて）と同じ「confirmed」である。
- 図 3a の TFActProfiler 行 "evaluated pairs chosen from outputs: confirmed" に対し、EN 279–280 は "The label file itself was not released, so we could not confirm that it holds the same 159 pairs." と書く。ラベルファイルが同じだと確認できていないのに、「出力から選ばれた」がなぜ確認済みなのかがわからない（論文の「一つ目の論文のベンチマークに従う」という記述が根拠なら、そう書く必要がある）。
- 図 3a の DeepCCI 行 "labels and inputs from one source: confirmed" と CellCall 行 "not assessed" は、本文（EN 266–281）に説明がまったくない。
- 判定の語彙も食い違う。Methods の EN 567–568 は "confirmed, ruled out or unresolved"、図 3 の凡例（legends 58 行）は "confirmed, unresolved or not assessed" である。"ruled out" は図に一つもなく、"not assessed" は Methods にない。
- 修正案: (1) DeepCCI のマスは "confirmed (153 of 159; 47 loosely)" とするか、凡例に一文を加える。(2) TFActProfiler のマスは "stated by the paper; label file not released" の区分にするか、凡例に根拠を書く。(3) 本文に "DeepCCI's own list and the labels both derive from ...（何が同じ出所か）" を一文で加える。(4) Methods と凡例の判定語をそろえる。

### M6. 事前に定めたことと後から加えたことの記述が、3 か所で食い違う
- Methods EN 521–522: "post hoc additions (two sensitivity analyses, and a later recount and clarification of several analyses) are labelled as such in the text"。実際の事後の追加はこれより多い。二度目の読み直し、三度目の確認、196 個の名前の感度分析、キーでの照合、精巣の欠測対の扱いと照合の修正、直接の確認と版の再点検がある。
- Supp S1 の表（17–26 行）は最後の行が "Recount and clarification (2026-12-29)" で、上の追加（Supp 本文では "post hoc" と書かれている二度目・三度目の読み、キーでの照合、精巣の修正）の行がない。同じ表の "Testis reimplementation | ... × evaluation set | none" は、評価集合を含む設計全体を結果を見る前に定めたと読める。一方、EN 285–286 は 101 対の集合を "added when the analysis was first run" と書き、Limitations の EN 481–482 は図 7 への固定集合の表示を "added after all results had been seen" と書く。
- Results 3 の EN 284–295 は、事前に定めた 159 対の集合の話のすぐ後に 0.64 → 0.77 を報告する。この値が、結果を見た後に修正した扱い（同順位化、構成での照合、手法の表記での追加）による値であることは、Limitations（EN 495–497）と Methods の末尾（EN 599–600）まで読まないとわからない。最初の実行の値（Supp 229–231: 0.621 → 0.733）は本文にない。Limitations の "the earlier values are reported next to the corrected ones" は、本文では +0.077 にしか当てはまらない。
- EN 286 の "added when the analysis was first run" は、結果を見る前か後かが曖昧である。
- 修正案: (a) Methods の括弧を全項目の列挙にするか、"all listed in Additional file 1, Section S1" とし、S1 の表に行を加える。(b) EN 293 行の前に "The handling of pairs without a prediction and the matching were corrected after the first results had been seen (first run: 0.62 to 0.73; Additional file 1)." を一文で置く。(c) 101 対の集合は "added after the first results on the 159 pairs had been seen" か "before any AUROC was inspected" のどちらかに確定させる。(d) Results 2 のキーの段落（EN 238）の冒頭にも "In a further sensitivity analysis added after these results," を加える。

---

## Should fix

### S1. 要素の改善の符号がリストで変わるという一般化は、1 要素・1 試料・4 評価集合中 2 つに基づく
- Discussion EN 447–448（上に引用）、見出し EN 342、Results 7 の EN 419–421: "Only four of them compare the two gains with the evaluation set held fixed ... In two of these four the gains differed in sign."
- 問題: 改訂後、根拠は CellChat の trimean だけである。差の大きさは 0.035〜0.097 で、距離富化スコアには「意味のある差」の範囲を定めていない（EN 627–628）。この根拠に対して、Discussion の "shows" と Results 5 の見出しは一般的に書きすぎている。Results 5 の導入（EN 345–346: "We measured each component's gain twice: with each method's own list and with a shared list, keeping the evaluated pairs the same"）も、転写因子の項の段落には当てはまらなくなった（共通リストは 10 対で解釈できない）。
- 修正案: Discussion は "Third, in the one case where it could be measured on fixed evaluated pairs (CellChat's trimean, one sample), the gain from a component changed sign with the list on the two whole-panel sets and not on the two restricted panels; a component tested under one list has therefore not been tested in general." とする。見出しは "For one component the gain changed sign with the list; for another no gain remained on fixed pairs" などとする。導入文は trimean の段落だけにかかるように書き直す。

### S2. Discussion と Abstract が、三つ目の論文が同じベンチマークを使ったことを確認済みのように書く
- Abstract EN 22–23: "A literature benchmark passed through three papers: ... the third paper's code added every evaluated pair to every list"
- Discussion EN 445–447: "the testis benchmark was assembled ... reused without change in a second, and finally combined with code that adds the evaluated pairs to every list"
- Discussion EN 434–435: "a literature benchmark rewarded lists for containing the evaluated pairs"
- 問題: Results 3 は「ラベルファイルは公開されておらず、同じ 159 対か確認できなかった」と書く。再実装は CellCall のラベルを代用している。Results 7 は "suggest that some benchmarks reward" と控えめだが、Discussion は断定している。
- 修正案: "... and in a third paper, which states that it follows this benchmark, the released code adds the pairs of its label file to every list"、"in our reimplementation, the benchmark rewarded lists ..." とする。

### S3. Results 2 で、原著パネルの基準値（0.281、0.077）が初出で説明されていない
- EN 228–231: "With native lists, CellChat's lead on the original panel fell from 0.281 to 0.243 ... With the shared list SingleCellSignalR stayed ahead (by 0.077, 0.044 and 0.033)."
- 問題: それまでの本文が示すのは、全パネル（0.199、−0.277）と限定パネルの値だけである。原著パネル全体での固有リストの差 0.281 と共通リストの差 0.077 はここが初出で、"fell from" の中にしか現れない。「original panel」の定義（EN 220）も、最初に使われる箇所（EN 218–219）より後にある。
- 0.077 は、Results 5 の −0.077（101 対、追加あり）と +0.077（以前の値）とも偶然同じ値である。読者が転記の誤りを疑うので、ここが別の量だとわかるように書く必要がある。
- 修正案: EN 197 の後に "On the authors' original panel of 999 pairs (their released distance ratios), the native difference was +0.281 and the shared-list difference −0.077." を置き、そこで original panel を定義する。

### S4. キーの段落（EN 238–251）は二度読んだ。未定義の語と、本文に値のない主張がある
- "We therefore built a key for each side from its own source, the genes used for the distance on the evaluation side and the genes each method received on the prediction side, keeping direction and complex composition."
  - "key" が何か（リガンドの遺伝子と受容体サブユニットの遺伝子の組）は、文末まで読んでも明示されない。修正案: "We therefore identified each pair by its genes (ligand genes, receptor subunit genes, and direction) instead of its displayed name, taking the genes ..."。
- "0.345 = 0.013 + 0.332 for the strict comparison": "strict comparison" は本文で未定義である（EN 232 が初出で、EN 200–205 の「同一入力での分解」を指すと推測するしかない）。等式の各項の意味も書かれていない。修正案: "and, for the comparison with identical input, 0.345, of which 0.013 was the method part and 0.332 the list part"。
- "Under both ways of matching, CellChat was ahead with native lists and behind with the shared list on every evaluation set that covered a whole panel": キーで照合したときの原著パネルの共通リストの値は、本文に一つもない。追加ファイル 2 を参照するのであれば、少なくとも範囲を示す。
- "(153 and 211 rows under either definition)": "either definition" が照合の方法を指すのか、除外の定義を指すのかがわからない（Supp 311–312 によれば、共通の対を名前で特定してもキーで特定しても、の意味）。
- 全パネルの固有リストの差が 0.199 から 0.157 に変わる理由が書かれていない。変化は原著パネル（0.281 → 0.264）より大きいが、名前の不一致の説明は原著パネルの 15 個についてだけである。
- 段落の先頭に、何がわかったかの一文がない（執筆指針「数字を並べて意味を読み取る作業を読者に委ねない」）。修正案: 冒頭に "Matching by genes instead of names changed the differences by at most 0.04 and none of the directions." のような要約を置く。
- EN 224: "The size of these differences, but not their direction, also depended on which pairs were scored."。直前の段落は、限定パネルで向きが変わる例を示している。"these differences" が何を指すかを "the native and shared-list differences on the whole panels" と明示する。

### S5. 「transcription-factor term」が定義されないまま使われる
- 初出 EN 289: "Without the transcription-factor term, adding the evaluated pairs raised ..."。"a path to a transcription factor"（EN 285–286）も同じである。
- 問題: Background に "checking for a transcriptional response in the receiving cell" があるだけで、TFActProfiler の項が何を入力に何を掛けるのかは本文にない。Results 5 の "transcription-factor coefficient"（EN 361）も未定義である。
- 修正案: EN 276 付近に "TFActProfiler multiplies the ligand–receptor score by a term for the activity of transcription factors downstream of the receptor (the transcription-factor term); a pair whose receptor has no path to a transcription factor in the signalling network receives no score with the term." を加える（内容は著者が確認する）。

### S6. Results 5 の転写因子の段落（EN 355–367）は実装修正の経緯が中心で、読みにくい表現がある
- "it filled in the receptor of a labelled pair that had no prediction, so the term ranked such pairs among themselves by the transcription-factor coefficient alone"。「受容体を補う」が何をすることか、初見ではわからない。修正案: "for a labelled pair without a prediction, our first implementation still looked up the receptor and multiplied the lowest score by its transcription-factor coefficient, so pairs that the method had not scored were ranked by that coefficient"。
- "With all evaluated pairs added in the notation the method reads, the 13 lists give identical results on a fixed set."。"the notation the method reads" は未説明である（Methods の EN 597 は "in the method's own notation"）。3 行上の "the same in every list" と内容も重なる。修正案: 後者の文を削り、前者に "(after the addition every list contains every evaluated pair, so all lists give the same result)" と理由を添える。
- "did not raise the AUROC on either fixed set" は中央値についての記述である。範囲は +0.024 までで、事前に定めた ±0.02 を超えるリストがある。追加後の −0.054 と −0.077 は ±0.02 を超える低下である。修正案: "the median change was within the ±0.02 margin without the addition on the 159 pairs (−0.010; range −0.044 to +0.024) and negative beyond it otherwise (−0.030; −0.054 and −0.077 after the addition)"。
- 執筆指針（「実装変更の経緯を書かない」「結果のたびに但し書きを繰り返さない」）からは、+0.077 の経緯は 1 文にとどめ、詳細（14/79、0.59 と 0.71）は Limitations か Supp に移すのがよい。

### S7. 図 7a で、配布どおりのリストの含有率の最大が約 0.98 に見える
- EN 269–270: "CellCall's own 1,141 pairs, which contain all 159 evaluated pairs"。Supp 186–187: "CellCall's list contains all 159 under either definition."
- 図 7a: 塗りの記号の右端は x ≈ 0.98（目視）で、1.0 のリストはない。図 7b の題からは、13 リストに CellCall のリストが含まれると読める。
- 問題: 再実装で使った CellCall のリスト（LIANA の配布版）が論文の 1,141 対と同じでないのか、含有率の数え方が違うのかがわからない。
- 修正案: 凡例か Methods に "the CellCall list distributed with LIANA contains n of the 159 pairs" と明記する。
- 併せて、図 7a では白抜きの記号が x > 1.0 に描かれている。凡例の "right of the vertical line" は、"plotted to the right of 1.0 for visibility; their coverage is 1" とする。ρ が塗りの 13 点だけで計算されていること（Supp 239 行）も凡例に書く。

### S8. Results 1 の区分名が本文で定義されず、凡例の定義の位置もずれている
- EN 101: "8 panels were partly shared"。"partly shared" の定義は図 1 の凡例にしかない。凡例では (c) の説明の中にあるが、この区分名が現れるのは (b) である（"Mixed within panel" も同じ）。
- EN 122: "6 to shared with a restriction afterwards"。図 1b には "Mixed within panel"（38）と "Restricted to common set afterwards"（0）がある。どちらに当たるのかがわからない。
- EN 74–79 は三つ目の扱い（実行後の限定のみ）を紹介するが、該当が 0 パネルであること（図 1b）を本文は書いていない。
- EN 115: "were reread against these three questions"。直前の段落にあるのは "Three things were kept apart" で、問いではない。JP は「上の三つの点」と書いている。
- 図 1c の区分 "Native and shared, in different panels"（2 と 2）は、本文にも凡例にも説明がない。
- 修正案: EN 100–102 を "in 8 panels the material stated a shared list for some methods and their own lists for the others (partly shared)" とする。三度目の確認の内訳は図 1b の区分名で書く。凡例の定義は (b) に移す。

### S9. AI エージェントの読みに基づく記述が、Results では区別できない
- EN 128–138: "Reading the figures, legends and code of nine frequently cited comparison panels showed ..."。Supp 134 は "the collation of nine comparison panels were carried out by AI agents" と書く。CellChat、ESICCC、DcjComm についての具体的な指摘がエージェントの読みによるのか、著者が確認したのかが、本文からはわからない。
- EN 114–123 の二度目・三度目の読み。Limitations（EN 486）と Supp 75 を読めば AI エージェントだとわかるが、Results は "we obtained ..." とだけ書く。
- EN 313: "Rereading the direct tests in the original papers moved 17 claims"。誰が読み直したかは、本文にも Supp にもない。Supp 154 の "four claims named by a reader" の "a reader" が誰か（ヒトか AI か）も不明である。
- Methods EN 632–635 の列挙（screening、full-text coding、collation）には、読み直し、三度目の確認、直接の確認の再点検、版の同定が入っていない。"spot-checked" の件数と "manual audits of the lead cases" の範囲（何件を誰が）も書かれていない。
- Authors' contributions EN 681–682: "K.T. ... performed the audit and all analyses" は、判定を AI エージェントが行ったという Methods の記述と並べると強すぎる。
- Abstract の "22 did not state" と "only 3" も AI の読みに基づく件数だが、要旨にその旨はない（必須ではないが、Results 1 の冒頭には一度書くべきである）。
- 修正案: EN 93 を "Each comparison panel was coded by AI agents from the paper's own words, with a verbatim quote (Methods); ..." とする。Methods の列挙に "the second and third readings of the list codes, the recheck of direct tests and the grouping of versions" を加える。抜き取り確認の件数を書く。"a reader" を具体的に書く。

### S10. 13 リストを比べた枠組みについて、再計算できなかった理由が Results と Limitations で違う
- EN 132–133: "no script for that comparison is released"
- Limitations EN 505–506: "one framework's comparison of 13 lists could not be recomputed because its evaluation data were unavailable"
- 問題: 理由がスクリプトなのか評価データなのかがそろっていない。この枠組みの「13 リスト」と精巣の再実装の「13 リスト」は別物だが、Limitations の文だけを読むと TFActProfiler のことにも読める。EN 132 の文は、"In a framework ..., no script ... is released" という主語と述語の対応が読みにくい。この枠組みが「九つのパネル」の一つかどうかも書かれていない。
- 修正案: "One framework compared 13 lists by pairing each with three methods [@esiccc2023]; the script for that comparison is not released (and its evaluation data could not be obtained)."。Limitations も同じ理由にし、引用を付けて精巣の 13 リストと区別する。

### S11. EN と JP の違い（改訂箇所）
- Methods の判定の段落。EN 566–567 には "evaluated pairs added to the lists, recorded apart from prior listing in a database and from the use of one list for all methods" がある。JP 494 は「評価対象の対のリストへの追加」だけで、"recorded apart from ..." が欠けている。
- Methods の切り分けの段落。JP 506 には「四つの組み合わせは同一の入力で実行したものに限る」という文があるが、EN にはない（EN 579 の "on identical input" に含まれる）。JP 504 の「手法と固有リストの四つの組み合わせ」は、EN では "methods and lists" である。
- Results 2。EN 204 は "In both, CellChat was ahead. Their average, 0.019, is the method part ..." の順である。JP 192–193 は「その平均 0.019 が手法の部分で、残りの 0.339 がリストの部分である。どちらでも CellChat が上だった。」の順で、「どちらでも」が手法の部分とリストの部分を指すように読める。
- Results 2。EN 233–234 の "panel as built" を JP 217–218 は「元のパネル」と訳している。JP は original panel にも「元のパネル」（205、314 行）と「原著パネル」（210–229 行）の両方を使っており、三つの意味が二つの語に混ざっている。
- Results 2。EN 242–243 は "built a key for each side from its own source"、JP 224 は「それぞれ独立にキーを作り」で、「独立に」は EN にない語である。
- Results 7。EN 410–412 は "whether or not those pairs were labelled as supported: the difference between the coverage of supported and unsupported pairs showed little association (Spearman 0.12)"。JP 369–370 は「…どうかとの関連は小さく、…含有率の差はほとんど連動しなかった」と二つの所見のように書いている。
- 改訂箇所の数値（Results 1 の件数、15・6・0.264・0.228・0.132・204・795・0.239・0.127・0.157・−0.285・0.345 = 0.013 + 0.332、106 + 47 = 153、0.64 → 0.77、0.61 → 0.71、0.38 → 0.71、57 件・56 研究・14 件・25%・24%、−0.010・−0.030・−0.054・−0.077・+0.077・−0.006・14/79・0.59・0.71・687/355・+0.223・−0.069、0.91・0.12・0.89・0.71・0.64・0.53・0.28、13・4・2・9・10・25）は、EN と JP で一致していた。図の凡例も数値は一致していた。

### S12. JP の不自然な、または曖昧な日本語（改訂箇所）
- JP 219: 「原著パネルでの固有リストの差は、端の大きさによって 13% または半分小さくなった」は、「…端の大きさに応じて 13%、またはほぼ半分に縮んだ」とする。
- JP 214: 「各端を残りの 1 割（80 対）にすると」は、「各端を、残った対の 1 割（80 対）にすると」とする。
- JP 180 以降: tail の訳の「端」は、「近距離の端」「各端」だけでは意味が取りにくい。初出で「順位の両端の 1 割（以下、近距離側の端、遠距離側の端）」と定義する。
- JP 121: 「実行後の限定を含む共通化が 6」は、図 1b の区分名（「パネル内で混在」）のどれに当たるのかわからない（EN も同じ。S8）。
- JP 118–119: 「補足資料の確認が一部または全部のパネルで記録されていなかった 31 報」は意味が通るが、直後の括弧の「23 報と 33 報」に層の名前がない。
- JP 295: 「これは 56 研究で、うち 14 件は上で数えた論文の先行版である」は、「この 57 件は 56 の研究に対応し（1 研究は 2 版）、14 件は…」とする。「その 14 件を除くと 24%」は、57 件から除くのか 56 研究から除くのかがわからない（EN 329–330 も同じ）。
- JP 322: 「予測のないラベル付き対に受容体を補っていたため」は意味が取りにくい（EN と同じ。S6 の書き換えに合わせる）。
- JP 327: 「手法が読める表記で追加すると」は、「手法が認識できる遺伝子名の書き方で追加すると」とする。
- JP 290: 「副フラグのない直接の確認については」の「副フラグ」は未定義の内部用語である（EN 322–323 の "the direct tests without a flag" も同じ）。「交差として印を付けていなかった直接の確認については」とする。
- JP 315: 「改善は元のパネルで +0.195 と +0.151、全パネルで −0.011 と −0.024」は、負の値を「改善」と呼んでおり読みにくい。「変化」とするか、「改善（負は低下）」と初出で断る。
- JP 382–383、凡例 JP 110: 「構造上ゼロ」は、「定義上ゼロ」または「設計上、必ずゼロ」とする。

### S13. プレプリントの文（Results 4、EN 328–330）が曖昧
- "The 57 eligible preprint records gave the same direct rate (24% of 286 judgeable claims). They are 56 studies, and 14 are earlier versions of papers counted above; with one record per study the rate was 25%, and without the 14 it was 24%."
- 問題: "They are 56 studies" の理由（1 研究が 2 版）がここにない。Results 1 の "Two of the 31 preprints are versions of one study" は比較論文側の話である。"the same direct rate" と言った直後に 25% が出る。"without the 14" の母数も不明である。
- 修正案: "The 57 eligible preprint records (56 studies, one with two versions; 14 are earlier versions of papers counted above) gave a similar direct rate: 24.1% of 286 judgeable claims, 24.6% with one record per study, and 24.0% without the 14 earlier versions."

---

## Minor

- m1. EN 293–296: 予測のない対の置き方と照合の説明の文が、結果の文（0.38 → 0.71）と "The rise was largest for lists that lacked the curated pairs." の間に挟まっており、"The rise" が何を指すかが遠い。この説明を EN 289 の "We separated the two by also scoring every list on the same fixed set of pairs." の直後に移す。
- m2. EN 290–291: 固定集合では、追加後に 13 リストすべてが同じ値（0.77）になる。その事実は Results 5 まで出てこない。"to 0.77, the same for all lists" と書けば、中央値の意味が明確になる。見出しの数値 0.64 → 0.77 は図 3b（公開コードの評価集合）には描かれておらず、図 7a にある。本文で "(Fig. 7a)" を引く。
- m3. EN 197、206、210–211: "CellChat was 0.277 lower" が 3 回繰り返される。210–211 の文は削れる。
- m4. EN 266–269: 「どのツールも予測しなかった対は表にない」が言い換えで 2 回出る（"only for the pairs that at least one of five tools had predicted" と "Pairs that no tool predicted were not in the curated table (159 rows, each selected by at least one tool)"）。
- m5. EN 284: "13 lists" が TFActProfiler の 13 リストと同じものかは、Methods（"the lists distributed with LIANA"）を読んでもわからない。
- m6. EN 362–363: "which limits the AUROC to 0.59" は "to at most 0.59" とする。
- m7. EN 412、Results 7: Spearman 0.12 は図 7a に示されていない。"(not shown; Additional file 2)" を添える。"whether or not those pairs were labelled as supported:" の文は二度読んだ。"Coverage of supported pairs was not what mattered: ..." のように二文に分ける。
- m8. 図 7c: 本文は「13 事例」と書くが、凡例に内訳（trimean 4、転写因子の項 5、多量体 4）がない。図 5b の転写因子の項の設計は 6 つで、図 7c にあるのは 5 つである。どれが、なぜ入らないかを凡例に一言書く。
- m9. Supp 153–166 と EN 313–317: 「17 件」の内訳が違う。本文は 14 + 2 + 1（帰無モデル）で、さらに 1 件が判定不能である。Supp は 14 + 2 + 1（判定不能）で、後から 1 件（Giotto）を足す。合計の 18 件（239 → 221）は一致するが、どちらかにそろえる。
- m10. Supp 63–64 の "13 panels / 20 panels / 1 panel"（二度目の読みの後）は、三度目の確認の内訳（+5、+3、+2）を足しても、図 1b の値（17、25 = 一部共通と統合リスト 3）と 1 ずつ合わない。バルク・不明のパネルを含むためと推測できるが、注記がない。
- m11. Supp 111–118: interFLOW は "published versions ... obtained and all codes were checked" の側にも、"comparison panels of Spacia and of interFLOW were coded from preprints and not checked" の側にも出てくる。"spacia" と "Spacia" の表記も揺れている。
- m12. ファイル名とパス。本文 EN 641、646 と JP 553、557 に `supplementary_methods.pdf` と `supplementary_tables.xlsx`、JP 11 に `manuscript.pdf` がある（Additional file の記載としては慣例の範囲内）。EN 597–599 の "its results are kept under a separate name" は内部の管理の話なので、"are reported separately" とする。凡例ファイルの冒頭（legends 3–6 行、JP 3–5 行）にスクリプトと TSV のパスがある（凡例本文ではないが、原稿に流し込まないことを確認する）。Supp にはパス、環境名、関数名、"setting E10"、"(S1)/(S2)" が多数あるが、冒頭で断っているので許容範囲と判断した。CLAUDE.md は補足を Additional file 1–3 とするが、本文は "two additional files" である。
- m13. EN 105–106 と Limitations EN 488–489: 「論文の記述に基づく」という但し書きは、Abstract の "only 3 showed results with both" にはない。要旨では "only 3 reported" とすれば、主張の強さがそろう。
- m14. 執筆指針との関係。Results 1 の第 2・3 段落（EN 81–123）は、件数と手続きの記述が図 1 の前に約 40 行続く（「図 1 までの前置きを短く」「対象の選定基準は Methods に」）。二度目・三度目の読みの内訳（EN 114–123）と、補足資料を読んだ件数（EN 109–112。Limitations の EN 483–485 と重複）は、Methods か Supp に移し、Results には最終の件数と「記載なしは確認できた資料の範囲」の一文だけを残せる。
- m15. EN 110–112: パネル単位では「読んでいない 14、記録なし 10」が残る。一方、どのパネルにも記載がない論文はすべて「読んだ」か「補足資料なし」である。残りの 24 パネルは他のパネルに記載のある論文のものだと推測できるが、三度目の確認の対象にしなかった理由を一言書くと、読者が迷わない。
