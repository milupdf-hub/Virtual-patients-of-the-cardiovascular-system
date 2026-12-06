"""
test_baroreflex.py: first test of the model with baroreflex in OpenCOR.

Run in the OpenCOR Python console:
    %run "/path/to/project/scripts/test_baroreflex.py"

Simulates 30 s of the nominal patient after removing 400 mL of blood at the start (sudden haemorrhage) and
saves data/test_baroreflex_opencor.csv to compare it with the Python version.
"""
import os
import time
import numpy as np
import opencor as oc

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEDML = os.path.join(RAIZ, "model", "smith_baroreflex.sedml")
SALIDA = os.path.join(RAIZ, "data", "test_baroreflex_opencor.csv")
QUITAR_ML = 400.0
VOLUMENES = ["left_ventricle/V_lv", "right_ventricle/V_rv", "aorta/V_ao",
             "vena_cava/V_vc", "pulmonary_artery/V_pa", "pulmonary_vein/V_pu"]

sim = oc.open_simulation(SEDML)
datos = sim.data()
datos.set_ending_point(30.0)
if hasattr(datos, "set_point_interval"):
    datos.set_point_interval(0.001)
print("Solver:", datos.ode_solver_name())

sim.reset()
s = datos.states()
total = sum(float(s[v]) for v in VOLUMENES)
escala = (total - QUITAR_ML) / total
for v in VOLUMENES:
    s[v] = float(s[v] * escala)
print(f"Volumen total: {total:.1f} mL -> {total - QUITAR_ML:.1f} mL")

t0 = time.time()
sim.run()
print(f"Simulación: {time.time() - t0:.1f} s")

r = sim.results()
st, al = r.states(), r.algebraic()
columnas = {
    "P_ao": np.asarray(al["aorta/P_ao"].values()),
    "T": np.asarray(al["barorreflejo/T"].values()),
    "k_R": np.asarray(al["barorreflejo/k_R"].values()),
    "dVu": np.asarray(al["barorreflejo/dVu"].values()),
    "V_lv": np.asarray(st["left_ventricle/V_lv"].values()),
}
columnas = {"time": np.arange(len(columnas["P_ao"])) * 0.001, **columnas}
os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
with open(SALIDA, "w") as f:
    f.write(",".join(columnas) + "\n")
    for fila in zip(*columnas.values()):
        f.write(",".join(f"{x:.10g}" for x in fila) + "\n")
print("Guardado:", SALIDA)

t, P = columnas["time"], columnas["P_ao"]
print(f"PAM 0-5 s: {P[t < 5].mean():.1f} mmHg | PAM 25-30 s: {P[t >= 25].mean():.1f} mmHg")
print(f"FC inicial: {60 / columnas['T'][0]:.1f} lpm | FC final: {60 / columnas['T'][-1]:.1f} lpm")
print(f"Venoconstricción al final: {columnas['dVu'][-1]:.1f} mL | k_R final: {columnas['k_R'][-1]:.3f}")
