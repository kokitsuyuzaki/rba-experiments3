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
| scTensor simulation rerun | Released simulation and evaluation code run unchanged; permutation-based comparators dropped for computing time | none |
| scTensor evaluation | Limited to whether the original evaluation reproduces | partial results |

For the scTensor rerun, alternative evaluations (one-to-one matching of patterns, and choosing patterns
without the truth) were specified and partly computed, then withdrawn. scTensor returns several patterns,
whereas the comparators return one score per interaction, so the two kinds of output cannot be compared
under identical conditions. The original evaluation, which matches each true pattern to its closest scTensor
pattern and discloses this, measures whether a pattern resembling the truth can be produced. The withdrawn
values remain in the results table as a record and are not interpreted.

## S2. Search, screening and AI-assisted coding

PubMed and Europe PMC searches of titles and abstracts gave 6,580 hits and 3,806 unique records. A
rule-based prioritisation selected 1,471 for title and abstract screening; the remaining 2,335 were not read.
Full texts, Methods, supplements and code were read for 105 papers comparing methods (401 comparison panels
in the 78 eligible papers) and for 341 papers proposing components (1,398 claims in the 281 eligible papers).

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
switched off). The direct rate is (direct + factorial)/(direct + factorial + confounded + none). Its bounds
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
`rba3-r` (R 4.4.3, CellChat, Seurat, scTensor 2.16.0, nnTensor 1.4.0), `rba3-r36` (period environment for
scTensor 1.0.12 with LRBase.Hsa.eg.db 1.1.0 and nnTensor 1.0.1, and SingleCellSignalR), and `rba3-doc`
(manuscript). CellChat v1.0.0 was built from its tag and CellCall was run at commit c40f1e6. Each value is
labelled as reported, read from a figure, reaggregated, rerun or reimplemented; a value that cannot be computed
is missing, never zero.

## S5. Targeted experiments

**Testis reimplementation.** Data: the 366-cell testis subset packaged with CellCall; labels: CellCall's 159
literature-curated pairs (79 supported). Lists: 13 lists distributed with LIANA. Scores: the ligand–receptor
score of LIANA's rank aggregate, with or without a transcription-factor term computed from a current OmniPath
network. Design: evaluated pairs added to every list (yes or no) × evaluation set (as in the released code; a
fixed set of pairs with a receptor-to-transcription-factor path; the 159 labelled pairs).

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
samples with at least 50 cells; (S2) each cell type's mean change over all cytokines subtracted first.

## S6. scTensor simulation rerun

The released code (`rikenbit/scTensor-experiments`, commit be6b57c, simulation setting E10) was copied and
run without modification for 30 settings: 3, 5, 10, 20 or 30 cell types × 1, 3 or 5 patterns × one-to-one or
many-to-many structure, one simulation each (random seed = setting index). scTensor was run five times and the
run with the lowest reconstruction error kept, as set in the released code. The code requires scTensor 2.4.0, which was installed from the
Bioconductor commit of 2021-10-26 into a separate library; R 4.4.3 and nnTensor 1.4.0 differ from the original
experiment. The four score-based comparators were run; the four permutation-based comparators (1,000
permutations, an estimated 5.5 hours per run for the smallest setting) were not. The reported quantity is the
original evaluation: for each true pattern, the highest area under the precision–recall curve over scTensor's
patterns, compared with the comparators' single score. Mean values per structure (Additional file 2): many-to-many, scTensor 0.407 (range 0.118–0.895) and the
best comparator 0.050; one-to-one, scTensor 0.442 (0.198–0.689) and Halpern's score 0.442 (0.183–0.933),
scTensor ranking first in 15 of 15 and 8 of 15 settings, respectively. Comparator MCC values are not available
because their binary calls require the permutation tests that were not run. Alternative pattern-selection
rules were computed during the audit but are not interpreted, because scTensor cannot choose a pattern
without the truth.

## S7. Per-case audit notes

Each lead case has an audit record in Japanese under `docs/audits/` (SingleCellSignalR 2020, CellCall 2021,
Liu et al. 2022, TFActProfiler 2026, scSDNE 2025), and `docs/audits/collation_notes.md` covers the collated
panels of CellChat, LIANA, ESICCC, DcjComm, the spatial benchmark of Ku et al., Giotto, SpaHCC,
scSeqCommDiff and scTensor 2023. Inputs that could not be obtained are listed in `docs/blockers.md`.
