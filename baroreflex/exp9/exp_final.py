"""Check of the final configuration of the generators with the same patients (proxy):
left HF and HTN+HF: RV affected in 1/3 (x U(0.5-0.7)) and +600 mL; cardiogenic shock: in addition
baroreflex active (acute shock); distributive shock: HR +25 and R_sys x 0.8."""
import sys
from replicate import *
from exp_fc import correr_reflejo, CRITERIO as CRIT_SHOCK, FACTORES
d = pd.read_csv(BASE)
PAI_P95, PVC_P95 = 14.108, 7.433
IC_MED = {"H": 2.835, "M": 2.477}
CRIT = {"ic_fe_reducida": lambda c, m: (c.FE <= 40) & (c.PAS >= 90),
        "ic_fe_conservada": lambda c, m: (c.FE >= 50) & (c.PAI > PAI_P95) & (c.PAS >= 90),
        "hta_icfep": lambda c, m: ((c.PAS >= 140) | (c.PAD >= 90)) & (c.FE >= 50) & (c.PAI > PAI_P95) & (c.PAS >= 90),
        "hta_icfer": lambda c, m: ((c.PAS >= 140) | (c.PAD >= 90)) & (c.FE <= 40) & (c.PAS >= 90)}
PLAUS = lambda c: (c.PVC > 0) & (c.PVC < 30) & (c.PAI > 0) & (c.PAI < 40)
rng = np.random.default_rng(11)
def con_vd(m):
    m = m.copy()
    afect = rng.random(len(m)) < 1 / 3
    m["E_es_rvf"] = m.E_es_rvf * np.where(afect, rng.uniform(0.5, 0.7, len(m)), 1.0)
    m["Vol_total_mL"] = m.Vol_total_mL + 600 * m.factor_tamano
    m["volumen_extra_patologia_mL"] = m.volumen_extra_patologia_mL + 600
    return m
filas = []
for coh in CRIT:
    m = con_vd(d[d.cohorte == coh].sample(40, random_state=1).reset_index(drop=True))
    c = correr(m); ok = CRIT[coh](c, m) & PLAUS(c)
    filas.append({"cohorte": coh, "FC": c.FC.median(), "PAS": c.PAS.median(), "PVC": c.PVC.median(),
                  "PAI": c.PAI.median(), "IC": c.IC.median(), "FE": c.FE.median(),
                  "PVC>p95_%": 100 * (c.PVC > PVC_P95).mean(), "cumple_%": 100 * ok.mean()})
    print(filas[-1], flush=True)
# cardiogenic shock: RV + volume + reflex
m = d[d.cohorte == "shock_cardiogenico"].sample(40, random_state=1).reset_index(drop=True)
m = con_vd(m)
c = correr_reflejo(m, "shock_cardiogenico"); ok = CRIT_SHOCK["shock_cardiogenico"](c, m) & PLAUS(c)
filas.append({"cohorte": "shock_cardiogenico", "FC": c.FC.median(), "PAS": c.PAS.median(), "PVC": c.PVC.median(),
              "PAI": c.PAI.median(), "IC": c.IC.median(), "FE": c.FE.median(),
              "PVC>p95_%": 100 * (c.PVC > PVC_P95).mean(), "cumple_%": 100 * ok.mean()})
print(pd.DataFrame(filas).round(1).to_string(index=False))
