"""
smith_py.py: model of Smith et al. (2004) in Python (numpy), with optional baroreflex.

Reproduces the equations of the CellML smith_chase_continuous.cellml (same units: pressures in
mmHg even though the CellML says kPa, volumes in mL, flows in mL/s) and the same numerical method
we use in OpenCOR (Runge-Kutta 4, step 0.001 s). The septal volume is solved at each
evaluation with Newton's method (in OpenCOR the algebraic solver does it).

It is vectorised: it simulates N patients at once (each parameter can be an array of length N).
"""

import numpy as np

# ---------------------------------------------------------------- nominal parameters (CellML)
NOMINALES = {
    # valves and resistances
    "R_mt": 0.0158, "R_av": 0.0180, "R_tc": 0.0237, "R_pv": 0.0055,
    "R_pul": 0.1552, "R_sys": 1.0889,
    "L_tc": 8.0093e-5, "L_pv": 1.4868e-4, "L_mt": 7.6968e-5, "L_av": 1.2189e-4,
    "P_th": -4.0,
    # activation
    "A": 1.0, "B": 80.0, "C": 0.375, "period": 0.75,
    # pericardium
    "P_0_pcd": 0.5003, "V_0_pcd": 200.0, "lambda_pcd": 0.03,
    # ventricles
    "E_es_lvf": 2.8798, "P_0_lvf": 0.1203, "lambda_lvf": 0.033,
    "E_es_rvf": 0.585, "P_0_rvf": 0.2157, "lambda_rvf": 0.023,
    # septum
    "E_es_spt": 48.754, "V_d_spt": 2.0, "P_0_spt": 1.1101, "lambda_spt": 0.435, "V_0_spt": 2.0,
    # vessels
    "E_es_pa": 0.369, "E_es_pu": 0.0073, "E_es_ao": 0.6913, "E_es_vc": 0.0059,
}

# initial state of the CellML (V_lv, V_rv, V_pa, V_pu, V_ao, V_vc, Q_mt, Q_av, Q_tc, Q_pv)
ESTADO_INICIAL = np.array([94.6812, 90.7302, 43.0123, 808.4579, 133.3381, 329.7803,
                           245.5813, 0.0, 190.0661, 0.0])
NOMBRES_ESTADO = ["V_lv", "V_rv", "V_pa", "V_pu", "V_ao", "V_vc", "Q_mt", "Q_av", "Q_tc", "Q_pv"]


def septo(e, V_lv, V_rv, p, V_spt):
    """Solves the algebraic equation of the septum (Newton), starting from V_spt."""
    for _ in range(20):
        a = np.exp(p["lambda_spt"] * (V_spt - p["V_0_spt"]))
        b = np.exp(p["lambda_lvf"] * (V_lv - V_spt))
        c = np.exp(p["lambda_rvf"] * (V_rv + V_spt))
        f = (e * p["E_es_spt"] * (V_spt - p["V_d_spt"]) + (1 - e) * p["P_0_spt"] * (a - 1)
             - e * p["E_es_lvf"] * (V_lv - V_spt) - (1 - e) * p["P_0_lvf"] * (b - 1)
             + e * p["E_es_rvf"] * (V_rv + V_spt) + (1 - e) * p["P_0_rvf"] * (c - 1))
        df = (e * p["E_es_spt"] + (1 - e) * p["P_0_spt"] * p["lambda_spt"] * a
              + e * p["E_es_lvf"] + (1 - e) * p["P_0_lvf"] * p["lambda_lvf"] * b
              + e * p["E_es_rvf"] + (1 - e) * p["P_0_rvf"] * p["lambda_rvf"] * c)
        paso = f / df
        V_spt = V_spt - paso
        if np.all(np.abs(paso) < 1e-10):
            break
    return V_spt


def activacion(tau, p):
    return p["A"] * np.exp(-p["B"] * (tau - p["C"]) ** 2)


def ecuaciones(tau, y, p, V_spt):
    """Derivatives of the state and auxiliary variables. tau = time within the beat."""
    V_lv, V_rv, V_pa, V_pu, V_ao, V_vc, Q_mt, Q_av, Q_tc, Q_pv = y
    e = activacion(tau, p)
    V_spt = septo(e, V_lv, V_rv, p, V_spt)

    P_peri = p["P_0_pcd"] * (np.exp(p["lambda_pcd"] * (V_lv + V_rv - p["V_0_pcd"])) - 1) + p["P_th"]
    V_lvf, V_rvf = V_lv - V_spt, V_rv + V_spt
    P_lv = (e * p["E_es_lvf"] * V_lvf + (1 - e) * p["P_0_lvf"] * (np.exp(p["lambda_lvf"] * V_lvf) - 1)) + P_peri
    P_rv = (e * p["E_es_rvf"] * V_rvf + (1 - e) * p["P_0_rvf"] * (np.exp(p["lambda_rvf"] * V_rvf) - 1)) + P_peri
    P_pa = p["E_es_pa"] * V_pa + p["P_th"]
    P_pu = p["E_es_pu"] * V_pu + p["P_th"]
    P_ao = p["E_es_ao"] * V_ao
    P_vc = p["E_es_vc"] * V_vc

    Q_sys = (P_ao - P_vc) / p["R_sys"]
    Q_pul = (P_pa - P_pu) / p["R_pul"]

    # inflows/outflows (closed valves, with negative flow, do not move volume)
    mt, av, tc, pv = (np.maximum(Q, 0.0) for Q in (Q_mt, Q_av, Q_tc, Q_pv))
    dV_lv = mt - av
    dV_rv = tc - pv
    dV_pa = pv - Q_pul
    dV_pu = Q_pul - mt
    dV_ao = av - Q_sys
    dV_vc = Q_sys - tc

    def valvula(dP, Q, R, L):
        return np.where((dP < 0) & (Q < 0), 0.0, (dP - Q * R) / L)

    dQ_mt = valvula(P_pu - P_lv, Q_mt, p["R_mt"], p["L_mt"])
    dQ_av = valvula(P_lv - P_ao, Q_av, p["R_av"], p["L_av"])
    dQ_tc = valvula(P_vc - P_rv, Q_tc, p["R_tc"], p["L_tc"])
    dQ_pv = valvula(P_rv - P_pa, Q_pv, p["R_pv"], p["L_pv"])

    dy = np.array([dV_lv, dV_rv, dV_pa, dV_pu, dV_ao, dV_vc, dQ_mt, dQ_av, dQ_tc, dQ_pv])
    aux = {"P_lv": P_lv, "P_rv": P_rv, "P_ao": P_ao, "P_pa": P_pa, "P_pu": P_pu, "P_vc": P_vc,
           "V_spt": V_spt, "Q_sys": Q_sys, "e_t": e}
    return dy, aux


def simular(p, duracion=60.0, dt=0.001, guardar_cada=1, y0=None):
    """Simulates with fixed-step RK4. Returns (t, states, auxiliaries), saving every `guardar_cada` steps.

    p: dictionary of parameters (scalars or arrays of N patients).
    """
    p = {**NOMINALES, **p}
    n = max(np.size(v) for v in p.values())
    y = np.tile(ESTADO_INICIAL[:, None], (1, n)) if y0 is None else np.array(y0, dtype=float)
    V_spt = np.full(n, 3.12)
    pasos = int(round(duracion / dt))
    t_out, y_out, aux_out = [], [], []

    def tau_de(t):
        return t - p["period"] * np.floor(t / p["period"])

    for i in range(pasos + 1):
        t = i * dt
        if i % guardar_cada == 0:
            _, aux = ecuaciones(tau_de(t), y, p, V_spt)
            t_out.append(t); y_out.append(y.copy()); aux_out.append(aux)
        if i == pasos:
            break
        k1, a = ecuaciones(tau_de(t), y, p, V_spt); V_spt = a["V_spt"]
        k2, a = ecuaciones(tau_de(t + dt / 2), y + dt / 2 * k1, p, V_spt); V_spt = a["V_spt"]
        k3, a = ecuaciones(tau_de(t + dt / 2), y + dt / 2 * k2, p, V_spt); V_spt = a["V_spt"]
        k4, a = ecuaciones(tau_de(t + dt), y + dt * k3, p, V_spt); V_spt = a["V_spt"]
        y = y + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)

    estados = {k: np.array([yy[j] for yy in y_out]) for j, k in enumerate(NOMBRES_ESTADO)}
    aux = {k: np.array([a[k] for a in aux_out]) for k in aux_out[0]}
    return np.array(t_out), estados, aux
