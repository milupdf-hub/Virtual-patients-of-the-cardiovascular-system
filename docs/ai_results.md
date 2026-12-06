# AI use case: which measurements are needed to recognise each disease?

Summary of results for the final report. Sections 1–5: v4 database, notebook `notebooks/06_ai_diagnosis.ipynb` (29/10/2026). Section 6: v6 database, notebook `notebooks/09_ai_diagnosis_v6.ipynb` (16/11/2026).
Data: `database_v4_realistic.csv` and `database_v4_balanced.csv` (3000 patients each).

Abbreviations: SBP, DBP and MAP = systolic, diastolic and mean arterial pressure; HR = heart rate; EDV and ESV = end-diastolic and end-systolic volume; SV = stroke volume; EF = ejection fraction; CO = cardiac output; CVP = central venous pressure; LAP = left atrial pressure; PAP = pulmonary arterial pressure; HTN = hypertension; HFrEF and HFpEF = heart failure with reduced and preserved ejection fraction; HF = heart failure; PH = pulmonary hypertension.

---

## 1. Question

Given a virtual patient, can an algorithm detect which diseases they have (they may have two at once), and how does accuracy change with the clinical information available?

## 2. Design

**Levels of information** (as in the real diagnostic pathway):

| Level | Variables |
|---|---|
| 1. Consultation | SBP, DBP, MAP, HR |
| 2. + Echocardiogram | + EDV, ESV, SV, EF, CO, mean aortic gradient, mean mitral gradient, systolic PAP |
| 3. + Catheterisation | + CVP, LAP (≈ wedge pressure), diastolic and mean PAP |

**Split of patients:**
- **Evaluation:** 25 % of each cohort (and of each grade) of the **realistic** version: 734 patients.
- **Training:** **balanced** version without the evaluation patients: 2366 patients. Both versions share the patients of 9 single cohorts and of the comorbidities (634 excluded); in hypertension and aortic stenosis the patients are different even if they share an identifier.
- Check: **no evaluation patient appears in training** (comparison by model parameters).

**Measurement noise** (indicative assumption, to be justified with the literature): blood pressure ± 5 mmHg, HR ± 2 bpm, volumes ± 10 %, EF ± 4 points, cardiac output ± 15 %, gradients ± 15 %, systolic PAP ± 4 mmHg, CVP and LAP ± 0.5 mmHg, diastolic and mean PAP ± 1 mmHg (standard deviations).

**Algorithm:** multi-label *random forest* (300 trees, `min_samples_leaf = 2`), one 0/1 output per disease.

**Metrics:** F1 per disease (0 = never detects it, 1 = perfect); percentage of patients with **all** labels correct (complete combination of diseases).

---

## 3. Results

### 3.1 Overall summary

| Level | All labels correct (no noise) | With noise | Mean F1 (no noise) | With noise |
|---|---|---|---|---|
| 1. Consultation | 30.5 % | 23.3 % | 0.36 | 0.27 |
| 2. + Echocardiogram | 90.6 % | **77.8 %** | 0.93 | 0.84 |
| 3. + Catheterisation | 98.4 % | **94.7 %** | 0.99 | 0.98 |

- The echocardiogram is the **big leap** in information.
- **Measurement noise** mainly reduces the accuracy of level 2 (−13 points): several diseases are distinguished by small differences in volume or EF that measurement error blurs. With catheterisation, the loss is small (−4 points).
- **Methodological conclusion:** evaluating with noise-free data would give an overly optimistic picture of performance.

### 3.2 F1 per disease (with measurement noise)

| Disease | 1. Consultation | 2. + Echo | 3. + Catheterisation | Test needed |
|---|---|---|---|---|
| HTN | **0.95** | 0.95 | 0.97 | Consultation |
| Distributive shock | **0.80** | 0.97 | 0.98 | Consultation |
| Cardiogenic shock | 0.51 | **0.98** | 0.98 | Echocardiogram |
| HFrEF | 0.25 | **0.99** | 0.99 | Echocardiogram |
| Aortic stenosis | 0.00 | **0.99** | 0.99 | Echocardiogram |
| Mitral stenosis | 0.00 | **0.98** | 0.98 | Echocardiogram |
| Pulmonary hypertension | 0.04 | **0.89** | 1.00 | Echocardiogram |
| HFpEF | 0.04 | 0.82 | **0.99** | Catheterisation |
| Right HF | 0.11 | 0.56 | **0.93** | Catheterisation |
| Hypovolaemia | 0.04 | 0.28 | **0.96** | Catheterisation |

The diseases fall into **three diagnostic levels**, consistent with clinical practice:
1. **Consultation:** those defined by blood pressure (HTN, distributive shock).
2. **Echocardiogram:** those seen with EF, the valve gradients or the estimated pulmonary pressure.
3. **Catheterisation:** those recognised by the filling pressures (HFpEF, right HF, hypovolaemia). In clinical practice, HFpEF is precisely hard to diagnose without estimating or measuring those pressures.

### 3.3 Most used variables (level 3)

In order: MAP, aortic gradient, DBP, LAP, SBP, ESV, CVP, mean PAP, EF, mitral gradient, diastolic PAP; EDV, systolic PAP, SV and CO contribute little (redundant with ESV and EF); **HR is useless**, as expected: it varies at random (63–92 bpm) and no disease changes it in the model.

### 3.4 Training with balanced or realistic data (level 2, with noise)

| Grade | Patients in evaluation | Sensitivity, trained on balanced | Trained on realistic |
|---|---|---|---|
| HTN grade 1 | 35 | 0.94 | 0.97 |
| HTN grade 2 | 13 | 1.00 | 1.00 |
| HTN grade 3 | 2 | 1.00 | 1.00 |
| Severe aortic stenosis | 22 | 1.00 | 0.95 |
| Moderate aortic stenosis | 28 | 1.00 | 1.00 |

Each way of training slightly favours the grades it has seen most, but the differences amount to **one patient** and are **not conclusive** (very small groups and a task close to the ceiling). Balanced training does not worsen detection.

### 3.5 Most frequent errors with the consultation only

- **Most diseases are classified as "healthy"** (≈ 40–45 out of 50 patients with aortic stenosis, mitral stenosis, pulmonary hypertension, hypovolaemia, right HF, HFrEF, HFpEF). A normal blood pressure does not rule out heart disease.
- **Hypertension "hides" the second disease:** HTN + aortic stenosis → "HTN" (45), HTN + HFpEF → "HTN" (44), HTN + HFrEF → "HTN" (31). This effect can only be studied because the database includes comorbidities.
- **Cardiogenic shock → "healthy" (17):** the multi-label algorithm decides each disease separately with a 50 % threshold; when it hesitates between the two types of shock, it marks neither. A clinical algorithm should answer "undetermined" in these cases.

---

## 4. Caveats when interpreting

1. **Part of the accuracy is circular:** several cohorts were defined with a threshold on a variable that the algorithm uses (aortic gradient ≥ 20, mean PAP > 20, LAP > p95 of the healthy subjects…). An F1 close to 1 is partly expected by construction. The most informative results are **what is not detected** at each level and the **jump** between levels.
2. **Incomplete echocardiogram:** a real echo also assesses the right ventricle and the inferior vena cava (estimation of CVP); they were not included because the cohorts do not store those variables. Right HF and hypovolaemia come out worse at level 2 than they would in reality.
3. **Assumed measurement noise**, not taken from the literature.
4. **A single training/evaluation split:** no confidence intervals; small groups (e.g. 2 grade 3 hypertensive patients) do not allow conclusions.
5. **Variable importance by impurity reduction:** it splits importance between correlated variables (SBP, DBP, MAP) and is global for all diseases.
6. **Unrealistic prevalence between diseases:** each cohort has the same size; precision in a real population (with many more healthy and hypertensive people) would be different.

## 5. Possible improvements

- Store the right ventricular volume and an estimate of CVP to complete the echocardiogram level.
- Repeated cross-validation, with confidence intervals.
- Permutation importance for each disease.
- A harder task: predicting the **grade** of the disease, where balanced training should make more of a difference.
- An "undetermined" output (adjustable threshold) so as not to classify a patient with ambiguous data as healthy.
- Justify the noise levels with the literature (precision of blood pressure monitors, echocardiography and catheterisation).

---

## 6. Results with the v6 database (16/11/2026)

Notebook: `notebooks/09_ai_diagnosis_v6.ipynb`. Data: `database_v6_realistic.csv` and `database_v6_balanced.csv` (3200 patients each, 16 cohorts, 11 diseases: hypovolaemia is split into **compensated haemorrhage** and **hypovolaemic shock**). Each patient has a profile (age, sex, BMI, smoking, diabetes) with the age and sex of their disease.

Same design as with v4; the echocardiogram adds the **cardiac index** (the patients have different sizes). Evaluation: 782 patients of the realistic version; training: 2518 of the balanced one; no repeated patient.

### 6.1 Summary and comparison with v4

| Level | All labels correct, v4 → v6 (with noise) | Mean F1, v4 → v6 (with noise) | No noise, v6 |
|---|---|---|---|
| 1. Consultation | 23.3 % → **29.3 %** | 0.27 → 0.35 | 34.1 % / 0.41 |
| 2. + Echocardiogram | 77.8 % → **77.5 %** | 0.84 → 0.84 | 90.7 % / 0.94 |
| 3. + Catheterisation | 94.7 % → **95.1 %** | 0.98 → 0.98 | 97.8 % / 0.99 |

Overall performance barely changes, even though there is one more disease and the patients are more varied (age, sex, size). The consultation improves because the new **hypovolaemic shock** is recognised by blood pressure (F1 0.67).

### 6.2 F1 per disease (with measurement noise)

| Disease | 1. Consultation | 2. + Echo | 3. + Catheterisation |
|---|---|---|---|
| HTN | 0.87 | 0.94 | 0.96 |
| Distributive shock | 0.80 | 0.99 | 1.00 |
| Hypovolaemic shock | 0.67 | 0.95 | 0.99 |
| Cardiogenic shock | 0.65 | 0.97 | 0.97 |
| HFrEF | 0.30 | 0.98 | 0.99 |
| Aortic stenosis | 0.18 | 1.00 | 1.00 |
| Mitral stenosis | 0.00 | 0.93 | 0.98 |
| HFpEF | 0.11 | 0.79 | 0.98 |
| Right HF | 0.11 | 0.63 | 0.94 |
| Compensated haemorrhage | 0.18 | 0.60 | 0.98 |
| Pulmonary hypertension | 0.00 | **0.47** | 0.98 |

### 6.3 What changes with respect to v4

- **Pulmonary hypertension is no longer recognised with the echocardiogram** (F1 0.89 → 0.47; sensitivity 0.33), but it is with catheterisation (0.98). In v6, HFpEF, HFrEF and mitral stenosis have high pulmonary pressures (mean systolic PAP 39, 35 and 35 mmHg, versus 36 in pulmonary hypertension; in v4 they were 29, 26 and 29 versus 43): the PAP estimated by echo no longer separates "primary" pulmonary hypertension from that caused by the left heart, and the wedge pressure (LAP) is needed. This is consistent with clinical practice: the most frequent cause of pulmonary hypertension is left heart disease, and the diagnosis is confirmed with right heart catheterisation. Pulmonary pressures rose with the move to v5 (more stressed volume to obtain normal filling pressures and pulmonary resistance halved), not because of the profile: see `docs/references.md`, section 8.15.
- **Mitral stenosis confused with HTN at the consultation** (15 out of 50): in v6 these patients are 57 years old on average, with an aorta stiffened by age, and their mean SBP is 128 mmHg (103 in v4).
- **Compensated haemorrhage** still needs catheterisation (0.60 with echo), like the hypovolaemia of v4.

### 6.4 Does knowing the patient's profile help?

| Level | All correct, without → with profile | Mean F1, without → with profile |
|---|---|---|
| 1. Consultation | 29.3 % → 29.2 % | 0.35 → 0.36 |
| 2. + Echocardiogram | 77.5 % → 78.1 % | 0.84 → 0.84 |
| 3. + Catheterisation | 95.1 % → 94.4 % | 0.98 → 0.97 |

Hardly at all. With the consultation only, HFrEF, cardiogenic shock and distributive shock improve slightly (+0.05 to +0.08) and HFpEF worsens (−0.11): differences of the size of chance in a single split. Interpretation: the effect of age and size is already contained in the measurements (blood pressure, volumes), so the profile adds no information to distinguish the diseases in this database.

### 6.5 Is it equally accurate in men and women?

| Level | All correct: men (n = 448) | Women (n = 334) |
|---|---|---|
| 1. Consultation | 29.7 % | 28.7 % |
| 2. + Echocardiogram | 77.5 % | 77.5 % |
| 3. + Catheterisation | 94.4 % | 96.1 % |

No relevant differences. The sex bias of some cohorts (criteria based on the median cardiac index) changes how many women they contain, but does not worsen detection in women (F1 of right HF with echo: 0.64 in men and 0.62 in women; distributive shock: 1.00 and 0.96).

### 6.6 Other results

- **Training with balanced or realistic data:** as in v4, no relevant differences (HTN grade 1: sensitivity 0.91 versus 0.89; the rest, 1.00 in both).
- **Most used variables (level 3):** MAP, aortic gradient, LAP, CVP, EF, SBP, mean PAP. The cardiac index contributes little (redundant with CO and the volumes) and HR is still almost useless, although it now varies with sex and age.
- **Errors with the consultation only:** as in v4, most diseases are classified as "healthy" and hypertension "hides" the second disease in the comorbidities (HTN + aortic stenosis → HTN in 34 out of 50).

The caveats of section 4 still apply (circularity of some criteria, incomplete echocardiogram, assumed noise, a single split, unrealistic prevalences).

### 6.7 After the cardiac index threshold by sex (18/11/2026)

Right HF, distributive shock and biventricular HF were regenerated with a cardiac index threshold by sex (`docs/references.md`, section 8.13) and notebook 09 was run again.

| Level (with noise) | All correct, before → after | Mean F1, before → after |
|---|---|---|
| 1. Consultation | 29.3 % → 27.9 % | 0.35 → 0.34 |
| 2. + Echocardiogram | 77.5 % → 77.9 % | 0.84 → 0.85 |
| 3. + Catheterisation | 95.1 % → 94.5 % | 0.98 → 0.98 |

- Overall performance does not change: the differences are of the size of chance in a split.
- **The profile now does help to recognise right HF at the consultation** (F1 0.07 → 0.26 with profile): since its criterion depends on sex, knowing the sex provides information. This is an effect of the way the cohort is defined, not a real clinical clue.
- **Men and women:** complete combination correct with echo 79.1 % and 76.3 %; with catheterisation 94.7 % and 94.2 %. No relevant differences.

### 6.8 With the measurement noise from the literature (18/11/2026)

The measurement noise is no longer an assumption: each value has a source (`docs/references.md`, section 8.14). The important changes are the systolic PAP estimated by echo (SD 4 → 20 mmHg, Fisher et al. 2009) and the catheterisation pressures (SD 0.5 → 2–3 mmHg).

| Level (with noise) | All correct: assumed noise → from the literature | Mean F1 |
|---|---|---|
| 1. Consultation | 27.9 % → 27.9 % | 0.34 → 0.34 |
| 2. + Echocardiogram | 77.9 % → **73.3 %** | 0.85 → 0.78 |
| 3. + Catheterisation | 94.5 % → **91.8 %** | 0.98 → 0.96 |

- **Pulmonary hypertension:** with echo, F1 0.48 → **0.08**; with catheterisation, 0.90. With the real error of the PAP estimated by echo, the echo no longer recognises pulmonary hypertension, which is what happens in clinical practice: the echo is used for screening and the diagnosis is confirmed with right heart catheterisation.
- **Compensated haemorrhage:** with catheterisation, 0.98 → 0.89, because of the larger error of the wedge pressure.
- The rest barely changes. Men and women are still the same (with echo 72.7 % and 74.0 %; with catheterisation 91.5 % and 92.2 %).

### 6.9 With the database regenerated after the external validation (25/11/2026)

HF with reduced and preserved EF, cardiogenic and distributive shock and the comorbidities HTN + HFpEF and HTN + HFrEF were regenerated in OpenCOR, with the fixes of `docs/references.md` (8.17 and 8.19): higher CVP in left HF and tachycardia in the shocks. In stable HF, patients with a wedge pressure > 35 mmHg are also discarded (8.19). Same notebook, same split (782 evaluation patients, 2518 training patients, none repeated).

| Level (with noise) | All correct, 18/11 → 25/11 | Mean F1 | No noise, 25/11 |
|---|---|---|---|
| 1. Consultation | 27.9 % → **24.8 %** | 0.34 → 0.30 | 32.6 % / 0.39 |
| 2. + Echocardiogram | 73.3 % → **72.4 %** | 0.78 → 0.78 | 92.3 % / 0.95 |
| 3. + Catheterisation | 91.8 % → **91.2 %** | 0.96 → 0.95 | 96.2 % / 0.99 |

F1 per disease (with noise):

| Disease | 1. Consultation | 2. + Echo | 3. + Catheterisation |
|---|---|---|---|
| Distributive shock | 0.91 | 0.99 | 1.00 |
| HTN | 0.86 | 0.94 | 0.96 |
| Cardiogenic shock | 0.49 | 0.95 | 0.96 |
| Hypovolaemic shock | 0.32 | 0.93 | 0.98 |
| HFrEF | 0.24 | 0.97 | 0.97 |
| Compensated haemorrhage | 0.19 | 0.39 | 0.89 |
| Aortic stenosis | 0.15 | 1.00 | 1.00 |
| Right HF | 0.06 | 0.53 | 0.88 |
| HFpEF | 0.04 | 0.78 | 0.99 |
| Pulmonary hypertension | 0.00 | 0.11 | 0.90 |
| Mitral stenosis | 0.00 | 0.99 | 0.98 |

- **With the consultation only, cardiogenic and hypovolaemic shock are now confused with each other** (F1 0.64 → 0.49 and 0.66 → 0.32): both have low blood pressure and, now, tachycardia. Of 48 cardiogenic shocks, 12 are classified as hypovolaemic; of 48 haemorrhagic shocks, 15 as cardiogenic. With the echocardiogram they are well separated (0.95 and 0.93). This is what is expected clinically: the type of shock is recognised with the echo, not with blood pressure and pulse.
- **Distributive shock is better recognised at the consultation** (0.76 → 0.91): tachycardia and a very low diastolic pressure distinguish it.
- The rest changes little (differences of the size of chance in a split). The profile still helps little (consultation 24.8 % → 28.1 % with profile). Men and women, the same (with echo 73.0 % and 71.6 %; with catheterisation 90.5 % and 92.1 %).
- Superseded by section 6.10 (26/11/2026).

### 6.10 With the shocks fixed (26/11/2026)

Cardiogenic shock (less extreme LV: EF and blood pressure as in real patients) and distributive shock (less low diastolic pressure) were regenerated (`docs/references.md`, 8.20). Same notebook and same split.

| Level (with noise) | All correct, 25/11 → 26/11 | Mean F1 | No noise, 26/11 |
|---|---|---|---|
| 1. Consultation | 24.8 % → **25.7 %** | 0.30 → 0.31 | 34.7 % / 0.42 |
| 2. + Echocardiogram | 72.4 % → **70.2 %** | 0.78 → 0.76 | 92.1 % / 0.95 |
| 3. + Catheterisation | 91.2 % → **90.0 %** | 0.95 → 0.94 | 95.9 % / 0.98 |

F1 per disease (with noise):

| Disease | 1. Consultation | 2. + Echo | 3. + Catheterisation |
|---|---|---|---|
| Distributive shock | 0.89 | 1.00 | 1.00 |
| HTN | 0.86 | 0.94 | 0.96 |
| Hypovolaemic shock | 0.65 | 0.93 | 0.98 |
| Cardiogenic shock | 0.39 | 0.86 | 0.88 |
| HFrEF | 0.23 | 0.94 | 0.95 |
| Compensated haemorrhage | 0.19 | 0.36 | 0.88 |
| Aortic stenosis | 0.15 | 1.00 | 1.00 |
| Right HF | 0.04 | 0.50 | 0.89 |
| HFpEF | 0.02 | 0.77 | 0.98 |
| Pulmonary hypertension | 0.00 | 0.04 | 0.90 |
| Mitral stenosis | 0.00 | 0.98 | 0.97 |

- **Cardiogenic shock, now less severe (SBP 82 mmHg, EF 24 %), is recognised less well:** at the consultation it is confused with a healthy patient (22 out of 48) or with hypovolaemic shock (11 out of 48); with the echo, some look like HFrEF (3 out of 48) and F1 falls from 0.95 to 0.86. This is consistent with clinical practice: mild cardiogenic shock resembles decompensated HF with reduced EF.
- **Hypovolaemic shock is again well recognised at the consultation** (F1 0.32 → 0.65), because cardiogenic shock no longer has such a low blood pressure.
- The profile still helps little (consultation 25.7 % → 26.7 % with profile). Men and women, the same (with echo 70.3 % and 70.0 %; with catheterisation 89.9 % and 90.2 %).
- These are now the reference results of v6.
