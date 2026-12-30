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
    ("S2", "ledger/ft_between_papers_resolved.tsv", "Papers comparing methods: eligibility, origin (search and screening, or cross-check from the component papers), publication type, version read, stratum"),
    ("S3", "ledger/ft_between_panels_resolved.tsv", "Comparison panels of eligible papers: handling of the list (after the second reading), per-method inputs, gene restriction, candidate pair list before inference, evaluation set after running, quotes, inference input, scope of material for panels without a stated list, stratum"),
    ("S4", "collation_panels.tsv", "Collated comparison panels of nine papers"),
    ("S5", "leakage_ledger.tsv", "Dependence of evaluation evidence on the inputs, per evaluation; for evaluated pairs, prior listing (D_listed), one list for all methods (D_common) and explicit addition (D_added) are separate rows"),
    ("S6", "ledger/ft_feature_papers_resolved.tsv", "Papers proposing components: eligibility, access and analysis stratum (duplicates resolved; see S24)"),
    ("S7", "ledger/ft_feature_claims_resolved.tsv", "Component claims: evidence code, kind of component, quotes, stratum (duplicates resolved; see S24)"),
    ("S8", "ablation_rates.tsv", "Rates of direct tests with bounds: main analysis (peer-reviewed, published version read in full), other strata, sensitivity analyses, codes before the recheck; by kind of component (main)"),
    ("S9", "r185_tableS2_rows.tsv", "SingleCellSignalR Table S2: rows collated against list versions"),
    ("S10", "cellcall_tableS3_reagg.tsv", "CellCall Table S3 recomputed"),
    ("S11", "liu2022_A3_des_reagg.tsv", "Liu et al. distance enrichment scores recomputed"),
    ("S12", "pilot_db_cross.tsv", "Two methods x two lists on the intestinal sample: native, shared and decomposed differences; strict decomposition only with identical input (list_a = mono)"),
    ("S13", "pilot_db_feature.tsv", "CellChat trimean gain with native and shared lists"),
    ("S14", "tx1_auc.tsv", "Testis reimplementation: AUROC per list, score, transcription-factor term, addition and evaluation set"),
    ("S15", "tx1_db_feature.tsv", "Testis reimplementation: transcription-factor term gains"),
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
    ("S34", "pilot_evalset_gaps.tsv", "Intestinal sample, predictions fixed and evaluation set varied: differences between methods and lists per evaluation set, by name and by key matching (post hoc)"),
    ("S35", "pilot_evalset_scores.tsv", "Intestinal sample: distance enrichment score of every saved run on every evaluation set"),
    ("S36", "pilot_evalset_sets.tsv", "Intestinal sample: evaluation sets, tail sizes and excluded names per tail"),
    ("S37", "pilot_evalset_excluded.tsv", "Intestinal sample: panel names that neither method can output, with all parent complexes"),
    ("S38", "pilot_evalset_matching.tsv", "Intestinal sample: pairs given to each run and panel rows matched at evaluation, by name and by key"),
    ("S39", "pilot_shared_name_mismatch.tsv", "Shared list: pairs whose CellChat displayed name differs from the gene names"),
    ("S40", "pilot_evalset_summary.tsv", "Intestinal sample: counts behind the evaluation-set analysis"),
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
