# Data dictionary (results/tables)

| file | grain | key columns |
|---|---|---|
| seed/v1/{cases,methods,features}.tsv | seed ledger (instruction appendix) | record_id / id / feature_id; `current_*` start as unverified |
| source/scsr2020_tableS2.tsv | Table S2 row | tool,row; provenance=digitized |
| source/cellcall2021_tableS3.tsv | Table S3 LR row | lr; per-method 0/1; PMID; provenance=reported |
| r185_tableS2_rows.tsv | Table S2 row × LRBase version | in_scsr_LRdb_*, in_lrbase_*, lrbase_sourcedb |
| r185_db_overlap.tsv | LRBase version | sizes, overlap with SCSR LRdb under several denominators |
| cellcall_tableS3_reagg.tsv | method | n_selected, n_supported, rate, Fisher p (recomputed) vs reported |
| liu2022_A3_des_reagg.tsv | tool | DES recomputed vs released |
| liu2022_released_db_conformity.tsv | dataset × tool | exact/subunit/outside CellChatDB counts of released predictions |
| pilot_db_summary.tsv | DB | sizes, key hashes, Jaccard distance |
| pilot_runs.tsv | run | method, db_condition (R/N/H/X), db_id, feature_state, n_injected, n_selected, DES per panel |
| pilot_db_cross.tsv | panel | S_{method}{db}, N_gap, gap_a, gap_b, M_gap, D_gap, I, H_gap, change (§9.2) |
| pilot_db_feature.tsv | panel × feature | S_N0,S_N1,S_H0,S_H1, dN, dH, dH_minus_dN (§5.4) |
| search_hits.tsv / screening_prescreen.tsv / screening_ta.tsv | record | query, flags, TA screening calls |
| ledger/papers.tsv, ledger/panels.tsv | paper / panel | hand-curated audit ledger |
| ledger/ft_between/*, ledger/ft_feature/* | paper / panel / claim | full-text audit outputs (AI-assisted, verified by sampling) |
| collation_panels.tsv | paper × panel × comparison condition | paper_id, panel, db_setting (native_db/pre_harmonized/post_restricted/mixed_H_and_P/partial_some_native/N_and_H_side_by_side/unknown), denominator, claim_type, truth_independence; notes in docs/audits/collation_notes.md |

Conventions: `db_condition` ∈ {R,N,P,H,X,T,L}; `ablation_evidence` ∈ {D1,D2,P,N,U,X}; `provenance` ∈ {reported,digitized,reaggregated,rerun,reimplemented}; `implementation` ∈ {native,patched,common}. NA never replaced by 0.
