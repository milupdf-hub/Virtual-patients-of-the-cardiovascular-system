"""
generate_cohorts_v5_balanced.py
Generates cohorts of virtual patients with the model of Smith et al. (2004), from the OpenCOR
Python console:

    %run "/path/to/project/scripts/generate_cohorts_v5_balanced.py"

Same method as v3 (variability +-20 %, Latin Hypercube, volume linked to severity,
stability, plausibility and clinical criterion filters), with one main new feature:

QUOTAS BY CLINICAL GRADE
  Each cohort is divided into severity grades and generated until the quota of each grade is filled.
  - If there are epidemiological data (hypertension, aortic stenosis), the grade is computed from the
    patient's clinical variables (blood pressure, gradient) and the quota depends on MODO:
        MODO = "realista"     -> proportions from the literature (see docs/references.md)
        MODO = "equilibrado"  -> the same number of patients in each grade (to train AI)
  - If there are no data, the severity quarters of the main parameter are used (mild ... severe)
    with the same quota in each quarter, in both modes. This is an ASSUMPTION, documented.

Other changes with respect to v3
  - Hypertension: R_sys x 1.15-1.8 (previously 1.3-1.8). v3 had 47.5 % of grade 3, versus
    3.5 % in reality; more grade 1 patients are needed.
  - Aortic stenosis: a single cohort with two grades (moderate: mean gradient 20-39 mmHg;
    severe: >= 40 mmHg), instead of two separate cohorts.

Outputs (data/ folder): cohorts_v5_<mode>.csv, cohorts_v5_<mode>_rejected.csv,
                          cohorts_v5_<mode>_thresholds.csv   (<mode> = realistic or balanced)
Notes: the CellML labels the pressures in "kPa", but the values are mmHg.
       Clinical thresholds from the ESC guidelines (check each figure before citing it).
"""

import csv
import os
import time

import numpy as np
import opencor as oc

# ================================================================ CONFIGURATION
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEDML = os.path.join(RAIZ, "model", "smith_v5.sedml")
CARPETA_DATOS = os.path.join(RAIZ, "data")
VERSION = "v5"
MODO = "equilibrado"       # "realista" (realistic) or "equilibrado" (balanced)
MODO_ARCHIVO = {"realista": "realistic", "equilibrado": "balanced"}[MODO]   # file names in English
# In "equilibrado" mode, the cohorts WITHOUT a clinical grade are identical to those of the realistic mode:
# if cohorts_v4_realistic.csv already exists, they are copied from it and only HTN and aortic stenosis are generated.
REUTILIZAR_REALISTA = True

N_POR_COHORTE = 200        # for a quick test: 20
MAX_INTENTOS = 12          # at most 12 x N_POR_COHORTE simulations per cohort
SEMILLA = 2026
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
VOLUMEN_SANGRE_TOTAL = 5300.0   # mL of a 70 kg person (Ursino 1998): basis of the haemorrhage percentages
INTERRUPTORES = ["on_E", "on_R", "on_V", "on_T"]
TAUS_LENTOS = ["tau_Elv", "tau_Erv", "tau_Rsp", "tau_Rep", "tau_Vusv", "tau_Vuev"]
ESTADOS_REFLEJO = ["d_Elv", "d_Erv", "d_Rsp", "d_Rep", "d_Vusv", "d_Vuev", "d_Ts", "d_Tv"]

EES, EES_RV = "lvf_calculator/E_es_lvf", "rvf_calculator/E_es_rvf"
LAM, P0 = "lvf_calculator/lambda_lvf", "lvf_calculator/P_0_lvf"
RSYS, RPUL = "heart_parameters/R_sys", "heart_parameters/R_pul"
RAV, RMT, EAO = "heart_parameters/R_av", "heart_parameters/R_mt", "aorta/E_es_ao"

# ---- Clinical grades (function: clinical variables -> name of the grade)
def grado_hta(v):
    if v["PAS_mmHg"] >= 180 or v["PAD_mmHg"] >= 110:
        return "grado_3"
    if v["PAS_mmHg"] >= 160 or v["PAD_mmHg"] >= 100:
        return "grado_2"
    return "grado_1"


def grado_estenosis_aortica(v):
    return "grave" if v["Grad_Ao_medio_mmHg"] >= 40 else "moderada"


# Proportions of each grade. Sources in docs/references.md
PROPORCIONES = {
    "hipertension": {
        "realista": {"grado_1": 0.700, "grado_2": 0.265, "grado_3": 0.035},   # LASI (India), 2017-18
        "equilibrado": {"grado_1": 1 / 3, "grado_2": 1 / 3, "grado_3": 1 / 3},
    },
    "estenosis_aortica": {
        "realista": {"moderada": 0.57, "grave": 0.43},    # Tromso (approximate equivalence)
        "equilibrado": {"moderada": 0.5, "grave": 0.5},
    },
}


def cuotas(proporciones, n):
    """Divides n patients according to the proportions (largest remainder method: they add up to exactly n)."""
    base = {g: int(np.floor(p * n)) for g, p in proporciones.items()}
    resto = sorted(proporciones, key=lambda g: proporciones[g] * n - base[g], reverse=True)
    for g in resto[: n - sum(base.values())]:
        base[g] += 1
    return base


# Definition of each cohort:
#   patologia : {parameter: (factor_min, factor_max)}   (multiplicative factors)
#   gravedad  : (parameter, severe end "max" or "min") -> "gravedad" (severity) column from 0 to 1
#   volumen   : (vol_min, vol_max, extra_por_gravedad) in mL; the volume of the disease is
#               U(vol_min, vol_max) + extra_por_gravedad * gravedad
#   criterio  : function (clinical variables, relative thresholds) -> True / False
COHORTES = [
    {"nombre": "sana", "patologia": {}, "gravedad": None, "volumen": (0, 0, 0),
     "criterio": lambda v, u: (90 <= v["PAS_mmHg"] < 140 and 60 <= v["PAD_mmHg"] < 90
                               and v["FE_pct"] >= 50 and 4 <= v["GC_Lmin"] <= 8),
     "texto": "PAS 90-139, PAD 60-89, FE >= 50 %, GC 4-8 L/min"},

    {"nombre": "hipertension", "patologia": {RSYS: (1.15, 1.8), EAO: (1.0, 1.5)},
     "gravedad": (RSYS, "max"), "volumen": (0, 0, 0), "grado": grado_hta,
     "criterio": lambda v, u: v["PAS_mmHg"] >= 140 or v["PAD_mmHg"] >= 90,
     "texto": "PAS >= 140 o PAD >= 90"},

    {"nombre": "ic_fe_reducida", "patologia": {EES: (0.3, 0.5), RSYS: (1.0, 1.3)},
     "gravedad": (EES, "min"), "volumen": (300, 700, 400),
     "criterio": lambda v, u: v["FE_pct"] <= 40 and v["PAS_mmHg"] >= 90,
     "texto": "FE <= 40 % y PAS >= 90 (cronica compensada)"},

    {"nombre": "ic_fe_conservada",
     "patologia": {LAM: (1.3, 2.0), P0: (1.0, 2.0), RSYS: (1.1, 1.4), EAO: (1.0, 1.4)},
     "gravedad": (LAM, "max"), "volumen": (300, 700, 800),
     "criterio": lambda v, u: (v["FE_pct"] >= 50 and v["PAI_mmHg"] > u["PAI_p95_sanos"]
                               and v["PAS_mmHg"] >= 90),
     "texto": "FE >= 50 %, PAI > p95 de los sanos y PAS >= 90"},

    {"nombre": "ic_derecha", "patologia": {EES_RV: (0.3, 0.6)},
     "gravedad": (EES_RV, "min"), "volumen": (100, 500, 0),
     "criterio": lambda v, u: (v["PVC_mmHg"] > u["PVC_p95_sanos"]
                               and v["GC_Lmin"] < u["GC_mediana_sanos"]),
     "texto": "PVC > p95 de los sanos y GC < mediana de los sanos"},

    {"nombre": "hipertension_pulmonar", "patologia": {RPUL: (2.0, 4.0)},
     "gravedad": (RPUL, "max"), "volumen": (0, 0, 0),
     "criterio": lambda v, u: v["PAPm_mmHg"] > 20,
     "texto": "PAP media > 20 mmHg"},

    {"nombre": "estenosis_aortica",
     "patologia": {RAV: (3.0, 15.0), EES: (1.0, 1.3), LAM: (1.0, 1.4)},   # with compensatory hypertrophy
     "gravedad": (RAV, "max"), "volumen": (0, 0, 0), "grado": grado_estenosis_aortica,
     "criterio": lambda v, u: v["Grad_Ao_medio_mmHg"] >= 20,
     "texto": "gradiente aortico medio >= 20 mmHg (moderada 20-39, grave >= 40)"},

    # ---- new in v3
    {"nombre": "shock_cardiogenico", "patologia": {EES: (0.15, 0.3), RSYS: (1.0, 1.3)},
     "gravedad": (EES, "min"), "volumen": (500, 900, 600),
     "criterio": lambda v, u: (v["PAS_mmHg"] < 90 and v["FE_pct"] <= 40
                               and v["GC_Lmin"] < 4.0 and v["PAI_mmHg"] > u["PAI_p95_sanos"]),
     "texto": "PAS < 90, FE <= 40 %, GC < 4 L/min y PAI > p95 de los sanos"},

    {"nombre": "shock_distributivo", "patologia": {RSYS: (0.35, 0.6)},
     "gravedad": (RSYS, "min"), "volumen": (0, 0, 0),
     "criterio": lambda v, u: v["PAM_mmHg"] < 65 and v["GC_Lmin"] >= u["GC_mediana_sanos"],
     "texto": "PAM < 65 y GC >= mediana de los sanos (shock vasodilatado, p. ej. septico)"},

    # ---- new in v5: acute haemorrhage with baroreflex (Ursino 1998); they replace "hipovolemia"
    {"nombre": "hemorragia_compensada", "patologia": {}, "perdida": (0.10, 0.25),
     "gravedad": ("perdida", "max"), "volumen": (0, 0, 0),
     "criterio": lambda v, u: v["PAS_mmHg"] >= 90 and v["PAI_mmHg"] < u["PAI_p5_sanos"],
     "texto": "hemorragia aguda del 10-25 % (clases I-II ATLS): PAS >= 90 y PAI < p5 de los sanos"},

    {"nombre": "shock_hemorragico", "patologia": {}, "perdida": (0.28, 0.36),
     "gravedad": ("perdida", "max"), "volumen": (0, 0, 0),
     "plausible": {"PVC_mmHg": (-2, 30), "PAI_mmHg": (-2, 40)},   # the model does not collapse empty veins
     "criterio": lambda v, u: v["PAS_mmHg"] < 90,
     "texto": "hemorragia aguda del 28-36 % (clase III ATLS): PAS < 90"},

    {"nombre": "estenosis_mitral", "patologia": {RMT: (2.0, 5.0)},
     "gravedad": (RMT, "max"), "volumen": (300, 900, 0),
     "criterio": lambda v, u: v["Grad_Mi_medio_mmHg"] >= 5 and v["PAI_mmHg"] > u["PAI_p95_sanos"],
     "texto": "gradiente mitral medio >= 5 mmHg y PAI > p95 de los sanos (moderada)"},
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
        c["barorreflejo/" + interruptor] = 0.0      # chronic cohorts: reflex at rest
    c["driver_function/C"] = float(C_NOMINAL * valores["driver_function/period"] / 0.75)
    aplicar_volumen(volumen_extra)
    if hasattr(sim, "clear_results"):
        sim.clear_results()
    sim.run()
    return variables_clinicas(sim.results(), dt)


def poner_constantes(valores, extra):
    """Sets the patient's parameters and other model constants."""
    c = datos.constants()
    for nombre, valor in {**valores, **extra}.items():
        c[nombre] = float(valor)
    c["driver_function/C"] = float(C_NOMINAL * valores["driver_function/period"] / 0.75)


def correr(segundos):
    """Simulates for `segundos` seconds and returns the results."""
    datos.set_ending_point(segundos)
    if hasattr(sim, "clear_results"):
        sim.clear_results()
    sim.run()
    return sim.results()


def estado_final(res):
    """Last value of all the state variables (to continue in the next phase)."""
    return {k: float(np.asarray(v.values())[-1]) for k, v in res.states().items()}


def poner_estados(estado):
    s = datos.states()
    for k, x in estado.items():
        s[k] = x


def simular_hemorragia(valores, volumen_extra, perdida_ml):
    """Three phases: rest (30 s) -> calibration of the reflex (40 s) -> haemorrhage (120 s)."""
    apagado = {"barorreflejo/" + k: 0.0 for k in INTERRUPTORES}

    # Phase A: rest, without reflex -> resting MAP and equilibrium state
    sim.reset()
    poner_constantes(valores, apagado)
    aplicar_volumen(volumen_extra)
    res = correr(30.0)
    reposo = variables_clinicas(res, dt)
    estado = estado_final(res)

    # Phase B: calibration of the reflex (it listens to the patient's pulse without acting).
    # The slow effectors are sped up x10 so that they reach their resting value in 40 s.
    c = datos.constants()
    rapidos = {"barorreflejo/" + k: float(c["barorreflejo/" + k]) / 10 for k in TAUS_LENTOS}
    consigna = {"barorreflejo/P_n": reposo["PAM_mmHg"]}
    sim.reset()
    poner_constantes(valores, {**apagado, **rapidos, **consigna})
    poner_estados(estado)
    res = correr(40.0)
    estado = estado_final(res)
    n = int(10.0 / dt)                                  # last 10 s
    media = {k: float(np.asarray(res.states()["barorreflejo/" + k].values())[-n:].mean())
             for k in ESTADOS_REFLEJO}
    for k in ESTADOS_REFLEJO:
        estado["barorreflejo/" + k] = media[k]
    g = lambda k: float(c["barorreflejo/" + k])
    referencias = {
        "barorreflejo/Elv_ref": g("Elv_0") + media["d_Elv"],
        "barorreflejo/Erv_ref": g("Erv_0") + media["d_Erv"],
        "barorreflejo/Rtot_ref": g("R_sa") + 1 / (1 / (g("Rsp_0") + media["d_Rsp"] + g("R_sv"))
                                                  + 1 / (g("Rep_0") + media["d_Rep"] + g("R_ev"))),
        "barorreflejo/Vu_ref": g("Vusv_0") + media["d_Vusv"] + g("Vuev_0") + media["d_Vuev"],
        "barorreflejo/T_ref": g("T_0") + media["d_Ts"] + media["d_Tv"],
    }

    # Phase C: haemorrhage with the reflex active (the switches are 1 after reset)
    sim.reset()
    poner_constantes(valores, {**consigna, **referencias})
    poner_estados(estado)
    aplicar_volumen(-perdida_ml)
    res = correr(120.0)
    v = variables_clinicas(res, dt)
    v["PAS_reposo_mmHg"] = reposo["PAS_mmHg"]
    v["PAM_reposo_mmHg"] = reposo["PAM_mmHg"]
    v["FC_reposo_lpm"] = reposo["FC_lpm"]

    datos.set_ending_point(DURACION)                    # leaves everything as it was for the other cohorts
    return v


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

base = [p for p in NOMINALES if p != "driver_function/period"]
aceptados, descartados, umbrales = [], [], {}
cohortes_a_generar = COHORTES

archivo_realista = os.path.join(CARPETA_DATOS, f"cohorts_{VERSION}_realistic.csv")
archivo_umbrales_realista = os.path.join(CARPETA_DATOS, f"cohorts_{VERSION}_realistic_thresholds.csv")
if MODO == "equilibrado" and REUTILIZAR_REALISTA and os.path.exists(archivo_realista):
    con_grado = {c["nombre"] for c in COHORTES if c.get("grado") is not None}
    with open(archivo_realista) as fh:
        aceptados = [f for f in csv.DictReader(fh) if f["cohorte"] not in con_grado]
    with open(archivo_umbrales_realista) as fh:
        umbrales = {f["umbral"]: float(f["valor"]) for f in csv.DictReader(fh)}
    cohortes_a_generar = [c for c in COHORTES if c["nombre"] in con_grado]
    print(f"Se copian {len(aceptados)} pacientes de {os.path.basename(archivo_realista)} "
          f"(cohortes sin grado clinico, identicas en los dos modos).")
    print(f"Solo se generan: {[c['nombre'] for c in cohortes_a_generar]}")
    print("Umbrales relativos de la cohorte sana:", {k: round(x, 3) for k, x in umbrales.items()})
inicio_total = time.time()
n_errores_mostrados = 0

for cohorte in cohortes_a_generar:
    nombre = cohorte["nombre"]
    pato = list(cohorte["patologia"])
    vmin, vmax, v_grav = cohorte["volumen"]
    funcion_grado = cohorte.get("grado")

    # quotas: by clinical grade (if there is a grade function) or by quarters of the main parameter
    if funcion_grado is not None:
        cuota = cuotas(PROPORCIONES[nombre][MODO], N_POR_COHORTE)
        tipo_cuota = f"grado clinico ({MODO})"
    elif cohorte["gravedad"] is not None:
        cuota = cuotas({f"cuarto_{i + 1}": 0.25 for i in range(4)}, N_POR_COHORTE)
        tipo_cuota = "cuartos del parametro (supuesto, sin datos)"
    else:
        cuota = None                                       # healthy cohort: no grades
        tipo_cuota = "sin grados"
    lleno = {g: 0 for g in (cuota or {})}
    simulados = {g: 0 for g in (cuota or {})}

    print(f"\n=== Cohorte '{nombre}' ({cohorte['texto']}) ===")
    if cuota is not None:
        print(f"  Cuotas por {tipo_cuota}: {cuota}")
    n_ok, n_intentos, n_cuota_llena, inicio = 0, 0, 0, time.time()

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
            perdida = None
            if "perdida" in cohorte:
                lo_p, hi_p = cohorte["perdida"]
                perdida = lo_p + (hi_p - lo_p) * fila_u[k + 2]

            factores = {}
            for j, p in enumerate(pato):
                lo, hi = cohorte["patologia"][p]
                factores[p] = lo + (hi - lo) * fila_u[k + 3 + j]
                valores[p] *= factores[p]

            # severity from 0 (mild end) to 1 (severe end) of the main parameter
            gravedad = np.nan
            if cohorte["gravedad"] is not None:
                p_grav, extremo = cohorte["gravedad"]
                if p_grav == "perdida":
                    gravedad = (perdida - lo_p) / (hi_p - lo_p)
                elif p_grav == "volumen":
                    gravedad = (vmax - vol_patologia) / (vmax - vmin) if extremo == "min" else \
                               (vol_patologia - vmin) / (vmax - vmin)
                else:
                    lo, hi = cohorte["patologia"][p_grav]
                    gravedad = (factores[p_grav] - lo) / (hi - lo)
                    if extremo == "min":
                        gravedad = 1 - gravedad
                vol_patologia += v_grav * gravedad          # more severity -> more fluid retention
            volumen_extra = vol_individual + vol_patologia

            # quarters of the parameter: known BEFORE simulating -> if it is full, it is skipped for free
            grado = None
            if cuota is not None and funcion_grado is None:
                grado = f"cuarto_{min(int(gravedad * 4), 3) + 1}"
                if lleno[grado] >= cuota[grado]:
                    continue
                simulados[grado] += 1
            n_intentos += 1

            try:
                if perdida is None:
                    v = simular(valores, volumen_extra)
                else:
                    v = simular_hemorragia(valores, volumen_extra, perdida * VOLUMEN_SANGRE_TOTAL)
            except Exception as error:
                v = None
                if n_errores_mostrados < 3:                 # shows the first errors for debugging
                    print("  ERROR en la simulacion:", repr(error))
                    n_errores_mostrados += 1
            motivo = motivo_rechazo(v, cohorte, umbrales)

            # clinical grade: only known AFTER simulating
            if motivo is None and funcion_grado is not None:
                grado = funcion_grado(v)
                simulados[grado] += 1
                if lleno[grado] >= cuota[grado]:
                    n_cuota_llena += 1                     # valid patient, but their grade is already complete
                    continue

            fila = {"cohorte": nombre, "grado": grado, "gravedad": gravedad}
            fila.update({p.split("/")[-1]: valores[p] for p in NOMINALES})
            fila["Vol_total_mL"] = VOLUMEN_NOMINAL + volumen_extra
            fila["volumen_extra_patologia_mL"] = vol_patologia
            if perdida is not None:
                fila["perdida_pct"] = 100 * perdida
                fila["perdida_mL"] = perdida * VOLUMEN_SANGRE_TOTAL
            fila.update({"factor_" + p.split("/")[-1]: f for p, f in factores.items()})
            if v is not None:
                fila.update(v)
            if motivo is None:
                n_ok += 1
                if grado is not None:
                    lleno[grado] += 1
                fila = {"id": f"{nombre.upper()}_{n_ok:04d}", **fila}
                aceptados.append(fila)
                if n_ok % 50 == 0:
                    print(f"  {n_ok}/{N_POR_COHORTE} aceptados ({n_intentos} simulaciones, "
                          f"{time.time() - inicio:.0f} s)")
            else:
                fila["motivo"] = motivo
                descartados.append(fila)

    tasa = 100 * n_ok / max(n_intentos, 1)
    print(f"  -> {n_ok} pacientes aceptados de {n_intentos} simulaciones ({tasa:.0f} %)")
    if cuota is not None:
        print(f"  Pacientes por grado: {lleno}")
        if funcion_grado is not None:
            print(f"  Pacientes validos generados por grado (antes de aplicar la cuota): {simulados}")
            print(f"  Pacientes validos no incluidos porque su grado ya estaba completo: {n_cuota_llena}")
        else:
            tasas = {g: f"{100 * lleno[g] / max(simulados[g], 1):.0f} %" for g in lleno}
            print(f"  Aceptacion por cuarto: {tasas}")
    if n_ok < N_POR_COHORTE:
        incompletos = {g: f"{lleno[g]}/{cuota[g]}" for g in lleno if lleno[g] < cuota[g]} if cuota else {}
        print(f"  AVISO: no se llego a {N_POR_COHORTE}. Grados incompletos: {incompletos}")

    if nombre == "sana":
        sanos = [f for f in aceptados if f["cohorte"] == "sana"]
        umbrales = {
            "PAI_p95_sanos": float(np.percentile([f["PAI_mmHg"] for f in sanos], 95)),
            "PAI_p5_sanos": float(np.percentile([f["PAI_mmHg"] for f in sanos], 5)),
            "PVC_p95_sanos": float(np.percentile([f["PVC_mmHg"] for f in sanos], 95)),
            "PVC_p5_sanos": float(np.percentile([f["PVC_mmHg"] for f in sanos], 5)),
            "GC_mediana_sanos": float(np.median([f["GC_Lmin"] for f in sanos])),
        }
        print("  Umbrales relativos:", {k: round(x, 3) for k, x in umbrales.items()})

    guardar(aceptados, os.path.join(CARPETA_DATOS, f"cohorts_{VERSION}_{MODO_ARCHIVO}.csv"))
    guardar(descartados, os.path.join(CARPETA_DATOS, f"cohorts_{VERSION}_{MODO_ARCHIVO}_rejected.csv"))

guardar([{"umbral": k, "valor": x} for k, x in umbrales.items()],
        os.path.join(CARPETA_DATOS, f"cohorts_{VERSION}_{MODO_ARCHIVO}_thresholds.csv"))

sim.reset()
c = datos.constants()
for p, x in NOMINALES.items():
    c[p] = float(x)
c["driver_function/C"] = C_NOMINAL

print(f"\nTOTAL: {len(aceptados)} pacientes aceptados, {len(descartados)} descartados. "
      f"Tiempo: {(time.time() - inicio_total) / 60:.1f} min")
print(f"Resultados en {CARPETA_DATOS}")
