# 初見読者点検 A013（manuscript.md / figure_legends.md / fig1–7.png / 日本語版）

点検者の立場: 本プロジェクトを知らない計算生物学者。本文・凡例・PNG だけから判断した（docs/ scripts/ results/ は未読）。
具体的な問題だけを重要度順に示す。「原文」は英語版の該当文、「案」は書き換え案。日本語版は同じ箇所を同じ趣旨で直す。

確認できて問題のなかった点: 要旨は見出し語を除いて 250 語ちょうど（見出し語を数えると 253 語）。図 1b・1c の棒の合計は
229/187 パネル、60/52 報に一致し、本文の 68, 67, 70, 11, 4, 107(=105+2), 23, 12, 6, 3, 33, 1, 175(=66+41+68) も図と一致。
本文に内部コード名はない。著者の動機を推測する文は見つからなかった（考察に "we make no inference about authors' intentions" あり）。

## 高

### H1. 結果 7 / 図 7c: 転写因子の項の「共通リストでの改善」が本文のどこにも定義されていない
- 原文（結果 7）: "Only eight of them hold the evaluation set fixed, so that the gain estimates the effect of the component: four panels for CellChat's trimean and four designs for the transcription-factor term. In three of these eight the two gains differed in sign."
- 問題: 図 7c の塗りの四角は約 (0.077, 0.178), (−0.003, 0.044), (−0.020, −0.023), (−0.077, −0.077) にある。縦軸の 0.178 と 0.044 は本文にも図 5b にも出てこない。結果 5 は "The pairs common to all 13 lists numbered only 10, too few to interpret a shared-list result" と書いており、この 10 対の共通リストが縦軸なら、「解釈できない」とした値を「統制された推定」8 件に数え、符号が変わった 3 件目（−0.003 → +0.044）にも使っていることになる。対を追加した 2 点は全リストが同一になるので対角線上にあるのが当然で、多量体規則と同じ「構造上の一致」なのに塗りで示されている。
- 案: 転写因子の項の共通リストが何か（対の数も）を結果 5 に一文で書く。10 対の共通リストであれば、図 7c では白抜きにして「8 件中 3 件」を「trimean の 4 パネル中 2 件」に改める。対を追加した 2 点は "identical by construction once the evaluated pairs are added" と凡例に書き、推定の件数から外す。結果 5 冒頭の "We measured each component's gain twice: with each method's own list and with a shared list" も、転写因子の項の段落（追加あり/なしの比較）と合うように直す。

### H2. 結果 2: 「手法の部分 0.019」と「共通リストで −0.277」の関係が説明されていない
- 原文: "Within each list the two methods differed by 0.031 (both on CellChat's single-protein pairs) and by 0.008 (both on SingleCellSignalR's list). Their average, 0.019, is the method part, and the remaining 0.339 is the list part. ... With the 569 shared pairs given to both methods, CellChat was 0.277 lower."
- 問題: 三つとも「両手法に同一の入力を与えた」条件なのに、差は 0.031、0.008、−0.277 と大きく違う。読者は「手法の差は小さい (0.019)」と「同じリストでは CellChat が 0.277 負ける」のどちらが結論か分からない。0.031 と 0.008 はどちらの手法が上かも書かれていない。CellChat の単一タンパク質対の数と、それが 569 対とどう違うかも不明。
- 案: "With identical input the difference between the methods was +0.031 (CellChat ahead; both on CellChat's N single-protein pairs), +0.008 (both on SingleCellSignalR's list) and −0.277 (both on the 569 pairs present in both lists). The difference attributable to the method was therefore not a constant: it depended on the list. For the comparison of CellChat on its single-protein pairs with SingleCellSignalR on its own list (0.358), averaging the first two gives a method part of 0.019 and a list part of 0.339." と条件を三つ並べ、最後の "Which method came out ahead therefore depended on which list both were given." を残す。

### H3. 結果 2 の新段落: "tail" が未定義（Methods にも定義がない）
- 原文: "CellChat's lead on the original panel fell from 0.281 to 0.243 when each tail again held a tenth of the pairs (80), and to 0.143 when each tail kept its earlier size (99)."
- 問題: 距離富化スコアの説明に、対を距離比で順位付けして両端の 1 割を短距離型・長距離型とする、という記述がない。"tail" が何の端か分からない。0.281 もここで初めて出る（図 2b にはある）。
- 案: スコアを導入する箇所に "Pairs are ranked by a distance ratio; the tenth with the smallest ratios are treated as short-range and the tenth with the largest as long-range (the two tails)." を加える。新段落は "On the original panel with native lists CellChat led by 0.281 (Fig. 2b). After the removal the lead was 0.243 when the tails were redefined as a tenth of the remaining 803 pairs (80 each), and 0.143 when the tails kept their earlier size (99 each)." とする。

### H4. 結果 3・要旨・図 3 題: 三つ目の論文が「同じベンチマークを使った」と断定している
- 原文: "We traced one such benchmark ... through the three papers that used it"、要旨 "A literature benchmark passed through three papers: ... the third paper's code added every evaluated pair to every list"、考察 "reused without change, and finally combined with code that adds the evaluated pairs to every list"。
- 問題: 同じ節が "The label file itself was not released, so we could not confirm that it holds the same 159 pairs" と書いている。三つ目の論文がこのベンチマークを使ったと言える根拠（論文の記述など）が本文にない。図 3a は三つ目の論文の "truth from methods' outputs" を confirmed としているが、ラベルが一つ目の論文と同じでなければ成り立たない。
- 案: 根拠を一文で書く（例: "TFActProfiler states that it evaluates on the curated interactions of the CellCall benchmark; its label file was not released, so the identity of the pairs could not be checked."）。根拠が論文の記述だけなら、図 3a の該当セルに注記するか unresolved にする。要旨は "the third paper, which states that it uses this benchmark, released code that adds every pair of its label file to every list" とする。

### H5. 結果 2 の新段落: "halved" は二つの感度条件の一方でしか成り立たない
- 原文: "The reversal between native and shared lists therefore held on every evaluation set, while the native difference on the original panel halved."
- 問題: 0.281 → 0.243（1 割の端）は 13% の低下で、半減は端を 99 対に保った場合（0.143）だけである。
- 案: "The reversal ... held on all six evaluation sets (two panels, each as built and under the two tail definitions); the native difference on the original panel fell by 13% or by half, depending on the tail definition."

## 中

### M1. 図 1b: "Mixed within panel"（空間 32 パネル）と "Partly shared" が本文にも凡例にも定義されていない
- 問題: 空間の層で 3 番目に多い区分なのに説明がない。"Partly shared"、"Shared for some methods; others not stated"、"Mixed within panel" の違いが読者には分からない。本文の「8 パネル partly shared ＋ 1 パネル merged list」は図では "Partly shared 9" に合算されている。
- 案: 凡例に "Mixed within panel: some methods ran with their own list and others with a list from another source. Partly shared: the lists were made to overlap (for example a common subset or a merged list for some methods) but were not identical; the 9 single-cell panels include one in which only one method received a merged list. Shared for some methods; others not stated: a shared list is stated for a subset of the methods and nothing for the rest." の形で三区分の定義を書く（実際の判定規則に合わせる）。本文にも空間の 32 パネルを一文で入れる。

### M2. 図 1b と 1c の食い違い: 「実行後の限定」はパネル 0 件なのに論文 2 報
- 原文（図）: b "Restricted to common set afterwards 0 / 0"、c "Shared, with restriction after running 0 / 2"。
- 問題: パネルが 0 件なのに、その区分の論文が空間の層に 2 報ある。本文の "All 217 panels first coded as ... restricted afterwards ..." とも読み合わせにくい。
- 案: 凡例に c の区分の作り方を書く（例: "papers whose shared panels include one in which sharing was achieved partly by restricting outputs afterwards; such panels are coded as partly shared in b"）。c の "Both, in different panels" は "Native and shared, in different panels" とする。

### M3. "panel" が二つの意味で使われ、最初の意味は定義がない
- 原文: 結果 1 "a paper is counted in each layer in which it has a panel"（定義前に使用）、結果 2 "the full evaluation panel. This panel holds 2,099 pairs"。
- 問題: 結果 1 では比較の単位（図のパネル）、結果 2・5 では評価する対の集合を指す。図 5a・7c の "evaluation panels" も後者である。
- 案: 結果 1 で "A comparison panel is one figure panel or table in which two or more methods are compared on one task." と定義する。結果 2 以降は "evaluation set"（"original set (999 pairs)" / "extended set (2,099 pairs)"）に統一する。図 2b・5a の軸ラベルも同様に直す。

### M4. 図 2b: "shared" が棒の色（569 対の共通リスト）と横軸（実行後の限定）の両方に使われている
- 原文（図）: 横軸 "original, shared (153)"、"full, shared (211)"、凡例 "shared list (569 pairs)"。
- 案: 横軸を "original, restricted afterwards (153)"、"full, restricted afterwards (211)" にする。

### M5. 結果 2: SingleCellSignalR が CellChat のリストを「受け取った」のがどの実行か曖昧
- 原文: "SingleCellSignalR cannot represent receptor complexes, so when it was given CellChat's list it received only the single-protein pairs."
- 問題: 直前で「公開された出力は固有リストでの実行と同一だった」と書いており、原著の実行のことか自分たちの実行のことか分からない。日本語版の「受け取っていた」は原著で実際に起きた事実のように読め、英語より強い。
- 案: "In our runs, giving CellChat's list to SingleCellSignalR means giving it the single-protein pairs only, because it cannot represent receptor complexes." 日本語は「私たちの実行では、…単一タンパク質の対だけを与えることになる」。

### M6. 結果 2 の新段落: "the strict comparison"、"names"、三つ組の数値の並びが説明なしに出てくる
- 原文: "In the strict comparison the method part was 0.019, 0.013 and 0.041 ..."、"Of the 999 names in the original panel ..."、"(by 0.077, 0.044 and 0.033)"。
- 案: 前段落で "(the identical-input comparison)" と名前を付け、ここでも同じ語を使う。"names" は "entries" とし、"each entry is a ligand–receptor name" と一度書く。最初の三つ組の前に "(as built, tails of a tenth, tails of the earlier size)" と順序を明示する。全パネルで除いた後の対の数（1,903）と端の大きさも書く。

### M7. 図 3a / 結果 3: DeepCCI の "labels and inputs from one source: confirmed" が本文で説明されていない
- 問題: 本文は「同じ 159 対、同一ラベル、同一の CellCall 列」と「自身のリストが 153/159 を含む」を述べるだけで、何が「同じ出所」なのか書いていない。また「もともとリストに含まれる」「一つのリストを全手法に与えた」が追加（最右列）と同じ橙で塗られ、図だけ見ると同程度の問題に見える。
- 案: 本文に DeepCCI の当該セルの根拠を一文加える。図では右三列のうち最右列だけを濃い色にするか、左二列を別色（事実の記録）にして、凡例の "Only the last is an addition" を図でも分かるようにする。

### M8. 考察と節題が再実装・1 試料の結果を一般的な事実として書いている
- 原文: 考察 "a literature benchmark rewarded lists for containing the evaluated pairs"、節題 "Rerunning two comparisons: the list explains the result"、要旨 "a shared list reversed the difference between two others"。
- 案: 考察は "in our reimplementation of a literature benchmark, lists scored higher when they contained the evaluated pairs"。要旨は "on one sample, a shared list reversed ..." とする（語数は別の箇所で 2 語削る）。節題は "…: the result depended on the list" とする。

### M9. 図 7c: 記号の重なりと事例数
- 問題: 塗りの四角 (−0.003, 0.044) と白抜きの四角 (0.006, 0.044) が重なり、青丸 (−0.011, −0.024) と橙の四角 (−0.020, −0.023) も重なる。白抜きの菱形は 4 個のはずが 2 個ほどにしか見えない。本文は "Only eight of them" と書くが総数がない。
- 案: 総数を書く（"Of the 14 cases, eight ..." など実数で）。重なる点は拡大挿入図にするか、菱形に "×4" と注記する。

### M10. 日本語版が英語より強い／弱い箇所
- 結果 7: 日本語「それらの対が支持ありとラベル付けされているかどうかには関係がなく」は断定で、英語 "whether or not ...: ... showed little association (Spearman 0.12), although 13 lists give little power" より強い。案:「…かどうかとの関連はほとんど見られなかった（Spearman 0.12。ただし 13 リストでは検出力は小さい）」。
- 結果 2: 「受け取っていた」（M5）。
- 結果 1: 日本語「一方の手法だけが統合したリストを」は二手法の比較と読める。英語は "only one method"。案:「一つの手法だけが」。
- 用語: 日本語の新段落だけ「原著パネル」で、他は「元のパネル」。統一する。
- 数値・その他の留保はこれらの段落で英語と一致していた。

## 低

### L1. 結果 1: 一文が長く、区分の列挙も読みにくい
- 原文: "In the spatial layer (52 papers, 187 panels), the list was not stated in 107 panels (57%), 2 of which stated only a restriction of the genes, and in none of the panels of 33 papers; ..."
- 案: "In the spatial layer (52 papers, 187 panels), the list of pairs was not stated in 107 panels (57%); 2 of these stated only a restriction of the genes. Thirty-three papers stated the list in none of their panels."
- 同じ段落の "31 preprints and one other record, two papers coded only from a preprint and one abstract-only record" は "one other record" が何か不明で、凡例にも出てこない。内訳を一度だけ明示する。"these three questions"（次段落）は前段落の "Three things" と語を合わせる（"these three distinctions"）。

### L2. 結果 1: 入力遺伝子の制限がなぜ共通リストでないのかの説明がない
- 原文: "Three things were kept apart: a restriction of the input genes, the list of candidate pairs each method received before inference, and the set of pairs on which outputs were scored afterwards."
- 案: 直後に "Restricting all methods to the same genes does not give them the same pairs, because each method still pairs those genes according to its own list." を加える。

### L3. 英語版の負号の表記ゆれ
- 原文: "-0.277, -0.235 and -0.407"、"native 0.174, shared -0.285"（ハイフン）。他の箇所は "−"。案: "−" に統一する。

### L4. 未定義の略語・図中の語
- "TF"（図 5b・7 の "TF path", "TF term", 図 4a "Receptor-to-TF path"）は Abbreviations にも本文にもない。図 6c の "LIANA consens."、"CellChat DB" も省略形。案: Abbreviations に TF を加え、図 6c は "LIANA consensus" とする。
- 図 6c の凡例は "any subunits"、6b は "any subunit" で表記が違う。

### L5. 図の配置
- 図 5: パネル記号 "b" が a の題のすぐ右にあり、b の軸から離れている。a の "full panel, shared pairs (211)" が y=0 の線と軸に重なる。
- 図 7: b の題 "(12 lists; CellCall's own excluded)" が c のパネル記号に接する。a の白抜き記号は x>1.0 にずらしてあり、割合が 1 を超えるように見える（凡例に説明はある）。a の橙の四角の多くが緑の菱形に隠れている。
- 図 3b: 右端の目盛ラベル "evaluated pairs added" が図の端に接する。パネル記号 "b" が軸ラベルの横にある。
- 図 4b: 最上段の範囲を示す黒い棒が数値 "0.24" の直前の点にしか見えない。
- 図 1: 凡例で同じ青・橙が「パネル数」と「論文数」に 2 回ずつ出る。層ごとに 1 項目へまとめる（"single-cell input: 229 panels, 60 papers"）。

### L6. ファイル名・パス
- figure_legends.md と figure_legends_jp.md の冒頭の説明文に `manuscript/tables/figure_source_data/...` と `scripts/figures/make_manuscript_figs.py` がある。投稿用の凡例に入るなら削る。
- 本文 "Supplementary information" の `supplementary_methods.pdf`、`supplementary_tables.xlsx` はファイル名。雑誌の形式で必要でなければ "Additional file 1 (PDF)" だけにする。

### L7. 結果 3 冒頭の根拠のない一般化
- 原文: "Literature evidence is often treated as the most independent check available."
- 案: 引用を付けるか、"Literature evidence does not come from the methods' outputs in principle." のように主張を弱める。

### L8. 要旨の語数
- 見出し語（Background. / Results. / Conclusions.）を除いて 250 語ちょうど。見出し語を数える投稿システムでは 253 語になる。H4・M8 の修正で語が増えるので、"all else fixed" などで 3–5 語削る。
