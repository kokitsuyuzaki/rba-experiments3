# Patches for Liu2022 pilot / reruns
- env: CellChat v1.0.0 tag ships prebuilt `src/*.o` and `src/CellChat.so` (non-Linux ELF); removed before building.
- env: `future::plan("multiprocess", workers=1)` (removed in current `future`) -> `future::plan("sequential")`.
- env: NMF upgraded to 0.28 (CellChat v1.0.0 requires NMF >= 0.23); gg.gap 1.3 from CRAN archive.
- SingleCellSignalR: Liu used v1.4.0; rerun uses v1.18.0. `R/cell_signaling.R` and `data/LRdb.rda` are byte-identical between the two (git diff RELEASE_3_13..RELEASE_3_20 empty for these files).
- LR swap for SCSR uses the same mechanism as Liu (`LRdb` assigned in the global environment; `cell_signaling` resolves `LRdb` as a free variable).
