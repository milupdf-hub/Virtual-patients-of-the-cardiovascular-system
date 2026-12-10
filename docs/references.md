# Project references: virtual patients with the Smith (2004) model

Record of the sources used during the internship at DaSCI (University of Granada), with what each one was used for. Updated on 04/11/2026; sections 8.5 onwards were added as the work progressed.

> Figures marked with ⚠️ could not be checked against the full text of the source (only the abstract, a table or a secondary summary was available).

---

## 1. Cardiovascular model

**Smith BW, Chase JG, Nokes RI, Shaw GM, Wake G (2004).** *Minimal haemodynamic system model including ventricular interaction and valve dynamics.* Medical Engineering & Physics 26(2):131–139. doi:10.1016/j.medengphy.2003.10.001. PubMed ID 15036180.
- Base model of the project (6 compartments, 4 valves, ventricular interaction through the septum).
- Validation result used: when the systemic resistance is doubled, blood pressure goes from 120/80 to 165/130 mmHg; when the thoracic pressure is raised from −4 to 0 mmHg, cardiac output falls by 9 %.

**CellML implementation – Physiome Model Repository.** *Smith, Chase, Nokes, Shaw, Wake, 2004.*
https://models.cellml.org/exposure/120bb01d69ce3d31f0c2050d0daf2acf
- File `smith_chase_nokes_shaw_wake_2004.cellml` used in OpenCOR.
- The page states that the model only simulates 14 beats (actually 13: 9.75 s) because of the way the cardiac cycle is programmed. Corrected in this project with `tau = time − period·floor(time/period)`.

**OpenCOR** (CellML simulation environment). https://opencor.ws

## 2. Previous work of the group

**Naomi Amaya Lovett's report (2026)**, previous intern at DaSCI: *Quantised state system methods for a minimal haemodynamic model: applicability and potential efficiency of LIQSS2* (internal research report, file *hemo_summary_revised.pdf*) (numerical characterisation of the Smith model: translation to Modelica/FMI, stiffness, discontinuities, proposal of QSS/LIQSS2 methods).
- Work package `Smith2004_package.zip` (Modelica model, OpenCOR configuration and reference results, comparison and stiffness scripts).
- Used to validate the corrected version of the model: p99 error < 0.3 % of the peak in pressures and volumes.
- Validation criterion taken from her work: error < 1 % of the peak of each variable.
- Internal documents of the group, not included in this repository.

## 3. Epidemiology (real severity proportions)

**Hypertension: distribution by grade**
**Sahoo U, Maiti S, Mohanty SK (2025). Care cascade of hypertension across stages among older adults in India.** PLOS ONE 20(12):e0335627. doi:10.1371/journal.pone.0335627 (data from LASI Wave 1, 2017–18).
https://pmc.ncbi.nlm.nih.gov/articles/PMC12674583/ · https://journals.plos.org/plosone/article?id=10.1371%2Fjournal.pone.0335627
- Adults aged 45 or over; measured blood pressure (mean of the last two of three readings), includes treated and untreated people.
- Among 19,911 hypertensive people (raw counts): grade 1 (140–159/90–99) **70.0 %**, grade 2 (160–179/100–109) **26.5 %**, grade 3 (≥ 180/≥ 110) **3.5 %**.
- Limitation: Indian population; look for an equivalent European study if possible.

**Wolf-Maier K, et al. (2003).** *Hypertension prevalence and blood pressure levels in 6 European countries, Canada, and the United States.* JAMA 289(18):2363–2369. PubMed ID 12746359.
https://jamanetwork.com/journals/jama/fullarticle/196535
- Prevalence of hypertension adjusted for age and sex: 44.2 % in Europe (Spain 46.8 %, Germany 55.3 %).
- It does not give the distribution by grade.

**Aortic stenosis: distribution by severity**
**Eveborn GW, Schirmer H, Heggelund G, Lunde P, Rasmussen K (2013).** *The evolving epidemiology of valvular aortic stenosis. The Tromsø Study.* Heart 99(6):396–400.
https://heart.bmj.com/content/99/6/396
- Definitions: mild 15–29, moderate 30–49, severe ≥ 50 mmHg of mean gradient (different from the ESC ones: moderate 20–39, severe ≥ 40).
- At the end of the study: 70 mild, 34 moderate, 26 severe and 34 with valve replacement.
- Prevalence by age: 0.2 % (50–59 years), 1.3 % (60–69), 3.9 % (70–79), 9.8 % (80–89).
- Used: moderate / severe proportion among non-operated patients ≈ 57 % / 43 % (approximate equivalence with the ESC thresholds).

**Osnabrugge RLJ, et al. (2013).** *Aortic stenosis in the elderly: disease prevalence and number of candidates for transcatheter aortic valve replacement: a meta-analysis and modeling study.* J Am Coll Cardiol 62(11):1002–1012. PubMed ID 23727214. ⚠️ (the full text could not be accessed)
https://www.jacc.org/doi/10.1016/j.jacc.2013.05.015

**Heart failure with reduced EF**
**Swedish Heart Failure Registry (SwedeHF).** *Implementation of guideline-recommended therapies in HFrEF according to heart failure duration: an analysis of 55 581 patients.* ⚠️
https://pmc.ncbi.nlm.nih.gov/articles/PMC11955317
- The registry classifies EF into < 30 %, 30–39 %, 40–49 % and ≥ 50 %, but the article does not give the proportions. Still to be found.

**Pulmonary hypertension**
**Worldwide Epidemiology of Pulmonary Hypertension Associated With Left Heart Disease.** ⚠️
https://pmc.ncbi.nlm.nih.gov/articles/PMC13293000/
- Compiles studies on pulmonary hypertension due to left heart disease (proportion of isolated post-capillary / combined), without a usable general mild/moderate/severe distribution.

## 4. Clinical criteria used in the cohorts

- **ESC/ESH hypertension guidelines:** hypertension if SBP ≥ 140 or DBP ≥ 90 mmHg; grades 1–3.
- **ESC heart failure guidelines (2021/2023):** HFrEF with EF ≤ 40 %; HFpEF with EF ≥ 50 %.
- **ESC/ERS pulmonary hypertension guidelines (2022):** mean PAP > 20 mmHg.
- **ESC/EACTS valvular heart disease guidelines (2021):** severe aortic stenosis with mean gradient ≥ 40 mmHg; mitral stenosis, mean gradient as support.
- **Shock:** SBP < 90 mmHg or MAP < 65 mmHg with hypoperfusion; cardiogenic shock with a low cardiac index and high filling pressures.

## 5. Further reading from the previous report of the group (not used in this work)

- Paul et al. *Building virtual patients using simulation-based inference* (reference [8] of Naomi Amaya Lovett's report).
- Hann CE, et al. (2005), simplified version of the Smith model (reference [20]).
- Brown et al., *Trauma in silico… virtual clinical populations* (reference [37]).
- Chase et al., trials and virtual patients in the ICU (references [38], [39]).

## 6. Baroreflex (extension of the model, from 29/10/2026)

**Ursino M (1998).** *Interaction between carotid baroregulation and the pulsating heart: a mathematical model.* Am J Physiol 275 (Heart Circ Physiol 44): H1733–H1747.
- Source of the structure (Eqs. 30–42) and of all the parameters of the baroreflex (Table 3): afferent pathway (P_n 92 mmHg, k_a 11.758 mmHg, τ_p 2.076 s, τ_z 6.37 s), sympathetic and vagal efferent pathways, and effectors (contractility, resistances, venous unstressed volume and cardiac period).
- Validation used: haemorrhage of 10 % of the total volume in 5 s, changes at 80 s (Fig. 9): model MAP −10 %, CO −16 %, R +9 %, HR +9 %; experiment in dogs (Kumada et al.) MAP −8 %, CO −18 %, R +12 %, HR +28 %. Sensitivity analysis: the control of the venous unstressed volume is the most important mechanism.
- The phase of the cardiac cycle is integrated with dξ/dt = 1/T(t) (Eq. 21), the same method we use so that the period can change.

**Models reviewed and discarded (they do not have a human baroreflex directly usable in OpenCOR):**
- Heldt T, Shim EB, Kamm RD, Mark RG (2002). J Appl Physiol 92:1239–1254. The CellML version (PMR, workspace heldt_2002) does not include the baroreflex: heart rate fixed at 77 bpm.
- Gee MM et al. (2023). *Closed-loop modeling of central and intrinsic cardiac nervous system circuits underlying cardiovascular control.* AIChE J 69(4):e18033. CellML version in the PMR ("Cardiovascular model with the feedback loops"), a working version focused on the neurons.
- Bugenhagen SM, Cowley AW, Beard DA (2010). Rat baroreflex without circulation (it receives the measured pressure).

## 7. v5 model and haemorrhage cohorts (3/11/2026)

**American College of Surgeons Committee on Trauma (2018).** *Advanced Trauma Life Support (ATLS), Student Course Manual*, 10th edition, ch. 3 (Shock), pp. 62–81. Classification of haemorrhage into classes I–IV according to blood loss (< 15 %, 15–30 %, 30–40 %, > 40 %): HR, blood pressure, pulse pressure, respiratory rate, urine output, mental status and base deficit. Checked (5/12/2026): chapter 3 of the 10th edition is the shock chapter and classes I–IV have those loss thresholds. The pages (62–81) were taken from the WikEM template (https://wikem.org/wiki/Template:Hemorrhagic_shock_classes) and could not be checked in the manual.
- Used to validate the v5 model against graded haemorrhage and to define the cohorts `hemorragia_compensada` (compensated haemorrhage, 10–25 %) and `shock_hemorragico` (haemorrhagic shock, 28–36 %).

**Ursino M (1998)**, Eq. 22: duration of systole as a function of the cardiac period, T_sys = T_sys0 − k_sys/T (T_sys0 = 0.5 s; k_sys = 0.075 s²), taken by Ursino from **Weissler AM et al.** (human data). Used so that systole shortens as HR rises. Ursino's Table 1: total volume 5300 mL and unstressed volumes ≈ 3450 mL → stressed volume ≈ 1850 mL, used in the v5 model (1860 mL).

**Normal values of the filling pressures and of the pulmonary circulation** (ESC/ERS 2022 guidelines):
- **ESC/ERS pulmonary hypertension guidelines (2022):** normal mean PAP ≈ 14 ± 3 mmHg (upper limit 20); normal wedge pressure ≤ 15 mmHg; normal pulmonary vascular resistance ≤ 2 Wood units (1 WU = 0.06 mmHg·s/mL). Used to set R_pul = 0.0776 mmHg·s/mL (1.3 WU) in the v5 model.
- Reference ranges used in the data dictionary: CVP 2–8 mmHg; left atrial / wedge pressure 6–12 mmHg.

## 8. Patient profile: age, sex, body size, risk factors and medications (4/11/2026)

Sources to add to the simulator and the generator (future v6) a patient profile that changes the model parameters or the probability of each disease. Each row indicates which model parameter it affects and with what level of evidence:

- **A**: value measured in humans, applicable almost directly.
- **B**: measured value, but it must be converted into a model parameter (with a hypothesis that is stated).
- **C**: epidemiological data only (risk or prevalence); it changes the probability of disease, not the physiology.

⚠️ The values have been checked in the abstracts, tables or official pages cited. Those marked "pending" require the full text (university access).

### 8.1 Summary by profile parameter

| Profile | Model parameter | Value or relationship | Source | Level |
|---|---|---|---|---|
| Age | E_es_ao (aortic stiffness) | Median pulse wave velocity (PWV, m/s) in healthy subjects: < 30 y: 6.1 · 30–39: 6.4 · 40–49: 6.9 · 50–59: 8.1 · 60–69: 9.7 · ≥ 70: 10.6. Elastance ∝ PWV² (Bramwell-Hill) → factor ≈ (PWV_age / PWV_ref)² | Reference Values for Arterial Stiffness' Collaboration 2010 | B |
| Age | E_es_lvf (contractility) | Rises with age together with arterial elastance: Ees = 0.91·Ea + 0.53 (r = 0.50); the Ea/Ees ratio does not change with age | Chen et al. 1998 | B |
| Age, sex | E_es_lvf, E_es_ao, diastolic stiffness | All three increase with age in men and women (≥ 45 years, n = 2042); at the same age, higher in women; systolic elastance rises faster in women. Values by group: pending | Redfield et al. 2005 | B |
| Age, sedentary lifestyle | lambda_lvf, P_0_lvf (diastolic stiffness) | Sedentary older people have a less compliant ventricle than young people; trained older people (masters athletes) have a pressure-volume curve like that of young people. Stiffness constants: pending | Arbab-Zadeh et al. 2004 | B |
| Sex | LV size (end-diastolic volume, EDV) | EDV men 106 ± 22 mL (62–150), women 76 ± 15 mL (46–106); indexed 54 ± 10 vs 45 ± 8 mL/m²; EF 62 ± 5 % vs 64 ± 5 % | Lang et al. 2015 | A |
| Sex, age | period (resting HR) | Mean resting HR, men: 71 (20–39 y), 71 (40–59), 70 (60–79); women: 76, 73, 73 bpm | Ostchega et al. 2011 (NHANES) | A |
| Height, weight, sex | Blood volume | Men: BV = 0.3669·h³ + 0.03219·w + 0.6041; women: BV = 0.3561·h³ + 0.03308·w + 0.1833 (BV in L, h in m, w in kg). Hypothesis: the stressed volume is the same fraction of the total as in the model (1860/5300) | Nadler et al. 1962 | A (volume) / B (stressed) |
| Height, weight | Body surface area → target cardiac output | BSA (m²) = √(height_cm · weight_kg / 3600). Normal cardiac index 2.5–4 L/min/m² → normal CO ≈ CI · BSA | Mosteller 1987; Patel et al. 2024 | A |
| Height, weight | BMI | BMI = weight/height²; < 18.5 underweight, 18.5–24.9 normal, 25–29.9 overweight, ≥ 30 obesity (I 30–34.9, II 35–39.9, III ≥ 40) | WHO 2000 | A |
| Overweight | Probability of HTN | Relative risk of new HTN with overweight (BMI 25–29.9) versus normal weight: 1.46 men, 1.75 women | Wilson et al. 2002 (Framingham) | C |
| Obesity, age, diabetes, smoking | Probability of HF with preserved or reduced EF | Predictors of HFpEF: age, diabetes, high BMI, smoking, atrial fibrillation. HFrEF: male sex, HTN, cholesterol, high HR, CV disease, LV hypertrophy. Age weighs more in HFpEF; male sex, smoking and previous infarction, in HFrEF | Ho et al. 2013; Ho et al. 2016 | C |
| Smoking | E_es_ao | Cigarette smoking: PWV +10 % (effect size 0.68) → E_es_ao factor ≈ 1.10² ≈ 1.2; quitting smoking: PWV −3.5 % | Saz-Lara et al. 2022; Doonan et al. 2010 | B |
| Diabetes | lambda_lvf, P_0_lvf | Patients with HF and diabetes have more LV diastolic stiffness, with normal or reduced EF (biopsies, n = 64); magnitude in the model: to be calibrated | van Heerebeek et al. 2008 | B |
| Smoking, diabetes, HTN, obesity, sedentary lifestyle | Relative weight of each factor | Adjusted ORs of myocardial infarction: current smoking 2.87; diabetes 2.37; HTN 1.91; abdominal obesity (tertile 3 vs 1) 1.62; regular exercise 0.86 (protective) | Yusuf et al. 2004 (INTERHEART) | C |
| Family history | Probability of CV disease | Father with premature CVD (< 55 y): risk +75 %; mother (< 65 y): +60 % (8 years, Framingham Offspring). INTERHEART: one parent with infarction OR 1.67; both 2.90 | Lloyd-Jones et al. 2004; Chow et al. 2011 ⚠️ | C |
| Age | Prevalence of HF | 1–2 % of adults; > 10 % from age 70 | ESC HF guidelines 2021 | C |
| Age | Prevalence of aortic stenosis | ≥ 75 years: any grade 12.4 % (95 % CI 6.6–18.2), severe 3.4 % (1.1–5.7) | Osnabrugge et al. 2013 | C |
| Age, sex | Prevalence of HTN | 1.28 billion adults aged 30–79 with HTN (SBP ≥ 140 or DBP ≥ 90) in 2019; tables by age, sex and country: pending | NCD-RisC 2021 | C |

### 8.2 Medications (mean clinical effect → the model parameter is calibrated until it reproduces it)

| Medication | Model parameter | Reference clinical effect | Source | Level |
|---|---|---|---|---|
| Any antihypertensive at standard dose (thiazide, beta-blocker, ACE inhibitor, ARB, calcium channel blocker) | According to the mechanism (see below) | Mean fall of 9.1/5.5 mmHg (mean pre-treatment blood pressure 154/97); the five families have similar efficacy | Law et al. 2003 (354 trials) | B |
| Beta-blocker | period (HR) and E_es_lvf | In HF, HR falls by a median of 8 to 15 bpm depending on the trial; each 5 bpm less, −18 % mortality | McAlister et al. 2009 (23 trials) | B |
| ACE inhibitor / ARB, calcium channel blocker | R_sys | Vasodilation: R_sys is lowered until a hypertensive patient loses ≈ 9/5 mmHg | Law et al. 2003 | B |
| Diuretic (thiazide) | Blood volume (acute) and R_sys (chronic) | First days: −1 to −2 L of extracellular fluid (≈ −12 %), plasma volume falls similarly and cardiac output drops; within weeks the volume returns almost to baseline and the fall in blood pressure is due to lower peripheral resistance | Sica 2004 | B |
| Dobutamine (cardiogenic shock) | E_es_lvf (↑), R_sys (slight ↓) | β1 inotrope: increases cardiac output with little increase in HR; systemic resistance usually falls; usual dose 2.5–15 µg/kg/min; half-life ≈ 2 min | Dobutamine prescribing information (Pfizer) | B |

### 8.3 Decisions pending before programming it

- **Reference age of the nominal patient.** Smith's (2004) patient has no age. Proposal: 40–49 years (reference PWV 6.9 m/s), so that age multiplies E_es_ao by ≈ 0.78 (< 30 y), 0.86, 1.00, 1.38, 1.98 and 2.36 (≥ 70 y). Limitation: the aorta also dilates with age, which partly reduces the increase in elastance.
- **Reference sex.** Smith (2004) uses values of an adult without specifying sex. Proposal: man of 1.75 m and 70 kg (Nadler: 4.8 L of blood).
- **Avoid information leakage in the AI.** Generate first the profile (age, sex, risk factors), then the disease with probabilities that depend on the profile, and finally the parameters.
- **Pending with full text:** the values of Redfield 2005 by age group and sex, the stiffness constants of Arbab-Zadeh 2004 and the prevalences of HTN by age and sex of NCD-RisC 2021.

### 8.4 Full references

- Reference Values for Arterial Stiffness' Collaboration (2010). *Determinants of pulse wave velocity in healthy people and in the presence of cardiovascular risk factors: 'establishing normal and reference values'.* Eur Heart J 31(19):2338–2350. doi:10.1093/eurheartj/ehq165. Tables 4 (normal values) and 5 (reference values by blood pressure category).
- Chen CH, Nakayama M, Nevo E, Fetics BJ, Maughan WL, Kass DA (1998). *Coupled systolic-ventricular and vascular stiffening with age: implications for pressure regulation and cardiac reserve in the elderly.* J Am Coll Cardiol 32(5):1221–1227. doi:10.1016/S0735-1097(98)00374-X.
- Redfield MM, Jacobsen SJ, Borlaug BA, Rodeheffer RJ, Kass DA (2005). *Age- and gender-related ventricular-vascular stiffening: a community-based study.* Circulation 112(15):2254–2262. doi:10.1161/CIRCULATIONAHA.105.541078.
- Arbab-Zadeh A, Dijk E, Prasad A, et al. (2004). *Effect of aging and physical activity on left ventricular compliance.* Circulation 110(13):1799–1805. doi:10.1161/01.CIR.0000142863.71285.74.
- Lang RM, Badano LP, Mor-Avi V, et al. (2015). *Recommendations for cardiac chamber quantification by echocardiography in adults: an update from the ASE and the EACVI.* Eur Heart J Cardiovasc Imaging 16(3):233–271. doi:10.1093/ehjci/jev014. Table 2.
- Ostchega Y, Porter KS, Hughes J, Dillon CF, Nwankwo T (2011). *Resting pulse rate reference data for children, adolescents, and adults: United States, 1999–2008.* National Health Statistics Reports no. 41. NCHS.
- Nadler SB, Hidalgo JH, Bloch T (1962). *Prediction of blood volume in normal human adults.* Surgery 51(2):224–232.
- Mosteller RD (1987). *Simplified calculation of body-surface area.* N Engl J Med 317(17):1098.
- Patel N, Durland J, Awosika AO, Makaryus AN (2024). *Physiology, Cardiac Index.* StatPearls (NCBI Bookshelf NBK539905).
- World Health Organization (2000). *Obesity: preventing and managing the global epidemic.* WHO Technical Report Series 894.
- Wilson PWF, D'Agostino RB, Sullivan L, Parise H, Kannel WB (2002). *Overweight and obesity as determinants of cardiovascular risk: the Framingham experience.* Arch Intern Med 162(16):1867–1872. doi:10.1001/archinte.162.16.1867.
- Ho JE, Lyass A, Lee DS, Vasan RS, Kannel WB, Larson MG, Levy D (2013). *Predictors of new-onset heart failure: differences in preserved versus reduced ejection fraction.* Circ Heart Fail 6(2):279–286. doi:10.1161/CIRCHEARTFAILURE.112.972828.
- Ho JE, Enserro D, Brouwers FP, et al. (2016). *Predicting heart failure with preserved and reduced ejection fraction: the International Collaboration on Heart Failure Subtypes.* Circ Heart Fail 9(6):e003116. doi:10.1161/CIRCHEARTFAILURE.115.003116.
- Saz-Lara A, Martínez-Vizcaíno V, Sequí-Domínguez I, Álvarez-Bueno C, Notario-Pacheco B, Cavero-Redondo I (2022). *The effect of smoking and smoking cessation on arterial stiffness: a systematic review and meta-analysis.* Eur J Cardiovasc Nurs 21(4):297–306. doi:10.1093/eurjcn/zvab102
- Doonan RJ, Hausvater A, Scallan C, Mikhailidis DP, Pilote L, Daskalopoulou SS (2010). *The effect of smoking on arterial stiffness.* Hypertens Res 33(5):398–410. doi:10.1038/hr.2010.25.
- van Heerebeek L, Hamdani N, Handoko ML, et al. (2008). *Diastolic stiffness of the failing diabetic heart: importance of fibrosis, advanced glycation end products, and myocyte resting tension.* Circulation 117(1):43–51. doi:10.1161/CIRCULATIONAHA.107.728550.
- Yusuf S, Hawken S, Ôunpuu S, et al. (2004). *Effect of potentially modifiable risk factors associated with myocardial infarction in 52 countries (the INTERHEART study): case-control study.* Lancet 364(9438):937–952.
- Lloyd-Jones DM, Nam BH, D'Agostino RB, et al. (2004). *Parental cardiovascular disease as a risk factor for cardiovascular disease in middle-aged adults: a prospective study of parents and offspring.* JAMA 291(18):2204–2211.
- Chow CK, Islam S, Bautista L, et al. (2011). *Parental history and myocardial infarction risk across the world: the INTERHEART Study.* J Am Coll Cardiol 57(5):619–627 ⚠️ (data taken from a secondary summary, cfpclearn.ca; to be checked).
- McDonagh TA, Metra M, Adamo M, et al. (2021). *2021 ESC Guidelines for the diagnosis and treatment of acute and chronic heart failure.* Eur Heart J 42(36):3599–3726.
- Osnabrugge RLJ, Mylotte D, Head SJ, et al. (2013). *Aortic stenosis in the elderly: disease prevalence and number of candidates for transcatheter aortic valve replacement: a meta-analysis and modeling study.* J Am Coll Cardiol 62(11):1002–1012. doi:10.1016/j.jacc.2013.05.015.
- NCD Risk Factor Collaboration (NCD-RisC) (2021). *Worldwide trends in hypertension prevalence and progress in treatment and control from 1990 to 2019: a pooled analysis of 1201 population-representative studies with 104 million participants.* Lancet 398(10304):957–980. doi:10.1016/S0140-6736(21)01330-1.
- Law MR, Wald NJ, Morris JK, Jordan RE (2003). *Value of low dose combination treatment with blood pressure lowering drugs: analysis of 354 randomised trials.* BMJ 326(7404):1427. doi:10.1136/bmj.326.7404.1427.
- McAlister FA, Wiebe N, Ezekowitz JA, Leung AA, Armstrong PW (2009). *Meta-analysis: β-blocker dose, heart rate reduction, and death in patients with heart failure.* Ann Intern Med 150(11):784–794.
- Sica DA (2004). *Thiazide-type diuretics: ongoing considerations on mechanism of action.* J Clin Hypertens 6(11):661–664. doi:10.1111/j.1524-6175.2004.03902.x.
- Pfizer. *Dobutamine Injection, USP — prescribing information*, clinical pharmacology and dosage sections. https://labeling.pfizer.com/ShowLabeling.aspx?id=12161

### 8.5 Validation and calibration of age with Framingham (4/11/2026)

**Franklin SS, Gustin W 4th, Wong ND, Larson MG, Weber MA, Kannel WB, Levy D (1997).** *Hemodynamic patterns of age-related changes in blood pressure: the Framingham Heart Study.* Circulation 96(1):308–315. doi:10.1161/01.CIR.96.1.308.
- 2036 people without antihypertensive treatment, followed for up to 30 years (ages 30–84). SBP rises linearly with age; DBP rises until age 50–60 and then falls; pulse pressure rises sharply from age 50–60. The authors attribute this to the stiffness of the large arteries and point out that vascular resistance keeps increasing with age.
- Equations used (group 2, SBP 120–139 at ~60 years; Table 1: 129/78 mmHg; Table 2, overall coefficients): SBP = 129 + 0.75·(age − 60) + 0.007·(age − 60)²; DBP = 78 − 0.17·(age − 60) − 0.011·(age − 60)².
- Differences by sex (Fig. 2): at age 30–40 women have an SBP 3–4 mmHg lower (group 1); the difference disappears around age 70 and is reversed afterwards (women 4–5 mmHg higher).

**Result 1: validation of aortic stiffness alone** (E_es_ao factor = (PWV/6.9)², section 8.1). The model's SBP matches Framingham to within 5 mmHg between 25 and 75 years, but DBP falls too much (75 years: model 139/57 versus 142/73).

**Result 2: calibration with two factors** (`scripts/calibration_age/calibrate_age.js`, v5 model in JavaScript, reflex at rest, 60 s). For each age, the factors of R_sys and E_es_ao that exactly reproduce the Framingham changes in SBP and DBP with respect to age 45 are searched for (reference age of the nominal patient, which stays at 119.7/80.9).

| Age | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 | 70 | 75 | 80 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R_sys factor | 0.919 | 0.947 | 0.974 | 1 | 1.026 | 1.052 | 1.077 | 1.103 | 1.129 | 1.156 | 1.182 |
| Calibrated E_es_ao factor | 0.942 | 0.937 | 0.956 | 1 | 1.072 | 1.167 | 1.293 | 1.449 | 1.639 | 1.865 | 2.133 |
| E_es_ao factor from PWV² | 0.82 | 0.86 | 0.929 | 1 | 1.181 | 1.378 | 1.664 | 1.976 | 2.164 | 2.36 | 2.36 |
| CO (L/min) | 5.63 | 5.59 | 5.55 | 5.52 | 5.47 | 5.43 | 5.37 | 5.31 | 5.25 | 5.18 | 5.10 |

- Systemic resistance rises almost linearly, ≈ +5 % per decade, as described in Franklin's Discussion.
- The calibrated aortic stiffness follows the same shape as the PWV one (it rises slowly until 50 and quickly afterwards), but it is ≈ 15–20 % lower between 55 and 75 years. Probable explanation: elastance is proportional to PWV²/volume (Bramwell-Hill) and the aorta dilates with age, which was not included in the PWV² factor. The two independent sources are consistent.
- Cardiac output falls ≈ 9 % between 30 and 80 years without having been imposed.
- Decision: `patient_profile.py` uses the calibrated factors (interpolating between ages; outside 30–80 years the value at the end of the range is kept). Smoking still multiplies E_es_ao by 1.10² ≈ 1.21.

### 8.6 Decision: scaling by body size (option A, 4/11/2026)

Size factor s = patient's blood volume (Nadler) / volume of the reference patient (man, 1.75 m, 70 kg: 4.82 L). Volumes × s (stressed volume 1860·s mL, V_0_pcd, V_d_spt, V_0_spt and, in the baroreflex, Vusv_0, Vuev_0, G_Vusv, G_Vuev); elastances, λ, resistances and inertances ÷ s; times and pressures unchanged. Checked with the v5 model in JavaScript: identical pressures (119.7/80.9) and output and volumes proportional to s (woman of 1.62 m and 58 kg: s = 0.75, CO 4.14 L/min, EDV 87 mL; cardiac index 2.6–3.0 L/min/m²). Validation: EDV woman/man = 0.75 in the model versus 0.72 in Lang et al. 2015 (76 versus 106 mL). A haemorrhage of 20 % of the patient's own volume gives the same response with any size (100/70 mmHg, HR 87).

### 8.7 Calibration of the medications (4/11/2026)

Method: as for age (section 8.5). The parameters of the v5 model (reflex at rest, 60 s) are adjusted until the published mean clinical effect is reproduced. Scripts and results in `scripts/calibration_medication/`. The factors multiply the parameters of the patient to whom the drug is applied.

**Reference hypertensive patient:** 154/97 mmHg, the mean blood pressure before treatment in the 354 trials of Law et al. 2003. It is obtained with R_sys × 1.422 and E_es_ao × 1.633 on the nominal patient (CO 4.93 L/min, EF 51 %). Target of each antihypertensive at standard dose: −9.1/−5.5 mmHg (Law et al. 2003; the five families have similar efficacy).

| Medication | Model factors | Result in the hypertensive patient (154/97) | Source of the target |
|---|---|---|---|
| ACE inhibitor / ARB, calcium channel blocker | R_sys × 0.907; E_es_ao × 0.910 | 144.9/91.5; CO 5.10 (+3 %) | Law 2003 |
| Diuretic (chronic phase, weeks) | Same as the vasodilators: R_sys × 0.907; E_es_ao × 0.910 | 144.9/91.5 | Law 2003; Sica 2004: in the long term the volume returns almost to baseline and the effect is due to peripheral resistance. The acute phase (−1 to −2 L of extracellular fluid) is not modelled |
| Beta-blocker | HR −10 bpm; E_es_lvf and E_es_rvf × 0.847; R_sys × 1.177 | 144.9/91.5; HR 70; CO 3.94 (−20 %); EF 46 % | HR: McAlister 2009 (median 8–15 bpm in HF); blood pressure: Law 2003 |
| Dobutamine (approx. 10 µg/kg/min) | E_es_lvf and E_es_rvf × 1.525; R_sys × 0.561; HR × 1.174 | In HF with reduced EF (94/68, CO 3.90): 99/63, CO 6.75 (× 1.73), SV × 1.47, EF 34 → 52 %, LAP 19 → 16 | Beregovich et al. 1975: CO 3.7 → 6.4 L/min, SV 44 → 64 mL, HR 86 → 101 bpm, MAP unchanged; resistances and wedge pressure fall |

Observations:
- With a single parameter (R_sys only) the vasodilator lowers DBP more than SBP (−6.1/−7.0), the opposite of what happens in the trials. Aortic stiffness, which depends on pressure (when blood pressure falls, the artery works in a less stiff region), must also be lowered.
- For the beta-blocker, lowering HR alone already reduces blood pressure more than observed. The calibration gives a contractility of −15 % and a resistance of +18 %, with output −20 %. This is the haemodynamic pattern described for beta-blockers (fall in output with a rise in peripheral resistance). ⚠️ Look for a source that quantifies it for the report.
- Dobutamine: with output × 1.73 and a constant MAP, resistance has to fall to ≈ 1/1.73 (SVR = MAP/CO); the factor 0.561 is a direct consequence of the data. ⚠️ Beregovich's values are means before and after the infusion (doses of 2.5, 5 and 10 µg/kg/min); check in the full text which dose they correspond to. In the model, CVP rises slightly (3.6 → 6.0) whereas in the study it fell.

**New references:**
- Beregovich J, Bianchi C, D'Angelo R, Diaz R, Rubler S (1975). *Haemodynamic effects of a new inotropic agent (dobutamine) in chronic cardiac failure.* Br Heart J 37(6):629–634.

### 8.8 Calibration of type 2 diabetes (4/11/2026)

**Data used:**
- **Zoppini G, Bergamini C, Mantovani A, Dauriz M, Targher G, Rossi A, Bonora E (2018).** *The E/e' ratio difference between subjects with type 2 diabetes and controls: a meta-analysis of clinical studies.* PLoS One 13(12):e0209794. doi:10.1371/journal.pone.0209794. 15 studies, 877 type 2 diabetic patients without known cardiovascular disease and 1193 controls: E/e' +2.02 (95 % CI 1.35–2.70); without hypertension +1.81 (0.88–2.73); high heterogeneity (I² 90 %).
- **Nagueh SF, Middleton KJ, Kopelen HA, Zoghbi WA, Quiñones MA (1997).** *Doppler tissue imaging: a noninvasive technique for evaluation of left ventricular relaxation and estimation of filling pressures.* J Am Coll Cardiol 30(6):1527–1533. doi:10.1016/S0735-1097(97)00344-6. PCWP = 1.24·(E/e') + 1.9 (r = 0.87; n = 60) → E/e' +2.02 is equivalent to a left filling pressure ≈ +2.5 mmHg.
- Mechanism: van Heerebeek et al. 2008 (section 8.1): more LV diastolic stiffness in diabetes.
- Support for volume retention: **Skøtt P, Vaag A, Bruun NE, et al. (1991).** *Effect of insulin on renal sodium handling in hyperinsulinaemic type 2 (non-insulin-dependent) diabetic patients with peripheral insulin resistance.* Diabetologia 34(4):275–281. doi:10.1007/BF00405088. Extracellular volume ≈ 10 % higher in 10 type 2 diabetic patients than in 8 controls (not significant; small sample).

**Calibration** (`scripts/calibration_diabetes/`, v5 model, reflex at rest):
- **Stiffness only** (lambda_lvf × 1.234 for LAP +2.5): blood pressure falls to 104/70 and output by 12 %, because the stiff ventricle fills less and there is no compensation. Not realistic: diabetic patients are not hypotensive.
- **Stiffness with chronic compensation** (chosen): lambda_lvf × 1.060 and +264 mL of volume (× s according to size) achieve LAP 9.7 → 12.25 mmHg with the same blood pressure (119.6/81.1), CO 5.47, EF 59 %, CVP 5.9, mean PAP 19.3. Hypothesis: in the long term the kidney retains volume until it maintains the mean pressure (Guyton regulation). The retention (+264 mL ≈ +5 % of total blood) is of the same order as that of Skøtt 1991 (+10 % of extracellular fluid, not significant).
- **Limitation:** E/e' also depends on active relaxation, which the Smith model does not have. The whole rise in filling pressure is attributed to stiffness and volume.
- In `patient_profile.py`: `DIABETES_FACTOR_LAMBDA_LVF = 1.060`, `DIABETES_VOLUMEN_EXTRA_ML = 264`, and `parametros_desde_perfil(..., diabetes=True)`.

### 8.9 Population data for Spain to draw the profile (v6 generator, 4/11/2026)

Decision: the reference population is the **Spanish** one (DaSCI project, Granada); European data (EHIS, Eurostat) only as a backup. The calibrated physiology (sections 8.5–8.8) comes from other countries; what is taken from Spain is the distribution of the characteristics.

| Characteristic | Value in Spain | Source | Type of data |
|---|---|---|---|
| Smoking (daily smoker, ≥ 15 years) | 16.6 % (men 20.2 %, women 13.3 %); highest in men aged 25–34 (26.7 %) and in women aged 45–54 (19.4 %) | INE and Ministry of Health, Spanish Health Survey (ESdE) 2023 | Self-reported |
| Obesity (BMI ≥ 30, adults) | 15.2 %. By age, men/women: 18–24: 7.5/6.6 · 25–34: 10.6/10.6 · 35–44: 11.3/11.9 · 45–54: 17.1/15.5 · 55–64: 21.1/17.9 · 65–74: 20.3/22.7 · 75–84: 17.2/18.7 · ≥ 85: 10.8/16.5 % | ESdE 2023 | Self-reported (weight and height); probably underestimates measured obesity |
| Overweight or obesity (BMI ≥ 25) | 55.0 % (men 62.2 %, women 48.0 %); overweight 39.8 % | ESdE 2023 | Self-reported |
| Diabetes (known + unknown, measured with blood tests) | 13.8 % adjusted (95 % CI 12.8–14.7), 6.0 % undiagnosed. By age (18–30, 31–45, 46–60, 61–75, > 75), sum of known and unknown, unadjusted: men 0.3 · 6.7 · 23.8 · 42.4 · 37.4 %; women 0.6 · 2.2 · 10.9 · 29.8 · 41.3 % | Soriguer et al. 2012, Di@bet.es study (n = 5072, 2008–2010), Table 1 | Measured |
| Hypercholesterolaemia (total cholesterol ≥ 200 mg/dL or treatment) | 50.5 % (men 48.4 %, women 52.5 %). By age (18–29, 30–44, 45–64, ≥ 65): men 15.3 · 46.9 · 67.2 · 57.5 %; women 22.7 · 33.7 · 70.2 · 77.6 % | Guallar-Castillón et al. 2012, ENRICA study (n = 11,554, 2008–2010) | Measured |
| Sedentary lifestyle | 38.4 % in 2020; more frequent in men and from age 45 | García G, Candal Pedreira C, Pérez Ríos M, Rev Esp Cardiol 2025 (data from ENSE/EESE 2011–2020); the figures by sex and age are not used | Self-reported |
| Height (adults) | Men born in 1982: ≈ 177 cm; women ≈ 162 cm (≈ 155/166 cm in those born in 1910: height depends on the generation) | Spijker, Pérez Díaz and Cámara Hueso 2008 (Spanish National Health Survey), CSIC press release 2011 | Self-reported |
| Height of women by age | 25–29: 161.9 · 30–39: 161.2 · 40–49: 159.5 · 50–59: 156.8 · 60–70: 154.7 cm | Anthropometric study of the female population in Spain, Ministry of Health 2008 (n = 10,415) | Measured |
| Hypertension (reference, not drawn) | 20.2 % self-reported (ESdE 2023); the measured prevalence is much higher | ESdE 2023 | Self-reported |

**Pending:**
- Age structure of the adult population: INE table (Continuous Population Statistics, by age and sex), which can be downloaded as CSV.
- Standard deviation of height and BMI by sex and age (or the full distribution).
- Prevalence of a family history of premature cardiovascular disease in the general population.
- Figures of sedentary lifestyle by sex and age (full text of García et al. 2025).

**Full references:**
- Instituto Nacional de Estadística and Ministerio de Sanidad (2025). *Encuesta de Salud de España 2023 (ESdE 2023)*. Press release of 27/5/2025. https://ine.es/dyngs/Prensa/ESdE2023.htm
- Soriguer F, Goday A, Bosch-Comas A, et al. (2012). *Prevalence of diabetes mellitus and impaired glucose regulation in Spain: the Di@bet.es Study.* Diabetologia 55(1):88–93. doi:10.1007/s00125-011-2336-9.
- Guallar-Castillón P, Gil-Montero M, León-Muñoz LM, et al. (2012). *Magnitud y manejo de la hipercolesterolemia en la población adulta de España, 2008-2010: el estudio ENRICA.* Rev Esp Cardiol 65(6):551–558. doi:10.1016/j.recesp.2012.02.005.
- García G, Candal Pedreira C, Pérez Ríos M (2025). *Sedentarismo en la población española: un estudio transversal en el periodo 2011-2020.* Rev Esp Cardiol 78(1):71–73.
- Spijker J, Pérez Díaz J, Cámara Hueso AD (2008). *Cambios generacionales de la estatura en la España del siglo XX a partir de la Encuesta Nacional de Salud.* Estadística Española 50(169):571–604.
- Ministerio de Sanidad y Consumo (2008). *Estudio antropométrico de la población femenina en España.* https://www.sanidad.gob.es/novedades/docs/estudioAntropometrico.pdf

### 8.10 Drawing the profile from the Spanish population (`patient_profile.sortear_perfil`, 4/11/2026)

Each patient is an adult aged 30 to 79 (range calibrated with Framingham). Order of the draw:
1. **Sex and age** proportional to the INE population on 1/1/2025 (51 % women; largest group, 45–49 years). Within each 5-year group, uniform age.
2. **Height** normal, with the mean according to the year of birth (men: linear between 166 cm in 1910 and 177 cm in 1982; women: 2008 anthropometric study) and a standard deviation of 7 cm (men) and 6.5 cm (women). ⚠️ Provisional standard deviations, without a source.
3. **BMI** normal by sex and age group, calibrated (`scripts/calibration_bmi/calibrate_bmi.py`) to reproduce obesity by age and sex and the % of BMI ≥ 25 by sex of ESdE 2023. Result: standard deviation 3.65 (men) and 5.02 (women); means from 24.7 (18–24 years) to 27.1 (55–64 years) in men and from 22.4 to 26.2 in women. Weight = BMI × height².
4. **Smoking** (by sex), **diabetes** (Di@bet.es, by age and sex), **high cholesterol** (ENRICA, by age and sex) and **sedentary lifestyle** (38.4 %), drawn independently.

**Check** (50,000 profiles): 50.9 % women; obesity by age and sex equal to ESdE (e.g., men aged 55–64: 20.6 % versus 21.1 %); BMI ≥ 25: men 64.5 %, women 50.2 % (somewhat more than in ESdE because young adults, with less overweight, are excluded); diabetes 18.8 % in adults aged 30–79 (23 % men, 15 % women); smoking 19.9 % and 13.1 %.

**Limitations:**
- The risk factors are drawn independently. In reality they are related: for example, in Di@bet.es, obesity is 50–60 % among diabetic people versus 23 % among those with normal glucose. Pending improvement: draw diabetes according to BMI.
- Smoking and sedentary lifestyle without variation by age (data by age pending).
- The weight and height of ESdE are self-reported.
- Cholesterol and sedentary lifestyle do not change the physiology of the model; they are kept in the profile to relate them later to the probability of disease.

### 8.11 v6 generator (`scripts/generate_cohorts_v6.py`, 4/11/2026)

Same method as v5 (12 cohorts, N = 200, quotas by grade, stability and plausibility filters) with the profile of sections 8.5–8.10:
- Each patient: parameters of the disease as in v5 → `perfil.sortear_perfil()` → age and smoking (R_sys, E_es_ao) → diabetes (lambda_lvf × 1.06, +264 mL) → HR by sex and age → size s (21 parameters ÷ s, 7 × s, including 4 of the baroreflex; stressed volume 1860·s). Haemorrhages: loss = % × 5300 × s mL.
- **Criteria with the cardiac index** (CI = CO / body surface area), because with size the output is no longer comparable between patients: healthy CI 2.0–4.5 L/min/m² (previously CO 4–8 L/min); cardiogenic shock CI < 2.2 (previously CO < 4); right HF and distributive shock with the median CI of the healthy subjects (`IC_mediana_sanos`, previously `GC_mediana_sanos`). 2.0 and not 2.5 is used as the lower limit for healthy subjects because in the model output scales with blood volume (Nadler) and small people have a CI ≈ 13 % lower (woman of 1.62 m and 58 kg: 2.6 versus 3.0); with 2.5 mainly women would be excluded.
- The parameter columns store the **final** values (with profile and size). New columns: edad, sexo, altura_m, peso_kg, fumador, diabetes, colesterol_alto, sedentario, IMC, categoria_IMC, superficie_m2, factor_tamano, IC_Lmin_m2.
- Prior check: full run with a simulated OpenCOR (constant names and program flow) and emulation with the JavaScript model (acceptance of healthy subjects ≈ 60 %, with ≈ 50 % women; mean age of the accepted healthy subjects ≈ 48 years versus 53 in the population, because older people more often have SBP ≥ 140).
- ~~Limitation: the profile is drawn independently of the disease~~ → solved in section 8.12 (12/11/2026).
- ~~Pending: adapt the comorbidities generator and the database merging to v6~~ → `generate_comorbidities_v6.py` and `merge_database_v6.py` (section 8.12).

### 8.12 Age and sex according to the disease, dispersion of height and diabetes linked to BMI (12/11/2026)

Three corrections of the profile (`scripts/patient_profile.py`, `sortear_perfil(rng, cohorte)`), applied in `generate_cohorts_v6.py`, `generate_comorbidities_v6.py` and the web simulator.

**1. Age and sex according to the cohort.**
- *Healthy* and *hypertension*: INE 2025 population (30–79 years) × (1 − HTN prevalence) or × HTN prevalence, by age and sex (Menéndez et al. 2016, Di@bet.es). HTN prevalence (%):

| Age | 18–30 | 31–45 | 46–60 | 61–75 | > 75 |
|---|---|---|---|---|---|
| Men | 16.7 | 27.4 | 54.6 | 77.5 | 87.0 |
| Women | 3.3 | 10.0 | 37.3 | 73.7 | 90.0 |

- Other cohorts: normal age (mean ± SD of the registry) truncated to 30–79 years and fraction of women of the registry:

| Cohort | Age (mean ± SD) | Women | Source |
|---|---|---|---|
| HF with reduced EF | 64.0 ± 12.6 | 21.6 % | Chioncel et al. 2017 (ESC-HF-LT, chronic HF) |
| HF with preserved EF | 68.6 ± 13.7 | 47.9 % | Chioncel et al. 2017 |
| Right HF | 64.8 ± 13.3 | 28.2 % | Chioncel et al. 2017, overall chronic HF (weighted mean of HFrEF 60 %, HFmrEF 24 %, HFpEF 16 %; checked in table 1: n = 5460 / 2212 / 1462). There is no specific registry of right HF: approximation |
| Pulmonary hypertension | 44 ± 16.3 | 69 % | Quezada Loaiza et al. 2017 (Madrid referral centre, n = 379): median 44 (IQR 34–56); SD = IQR / 1.35 |
| Aortic stenosis | 74.0 ± 9.7 | 48.3 % | González Saldivar et al. 2019 (Spanish IDEAS registry, severe AS with indication for intervention, n = 300) |
| Mitral stenosis | 57 ± 12 | 81 % | Iung et al. 2003 (Euro Heart Survey; data from Table 2 of Tornos 2006) |
| Cardiogenic shock | 67 ± 12 | 26 % | Harjola et al. 2015 (CardShock, n = 219) |
| Distributive shock | 63 ± 14.4 | 33.5 % | Azkárate et al. 2012 (severe sepsis / septic shock, Gipuzkoa, n = 511) |
| Compensated haemorrhage and haemorrhagic shock | 47.1 ± 19.0 | 21 % | Chico-Fernández et al. 2016 (RETRAUCI, severe trauma in the ICU, n = 2242) |
| Comorbidities | as their heart disease | | HTN + HFpEF → HFpEF; HTN + aortic stenosis → aortic stenosis; HTN + HFrEF and biventricular HF → HFrEF |

**2. Dispersion of height.** SD 6.42 cm (men) and 5.96 cm (women): Spanish cross-sectional growth study 2008, adults aged 18–24 (Carrascosa et al. 2008; means 177.3 and 164.0 cm). It replaces the provisional values 7.0 and 6.5 cm.

**3. Diabetes linked to BMI.** Odds ratio of diabetes adjusted for age and sex versus BMI < 25: overweight 1.9; obesity 4.6 (Rojo-Martínez et al. 2020, Di@bet.es cohort, incident diabetes). In each age and sex group the base odds that keep the Di@bet.es prevalence (section 8.9) with the BMI distribution of the group are computed; this way the total prevalence does not change and only *who* is diabetic changes.

**Check** (`python scripts/patient_profile.py`; 20,000 profiles per cohort, before the clinical criteria):

| Cohort | Mean age of the registry | Mean age drawn | % women (registry / drawn) | % diabetes |
|---|---|---|---|---|
| General population | – | 53.5 | 50.6 | 19.1 |
| Healthy | – | 47.9 | 56.5 | 12.7 |
| Hypertension | – | 59.8 | 44.4 | 26.5 |
| HFrEF | 64.0 | 61.7 | 22 / 21.8 | 29.8 |
| HFpEF | 68.6 | 63.9 | 48 / 47.2 | 29.1 |
| Right HF | 64.8 | 61.8 | 28 / 28.7 | 29.3 |
| Pulmonary hypertension | 44.0 | 48.9 | 69 / 68.9 | 13.0 |
| Aortic stenosis | 74.0 | 69.6 | 48 / 48.6 | 33.9 |
| Mitral stenosis | 57.0 | 56.6 | 81 / 80.5 | 19.3 |
| Cardiogenic shock | 67.0 | 63.9 | 26 / 26.2 | 31.7 |
| Distributive shock | 63.0 | 60.2 | 34 / 33.3 | 26.6 |
| Haemorrhages | 47.1 | 51.5 | 21 / 20.9 | ≈ 20 |

- The prevalence of diabetes by age and sex reproduces that of Di@bet.es (50,000 profiles); diabetes according to BMI: 10.6 % (< 25), 20.7 % (25–30), 37.2 % (≥ 30).
- The drawn means differ from those of the registry because of the truncation to 30–79 years (the model has no population aged ≥ 80 or < 30).

**Limitations**
- Range 30–79 years: aortic stenosis (many patients ≥ 80) ends up younger than in reality (69.6 versus 74); trauma and pulmonary hypertension, somewhat older (no one < 30).
- The diabetes OR comes from *incident* diabetes (cohort) and is applied to *prevalence*; the OR of overweight is not significant (95 % CI 0.9–3.9). Acceptable approximation, pending a Spanish cross-sectional source.
- Right HF without its own registry; compensated haemorrhage with trauma data (gastrointestinal bleeding would involve older patients); mitral stenosis with European data from 2001.
- Smoking, cholesterol and sedentary lifestyle still depend only on age and sex (not on the disease). Diabetes rises in the cardiac cohorts only because they are older.
- The clinical criteria filter after the draw, so the age and sex of the *accepted* patients may change (for example, older healthy people more often have SBP ≥ 140): check it when regenerating v6.

**References**
- Menéndez E, Delgado E, Fernández-Vega F, et al. Prevalencia, diagnóstico, tratamiento y control de la hipertensión arterial en España. Resultados del estudio Di@bet.es. Rev Esp Cardiol. 2016;69(6):572–578.
- Chioncel O, Lainscak M, Seferovic PM, et al. Epidemiology and one-year outcomes in patients with chronic heart failure and preserved, mid-range and reduced ejection fraction: an analysis of the ESC Heart Failure Long-Term Registry. Eur J Heart Fail. 2017;19(12):1574–1585.
- Quezada Loaiza CA, Velázquez Martín MT, Jiménez López-Guarch C, et al. La evolución de la hipertensión arterial pulmonar a lo largo de 30 años: experiencia de un centro de referencia. Rev Esp Cardiol. 2017;70(11):915–923 (Hospital 12 de Octubre, Madrid; in English: *Trends in pulmonary hypertension over a period of 30 years: experience from a single referral centre*, doi:10.1016/j.rec.2016.12.044).
- González Saldivar H, Vicent Alaminos L, Rodríguez-Pascual C, et al. Prognosis of patients with severe aortic stenosis after the decision to perform an intervention. Rev Esp Cardiol (Engl Ed). 2019;72(5):392–397 (IDEAS registry).
- Iung B, Baron G, Butchart EG, et al. A prospective survey of patients with valvular heart disease in Europe: The Euro Heart Survey on Valvular Heart Disease. Eur Heart J. 2003;24(13):1231–1243. Data taken from: Tornos P. Valvular disease in women. Rev Esp Cardiol. 2006;59(8):831–836 (Table 2).
- Harjola VP, Lassus J, Sionis A, et al. Clinical picture and risk prediction of short-term mortality in cardiogenic shock. Eur J Heart Fail. 2015;17(5):501–509 (CardShock).
- Azkárate I, Sebastián R, Cabarcos E, Choperena G, Pascal M, Salas E. A prospective, observational severe sepsis/septic shock registry in a tertiary hospital in the province of Guipuzcoa (Spain). Med Intensiva. 2012;36(4):250–256.
- Chico-Fernández M, Llompart-Pou JA, Guerrero-López F, et al. Epidemiología del trauma grave en España. REgistro de TRauma en UCI (RETRAUCI). Fase piloto. Med Intensiva. 2016;40(6):327–347.
- Carrascosa Lezcano A, Fernández García JM, Fernández Ramos C, et al. Estudio transversal español de crecimiento 2008. Parte II: valores de talla, peso e índice de masa corporal desde el nacimiento a la talla adulta. An Pediatr (Barc). 2008;68(6):552–569.
- Rojo-Martínez G, Valdés S, Soriguer F, et al. Incidence of diabetes mellitus in Spain as results of the nation-wide cohort di@bet.es study. Sci Rep. 2020;10:2765. doi:10.1038/s41598-020-59643-7.

### 8.13 Cardiac index threshold by sex (18/11/2026)

**Problem.** In the model, the cardiac index (CI) of healthy women is 13 % lower than that of healthy men (mean 2.49 versus 2.86 L/min/m² in the v6 healthy cohort), because output scales with Nadler's blood volume, proportionally smaller in women, whereas body surface area does not depend on sex. With a single relative threshold (median of the healthy subjects, 2.62 L/min/m²), 70 % of healthy women were already below it, versus 20 % of men, and this changed the proportion of women in the cohorts defined with the CI.

**Change (option B, decided on 16/11/2026).** The relative criteria compare with the median of the healthy subjects **of the same sex**: 2.84 L/min/m² in men and 2.48 in women (`IC_mediana_sanos_H` and `IC_mediana_sanos_M` in `data/cohorts_v6_realistic_thresholds.csv`). It affects right HF (CI < median), distributive shock (CI ≥ median) and biventricular HF (comorbidity). Those three cohorts were regenerated with `REGENERAR`; the rest of the database does not change. It is also applied in the web simulator.

**Result (percentage of women):**

| Cohort | Before | After | Reference |
|---|---|---|---|
| Right HF | 34.5 % | 28.5 % | 28.2 % (chronic HF, Chioncel 2017) |
| Distributive shock | 24.5 % | 32.5 % | 33.5 % (Azkárate 2012) |
| Biventricular HF | 27.0 % | 26.5 % | 21.6 % (HFrEF, Chioncel 2017) |

**Limitations.**
- The effect on the criteria is corrected, not the cause: the CI of healthy women is still lower in the model. Correcting the scaling (for example, adjusting the size factor by sex) is left as future work.
- The absolute thresholds of the guidelines do not change with sex (healthy: CI 2.0–4.5; cardiogenic shock: CI < 2.2), as in clinical practice.
- Biventricular HF barely changes: its proportion of women also depends on the other criteria (EF ≤ 40 %, high CVP).

### 8.14 Measurement noise of the AI with sources (18/11/2026)

Standard deviation (SD) of the error of a measurement, used in `notebooks/09_ai_diagnosis_v6.ipynb`. It replaces the values assumed in v4.

| Measurement | SD used | Before (assumed) | Source and reasoning |
|---|---|---|---|
| SBP, DBP | 5 mmHg | 5 | AAMI/ESH/ISO 81060-2:2018 standard (Stergiou et al. 2018): a validated blood pressure monitor can have a mean error ≤ 5 mmHg with SD ≤ 8 mmHg |
| MAP | 4 mmHg | 4 | Computed from SBP and DBP |
| HR | 2 bpm | 2 | Assumption (the error of the monitor is smaller than the natural variation) |
| LV volumes (EDV, ESV, SV) | 10 % | 10 % | Consistent with the variability of 2D echo (Thavendiranathan et al. 2013) |
| EF | 4 points | 4 | Thavendiranathan et al. 2013: between two 2D echoes, EF changes of more than 10 points may be due to variability alone (10 / (1.96·√2) ≈ 3.6) |
| Cardiac output and index | 15 % | 15 % | Critchley and Critchley 1999: accepted error ±30 % (≈ 1.96 SD); thermodilution has a precision of ±20 % (Cecconi et al. 2009) |
| Aortic and mitral gradients (Doppler) | 8 % | 15 % | Moura et al. 2011: variation of the mean gradient 7.9–8.5 % (150 patients with aortic stenosis, expert observers) |
| Systolic PAP (echo) | **20 mmHg** | 4 | Fisher et al. 2009: echo versus right heart catheterisation, bias −0.6 mmHg and limits of agreement from +38.8 to −40.0 mmHg; 48 % of the estimates deviated by more than 10 mmHg |
| Left atrial pressure (wedge) | **3 mmHg** | 0.5 | Ryan et al. 2012: end-expiratory wedge pressure versus LV end-diastolic pressure, limits of agreement ±6 mmHg |
| CVP, diastolic and mean PAP (catheterisation) | **2 mmHg** | 0.5–1 | Physical reasoning: an error of ±3 cm in the height of the transducer is equivalent to ±2 mmHg (1 cmH₂O = 0.74 mmHg) |

- The important change is that of the **systolic PAP estimated by echo**: it is much less precise than we had assumed. With the real error, the echo hardly recognises pulmonary hypertension (F1 0.08), as in clinical practice, where the echo is only for screening and the diagnosis requires right heart catheterisation.
- The catheterisation pressures also have more error than assumed (2–3 mmHg instead of 0.5).

**References:**
- Stergiou GS, Alpert B, Mieke S, et al. A universal standard for the validation of blood pressure measuring devices: Association for the Advancement of Medical Instrumentation/European Society of Hypertension/International Organization for Standardization (AAMI/ESH/ISO) Collaboration Statement. Hypertension. 2018;71(3):368–374.
- Thavendiranathan P, Grant AD, Negishi T, Plana JC, Popović ZB, Marwick TH. Reproducibility of echocardiographic techniques for sequential assessment of left ventricular ejection fraction and volumes. J Am Coll Cardiol. 2013;61(1):77–84. doi:10.1016/j.jacc.2012.09.035.
- Critchley LA, Critchley JA. A meta-analysis of studies using bias and precision statistics to compare cardiac output measurement techniques. J Clin Monit Comput. 1999;15:85–91. doi:10.1023/A:1009982611386.
- Cecconi M, Rhodes A, Poloniecki J, Della Rocca G, Grounds RM. Bench-to-bedside review: the importance of the precision of the reference technique in method comparison studies. Crit Care. 2009;13(1):201. doi:10.1186/cc7129.
- Moura LM, Ramos SF, Pinto FJ, Barros IM, Rocha-Gonçalves F. Analysis of variability and reproducibility of echocardiography measurements in valvular aortic valve stenosis. Rev Port Cardiol. 2011;30(1):25–33.
- Fisher MR, Forfia PR, Chamera E, et al. Accuracy of Doppler echocardiography in the hemodynamic assessment of pulmonary hypertension. Am J Respir Crit Care Med. 2009;179(7):615–621. doi:10.1164/rccm.200811-1691OC.
- Ryan JJ, Rich JD, Thiruvoipati T, Swamy R, Kim GH, Rich S. Current practice for determining pulmonary capillary wedge pressure predisposes to serious errors in the classification of patients with pulmonary hypertension. Am Heart J. 2012;163(4):589–594. doi:10.1016/j.ahj.2012.01.024.

### 8.15 Why pulmonary pressures rose from v4 to v6 (18/11/2026)

The change happened in the move from v4 to v5, not because of the v6 profile (medians, mmHg):

| Cohort | Mean PAP v4 → v5 → v6 | Left atrium v4 → v5 → v6 |
|---|---|---|
| Healthy | 15.2 → 16.4 → 16.8 | 1.9 → 9.4 → 10.1 |
| HF with reduced EF | 17.5 → 24.4 → 26.2 | 7.4 → 19.5 → 21.5 |
| HF with preserved EF | 20.3 → 28.6 → 30.0 | 9.9 → 23.6 → 25.4 |
| Mitral stenosis | 18.9 → 22.5 → 23.4 | 6.9 → 15.6 → 16.7 |
| Pulmonary hypertension | 33.6 → 25.7 → 26.1 | 0.8 → 7.2 → 7.6 |

Two changes of v5 (section 7) explain it:
1. **More stressed volume** (≈ 1490 → 1860 mL) to have normal filling pressures: the left atrial pressure of the healthy subjects went from 1.9 to 9.4 mmHg (normal 6–12). In left heart diseases, the atrial pressure rises to 20–25 mmHg and is transmitted backwards to the pulmonary artery: pulmonary hypertension due to left heart disease appears, which is the most frequent form in clinical practice.
2. **Pulmonary resistance halved** (0.158 → 0.079 mmHg·s/mL, 1.3 Wood units, the normal value of the ESC/ERS guidelines): the pulmonary hypertension cohort (R_pul × 2–4) now has a lower mean PAP (26 versus 34 mmHg).

The v6 profile only adds 1–2 mmHg (older patients). Consequence: in v6 pulmonary hypertension is mild (mean PAP ≈ 26 mmHg, resistance 2.6–5.2 WU), much less severe than in the registries of pulmonary arterial hypertension (see the validation, section 8.16).

### 8.16 External validation: v6 cohorts versus real patients (18/11/2026)

Notebook `notebooks/10_external_validation_v6.ipynb`; it generates the full table (`validation_v6_table.csv`) and the figure (`validation_v6.png`, copied into `docs/figures/`). The median of each cohort of the realistic database is compared with values published in real patients with the same disease. **Plausibility criterion:** the model median falls within the published mean ± 1 SD or the normal range (±15 % if the source gives no dispersion). It is not a statistical test: each study measures at a different time (on arrival, on treatment) and with different techniques (echo, catheter). Age and sex are not validated because they are inputs of the draw (8.12).

**Result: 42 of 62 comparisons within range** (13 cohorts, 15 sources). *This section is the validation of 18/11, before the fixes; that of the database regenerated on 25/11 is in 8.19 (also 42 of 62, with other differences).*

![External validation of the v6 cohorts](figures/validation_v6.png)

| Cohort | Matches | Notable differences (model versus real) | Sources |
|---|---|---|---|
| Healthy | EDV, EF, mean PAP, wedge pressure, CVP and CI within normal values | Mean PAP somewhat high (17 versus 14 mmHg); CI at the lower limit (2.6; normal 2.5–4) | Lang 2015, Kovacs 2009, ESC/ERS guideline 2022 |
| HTN | — | EF 50–51 %, just below the normal limit (52–54 %) | Lang 2015 |
| HF with reduced EF | SBP, HR and EF of the registry; wedge pressure and CI of advanced HF | CVP 4 versus 14 mmHg (within range only because of the large dispersion of ESCAPE) | Chioncel 2017, ESCAPE 2005 |
| HF with preserved EF | HR, EF, mean PAP | SBP 105 versus 131 mmHg; CI 1.8 versus 2.6; CVP 5 versus 12; wedge pressure 25 versus 20 | Chioncel 2017, Gorter 2018 |
| HTN + HFpEF | SBP, HR, EF, mean PAP, CI | CVP 5 versus 12; wedge pressure 26 versus 20 | Chioncel 2017, Gorter 2018 |
| Pulmonary hypertension | CI, CVP, wedge pressure | Mean PAP 26 versus 55 mmHg: mild form (8.15) | Humbert 2006 |
| Aortic stenosis | Gradient of the severe form (54 versus 53 mmHg), EF of the moderate form, age and sex | Gradient of the moderate form 31 versus 20 (the registry defines moderate by area and not by gradient); EF of the severe form 53 versus 63 % | De Azevedo 2023, IDEAS 2019 |
| Mitral stenosis | Systolic PAP, HR | Gradient 10 versus 16 mmHg (the patients of the study were scheduled for valvuloplasty: more severe) | Kiavar 2018 |
| Cardiogenic shock | SBP, MAP, HR and EF on arrival; systolic PAP | CI 1.2 versus 2.1 (the SHOCK registry measures already on inotropes or balloon pump); CVP 3 versus 14 mmHg; HR 75 versus 90 bpm | CardShock 2015, SHOCK 2004 |
| Distributive shock | CI (3.1 versus 3.2) and MAP (56 versus 54 mmHg) before noradrenaline | HR 77 versus 105 bpm | Hamzaoui 2010, Dumas 2019 |
| Haemorrhage and haemorrhagic shock | Blood pressure falls and HR rises with the loss | HR 83 and 93 bpm, below the classic ATLS table (100–120 and 120–140) | ATLS (section 7), Mutschler 2013 |
| Biventricular HF | SBP, HR, CVP, CI | Wedge pressure 15 versus 25 mmHg; EF 29 versus 19 % | ESCAPE 2005 |

**Recurring differences** (to decide with Rocío whether to correct them):
1. **Low CVP in left heart failure and cardiogenic shock** (3–5 versus 12–14 mmHg). In the model the disease only affects the left heart and the extra volume is small; in real patients the kidney retains salt and water and the right ventricle also suffers. Possible fix: more volume in these cohorts (`volumen_extra_patologia_mL`).
2. **No tachycardia in cardiogenic and septic shock** (75–77 versus 90–105 bpm). The baroreflex does raise HR in haemorrhage (from 75 to 93 bpm in shock), less than in the ATLS table, but this matches real trauma patients: Mutschler 2013 found, in more than 36,000 patients, much less tachycardia than the ATLS predicts. In clinical practice, the tachycardia of the other shocks is also due to fever, inflammation and catecholamines, which the model lacks. Possible fix: raise the baseline HR in those two cohorts.
3. **Somewhat low EF with pressure overload** (HTN and severe aortic stenosis: 50–53 % versus 60–64 %). The model has no ventricular hypertrophy, which in reality compensates the afterload and maintains EF.
4. **HFpEF alone has low blood pressure and output.** The HTN + HFpEF cohort is closer to real HFpEF, which is almost always hypertensive.
5. **Mild pulmonary hypertension** (section 8.15).

**Limits of the comparison:** ESCAPE is hospitalised advanced HF (not stable chronic HF); the SHOCK registry measures with support; Dumas 2019 mixes sepsis and septic shock; Kiavar 2018 is a single centre and gives two different values of systolic PAP (44.3 and 48.9 mmHg; 44.3 is used). For HFpEF with catheter, the three subgroups of Gorter 2018 (n = 21 + 95 + 45) are pooled with combined mean and SD.

**New references** (Lang 2015, Chioncel 2017, González Saldivar 2019 and Harjola 2015 are in sections 8.4 and 8.12; the ESC/ERS 2022 guideline and the ATLS, in sections 4 and 7):
- Kovacs G, Berghold A, Scheidl S, Olschewski H. Pulmonary arterial pressure during rest and exercise in healthy subjects: a systematic review. Eur Respir J. 2009;34(4):888–894.
- ESCAPE Investigators and ESCAPE Study Coordinators. Evaluation study of congestive heart failure and pulmonary artery catheterization effectiveness: the ESCAPE trial. JAMA. 2005;294(13):1625–1633.
- Gorter TM, Obokata M, Reddy YNV, Melenovsky V, Borlaug BA. Exercise unmasks distinct pathophysiologic features in heart failure with preserved ejection fraction and pulmonary vascular disease. Eur Heart J. 2018;39(30):2825–2835.
- Humbert M, Sitbon O, Chaouat A, et al. Pulmonary arterial hypertension in France: results from a national registry. Am J Respir Crit Care Med. 2006;173(9):1023–1030. doi:10.1164/rccm.200510-1668OC
- De Azevedo D, Tribouilloy C, Maréchaux S, et al. Prognostic implications of discordant low-gradient severe aortic stenosis: comprehensive analysis of a large multicenter registry. JACC Adv. 2023;2(2):100254.
- Kiavar M, Alizadehasl A, Sadeghpour A, et al. Clinical hemodynamic and echocardiography data analysis for patients with mitral stenosis before and after PTMC procedure at Rajaie Cardiovascular Center between 2015 and 2016. Multidiscip Cardio Annal. 2018;9(2):e83682. doi:10.5812/mca.83682
- Fincke R, Hochman JS, Lowe AM, et al. Cardiac power is the strongest hemodynamic correlate of mortality in cardiogenic shock: a report from the SHOCK trial registry. J Am Coll Cardiol. 2004;44(2):340–348.
- Hamzaoui O, Georger JF, Monnet X, et al. Early administration of norepinephrine increases cardiac preload and cardiac output in septic patients with life-threatening hypotension. Crit Care. 2010;14(4):R142. doi:10.1186/cc9207
- Dumas G, et al. Mottling score is a strong predictor of 14-day mortality in septic patients whatever vasopressor doses and other tissue perfusion parameters. Crit Care. 2019;23:211. doi:10.1186/s13054-019-2496-4 (11 authors: Dumas G, Lavillegrand JR, Joffre J, Bigé N, de-Moura EB, Baudel JL, Chevret S, Guidet B, Maury E, Amorim F, Ait-Oufella H).
- Mutschler M, Nienaber U, Brockamp T, et al. A critical reappraisal of the ATLS classification of hypovolaemic shock: does it really reflect clinical reality? Resuscitation. 2013;84(3):309–313 (PMID 22835498).

### 8.17 Fixes from the validation (18/11/2026)

Test in Python with the same 40 patients of each cohort (`baroreflex/exp9/`, full tables in its `README.md`). **Applied** in `generate_cohorts_v6.py`, `generate_comorbidities_v6.py` and the web simulator; **regenerated in OpenCOR on 25/11/2026** (results in 8.19).

| Difference | Proposed fix | Model before → after | Real patients |
|---|---|---|---|
| Low CVP in left HF and cardiogenic shock | Right ventricle affected in 1 out of 3 patients (E_es_rvf × 0.5–0.7), as in clinical practice, and +600 mL of fluid retention in HF (not in shock, which is acute) | CVP 3.5–4.5 → 7–9 mmHg (10–12 in those with the RV affected); wedge pressure 23–30 | CVP 12–14, wedge pressure 20–25 |
| No tachycardia in cardiogenic shock | Baroreflex active, as in the haemorrhages (the shock is acute), and RV affected in 1 out of 3; no extra volume | HR 75 → 92 bpm; SBP 66 → 71 mmHg | HR 90, SBP 78 (CardShock) |
| No tachycardia in distributive shock | Baseline HR +25 bpm (fever and inflammation) and 20 % stronger vasodilation | HR 74 → 99 bpm; MAP 54 → 56; CI 3.0 → 3.8 | HR 105, MAP 54, CI 3.2 |

- With more volume alone CVP barely rises and the wedge pressure shoots up (> 30 mmHg); the right ventricle needs to be involved. With RV × 0.6 in all patients CVP reaches 10–12 mmHg, but that exaggerates how many patients have the RV affected.
- **How many patients have the RV affected:** in HFpEF, 18–28 % depending on the measure (meta-analysis of Gorter 2016: FAC 18 %, TAPSE 28 %, S' 21 %) and 33 % in a cohort with catheterisation (Melenovsky 2014); in chronic HF with EF < 50 %, 37 % (TAPSE < 17 mm, n = 1590; Gentile 2025); in cardiogenic shock due to infarction, 37–38 % (SHOCK trial and registry; Lala 2018). In HF with reduced EF the mean TAPSE is already below normal (14.7 mm versus 21 in controls; Bosch 2017). That is why the proposal affects the RV in a third of the patients (`exp_mixed.py`): 90–98 % still meet the criterion.
- Even so, CVP stays below that of real patients; the rest of the difference would be documented as a limitation.
- Consequence for the AI: with a high CVP, left HF will look more like biventricular HF, as in clinical practice.

**Check of the final configuration** (same patients, `exp_final.py` and `exp_shock_novol.py`; medians):

| Cohort | CVP (mmHg) | Wedge pressure (mmHg) | HR (bpm) | Still meet the criterion |
|---|---|---|---|---|
| HF with reduced EF | 4.5 → 8.2 | 21.5 → 23.9 | 77 | 98 % |
| HF with preserved EF | 4.5 → 8.0 | 27.2 → 27.9 | 75 | 88 % |
| HTN + HFpEF | 5.3 → 9.2 | 26 → 30 | 79 | 85 % |
| HTN + HFrEF | 3.4 → 6.2 | 26 → 29 | 77 | 95 % |
| Cardiogenic shock | 3.5 → 4.0 (7.6 with the RV affected) | 27.5 → 29.2 | 75 → 92 | 88 % |
| Distributive shock | 7.0 → 7.5 | – | 74 → 99 | 98 % |

- Cardiogenic shock without extra volume: it is acute (there is no time to retain fluid) and with +600 mL the wedge pressure rose to 34 mmHg and only 63 % met the criterion. Its CVP is still low: it remains a limitation.
- With left HF, 60–70 % of the patients now have a CVP above the p95 of the healthy subjects: the AI will confuse left HF with biventricular HF more often, as in clinical practice.

**Steps to regenerate** (close and reopen OpenCOR before each step, with `caffeinate -d`):
1. OpenCOR console: `%run ".../scripts/generate_cohorts_v6.py"`. `REGENERAR` already contains the four cohorts; the rest of the database is kept.
2. OpenCOR console: `%run ".../scripts/generate_comorbidities_v6.py"` (`REGENERAR`: HTN + HFpEF and HTN + HFrEF).
3. Terminal: `python scripts/rebuild_balanced_v6.py` (copies the new cohorts into the balanced version, without OpenCOR).
4. Terminal: `python scripts/merge_database_v6.py`.
5. Run the AI (notebook 09) and the validation (notebook 10) again, and set `REGENERAR = []` in both generators.

If something goes wrong, the previous database is in git (`git checkout -- data/`).

**References:**
- Gorter TM, Hoendermis ES, van Veldhuisen DJ, et al. Right ventricular dysfunction in heart failure with preserved ejection fraction: a systematic review and meta-analysis. Eur J Heart Fail. 2016;18(12):1472–1487. doi:10.1002/ejhf.630 (volume and pages checked on 5/12/2026). The prevalences were taken from the HFA statement (Gorter TM et al., Right heart dysfunction and failure in heart failure with preserved ejection fraction: mechanisms and management, Eur J Heart Fail 2018).
- Melenovsky V, Hwang SJ, Lin G, Redfield MM, Borlaug BA. Right heart dysfunction in heart failure with preserved ejection fraction. Eur Heart J. 2014;35(48):3452–3462. doi:10.1093/eurheartj/ehu193
- Gentile F, Chianca M, Bazan L, et al. Incremental prognostic value of echocardiography measures of right ventricular systolic function in patients with chronic heart failure. J Am Heart Assoc. 2025;14:e038616. doi:10.1161/JAHA.124.038616
- Lala A, Guo Y, Xu J, et al. Right ventricular dysfunction in acute myocardial infarction complicated by cardiogenic shock: a hemodynamic analysis of the SHOCK trial and registry. J Card Fail. 2018;24(3):148–156. doi:10.1016/j.cardfail.2017.10.009
- Bosch L, Lam CSP, Gong L, et al. Right ventricular dysfunction in left-sided heart failure with preserved versus reduced ejection fraction. Eur J Heart Fail. 2017;19(12):1664–1671.

### 8.18 Non-physiological values in the v6 database (18/11/2026)

Review of the realistic v6 database looking for impossible or very rare values in a living patient (not counting those typical of each disease). They appear mainly in the shocks:

| Cohort | Value | Patients (out of 200) | Cause in the model |
|---|---|---|---|
| Haemorrhagic shock | Negative mean CVP (down to −2 mmHg); negative left atrial pressure; mean PAP < 8 mmHg; EDV < 50 mL | 185; 79; 200; 43 | The model's veins do not collapse when they empty: the pressure keeps falling below zero. The shift of fluid from the tissues to the blood and renal retention are also missing |
| Cardiogenic shock | SBP < 60 mmHg; cardiac index < 1.0; EF < 15 % | 69; 49; 18 | Simulated with the baroreflex at rest: no tachycardia or vasoconstriction (improves with the fixes of 8.17: SBP < 60 from 32 % to 15 %) |
| Distributive shock | DBP < 30 mmHg (minimum 16) | 77 | Only resistance falls: the aorta empties very quickly between beats (with the fixes of 8.17, from 40 % to 32 %; median 31 → 33 mmHg, ≈ 40 in clinical practice) |
| Compensated haemorrhage | Mean PAP < 8 mmHg | 23 | Same as haemorrhagic shock, milder |
| HTN + HFrEF | Cardiac index < 1.0; EF < 15 % | 9; 6 | Extremes of the drawn ranges (very weak heart against a very high resistance) |

**Decision (18/11/2026):** haemorrhagic shock cannot be corrected exactly without changing the model (venous collapse), so it is left as it is and explained as a limitation in the final documentation. The generator already accepts CVP and atrial pressure down to −2 mmHg in that cohort (`plausible` in `generate_cohorts_v6.py`).

Figures of the database regenerated on 25/11 in 8.19.

### 8.19 v6 database regenerated with the fixes (25/11/2026)

The cohorts of 8.17 (HF with reduced and preserved EF, cardiogenic and distributive shock) and the comorbidities HTN + HFpEF and HTN + HFrEF were regenerated in OpenCOR, following the steps of 8.17; the rest of the database does not change. Then the external validation (notebook 10) and the AI (notebook 09; `docs/ai_results.md`, section 6.9) were repeated. `REGENERAR` is empty again in both generators.

**Wedge pressure filter in stable HF (decided the same day).** With the 600 mL of fluid added, between 8 and 14 % of the patients of HFpEF, HTN + HFpEF and HTN + HFrEF had a wedge pressure (LAP) above 35 mmHg, typical of decompensated HF with pulmonary oedema and not of the chronic, stable patients represented by these cohorts. Those patients are discarded: `PAI_MAX_IC_ESTABLE = 35` (`plausible` filter of HFrEF, HFpEF, HTN + HFpEF, HTN + HFrEF and biventricular HF, in both generators and in the web simulator). It is not applied to cardiogenic shock, which is acute and in which pulmonary oedema is expected. HFpEF, HTN + HFpEF and HTN + HFrEF were regenerated with the filter; HFrEF and biventricular HF had no patient above 35. In the comorbidities generator, `MAX_INTENTOS` rises from 12 to 20 because severe HTN + HFpEF needs many candidates.

**Patients accepted by the generator** (before the fixes → with the fixes and the filter): HF with reduced EF 52 → 57 %; HF with preserved EF 43 → 34 %; cardiogenic shock 93 → 83 %; distributive shock 42 → 71 %; HTN + HFpEF 9 → 7 %; HTN + HFrEF 24 → 28 %.

*The two shocks were adjusted again on 26/11 (section 8.20); the final figures of the database are there.*

**External validation: 42 of 62 comparisons within range**, as on 18/11, but which ones change. What was meant to be fixed (medians; updated figure in `docs/figures/validation_v6.png`):

| Cohort | Variable | 18/11 → 25/11 | Real patients |
|---|---|---|---|
| HF with reduced EF | CVP (mmHg) | 4.4 → 7.5 | 14 ± 10 |
| HF with preserved EF | CVP (mmHg) | 4.6 → 7.3 | 12 ± 4.4 |
| HTN + HFpEF | CVP (mmHg) | 5.3 → 8.7 (now within range) | 12 ± 4.4 |
| Cardiogenic shock | HR (bpm) | 75 → 95 | 90 ± 28 |
| Cardiogenic shock | SBP (mmHg) | 65 → 73 | 78 ± 14 |
| Cardiogenic shock | CVP (mmHg) | 3.2 → 3.8 | 13.9 |
| Distributive shock | HR (bpm) | 77 → 100 (now within range) | 105 (89–121) |
| Distributive shock | CI (L/min/m²) | 3.1 → 3.7 | 3.2 ± 1 |

- **In:** the CVP of HTN + HFpEF and the HR of distributive shock. **Out, by very little:** the SBP of HFrEF (101 mmHg; the limit is 101.6) and the EF of cardiogenic shock (18 %; the limit is 19).
- **The tachycardia of the shocks now matches** real patients (cardiogenic 95 versus 90 bpm; septic 100 versus 105).
- **The CVP of left HF rises to 6–9 mmHg** (between 36 and 72 % of the patients above the p95 of the healthy subjects, depending on the cohort), but it is still below the 12–14 mmHg of the registries. In cardiogenic shock it barely changes (3.8 mmHg), as foreseen in 8.17: it remains a limitation.
- **Side effects:** the wedge pressure rises in left HF (HFpEF 25 → 28, HTN + HFpEF 26 → 28 mmHg; real 20) and in cardiogenic shock EF falls (22 → 18 %), probably because the baroreflex constricts the vessels to raise blood pressure and such a weak heart empties less against more resistance. The 35 mmHg filter removes the extreme cases, but barely changes the medians.

**Non-physiological values** (updates 8.18; patients out of 200, before the fixes → final database):

| Cohort | Value | Before → now |
|---|---|---|
| Cardiogenic shock | SBP < 60 mmHg | 69 → 28 |
| Cardiogenic shock | Cardiac index < 1.0 | 49 → 36 |
| Cardiogenic shock | EF < 15 % | 18 → 66 |
| Cardiogenic shock | Wedge pressure > 35 mmHg | 6 → 31 |
| HF with preserved EF, HTN + HFpEF, HTN + HFrEF | Wedge pressure > 35 mmHg | 1–3 → 0 (filter) |
| Distributive shock | DBP < 30 mmHg | 77 → 65 (median 32 → 33) |
| HTN + HFrEF | Cardiac index < 1.0; EF < 15 % | 9 and 6 → 12 and 10 |
| Haemorrhagic shock | Negative CVP | 185 (unchanged: it was not regenerated) |

- The extreme hypotension of cardiogenic shock is greatly reduced (from 69 to 28 patients), but a third now have EF below 15 % and one in six a wedge pressure above 35 mmHg (pulmonary oedema, possible in shock).
- **Consequence for the AI:** with blood pressure and pulse alone, cardiogenic and hypovolaemic shock are confused more often (both now have tachycardia); with the echocardiogram they are well separated (`docs/ai_results.md`, 6.9).

### 8.20 Fixes of the shocks (26/11/2026)

After 8.19 three problems remained in the shocks: the negative CVP of haemorrhagic shock; in cardiogenic shock, EF < 15 % in a third of the patients, wedge pressure > 35 mmHg in one in six and a very low CVP; and diastolic pressure < 30 mmHg in a third of distributive shock. Fixes were tested in Python with the same patients of the database (`baroreflex/exp10/`, results in its `README.md`) and the two shocks that could be fixed were regenerated in OpenCOR.

**Cardiogenic shock: LV contractility × 0.22–0.40** (previously × 0.15–0.30). With such a weak LV, the reflex constricted the vessels and the heart hardly emptied. With the new range, EF (24 %), SBP (82 mmHg) and wedge pressure (27 mmHg) fall within the values of CardShock and of the SHOCK registry. CVP only rises from 3.8 to 5.1 mmHg (real 13.9): raising it further would require affecting the RV in almost all patients, and in the SHOCK registry it is affected in 37–38 % (Lala 2018, section 8.17). The RV affected in 1 out of 3 is kept and the low CVP remains a limitation. The cardiac index (1.4 versus 2.1) is still lower than in the SHOCK registry, which measures patients already on inotropes or an intra-aortic balloon pump.

**Distributive shock: systemic resistance × 0.32–0.50** (previously × 0.28–0.48). In real patients diastolic pressure is also low: before noradrenaline, ≤ 40 mmHg in 67 of 105 (64 %), 41–48 in 30 and 49–55 in 8 (Hamzaoui 2010). With the new range, ≤ 40 in 77 % and < 30 in 24 % (previously 33 %). A more compliant aorta (E_es_ao × 0.8) fitted even better, but it was discarded because it goes against the literature: in a model of septic shock arterial compliance falls by half (Carrara 2020).

**Haemorrhagic shock: the model is kept.** Collapsible veins were tested (the pressure of the vena cava and of the pulmonary veins does not fall below zero when they empty; option `s_col` of `baroreflex/baro_ursino.py`). The negative pressure disappears, but the empty vein keeps delivering blood "below empty" and works like a bottomless reservoir: in the graded haemorrhage, losing 30 or 35 % gives exactly the same patient (85/63 mmHg, HR 96). Doing it properly would require modelling the flow limitation of a collapsed vein (Starling resistor) and calibrating and validating the haemorrhage again. The linear model is kept: the CVP of haemorrhagic shock stays between −2 and 0.5 mmHg, that is, in practice a CVP of 0, within the ±2 mmHg measurement error (section 8.14).

**Patients accepted by the generator:** cardiogenic shock 83 → 42 %; distributive shock 71 → 56 %.

**External validation: 44 of 62 comparisons within range** (42 on 18/11 and 25/11). With respect to 18/11, the CVP of HTN + HFpEF, the wedge pressure of cardiogenic shock and the HR of distributive shock come in; the SBP of HFrEF goes out, by very little (101 mmHg; the limit is 101.6). Cardiogenic shock (medians, 18/11 → 26/11; real patients): SBP 65 → 82 (78 ± 14); MAP 52 → 66 (57 ± 11); HR 75 → 83 (90 ± 28); EF 22 → 24 (33 ± 14); wedge pressure 29 → 27 (24); CVP 3.2 → 5.1 (13.9); CI 1.2 → 1.4 (2.1). Distributive shock: HR 77 → 98 (105); MAP 56 → 58 (54 ± 8); CI 3.1 → 3.6 (3.2 ± 1).

**Non-physiological values** (patients out of 200; before the fixes → final database):

| Cohort | Value | Before → now |
|---|---|---|
| Cardiogenic shock | SBP < 60 mmHg | 69 → 3 |
| Cardiogenic shock | Cardiac index < 1.0 | 49 → 6 |
| Cardiogenic shock | EF < 15 % | 18 → 6 |
| Cardiogenic shock | Wedge pressure > 35 mmHg | 6 → 10 (pulmonary oedema, expected in shock) |
| Distributive shock | DBP < 30 mmHg | 77 → 47 |
| HF with preserved EF, HTN + HFpEF, HTN + HFrEF | Wedge pressure > 35 mmHg | 1–3 → 0 (filter, 8.19) |
| HTN + HFrEF | Cardiac index < 1.0; EF < 15 % | 9 and 6 → 12 and 10 |
| Haemorrhagic shock | Negative CVP (−2 to 0 mmHg) | 185 (kept; see above) |

**Consequence for the AI** (`docs/ai_results.md`, 6.10): cardiogenic shock, now less severe, looks more like HFrEF and is recognised somewhat less well with the echo (F1 0.95 → 0.86).

**New reference:**
- Carrara M, Herpain A, Baselli G, Ferrario M. Vascular decoupling in septic shock: the combined role of autonomic nervous system, arterial stiffness, and peripheral vascular tone. Front Physiol. 2020;11:594. doi:10.3389/fphys.2020.00594

### 8.21 Global sensitivity on the Hércules cluster (27/11/2026)

Variance-based global sensitivity analysis (Sobol indices) of the v5 model, to find out which parameters explain the differences between patients (`sensitivity/`, instructions in its `README.md`).

- **Inputs (13):** the parameters that vary between patients in the database, with the same ranges: 11 model parameters × 0.8–1.2, beat duration 0.65–0.95 s and volume 1860 ± 186 mL. Patient of reference size, baroreflex at rest, 60 s.
- **Method:** Saltelli design with a Sobol sequence, N = 4096 → 61,440 simulations with the Python replica (`baroreflex/exp9/replicate.py`; with the nominal values it gives the nominal patient of the dictionary: 119.7/80.9 mmHg, EF 59.6 %, CVP 5.2, LAP 9.7, mean PAP 16.9). First-order (S1, Saltelli 2010) and total (ST, Jansen 1999) indices; 95 % bootstrap CI (median width 0.001, maximum 0.06).
- **Computation:** Hércules cluster (University of Granada), SLURM array of 64 tasks of 960 patients on the atlas partition, at most 16 at a time; about 4 min and 0.5 GB per task, about 20 min in total. No simulation failed.

**Results (ST):** LV diastolic stiffness (λ) is the most influential parameter (EDV 0.77; LAP 0.54; CVP 0.43; SBP 0.34; CO 0.32). Systemic resistance and heart rate determine DBP (0.41 and 0.33) and MAP (0.38 and 0.28); heart rate, cardiac output (0.47). EF depends on LV contractility (0.46), afterload (R_sys 0.28) and heart rate (0.25). The filling and pulmonary pressures also depend on volume (mean PAP 0.21; CVP 0.19) and on RV contractility (mean PAP 0.18; CVP 0.12); pulmonary resistance affects mean PAP (0.11). The valve resistances and the elastances of the aorta and the pulmonary artery barely matter (ST < 0.05) within normal variability. Sum of S1 = 0.99 for all outputs: almost additive effects.

**Interpretation:** responses as expected from physiology (another check of the model); the variability ranges that should be justified first with real data are those of λ, R_sys, heart rate, LV contractility and volume. Documented in the technical report (section 2.6) and in the limitations.

**New references:**
- Sobol' IM. Global sensitivity indices for nonlinear mathematical models and their Monte Carlo estimates. Math Comput Simul. 2001;55(1–3):271–280. doi:10.1016/S0378-4754(00)00270-6
- Saltelli A, Annoni P, Azzini I, Campolongo F, Ratto M, Tarantola S. Variance based sensitivity analysis of model output. Design and estimator for the total sensitivity index. Comput Phys Commun. 2010;181(2):259–270. doi:10.1016/j.cpc.2009.09.018
- Jansen MJW. Analysis of variance designs for model output. Comput Phys Commun. 1999;117(1–2):35–43. doi:10.1016/S0010-4655(98)00154-4
