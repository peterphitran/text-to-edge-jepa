#!/bin/bash
# Slurm job array for UTA's GPU HPC (gpuhpc-login-01): one H100 job per (dataset, seed) split of
# scripts/run_review3.py, longest first. Submit from the repo copy (scripts/remote/sync.sh submit does this):
#     sbatch -p defq,uta scripts/remote/review3.sbatch
# defq allows 6 days and uta 8 hours; with --time <= 8h, Slurm starts each job on whichever is free first.
# Splits whose outputs/review3_raw/<ds>_seed<k>.json already exists exit at once, so resubmitting is safe.
# PGJ_PY is the Python of the conda env that scripts/remote/sync.sh setup creates.
#SBATCH --job-name=pgj-review3
#SBATCH --array=0-26%6
#SBATCH --gres=gpu:H100-80G-HBM3:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=08:00:00
#SBATCH --output=logs/review3_%a.out
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:-.}"
export USER=${USER:-$SLURM_JOB_USER}  # GPU nodes cannot map the UID to a name
PY=${PGJ_PY:-$HOME/envs/pgj/bin/python}

JOBS=()
for ds in arxiv-random arxiv-2017 arxiv-2016 arxiv-2015 bookhis wikics pubmed citeseer cora; do
  for s in 0 1 2; do JOBS+=("$ds $s"); done
done
read -r DS SEED <<< "${JOBS[$SLURM_ARRAY_TASK_ID]}"
OUT="outputs/review3_raw/${DS}_seed${SEED}.json"
if [ -f "$OUT" ]; then echo "$OUT exists, skipping"; exit 0; fi

export HF_HUB_OFFLINE=1 PYTHONNOUSERSITE=1 ARXIV_NPZ="$PWD/data/raw/arxiv/arxiv_chrono.npz"
export OMP_NUM_THREADS=${SLURM_CPUS_PER_TASK:-8} MKL_NUM_THREADS=${SLURM_CPUS_PER_TASK:-8}
mkdir -p outputs/review3_raw logs
echo "$(date) $DS seed $SEED on $(hostname)"; nvidia-smi --query-gpu=name,memory.total --format=csv,noheader || true
"$PY" -c "import torch; assert torch.cuda.is_available(), 'no CUDA GPU visible to torch'; print('torch', torch.__version__)"
"$PY" scripts/run_review3.py --run "$DS" "$SEED" --full-val
echo "$(date) wrote $OUT"
