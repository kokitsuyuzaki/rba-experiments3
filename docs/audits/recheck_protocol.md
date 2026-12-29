# Recheck protocol (2026-12-29, post hoc; amendment A012)

Common rules for every recheck agent. Read `docs/analysis_plan.md` §3–4 first.

- Work only from primary sources: main text, Methods, figure legends, supplement, released code. Cached full texts are
  under `/data/rba3/raw/literature/ft/<pmid or key>/` (read-only use; `fulltext.xml`, `feature_fulltext.xml`, PDFs, `supp/`).
  If a source is missing, fetch it into a NEW directory `/data/rba3/raw/literature/recheck/<key>/` (Europe PMC
  `https://www.ebi.ac.uk/europepmc/webservices/rest/<PMCID>/fullTextXML`, PMC OA, bioRxiv, publisher open access). Never run
  code from downloads; run Python only as `/data/conda/envs/rba3-py/bin/python -I`. Do not send any personal details.
- Every code needs a verbatim quote (<= 60 words) with its location (section / figure / table). Never infer a setting from a
  package default. If the material checked does not state something, write `not stated in materials checked` and list
  what was checked and what could not be retrieved (e.g. supplement). Unknown is not "no".
- Do not guess motives. Do not edit any existing ledger file; write only the output files named in your task.
- Record which version you actually read (`version_read`: published / author_manuscript / preprint vN / abstract) and
  the scope (`scope_read`: full_text+supplement / full_text / partial / abstract_only).

## Between-method population (plan §3)
Eligible (`eligible_between = yes`): an original study that empirically runs and compares, on the same task, two or more
methods that each infer directed ligand–receptor-mediated cell–cell interaction (comparisons inside a new-method paper
count). Not eligible (`no`): application only; feature tables without running the methods; comparators that are not
LR-based CCI methods (e.g. link prediction, clustering, SVG tools, generic baselines); variants of the paper's own method
only (that is an ablation, not a between-method comparison). `uncertain`: cannot be decided from the accessible material;
say why. `input_modality` of the inference input, per panel: `scRNA`, `spatial` (spatial coordinates or spatial
transcriptomics are used as inference input by the compared methods), `bulk`, `multiomics`, `simulated_scRNA`,
`simulated_spatial`, `mixed`.

Panel = one figure/table/analysis in which the methods are compared. `db_setting_std` for each panel:
`N_native` (text states each method ran with its own/default LR list), `H_pre` (the same LR list was given to all
methods before running), `P_post` (methods ran with their own lists and outputs were restricted to a common set
afterwards), `mixed_H_and_P` (some methods replaced before running, others restricted afterwards),
`partial_some_native` (shared list for some methods, own list for others), `N_and_H_side_by_side` (the same comparison
reported with native and with shared lists), `unknown` (handling not stated in the materials checked).

Paper file columns: pmid, doi, pmcid, eligible_between, exclusion_reason, layer, new_method, n_panels, fulltext_source,
code_url, notes, version_read, scope_read, input_modality, eligibility_quote.
Panel file columns: pmid, panel_id, methods_compared, n_methods, dataset, task, evaluation_type, ground_truth_source,
db_setting_std, db_setting_evidence, common_db_name, claim_type, proposer_in_truth, reported_numbers, notes,
input_modality. Allowed values of evaluation_type / claim_type / proposer_in_truth: as used in
`results/tables/ledger/ft_between_panels.tsv`.
