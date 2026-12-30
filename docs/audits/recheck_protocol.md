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

## Shared-list re-audit (2026-12-30, post hoc; amendment A013)

Scope: every panel of an eligible comparison paper whose `db_setting_std` is not `N_native` or `unknown`
(queue files `results/tables/ledger/recheck2/shared_queue_<n>.tsv`). For each panel, from the main text, Methods,
legends, supplement and released code, record three things separately:

1. `gene_set_restriction`: were the input genes (expression matrix) restricted to a gene set? `yes` / `no` / `not_stated`.
   Restricting genes to those in a database is NOT the same as giving the same ligand-receptor pair list.
2. `candidate_lr_pre`: the candidate ligand-receptor PAIR list each method received before inference:
   `same_all` (the materials state that the identical pair list was given to every compared method),
   `same_some_rest_own` (stated: some methods received the shared list and the others their own),
   `same_some_rest_not_stated` (shared list stated for some methods; nothing stated for the others),
   `one_side_superset` (one method received a union/superset, the other kept its own list),
   `own_all` (each its own), `not_stated`.
3. `eval_set_post`: the set of pairs on which outputs were scored after running:
   `restricted_common` (outputs restricted to a common set afterwards), `fixed_external` (a fixed external truth set),
   `per_method` (each method on its own outputs), `not_stated`, `not_applicable`.

`per_method_inputs`: `method=list` for every method in the panel, `?` where not stated.
`db_setting_strict` (decide from 1-3 only, never from the previous code or from package defaults):
`H_pre` only if `candidate_lr_pre = same_all`; `P_post` if own lists and `restricted_common`; `mixed_H_and_P`;
`partial_some_native` only if `same_some_rest_own` is actually stated; `shared_some_rest_unknown` for
`same_some_rest_not_stated`; `N_and_H_side_by_side` only if the same comparison is reported once with each method's own
list and once with the identical pair list for all methods (a union given to one side only does not qualify, unless the
materials show the union equals the other method's list); `gene_restriction_only` if only a gene restriction is stated;
`N_native`; `unknown` if the materials checked are insufficient (list what is missing).
Every row needs `evidence_location`, a verbatim `evidence_quote` (<= 60 words; verify it is a substring of the source after
whitespace normalisation), `strict_reason` (one sentence), `sources_checked` (main / supplement / code, and what could not
be retrieved) and `changed` (`same` / `changed` relative to `db_setting_std`).
Output columns, tab-separated: pmid, panel_id, methods_compared, db_setting_std, per_method_inputs, gene_set_restriction,
candidate_lr_pre, eval_set_post, db_setting_strict, strict_reason, evidence_location, evidence_quote, sources_checked,
supp_checked_now, changed.
Addendum (2026-12-30): `one_side_superset` is also allowed as `db_setting_strict` (one method received a union or
superset list, the other kept its own; the lists are not identical). It was missing from the list above and was needed
for one panel. In paper-level classes it is grouped with partial harmonisation, never with side-by-side reporting.

Addendum 2 (2026-12-30, third pass; post hoc). (1) `H_pre` and `N_and_H_side_by_side` record what the materials state.
Whether the pairs actually given to each method were identical is recorded separately in `injected_pairs_identity`
(`demonstrated` / `reported_only` / `not_confirmed`), from released code, input files or pair counts; a database converted
per method (one-to-one pairs for one tool, complexes for another) stays `H_pre` when the paper states one database for all.
(2) For side-by-side panels the source of the truth (`truth_independent_of_outputs`) and whether the scored set was fixed
across methods (`eval_set_fixed_across_methods`) are separate columns; without a script for the figure the run conditions are
`unconfirmed` and `eval_set_post` is `not_stated`. (3) Scope pass: papers that state the list in no panel and whose
supplement check was not recorded for every panel are re-read with supplement and code; `supp_read` is `yes`,
`none_exists` (also when not applicable because the journal has no supplement) or `not_retrievable`; `unknown_scope` gains the
value `no_supplement_exists`. A command line that passes no list is not a statement of the list used. (4) Versions of one
study: records are kept; within a stratum the latest version represents the study (`version_role`), strata are ordered
main > published_unverified > preprint_or_other > abstract_only > uncertain > excluded, and distinct articles on one method
(protocol, successor, extension) are separate studies.
