# Virtual patients of the cardiovascular system

**A haemodynamic model to generate synthetic databases of healthy and diseased patients.**
Internship at the **DaSCI** institute (Data Science and Computational Intelligence), University of Granada, October–December 2026.

*Versión en español: [README.es.md](README.es.md)*

---

## Quick access

| | What it is | Link |
|---|---|---|
| **Web simulator** | Generate a virtual patient (or create your own) and watch their circulation beat by beat, in the browser, with nothing to install. In Spanish, French and English. | **[Open the simulator](https://milupdf-hub.github.io/simulador-pacientes-virtuales/?lang=en)** |
| **Database website** | Explore the 32,000 patients without programming: summary by cohort, distributions, relationships between variables, a record for each patient and download. In Spanish, French and English. | **[Open the exploration website](https://pacientes-virtuales-v6.streamlit.app/?lang=en)** |
| **Database (CSV)** | Final database of 3200 patients and large database of 32,000, each in a realistic and a balanced version. | **[`data/` folder](data/README.md)** |
| **Technical report** | Full documentation of the project (31 pages): model, patient profile, generation, validation, AI use case and limitations. | **[PDF in English](docs/report_en/report_en.pdf)** · **[PDF en español](docs/report_es/report_es.pdf)** |
| **Data dictionary** | The 75 columns of the database, one by one, and how each cohort is generated. | **[docs/data_dictionary.md](docs/data_dictionary.md)** |

> The data are **synthetic**: they come from a mathematical model and do not correspond to any real person.

![Web simulator: patient with heart failure with reduced ejection fraction](docs/report_en/figures/simulator.png)

---

## The project in brief

Clinical data are hard to obtain and to share, and they rarely include every test of the same patient. **Virtual patients** are an alternative: people simulated with a model of physiology, who can be generated in any quantity, without privacy issues, and knowing exactly which disease each one has and why.

The project starts from the minimal circulation model of **Smith et al. (2004)**, corrects it, adds the **baroreflex of Ursino (1998)**, realistic filling pressures and each patient's body size, and uses it to generate databases of healthy and diseased patients who meet the clinical criteria of their disease.

| In numbers | |
|---|---|
| Patients | **3200** in the reference database and **32,000** in the large database (Hércules cluster, University of Granada) |
| Cohorts | **16**: healthy subjects, 11 diseases and 4 combinations of two diseases |
| Variables per patient | **75 columns**: profile, model parameters (the causes) and **17 clinical variables** (the consequences) |
| External validation | **44 of 62** comparisons with real patients (15 registries, trials and guidelines) within the published mean ± SD |
| AI use case | Complete combination of diseases correctly recognised in **26 %** of patients with the consultation, **70 %** with the echocardiogram and **90 %** with catheterisation |
| Tools | Web simulator and exploration website, in **Spanish, French and English** |

---

## The database

**Database v6 (final version): 3200 virtual patients**, in two versions that differ only in the grades of hypertension and aortic stenosis:

| Version | File | Use |
|---|---|---|
| Realistic | [`data/database_v6_realistic.csv`](data/database_v6_realistic.csv) | Evaluating algorithms and descriptive studies: grades in the proportions reported in the literature |
| Balanced | [`data/database_v6_balanced.csv`](data/database_v6_balanced.csv) | Training algorithms: the same number of patients in each grade |

**Large database: 32,000 patients** (2000 per cohort), generated on the Hércules cluster with the same rules: [`data/database_v6_large_realistic.csv`](data/database_v6_large_realistic.csv) and [`data/database_v6_large_balanced.csv`](data/database_v6_large_balanced.csv) (about 29 MB each). Details in [`large_database/README.md`](large_database/README.md).

- **Single-disease cohorts** (200 patients each in the reference database): hypertension, heart failure with reduced and with preserved ejection fraction, right heart failure, pulmonary hypertension, aortic stenosis, mitral stenosis, cardiogenic shock, distributive shock, compensated haemorrhage and haemorrhagic shock, plus a cohort of **healthy people**.
- **Comorbidities**: hypertension + HFpEF, hypertension + aortic stenosis, hypertension + HFrEF and biventricular heart failure.
- **11 labels**: one 0/1 column per disease, for multi-label classification.
- **Profile of each patient**: age, sex, height, weight, smoking and diabetes drawn from the Spanish population, with the age and sex typical of their disease; the profile modifies the model parameters.
- For each patient: **model parameters** (the causes) and **17 clinical variables** (blood pressure, heart rate, volumes, ejection fraction, cardiac output and index, central venous, left atrial and pulmonary pressures, valve gradients).
- **Column names and text values are in Spanish** (for example `PAS_mmHg` = systolic blood pressure, `cohorte` = cohort). Every column is described in English in the [data dictionary](docs/data_dictionary.md) and in Appendix A of the [technical report](docs/report_en/report_en.pdf).

> The two versions share the patients of almost every cohort: do not merge them into a single file, and do not train on one and evaluate on the other without first removing the shared patients.

**Database and simulator: what each one is for.** The database is the main result: thousands of patients already simulated and labelled, to study cardiovascular diseases and to train and evaluate artificial intelligence algorithms. The simulator is a window onto the model that generates it: it simulates one patient at a time, with the same rules as the generator, and shows instantly what changes when a parameter is modified; it is useful to understand the model, for teaching and for demonstrations.

![Database exploration website: summary of the 32,000 patients](docs/report_en/figures/app.png)

---

## Repository structure

```
data/            final databases (v6 and large database) and earlier versions             → data/README.md
docs/            technical report in Spanish (report_es/) and English (report_en/),
                 data dictionary, annotated references and AI results
web/             web simulator (simulator/) and exploration website (Streamlit)           → web/README.md
model/           CellML and SED-ML models for OpenCOR; the final model is smith_v5.cellml
scripts/         database generators (OpenCOR Python console) and merging of the database
notebooks/       Jupyter analyses: validation, sensitivity, cohorts, profile, AI and external validation
baroreflex/      development and validation of the baroreflex and of the final model in Python → baroreflex/README.md
sensitivity/     global sensitivity analysis (Sobol indices) on the Hércules cluster       → sensitivity/README.md
large_database/  large database of 32,000 patients: batch engine and cluster tasks         → large_database/README.md
```

Folder and file names, code comments and the guides of each folder are in English. The names of the database columns and their values, and the names of variables and functions in the code, are in Spanish.

---

## Model

### Base model
- Minimal model of **Smith, Chase, Nokes, Shaw and Wake (2004)**, *Medical Engineering & Physics* 26:131–139: 6 compartments (ventricles, aorta, vena cava, pulmonary artery and vein), 4 valves and interaction between the ventricles through the septum.
- CellML implementation from the Physiome Model Repository, simulated in **OpenCOR**.
- **Correction:** the repository version could only simulate 13 beats (9.75 s), because the cardiac cycle was programmed with 13 `if` cases; they were replaced by `tau = time − period · floor(time / period)` (`model/smith_chase_continuous.cellml`).

### Final model: Smith + baroreflex (`model/smith_v5.cellml`)
The file is called `smith_v5` because it is the fifth version of the model; it is the final model of the project, used to generate the v5 and v6 databases.

1. **Carotid baroreflex of Ursino (1998)**, *Am J Physiol* 275:H1733: afferent pathway, sympathetic and vagal pathways and four effectors (heart rate, systemic resistance, contractility and venous unstressed volume), with the equations and parameters of the article. Adaptations: the set point is each patient's resting mean arterial pressure, the reflex is calibrated with the patient's pulsatile pressure, and the pure delays are approximated with first-order filters. The cardiac cycle is integrated with a phase (dφ/dt = 1/T) so that the period can change from beat to beat.
2. **Systole that shortens as heart rate rises** (Ursino 1998, Eq. 22): cardiac output is maintained when heart rate increases.
3. **Realistic filling pressures:** venous elastances and diastolic stiffness adjusted for CVP ≈ 5 and LAP ≈ 10 mmHg (previously ≈ 2), normal pulmonary resistance (1.3 Wood units) and a stressed volume of 1860 mL (Ursino's; previously 1500).

Nominal patient of the final model at rest: **120/81 mmHg, HR 80 bpm, CO 5.5 L/min, EF 60 %, CVP 5.2, LAP 9.7 and mean PAP 16.9 mmHg**.

### Simulation
- Method: **4th-order Runge-Kutta, step 0.001 s** (CVODE with its default settings fails at the valve discontinuities).
- Chronic diseases: 60 s; acute diseases (haemorrhages and cardiogenic shock): 30 s of rest + 40 s of calibration of the reflex + 120 s with the disease. Clinical variables over the **last 5 beats**.
- The model exists in three implementations that give the same results: CellML (OpenCOR), Python (analyses and large database) and JavaScript (web simulator).

> Note: the CellML labels the pressures in kPa, but the values correspond to **mmHg**.

---

## Validation

| What | Result |
|---|---|
| Corrected Smith model versus the original article | 116/79 mmHg (article: 120/80); R_sys × 2 → 164/132 at beat 6 (article: 165/130) |
| Corrected Smith model versus the OpenCOR reference of the group's previous work | p99 error < 0.3 % of the peak in pressures and volumes (`notebooks/03_validation.ipynb`) |
| Python version of the model versus OpenCOR | < 0.3 % of the peak; the generated CellML files match Python with an error of 10⁻¹¹ (`baroreflex/`) |
| Baroreflex versus Ursino (1998), 10 % haemorrhage in 5 s | MAP −11 % (Ursino −10 %), CO −13 % (−16 %), R +4 % (+9 %), HR +6 % (+9 %); without venoconstriction CO falls by 15 %: it is the mechanism that most sustains it, as in the article |
| Final model versus the ATLS classification of haemorrhage | Blood pressure maintained up to ~25 % loss (classes I–II), hypotension with tachycardia at 30–35 % (class III), collapse at 40 % (class IV) |
| Web simulator (JavaScript) versus OpenCOR | 160 patients of the v6 database (10 per cohort): maximum difference of 0.1 mmHg in blood pressure and 0.05 bpm in HR (`web/simulator/validate_v6.js`) |
| Batch engine of the large database versus OpenCOR | Maximum difference of 0.1 mmHg in SBP and 0.07 bpm in HR; with the v6 seed it accepts exactly the same patients in the healthy and cardiogenic shock cohorts |
| v6 cohorts versus real patients (registries, trials and guidelines) | **44 of 62** comparisons within the published mean ± SD (`notebooks/10_external_validation_v6.ipynb`) |

![External validation: v6 cohorts versus real patients](docs/report_en/figures/validation_v6.png)

---

## Main findings

- **With the baroreflex, the model responds to haemorrhage like a real patient:** tachycardia, narrowing of the pulse pressure and defence of the diastolic pressure; without it, heart rate does not change. There was no human model with a baroreflex ready for OpenCOR: the Ursino baroreflex added to the Smith model is a contribution of this work.
- **Without explicit control, a synthetic cohort does not reproduce real epidemiology:** the model naturally generates 44–52 % of grade 3 hypertension (3.5 % in the population); that is why there is a realistic and a balanced version.
- **Severe cases with two diseases rarely remain compensated:** in severe hypertension + HFpEF only one in 35 candidates is accepted.
- **Global sensitivity (Sobol indices, 61,440 simulations on the Hércules cluster):** the diastolic stiffness of the left ventricle is the most influential parameter; systemic resistance and heart rate determine the diastolic and mean pressures, and contractility determines the ejection fraction.
- **Large database:** with 10 times more patients, the medians of each cohort change by at most 2.3 mmHg in SBP and 0.6 points in EF: the 3200-patient database was already representative.
- **Artificial intelligence:** the diseases fall into three diagnostic levels consistent with clinical practice. Hypertension and distributive shock are recognised at the consultation; heart failure with reduced EF, the stenoses and cardiogenic and hypovolaemic shock need the echocardiogram; heart failure with preserved EF, right heart failure, compensated haemorrhage and pulmonary hypertension need catheterisation. Details in [`docs/ai_results.md`](docs/ai_results.md).

## Limitations

Carotid, short-term baroreflex only (no hormones or fluid shift from the tissues), so heart rate rises less than in clinical practice; collapse with blood losses of 40 % or more; slightly negative central venous pressure in haemorrhagic shock (the veins do not collapse); no atria or valve regurgitation; mitral stenosis only moderate, and a mean mitral gradient of about 4 mmHg already in healthy subjects (close to the 5 mmHg threshold of the mitral stenosis criterion); individual variability of ± 20 % still to be justified with real data. Section 8 of the technical report describes them in detail.

## Future work

- Automatically calibrate the ranges of each cohort against registries of real patients, with many more simulations on the computing cluster.
- Add atria, valve regurgitation and venous collapse to the model.
- Justify the individual variability with real data and extend the profile to people under 30 and over 80.
- In the artificial intelligence part: repeated cross-validation, prediction of the grade of the disease and an "undetermined" output.

---

## How to reproduce the v6 database

The generators run in the **OpenCOR Python console**; the merging, in the Terminal with the project's `.venv` environment. All the sampling uses a fixed seed, so the results are reproducible.

| Step | Where | Script | Output |
|---|---|---|---|
| 1 | OpenCOR | `generate_cohorts_v6.py` (realistic version) | `data/cohorts_v6_realistic.csv` (and the thresholds of the healthy subjects, `data/cohorts_v6_realistic_thresholds.csv`) |
| 2 | OpenCOR | `generate_cohorts_v6_balanced.py`: generates only hypertension and aortic stenosis and copies the rest from the realistic version | `data/cohorts_v6_balanced.csv` |
| 3 | OpenCOR | `generate_comorbidities_v6.py` | `data/comorbidities_v6.csv` |
| 4 | Terminal | `merge_database_v6.py` | `data/database_v6_realistic.csv` and `data/database_v6_balanced.csv` |
| 5 (optional) | Hércules cluster | `large_database/` (steps in [`large_database/README.md`](large_database/README.md)) | `data/database_v6_large_realistic.csv` and `data/database_v6_large_balanced.csv` |

In OpenCOR:

```python
%run "/path/to/project/scripts/generate_cohorts_v6.py"
```

In the Terminal:

```bash
cd virtual-patients-of-the-cardiovascular-system
source .venv/bin/activate
python scripts/merge_database_v6.py
```

> **Important: close and reopen OpenCOR before each large generation.** OpenCOR does not release all its memory between simulations: after about 3500 simulations in a row in the same session it used up to 33 GB and macOS stopped it. Also use `caffeinate -d` in the Terminal so that the Mac does not go to sleep.

Step 2 needs the result of step 1 (it copies the cohorts that are the same in both versions); if only other cohorts were regenerated, `python scripts/rebuild_balanced_v6.py` is enough, without OpenCOR. Step 3 uses the thresholds of the healthy cohort from step 1. For a quick test, set `N_POR_COHORTE = 4` before launching a generator. The same steps are in Appendix B of the technical report.

### Scripts

| Script | Purpose |
|---|---|
| `generate_cohorts_v6.py`, `_v6_balanced.py`, `generate_comorbidities_v6.py` | Current generators (v6: patient profile and fixes from the external validation) |
| `rebuild_balanced_v6.py`, `merge_database_v6.py` | Rebuild the balanced version without OpenCOR and merge the v6 database |
| `patient_profile.py` | Patient profile: draw from the Spanish population and its effect on the model parameters |
| `calibration_age/`, `calibration_bmi/`, `calibration_diabetes/`, `calibration_medication/` | Calibration of the profile factors (age, BMI, diabetes) and of the simulator's medications, with their results in JSON |
| `generate_cohorts_v5.py`, `_v5_balanced.py`, `generate_comorbidities_v5.py`, `merge_database_v5.py` | v5 database (model with baroreflex; haemorrhages with the reflex active) |
| `explore_v5.py`, `haemorrhage_v5.py` | Exercises: beats with the phase, 20 % haemorrhage with and without baroreflex |
| `test_baroreflex.py`, `test_v5.py` | Tests of the models with baroreflex in OpenCOR (comparison with Python) |
| `generate_cohorts.py`, `_v2`, `_v3`, `_v4`, `generate_comorbidities.py`, `merge_database.py` | Earlier versions (unmodified Smith model) |
| `generate_patients.py` | First generator (3 test patients) |
| `sensitivity.py` | Local sensitivity analysis of 12 parameters and sweep of aortic stenosis |
| `calibration_v3.py` | Calibration of the new cohorts of v3 |
| `compare_validation.py` | Comparison with the reference of the previous work |

### Notebooks

| Notebook | Content |
|---|---|
| `01_patient_zero.ipynb` | First analysis of the nominal patient |
| `02_patient_comparison.ipynb` | Nominal versus hypertensive patient; beat-to-beat equilibrium |
| `03_validation.ipynb` | Validation against the reference of the previous work |
| `04_sensitivity.ipynb` | Local sensitivity analysis: response curves and map of coefficients |
| `05_cohort_analysis.ipynb` | Quality checks, clinical profile and AI classifier for one version of the cohorts |
| `06_ai_diagnosis.ipynb` | First AI use case (v4 database) |
| `07_profile.ipynb` | Tests of the patient profile: BMI, blood volume, stiffness with age, HR by sex and age |
| `08_spanish_population.ipynb` | Data of the Spanish population to draw the profile |
| `09_ai_diagnosis_v6.ipynb` | AI use case with the v6 database: profile, sex bias and measurement noise |
| `10_external_validation_v6.ipynb` | External validation: each v6 cohort versus published real patients |

---

## Evolution of the database

| Version | Patients | What is new |
|---|---|---|
| v1 | 1600 (8 cohorts) | First generation with Latin hypercube sampling and filters |
| v2 | 1600 | Variable blood volume, fluid retention in heart failure and a physical filter |
| v3 | 2400 + 800 | Cardiogenic and distributive shock, hypovolaemia and mitral stenosis; first comorbidities |
| v4 | 2200 + 800 | Quotas by clinical grade: realistic and balanced versions |
| v5 | 2400 + 800 | Model with baroreflex and realistic filling pressures; compensated haemorrhage and haemorrhagic shock |
| **v6** | **2400 + 800** | **Profile of each patient (Spanish population), body size, cardiac index and fixes from the external validation** |
| v6 large | 24,000 + 8000 | The same database with 2000 patients per cohort, generated on the Hércules cluster |

---

## Documentation

- **Technical report:** [PDF in English](docs/report_en/report_en.pdf) (LaTeX source in `docs/report_en/`) and [PDF in Spanish](docs/report_es/report_es.pdf) (`docs/report_es/`; the Spanish original is the reference version).
- [`docs/data_dictionary.md`](docs/data_dictionary.md): all the columns of the database and the definition of each cohort.
- [`docs/references.md`](docs/references.md): annotated bibliography and sources of the epidemiological and clinical data.
- [`docs/ai_results.md`](docs/ai_results.md): results of the artificial intelligence use case.
- [`web/README.md`](web/README.md) and [`web/simulator/README.md`](web/simulator/README.md): the exploration website and the simulator.
- [`baroreflex/README.md`](baroreflex/README.md), [`sensitivity/README.md`](sensitivity/README.md) and [`large_database/README.md`](large_database/README.md): baroreflex, global sensitivity and large database.

## How to cite

> ARAB SLIMANI, E. M. (2026). *Virtual patients of the cardiovascular system: a haemodynamic model to generate synthetic databases of healthy and diseased patients.* Technical report, DaSCI institute, University of Granada.

## Author

**El Miloud ARAB SLIMANI**, Licence 3 Sciences pour la Santé, parcours Numérique en Santé (ILIS, Université de Lille).
Internship at the DaSCI institute (University of Granada), supervised by **Dr Rocío Romero Zaliz**.
The large simulations were run on the **Hércules** computing cluster of the University of Granada.
