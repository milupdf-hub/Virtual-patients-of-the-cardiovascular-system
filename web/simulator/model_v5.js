/*
 * model_v5.js — Haemodynamic model of Smith et al. (2004), version v5 of the project:
 *   + carotid baroreflex of Ursino (1998, Eqs. 30-42, Table 3)
 *   + systole that shortens with HR (Ursino 1998, Eq. 22)
 *   + realistic filling pressures and a stressed volume of 1860 mL.
 * Direct translation of model/smith_v5.cellml (same equations, RK4 with step 0.001 s,
 * septum solved with Newton). Pressures in mmHg, volumes in mL, flows in mL/s.
 * Works in the browser (Web Worker) and in Node (validation).
 */
(function (raiz) {
  "use strict";

  // ------------------------------------------------------------- default parameters (v5)
  const SMITH = {
    R_mt: 0.0158, R_av: 0.018, R_tc: 0.0237, R_pv: 0.0055, R_pul: 0.0776, R_sys: 1.034455,
    L_tc: 8.0093e-5, L_pv: 1.4868e-4, L_mt: 7.6968e-5, L_av: 1.2189e-4, P_th: -4.0,
    A: 1.0, B: 80.0, C: 0.375, period: 0.75, sistole_fc: 1.0,
    P_0_pcd: 0.5003, V_0_pcd: 200.0, lambda_pcd: 0.03,
    E_es_lvf: 2.8798, P_0_lvf: 0.3609, lambda_lvf: 0.033,
    E_es_rvf: 0.585, P_0_rvf: 0.4314, lambda_rvf: 0.023,
    E_es_spt: 48.754, V_d_spt: 2.0, P_0_spt: 1.1101, lambda_spt: 0.435, V_0_spt: 2.0,
    E_es_pa: 0.369, E_es_pu: 0.0146, E_es_ao: 0.6913, E_es_vc: 0.00944,
  };
  const URSINO = {
    P_n: 100.27520815852998, k_a: 11.758, f_min: 2.52, f_max: 47.78, tau_z: 6.37, tau_p: 2.076,
    f_es_inf: 2.10, f_es_0: 16.11, k_es: 0.0675, f_es_min: 2.66,
    f_ev_0: 3.2, f_ev_inf: 6.3, k_ev: 7.06, f_cs_0: 25.0,
    G_Elv: 0.475, tau_Elv: 8.0, D_E: 2.0, Elv_0: 2.392,
    G_Erv: 0.282, tau_Erv: 8.0, Erv_0: 1.412,
    G_Rsp: 0.695, tau_Rsp: 6.0, Rsp_0: 2.49,
    G_Rep: 0.53, tau_Rep: 6.0, Rep_0: 0.78,
    G_Vusv: -265.4, tau_Vusv: 20.0, D_V: 5.0, Vusv_0: 1435.4,
    G_Vuev: -132.5, tau_Vuev: 20.0, Vuev_0: 1537.0,
    G_Ts: -0.13, tau_Ts: 2.0, T_0: 0.58,
    G_Tv: 0.09, tau_Tv: 1.5, D_Tv: 0.2,
    R_sa: 0.06, R_sv: 0.038, R_ev: 0.016,
    on_E: 1.0, on_R: 1.0, on_V: 1.0, on_T: 1.0,
    Elv_ref: 3.1878245711905393, Erv_ref: 1.8844684822646989, Rtot_ref: 1.216505817164207,
    Vu_ref: 2305.8061267418234, T_ref: 0.7867914491285195,
  };
  // initial state of the v5 CellML (nominal patient at rest, reflex calibrated)
  const NOMBRES = ["V_lv", "V_rv", "V_pa", "V_pu", "V_ao", "V_vc", "Q_mt", "Q_av", "Q_tc", "Q_pv",
    "phi", "P_t", "z_es2", "z_es5", "z_ev", "d_Elv", "d_Erv", "d_Rsp", "d_Rep", "d_Vusv", "d_Vuev", "d_Ts", "d_Tv"];
  const ESTADO_INICIAL = [115.14314746995741, 104.73131584365821, 45.44587015722977, 921.6876240028082,
    136.42999706183525, 536.5620454645419, 37.36766090264637, -2.426705611930768, 151.01716709330995,
    -0.18468616476975175, 0.0, 99.24788546997625, 7.007982872519855, 7.003902184054309, 4.704331846206601,
    0.7958245711905392, 0.472468482264699, 1.1643749890208797, 0.8879406391094475, -444.6192861591358,
    -221.9745870990408, -0.21781941279818887, 0.4246108619267083];
  const N_EST = NOMBRES.length;
  const I_VOL = [0, 1, 2, 3, 4, 5];

  function sigma(G, f, u) {
    return f >= u.f_es_min ? G * Math.log(f - u.f_es_min + 1) : 0.0;
  }

  /* Derivatives. y: state (23), dy: output, aux: algebraic variables (filled in if passed). */
  function crearModelo(p, u) {
    let vSpt = 3.12;
    const tsysRef = 0.5 - 0.075 / 0.75;

    function derivadas(y, dy, aux) {
      const V_lv = y[0], V_rv = y[1], V_pa = y[2], V_pu = y[3], V_ao = y[4], V_vc = y[5];
      const Q_mt = y[6], Q_av = y[7], Q_tc = y[8], Q_pv = y[9];
      const phi = y[10], P_t = y[11], z2 = y[12], z5 = y[13], zv = y[14];
      const dElv = y[15], dErv = y[16], dRsp = y[17], dRep = y[18], dVusv = y[19], dVuev = y[20], dTs = y[21], dTv = y[22];

      // effectors -> relative factors
      const Rtot = u.R_sa + 1 / (1 / (u.Rsp_0 + dRsp + u.R_sv) + 1 / (u.Rep_0 + dRep + u.R_ev));
      const k_R = 1 + u.on_R * (Rtot / u.Rtot_ref - 1);
      const k_Elv = 1 + u.on_E * ((u.Elv_0 + dElv) / u.Elv_ref - 1);
      const k_Erv = 1 + u.on_E * ((u.Erv_0 + dErv) / u.Erv_ref - 1);
      const T = p.period * (1 + u.on_T * ((u.T_0 + dTs + dTv) / u.T_ref - 1));
      const dVu = u.on_V * (u.Vusv_0 + dVusv + u.Vuev_0 + dVuev - u.Vu_ref);

      // cardiac activation
      const esc = tsysRef / (0.5 - 0.075 / T);
      const B_ef = p.B * (1 + p.sistole_fc * (esc * esc - 1));
      const tau = (phi - Math.floor(phi)) * T;
      const x = tau - p.C * T / p.period;
      const e = p.A * Math.exp(-B_ef * x * x);

      const E_lv = p.E_es_lvf * k_Elv, E_rv = p.E_es_rvf * k_Erv;
      // septum (implicit equation) with Newton
      let s = vSpt;
      for (let it = 0; it < 30; it++) {
        const a = Math.exp(p.lambda_spt * (s - p.V_0_spt));
        const b = Math.exp(p.lambda_lvf * (V_lv - s));
        const c = Math.exp(p.lambda_rvf * (V_rv + s));
        const f = e * p.E_es_spt * (s - p.V_d_spt) + (1 - e) * p.P_0_spt * (a - 1)
          - e * E_lv * (V_lv - s) - (1 - e) * p.P_0_lvf * (b - 1)
          + e * E_rv * (V_rv + s) + (1 - e) * p.P_0_rvf * (c - 1);
        const df = e * p.E_es_spt + (1 - e) * p.P_0_spt * p.lambda_spt * a
          + e * E_lv + (1 - e) * p.P_0_lvf * p.lambda_lvf * b
          + e * E_rv + (1 - e) * p.P_0_rvf * p.lambda_rvf * c;
        const paso = f / df;
        s -= paso;
        if (Math.abs(paso) < 1e-10) break;
      }
      vSpt = s;

      const P_peri = p.P_0_pcd * (Math.exp(p.lambda_pcd * (V_lv + V_rv - p.V_0_pcd)) - 1) + p.P_th;
      const V_lvf = V_lv - s, V_rvf = V_rv + s;
      const P_lv = e * E_lv * V_lvf + (1 - e) * p.P_0_lvf * (Math.exp(p.lambda_lvf * V_lvf) - 1) + P_peri;
      const P_rv = e * E_rv * V_rvf + (1 - e) * p.P_0_rvf * (Math.exp(p.lambda_rvf * V_rvf) - 1) + P_peri;
      const P_pa = p.E_es_pa * V_pa + p.P_th;
      const P_pu = p.E_es_pu * V_pu + p.P_th;
      const P_ao = p.E_es_ao * V_ao;
      const P_vc = p.E_es_vc * (V_vc - dVu);
      const Q_sys = (P_ao - P_vc) / (p.R_sys * k_R);
      const Q_pul = (P_pa - P_pu) / p.R_pul;
      const mt = Q_mt > 0 ? Q_mt : 0, av = Q_av > 0 ? Q_av : 0, tc = Q_tc > 0 ? Q_tc : 0, pv = Q_pv > 0 ? Q_pv : 0;

      dy[0] = mt - av;
      dy[1] = tc - pv;
      dy[2] = pv - Q_pul;
      dy[3] = Q_pul - mt;
      dy[4] = av - Q_sys;
      dy[5] = Q_sys - tc;
      let dP = P_pu - P_lv; dy[6] = (dP < 0 && Q_mt < 0) ? 0 : (dP - Q_mt * p.R_mt) / p.L_mt;
      dP = P_lv - P_ao; dy[7] = (dP < 0 && Q_av < 0) ? 0 : (dP - Q_av * p.R_av) / p.L_av;
      dP = P_vc - P_rv; dy[8] = (dP < 0 && Q_tc < 0) ? 0 : (dP - Q_tc * p.R_tc) / p.L_tc;
      dP = P_rv - P_pa; dy[9] = (dP < 0 && Q_pv < 0) ? 0 : (dP - Q_pv * p.R_pv) / p.L_pv;

      // baroreflex (Ursino 1998)
      const xa = Math.exp((P_t - u.P_n) / u.k_a);
      const fcs = (u.f_min + u.f_max * xa) / (1 + xa);
      const fes = u.f_es_inf + (u.f_es_0 - u.f_es_inf) * Math.exp(-u.k_es * fcs);
      const xv = Math.exp((fcs - u.f_cs_0) / u.k_ev);
      const fev = (u.f_ev_0 + u.f_ev_inf * xv) / (1 + xv);
      dy[10] = 1 / T;
      dy[11] = (P_ao + u.tau_z * p.E_es_ao * dy[4] - P_t) / u.tau_p;
      dy[12] = (fes - z2) / u.D_E;
      dy[13] = (fes - z5) / u.D_V;
      dy[14] = (fev - zv) / u.D_Tv;
      dy[15] = (sigma(u.G_Elv, z2, u) - dElv) / u.tau_Elv;
      dy[16] = (sigma(u.G_Erv, z2, u) - dErv) / u.tau_Erv;
      dy[17] = (sigma(u.G_Rsp, z2, u) - dRsp) / u.tau_Rsp;
      dy[18] = (sigma(u.G_Rep, z2, u) - dRep) / u.tau_Rep;
      dy[19] = (sigma(u.G_Vusv, z5, u) - dVusv) / u.tau_Vusv;
      dy[20] = (sigma(u.G_Vuev, z5, u) - dVuev) / u.tau_Vuev;
      dy[21] = (sigma(u.G_Ts, z2, u) - dTs) / u.tau_Ts;
      dy[22] = (u.G_Tv * zv - dTv) / u.tau_Tv;

      if (aux) {
        aux.P_ao = P_ao; aux.P_lv = P_lv; aux.P_vc = P_vc; aux.P_pu = P_pu; aux.P_pa = P_pa;
        aux.T = T; aux.k_R = k_R; aux.dVu = dVu;
      }
    }
    return derivadas;
  }

  /*
   * Simulates `segundos` seconds with RK4 (dt = 0.001 s) from state y0.
   * Stores in series (Float64Array) the needed variables every `cada` steps, from instant `guardarDesde`.
   * Returns { y: final state, t, P_ao, P_lv, V_lv, P_vc, P_pu, P_pa, Q_av, Q_mt, phi, T, dVu, k_R, medias }.
   */
  function simular(p, u, y0, segundos, opciones) {
    const op = opciones || {};
    const dt = 0.001;
    const pasos = Math.round(segundos / dt);
    const cada = op.cada || 1;
    const desde = Math.round((op.guardarDesde || 0) / dt);
    const nGuardar = Math.floor((pasos - desde) / cada) + 1;
    const nombresSerie = ["P_ao", "P_lv", "V_lv", "P_vc", "P_pu", "P_pa", "Q_av", "Q_mt", "phi", "T", "dVu", "k_R"];
    const serie = {};
    for (const k of nombresSerie) serie[k] = new Float64Array(nGuardar);
    const tSerie = new Float64Array(nGuardar);
    // means of the reflex states over the last `promediar` seconds (calibration)
    const nProm = op.promediar ? Math.round(op.promediar / dt) : 0;
    const sumas = new Float64Array(N_EST);
    let nSumas = 0;

    const der = crearModelo(p, u);
    let y = Float64Array.from(y0);
    const k1 = new Float64Array(N_EST), k2 = new Float64Array(N_EST), k3 = new Float64Array(N_EST), k4 = new Float64Array(N_EST);
    const tmp = new Float64Array(N_EST);
    const aux = {};
    let g = 0;
    for (let i = 0; i <= pasos; i++) {
      if (i >= desde && (i - desde) % cada === 0) {
        der(y, k1, aux);
        tSerie[g] = i * dt;
        serie.P_ao[g] = aux.P_ao; serie.P_lv[g] = aux.P_lv; serie.V_lv[g] = y[0];
        serie.P_vc[g] = aux.P_vc; serie.P_pu[g] = aux.P_pu; serie.P_pa[g] = aux.P_pa;
        serie.Q_av[g] = y[7]; serie.Q_mt[g] = y[6]; serie.phi[g] = y[10];
        serie.T[g] = aux.T; serie.dVu[g] = aux.dVu; serie.k_R[g] = aux.k_R;
        g++;
      }
      if (nProm && i > pasos - nProm) { for (let j = 0; j < N_EST; j++) sumas[j] += y[j]; nSumas++; }
      if (i === pasos) break;
      der(y, k1, null);
      for (let j = 0; j < N_EST; j++) tmp[j] = y[j] + dt / 2 * k1[j];
      der(tmp, k2, null);
      for (let j = 0; j < N_EST; j++) tmp[j] = y[j] + dt / 2 * k2[j];
      der(tmp, k3, null);
      for (let j = 0; j < N_EST; j++) tmp[j] = y[j] + dt * k3[j];
      der(tmp, k4, null);
      for (let j = 0; j < N_EST; j++) y[j] = y[j] + dt / 6 * (k1[j] + 2 * k2[j] + 2 * k3[j] + k4[j]);
      if (op.alProgreso && i % 5000 === 0) op.alProgreso(i / pasos);
    }
    const medias = nSumas ? Array.from(sumas, v => v / nSumas) : null;
    return { y, t: tSerie, ...serie, medias, dt: dt * cada };
  }

  // volume: positive -> added to the vena cava; negative -> removed proportionally from the 6 compartments
  function aplicarVolumen(y, extra) {
    const z = Float64Array.from(y);
    if (extra >= 0) { z[5] += extra; return z; }
    let total = 0;
    for (const i of I_VOL) total += z[i];
    const escala = (total + extra) / total;
    for (const i of I_VOL) z[i] *= escala;
    return z;
  }

  /* Clinical variables over the last `nLat` complete beats (as in the generators). */
  function variablesClinicas(r, nLat) {
    nLat = nLat || 5;
    const n = r.P_ao.length, dt = r.dt;
    const lat = new Int32Array(n);
    for (let i = 0; i < n; i++) lat[i] = Math.floor(r.phi[i]);
    const ultimo = lat[n - 1] - 1;
    const primeros = ultimo - nLat + 1;
    const L = [];
    for (let k = primeros; k <= ultimo; k++) L.push({ k, a: -1, b: -1 });
    for (let i = 0; i < n; i++) {
      const j = lat[i] - primeros;
      if (j >= 0 && j < nLat) { if (L[j].a < 0) L[j].a = i; L[j].b = i; }
    }
    const res = { PAS: [], PAD: [], PAM: [], EDV: [], ESV: [], VS: [], FE: [], FC: [], GCl: [], PVC: [], PAPs: [], PAPd: [], PAPm: [], PAI: [], GAo: [], GMi: [] };
    for (const { a, b } of L) {
      if (a < 0) continue;
      let pasMax = -1e9, padMin = 1e9, sAo = 0, vMax = -1e9, vMin = 1e9, sVc = 0, paMax = -1e9, paMin = 1e9, sPa = 0, sPu = 0;
      let gAo = 0, nAo = 0, gMi = 0, nMi = 0;
      for (let i = a; i <= b; i++) {
        const pao = r.P_ao[i];
        if (pao > pasMax) pasMax = pao; if (pao < padMin) padMin = pao; sAo += pao;
        const v = r.V_lv[i]; if (v > vMax) vMax = v; if (v < vMin) vMin = v;
        sVc += r.P_vc[i]; sPu += r.P_pu[i];
        const pa = r.P_pa[i]; if (pa > paMax) paMax = pa; if (pa < paMin) paMin = pa; sPa += pa;
        if (r.Q_av[i] > 1) { gAo += r.P_lv[i] - pao; nAo++; }
        if (r.Q_mt[i] > 1) { gMi += r.P_pu[i] - r.P_lv[i]; nMi++; }
      }
      const m = b - a + 1;
      const vs = vMax - vMin, fc = 60 / (m * dt);
      res.PAS.push(pasMax); res.PAD.push(padMin); res.PAM.push(sAo / m);
      res.EDV.push(vMax); res.ESV.push(vMin); res.VS.push(vs); res.FE.push(100 * vs / vMax);
      res.FC.push(fc); res.GCl.push(vs * fc / 1000); res.PVC.push(sVc / m);
      res.PAPs.push(paMax); res.PAPd.push(paMin); res.PAPm.push(sPa / m); res.PAI.push(sPu / m);
      res.GAo.push(nAo ? gAo / nAo : NaN); res.GMi.push(nMi ? gMi / nMi : NaN);
    }
    const media = a => a.reduce((s, x) => s + x, 0) / a.length;
    return {
      PAS_mmHg: media(res.PAS), PAD_mmHg: media(res.PAD), PAM_mmHg: media(res.PAM),
      EDV_mL: media(res.EDV), ESV_mL: media(res.ESV), VS_mL: media(res.VS), FE_pct: media(res.FE),
      FC_lpm: media(res.FC), GC_Lmin: media(res.GCl), PVC_mmHg: media(res.PVC),
      PAPs_mmHg: media(res.PAPs), PAPd_mmHg: media(res.PAPd), PAPm_mmHg: media(res.PAPm), PAI_mmHg: media(res.PAI),
      Grad_Ao_medio_mmHg: media(res.GAo), Grad_Mi_medio_mmHg: media(res.GMi),
      var_PAS_mmHg: Math.max(...res.PAS) - Math.min(...res.PAS),
      _latidos: L,
    };
  }

  const APAGADO = { on_E: 0, on_R: 0, on_V: 0, on_T: 0 };

  /*
   * Chronic patient: same as generate_cohorts_v5.py (reflex at rest, 60 s).
   * params: patient parameters (they override SMITH); volumenExtra: mL.
   */
  function simularCronico(params, volumenExtra, opciones) {
    const p = Object.assign({}, SMITH, params);
    p.C = 0.375 * p.period / 0.75;
    const u = Object.assign({}, URSINO, APAGADO);
    const y0 = aplicarVolumen(ESTADO_INICIAL, volumenExtra || 0);
    const r = simular(p, u, y0, 60, Object.assign({ guardarDesde: 0 }, opciones));
    return { clinicas: variablesClinicas(r), serie: r };
  }

  /*
   * Haemorrhage: same as simular_hemorragia in generate_cohorts_v5.py (3 phases).
   * reflejo = false -> the reflex stays off in phase C (for comparison).
   */
  function simularHemorragia(params, volumenExtra, perdidaML, reflejo, opciones) {
    const op = opciones || {};
    const p = Object.assign({}, SMITH, params);
    p.C = 0.375 * p.period / 0.75;
    const prog = f => op.alProgreso && op.alProgreso(f);
    // Phase A: rest, without reflex (30 s)
    let u = Object.assign({}, URSINO, APAGADO);
    let r = simular(p, u, aplicarVolumen(ESTADO_INICIAL, volumenExtra || 0), 30,
      { alProgreso: f => prog(0.16 * f) });
    const reposo = variablesClinicas(r);
    // Phase B: calibration (40 s), slow effectors x10, set point = resting MAP
    u = Object.assign({}, URSINO, APAGADO, { P_n: reposo.PAM_mmHg });
    for (const k of ["tau_Elv", "tau_Erv", "tau_Rsp", "tau_Rep", "tau_Vusv", "tau_Vuev"]) u[k] = URSINO[k] / 10;
    r = simular(p, u, r.y, 40, { cada: 1000000, promediar: 10, alProgreso: f => prog(0.16 + 0.21 * f) });
    const y = Float64Array.from(r.y);
    const m = r.medias;
    for (let j = 15; j <= 22; j++) y[j] = m[j];
    const U = URSINO;
    const refs = {
      Elv_ref: U.Elv_0 + m[15], Erv_ref: U.Erv_0 + m[16],
      Rtot_ref: U.R_sa + 1 / (1 / (U.Rsp_0 + m[17] + U.R_sv) + 1 / (U.Rep_0 + m[18] + U.R_ev)),
      Vu_ref: U.Vusv_0 + m[19] + U.Vuev_0 + m[20], T_ref: U.T_0 + m[21] + m[22],
    };
    // Phase C: haemorrhage (120 s)
    u = Object.assign({}, URSINO, { P_n: reposo.PAM_mmHg }, refs, reflejo === false ? APAGADO : {});
    r = simular(p, u, aplicarVolumen(y, -perdidaML), 120, { alProgreso: f => prog(0.37 + 0.63 * f) });
    const clinicas = variablesClinicas(r);
    clinicas.PAS_reposo_mmHg = reposo.PAS_mmHg;
    clinicas.PAM_reposo_mmHg = reposo.PAM_mmHg;
    clinicas.FC_reposo_lpm = reposo.FC_lpm;
    return { clinicas, reposo, serie: r };
  }

  const API = { SMITH, URSINO, NOMBRES, ESTADO_INICIAL, simular, aplicarVolumen, variablesClinicas,
    simularCronico, simularHemorragia };
  if (typeof module !== "undefined" && module.exports) module.exports = API;
  else raiz.ModeloV5 = API;
})(typeof self !== "undefined" ? self : this);
