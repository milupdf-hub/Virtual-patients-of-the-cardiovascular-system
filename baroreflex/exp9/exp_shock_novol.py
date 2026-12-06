"""Acute cardiogenic shock: reflex + RV in 1/3, WITHOUT the extra 600 mL (acute shock has no time to retain fluid)."""
from replicate import *
from exp_fc import correr_reflejo, CRITERIO
d = pd.read_csv(BASE)
rng = np.random.default_rng(11)
m = d[d.cohorte == "shock_cardiogenico"].sample(40, random_state=1).reset_index(drop=True).copy()
af = rng.random(len(m)) < 1 / 3
m["E_es_rvf"] = m.E_es_rvf * np.where(af, rng.uniform(0.5, 0.7, len(m)), 1.0)
c = correr_reflejo(m, "shock_cardiogenico")
ok = CRITERIO["shock_cardiogenico"](c, m) & (c.PAI < 40) & (c.PVC > 0)
print({"FC": c.FC.median(), "PAS": c.PAS.median(), "PAM": c.PAM.median(), "PVC": c.PVC.median(),
       "PVC_conVD": c.PVC[af].median(), "PAI": c.PAI.median(), "IC": c.IC.median(), "FE": c.FE.median(), "cumple_%": 100 * ok.mean()})
