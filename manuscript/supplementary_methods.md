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
| Testis reimplementation | Transcription-factor term on/off × 13 lists × addition of evaluated pairs × evaluation set | none for the design, the evaluation set of the released code and the 159 labelled pairs; the 101-pair set was added with the first results |
| Multimer experiment | All-subunit versus any-subunit rule on the intestinal sample, with a random-thinning control | none |
| Cytokine experiment | Receptor expression versus held-out cytokine response | data not yet opened |
| Proximity experiment | Ligand–receptor expression versus distance on one spatial section | none |
| Cytokine sensitivity analyses | Cell-count floor; removal of the response common to all cytokines | **main result seen (post hoc)** |
| scTensor simulation rerun | Released simulation code run unchanged; permutation-based comparators dropped for computing time | none |
| scTensor evaluation | Limited to whether the original evaluation reproduces | partial results |
| Recount and clarification (2026-12-29) | Duplicated papers resolved claim by claim; main analyses limited to peer-reviewed full texts as in the plan; scTensor values summarised in the unit of the original figure and checked with the original evaluation code; strict two-method decomposition with identical input; fixed evaluation sets added to Fig. 7 | **all results seen (post hoc)**; no eligibility or evaluation rule was changed to fit the results |
| Second reading and sensitivity analyses (2026-12-30) | Second reading of the shared-list codes; separate facts for evaluated pairs in a list, one list for all methods and explicit addition; evaluation-set sensitivity on the intestinal sample; fixed evaluation sets shown in Fig. 7 | **all results seen (post hoc)** |
| Third pass and corrections (2026-12-30) | Supplements and code of papers stating the list in no panel; reported versus demonstrated sharing; versions of one study; independent keys for matching on the intestinal sample; testis scoring corrected (pairs without output tied at one floor, matching by gene composition, pairs added in the method's notation), with the first-run values kept | **all results seen, including target values supplied by an external check (post hoc)** |
| Fifth check (2026-12-30) | Change of the testis AUROC split by rank comparisons and by the number of original methods that selected each pair; component claims over all layers with one record per study; released code of GRAIL-Heart: whether the audit measurements disturbed the random-number sequence of training, gene columns aligned across sections, an all-ones input, statements about the origin of published values weakened | **all results seen, including target values supplied by an external check (post hoc)** |
| Fourth check (2026-12-30) | What the rise after the addition in the testis reimplementation consists of (join of outputs, pairs without output, alternative sets of scored pairs); containment counted in both directions; CellChat mean runs scored with the independent keys; studies counted per aggregate; first and final supplement check in separate columns; released code of one further comparison read and run for the route from evaluation labels to model input | **all results seen, including target values supplied by an external check (post hoc)** |

For the scTensor rerun, alternative evaluations (one-to-one matching of patterns, and choosing patterns
without the truth) were specified and partly computed, then withdrawn. scTensor returns several patterns,
whereas the comparators return one score per interaction, so the two kinds of output cannot be compared
under identical conditions. The original evaluation, which matches each true pattern to its closest scTensor
pattern and discloses this, measures whether a pattern resembling the truth can be produced. The withdrawn
values remain in the results table as a record and are not interpreted.

## S2. Search, screening and AI-assisted coding

PubMed and Europe PMC searches of titles and abstracts gave 6,580 hits and 3,806 unique records. A
rule-based prioritisation selected 1,471 for title and abstract screening; the remaining 2,335 were not read.
Full texts were sought for 105 papers comparing methods; 92 were read in full and 13 only as abstracts; 78 were
eligible, 20 uncertain and 7 excluded.

**Cross-check of the comparison population (post hoc).** The search for comparison papers relied on titles and
abstracts. After the first analysis, every component paper with a claim recorded as supported by comparison
with other methods and absent from the comparison population was checked in full text against the same
eligibility definition (99 papers): 58 were eligible, 3 uncertain and 38 excluded, mostly because the
comparators were not ligand–receptor-based interaction methods. Their 132 panels were coded in the same way.
The comparison population therefore has 136 eligible papers and 533 panels. Strata: 101 papers (426 panels)
were peer reviewed with the published version read in full (main analysis); 32 were preprints or other
publication types (98 panels); 2 peer-reviewed papers were coded only from a preprint (7 panels); 1 was
available only as an abstract (2 panels). The input of the compared methods was coded for every panel. In the
main analysis the single-cell layer has 229 panels in 60 papers, the spatial layer 187 panels in 52 papers,
5 panels use bulk input and 5 are unclear; 13 papers have panels in both main layers. Paper classes separate a list shared before running in every panel (13 and 7 papers in the two layers), shared
before running in the stated panels with other panels not stated (6 and 4), and sharing that includes a
restriction after running or a mixture (0 and 4); these are the counts after the third pass described below.

**Second reading of the shared-list codes (post hoc).** Every panel of an eligible paper first coded as shared
before running, restricted afterwards, mixed, partly shared or side by side (217 panels in 61 papers) was reread
in the main text, Methods, legends and, where retrievable, the supplement and released code. Three items were
recorded separately: whether the input genes were restricted; the list of candidate pairs each method received
before inference; and the set of pairs on which outputs were scored afterwards. A panel is coded as shared before
running only if the material states that the identical list of pairs was given to every compared method. A
restriction of genes to those in a database is coded on its own (2 panels of one paper). A shared list stated
for some methods with nothing stated for the others (13 panels in the main analysis) is kept apart from a partial
harmonisation that is actually stated (20 panels), and from a merged list given to one method only (1 panel).
Side-by-side reporting requires the same comparison once with each method's own list and once with the identical
list for all methods. Insufficient material is coded as not stated, with what was missing. Forty-six panels
changed (35 in the main analysis): 26 to not stated, 14 to shared for some methods only, 2 to gene restriction
only, 2 to side by side, 1 to native, and 1 from side by side to a merged list on one side. In the
single-cell layer three papers still report native and shared results for the same comparison, but one of the
three first counted (a merged list given to one method) was replaced by another. These counts describe the state after the second reading.

**Third pass: supplements and released code (post hoc).** After the second reading, 23 single-cell and 33 spatial
papers of the main analysis stated the list in no panel; for 10 and 10 of them the supplement had been recorded as
checked for every panel. For the others (13 single-cell and 23 spatial papers; 31 distinct papers, because some have panels in both
layers; 93 panels) the supplement and the code repository were obtained
from open sources and read by AI agents under the same rules. A supplement was read for 25 papers and none exists for 6; a script that runs the compared methods was found for 11. Twenty-three panels of 10 papers were recoded, each from a statement in a supplement or from a released comparison script: 6 to
shared before running, 6 to shared with a restriction afterwards, 5 to shared for some methods, 3 to partly
shared, 2 to a merged list on one side and 1 to native lists. A call that passes no list to a method was not read
as a statement that the method's own list was used. After this pass the list is stated in no panel of 22
single-cell papers (supplement read for 18, none exists for 4) and of 24 spatial papers (21 and 3), and the paper
classes of Fig. 1c are, for the single-cell and the spatial layer: shared before running in every panel, 13 and 7;
shared before running with other panels or methods not stated, 6 and 4; shared with a restriction afterwards or
mixed, 0 and 4; native or shared for some methods only, 14 and 10; native and shared in different panels, 2 and 2;
native and shared for the same comparison, 3 and 1. For each panel without a stated list the scope of the material
is recorded as supplement read (118 panels in the two main layers), no supplement exists (10), not read (14) or
not recorded at the first coding (10).

**Reported and demonstrated sharing (post hoc).** A code of "shared before running" or "side by side" records
what a paper states. For the four single-cell panels coded side by side we also recorded whether released code,
input files or pair counts demonstrate that the pairs given to each method were identical: this could not be
confirmed for any of them (the four panels belong to three papers; none of the three releases a script for these panels, and in one of them
the framework's package converts one database differently per method while the arguments used for the figure are
not stated). The
source of the evidence used as truth and whether the scored set was fixed across methods are recorded in separate
columns. For the comparison of 13 lists with three methods, no script for the figure is released, so its
evaluation set is recorded as not stated; the released evaluation code of the same framework's main benchmark
scores each method on its own predicted rows. Of the 105 records from screening, 92 were read in full
and 13 only as abstracts; the eligible preprint stratum holds 31 preprints and one other record (component
papers: 55 and 2). Versions of one study were grouped from titles, authors, repositories and reported values (AI
agents). Two preprint records are two versions of one study on both sides, so the comparison preprint stratum is 31
studies and the component preprint stratum 56; the later version represents the study, and the earlier record is
kept and flagged. Their codes disagreed on three of five matched component claims; one direct code of the later
version rested on a parameter sweep and was changed to confounded under the rule of the recheck below. Nine
comparison records and 14 component records of the preprint strata are earlier versions of papers in a
peer-reviewed stratum. Direct rate of the component preprint stratum: 24.1% (69 of 286) for all records, 24.6%
(69 of 281) with one record per study, 24.0% (49 of 204) without the 14 earlier versions. No two records of the
main analysis are versions of one study. Distinct articles on one method (protocols, successors, extensions) are
separate studies. The number of studies is computed for each aggregate being counted: one record per study among
the records of that aggregate, the one in the highest stratum present and, within a stratum, the latest version.
Within one stratum this removes earlier versions only; over all strata it also removes records that have a
version in a higher stratum, so the 136 eligible comparison records are 126 studies (studies per stratum: main 101, coded from a preprint 2, preprints and other 31 studies from 32 records, abstract
only 1; these sum to 135, and 9 studies are counted in two strata, which leaves 126). Whether the supplement was checked is recorded per paper in two columns, the first reading and the
state after the later passes: for the 25 papers whose supplement was read in the third pass, the first reading
had recorded no for 10 and nothing for 15.

**Versions read (post hoc).** The publication type of a study and the version read are recorded separately.
Seven component papers and three comparison papers (HoloNet, Spacia, interFLOW) tied to a peer-reviewed
publication had been read as preprints. The published versions of three (interFLOW, CiteFuse, HoloNet) were obtained and all codes were
checked: 13 of 14 component claims and the 4 comparison panels of HoloNet were confirmed; one direct test reported in a
preprint was absent from the published main text and was recoded as undeterminable, because the published
supplement could not be read. For spacia, DeepCOLOR and the two CellPhoneDB protocols the published version
could not be obtained; they are reported as a separate stratum (4 component papers with 23 judgeable claims,
none direct). The comparison panels of Spacia and of interFLOW were coded from preprints and not checked against
a published version, so these 2 comparison papers form the same stratum. Six component papers were read as PubMed Central author manuscripts, which
carry the accepted text, and stay in the main analysis. For papers proposing components, 341
coding rows covered 336 papers, because four papers (SoptSC, CiteFuse, SpiderNet and CAGNet) had been coded in two
batches and one (MultiSP) had a second, claim-free row under its seed identifier, which was dropped. The bioRxiv
versions of two methods (dominoSignal, SpaceBF) had been coded as peer reviewed and were corrected to preprints from
their DOIs; their published versions are separate records. Their claims were matched one by one (`results/tables/ledger/ft_feature_resolution.tsv`, Additional file 2):
identical claims were kept once, claims found in only one batch were kept, and where the codes differed the coding
made with the more complete source was kept (SpiderNet: main text with supplement rather than main text alone).
CAGNet had been coded once as eligible and once as uncertain; its full text defines an interaction as a link
between neighbouring spots in a spatial graph, with no ligand–receptor or communication signal, which the plan
assigns to the proximity and structure layer, so it was kept as uncertain. An earlier tally had counted its 11
claims both as eligible and as uncertain. Of the 276 eligible papers, 195 were peer reviewed with the published version read in full
(983 claims; main analysis), 4 were peer reviewed but read only as preprints (25 claims), 57 were preprints or other
publication types (311 claims; 14 of them are earlier versions of a paper in a peer-reviewed group and 2 more of a paper of uncertain
eligibility, each kept as a separate record) and 20 were available only as abstracts or not at all (59 claims, all undeterminable). Counts by stratum are in Additional file 2.

Screening, full-text coding and the collation of nine comparison panels were carried out by AI agents
instructed to quote the source for every code and never to infer a setting from package defaults. The author
spot-checked the outputs against manual audits of the lead cases. This is not independent double coding by
human reviewers, and no agreement statistics between human coders are reported. Papers whose eligibility was
uncertain are reported separately and are not pooled with the eligible papers.

## S3. Coding definitions

**Handling of the ligand–receptor list (per comparison panel).** Native lists; a shared list given to all
methods before running; native lists restricted afterwards to a common set; a mixture of these within one
panel; partial harmonisation (some methods native); native and shared results side by side; not stated. "Shared
before running" is a code for what the paper or its released material states. That the pairs actually given to
the methods were identical is recorded separately, and only where input files or code could be inspected.

**Evidence for a component claim (per claim).** Direct ablation (the component switched off with everything
else fixed); factorial (the component crossed with the list or the data); confounded (comparison with other
methods only, a case study, or an ablation that also changed something else); no comparison found;
undeterminable (mostly no full text); not applicable (the claim does not concern a component that can be
switched off). The coding is exclusive: a claim tested both directly and in a factorial design is coded as
direct, with a secondary flag. In the main analysis no claim was coded as factorial.

**Recheck of the direct tests (post hoc).** All 239 direct codes of the main analysis were screened from their
recorded descriptions for two problems, and the 33 candidates, together with four claims named by a reader,
were reread in the original papers. (i) Parameter sensitivity instead of removal: 14 claims compared only values of a parameter (for example a neighbourhood radius, a cutoff, the number of permutations or of attention
heads) and 2 only repeated runs with different random seeds; they were recoded as confounded (14) or as no
comparison (2). With the claim made undeterminable by the version check, 17 direct codes changed. Sweeps in which one level is the component-off condition stayed direct. Seven candidates could not be verified in the cached sources and were left unchanged, and candidates in which
the ligand–receptor list itself was the manipulated factor stayed direct. (ii) Crossing: the secondary flag was checked for the ten
flagged claims and assigned to five more (stMLnet, COMMOT, SVCA and two claims of CELLetter reported in the same
table as its flagged claims). The 15 flagged claims in eight papers are classified by what the component was
crossed with: other components or settings (7: scComm, SpaceBF, FlowSig), deliberately varied simulated data (4:
STACCato, stMLnet, COMMOT, SVCA) and labelled sets of ligand–receptor pairs (4: CELLetter, a predictor of
ligand–receptor pairs whose four sets are its training and test data). No claim crossed a component with the
list given to an interaction-inference method. Because the screen used the recorded descriptions, further
unflagged crossings with data cannot be excluded. With the codes as first assigned, the direct rate of the same
papers was 26.4% (239 of 907); after this recheck it was 24.5% (222 of 906). In a later reading one more claim
was recoded as confounded: Giotto's comparison of scoring with and without spatial neighbours changes the
permutation null together with the restriction, and its outcome is how well the expression-only ranking recovers
the top-ranked spatial pairs, that is, the method's own output. The final rate is 24.4% (221 of 906). Two claims
of one paper that had received the same identifier in two coding batches were different claims and were given
separate identifiers. The direct rate is
(direct + factorial)/(direct + factorial + confounded + none). Its bounds
add the undeterminable claims to the denominator only (lower) or to both numerator and denominator (upper).
Two refinements count direct tests whose outcome measures the claimed benefit, and direct tests whose evidence
is independent of the methods' inputs. Components were grouped into 26 kinds (Fig. 4a).

**Dependence of evaluation evidence on the inputs (per evaluation).** Four routes: labels reused to train or
tune a method; labels and inputs taken from the same source; evaluated pairs chosen from the methods' own outputs (the labels themselves being assigned from the literature);
evaluated pairs added to the methods' lists. For the last route three facts are recorded as separate rows, because
only the third is an addition: the evaluated pairs are contained in the list a method used; one list was specified
for all compared methods; the evaluated pairs were explicitly added to the lists (text or code). A statement not
found in the text is coded unresolved, not ruled out, when the comparison code was not released. Identity of a
label set with that of an earlier paper is stated only where the files could be compared (DeepCCI and CellCall: 159 of 159 pairs and labels; TFActProfiler: label file not released, not confirmed).
Whether an evaluated pair is "in a list" is counted in two ways: an entry with the same direction and the same
subunits on each side (DeepCCI's list: 106 of 159), or an entry with the same ligand whose receptor subunits
include those of the pair (153 of 159; 47 pairs are present only in this looser sense). Containment has two
directions, which are tabulated separately: the labelled pair is part of a list entry (as in the count of 153),
or a list entry is part of the labelled pair. For the 13 lists of the testis reimplementation the first changes
the count in 5 lists (CellChatDB 76 to 112, the consensus list 90 to 140, ICELLNET 31 to 60, Cellinker 83 to 115,
CellPhoneDB 48 to 73) and the second in 6 lists by one pair each; all main results use the same composition. CellCall's list contains
all 159 under either definition. Each was coded as confirmed,
ruled out or unresolved. Reported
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
unsupported, so each list is scored on a different set (467 to 3,284 pairs without the transcription-factor
term; with the term, only receptors with a path to a transcription factor are kept, for example 355 instead of
687 pairs for CellCall's list). The two fixed sets are the same for every list and every condition: the 159
labelled pairs, and the 101 labelled pairs with a receptor-to-transcription-factor path.

Missing pairs and matching (corrected after the first results; post hoc). Three things were changed, and each
condition has its own name in Additional file 2. (i) On the fixed sets a pair without output now receives one
common value below every output, assigned last and without the labels; under the transcription-factor term an
output whose receptor has no path is treated in the same way (a variant that keeps such outputs in one tier above
the pairs without output is also reported). With p of the 79 supported pairs scored, the AUROC cannot then exceed
0.5 + p/158, and no value does. The first implementation followed the released code in giving a missing pair the
lowest output score, but it also filled in the receptor of a labelled pair without output, which the released
code does not do; the transcription-factor coefficient was thereby applied to pairs without output and ranked
them among themselves (for the ICELLNET, HPMR and CellPhoneDB lists and the 10 common pairs: 0.711, 0.681, 0.700
and 0.671 against ceilings of 0.589, 0.614, 0.633 and 0.500 when every pair with an output counts as scored, and of
0.589, 0.601, 0.608 and 0.500 when only outputs with a path do). In the released code itself a labelled pair without
output has no receptor and drops out of the evaluation with the term; this is the handling now used for the
evaluation set of the released code. (ii) Outputs and labels are matched by a key that keeps direction and the
sorted subunits of each side. Four supported pairs (WNT3 or WNT6 with FZD3 and LRP5 or LRP6) are written with a
comma in the label table and with an underscore by LIANA and were unmatched by name. (iii) The evaluated pairs are
added in LIANA's notation; added as written, the four complex receptors were names LIANA could not find in the
data and gave no output. Median AUROC without the term on the 159 pairs, before and after the addition: 0.621 and
0.733 as first run; 0.637 and 0.733 (range after the addition 0.733 to 0.767) with key matching of the saved
outputs; 0.637 and 0.767, identical in all 13 lists, after the rerun with the pairs added in LIANA's notation.
"All lists give the same result on a fixed set" thus holds when every evaluated pair is added in a notation the
method reads. Median change from the transcription-factor term on the 159 pairs, without and with the addition:
+0.077 and −0.020 as first run; −0.006 and −0.020 with missing pairs tied; −0.010 and −0.054 with key matching and
the rerun (101 pairs: −0.003 and −0.077; −0.030 and −0.077; −0.030 and −0.077). The 101-pair set is the one defined
at the first run and is the same under every condition. The difference is taken within each list before the
median over the 13 lists; the 10 common pairs are summarised separately. Correlations across the 13 lists (coverage of the labelled pairs
against AUROC; Jaccard distance from CellCall's list against the absolute AUROC difference from CellCall's
list, 12 lists) are Spearman coefficients computed for each evaluation set without adding pairs; they describe
one dataset. With coverage counted by containment (labelled pair part of a list entry) the coverage coefficients
were 0.65, 0.65 and 0.47 for the three evaluation sets (same composition: 0.91, 0.89, 0.71).

What the rise after the addition consists of (post hoc). Base condition: no transcription-factor term, the
ligand–receptor score, matching by composition, pairs without output tied at the floor, 159 labelled pairs. The
saved outputs of the 13 lists without the addition and after the addition in LIANA's notation were joined by
direction and composition. All 19,047 rows before the addition are present afterwards with identical scores;
870 rows are new and all are labelled pairs. The scores of the labelled pairs after the addition are the same in
the 13 lists, and restricted to the pairs a list originally held they equal that list's scores before the
addition, so the AUROC before the addition is reproduced exactly. Under this scoring method a pair's score did
not depend on the rest of the list in this sample; this is not a general property of ligand–receptor methods
(CellChat on the intestinal sample is a counter-example). After the addition 139 labelled pairs have output. The other 20 are all
unsupported and were selected in the original benchmark by SingleCellSignalR only; their receptors are CCR3 (10
pairs), CXCR1 (4), CXCR2 (4) and CLDN19 (2), each detected in 1 of the 159 receiving cells (0.6%), below the
expression filter of 1% used in the runs; ligands and receptors of all 159 pairs are present in the data, and the
filter alone reproduces which pairs have output. The output indicator gives an AUROC of 0.625. Alternative sets
of scored pairs, outputs fixed (median over 13 lists before and after the addition; lists rising, falling, equal):

| Scored pairs | Supported / unsupported | Median AUROC | Lists up / down / equal |
|---|---|---|---|
| all 159 labelled pairs | 79 / 80 | 0.637 → 0.767 | 13 / 0 / 0 |
| 139 pairs with output after the addition (chosen from outputs) | 79 / 60 | 0.600 → 0.689 | 13 / 0 / 0 |
| without CellChat's selections | 78 / 80 | 0.640 → 0.764 | 13 / 0 / 0 |
| without SingleCellSignalR's selections | 59 / 35 | 0.645 → 0.721 | 13 / 0 / 0 |
| without iTALK's selections | 68 / 59 | 0.645 → 0.797 | 13 / 0 / 0 |
| without CellPhoneDB's selections | 79 / 79 | 0.635 → 0.773 | 13 / 0 / 0 |
| without CellCall's selections | 78 / 79 | 0.631 → 0.770 | 13 / 0 / 0 |
| selected by one method only (101 pairs) | 33 / 68 | 0.604 → 0.671 | 10 / 2 / 1 |
| selected by at least two methods (58 pairs) | 46 / 12 | 0.591 → 0.534 | 2 / 11 / 0 |
| selected by at least three methods (40 pairs) | 33 / 7 | 0.606 → 0.442 | 1 / 12 / 0 |
| selected by at least four methods (19 pairs) | 17 / 2 | 0.765 → 0.529 | 0 / 11 / 2 |

No pair was selected by all five methods. The selection columns are those of the original curated table. The
sets are nested or overlapping and are not independent replicates; the set of 139 is chosen from the outputs.
The 101 pairs selected by one method and the 101 pairs with a path to a transcription factor share 57 pairs.
An independent script that uses only the standard library recomputes these values from the saved files.

Change of the AUROC by rank comparison (post hoc, fifth check). For a list, the AUROC equals the sum, over the
79 × 80 = 6,320 comparisons of a supported with an unsupported pair, of 1 (supported ranked higher), 0.5 (tie)
or 0, divided by 6,320; pairs without output share one floor value. For each list the difference of this sum
after and before the addition was taken inside cells defined by the number k of original methods that had
selected the supported pair and the number that had selected the unsupported pair, and divided by 6,320, so
that the cells add up to the change of that list (checked to 10^−12 for every list). k alone as a score gives an
AUROC of 0.726 on the 159 pairs (supported / unsupported pairs: k = 1, 33 / 68; k = 2, 13 / 5; k = 3, 16 / 5;
k = 4, 17 / 2). The table gives the arithmetic mean over the 13 lists; the median used in the main analysis
(0.637 → 0.767) does not decompose.

| Comparisons (supported pair; unsupported pair) | Number | Share won, before → after | Contribution to the change | Lists with positive / negative contribution |
|---|---|---|---|---|
| several methods; one method | 3,128 | 0.668 → 0.950 | +0.1398 | 13 / 0 |
| one method; several methods | 396 | 0.497 → 0.189 | −0.0193 | 0 / 13 |
| several methods; several methods | 552 | 0.592 → 0.534 | −0.0050 | 2 / 11 |
| one method; one method | 2,244 | 0.619 → 0.671 | +0.0184 | 10 / 2 |
| all | 6,320 | 0.633 → 0.767 | +0.1339 | 13 / 0 |

Restricted to the 2,423 comparisons with equal k on both sides, and divided by 2,423, the mean share won was
0.615 before and 0.657 after (9 lists up, 4 down). k comes from the selection columns of the original curated
table; the analysis describes how the evaluated pairs were chosen and is not an independent measure of
prediction, and a pair without a supporting report is not treated as a true negative.

**Two methods and two lists on the intestinal sample.** CellChat v1.0.0 (trimean) and SingleCellSignalR were
run on the single-cell data of sample A3 with CellChatDB v1.0.0 (CellChat only), the single-protein subset of
CellChatDB (1,010 pairs; both methods, because SingleCellSignalR cannot represent complexes), SingleCellSignalR's list (3,251 rows, 3,239 unique pairs; both methods) and the shared list h of 569 single-protein pairs present in both lists (both
methods, given before running). The decomposition into method and list parts uses the single-protein subset
as list a for both methods; with CellChat on its full list the four runs do not share inputs, and only the
native difference is reported. For every list given to both methods, the normalized pair keys actually passed to
the two methods were identical (1,010, 3,239 and 569 keys; Additional file 2). The native difference with CellChat on
its full list (1,938 keys) is reported as a starting point only. With CellChat on the single-protein subset the
identity N_gap = M_gap + D_gap holds (0.358 = 0.019 + 0.339 on the full panel); CellChat's score on the full list
minus that on the subset was −0.160, which mixes all differences between the two lists. No equivalence margin was
fixed in advance for the distance enrichment score, so no such judgement is made.

Evaluation panels. (i) Original panel: the 999 pairs with distance ratios released by the authors. (ii) Full panel:
candidates were the CellChat table distributed with the original study (1,103 pair names) extended with
SingleCellSignalR's pairs (3,994 names in all); 2,099 had all genes detected in at least five spots and a
computable distance ratio (authors' Sinkhorn functions, seed 1). This candidate table is not identical to the
union of the lists given to the methods: 1,903 of the 2,099 names occur in that union, and pair names of the
distributed table and of CellChatDB v1.0.0 were not reconciled beyond exact matching. (iii, iv) Each panel
restricted after running to the pairs whose key is in h: 153 and 211 pairs.
Restricting a panel to h after running differs from running with h: CellChat limits the expression data to the
genes in its list and smooths them over a protein-interaction network among those genes before scoring, so its
score for a pair depends on the rest of the list, whereas SingleCellSignalR scores each pair on its own.

Sensitivity to the evaluation candidates (post hoc). Predictions were kept fixed and only the evaluation set was
changed. The scoring was first reproduced with an independent implementation: cell-type pairs are matched in both
directions; 12 pairs are near and 3 far (the authors' three-cluster k-means and an exact split of the ordered distances
into three groups with minimum within-group sum of squares give the same classes); the short tail is the pairs with
the smallest distance ratio and the long tail those with the largest, ties broken by ascending P value; the released
predictions (2,784 and 9,445 cell-type-pair-by-name entries) give −0.071 for CellChat and −0.352 for
SingleCellSignalR, as stored. Names that neither method can output were then identified without using any
prediction: panel names absent from both CellChat's displayed names (v1.0.0) and SingleCellSignalR's
ligand–receptor names. There are 196 in the original panel. Each was regenerated from the CellChat table as a
ligand paired with one subunit of a receptor complex; 39 have more than one possible parent complex and all
parents are recorded. None occurs in the released predictions of either method. Eleven of them lie in the short
tail and 16 in the long tail of the original panel (99 pairs each). After removing them the remaining 803 pairs
were re-ranked, and two tail sizes are reported separately: a tenth of the remaining pairs (80), and the size
before removal (99). The recomputed full panel contains the same 196 names (1,903 pairs remain; tails of 190 or
209). Within each comparison the same evaluation set is used for both methods and all lists (Additional file 2).

Matching of predictions to panel rows. The original code matches by displayed name. For 26 of the 569 shared
pairs CellChat's displayed name differs from the gene names (for example VEGFA - VEGFR1 for VEGFA and FLT1), so a
panel row named by genes cannot be matched by a CellChat prediction, and conversely. We therefore also matched by
a key that keeps direction and complex composition (ligand>receptor subunits, sorted within each side) and report
both. The number of pairs
given to a method (read one key per line: 1,938, 1,010, 3,239 and 569) is kept apart from the number of panel
rows matched at evaluation; on the full panel CellChat with the shared list matched 92 rows by name and 99 by
key, and SingleCellSignalR 108 by either. The shared list is built from CellChat's single-protein rows whose key
is in SingleCellSignalR's list: 570 rows, of which two have the same key (GH1 with GHR, displayed as "GH1 - GHR"
and "GH - GHR"); the first row is kept, giving 569 pairs. The displayed name differs from the gene names in 27 of
the 570 rows and 26 of the 569 pairs.

Independent keys for the two sides (post hoc). An earlier version of the key matching looked up a displayed name
in the lists of the prediction side and counted a row as matched if any key found under that name was predicted,
which cannot detect a name that stands for different genes on the two sides. The keys are now built separately.
Evaluation side: for the original panel, the ligand and receptor columns of the table from which the authors
computed the distances; for the full panel, the genes our distance computation used. Prediction side: for
CellChat, the list given to that run, with ligand and receptor each expanded through CellChat's complex table
(for the released CellChat output, CellChatDB v1.0.0 by displayed name); for SingleCellSignalR, its input genes.
One displayed name of CellChat maps to two keys (PLG with F2R or F2RL3); both are kept as separate predictions,
and the name is not in the released output. In the original panel 15 names that CellChat also displays have
another composition on the evaluation side (for example the receptor of CDH1 is ITGA1 with ITGB1 in the panel
and ITGA2 with ITGB1 in CellChat), and 6 of the 15 are among the released CellChat predictions. With the
evaluation set and ranking fixed and only the matching changed, the released native difference was 0.264 (name:
0.281) on the 999 pairs, 0.228 (0.243) on the 803 pairs with tails of 80, and 0.132 (0.143) with tails of 99.
Exclusion defined by genes: 204 of the 999 rows have a composition in neither list (the 196 excluded by name and
8 more); on the remaining 795 the difference by key was 0.239 with tails of 79 and 0.127 with tails of 99. All
196 names excluded by name have the form of a ligand with one subunit of a receptor complex, but only 192 can be
traced by their genes to a CellChat entry with that ligand and a receptor complex containing the subunit; the
other four are CDH1 - ITGA1, CSPG4 - ITGA2, ITGA9 - ITGB1 and ITGA9 - VCAM1. Where several parent complexes
exist, none is chosen. The panels restricted afterwards to shared pairs hold 153 and 211 rows whether the shared
pairs are identified by name or by evaluation-side key. All conditions (native, shared, strict comparison) were
scored on each evaluation set of both panels with both matchings (Additional file 2); the order of the two methods
reversed between native and shared lists on every whole-panel set and on neither restricted panel.

CellChat trimean against mean under the same rules (post hoc). The two CellChat runs with the mean as group
summary (own list and shared list) were first scored by displayed name only. They are now scored on every
evaluation set with both matchings, like the other runs. On the full panel the own-list trimean score is −0.011 matched by name and −0.053 matched by key, a change of −0.042 from the matching alone, and the own-list mean score by −0.028, so the gain by key
is +0.021 (name +0.035); with the shared list −0.073 (name −0.097). On the original panel: +0.062 (name +0.075)
and −0.060 (name −0.060). Over the ten whole-panel evaluation sets the own-list gain by key ranges from +0.001 to
+0.096 and the shared-list gain from −0.144 to −0.025; on the four restricted panels the two gains have the same
sign and do not depend on the matching. Figures 5a and 7c show the values matched by name.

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

**Evaluation labels in a model's input: released code of GRAIL-Heart (post hoc).** Scope: the public repository at
commit b876f4c. The identity of this code with the code run for the article is not established, and one item
argues against it for one result file: at this commit the benchmark script builds a model of 1,470,343,025
parameters, the released benchmark file records 1,469,618,033 (the sizes of the baselines agree).

Route. In the ablation script, the benchmark script and the training script, a per-edge binary value is computed
from the pair table and the expression of the two spots (ligand above 0.1 at the source and receptor above 0.1
at the target for at least one pair; threshold 0 in the training script), stored as the target, and copied into
the edge type. The model reads the edge type, and the attention layer indexes its parameters by it. In the
ablation the one-type setting clamps the edge type to zero and the two-type setting leaves it; both use the same
k = 6 spatial edges. Every quoted line is tabulated with file and line number and was checked by script against
the read-only clone (Additional file 2).

Checks before any model performance. On a 46-edge graph with both classes (29 positive), the evaluation labels
were copied and fixed by hash, and the input was recorded just before the forward call and inside the attention
layer. The edge type equalled the label for every edge in the two-type ablation setting, in the benchmark script
and in the training path (identity 1.0), and was all zero in the one-type setting (identity 0.37, the share of
negatives); edge order was the same on both sides. A diagnostic that uses the edge type alone as the score gives
an AUROC of 1 when it equals the labels and 0.5 when it is all zero. This diagnostic verifies the route and is
not a model performance.

Reported and released values. The ablation table of the article agrees with the released file after rounding
(AUROC 0.586148 and 0.861951; one R² value agrees only by truncation). In the benchmarking table the six
comparator rows agree with the released benchmark file; the row of the proposed method (0.9425, 0.9999, 0.9994,
0.9997) does not (the file has 0.9765) and agrees after rounding with the released test file of the final model (0.942547; its precision–recall area, 0.99999, agrees with the printed 0.9999 only by truncation; this area is the step-wise average precision of scikit-learn, the function the released code calls). How the published value was produced is not established. If one of the six rebuilt sections was evaluated on all its edges, the accuracy, precision and recall of that file are consistent with one section only (SP; 54,974 edges, 6 negative), and the comparator rows with the right-atrium section; the run, the weights and the split are not identified, and we do not conclude that the rows of the published table were scored on different edges. Under that assumption a reference that calls every edge positive has accuracy 0.999891 and F1 0.999945 on SP, above the 0.999363 and 0.999682 of the file, an AUROC of 0.5 against 0.9425, and an average precision equal to the positive rate (0.999891) against 0.999993; the metrics are reported separately because accuracy and F1 carry no information at this class balance (Additional file 2). The public checkpoint reproduces another released test file (0.8755 on that section) and gives 0.9425 on no section. The ablation and benchmark scripts load three and four files; in both
the last file is the evaluation section, and in the ablation it also selects the epoch.

Reruns (labelled rerun; data: the six public Visium sections of the atlas used by the article, downloaded for
this check; pair table: the authors' public cache of 22,234 pairs; one environment patch that fixes the file
order). The released training and evaluation loops were called unchanged; evaluation labels were fixed by hash
and only the edge-type input was changed. "Only the input" holds for the comparisons among two-type models; the article's one-type control has 2,304 fewer parameters (1,469,683,770 against 1,469,686,074). The ablation script trains on two sections and validates on a third (left ventricle), the benchmark script trains on three and tests on a fourth (right atrium); six sections were examined in all. Two kinds of change are kept apart: retraining with the input blocked
from the start, and changing the input at inference only with weights trained on the labels, which also measures
a shift of the input distribution.

| Script, evaluation section | Condition | Kind | AUROC, mean (range), seeds |
|---|---|---|---|
| Ablation; 63,688 edges, 96.8% positive | two edge types, edge type = label (as released) | as trained | 0.812 (0.675 to 0.892), 8 |
| | one edge type (as released) | blocked from training | 0.698 (0.558 to 0.809), 8 |
| | two edge types, all-zero input | blocked from training | 0.718 (0.622 to 0.796), 8 |
| | two edge types, input permuted within section | blocked from training | 0.706 (0.597 to 0.779), 8 |
| | label-trained weights, zeros at inference | inference only | 0.713 (0.577 to 0.787), 8 |
| | label-trained weights, permuted at inference | inference only | 0.698 (0.600 to 0.773), 8 |
| Benchmark; 45,568 edges, 302 negative | edge type = label (as released) | as trained | 0.945 (0.872 to 0.989), 4 |
| | all-zero input | blocked from training | 0.646 (0.498 to 0.726), 4 |
| | input permuted within section | blocked from training | 0.694, 1 |
| | label-trained weights, zeros at inference | inference only | 0.629 (0.450 to 0.774), 4 |
| | label-trained weights, permuted at inference | inference only | 0.584 (0.470 to 0.675), 4 |

In the benchmark reruns the four neural baselines gave 0.841 (MLP), 0.840 (GraphSAGE), 0.830 (single-task GAT)
and 0.806 (GCN), unchanged by the edge-type input. With the public checkpoint, inference only, the AUROC pooled
over the six sections was 0.861 as released, 0.773 with zeros and 0.689 permuted; the sections on which that
checkpoint was trained are not known. Seed 42 of the ablation rerun gave 0.621 and 0.883 against the released
0.586 and 0.862; the reruns do not reproduce the released values to the second decimal. Not run: the 200-epoch
training of the final model, cross-validation, the other ablation tables and the original CellPhoneDB and
CellChat tools. In each of the four benchmark seeds the proposed model ranked first of the five neural models as released and fifth with the all-zero input; the comparator values are equal in the two conditions to four decimal places. Open at the time of writing (fifth check, in progress): the added measurements open one more data iterator per evaluation, which draws from the global random-number generator in the library version used, so that later training steps may differ from those of the unmodified code; and each section has its own 2,000 genes, so one input column holds different genes in different sections. Neither effect on the values above has been measured yet.

Rule-based comparators. The benchmark script keeps the gene names of the first section and uses them to look up
genes in every section, while the labels use each section's own columns. The test section shares 522 of 2,000
gene names with the first section, and 6 columns hold the same gene. Our rerun as released reproduces the
released values of the two rules to all digits (0.6241 and 0.4294); with the test section's own names they are
1.000 and 0.772 (AUPRC 0.994 to 1.000 and 0.993 to 0.998). These rules are the authors' approximations, not the official CellPhoneDB and CellChat tools.

Ledger. Four facts are recorded separately for this panel: the pair table is one object for the labels and the
two rules; the scored edges are fixed within the released script; whether the rows of the published table were scored on the same edges is not confirmed (a separate entry); the labels enter the input of the proposed model and not of the four neural baselines.
The earlier code for the evaluation set (fixed, external) was replaced; the wording of the fourth check, which stated that the published row came from another run and section, is kept in a history table and was withdrawn in the fifth. The list code (shared before running, a
statement of the released script) and the evidence codes of the component claims were not changed; for the claim
on dual edge types the dependence is recorded in a separate column.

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
weight, against 5 of 45 patterns when patterns are weighted equally, which explains why the one-to-one means are the same to two decimals in the sensitivity analysis (unrounded:
scTensor 0.4417, Halpern's score 0.4423). Each setting is one simulation, so the 45 patterns are not independent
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
