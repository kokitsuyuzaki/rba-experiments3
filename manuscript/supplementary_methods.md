# Supplementary Methods

*A retrospective benchmark audit of cell–cell interaction inference from single-cell transcriptomics*

All analysis code, the pre-specified analysis plan, per-case audit reports and numerical outputs are in the
repository `kokitsuyuzaki/rba-experiments3`. File paths below are repository-relative.

---

## S1. Analysis plan and its dated additions

The populations, coding rules, quantities and decision margins were fixed on 2026-12-27 before any result
was computed (`docs/analysis_plan.md`, `config/primary.yaml`). The plan was not deposited with an external
pre-registration service. Every later addition is recorded in `docs/amendments.md` with the results that had
been seen when it was made.

| Addition | Content | Results seen when fixed |
|---|---|---|
| Testis reimplementation | Transcription-factor term on/off × 13 lists × addition of evaluated pairs × evaluation set | none |
| Multimer experiment | All-subunit versus any-subunit rule on the intestinal sample, with a random-thinning control | none |
| Cytokine experiment | Receptor expression versus held-out cytokine response | data not yet opened |
| Proximity experiment | Ligand–receptor expression versus distance on one spatial section | none |
| Cytokine sensitivity analyses | Cell-count floor; removal of the response common to all cytokines | **main result seen (post hoc)** |
| scTensor simulation rerun | Released simulation code run unchanged; permutation-based comparators dropped for computing time | none |
| scTensor evaluation | Limited to whether the original evaluation reproduces | partial results |
| Recount and clarification (2026-12-29) | Duplicated papers resolved claim by claim; main analyses limited to peer-reviewed full texts as in the plan; scTensor values summarised in the unit of the original figure and checked with the original evaluation code; strict two-method decomposition with identical input; fixed evaluation sets added to Fig. 7 | **all results seen (post hoc)**; no eligibility or evaluation rule was changed to fit the results |

For the scTensor rerun, alternative evaluations (one-to-one matching of patterns, and choosing patterns
without the truth) were specified and partly computed, then withdrawn. scTensor returns several patterns,
whereas the comparators return one score per interaction, so the two kinds of output cannot be compared
under identical conditions. The original evaluation, which matches each true pattern to its closest scTensor
pattern and discloses this, measures whether a pattern resembling the truth can be produced. The withdrawn
values remain in the results table as a record and are not interpreted.

## S2. Search, screening and AI-assisted coding

PubMed and Europe PMC searches of titles and abstracts gave 6,580 hits and 3,806 unique records. A
rule-based prioritisation selected 1,471 for title and abstract screening; the remaining 2,335 were not read.
Full texts were sought for 105 papers comparing methods; 92 were read in full and 13 only as abstracts. Of the 78
eligible papers (401 comparison panels), 63 were peer reviewed and read in full (342 panels; main analysis), 14 were
preprints (57 panels) and one was available only as an abstract (2 panels). For papers proposing components, 341
coding rows covered 336 papers, because four papers (SoptSC, CiteFuse, SpiderNet and CAGNet) had been coded in two
batches and one (MultiSP) had a second, claim-free row under its seed identifier, which was dropped. The bioRxiv
versions of two methods (dominoSignal, SpaceBF) had been coded as peer reviewed and were corrected to preprints from
their DOIs; their published versions are separate records. Their claims were matched one by one (`results/tables/ledger/ft_feature_resolution.tsv`, Additional file 2):
identical claims were kept once, claims found in only one batch were kept, and where the codes differed the coding
made with the more complete source was kept (SpiderNet: main text with supplement rather than main text alone).
CAGNet had been coded once as eligible and once as uncertain; its full text defines an interaction as a link
between neighbouring spots in a spatial graph, with no ligand–receptor or communication signal, which the plan
assigns to the proximity and structure layer, so it was kept as uncertain. An earlier tally had counted its 11
claims both as eligible and as uncertain. Of the 276 eligible papers, 199 were peer reviewed and read in full
(1,008 claims; main analysis), 57 were preprints or other publication types (311 claims) and 20 were available only
as abstracts or not at all (59 claims, all undeterminable). Counts by stratum are in Additional file 2.

Screening, full-text coding and the collation of nine comparison panels were carried out by AI agents
instructed to quote the source for every code and never to infer a setting from package defaults. The author
spot-checked the outputs against manual audits of the lead cases. This is not independent double coding by
human reviewers, and no agreement statistics between human coders are reported. Papers whose eligibility was
uncertain are reported separately and are not pooled with the eligible papers.

## S3. Coding definitions

**Handling of the ligand–receptor list (per comparison panel).** Native lists; a shared list given to all
methods before running; native lists restricted afterwards to a common set; a mixture of these within one
panel; partial harmonisation (some methods native); native and shared results side by side; not stated.

**Evidence for a component claim (per claim).** Direct ablation (the component switched off with everything
else fixed); factorial (the component crossed with the list or the data); confounded (comparison with other
methods only, a case study, or an ablation that also changed something else); no comparison found;
undeterminable (mostly no full text); not applicable (the claim does not concern a component that can be
switched off). The coding is exclusive: a claim tested both directly and in a factorial design is coded as
direct, with a secondary flag. In the main analysis no claim was coded as factorial; ten direct claims in five
papers carried the flag and were checked against the papers. One (STACCato, batch covariate) was tested under
three simulated study designs, so the data were varied; nine crossed the component with other components or
settings (CELLetter, SpaceBF, scComm, FlowSig); none varied the list. The direct rate is
(direct + factorial)/(direct + factorial + confounded + none). Its bounds
add the undeterminable claims to the denominator only (lower) or to both numerator and denominator (upper).
Two refinements count direct tests whose outcome measures the claimed benefit, and direct tests whose evidence
is independent of the methods' inputs. Components were grouped into 26 kinds (Fig. 4a).

**Dependence of evaluation evidence on the inputs (per evaluation).** Four routes: labels reused to train or
tune a method; labels and inputs taken from the same source; a truth defined from the methods' own outputs;
evaluated pairs added to the methods' lists. Each was coded as confirmed, ruled out or unresolved. Reported
ranges are [confirmed/n, (confirmed + unresolved)/n]; an unresolved route is never read as absent.

## S4. Reruns and software environments

Original code was run from unmodified read-only copies at the version current at publication. Every change
needed to run it is kept in `patches/<paper>/` and classified as environment, compute or intervention. Conda
environments are specified in `envs/*.yml` with lock files: `rba3-py` (Python analyses, LIANA lists),
`rba3-r` (R 4.4.3, CellChat, Seurat, scTensor 2.16.0, nnTensor 1.4.0; separate libraries for scTensor 2.4.0 and, for the scTensor evaluation step, nnTensor 1.1.5), `rba3-r36` (period environment for
scTensor 1.0.12 with LRBase.Hsa.eg.db 1.1.0 and nnTensor 1.0.1, and SingleCellSignalR), and `rba3-doc`
(manuscript). CellChat v1.0.0 was built from its tag and CellCall was run at commit c40f1e6. Each value is
labelled as reported, read from a figure, reaggregated, rerun or reimplemented; a value that cannot be computed
is missing, never zero.

## S5. Targeted experiments

**Testis reimplementation.** Data: the 366-cell testis subset packaged with CellCall; labels: CellCall's 159
literature-curated pairs (79 supported). Lists: 13 lists distributed with LIANA. Scores: the ligand–receptor
score of LIANA's rank aggregate, with or without a transcription-factor term computed from a current OmniPath
network. Design: evaluated pairs added to every list (yes or no) × evaluation set. The evaluation set of the
released code joins each list's pairs to the labels and scores list pairs absent from the label file as
unsupported, so each list is scored on a different set (467 to 3,288 pairs without the transcription-factor
term; with the term, only receptors with a path to a transcription factor are kept, for example 355 instead of
691 pairs for CellCall's list). The two fixed sets are the same for every list and every condition: the 159
labelled pairs, and the 101 labelled pairs with a receptor-to-transcription-factor path; a labelled pair that
a list cannot score receives the lowest score. Correlations across the 13 lists (coverage of the labelled pairs
against AUROC; Jaccard distance from CellCall's list against the absolute AUROC difference from CellCall's
list, 12 lists) are Spearman coefficients computed for each evaluation set without adding pairs; they describe
one dataset.

**Two methods and two lists on the intestinal sample.** CellChat v1.0.0 (trimean) and SingleCellSignalR were
run on the single-cell data of sample A3 with CellChatDB v1.0.0 (CellChat only), the single-protein subset of
CellChatDB (1,010 pairs; both methods, because SingleCellSignalR cannot represent complexes), SingleCellSignalR's
list (3,251 pairs; both methods) and the shared list h of 569 single-protein pairs present in both lists (both
methods, given before running). The decomposition into method and list parts uses the single-protein subset
as list a for both methods; with CellChat on its full list the four runs do not share inputs, and only the
native difference is reported. Evaluation panels: the 999 pairs of the original study with the authors'
released distance ratios, and its 153 pairs in h; the 2,099 pairs from either list measurable in the spatial
data with distance ratios recomputed with the authors' Sinkhorn functions (seed 1), and its 211 pairs in h.
Restricting a panel to h after running differs from running with h: CellChat limits the expression data to the
genes in its list and smooths them over a protein-interaction network among those genes before scoring, so its
score for a pair depends on the rest of the list, whereas SingleCellSignalR scores each pair on its own.

**Proximity experiment.** Data: spatial section A3 of Liu et al. (434 spots, 7 cell types; the dominant type
labels each spot) and 461 single-protein pairs from CellChatDB v1. The section was split at the median x
coordinate; predictions from one half were evaluated on the other in both directions. A pair of cell types
was labelled as interacting through a ligand–receptor pair when the mean ligand–receptor product over
neighbouring spots (radius 1.5 × the median nearest-neighbour distance) exceeded the mean over all spot pairs
of those types. Conditions: cell-type frequency product; mean ligand × mean receptor expression; negative mean
distance; their product with exp(−d/σ), σ the median distance between cell types; and the distance-weighted
mean of the spot-level product.

**Multimer experiment.** On the intestinal sample A3, the all-subunit rule takes the minimum over subunits
and requires every subunit to be detected in at least 10% of cells (sensitivity 5% and 20%). The control
removes, within each pair of cell types, as many receptor-complex calls as the rule removes, chosen at random,
over 20 seeds. Score: the distance enrichment score of Liu et al. for the top 50, 100 and 250 predictions.

**Cytokine experiment.** Data: pseudobulk profiles released with the cytokine atlas of Oesinghaus et al.
(12 donors, 90 cytokines, 20 cell types), downloaded from the public release. Folds: donors 1–4, 5–8 and 9–12.
Receptor score, from unstimulated training-donor samples: the highest mean expression among receptor subunits
detected in at least 10% of cells (any subunit), or the lowest mean expression over subunits when every
subunit is so detected (all subunits); the best receptor definition of the cytokine is used. Response: for held-out
donors, the change from the unstimulated sample in log2(CPM + 1) on genes with mean CPM > 1 in all cell
types and outside every ligand–receptor list; the response size is the mean inner product between donors'
change vectors, divided by the number of genes. Concordance: the fraction of cell-type pairs ordered the same
way by receptor score and by response, ties counted as one half. Post hoc sensitivity analyses: (S1) only
samples with at least 50 cells; (S2) the same cell-count floor, with each cell type's mean change over all
cytokines subtracted first. In the shared-receptor scope, the 25 cytokines whose receptors all four lists contain
have single-protein receptors only (SingleCellSignalR's list has no complexes), so the two multimer rules give
identical scores there by construction.

## S6. scTensor simulation rerun

The released code (`rikenbit/scTensor-experiments`, commit be6b57c, simulation setting E10) was copied and the
simulation and decomposition steps were run without modification for 30 settings: 3, 5, 10, 20 or 30 cell types
× 1, 3 or 5 patterns × one-to-one or many-to-many structure, one simulation each (random seed = setting index).
scTensor was run five times and the run with the lowest reconstruction error kept, as set in the released code.
The code requires scTensor 2.4.0, which was installed from the Bioconductor commit of 2021-10-26 into a separate
library; R 4.4.3 and nnTensor 1.4.0 differ from the original experiment. The four score-based comparators were
run; the four permutation-based comparators (1,000 permutations, an estimated 5.5 hours per run for the smallest
setting) were not.

**Evaluation.** The released evaluation script (`src/roc_auc_bin_f.R` with `ROC_AUC_BIN_F`,
`ROC_AUC_BIN_F_sctensor`, `ROCAUCF2` and `AUCPR` in `src/Functions.R`) was run unchanged on the saved outputs.
With nnTensor 1.4.0 it stops, because `recTensor` with a scalar core now takes its modes from `dim()` of the
scalar; this step therefore used nnTensor 1.1.5 (CRAN, 2021-09-03) from a separate library. For each true
pattern, `ROCAUCF2` takes the highest area under the precision–recall curve over scTensor's patterns (the
scalar core value only rescales a pattern and does not change the area); comparators give one score vector,
applied to every true pattern. `AUCPR` rounds to two decimals. `aggregateAUCPR_eachCCI` then collects one value
per true pattern and drops NaN, and `Plot_AUCPR_Merge` draws these values as boxplots, so the figure's unit is
the true pattern, and its boxes show medians and quartiles, not means. No value was NaN. Our earlier
reimplementation (ROCR, no rounding; a constant score scored as the prevalence; a single-class label as
undefined) gave the same values as the original code after rounding to two decimals for every pattern.

**Summaries (Additional file 2).** Means over the 45 true patterns per structure (primary; the original
figure's unit), with the original rounding and without it, and means over the 15 settings after averaging
within each setting (sensitivity analysis):

| Structure | Method | Mean over patterns (rounded) | Mean over patterns (unrounded) | Mean over settings (unrounded) | Settings ranked first |
|---|---|---|---|---|---|
| many-to-many | scTensor | 0.335 | 0.334 | 0.407 | 15 of 15 |
| many-to-many | best comparator (Cabello-Aguilar's score; the second label-permutation score gave identical values) | 0.050 | 0.050 | 0.050 | 0 |
| one-to-one | scTensor | 0.446 | 0.446 | 0.442 | 8 of 15 |
| one-to-one | Halpern's score | 0.310 | 0.309 | 0.442 | 7 of 15 |

Halpern's score averaged 0.808, 0.311 and 0.207 in the one-to-one settings with one, three and five true patterns,
and scTensor 0.415, 0.473 and 0.437. Weighting settings equally gives the single-pattern settings one third of the
weight, against 5 of 45 patterns when patterns are weighted equally, which explains why the one-to-one difference
disappears in the sensitivity analysis. Each setting is one simulation, so the 45 patterns are not independent
replicates and no interval is given. Comparator MCC values are not available because their binary calls require
the permutation tests that were not run.

**Scope.** Matching each true pattern to scTensor's closest pattern uses the truth; the paper discloses this. We
evaluated only this original scheme. Rules that choose scTensor's patterns without the truth were computed during
the audit but are not interpreted, because scTensor returns several patterns and is not designed to pick one
without the truth; their values remain in the results table as a record.

## S7. Per-case audit notes

Each lead case has an audit record in Japanese under `docs/audits/` (SingleCellSignalR 2020, CellCall 2021,
Liu et al. 2022, TFActProfiler 2026, scSDNE 2025), and `docs/audits/collation_notes.md` covers the collated
panels of CellChat, LIANA, ESICCC, DcjComm, the spatial benchmark of Ku et al., Giotto, SpaHCC,
scSeqCommDiff and scTensor 2023. Inputs that could not be obtained are listed in `docs/blockers.md`.
