#!/usr/bin/env Rscript
# SingleCellSignalR v1 cell_signaling with a swappable LRdb (global-environment override, as in Liu et al.).
# Usage: Rscript run_scsr.R --norm sc_norm.tsv --meta sc_meta.tsv --db {scsr_native|<canonical tsv>} --out OUTDIR
suppressPackageStartupMessages({library(optparse); library(SingleCellSignalR)})
opt <- parse_args(OptionParser(option_list = list(
  make_option("--norm"), make_option("--meta"), make_option("--db"), make_option("--out"),
  make_option("--sscore", type = "double", default = 0))))
dir.create(opt$out, recursive = TRUE, showWarnings = FALSE)
t0 <- Sys.time()
data <- read.table(opt$norm, sep = "\t", header = TRUE, row.names = 1, check.names = FALSE)
genes <- rownames(data)
meta <- read.table(opt$meta, sep = "\t", header = FALSE, row.names = 1, stringsAsFactors = FALSE)
lab <- meta[colnames(data), 1]
ct <- levels(as.factor(lab)); cluster <- as.numeric(factor(lab, levels = ct))
ct <- gsub("[ /]", "_", ct)
data("LRdb", package = "SingleCellSignalR", envir = environment())
pkgLRdb <- LRdb
if (opt$db != "scsr_native") {
  can <- read.table(opt$db, sep = "\t", header = TRUE, quote = "", comment.char = "", stringsAsFactors = FALSE)
  can <- can[!grepl(",", can$lig_sub) & !grepl(",", can$rec_sub), ]   # SCSR v1 cannot represent complexes
  LRdb <- data.frame(ligand = can$lig_sub, receptor = can$rec_sub, source = can$db, PMIDs = "", stringsAsFactors = FALSE)
  assign("LRdb", LRdb, envir = globalenv())
} else assign("LRdb", pkgLRdb, envir = globalenv())
writeLines(sort(unique(paste(LRdb$ligand, LRdb$receptor, sep = ">"))), file.path(opt$out, "injected_raw_keys.txt"))
# s.score = 0 keeps every scored pair; the selection threshold (Liu: LRscore > 0.6) is applied downstream
sig <- cell_signaling(data = data, genes = genes, cluster = cluster, c.names = ct, species = "homo sapiens",
                      int.type = "autocrine", s.score = opt$sscore, write = FALSE)
res <- do.call(rbind, lapply(names(sig), function(n) {
  d <- sig[[n]]; data.frame(sender = colnames(d)[1], receiver = colnames(d)[2], ligand = d[[1]], receptor = d[[2]],
                            int_type = d[[3]], LRscore = d[[4]], stringsAsFactors = FALSE)}))
write.table(res, file.path(opt$out, "scsr_long.tsv"), sep = "\t", quote = FALSE, row.names = FALSE)
writeLines(c(sprintf("runtime_sec\t%.1f", as.numeric(difftime(Sys.time(), t0, units = "secs"))),
             sprintf("scsr_version\t%s", as.character(packageVersion("SingleCellSignalR")))), file.path(opt$out, "run_info.tsv"))
writeLines(capture.output(sessionInfo()), file.path(opt$out, "sessionInfo.txt"))
file.create(file.path(opt$out, "DONE"))
