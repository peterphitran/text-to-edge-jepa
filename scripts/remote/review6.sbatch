#!/bin/bash
# Sixth and seventh reviews, one H100 job per split, longest first:
#   tasks  0-11  ogbn-arxiv (cutoffs 2015, 2016, 2017 and the random control, seeds 0-2), all six structural
#                scores, with the gate and the popularity prior using observed in-degree (citations received
#                from observed papers) instead of total degree -> outputs/review6_arxiv_in/
#   tasks 12-61  the five random-split graphs x 10 seeds, six structural scores (PGJ x2, two-tower, DEAL x2,
#                LEAP) -> outputs/review6_raw/
# Every task also saves NDCG@{10,100}, the validation MRR of the fitted degree fusions, a choice among the
# wider menu SELECT_WIDE on full ranking of 1,000 validation queries, and fit / scoring times; the random-split
# tasks also refit the rules on 10-400 validation query nodes (PGJ_BUDGET).
# Needs data/raw/arxiv/arxiv_directed.npz (directed ogbn-arxiv edges, src cites dst) next to arxiv_chrono.npz.
# Submit from the repo copy:
#     sbatch -p defq,uta scripts/remote/review6.sbatch
# Splits whose output JSON already exists exit at once, so resubmitting is safe.
#SBATCH --job-name=pgj-review6
#SBATCH --array=0-61%6
#SBATCH --gres=gpu:H100-80G-HBM3:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=08:00:00
#SBATCH --output=logs/review6_%a.out
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:-.}"
export USER=${USER:-$SLURM_JOB_USER}  # GPU nodes cannot map the UID to a name
PY=${PGJ_PY:-$HOME/envs/pgj/bin/python}

JOBS=()
for ds in arxiv-random arxiv-2017 arxiv-2016 arxiv-2015; do
  for s in 0 1 2; do JOBS+=("$ds $s"); done
done
for ds in bookhis wikics pubmed citeseer cora; do
  for s in 0 1 2 3 4 5 6 7 8 9; do JOBS+=("$ds $s"); done
done
read -r DS SEED <<< "${JOBS[$SLURM_ARRAY_TASK_ID]}"

export HF_HUB_OFFLINE=1 PYTHONNOUSERSITE=1 PGJ_WIDE_SELECT=1
export ARXIV_NPZ="$PWD/data/raw/arxiv/arxiv_chrono.npz" ARXIV_DIRECTED="$PWD/data/raw/arxiv/arxiv_directed.npz"
export OMP_NUM_THREADS=${SLURM_CPUS_PER_TASK:-8} MKL_NUM_THREADS=${SLURM_CPUS_PER_TASK:-8}
if [[ "$DS" == arxiv-* ]]; then
  export PGJ_RAW_DIR="$PWD/outputs/review6_arxiv_in" PGJ_DEGREE=in
  [ -f "$ARXIV_DIRECTED" ] || { echo "missing $ARXIV_DIRECTED"; exit 1; }
  SCORERS="PGJ (SIGReg-JEPA),PGJ (Spectral-PPR),Two-tower,DEAL (cross),DEAL (own),LEAP"
else
  export PGJ_RAW_DIR="$PWD/outputs/review6_raw" PGJ_BUDGET=1
  SCORERS="PGJ (SIGReg-JEPA),PGJ (Spectral-PPR),Two-tower,DEAL (cross),DEAL (own),LEAP"
fi
OUT="$PGJ_RAW_DIR/${DS}_seed${SEED}.json"
if [ -f "$OUT" ]; then echo "$OUT exists, skipping"; exit 0; fi

mkdir -p "$PGJ_RAW_DIR" logs
echo "$(date) $DS seed $SEED on $(hostname)"; nvidia-smi --query-gpu=name,memory.total --format=csv,noheader || true
"$PY" -c "import torch; assert torch.cuda.is_available(), 'no CUDA GPU visible to torch'; print('torch', torch.__version__)"
"$PY" scripts/run_review3.py --run "$DS" "$SEED" "$SCORERS"
echo "$(date) wrote $OUT"
