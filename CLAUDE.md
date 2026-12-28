# CLAUDE.md — RBA3/4: CCI推定の後ろ向きベンチマーク監査

セッション開始・圧縮後は 本ファイル → `docs/progress.md` → `docs/analysis_plan.md` → `docs/amendments.md` → `docs/blockers.md` の順に読む。
指示書原本は `seed/rba-experiments3_CCI_Integrated_ClaudeCode.md`（§1–12）。

## 原則
- 原著の主張・比較パネル・評価課題から出発する。全手法の新ランキングは目的外。
- 報告値（reported）/ 図読取（digitized）/ 再集計（reaggregated）/ 再実行（rerun）/ 再実装（reimplemented）を `provenance` で区別。実装は native/patched/common。
- 原著比較判定（D1/D2/P/N/U/X）と DB条件（R/N/P/H/X/T/L）は別列。英字1文字で結合しない。
- 不明はゼロにしない。算出不能 ≠ 効果ゼロ。架空の結果で補わない。動機を推測しない。scTensor・TFActProfiler にも同じ規則。
- RBA1/2 の分析、scTensor/eCCI 本体開発は対象外。他リポジトリは読み取り専用。

## 実装・保存
- 環境: `envs/*.yml` を `scripts/conda_create.sh` で作成（`/data/rba/locks/conda.lock` で逐次）。Python `rba3-py`、R `rba3-r`。既存 rba-* 環境は触らない。
- データ: `RBA3_DATA_ROOT=/data/rba3`（src/ raw/ processed/ runs/<run_id>/ logs/）。原著コードは src/ に読み取り専用 clone、runs/ にコピーして実行。
- パッチ: `patches/<paper_id>/`、分類 env / compute / intervention。
- 表: `results/tables/*.tsv`（辞書 `docs/data_dictionary.md`）、図 `results/figures/`（PDF+PNG）、図元データ `results/plot_data/`。
- 生データ・制限資料・PDF・未公開原稿はコミットしない。push は明示許可がある場合のみ。force push 禁止。
- 言語: 進捗・監査は日本語、README・図表・論文は英語。

## 再開
1. `docs/progress.md` の「次の作業」。完了run は `/data/rba3/runs/<run_id>/DONE` と `results/tables/runs.tsv`。
2. テスト: `/data/conda/envs/rba3-py/bin/python -m pytest -q tests/`
3. 台帳検算: `python3 scripts/seed_check.py seed/rba-experiments3_CCI_Integrated_ClaudeCode.md`（→ `21 194 433`）

## 論文執筆
- 執筆・改稿・点検は `docs/writing/writing_guidelines_ja.md`（ユーザー提供; 末尾の摂動予測の適用例は本研究に持ち込まない）に従う。
- 形式は ../rba-experiments の Genome Biology 原稿をそのまま踏襲（`docs/writing/manuscript_format.md`）: manuscript.md を原本に docx と PDF を生成、図は本文に埋め込み、補足は Additional file 1–3（Supplementary Methods PDF / Figures PDF / Tables XLSX）。
- 本文・図表に内部コード名（TX1, SX1, CX1, MX1, SP1, R185 等）、ファイル名、パス、関数名を書かない。
