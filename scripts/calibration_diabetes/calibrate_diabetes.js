// Diabetes: factor on lambda_lvf that raises the left atrial pressure by the amount indicated by E/e'
// Zoppini 2018: E/e' +2.02 in type 2 diabetes; Nagueh 1997: PCWP = 1.24·(E/e') + 1.9 → +2.5 mmHg
const M = require(__dirname + "/../../web/simulator/model_v5.js"); const S = M.SMITH;
const sim = f => { const p = {}; for (const k in f) p[k] = S[k] * f[k]; const c = M.simularCronico(p, 0).clinicas; return c; };
const base = sim({});
const resultado = {};
for (const [nombre, dEe] of [["global", 2.02], ["sin_HTA", 1.81]]) {
  const objetivo = base.PAI_mmHg + 1.24 * dEe;
  let x = 0;
  for (let it = 0; it < 15; it++) {
    const e = sim({ lambda_lvf: Math.exp(x) }).PAI_mmHg - objetivo;
    if (Math.abs(e) < 0.01) break;
    const d = (sim({ lambda_lvf: Math.exp(x + 0.01) }).PAI_mmHg - objetivo - e) / 0.01;
    x -= e / d;
  }
  const r = sim({ lambda_lvf: Math.exp(x) });
  resultado[nombre] = { delta_Ee: dEe, delta_PAI_objetivo: 1.24 * dEe, factor_lambda_lvf: Math.exp(x),
    PAS: r.PAS_mmHg, PAD: r.PAD_mmHg, GC: r.GC_Lmin, FE: r.FE_pct, EDV: r.EDV_mL, PAI: r.PAI_mmHg, PAPm: r.PAPm_mmHg };
  console.log(nombre, "lambda_lvf ×", Math.exp(x).toFixed(3), "| PAI", base.PAI_mmHg.toFixed(2), "→", r.PAI_mmHg.toFixed(2),
    "| tensión", r.PAS_mmHg.toFixed(1) + "/" + r.PAD_mmHg.toFixed(1), "GC", r.GC_Lmin.toFixed(2), "FE", r.FE_pct.toFixed(1), "EDV", r.EDV_mL.toFixed(1), "PAPm", r.PAPm_mmHg.toFixed(1));
}
console.log("base: PAI", base.PAI_mmHg.toFixed(2), "tensión", base.PAS_mmHg.toFixed(1) + "/" + base.PAD_mmHg.toFixed(1), "GC", base.GC_Lmin.toFixed(2), "FE", base.FE_pct.toFixed(1), "EDV", base.EDV_mL.toFixed(1));
// check: the same factor in a 70-year-old patient
const viejo = sim({ R_sys: 1.129, E_es_ao: 1.639 }), viejoD = sim({ R_sys: 1.129, E_es_ao: 1.639, lambda_lvf: resultado.global.factor_lambda_lvf });
console.log("70 años: PAI", viejo.PAI_mmHg.toFixed(2), "→", viejoD.PAI_mmHg.toFixed(2));
resultado.base = { PAI: base.PAI_mmHg, PAS: base.PAS_mmHg, PAD: base.PAD_mmHg, GC: base.GC_Lmin, FE: base.FE_pct, EDV: base.EDV_mL };
require("fs").writeFileSync(__dirname + "/calibration_diabetes.json", JSON.stringify(resultado, null, 1));
