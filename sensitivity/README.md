# Global sensitivity analysis of the final model (Sobol indices) on the Hércules cluster

**Question:** which model parameters explain the differences between patients in each clinical variable?

- **Inputs (13):** the parameters that vary between patients in the database: 11 model parameters
  × 0.8–1.2 (contractilities, diastolic stiffness, resistances, elastances), beat duration
  0.65–0.95 s and volume 1860 ± 186 mL. Patient of reference size, baroreflex at rest, 60 s.
- **Outputs (9):** SBP, DBP, MAP, EF, EDV, CO, CVP, LAP and mean PAP.
- **Model:** Python replica of the final model (`baroreflex/exp9/replicate.py`), which reproduces OpenCOR with
  less than 0.07 mmHg of difference. With the nominal values it gives 119.7/80.9 mmHg, EF 59.6 %, CVP 5.2,
  LAP 9.7 and mean PAP 16.9 mmHg, like the nominal patient of the data dictionary.
- **Method:** Saltelli design with a Sobol sequence (N = 4096 → 4096 × 15 = 61,440 simulations),
  first-order (S1, Saltelli 2010 estimator) and total (ST, Jansen estimator) indices, with
  95 % bootstrap confidence intervals. It only needs numpy, scipy, pandas and matplotlib.

Results: `sobol_indices.csv` and `sobol.png` (summary in the main README and in section 2.6 of the technical report).

## Files

| File | What it does |
|---|---|
| `sobol_common.py` | Inputs, ranges, outputs and the function that simulates a batch of patients |
| `sobol_samples.py` | Step 1: generates `samples.npz` (matrices A, B and AB_i) |
| `sobol_simulate.py` | Step 2: simulates one part (one task of the SLURM array) → `results/part_XXX.npz` |
| `hercules_sobol.sh` | SLURM array: 64 tasks of 960 patients, at most 16 at a time (atlas partition) |
| `sobol_analyse.py` | Step 3: joins the parts and computes S1 and ST → `sobol_indices.csv` and `sobol.png` |

## Steps on Hércules

```bash
# 1. Environment (only once)
conda_install                      # installs Miniconda in ~/miniconda3 (accept the licence)
source ~/miniconda3/etc/profile.d/conda.sh
conda create -y -n pacientes -c conda-forge --override-channels python=3.11 numpy scipy pandas matplotlib

# 2. Code (sobol_hercules.tgz copied beforehand with scp)
mkdir -p ~/virtual-patients-of-the-cardiovascular-system && tar xzf ~/sobol_hercules.tgz -C ~/virtual-patients-of-the-cardiovascular-system
cd ~/virtual-patients-of-the-cardiovascular-system/sensitivity && mkdir -p logs
conda activate pacientes
python sobol_samples.py 4096

# 3. Test with a single task (a few minutes), and check time and memory
sbatch --array=0 hercules_sobol.sh
squeue -u "$USER"
sacct -u "$USER" -S today --format=JobID,State,Elapsed,MaxRSS

# 4. The rest (tasks already done are skipped)
sbatch hercules_sobol.sh

# 5. Analysis on a compute node
srun -p atlas --mem=2G --time=00:15:00 python sobol_analyse.py
```

Cluster usage: at most 16 CPUs at a time (well below the 10 % recommended by the user guide).
