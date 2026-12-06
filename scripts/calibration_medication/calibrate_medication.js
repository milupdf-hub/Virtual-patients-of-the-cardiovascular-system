// Calibration of medications with the v5 model (reflex at rest, 60 s)
const M = require(__dirname + "/../../web/simulator/model_v5.js");
const S = M.SMITH;
const sim = (f, vol = 0, period = 0.75) => {
  const p = { period };
  for (const k in f) p[k] = S[k] * f[k];
  const c = M.simularCronico(p, vol).clinicas;
  return { PAS: c.PAS_mmHg, PAD: c.PAD_mmHg, PAM: c.PAM_mmHg, PAMf: (c.PAS_mmHg + 2 * c.PAD_mmHg) / 3, FC: c.FC_lpm, GC: c.GC_Lmin, VS: c.GC_Lmin * 1000 / c.FC_lpm, PAI: c.PAI_mmHg, PVC: c.PVC_mmHg, FE: c.FE_pct };
};
const fmt = r => `${r.PAS.toFixed(1)}/${r.PAD.toFixed(1)} PAMf ${r.PAMf.toFixed(1)} FC ${r.FC.toFixed(1)} GC ${r.GC.toFixed(2)} VS ${r.VS.toFixed(1)} FE ${r.FE.toFixed(1)} PAI ${r.PAI.toFixed(1)} PVC ${r.PVC.toFixed(1)}`;
// 1D and 2D Newton in logarithms
function resolver(n, f, x0) {
  let x = x0.slice();
  for (let it = 0; it < 15; it++) {
    const e = f(x); if (Math.hypot(...e) < 0.02) break;
    const J = []; for (let j = 0; j < n; j++) { const xx = x.slice(); xx[j] += 0.01; const ee = f(xx); J.push(ee.map((v, i) => (v - e[i]) / 0.01)); }
    if (n === 1) x[0] -= e[0] / J[0][0];
    else { const a = J[0][0], b = J[1][0], c = J[0][1], d = J[1][1], det = a * d - b * c; x[0] -= (d * e[0] - b * e[1]) / det; x[1] -= (-c * e[0] + a * e[1]) / det; }
  }
  return x;
}
const salida = {};
// 1) reference hypertensive patient: 154/97 (mean pressure before treatment in Law 2003)
let [lr, le] = resolver(2, x => { const r = sim({ R_sys: Math.exp(x[0]), E_es_ao: Math.exp(x[1]) }); return [r.PAS - 154, r.PAD - 97]; }, [0.3, 0]);
const HTA = { R_sys: Math.exp(lr), E_es_ao: Math.exp(le) };
const base = sim(HTA);
console.log("HTA base  factores", HTA, "\n   ", fmt(base));
salida.hipertenso = { factores: HTA, resultado: base };
const objetivoPAMf = base.PAMf - (9.1 + 2 * 5.5) / 3;   // −9.1/−5.5 → −6.7 of MAP (formula)
// 2) vasodilator (ACE inhibitor/ARB, calcium channel blocker, diuretic in the chronic phase): R_sys
let [lv] = resolver(1, x => [sim({ ...HTA, R_sys: HTA.R_sys * Math.exp(x[0]) }).PAMf - objetivoPAMf], [-0.1]);
const rv = sim({ ...HTA, R_sys: HTA.R_sys * Math.exp(lv) });
console.log("Vasodilatador: R_sys ×", Math.exp(lv).toFixed(3), "\n   ", fmt(rv), "| cambio", (rv.PAS - base.PAS).toFixed(1) + "/" + (rv.PAD - base.PAD).toFixed(1));
salida.vasodilatador = { R_sys: Math.exp(lv), resultado: rv };
// 3) beta-blocker: HR −10 bpm (McAlister 2009: median 8–15) + contractility calibrated for the same fall in MAP
const periodBB = 60 / (base.FC - 10);
let [lb] = resolver(1, x => [sim({ ...HTA, E_es_lvf: Math.exp(x[0]), E_es_rvf: Math.exp(x[0]) }, 0, periodBB).PAMf - objetivoPAMf], [0]);
const rb = sim({ ...HTA, E_es_lvf: Math.exp(lb), E_es_rvf: Math.exp(lb) }, 0, periodBB);
const soloFC = sim(HTA, 0, periodBB);
console.log("Betabloqueante: solo FC −10 →", fmt(soloFC));
console.log("Betabloqueante: period", periodBB.toFixed(3), "E_es ×", Math.exp(lb).toFixed(3), "\n   ", fmt(rb), "| cambio", (rb.PAS - base.PAS).toFixed(1) + "/" + (rb.PAD - base.PAD).toFixed(1), "GC", ((rb.GC / base.GC - 1) * 100).toFixed(0) + "%");
salida.betabloqueante = { menos_fc_lpm: 10, E_es_lvf_y_rvf: Math.exp(lb), resultado: rb, solo_fc: soloFC };
// 4) dobutamine in HF with reduced EF (Beregovich 1975: CO 3.7→6.4, SV 44→64, HR 86→101, MAP unchanged)
const IC = { E_es_lvf: 0.4, R_sys: 1.15 }, volIC = 500, perIC = 60 / 86;
const bIC = sim(IC, volIC, perIC);
console.log("IC FEr base", fmt(bIC));
const perD = 60 / (bIC.FC * 101 / 86);
let [ld, lr2] = resolver(2, x => { const r = sim({ E_es_lvf: 0.4 * Math.exp(x[0]), E_es_rvf: Math.exp(x[0]), R_sys: 1.15 * Math.exp(x[1]) }, volIC, perD); return [r.GC / bIC.GC - 6.4 / 3.7, r.PAM - bIC.PAM]; }, [0.5, -0.3]);
const rd = sim({ E_es_lvf: 0.4 * Math.exp(ld), E_es_rvf: Math.exp(ld), R_sys: 1.15 * Math.exp(lr2) }, volIC, perD);
console.log("Dobutamina: E_es ×", Math.exp(ld).toFixed(3), "R_sys ×", Math.exp(lr2).toFixed(3), "FC ×", (101 / 86).toFixed(3), "\n   ", fmt(rd), "| GC ×", (rd.GC / bIC.GC).toFixed(2), "VS ×", (rd.VS / bIC.VS).toFixed(2));
salida.dobutamina = { E_es_lvf_y_rvf: Math.exp(ld), R_sys: Math.exp(lr2), fc_factor: 101 / 86, base_IC: bIC, resultado: rd };
require("fs").writeFileSync(__dirname + "/calibration_medication.json", JSON.stringify(salida, null, 1));
