# Data

**To use the database, the four files in the next table are all you need.** The rest of the folder contains
intermediate cohorts, earlier versions and test simulations, which are kept so that the work can be reproduced.

All the data are **synthetic**: they come from the mathematical model and do not correspond to any real person.

## Final database (v6)

| File | Patients | Version | Use |
|---|---|---|---|
| [`database_v6_realistic.csv`](database_v6_realistic.csv) | 3200 | Realistic | Reference database: evaluating algorithms and descriptive studies |
| [`database_v6_balanced.csv`](database_v6_balanced.csv) | 3200 | Balanced | Training algorithms |
| [`database_v6_large_realistic.csv`](database_v6_large_realistic.csv) | 32,000 | Realistic | Same, with 2000 patients per cohort (29 MB) |
| [`database_v6_large_balanced.csv`](database_v6_large_balanced.csv) | 32,000 | Balanced | Same, with 2000 patients per cohort (29 MB) |

- One row per patient and **75 columns**: identification and 11 labels 0/1 (one per disease), grade and severity,
  profile (age, sex, height, weight, smoking, diabetes…), model parameters and 17 clinical variables.
  Column names and text values are in Spanish; every column is described in English in the
  **[data dictionary](../docs/data_dictionary.md)**.
- **16 cohorts**: healthy subjects, 11 diseases and 4 comorbidities (200 patients per cohort in the 3200-patient
  database; 2000 in the large database).
- **Realistic or balanced**: only the grades of hypertension and aortic stenosis change (population proportions
  or the same number in each grade). The other cohorts are identical in both versions, so **do not merge them
  into a single file**, and do not train on one and evaluate on the other without first removing the shared
  patients.
- They can be read directly with pandas: `pd.read_csv("data/database_v6_realistic.csv")`. The `grado` (grade)
  column is empty in the healthy cohort and in the four comorbidities; for the large database, read with
  `low_memory=False` to avoid a dtype warning.
- To explore them without programming: [exploration website](https://pacientes-virtuales-v6.streamlit.app/?lang=en).

## Auxiliary files of v6

| File | Content |
|---|---|
| `cohorts_v6_realistic.csv`, `cohorts_v6_balanced.csv` | The 12 cohorts without comorbidity (the healthy one and the 11 single-disease cohorts), before merging them with the comorbidities |
| `comorbidities_v6.csv` | The 4 cohorts with two diseases |
| `*_thresholds.csv` | Relative thresholds computed with the healthy patients (5th and 95th percentiles of left atrial pressure and CVP, median cardiac output and cardiac index, also by sex) |
| `*_rejected.csv` | Simulated candidates that did not meet the clinical criteria (to study acceptance) |
| `spain_population_2025.csv` | Spanish population by age and sex (INE, 1/1/2025), used to draw the profile |

## Earlier versions and tests

| Files | Content |
|---|---|
| `database_v4_*.csv`, `database_v5_*.csv` | Databases of versions 4 and 5 |
| `cohorts_v1*` … `cohorts_v5*`, `comorbidities_v3*`, `comorbidities_v5*` | Cohorts of versions 1 to 5 |
| `smith2004_nominal.csv`, `smith2004_Rsys_x2.csv`, `smith2004_nominal_parameters.csv`, `smith_all_data.csv` | Simulations of the corrected Smith model (nominal patient and doubled systemic resistance) for the validation against the article |
| `test_baroreflex_opencor.csv`, `test_v5_opencor.csv` | Tests of the models with baroreflex in OpenCOR, to compare them with Python |
| `sensitivity.csv`, `sensitivity_stenosis.csv` | Local sensitivity analysis and sweep of aortic stenosis |
| `calibration_v3.csv` | Calibration of the new cohorts of v3 |

The evolution of each version is described in the [main README](../README.md#evolution-of-the-database) and in the
technical report.
