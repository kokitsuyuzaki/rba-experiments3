"""Copy the analysis outputs used as Supplementary Tables to manuscript/tables/table_S*.tsv and write
manuscript/supplementary_tables.xlsx (Index sheet + one sheet per table). The TSVs are byte-for-byte copies.

    /data/conda/envs/rba3-py/bin/python -I scripts/manuscript/build_supplementary_tables.py
"""
import shutil
from pathlib import Path
import pandas as pd
from openpyxl.styles import Alignment, Font
from openpyxl.utils import get_column_letter
R = Path(__file__).resolve().parents[2]; T = R / "results/tables"; M = R / "manuscript/tables"; M.mkdir(parents=True, exist_ok=True)
TABLES = [
    ("S1", "main_audit_table.tsv", "Lead cases: claim, comparison, handling of the list, dependence of evidence, provenance, finding"),
    ("S2", "ledger/ft_between_papers_resolved.tsv", "Papers comparing methods: eligibility, origin (search and screening, or cross-check from the component papers), publication type, version read, stratum; supplement check at the first reading and after the later passes in separate columns; study and version role"),
    ("S3", "ledger/ft_between_panels_resolved.tsv", "Comparison panels of eligible papers: handling of the list (after the second reading and the third pass on supplements and code; side-by-side panels with reported vs demonstrated sharing), per-method inputs, gene restriction, candidate pair list before inference, evaluation set after running, quotes, inference input, scope of material for panels without a stated list, stratum"),
    ("S4", "collation_panels.tsv", "Collated comparison panels of nine papers"),
    ("S5", "leakage_ledger.tsv", "Dependence of evaluation evidence on the inputs, per evaluation; for evaluated pairs, prior listing (D_listed), one list for all methods (D_common) and explicit addition (D_added) are separate rows"),
    ("S6", "ledger/ft_feature_papers_resolved.tsv", "Papers proposing components: eligibility, access and analysis stratum (duplicates resolved; see S24)"),
    ("S7", "ledger/ft_feature_claims_resolved.tsv", "Component claims: evidence code, kind of component, quotes, stratum (duplicates resolved; see S24)"),
    ("S8", "ablation_rates.tsv", "Rates of direct tests with bounds: main analysis (peer-reviewed, published version read in full), other strata, sensitivity analyses, codes before the recheck; by kind of component (main)"),
    ("S9", "r185_tableS2_rows.tsv", "SingleCellSignalR Table S2: rows collated against list versions"),
    ("S10", "cellcall_tableS3_reagg.tsv", "CellCall Table S3 recomputed"),
    ("S11", "liu2022_A3_des_reagg.tsv", "Liu et al. distance enrichment scores recomputed"),
    ("S12", "pilot_db_cross.tsv", "Two methods x two lists on the intestinal sample: native, shared and decomposed differences; strict decomposition only with identical input (list_a = mono)"),
    ("S13", "pilot_db_feature.tsv", "CellChat trimean gain with native and shared lists (matched by displayed name; the same under independent keys in S65)"),
    ("S14", "tx1_auc.tsv", "Testis reimplementation as first run (matching by name, pairs added as written, first handling of pairs without output): AUROC per list, score, transcription-factor term, addition and evaluation set; superseded by S41-S43 and kept for traceability"),
    ("S15", "tx1_db_feature.tsv", "Testis reimplementation as first run: transcription-factor term gains; superseded by S42"),
    ("S16", "sp1_spatial.tsv", "Proximity experiment"),
    ("S17", "mx1_multimer.tsv", "Multimer experiment"),
    ("S18", "mx1_matched_control.tsv", "Multimer experiment: random-thinning control"),
    ("S19", "cx1_concordance.tsv", "Cytokine experiment, main analysis"),
    ("S20", "cx1_concordance_S1.tsv", "Cytokine experiment, sensitivity analysis with at least 50 cells (post hoc)"),
    ("S21", "cx1_concordance_S2.tsv", "Cytokine experiment, generic response removed (post hoc)"),
    ("S22", "sx1_sctensor_eval.tsv", "scTensor simulation rerun, reimplemented evaluation (unrounded AUCPR); only scheme a_original is interpreted"),
    ("S23", "between_counts.tsv", "Papers comparing methods: panel and paper counts by stratum, inference-input layer and origin"),
    ("S24", "ledger/ft_feature_resolution.tsv", "Papers proposing components coded in two batches: claim-by-claim resolution"),
    ("S25", "ablation_d2_flag.tsv", "Direct claims also tested in a factorial design (secondary flag): what the component was crossed with, with quotes"),
    ("S26", "sx1_origeval_aucpr.tsv", "scTensor simulation rerun evaluated with the original evaluation code: AUCPR per true pattern (rounded to 2 decimals), the unit of the original Fig. 3a"),
    ("S27", "ablation_recheck_changes.tsv", "Component claims recoded, or left unchanged for lack of verification, after rereading the direct tests (post hoc)"),
    ("S28", "ledger/recheck/d1_recheck.tsv", "Recheck of direct tests against the original papers: decisions and quotes (post hoc)"),
    ("S29", "ledger/recheck/version_check.tsv", "Published versions checked for records first read as preprints; records read as author manuscripts or abstracts (post hoc)"),
    ("S30", "pilot_input_keys.tsv", "Intestinal sample: ligand-receptor keys actually given to the two methods, per list"),
    ("S31", "pilot_panel_definitions.tsv", "Intestinal sample: sizes of the lists and definitions of the evaluation panels"),
    ("S32", "between_reaudit_changes.tsv", "Comparison panels recoded at the second reading of the shared-list codes (post hoc)"),
    ("S33", "ledger/recheck2/leakage_routeD_audit.tsv", "Literature benchmark of three papers: prior listing, common list, explicit addition, reuse for training and label identity, with quotes (post hoc)"),
    ("S34", "pilot_evalset_gaps.tsv", "Reproduction history, superseded by S49 (keys taken from one map shared by both sides). Intestinal sample, predictions fixed and evaluation set varied: differences between methods and lists per evaluation set, by name and by key matching (post hoc)"),
    ("S35", "pilot_evalset_scores.tsv", "Reproduction history, superseded by the key columns of S49. Intestinal sample: distance enrichment score of every saved run on every evaluation set"),
    ("S36", "pilot_evalset_sets.tsv", "Reproduction history, superseded by S50. Intestinal sample: evaluation sets, tail sizes and excluded names per tail"),
    ("S37", "pilot_evalset_excluded.tsv", "Reproduction history, superseded by S52 (parents traced by displayed name here, by genes there). Intestinal sample: panel names that neither method can output, with all parent complexes"),
    ("S38", "pilot_evalset_matching.tsv", "Reproduction history, superseded by S53. Intestinal sample: pairs given to each run and panel rows matched at evaluation, by name and by key"),
    ("S39", "pilot_shared_name_mismatch.tsv", "Shared list: pairs whose CellChat displayed name differs from the gene names"),
    ("S40", "pilot_evalset_summary.tsv", "Intestinal sample: counts behind the evaluation-set analysis"),
    ("S41", "tx1_auc_primary.tsv", "Testis reimplementation, corrected conditions (matching by composition key, pairs added in the method's notation, pairs without a score tied at one floor on the fixed sets, released-code handling on the released-code set): AUROC per list with the numbers of scored and unscored pairs and the ceiling (post hoc)"),
    ("S42", "tx1_db_feature_primary.tsv", "Testis reimplementation, corrected conditions: change from the transcription-factor term, within each list first, then median and range over 13 lists; the 10 common pairs separately"),
    ("S43", "tx1_steps.tsv", "Testis reimplementation: effect of each correction step on the AUROC without the term and on the change from the term"),
    ("S44", "tx1_rescore_summary.tsv", "Testis reimplementation: every named condition (addition x matching x handling of missing pairs x evaluation set), 13 lists and the common list separately; orig_code is the first implementation, released_code the handling of the released code, floor_tied the corrected handling"),
    ("S45", "tx1_ceiling_check.tsv", "Testis reimplementation, pairs not added, 159 labelled pairs: scored supported and unsupported pairs, ceiling of the AUROC, and values under the tied floor (auc) and under the first implementation (auc_orig_code)"),
    ("S46", "tx1_wnt_pairs.tsv", "Testis reimplementation: the four labelled pairs with a receptor complex, per run: form in the list given, output rows, raw scores and reason for absence"),
    ("S47", "tx1_resource_coverage_key.tsv", "Coverage of the 159 labelled pairs by each list: exact name, same composition (key; used for all main results), and containment in each direction in separate columns (a list entry is part of the labelled pair; the labelled pair is part of a list entry)"),
    ("S48", "tx1_coverage_correlation.tsv", "Testis reimplementation: Spearman coefficients of Fig. 7a-b as first run and under the corrected conditions"),
    ("S49", "pilot_keys_gaps.tsv", "Intestinal sample: differences between methods and lists on every evaluation set, matched by displayed name and by independent keys (post hoc)"),
    ("S50", "pilot_keys_sets.tsv", "Intestinal sample: evaluation sets under exclusion by name and by gene composition, tail sizes"),
    ("S51", "pilot_keys_name_vs_composition.tsv", "Intestinal sample: panel names that CellChat also displays with another gene composition"),
    ("S52", "pilot_keys_excluded.tsv", "Intestinal sample: rows excluded by name or by composition, with parent complexes traced by genes"),
    ("S53", "pilot_keys_matching.tsv", "Intestinal sample: panel rows matched per run by name and by independent key"),
    ("S54", "pilot_keys_summary.tsv", "Intestinal sample: counts behind the key analysis, including the duplicate rule of the shared list"),
    ("S55", "between_scope_recheck_changes.tsv", "Comparison panels recoded in the third pass from supplements and released code (post hoc)"),
    ("S56", "ledger/recheck3/side_by_side_evidence.tsv", "Side-by-side panels of three papers: sharing reported vs identity of the injected pairs demonstrated; source of truth vs fixed evaluation set"),
    ("S57", "ledger/recheck3/version_groups.tsv", "Records that are versions of one study, and distinct articles on one method (not merged)"),
    ("S58", "ledger/recheck3/version_claim_concordance.tsv", "Two preprint versions of one study: matched claims and panels with the codes of each record"),
    ("S59", "ledger/recheck3/label_listing_by_definition.tsv", "The 159 labelled pairs in the lists of two papers under exact, key and subunit-containment definitions (containment here: the labelled pair is part of a list entry)"),
    ("S60", "tx1_output_join.tsv", "Testis reimplementation: outputs before and after the addition joined by direction and composition, per list; scores after the addition restricted to a list's own pairs against the AUROC before the addition (post hoc)"),
    ("S61", "tx1_absent_pairs.tsv", "Testis reimplementation: the 159 labelled pairs with the original methods that selected each, expressing fractions in sender and receiver cells, output after the addition, and the stage at which a pair drops out"),
    ("S62", "tx1_evalset_posthoc.tsv", "Testis reimplementation, outputs fixed and scored pairs varied: counts, median AUROC before and after the addition, lists rising and falling, AUROC of the output indicator (post hoc; sets are not independent)"),
    ("S63", "tx1_evalset_posthoc_lists.tsv", "Testis reimplementation, outputs fixed and scored pairs varied: values per list"),
    ("S64", "tx1_evalset_overlap.tsv", "Testis reimplementation: the 101 pairs with a transcription-factor path and the 101 pairs selected by one method only are different sets"),
    ("S65", "pilot_keys_trimean.tsv", "Intestinal sample: CellChat trimean against mean with its own and the shared list on every evaluation set, matched by displayed name and by independent keys (post hoc)"),
    ("S66", "tx1_coverage_correlation_containment.tsv", "Testis reimplementation: coverage of the labelled pairs against AUROC with coverage counted by same composition and by containment in each direction"),
    ("S67", "recheck4_before_after.tsv", "Values before and after this check, with the kind of each value (reproduction of an original analysis, reimplementation, post hoc analysis)"),
    ("S68", "grail_code_evidence.tsv", "GRAIL-Heart, released code at one commit: route from the evaluation label to the model input, with file, line and quoted code"),
    ("S69", "grail_minimal_check.tsv", "GRAIL-Heart: input and target just before the forward call on a small graph with both classes; diagnostic control (not a model performance)"),
    ("S70", "grail_reported_vs_released.tsv", "GRAIL-Heart: values reported in the article against the released result files"),
    ("S71", "grail_run_identification.tsv", "GRAIL-Heart: what is and is not consistent between the published values, the released files and the reruns (the origin of the published values is not identified)"),
    ("S72", "grail_ablation_arms.tsv", "GRAIL-Heart, ablation script rerun: evaluation labels fixed, edge-type input varied at training or at inference only, per seed"),
    ("S73", "grail_benchmark_arms.tsv", "GRAIL-Heart, benchmark script rerun: the proposed model with the edge-type input as released, blocked from training, or changed at inference only, per seed"),
    ("S74", "grail_benchmark_rerun_all_methods.tsv", "GRAIL-Heart, benchmark script rerun: all methods per seed and input condition"),
    ("S75", "grail_saved_weights_arms.tsv", "GRAIL-Heart, public checkpoint: inference-only changes of the edge-type input, per section"),
    ("S76", "grail_gene_order.tsv", "GRAIL-Heart benchmark script: gene names of the first section against the columns of each section"),
    ("S77", "grail_baseline_rescoring.tsv", "GRAIL-Heart benchmark script: the two rule-based comparators scored with the first section's gene names (as released) and with the test section's own"),
    ("S78", "grail_graphs.tsv", "GRAIL-Heart: graphs built from the six sections (spots, edges, positive rate)"),
    ("S79", "ledger/recheck4/code_audit_overrides.tsv", "Ledger fields corrected after the code audit, with the scope of the evidence"),
    ("S80", "tx1_k_only.tsv", "Testis reimplementation: labelled pairs by the number of original methods that selected them, and the AUROC of that number alone (diagnostic of the evaluation set, post hoc)"),
    ("S81", "tx1_pairwise_groups.tsv", "Testis reimplementation: change of the AUROC after the addition split into four groups of rank comparisons, mean of 13 lists and per list (post hoc)"),
    ("S82", "tx1_pairwise_cells.tsv", "Testis reimplementation: the same split per list and per number of original methods on each side"),
    ("S83", "tx1_pairwise_same_k.tsv", "Testis reimplementation: comparisons between pairs selected by the same number of original methods only"),
    ("S84", "grail2_all_positive_reference.tsv", "GRAIL-Heart: metrics of a reference that calls every edge positive, per rebuilt section, next to the released final-model test file"),
    ("S85", "ledger/recheck4/code_audit_overrides_history.tsv", "Ledger corrections of the code audit: entries of the fourth check that were reworded or added in the fifth, with the reason"),
]
rows = []
for tid, f, desc in TABLES:
    src = T / f; dst = M / f"table_{tid}.tsv"; shutil.copyfile(src, dst)
    n = sum(1 for _ in open(src)) - 1; rows.append(dict(table=tid, title=desc, rows=n, source=f"results/tables/{f}"))
idx = pd.DataFrame(rows); idx.to_csv(M / "supplementary_tables_index.tsv", sep="\t", index=False)
out = R / "manuscript/supplementary_tables.xlsx"
with pd.ExcelWriter(out, engine="openpyxl") as xw:
    idx.to_excel(xw, sheet_name="Index", index=False)
    for tid, f, _ in TABLES:
        pd.read_csv(M / f"table_{tid}.tsv", sep="\t", dtype=str, keep_default_na=False).to_excel(xw, sheet_name=f"Table {tid}", index=False)
    for ws in xw.book.worksheets:
        for c in ws[1]: c.font = Font(bold=True)
        for i, col in enumerate(ws.columns, 1):
            w = max(len(str(c.value or "")) for c in list(col)[:200]); ws.column_dimensions[get_column_letter(i)].width = min(max(8, w + 2), 60)
            for c in col: c.alignment = Alignment(wrap_text=True, vertical="top")
print(out, len(TABLES), "tables")
