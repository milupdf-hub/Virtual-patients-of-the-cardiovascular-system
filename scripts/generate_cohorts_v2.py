"""
generate_cohorts_v2.py
Generates cohorts of virtual patients (healthy and diseased) with the model of
Smith et al. (2004), from the OpenCOR Python console:

    %run "/path/to/project/scripts/generate_cohorts_v2.py"

Each patient = normal variability between people + the alteration of their disease:
  1. The 12 main parameters are varied at random +-20 % (period between 0.65 and 0.95 s),
     with Latin Hypercube sampling.
  2. On top of that, the parameters specific to the disease are multiplied.
  3. DURACION seconds are simulated and the clinical variables are computed (last beats).
  4. The patient is accepted only if stable and meeting the clinical criterion of their cohort;
     otherwise it is discarded and another one is tried, until there are N_POR_COHORTE patients.

Outputs (data/ folder):
  cohorts_v2.csv              accepted patients (one row per patient)
  cohorts_v2_rejected.csv     rejected candidates and reason (for the report)
  cohorts_v2_thresholds.csv   relative thresholds computed from the healthy cohort

What is new in v2
  - Blood volume: the total volume (1500 mL nominal) varies between people (+-150 mL) and
    the heart failure cohorts receive extra volume (fluid retention) and some
    vasoconstriction (higher R_sys), imitating the body's compensations.
    The extra volume is added to the vena cava at the start; the model redistributes it by itself.
  - Physical filter: patients with a negative CVP or LAP (negative venous volume) are rejected.

Notes
  - The CellML labels the pressures in "kPa", but the values are mmHg.
  - Clinical thresholds taken from the ESC guidelines (check each figure before citing it).
  - R_av is limited to x15: above that, Runge-Kutta (step 0.001 s) becomes unstable.
"""

import csv
import os
import time

import numpy as np
import opencor as oc

# ================================================================ CONFIGURATION
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEDML = os.path.join(RAIZ, "model", "smith_chase_continuous.sedml")
CARPETA_DATOS = os.path.join(RAIZ, "data")
VERSION = "v2"

N_POR_COHORTE = 200
MAX_INTENTOS = 6           # at most 6 x N_POR_COHORTE candidates per cohort
SEMILLA = 2026             # same seed -> same patients (reproducible)
DURACION = 60.0
N_LATIDOS = 5
TOL_ESTABLE = 0.5          # mmHg of maximum variation of SBP between the last beats

VARIABILIDAD = 0.20        # +-20 % between people (provisional assumption, to be justified)
PERIODO_MIN, PERIODO_MAX = 0.65, 0.95   # 63-92 bpm (limitation of the model with HR)
VOLUMEN_VARIABILIDAD = 150.0            # +-150 mL of blood between people (1500 mL nominal)
VOLUMEN = "volumen_extra_mL"            # special key in "patologia": it is ADDED, not multiplied

# Nominal values of the CellML
NOMINALES = {
    "lvf_calculator/E_es_lvf": 2.8798,
    "rvf_calculator/E_es_rvf": 0.585,
    "lvf_calculator/P_0_lvf": 0.1203,
    "lvf_calculator/lambda_lvf": 0.033,
    "heart_parameters/R_sys": 1.0889,
    "heart_parameters/R_pul": 0.1552,
    "heart_parameters/R_av": 0.018,
    "heart_parameters/R_mt": 0.0158,
    "aorta/E_es_ao": 0.6913,
    "vena_cava/E_es_vc": 0.0059,
    "pulmonary_artery/E_es_pa": 0.369,
    "driver_function/period": 0.75,
}
C_NOMINAL = 0.375          # instant of peak contraction (= period / 2)

# Cohorts: parameters changed by the disease (range of the factor) and acceptance criterion.
# The criterion receives the clinical variables (dict) and the relative thresholds (dict).
COHORTES = [
    {"nombre": "sana", "patologia": {},
     "criterio": lambda v, u: (90 <= v["PAS_mmHg"] < 140 and 60 <= v["PAD_mmHg"] < 90
                               and v["FE_pct"] >= 50 and 4 <= v["GC_Lmin"] <= 8),
     "texto": "PAS 90-139, PAD 60-89, FE >= 50 %, GC 4-8 L/min"},

    {"nombre": "hipertension",
     "patologia": {"heart_parameters/R_sys": (1.3, 1.8), "aorta/E_es_ao": (1.0, 1.5)},
     "criterio": lambda v, u: v["PAS_mmHg"] >= 140 or v["PAD_mmHg"] >= 90,
     "texto": "PAS >= 140 o PAD >= 90"},

    {"nombre": "ic_fe_reducida",
     "patologia": {"lvf_calculator/E_es_lvf": (0.25, 0.5),
                   "heart_parameters/R_sys": (1.0, 1.3),        # compensatory vasoconstriction
                   VOLUMEN: (300, 900)},                        # fluid retention
     "criterio": lambda v, u: v["FE_pct"] <= 40,
     "texto": "FE <= 40 %"},

    {"nombre": "ic_fe_conservada",
     "patologia": {"lvf_calculator/lambda_lvf": (1.3, 2.0), "lvf_calculator/P_0_lvf": (1.0, 2.0),
                   "heart_parameters/R_sys": (1.0, 1.3),
                   VOLUMEN: (300, 900)},
     "criterio": lambda v, u: v["FE_pct"] >= 50 and v["PAI_mmHg"] > u["PAI_p95_sanos"],
     "texto": "FE >= 50 % y PAI > percentil 95 de los sanos"},

    {"nombre": "ic_derecha",
     "patologia": {"rvf_calculator/E_es_rvf": (0.3, 0.6),
                   VOLUMEN: (100, 500)},
     "criterio": lambda v, u: (v["PVC_mmHg"] > u["PVC_p95_sanos"]
                               and v["GC_Lmin"] < u["GC_mediana_sanos"]),
     "texto": "PVC > percentil 95 de los sanos y GC < mediana de los sanos"},

    {"nombre": "hipertension_pulmonar",
     "patologia": {"heart_parameters/R_pul": (2.0, 4.0)},
     "criterio": lambda v, u: v["PAPm_mmHg"] > 20,
     "texto": "PAP media > 20 mmHg"},

    {"nombre": "estenosis_aortica_moderada",
     "patologia": {"heart_parameters/R_av": (3.0, 5.0)},
     "criterio": lambda v, u: 20 <= v["Grad_Ao_medio_mmHg"] < 40,
     "texto": "gradiente medio 20-39 mmHg"},

    {"nombre": "estenosis_aortica_grave",
     "patologia": {"heart_parameters/R_av": (6.0, 15.0),
                   "lvf_calculator/E_es_lvf": (1.0, 1.3),        # compensatory hypertrophy
                   "lvf_calculator/lambda_lvf": (1.0, 1.4)},
     "criterio": lambda v, u: v["Grad_Ao_medio_mmHg"] >= 40,
     "texto": "gradiente medio >= 40 mmHg"},
]

# Physical plausibility limits (technical filter, for all cohorts)
PLAUSIBLE = {"PAS_mmHg": (50, 250), "PAD_mmHg": (20, 180), "GC_Lmin": (1, 12),
             "FE_pct": (5, 90), "EDV_mL": (30, 300),
             "PVC_mmHg": (0, 30), "PAI_mmHg": (0, 40)}     # negative venous pressures = negative volume


# ================================================================ FUNCTIONS
def latin_hypercube(n, d, rng):
    """n samples in [0, 1)^d: each dimension divided into n intervals, one point per interval."""
    u = np.empty((n, d))
    for j in range(d):
        u[:, j] = (rng.permutation(n) + rng.random(n)) / n
    return u


def latidos_finales(x, t, periodo):
    indice = np.floor(t / periodo + 1e-9).astype(int)
    ultimo = indice[-1] - 1                         # the last beat may be incomplete
    return [x[indice == k] for k in range(ultimo - N_LATIDOS + 1, ultimo + 1)]


def variables_clinicas(res, periodo, dt):
    s, a = res.states(), res.algebraic()
    V_lv = np.asarray(s["left_ventricle/V_lv"].values())
    Q_av = np.asarray(s["flow/Q_av"].values())
    P_ao = np.asarray(a["aorta/P_ao"].values())
    P_lv = np.asarray(a["left_ventricle/P_lv"].values())
    P_vc = np.asarray(a["vena_cava/P_vc"].values())
    P_pa = np.asarray(a["pulmonary_artery/P_pa"].values())
    P_pu = np.asarray(a["pulmonary_vein/P_pu"].values())
    if not (np.all(np.isfinite(V_lv)) and np.all(np.isfinite(P_ao))):
        raise ValueError("valores no finitos (NaN/inf)")

    t = np.arange(len(V_lv)) * dt
    V, A, L, Q = (latidos_finales(x, t, periodo) for x in (V_lv, P_ao, P_lv, Q_av))
    PA = latidos_finales(P_pa, t, periodo)
    edv = np.array([v.max() for v in V])
    esv = np.array([v.min() for v in V])
    vs = edv - esv
    pas = np.array([x.max() for x in A])
    fc = 60.0 / periodo
    grad_medio = [(l - x)[q > 1].mean() if (q > 1).any() else np.nan for l, x, q in zip(L, A, Q)]

    return {
        "PAS_mmHg": pas.mean(),
        "PAD_mmHg": np.mean([x.min() for x in A]),
        "PAM_mmHg": np.mean([x.mean() for x in A]),
        "EDV_mL": edv.mean(),
        "ESV_mL": esv.mean(),
        "VS_mL": vs.mean(),
        "FE_pct": (100 * vs / edv).mean(),
        "FC_lpm": fc,
        "GC_Lmin": vs.mean() * fc / 1000,
        "PVC_mmHg": np.mean([x.mean() for x in latidos_finales(P_vc, t, periodo)]),
        "PAPs_mmHg": np.mean([x.max() for x in PA]),
        "PAPd_mmHg": np.mean([x.min() for x in PA]),
        "PAPm_mmHg": np.mean([x.mean() for x in PA]),
        "PAI_mmHg": np.mean([x.mean() for x in latidos_finales(P_pu, t, periodo)]),
        "Grad_Ao_medio_mmHg": np.mean(grad_medio),
        "var_PAS_mmHg": pas.max() - pas.min(),
    }


def simular(valores, volumen_extra):
    """Simulates a patient with the given parameter values and returns their clinical variables."""
    sim.reset()                                    # states and constants to their initial values
    c = datos.constants()
    for nombre, valor in valores.items():
        c[nombre] = float(valor)
    s = datos.states()
    s["vena_cava/V_vc"] = float(s["vena_cava/V_vc"] + volumen_extra)
    c["driver_function/C"] = float(C_NOMINAL * valores["driver_function/period"] / 0.75)
    if hasattr(sim, "clear_results"):
        sim.clear_results()
    sim.run()
    return variables_clinicas(sim.results(), valores["driver_function/period"], dt)


def motivo_rechazo(v, cohorte, umbrales):
    if v is None:
        return "simulacion fallida"
    if v["var_PAS_mmHg"] >= TOL_ESTABLE:
        return "no estable"
    for k, (lo, hi) in PLAUSIBLE.items():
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
        for k in f:
            if k not in columnas:
                columnas.append(k)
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
inicio_total = time.time()

for cohorte in COHORTES:
    nombre = cohorte["nombre"]
    pato = list(cohorte["patologia"])
    print(f"\n=== Cohorte '{nombre}' ({cohorte['texto']}) ===")
    n_ok, n_intentos, inicio = 0, 0, time.time()

    while n_ok < N_POR_COHORTE and n_intentos < MAX_INTENTOS * N_POR_COHORTE:
        # a batch of candidates with Latin Hypercube: base (11) + period (1) + disease
        lote = N_POR_COHORTE
        u = latin_hypercube(lote, len(base) + 2 + len(pato), rng)   # +period +volume
        for fila_u in u:
            if n_ok >= N_POR_COHORTE or n_intentos >= MAX_INTENTOS * N_POR_COHORTE:
                break
            n_intentos += 1
            valores = {p: NOMINALES[p] * (1 - VARIABILIDAD + 2 * VARIABILIDAD * fila_u[j])
                       for j, p in enumerate(base)}
            valores["driver_function/period"] = PERIODO_MIN + (PERIODO_MAX - PERIODO_MIN) * fila_u[len(base)]
            volumen_extra = VOLUMEN_VARIABILIDAD * (2 * fila_u[len(base) + 1] - 1)
            factores = {}
            for j, p in enumerate(pato):
                lo, hi = cohorte["patologia"][p]
                x = lo + (hi - lo) * fila_u[len(base) + 2 + j]
                if p == VOLUMEN:
                    volumen_extra += x                 # the volume is added
                else:
                    valores[p] *= x                    # the parameters are multiplied
                factores[p] = x

            try:
                v = simular(valores, volumen_extra)
            except Exception:
                v = None
            motivo = motivo_rechazo(v, cohorte, umbrales)

            fila = {"cohorte": nombre}
            fila.update({p.split("/")[-1]: valores[p] for p in NOMINALES})
            fila["Vol_total_mL"] = 1500.0 + volumen_extra
            fila.update({("volumen_extra_patologia_mL" if p == VOLUMEN else "factor_" + p.split("/")[-1]): f
                         for p, f in factores.items()})
            if v is not None:
                fila.update(v)
            if motivo is None:
                n_ok += 1
                fila = {"id": f"{nombre.upper()}_{n_ok:04d}", **fila}
                aceptados.append(fila)
                if n_ok % 25 == 0:
                    print(f"  {n_ok}/{N_POR_COHORTE} aceptados ({n_intentos} intentos, "
                          f"{time.time() - inicio:.0f} s)")
            else:
                fila["motivo"] = motivo
                descartados.append(fila)

    tasa = 100 * n_ok / max(n_intentos, 1)
    print(f"  -> {n_ok} pacientes aceptados de {n_intentos} candidatos ({tasa:.0f} %)")
    if n_ok < N_POR_COHORTE:
        print(f"  AVISO: no se llego a {N_POR_COHORTE}; revisa los rangos o el criterio de esta cohorte")

    # after the healthy cohort, compute the relative thresholds for the others
    if nombre == "sana":
        sanos = [f for f in aceptados if f["cohorte"] == "sana"]
        umbrales = {
            "PAI_p95_sanos": float(np.percentile([f["PAI_mmHg"] for f in sanos], 95)),
            "PVC_p95_sanos": float(np.percentile([f["PVC_mmHg"] for f in sanos], 95)),
            "GC_mediana_sanos": float(np.median([f["GC_Lmin"] for f in sanos])),
        }
        print("  Umbrales relativos:", {k: round(x, 3) for k, x in umbrales.items()})

    # save after each cohort (if something fails, what has been generated is not lost)
    guardar(aceptados, os.path.join(CARPETA_DATOS, f"cohorts_{VERSION}.csv"))
    guardar(descartados, os.path.join(CARPETA_DATOS, f"cohorts_{VERSION}_rejected.csv"))

guardar([{"umbral": k, "valor": x} for k, x in umbrales.items()],
        os.path.join(CARPETA_DATOS, f"cohorts_{VERSION}_thresholds.csv"))

# leave OpenCOR with the nominal values
sim.reset()
c = datos.constants()
for p, x in NOMINALES.items():
    c[p] = float(x)
c["driver_function/C"] = C_NOMINAL

print(f"\nTOTAL: {len(aceptados)} pacientes aceptados, {len(descartados)} descartados. "
      f"Tiempo: {(time.time() - inicio_total) / 60:.1f} min")
print(f"Resultados en {CARPETA_DATOS}")
