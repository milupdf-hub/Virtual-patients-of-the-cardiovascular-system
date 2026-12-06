"""
calibration_v3.py
Calibration sweeps for the new cohorts of version 3. Run in the OpenCOR
Python console:

    %run "/path/to/project/scripts/calibration_v3.py"

Goal: find the parameter ranges of each new cohort before generating it.
  1. Mitral stenosis ......... R_mt x 2-16          (mean mitral gradient)
  2. Hypovolaemic shock ...... volume -100 to -600 mL
  3. Distributive shock ...... R_sys x 0.3-0.6
  4. Cardiogenic shock ....... E_es_lvf x 0.10-0.25, with and without +500 mL
  5. Severe HFpEF ............ how much volume it needs to avoid a negative CVP

Volume: if blood is ADDED, it goes to the vena cava (as in v2); if it is REMOVED, it is reduced
proportionally in the 6 compartments (the vena cava only has ~330 mL and would become negative).

Result: data/calibration_v3.csv (one row per simulation).
Note: the CellML labels the pressures in "kPa", but the values are mmHg.
"""

import csv
import os
import time

import numpy as np
import opencor as oc

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEDML = os.path.join(RAIZ, "model", "smith_chase_continuous.sedml")
SALIDA = os.path.join(RAIZ, "data", "calibration_v3.csv")

DURACION = 60.0
N_LATIDOS = 5
TOL_ESTABLE = 0.5

NOMINALES = {
    "lvf_calculator/E_es_lvf": 2.8798, "rvf_calculator/E_es_rvf": 0.585,
    "lvf_calculator/P_0_lvf": 0.1203, "lvf_calculator/lambda_lvf": 0.033,
    "heart_parameters/R_sys": 1.0889, "heart_parameters/R_pul": 0.1552,
    "heart_parameters/R_av": 0.018, "heart_parameters/R_mt": 0.0158,
    "aorta/E_es_ao": 0.6913, "vena_cava/E_es_vc": 0.0059,
    "pulmonary_artery/E_es_pa": 0.369, "driver_function/period": 0.75,
    "driver_function/C": 0.375,
}
VOLUMENES = ["left_ventricle/V_lv", "right_ventricle/V_rv", "aorta/V_ao",
             "vena_cava/V_vc", "pulmonary_artery/V_pa", "pulmonary_vein/V_pu"]

RMT = "heart_parameters/R_mt"
RSYS = "heart_parameters/R_sys"
EES = "lvf_calculator/E_es_lvf"
LAM = "lvf_calculator/lambda_lvf"
P0 = "lvf_calculator/P_0_lvf"

# (group, label, {parameter: factor}, extra volume in mL)
EXPERIMENTOS = [("nominal", "nominal", {}, 0)]
EXPERIMENTOS += [("estenosis_mitral", f"R_mt x{f}", {RMT: f}, 0) for f in [2, 4, 6, 8, 10, 12, 16]]
EXPERIMENTOS += [("shock_hipovolemico", f"vol {v} mL", {}, v) for v in [-100, -200, -300, -400, -500, -600]]
EXPERIMENTOS += [("shock_distributivo", f"R_sys x{f}", {RSYS: f}, 0) for f in [0.3, 0.4, 0.5, 0.6]]
EXPERIMENTOS += [("shock_cardiogenico", f"E_es_lvf x{f} vol +{v}", {EES: f}, v)
                 for v in [0, 500] for f in [0.10, 0.15, 0.20, 0.25]]
EXPERIMENTOS += [("icfep_grave", f"lambda x2 P_0 x2 vol +{v}", {LAM: 2.0, P0: 2.0, RSYS: 1.15}, v)
                 for v in [600, 900, 1200, 1500]]


def latidos_finales(x, t, periodo):
    indice = np.floor(t / periodo + 1e-9).astype(int)
    ultimo = indice[-1] - 1
    return [x[indice == k] for k in range(ultimo - N_LATIDOS + 1, ultimo + 1)]


def media_en(dif, flujo):
    """Mean of 'dif' in each beat while the valve is open (flow > 1 mL/s)."""
    return np.mean([d[q > 1].mean() if (q > 1).any() else np.nan for d, q in zip(dif, flujo)])


def variables_clinicas(res, periodo, dt):
    s, a = res.states(), res.algebraic()
    x = {k: np.asarray(v.values()) for k, v in [
        ("V_lv", s["left_ventricle/V_lv"]), ("Q_av", s["flow/Q_av"]), ("Q_mt", s["flow/Q_mt"]),
        ("P_ao", a["aorta/P_ao"]), ("P_lv", a["left_ventricle/P_lv"]), ("P_vc", a["vena_cava/P_vc"]),
        ("P_pa", a["pulmonary_artery/P_pa"]), ("P_pu", a["pulmonary_vein/P_pu"])]}
    if not (np.all(np.isfinite(x["V_lv"])) and np.all(np.isfinite(x["P_ao"]))):
        raise ValueError("valores no finitos (NaN/inf)")
    t = np.arange(len(x["V_lv"])) * dt
    L = {k: latidos_finales(v, t, periodo) for k, v in x.items()}
    edv = np.array([v.max() for v in L["V_lv"]])
    esv = np.array([v.min() for v in L["V_lv"]])
    vs = edv - esv
    pas = np.array([p.max() for p in L["P_ao"]])
    fc = 60.0 / periodo
    return {
        "PAS_mmHg": pas.mean(), "PAD_mmHg": np.mean([p.min() for p in L["P_ao"]]),
        "PAM_mmHg": np.mean([p.mean() for p in L["P_ao"]]),
        "EDV_mL": edv.mean(), "ESV_mL": esv.mean(), "VS_mL": vs.mean(),
        "FE_pct": (100 * vs / edv).mean(), "FC_lpm": fc, "GC_Lmin": vs.mean() * fc / 1000,
        "PVC_mmHg": np.mean([p.mean() for p in L["P_vc"]]),
        "PAPm_mmHg": np.mean([p.mean() for p in L["P_pa"]]),
        "PAI_mmHg": np.mean([p.mean() for p in L["P_pu"]]),
        "Grad_Ao_medio_mmHg": media_en([lv - ao for lv, ao in zip(L["P_lv"], L["P_ao"])], L["Q_av"]),
        "Grad_Mi_medio_mmHg": media_en([pu - lv for pu, lv in zip(L["P_pu"], L["P_lv"])], L["Q_mt"]),
        "var_PAS_mmHg": pas.max() - pas.min(),
    }


def aplicar_volumen(datos, extra):
    s = datos.states()
    if extra >= 0:
        s["vena_cava/V_vc"] = float(s["vena_cava/V_vc"] + extra)
    else:
        total = sum(float(s[v]) for v in VOLUMENES)
        escala = (total + extra) / total
        for v in VOLUMENES:
            s[v] = float(s[v] * escala)


sim = oc.open_simulation(SEDML)
datos = sim.data()
datos.set_ending_point(DURACION)
dt = datos.point_interval()

filas, inicio = [], time.time()
print(f"{len(EXPERIMENTOS)} simulaciones de {DURACION:.0f} s\n")
for i, (grupo, etiqueta, factores, extra) in enumerate(EXPERIMENTOS, 1):
    sim.reset()
    c = datos.constants()
    for p, v in NOMINALES.items():
        c[p] = float(v)
    for p, f in factores.items():
        c[p] = float(NOMINALES[p] * f)
    aplicar_volumen(datos, extra)
    if hasattr(sim, "clear_results"):
        sim.clear_results()

    fila = {"grupo": grupo, "experimento": etiqueta, "volumen_extra_mL": extra,
            **{"factor_" + p.split("/")[-1]: f for p, f in factores.items()}}
    try:
        sim.run()
        v = variables_clinicas(sim.results(), NOMINALES["driver_function/period"], dt)
        fila.update(v)
        fila["estable"] = v["var_PAS_mmHg"] < TOL_ESTABLE
        txt = (f"PAS/PAD {v['PAS_mmHg']:6.1f}/{v['PAD_mmHg']:5.1f} PAM {v['PAM_mmHg']:5.1f}  "
               f"FE {v['FE_pct']:5.1f}  GC {v['GC_Lmin']:4.2f}  PVC {v['PVC_mmHg']:5.2f}  "
               f"PAI {v['PAI_mmHg']:5.2f}  GradMi {v['Grad_Mi_medio_mmHg']:5.1f}  "
               f"{'estable' if fila['estable'] else 'NO ESTABLE'}")
    except Exception as e:
        fila["estable"] = False
        fila["error"] = str(e)[:120]
        txt = f"FALLO: {fila['error']}"
    filas.append(fila)
    print(f"[{i:2d}/{len(EXPERIMENTOS)}] {etiqueta:30s} {txt}")

# leave OpenCOR in its nominal state
sim.reset()
c = datos.constants()
for p, v in NOMINALES.items():
    c[p] = float(v)

columnas = []
for f in filas:
    columnas += [k for k in f if k not in columnas]
os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
with open(SALIDA, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=columnas, restval="")
    w.writeheader()
    w.writerows(filas)
print(f"\nTerminado en {time.time() - inicio:.0f} s. Resultados en {SALIDA}")
