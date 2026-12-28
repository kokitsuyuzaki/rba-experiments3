#!/usr/bin/env bash
# SX1 (docs/amendments.md A008): run scTensor-experiments synthetic_datasets (be6b57c) unmodified, E10 only.
set -u
cd /data/rba3/runs/sx1
export R_LIBS=/data/rba3/rlib/r44_sctensor240:/data/rba3/rlib/r44_extra OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
RR=/home/ubuntu/rba-experiments3/scripts/rr
SAMPLES=$(grep -oE '"[0-9]+Celltypes_[0-9]CCIPatterns_(OnetoOne|ManytoMany)"' src/../src/Functions.R | head -0)
SAMPLES=(3Celltypes_1CCIPatterns_OnetoOne 5Celltypes_1CCIPatterns_OnetoOne 10Celltypes_1CCIPatterns_OnetoOne 20Celltypes_1CCIPatterns_OnetoOne 30Celltypes_1CCIPatterns_OnetoOne
 3Celltypes_3CCIPatterns_OnetoOne 5Celltypes_3CCIPatterns_OnetoOne 10Celltypes_3CCIPatterns_OnetoOne 20Celltypes_3CCIPatterns_OnetoOne 30Celltypes_3CCIPatterns_OnetoOne
 3Celltypes_5CCIPatterns_OnetoOne 5Celltypes_5CCIPatterns_OnetoOne 10Celltypes_5CCIPatterns_OnetoOne 20Celltypes_5CCIPatterns_OnetoOne 30Celltypes_5CCIPatterns_OnetoOne
 3Celltypes_1CCIPatterns_ManytoMany 5Celltypes_1CCIPatterns_ManytoMany 10Celltypes_1CCIPatterns_ManytoMany 20Celltypes_1CCIPatterns_ManytoMany 30Celltypes_1CCIPatterns_ManytoMany
 3Celltypes_3CCIPatterns_ManytoMany 5Celltypes_3CCIPatterns_ManytoMany 10Celltypes_3CCIPatterns_ManytoMany 20Celltypes_3CCIPatterns_ManytoMany 30Celltypes_3CCIPatterns_ManytoMany
 3Celltypes_5CCIPatterns_ManytoMany 5Celltypes_5CCIPatterns_ManytoMany 10Celltypes_5CCIPatterns_ManytoMany 20Celltypes_5CCIPatterns_ManytoMany 30Celltypes_5CCIPatterns_ManytoMany)
METHODS=(labelpermutation_tensor labelpermutation2_tensor halpern_tensor cabelloaguilar_tensor)
P=${P:-8}
job() { # $1=type $2=sample $3=method/id $4=seed
  local t=$1 s=$2 m=$3 seed=$4 out log
  case $t in
    sim) out=data/E10/$s.RData; log=logs/sim_$s.log; [ -s $out ] || $RR -e "set.seed($seed); source('src/cellcellsimulate.R')" E10 $out > $log 2>&1 ;;
    gt)  out=data/groundtruth/$s.RData; log=logs/gt_$s.log; [ -s $out ] || $RR src/groundtruth.R $out > $log 2>&1 ;;
    sct) mkdir -p output/E10/sctensor/$m; out=output/E10/sctensor/$m/$s.RData; log=logs/sctensor_${m}_$s.log
         [ -s $out ] || $RR -e "set.seed($seed*10+$m); source('src/sctensor.R')" data/E10/$s.RData $out > $log 2>&1 ;;
    oth) mkdir -p output/E10/$m; out=output/E10/$m/$s.RData; log=logs/${m}_$s.log
         [ -s $out ] || $RR -e "set.seed($seed); source('src/$m.R')" data/E10/$s.RData $out > $log 2>&1 ;;
  esac
  [ -s "$out" ] && echo "ok $t $s $m" || echo "FAIL $t $s $m"
}
export -f job; export RR
i=0; : > /tmp/claude-1000/s/632949861234/scratchpad/sx1_jobs1.txt; : > /tmp/claude-1000/s/632949861234/scratchpad/sx1_jobs2.txt
for s in "${SAMPLES[@]}"; do i=$((i+1)); echo "sim $s - $i" >> /tmp/claude-1000/s/632949861234/scratchpad/sx1_jobs1.txt; echo "gt $s - $i" >> /tmp/claude-1000/s/632949861234/scratchpad/sx1_jobs1.txt
  for id in 1 2 3 4 5; do echo "sct $s $id $i" >> /tmp/claude-1000/s/632949861234/scratchpad/sx1_jobs2.txt; done
  for m in "${METHODS[@]}"; do echo "oth $s $m $i" >> /tmp/claude-1000/s/632949861234/scratchpad/sx1_jobs2.txt; done
done
xargs -P $P -L 1 bash -c 'job $0 $1 $2 $3' < /tmp/claude-1000/s/632949861234/scratchpad/sx1_jobs1.txt
# small samples first
sort -t' ' -k2,2V /tmp/claude-1000/s/632949861234/scratchpad/sx1_jobs2.txt | xargs -P $P -L 1 bash -c 'job $0 $1 $2 $3'
# aggregate: best RSS among 5 scTensor runs (as in original aggregate.R)
mkdir -p output/E10/sctensor_best
for s in "${SAMPLES[@]}"; do [ -s output/E10/sctensor_best/$s.RData ] || $RR src/aggregate.R output/E10/sctensor/{1,2,3,4,5}/$s.RData output/E10/sctensor_best/$s.RData > logs/agg_$s.log 2>&1; done
touch DONE_RUN
