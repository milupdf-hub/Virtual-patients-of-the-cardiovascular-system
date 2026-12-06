# Data dictionary: virtual patient database v6 (final version)

**Files:** `data/database_v6_realistic.csv` and `data/database_v6_balanced.csv` (3200 patients each). **Large database:** `data/database_v6_large_realistic.csv` and `data/database_v6_large_balanced.csv` (32,000 patients each, same columns; section 6).
**Size:** one row per patient, 75 columns.
**Model:** the **final model** of the project: Smith et al. (2004), corrected, with the carotid baroreflex of Ursino (1998), a systole that shortens as heart rate rises and realistic filling pressures (`model/smith_v5.cellml`: the file is called v5 because it is the fifth version of the model). In v6 each patient also has a **profile** (age, sex, body size and risk factors) drawn from the Spanish population.
**Generation:** `scripts/generate_cohorts_v6.py` (realistic and balanced modes), `scripts/generate_comorbidities_v6.py`, `scripts/rebuild_balanced_v6.py` and `scripts/merge_database_v6.py`; the profile, in `scripts/patient_profile.py`. Large database: `large_database/`.
**Author:** El Miloud ARAB SLIMANI (internship at DaSCI, University of Granada, 2026)

> **Language:** column names and text values are in Spanish, as in the CSV files; this dictionary describes them in English. Common abbreviations used in the column names: PAS = systolic blood pressure (SBP), PAD = diastolic blood pressure (DBP), PAM = mean arterial pressure (MAP), FC = heart rate (HR), VS = stroke volume (SV), FE = ejection fraction (EF), GC = cardiac output (CO), IC = cardiac index (CI), PVC = central venous pressure (CVP), PAI = left atrial pressure (LAP), PAP = pulmonary arterial pressure; `lpm` = beats per minute (bpm), `pct` = %.

> **Units:** the CellML file labels the pressures in kPa, but the values correspond to **mmHg**. In this dictionary all pressures are given in mmHg and the parameters in the equivalent units (mmHg/mL, mmHg·s/mL).

> The earlier databases are kept for comparison: v5 (3200 patients, all of the same size and without a profile) in `data/database_v5_*.csv` and v4 in `data/database_v4_*.csv`. Changes with respect to v5 in section 7. Sources of all the values: `docs/references.md` (section 8 for v6).

---

## 1. The two versions

| | `realista` (realistic) | `equilibrado` (balanced) |
|---|---|---|
| What it is for | Evaluating algorithms and descriptive studies | Training AI algorithms |
| Hypertension grades | 70 % grade 1 · 26.5 % grade 2 · 3.5 % grade 3 (LASI study) | 1/3 of each grade |
| Aortic stenosis grades | 57 % moderate · 43 % severe (Tromsø study, approximate equivalence) | 50 % / 50 % |
| Other cohorts | Identical in both versions (25 % of patients in each severity quarter) | |

**Important:** the two versions share **2800 identical patients** (all cohorts except `hipertension` and `estenosis_aortica`; 28,000 in the large database). An algorithm must not be trained on one version and evaluated on the other without first separating those patients. In the `hipertension` and `estenosis_aortica` cohorts the patients are different even if they share an identifier.

**Do not merge the two versions into a single file:** you would get 6400 rows of only 3600 different patients (2800 exact copies; in the large database, 64,000 rows of 36,000 patients), the identifiers of `hipertension` and `estenosis_aortica` would be repeated with different people, and the grades of those two diseases would end up in proportions that are neither the real ones nor equal (hypertension: 52 / 30 / 18 %). To have more patients, use the large database; to have more cases of hypertension or aortic stenosis, add only those two cohorts of the balanced version to the realistic one, with new identifiers.

**"Realistic" refers only to the severity within hypertension and aortic stenosis.** The prevalence between diseases is not that of the population: each cohort has 200 patients (2000 in the large database).

## 2. Composition

| Cohort (`cohorte`) | Meaning | Active labels | Baroreflex | Mean age | Women |
|---|---|---|---|---|---|
| `sana` | Healthy | none | at rest | 47 | 58 % |
| `hipertension` | Hypertension | `et_hta` | at rest | 61 | 40 % |
| `ic_fe_reducida` | HF with reduced EF (HFrEF) | `et_icfer` | at rest | 63 | 24 % |
| `ic_fe_conservada` | HF with preserved EF (HFpEF) | `et_icfep` | at rest | 61 | 54 % |
| `ic_derecha` | Right HF | `et_ic_derecha` | at rest | 63 | 28 % |
| `hipertension_pulmonar` | Pulmonary hypertension | `et_htp` | at rest | 49 | 66 % |
| `estenosis_aortica` | Aortic stenosis | `et_estenosis_aortica` | at rest | 69 | 46 % |
| `shock_cardiogenico` | Cardiogenic shock | `et_shock_cardiogenico` | **active** | 64 | 27 % |
| `shock_distributivo` | Distributive shock | `et_shock_distributivo` | at rest | 57 | 30 % |
| `hemorragia_compensada` | Compensated haemorrhage | `et_hipovolemia` | **active** | 50 | 23 % |
| `shock_hemorragico` | Haemorrhagic shock | `et_shock_hipovolemico` | **active** | 50 | 22 % |
| `estenosis_mitral` | Mitral stenosis | `et_estenosis_mitral` | at rest | 57 | 83 % |
| `hta_icfep` | Hypertension + HFpEF | `et_hta`, `et_icfep` | at rest | 62 | 51 % |
| `hta_estenosis_aortica` | Hypertension + aortic stenosis | `et_hta`, `et_estenosis_aortica` | at rest | 69 | 53 % |
| `hta_icfer` | Hypertension + HFrEF | `et_hta`, `et_icfer` | at rest | 59 | 30 % |
| `ic_biventricular` | Biventricular HF | `et_icfer`, `et_ic_derecha` | at rest | 63 | 26 % |

200 patients per cohort (2000 in the large database). Mean age and percentage of women of the accepted patients (realistic version); age and sex are drawn from those of clinical registries of each disease (section 4.1). HF = heart failure; EF = ejection fraction.

Total per label: HTN 800 · HFrEF 600 · HFpEF 400 · right HF 400 · aortic stenosis 400 · the rest 200.

**Baroreflex "at rest":** in chronic diseases the baroreflex is assumed to have reset to the patient's blood pressure ("resetting") and does not act at rest; it is simulated switched off, which gives the same result. **"Active":** in acute diseases (cardiogenic shock and haemorrhages) the reflex responds to the problem, with tachycardia and vasoconstriction (section 4.2).

---

## 3. Columns

### 3.1 Identification and labels

| Column | Type | Description |
|---|---|---|
| `id` | text | Patient identifier: name of the cohort in capitals + number (e.g. `SHOCK_HEMORRAGICO_0042`). Unique within each file. |
| `cohorte` | text | Group with which the patient was generated (table in section 2). |
| `n_enfermedades` | integer | Number of diseases: 0 = healthy, 1 = one disease, 2 = comorbidity. |
| `modelo` | text | Model with which the patient was generated: `Smith 2004 v5 + barorreflejo (Ursino 1998) + perfil del paciente (v6)`. "v5" is the version of the file of the final model (`smith_v5.cellml`); the exploration website shows it as "Final model". |
| `et_hta` | 0/1 | Arterial hypertension |
| `et_icfer` | 0/1 | Heart failure with reduced ejection fraction (chronic, stable) |
| `et_icfep` | 0/1 | Heart failure with preserved ejection fraction (chronic, stable) |
| `et_ic_derecha` | 0/1 | Right heart failure |
| `et_htp` | 0/1 | Pulmonary hypertension |
| `et_estenosis_aortica` | 0/1 | Aortic stenosis (moderate or severe) |
| `et_shock_cardiogenico` | 0/1 | Cardiogenic shock (acute) |
| `et_shock_distributivo` | 0/1 | Distributive shock (vasodilated, e.g. septic) |
| `et_hipovolemia` | 0/1 | Hypovolaemia without shock: **compensated acute haemorrhage** (ATLS classes I–II) |
| `et_shock_hipovolemico` | 0/1 | **Hypovolaemic shock** from acute haemorrhage (ATLS class III) |
| `et_estenosis_mitral` | 0/1 | Mitral stenosis (moderate) |

### 3.2 Severity

| Column | Type | Description |
|---|---|---|
| `grado` | text | **Clinical grade**, computed from the patient's clinical variables. Hypertension: `grado_1` (SBP 140–159 or DBP 90–99), `grado_2` (160–179 or 100–109), `grado_3` (≥ 180 or ≥ 110). Aortic stenosis: `moderada` (moderate, mean gradient 20–39 mmHg), `grave` (severe, ≥ 40). Other single cohorts: `cuarto_1` … `cuarto_4` (= quarter of `gravedad`). Empty in healthy subjects and comorbidities. |
| `gravedad` | 0–1 | **Position within the range of the main parameter of the disease** (or of the percentage of blood lost): 0 = mild end, 1 = severe end (section 4.3). It is not a clinical grade. Empty in the healthy cohort. |

### 3.3 Patient profile (new in v6)

| Column | Type / unit | Description |
|---|---|---|
| `edad` | years (30–79) | Age. Healthy and hypertensive subjects: Spanish population (INE, 1/1/2025) times the probability of not having or having hypertension at that age. The rest: mean age, standard deviation and sex of the patients of a registry of the disease, with age truncated to 30–79 years (section 4.1). |
| `sexo` | `H` / `M` | Sex: man (*hombre*) / woman (*mujer*) |
| `altura_m` | m | Height. Normal distribution, with the mean according to year of birth and sex (Spanish National Health Survey; 2008 anthropometric study of women) |
| `peso_kg` | kg | Weight = BMI × height² |
| `IMC` | kg/m² | Body mass index (BMI), drawn by sex and age (calibrated with the 2023 European Health Survey in Spain) |
| `categoria_IMC` | text | WHO category: `bajo peso` (underweight, < 18.5), `normal`, `sobrepeso` (overweight, 25–29.9), `obesidad` (obesity, ≥ 30) |
| `superficie_m2` | m² | Body surface area (Mosteller, 1987) |
| `factor_tamano` | — | **Size factor s** = patient's blood volume (Nadler, 1962) / that of the reference patient (man of 1.75 m and 70 kg: 4.82 L). It scales the heart and vessels (section 4.1, step 4). |
| `fumador` | True/False | Smoker (by sex). Stiffens the aorta. |
| `diabetes` | True/False | Type 2 diabetes (Di@bet.es, by age, sex and BMI). Stiffens the left ventricle and retains volume. |
| `colesterol_alto` | True/False | High cholesterol (ENRICA, by age and sex). Stored, but does not change the physiology of the model. |
| `sedentario` | True/False | Sedentary lifestyle (38.4 %). Stored, but does not change the physiology of the model. |

### 3.4 Model parameters (the "causes")

**Final values used in the simulation:** nominal × individual variability (± 20 %) × disease factor × profile effects (age, smoking, diabetes, heart rate) ÷ or × size factor (section 4.1). The nominal values that change with respect to the original Smith model are marked **(final model)**.

| Column | Unit | Nominal | Physiological meaning |
|---|---|---|---|
| `E_es_lvf` | mmHg/mL | 2.8798 | End-systolic elastance of the left ventricle: **LV contractility** |
| `E_es_rvf` | mmHg/mL | 0.585 | Right ventricular contractility |
| `P_0_lvf` | mmHg | 0.3609 **(final model)** | LV filling (diastolic) stiffness, scale term (Smith: 0.1203) |
| `lambda_lvf` | 1/mL | 0.033 | LV filling stiffness, exponential term |
| `R_sys` | mmHg·s/mL | 1.0345 **(final model)** | Systemic vascular resistance (Smith: 1.0889) |
| `R_pul` | mmHg·s/mL | 0.0776 **(final model)** | Pulmonary vascular resistance, 1.3 Wood units (Smith: 0.1552) |
| `R_av` | mmHg·s/mL | 0.018 | Aortic valve resistance |
| `R_mt` | mmHg·s/mL | 0.0158 | Mitral valve resistance |
| `E_es_ao` | mmHg/mL | 0.6913 | Elastance (stiffness) of the aorta |
| `E_es_vc` | mmHg/mL | 0.00944 **(final model)** | Elastance of the vena cava (Smith: 0.0059) |
| `E_es_pa` | mmHg/mL | 0.369 | Elastance of the pulmonary artery |
| `period` | s | 0.75 | Duration of a beat at rest (resting HR = 60 / `period`), after the effects of the profile and, in distributive shock, of fever |
| `Vol_total_mL` | mL | 1860 **(final model)** | "Active" (stressed) blood volume of the circuit before the haemorrhage or the acute shock: 1860 · s ± 186 · s mL, plus the volume of the disease and of diabetes (Smith: 1500) |
| `volumen_extra_patologia_mL` | mL | 0 | Volume added by the disease for the reference patient (fluid retention); in the simulation it is multiplied by s |
| `perdida_pct` | % | — | Haemorrhages only: blood lost, as % of the patient's total blood (5300 · s mL) |
| `perdida_mL` | mL | — | Haemorrhages only: blood lost in mL (= `perdida_pct` × 53 × s) |
| `factor_<parameter>` | — | — | Multiplicative factor applied **by the disease** to that parameter (e.g. `factor_R_sys` = 1.5: systemic resistance 50 % higher than that of the same person without the disease). `factor_E_es_rvf` also appears when the right ventricle is affected in left HF or cardiogenic shock. Empty if the disease does not modify that parameter. The profile effects are not stored as factors: they can be recomputed with `scripts/patient_profile.py`. |

Other parameters of the final model that do not vary between patients except with size: elastance of the pulmonary vein `E_es_pu` = 0.0146 (Smith: 0.0073) and RV diastolic stiffness `P_0_rvf` = 0.4314 (Smith: 0.2157).

### 3.5 Clinical variables (the "consequences")

Computed over the **last 5 complete beats** when the patient is at equilibrium: after 60 s of simulation (chronic diseases) or 120 s after the start of the shock or the haemorrhage. The beats are identified with the phase of the cardiac cycle (`phi`), because with the baroreflex the heart rate changes.

The **reference patient** is a 45-year-old man of 1.75 m and 70 kg, without risk factors (size factor 1); their values are those of the nominal patient of the final model.

| Column | Unit | Computation | Reference in a healthy adult (indicative) | Reference patient |
|---|---|---|---|---|
| `PAS_mmHg` | mmHg | Systolic blood pressure: maximum of the aortic pressure in each beat | 90–139 | 119.7 |
| `PAD_mmHg` | mmHg | Diastolic blood pressure: minimum of the aortic pressure in each beat | 60–89 | 80.9 |
| `PAM_mmHg` | mmHg | Mean arterial pressure: mean of the aortic pressure over the beat | 70–105 | 100.3 |
| `EDV_mL` | mL | End-diastolic volume (maximum of the LV) | 70–150 | 115.8 |
| `ESV_mL` | mL | End-systolic volume (minimum of the LV) | 20–60 | 46.8 |
| `VS_mL` | mL | Stroke volume = EDV − ESV | 60–100 | 68.9 |
| `FE_pct` | % | Ejection fraction = 100 · SV / EDV | 55–70 | 59.6 |
| `FC_lpm` | bpm | Measured heart rate: 60 / duration of each beat | 60–100 | 80 |
| `GC_Lmin` | L/min | Cardiac output = SV · HR / 1000, beat by beat | 4–8 | 5.52 |
| `IC_Lmin_m2` | L/min/m² | **Cardiac index** = cardiac output / `superficie_m2`. It is the one used by the criteria, because cardiac output depends on size | 2.5–4.0 | 2.99 |
| `PVC_mmHg` | mmHg | Mean pressure of the vena cava (central venous pressure) | 2–8 | 5.2 |
| `PAPs_mmHg` | mmHg | Systolic pulmonary arterial pressure | 15–30 | 27.4 |
| `PAPd_mmHg` | mmHg | Diastolic pulmonary arterial pressure | 4–12 | 10.7 |
| `PAPm_mmHg` | mmHg | Mean pulmonary arterial pressure | < 20 | 16.9 |
| `PAI_mmHg` | mmHg | Mean pressure of the pulmonary vein; approximates the left atrial pressure (≈ wedge pressure) | 6–12 | 9.7 |
| `Grad_Ao_medio_mmHg` | mmHg | Mean LV – aorta gradient while the aortic valve is open | < 5 | 8.7 |
| `Grad_Mi_medio_mmHg` | mmHg | Mean pulmonary vein – LV gradient while the mitral valve is open | < 2 | 4.4 |
| `var_PAS_mmHg` | mmHg | Variation of SBP between the last 5 beats (equilibrium check; always < 0.5) | — | ≈ 0 |
| `PAS_reposo_mmHg` | mmHg | Acute diseases only (cardiogenic shock and haemorrhages): SBP of the same person before the problem | — | — |
| `PAM_reposo_mmHg` | mmHg | Acute diseases only: MAP before the problem (set point of the baroreflex) | — | — |
| `FC_reposo_lpm` | bpm | Acute diseases only: HR before the problem | — | — |

**Known differences between the model and clinical practice:** the valve gradients of the healthy subject are somewhat high (because of the model's aortic peak flow of ≈ 1000 mL/s); that is why some criteria use **thresholds relative** to the healthy cohort (section 4.2). In healthy women the model's cardiac index is 13 % lower than in men, which is why the cardiac index threshold is computed by sex.

---

## 4. How each patient was generated

### 4.1 Steps

1. **Profile** (`scripts/patient_profile.py`): sex and age according to the disease (healthy and hypertensive subjects, with the Spanish population aged 30 to 79 and the prevalence of hypertension by age and sex; the rest, with the mean age, standard deviation and percentage of women of a clinical registry: ESC-HF-LT for heart failure, IDEAS for aortic stenosis, CardShock for cardiogenic shock, RETRAUCI for haemorrhages, etc.); then height, BMI and weight, smoking, diabetes, cholesterol and sedentary lifestyle.
2. **Individual variability:** the 11 parameters of table 3.4 (except `period`) are multiplied by a random value between 0.8 and 1.2; `period` between 0.65 and 0.95 s; volume ± 186 mL. *Latin Hypercube* sampling with a fixed seed (2026 for the single cohorts, 2027 for the comorbidities): the generation is reproducible.
3. **Disease:** the parameters of table 4.3 are multiplied by a random factor within the range indicated and volume is added. In left HF (HFrEF, HFpEF, HTN + HFpEF, HTN + HFrEF) and cardiogenic shock, **1 out of 3 patients also has the right ventricle affected** (`E_es_rvf` × 0.5–0.7), as in clinical practice (18–38 %). In distributive shock the baseline HR rises by 25 bpm (fever and inflammation).
4. **Profile effects:** age increases systemic resistance and aortic stiffness (calibrated with the Framingham study); smoking stiffens the aorta (× 1.21); diabetes stiffens the LV (`lambda_lvf` × 1.06) and adds 264 mL; sex and age change HR (NHANES); and **body size** scales the circuit: volumes × s and elastances, stiffnesses, resistances and inertances ÷ s.
5. **Simulation** in OpenCOR (4th-order Runge-Kutta, step 0.001 s): 60 s with the baroreflex at rest in chronic diseases; three phases with the reflex active in acute ones (section 4.2).
6. **Filters:** the patient is accepted only if (a) at equilibrium (`var_PAS_mmHg` < 0.5), (b) physically plausible (SBP 40–250, DBP 15–180, CO 1–12, EF 5–90, EDV 30–300, CVP 0–30 and LAP 0–40; in chronic HF, also **LAP ≤ 35 mmHg**, because a higher pressure is typical of decompensated HF with pulmonary oedema) and (c) meeting the clinical criterion of their cohort.
7. **Quotas:** a fixed number of patients per clinical grade (HTN, aortic stenosis) or per severity quarter (the rest).

### 4.2 Acute diseases: cardiogenic shock and haemorrhages

Each patient is first the same person **without the problem**, and the problem appears during the simulation. The simulation has three phases:

| Phase | Duration | What happens |
|---|---|---|
| A. Rest | 30 s | Reflex switched off: the resting MAP is measured, which will be the set point of the baroreflex |
| B. Calibration | 40 s | The reflex "listens" to the patient's pulsatile pressure without acting, so that its resting state is neutral |
| C. Problem | 120 s | Cardiogenic shock: the disease is applied (contractility, resistance, right ventricle and volume). Haemorrhage: `perdida_mL` of blood is suddenly removed from the 6 compartments in proportion to their volume. The reflex acts. |

The clinical variables are measured at the end of phase C: the patient **2 minutes after the start of the shock or of a haemorrhage that has already stopped**.

**Relative thresholds** (the 200 healthy subjects of v6; in the large database, the 2000 healthy subjects): LAP p95 = 14.11 mmHg (13.61) · LAP p5 = 6.84 (6.98) · CVP p95 = 7.43 (7.30) · CVP p5 = 3.76 (3.49) · median cardiac index 2.84 L/min/m² in men (2.81) and 2.48 in women (2.47). They are in `data/cohorts_v6_realistic_thresholds.csv` and `data/cohorts_v6_large_thresholds.csv`.

### 4.3 Definition of each cohort

Volumes for the reference patient (they are multiplied by the size factor s).

| Cohort | Modified parameters (factor) | Volume of the disease | Acceptance criterion |
|---|---|---|---|
| Healthy | — | — | SBP 90–139, DBP 60–89, EF ≥ 50 %, cardiac index 2.0–4.5 |
| Hypertension | R_sys × 1.15–1.8 · E_es_ao × 1.0–1.5 | — | SBP ≥ 140 or DBP ≥ 90 |
| HFrEF | E_es_lvf × 0.3–0.5 · R_sys × 1.0–1.3 · RV in 1 out of 3 | +900–1300 mL (+400 according to severity) | EF ≤ 40 % and SBP ≥ 90 (LAP ≤ 35) |
| HFpEF | lambda_lvf × 1.3–2.0 · P_0_lvf × 1.0–2.0 · R_sys × 1.1–1.4 · E_es_ao × 1.0–1.4 · RV in 1 out of 3 | +900–1300 mL (+800 according to severity) | EF ≥ 50 %, LAP > p95 of healthy subjects and SBP ≥ 90 (LAP ≤ 35) |
| Right HF | E_es_rvf × 0.3–0.6 | +100–500 mL | CVP > p95 of healthy subjects and cardiac index < median of the healthy subjects of the same sex |
| Pulmonary hypertension | R_pul × 2–4 | — | Mean PAP > 20 |
| Aortic stenosis | R_av × 3–15 · E_es_lvf × 1.0–1.3 · lambda_lvf × 1.0–1.4 (hypertrophy) | — | Mean aortic gradient ≥ 20 |
| Cardiogenic shock (acute) | E_es_lvf × 0.22–0.40 · R_sys × 1.0–1.3 · RV in 1 out of 3 | +500–900 mL (+600 according to severity) | SBP < 90, EF ≤ 40 %, cardiac index < 2.2 and LAP > p95 of healthy subjects |
| Distributive shock | R_sys × 0.32–0.50 · baseline HR +25 bpm | — | MAP < 65 and cardiac index ≥ median of the healthy subjects of the same sex |
| Compensated haemorrhage (acute) | — (healthy person) | Loss of 10–25 % of total blood | SBP ≥ 90 and LAP < p5 of healthy subjects |
| Haemorrhagic shock (acute) | — (healthy person) | Loss of 28–36 % of total blood | SBP < 90 (CVP and LAP down to −2 mmHg are accepted, see section 5) |
| Mitral stenosis | R_mt × 2–5 | +300–900 mL | Mean mitral gradient ≥ 5 and LAP > p95 of healthy subjects |
| HTN + HFpEF | R_sys × 1.3–1.8 · E_es_ao × 1.0–1.5 · lambda_lvf × 1.3–2.0 · P_0_lvf × 1.0–2.0 · E_es_lvf × 1.0–1.3 · RV in 1 out of 3 | +1100–1500 mL (+800 according to severity) | Criteria of HTN and of HFpEF at the same time (LAP ≤ 35) |
| HTN + aortic stenosis | R_sys × 1.3–1.8 · E_es_ao × 1.0–1.5 · R_av × 3–15 · E_es_lvf × 1.0–1.3 · lambda_lvf × 1.0–1.4 | — | HTN and aortic gradient ≥ 20 |
| HTN + HFrEF | R_sys × 1.8–2.6 · E_es_ao × 1.0–1.5 · E_es_lvf × 0.3–0.5 · RV in 1 out of 3 | +1100–1500 mL (+400 according to severity) | Criteria of HTN and of HFrEF at the same time (LAP ≤ 35) |
| Biventricular HF | E_es_lvf × 0.3–0.5 · E_es_rvf × 0.3–0.6 · R_sys × 1.1–1.5 | +500–900 mL (+400 according to severity) | Criteria of HFrEF and of right HF at the same time (LAP ≤ 35) |

"RV in 1 out of 3": `E_es_rvf` × 0.5–0.7 in a third of the patients (step 3).

**Main parameter (`gravedad` column):** hypertension → R_sys; HFrEF, cardiogenic shock, biventricular HF and HTN + HFrEF → E_es_lvf (lower = more severe); HFpEF and HTN + HFpEF → lambda_lvf; right HF → E_es_rvf; pulmonary hypertension → R_pul; aortic stenosis (alone and with HTN) → R_av; distributive shock → R_sys (lower = more severe); haemorrhages → percentage of blood lost; mitral stenosis → R_mt.

### 4.4 Clinical profile of each cohort (median, realistic version)

| Cohort | SBP/DBP | HR | Cardiac index | EF | CVP | LAP | Mean PAP |
|---|---|---|---|---|---|---|---|
| Healthy | 117/74 | 76 | 2.62 | 60 | 5.2 | 10.1 | 16.8 |
| Hypertension | 152/92 | 73 | 2.28 | 51 | 4.1 | 12.6 | 18.4 |
| HFrEF | 101/66 | 77 | 1.79 | 32 | 7.5 | 25.0 | 29.6 |
| HFpEF | 106/65 | 73 | 1.73 | 54 | 7.3 | 27.9 | 32.6 |
| Right HF | 111/64 | 74 | 2.15 | 56 | 9.8 | 8.8 | 14.1 |
| Pulmonary hypertension | 111/70 | 77 | 2.36 | 59 | 6.5 | 7.6 | 26.1 |
| Aortic stenosis | 114/63 | 75 | 2.21 | 56 | 3.8 | 14.3 | 19.8 |
| Cardiogenic shock | 82/53 | 83 | 1.40 | 24 | 5.1 | 26.8 | 30.2 |
| Distributive shock | 81/35 | 98 | 3.62 | 68 | 7.0 | 8.6 | 17.9 |
| Compensated haemorrhage | 106/70 | 83 | 2.47 | 58 | 1.8 | 4.1 | 10.3 |
| Haemorrhagic shock | 73/50 | 93 | 1.70 | 55 | −0.8 | 0.2 | 4.5 |
| Mitral stenosis | 126/77 | 77 | 2.46 | 58 | 6.9 | 16.7 | 23.4 |
| HTN + HFpEF | 144/96 | 77 | 1.93 | 53 | 8.7 | 27.8 | 32.9 |
| HTN + aortic stenosis | 157/99 | 78 | 2.01 | 47 | 3.1 | 14.9 | 20.2 |
| HTN + HFrEF | 132/99 | 79 | 1.33 | 22 | 6.3 | 29.1 | 32.6 |
| Biventricular HF | 97/67 | 77 | 1.48 | 29 | 10.5 | 15.3 | 18.9 |

In acute diseases HR rises with respect to the resting HR of the same person: median +4 bpm in compensated haemorrhage, +18 bpm in haemorrhagic shock (up to +40; maximum HR 134 bpm) and +10 bpm in cardiogenic shock (up to +31).

The external validation (`docs/references.md`, sections 8.15–8.20; section 5 of the technical report) compares 62 medians of the database with published values from real patients: **44 of 62 fall within the published interval**.

---

## 5. Limitations that users of the data should know

- **Carotid, short-term baroreflex only:** it represents the first 1–2 minutes of regulation (like Ursino's model). It does not include the aortic baroreflex or the cardiopulmonary receptors, nor hormones (ADH, renin-angiotensin) or fluid shift from the tissues, which act over minutes or hours. That is why HR rises less than in clinical practice: median of 93 bpm in haemorrhagic shock, when more than 120 bpm is expected in ATLS class III.
- **Haemorrhages:** "2 minutes after a haemorrhage that has already stopped". The model collapses with losses ≥ 40 % (class IV). In haemorrhagic shock CVP and LAP fall slightly below 0 (185 of 200 patients; median CVP −0.8 mmHg) because the model does not represent the collapse of empty veins; in reality they would be around 0.
- **Cardiogenic shock:** CVP remains low (median 5.1 mmHg versus 13.9 in real patients).
- **Chronic diseases without active regulation:** the compensations (fluid retention, vasoconstriction, hypertrophy) are imposed when the patient is generated.
- **No atria or valve regurgitation:** arrhythmias and regurgitations cannot be represented.
- **Resting heart rate from 62 to 97 bpm** (up to 119 in distributive shock, because of fever).
- **Mitral stenosis only moderate:** the severe form leads to haemodynamic collapse.
- **Selection bias in severe cases:** the severe patients accepted are those who, thanks to their individual variability, manage to remain within the criteria. In the comorbidities far fewer severe cases are accepted (HTN + HFpEF: 21 % of the candidates of the mildest quarter versus 3 % of the most severe; HTN + HFrEF: 69 % versus 13 %).
- **Profile:** adults aged 30 to 79; cholesterol and sedentary lifestyle are stored but do not change the physiology; the standard deviation of height is provisional.
- **Data without measurement noise:** the values are exact; in clinical practice measurements have errors.
- **Variability of ± 20 %:** provisional assumption, still to be justified with real data. The sensitivity analysis (`sensitivity/`) indicates which parameters matter most: LV diastolic stiffness, systemic resistance, heart rate, contractility and volume.

---

## 6. Large database (32,000 patients)

`data/database_v6_large_realistic.csv` and `data/database_v6_large_balanced.csv`: **2000 patients per cohort**, with the same columns in the same order and the same rules as the 3200-patient database. It was generated on the Hércules cluster of the University of Granada (30/11/2026) with a Python replica of the final model that gives the same values as OpenCOR, in 10 blocks of 200 patients per cohort with different seeds; the identifiers go from `_0001` to `_2000`. The relative thresholds were computed with its 2000 healthy subjects (section 4.2). The grade proportions, the acceptance and the medians of each cohort are those of the 3200-patient database (the medians change by at most 2.3 mmHg in SBP and 0.6 points in EF). The exploration website (`web/app.py`) shows this database, with the names *Realistic* and *Balanced*. Details and checks: `large_database/README.md`.

---

## 7. Changes with respect to v5

| | v5 | v6 |
|---|---|---|
| Patients | All of the same size, without age or sex | Profile of the Spanish population (age, sex, height, weight, smoking, diabetes, cholesterol, sedentary lifestyle); age and sex according to the disease |
| Body size | Reference patient for everyone | Heart, vessels and volume scaled with the size factor s; haemorrhages as % of the patient's blood |
| Output | Cardiac output | Also cardiac index (`IC_Lmin_m2`), which is the one used by the criteria; relative threshold by sex |
| Left HF | — | +600 mL of fluid retention, right ventricle affected in 1 out of 3 and LAP ≤ 35 filter (stable HF) |
| Cardiogenic shock | Chronic, reflex at rest; E_es_lvf × 0.15–0.3 | Acute, with the reflex active (tachycardia); E_es_lvf × 0.22–0.40 and RV affected in 1 out of 3 |
| Distributive shock | R_sys × 0.35–0.6 | R_sys × 0.32–0.50 and baseline HR +25 bpm |
| External validation | — | 44 of 62 comparisons with real patients within the published interval |
| Columns | 62 | 75 (profile and cardiac index) |
