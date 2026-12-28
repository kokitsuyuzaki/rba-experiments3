# SX1 evaluation (docs/amendments.md A008): schemes (a) original, (b) one-to-one Hungarian + masking, (c) truth-free single output.
suppressMessages({library(ROCR); library(clue); library(nnTensor)})
setwd("/data/rba3/runs/sx1")
.MAD <- NULL
src <- readLines("src/Functions.R")
# load only the helper definitions we need from the original code (BIN, .MAD, Tensor2Vec) without the package-version check
grab <- function(name){ i <- grep(paste0("^", gsub("\\.", "\\\\.", name), " <- function"), src); j <- i
  depth <- 0; repeat{ depth <- depth + lengths(regmatches(src[j], gregexpr("\\{", src[j]))) - lengths(regmatches(src[j], gregexpr("\\}", src[j]))); if(depth == 0 && j > i) break; j <- j + 1 }
  eval(parse(text=src[i:j]), envir=globalenv()) }
for(f in c("BIN_2", ".MAD", "Tensor2Vec")) grab(f)
aucpr <- function(s, t){ s <- as.numeric(s); t <- as.numeric(t); if(length(s) != length(t) || anyNA(s)) stop(sprintf("bad input len %d vs %d NA %d", length(s), length(t), sum(is.na(s)))); if(length(unique(t)) < 2) return(NA_real_); if(length(unique(s)) < 2) return(mean(t))
  r <- tryCatch(performance(prediction(s, t), "aucpr")@y.values[[1]], error=function(e){ saveRDS(list(s=s,t=t), "/tmp/claude-1000/s/632949861234/scratchpad/bad.rds"); stop(e) }); r }
mcc <- function(p, t){ if(sd(p) == 0 || sd(t) == 0) return(NA_real_); cor(p, t) }
samples <- sub(".RData$", "", list.files("data/groundtruth"))
comps <- c("labelpermutation_tensor", "labelpermutation2_tensor", "halpern_tensor", "cabelloaguilar_tensor")
rows <- list()
add <- function(...) rows[[length(rows) + 1]] <<- data.frame(...)
for(s in samples){
  f <- file.path("output/E10/sctensor_best", paste0(s, ".RData")); if(!file.exists(f)) next
  e <- new.env(); load(file.path("data/groundtruth", paste0(s, ".RData")), envir=e); tr <- e$trueCaH; nct <- e$ncelltypes; cif <- e$cif
  J <- length(tr); U <- as.integer(Reduce(`+`, tr) > 0)
  e2 <- new.env(); load(f, envir=e2); out <- e2$out
  idx <- out$index; if(is.vector(idx)) idx <- t(idx)
  Ucore <- out$lrpair@data  # NTD-2 core: Lpattern x Rpattern x LR; score of CaH (i,j) = A1[i] o A2[j] o U[i,j,] as in ROC_AUC_BIN_F_sctensor
  cah <- lapply(seq_len(nrow(idx)), function(i){ x <- idx[i, ]
    as.vector(outer(outer(out$ligand[x[1], ], out$receptor[x[2], ]), Ucore[x[1], x[2], ])) })
  bc <- Ucore; for(i in seq_len(dim(bc)[3])){ tb <- .MAD(as.vector(bc[, , i])); bc[, , i] <- matrix(as.numeric(tb == "selected"), dim(bc)[1], dim(bc)[2]) }
  binv <- lapply(seq_len(nrow(idx)), function(i){ x <- idx[i, ]; b <- BIN_2(out, x)
    as.vector(outer(outer(as.numeric(b$ligand), as.numeric(b$receptor)), bc[x[1], x[2], ])) })
  K <- length(cah)
  mask <- function(j){ other <- if(J > 1) Reduce(`+`, tr[-j]) > 0 else rep(FALSE, length(U)); !(other & tr[[j]] == 0) }
  # (a) original: per true pattern, max AUCPR over CaH; MCC at that CaH
  for(j in seq_len(J)){
    a <- sapply(cah, aucpr, t=tr[[j]]); k <- which.max(a)
    add(sample=s, method="scTensor", scheme="a_original", pattern=j, aucpr=a[k], mcc=mcc(binv[[k]], tr[[j]]), n_cah=K)
  }
  # (b) Hungarian one-to-one on masked AUCPR
  M <- matrix(NA_real_, J, max(K, J))
  for(j in seq_len(J)){ m <- mask(j); for(k in seq_len(max(K, J))) M[j, k] <- if(k <= K) aucpr(cah[[k]][m], tr[[j]][m]) else mean(tr[[j]][m]) }
  asg <- as.integer(solve_LSAP(M, maximum=TRUE))
  for(j in seq_len(J)){ m <- mask(j); k <- asg[j]
    add(sample=s, method="scTensor", scheme="b_one_to_one_masked", pattern=j, aucpr=M[j, k], mcc=if(k <= K) mcc(binv[[k]][m], tr[[j]][m]) else NA_real_, n_cah=K) }
  # (c) truth-free single output vs union truth
  tot <- Reduce(`+`, cah); bor <- as.integer(Reduce(`+`, binv) > 0)
  add(sample=s, method="scTensor", scheme="c_truthfree_union", pattern=0, aucpr=aucpr(tot, U), mcc=mcc(bor, U), n_cah=K)
  # A009 (post hoc): truth-free selection by core value. c2 = cellCellReport rule (cumsum of % core <= thr, upper 20); c3 = .MAD on core value
  v <- as.numeric(idx[, 3]); o <- order(v, decreasing=TRUE)
  pick <- function(sel){ if(length(sel) == 0) sel <- o[1]; sel }
  cum <- cumsum(v[o] / sum(v) * 100)
  sel_list <- list(c2_cumcore80=pick(head(o[cum <= 80], 20)), c2_cumcore90=pick(head(o[cum <= 90], 20)),
                   c3_core_mad=pick(which(.MAD(v) == "selected")))
  for(nm in names(sel_list)){ sel <- sel_list[[nm]]
    add(sample=s, method="scTensor", scheme=nm, pattern=0, aucpr=aucpr(Reduce(`+`, cah[sel]), U),
        mcc=mcc(as.integer(Reduce(`+`, binv[sel]) > 0), U), n_cah=length(sel)) }
  for(cm in comps){
    fc <- file.path("output/E10", cm, paste0(s, ".RData")); if(!file.exists(fc)) next
    e3 <- new.env(); load(fc, envir=e3); sc <- Tensor2Vec(nct, cif, e3$out$tnsr)
    for(j in seq_len(J)){ m <- mask(j)
      add(sample=s, method=cm, scheme="a_original", pattern=j, aucpr=aucpr(sc, tr[[j]]), mcc=NA_real_, n_cah=NA)
      add(sample=s, method=cm, scheme="b_one_to_one_masked", pattern=j, aucpr=aucpr(sc[m], tr[[j]][m]), mcc=NA_real_, n_cah=NA) }
    cu <- aucpr(sc, U)
    for(nm in c("c_truthfree_union", "c2_cumcore80", "c2_cumcore90", "c3_core_mad"))
      add(sample=s, method=cm, scheme=nm, pattern=0, aucpr=cu, mcc=NA_real_, n_cah=NA)
  }
  cat(s, "K =", K, "\n")
}
R <- do.call(rbind, rows)
R$structure <- ifelse(grepl("ManytoMany", R$sample), "many_to_many", "one_to_one")
R$n_celltypes <- as.integer(sub("Celltypes.*", "", R$sample)); R$n_patterns <- as.integer(sub(".*_([0-9])CCIPatterns.*", "\\1", R$sample))
write.table(R, "/home/ubuntu/rba-experiments3/results/tables/sx1_sctensor_eval.tsv", sep="\t", quote=FALSE, row.names=FALSE)
