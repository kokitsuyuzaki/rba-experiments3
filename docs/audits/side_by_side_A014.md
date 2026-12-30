# 併記パネルの根拠点検（A014 用、2026-12-30、事後）

点検者は AI エージェントであり、独立したヒト査読者ではない。一次資料（本文、凡例、補足、公開コード）を読んだだけで、ダウンロードしたコードは実行していない。動機は推測していない。表は `results/tables/ledger/recheck3/side_by_side_evidence.tsv`（1 行 1 パネル）。既存の台帳・原稿は変更していない。

## 対象
単一細胞層で「native と共通リストの併記」とされた 4 パネル: ESICCC Fig. 11B・11C（pmid 37827697）、DcjComm Table S10（39252099）、scSDNE Fig. 5C（40333631）。

## 1. 「共通 DB を使ったと書いてある」と「注入した対が同一と示されている」の区別

| パネル | (a) 共通 DB の記載 | (b) 注入対の同一性 | 根拠 |
|---|---|---|---|
| ESICCC Fig. 11B | あり（Results、図は 13 DB × 3 手法） | not_confirmed | Fig. 11 のスクリプト・入力・対数なし。CCCbank の引数（extension, keep_complexes）不明 |
| ESICCC Fig. 11C | あり（"equipped with the same database"、図に Default 列） | not_confirmed | 同上。公開パッケージは同じ DB を手法ごとに別の関数で変換する |
| DcjComm Table S10 | あり（"instead of their default databases"） | reported_only | 比較手法を動かすスクリプトなし。表は検出数のみ |
| scSDNE Fig. 5C | あり（"a common LRdb"） | reported_only | 比較手法のスクリプト・入力なし。共通 DB の名称なし |

confirmed は 0 件。4 パネルとも、併記の判定は「論文の記載」に基づくもので、実行条件は未確認（run_conditions = unconfirmed）。

ESICCC の補足:
- GitHub の clone（b6f40b2）にも、雑誌の Supplemental_Source_Code_ESICCC.zip / CCCbank.zip にも Fig. 11 専用のスクリプトはない（ファイル一覧と "CCCbank / Fig 11 / ChangeDB / extension" の検索で 0 件）。zip 内の Step1・3・5 と CCCbank の `R/CCCbank.R`・`R/ChangeDBFunction.R`・`R/DBFormat.R` は clone と同一（改行正規化後）。
- CCCbank のコードが示すのは「できること」であり、Fig. 11 で何をしたかではない。`R/CCCbank.R:44` の既定は extension=FALSE、keep_complexes=TRUE。`:104-118` で手法ごとに変換関数が分かれる。複合体を扱わない手法（iTALK、NicheNet など）では複合体をサブユニット対に分解するか除外する（`R/DBFormat.R:1-15`、`R/ChangeDBFunction.R:511-518`）。CellPhoneDB は複合体を含まないリストのとき extension を TRUE に強制する（`:185-189`）。RNAMagnet は記号を str_to_title で変換する（`:139-142`）。
- 同梱の CellChatDB.rds と CellPhoneDBLR.rds は "&" を含む（複合体あり）。したがって、このパッケージで Fig. 11C を作ったのなら、DB 名は同じでも各手法に届く対の文字どおりの集合は同一でない。ただし使用した版と引数は記載がなく、ここは未確認のままとする（contradicted とはしていない）。
- 前回の再読（recheck2）は「Supplementary_Material.pdf と Supplemental_Source_Code の zip は未取得」と記録したが、どちらも `/data/rba3/raw/literature/ft/collation/ESICCC2023/supp/` にあり、今回読んだ。

scSDNE の補足: 本文は "we utilized a unified LR database as a benchmark" と書くが、リストを推論前に与えたのか、出力を後から照合したのかは明記されていない。

## 2. 正解の出所と、採点対象が固定かどうか

- **ESICCC**: 正解ラベルの出所は外部データ（FANTOM5 CAGE、選別免疫細胞の proteomics）で、手法の出力から独立している。DLRC は空間データ上の相互情報量でラベルはない。
- 一方、採点対象は固定されていない。`Step5_BenchBasedCAGEProteomic/ScriptForCAGE.R` は手法ごとの result.rds を読み（43–51 行）、その行にだけ ligand_ct / receptor_ct を付け（59–85 行）、CAGE の遺伝子一覧にない行を落とし（87–88 行）、label を付け（90–92 行）、sender–receiver ごとに AUPRC を計算する（94–101 行）。`ScriptForProteomics.R` も同じ構造（75–82、90–123、125–132 行）。DLRC も手法ごとの結果を読む（`Step3_MIForLRBench/Step1_ScriptForCalMI.R:52-63`）。
- これらは主ベンチマーク（各手法の既定 DB）のスクリプトである。Fig. 11 を同じスクリプトで計算したかは書かれていない。Fig. 11 の尺度化の母集団も不明。
- **S3 の現状**: Fig11B・Fig11C とも `eval_set_post = fixed_external`。台帳にある語彙は `per_method`(90)、`fixed_external`(70)、`restricted_common`(32)、`not_applicable`(19)、`not_stated`(6)、空欄(316)。
- **判定**: `fixed_external` は公開コードと合わない。どの資料にも「固定の評価集合」の記載はない。正しい値は `per_method`（公開された評価コードに基づく）。パネル固有の根拠を要件とするなら `not_stated`。いずれにしても `fixed_external` ではない。
- **DcjComm Table S10 / scSDNE Fig. 5C**: 正解なし（検出数、経路数、重なり）。採点対象は各手法の出力そのもの。S3 の `per_method` は妥当。

## 3. 原稿・collation_notes・S3 の不一致（ESICCC）

1. 評価集合。
   - S3（Fig11B、Fig11C）: `eval_set_post = fixed_external`。
   - collation_notes: 「Step5 のコード上、CAGE と proteomics のラベルは各手法が予測した LR 行にだけ付与され、AUPRC は sender–receiver ごとに計算される。したがって DB が変わると評価母集団も変わる。」
   - manuscript.md: "the released evaluation code attaches the accuracy labels only to the pairs each method predicted, so changing the list also changes the set of pairs being scored [@esiccc2023]."
   - S3 だけが逆の値になっている。
2. コードと図の対応。
   - manuscript.md: "In a framework that compared 13 lists by pairing each with three methods, the released evaluation code attaches …" は、公開コードがその比較（Fig. 11B）の評価コードであるように読める。
   - collation_notes: 「Fig. 11 でこの値をどう再計算したか（データ、尺度化の母集団）は**記載なし**」「Fig. 11B–C のスクリプトと数値表はない」。
   - 原稿の文は、主ベンチマークのコードからの推論であることを書いていない。
3. 取得資料の記録。
   - S3 `strict_sources_checked`: "Not retrieved: Supplementary_Material.pdf and the Supplemental_Source_Code zips"。
   - collation_notes: 「完全に取得: … ESICCC（2回目の起動で取得）」。ファイルは実在する。
4. 実行条件の断定。
   - S3 Fig11B `notes`: "Each method run with default (native) and with swapped DBs before inference."
   - 同じ行の `strict_sources_checked`: "the value of the CCCbank 'extension' argument (replace vs. append to default) used for Fig. 11 is not stated."
   - 置換か追加かが不明なので、notes の断定は根拠より強い。
5. 正解の欄。
   - S3 `ground_truth_source`: "overall accuracy (DLRC + CAGE + proteomics composite)"（指標名であり出所ではない）。
   - 原稿は "accuracy labels" とだけ書く。ラベルがあるのは CAGE と proteomics の 2 成分で、DLRC にはラベルがない。
6. 一致している点: Fig. 11B が 13 × 3 の格子であること、順位が手法内の相対値であること、collation_notes の順位読取（CellChat × CellChatDB が 11 位、CytoTalkDB が 1 位、RNAMagnet × RNAMagnetDB が 4 位）は、図の画像を今回読んだ結果と合う。

## 推奨する変更（実施は未了）

- S3 Fig11B・Fig11C: `eval_set_post` を `fixed_external` → `per_method` に。`strict_sources_checked` を今回の資料に更新。Fig11B の `notes` から "before inference" の断定を外し、「Fig. 11 の実行条件は未確認」と書く。`ground_truth_source` を出所（FANTOM5 CAGE、proteomics、空間データ）に。
- `eval_set_post` は集計スクリプトの件数には使われていない（出力列のみ）。値を直すと `manuscript/tables/table_S3.tsv` と `results/tables/between_reaudit_changes.tsv` が変わる。
- 4 パネルとも `db_setting_std = N_and_H_side_by_side` は「記載に基づく」符号として維持し、注入対の同一性（not_confirmed / reported_only）を別列で持つ。`candidate_lr_pre = same_all` を DB 名の記載だけで認めるかは、主担当の判断を要する。
- 原稿: 「4 パネル・3 報が併記」の箇所に、併記は論文の記載によるもので、注入した対の同一性を公開資料で確認できたパネルはないことを加える。ESICCC の文は、評価コードが主ベンチマークのものであり、13 リスト × 3 手法の比較そのもののスクリプトは公開されていないことが分かる書き方にする。
- 範囲外だが同じ値を持つ行: 空間層の 41952215 の併記 5 パネルも `eval_set_post = fixed_external`。今回は読んでいない。

## 読めなかったもの
- ESICCC: Fig. 11 のスクリプト、数値表、実行時の引数、手法別結果ファイル、CAGE / proteomics の入力。
- DcjComm: Additional file 1（Fig. S14/S17、Supplementary Notes）。
- scSDNE: S1–S4 Fig、data.zip の実体、文献ラベル。
