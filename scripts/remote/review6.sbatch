#!/bin/bash
# Sixth review: the same 50 splits (five random-split graphs x 10 seeds) and six structural scores
# (PGJ x2, two-tower, DEAL x2, LEAP), now also saving NDCG@{10,100} and, with PGJ_BUDGET=1, refitting the
# gate, the constant weight (each with and without the popularity prior), the fitted degree mixtures and
# the validation-selected rule on 10-400 random validation query nodes (3 draws each).
# One H100 job per (dataset, seed), longest first. Submit from the repo copy:
#     sbatch -p defq,uta scripts/remote/review6.sbatch
# Splits whose outputs/review6_raw/<ds>_seed<k>.json already exists exit at once, so resubmitting is safe.
#SBATCH --job-name=pgj-review6
#SBATCH --array=0-49%6
#SBATCH --gres=gpu:H100-80G-HBM3:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=06:00:00
#SBATCH --output=logs/review6_%a.out
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:-.}"
export USER=${USER:-$SLURM_JOB_USER}  # GPU nodes cannot map the UID to a name
PY=${PGJ_PY:-$HOME/envs/pgj/bin/python}

JOBS=()
for ds in bookhis wikics pubmed citeseer cora; do
  for s in 0 1 2 3 4 5 6 7 8 9; do JOBS+=("$ds $s"); done
done
read -r DS SEED <<< "${JOBS[$SLURM_ARRAY_TASK_ID]}"
export PGJ_RAW_DIR="$PWD/outputs/review6_raw" PGJ_BUDGET=1
OUT="$PGJ_RAW_DIR/${DS}_seed${SEED}.json"
if [ -f "$OUT" ]; then echo "$OUT exists, skipping"; exit 0; fi

export HF_HUB_OFFLINE=1 PYTHONNOUSERSITE=1
export OMP_NUM_THREADS=${SLURM_CPUS_PER_TASK:-8} MKL_NUM_THREADS=${SLURM_CPUS_PER_TASK:-8}
mkdir -p "$PGJ_RAW_DIR" logs
echo "$(date) $DS seed $SEED on $(hostname)"; nvidia-smi --query-gpu=name,memory.total --format=csv,noheader || true
"$PY" -c "import torch; assert torch.cuda.is_available(), 'no CUDA GPU visible to torch'; print('torch', torch.__version__)"
"$PY" scripts/run_review3.py --run "$DS" "$SEED" "PGJ (SIGReg-JEPA),PGJ (Spectral-PPR),Two-tower,DEAL (cross),DEAL (own),LEAP"
echo "$(date) wrote $OUT"
