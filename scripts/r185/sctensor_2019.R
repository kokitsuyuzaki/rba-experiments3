#!/usr/bin/env Rscript
# R185: scTensor 1.0.12 (Bioc 3.9) + LRBase.Hsa.eg.db 1.1.0 on the packaged GermMale example.
# For each seed and rank setting: NTD2 decomposition, then per selected core element (thr=100, upper=20)
# the LR pairs chosen by the report logic (.HCLUST 'selected' cluster on the LR-pattern vector).
# Usage: Rscript sctensor_2019.R OUTDIR NSEEDS
.libPaths(c("/data/rba3/rlib/r36_period", .libPaths()))  # nnTensor 1.0.1 (CRAN 2019-08-06), env patch
suppressPackageStartupMessages({library(scTensor); library(LRBase.Hsa.eg.db); library(SingleCellExperiment)})
args <- commandArgs(TRUE); out <- args[1]; nseed <- as.integer(args[2]); dir.create(out, FALSE, TRUE)
data(GermMale); data(labelGermMale); data(tsneGermMale)
write.table(data.frame(cell = names(labelGermMale), label = labelGermMale), file.path(out, "labels.tsv"), sep = "\t", quote = FALSE, row.names = FALSE)
saveRDS(GermMale, file.path(out, "GermMale_counts.rds"))
sce <- SingleCellExperiment(assays = list(counts = GermMale))
reducedDims(sce) <- SimpleList(TSNE = tsneGermMale$Y)
cellCellSetting(sce, LRBase.Hsa.eg.db, labelGermMale, names(labelGermMale))
set.seed(1); rks <- cellCellRanks(sce)
writeLines(c(paste("selected", paste(rks$selected, collapse = ",")), capture.output(str(rks))), file.path(out, "ranks.txt"))
.HCLUST <- scTensor:::.HCLUST
res <- list()
for (rk in list(c(2, 3, 4), rks$selected)) {
  for (s in seq_len(nseed)) {
    set.seed(s)
    sce2 <- sce
    cellCellDecomp(sce2, algorithm = "ntd2", ranks = rk)
    st <- metadata(sce2)$sctensor; index <- st$index
    corevalue <- index[, "Value"] / sum(index[, "Value"]) * 100
    sel <- which(cumsum(corevalue) <= 100); if (length(sel) > 20) sel <- seq_len(20)
    lrn <- dimnames(st$lrpair@data)[[3]]
    for (i in sel) {
      v <- st$lrpair@data[index[i, 1], index[i, 2], ]
      cl <- .HCLUST(v); tg <- which(cl == "selected"); tg <- tg[order(v[tg], decreasing = TRUE)]
      res[[length(res) + 1]] <- data.frame(ranks = paste(rk, collapse = ","), seed = s, core_rank = i,
        L_pattern = index[i, 1], R_pattern = index[i, 2], core_pct = corevalue[i],
        n_selected_lr = length(tg), lr = paste(lrn[tg], collapse = ";"), stringsAsFactors = FALSE)
    }
    if (s == 1) saveRDS(st, file.path(out, sprintf("sctensor_ranks%s_seed1.rds", paste(rk, collapse = ""))))
  }
}
write.table(do.call(rbind, res), file.path(out, "patterns.tsv"), sep = "\t", quote = FALSE, row.names = FALSE)
writeLines(capture.output(sessionInfo()), file.path(out, "sessionInfo.txt"))
file.create(file.path(out, "DONE"))
