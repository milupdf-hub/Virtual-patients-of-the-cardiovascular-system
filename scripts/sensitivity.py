"""
sensitivity.py
"One parameter at a time" sensitivity analysis of the model of Smith et al. (2004).
Run from the OpenCOR Python console:

    %run "/path/to/project/scripts/sensitivity.py"

For each parameter in the PARAMETROS list and each factor in FACTORES:
  1. goes back to the initial conditions and the nominal values,
  2. multiplies that parameter by the factor (the others stay nominal),
  3. simulates DURACION seconds,
  4. computes the clinical variables over the last N_LATIDOS beats.
Saves one row per simulation in data/sensitivity.csv.

Note on heart rate: when 'period' changes, 'C' is also scaled
(instant of peak contraction, nominal = period/2), so that the contraction
stays centred in the beat.

Note: the CellML labels the pressures in "kPa", but the values are mmHg.
"""

import csv
import math
import os
import time

import numpy as np
import opencor as oc

# ---------------------------------------------------------------- CONFIGURATION
# Choose the experiment:
#   "general"   -> the 12 parameters at 50, 75, 125 and 150 %   (data/sensitivity.csv)
#   "estenosis" -> only R_av with large factors                 (data/sensitivity_stenosis.csv)
EXPERIMENTO = "estenosis"

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEDML = os.path.join(RAIZ, "model", "smith_chase_continuous.sedml")

DURACION = 60.0
N_LATIDOS = 5
TOL_ESTABLE = 0.5            # mmHg of maximum variation of SBP between the last beats

# name in OpenCOR : description
TODOS_LOS_PARAMETROS = {
    "lvf_calculator/E_es_lvf":   "Contractilidad VI",
    "rvf_calculator/E_es_rvf":   "Contractilidad VD",
    "lvf_calculator/P_0_lvf":    "Rigidez diastolica VI (P_0)",
    "lvf_calculator/lambda_lvf": "Rigidez diastolica VI (lambda)",
    "heart_parameters/R_sys":    "Resistencia sistemica",
    "heart_parameters/R_pul":    "Resistencia pulmonar",
    "heart_parameters/R_av":     "Resistencia valvula aortica",
    "heart_parameters/R_mt":     "Resistencia valvula mitral",
    "aorta/E_es_ao":             "Elastancia aorta",
    "vena_cava/E_es_vc":         "Elastancia vena cava",
    "pulmonary_artery/E_es_pa":  "Elastancia arteria pulmonar",
    "driver_function/period":    "Periodo cardiaco (FC)",
}

# Nominal values of the CellML (smith_chase_nokes_shaw_wake_2004)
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
    "driver_function/C": 0.375,
}

if EXPERIMENTO == "general":
    PARAMETROS = TODOS_LOS_PARAMETROS
    FACTORES = [0.5, 0.75, 1.25, 1.5]          # the nominal (1.0) is simulated only once
    SALIDA = os.path.join(RAIZ, "data", "sensitivity.csv")
elif EXPERIMENTO == "estenosis":
    PARAMETROS = {"heart_parameters/R_av": TODOS_LOS_PARAMETROS["heart_parameters/R_av"]}
    FACTORES = [2, 3, 4, 5, 6, 7, 8, 10, 15, 20, 30, 40]
    SALIDA = os.path.join(RAIZ, "data", "sensitivity_stenosis.csv")
else:
    raise ValueError(f"EXPERIMENTO desconocido: {EXPERIMENTO}")


# ---------------------------------------------------------------- FUNCTIONS
def latidos_finales(x, t, periodo):
    """Returns a list with the values of x in each of the last N_LATIDOS complete beats."""
    indice = np.floor(t / periodo + 1e-9).astype(int)
    ultimo_completo = indice[-1] - 1          # the last beat may be incomplete
    return [x[indice == k] for k in range(ultimo_completo - N_LATIDOS + 1, ultimo_completo + 1)]


def variables_clinicas(res, periodo, dt):
    V_lv = np.asarray(res.states()["left_ventricle/V_lv"].values())
    P_ao = np.asarray(res.algebraic()["aorta/P_ao"].values())
    P_vc = np.asarray(res.algebraic()["vena_cava/P_vc"].values())
    P_pa = np.asarray(res.algebraic()["pulmonary_artery/P_pa"].values())
    P_pu = np.asarray(res.algebraic()["pulmonary_vein/P_pu"].values())
    P_lv = np.asarray(res.algebraic()["left_ventricle/P_lv"].values())
    Q_av = np.asarray(res.states()["flow/Q_av"].values())
    t = np.arange(len(V_lv)) * dt

    if not np.all(np.isfinite(V_lv)) or not np.all(np.isfinite(P_ao)):
        raise ValueError("la simulacion ha producido valores no finitos (NaN/inf)")

    V = latidos_finales(V_lv, t, periodo)
    A = latidos_finales(P_ao, t, periodo)
    L = latidos_finales(P_lv, t, periodo)
    Q = latidos_finales(Q_av, t, periodo)
    edv = np.array([v.max() for v in V])
    esv = np.array([v.min() for v in V])
    vs = edv - esv
    pas = np.array([a.max() for a in A])
    fc = 60.0 / periodo

    return {
        "PAS_mmHg": pas.mean(),
        "PAD_mmHg": np.mean([a.min() for a in A]),
        "PAM_mmHg": np.mean([a.mean() for a in A]),
        "EDV_mL": edv.mean(),
        "ESV_mL": esv.mean(),
        "VS_mL": vs.mean(),
        "FE_pct": (100 * vs / edv).mean(),
        "FC_lpm": fc,
        "GC_Lmin": vs.mean() * fc / 1000,
        "PVC_mmHg": np.mean([p.mean() for p in latidos_finales(P_vc, t, periodo)]),
        "PAPs_mmHg": np.mean([p.max() for p in latidos_finales(P_pa, t, periodo)]),
        "PAPd_mmHg": np.mean([p.min() for p in latidos_finales(P_pa, t, periodo)]),
        # Pulmonary vein pressure: approximates the left atrial pressure
        "PAI_mmHg": np.mean([p.mean() for p in latidos_finales(P_pu, t, periodo)]),
        # Left ventricle - aorta gradient during ejection (marker of aortic stenosis):
        # maximum and mean (usual clinical criterion: severe stenosis if the mean gradient >= 40 mmHg)
        # (NaN if the aortic valve never opens: the ventricle fails to eject)
        "Grad_Ao_max_mmHg": np.mean([(lv - ao)[q > 1].max() if (q > 1).any() else np.nan
                                     for lv, ao, q in zip(L, A, Q)]),
        "Grad_Ao_medio_mmHg": np.mean([(lv - ao)[q > 1].mean() if (q > 1).any() else np.nan
                                       for lv, ao, q in zip(L, A, Q)]),
        "Q_av_max_mLs": np.mean([q.max() for q in Q]),
        "var_PAS_mmHg": pas.max() - pas.min(),
    }


# ---------------------------------------------------------------- PROGRAM
sim = oc.open_simulation(SEDML)
datos = sim.data()
datos.set_ending_point(DURACION)
dt = datos.point_interval()

# ALL parameters are ALWAYS restored to their nominal CellML values,
# even if a previous run of the script left them modified in OpenCOR.
nominales = dict(NOMINALES)
actuales = {p: float(datos.constants()[p]) for p in nominales}
distintos = {p: v for p, v in actuales.items() if abs(v - nominales[p]) > 1e-12}
if distintos:
    print("Aviso: OpenCOR tenia parametros modificados de una ejecucion anterior; se restauran:")
    for p, v in distintos.items():
        print(f"   {p}: {v} -> {nominales[p]}")
    print()

experimentos = [("nominal", None, 1.0)] + [(p, p, f) for p in PARAMETROS for f in FACTORES]
print(f"{len(experimentos)} simulaciones de {DURACION:.0f} s\n")

filas = []
inicio_total = time.time()
for i, (etiqueta, param, factor) in enumerate(experimentos, 1):
    sim.reset()
    c = datos.constants()
    for nombre, valor in nominales.items():
        c[nombre] = float(valor)
    if param is not None:
        c[param] = float(nominales[param] * factor)
        if param == "driver_function/period":            # keep the contraction centred
            c["driver_function/C"] = float(nominales["driver_function/C"] * factor)
    if hasattr(sim, "clear_results"):
        sim.clear_results()

    fila = {
        "parametro": "nominal" if param is None else param.split("/")[-1],
        "descripcion": "Valores nominales" if param is None else PARAMETROS[param],
        "factor": factor,
        "valor": float("nan") if param is None else c[param],
    }
    try:
        sim.run()
        clin = variables_clinicas(sim.results(), c["driver_function/period"], dt)
        fila.update(clin)
        fila["estable"] = clin["var_PAS_mmHg"] < TOL_ESTABLE
        fila["ok"] = True
        resumen = (f"PAS/PAD {clin['PAS_mmHg']:6.1f}/{clin['PAD_mmHg']:5.1f}  "
                   f"FE {clin['FE_pct']:5.1f} %  GC {clin['GC_Lmin']:4.2f}  "
                   f"Grad.med {clin['Grad_Ao_medio_mmHg']:5.1f}  "
                   f"{'estable' if fila['estable'] else 'NO ESTABLE'}")
    except Exception as e:                                # a failed simulation does not stop the rest
        fila["ok"] = False
        fila["estable"] = False
        fila["error"] = str(e)[:120]
        resumen = f"FALLO: {fila['error']}"
    filas.append(fila)
    print(f"[{i:2d}/{len(experimentos)}] {fila['parametro']:10s} x{factor:<4}  {resumen}")

# leave OpenCOR with the nominal values at the end
sim.reset()
c = datos.constants()
for nombre, valor in nominales.items():
    c[nombre] = float(valor)

# all rows with the same columns
columnas = []
for f in filas:
    for k in f:
        if k not in columnas:
            columnas.append(k)
os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
with open(SALIDA, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=columnas, restval="")
    w.writeheader()
    w.writerows(filas)

n_ok = sum(f["ok"] for f in filas)
n_est = sum(f["estable"] for f in filas)
print(f"\n{n_ok}/{len(filas)} simulaciones correctas, {n_est} estables. "
      f"Tiempo total: {time.time() - inicio_total:.0f} s")
print(f"Resultados en {SALIDA}")
