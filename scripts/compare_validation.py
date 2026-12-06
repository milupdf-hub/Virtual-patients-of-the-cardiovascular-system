import sys, pandas as pd, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
ref = pd.read_csv(sys.argv[1]); mio = pd.read_csv(sys.argv[2])
for d in (ref, mio):
    d.columns = [c.split("|")[-1].split("(")[0].strip() for c in d.columns]
ref = ref.set_index(ref.time.round(3)); mio = mio.set_index(mio.time.round(3))
t = ref.index[ref.index <= mio.index.max()]
vars_ = ["V_lv","V_rv","V_spt","V_ao","V_vc","V_pa","V_pu","P_lv","P_rv","P_ao","P_pa","P_pu","P_vc","Q_av","Q_mt","Q_pv","Q_tc"]
filas=[]
for v in vars_:
    e=(mio.loc[t,v]-ref.loc[t,v]).abs(); pico=ref.loc[t,v].abs().max()
    filas.append({"variable":v,"err_max_%":100*e.max()/pico,"err_p99_%":100*e.quantile(.99)/pico,"err_medio_%":100*e.mean()/pico,"t_err_max":e.idxmax()})
tab=pd.DataFrame(filas); print(tab.round(3).to_string(index=False))
# without the first beat
t2=t[t>=0.75]
print("\nSin el primer latido:")
for v in ["P_ao","V_lv","Q_av","Q_mt"]:
    e=(mio.loc[t2,v]-ref.loc[t2,v]).abs(); pico=ref.loc[t2,v].abs().max()
    print(v, round(100*e.max()/pico,3), round(100*e.quantile(.99)/pico,3))
print("\nQ_av min primeros 0.3 s  ref:", ref.loc[ref.index<0.3,"Q_av"].min(), " mio:", mio.loc[mio.index<0.3,"Q_av"].min())
print("Q_av mio <0.3s cada 0.05:", mio.loc[[0,0.05,0.1,0.15,0.2,0.25,0.28],"Q_av"].round(1).tolist())
fig,ax=plt.subplots(4,1,figsize=(11,10),sharex=True)
for a,(v,u) in zip(ax,[("V_lv","mL"),("P_ao","mmHg"),("Q_av","mL/s"),("Q_mt","mL/s")]):
    a.plot(t,ref.loc[t,v],lw=2.2,color="#1f6fb4",label="Naomi: CVODE (máx. paso 0,00025 s)")
    a.plot(t,mio.loc[t,v],"--",lw=1.4,color="#e0632a",label="Miloud: Runge-Kutta 4 (paso 0,001 s)")
    a.set_ylabel(f"{v} ({u})"); a.grid(alpha=.3)
ax[0].legend(loc="upper right",fontsize=9); ax[-1].set_xlabel("Tiempo (s)")
fig.suptitle("Validación: tu simulación frente a la referencia de Naomi (0–5 s)")
plt.tight_layout(); plt.savefig("validacion_curvas.png",dpi=130)
fig,ax=plt.subplots(1,2,figsize=(11,4))
for a,v in zip(ax,["Q_av","Q_mt"]):
    w=t[(t>=3.0)&(t<=3.75)]
    a.plot(w,ref.loc[w,v],lw=2.2,color="#1f6fb4",label="Naomi (CVODE)")
    a.plot(w,mio.loc[w,v],"--",lw=1.4,color="#e0632a",label="Miloud (RK4)")
    a.set_title(f"{v}: un latido ampliado (3–3,75 s)"); a.set_xlabel("Tiempo (s)"); a.set_ylabel("mL/s"); a.grid(alpha=.3)
ax[0].legend(fontsize=9); plt.tight_layout(); plt.savefig("validacion_zoom_flujos.png",dpi=130)
tab.round(4).to_csv("validacion_errores.csv",index=False)
