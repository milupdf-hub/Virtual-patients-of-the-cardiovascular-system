"""
baro_ursino.py: Smith (2004) model + carotid baroreflex of Ursino (1998).

Ursino's equations and parameters (Am J Physiol 275:H1733, 1998; Eqs. 30-42 and Table 3) are used
unchanged for the afferent pathway, the sympathetic and vagal efferent pathways and the effectors.
The effectors are transferred to the Smith model as follows:

  - Contractility: E_es_lvf and E_es_rvf are multiplied by Ursino's Emax(t) / Emax(rest).
  - Resistance:    R_sys is multiplied by R_tot(t) / R_tot(rest), where R_tot is the total
                    systemic resistance of Ursino's circuit (arteries + splanchnic and
                    extrasplanchnic beds in parallel, Table 1).
  - Period:        T(t) = period * T_U(t) / T_U(rest)   (T_U = T0 + dT_s + dT_v, Eq. 42)
  - Venous unstressed volume: the total change dV_u = dV_u,sv + dV_u,ev (mL, Eqs. 35-37)
                    is applied as unstressed volume of Smith's vena cava:
                    P_vc = E_vc * (V_vc - dV_u). Smith only represents the stressed volume,
                    so releasing unstressed volume is equivalent to adding stressed volume.

Adaptations needed (documented in the report):
  1. Set point P_n = the patient's resting MAP ("resetting"): at rest the reflex is at its
     central point and nothing changes with respect to the Smith model.
  2. Pure delays D: OpenCOR does not support delay equations; they are approximated with a
     first-order filter with constant D (e^{-sD} ~ 1/(1+sD)).
"""

import numpy as np
from smith_py import NOMINALES, ESTADO_INICIAL, NOMBRES_ESTADO, septo

# ---------------------------------------------------------------- Ursino 1998, Table 3 (and Table 1)
U = {
    # afferent pathway (Eqs. 30-31)
    "P_n": 92.0, "k_a": 11.758, "f_min": 2.52, "f_max": 47.78, "tau_z": 6.37, "tau_p": 2.076,
    # sympathetic efferent pathway (Eq. 33)
    "f_es_inf": 2.10, "f_es_0": 16.11, "k_es": 0.0675, "f_es_min": 2.66,
    # vagal efferent pathway (Eq. 34)
    "f_ev_0": 3.2, "f_ev_inf": 6.3, "k_ev": 7.06, "f_cs_0": 25.0,
    # effectors (Eqs. 35-42): gain G, time constant tau, delay D, value without innervation
    "G_Elv": 0.475, "tau_Elv": 8.0, "D_Elv": 2.0, "Elv_0": 2.392,
    "G_Erv": 0.282, "tau_Erv": 8.0, "D_Erv": 2.0, "Erv_0": 1.412,
    "G_Rsp": 0.695, "tau_Rsp": 6.0, "D_Rsp": 2.0, "Rsp_0": 2.49,
    "G_Rep": 0.53, "tau_Rep": 6.0, "D_Rep": 2.0, "Rep_0": 0.78,
    "G_Vusv": -265.4, "tau_Vusv": 20.0, "D_Vusv": 5.0, "Vusv_0": 1435.4,
    "G_Vuev": -132.5, "tau_Vuev": 20.0, "D_Vuev": 5.0, "Vuev_0": 1537.0,
    "G_Ts": -0.13, "tau_Ts": 2.0, "D_Ts": 2.0, "T_0": 0.58,
    "G_Tv": 0.09, "tau_Tv": 1.5, "D_Tv": 0.2,
    # series resistances of Ursino's circuit (Table 1), for the total resistance
    "R_sa": 0.06, "R_sv": 0.038, "R_ev": 0.016,
}
# switches for the sensitivity analysis (1 = mechanism active)
INTERRUPTORES = {"on_E": 1.0, "on_R": 1.0, "on_V": 1.0, "on_T": 1.0}

NOMBRES_REFLEJO = ["phi", "P_t", "z_es2", "z_es5", "z_ev",
                   "d_Elv", "d_Erv", "d_Rsp", "d_Rep", "d_Vusv", "d_Vuev", "d_Ts", "d_Tv"]


def f_cs(P_t, u):
    x = np.exp((P_t - u["P_n"]) / u["k_a"])
    return (u["f_min"] + u["f_max"] * x) / (1 + x)


def f_es(fcs, u):
    return u["f_es_inf"] + (u["f_es_0"] - u["f_es_inf"]) * np.exp(-u["k_es"] * fcs)


def f_ev(fcs, u):
    x = np.exp((fcs - u["f_cs_0"]) / u["k_ev"])
    return (u["f_ev_0"] + u["f_ev_inf"] * x) / (1 + x)


def sigma(G, fes, u):
    """Logarithmic static characteristic (Eq. 35)."""
    return np.where(fes >= u["f_es_min"], G * np.log(np.maximum(fes - u["f_es_min"], 0) + 1), 0.0)


def r_total(Rsp, Rep, u):
    return u["R_sa"] + 1.0 / (1.0 / (Rsp + u["R_sv"]) + 1.0 / (Rep + u["R_ev"]))


def reposo(u):
    """Ursino's resting values (pressure at the central point P_n)."""
    fcs = f_cs(u["P_n"], u)
    fes, fev = f_es(fcs, u), f_ev(fcs, u)
    d = {
        "fes": fes, "fev": fev,
        "Elv": u["Elv_0"] + sigma(u["G_Elv"], fes, u),
        "Erv": u["Erv_0"] + sigma(u["G_Erv"], fes, u),
        "Rsp": u["Rsp_0"] + sigma(u["G_Rsp"], fes, u),
        "Rep": u["Rep_0"] + sigma(u["G_Rep"], fes, u),
        "Vu": u["Vusv_0"] + sigma(u["G_Vusv"], fes, u) + u["Vuev_0"] + sigma(u["G_Vuev"], fes, u),
        "Ts": sigma(u["G_Ts"], fes, u), "Tv": u["G_Tv"] * fev,
    }
    d["Rtot"] = r_total(d["Rsp"], d["Rep"], u)
    d["T"] = u["T_0"] + d["Ts"] + d["Tv"]
    return d


def estado_reflejo_inicial(u, n):
    r0 = reposo(u)
    y = np.zeros((len(NOMBRES_REFLEJO), n))
    y[1] = u["P_n"]
    y[2] = y[3] = r0["fes"]
    y[4] = r0["fev"]
    y[5] = sigma(u["G_Elv"], r0["fes"], u)
    y[6] = sigma(u["G_Erv"], r0["fes"], u)
    y[7] = sigma(u["G_Rsp"], r0["fes"], u)
    y[8] = sigma(u["G_Rep"], r0["fes"], u)
    y[9] = sigma(u["G_Vusv"], r0["fes"], u)
    y[10] = sigma(u["G_Vuev"], r0["fes"], u)
    y[11] = r0["Ts"]
    y[12] = r0["Tv"]
    return y


def _blando(x, s):
    """Collapsible veins (26/11/2026): with s > 0, the pressure of a vein no longer falls below zero
    when it empties, but flattens out (s * ln(1 + exp(x / s))). With x >> s it equals the linear
    model (x); with s = 0, exactly the linear model."""
    s = np.asarray(s, dtype=float)
    return np.where(s > 0, s * np.logaddexp(0.0, x / np.maximum(s, 1e-12)), x)


def _ecuaciones(y, p, u, sw, r0, V_spt, activo, Q_hem):
    V_lv, V_rv, V_pa, V_pu, V_ao, V_vc, Q_mt, Q_av, Q_tc, Q_pv = y[:10]
    phi, P_t, z2, z5, zv, dElv, dErv, dRsp, dRep, dVusv, dVuev, dTs, dTv = y[10:]

    # Ursino's effectors -> relative factors on Smith
    k_Elv = 1 + sw["on_E"] * ((u["Elv_0"] + dElv) / r0["Elv"] - 1)
    k_Erv = 1 + sw["on_E"] * ((u["Erv_0"] + dErv) / r0["Erv"] - 1)
    k_R = 1 + sw["on_R"] * (r_total(u["Rsp_0"] + dRsp, u["Rep_0"] + dRep, u) / r0["Rtot"] - 1)
    k_T = 1 + sw["on_T"] * ((u["T_0"] + dTs + dTv) / r0["T"] - 1)
    dVu = sw["on_V"] * ((u["Vusv_0"] + dVusv + u["Vuev_0"] + dVuev) - r0["Vu"])   # mL (<0 = venoconstriction)

    T = p["period"] * k_T
    E_lv, E_rv = p["E_es_lvf"] * k_Elv, p["E_es_rvf"] * k_Erv
    R_sys = p["R_sys"] * k_R

    f = phi - np.floor(phi)
    # Variant A: systole shortens as HR rises (Ursino 1998, Eq. 22: T_sys = T_sys0 - k_sys/T,
    # T_sys0 = 0.5 s, k_sys = 0.075 s^2). The width of Smith's Gaussian (1/sqrt(B)) is scaled
    # with T_sys(T) / T_sys(0.75 s).
    sfc = p.get("sistole_fc", 0.0)
    escala_sys = (0.5 - 0.075 / 0.75) / (0.5 - 0.075 / T)
    B_ef = p["B"] * (1 + sfc * (escala_sys ** 2 - 1))
    e = p["A"] * np.exp(-B_ef * (T * (f - 0.5)) ** 2)

    pp = {**p, "E_es_lvf": E_lv, "E_es_rvf": E_rv}
    V_spt = septo(e, V_lv, V_rv, pp, V_spt)
    P_peri = p["P_0_pcd"] * (np.exp(p["lambda_pcd"] * (V_lv + V_rv - p["V_0_pcd"])) - 1) + p["P_th"]
    V_lvf, V_rvf = V_lv - V_spt, V_rv + V_spt
    P_lv = e * E_lv * V_lvf + (1 - e) * p["P_0_lvf"] * (np.exp(p["lambda_lvf"] * V_lvf) - 1) + P_peri
    P_rv = e * E_rv * V_rvf + (1 - e) * p["P_0_rvf"] * (np.exp(p["lambda_rvf"] * V_rvf) - 1) + P_peri
    P_pa = p["E_es_pa"] * V_pa + p["P_th"]
    s_col = p.get("s_col", 0.0)
    P_pu = p["E_es_pu"] * _blando(V_pu, s_col) + p["P_th"]
    P_ao = p["E_es_ao"] * V_ao
    P_vc = p["E_es_vc"] * _blando(V_vc - dVu, s_col)

    Q_sys = (P_ao - P_vc) / R_sys
    Q_pul = (P_pa - P_pu) / p["R_pul"]
    mt, av, tc, pv = (np.maximum(Q, 0.0) for Q in (Q_mt, Q_av, Q_tc, Q_pv))

    V6 = np.array([V_lv, V_rv, V_pa, V_pu, V_ao, V_vc])
    salida = Q_hem * V6 / V6.sum(axis=0)
    dV = np.array([mt - av, tc - pv, pv - Q_pul, Q_pul - mt, av - Q_sys, Q_sys - tc]) - salida

    def valvula(dP, Q, R, L):
        return np.where((dP < 0) & (Q < 0), 0.0, (dP - Q * R) / L)

    dQ = np.array([valvula(P_pu - P_lv, Q_mt, p["R_mt"], p["L_mt"]),
                   valvula(P_lv - P_ao, Q_av, p["R_av"], p["L_av"]),
                   valvula(P_vc - P_rv, Q_tc, p["R_tc"], p["L_tc"]),
                   valvula(P_rv - P_pa, Q_pv, p["R_pv"], p["L_pv"])])

    # ---- Ursino baroreflex
    dP_ao = p["E_es_ao"] * dV[4]
    fcs = f_cs(P_t, u)
    if not activo:                       # open loop: the afferent pathway always sees P_n
        fcs = f_cs(u["P_n"] + 0 * P_t, u)
    fes, fev = f_es(fcs, u), f_ev(fcs, u)
    dR = np.array([
        1.0 / T + 0 * phi,
        (P_ao + u["tau_z"] * dP_ao - P_t) / u["tau_p"],          # Eq. 30
        (fes - z2) / u["D_Elv"],                                   # 2 s delay (approx.)
        (fes - z5) / u["D_Vusv"],                                  # 5 s delay (approx.)
        (fev - zv) / u["D_Tv"],                                    # vagal delay of 0.2 s
        (sigma(u["G_Elv"], z2, u) - dElv) / u["tau_Elv"],          # Eqs. 35-36
        (sigma(u["G_Erv"], z2, u) - dErv) / u["tau_Erv"],
        (sigma(u["G_Rsp"], z2, u) - dRsp) / u["tau_Rsp"],
        (sigma(u["G_Rep"], z2, u) - dRep) / u["tau_Rep"],
        (sigma(u["G_Vusv"], z5, u) - dVusv) / u["tau_Vusv"],
        (sigma(u["G_Vuev"], z5, u) - dVuev) / u["tau_Vuev"],
        (sigma(u["G_Ts"], z2, u) - dTs) / u["tau_Ts"],             # Eqs. 38-39
        (u["G_Tv"] * zv - dTv) / u["tau_Tv"],                      # Eqs. 40-41
    ])
    aux = {"P_lv": P_lv, "P_rv": P_rv, "P_ao": P_ao, "P_pa": P_pa, "P_pu": P_pu, "P_vc": P_vc,
           "V_spt": V_spt, "T": T, "k_R": k_R, "k_E": k_Elv, "dVu": dVu, "fcs": fcs}
    return np.concatenate([dV, dQ, dR]), aux


def reposo_desde_estado(yr, u):
    """Resting values of the effectors from a reflex state (rows 10: of the state)."""
    dElv, dErv, dRsp, dRep, dVusv, dVuev, dTs, dTv = yr[5:13]
    d = {"Elv": u["Elv_0"] + dElv, "Erv": u["Erv_0"] + dErv, "Rsp": u["Rsp_0"] + dRsp,
         "Rep": u["Rep_0"] + dRep, "Vu": u["Vusv_0"] + dVusv + u["Vuev_0"] + dVuev}
    d["Rtot"] = r_total(d["Rsp"], d["Rep"], u)
    d["T"] = u["T_0"] + dTs + dTv
    return d


def calibrar(p=None, u=None, y_smith=None, duracion=60.0, promedio=10.0):
    """Brings the reflex to its resting state with the patient's pulsatile pressure wave, without
    acting yet on the heart or the vessels. Returns (complete initial state, r0).

    The slow effectors (contractility, resistances, unstressed volume) are sped up
    (time constants /10) because during calibration they do not act on the patient.
    The reference values are the means of the last `promedio` seconds.
    """
    u_ = {**U, **(u or {})}
    p_ = {**NOMINALES, **(p or {})}
    n = max(np.size(v) for v in list(p_.values()) + list(u_.values()))
    if y_smith is None:
        y_smith = np.tile(ESTADO_INICIAL[:, None], (1, n))
    n = y_smith.shape[1]
    y0 = np.vstack([y_smith, estado_reflejo_inicial(u_, n)])
    apagado = {k: 0.0 for k in INTERRUPTORES}
    lentos = ["tau_Elv", "tau_Erv", "tau_Rsp", "tau_Rep", "tau_Vusv", "tau_Vuev"]
    u_cal = {**u_, **{k: u_[k] / 10 for k in lentos}}
    res = simular(p, u_cal, apagado, duracion=duracion, y0=y0, guardar_cada=10)
    y = res["y_final"].copy()
    ult = res["t"] >= duracion - promedio
    for i, k in enumerate(NOMBRES_REFLEJO):
        if k.startswith("d_"):
            y[10 + i] = res[k][ult].mean(axis=0)
    medias_ = {k: res[k][ult].mean(axis=0) for k in NOMBRES_REFLEJO}
    yr = np.array([medias_[k] for k in NOMBRES_REFLEJO])
    global ULTIMAS_MEDIAS
    ULTIMAS_MEDIAS = medias_
    return y, reposo_desde_estado(yr, u_)


def simular(p=None, u=None, sw=None, duracion=60.0, dt=0.001, guardar_cada=1, y0=None,
            reflejo=True, hemorragia=None, r0=None):
    p = {**NOMINALES, **(p or {})}
    u = {**U, **(u or {})}
    sw = {**INTERRUPTORES, **(sw or {})}
    r0 = reposo(u) if r0 is None else r0
    if y0 is None:
        n = max(np.size(v) for v in list(p.values()) + list(u.values()))
        y = np.vstack([np.tile(ESTADO_INICIAL[:, None], (1, n)), estado_reflejo_inicial(u, n)])
    else:
        y = np.array(y0, dtype=float).copy()
    n = y.shape[1]
    V_spt = np.full(n, 3.12)
    pasos = int(round(duracion / dt))
    nombres = NOMBRES_ESTADO + NOMBRES_REFLEJO
    g = {k: [] for k in ["t"] + nombres}
    ga = None

    def q_hem(t):
        if hemorragia is None:
            return 0.0
        t0, dur, vol = hemorragia
        return np.asarray(vol, dtype=float) / dur if t0 <= t < t0 + dur else 0.0

    for i in range(pasos + 1):
        t = i * dt
        if i % guardar_cada == 0:
            _, aux = _ecuaciones(y, p, u, sw, r0, V_spt, reflejo, q_hem(t))
            g["t"].append(t)
            for j, k in enumerate(nombres):
                g[k].append(y[j].copy())
            if ga is None:
                ga = {k: [] for k in aux}
            for k, v in aux.items():
                ga[k].append(np.broadcast_to(v, (n,)).copy())
        if i == pasos:
            break
        k1, a = _ecuaciones(y, p, u, sw, r0, V_spt, reflejo, q_hem(t)); V_spt = a["V_spt"]
        k2, a = _ecuaciones(y + dt / 2 * k1, p, u, sw, r0, V_spt, reflejo, q_hem(t + dt / 2)); V_spt = a["V_spt"]
        k3, a = _ecuaciones(y + dt / 2 * k2, p, u, sw, r0, V_spt, reflejo, q_hem(t + dt / 2)); V_spt = a["V_spt"]
        k4, a = _ecuaciones(y + dt * k3, p, u, sw, r0, V_spt, reflejo, q_hem(t + dt)); V_spt = a["V_spt"]
        y = y + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)

    res = {k: np.array(v) for k, v in g.items()}
    res.update({k: np.array(v) for k, v in ga.items()})
    res["y_final"] = y
    return res


def medias(res, t_ini, t_fin):
    """Means per patient over a window (whole number of beats within [t_ini, t_fin])."""
    t, phi = res["t"], res["phi"]
    out = []
    for j in range(phi.shape[1]):
        m = (t >= t_ini) & (t < t_fin)
        idx = np.flatnonzero(m)
        nb = np.floor(phi[idx, j])
        cortes = idx[np.flatnonzero(np.diff(nb) > 0) + 1]
        a, b = cortes[0], cortes[-1]
        sl = slice(a, b)
        n_lat = len(cortes) - 1
        dur = t[b] - t[a]
        V = res["V_lv"][sl, j]
        # stroke volume per beat
        vs = []
        for c0, c1 in zip(cortes[:-1], cortes[1:]):
            vv = res["V_lv"][c0:c1, j]
            vs.append(vv.max() - vv.min())
        fc = 60 * n_lat / dur
        out.append({
            "PAM": res["P_ao"][sl, j].mean(),
            "PAS": np.mean([res["P_ao"][c0:c1, j].max() for c0, c1 in zip(cortes[:-1], cortes[1:])]),
            "PAD": np.mean([res["P_ao"][c0:c1, j].min() for c0, c1 in zip(cortes[:-1], cortes[1:])]),
            "FC": fc, "GC": np.mean(vs) * fc / 1000, "VS": np.mean(vs),
            "R": (res["P_ao"][sl, j].mean() - res["P_vc"][sl, j].mean()) / (np.mean(vs) * fc / 60),
            "PVC": res["P_vc"][sl, j].mean(), "PAI": res["P_pu"][sl, j].mean(),
            "PAPm": res["P_pa"][sl, j].mean(),
            "dVu": res["dVu"][sl, j].mean(), "k_R": res["k_R"][sl, j].mean(),
        })
    return out
