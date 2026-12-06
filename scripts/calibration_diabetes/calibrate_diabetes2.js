// Diabetes with chronic compensation: lambda_lvf and volume such that LAP +2.5 mmHg and MAP unchanged
const M = require(__dirname + "/../../web/simulator/model_v5.js"); const S = M.SMITH;
const sim = (fl, vol) => M.simularCronico({ lambda_lvf: S.lambda_lvf * fl }, vol).clinicas;
const base = sim(1, 0);
const out = {};
for (const [nombre, dEe] of [["global", 2.02], ["sin_HTA", 1.81]]) {
  const obj = [base.PAI_mmHg + 1.24 * dEe, base.PAM_mmHg];
  let x = [0.2, 100];
  for (let it = 0; it < 15; it++) {
    const r = sim(Math.exp(x[0]), x[1]); const e = [r.PAI_mmHg - obj[0], r.PAM_mmHg - obj[1]];
    if (Math.hypot(...e) < 0.01) break;
    const h = [0.01, 5], J = [0, 1].map(j => { const xx = x.slice(); xx[j] += h[j]; const rr = sim(Math.exp(xx[0]), xx[1]); return [(rr.PAI_mmHg - r.PAI_mmHg) / h[j], (rr.PAM_mmHg - r.PAM_mmHg) / h[j]]; });
    const a = J[0][0], b = J[1][0], c = J[0][1], d = J[1][1], det = a * d - b * c;
    x = [x[0] - (d * e[0] - b * e[1]) / det, x[1] - (-c * e[0] + a * e[1]) / det];
  }
  const r = sim(Math.exp(x[0]), x[1]);
  out[nombre] = { delta_Ee: dEe, factor_lambda_lvf: Math.exp(x[0]), volumen_extra_mL: x[1], PAS: r.PAS_mmHg, PAD: r.PAD_mmHg, PAM: r.PAM_mmHg, GC: r.GC_Lmin, FE: r.FE_pct, EDV: r.EDV_mL, PAI: r.PAI_mmHg, PVC: r.PVC_mmHg, PAPm: r.PAPm_mmHg };
  console.log(nombre, "lambda ×", Math.exp(x[0]).toFixed(3), "vol +", x[1].toFixed(0), "mL | PAI", r.PAI_mmHg.toFixed(2), "tensión", r.PAS_mmHg.toFixed(1) + "/" + r.PAD_mmHg.toFixed(1), "PAM", r.PAM_mmHg.toFixed(1), "GC", r.GC_Lmin.toFixed(2), "FE", r.FE_pct.toFixed(1), "EDV", r.EDV_mL.toFixed(1), "PVC", r.PVC_mmHg.toFixed(1), "PAPm", r.PAPm_mmHg.toFixed(1));
}
const prev = JSON.parse(require("fs").readFileSync(__dirname + "/calibration_diabetes.json"));
prev.con_compensacion = out;
require("fs").writeFileSync(__dirname + "/calibration_diabetes.json", JSON.stringify(prev, null, 1));
