# 原稿の形式（../rba-experiments の Genome Biology 原稿を踏襲）

参照元（読み取り専用）: /home/ubuntu/rba-experiments/manuscript/, scripts/phase7/build_manuscript.sh, build_supplementary_tables_xlsx.py, scripts/phase6/make_figures.py

## ファイル構成（manuscript/）
- manuscript.md（唯一の原本; pandoc markdown, 引用は [@key]）→ manuscript.docx と manuscript.pdf を生成（手で編集しない）
- figure_legends.md（"## Figure N" ごとのキャプション; 本文の `<!-- FIGURE N -->` に図とキャプションを差し込む）
- references.bib, csl/springer-vancouver-brackets.csl（genome-biology.csl は依存スタイルなので親を直接渡す）
- supplementary_methods.md/.pdf（S1, S2... 節; 独自の参考文献リスト）, supplementary_figure_legends.md, supplementary_figures.pdf, supplementary_tables.xlsx（Index シート + 表ごとのシート; 原本は manuscript/tables/table_S*.tsv と supplementary_tables_index.tsv）
- tables/figure_source_data/fig<N>_<panel>.tsv
- 日本語版 manuscript_jp.md/.pdf, figure_legends_jp.md
- figures/fig<N>.{pdf,png,svg}: 幅 180 mm 固定, PNG 600 dpi, Okabe-Ito 配色 + ハッチ・マーカー

## ビルド
- pandoc（rba-doc 相当の環境; 本リポジトリでは rba3-doc）: --from=markdown+tex_math_dollars+pipe_tables+raw_tex --citeproc --csl=springer-vancouver-brackets --metadata=link-citations:true
- docx: --toc --toc-depth=2。PDF: --pdf-engine=typst, preamble（figure を breakable、表の inset 5pt、セル内 justify なし、caption 0.9em、inline code に改行機会）, margin 22mm, fontsize 10pt
- 参考文献は末尾に "# References" + ::: {#refs}

## 本文の構成（Genome Biology Research）
題名 → 著者・所属・ORCID・Corresponding author → Abstract（Background / Results / Conclusions, 250 語以内）→ Keywords → Background → Results（番号付き小見出し）→ Discussion（小節, Limitations を含む）→ Conclusions → Methods → Supplementary information（Additional file 1–3）→ Abbreviations → Declarations（Ethics, Consent, Availability of data and materials, Competing interests, Funding, Authors' contributions, Acknowledgements, Use of generative AI）
- 著者・所属・資金・謝辞・AI 利用の記載は参照元の文言を下敷きにし、本研究に合わない箇所はユーザーに確認する（推測で埋めない）。
