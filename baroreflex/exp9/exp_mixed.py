"""Proposal with the real frequency of RV dysfunction (~1 in 3): a third with E_es_rvf x U(0.5-0.7),
the rest unchanged, and +600 mL for everyone."""
from replicate import *
d = pd.read_csv(BASE)
PAI_P95 = 14.108
CRIT = {"ic_fe_reducida": lambda c: (c.FE <= 40) & (c.PAS >= 90),
        "ic_fe_conservada": lambda c: (c.FE >= 50) & (c.PAI > PAI_P95) & (c.PAS >= 90),
        "shock_cardiogenico": lambda c: (c.PAS < 90) & (c.FE <= 40) & (c.IC < 2.2) & (c.PAI > PAI_P95)}
rng = np.random.default_rng(7)
bloques, et, vd = [], [], []
for coh in CRIT:
    m = d[d.cohorte == coh].sample(40, random_state=1).copy()
    con_vd = rng.random(len(m)) < 1 / 3
    f = np.where(con_vd, rng.uniform(0.5, 0.7, len(m)), 1.0)
    m["E_es_rvf"] = m.E_es_rvf * f
    m["Vol_total_mL"] = m.Vol_total_mL + 600 * m.factor_tamano
    bloques.append(m); et += [coh] * len(m); vd += list(con_vd)
todo = pd.concat(bloques, ignore_index=True)
c = correr(todo); c["cohorte"] = et; c["con_vd"] = vd
filas = []
for coh, g in c.groupby("cohorte", sort=False):
    filas.append({"cohorte": coh, "PVC_todos": g.PVC.median(), "PVC_con_VD": g[g.con_vd].PVC.median(),
                  "PVC_sin_VD": g[~g.con_vd].PVC.median(), "PAI": g.PAI.median(), "IC": g.IC.median(),
                  "PAS": g.PAS.median(), "n_con_VD": int(g.con_vd.sum()), "cumple_%": 100 * CRIT[coh](g).mean()})
print(pd.DataFrame(filas).round(1).to_string(index=False))
