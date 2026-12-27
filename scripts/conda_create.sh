#!/usr/bin/env bash
# Create a conda env from envs/<name>.yml serially (shared machine-wide conda lock with other RBA projects).
# Usage: scripts/conda_create.sh envs/NAME.yml
set -euo pipefail
YML="$1"; NAME=$(grep -m1 '^name:' "$YML" | awk '{print $2}')
ROOT=${RBA3_DATA_ROOT:-/data/rba3}
export CONDA_PKGS_DIRS=/data/conda/pkgs TMPDIR=$ROOT/tmp PIP_CACHE_DIR=$ROOT/cache/pip
mkdir -p $ROOT/logs/conda
exec 9>/data/rba/locks/conda.lock
flock 9
/data/conda/miniforge3/bin/mamba env create -y -f "$YML" > $ROOT/logs/conda/$NAME.log 2>&1
/data/conda/miniforge3/bin/conda env export -n "$NAME" --no-builds > "${YML%.yml}.lock.yml"
echo "created $NAME"
