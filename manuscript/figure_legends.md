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
records, records screened by title and abstract, papers read in full, and eligible papers (log scale).
(b) Handling of the list in each comparison panel of the 78 eligible papers, coded from a verbatim quote;
"not stated" means that neither the text, the legend, the Methods nor the supplement says which list each
method used. (c) Papers classified by the most informative handling reported in any of their panels;
orange marks the papers that show native and shared results for the same comparison.

---

## Figure 2

Figure 2 | Reruns and recomputation of published comparisons. (a) Values recomputed from released data
against the published values: distance enrichment scores of 16 tools in the spatial benchmark of Liu et
al. (circles) and literature-support rates of five tools in the CellCall benchmark (squares); the dashed
line is identity. (b) Difference in distance enrichment score between CellChat and SingleCellSignalR on
one intestinal sample, with each method's own list (solid) and with a shared list of 569 single-protein
pairs present in both lists (hatched), on three evaluation panels: the 999 pairs of the original study, the
2,099 pairs from either list that are measurable in the spatial data, and the 211 of those in the shared list. One sample;
point estimates. (c) Ligand–receptor pairs behind the published absence of overlap between
SingleCellSignalR and scTensor on an example dataset of 242 genes: pairs from each tool's list that
could be measured in the dataset, pairs selected in our rerun, and pairs in the published table.

---

## Figure 3

Figure 3 | A literature benchmark of signalling from Sertoli cells to spermatogonial stem cells, traced
through the three papers that used it. (a) Four ways in which the evaluation evidence could depend on
what the methods were given, coded for each paper as confirmed, unresolved or not assessed from the text,
supplements and released code. (b) Area under the ROC curve (AUROC) of the ligand–receptor score without
the transcription-factor term for each of 13 lists, with each list as distributed and after adding all
159 evaluated pairs to it, as the released code of the third paper does; lines join the same list. The
dotted line marks chance (0.5). Reimplementation on the 366-cell testis subset packaged with CellCall.

---

## Figure 4

Figure 4 | Evidence behind claims that a component improves a method. (a) For each kind of component,
the share of judgeable claims tested by switching the component off with everything else fixed (blue),
supported only by a confounded comparison (comparison with other methods, a case study, or an ablation that
also changed something else; hatched orange), or with no comparison found (grey). The number of judgeable
claims per kind is shown on the right; no claim was tested in a design that also varied the list or the
data. (b) Shares over all 1,234 judgeable claims from 281 eligible papers. The black bar on the first row
shows the bounds obtained by counting the 67 undeterminable claims as all direct or all not direct.

---

## Figure 5

Figure 5 | The gain from a component depends on the list and on the evaluated pairs. (a) Gain in
distance enrichment score from CellChat's trimean instead of the mean, measured with each method's own
list (x axis) and with the shared list (y axis) on the same evaluation panels of one intestinal sample;
points below the diagonal gain less with the shared list. (b) Gain in AUROC from the transcription-factor
term in the testis reimplementation, by whether the evaluated pairs were added to the lists and by the
evaluation set; dot, median over 13 lists; bar, range. When the evaluated pairs are added and the set is
fixed, all lists give the same result and the range collapses. The grey band marks ±0.02, fixed in advance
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
analysis and two sensitivity analyses added after the main result was seen (asterisk).

---

## Figure 7

Figure 7 | What the benchmarks reward. (a) AUROC of each of 13 lists in the testis reimplementation
against the fraction of the 159 labelled pairs the list contains, as distributed (circles) and after adding
the evaluated pairs (squares; coverage 1). (b) Absolute change in AUROC relative to CellCall's list against
the fraction of pairs not shared with CellCall's list (Jaccard distance), for 12 lists. (c) Gain from a
component with each method's own list against the gain with a shared list, for every case in which both
could be measured: CellChat's trimean (evaluation panels), the transcription-factor term (evaluation
designs) and the multimer rule in the cytokine experiment (lists).
