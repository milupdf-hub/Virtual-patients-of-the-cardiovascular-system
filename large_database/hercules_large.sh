#!/bin/bash
# SLURM array of the large database: each task generates a block of 200 patients of a cohort.
#   Stage 1 (healthy, 10 tasks):  sbatch --array=0-9 hercules_large.sh 1
#   Stage 2 (rest, 170 tasks):    sbatch --array=0-169%16 hercules_large.sh 2
# Blocks already finished are skipped, so it can be relaunched without losing anything.
#SBATCH -J pacientes_grande
#SBATCH -p atlas
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=2G
#SBATCH --time=02:00:00
#SBATCH -o logs/grande_%A_%a.out
#SBATCH -e logs/grande_%A_%a.err
set -euo pipefail
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
ETAPA=${1:?"Indica la etapa: 1 (sanos) o 2 (resto)"}
source "$HOME/miniconda3/etc/profile.d/conda.sh"
conda activate pacientes
cd "$SLURM_SUBMIT_DIR"
srun python generate_block.py tarea "$ETAPA" "$SLURM_ARRAY_TASK_ID"
