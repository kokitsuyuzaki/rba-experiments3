# 初見読者としての点検（A015 改稿分）

**注記: 本報告は AI エージェント（Claude）が作成したものであり、独立した人間による査読ではない。**
結果の表、スクリプト、監査メモは開いていない。読んだのは `manuscript/` の manuscript.md、manuscript_jp.md、
figure_legends.md、figure_legends_jp.md、supplementary_methods.md と、執筆指針
`docs/writing/writing_guidelines_ja.md`（末尾の摂動予測の適用例は除く）だけである。
数値の正しさは本文と補足に書かれた数字どうしの検算でしか確かめていない。既存ファイルは編集していない。

点検日: 2026-12-30。対象: a55f8bf 以降に加わった記述（Results 1, 2, 3, 5, 7、Limitations、Methods、補足方法）。

---

## 0. 検算して矛盾がなかった箇所

- 78 + 58 = 136。101 + (31 + 1) + 2 + 1 = 136。136 − 1（同一研究の二つの版）− 9（先行版）= 126。
- 単一細胞層 66 + 69 + 70 + 11 + 8 + 1 + 4 = 229。66 + 86 = 152 = 118 + 10 + 14 + 10。
- 999 − 196 = 803、2,099 − 196 = 1,903、999 − 204 = 795。0.281 → 0.243 は 13% 減、→ 0.143 は約半分。0.345 = 0.013 + 0.332。
- 10 + 4 + 4 + 2 = 20。159 − 20 = 139。1/159 = 0.6% < 1%。予測の有無だけの AUROC は (20 + 60/2)/80 = 0.625。
- 59 + 35 = 94、46 + 12 = 58、159 − 58 = 101。106 + 47 = 153。
- 0.035 − 0.042 + 0.028 = 0.021（補足の trimean の記述）。14/79 + (65/79)/2 = 0.59。
- 302/45,568、6/54,974 はどちらも「97% から 99.99%」の範囲に入る。

「支持なし」を真の陰性として扱う表現は見つからなかった（「does not establish that a pair is absent」が明記されている）。
事後に選んだ部分集合を独立な再現として扱う表現も見つからなかった（「not independent replicates」が Results と Limitations の両方にある）。
ただし下の M3、M7、S4 はこの二点に関わる書き方の問題である。

---

## 1. Must-fix（読者が誤解する、または追えない）

### M1. GRAIL-Heart: 再実行が掲載値を再現していないことが本文に書かれていない（英日）

引用（英）: "Its reported AUROC values (0.586 and 0.862) agree with the released result file after rounding." … "the setting with the labels as edge type gave 0.81 (0.68 to 0.89; 8 seeds), the released single-type setting 0.70 (0.56 to 0.81)"

引用（日）: 「そこで報告された AUROC（0.586 と 0.862）は、公開されている結果ファイルと丸めの範囲で一致する。」

問題: 段落の冒頭に「公開コードが掲載値を出したコードかは確立していない」とあるが、直後のこの文は「掲載値＝公開ファイル＝ラベルを入力にした実行」と読める。
さらに再実行の平均は 0.70 と 0.81 で、掲載の 0.586 と 0.862 と違うのに、本文は何も言わない。補足には「Seed 42 … gave 0.621 and 0.883 against the released 0.586 and 0.862; the reruns do not reproduce the released values to the second decimal」とある。
読者は、これが再現なのか、別条件の再実行なのかを判断できず、掲載された差（0.276）がラベルの混入で生じたと読みかねない。

提案（英）: "Its reported AUROC values (0.586 and 0.862) agree with a result file in the repository after rounding. This shows where the table comes from; it does not show that the code at this commit produced that file. Our reruns did not reproduce these two values (with the released seed, 0.62 and 0.88), so the figures below describe the released code and not the published table."

提案（日）: 「そこで報告された AUROC（0.586 と 0.862）は、リポジトリにある結果ファイルと丸めの範囲で一致する。これは表の出どころを示すだけで、このコミットのコードがそのファイルを出したことは示さない。私たちの再実行はこの二つの値を再現しなかった（公開のシードで 0.62 と 0.88）。以下の数値は公開コードについてのもので、掲載された表についてのものではない。」

### M2. GRAIL-Heart: 再実行の 0.94 と掲載値 0.9425 が同じに見える（英日）

引用（英）: "In the released benchmark script, the proposed model gave 0.94 (0.87 to 0.99; 4 seeds) as released" と、次の段落の "The published AUROC of the proposed method (0.9425) equals a result file of another run"

引用（日）: 「提案モデルは公開のままで 0.94（0.87〜0.99、4 シード）」「提案手法について掲載された AUROC（0.9425）は、別の実行の結果ファイルと一致する。」

問題: 小数 2 桁で同じ値なので、読者は「再実行で掲載値が再現された」と読む。次の段落で「別の実行の値」と言われて混乱する。補足によれば、ベンチマークの結果ファイルにある提案手法の値は 0.9765 で、掲載値とも再実行とも違う。

提案（英）: "In the released benchmark script, the proposed model gave 0.94 (0.87 to 0.99; 4 seeds) as released … . This mean is close to the published 0.9425 by coincidence: the published value does not come from this script (its result file holds 0.9765 for the proposed model), as described below."

提案（日）: 「…提案モデルは公開のままで 0.94（0.87〜0.99、4 シード）…だった。この平均が掲載値 0.9425 に近いのは偶然である。次の段落で述べるとおり、掲載値はこのスクリプトの出力ではない（このスクリプトの結果ファイルでは提案モデルは 0.9765）。」

### M3. 「中央値が 13 リストすべてで上がった」は主語が成り立たない。追加後の値が全リスト共通であることも書かれていない（英日）

引用（英）: "the median rose in all 13 lists in all five cases" / "the median fell from 0.59 to 0.53: it fell in 11 lists and rose in 2."

引用（日）: 「5 通りすべてで、中央値は 13 リストすべてで上がった。」「中央値は 0.59 から 0.53 に下がった。11 リストで下がり、2 リストで上がった。」

問題: 中央値は 13 リストにわたる一つの値で、「リストごとに上がる」のは各リストの AUROC である。
また前段落で「追加後のラベル付き対のスコアは全リストで同一」と述べているので、追加後の 0.77、0.69、0.53 などは「中央値」ではなく全リスト共通の一つの値のはずだが、そう書かれていない（第 5 節まで読まないと分からない）。
これが分からないと、「全体では上がり、2 手法以上が選んだ対では下がる」理由（追加前のリストごとの値が、共通の一つの値より上か下か）を読者が追えない。

提案（英）: "After the addition every list has the same AUROC on a fixed set, so each comparison below is between the 13 values before the addition and one common value after it. … When each of the five original methods was left out in turn and the pairs selected by the other four were scored, the AUROC rose in all 13 lists in each of the five cases; without SingleCellSignalR (94 pairs, 59 supported and 35 unsupported) the median before the addition was 0.64 and the common value after it 0.72. On the 58 pairs that at least two of the original methods had selected (46 supported, 12 unsupported), the AUROC fell in 11 lists and rose in 2 (median 0.59 before, 0.53 after)."

提案（日）: 「追加後は、固定集合での AUROC がどのリストでも同じ値になる。そのため以下の比較は、追加前の 13 個の値と、追加後の共通の一つの値との比較である。…もとの 5 手法を一つずつ外し、残りの 4 手法が選んだ対で採点すると、5 通りのどれでも、AUROC は 13 リストすべてで上がった。…もとの手法の 2 つ以上が選んだ 58 対（支持あり 46、支持なし 12）では、AUROC は 11 リストで下がり、2 リストで上がった（追加前の中央値 0.59、追加後 0.53）。」

### M4. 196 個の名前を何の基準で選んだのかが読み取れない（英日）

引用（英）: "Of the 999 names in the original panel, 196 have the form, by their displayed name, of a ligand paired with a single subunit of a receptor complex. For 192 of them the genes could be traced to a CellChat entry with that ligand and a complex containing the subunit; for four they could not. … We identified these names from the two lists alone, removed them"

引用（日）: 「196 個は、表示名の上では、リガンドと受容体複合体の一つのサブユニットを組にした形をしている。このうち 192 個は…行き着いたが、4 個は行き着かなかった。…これらの名前を二つのリストだけから特定して除き」

問題: 選定基準が三つ書かれていて、どれが実際の基準か分からない（表示名の形、遺伝子でたどれること、二つのリストから特定）。
複合体にたどれなかった 4 個が、なぜ「複合体のサブユニットとの組の形」と言えるのかも分からない。
後段の「204 rows whose composition is in neither list」と 196 の関係（補足では 196 + 8）も本文にない。

提案（英、基準が「どちらのリストにもない名前」である場合。著者が実際の基準を確認のうえ採用）: "Of the 999 names in the original panel, 196 are in neither method's list, so neither method can output them, and none of the released predictions carries one. Each pairs a ligand with one protein that is not a receptor entry on its own. For 192 of the 196 we could trace this protein to a subunit of a receptor complex that CellChat lists with that ligand; for the other four we could not, and they were removed all the same because the rule was membership in the lists. We removed the 196 names, re-ranked the remaining 803 pairs …" さらに後段に "(204 rows whose composition is in neither list: the 196 above and 8 more; 795 remain)" と補う。

提案（日）: 「原著パネルの 999 個の名前のうち 196 個は、どちらの手法のリストにもない。どちらの手法もこの名前を出力できず、公開されている両手法の予測にも含まれない。いずれも、リガンドと、単独では受容体の項目になっていないタンパク質一つとの組である。196 個のうち 192 個では、このタンパク質が、CellChat がそのリガンドと組にしている受容体複合体のサブユニットであることを遺伝子で確かめられた。残る 4 個では確かめられなかったが、基準はリストに含まれるかどうかなので、同じく除いた。」後段は「（構成がどちらのリストにもない 204 行。上の 196 個と別の 8 行。795 行が残る）」とする。

### M5. 第 7 節: 「三つの係数」がどれを指すか分からず、0.91 が 0.65 に下がることの意味も述べられていない（英日）

引用（英）: "They show that coverage of the evaluated pairs shapes the score; they are not evidence that labels were reused for training. … When a labelled pair was also counted as present if it is part of a larger complex in the list, the count changed in 5 lists (for example from 76 to 112 for CellChatDB) and the three coefficients were 0.65, 0.65 and 0.47; counting the reverse containment changed 6 lists by at most one pair and left the coefficients unchanged."

引用（日）: 「…三つの係数は 0.65、0.65、0.47 になった。逆向きの包含を数えると 6 リストで最大 1 対変わり、係数は変わらなかった。」

問題: この段落には係数が七つある（0.91、0.12、0.89、0.71、0.64、0.53、0.28）。「三つ」が 0.91、0.89、0.71 を指すことは補足を読まないと分からない。
「unchanged」の比較対象（0.91 などか、0.65 などか）も不明である。
結論の文（"coverage … shapes the score"）が先に置かれ、その後で定義を変えると係数が 0.47〜0.65 に下がると書かれるが、結論がどこまで保たれるのかの説明がない。13 リストで 0.47 は弱い関連である。
"containment" と「包含」はここが本文の初出で、定義がない。

提案（英）: 結論の文を感度分析の後に移し、次のようにする。"Coverage here counts a labelled pair as present when a list holds an entry of the same composition, which is also how predictions were matched. Under a looser definition, in which a labelled pair also counts as present when it is part of a larger complex in the list, the count changed in 5 lists (for example from 76 to 112 for CellChat's database), and the coefficients between coverage and AUROC fell from 0.91, 0.89 and 0.71 to 0.65, 0.65 and 0.47 (released evaluation set, 159 pairs, 101 pairs). Counting instead a list entry that is part of a labelled pair changed 6 lists by at most one pair and left 0.91, 0.89 and 0.71 as they were. The association is therefore strongest under the definition by which predictions are matched and weaker under the looser one. With that qualification, these correlations, from one dataset and 13 lists, indicate that coverage of the evaluated pairs is associated with the score; they are not evidence that labels were reused for training."

提案（日）: 「ここでの含有は、リストに同じ構成の項目があるラベル付き対を数えたもので、予測の照合と同じ定義である。定義をゆるめ、ラベル付き対がリストにあるより大きな複合体の一部である場合も含有と数えると、5 リストで数が変わり（たとえば CellChat のデータベースで 76 から 112）、含有率と AUROC の係数は 0.91、0.89、0.71 から 0.65、0.65、0.47 に下がった（順に、公開コードの評価集合、159 対、101 対）。逆に、リストの項目がラベル付き対の一部である場合を数えても、変わるのは 6 リストで最大 1 対で、係数は 0.91、0.89、0.71 のままだった。したがって、この関連は予測の照合と同じ定義で最も強く、ゆるい定義では弱い。この留保のうえで、これらの相関は、評価対象の対を含むことがスコアと関連することを示す。ラベルが学習に再利用された証拠ではない。」

### M6. 第 7 節と図 7 の説明: −0.069 と −0.131 が何と何の比較か分からない（英日、図の説明も）

引用（英）: "With the evaluation set of the released code they do not (median change −0.069 with each list's own pairs and −0.131 with the common pairs), and there the set of scored pairs changes together with the term."

引用（日）: 「公開コードの評価集合では同一にならず（変化の中央値は、各リスト固有の対で −0.069、共通の対で −0.131）、採点される対の集合も転写因子の項と同時に変わる。」

問題: 二つの値が追加後のものであることが文からは分からない（第 5 節の「−0.069 with it」と照らしてようやく分かる）。「the common pairs」が、直前の「10 対しかない共通リスト」なのか、追加後に全リストが共有する対なのかも不明。「they do not」の主語（the lists）と「同一でない」対象（結果か、改善か）も曖昧である。

提案（英。「common pairs」の中身は著者が確認して埋める）: "With the evaluation set of the released code, the two gains still differ after the addition: the median change from the term was −0.069 when each list kept all its pairs and −0.131 when each list was limited to the pairs common to all 13 lists [state how many after the addition]. In that evaluation set the scored pairs change together with the term, so this difference cannot be credited to the list."

提案（日）: 「公開コードの評価集合では、追加後も二つの改善は一致しない。転写因子の項による変化の中央値は、各リストが自分の対をすべて使う場合に −0.069、13 リストに共通する対（追加後は○対）に限った場合に −0.131 だった。この評価集合では、採点される対が項と同時に変わるので、この違いをリストによるものとは言えない。」

### M7. Discussion の要約が、新しく加わった結果の条件を落としている（英日）

引用（英）: "a literature benchmark rewarded lists for containing the evaluated pairs."（Discussion 冒頭）、"The cases above suggest that some benchmarks reward a list for containing the evaluated pairs rather than for scoring them well."（第 7 節冒頭）

引用（日）: 「文献ベンチマークはリストが評価対象の対を含むことを評価していた。」

問題: 今回の Results は、(i) 上昇の一部は、発現フィルターで予測できない「支持なし」20 対が最下位に置かれることによる、(ii) 2 手法以上が選んだ対に限ると追加で AUROC が下がる、(iii) 含有の定義をゆるめると相関が 0.47〜0.65 になる、と述べている。Discussion は無条件の断定のままで、Results より強い。
GRAIL-Heart の三段落は Discussion のどこにも出てこない（Limitations のみ）。読者は、なぜこの事例を読まされたのかが分からない。

提案（英）: "…and, in our reimplementation of a literature benchmark, adding the evaluated pairs to every list raised the score on the full set of labelled pairs without changing any pair's score; the direction of this change depended on which labelled pairs were scored." 続けて一文: "In the released code of one further method, the evaluation labels were also an input of the proposed model; we could not link that code to the published values."

提案（日）: 「…文献ベンチマークの再実装では、評価対象の対をすべてのリストに追加すると、どの対のスコアも変わらないまま、ラベル付き対全体での成績が上がった。ただし変化の向きは、どのラベル付き対で採点するかによって変わった。」続けて「さらに別の一手法の公開コードでは、評価ラベルが提案モデルの入力にもなっていた。ただし、そのコードと掲載値との対応は確認できていない。」

---

## 2. Should-fix

### S1. 第 1 節（126 研究）: 「同じ表」が指すものがなく、papers / records / studies が混在する（英日）

引用（英）: "Two of the 31 preprints are versions of one study, and 9 are earlier versions of peer-reviewed papers in the same table (8 of them in the main analysis); … Counted once per study, the 136 records are 126 studies."

引用（日）: 「9 報は同じ表にある査読済み論文の先行版である（うち 8 報は主解析の論文）。…研究を一度ずつ数えると、136 件の記録は 126 の研究にあたる。」

問題: ここまでに表は出ていない。直前まで "136 eligible papers" と呼んでいたものが突然 "records" になる。126 の引き算（136 − 1 − 9）も読者に任されている。残る 1 報の先行版がどこの論文の先行版なのかも不明。

提案（英）: "Some studies appear more than once among the 136 papers: two of the 31 preprints are two versions of one study, and 9 preprints are earlier versions of peer-reviewed papers that are also among the 136 (8 of these papers are in the main analysis and 1 is among those coded from a preprint [confirm]). Each version is kept as a separate entry and counted only within its own group. Counting each study once gives 126 studies (136 − 1 − 9)."

提案（日）: 「136 報の中には、同じ研究が複数回入っている。プレプリント 31 報のうち 2 報は同じ研究の二つの版で、9 報は、同じ 136 報に含まれる査読済み論文の先行版である（その査読済み論文のうち 8 報は主解析に入る）。各版は別々に残し、それぞれの群の中だけで数える。研究を一度ずつ数えると 126 研究になる（136 − 1 − 9）。」

### S2. 第 1 節: "This code" がプログラムと紛れる（英のみ。日本語は「この判定」で問題なし）

引用: "This code records what a paper or its released material states."

問題: 同じ段落と次の文に "released code" が出てくる。分類の意味の code と区別がつかない。

提案: "This classification records what a paper or its released material states, not what was run."

### S3. 第 1 節と要旨: 並記した 3 報は「記載に基づく」ことが要旨に反映されていない。空間層の 1 報については確認状況が書かれていない

引用（英）: "only 3 showed results with both each method's own list and a shared one"（要旨）、"For none of the three could we confirm … the count rests on what the papers state. … and 1 paper reported native and shared results for the same comparison."（空間層）

提案（英、要旨）: "only 3 reported results with both each method's own list and a list described as shared."
提案（英、本文の空間層）: "…and 1 paper reported native and shared results for the same comparison, again as stated by the paper."
提案（日、要旨）: 「各手法固有のリストと、共通と記載されたリストの両方で結果を報告したのは 3 報だけだった。」
提案（日、空間層）: 「…同じ比較について固有リストと共通リストの結果を報告したのは 1 報だった（これも論文の記載に基づく）。」

なお要旨は見出し語を含めて 253 語である。投稿規定（250 語）を確認する。

### S4. 第 3 節: 「159 細胞」が「159 対」と同じ数で誤記に見える。0.625 の意味が述べられていない（英日）

引用（英）: "were each detected in 1 of the 159 receiving cells, below the 1% expression filter of our runs. A score that records only whether a pair had a prediction gave an AUROC of 0.625 after the addition."

引用（日）: 「いずれも受け手の 159 細胞のうち 1 細胞でしか検出されず、…予測の有無だけをスコアにすると、追加後の AUROC は 0.625 だった。」

問題: 数字を置くだけで、読者に意味を読み取らせている（執筆指針「数字を並べて意味を読み取る作業を読者に委ねず」）。この 20 対が予測されないのは「私たちの実行の 1% フィルター」のためで、原著の設定かどうかも分からない。

提案（英）: "…were each detected in 1 of the 159 receiving cells (the number of cells happens to equal the number of labelled pairs), below the 1% expression filter that we set in our runs [state whether the original code uses the same filter]. These 20 pairs therefore sit at the bottom of the ranking whatever the score. Knowing only whether a pair had a prediction already gives an AUROC of 0.625 after the addition, so part of the distance between chance (0.5) and 0.77 reflects which pairs can be predicted at all, not how the predicted pairs are ordered."

提案（日）: 「…いずれも受け手の 159 細胞（細胞数がラベル付き対の数と同じなのは偶然である）のうち 1 細胞でしか検出されず、私たちの実行で設定した 1% の発現フィルターを下回った。したがってこの 20 対は、スコアが何であっても順位の最下位に並ぶ。予測があったかどうかだけで追加後の AUROC は 0.625 になるので、偶然の水準（0.5）と 0.77 の差の一部は、予測のあった対の並べ方ではなく、そもそもどの対が予測できるかを反映している。」

### S5. GRAIL-Heart の解析が事後の追加であること、変更を加えた実行であることが本文で区別されていない（英日）

引用（英）: "With the test section's own names, their AUROC changed from 0.62 to 1.00 and from 0.43 to 0.77." / Methods: "post hoc additions (sensitivity analyses, recounts, the second and third readings …, and the analyses of what the rise in that reimplementation consists of)" / "GRAIL-Heart at commit b876f4c, with the released loops called unchanged and only the edge-type input varied."

問題:
- 他の事後解析には "(analyses added after the results above had been seen)" とあるが、GRAIL-Heart の三段落にはない。補足では post hoc と明記されている。Methods の事後追加の列挙にも入っていない。
- 列名を差し替えた実行は私たちの変更（介入）だが、公開のままの再実行と同じ調子で書かれている。補足にある「公開のままの再実行は二つの比較手法の公開値を全桁で再現した（0.6241 と 0.4294）」は、この段落で唯一の再現の確認なのに本文にない。
- Methods の「only the edge-type input varied」は、列名の差し替えと、補足にある「ファイル順を固定する環境パッチ」と合わない。Limitations の「full training of the final model was not repeated」は本文の「30 epochs as released」と並ぶと意味が取りにくい（補足によれば最終モデルは 200 エポック）。
- 同じ Methods の文は列挙が崩れている（"; and SingleCellSignalR …; GRAIL-Heart …"）。

提案（英、Results 段落冒頭）: "This check was added after all other results had been seen, on one method that the third pass had brought up; it was not part of the planned audit."
提案（英、比較手法）: "Run as released, the script reproduced the published values of these two comparators to all digits (0.62 and 0.43). When we changed the script to look up the genes by the test section's own names, a change of ours, the values became 1.00 and 0.77."
提案（英、Methods）: "…CellCall at commit c40f1e6; SingleCellSignalR with the scoring function of the time; and GRAIL-Heart at commit b876f4c. For GRAIL-Heart the released training and evaluation loops were called unchanged apart from a fix of the file order; the edge-type input was varied, and in one further run the gene lookup of two comparators was changed, each reported as our modification." 事後追加の列挙に "and the reading and rerun of the released code of GRAIL-Heart" を加える。
提案（英、Limitations）: "…the reruns used 4 or 8 seeds and the 30 epochs of the released comparison scripts; the 200-epoch training of the final model was not repeated."

提案（日、Results 段落冒頭）: 「この確認は、他のすべての結果を見た後に、三度目の確認で目に留まった一つの手法について加えたもので、当初の計画にはない。」
提案（日、比較手法）: 「公開のまま実行すると、この二つの比較手法の掲載値が全桁で再現された（0.62 と 0.43）。スクリプトを変更して、遺伝子をテスト切片自身の列名で引くと（私たちによる変更）、値は 1.00 と 0.77 になった。」
提案（日、Limitations）: 「…再実行は 4 または 8 シードで、エポック数は公開の比較スクリプトの設定の 30 である。最終モデルの 200 エポックの学習は再実行していない。」

### S6. GRAIL-Heart: 用語と比較条件の説明不足（英日）

(1) 引用（英）: "the released single-type setting 0.70 (0.56 to 0.81), and the two-type model trained with an all-zero edge type 0.72" ／（日）「公開されている一種類の設定で 0.70…、二種類のモデルを辺の種類をすべて 0 にして学習した場合で 0.72」
問題: 直前に「論文の検証は辺の種類をすべて 0 にした入力と比べる」とあるので、二つの対照の違いが分からない。
提案（英）: "the article's own control, a model with a single edge type, gave 0.70 (0.56 to 0.81); a control we added, the two-type model trained with the edge type set to zero for every edge, gave 0.72 (0.62 to 0.80)."
提案（日）: 「論文自身の対照である、辺の種類を一つしかもたないモデルで 0.70（0.56〜0.81）、私たちが加えた対照である、二種類のモデルにすべて 0 の辺の種類を与えて学習した場合で 0.72（0.62〜0.80）だった。」

(2) 引用（英）: "and the attention layers choose their parameters by it." ／（日）「注意層はその値でパラメータを選ぶ。」
問題: attention layer の説明がない。
提案（英）: "and the model uses a separate set of weights for each edge type, so it can treat positive and negative edges differently from the start."
提案（日）: 「モデルは辺の種類ごとに別の重みを使うので、陽性の辺と陰性の辺を最初から区別して扱える。」

(3) 引用（英）: "no edges are added." ／（日）「辺は追加されない。」
問題: なぜ断るのかが分からない。
提案（英）: "the two settings use the same edges, so the comparison changes only this input."
提案（日）: 「二つの設定で使う辺は同じで、変わるのはこの入力だけである。」

(4) 引用（英）: "whose counts fit a different section with 6 negative edges and whose weights are not released" ／（日）「その件数は陰性が 6 辺の別の切片に合い、その重みは公開されていない。」
問題: "counts"「件数」が何の数か不明。日本語は直訳調。
提案（英）: "the accuracy, precision and recall in that file are possible only for a different section, one with 6 negative edges, and the weights of that run are not released."
提案（日）: 「そのファイルの正解率、適合率、再現率は、陰性が 6 辺しかない別の切片でしか成り立たない。その実行の重みは公開されていない。」

(5) 引用（英）: "We had coded this panel as scored on a fixed, external evaluation set. We now record three things separately:" ／（日）「私たちはこのパネルを…判定していた。今回、三つのことを別々に記録した。」
問題: 判定を変えた経緯の記録になっている（執筆指針「試行錯誤の経緯を持ち込まない」）。第 1 節のどの集計に効くのかも不明。
提案（英）: "For this panel the audit table therefore records three facts separately: … . Its list code in Section 1 (a list shared before running, as the script states) is unchanged."
提案（日）: 「このパネルについて、監査表には三つの事実を別々に記録した。…。第 1 節でのリストの判定（スクリプトの記載どおり、実行前に共通のリストを与えた）は変わらない。」

### S7. GRAIL-Heart の置き場所と数値の量

問題: 節の見出しは「One literature benchmark passed between three papers」で、GRAIL-Heart は別の事例である。図 3 とその説明にも出てこない。三段落に 20 個以上の数値が並び、表も図もない。Background や要旨にも予告がない。

提案: 独立した小見出し（たとえば "A further case: evaluation labels as a model input in released code" ／「もう一つの事例: 公開コードで評価ラベルがモデルの入力になっていた」）にするか、節の題を "3. Evaluation evidence that depends on the methods' inputs" ／「3. 手法の入力に依存する評価の証拠」に広げる。再実行の数値は本文の小さな表（条件、学習時の入力、AUROC の平均と範囲、シード数）にまとめ、本文には 0.81 対 0.70/0.72 と 0.94 対 0.65 だけを残す。

### S8. 第 5 節（trimean）: 「both runs」「ten evaluation sets」が定義より先に出る。第 7 節の「4 事例」との関係が分からない（英。日本語は前者のみ解消済み）

引用（英）: "Matching by gene composition (Section 2) changed the scores of both runs" / "On all ten evaluation sets that cover a whole panel the gain was positive with CellChat's own list and negative with the shared list under both ways of matching, but by key the own-list gain was below 0.01 on three of them (as low as 0.001)" / 第 7 節 "Only four of them compare the two gains with the evaluation set held fixed … In two of these four the gains differed in sign."

問題: "both runs" は次の文でようやく trimean と平均の実行だと分かる。「10 の評価集合」の内訳は本文にない（第 2 節では「六つ」だった）。第 7 節と Discussion の「4 のうち 2」は表示名で照合した作成時のパネルだけの数だが、そう書かれていない。固有リストでの改善が 0.001 の集合があるのに「The sign of the gain therefore depended on the list」は断定のままである。

提案（英）: "Matching by gene composition (Section 2) changed the scores of the run with the trimean and of the run with the mean: …" / "On the ten evaluation sets that cover a whole panel (for each of the two panels: as built, and with the names or the gene compositions outside both lists removed, each with two tail sizes), the gain was positive with CellChat's own list and negative with the shared list under both ways of matching. By key, however, the own-list gain was below 0.01 on three of the ten (as low as 0.001), and no margin had been fixed for this score, so on those sets we cannot say that the sign differs." 第 7 節: "the four evaluation sets for CellChat's trimean (the two panels as built and the two restricted to shared pairs, matched by name)".

提案（日）: 「パネル全体を対象とする 10 の評価集合（二つのパネルそれぞれについて、作成時のまま、および、どちらのリストにもない名前または遺伝子の構成を除いたものを二通りの端の大きさで）すべてで、…。ただしキー照合では、そのうち 3 つで固有リストの改善が 0.01 未満（最小 0.001）だった。このスコアには差の基準を定めていないので、これらの集合では符号が異なるとは言えない。」第 7 節: 「CellChat の trimean の四つの評価集合（作成時の二つのパネルと、共通の対に限った二つのパネル。表示名で照合）」。

### S9. 補足方法の追加分

(1) 引用: "**all results seen, including target values supplied by an external check (post hoc)**"
問題: 「external check」が誰の何の確認か、「target values」が何の値かの説明がない。結果を目標値に合わせたと読まれかねない。
提案: "all results seen (post hoc). An independent recomputation by [who or what] had reported values for these quantities before our analysis was run; they were used only to compare afterwards, and no rule was chosen to match them." （実際の経緯に合わせて著者が記述する。）

(2) 引用: "Fourth check (2026-12-30) | … studies counted per aggregate; first and final supplement check in separate columns; released code of one further comparison read and run for the route from evaluation labels to model input"
問題: 本文は "second reading" "third pass" までで、"Fourth check" は本文に対応がない。"per aggregate"、"route"、列の話は作業メモの言葉である。
提案: "Fourth addition (2026-12-30) | … the number of studies computed separately for each total reported; whether the supplement was read, recorded at the first reading and after the later passes; released code of GRAIL-Heart read and rerun to test whether evaluation labels reach the model as input"

(3) 引用: "On the full panel the own-list trimean score changes by −0.042 from the matching alone (name −0.011, key −0.053)"
問題: 括弧内が何の値か書かれていない。
提案: "On the full panel the own-list trimean score is −0.011 matched by name and −0.053 matched by key, a change of −0.042 from the matching alone; the own-list mean score changes by −0.028, …"

(4) 引用: "(main 101, coded from a preprint 2, preprints and other 31, abstract only 1; the strata sum to 135 because 9 studies have records in two strata)"
問題: 本文はプレプリント群を 32 件（31 + 1）と数えるので、ここの 31 は「研究数」だと断らないと食い違って見える。
提案: "(studies per stratum: main 101, coded from a preprint 2, preprints and other 31 studies from 32 records, abstract only 1; these sum to 135, and 9 studies are counted in two strata, which leaves 126)"

(5) 作業用の言い回し: "tied at the floor"、"Ledger."、"identity 1.0 … identity 0.37"、"fixed by hash"、"An independent script that uses only the standard library recomputes these values from the saved files."、"The earlier code for the evaluation set (fixed, external) was replaced."
提案: 順に "given one common value below every output"、"What is recorded for this panel."、"the edge type equalled the label on every edge (on 37% of the edges, the share of negatives, in the one-type setting)"、"held fixed (verified by checksum)"、"The values were recomputed from the saved outputs by a second, separately written script."、"The evaluation set of this panel is no longer recorded as fixed and external."

(6) 補足の表「What the rise after the addition consists of」は読みやすい。本文 M3 の修正に合わせ、列見出しを "Median AUROC before → common value after" とする。"No pair was selected by all five methods." は本文にも一言あると、「4 手法以上」が上限である理由が分かる。

### S10. 日本語版に固有の点

(1) 引用: 「一つの切片では辺の 97% から 99.99% が陽性だった。」
問題: 英語（"of a section" = 切片ごと）と意味が違う。一つの切片に幅があるように読める。
提案: 「切片によって、辺の 97% から 99.99% が陽性だった。」

(2) 引用: 「第 1 節の三度目の確認で、空間データ向けのグラフニューラルネットワーク GRAIL-Heart の比較スクリプトを読んでいた」
問題: 過去完了の直訳。
提案: 「第 1 節の三度目の確認では、空間データ向けのグラフニューラルネットワーク GRAIL-Heart の比較スクリプトも読んだ」

(3) 引用: 「評価対象の対の含有がスコアを形づくることを示すが」
問題: "shapes the score" の直訳。
提案: 「評価対象の対を含むかどうかがスコアを左右することを示すが」（M5 の修正を採るならそちらに従う）

(4) 引用: 「符号の変化は、…感度分析として報告し、独立した知見とはしない。」
問題: 直前の「独立な反復ではない」と「独立」が重なり、英語の "a separate finding" と意味がずれる。
提案: 「…感度分析として報告し、別個の知見としては扱わない。」

(5) 用語の揺れ: 「原著パネル」5 回と「元のパネル」4 回、「原著コード」と「もとのコード」、「含有」と「包含」。
提案: 「原著パネル」「原著コード」に統一する。「包含」は M5 の書き換えで使わない。

(6) 引用: 「最終モデルの全学習は繰り返していない。」
提案: S5 の日本語案に置き換える。

(7) 引用: 「公開されている学習と評価のループを変更せずに呼び、辺の種類の入力だけを変えた」（Methods）
問題: 「ループを呼ぶ」は実装の言い回し。
提案: 「公開されている学習と評価の手順はそのまま使い、辺の種類の入力だけを変えた」

### S11. その他の細かな点

- 英: "CellChatDB"（第 7 節）は本文の他の箇所の "CellChat's list / database" と表記が違う。"CellChat's database" にそろえる。日本語も同じ。
- 英: 第 7 節 "Fig. 7c collects all 13 cases" は 13 リストと紛れる。"all 13 component-by-evaluation-set cases" などとする。日: 「13 事例（要素と評価集合の組み合わせ）」。
- 英: 第 3 節 "The rise can be traced to which pairs a list allows the method to predict." は一つの試料、一つのスコア法での結果なので "In this reimplementation the rise can be traced to …" とする。日: 「この再実装では、この上昇は…で説明できた。」
- 英: 第 3 節 "These two rules were corrected after the first run" の直後に "The rise was largest for lists that lacked the curated pairs." が孤立している。"0.64 to 0.77" の文の直後に移す。日本語も同じ。
- 英日: 本文は「追加ファイルは二つ」とするが、原稿形式の指示（補足方法、補足図、補足表の三つ）と合っているかを確認する。今回の改稿箇所ではない。

---

## 3. 要旨と Discussion の整合

- 要旨の「0.64 から 0.77」は Results と一致する。「in our reimplementation」「on fixed labelled pairs」の限定も残っている。採点する対を変えると向きが変わることは要旨に入れなくてよいが、Discussion には必要（M7）。
- 要旨の「only 3 showed」は S3。
- 要旨と Discussion に GRAIL-Heart は出てこない。要旨は 250 語の制約があるので加えなくてよい。Discussion には一文必要（M7）。
- Discussion の「第三に … 四つの評価集合のうち二つで符号が異なった」は第 7 節と一致するが、第 5 節に加わった「10 の評価集合」「0.01 未満が 3 つ」とは単位が違う（S8）。
