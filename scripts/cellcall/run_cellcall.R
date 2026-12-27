#!/usr/bin/env Rscript
# CellCall (commit c40f1e6, 2021-07-07) README-default run. Writes the full LR x cellpair score matrix.
# Usage: run_cellcall.R OUTDIR [example|<rds of expression data.frame>]
suppressPackageStartupMessages({library(cellcall)})
a <- commandArgs(TRUE); out <- a[1]; src <- ifelse(length(a) > 1, a[2], "example"); dir.create(out, FALSE, TRUE)
if (src == "example") { load(system.file("extdata", "example_Data.Rdata", package = "cellcall")) } else in.content <- readRDS(src)
set.seed(1)
mt <- CreateNichConObject(data = in.content, min.feature = 3, names.field = 2, names.delim = "_",
  source = "TPM", scale.factor = 10^6, Org = "Homo sapiens", project = "Microenvironment")
mt <- TransCommuProfile(object = mt, pValueCor = 0.05, CorValue = 0.1, topTargetCor = 1, p.adjust = 0.05,
  use.type = "median", probs = 0.75, method = "weighted", IS_core = TRUE, Org = "Homo sapiens")
for (s in names(mt@data)) if (is.data.frame(mt@data[[s]]) || is.matrix(mt@data[[s]])) {
  x <- as.data.frame(mt@data[[s]]); if (ncol(x) < 200)
  write.table(cbind(id = rownames(x), x), file.path(out, paste0(s, ".tsv")), sep = "\t", quote = FALSE, row.names = FALSE) }
writeLines(names(mt@data), file.path(out, "slots.txt"))
saveRDS(mt, file.path(out, "mt.rds"))
writeLines(capture.output(sessionInfo()), file.path(out, "sessionInfo.txt")); file.create(file.path(out, "DONE"))
