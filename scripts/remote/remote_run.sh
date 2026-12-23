#!/usr/bin/env bash
# Runs on a single GPU machine (no job queue), from the repo copy that scripts/remote/sync.sh push made.
# Installs uv and the locked dependencies once, then runs every (dataset, seed) split of
# scripts/run_review3.py that is not yet in outputs/review3_raw/, longest first, PARALLEL at a time on
# the one GPU. Each split writes outputs/review3_raw/<ds>_seed<k>.json when it finishes; logs go to logs/.
set -euo pipefail
cd "$(dirname "$0")/../.."
export PATH="$HOME/.local/bin:$PATH"
command -v uv >/dev/null || curl -LsSf https://astral.sh/uv/install.sh | sh
uv sync --frozen
export HF_HUB_OFFLINE=1 ARXIV_NPZ="$PWD/data/raw/arxiv/arxiv_chrono.npz"
PARALLEL=${PARALLEL:-4}
export OMP_NUM_THREADS=$(( $(nproc) / PARALLEL > 0 ? $(nproc) / PARALLEL : 1 ))
export MKL_NUM_THREADS=$OMP_NUM_THREADS
mkdir -p logs outputs/review3_raw

DATASETS=${DATASETS:-"arxiv-random arxiv-2017 arxiv-2016 arxiv-2015 bookhis wikics pubmed citeseer cora"}
jobs=()
for ds in $DATASETS; do
  for s in 0 1 2; do
    [ -f "outputs/review3_raw/${ds}_seed${s}.json" ] || jobs+=("$ds $s")
  done
done
echo "$(date) ${#jobs[@]} jobs, $PARALLEL at a time, $OMP_NUM_THREADS CPU threads each"
[ ${#jobs[@]} -gt 0 ] || exit 0
printf '%s\n' "${jobs[@]}" | xargs -P "$PARALLEL" -L 1 bash -c '
  if .venv/bin/python scripts/run_review3.py --run "$0" "$1" --full-val > "logs/${0}_seed${1}.log" 2>&1
  then echo "$(date) done $0 seed $1"; else echo "$(date) FAILED $0 seed $1 (see logs/${0}_seed${1}.log)"; fi'
echo "$(date) all jobs finished"
