# A Retrospective Benchmark Audit of Cell–Cell Interaction Inference from Single-Cell Transcriptomics

Koki Tsuyuzaki^1,2^ (ORCID: 0000-0003-3797-2148)

^1^ Data Science Core, Chiba University, 1-8-1 Inohana, Chuo, Chiba, Chiba 260-8670, Japan.

^2^ Omics AI Research Team, Advanced General Intelligence in Science Program (AGIS), TRIP Headquarters, RIKEN, 2-1 Hirosawa, Wako, Saitama 351-0198, Japan.

**Corresponding author:** Koki Tsuyuzaki (koki.tsuyuzaki@gmail.com)

---

## Abstract

**Background.** Methods that infer cell–cell interactions from single-cell transcriptomes look for a
ligand expressed in one cell type and its receptor in another, using a curated list of
ligand–receptor pairs. Benchmarks showing that new methods outperform earlier ones usually change
three things at once: the list, the scoring algorithm and
the evidence used to judge accuracy. We asked how much of the reported gains belongs to the algorithm.

**Results.** Keeping each paper's data and evaluation, we audited published comparisons. Of 60 peer-reviewed papers comparing methods on single-cell data, 22 did not state, in the material checked, which list was used; only 3 showed results with both each method's own list and a shared one. In reruns, the list explained two tools' reported lack of overlap, and a shared list
reversed the difference between two others. A literature benchmark passed through three papers: its labels covered only pairs the first
paper's methods had predicted, and the third paper's code added every evaluated pair to every list, which, in our reimplementation, alone raised the median area under the ROC curve from 0.64 to 0.77 on fixed labelled pairs. Of 906 claims that a
component improves a method, 24.4% were tested by switching it off, all else fixed. In our tests, two such components did no better than matched controls.

**Conclusions.** Reported gains in cell–cell interaction inference often cannot be credited to the component they are attributed to. Comparisons should report results with each method's own and a shared list,
and keep the evaluated pairs fixed.

## Keywords

Cell–cell communication; Ligand–receptor resource; Benchmarking; Single-cell transcriptomics; Spatial
transcriptomics; Data leakage; Ablation; Reproducibility; Research on research

---

## Background

A tissue works through signals passed between its cells: a ligand secreted or displayed by one cell binds
a receptor on another. Single-cell RNA sequencing measures which genes each cell expresses but not which
cells signal to which. Dozens of computational methods therefore infer likely interactions indirectly
[@li2026review; @cesaro2025review]. They take a curated list of known ligand–receptor pairs, ask whether
the ligand is expressed in one cell type and the receptor in another, and score each pair of cell types for
each ligand–receptor pair. Methods differ in the list they use, in how they score expression, and in
added components such as requiring every subunit of a multi-protein receptor, weighting by spatial
distance, or checking for a transcriptional response in the receiving cell.

Each new method is published with a benchmark showing that it outperforms earlier ones. Three things
usually change between the methods in such a comparison: the list of ligand–receptor pairs, the scoring
algorithm, and the evidence used to judge which predictions are correct. Because no experiment measures
interactions directly at scale, that evidence is indirect, for example interactions reported in the
literature, agreement with other methods, or spatial proximity. Such evidence can itself depend on the
lists or outputs being evaluated.

The size of the first problem is known. A systematic comparison that ran several methods with several
lists found that changing the list alters the predictions about as much as changing the method
[@liana2022]. A benchmark of spatial methods reported results both with each method's own list and with a
shared one, and the best-performing methods differed between the two settings [@ku2026spatial]. These studies answer the question "how much do
lists and methods matter on common data?". They do not tell us whether the conclusion a particular paper
drew, under that paper's own data, evaluation and wording, survives once the list and the evaluation
evidence are separated from the algorithm.

We therefore audited published comparisons one by one, keeping each paper's own claim, data and
evaluation. The design follows a reanalysis of recommender-system benchmarks that kept each study's
evaluation and added what the comparison had left out [@dacrema2019progress]. We asked four questions. How
much of a reported difference between methods is due to the ligand–receptor list? Is the evaluation
evidence independent of what the methods were given? When a paper credits a gain to a specific component,
did it switch that component off with everything else held fixed? And does the gain from a component depend
on which list is used?

## Results

### 1. Many comparisons do not state the ligand–receptor list, and few separate it

We first asked how published comparisons handle the list of ligand–receptor pairs. A comparison can run
every method with its own list (native lists), give every method the same list before running
(a shared list), or run each method with its own list and afterwards discard pairs outside a common set.
Only the second fully isolates the algorithm. The third fixes the evaluated pairs but not the input, so it
isolates the algorithm only for methods whose score for a pair does not depend on the rest of the list
(Section 2). Only reporting native and shared results side by side shows how much the list contributes.

Papers that compare at least two ligand–receptor-based methods on the same task came from two routes. The
literature search and screening gave 105 papers, of which 92 could be read in full and 13 only as abstracts;
78 were eligible. Many method papers compare the new method with existing ones without saying so in the title
or abstract, so we also checked the full text of the 99 papers of the component analysis (Section 4) whose
claims had been recorded as supported by comparison with other methods; 58 more were eligible. Of the 136
eligible papers, the main analysis covers the 101 that were peer reviewed and whose published version was
read in full; 31 preprints and one other record, two papers coded only from a preprint and one abstract-only record
are reported separately (Additional file 2). Two of the 31 preprints are versions of one study, and 9 are earlier
versions of peer-reviewed papers in the same table (8 of them in the main analysis); versions are kept as separate records and are not added across groups. Counted once per study, the 136 records are 126 studies. As fixed in the analysis plan, comparisons of methods that take
single-cell expression as input and comparisons of methods that take spatial data as input form separate
layers; a paper is counted in each layer in which it has a panel.

We coded each comparison panel from the paper's own words, with a verbatim quote, and never inferred the list
from a package default (Fig. 1). Three things were kept apart: a restriction of the input genes, the list of
candidate pairs each method received before inference, and the set of pairs on which outputs were scored
afterwards. A panel counts as using a shared list only if the material states that the same list of pairs was given to every method. This code records what a paper or its released material states. Whether the pairs actually given to the methods were identical is a separate question, which we answer only where we could inspect the inputs. A restriction of the genes alone does not count, because each method can still pair those
genes by its own list. "Not stated" means not stated in the material we could check. In the single-cell
layer (60 papers, 229 panels), the list was not stated in 66 panels (29%). The same list was given to every
method before running in 69 panels and native lists were used in 70. In 11 more panels a shared list was
stated for some methods and nothing for the others; 8 panels were partly shared, and in 1 only one method
received a merged list. Four panels showed native and shared results side by side. At the paper level, 22 of
the 60 papers stated the list in none of their panels. In 13 papers every panel used a list shared before
running, and in 6 more the stated panels did so and others were not stated; 3 papers reported native and shared
results for the same comparison. For none of the three could we confirm, from released code or input files, that
the pairs actually given to the methods were identical; the count rests on what the papers state. In the spatial layer (52 papers, 187 panels), the list was not stated in 86
panels (46%); 2 of these stated only a restriction of the genes. Twenty-four papers stated the list in none of
their panels, and 1 paper reported native and shared results for the same comparison. In 38 spatial panels some
methods received the shared list before running and the outputs of the others were restricted to it afterwards. Of the 152 panels without a stated list in
the two layers, the supplement was read for 118 and none exists for 10; it was not read for 14, and for 10 this
was not recorded. Of the 22 single-cell papers that stated the list in no panel, the supplement was read for 18
and none exists for the other 4; of the 24 such spatial papers, for 21 and 3.

These counts follow a second reading and a third pass, both made by AI agents that had to quote the source for
every code (Methods). All 217 panels first coded as shared, partly shared, restricted
afterwards or side by side were reread against these three questions, and 46 were recoded, 26 of them to not
stated. Most had a statement that covered another analysis, named only some of the methods, or concerned
genes and not pairs. One paper first counted as showing native and shared results side by side had given a
merged list to one method only, and two panels of other papers were found to show both. In a third pass we
obtained the supplements and released code of the 31 papers that stated the list in no panel and whose
supplement check had been recorded for none or only some of their panels (before this pass, 23 single-cell and 33 spatial papers stated the list in no panel). Of their 93 panels, 23 were recoded, all from statements in supplements or from released
comparison scripts: 6 to a list shared before running, 6 to shared with a restriction afterwards, 5 to shared for
some methods, 3 to partly shared, 2 to a merged list on one side and 1 to native lists.

<!-- FIGURE 1 -->

A shared list is not neutral either. In several comparisons the shared list was the proposing method's
own, for example CellCall's 1,141 pairs [@cellcall2021]. Reading the figures, legends and code of nine
frequently cited comparison panels showed how this works in practice. CellChat counted a competing tool's
prediction as a false positive when it detected only some subunits of a complex as recorded in CellChat's
own database [@cellchat2021]. The denominator of these rates was not stated, and the averaged datasets were
not independent: the supplementary information describes one of them as cells taken from another. In a framework that compared 13 lists by pairing each with three methods, no script for that comparison is
released. The evaluation code released for the framework's main benchmark attaches the accuracy labels only to
the pairs each method predicted; if the comparison of lists was scored in the same way, changing the list also
changed the set of pairs being scored [@esiccc2023]. The labels themselves come from external measurements,
which is a separate matter from whether the scored set was fixed. In another comparison, the text states that a shared list
increased the number of detected pairs for all methods, whereas the cited supplementary table shows no
change for one of them, and a second table shows a decrease for another [@dcjcomm2024].

We applied the same rules to our own earlier work. scTensor decomposes a dataset into several
communication patterns, whereas the methods it was compared with return a single score per interaction, so
the two kinds of output cannot be compared under identical conditions [@sctensor2023]. The 2023 paper
therefore matched each simulated true pattern to its closest scTensor pattern, and says so. Its comparison
measures whether a pattern resembling the truth can be produced, not superiority on a common scale. We reran the
released simulation code on the 30 settings shown in the paper's Figure 3, with the four score-based
comparators, and scored the outputs with the paper's own evaluation code. The figure plots one value per true
pattern: 45 patterns per structure, from 15 settings with one, three or five patterns each. In that unit, the
mean area under the precision–recall curve was highest for scTensor in both structures: 0.33, against at most
0.05 for any comparator, in the many-to-many settings, and 0.45 against 0.31 for Halpern's score, the next
best, in the one-to-one settings. Among the comparators we could run, this order agrees with the paper. The 45
patterns come from one simulation per setting and are not independent replicates. When each setting was
counted once instead, by averaging within settings first, the many-to-many result was unchanged (0.41 against
0.05), but the means of scTensor and Halpern's score became the same to two decimals in the one-to-one settings (0.44
each). Halpern's score was
strong in the settings with a single pattern (mean 0.81) and weak in those with three or five (0.31 and 0.21),
and single-pattern settings count for more when settings are weighted equally. scTensor ranked first in all
15 many-to-many settings and in 8 of the 15 one-to-one settings. The Matthews correlation coefficient was not
compared, because the comparators' binary calls come from permutation tests that we did not run.

### 2. Rerunning two comparisons: the list explains the result

Where the original code and data were available, we reran comparisons at the software versions current at
publication (Fig. 2). Reaggregating published tables from released data reproduced them exactly in every
case we could check. The distance enrichment scores of all 16 tools in a spatial benchmark [@liu2022]
matched once the distance between cell types was made symmetric. The literature-support counts of five
tools in CellCall's benchmark [@cellcall2021] matched, although two Fisher-test p-values in the text appear
to be swapped between tools (0.586 recomputed against 0.396 reported for CellPhoneDB, and the reverse for
CellChat).

**An absence of overlap that comes from the input data.** SingleCellSignalR reported that its predictions
and scTensor's shared no ligand–receptor pair on an example dataset [@scsr2020]. Rerunning
SingleCellSignalR at the version of the time reproduced its two published pairs exactly. The example
dataset, however, contained only 242 genes. Only three pairs from SingleCellSignalR's list could be
measured in it, against 84 for scTensor, and two pairs could be measured by both. None of the 14 pairs reported for scTensor is in SingleCellSignalR's list. Rerunning scTensor at the version of
the time with 20 random seeds selected 12 to 19 pairs; all 14 published pairs were among them in 3 of the 20
runs, and the rule that reduced the output to the 14 published pairs is not documented. In a simulation in
which each tool drew the published number of pairs (2 and 14) at random from what it could measure, at least
one shared pair appeared with probability 0.22, so the observed absence of overlap says nothing about the
algorithms. The original paper itself notes that a full
comparison was not possible. We did not rerun the two tools with a shared list on this dataset: only two pairs
could be measured by both, too few to compare scoring. The finding therefore rests on list membership and
measurability, and the scTensor simulation rerun of Section 1 is not a substitute for this comparison.

**A difference between two methods that reverses with a shared list.** Liu et al. compared methods by a
distance enrichment score: higher values mean that a method's predictions follow the expected spatial pattern
in a matched spatial section, with short-range pairs between cell types that lie close together and
long-range pairs between cell types that lie farther apart [@liu2022]. Candidate pairs are ranked by a
distance ratio computed from the spatial section; the tenth with the smallest ratios is the short-range tail
and the tenth with the largest the long-range tail, and a method is scored by how its predictions are
enriched in the short tail for near cell types and in the long tail for far ones. Their Methods state that
for most tools, SingleCellSignalR included, CellChat's database replaced the tool's own list, but the released SingleCellSignalR output was identical
to a run with SingleCellSignalR's own list. We ran CellChat and SingleCellSignalR with each method's own
list and with a shared set of 569 single-protein pairs present in both lists, on one intestinal sample.
With native lists, CellChat scored 0.199 higher than SingleCellSignalR on the full evaluation panel. This panel
holds 2,099 pairs: those in the CellChat table distributed by Liu et al., extended with SingleCellSignalR's
pairs, whose genes were detected in at least five spots and for which a distance ratio could be computed. With the shared list, given to both
methods before running, CellChat scored 0.277 lower. The difference reversed sign.

SingleCellSignalR cannot represent receptor complexes, so in our runs CellChat's list was given to it as its
1,010 single-protein pairs only. A difference can be split into a method part and a list part only when both methods receive identical
input, so we also ran CellChat on that single-protein subset and split that comparison alone. With CellChat on
its single-protein pairs and SingleCellSignalR on its own list, CellChat was ahead by 0.358 on the full panel.
Within each list the two methods differed by 0.031 (both on CellChat's single-protein pairs) and by 0.008 (both
on SingleCellSignalR's list). In both, CellChat was ahead. Their average, 0.019, is the method part, and the remaining 0.339 is the
list part. These values hold for this sample, this panel and these two lists. With identical input the
difference between the methods was thus +0.031, +0.008 and, on the 569 shared pairs, −0.277: the method
difference itself depended on the list. CellChat's own score was 0.160 lower
with its complete list than with the single-protein subset, which is why the two starting differences (0.199
and 0.358) are not the same; this change reflects everything that differs between the two lists and is not an
estimate of the effect of handling complexes. With the 569 shared pairs given to both methods, CellChat was
0.277 lower. Which method came out ahead therefore depended on which list both were given.

Restricting the evaluation to shared pairs after running is not the same as giving both methods a shared list
before running. CellChat limits the expression data to the genes in its list and smooths them over a
protein-interaction network among those genes, so its score for a pair changes with the rest of the list.
SingleCellSignalR scores each pair on its own, and its score on a restricted panel did not change with the list.
The restricted comparisons also depended on how the panel was built. On the full panel restricted to its 211
shared pairs, CellChat was ahead with native lists and with the shared list (by 0.131 and 0.124). On Liu et
al.'s original panel restricted to its 153 shared pairs, SingleCellSignalR was ahead under both (by 0.199 and
0.243). The original panel uses the authors' released distance ratios for 999 pairs of their CellChat table; the full
panel uses ratios that we recomputed with the authors' functions, with one random seed, for that table
extended with SingleCellSignalR's pairs. This is one sample, so we report point estimates only.

The size of these differences, but not their direction, also depended on which pairs were scored. Of the 999
names in the original panel, 196 are in neither method's list, so neither method can output them, and none of the released predictions of the two methods carries one. Each has the form of a ligand paired with one protein. For 192 of the 196 this protein could be traced by its gene to a subunit of a receptor complex that CellChat lists with that ligand; for the other four it could not, and they were removed all the same because the rule was membership in the lists. We identified these names from the two lists alone, removed them, re-ranked the remaining 803 pairs and scored
the same predictions again (a sensitivity analysis added after the results above). With native lists, CellChat's
lead on the original panel fell from 0.281 to 0.243 when each tail again held a tenth of the pairs (80), and to
0.143 when each tail kept its earlier size (99). With the shared list SingleCellSignalR stayed ahead (by 0.077,
0.044 and 0.033). On the full panel the same 196 names were removed: the native difference was 0.199, 0.162 and
0.176, and the shared-list difference −0.277, −0.235 and −0.407 (1,903 pairs remained). In the strict comparison the method part was
0.019, 0.013 and 0.041 and the list part 0.339, 0.333 and 0.312 (each triple in the order: panel as built,
tails of a tenth, tails of the earlier size). The reversal between native and shared lists therefore held on all
six evaluation sets, while the native difference on the original panel fell by 13% or by half, depending on the
tail size. 

A further check, also added after the results above had been seen, concerned how predictions are matched to
the panel. The original code matches a prediction to a panel row by the displayed name of the pair. A name can stand for
different genes on the two sides. For 15 names of the original panel that CellChat also displays, the distance
had been computed for other genes than those of CellChat's entry (for example TNFSF10 with TNFRSF10B in the
panel and with TNFRSF10A in CellChat), and 6 of them are among the released CellChat predictions. We therefore
built a key for each side from its own source, the genes used for the distance on the evaluation side and the
genes each method received on the prediction side, keeping direction and complex composition. Matched by this
key, CellChat's native lead on the original panel was 0.264 instead of 0.281, and 0.228 and 0.132 after the
196 names were removed. When the removal was also defined by genes (204 rows whose composition is in neither list, the 196 above and 8 more; 795 remain) the lead was 0.239 and 0.127. On the full panel, matching by key gave 0.157 with native lists
and −0.285 with the shared list, and 0.345 = 0.013 + 0.332 for the strict comparison. Under both ways of
matching, CellChat was ahead with native lists and behind with the shared list on every evaluation set that
covered a whole panel; on the two panels restricted afterwards to shared pairs (153 and 211 rows under either
definition) the order did not reverse, as described above. These are sensitivity analyses within one sample
(Additional file 2).

<!-- FIGURE 2 -->

### 3. One literature benchmark passed between three papers

Literature evidence is often treated as the most independent check available. We traced one such
benchmark, built for signalling from Sertoli cells to spermatogonial stem cells in the human testis, through
the three papers that used it (Fig. 3). We asked in each paper whether the evidence could depend on the
methods' inputs, in four ways: labels reused to train or tune a method; labels and inputs taken from the
same source; evaluated pairs chosen from the methods' own outputs; and evaluated pairs added to the methods'
lists. For the last we recorded three facts separately, because only the third is an addition: the evaluated
pairs were already in the list a method used; one list was specified for all methods; the evaluated pairs
were explicitly added to the lists.

CellCall built the benchmark by searching the literature only for the pairs that at least one of five tools
had predicted: 159 pairs, 79 of them judged supported [@cellcall2021]. Pairs that no tool predicted were
not in the curated table (159 rows, each selected by at least one tool), so the methods' outputs determined which
pairs were evaluated; whether a pair counted as supported was decided from the literature, pair by pair. The four comparators were run with
CellCall's own 1,141 pairs, which contain all 159 evaluated pairs; we found no statement that pairs were added
for the evaluation, and the comparison code was not released. DeepCCI reported the same 159 pairs with
identical labels and an identical CellCall column, and scored its own predictions and two new comparators only
within this set [@deepcci2023]. Its own list contains 106 of the 159 pairs as an entry
of the same composition and 47 more only inside an entry with additional subunits (153 in all). No list was specified for its
comparators, and no addition is stated. TFActProfiler states that its
evaluation follows the first paper's benchmark and that lists lacking the curated interactions were
supplemented [@tfactprofiler2026]. Its released code adds every pair of its label file, supported or not, to
all 13 lists, and scores list pairs absent from the label file as unsupported. This is the only explicit
addition among the three. The label file itself was not released, so we could not confirm that it holds the
same 159 pairs. None of the three papers states that the labels were used to train or tune a method, and we could not check
this further.

To see how much the addition matters, we reimplemented the third paper's evaluation on the testis data
packaged with CellCall, with the CellCall labels in place of the unreleased label file, 13 lists and a current signalling network. The reimplementation, the evaluation set of the released code and the fixed set
of the 159 labelled pairs were specified before any result was computed; the set of 101 pairs with a path to a
transcription factor was added at the first run, when its first results were available. The released code does two separate things that can favour a list:
it adds the evaluated pairs to every list, and it scores list pairs absent from the label file as
unsupported, so that each list is scored on a different set of pairs (467 to 3,284 pairs here). We separated
the two by also scoring every list on the same fixed set of pairs. The third paper adds to the ligand–receptor
score a term for the activity of transcription factors downstream of the receptor (the transcription-factor
term; Section 5). Without this term,
adding the evaluated pairs raised the median area under the ROC curve (AUROC; 0.5 is chance) over the 13
lists from 0.64 to 0.77 on the 159 labelled pairs, and from 0.61 to 0.71 on the 101 labelled pairs with a path
to a transcription factor. With the evaluation set of the released code, the median rose from 0.38 to 0.71.
On the fixed sets a pair for which a list gave no prediction was placed, tied with all other such pairs, below
every predicted pair, and predictions were matched to labels by gene composition (four labelled pairs involve a
receptor complex that the label table and the method write differently). These two rules were corrected after
the first run, which had given 0.62 and 0.73 on the 159 pairs (Section 5; Additional file 1).
The rise was largest for lists that lacked the curated pairs.

In this reimplementation the rise can be traced to which pairs a list allows the method to predict. We joined the outputs before and
after the addition by direction and gene composition. All 19,047 output rows before the addition, summed over
the 13 lists, were present afterwards with an identical score, and all 870 new rows were labelled pairs. After
the addition the labelled pairs had the same scores in every list, and restricting these scores to the pairs a
list had originally held reproduced that list's AUROC before the addition exactly, for all 13 lists. In this
sample and under these conditions the addition therefore changed no score; it changed which labelled pairs
received one. Of the 159 labelled pairs, 139 had a prediction after the addition. The other 20 were all
labelled as unsupported, and all had been selected in the original benchmark by SingleCellSignalR alone. Their
receptors (CCR3 in 10 pairs, CXCR1 and CXCR2 in 4 each, CLDN19 in 2) were each detected in 1 of the 159
receiving cells (that there are 159 cells and 159 labelled pairs is a coincidence), below the 1% expression filter set in our runs. These 20 pairs therefore sit at the bottom of the ranking whatever the score. Knowing only whether a pair had a prediction already gives an AUROC of 0.625 after the addition, so part of the distance between chance and 0.77 reflects which pairs can be predicted at all, not how the predicted pairs are ordered. "Unsupported" means that the original curation found no
supporting report; it does not establish that a pair is absent.

We then kept the outputs fixed and varied only the pairs that were scored (analyses added after the results above had been seen; the sets overlap and are not independent replicates). After the addition every list has the same AUROC on a fixed set, so each comparison below is between the 13 values before the addition and one common value after it. On the 139 pairs with a prediction,
a set chosen from the outputs, the median AUROC rose from 0.60 to 0.69. When each of the five original methods
was left out in turn and the pairs selected by the other four were scored, the AUROC rose in all 13 lists in each of the five cases; without SingleCellSignalR (94 pairs, 59 supported and 35 unsupported) it rose from 0.64 to
0.72. On the 58 pairs that at least two of the original methods had selected (46 supported, 12 unsupported),
the AUROC fell in 11 lists and rose in 2 (median 0.59 before, 0.53 after). With at least three methods (40 pairs, 7
unsupported) it fell from 0.61 to 0.44, and with at least four (19 pairs, 2 unsupported) from 0.76 to 0.53. These
sets hold few unsupported pairs and score different pairs from the full set, so we report the change of sign as
a sensitivity of the result to the evaluated pairs and not as a separate finding. The 101 pairs selected by one
method only are not the 101 pairs with a path to a transcription factor; 57 pairs belong to both (Additional file 2).

To see which rank comparisons carry the rise, we used the fact that the AUROC is the share of comparisons won: each
of the 79 supported pairs is compared with each of the 80 unsupported pairs (6,320 comparisons), and a comparison
scores 1 if the supported pair ranks higher, one half for a tie and 0 otherwise. We grouped the comparisons by
the number of original methods that had selected each of the two pairs. This number is a property of how the
evaluated pairs were chosen: used alone as a score, it already separates supported from unsupported pairs with
an AUROC of 0.73. The analysis is therefore a diagnostic of the evaluation set, added after the results had been
seen, and not a measure of prediction. Because a median cannot be split into parts, the split uses the mean over
the 13 lists, which rose from 0.633 to 0.767 (+0.134). The main analysis still reports the median, 0.64 to 0.77; the mean is used only for this split.
Comparisons of a supported pair selected by several methods with an unsupported pair selected by one method
(3,128 comparisons) contributed +0.140. The reverse comparisons (396) contributed −0.019, those in which both
pairs had been selected by several methods (552) −0.005, and those in which both had been selected by one method
(2,244) +0.018; the four parts add up to the change of every list. When only the 2,423 comparisons between pairs
selected by the same number of methods were scored, and the wins were divided by 2,423, the mean rose from
0.615 to 0.657 (up in 9 lists, down in 4). This asks a different question from the 58-pair set above, which
scores different pairs. Most of the rise thus came from comparisons between pairs that the original benchmark
had selected in different ways, but a smaller rise remained among pairs selected equally often, so the way the
pairs were selected does not account for all of it.

<!-- FIGURE 3 -->

### 4. Few component claims are tested by switching the component off

Section 1 concerned comparisons between methods. A paper can also credit its gain to a specific component,
such as a scoring rule, a multimer rule or a spatial term. The direct test of such a claim switches the
component off and keeps everything else, including the list and the evaluated pairs, the same. We coded 336
method papers for such claims (papers coded twice were merged claim by claim; Methods); 276 were
eligible, 38 uncertain and 22 excluded. As for the comparison papers, the main analysis covers the 195
eligible papers that were peer reviewed and read in full. For 6 of them the text read was the author's accepted manuscript in PubMed Central, and for 3 a preprint had been read first and every code was then checked against the published version. The 195 papers made 983 claims.
Seventy did not concern a component that could be switched off, and 7 could not be judged. That leaves 906
claims (Fig. 4).

Of these 906 claims, 221 (24.4%) were tested directly: the component was switched off, or replaced by its plain
alternative, with everything else fixed. Counting the 7 undeterminable claims as either all direct or all not
direct gives bounds of 24.2% and 25.0%. Rereading the direct tests in the original papers moved 17 claims out
of this class: 14 varied only the value of a parameter and 2 only repeated runs with different random seeds,
so that no condition had the component switched off, and 1 changed the null model together with the component
and was scored against the method's own output. One more was reported in a preprint but not in the
published text and became undeterminable. Before this recheck the rate was 26.4%. When a claim was
tested both directly and in a factorial design, it was counted once, as direct. Fifteen direct tests in eight
papers also crossed the component with something else: with other components or settings (7 claims), with
deliberately varied simulated data (4 claims), and, in one paper that predicts ligand–receptor pairs, with
four labelled sets of pairs that serve as its training and test data (4 claims). None crossed the component
with the list given to a method that infers interactions. The search for such designs among the direct tests
without a flag used the recorded descriptions, so these counts are lower bounds. Another 433 claims (48%) were supported
only by comparison with other methods, by a case study, or by an ablation that changed something else at the
same time, and for 252 (28%) we found no comparison at all. Only 16% were direct tests whose outcome measured
the benefit claimed, and 10% were direct tests whose evidence was independent of the methods' inputs. Of the
194 papers with at least one judgeable claim, 56% tested at least one claim directly and 0.5% tested all of
them. The 57 eligible records that were not peer reviewed (55 preprints and 2 other records) gave a similar direct rate (24.1% of 286 judgeable claims). One study has two preprint records, so these are 56 studies; with one record per study the rate was 24.6%. Fourteen records are
earlier versions of peer-reviewed papers (13 of them counted above); without them the rate was 24.0%. For four peer-reviewed
papers only a preprint could be read; they are reported separately (none of their 23 judgeable claims was
tested directly), and including them gives 23.8%. The 20 eligible
papers available only as abstracts gave 59 claims, none of which could be judged. Over all eligible strata together, 290 of 1,215 judgeable claims in 276 records were tested directly (23.9%); counting each study once, by its record in the highest-ranked stratum (Methods), 270 of 1,133 claims in 261 studies (23.8%). These two totals are sensitivity analyses and are not the main result (221 of 906).

Direct tests were commoner for some kinds of component than others. Claims about transport, diffusion or
competition (50%), graph or deep-learning models (44%) and cell-type specificity (33%) were tested directly most
often. Multimer and cofactor handling (0 of 20 claims), scoring by proximity alone (4%), prediction of new
ligand–receptor pairs (8%) and constraints on signalling direction (15%) were rarely tested directly.

<!-- FIGURE 4 -->

### 5. The gain from a component depends on the list and on the evaluated pairs

If the gain from a component depends on the list, a direct test under one list does not carry over to
another. We measured each component's gain twice: with each method's own list and with a shared list,
keeping the evaluated pairs the same (Fig. 5).

CellChat summarises each cell type's expression with Tukey's trimean, a robust average of the quartiles, rather than the mean
[@cellchat2021]. On the intestinal sample of Section 2, this choice raised CellChat's distance enrichment
score with its own list (by 0.075 on the original panel and 0.035 on the full panel) and lowered it with the
shared list (by 0.060 and 0.097). The sign of the gain therefore depended on the list. When the two panels were
restricted to the shared pairs, the gains were +0.195 and +0.151 on the original panel and −0.011 and −0.024
on the full panel; the restricted panels did not agree with each other either. These values match predictions to
the panel by displayed name, as the original code does. Matching by gene composition (Section 2) changed the scores of the run with the trimean and of the run with the mean: on the full panel the trimean score with CellChat's own list fell by 0.042 from the
matching alone, more than the gain of 0.035 measured by name. We therefore scored the trimean and the mean runs
again under the same matching and exclusion rules as in Section 2. By key, the gain with CellChat's own list was +0.062 on the original panel and +0.021 on the full panel, and with the shared list −0.060 and −0.073. Figure 5a shows the values matched by name (+0.075 and +0.035; −0.060 and −0.097); the values matched by key are in Additional file 2, and both sets come from the same two runs. On all
ten evaluation sets that cover a whole panel the gain was positive with CellChat's own list and negative with
the shared list under both ways of matching, but by key the own-list gain was below 0.01 on three of them (as low as 0.001), and no margin had been fixed for this score, so on those sets we cannot say that the sign differs. On the panels restricted afterwards to shared pairs
the two gains had the same sign. This concerns the change of one method's score with a component, which is a
different question from the change in the order of two methods in Section 2.

In the testis reimplementation of Section 3, the transcription-factor term did not raise the median AUROC on either
fixed set of pairs. Compared on the same evaluated pairs, its median change over the 13 lists was −0.010 on the
159 labelled pairs (range −0.044 to +0.024) and −0.030 on the 101 pairs with a path to a transcription factor.
After the evaluated pairs were added it was −0.054 and −0.077, the same in every list. An earlier version of
this analysis had given +0.077 on the 159 pairs without the addition. That value came from our own
implementation: it filled in the receptor of a labelled pair that had no prediction, so the term ranked such
pairs among themselves by the transcription-factor coefficient alone. With those pairs tied and nothing else changed, the same
runs gave −0.006; matching by gene composition accounts for the further change to −0.010 (Additional file 1). For one list only 14 of the 79 supported pairs had a prediction, which limits the
AUROC to 0.59, while the earlier handling gave 0.71. With the evaluation set of the released code, the term
also changes which pairs are scored (for CellCall's list, 687 pairs without the term and 355 with it), so the
changes computed that way (+0.223 without the addition and −0.069 with it) mix the component with the evaluated
pairs. With all evaluated pairs added in the notation the method reads, the 13 lists give identical results on a
fixed set. The pairs common to all 13 lists numbered only 10, too few to interpret a shared-list result.

<!-- FIGURE 5 -->

### 6. Three components tested against matched controls

The previous sections audited what papers did. We then tested three components ourselves, each against a
control that changes nothing else, and specified each experiment before its result was computed (Fig. 6).

**Spatial proximity.** Several methods weight an interaction by the distance between cell types. On one
spatial section (434 spots), we made predictions on one half and evaluated them on the other. A pair of cell
types was counted as interacting through a given ligand–receptor pair when neighbouring spots co-expressed
the ligand and the receptor more than the two cell types did on average; this label measures spatial
consistency, not function. Ligand and receptor expression alone, without coordinates, reached an AUROC of
0.62. Adding a distance weight changed this by −0.001, and distance alone gave 0.45. Distance between cell
types was negatively correlated with this label at the level of cell-type pairs (Spearman −0.44), because
the label rewards co-expression within a pair rather than closeness between pairs. An evaluation that rewards
closeness, such as the distance enrichment score of Section 2, would reverse the sign of the distance term.

**Multimer rule.** Many receptors are complexes of several proteins. Requiring every subunit to be expressed,
instead of any subunit, left single-protein pairs unchanged and removed 78% of the positive calls involving
receptor complexes. On the intestinal sample, it raised the distance enrichment score of the top 50
predictions from −0.006 to 0.082. Randomly removing the same number of complex calls, with 20 random seeds,
gave a mean of 0.042 (range −0.10 to 0.18). For the top 100 and top 250 predictions the rule scored below this
control's mean. The apparent gain cannot be separated from simply having fewer complex calls, and 70% of the
predictions that entered the top 50 under the rule were single-protein pairs.

**Receptor expression and cytokine response.** If receptor expression identifies the receiving cells, cell
types that express a cytokine's receptor should respond more when stimulated with that cytokine. A recent
atlas measured the transcriptomes of peripheral blood cells from 12 donors stimulated with 90 cytokines
[@oesinghaus2025cytokine]. With donors split into three folds, receptor scores from unstimulated cells of the
training donors ranked 20 cell types by their response in the held-out donors almost at chance: the fraction
of cell-type pairs ordered correctly was 0.50–0.52 for all four lists, where 0.5 is chance. Two sensitivity
analyses added after this result was seen, one requiring at least 50 cells per sample and one that also
removed each cell type's response common to all cytokines, gave 0.52–0.54. The multimer rule changed this fraction by
−0.019 to +0.020 per fold, within the margin of ±0.02 fixed in advance as no meaningful difference.

<!-- FIGURE 6 -->

### 7. What the benchmarks reward

The cases above suggest that some benchmarks reward a list for containing the evaluated pairs rather than for
scoring them well. Across the 13 lists of the testis reimplementation, the fraction of the 159 labelled pairs
present in a list tracked its AUROC (Spearman 0.91 with the evaluation set of the released code), whether or
not those pairs were labelled as supported: the difference between the coverage of supported and unsupported
pairs showed little association (Spearman 0.12), although 13 lists give little power to detect one (Fig. 7a). On the fixed sets, where a pair missing from a list receives the
lowest score, the association remained (0.89 on the 159 labelled pairs and 0.71 on the 101 pairs
with a transcription-factor path). With the released evaluation set, the farther a list was from CellCall's own list, measured as the fraction
of pairs not shared, the larger the change in AUROC when CellCall's list was used instead (Spearman 0.64 for
the 12 other lists); on the fixed sets this association was weaker (0.53 and 0.28; Fig. 7b). These
correlations describe one dataset and 13 lists. Coverage here counts a labelled pair as present when a list holds an entry of the same composition, which is also how predictions were matched. When a labelled pair was also counted as present if it is part of a larger complex in the list, the count changed in 5 lists (for example from 76 to 112 for CellChat's database) and the coefficients between coverage and AUROC fell from 0.91, 0.89 and 0.71 to 0.65, 0.65 and 0.47 (released evaluation set, 159 pairs, 101 pairs). Counting instead a list entry that is part of a labelled pair changed 6 lists by one pair each and left the three coefficients as they were. The association is therefore strongest under the definition by which predictions are matched. With that qualification, the correlations indicate that coverage of the evaluated pairs is associated with the score; they are not evidence that labels were reused for training. Fig. 7c collects all 13 cases in which
a component's gain was computed with both native and shared lists. Only four of them compare the two gains
with the evaluation set held fixed: the four evaluation sets for CellChat's trimean. In two of these four the
gains differed in sign. The other nine are shown but do not support such a comparison. For the
transcription-factor term the shared list holds only 10 pairs when nothing is added. After the addition all lists give identical results on a fixed set of pairs. With the evaluation set of the released code the two gains still differ after the addition: the median change from the term was −0.069 for the 13 lists and −0.131 for the list made of the 10 common pairs plus the added pairs. In that evaluation set the scored pairs change together with the term, so this difference cannot be credited to the list. For the multimer rule in the cytokine experiment the shared-list gain is zero
by construction: the 25 cytokines whose receptors all four lists share have only single-protein receptors there.

<!-- FIGURE 7 -->

### 8. A separate code audit: evaluation labels in a model's input

The cases above concern the list and the evaluated pairs. Released code can also show a dependence that the
text of a paper does not state. In the third pass of Section 1 we read the comparison script of GRAIL-Heart, a
graph neural network for spatial data that classifies the edges between neighbouring spots
[@grailheart2026]. Everything in this section was added after all other results had been seen, and it describes
the released code at one commit. Whether this is the code that produced the published values is not
established, and the reruns below did not reproduce the published values of the proposed method. The public data hold six heart sections, which we rebuilt into graphs with the released code.

In the code, an edge is labelled positive if at least one ligand–receptor pair of the list is expressed above a
threshold at its two spots. The label is therefore a property of an edge computed from the expression data, not
an external truth about a pair, and 97% to 99.99% of the edges of a section are positive. The same binary value
is given to the proposed model as the type of the edge, at training and at evaluation, and the model holds a
separate set of attention weights for each type. On a small graph and on whole sections, the edge type that
reached the model equalled the label for every edge. One list serves all methods in the script, so the panel
keeps its code of Section 1 (a list shared before running): sharing the list does not prevent the labels from
entering one method's input.

We reran the two released scripts on the public sections with the evaluation labels held fixed (30 epochs as
released; Fig. 8). The two scripts use different sections and are reported separately. The released ablation script, which corresponds to the article's comparison of one and two edge types, trains on two sections and reports the AUROC on a validation section (left ventricle). The same section selects the epoch, so these are validation values and not test values. The article's control there is a model with a single edge type; it has 2,304 fewer
parameters than the two-type model, so that comparison changes the architecture as well as the input. We
therefore added a control in which only the input differs: the same two-type model trained with the edge type
set to zero for every edge. Over 8 seeds the mean AUROC was 0.81 (range 0.68 to 0.89) with the labels as edge
type, 0.72 (0.62 to 0.80) with the all-zero input and 0.70 (0.56 to 0.81) for the single-type model; the
setting with the labels was the highest in all 8 seeds. The benchmark script trains on three sections and reports the AUROC on a held-out test section (right atrium; 302 negative edges among 45,568). Over 4 seeds the mean AUROC of the proposed model was 0.94 (range 0.87 to 0.99) as released and 0.65 (0.50 to 0.73) when trained with the all-zero input. The four neural comparators of the same runs, which do not read the edge type, had means between 0.81 and 0.84 (single runs 0.79 to 0.88). In each of the 4 seeds the proposed model
ranked first of the five neural models as released and last with the all-zero input, while the values of the comparators were equal in both conditions to four decimal places. Setting the edge type to zero only at
inference, with weights trained on the labels, gave a mean of 0.63; this value also reflects an input the model had never
seen and is a different quantity from retraining. Seeds are repeated trainings on the same sections, not
biological replicates.

These reruns have limits that we could not yet remove. The measurements we added to the released loops create
one more data iterator per evaluation, which may change the sequence of random numbers used afterwards; a check
of whether this alters the training runs was started and is not complete. Each section has its own 2,000
selected genes, so a given input column holds different genes in different sections (the first training
section and the test section share 522 gene names, 6 of them in the same column); the effect of this on the
ranking of the models has not been measured. The released comparison scripts train for 30 epochs, and the
200-epoch training of the final model was not repeated.

The published values cannot be tied to these reruns. The two AUROC values of the published edge-type ablation (0.586 for one edge type and 0.862 for two) agree after rounding with a result file in the repository; our reruns with the released seed gave 0.62 and 0.88. In the published benchmark table the AUROC of the proposed method is 0.9425. The released
test file of the final model holds 0.942547; the result file of the benchmark script holds 0.9765 for the
proposed method, and the six comparator rows of the published table (four neural models and two rule-based scores, described below) agree with that file. How the published
value was produced is therefore not established. If one of the six rebuilt sections was evaluated on all its
edges, the accuracy, precision and recall in the final-model file are consistent with only one section, labelled SP in the data files (6 negative edges among 54,974), and the comparator values with the right-atrium section. We do
not conclude from this that the rows of the published table were scored on different edges, and we did not
measure how much of the published value depends on the label input; the published 0.9425 and the rerun value
0.65 come from different sources and are not to be subtracted. Under the same assumption, a reference that
calls every edge positive would reach an accuracy of 0.99989 and an F1 of 0.99995 on that section, above the
0.99936 and 0.99968 in the file, whereas its AUROC would be 0.5 against 0.94 in the file; accuracy and F1 are
uninformative at this class balance, and the AUROC is not explained by it.

Two comparators in the benchmark script are the authors' own approximations of CellPhoneDB and CellChat, not
the official tools. The script looks up their genes by the column names of the first section, which differ
from those of the test section. Run as released, it reproduced the published values of the two approximations
(0.62 and 0.43); with the test section's own names the values became 1.00 and 0.77. The first equals 1 because
that score and the label are computed from the same expression values and the same pair table. These numbers
say nothing about the performance of CellPhoneDB or CellChat. For this panel the audit table records, as
separate entries, that one pair table serves all methods, that the scored edges are fixed inside the released
script, that the identity of the scored edges across the rows of the published table is not confirmed, and
that the labels enter the input of the proposed model (Additional files 1 and 2).

<!-- FIGURE 8 -->

## Discussion

Published comparisons of cell–cell interaction methods rarely separate the ligand–receptor list and the
evaluation evidence from the algorithm. Where we could separate them, the conclusion changed or could no
longer be interpreted: an absence of overlap between two tools came from the input data, the sign of a
difference between two methods depended on the list, and, in our reimplementation of a literature benchmark, adding the evaluated pairs to every list raised the score on the labelled pairs without changing the score of any pair; the direction of this change depended on which labelled pairs were scored. In a separate audit of the released code of one further method, the evaluation labels were also an input of the proposed model, and blocking this input lowered the model's rank in our reruns; we could not link that code to the published values. Claims that a specific component improves a method were tested by switching
that component off in about a quarter of cases, and in our own tests two such components added no more than
a matched control.

### Relation to earlier comparisons

Earlier systematic comparisons showed on common data that lists matter as much as methods [@liana2022],
and that the best-performing spatial methods differ between native and shared lists [@ku2026spatial]. Our audit adds three
things. First, it follows individual published claims and shows that the list can account for the specific
conclusion a paper drew, not only for variation in general. Second, it shows that evaluation evidence can
travel between papers and acquire new dependence on the methods' inputs along the way: the testis benchmark
was assembled from the pairs that five tools selected in one paper, reused without change in a second, and finally combined with code that adds
the evaluated pairs to every list. Third, in the one case where we could compare a component's gain between lists on fixed evaluated pairs, the
gain differed in sign in two of four evaluation sets, so a component tested under one list has not thereby been
tested under another.

These findings concern the specific claims audited. They do not show that any method is inferior or that
any component is ineffective, and we make no inference about authors' intentions. Several of the papers
disclosed the choices we examine; disclosure makes a comparison checkable, but does not by itself make
its outcome attributable to the algorithm.

### Recommendations

1. Report results with each method's own list and with a shared list for the same comparison, and name the
   shared list.
2. Keep the set of evaluated pairs fixed across all conditions of an ablation and across methods.
3. Do not score pairs that were never examined as negatives, and do not search the literature only for
   predicted pairs.
4. Release evaluation labels with their source, the rows used and the date.
5. Report a component's gain under at least two lists.

### Limitations

- Of 3,806 search records, 2,335 were not screened, so the paper counts describe the screened literature only.
- Screening and full-text coding were done by AI agents with verbatim quotes and were spot-checked against
  our manual audits. They were not independently double-coded by human reviewers.
- The rerun comparisons and the proximity and multimer experiments each use a single sample or section, so
  no confidence intervals are given.
- The testis reimplementation used a packaged 366-cell subset and a current signalling network in place of
  inputs that were not released, so it is a reimplementation, not a reproduction.
- Two sensitivity analyses of the cytokine experiment were added after the main result was seen.
- Restricting the evaluation to shared pairs after running gave opposite answers on two panels that differed in
  their pairs and distance ratios, so we do not use such a restriction alone to separate the algorithm from the
  list.
- The scTensor rerun used one simulation per setting and four of the eight comparators. The decompositions were
  computed with a current version of nnTensor; only the evaluation step used the version of the time.
- The recount of both literature populations, the resolution of duplicated papers, the cross-check that added 58
  comparison papers, the recheck of direct tests and of the versions read, and the display of the fixed evaluation
  sets in Fig. 7 were added after all results had been seen; no eligibility or evaluation rule was changed.
- "Not stated" describes the material we could check. Of the 152 panels of the two main layers without a
  stated list, the supplement was read for 118, none exists for 10, it was not read for 14, and for 10 this was
  not recorded.
- The shared-list codes were reread after the first analysis, by AI agents with verbatim quotes. In the third
  pass comparison scripts were found for 11 of 31 papers; elsewhere a list handled in code but not described in
  the text is coded as not stated. A shared list is counted from what a paper states; whether the pairs given to
  the methods were identical was not demonstrated for the papers counted as showing native and shared results.
- Versions of one study were identified by AI agents from titles, authors, repositories and reported values. Two
  preprint records of one study were coded differently on three of five matched claims; the later version
  represents the study, and the earlier record is kept and flagged.
- The sensitivity analyses of the evaluation candidates and of the matching on the intestinal sample were added
  after the results had been seen, on one sample.
- In the testis reimplementation, the treatment of pairs without a prediction and the matching by gene
  composition were corrected after the first results had been seen; the earlier values are reported next to the
  corrected ones. The alternative sets of scored pairs were chosen after the results had been seen, overlap one
  another, and in part hold few unsupported pairs; that the addition changed no score was shown for one
  scoring method on one sample.
- For four component papers and one comparison paper only a preprint could be read, and the panels of one more
  comparison paper were coded from a preprint and not checked against the published version; they are outside
  the main analysis. The published version of three others was checked from the publisher's web page without the
  supplement.
- The full panel of the intestinal sample was built from a pair table that is not identical to the union of the
  lists given to the methods, and no equivalence margin had been fixed for the distance enrichment score.
- The audit of labels entering a model's input concerns the released code of one method at one commit. The run
  behind the published benchmark value could not be identified, the reruns used 4 or 8 seeds and the 30 epochs of the released comparison scripts, the test section has few negative
  edges, and the training of the final model (200 epochs in the released configuration) was not repeated. Whether the measurements added to the released loops changed the random-number sequence of training, and how the mismatch of gene columns between sections affects the ranking, were still being checked when this version was written (Section 8).
- Several original inputs could not be obtained, including large files missing from code repositories, cell
  annotations and label files, and one framework's comparison of 13 lists could not be recomputed because its
  evaluation data were unavailable.

## Conclusions

Gains reported for new cell–cell interaction methods often reflect the list of ligand–receptor pairs and the
way the evaluation was built, rather than the component credited with them. Reporting each comparison with
native and shared lists, and keeping the evaluated pairs fixed, would let readers see which part of a gain
belongs to the algorithm.

## Methods

See Additional file 1 for full detail; this section states what is necessary to interpret the results.

**Pre-specified analysis plan.** The populations, coding rules, quantities and decision margins were fixed
in a versioned plan before any result was computed. Each later addition was dated in the plan's revision
history together with the results that had been seen when it was made; post hoc additions (sensitivity
analyses, recounts, the second and third readings of how the lists were handled, the matching by gene composition
on the intestinal sample, the correction of the scoring in the testis reimplementation, and the analyses of what the rise in that reimplementation consists of, and the audit of the released code of GRAIL-Heart) are labelled as such
in the text or listed in Additional file 1. The plan was not deposited with an external pre-registration service; we
therefore describe it as pre-specified, not as a pre-registration.

**Populations and search.** We managed two populations separately: papers that compare at least two
ligand–receptor-based methods on the same task, and papers that propose a method component. PubMed and
Europe PMC searches of titles and abstracts returned 3,806 unique records. A rule-based prioritisation selected
1,471 for title and abstract screening. Full texts, Methods, supplements and code of the selected papers and of
a seed list of known methods were then read, as far as they could be retrieved. As fixed in the analysis plan,
the main analysis of each population includes only eligible papers that were peer reviewed and read in full;
preprints, other publication types and papers available only as abstracts are reported separately. We record
the publication type of each study and the version actually read as separate items. Where a peer-reviewed
paper had been read as a preprint, we obtained the published version and checked every code against it (three
papers); where the published version could not be obtained, or the
comparison panels were not checked against it, the paper is reported separately (four component papers, two
comparison papers). Preprints and published versions of the same method are separate records. Records are grouped into strata by publication status and by the version read, ranked in this order: peer reviewed and read in full (the main analysis); peer reviewed but read only as a preprint; preprints and other publication types; abstracts only. The main analysis does not add counts across strata. Two sensitivity analyses do count all eligible strata of the component claims together, once with every record (276 records, 290 of 1,215 judgeable claims direct) and once with each study represented by its record in the highest-ranked stratum (261 studies, 270 of 1,133); the denominators are judgeable claims, and the main result remains 221 of 906. Because the search for comparison papers depended on titles and abstracts, we
also checked, after the first analysis, the full text of every component paper whose claims had been recorded
as supported by comparison with other methods and that was absent from the comparison population (99 papers);
each was judged against the same eligibility definition, with a verbatim quote, and the panels of the eligible
ones were coded in the same way. In the comparison population, the input of the compared methods was coded per
panel (single-cell expression, spatial data, bulk expression or unclear); the plan treats spatial input as a
separate layer, and the few bulk-input and unclear panels are tabulated but not interpreted. Four component papers had
been coded in two batches, and one had a second row under another identifier. Their claims were matched one by one; where the codings differed, we kept the
coding made with the more complete source (for example, with the supplement), and one paper whose
"interactions" were links between neighbouring spots without any ligand–receptor signal was moved from
eligible to uncertain after rereading its full text (Additional file 1).

**Coding.** For each comparison panel we coded the handling of the ligand–receptor list as native lists, a
shared list given before running, native lists restricted afterwards to a common set, a mixture within one
panel, partial harmonisation, native and shared results side by side, or not stated in the material checked. A shared list requires a
statement that the same list of pairs was given to every method; a restriction of the input genes, a shared
list stated for only some methods and a merged list given to one method are coded separately. Every code required a
verbatim quote; nothing was inferred from package defaults. Whether the supplement had been checked is
recorded for each panel coded as not stated. For each component claim we coded the evidence as
a direct ablation (the component switched off, everything else fixed), a factorial design (the component
crossed with the list or the data), a confounded comparison (other methods only, a case study, or an
ablation that also changed something else), no comparison found, undeterminable, or not applicable. The
direct rate is the share of direct and factorial claims among determinable claims; its bounds count the
undeterminable claims as all direct or all not direct. A claim tested both directly and in a factorial design
is counted once, as direct; such claims are flagged, were checked individually against the paper, and are
classified by what the component was crossed with (the list, deliberately varied data, or other components).
A comparison of parameter values or of repeated runs, with no condition in which the component is switched
off or replaced, is not a direct test; all direct codes were screened for such cases and the candidates reread. For each evaluation we coded four ways in which the
evidence could depend on the methods' inputs (labels reused for training or tuning; labels and inputs from
the same source; evaluated pairs chosen from the methods' outputs; evaluated pairs added to the lists, recorded apart from
prior listing in a database and from the use of one list for all methods) as confirmed,
ruled out or unresolved (not assessed where a route does not apply, as for the paper in which a benchmark
originates), and never read an unresolved route as absent.

**Reruns and reaggregation.** Original code was run from unmodified copies at the version current at
publication, in isolated software environments, with every change needed to run it documented: CellChat
v1.0.0; scTensor 1.0.12 with LRBase.Hsa.eg.db 1.1.0 and nnTensor 1.0.1; CellCall at commit c40f1e6; and
SingleCellSignalR with the scoring function of the time. GRAIL-Heart was run at commit b876f4c with the released training and evaluation procedures and a fixed file order. Between the two-type models that we compare, only the edge-type input was varied; the article's single-type control also differs in its number of parameters. In one separate analysis the gene names used by the two rule-based approximations were changed. Each value is labelled as reported, read from a
figure, reaggregated from released data, rerun, or reimplemented.

**Separating the list from the algorithm.** For two methods A and B and their lists a and b, let S(A, a)
denote the score of method A run with list a. The native difference is S(A, a) − S(B, b). The shared-list
difference is S(A, h) − S(B, h), where h is the set of single-protein pairs present in both lists. When all
four combinations of methods and lists can be run on identical input, the average of the two within-list
differences, [S(A, a) − S(B, a) + S(A, b) − S(B, b)]/2, is the method part of the native difference, and the
remainder is the list part. Because SingleCellSignalR cannot represent complexes, list a was taken as the
single-protein subset of CellChat's list for both methods, and CellChat was also run on that subset; the
decomposition with CellChat on its full list is not reported. A shared list given before running (h) is
distinguished from restricting the evaluated pairs to h after running. For a component, the gain is the score with the component minus the score without it, measured
with native lists (ΔN) and with the shared list (ΔH) on the same evaluated pairs.

**Testis reimplementation.** We reimplemented the evaluation of TFActProfiler's comparison of 13 lists on
the 366-cell testis subset packaged with CellCall, using the CellCall labels for 159 pairs, the lists
distributed with LIANA, and a current OmniPath signalling network. The design crossed adding the evaluated
pairs to each list (yes or no) with the evaluation set: as in the original code (each list's pairs joined to
the labels, with list pairs absent from the labels scored as unsupported, so the set differs between lists),
the 159 labelled pairs, or the 101 labelled pairs with a path to a transcription factor. On the two fixed sets
every list is scored on the same pairs. A pair for which the method gave no output receives one common value
below every output, assigned at the last step and without reference to the labels; under the
transcription-factor term the same holds for an output whose receptor has no path to a transcription factor.
Outputs and labels are matched by a key that keeps direction and the composition of each side, and the
evaluated pairs are added to a list in the method's own notation. The first version of the analysis matched by
name, added the pairs as written in the label table, and applied the transcription-factor coefficient to pairs
without output; its results are kept under a separate name (Additional files 1 and 2). To see what the rise after the addition consists of, the saved outputs before and after the addition were joined by the same key, and the AUROC was recomputed with the outputs fixed on alternative sets of scored pairs: the pairs with a prediction after the addition, the pairs selected by four of the five original methods with each method left out in turn, and the pairs selected by at least two, three or four of them. These changes, the key
matching for the intestinal sample and the third reading pass were made after the earlier results had been seen.

**Targeted experiments.** The proximity and multimer experiments used the human intestinal sample A3 of Liu
et al. [@liu2022]: its single-cell data, its matched spatial section and the authors' scoring functions. In
the proximity experiment, predictions from one half of the section, split at the median x coordinate, were
evaluated on the other half in both directions. In the multimer experiment, the random-thinning control
removed, within each pair of cell types, as many receptor-complex calls as the rule removed, over 20 random
seeds. The cytokine experiment used the publicly released pseudobulk profiles of the cytokine atlas
[@oesinghaus2025cytokine], 20 cell types, the 78 cytokines whose receptor genes appear in the lists, and a fixed three-fold split of the
12 donors. A cell type's response to a cytokine was the mean pairwise similarity, across held-out donors, of
its expression change from the unstimulated sample, computed on genes outside all ligand–receptor lists. The
concordance is the fraction of cell-type pairs whose order by receptor score matches their order by response,
with ties counted as one half.

**scTensor simulation rerun.** The released simulation code of the scTensor 2023 paper [@sctensor2023] was run
unchanged on its 30 simulation settings (3–30 cell types, 1, 3 or 5 patterns, one-to-one or many-to-many
structure), one simulation each, with scTensor run five times and the run with the lowest reconstruction error
kept, as set in the released code. The four comparators that require 1,000 permutations were not run because of
their computing time; the four score-based comparators were. The released evaluation functions were then run
unchanged on the saved outputs. Because a later change in nnTensor stops them, that step used nnTensor 1.1.5,
the version current when the code was written; the decompositions used nnTensor 1.4.0. The evaluation code
matches each true pattern to the scTensor pattern with the highest area under the precision–recall curve and
rounds that area to two decimals. Our own reimplementation, without rounding, gave identical values after
rounding. The primary summary is the mean over true patterns, as plotted in the paper; the mean over settings is
a sensitivity analysis.

**Statistics.** Analyses with fewer than five independent units report point estimates only. A difference within ±0.02 in the area under the ROC curve or in the fraction of correctly ordered pairs was
fixed in advance as no meaningful difference. No such margin was fixed for the distance enrichment score, for
which we give point estimates without that judgement. Areas under the ROC curve count ties as one half
and are undefined when all labels are equal. All quantities were implemented once and tested against hand
calculations.

**Use of AI agents in the audit.** Title and abstract screening, full-text coding of both populations, and
the collation of comparison panels were carried out by AI agents instructed to quote the source for every
code. The author spot-checked these outputs against manual audits of the lead cases. This is not double coding
by independent human reviewers, and no agreement statistics between human coders are reported.

## Supplementary information

The submission carries two additional files. Each is cited in the text at the point where it is used.

**Additional file 1.** `supplementary_methods.pdf` (PDF).
*Supplementary Methods.* Search and screening, coding definitions with examples, reruns and their software
environments, the analysis plan and its dated additions, details of the targeted experiments, and per-case
audit notes.

**Additional file 2.** `supplementary_tables.xlsx` (XLSX).
*Supplementary Tables.* The audit table of lead cases, the coded comparison panels and papers, the coded
component claims and their rates, the evaluation-evidence ledger, and the numerical results of the reruns
and experiments.

## Abbreviations

AUROC: area under the receiver operating characteristic curve; CCI: cell–cell interaction; LR:
ligand–receptor; PBMC: peripheral blood mononuclear cell; ROC: receiver operating characteristic; scRNA-seq:
single-cell RNA sequencing.

## Declarations

**Ethics approval and consent to participate.** Not applicable. This study reanalyses publicly available
data and involves no new experiments on humans or animals, and no human participants, human material or
human data were collected by the author.

**Consent for publication.** Not applicable. This manuscript contains no data from any individual
person.

**Availability of data and materials.** All analysis code, the pre-specified analysis plan, per-case audit
reports and numerical outputs generated in this study are available in the rba-experiments3 repository,
`https://github.com/kokitsuyuzaki/rba-experiments3`. The data analysed are publicly available: the human
intestinal sample A3 of Liu et al. (spatial section GEO GSM4797918; processed data Zenodo,
`https://doi.org/10.5281/zenodo.7125650`), the testis data packaged with CellCall (originally GEO GSE106487),
the cytokine atlas pseudobulk profiles released with Oesinghaus et al. [@oesinghaus2025cytokine], and the
scTensor simulation code (`https://github.com/rikenbit/scTensor-experiments`). No new data were generated.

**Competing interests.** The author developed scTensor, one of the methods whose published comparison is
audited here. The author declares no other competing interests.

**Funding.** This work was supported by JSPS KAKENHI (grant numbers 23K11312, 24K02011 and 24K21269) and
JST A-STEP (grant number JPMJTR25UJ). Neither funder had any role in the design of the study, in the
collection, analysis or interpretation of the data, or in writing the manuscript.

**Authors' contributions.** K.T. is the sole author. K.T. conceived and designed the study, performed
the audit and all analyses, prepared the figures and tables, and wrote the manuscript. K.T. read and
approved the final manuscript.

**Acknowledgements.** The author thanks the Data Science Core, and in particular Tomoyuki Nezu, for
providing the AWS computing environment used for this study.

**Use of generative AI and AI-assisted technologies.** ChatGPT (model 6.2 Sol) was used to draft the
analysis plan, review intermediate outputs and generate work instructions. Claude Code (several Claude
models, including Claude Opus 5) was used as a coding agent to implement environments, data handling,
reruns, metrics, statistics, figures and reports, and as the agents that screened and coded the literature
described in Methods. No AI system is an author. The author read the full manuscript, approved the research
direction, the populations and the principal decisions, cross-checked the reported numbers and figures
against the output files, read and verified the code, and is fully responsible for the content, including its
accuracy and integrity.
<!-- Add the sentence on the independent language-model review of the manuscript only after that review has been carried out. -->
