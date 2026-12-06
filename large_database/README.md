# Large database: 32,000 virtual patients (2000 per cohort) on the Hércules cluster

**What it is:** the same v6 database (16 cohorts, same model, same profile of the Spanish population,
same filters and clinical criteria), but with **2000 patients per cohort instead of 200**. It is intended
to train AI models that need more data. The reference database of the project is still the
3200-patient one (`data/database_v6_realistic.csv`); the large one is an extension.

Files it produces (`data/` folder):

| File | Content |
|---|---|
| `database_v6_large_realistic.csv` | 32,000 patients; grades of hypertension and aortic stenosis with the real proportions |
| `database_v6_large_balanced.csv` | 32,000 patients; the same ones, except hypertension and aortic stenosis with grades in equal parts |
| `cohorts_v6_large_thresholds.csv` | Relative thresholds (p95 of LAP, median cardiac index by sex, …) of the 2000 healthy subjects |

The columns are exactly those of the v6 database, in the same order (dictionary: [`docs/data_dictionary.md`](../docs/data_dictionary.md)
and Appendix A of the technical report, `docs/report_en/sections/A_dictionary.tex`).

## Why Python and not OpenCOR

OpenCOR simulates the patients one at a time and is not installed on the cluster. Here the Python replica
of the final model (`baroreflex/baro_ursino.py` and `smith_py.py`) is used with a **batch engine**
(`engine.py`) that simulates hundreds of patients at once and reproduces what OpenCOR does:

- same equations, same constants as `model/smith_v5.cellml` (checked one by one) and same initial state;
- same numerical method as `model/smith_v5.sedml`: fixed-step Runge-Kutta 4 with 0.001 s, one output per step;
- same protocols as the v6 generators: chronic (reflex at rest, 60 s), acute shock and haemorrhage
  (rest 30 s → calibration of the reflex 40 s → disease with the reflex active 120 s);
- same clinical variables (last 5 complete beats, counted with the phase of the beat).

The cohorts are **not copied by hand**: `definitions.py` runs the configuration and functions part of
`scripts/generate_cohorts_v6.py` and `scripts/generate_comorbidities_v6.py`, so the ranges, criteria,
plausibility filters, quotas, profile and rules are literally those of the v6 database.

## Checks

1. **The engine reproduces OpenCOR** (`validate_engine.py`): patients of the v6 database are simulated again with
   their same parameters. Maximum difference in 32 patients of the 16 cohorts (chronic, cardiogenic shock and
   haemorrhages): SBP 0.10 mmHg, DBP 0.03, CVP 0.02, LAP 0.02, EF 0.02 points, HR 0.06 bpm, cardiac output
   0.003 L/min and mean aortic gradient 0.32 mmHg (`engine_validation.csv`).
2. **The block generator reproduces the v6 database**: with the v6 seed (2026) it draws exactly the
   same candidates and accepts exactly the same patients. Healthy cohort: the same 200 patients out of
   293 candidates (maximum SBP difference 0.05 mmHg). Cardiogenic shock (acute protocol with the
   baroreflex): the same 200 patients out of 478 candidates (SBP 0.04 mmHg, HR 0.07 bpm, resting SBP 0.10 mmHg).
3. **Test of every type of block** (blocks of 8 patients): comorbidities with severity quarters,
   cohorts with clinical grades (realistic and balanced), severity quarters, distributive shock and haemorrhage.

## How it is generated

- Each cohort is generated in **10 blocks of 200 patients**, each with its own seed
  (`[2026, type, cohort, mode, block]`). A block is exactly one cohort of the v6 database: the same
  Latin hypercube of 200 rows per round and the same quotas (clinical grades or severity quarters), so
  the proportions are the same as in v6.
- The candidates are simulated in batches (64–500 at once) and then reviewed **in order** with the same
  logic as the generator (quotas, filters, criterion), so the result is the same as if they were simulated
  one at a time.
- **Stage 1:** the 10 blocks of healthy subjects. **Stage 2:** the rest (170 blocks); the relative thresholds
  (p95 of LAP and CVP of the healthy subjects, median cardiac index of the healthy subjects of the same sex) are
  computed with the 2000 healthy subjects, with the same function `umbrales_de_sanos()` as in v6.
- Identifiers: `SANA_0001` … `SANA_2000` (those of block b go from 200·b + 1 to 200·b + 200).

## Files

| File | What it does |
|---|---|
| `engine.py` | Batch simulation (chronic, acute shock and haemorrhage protocols) and clinical variables |
| `definitions.py` | Loads the cohort definitions of the v6 generators (without copying them) |
| `generate_block.py` | Generates a block of 200 patients of a cohort → `results/<mode>/<cohort>_bXX.csv` |
| `tasks.py` | List of tasks of stages 1 (10) and 2 (170), the slowest first |
| `hercules_large.sh` | SLURM array (atlas partition, 1 CPU and 2 GB per task, at most 16 at a time) |
| `merge_large.py` | Merges the blocks into `data/database_v6_large_*.csv` and writes `generation_summary.csv` |
| `validate_engine.py` | Check 1 (engine versus OpenCOR) |

## Steps on Hércules

```bash
# 0. Code (large_hercules.tgz copied beforehand with scp); the "pacientes" environment already exists
cd ~/virtual-patients-of-the-cardiovascular-system && tar xzf ~/large_hercules.tgz
cd ~/virtual-patients-of-the-cardiovascular-system/large_database && mkdir -p logs
conda activate pacientes

# 1. Stage 1: healthy subjects (10 tasks, a few minutes)
sbatch --array=0-9 hercules_large.sh 1
squeue -u "$USER"

# 2. Stage 2 (once stage 1 has finished): 170 tasks, at most 16 at a time
sbatch --array=0-169%16 hercules_large.sh 2

# 3. Check and pack the results
sacct -u "$USER" -S today --format=JobID,State,Elapsed,MaxRSS | grep -v COMPLETED
ls results/*/*_b??.csv | wc -l          # there must be 180
tar czf ~/results_large.tgz results
```

If a task fails or is interrupted, just launch the same stage again: the finished blocks are skipped.

## Results (30/11/2026)

Stage 1 on 27/11 (job 20015592) and stage 2 on 30/11 (job 20015679), on the atlas partition of Hércules,
with no failed task. **180 complete blocks, 32,000 patients in each version**:
92,323 candidates evaluated and 127,834 simulations (the extra ones are candidates simulated in batches that
were no longer needed), **28.2 CPU hours** in total; the slowest block (HTN + HFpEF) took 62 minutes.

| Cohort | Version | Candidates evaluated | Accepted | Acceptance | CPU hours |
|---|---|---:|---:|---:|---:|
| Healthy | realistic (and balanced) | 2,946 | 2,000 | 67.9 % | 0.6 |
| Hypertension | realistic | 5,603 | 2,000 | 35.7 % | 1.0 |
| HF with reduced EF | realistic (and balanced) | 3,446 | 2,000 | 58.0 % | 0.8 |
| HF with preserved EF | realistic (and balanced) | 5,911 | 2,000 | 33.8 % | 2.1 |
| Right HF | realistic (and balanced) | 2,221 | 2,000 | 90.0 % | 0.6 |
| Pulmonary hypertension | realistic (and balanced) | 2,047 | 2,000 | 97.7 % | 0.6 |
| Aortic stenosis | realistic | 3,385 | 2,000 | 59.1 % | 0.6 |
| Cardiogenic shock | realistic (and balanced) | 4,552 | 2,000 | 43.9 % | 3.7 |
| Distributive shock | realistic (and balanced) | 3,503 | 2,000 | 57.1 % | 1.0 |
| Compensated haemorrhage | realistic (and balanced) | 2,880 | 2,000 | 69.4 % | 1.8 |
| Haemorrhagic shock | realistic (and balanced) | 2,504 | 2,000 | 79.9 % | 1.8 |
| Mitral stenosis | realistic (and balanced) | 2,275 | 2,000 | 87.9 % | 0.6 |
| Hypertension | balanced | 2,858 | 2,000 | 70.0 % | 0.6 |
| Aortic stenosis | balanced | 3,002 | 2,000 | 66.6 % | 0.6 |
| HTN + HFpEF | both | 27,931 | 2,000 | 7.2 % | 7.4 |
| HTN + aortic stenosis | both | 3,113 | 2,000 | 64.2 % | 0.6 |
| HTN + HFrEF | both | 7,944 | 2,000 | 25.2 % | 2.1 |
| Biventricular HF | both | 6,202 | 2,000 | 32.2 % | 1.7 |

**Comparison with the 3200-patient v6 database** (`data/database_v6_realistic.csv`):

- Same columns in the same order, no empty values in the clinical variables and unique identifiers.
- Identical clinical grades: hypertension 70 / 26.5 / 3.5 % (realistic) and 33.5 / 33.5 / 33 % (balanced);
  aortic stenosis 57 / 43 % and 50 / 50 %. The other cohorts, 25 % of patients in each severity quarter.
- Acceptance is that of v6 (healthy 67.9 % versus 68.3 %; cardiogenic shock 43.9 % versus 41.8 %;
  HTN + HFpEF 7.2 % versus 6.8 %).
- **The medians of each cohort barely change with 10 times more patients:** at most 2.3 mmHg in SBP
  (aortic stenosis), 1.6 in DBP, 0.6 points in EF, 1.8 bpm in HR, 0.03 L/min/m² in the cardiac
  index, 0.6 mmHg in CVP and 1.1 in LAP and mean PAP. The 3200-patient database was already representative.
- Relative thresholds of the healthy subjects (200 healthy in v6 → 2000 healthy): LAP p95 14.1 → 13.6 mmHg; LAP p5
  6.8 → 7.0; CVP p95 7.4 → 7.3; CVP p5 3.8 → 3.5; median cardiac index 2.84 → 2.81 L/min/m² in men
  and 2.48 → 2.47 in women.

`generation_summary.csv` also contains the rejection reasons of each cohort. The intermediate blocks
(`results/`, 73 MB) are not uploaded to GitHub.
