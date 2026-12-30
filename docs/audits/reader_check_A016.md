# 読者点検 A016（初読者の立場）

**これは AI エージェントによる点検であり、独立した人間による査読ではない。**

- 読んだもの: `manuscript/manuscript.md`（全文）、`manuscript/manuscript_jp.md`（第 3・4・8 節、考察、限界、方法の該当箇所）、`manuscript/figure_legends.md`、`manuscript/figure_legends_jp.md`（Figure 8）、`manuscript/figures/fig8.png`。
- 読んでいないもの: 結果の表、スクリプト、他の監査、git 履歴。したがって数値の正否は本文内の整合（足し算・掛け算）と図の見た目でしか確かめていない。
- 本文内で検算して合ったもの: 79×80=6,320、3,128+396+552+2,244=6,320（46×68、33×12、46×12、33×68 と一致）、+0.140−0.019−0.005+0.018=+0.134、予測の有無だけの AUROC 0.625、195+57+4+20=276、906+286+23=1,215、221+69=290、276−1−14=261、全陽性参照の正解率 0.99989 と F1 0.99995。日本語版の同じ箇所の数値は英語版とすべて一致した。文の欠落・追加は見つからなかった。

## 全体の印象

- 第 3 節と第 8 節は別の話題として読める。第 8 節の題と冒頭文（"The cases above concern the list and the evaluated pairs"）、考察の "one further method" が区別を明示している。第 8 節は、掲載値の出どころ・公式ツールでないこと・差を取らないことを繰り返し断っており、主張の強さはおおむね証拠に見合っている。
- 例外は下の 必須 1・5（掲載値についての言い過ぎ・矛盾）と 必須 2・3（図と本文、検証切片とテスト切片の読み違い）である。

## 必須（誤り・矛盾・誤読を招くもの）

### 必須 1　「再実行は掲載値を再現しなかった」が後段と矛盾
- 場所: manuscript.md 第 8 節 第 1 段落 "and the reruns below did not reproduce them"／figure_legends.md Figure 8 "(post hoc; the reruns did not reproduce the published values)"／manuscript_jp.md「以下の再実行は掲載値を再現していない」／figure_legends_jp.md「再実行は掲載値を再現していない」
- 問題: 同じ節の最終段落に "Run as released, it reproduced the published values of the two approximations (0.62 and 0.43)" とあり、全面的な否定と食い違う。再現しなかったのは提案手法の値（と辺の種類の検証の 2 値）だけである。
- 修正案 (EN): "..., and the reruns below did not reproduce the published values of the proposed method." 凡例: "(post hoc; the reruns did not reproduce the published values of the proposed method)"
- 修正案 (JP):「以下の再実行は、提案手法の掲載値を再現していない。」凡例も同様。

### 必須 2　比較手法の "0.81 to 0.84" がシード間の範囲に読める
- 場所: manuscript.md 第 8 節 "the four neural comparators of the same runs, which do not read the edge type, gave 0.81 to 0.84"／manuscript_jp.md「0.81〜0.84 だった」
- 問題: 直前の "0.94 (0.87 to 0.99)" "0.65 (0.50 to 0.73)" は括弧内がシード間の範囲なので、"0.81 to 0.84" も範囲に読める。図 8b では個々の実行が約 0.79〜0.88 に散らばっており、図と合わない。実際は 4 手法それぞれの平均の幅と思われる。また 0.94、0.65、0.63 が平均であることがこの文では明示されていない。
- 修正案 (EN): "Over 4 seeds the mean AUROC of the proposed model was 0.94 (range 0.87 to 0.99) as released and 0.65 (0.50 to 0.73) when trained with the all-zero input. The four neural comparators of the same runs, which do not read the edge type, had means between 0.81 and 0.84 (single runs, [最小] to [最大])." 推論時だけ 0 にした値も "gave a mean of 0.63" とする。
- 修正案 (JP):「4 シードの平均 AUROC は、提案モデルが公開のままで 0.94（範囲 0.87〜0.99）、…。比較手法 4 種の平均は 0.81〜0.84 だった（個々の実行では［最小］〜［最大］）。」

### 必須 3　左心室（検証）と右心房（テスト）、および "test" の多義
- 場所: manuscript.md 第 8 節 "The script behind the article's test of "dual edge types" trains on two sections and scores on a third (left ventricle), which also selects the epoch."／"The two AUROC values of the published edge-type test (0.586 and 0.862)"／"The released test file of the final model"／"tests on a fourth (right atrium)"
- 問題: (a) 本文は左心室切片を一度も "validation" と呼ばないが、図 8a の題と凡例は "validation" と呼ぶ。"0.81 / 0.72 / 0.70" がエポック選択に使った同じ切片での値であること（最良エポックの値かどうか）が本文から読み取れない。(b) "test" が「論文の検証実験」「テスト切片」「最終モデルのテストファイル」の三つの意味で使われ、"published edge-type test" はテスト切片での結果と誤読できる。(c) 0.586 と 0.862 のどちらが一種類・二種類のモデルかが書かれていない。(d) "a third" "a fourth" は、比較用スクリプトの学習 3 切片に左心室が含まれるかどうかを示さない。
- 修正案 (EN): "The released ablation script, which corresponds to the article's comparison of one and two edge types, trains on two sections and reports the AUROC on a validation section (left ventricle); the same section selects the epoch, so these are validation values and not test values." ／ "The two AUROC values of the published edge-type ablation (0.586 for one edge type and 0.862 for two) ..."（対応は要確認）／ "The benchmark script trains on three sections and reports the AUROC on a held-out test section (right atrium; ...)"。"test" は右心房の切片と最終モデルのファイルだけに使う。
- 修正案 (JP): 本文で左心室を「検証用の切片」と明記し、論文の実験は「検証」でなく「比較」または「アブレーション」と呼ぶ（現在は本文「「二種類の辺」の検証」と凡例「左心室の切片で検証」で同じ語が別の意味）。「掲載された辺の種類のアブレーションの二つの AUROC（一種類 0.586、二種類 0.862）」。

### 必須 4　第 8 節で定義より先に出る語
- 場所: manuscript.md 第 8 節 "the six comparator rows of the published table"／"If one of the six rebuilt sections was evaluated on all its edges"／"the section labelled SP only"。manuscript_jp.md「掲載表の比較手法 6 行」「再構築した 6 切片」「SP と名づけられた切片」
- 問題: 比較手法が 6（ニューラル 4 ＋近似 2）であることは次の段落で初めて分かる。「6 切片」「再構築」はそれまで出ていない（本文に出る切片は 2＋1 と 3＋1）。"SP" は説明がなく、何の略か、心臓の部位かが分からない。
- 修正案 (EN): 第 3 段落の冒頭近くに "The public data hold six heart sections, which we rebuilt into graphs with the released code." を置く。"the six comparator rows (four neural models and two rule-based scores, described below)"。"the section labelled SP in the data ([部位名])"。
- 修正案 (JP):「公開データには心臓の 6 切片があり、公開コードでグラフに作り直した。」「比較手法 6 行（ニューラルネットワーク 4 種と、後述の規則による近似 2 種）」「データで SP（［部位名］）と名づけられた切片」。

### 必須 5　"The script behind the article's test" は出どころを言い切っている
- 場所: manuscript.md 第 8 節 "The script behind the article's test of "dual edge types""（日本語版は「検証に対応するスクリプト」で弱い）
- 問題: 同じ節が「このコードが掲載値を出したかは確定していない」と述べているのに、"behind" はそのスクリプトが論文の結果を出したと読める。英日で強さも違う。
- 修正案 (EN): "The released script that corresponds to the article's comparison of one and two edge types ..."（必須 3 の修正案と同じ文）。

### 必須 6　"the median ... is unchanged" が「中央値は上がらなかった」と読める
- 場所: manuscript.md 第 3 節 "(+0.134; the median of the main analysis, 0.64 to 0.77, is unchanged)"／manuscript_jp.md「主解析の中央値 0.64 から 0.77 は変わらない」
- 問題: 平均と中央値を並べた直後なので、「中央値には変化がない」と読める。意図は「主解析の報告値は中央値のままである」。
- 修正案 (EN): "(+0.134). The main analysis still reports the median, 0.64 to 0.77; the mean is used only for this split."
- 修正案 (JP):「（+0.134）。主解析で報告する値は中央値（0.64 から 0.77）のままで、平均はこの分解だけに使う。」

### 必須 7　"with that number as the denominator" の指す数
- 場所: manuscript.md 第 3 節 "When only the 2,423 comparisons between pairs selected by the same number of methods were scored, with that number as the denominator"
- 問題: "that number" は直前の "the same number of methods" を指すように読める（同じ段落で "This number" は手法の数の意味）。日本語版は「分母も 2,423 とすると」で明確であり、英日で食い違う。
- 修正案 (EN): "When only the 2,423 comparisons between two pairs selected by the same number of methods were scored, and the wins were divided by 2,423, the mean rose ..."

### 必須 8　layer / strata / groups の混在と "the highest layer"
- 場所: manuscript.md 第 4 節 "outside the peer-reviewed layer" "Over all eligible layers together" "by its record in the highest layer"／Methods "the main analysis does not add them across strata" "all eligible layers" "its record in the highest layer"／第 1 節 "are not added across groups"。manuscript_jp.md「最上位の層」「層をまたいで」「群をまたいで」
- 問題: (a) "layer" は第 1 節で「単一細胞入力／空間入力」の層として定義されており、第 4 節では「査読済み全文／プレプリント等／抄録のみ」という別の区分に同じ語を使う。(b) 同じ区分を strata、groups、layers の三語で呼ぶ。(c) "highest layer" の順序がどこにも定義されていない。(d) Methods の "them" は「記録」か「主張の件数」か不明。
- 修正案 (EN, Methods): "Records are grouped by publication status and by the version read: peer reviewed and read in full (main analysis); peer reviewed but read only as a preprint; preprints and other publication types; and abstracts only. We call these groups strata and rank them in this order. Preprints and published versions of the same method are separate records, and the main analysis does not add counts across strata. Two sensitivity analyses do count all eligible strata of the component claims together, once with every record (...) and once with each study represented by its record in the highest-ranked stratum (...)". 第 4 節も "stratum/strata" に統一し、"layer" は入力の種類だけに使う。第 1 節の "across groups" も "across strata"。
- 修正案 (JP): 入力の種類は「層」、刊行状況と読んだ版による区分は「区分」と呼び分け、方法に順序（査読済み全文 ＞ 査読済みだがプレプリントのみ読了 ＞ プレプリント等 ＞ 抄録のみ）を一文で書く。「各研究を、順位の最も高い区分の記録 1 件で代表させた場合」。

### 必須 9　"They made 983 claims." の主語
- 場所: manuscript.md 第 4 節 "...for 3 a preprint had been read first and every code was then checked against the published version. They made 983 claims."／manuscript_jp.md「これらは 983 件の主張をしていた」
- 問題: 直前の文の主語は 6 報と 3 報なので、"They" が 3 報（または 9 報）に読める。
- 修正案 (EN): "The 195 papers made 983 claims."　(JP):「195 報の主張は合わせて 983 件だった。」

## 任意

1. manuscript.md 第 3 節 "the four parts add up to the change of every list": 示された 4 値は 13 リストの平均なので、"in every list the four parts add up exactly to that list's change; the values given are means over the 13 lists" とすると誤読がない（日本語版も同様）。
2. 第 3 節 "pairs that the original benchmark had selected in different ways": "by different numbers of methods" のほうが具体的。日本語「選ばれ方が異なる」→「選んだ手法の数が異なる」。
3. 第 3 節 "This asks a different question from the 58-pair set above": 58 対では下がり、同数どうしの比較では上がる理由が一文では分かりにくい。"The 58-pair set drops all pairs selected by one method; here all 159 pairs stay and only the comparisons are restricted." を足す。
4. 第 3 節の "it rose from 0.64 to 0.72" "fell from 0.61 to 0.44" など: 中央値であることを段落の最初に一度 "(medians over the 13 lists before the addition)" と書くと、次の段落の平均と混ざらない。
5. 第 8 節 "so the panel keeps its code of Section 1": コードの節で "code" が「判定」の意味。"keeps its classification in Section 1" に。
6. 第 8 節 本文は図 8a の "two types: permuted" 条件に触れていない（凡例にだけある）。一文（平均値と、all-zero とほぼ同じであること）を足すか、図から外す。
7. 第 8 節 "In each of the 4 seeds the proposed model ranked first of the five neural models as released": 図 8b では MLP の最高点（約 0.88）が提案モデルの最低点（約 0.87）より上に見え、比較手法はシードで結ばれていないので、図から確かめられない。シードごとの値が補足表にあることを示すか、比較手法もシードで結ぶ。
8. 第 8 節 "0.62 and 0.88"（公開シードでの再実行）: どちらがどのモデルか、また 8 シード平均（0.70、0.81）とは別の 1 回の値であることを明記。
9. 第 8 節 左心室切片の陰性辺の数が本文にも凡例にもない（右心房は 302/45,568）。足すと二つの切片を区別しやすい。
10. 第 8 節・限界 "a check ... was started and is not complete" "were still being checked when this version was written": 投稿原稿としては未完了の作業の記述。完了後に結果で置き換えるか、"was not assessed" に。
11. 考察 "the evaluation labels were also an input of the proposed model": "also" が「前の事例と同じく」に読める。"the evaluation labels were given to the proposed model as an input" に（日本語「入力にもなっており」は自然）。"blocking this input" は本文の操作（すべて 0 で学習し直し）に合わせ "retraining without this input" に。"lowered the model's rank" は "from first to last among the five neural models of the benchmark script" とすると範囲が明確。
12. Methods "the two rule-based approximations": 第 8 節では "the authors' own approximations of CellPhoneDB and CellChat" としか呼んでいない。第 8 節で "rule-based" を一度使う。日本語「二つの近似則」は「規則による二つの近似」に。
13. Methods（事前計画の段落）"..., and the analyses of what the rise ... consists of, and the audit of the released code of GRAIL-Heart)": "and" が重複。
14. 構成: 第 7 節 "What the benchmarks reward" がまとめに読めるので、その後に第 8 節が来ると付け足しに見える。第 8 節を第 7 節の前に置くか、第 7 節冒頭の "The cases above" の範囲を明記する。要旨・結論は第 8 節に触れていない（意図どおりなら可）。
15. Figure 8 凡例: 0.5 の点線（偶然の水準）と縦の点線（区切り）の説明がない。"LV" "RA"（図の題）が凡例・略語表にない。"these values are not joined to the reruns" は意味が取りにくい（日本語は「線で結んでいない」）。"and should not be compared directly with the reruns" に。
16. Figure 8 画像: 点の重なりで 8 シード・4 シードが数えられない（a の one type は 7 点、two types: label は 7 点、b の single-task GAT は 2 点、GCN は 1〜2 点に見える）。横方向に少しずらすか半透明にする。c は "×" 3 点だけで余白が大きい。a の one type は同じシードでも線で結ばれていないので、凡例に "the single-type runs are not joined" と書く。
17. 日本語凡例「成分除去のスクリプト」: 本文の他の箇所は「アブレーション」。統一する。
18. 日本語 第 8 節「この陽性率では正解率と F1 からは何も分からず」: 「この陽性率では正解率と F1 は手法を区別できず」のほうが正確。
19. 内部名・ファイル名: 本文に内部コード名は見当たらない。ファイル名は Supplementary information の `supplementary_methods.pdf` `supplementary_tables.xlsx`（投稿規定上の記載と思われる）、リポジトリ名と URL、コミット c40f1e6・b876f4c のみ。"SP" は内部名ではなくデータ上の切片名と思われるが、説明が要る（必須 4）。manuscript.md 末尾の HTML コメント（言語モデル査読の一文）は生成物に出ないことを確認する。
