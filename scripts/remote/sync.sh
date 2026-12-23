#!/usr/bin/env bash
# Run the review experiments on a remote GPU machine or Slurm cluster, from this Mac.
#
#   scripts/remote/sync.sh push   USER@HOST   # copy code, locked deps and the data the runs need (~2 GB)
#   scripts/remote/sync.sh setup  USER@HOST   # conda env ~/envs/pgj with the locked dependencies (on the login node)
#   scripts/remote/sync.sh submit USER@HOST   # Slurm: queue the job array (PARTITION, default defq,uta)
#   scripts/remote/sync.sh start  USER@HOST   # single GPU machine, no queue: run every split in the background
#   scripts/remote/sync.sh status USER@HOST   # finished splits, queue state or recent log lines
#   scripts/remote/sync.sh pull   USER@HOST   # copy finished results into outputs/review3_raw/
#
# REMOTE_DIR (default pgj) is the folder in the remote home. REMOTE_KEY picks an SSH key; without it, ssh
# uses your normal keys and config. Every call reuses one SSH connection, so a cluster that asks for a
# password or Duo needs it only once: open the connection yourself first with
#     ssh -o ControlMaster=yes -o ControlPath=~/.ssh/cm-%r@%h:%p -o ControlPersist=8h USER@HOST
set -euo pipefail
cmd=${1:?push, setup, submit, start, status or pull}
host=${2:?USER@HOST}
dir=${REMOTE_DIR:-pgj}
root=$(cd "$(dirname "$0")/../.." && pwd)
ssh_opts=(-o ControlMaster=auto -o "ControlPath=$HOME/.ssh/cm-%r@%h:%p" -o ControlPersist=8h -o ServerAliveInterval=30)
[ -n "${REMOTE_KEY:-}" ] && ssh_opts+=(-i "$REMOTE_KEY")
rsh="ssh ${ssh_opts[*]}"
run() { ssh "${ssh_opts[@]}" "$host" "$@"; }

case $cmd in
  push)
    run "mkdir -p $dir/data/raw $dir/outputs $dir/logs"
    rsync -az -e "$rsh" --exclude .venv --exclude .git --exclude data --exclude outputs --exclude paper \
      --exclude '__pycache__' --exclude .DS_Store --exclude .claude --exclude .invaris "$root/" "$host:$dir/"
    for d in cora citeseer pubmed wikics bookhis arxiv .cache; do
      rsync -az -e "$rsh" "$root/data/raw/$d" "$host:$dir/data/raw/"
    done
    rsync -az -e "$rsh" "$root/outputs/leap_comparison.json" "$host:$dir/outputs/"
    echo "pushed to $host:$dir"
    ;;
  setup)
    # UTA's HPC disallows uv: a conda env (self-installed Miniforge) plus pip from the exported lock file.
    run "set -e; cd $dir; CONDA=\${CONDA_ROOT:-\$HOME/miniforge3}; \
      [ -x \$CONDA/bin/conda ] || { curl -fsSL -o /tmp/miniforge.sh https://github.com/conda-forge/miniforge/releases/latest/download/Miniforge3-Linux-x86_64.sh && bash /tmp/miniforge.sh -b -p \$CONDA; }; \
      [ -x \$HOME/envs/pgj/bin/python ] || \$CONDA/bin/conda create -y -p \$HOME/envs/pgj python=3.12; \
      PYTHONNOUSERSITE=1 \$HOME/envs/pgj/bin/pip install -q -r scripts/remote/requirements-hpc.txt; \
      \$HOME/envs/pgj/bin/python -c 'import torch, torch_geometric, sklearn; print(\"torch\", torch.__version__, \"CUDA build\", torch.version.cuda)'"
    ;;
  submit)
    run "cd $dir && sbatch -p ${PARTITION:-defq,uta} scripts/remote/review3.sbatch; sleep 3; squeue -u \$USER -n pgj-review3 | head"
    ;;
  start)
    run "cd $dir && PARALLEL=${PARALLEL:-4} nohup bash scripts/remote/remote_run.sh > run_all.log 2>&1 < /dev/null & echo started"
    ;;
  status)
    run "cd $dir && echo \"finished: \$(ls outputs/review3_raw 2>/dev/null | wc -l) of 27 splits\" && (command -v squeue >/dev/null && squeue -u \$USER -n pgj-review3 || tail -n 5 run_all.log 2>/dev/null); grep -l -i -E 'error|traceback' logs/* 2>/dev/null | head -5 | sed 's/^/errors in: /' || true"
    ;;
  pull)
    mkdir -p "$root/outputs/review3_raw"
    rsync -az -e "$rsh" "$host:$dir/outputs/review3_raw/" "$root/outputs/review3_raw/"
    echo "$(ls "$root/outputs/review3_raw" | wc -l | tr -d ' ') result files in outputs/review3_raw/"
    ;;
  *) echo "unknown command $cmd" >&2; exit 1 ;;
esac
