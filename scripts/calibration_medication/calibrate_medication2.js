const M = require(__dirname + "/../../web/simulator/model_v5.js"); const S = M.SMITH;
const sim = (f, period = 0.75) => { const p = { period }; for (const k in f) p[k] = S[k] * f[k]; const c = M.simularCronico(p, 0).clinicas; return { PAS: c.PAS_mmHg, PAD: c.PAD_mmHg, FC: c.FC_lpm, GC: c.GC_Lmin, FE: c.FE_pct, PAI: c.PAI_mmHg }; };
const fmt = r => `${r.PAS.toFixed(1)}/${r.PAD.toFixed(1)} FC ${r.FC.toFixed(1)} GC ${r.GC.toFixed(2)} FE ${r.FE.toFixed(1)} PAI ${r.PAI.toFixed(1)}`;
function res2(f, x) { for (let it = 0; it < 15; it++) { const e = f(x); if (Math.hypot(...e) < 0.02) break; const J = [0, 1].map(j => { const xx = x.slice(); xx[j] += 0.01; return f(xx).map((v, i) => (v - e[i]) / 0.01); }); const a = J[0][0], b = J[1][0], c = J[0][1], d = J[1][1], det = a * d - b * c; x = [x[0] - (d * e[0] - b * e[1]) / det, x[1] - (-c * e[0] + a * e[1]) / det]; } return x; }
const HTA = { R_sys: 1.4217893687345786, E_es_ao: 1.6329211997741186 };
const base = sim(HTA); const obj = [base.PAS - 9.1, base.PAD - 5.5];
// vasodilator: R_sys and E_es_ao
let x = res2(x => { const r = sim({ R_sys: HTA.R_sys * Math.exp(x[0]), E_es_ao: HTA.E_es_ao * Math.exp(x[1]) }); return [r.PAS - obj[0], r.PAD - obj[1]]; }, [-0.05, -0.05]);
const rv = sim({ R_sys: HTA.R_sys * Math.exp(x[0]), E_es_ao: HTA.E_es_ao * Math.exp(x[1]) });
console.log("Vasodilatador 2D: R_sys ×", Math.exp(x[0]).toFixed(3), "E_es_ao ×", Math.exp(x[1]).toFixed(3), "|", fmt(rv));
// beta-blocker: HR −10, adjust R_sys and E_es (LV and RV)
const per = 60 / (base.FC - 10);
let y = res2(y => { const r = sim({ ...HTA, R_sys: HTA.R_sys * Math.exp(y[0]), E_es_lvf: Math.exp(y[1]), E_es_rvf: Math.exp(y[1]) }, per); return [r.PAS - obj[0], r.PAD - obj[1]]; }, [0.02, -0.05]);
const rb = sim({ ...HTA, R_sys: HTA.R_sys * Math.exp(y[0]), E_es_lvf: Math.exp(y[1]), E_es_rvf: Math.exp(y[1]) }, per);
console.log("Betabloqueante 2D: R_sys ×", Math.exp(y[0]).toFixed(3), "E_es ×", Math.exp(y[1]).toFixed(3), "|", fmt(rb), "GC", ((rb.GC / base.GC - 1) * 100).toFixed(1) + "%");
const j = JSON.parse(require("fs").readFileSync(__dirname + "/calibration_medication.json"));
j.vasodilatador_2d = { R_sys: Math.exp(x[0]), E_es_ao: Math.exp(x[1]), resultado: rv };
j.betabloqueante_2d = { menos_fc_lpm: 10, R_sys: Math.exp(y[0]), E_es_lvf_y_rvf: Math.exp(y[1]), resultado: rb };
require("fs").writeFileSync(__dirname + "/calibration_medication.json", JSON.stringify(j, null, 1));
