"""Fix 2: no tachycardia in cardiogenic and distributive shock. The same patients, three variants:
   current (reflex at rest), baseline HR +25 bpm, and acute shock with the baroreflex active
   (as in the haemorrhages: reflex calibrated with the person before the shock)."""
import time
from replicate import *
from baro_ursino import calibrar, medias
d = pd.read_csv(BASE)
IC_MED = {"H": 2.835, "M": 2.477}
PAI_P95 = 14.108
CRITERIO = {
    "shock_cardiogenico": lambda c, m: (c.PAS < 90) & (c.FE <= 40) & (c.IC < 2.2) & (c.PAI > PAI_P95),
    "shock_distributivo": lambda c, m: (c.PAM < 65) & (c.IC >= m.sexo.map(IC_MED).to_numpy()),
}
FACTORES = {"shock_cardiogenico": [("E_es_lvf", "factor_E_es_lvf"), ("R_sys", "factor_R_sys")],
            "shock_distributivo": [("R_sys", "factor_R_sys")]}

def correr_reflejo(m, coh):
    s = m.factor_tamano.to_numpy()
    p_post = parametros(m)
    p_pre = dict(p_post)
    for k, col in FACTORES[coh]:
        p_pre[k] = p_post[k] / m[col].fillna(1.0).to_numpy()
    vol_pato = m.volumen_extra_patologia_mL.fillna(0).to_numpy() * s
    vol_pre = m.Vol_total_mL.to_numpy() - vol_pato
    u = {k: U[k] * s for k in ["Vusv_0", "Vuev_0", "G_Vusv", "G_Vuev"]}
    with np.errstate(all="ignore"):
        a = simular(p=p_pre, sw=APAGADO, y0=estado_inicial(vol_pre), duracion=30, guardar_cada=5)
        pam = np.array([x["PAM"] for x in medias(a, 20, 30)])
        y0, r0 = calibrar(p=p_pre, u={**u, "P_n": pam}, y_smith=a["y_final"][:10], duracion=40)
        y0[5] += vol_pato                       # fluid retention of the disease (as in the generator)
        r = simular(p=p_post, u={**u, "P_n": pam}, y0=y0, r0=r0, duracion=112, guardar_cada=5000)
        r = simular(p=p_post, u={**u, "P_n": pam}, y0=r["y_final"], r0=r0, duracion=8, guardar_cada=2)
    c = clinicas(r)
    c["IC"] = c.GC / m.superficie_m2.to_numpy()
    c["PAM_antes"] = pam
    return c

def principal():
  filas, todos = [], []
  for coh in CRITERIO:
      m = d[d.cohorte == coh].sample(40, random_state=1).reset_index(drop=True)
      t = time.time()
      var = {"actual": correr(m)}
      m2 = m.copy(); m2["period"] = 60 / (60 / m.period + 25)
      var["FC de base +25 lpm"] = correr(m2)
      var["reflejo activo (shock agudo)"] = correr_reflejo(m, coh)
      print(coh, f"{time.time()-t:.0f} s", flush=True)
      for nombre, c in var.items():
          ok = CRITERIO[coh](c, m) & np.isfinite(c.PAS)
          c2 = c.assign(cohorte=coh, variante=nombre, cumple=ok.to_numpy()); todos.append(c2)
          filas.append({"cohorte": coh, "variante": nombre, "FC": c.FC.median(), "PAS": c.PAS.median(),
                        "PAM": c.PAM.median(), "IC": c.IC.median(), "FE": c.FE.median(), "PVC": c.PVC.median(),
                        "PAI": c.PAI.median(), "cumple_%": 100 * ok.mean()})
  pd.concat(todos).to_csv("exp_fc.csv", index=False)
  print(pd.DataFrame(filas).round(1).to_string(index=False))

if __name__ == "__main__":
    principal()
