// Calibrates the factors of R_sys and E_es_ao by age to reproduce Framingham (Franklin 1997, group 2)
const M = require(__dirname + "/../../web/simulator/model_v5.js");
const fram = a => { const d = a - 60; return [129 + 0.75*d + 0.007*d*d, 78 - 0.17*d - 0.011*d*d]; };
const ref = fram(45);
const nom = M.simularCronico({}, 0).clinicas;
const sim = (fR, fE) => { const c = M.simularCronico({ R_sys: M.SMITH.R_sys*fR, E_es_ao: M.SMITH.E_es_ao*fE }, 0).clinicas; return [c.PAS_mmHg, c.PAD_mmHg, c.PAM_mmHg, c.GC_Lmin]; };
const VOP = a => { const xs=[25,35,45,55,65,75], ys=[6.1,6.4,6.9,8.1,9.7,10.6]; if(a<=25)return 6.1; if(a>=75)return 10.6; for(let i=0;i<5;i++) if(a<=xs[i+1]) return ys[i]+(ys[i+1]-ys[i])*(a-xs[i])/10; };
let x = [0, 0];   // log fR, log fE
const filas = [];
for (const a of [30,35,40,45,50,55,60,65,70,75,80]) {
  const f = fram(a), obj = [nom.PAS_mmHg + f[0]-ref[0], nom.PAD_mmHg + f[1]-ref[1]];
  for (let it = 0; it < 12; it++) {
    const r = sim(Math.exp(x[0]), Math.exp(x[1]));
    const e = [r[0]-obj[0], r[1]-obj[1]];
    if (Math.hypot(...e) < 0.05) break;
    const h = 0.01, J = [[0,0],[0,0]];
    for (let j = 0; j < 2; j++) { const xx = x.slice(); xx[j] += h; const rr = sim(Math.exp(xx[0]), Math.exp(xx[1])); J[0][j]=(rr[0]-r[0])/h; J[1][j]=(rr[1]-r[1])/h; }
    const det = J[0][0]*J[1][1]-J[0][1]*J[1][0];
    x[0] -= ( J[1][1]*e[0] - J[0][1]*e[1]) / det;
    x[1] -= (-J[1][0]*e[0] + J[0][0]*e[1]) / det;
  }
  const r = sim(Math.exp(x[0]), Math.exp(x[1]));
  filas.push({ edad: a, objetivo: obj.map(v=>+v.toFixed(1)), modelo: r.slice(0,2).map(v=>+v.toFixed(1)), PAM: +r[2].toFixed(1), GC: +r[3].toFixed(2),
    fR: +Math.exp(x[0]).toFixed(3), fE: +Math.exp(x[1]).toFixed(3), fE_VOP: +((VOP(a)/6.9)**2).toFixed(3) });
}
console.table(filas);
require("fs").writeFileSync(__dirname + "/calibration_age.json", JSON.stringify(filas, null, 1));
