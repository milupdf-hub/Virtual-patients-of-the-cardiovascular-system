import sys
from replicate import *
d = pd.read_csv(BASE)
IC_MED = {"H": 2.835, "M": 2.477}; PAI_P95 = 14.108
if sys.argv[1] == "dist":
    m = d[d.cohorte == "shock_distributivo"].sample(40, random_state=1).reset_index(drop=True)
    filas = []
    for f in [0.8, 0.7]:
        x = m.copy(); x["period"] = 60 / (60 / m.period + 25); x["R_sys"] = m.R_sys * f
        c = correr(x)
        ok = (c.PAM < 65) & (c.IC >= m.sexo.map(IC_MED).to_numpy())
        filas.append({"variante": f"FC +25 y R_sys x{f}", "FC": c.FC.median(), "PAS": c.PAS.median(), "PAM": c.PAM.median(),
                      "IC": c.IC.median(), "PVC": c.PVC.median(), "cumple_%": 100 * ok.mean()})
    print(pd.DataFrame(filas).round(1).to_string(index=False))
else:
    CRIT = {"ic_fe_reducida": lambda c: (c.FE <= 40) & (c.PAS >= 90),
            "ic_fe_conservada": lambda c: (c.FE >= 50) & (c.PAI > PAI_P95) & (c.PAS >= 90),
            "shock_cardiogenico": lambda c: (c.PAS < 90) & (c.FE <= 40) & (c.IC < 2.2) & (c.PAI > PAI_P95)}
    bloques, et = [], []
    for coh in CRIT:
        m = d[d.cohorte == coh].sample(40, random_state=1)
        for var, (frv, ml) in {"VD x0,6 +600 mL": (0.6, 600), "VD x0,8 +600 mL": (0.8, 600)}.items():
            x = m.copy(); x["E_es_rvf"] = x.E_es_rvf * frv; x["Vol_total_mL"] = x.Vol_total_mL + ml * x.factor_tamano
            bloques.append(x); et += [(coh, var)] * len(x)
    todo = pd.concat(bloques, ignore_index=True)
    c = correr(todo); c["cohorte"] = [e[0] for e in et]; c["variante"] = [e[1] for e in et]
    filas = []
    for (coh, var), g in c.groupby(["cohorte", "variante"], sort=False):
        filas.append({"cohorte": coh, "variante": var, "PVC": g.PVC.median(), "PAI": g.PAI.median(), "IC": g.IC.median(),
                      "PAS": g.PAS.median(), "cumple_%": 100 * CRIT[coh](g).mean()})
    print(pd.DataFrame(filas).round(1).to_string(index=False))
