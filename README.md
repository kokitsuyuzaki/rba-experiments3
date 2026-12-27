# rba-experiments3

Retrospective audit of cell–cell communication (CCC) inference benchmarks. The audit asks how much of each reported gain comes from the ligand–receptor (LR) resource, the evaluation evidence, or the method component it is credited to.

- **Manuscript:** `manuscript/paper.qmd`. Build with `bash scripts/build_manuscript.sh`, which writes `manuscript/build/paper.pdf`.
- **Plan:** `docs/analysis_plan.md` and `config/primary.yaml`, frozen before results were seen. Later additions are dated in `docs/amendments.md`. This is not an external pre-registration.
- **Audits:**
  - `docs/audits/` holds per-paper notes, plus `collation_notes.md` for the panel collations.
  - `docs/experiments/` holds MX1, SP1 and CX1.
  - `docs/blockers.md` lists unavailable inputs.

## Main outputs

| Question | Table | Figure |
|---|---|---|
| Q1 DB handling in between-method comparisons | `results/tables/ledger/ft_between_*.tsv` | Fig 1 |
| Reproduction, DB harmonisation (R185, CellCall, Liu pilot) | `r185_*.tsv`, `cellcall_*.tsv`, `pilot_*.tsv` | Fig 2 |
| Q2 evaluation exposure (Sertoli→SSC benchmark, TX1) | `leakage_ledger.tsv`, `tx1_*.tsv` | Fig 3, 7A |
| Q3 component evidence (D1/D2/P/N/U/X) | `ledger/ft_feature_*.tsv`, `ablation_rates.tsv` | Fig 5 |
| Q4 DB × component (ΔN, ΔH) | `pilot_db_feature.tsv`, `tx1_db_feature.tsv`, `cx1_*.tsv` | Fig 4, 7C |
| Focus experiments: spatial, multimer, receiver response | `sp1_spatial.tsv`, `mx1_*.tsv`, `cx1_*.tsv` | Fig 6 |
| Lead cases | `main_audit_table.tsv`, `collation_panels.tsv` | — |

The columns of every table are defined in `docs/data_dictionary.md`. Figure source data are in `results/plot_data/`.

## Reproduce

- **Environments:** create them from `envs/*.yml` with `scripts/conda_create.sh`.
- **Data root:** `RBA3_DATA_ROOT=/data/rba3`. Raw data, restricted material and PDFs are not redistributed.
- **Tests:** `/data/conda/envs/rba3-py/bin/python -m pytest -q tests/`
- **Figures:** `/data/conda/envs/rba3-py/bin/python -I scripts/figures/make_figs.py`

## Caveats

- Screening and full-text coding were AI-assisted and single-pass. They are not independent human double review.
- Experiments on one sample report point estimates only.
