"""
Patient profile -> body measurements and factors on the parameters of the v5 model.
Sources: docs/references.md, section 8.
"""
import math
import numpy as np

# =============================================================================
# CONSTANTS
# =============================================================================

# Pulse wave velocity in healthy subjects (Reference Values for Arterial Stiffness'
# Collaboration 2010, Table 4, medians), placed at the middle of each age group
EDADES_VOP = [25, 35, 45, 55, 65, 75]
VOP_SANOS = [6.1, 6.4, 6.9, 8.1, 9.7, 10.6]   # m/s
VOP_REFERENCIA = 6.9                          # nominal patient: 40-49 years
EFECTO_TABACO_VOP = 1.10                      # +10 % (Saz-Lara et al. 2021)

# Age factors calibrated with Framingham (Franklin 1997, group 2) and the v5 model
# (scripts/calibration_age/, docs/references.md section 8.5). 45 years = 1
EDADES_CALIBRACION = [30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80]
FACTOR_R_SYS_EDAD = [0.919, 0.947, 0.974, 1, 1.026, 1.052, 1.077, 1.103, 1.129, 1.156, 1.182]
FACTOR_E_ES_AO_EDAD = [0.942, 0.937, 0.956, 1, 1.072, 1.167, 1.293, 1.449, 1.639, 1.865, 2.133]
EFECTO_TABACO_E_ES_AO = EFECTO_TABACO_VOP ** 2      # ≈ 1.21

# Mean resting HR (bpm), NHANES 1999-2008 (Ostchega et al. 2011, Tables 2 and 3)
INICIO_GRUPOS_FC = [20, 40, 60, 80]          # age at which each group starts
FC_NHANES = {"H": [71, 71, 70, 71],
             "M": [76, 73, 73, 73]}
FC_REFERENCIA = 71                           # man aged 40-59

# Body size (option A): parameters that change with s = blood volume / that of the reference
ELASTANCIAS = ["E_es_lvf", "E_es_rvf", "E_es_spt", "E_es_pa", "E_es_pu", "E_es_ao", "E_es_vc"]  # ÷ s
LAMBDAS = ["lambda_lvf", "lambda_rvf", "lambda_spt", "lambda_pcd"]                            # ÷ s
RESISTENCIAS = ["R_mt", "R_av", "R_tc", "R_pv", "R_pul", "R_sys"]                              # ÷ s
INERTANCIAS = ["L_mt", "L_av", "L_tc", "L_pv"]                                                 # ÷ s
VOLUMENES = ["V_0_pcd", "V_d_spt", "V_0_spt"]                                                  # × s
VOLUMENES_REFLEJO = ["Vusv_0", "Vuev_0", "G_Vusv", "G_Vuev"]                                   # × s (Ursino)
VOLUMEN_TENSIONADO_REF = 1860.0                                                                # mL

# Type 2 diabetes (docs/references.md section 8.8): E/e' +2.02 (Zoppini et al. 2018) and
# PCWP = 1.24·E/e' + 1.9 (Nagueh et al. 1997) -> left atrial pressure +2.5 mmHg,
# with MAP unchanged (chronic compensation with volume retention; hypothesis)
DIABETES_FACTOR_LAMBDA_LVF = 1.060
DIABETES_VOLUMEN_EXTRA_ML = 264       # for the reference patient; multiplied by s

# -----------------------------------------------------------------------------
# Population of Spain to draw the profile (docs/references.md section 8.9)
# -----------------------------------------------------------------------------
AÑO_REFERENCIA = 2025

# Population on 1/1/2025 by 5-year groups, from 30 to 79 (INE, table 56942;
# data/spain_population_2025.csv, notebooks/08_spanish_population.ipynb)
INICIO_GRUPOS_EDAD = [30, 35, 40, 45, 50, 55, 60, 65, 70, 75]
POBLACION_30_79 = {"H": [1458512, 1532793, 1770981, 2054811, 1974013, 1811055, 1614179, 1350011, 1065706, 889002],
                   "M": [1415174, 1529349, 1775900, 2032474, 1969968, 1862894, 1714638, 1489076, 1234885, 1118942]}

# Mean height (cm) according to year of birth.
# Men: Spijker et al. 2008 (Spanish National Health Survey): ~166 cm born in 1910 and ~177 cm in 1982 (linear in between)
# Women: Anthropometric study of the female population (Spanish Ministry of Health 2007-2008), age groups
#        converted to year of birth (2007 - central age)
ALTURA_H_AÑOS = [1910, 1982]
ALTURA_H_CM = [166.0, 177.0]
ALTURA_M_AÑOS = [1942, 1952.5, 1962.5, 1972.5, 1980]
ALTURA_M_CM = [154.7, 156.8, 159.5, 161.2, 161.9]
# Standard deviation of adult height: Spanish cross-sectional growth study 2008
# (Carrascosa et al. 2008, 18-24 years): men 177.3 ± 6.42 cm; women 164.0 ± 5.96 cm
ALTURA_DT_CM = {"H": 6.42, "M": 5.96}

# Normal BMI by sex and age, calibrated with ESdE 2023 (obesity by age and sex; BMI >= 25 by sex)
# (scripts/calibration_bmi/calibrate_bmi.py)
IMC_INICIO_GRUPOS = [18, 25, 35, 45, 55, 65, 75, 85]
IMC_MEDIA = {"H": [24.68, 25.36, 25.57, 26.47, 27.05, 26.95, 26.47, 25.54],
             "M": [22.43, 23.65, 24.09, 24.85, 25.37, 26.18, 25.55, 25.1]}
IMC_DT = {"H": 3.65, "M": 5.02}

# Prevalences (fraction)
TABACO_DIARIO = {"H": 0.202, "M": 0.133}         # ESdE 2023, >= 15 years (by age: pending)
DIABETES_INICIO_GRUPOS = [18, 31, 46, 61, 76]     # Di@bet.es (Soriguer 2012), known + unknown
DIABETES_PREVALENCIA = {"H": [0.003, 0.067, 0.238, 0.424, 0.374],
                        "M": [0.006, 0.022, 0.109, 0.298, 0.413]}
COLESTEROL_INICIO_GRUPOS = [18, 30, 45, 65]       # ENRICA (Guallar-Castillón 2012): TC >= 200 mg/dL or treatment
COLESTEROL_PREVALENCIA = {"H": [0.153, 0.469, 0.672, 0.575],
                          "M": [0.227, 0.337, 0.702, 0.776]}
SEDENTARISMO = 0.384                              # García et al. 2024 (year 2020; by sex and age: pending)

# Diabetes related to BMI (docs/references.md section 8.12): odds ratio of diabetes
# adjusted for age and sex, versus BMI < 25 (Rojo-Martínez et al. 2020, Di@bet.es cohort).
# The prevalence by age and sex is still that of Di@bet.es: only who has it changes.
DIABETES_OR_IMC = {"<25": 1.0, "25-30": 1.9, ">=30": 4.6}

# -----------------------------------------------------------------------------
# Age and sex according to the disease (docs/references.md section 8.12)
# -----------------------------------------------------------------------------
# Arterial hypertension in Spain (Menéndez et al. 2016, Di@bet.es): prevalence by age and sex.
# The "hipertension" cohort follows population × prevalence; the "sana" (healthy) one, population × (1 - prevalence).
HTA_INICIO_GRUPOS = [18, 31, 46, 61, 76]
HTA_PREVALENCIA = {"H": [0.167, 0.274, 0.546, 0.775, 0.870],
                   "M": [0.033, 0.100, 0.373, 0.737, 0.900]}

# Other cohorts: (mean age, standard deviation, fraction of women) of the patients of a registry.
# Age is drawn from a normal distribution truncated to 30-79 years (the age range of the model population).
EDAD_SEXO_COHORTE = {
    "ic_fe_reducida":        (64.0, 12.6, 0.216),   # Chioncel et al. 2017, ESC-HF-LT, HFrEF
    "ic_fe_conservada":      (68.6, 13.7, 0.479),   # Chioncel et al. 2017, ESC-HF-LT, HFpEF
    "ic_derecha":            (64.8, 13.3, 0.282),   # Chioncel et al. 2017, overall chronic HF (approximation)
    "hipertension_pulmonar": (44.0, 16.3, 0.690),   # Quezada Loaiza et al. 2017, median 44 (IQR 34-56)
    "estenosis_aortica":     (74.0, 9.7, 0.483),    # González Saldivar et al. 2019, IDEAS registry
    "estenosis_mitral":      (57.0, 12.0, 0.810),   # Iung et al. 2003, Euro Heart Survey
    "shock_cardiogenico":    (67.0, 12.0, 0.260),   # Harjola et al. 2015, CardShock
    "shock_distributivo":    (63.0, 14.4, 0.335),   # Azkárate et al. 2012, severe sepsis / septic shock
    "hemorragia_compensada": (47.1, 19.0, 0.210),   # Chico-Fernández et al. 2016, RETRAUCI
    "shock_hemorragico":     (47.1, 19.0, 0.210),   # Chico-Fernández et al. 2016, RETRAUCI
    # comorbidities (generate_comorbidities_v6.py): the heart disease sets age and sex
    "hta_icfep":             (68.6, 13.7, 0.479),   # like HFpEF (most are hypertensive)
    "hta_estenosis_aortica": (74.0, 9.7, 0.483),    # like aortic stenosis (IDEAS)
    "hta_icfer":             (64.0, 12.6, 0.216),   # like HFrEF
    "ic_biventricular":      (64.0, 12.6, 0.216),   # like HFrEF (left failure with right involvement)
}
EDAD_MINIMA, EDAD_MAXIMA = 30, 80                 # from 30 to 79 years

# Medications calibrated with the v5 model (docs/references.md section 8.7).
# Each factor multiplies the patient's parameter; the HR keys are special.
MEDICAMENTOS = {
    "ninguno": {},
    "IECA/ARA-II": {"R_sys": 0.907, "E_es_ao": 0.910},
    "calcioantagonista": {"R_sys": 0.907, "E_es_ao": 0.910},
    "diuretico": {"R_sys": 0.907, "E_es_ao": 0.910},          # chronic phase (Sica 2004)
    "betabloqueante": {"R_sys": 1.177, "E_es_lvf": 0.847, "E_es_rvf": 0.847,
                       "cambio_fc_lpm": -10},
    "dobutamina": {"E_es_lvf": 1.525, "E_es_rvf": 1.525, "R_sys": 0.561,
                   "factor_fc": 1.174},
}


# =============================================================================
# BODY SIZE
# =============================================================================
def imc(altura_m, peso_kg):
    """Body mass index (WHO 2000)."""
    return peso_kg / altura_m ** 2


def categoria_imc(valor):
    """WHO category according to BMI."""
    if valor < 18.5:
        return "bajo peso"
    elif valor < 25:
        return "normal"
    elif valor < 30:
        return "sobrepeso"
    else:
        return "obesidad"


def superficie_corporal(altura_m, peso_kg):
    """Body surface area in m² (Mosteller 1987)."""
    altura_cm = altura_m * 100
    return math.sqrt(altura_cm * peso_kg / 3600)


def volumen_sangre(altura_m, peso_kg, sexo):
    """Total blood volume in litres (Nadler 1962). sexo: 'H' (man) or 'M' (woman)."""
    if sexo == "H":
        return 0.3669 * altura_m ** 3 + 0.03219 * peso_kg + 0.6041
    else:
        return 0.3561 * altura_m ** 3 + 0.03308 * peso_kg + 0.1833


def factor_tamano(altura_m, peso_kg, sexo):
    """s = patient's blood volume / that of the reference patient (man, 1.75 m, 70 kg)."""
    return volumen_sangre(altura_m, peso_kg, sexo) / volumen_sangre(1.75, 70, "H")


def escalar_por_tamano(parametros, s):
    """Returns a copy of the parameters scaled to the patient's size."""
    nuevos = dict(parametros)          # copy: the original dictionary is not touched
    for nombre in ELASTANCIAS + LAMBDAS + RESISTENCIAS + INERTANCIAS:
        if nombre in nuevos:
            nuevos[nombre] = nuevos[nombre] / s
    for nombre in VOLUMENES + VOLUMENES_REFLEJO:
        if nombre in nuevos:
            nuevos[nombre] = nuevos[nombre] * s
    return nuevos


def volumen_extra_tamano(s):
    """mL to add (or remove) to the stressed volume of 1860 mL."""
    return VOLUMEN_TENSIONADO_REF * (s - 1)


# =============================================================================
# AGE AND SMOKING
# =============================================================================
def vop(edad, fumador=False):
    """Expected pulse wave velocity (m/s) for an age (first version, section 8.1)."""
    v = np.interp(edad, EDADES_VOP, VOP_SANOS)
    if fumador:
        v = v * EFECTO_TABACO_VOP
    return v


def factor_rigidez_aorta(edad, fumador=False):
    """Factor on E_es_ao by age (calibrated with Framingham) and smoking."""
    f = np.interp(edad, EDADES_CALIBRACION, FACTOR_E_ES_AO_EDAD)
    if fumador:
        f = f * EFECTO_TABACO_E_ES_AO
    return f


def factor_resistencia_edad(edad):
    """Factor on R_sys by age (calibrated with Framingham)."""
    return np.interp(edad, EDADES_CALIBRACION, FACTOR_R_SYS_EDAD)


# =============================================================================
# SEX
# =============================================================================
def grupo_edad_fc(edad):
    """Position of the NHANES age group: 0 = 20-39, 1 = 40-59, 2 = 60-79, 3 = 80+."""
    posicion = 0
    for i, inicio in enumerate(INICIO_GRUPOS_FC):
        if edad >= inicio:
            posicion = i
    return posicion


def diferencia_fc(sexo, edad):
    """Beats per minute to add to the patient's drawn HR."""
    return FC_NHANES[sexo][grupo_edad_fc(edad)] - FC_REFERENCIA


# =============================================================================
# ALL TOGETHER
# =============================================================================
def parametros_desde_perfil(edad, sexo, altura_m, peso_kg, fumador=False, diabetes=False, **otros):
    """From the patient profile to the values used by the generator.
    **otros collects profile data that do not change the physiology (colesterol_alto, sedentario)."""
    valor_imc = imc(altura_m, peso_kg)
    s = factor_tamano(altura_m, peso_kg, sexo)
    volumen_extra = volumen_extra_tamano(s)
    factor_lambda = 1.0
    if diabetes:
        factor_lambda = DIABETES_FACTOR_LAMBDA_LVF
        volumen_extra = volumen_extra + DIABETES_VOLUMEN_EXTRA_ML * s
    return {
        "factor_E_es_ao": factor_rigidez_aorta(edad, fumador),
        "factor_R_sys": factor_resistencia_edad(edad),
        "factor_lambda_lvf": factor_lambda,
        "diferencia_fc_lpm": diferencia_fc(sexo, edad),
        "imc": valor_imc,
        "categoria_imc": categoria_imc(valor_imc),
        "superficie_corporal_m2": superficie_corporal(altura_m, peso_kg),
        "volumen_sangre_L": volumen_sangre(altura_m, peso_kg, sexo),
        "factor_tamano": s,
        "volumen_extra_mL": volumen_extra,
    }


# =============================================================================
# MEDICATIONS
# =============================================================================
def aplicar_medicamento(parametros, nombre):
    """Returns a copy of the parameters with the effect of the medication."""
    efecto = MEDICAMENTOS[nombre]
    nuevos = dict(parametros)
    for clave, valor in efecto.items():
        if clave == "cambio_fc_lpm":
            fc = 60 / nuevos["period"] + valor     # current HR + change
            nuevos["period"] = 60 / fc
        elif clave == "factor_fc":
            nuevos["period"] = nuevos["period"] / valor
        else:
            nuevos[clave] = nuevos[clave] * valor
    return nuevos


# =============================================================================
# PROFILE DRAW (population of Spain, sections 8.9 and 8.12)
# =============================================================================
def valor_por_grupo(edad, inicios, valores):
    """Value of the age group to which 'edad' belongs (inicios: age at which each group starts)."""
    posicion = 0
    for i, inicio in enumerate(inicios):
        if edad >= inicio:
            posicion = i
    return valores[posicion]


def altura_media(sexo, edad):
    """Mean height (cm) of a person of that age in 2025, according to their year of birth."""
    nacimiento = AÑO_REFERENCIA - edad
    if sexo == "H":
        return float(np.interp(nacimiento, ALTURA_H_AÑOS, ALTURA_H_CM))
    return float(np.interp(nacimiento, ALTURA_M_AÑOS, ALTURA_M_CM))


def normal_acumulada(x):
    """Probability that a standard normal variable is less than x."""
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def probabilidad_diabetes(edad, sexo, valor_imc):
    """Probability of diabetes according to age, sex and BMI (section 8.12).
    In each age and sex group, the 'base' that makes the mean prevalence equal to that of
    Di@bet.es is found, and BMI raises or lowers it with the odds ratios of DIABETES_OR_IMC."""
    prevalencia = valor_por_grupo(edad, DIABETES_INICIO_GRUPOS, DIABETES_PREVALENCIA[sexo])
    media_imc = valor_por_grupo(edad, IMC_INICIO_GRUPOS, IMC_MEDIA[sexo])
    base = _base_diabetes(prevalencia, media_imc, IMC_DT[sexo])
    if valor_imc < 25:
        odds_ratio = DIABETES_OR_IMC["<25"]
    elif valor_imc < 30:
        odds_ratio = DIABETES_OR_IMC["25-30"]
    else:
        odds_ratio = DIABETES_OR_IMC[">=30"]
    odds = base * odds_ratio
    return odds / (1 + odds)


_cache_base_diabetes = {}


def _base_diabetes(prevalencia, media_imc, dt_imc):
    """Odds of diabetes with BMI < 25 such that the mean prevalence of the group is 'prevalencia'.
    Solved by bisection and cached in memory (there are only a few combinations)."""
    clave = (prevalencia, media_imc, dt_imc)
    if clave not in _cache_base_diabetes:
        p_normal = normal_acumulada((25 - media_imc) / dt_imc)
        p_obesidad = 1 - normal_acumulada((30 - media_imc) / dt_imc)
        p_sobrepeso = 1 - p_normal - p_obesidad
        fracciones = [(p_normal, DIABETES_OR_IMC["<25"]),
                      (p_sobrepeso, DIABETES_OR_IMC["25-30"]),
                      (p_obesidad, DIABETES_OR_IMC[">=30"])]
        bajo, alto = -20.0, 10.0                       # logarithm of the base odds
        for _ in range(100):
            medio = (bajo + alto) / 2
            base = math.exp(medio)
            media = sum(p * base * o / (1 + base * o) for p, o in fracciones)
            if media < prevalencia:
                bajo = medio
            else:
                alto = medio
        _cache_base_diabetes[clave] = math.exp((bajo + alto) / 2)
    return _cache_base_diabetes[clave]


def sortear_sexo_edad(rng, cohorte=None):
    """Sex and age of the patient (section 8.12).
    - cohorte None: Spanish population aged 30 to 79 (INE 2025).
    - "sana" / "hipertension": population × (1 - HTN prevalence) / population × HTN prevalence.
    - the rest: sex with the fraction of women of the registry and age from a normal truncated to 30-79 years."""
    if cohorte in EDAD_SEXO_COHORTE:
        media, dt, mujeres = EDAD_SEXO_COHORTE[cohorte]
        sexo = "M" if rng.random() < mujeres else "H"
        while True:
            edad = rng.normal(media, dt)
            if EDAD_MINIMA <= edad < EDAD_MAXIMA:
                return sexo, float(edad)
    mujeres, hombres = sum(POBLACION_30_79["M"]), sum(POBLACION_30_79["H"])
    while True:
        sexo = "M" if rng.random() < mujeres / (mujeres + hombres) else "H"
        poblacion = np.array(POBLACION_30_79[sexo], dtype=float)
        grupo = rng.choice(len(poblacion), p=poblacion / poblacion.sum())
        edad = INICIO_GRUPOS_EDAD[grupo] + rng.uniform(0, 5)
        if cohorte not in ("sana", "hipertension"):
            return sexo, float(edad)
        # the person is accepted with the probability of having (or not having) HTN at their age
        prevalencia_hta = valor_por_grupo(edad, HTA_INICIO_GRUPOS, HTA_PREVALENCIA[sexo])
        probabilidad = prevalencia_hta if cohorte == "hipertension" else 1 - prevalencia_hta
        if rng.random() < probabilidad:
            return sexo, float(edad)


def sortear_perfil(rng=None, cohorte=None):
    """Draws an adult aged 30 to 79 with the characteristics of the Spanish population.
    With 'cohorte' (name of the generator cohort), age and sex are those of that disease.
    Diabetes depends on age, sex and BMI; the other factors, on age and sex."""
    if rng is None:
        rng = np.random.default_rng()
    sexo, edad = sortear_sexo_edad(rng, cohorte)
    # height and BMI -> weight
    altura_cm = float(np.clip(rng.normal(altura_media(sexo, edad), ALTURA_DT_CM[sexo]), 145, 205))
    media_imc = valor_por_grupo(edad, IMC_INICIO_GRUPOS, IMC_MEDIA[sexo])
    valor_imc = float(np.clip(rng.normal(media_imc, IMC_DT[sexo]), 16, 50))
    peso = valor_imc * (altura_cm / 100) ** 2
    # risk factors
    return {
        "edad": round(edad, 1),
        "sexo": sexo,
        "altura_m": round(altura_cm / 100, 2),
        "peso_kg": round(peso, 1),
        "fumador": bool(rng.random() < TABACO_DIARIO[sexo]),
        "diabetes": bool(rng.random() < probabilidad_diabetes(edad, sexo, valor_imc)),
        "colesterol_alto": bool(rng.random() < valor_por_grupo(edad, COLESTEROL_INICIO_GRUPOS, COLESTEROL_PREVALENCIA[sexo])),
        "sedentario": bool(rng.random() < SEDENTARISMO),
    }


# =============================================================================
# TEST: only runs if you launch this file directly (not when importing it)
# =============================================================================
if __name__ == "__main__":
    for sexo, altura, peso in [("H", 1.75, 70), ("M", 1.62, 60)]:
        v = imc(altura, peso)
        print(sexo, altura, peso,
              "| IMC", round(v, 1), categoria_imc(v),
              "| SC", round(superficie_corporal(altura, peso), 2), "m²",
              "| sangre", round(volumen_sangre(altura, peso, sexo), 2), "L")

    HIPERTENSO = {"R_sys": 1.4708, "E_es_ao": 1.1288, "E_es_lvf": 2.8798,
                  "E_es_rvf": 0.585, "period": 0.75}
    for nombre in MEDICAMENTOS:
        nuevos = aplicar_medicamento(HIPERTENSO, nombre)
        print(nombre, {k: round(v, 4) for k, v in nuevos.items()})

    rng = np.random.default_rng(1)
    for _ in range(3):
        p = sortear_perfil(rng)
        r = parametros_desde_perfil(**p)
        print(p, "| IMC", round(r["imc"], 1), "| s", round(r["factor_tamano"], 2))

    # age and sex of each cohort (2000 profiles per cohort)
    print("\ncohorte                 edad media   % mujeres   % diabetes")
    for cohorte in ["sana", "hipertension"] + list(EDAD_SEXO_COHORTE):
        perfiles = [sortear_perfil(rng, cohorte) for _ in range(2000)]
        edades = np.array([p["edad"] for p in perfiles])
        mujeres = np.mean([p["sexo"] == "M" for p in perfiles])
        diabetes = np.mean([p["diabetes"] for p in perfiles])
        print(f"{cohorte:22s} {edades.mean():8.1f}   {100 * mujeres:8.1f}   {100 * diabetes:8.1f}")
