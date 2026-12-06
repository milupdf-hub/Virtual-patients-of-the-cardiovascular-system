"""Fix 1: low CVP in left HF and cardiogenic shock. The same patients, different variants."""
import time
from replicate import *
d = pd.read_csv(BASE)
PAI_P95 = 14.108
CRITERIO = {
    "ic_fe_reducida": lambda c: (c.FE <= 40) & (c.PAS >= 90),
    "ic_fe_conservada": lambda c: (c.FE >= 50) & (c.PAI > PAI_P95) & (c.PAS >= 90),
    "shock_cardiogenico": lambda c: (c.PAS < 90) & (c.FE <= 40) & (c.IC < 2.2) & (c.PAI > PAI_P95),
}
VARIANTES = {   # name: (factor on E_es_rvf, extra mL for the reference patient)
    "actual": (1.0, 0), "VD x0,7": (0.7, 0), "VD x0,5": (0.5, 0),
    "+400 mL": (1.0, 400), "+800 mL": (1.0, 800), "VD x0,7 +400 mL": (0.7, 400),
}
bloques, etiquetas = [], []
for coh in CRITERIO:
    m = d[d.cohorte == coh].sample(40, random_state=1)
    for var, (f_rv, ml) in VARIANTES.items():
        x = m.copy()
        x["E_es_rvf"] = x.E_es_rvf * f_rv
        x["Vol_total_mL"] = x.Vol_total_mL + ml * x.factor_tamano
        bloques.append(x); etiquetas += [(coh, var)] * len(x)
todo = pd.concat(bloques, ignore_index=True)
t = time.time()
c = pd.concat([correr(todo.iloc[i:i + 240], duracion=60.0, guardar=2) for i in range(0, len(todo), 240)],
              ignore_index=True)
print(f"{len(todo)} simulaciones en {time.time()-t:.0f} s")
c["cohorte"] = [e[0] for e in etiquetas]; c["variante"] = [e[1] for e in etiquetas]
filas = []
for (coh, var), g in c.groupby(["cohorte", "variante"], sort=False):
    ok = CRITERIO[coh](g) & np.isfinite(g.PAS)
    filas.append({"cohorte": coh, "variante": var, "PVC": g.PVC.median(), "PAI": g.PAI.median(),
                  "PAPm": g.PAPm.median(), "IC": g.IC.median(), "PAS": g.PAS.median(), "FE": g.FE.median(),
                  "cumple_%": 100 * ok.mean()})
print(pd.DataFrame(filas).round(1).to_string(index=False))
