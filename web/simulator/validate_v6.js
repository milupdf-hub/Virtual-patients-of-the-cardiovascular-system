// Validates the simulator's model (the code inside simulator.html) against the patients of the
// v6 database (simulated in OpenCOR): chronic, acute cardiogenic shock and haemorrhages, with the
// body size of each patient.   Usage: node web/simulator/validate_v6.js [patients_per_cohort]
const fs = require("fs");
const html = fs.readFileSync(__dirname + "/simulator.html", "utf8");
const codigo = html.split('<script type="text/plain" id="codigo-modelo">')[1].split("</script>")[0];
const modulo = { exports: {} };
new Function("module", "self", codigo)(modulo, undefined);
const M = modulo.exports;

const filas = fs.readFileSync(__dirname + "/../../data/database_v6_realistic.csv", "utf8").trim().split("\n");
const cab = filas[0].split(",");
const datos = filas.slice(1).map(l => { const v = l.split(","); const o = {}; cab.forEach((c, i) => o[c] = v[i]); return o; });
const PARAM = ["E_es_lvf", "E_es_rvf", "P_0_lvf", "lambda_lvf", "R_sys", "R_pul", "R_av", "R_mt", "E_es_ao", "E_es_vc", "E_es_pa", "period"];
// parameters that change with body size s (like DIVIDIR_POR_S and MULTIPLICAR_POR_S in the v6 generators)
const DIVIDIR = ["E_es_lvf", "E_es_rvf", "E_es_spt", "E_es_pa", "E_es_pu", "E_es_ao", "E_es_vc", "lambda_lvf", "lambda_rvf",
  "lambda_spt", "lambda_pcd", "R_mt", "R_av", "R_tc", "R_pv", "R_pul", "R_sys", "L_mt", "L_av", "L_tc", "L_pv"];
const MULTIPLICAR = ["V_0_pcd", "V_d_spt", "V_0_spt"];
const REFLEJO = ["Vusv_0", "Vuev_0", "G_Vusv", "G_Vuev"];
const VARS = ["PAS_mmHg", "PAD_mmHg", "PAM_mmHg", "FE_pct", "FC_lpm", "GC_Lmin", "PVC_mmHg", "PAI_mmHg", "PAPm_mmHg",
  "Grad_Ao_medio_mmHg", "Grad_Mi_medio_mmHg"];
const num = x => (x === undefined || x === "") ? NaN : parseFloat(x);

function parametros(d, sinEnfermedad) {
  const s = num(d.factor_tamano), p = {};
  for (const k of DIVIDIR) p[k] = M.SMITH[k] / s;
  for (const k of MULTIPLICAR) p[k] = M.SMITH[k] * s;
  for (const k of PARAM) {
    p[k] = num(d[k]);
    const f = num(d["factor_" + k]);
    if (sinEnfermedad && !isNaN(f)) p[k] /= f;          // the same person before the shock
  }
  const ursino = {}; for (const k of REFLEJO) ursino[k] = M.URSINO[k] * s;
  return { p, ursino, s };
}

const porCohorte = {};
for (const d of datos) (porCohorte[d.cohorte] = porCohorte[d.cohorte] || []).push(d);
const N = parseInt(process.argv[2] || "10");
const errMax = {}; VARS.forEach(v => errMax[v] = 0);
let n = 0; const t0 = Date.now();
for (const [coh, lista] of Object.entries(porCohorte)) {
  const elegidos = lista.filter((_, i) => i % Math.floor(lista.length / N) === 0).slice(0, N);
  for (const d of elegidos) {
    const { p, ursino, s } = parametros(d, false);
    const extra = num(d.Vol_total_mL) - 1860;
    let r;
    if (coh === "shock_cardiogenico") {
      const antes = parametros(d, true);
      const volPat = s * num(d.volumen_extra_patologia_mL);
      r = M.simularShockAgudo(antes.p, p, extra - volPat, volPat, true, { ursino }).clinicas;
    } else if (!isNaN(num(d.perdida_mL))) {
      r = M.simularHemorragia(p, extra, num(d.perdida_mL), true, { ursino }).clinicas;
    } else {
      r = M.simularCronico(p, extra, { ursino }).clinicas;
    }
    const dif = VARS.map(v => Math.abs(r[v] - num(d[v])));
    VARS.forEach((v, i) => { if (!isNaN(dif[i])) errMax[v] = Math.max(errMax[v], dif[i]); });
    n++;
  }
  process.stdout.write(`${coh} `);
}
console.log(`\n\n${n} pacientes de la base v6 en ${((Date.now() - t0) / 1000).toFixed(0)} s. Diferencia máxima con OpenCOR:`);
for (const v of VARS) console.log(`  ${v.padEnd(20)} ${errMax[v].toFixed(4)}`);
