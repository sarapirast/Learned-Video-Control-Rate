#!/bin/bash
#SBATCH --account=rashidin_1753
#SBATCH --partition=main
#SBATCH --job-name=r3_causal_flags
#SBATCH --nodes=1 --ntasks=1 --cpus-per-task=16 --mem=32G
#SBATCH --time=2:00:00
#SBATCH --array=0-1
#SBATCH --output=/scratch1/pbanga/rcwork_flags/logs/%x-%A_%a.out
# Fourth review S05: R3 (k=5, 180k, seeds 3-5) re-evaluated with scene flags from visible frames only.
# Task 0 = x264, task 1 = x265. Per encoder: parity on 3 test GOPs with the full-GOP flags (must equal the stored rows,
# else stop), then test (252 GOPs x 4 budgets x 3 seeds), then test2 (860 GOPs). Evaluation only, real encodes.
# Reads Aayush's code, models and GOP files (read-only, via symlinks in /scratch1/pbanga/rcwork_flags); writes only
# /scratch1/pbanga. Same module / binary / Python setup as his jobs (repo-pavneet/tools/job_env_v1.sh), with own tmp.
set -euo pipefail
ENCS=(x264 x265); E=${ENCS[$SLURM_ARRAY_TASK_ID]}
module purge
module load ver/2506 gcc/14.3.0 x264/20250608
X264_BIN=$(dirname "$(command -v x264)")
export PATH=$X264_BIN:/scratch1/aayushso/envs/codecs/bin:/scratch1/aayushso/envs/rc/bin:$PATH
case $E in
  x264) x264 --version 2>&1 | grep -q '0.165.' ;;
  x265) grep -q 'version 4.1' <<< "$(x265 --version 2>&1)" ;;
esac
export PYTHONNOUSERSITE=1 PYTHONUNBUFFERED=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export RC_CODEC=$E RC_ARM=res RC_METRIC=dpsnr RC_RES_RANGE=6 RC_RES_RECAP=bit RC_CTRL_SETTING=1.0:6:1.0:2:3:4:1:1:1:0:3
export RC_WORKERS=14 RC_ENVS=14
export RC_TMP=/dev/shm/rc_$SLURM_JOB_ID TMPDIR=/scratch1/pbanga/tmp
export RC_REPORTS=/scratch1/pbanga/rcwork_flags/reports_$E
mkdir -p "$RC_TMP" "$TMPDIR" "$RC_REPORTS"
trap 'rm -rf /dev/shm/rc_$SLURM_JOB_ID' EXIT
PY="python -W ignore /scratch1/pbanga/ee599/tools/r3_causal_flags_eval.py"
echo "$(date +%T) $E on $(hostname): parity"
RC_WORK=/scratch1/pbanga/rcwork_flags/${E}_test $PY --split test --parity 3
echo "$(date +%T) $E: test"
RC_WORK=/scratch1/pbanga/rcwork_flags/${E}_test $PY --split test
echo "$(date +%T) $E: test2"
RC_WORK=/scratch1/pbanga/rcwork_flags/${E}_test2 $PY --split test2
echo "$(date +%T) $E: done"
