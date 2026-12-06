"""Nominal parameters of the v5 model (variant C) and calibration of the reflex for the nominal patient."""
import json, numpy as np
import baro_ursino
from baro_ursino import calibrar, simular, medias, estado_reflejo_inicial, U, NOMBRES_REFLEJO
from smith_py import NOMINALES as N, NOMBRES_ESTADO
P_V5 = {"sistole_fc": 1.0, "R_sys": N["R_sys"] * 0.95, "R_pul": N["R_pul"] * 0.5,
        "E_es_pu": N["E_es_pu"] * 2.0, "E_es_vc": N["E_es_vc"] * 1.6,
        "P_0_lvf": N["P_0_lvf"] * 3.0, "P_0_rvf": N["P_0_rvf"] * 2.0}
if __name__ == "__main__":
    y = np.load("y_rest_C_candidates.npy")[:, 3:4]          # candidate k_Rsys = 0.95
    y0 = np.vstack([y[:10], estado_reflejo_inicial(U, 1)])
    apagado = {k: 0.0 for k in ["on_E", "on_R", "on_V", "on_T"]}
    r = simular(p=P_V5, sw=apagado, y0=y0, duracion=60, guardar_cada=2)   # 60 s more of rest
    d = medias(r, 50, 60)[0]
    print("reposo v5:", {k: round(float(v), 2) for k, v in d.items()})
    y_smith = r["y_final"][:10]
    y_cal, r0 = calibrar(p=P_V5, u={"P_n": d["PAM"]}, y_smith=y_smith, duracion=40)
    out = {"P_n": float(d["PAM"]), "volumen_total": float(y_smith[:6].sum()),
           "parametros": {k: float(v) for k, v in P_V5.items()},
           "estado_smith": {k: float(y_smith[i, 0]) for i, k in enumerate(NOMBRES_ESTADO)}}
    out.update({k: float(np.ravel(baro_ursino.ULTIMAS_MEDIAS[k])[0]) for k in NOMBRES_REFLEJO})
    out.update({f"ref_{k}": float(np.ravel(v)[0]) for k, v in r0.items()})
    json.dump(out, open("calibration_v5.json", "w"), indent=1)
    print(json.dumps(out, indent=1))
