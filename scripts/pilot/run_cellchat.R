#!/usr/bin/env Rscript
# CellChat v1.0.0 on a processed sc matrix with a swappable LR resource and group-representative switch.
# Usage: Rscript run_cellchat.R --norm sc_norm.tsv --meta sc_meta.tsv --db {cellchat_native|<canonical tsv>}
#        --type {triMean|mean} --out OUTDIR [--seed 1]
suppressPackageStartupMessages({library(optparse); library(CellChat)})
opt <- parse_args(OptionParser(option_list = list(
  make_option("--norm"), make_option("--meta"), make_option("--db"), make_option("--type", default = "triMean"),
  make_option("--out"), make_option("--seed", type = "integer", default = 1L))))
dir.create(opt$out, recursive = TRUE, showWarnings = FALSE)
t0 <- Sys.time()
data.norm <- as.matrix(read.table(opt$norm, sep = "\t", header = TRUE, row.names = 1, check.names = FALSE))
meta <- read.table(opt$meta, sep = "\t", header = FALSE, row.names = 1, stringsAsFactors = FALSE)
identity <- data.frame(group = meta[colnames(data.norm), 1], row.names = colnames(data.norm))
cellchat <- createCellChat(object = data.norm, group.by = "group", meta = identity)
cellchat <- setIdent(cellchat, ident.use = "group")
DB <- CellChatDB.human
if (opt$db != "cellchat_native") {
  can <- read.table(opt$db, sep = "\t", header = TRUE, quote = "", comment.char = "", stringsAsFactors = FALSE)
  can <- can[!duplicated(can$interaction_name), ]
  if (all(can$db == "cellchat_v1.0.0") || all(can$interaction_name %in% DB$interaction$interaction_name)) {
    # subset CellChat's own rows (keeps CellChat cofactor annotations for those rows)
    DB$interaction <- DB$interaction[DB$interaction$interaction_name %in% can$interaction_name, ]
  } else {
    blank <- rep("", nrow(can))
    DB$interaction <- data.frame(interaction_name = can$interaction_name, pathway_name = can$pathway_name,
      ligand = can$ligand_raw, receptor = can$receptor_raw, agonist = blank, antagonist = blank,
      co_A_receptor = blank, co_I_receptor = blank, evidence = blank, annotation = can$annotation,
      interaction_name_2 = can$interaction_name_2, row.names = can$interaction_name, stringsAsFactors = FALSE)
  }
}
cellchat@DB <- DB
writeLines(sort(unique(paste(DB$interaction$ligand, DB$interaction$receptor, sep = ">"))), file.path(opt$out, "injected_raw_keys.txt"))
future::plan("sequential")   # env patch: Liu used plan("multiprocess", workers=1), removed in current future
cellchat <- subsetData(cellchat)
cellchat <- identifyOverExpressedGenes(cellchat)
cellchat <- identifyOverExpressedInteractions(cellchat)
writeLines(sort(cellchat@LR$LRsig$interaction_name), file.path(opt$out, "post_filter_interactions.txt"))
cellchat <- projectData(cellchat, PPI.human)
if (opt$type == "triMean") {
  cellchat <- computeCommunProb(cellchat, type = "triMean", seed.use = opt$seed)
} else if (opt$type == "mean") {
  cellchat <- computeCommunProb(cellchat, type = "truncatedMean", trim = 0, seed.use = opt$seed)
} else stop("unknown type")
pv <- cellchat@net$pval; pr <- cellchat@net$prob
idx <- which(!is.na(pv), arr.ind = TRUE)
out <- data.frame(sender = dimnames(pv)[[1]][idx[, 1]], receiver = dimnames(pv)[[2]][idx[, 2]],
                  interaction_name = dimnames(pv)[[3]][idx[, 3]], prob = pr[idx], pval = pv[idx])
map <- setNames(DB$interaction$interaction_name_2, DB$interaction$interaction_name)
out$interaction_name_2 <- map[out$interaction_name]
write.table(out, file.path(opt$out, "cellchat_long.tsv"), sep = "\t", quote = FALSE, row.names = FALSE)
writeLines(c(sprintf("runtime_sec\t%.1f", as.numeric(difftime(Sys.time(), t0, units = "secs"))),
             sprintf("cellchat_version\t%s", as.character(packageVersion("CellChat"))),
             sprintf("n_LRsig\t%d", nrow(cellchat@LR$LRsig))), file.path(opt$out, "run_info.tsv"))
writeLines(capture.output(sessionInfo()), file.path(opt$out, "sessionInfo.txt"))
file.create(file.path(opt$out, "DONE"))
