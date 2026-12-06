"""Fix 1 (26/11/2026): negative venous pressure in haemorrhagic shock.
The same patients of the v6 database, simulated as in the generator (rest 30 s -> calibration of the reflex
40 s -> sudden blood loss and 120 s with the reflex active), with the current linear model and with
collapsible veins (s_col mL, x size)."""
import os, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "exp9"))
from replicate import *
from baro_ursino import calibrar, medias

d = pd.read_csv(BASE)
PAI_P5 = float(pd.read_csv(os.path.join(AQUI, "..", "..", "data", "cohorts_v6_realistic_thresholds.csv")).iloc[0]["PAI_p5_sanos"]) if False else None


def correr_hemorragia(m, s_col=0.0):
    s = m.factor_tamano.to_numpy()
    p = parametros(m)
    p["s_col"] = s_col * s
    u = {k: U[k] * s for k in ["Vusv_0", "Vuev_0", "G_Vusv", "G_Vuev"]}
    vol = m.Vol_total_mL.to_numpy()
    with np.errstate(all="ignore"):
        a = simular(p=p, sw=APAGADO, y0=estado_inicial(vol), duracion=30, guardar_cada=5)
        pam = np.array([x["PAM"] for x in medias(a, 20, 30)])
        y0, r0 = calibrar(p=p, u={**u, "P_n": pam}, y_smith=a["y_final"][:10], duracion=40)
        tot = y0[:6].sum(axis=0)
        y0[:6] *= (tot - m.perdida_mL.to_numpy()) / tot         # sudden loss, proportionally
        r = simular(p=p, u={**u, "P_n": pam}, y0=y0, r0=r0, duracion=112, guardar_cada=5000)
        r = simular(p=p, u={**u, "P_n": pam}, y0=r["y_final"], r0=r0, duracion=8, guardar_cada=2)
    c = clinicas(r)
    c["IC"] = c.GC / m.superficie_m2.to_numpy()
    return c


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    variantes = [float(x) for x in sys.argv[2:]] or [0.0, 25.0]
    filas = []
    for coh in ["shock_hemorragico", "hemorragia_compensada"]:
        m = d[d.cohorte == coh].sample(n, random_state=1).reset_index(drop=True)
        base = m.rename(columns={"PAS_mmHg": "PAS", "PVC_mmHg": "PVC", "PAI_mmHg": "PAI", "FC_lpm": "FC",
                                 "PAPm_mmHg": "PAPm", "IC_Lmin_m2": "IC", "EDV_mL": "EDV"})
        filas.append({"cohorte": coh, "variante": "base (OpenCOR)", **{k: base[k].median() for k in ["PAS", "FC", "PVC", "PAI", "PAPm", "EDV", "IC"]},
                      "PVC<0": (base.PVC < 0).sum(), "PAI<0": (base.PAI < 0).sum()})
        for sc in variantes:
            t = time.time()
            c = correr_hemorragia(m, sc)
            if sc == 0.0:
                err = (c[["PAS", "PVC", "PAI"]].to_numpy() - base[["PAS", "PVC", "PAI"]].to_numpy())
                print(coh, "replica: error max PAS/PVC/PAI", np.abs(err).max(axis=0).round(2), flush=True)
            ok = (c.PAS < 90) if coh == "shock_hemorragico" else (c.PAS >= 90)
            filas.append({"cohorte": coh, "variante": f"s_col = {sc:g} mL", **{k: c[k].median() for k in ["PAS", "FC", "PVC", "PAI", "PAPm", "EDV", "IC"]},
                          "PVC<0": int((c.PVC < 0).sum()), "PAI<0": int((c.PAI < 0).sum()), "PVC_min": c.PVC.min(), "PAI_min": c.PAI.min(),
                          "cumple_PAS_%": 100 * ok.mean()})
            print(coh, sc, f"{time.time()-t:.0f} s", flush=True)
    print(pd.DataFrame(filas).round(1).to_string(index=False))
