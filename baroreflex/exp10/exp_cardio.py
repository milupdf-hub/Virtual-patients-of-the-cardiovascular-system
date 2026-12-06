"""Fix 2 (26/11/2026): cardiogenic shock with a very low CVP (4 versus 14 mmHg) and an EF that is too
low (EF < 15 % in a third). The same 40 patients of the v6 database from before the fixes (RV untouched),
simulated as acute shock with the baroreflex active (as in the current generator), with variants of
the LV contractility and of how many patients have an affected RV."""
import os, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "exp9"))
from replicate import *
from baro_ursino import calibrar, medias

AQUI = os.path.dirname(os.path.abspath(__file__))   # (replicate.py also defines AQUI)
d = pd.read_csv(os.path.join(AQUI, "base_v6_antes_arreglos.csv"))
PAI_P95 = 14.108
crit = lambda c: (c.PAS < 90) & (c.FE <= 40) & (c.IC < 2.2) & (c.PAI > PAI_P95)


def correr(m, ees_rango=None, vd_frac=1/3, vd_rango=(0.5, 0.7), vol_extra=0.0, semilla=1):
    rng = np.random.default_rng(semilla)
    n = len(m); s = m.factor_tamano.to_numpy()
    p_post = parametros(m)
    p_pre = dict(p_post)
    f_ees = m.factor_E_es_lvf.to_numpy(); f_rsys = m.factor_R_sys.fillna(1.0).to_numpy()
    p_pre["E_es_lvf"] = p_post["E_es_lvf"] / f_ees
    p_pre["R_sys"] = p_post["R_sys"] / f_rsys
    if ees_rango:                                   # same relative position within the new range
        g = (f_ees - 0.15) / 0.15
        p_post["E_es_lvf"] = p_pre["E_es_lvf"] * (ees_rango[0] + g * (ees_rango[1] - ees_rango[0]))
    vd = rng.random(n) < vd_frac
    p_post["E_es_rvf"] = np.where(vd, p_post["E_es_rvf"] * rng.uniform(*vd_rango, n), p_post["E_es_rvf"])
    vol_pato = m.volumen_extra_patologia_mL.fillna(0).to_numpy() * s + vol_extra * s
    vol_pre = m.Vol_total_mL.to_numpy() - m.volumen_extra_patologia_mL.fillna(0).to_numpy() * s
    u = {k: U[k] * s for k in ["Vusv_0", "Vuev_0", "G_Vusv", "G_Vuev"]}
    with np.errstate(all="ignore"):
        a = simular(p=p_pre, sw=APAGADO, y0=estado_inicial(vol_pre), duracion=30, guardar_cada=5)
        pam = np.array([x["PAM"] for x in medias(a, 20, 30)])
        y0, r0 = calibrar(p=p_pre, u={**u, "P_n": pam}, y_smith=a["y_final"][:10], duracion=40)
        y0[5] += vol_pato
        r = simular(p=p_post, u={**u, "P_n": pam}, y0=y0, r0=r0, duracion=112, guardar_cada=5000)
        r = simular(p=p_post, u={**u, "P_n": pam}, y0=r["y_final"], r0=r0, duracion=8, guardar_cada=2)
    c = clinicas(r)
    c["IC"] = c.GC / m.superficie_m2.to_numpy()
    c["vd"] = vd
    return c


VARIANTES = {
    "actual (VI x0,15-0,30; VD 1/3)": dict(),
    "VI x0,22-0,40; VD 1/3": dict(ees_rango=(0.22, 0.40)),
    "VI x0,22-0,40; VD 2/3": dict(ees_rango=(0.22, 0.40), vd_frac=2/3),
    "VI x0,22-0,40; VD todos x0,5-0,8": dict(ees_rango=(0.22, 0.40), vd_frac=1.0, vd_rango=(0.5, 0.8)),
    "VI x0,22-0,40; VD todos x0,4-0,7": dict(ees_rango=(0.22, 0.40), vd_frac=1.0, vd_rango=(0.4, 0.7)),
}

if __name__ == "__main__":
    m = d[d.cohorte == "shock_cardiogenico"].sample(40, random_state=1).reset_index(drop=True)
    filas = []
    for nombre, kw in VARIANTES.items():
        t = time.time(); c = correr(m, **kw); ok = crit(c)
        filas.append({"variante": nombre, "FC": c.FC.median(), "PAS": c.PAS.median(), "PAM": c.PAM.median(),
                      "FE": c.FE.median(), "IC": c.IC.median(), "PVC": c.PVC.median(), "PAI": c.PAI.median(),
                      "FE<15": int((c.FE < 15).sum()), "PAI>35": int((c.PAI > 35).sum()), "PAS<60": int((c.PAS < 60).sum()),
                      "cumple_%": 100 * ok.mean()})
        print(nombre, f"{time.time()-t:.0f} s", flush=True)
        c.assign(variante=nombre).to_csv(os.path.join(AQUI, "exp_cardio_" + str(len(filas)) + ".csv"), index=False)
    print(pd.DataFrame(filas).round(1).to_string(index=False))
    print("Pacientes reales (CardShock / SHOCK): FC 90, PAS 78, FE 33 ± 14, PVC 13,9, PAI 24")
