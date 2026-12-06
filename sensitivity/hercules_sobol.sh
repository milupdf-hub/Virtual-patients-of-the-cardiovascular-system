#!/bin/bash
# SLURM array: simulates the Sobol samples in N_TAREAS parts (one per task).
#SBATCH -J sobol_v5
#SBATCH -p atlas
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=2G
#SBATCH --time=01:00:00
#SBATCH --array=0-63%16
#SBATCH -o logs/sobol_%A_%a.out
#SBATCH -e logs/sobol_%A_%a.err
set -euo pipefail
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
source "$HOME/miniconda3/etc/profile.d/conda.sh"
conda activate pacientes
cd "$SLURM_SUBMIT_DIR"
srun python sobol_simulate.py "$SLURM_ARRAY_TASK_ID" 64
