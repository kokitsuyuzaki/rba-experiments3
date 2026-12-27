#!/usr/bin/env Rscript
# R185: SingleCellSignalR on GermMale (symbols), scTensor cell-type labels, data_prepare log-normalisation.
# Writes every scored LR (s.score=0) per cell-type pair for paracrine and autocrine modes; selection threshold applied downstream.
suppressPackageStartupMessages(library(SingleCellSignalR))
a <- commandArgs(TRUE); run <- a[1]; out <- a[2]; dir.create(out, FALSE, TRUE); setwd(out)
f <- file.path(run, "GermMale_counts_symbol.tsv")
x <- read.delim(f, check.names = FALSE); g <- x[[1]]; m <- as.matrix(x[, -1]); rownames(m) <- g
tmp <- file.path(out, "input_for_data_prepare.txt"); write.table(data.frame(gene = g, m, check.names = FALSE), tmp, sep = "\t", quote = FALSE, row.names = FALSE)
dat <- data_prepare(file = tmp)
# labels.tsv rows are in GermMale column order; column `cell` holds names(labelGermMale) = cell-type names (values are colours)
lab <- read.delim(file.path(run, "labels.tsv")); stopifnot(nrow(lab) == ncol(dat))
lv <- unique(lab$cell); cl <- match(lab$cell, lv); cn <- gsub("[^A-Za-z0-9]", "", lv)
write.table(data.frame(cluster = seq_along(lv), label = lv, c.name = cn), "clusters.tsv", sep = "\t", quote = FALSE, row.names = FALSE)
# standard SCSR workflow: cluster_analysis writes the DGE tables used by paracrine mode
invisible(cluster_analysis(data = dat, genes = rownames(dat), cluster = cl, c.names = cn, write = TRUE, verbose = FALSE))
res <- list(); errs <- character()
for (it in c("paracrine", "autocrine")) {
  sig <- tryCatch(cell_signaling(data = dat, genes = rownames(dat), cluster = cl, int.type = it, c.names = cn, s.score = 0, write = FALSE, verbose = FALSE),
    error = function(e) { errs <<- c(errs, paste(it, conditionMessage(e))); NULL })
  if (is.null(sig)) next
  for (nm in names(sig)) { s <- sig[[nm]]; if (is.null(s) || nrow(s) == 0) next
    res[[length(res) + 1]] <- data.frame(int_type = it, pair = nm, ligand = s[, 1], receptor = s[, 2], LRscore = s$LRscore, stringsAsFactors = FALSE) } }
write.table(do.call(rbind, res), "scsr_scored.tsv", sep = "\t", quote = FALSE, row.names = FALSE)
writeLines(c(errs, paste("n_genes_after_prepare", nrow(dat)), paste("n_cells", ncol(dat))), "run_info.txt")
writeLines(capture.output(sessionInfo()), "sessionInfo.txt"); file.create("DONE")
