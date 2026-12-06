// Validates model_v5.js against the patients of the v5 database (simulated in OpenCOR)
const fs = require("fs");
const M = require("./model_v5.js");
const filas = fs.readFileSync(__dirname + "/../../data/database_v5_realistic.csv", "utf8").trim().split("\n");
const cab = filas[0].split(",");
const datos = filas.slice(1).map(l => { const v = l.split(","); const o = {}; cab.forEach((c, i) => o[c] = v[i]); return o; });
const PARAM = ["E_es_lvf", "E_es_rvf", "P_0_lvf", "lambda_lvf", "R_sys", "R_pul", "R_av", "R_mt", "E_es_ao", "E_es_vc", "E_es_pa", "period"];
const VARS = ["PAS_mmHg", "PAD_mmHg", "PAM_mmHg", "FE_pct", "FC_lpm", "GC_Lmin", "PVC_mmHg", "PAI_mmHg", "PAPm_mmHg", "Grad_Ao_medio_mmHg", "Grad_Mi_medio_mmHg"];
const porCohorte = {};
for (const d of datos) (porCohorte[d.cohorte] = porCohorte[d.cohorte] || []).push(d);
const N = parseInt(process.argv[2] || "3");
const errMax = {}; VARS.forEach(v => errMax[v] = 0);
let n = 0; const t0 = Date.now();
for (const [coh, lista] of Object.entries(porCohorte)) {
  const elegidos = lista.filter((_, i) => i % Math.floor(lista.length / N) === 0).slice(0, N);
  for (const d of elegidos) {
    const params = {}; PARAM.forEach(k => params[k] = parseFloat(d[k]));
    const extra = parseFloat(d.Vol_total_mL) - 1860;
    const r = d.perdida_mL ? M.simularHemorragia(params, extra, parseFloat(d.perdida_mL), true).clinicas
                           : M.simularCronico(params, extra).clinicas;
    const dif = VARS.map(v => Math.abs(r[v] - parseFloat(d[v])));
    VARS.forEach((v, i) => { if (!isNaN(dif[i])) errMax[v] = Math.max(errMax[v], dif[i]); });
    n++;
    console.log(`${d.id.padEnd(26)} OpenCOR ${(+d.PAS_mmHg).toFixed(1)}/${(+d.PAD_mmHg).toFixed(1)} FC ${(+d.FC_lpm).toFixed(1)} | JS ${r.PAS_mmHg.toFixed(1)}/${r.PAD_mmHg.toFixed(1)} FC ${r.FC_lpm.toFixed(1)} | dif máx ${Math.max(...dif.filter(x => !isNaN(x))).toFixed(3)}`);
  }
}
console.log(`\n${n} pacientes en ${((Date.now() - t0) / 1000).toFixed(1)} s. Error máximo por variable:`);
for (const v of VARS) console.log(`  ${v.padEnd(20)} ${errMax[v].toFixed(4)}`);
