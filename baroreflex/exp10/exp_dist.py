"""Fix 3 (26/11/2026): distributive shock with a diastolic pressure that is too low (DBP < 30 mmHg in a third).
Real patients (Hamzaoui 2010, n = 105, before noradrenaline): DBP <= 40 in 67, 41-48 in 30,
49-55 in 8; MAP 54 ± 8; CI 3.2 ± 1.0. The same 40 patients of the current v6 database (baseline HR +25 bpm),
with other ranges of systemic resistance and aortic stiffness."""
import os, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "exp9"))
from replicate import *

d = pd.read_csv(BASE)
IC_MED = {"H": 2.835, "M": 2.477}
crit = lambda c, m: (c.PAM < 65) & (c.IC >= m.sexo.map(IC_MED).to_numpy())


def variante(m, rango=None, f_ao=1.0):
    m2 = m.copy()
    f = m.factor_R_sys.to_numpy()
    if rango:
        g = (f - 0.28) / 0.20                       # position within the current range (0.28-0.48)
        m2["R_sys"] = m.R_sys / f * (rango[0] + g * (rango[1] - rango[0]))
    m2["E_es_ao"] = m.E_es_ao * f_ao
    return correr(m2)


VARIANTES = {"actual (R_sys x0,28-0,48)": dict(), "R_sys x0,32-0,50": dict(rango=(0.32, 0.50)),
             "R_sys x0,35-0,52": dict(rango=(0.35, 0.52)), "R_sys x0,30-0,48; aorta x0,8": dict(rango=(0.30, 0.48), f_ao=0.8),
             "R_sys x0,32-0,50; aorta x0,8": dict(rango=(0.32, 0.50), f_ao=0.8)}

if __name__ == "__main__":
    m = d[d.cohorte == "shock_distributivo"].sample(40, random_state=1).reset_index(drop=True)
    filas = []
    for nombre, kw in VARIANTES.items():
        t = time.time(); c = variante(m, **kw); ok = crit(c, m)
        filas.append({"variante": nombre, "FC": c.FC.median(), "PAS": c.PAS.median(), "PAD": c.PAD.median(),
                      "PAM": c.PAM.median(), "IC": c.IC.median(), "PVC": c.PVC.median(),
                      "PAD<30": int((c.PAD < 30).sum()), "PAD<=40": int((c.PAD <= 40).sum()), "cumple_%": 100 * ok.mean()})
        print(nombre, f"{time.time()-t:.0f} s", flush=True)
    print(pd.DataFrame(filas).round(1).to_string(index=False))
    print("Pacientes reales (Hamzaoui 2010): PAD <= 40 en el 64 %, PAM 54 ± 8, IC 3,2 ± 1,0; FC 105 (Dumas 2019)")
