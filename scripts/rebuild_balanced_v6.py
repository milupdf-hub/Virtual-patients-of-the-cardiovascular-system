"""
rebuild_balanced_v6.py
Rebuilds data/cohorts_v6_balanced*.csv WITHOUT OpenCOR (plain Python or the OpenCOR console):

    python scripts/rebuild_balanced_v6.py

The cohorts without a clinical grade are identical in the realistic and balanced modes, so they are copied
from the realistic version; from the balanced version only the cohorts with a grade are kept
(hypertension and aortic stenosis). Use it after regenerating cohorts in realistic mode
(for example, the fixes from the validation of 18/11/2026) and before merge_database_v6.py.
"""
import csv
import os
import shutil

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATOS = os.path.join(RAIZ, "data")
CON_GRADO = {"hipertension", "estenosis_aortica"}
ORDEN = ["sana", "hipertension", "ic_fe_reducida", "ic_fe_conservada", "ic_derecha", "hipertension_pulmonar",
         "estenosis_aortica", "shock_cardiogenico", "shock_distributivo", "hemorragia_compensada",
         "shock_hemorragico", "estenosis_mitral"]


def leer(nombre):
    with open(os.path.join(DATOS, nombre), newline="") as fh:
        return list(csv.DictReader(fh))


def guardar(filas, nombre):
    columnas = []
    for f in filas:
        columnas += [k for k in f if k not in columnas]
    filas = sorted(filas, key=lambda f: ORDEN.index(f["cohorte"]) if f["cohorte"] in ORDEN else 99)
    with open(os.path.join(DATOS, nombre), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=columnas, restval="")
        w.writeheader()
        w.writerows(filas)


for sufijo in ["", "_rejected"]:
    realista = leer(f"cohorts_v6_realistic{sufijo}.csv")
    equilibrado = leer(f"cohorts_v6_balanced{sufijo}.csv")
    filas = [f for f in equilibrado if f["cohorte"] in CON_GRADO]
    if not sufijo:                     # the rejected candidates of the copied cohorts are not copied (as in the generator)
        filas = [f for f in realista if f["cohorte"] not in CON_GRADO] + filas
    guardar(filas, f"cohorts_v6_balanced{sufijo}.csv")
    cuenta = {}
    for f in filas:
        cuenta[f["cohorte"]] = cuenta.get(f["cohorte"], 0) + 1
    print(f"cohorts_v6_balanced{sufijo}.csv: {len(filas)} filas {cuenta if not sufijo else ''}")
shutil.copyfile(os.path.join(DATOS, "cohorts_v6_realistic_thresholds.csv"),
                os.path.join(DATOS, "cohorts_v6_balanced_thresholds.csv"))
print("Umbrales copiados de la version realista.")
