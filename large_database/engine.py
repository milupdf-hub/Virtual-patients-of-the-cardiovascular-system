"""Batch simulation engine to generate the large database without OpenCOR.

Simulates many patients at once (one array per parameter) with the Python replica of the v5 model
(baroreflex/baro_ursino.py + smith_py.py) and reproduces the three protocols of the v6 generators:

  - chronic (generate_cohorts_v6.simular): reflex at rest (switches at 0), 60 s;
  - acute shock (simular_shock_agudo): rest without the disease 30 s -> calibration of the reflex 40 s
    -> disease with the reflex active 120 s;
  - haemorrhage (simular_hemorragia): rest 30 s -> calibration 40 s -> blood loss 120 s.

As in OpenCOR (smith_v5.sedml): fixed-step Runge-Kutta 4 with 0.001 s, one output per step, the same
initial state (baroreflex/calibration_v5.json) and the same constants as smith_v5.cellml. The clinical
variables are computed with the same rules as variables_clinicas() in the generators (last 5
complete beats, counted with the phase phi).
"""
import json
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, os.path.join(RAIZ, "baroreflex"))
from baro_ursino import U, NOMBRES_REFLEJO, _ecuaciones, reposo, r_total  # noqa: E402
from smith_py import NOMINALES as NOM_SMITH, NOMBRES_ESTADO  # noqa: E402

DT = 0.001                    # RK4 and output step, as in smith_v5.sedml
N_LATIDOS = 5
VENTANA = 8.0                 # s saved at the end of each phase (for the last 5 beats)
C_NOMINAL = 0.375
CAL = json.load(open(os.path.join(RAIZ, "baroreflex", "calibration_v5.json")))
P_MODELO = {**NOM_SMITH, **CAL["parametros"], "B": 80.0}          # = constants of smith_v5.cellml
U_MODELO = {**U, "P_n": CAL["P_n"]}                                # baroreflex of smith_v5.cellml
Y0 = np.array([CAL["estado_smith"][k] for k in NOMBRES_ESTADO] + [CAL[k] for k in NOMBRES_REFLEJO])
I_REFLEJO = {k: 10 + i for i, k in enumerate(NOMBRES_REFLEJO)}
D_REFLEJO = ["d_Elv", "d_Erv", "d_Rsp", "d_Rep", "d_Vusv", "d_Vuev", "d_Ts", "d_Tv"]
TAUS_LENTOS = ["tau_Elv", "tau_Erv", "tau_Rsp", "tau_Rep", "tau_Vusv", "tau_Vuev"]
APAGADO = {k: 0.0 for k in ["on_E", "on_R", "on_V", "on_T"]}
ENCENDIDO = {k: 1.0 for k in ["on_E", "on_R", "on_V", "on_T"]}
GRABAR = ["phi", "V_lv", "Q_av", "Q_mt", "P_ao", "P_lv", "P_vc", "P_pa", "P_pu"]


# ------------------------------------------------------------------ parameters
def parametros(lista):
    """List of dictionaries with OpenCOR names ("aorta/E_es_ao", "barorreflejo/Vusv_0", ...)
    -> (p, u): heart and reflex parameters, with one array per parameter (one value per patient)."""
    n = len(lista)
    p = {k: np.full(n, float(v)) for k, v in P_MODELO.items()}
    u = {k: np.full(n, float(v)) for k, v in U_MODELO.items()}
    for j, valores in enumerate(lista):
        for nombre, x in valores.items():
            comp, k = nombre.split("/")
            destino = u if comp == "barorreflejo" else p
            if k not in destino:
                raise KeyError(f"Parámetro desconocido: {nombre}")
            destino[k][j] = float(x)
    p["C"] = C_NOMINAL * p["period"] / 0.75         # driver_function/C, as in the generators
    return p, u


def estado_inicial(n):
    return np.tile(Y0[:, None], (1, n)).astype(float)


def aplicar_volumen(y, extra):
    """Like aplicar_volumen() in the generators: adds blood to the vena cava or removes it
    proportionally from the 6 compartments."""
    extra = np.broadcast_to(np.asarray(extra, dtype=float), (y.shape[1],))
    pos = extra >= 0
    y[5, pos] += extra[pos]
    neg = ~pos
    if neg.any():
        total = y[:6, neg].sum(axis=0)
        y[:6, neg] *= (total + extra[neg]) / total


# ------------------------------------------------------------------ integration
def integrar(p, u, sw, y, duracion, r0=None, ventana=VENTANA, media_ultimos=0.0):
    """RK4 with step DT for `duracion` s from state y (rows = states, columns = patients).
    Returns the final state, what was recorded over the last `ventana` s (one output per step, including
    the final instant) and, if media_ultimos > 0, the mean of the reflex d_ states over the last
    media_ultimos / DT outputs. Patients whose state stops being finite are marked as failed."""
    n = y.shape[1]
    y = y.copy()
    r0 = reposo(u) if r0 is None else r0
    pasos = int(round(duracion / DT))
    W = min(pasos + 1, int(round(ventana / DT)) + 1) if ventana > 0 else 0
    i0 = pasos + 1 - W
    rec = np.empty((len(GRABAR), W, n)) if W else None
    nm = int(round(media_ultimos / DT))
    j0 = pasos + 1 - nm
    suma = np.zeros((len(D_REFLEJO), n))
    idx_d = [I_REFLEJO[k] for k in D_REFLEJO]
    fallo = np.zeros(n, dtype=bool)
    V_spt = np.full(n, 3.12)
    with np.errstate(all="ignore"):
        for i in range(pasos + 1):
            if i % 250 == 0 or i == pasos:
                malo = ~np.isfinite(y).all(axis=0)
                if malo.any():                      # the patient is set aside so as not to slow down the rest
                    fallo |= malo
                    y[:, malo] = Y0[:, None]
                    V_spt[malo] = 3.12
            k1, a = _ecuaciones(y, p, u, sw, r0, V_spt, True, 0.0); V_spt = a["V_spt"]
            if i >= i0:
                f = i - i0
                rec[0, f] = y[I_REFLEJO["phi"]]; rec[1, f] = y[0]; rec[2, f] = y[7]; rec[3, f] = y[6]
                rec[4, f] = a["P_ao"]; rec[5, f] = a["P_lv"]; rec[6, f] = a["P_vc"]
                rec[7, f] = a["P_pa"]; rec[8, f] = a["P_pu"]
            if nm and i >= j0:
                suma += y[idx_d]
            if i == pasos:
                break
            k2, a = _ecuaciones(y + DT / 2 * k1, p, u, sw, r0, V_spt, True, 0.0); V_spt = a["V_spt"]
            k3, a = _ecuaciones(y + DT / 2 * k2, p, u, sw, r0, V_spt, True, 0.0); V_spt = a["V_spt"]
            k4, a = _ecuaciones(y + DT * k3, p, u, sw, r0, V_spt, True, 0.0); V_spt = a["V_spt"]
            y = y + DT / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    if rec is not None:
        fallo |= ~np.isfinite(rec).all(axis=(0, 1))
    media = dict(zip(D_REFLEJO, suma / nm)) if nm else None
    return y, rec, media, fallo


# ------------------------------------------------------------------ clinical variables
def _media_valvula_abierta(diferencias, flujos):
    return np.mean([d[q > 1].mean() if (q > 1).any() else np.nan for d, q in zip(diferencias, flujos)])


def clinicas(rec, fallo):
    """Clinical variables of each patient (list of dicts, or None if the simulation failed), with the
    same rules as variables_clinicas() in the v6 generators."""
    salida = []
    for j in range(rec.shape[2]):
        if fallo[j]:
            salida.append(None)
            continue
        x = {k: rec[i, :, j] for i, k in enumerate(GRABAR)}
        latido = np.floor(x["phi"]).astype(int)
        ultimo = latido[-1] - 1
        if latido[0] > ultimo - N_LATIDOS:          # the window does not reach 5 complete beats
            salida.append(None)
            continue
        sel = [latido == k for k in range(ultimo - N_LATIDOS + 1, ultimo + 1)]
        L = {k: [v[m] for m in sel] for k, v in x.items() if k != "phi"}
        fc_latido = np.array([60.0 / (len(v) * DT) for v in L["V_lv"]])
        edv = np.array([v.max() for v in L["V_lv"]])
        esv = np.array([v.min() for v in L["V_lv"]])
        vs = edv - esv
        pas = np.array([v.max() for v in L["P_ao"]])
        salida.append({
            "PAS_mmHg": pas.mean(),
            "PAD_mmHg": np.mean([v.min() for v in L["P_ao"]]),
            "PAM_mmHg": np.mean([v.mean() for v in L["P_ao"]]),
            "EDV_mL": edv.mean(), "ESV_mL": esv.mean(), "VS_mL": vs.mean(),
            "FE_pct": (100 * vs / edv).mean(),
            "FC_lpm": fc_latido.mean(),
            "GC_Lmin": (vs * fc_latido).mean() / 1000,
            "PVC_mmHg": np.mean([v.mean() for v in L["P_vc"]]),
            "PAPs_mmHg": np.mean([v.max() for v in L["P_pa"]]),
            "PAPd_mmHg": np.mean([v.min() for v in L["P_pa"]]),
            "PAPm_mmHg": np.mean([v.mean() for v in L["P_pa"]]),
            "PAI_mmHg": np.mean([v.mean() for v in L["P_pu"]]),
            "Grad_Ao_medio_mmHg": _media_valvula_abierta(
                [lv - ao for lv, ao in zip(L["P_lv"], L["P_ao"])], L["Q_av"]),
            "Grad_Mi_medio_mmHg": _media_valvula_abierta(
                [pu - lv for pu, lv in zip(L["P_pu"], L["P_lv"])], L["Q_mt"]),
            "var_PAS_mmHg": pas.max() - pas.min(),
        })
    return salida


# ------------------------------------------------------------------ protocols
def simular_cronico(valores, volumen_extra, duracion=60.0):
    """Chronic patients (list of parameters and of extra volume in mL): reflex at rest, 60 s."""
    p, u = parametros(valores)
    y = estado_inicial(len(valores))
    aplicar_volumen(y, volumen_extra)
    _, rec, _, fallo = integrar(p, u, APAGADO, y, duracion)
    return clinicas(rec, fallo)


def _agudo(valores_antes, valores, volumen_antes, cambio_volumen):
    """Phases A (rest 30 s), B (calibration of the reflex 40 s) and C (120 s with the reflex active),
    like simular_hemorragia() and simular_shock_agudo() in generate_cohorts_v6.py."""
    n = len(valores)
    # Phase A: rest, without reflex
    pA, uA = parametros(valores_antes)
    y = estado_inicial(n)
    aplicar_volumen(y, volumen_antes)
    y, rec, _, fallo = integrar(pA, uA, APAGADO, y, 30.0)
    reposo_ = clinicas(rec, fallo)
    pam = np.array([r["PAM_mmHg"] if r else np.nan for r in reposo_])
    pam_ok = np.where(np.isfinite(pam), pam, U_MODELO["P_n"])
    # Phase B: calibration (the reflex listens to the pulse without acting; slow effectors x10 faster)
    uB = {**uA, **{k: uA[k] / 10 for k in TAUS_LENTOS}, "P_n": pam_ok}
    y, _, media, fallo_b = integrar(pA, uB, APAGADO, y, 40.0, ventana=0.0, media_ultimos=10.0)
    for k in D_REFLEJO:
        y[I_REFLEJO[k]] = media[k]
    g = uA                                             # reflex constants of the patient
    r0 = {"Elv": g["Elv_0"] + media["d_Elv"], "Erv": g["Erv_0"] + media["d_Erv"],
          "Rtot": r_total(g["Rsp_0"] + media["d_Rsp"], g["Rep_0"] + media["d_Rep"], g),
          "Vu": g["Vusv_0"] + media["d_Vusv"] + g["Vuev_0"] + media["d_Vuev"],
          "T": g["T_0"] + media["d_Ts"] + media["d_Tv"]}
    # Phase C: disease or blood loss with the reflex active
    pC, uC = parametros(valores)
    uC["P_n"] = pam_ok
    aplicar_volumen(y, cambio_volumen)
    _, rec, _, fallo_c = integrar(pC, uC, ENCENDIDO, y, 120.0, r0=r0)
    v = clinicas(rec, fallo | fallo_b | fallo_c)
    for j, r in enumerate(reposo_):
        if v[j] is not None and r is not None:
            v[j]["PAS_reposo_mmHg"] = r["PAS_mmHg"]
            v[j]["PAM_reposo_mmHg"] = r["PAM_mmHg"]
            v[j]["FC_reposo_lpm"] = r["FC_lpm"]
        elif r is None:
            v[j] = None
    return v


def simular_hemorragia(valores, volumen_extra, perdida_ml):
    return _agudo(valores, valores, volumen_extra, -np.asarray(perdida_ml, dtype=float))


def simular_shock_agudo(valores_antes, valores, volumen_antes, volumen_patologia):
    return _agudo(valores_antes, valores, volumen_antes, volumen_patologia)
