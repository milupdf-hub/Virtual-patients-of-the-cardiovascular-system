"""
generate_patients.py
Generates virtual patients with the model of Smith et al. (2004) from the OpenCOR Python console.

Usage (in the OpenCOR Python Console):
    %run "/path/to/project/scripts/generate_patients.py"

For each patient: goes back to the initial state, applies the parameter changes,
simulates DURACION seconds, computes the clinical variables over the last
N_LATIDOS beats and saves ONE row per patient in a CSV.

Note: the CellML labels the pressures in "kPa", but the values are mmHg.
"""

import csv
import os
import time

import numpy as np
import opencor as oc

# ---------------------------------------------------------------- CONFIGURATION
CARPETA = os.path.expanduser("~/Downloads")
SEDML = os.path.join(CARPETA, "smith_chase_continuous.sedml")
SALIDA = os.path.join(CARPETA, "cohorte_prueba.csv")

DURACION = 60.0        # simulated seconds per patient
N_LATIDOS = 5          # final beats used for the clinical variables
TOL_ESTABLE = 0.5      # mmHg: maximum variation of SBP between those beats

# Each patient: an identifier and the parameters that change,
# expressed as a FACTOR with respect to the nominal value (2.0 = double).
PACIENTES = [
    {"id": "nominal", "cambios": {}},
    {"id": "hipertension_Rsys_x2", "cambios": {"heart_parameters/R_sys": 2.0}},
    {"id": "insuficiencia_Ees_lvf_x0.5", "cambios": {"lvf_calculator/E_es_lvf": 0.5}},
]


# ---------------------------------------------------------------- FUNCTIONS
def ultimos_latidos(x, n_por_latido):
    """Returns the last N_LATIDOS beats as a matrix (beats x points)."""
    x = np.asarray(x)
    return x[-(N_LATIDOS * n_por_latido + 1):-1].reshape(N_LATIDOS, n_por_latido)


def variables_clinicas(res, periodo, dt):
    """Computes the clinical variables from the results of a simulation."""
    n = int(round(periodo / dt))
    V_lv = ultimos_latidos(res.states()["left_ventricle/V_lv"].values(), n)
    P_ao = ultimos_latidos(res.algebraic()["aorta/P_ao"].values(), n)
    P_vc = ultimos_latidos(res.algebraic()["vena_cava/P_vc"].values(), n)
    P_pa = ultimos_latidos(res.algebraic()["pulmonary_artery/P_pa"].values(), n)

    edv, esv = V_lv.max(axis=1), V_lv.min(axis=1)
    vs = edv - esv
    pas_por_latido = P_ao.max(axis=1)
    fc = 60.0 / periodo

    return {
        "PAS_mmHg": pas_por_latido.mean(),
        "PAD_mmHg": P_ao.min(axis=1).mean(),
        "PAM_mmHg": P_ao.mean(),
        "EDV_mL": edv.mean(),
        "ESV_mL": esv.mean(),
        "VS_mL": vs.mean(),
        "FE_pct": (100 * vs / edv).mean(),
        "FC_lpm": fc,
        "GC_Lmin": vs.mean() * fc / 1000,
        "PVC_mmHg": P_vc.mean(),
        "PAPs_mmHg": P_pa.max(axis=1).mean(),
        "PAPd_mmHg": P_pa.min(axis=1).mean(),
        # Equilibrium check: how much SBP varies between the last beats
        "var_PAS_mmHg": pas_por_latido.max() - pas_por_latido.min(),
    }


# ---------------------------------------------------------------- PROGRAM
sim = oc.open_simulation(SEDML)
datos = sim.data()
datos.set_ending_point(DURACION)
dt = datos.point_interval()

parametros_variados = sorted({p for pac in PACIENTES for p in pac["cambios"]})
# Nominal values (as float numbers) of the parameters we are going to vary
nominales = {p: float(datos.constants()[p]) for p in parametros_variados}

filas = []
for pac in PACIENTES:
    inicio = time.time()

    sim.reset()                                   # go back to the initial conditions
    constantes = datos.constants()
    for nombre, valor in nominales.items():       # restore the varied parameters
        constantes[nombre] = float(valor)
    for nombre, factor in pac["cambios"].items(): # apply the patient's changes
        constantes[nombre] = float(nominales[nombre] * factor)
    if hasattr(sim, "clear_results"):
        sim.clear_results()

    sim.run()
    clin = variables_clinicas(sim.results(), constantes["driver_function/period"], dt)

    fila = {"id": pac["id"]}
    fila.update({p.split("/")[-1]: constantes[p] for p in parametros_variados})
    fila.update(clin)
    fila["estable"] = clin["var_PAS_mmHg"] < TOL_ESTABLE
    fila["tiempo_s"] = time.time() - inicio
    filas.append(fila)

    print(f"{pac['id']:30s} PAS/PAD = {clin['PAS_mmHg']:6.1f}/{clin['PAD_mmHg']:6.1f} mmHg  "
          f"FE = {clin['FE_pct']:5.1f} %  GC = {clin['GC_Lmin']:4.2f} L/min  "
          f"estable = {fila['estable']}")

with open(SALIDA, "w", newline="") as f:
    escritor = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
    escritor.writeheader()
    escritor.writerows(filas)

print(f"\n{len(filas)} pacientes guardados en {SALIDA}")
