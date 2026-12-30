# Manuscript figure legends

Main figures only. Each legend is the final text for the figure of the same number in
`manuscript/figures/`; the numbers in every panel are written to
`manuscript/tables/figure_source_data/fig<N>_<panel>.tsv` by the generating script
`scripts/figures/make_manuscript_figs.py`.

Every figure is saved as PNG (600 dpi), SVG and PDF at a fixed width of 180 mm. Colours are the
Okabe-Ito colour-blind-safe palette, supplemented by hatching and distinct markers.

## Figure 1

Figure 1 | How published comparisons of cell–cell interaction methods handle the ligand–receptor list.
(a) Selection of papers that compare at least two ligand–receptor-based methods on the same task: search
records, records screened by title and abstract, papers found by screening and read in full or only as abstracts,
component papers recorded as compared with other methods and checked afterwards in full text, eligible papers, and the
eligible papers that were peer reviewed and whose published version was read in full (main analysis; log
scale). (b) Handling of the list in the comparison panels of the main analysis, coded from a verbatim quote,
separately for comparisons of methods that take single-cell expression as input (229 panels, 60 papers) and
of methods that take spatial data as input (187 panels, 52 papers); a paper is counted in each layer in which
it has a panel. A shared list means that the material states the same list of pairs for every method; a
restriction of genes alone, and a shared list stated for only some of the methods, are shown separately.
"Not stated" means not stated in the material that could be checked; of these 152 panels the supplement was
read for 118, none exists for 10, it was not read for 14 and this was not recorded for 10. (c) Papers classified from their panels within
each layer. A list shared before running is separated from sharing that includes a restriction after running or a mixture.
"Partly shared": the material states a shared list for some methods and their own list for the others, or, in
three panels, a merged list for one method. "Mixed within panel": some methods received the shared list before
running and the outputs of the others were restricted to it afterwards. Five bulk-input and
five unclear panels, preprints, two papers coded only from preprints and one abstract-only record are tabulated in
Additional file 2.

---

## Figure 2

Figure 2 | Reruns and recomputation of published comparisons. (a) Values recomputed from released data
against the published values: distance enrichment scores of 16 tools in the spatial benchmark of Liu et
al. (circles) and literature-support rates of five tools in the CellCall benchmark (squares); the dashed
line is identity and the axes cover all 21 points. (b) Difference in distance enrichment score between CellChat and SingleCellSignalR on
one intestinal sample, with each method's own list (solid) and with a shared list of 569 single-protein
pairs present in both lists and given to both methods before running (hatched), on four evaluation panels:
the 999 pairs of the original study (with the authors' released distance ratios) and its 153 pairs in the shared
list, and 2,099 pairs of that table extended with SingleCellSignalR's pairs (distance ratios recomputed
with the authors' functions, one seed) and its 211 pairs in the shared list. Restricting a panel to the shared
pairs after running is not equivalent to running with the shared list. One sample; point estimates. (c) Ligand–receptor pairs behind the published absence of overlap between
SingleCellSignalR and scTensor on an example dataset of 242 genes: pairs from each tool's list that
could be measured in the dataset, pairs selected in our rerun, and pairs in the published table. For scTensor the
rerun bar is the median over 20 random seeds and the line the range (12–19 pairs); all 14 published pairs were
selected in 3 of the 20 runs. The probability 0.22 comes from a simulation in which the published numbers of pairs
(2 and 14) were drawn at random from the measurable pairs.

---

## Figure 3

Figure 3 | A literature benchmark of signalling from Sertoli cells to spermatogonial stem cells, traced
through the three papers that used it. (a) Ways in which the evaluation evidence could depend on
what the methods were given, coded for each paper as confirmed, unresolved or not assessed from the text,
supplements and released code. In the third column the methods' outputs determined which pairs were evaluated;
the labels were assigned from the literature; for the third paper this rests on its statement that the evaluation
follows the first paper's benchmark. "Labels and inputs from one source" is confirmed for the second paper because
its rows and labels are identical to the first paper's table. A pair counts as already in a list when the list has
an entry with its ligand and all its receptor subunits (for the second paper, 153 of 159; 106 as an entry of the
same composition). The last three columns are separate facts (blue marks a fact that is not
itself a dependence): the evaluated pairs were already in
the list used; one list was given to all methods; the evaluated pairs were explicitly added to the lists. Only
the last is an addition. The label file of the third paper was not released. (b) Area under the ROC curve (AUROC) of the ligand–receptor score without
the transcription-factor term for each of 13 lists, with each list as distributed and after adding all
159 evaluated pairs of the first paper to it, as the released code of the third paper does with its own label file; lines join the same list. The
dotted line marks chance (0.5). Evaluation set as in the released code, in which each list is scored on its
own pairs joined to the labels (467 to 3,284 pairs); results on fixed sets of pairs are in Fig. 7a.
Predictions and labels are matched by gene composition, and the pairs are added in the method's own notation.
Reimplementation on the 366-cell testis subset packaged with CellCall.

---

## Figure 4

Figure 4 | Evidence behind claims that a component improves a method. (a) For each kind of component,
the share of judgeable claims tested by switching the component off with everything else fixed (blue),
supported only by a confounded comparison (comparison with other methods, a case study, or an ablation that
also changed something else; hatched orange), or with no comparison found (grey). The number of judgeable
claims per kind is shown on the right. A claim tested both directly and in a factorial design is counted
once, as direct (15 claims in eight papers: 7 crossed with other components, 4 with varied simulated data, 4 with
labelled sets of ligand–receptor pairs used as training and test data; none with the list given to an inference
method). (b) Shares over the 906 judgeable claims from the 195 eligible papers that were peer reviewed and whose
published version was read in full.
The black bar on the first row shows the bounds obtained by counting the 7 undeterminable claims as all direct
or all not direct. Preprints, abstract-only records and papers of uncertain eligibility are tabulated
separately in Additional file 2.

---

## Figure 5

Figure 5 | The gain from a component depends on the list and on the evaluated pairs. (a) Gain in
distance enrichment score from CellChat's trimean instead of the mean, measured with each method's own
list (x axis) and with the shared list (y axis) on the same evaluation panels of one intestinal sample;
points below the diagonal gain less with the shared list. Labels give the panel and its number of pairs; the two
panels restricted after running to shared pairs are the 153 pairs of the original panel and the 211 pairs of the
full panel. Axis ranges cover all points. (b) Gain in AUROC from the transcription-factor
term in the testis reimplementation, by whether the evaluated pairs were added to the lists and by the
evaluation set; dot, median over 13 lists; bar, range. On the fixed sets every pair without a
prediction is tied below all predicted pairs. With the evaluation set of the released code, the term
also changes which pairs are scored, so these gains are not on the same pairs. When the evaluated pairs are
added and the set is fixed, all lists give the same result and the range collapses. The grey band marks ±0.02, fixed in advance
as no meaningful difference.

---

## Figure 6

Figure 6 | Three components tested against controls that change nothing else. (a) Spatial proximity on
one spatial section (434 spots), predictions from one half evaluated on the other: cell-type frequency,
ligand–receptor expression without coordinates, distance between cell types alone, their product, and a
local distance-weighted co-expression, on three tasks. The truth label is spatial consistency of
co-expression, not function; the dotted line marks 0.5. (b) Distance enrichment score of the top 50, 100
and 250 predictions on one intestinal sample when a receptor complex counts as expressed if any subunit is
(blue) or only if all subunits are (hatched orange), and when the same number of complex calls is removed
at random (black; mean and range over 20 seeds). (c) Fraction of cell-type pairs ordered correctly by
receptor score relative to their response to each cytokine in held-out donors, averaged over cytokines,
for four lists and the two multimer rules; the dotted line marks chance (0.5). Shades show the main
analysis and two sensitivity analyses added after the main result was seen (asterisk): at least 50 cells per
sample, and at least 50 cells with each cell type's response common to all cytokines removed.

---

## Figure 7

Figure 7 | What the benchmarks reward. (a) AUROC (without the transcription-factor term) of each of 13 lists in
the testis reimplementation against the fraction of the 159 labelled pairs the list contains, on three
evaluation sets: as in the released code (each list scored on its own pairs joined to the labels, 467 to 3,284
pairs; blue circles), the 159 labelled pairs (orange squares) and the 101 labelled pairs with a path to a
transcription factor (green diamonds). On the fixed sets a pair without a prediction is tied below all
predicted pairs; coverage is counted by gene composition (the copy of CellCall's list distributed with LIANA contains 156 of the
159 pairs). Spearman ρ uses the filled markers only. Filled markers, lists as distributed; open markers (right of the
vertical line), after adding the evaluated pairs to every list. (b) Absolute difference in AUROC from CellCall's
list against the fraction of pairs not shared with CellCall's list (Jaccard distance), for the 12 other lists
on the same three evaluation sets; CellCall's own list, the reference point, is excluded. Spearman ρ is given in
the legend; each describes one dataset and is not evidence that labels were reused for training. (c) Gain from
a component with each method's own list against the gain with a shared list, for every case in which both
could be measured: CellChat's trimean (evaluation panels), the transcription-factor term (evaluation designs)
and the multimer rule in the cytokine experiment (lists). Filled symbols (trimean) compare the two gains on a fixed evaluation set. Open symbols do not support such a
comparison. For the transcription-factor term the shared list has only 10 pairs without the addition, all lists
give identical results after it on a fixed set of pairs, and with the evaluation set of the released code the
two gains differ after the addition (−0.069 for the 13 lists, −0.131 for the list of the 10 common pairs plus the added pairs) and the set of scored pairs changes together with the term. The trimean values are matched by displayed name; the signs are the same when matched by gene composition. The multimer rule has zero gain with the shared list by construction, because
the 25 cytokines whose receptors all four lists share have single-protein receptors only (four points, two
visible because they coincide).
Axis ranges cover all points.

---

## Figure 8

Figure 8 | Evaluation labels in the input of a model: reruns of the released code of GRAIL-Heart at one commit
(post hoc; the reruns did not reproduce the published values of the proposed method). The dotted line marks an AUROC of 0.5. The AUROC is computed on per-edge labels that the
code derives from the expression data and the pair table, with the labels held fixed. Each point is one
training run; horizontal bars are means; grey lines join runs with the same seed. Seeds are repeated trainings
on the same sections, not biological replicates. (a) The released ablation script (training on two sections,
validation on the left-ventricle section, 63,688 edges, 8 seeds). The article's control has one edge type and
2,304 fewer parameters than the two-type model. In the three two-type conditions only the edge-type input
differs: equal to the label as released, zero for every edge from training on, or permuted within each section
from training on. (b) The released benchmark script (training on three sections, test on the right-atrium
section, 45,568 edges of which 302 are negative, 4 seeds): the proposed model as released and trained with an
all-zero edge type, and the four neural comparators of the same runs, which do not read the edge type. (c) Values
for the proposed method that are not from our runs: the published benchmark table (0.9425), the released test
file of the final model (0.942547) and the released result file of the benchmark script (0.9765). How the
published value was produced is not established, and these values are not joined to the reruns.
