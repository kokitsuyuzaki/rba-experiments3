# scSDNE2025 — scSDNE (Jia et al., PLoS Comput Biol 2025, doi:10.1371/journal.pcbi.1013027)

- 資料: 本文PDF（journals.plos.org printable）、S1–S4 Fig（TIFF）。コード GitHub jcc457/scSDNE 9140121（database/LR.csv, tutorials/demo.ipynb, data.zip）。
- Fig. 5: GSE167297（胃癌, 5 患者, 19,865 細胞）線維芽細胞→マクロファージ。
  - 5B 固有DB（"using their respective databases"）: 固有検出 scSDNE 14, CellPhoneDB 6, iTALK 17, scTenifoldXct 23, CellChat 0。
  - 5C 統一DB（"a unified LR database"）: 検出数 35/15/35/34/26（scSDNE, CellChat, CellPhoneDB, iTALK, scTenifoldXct）。どのDBで統一したかは本文に明記なし → コードで確認する。
  - 5D 文献ROC（scSDNE AUC 0.82）。文献ラベルは非公開。
  - 5E–F は **HCC の別データ**（線維芽細胞→Mono/Macro）での scSDNE の5DB感度。5B–D と混ぜない。
- 次: data.zip / demo の中身確認、GSE167297 取得、5手法を固有DB・統一DB で再実行して 5B/5C の件数を照合。
