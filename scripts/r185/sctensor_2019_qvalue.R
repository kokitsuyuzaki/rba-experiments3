#!/usr/bin/env Rscript
# R185: per selected core element, the report's TARGET (.HCLUST) and Grubbs BH q-value (.OUTLIERS, p=0.05) for given seeds.
.libPaths(c("/data/rba3/rlib/r36_period", .libPaths()))
suppressPackageStartupMessages({library(scTensor); library(LRBase.Hsa.eg.db); library(SingleCellExperiment); library(outliers)})
a <- commandArgs(TRUE); out <- a[1]; seeds <- as.integer(strsplit(a[2], ",")[[1]])
data(GermMale); data(labelGermMale); data(tsneGermMale)
sce <- SingleCellExperiment(assays = list(counts = GermMale)); reducedDims(sce) <- SimpleList(TSNE = tsneGermMale$Y)
cellCellSetting(sce, LRBase.Hsa.eg.db, labelGermMale, names(labelGermMale))
res <- list()
for (s in seeds) { set.seed(s); sce2 <- sce; cellCellDecomp(sce2, algorithm = "ntd2", ranks = c(2, 3, 4))
  st <- metadata(sce2)$sctensor; index <- st$index; cv <- index[, "Value"] / sum(index[, "Value"]) * 100
  sel <- which(cumsum(cv) <= 100); if (length(sel) > 20) sel <- seq_len(20); lrn <- dimnames(st$lrpair@data)[[3]]
  for (i in sel) { v <- st$lrpair@data[index[i, 1], index[i, 2], ]
    cl <- scTensor:::.HCLUST(v); q <- p.adjust(suppressWarnings(scTensor:::.OUTLIERS(v)), "BH")
    res[[length(res) + 1]] <- data.frame(seed = s, core_rank = i, L_pattern = index[i, 1], R_pattern = index[i, 2], core_pct = cv[i],
      lr = lrn, value = v, hclust = cl, qvalue = q, stringsAsFactors = FALSE) } }
write.table(do.call(rbind, res), out, sep = "\t", quote = FALSE, row.names = FALSE)
