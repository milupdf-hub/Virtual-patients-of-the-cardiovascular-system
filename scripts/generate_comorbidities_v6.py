"""
generate_comorbidities_v6.py
Generates virtual patients with TWO diseases at once (comorbidities), with the model of
Smith et al. (2004), from the OpenCOR Python console:

    %run "/path/to/project/scripts/generate_comorbidities_v6.py"

Requirement: the realistic v6 cohorts must have been generated first (it uses their relative thresholds,
data/cohorts_v6_realistic_thresholds.csv).

18/11/2026: right HF compares the cardiac index with the median of the healthy subjects OF THE SAME SEX
("IC_mediana_sanos_H" / "_M"; docs/references.md, section 8.13). Biventricular HF is
regenerated with REGENERAR.

18/11/2026: fix from the external validation (docs/references.md, 8.17), as in
generate_cohorts_v6.py: in HTN + HFpEF and HTN + HFrEF, +600 mL of fluid retention and right ventricle
affected (E_es_rvf x 0.5-0.7) in 1 out of 3 patients. They are regenerated with REGENERAR.

It uses the same method as generate_cohorts_v3.py (variability +-20 %, Latin Hypercube, volume
linked to severity, stability, plausibility and clinical criterion filters) and the relative
thresholds of the healthy cohort of v3 (data/cohorts_v3_thresholds.csv), so that the criteria
are exactly the same as in the single-disease cohorts.

Combinations (agreed with Rocío):
  1. Hypertension + HFpEF
  2. Hypertension + aortic stenosis
  3. Hypertension + HFrEF
  4. Biventricular heart failure (HFrEF + right HF)
Criterion: the patient must meet the clinical criteria of BOTH diseases AT THE SAME TIME.

Sampling stratified by severity (ESTRATIFICAR = True): the same number of patients is accepted
in each severity quarter (mild, moderate, moderate-severe, severe). Without this, severe cases
were under-represented, because with two severe diseases at once many candidates
do not meet the criteria (hypotension, negative CVP).

Labels: one 0/1 column per disease (et_hta, et_icfer, ...), for multi-label
classification. A healthy patient has all labels at 0.

Version v5 (3/11/2026): smith_v5 model (realistic filling pressures, systole that shortens
with HR; baroreflex switched off because these are chronic diseases), beats measured with the phase phi,
relative thresholds of the v5 healthy cohort (data/cohorts_v5_realistic_thresholds.csv).

Version v6 (12/11/2026): as in generate_cohorts_v6.py, each patient has a PROFILE
(perfil.sortear_perfil(rng, cohorte), docs/references.md sections 8.5-8.12): age and sex of the
heart disease of the combination, height, weight, smoking, diabetes (linked to BMI), cholesterol and
sedentary lifestyle; the profile changes the parameters (age, smoking, diabetes, HR by sex and age, size s).
Right HF is assessed with the cardiac INDEX (CI < median of the v6 healthy subjects).

Outputs (data/ folder): comorbidities_v6.csv and comorbidities_v6_rejected.csv
Notes: the CellML labels the pressures in "kPa", but the values are mmHg.
       Clinical thresholds from the ESC guidelines (check each figure before citing it).
"""

import csv
import json
import os
import sys
import time

import numpy as np
import opencor as oc

# ================================================================ CONFIGURATION
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "scripts"))
import patient_profile as perfil                                   # scripts/patient_profile.py
SEDML = os.path.join(RAIZ, "model", "smith_v5.sedml")
CARPETA_DATOS = os.path.join(RAIZ, "data")
VERSION = "v6"                         # uses the thresholds of the v6 cohorts (realistic)

N_POR_COHORTE = 200       # test; for the full generation: 200 (multiple of 4)
MAX_INTENTOS = 20          # at most 20 x N_POR_COHORTE simulations per cohort (25/11: previously 12;
                           # with the LAP filter, HTN + HFpEF needs about 2700)
ESTRATIFICAR = True        # equal quota of patients in each severity quarter (mild ... severe)
SEMILLA = 2027             # with 2026 it got stuck in hta_icfep (12/11/2026)
# Right ventricle affected in left HF (docs/references.md, 8.17): 1 out of 3 patients
VD_AFECTADO_PROB = 1 / 3
VD_AFECTADO_FACTOR = (0.5, 0.7)
# 25/11/2026: the chronic HF of the database is stable -> patients with a wedge
# pressure (LAP) > 35 mmHg, typical of decompensated HF with pulmonary oedema, are discarded (references 8.19).
# Not applied to cardiogenic shock, which is acute.
PAI_MAX_IC_ESTABLE = 35
REANUDAR = True            # if it is interrupted, relaunching it continues where it stopped (with other candidates)
GUARDAR_CADA = 10          # saves the results every 10 accepted patients
# Cohorts that are generated again even if they are already finished (18/11/2026: CI threshold by sex).
# Leave [] for normal use.
# 18/11/2026 (fixes from the validation, 8.17). Previously: ["ic_biventricular"] (already done)
# 25/11/2026: filter LAP <= 35 mmHg in stable HF (8.19); ic_biventricular had none above it
REGENERAR = []
DURACION = 60.0
N_LATIDOS = 5
TOL_ESTABLE = 0.5

VARIABILIDAD = 0.20                     # +-20 % between people (provisional, to be justified)
PERIODO_MIN, PERIODO_MAX = 0.65, 0.95   # 63-92 bpm (limitation of the model with HR)
VOLUMEN_NOMINAL = 1860.0                # mL of active blood in the v5 model
VOLUMEN_VARIABILIDAD = 186.0            # +-10 % between people

NOMINALES = {
    "lvf_calculator/E_es_lvf": 2.8798,
    "rvf_calculator/E_es_rvf": 0.585,
    "lvf_calculator/P_0_lvf": 0.3609,
    "lvf_calculator/lambda_lvf": 0.033,
    "heart_parameters/R_sys": 1.034455,
    "heart_parameters/R_pul": 0.0776,
    "heart_parameters/R_av": 0.018,
    "heart_parameters/R_mt": 0.0158,
    "aorta/E_es_ao": 0.6913,
    "vena_cava/E_es_vc": 0.00944,
    "pulmonary_artery/E_es_pa": 0.369,
    "driver_function/period": 0.75,
}
C_NOMINAL = 0.375
VOLUMENES = ["left_ventricle/V_lv", "right_ventricle/V_rv", "aorta/V_ao",
             "vena_cava/V_vc", "pulmonary_artery/V_pa", "pulmonary_vein/V_pu"]

# Parameters that change with body size s (same as generate_cohorts_v6.py)
DIVIDIR_POR_S = ["lvf_calculator/E_es_lvf", "rvf_calculator/E_es_rvf", "septum/E_es_spt",
                 "pulmonary_artery/E_es_pa", "pulmonary_vein/E_es_pu", "aorta/E_es_ao", "vena_cava/E_es_vc",
                 "lvf_calculator/lambda_lvf", "rvf_calculator/lambda_rvf", "septum/lambda_spt",
                 "pericardium/lambda_pcd",
                 "heart_parameters/R_mt", "heart_parameters/R_av", "heart_parameters/R_tc",
                 "heart_parameters/R_pv", "heart_parameters/R_pul", "heart_parameters/R_sys",
                 "heart_parameters/L_mt", "heart_parameters/L_av", "heart_parameters/L_tc",
                 "heart_parameters/L_pv"]
MULTIPLICAR_POR_S = ["pericardium/V_0_pcd", "septum/V_d_spt", "septum/V_0_spt",
                     "barorreflejo/Vusv_0", "barorreflejo/Vuev_0", "barorreflejo/G_Vusv", "barorreflejo/G_Vuev"]
PERFIL_COLUMNAS = ["edad", "sexo", "altura_m", "peso_kg", "fumador", "diabetes", "colesterol_alto", "sedentario"]

EES, EES_RV = "lvf_calculator/E_es_lvf", "rvf_calculator/E_es_rvf"
LAM, P0 = "lvf_calculator/lambda_lvf", "lvf_calculator/P_0_lvf"
RSYS, RPUL = "heart_parameters/R_sys", "heart_parameters/R_pul"
RAV, RMT, EAO = "heart_parameters/R_av", "heart_parameters/R_mt", "aorta/E_es_ao"

# Labels (one 0/1 column per disease)
ETIQUETAS = ["et_hta", "et_icfer", "et_icfep", "et_ic_derecha", "et_htp", "et_estenosis_aortica",
             "et_shock_cardiogenico", "et_shock_distributivo", "et_hipovolemia", "et_shock_hipovolemico",
             "et_estenosis_mitral"]

# Clinical criteria of each disease (the same as in generate_cohorts_v3.py)
HTA_OK = lambda v, u: v["PAS_mmHg"] >= 140 or v["PAD_mmHg"] >= 90
ICFER_OK = lambda v, u: v["FE_pct"] <= 40 and v["PAS_mmHg"] >= 90
ICFEP_OK = lambda v, u: v["FE_pct"] >= 50 and v["PAI_mmHg"] > u["PAI_p95_sanos"] and v["PAS_mmHg"] >= 90
ICD_OK = lambda v, u: (v["PVC_mmHg"] > u["PVC_p95_sanos"]
                       and v["IC_Lmin_m2"] < u["IC_mediana_sanos_" + v["sexo"]])   # median of the same sex
EAO_OK = lambda v, u: v["Grad_Ao_medio_mmHg"] >= 20

# Same structure as in v3: disease, severity, volume (min, max, extra per severity), criterion
COHORTES = [
    {"nombre": "hta_icfep", "etiquetas": ["et_hta", "et_icfep"],
     "patologia": {RSYS: (1.3, 1.8), EAO: (1.0, 1.5), LAM: (1.3, 2.0), P0: (1.0, 2.0),
                   EES: (1.0, 1.3)},                            # concentric hypertrophy (test 2)
     "gravedad": (LAM, "max"), "volumen": (1100, 1500, 800),    # more volume (test 2) and +600 mL (18/11)
     "plausible": {"PAI_mmHg": (0, PAI_MAX_IC_ESTABLE)},          # 25/11: stable HF
     "vd_afectado": True,                                       # 18/11: RV affected in 1 out of 3
     "criterio": lambda v, u: HTA_OK(v, u) and ICFEP_OK(v, u),
     "texto": "HTA (PAS >= 140 o PAD >= 90) + ICFEp (FE >= 50 %, PAI > p95 sanos)"},

    {"nombre": "hta_estenosis_aortica", "etiquetas": ["et_hta", "et_estenosis_aortica"],
     "patologia": {RSYS: (1.3, 1.8), EAO: (1.0, 1.5), RAV: (3.0, 15.0),
                   EES: (1.0, 1.3), LAM: (1.0, 1.4)},             # compensatory hypertrophy
     "gravedad": (RAV, "max"), "volumen": (0, 0, 0),
     "criterio": lambda v, u: HTA_OK(v, u) and EAO_OK(v, u),
     "texto": "HTA + estenosis aortica (gradiente medio >= 20 mmHg, moderada o grave)"},

    {"nombre": "hta_icfer", "etiquetas": ["et_hta", "et_icfer"],
     "patologia": {RSYS: (1.8, 2.6), EAO: (1.0, 1.5), EES: (0.3, 0.5)},   # higher R_sys (test 2)
     "gravedad": (EES, "min"), "volumen": (1100, 1500, 400),              # test 2 and +600 mL (18/11)
     "plausible": {"PAI_mmHg": (0, PAI_MAX_IC_ESTABLE)},                    # 25/11: stable HF
     "vd_afectado": True,                                                 # 18/11: RV affected in 1 out of 3
     "criterio": lambda v, u: HTA_OK(v, u) and ICFER_OK(v, u),
     "texto": "HTA + ICFEr (FE <= 40 %)"},

    {"nombre": "ic_biventricular", "etiquetas": ["et_icfer", "et_ic_derecha"],
     "patologia": {EES: (0.3, 0.5), EES_RV: (0.3, 0.6), RSYS: (1.1, 1.5)},  # more vasoconstriction (test 2)
     "gravedad": (EES, "min"), "volumen": (500, 900, 400),                 # more volume (test 2)
     "plausible": {"PAI_mmHg": (0, PAI_MAX_IC_ESTABLE)},                    # 25/11: stable HF
     "criterio": lambda v, u: ICFER_OK(v, u) and ICD_OK(v, u),
     "texto": "ICFEr (FE <= 40 %, PAS >= 90) + IC derecha (PVC > p95 e IC < mediana de los sanos del mismo sexo)"},
]

PLAUSIBLE = {"PAS_mmHg": (40, 250), "PAD_mmHg": (15, 180), "GC_Lmin": (1, 12),
             "FE_pct": (5, 90), "EDV_mL": (30, 300),
             "PVC_mmHg": (0, 30), "PAI_mmHg": (0, 40)}     # negative venous pressures = negative volume


# ================================================================ FUNCTIONS
def latin_hypercube(n, d, rng):
    u = np.empty((n, d))
    for j in range(d):
        u[:, j] = (rng.permutation(n) + rng.random(n)) / n
    return u


def latidos_finales(x, latido):
    """Splits x into the last N_LATIDOS complete beats, using the beat number (phase)."""
    ultimo = latido[-1] - 1
    return [x[latido == k] for k in range(ultimo - N_LATIDOS + 1, ultimo + 1)]


def media_con_valvula_abierta(diferencias, flujos):
    return np.mean([d[q > 1].mean() if (q > 1).any() else np.nan for d, q in zip(diferencias, flujos)])


def variables_clinicas(res, dt):
    s, a = res.states(), res.algebraic()
    x = {k: np.asarray(v.values()) for k, v in [
        ("V_lv", s["left_ventricle/V_lv"]), ("Q_av", s["flow/Q_av"]), ("Q_mt", s["flow/Q_mt"]),
        ("P_ao", a["aorta/P_ao"]), ("P_lv", a["left_ventricle/P_lv"]), ("P_vc", a["vena_cava/P_vc"]),
        ("P_pa", a["pulmonary_artery/P_pa"]), ("P_pu", a["pulmonary_vein/P_pu"])]}
    if not (np.all(np.isfinite(x["V_lv"])) and np.all(np.isfinite(x["P_ao"]))):
        raise ValueError("valores no finitos (NaN/inf)")
    latido = np.floor(np.asarray(s["driver_function/phi"].values())).astype(int)
    L = {k: latidos_finales(v, latido) for k, v in x.items()}
    fc_latido = np.array([60.0 / (len(v) * dt) for v in L["V_lv"]])
    edv = np.array([v.max() for v in L["V_lv"]])
    esv = np.array([v.min() for v in L["V_lv"]])
    vs = edv - esv
    pas = np.array([p.max() for p in L["P_ao"]])
    fc = fc_latido.mean()
    return {
        "PAS_mmHg": pas.mean(),
        "PAD_mmHg": np.mean([p.min() for p in L["P_ao"]]),
        "PAM_mmHg": np.mean([p.mean() for p in L["P_ao"]]),
        "EDV_mL": edv.mean(), "ESV_mL": esv.mean(), "VS_mL": vs.mean(),
        "FE_pct": (100 * vs / edv).mean(),
        "FC_lpm": fc,
        "GC_Lmin": (vs * fc_latido).mean() / 1000,
        "PVC_mmHg": np.mean([p.mean() for p in L["P_vc"]]),
        "PAPs_mmHg": np.mean([p.max() for p in L["P_pa"]]),
        "PAPd_mmHg": np.mean([p.min() for p in L["P_pa"]]),
        "PAPm_mmHg": np.mean([p.mean() for p in L["P_pa"]]),
        "PAI_mmHg": np.mean([p.mean() for p in L["P_pu"]]),
        "Grad_Ao_medio_mmHg": media_con_valvula_abierta(
            [lv - ao for lv, ao in zip(L["P_lv"], L["P_ao"])], L["Q_av"]),
        "Grad_Mi_medio_mmHg": media_con_valvula_abierta(
            [pu - lv for pu, lv in zip(L["P_pu"], L["P_lv"])], L["Q_mt"]),
        "var_PAS_mmHg": pas.max() - pas.min(),
    }


def aplicar_volumen(extra):
    """Adds blood to the vena cava, or removes it proportionally from the 6 compartments."""
    s = datos.states()
    if extra >= 0:
        s["vena_cava/V_vc"] = float(s["vena_cava/V_vc"] + extra)
    else:
        total = sum(float(s[v]) for v in VOLUMENES)
        escala = (total + extra) / total
        for v in VOLUMENES:
            s[v] = float(s[v] * escala)


def simular(valores, volumen_extra):
    sim.reset()
    c = datos.constants()
    for nombre, valor in valores.items():
        c[nombre] = float(valor)
    for interruptor in ["on_E", "on_R", "on_V", "on_T"]:
        c["barorreflejo/" + interruptor] = 0.0      # chronic diseases: reflex at rest
    c["driver_function/C"] = float(C_NOMINAL * valores["driver_function/period"] / 0.75)
    aplicar_volumen(volumen_extra)
    if hasattr(sim, "clear_results"):
        sim.clear_results()
    sim.run()
    return variables_clinicas(sim.results(), dt)


def aplicar_perfil(valores, p, f, nominales_tamano):
    """Applies the profile to the parameters (already with the disease). Returns a new dictionary."""
    nuevos = dict(valores)
    nuevos[RSYS] *= f["factor_R_sys"]                  # age (Framingham)
    nuevos[EAO] *= f["factor_E_es_ao"]                 # age and smoking
    nuevos[LAM] *= f["factor_lambda_lvf"]              # diabetes
    fc = 60.0 / nuevos["driver_function/period"] + f["diferencia_fc_lpm"]   # sex and age (NHANES)
    nuevos["driver_function/period"] = 60.0 / fc
    s = f["factor_tamano"]                             # body size (Nadler)
    for nombre in DIVIDIR_POR_S:
        nuevos[nombre] = nuevos.get(nombre, nominales_tamano[nombre]) / s
    for nombre in MULTIPLICAR_POR_S:
        nuevos[nombre] = nuevos.get(nombre, nominales_tamano[nombre]) * s
    return nuevos


def motivo_rechazo(v, cohorte, umbrales):
    if v is None:
        return "simulacion fallida"
    if v["var_PAS_mmHg"] >= TOL_ESTABLE:
        return "no estable"
    for k, (lo, hi) in {**PLAUSIBLE, **cohorte.get("plausible", {})}.items():
        if not lo <= v[k] <= hi:
            return f"no plausible ({k})"
    try:
        if not cohorte["criterio"](v, umbrales):
            return "no cumple el criterio clinico"
    except (KeyError, TypeError, ValueError):
        return "no cumple el criterio clinico"
    return None


def guardar(filas, archivo):
    columnas = []
    for f in filas:
        columnas += [k for k in f if k not in columnas]
    with open(archivo, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=columnas, restval="")
        w.writeheader()
        w.writerows(filas)


# ================================================================ PROGRAM
rng = np.random.default_rng(SEMILLA)
sim = oc.open_simulation(SEDML)
datos = sim.data()
datos.set_ending_point(DURACION)
dt = datos.point_interval()
os.makedirs(CARPETA_DATOS, exist_ok=True)
NOMINALES_TAMANO = {n: float(datos.constants()[n]) for n in DIVIDIR_POR_S + MULTIPLICAR_POR_S}

base = [p for p in NOMINALES if p != "driver_function/period"]
aceptados, descartados = [], []
archivo_salida = os.path.join(CARPETA_DATOS, f"comorbidities_{VERSION}.csv")
archivo_descartados = os.path.join(CARPETA_DATOS, f"comorbidities_{VERSION}_rejected.csv")
archivo_ultimo = os.path.join(CARPETA_DATOS, f"comorbidities_{VERSION}_last_candidate.json")
reanudando = False
if REANUDAR and os.path.exists(archivo_salida):
    with open(archivo_salida) as fh:
        aceptados = list(csv.DictReader(fh))
    if os.path.exists(archivo_descartados):
        with open(archivo_descartados) as fh:
            descartados = list(csv.DictReader(fh))
    if REGENERAR:
        aceptados = [f for f in aceptados if f["cohorte"] not in REGENERAR]
        descartados = [f for f in descartados if f["cohorte"] not in REGENERAR]
        print(f"REGENERAR: se vuelven a generar {REGENERAR}")
    reanudando = len(aceptados) > 0
    if reanudando:
        cuenta = {}
        for f in aceptados:
            cuenta[f["cohorte"]] = cuenta.get(f["cohorte"], 0) + 1
        print(f"REANUDAR: se conservan {len(aceptados)} pacientes ya generados: {cuenta}")
    if os.path.exists(archivo_ultimo):
        with open(archivo_ultimo) as fh:
            ultimo = json.load(fh)
        print(f"Ultimo candidato simulado en la ejecucion anterior: cohorte {ultimo['cohorte']}, "
              f"intento {ultimo['intento']} (ver {os.path.basename(archivo_ultimo)})")


def guardar_todo():
    guardar(aceptados, archivo_salida)
    guardar(descartados, archivo_descartados)


# relative thresholds computed with the healthy cohort of v6 (realistic)
archivo_umbrales = os.path.join(CARPETA_DATOS, f"cohorts_{VERSION}_realistic_thresholds.csv")
with open(archivo_umbrales) as fh:
    umbrales = {f["umbral"]: float(f["valor"]) for f in csv.DictReader(fh)}
print("Umbrales relativos de la cohorte sana v6:", {k: round(x, 3) for k, x in umbrales.items()})
if "IC_mediana_sanos_H" not in umbrales:
    raise RuntimeError("Faltan los umbrales del indice cardiaco por sexo: ejecuta antes "
                       "generate_cohorts_v6.py (modo realista) para actualizar " + archivo_umbrales)
inicio_total = time.time()
n_errores_mostrados = 0

for cohorte in COHORTES:
    nombre = cohorte["nombre"]
    pato = list(cohorte["patologia"])
    vmin, vmax, v_grav = cohorte["volumen"]
    print(f"\n=== Cohorte '{nombre}' ({cohorte['texto']}) ===")
    n_ok, n_intentos, inicio = 0, 0, time.time()
    cuota = N_POR_COHORTE // 4                        # patients per severity quarter
    en_cuarto = [0, 0, 0, 0]
    sim_cuarto, ok_cuarto = [0, 0, 0, 0], [0, 0, 0, 0]
    ya_hechos = [f for f in aceptados if f["cohorte"] == nombre]
    if ya_hechos:
        n_ok = len(ya_hechos)
        for f in ya_hechos:
            g = float(f["gravedad"])
            if not np.isnan(g):
                en_cuarto[min(int(g * 4), 3)] += 1
        if n_ok >= N_POR_COHORTE:
            print(f"  ya estaba completa ({n_ok} pacientes): se salta")
            continue
        print(f"  se continua desde {n_ok} pacientes (por cuartos: {en_cuarto})")
    if reanudando:
        # new seed so as not to repeat the same candidates of the run that was interrupted
        semilla_nueva = int(time.time())
        rng = np.random.default_rng([SEMILLA, semilla_nueva])
        print(f"  semilla de esta ejecucion: [{SEMILLA}, {semilla_nueva}]")

    while n_ok < N_POR_COHORTE and n_intentos < MAX_INTENTOS * N_POR_COHORTE:
        # hypercube columns: base (11) + period + individual volume + disease volume + disease
        u = latin_hypercube(N_POR_COHORTE, len(base) + 3 + len(pato), rng)
        for fila_u in u:
            if n_ok >= N_POR_COHORTE or n_intentos >= MAX_INTENTOS * N_POR_COHORTE:
                break
            valores = {p: NOMINALES[p] * (1 - VARIABILIDAD + 2 * VARIABILIDAD * fila_u[j])
                       for j, p in enumerate(base)}
            k = len(base)
            valores["driver_function/period"] = PERIODO_MIN + (PERIODO_MAX - PERIODO_MIN) * fila_u[k]
            vol_individual = VOLUMEN_VARIABILIDAD * (2 * fila_u[k + 1] - 1)
            vol_patologia = vmin + (vmax - vmin) * fila_u[k + 2]

            factores = {}
            for j, p in enumerate(pato):
                lo, hi = cohorte["patologia"][p]
                factores[p] = lo + (hi - lo) * fila_u[k + 3 + j]
                valores[p] *= factores[p]
            if cohorte.get("vd_afectado") and rng.random() < VD_AFECTADO_PROB:
                factores[EES_RV] = rng.uniform(*VD_AFECTADO_FACTOR)   # 18/11: RV affected (1 out of 3)
                valores[EES_RV] *= factores[EES_RV]

            # severity from 0 (mild end) to 1 (severe end) of the main parameter
            gravedad = np.nan
            if cohorte["gravedad"] is not None:
                p_grav, extremo = cohorte["gravedad"]
                if p_grav == "volumen":
                    gravedad = (vmax - vol_patologia) / (vmax - vmin) if extremo == "min" else \
                               (vol_patologia - vmin) / (vmax - vmin)
                else:
                    lo, hi = cohorte["patologia"][p_grav]
                    gravedad = (factores[p_grav] - lo) / (hi - lo)
                    if extremo == "min":
                        gravedad = 1 - gravedad
                vol_patologia += v_grav * gravedad          # more severity -> more fluid retention
            volumen_extra = vol_individual + vol_patologia

            # patient profile (Spanish population, age and sex of the disease) -> final parameters
            p_perfil = perfil.sortear_perfil(rng, nombre)
            f_perfil = perfil.parametros_desde_perfil(**p_perfil)
            s_tam = f_perfil["factor_tamano"]
            valores_finales = aplicar_perfil(valores, p_perfil, f_perfil, NOMINALES_TAMANO)
            volumen_extra_final = f_perfil["volumen_extra_mL"] + s_tam * volumen_extra

            # stratified sampling: if the severity quarter of this candidate is already full,
            # it is skipped WITHOUT simulating (it costs no time)
            cuarto = None
            if ESTRATIFICAR and not np.isnan(gravedad):
                cuarto = min(int(gravedad * 4), 3)
                if en_cuarto[cuarto] >= cuota:
                    continue
                sim_cuarto[cuarto] += 1
            n_intentos += 1
            if n_intentos % 100 == 0:
                print(f"  ... {n_intentos} intentos, {n_ok} aceptados ({time.time() - inicio:.0f} s)")
            with open(archivo_ultimo, "w") as fh:     # if it gets stuck, the culprit patient is left here
                json.dump({"cohorte": nombre, "intento": n_intentos, "perfil": p_perfil,
                           "volumen_extra_mL": volumen_extra_final, "parametros": valores_finales},
                          fh, indent=1, default=str)

            try:
                v = simular(valores_finales, volumen_extra_final)
                v["IC_Lmin_m2"] = v["GC_Lmin"] / f_perfil["superficie_corporal_m2"]
                v["sexo"] = p_perfil["sexo"]          # for the CI threshold by sex
            except Exception as error:
                v = None
                if n_errores_mostrados < 3:                 # shows the first errors for debugging
                    print("  ERROR en la simulacion:", repr(error))
                    n_errores_mostrados += 1
                # the solver may be left in a bad state after a failure: the simulation is opened again
                try:
                    if hasattr(oc, "close_simulation"):
                        oc.close_simulation(sim)
                    sim = oc.open_simulation(SEDML)
                    datos = sim.data()
                    datos.set_ending_point(DURACION)
                except Exception as error2:
                    print("  AVISO: no se pudo reabrir la simulacion:", repr(error2))
            motivo = motivo_rechazo(v, cohorte, umbrales)

            fila = {"cohorte": nombre, "gravedad": gravedad}
            fila.update({e: int(e in cohorte["etiquetas"]) for e in ETIQUETAS})
            fila.update({k: p_perfil[k] for k in PERFIL_COLUMNAS})
            fila["IMC"] = f_perfil["imc"]
            fila["categoria_IMC"] = f_perfil["categoria_imc"]
            fila["superficie_m2"] = f_perfil["superficie_corporal_m2"]
            fila["factor_tamano"] = s_tam
            fila.update({p.split("/")[-1]: valores_finales[p] for p in NOMINALES})
            fila["Vol_total_mL"] = VOLUMEN_NOMINAL + volumen_extra_final
            fila["volumen_extra_patologia_mL"] = vol_patologia
            fila.update({"factor_" + p.split("/")[-1]: f for p, f in factores.items()})
            if v is not None:
                fila.update(v)
            if motivo is None:
                n_ok += 1
                if cuarto is not None:
                    en_cuarto[cuarto] += 1
                    ok_cuarto[cuarto] += 1
                fila = {"id": f"{nombre.upper()}_{n_ok:04d}", **fila}
                aceptados.append(fila)
                if n_ok % GUARDAR_CADA == 0:
                    guardar_todo()
                if n_ok % 50 == 0:
                    print(f"  {n_ok}/{N_POR_COHORTE} aceptados ({n_intentos} intentos, "
                          f"{time.time() - inicio:.0f} s)")
            else:
                fila["motivo"] = motivo
                descartados.append(fila)

    tasa = 100 * n_ok / max(n_intentos, 1)
    print(f"  -> {n_ok} pacientes aceptados de {n_intentos} candidatos ({tasa:.0f} %)")
    grav = [float(f["gravedad"]) for f in aceptados if f["cohorte"] == nombre]
    if grav and not np.isnan(grav[0]):
        cuartos = np.histogram(grav, bins=[0, 0.25, 0.5, 0.75, 1.0])[0]
        print(f"  Gravedad por cuartos (leve -> grave): {cuartos.tolist()}")
        if ESTRATIFICAR:
            tasas = [f"{100 * o / max(s_, 1):.0f} %" for o, s_ in zip(ok_cuarto, sim_cuarto)]
            print(f"  Aceptacion por cuarto (leve -> grave): {tasas}")
    if n_ok < N_POR_COHORTE:
        print(f"  AVISO: no se llego a {N_POR_COHORTE}; revisa los rangos o el criterio de esta cohorte")


    guardar_todo()


sim.reset()
c = datos.constants()
for p, x in {**NOMINALES_TAMANO, **NOMINALES}.items():
    c[p] = float(x)
c["driver_function/C"] = C_NOMINAL

print(f"\nTOTAL: {len(aceptados)} pacientes aceptados, {len(descartados)} descartados. "
      f"Tiempo: {(time.time() - inicio_total) / 60:.1f} min")
print(f"Resultados en {CARPETA_DATOS}")
