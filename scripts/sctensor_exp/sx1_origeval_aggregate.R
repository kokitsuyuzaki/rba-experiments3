# SX1: aggregate the per-pattern AUCPR written by the ORIGINAL evaluation code (src/roc_auc_bin_f.R, unmodified,
# run in /data/rba3/runs/sx1_origeval) with the original aggregateAUCPR_eachCCI (Functions.R, be6b57c).
# This is the unit plotted in the paper's Fig. 3a boxplots: one value per true pattern, AUCPR rounded to 2 decimals
# by AUCPR(), NaN dropped. Writes results/tables/sx1_origeval_aucpr.tsv.
# Run: R_LIBS=/data/rba3/rlib/r44_nntensor115:/data/rba3/rlib/r44_sctensor240:/data/rba3/rlib/r44_extra scripts/rr scripts/sctensor_exp/sx1_origeval_aggregate.R
setwd("/data/rba3/runs/sx1_origeval")
suppressMessages(source("src/Functions.R"))
methods <- c("sctensor", "labelpermutation_tensor", "labelpermutation2_tensor", "halpern_tensor", "cabelloaguilar_tensor")
out <- do.call(rbind, lapply(methods, function(m){
  df <- aggregateAUCPR_eachCCI("E10", m)
  df$method <- m
  df
}))
# raw (unrounded) check: count of NaN per file, from the saved AUCPR lists
nan <- do.call(rbind, lapply(methods, function(m){
  fs <- list.files(file.path("output/E10", m, "AUCPR"), full.names=TRUE)
  do.call(rbind, lapply(fs, function(f){ e <- new.env(); load(f, envir=e); a <- unlist(e$aucpr)
    data.frame(method=m, sample=sub(".RData$", "", basename(f)), n_patterns=length(a), n_nan=sum(is.nan(a))) }))
}))
cat("NaN per method:\n"); print(aggregate(n_nan ~ method, nan, sum))
write.table(out, "/home/ubuntu/rba-experiments3/results/tables/sx1_origeval_aucpr.tsv", sep="\t", quote=FALSE, row.names=FALSE)
write.table(nan, "/home/ubuntu/rba-experiments3/results/tables/sx1_origeval_nan.tsv", sep="\t", quote=FALSE, row.names=FALSE)
