# FLYIST ucus bilgisayari - sematik bilesen simulasyonlari (davranissal devre modelleri)
import sys, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.stdout.reconfigure(encoding='utf-8')
OUT = sys.argv[1]
plt.rcParams.update({'figure.dpi':110,'font.size':10,'axes.grid':True,'grid.alpha':0.3})
R = {}  # sonuclar

# ---------- ortak modeller ----------
def schottky_I(v, vf0=0.25, rd=0.08):           # B340A yaklasik
    return np.maximum(0.0, (v - vf0)/rd)
VREF_BUCK=0.768; R13=59e3; R14=10e3; VBUCK=VREF_BUCK*(1+R13/R14)
# yukler (varsayim): 3V3 MCU 80mA, 3V3_PER 100mA, LoRa 5V 110mA (TX), LED ~3mA
I3V3=0.08; I3PER=0.10; ILORA=0.11
I5=I3V3+I3PER+ILORA+0.003+0.004               # 5V_SYS toplam (LDO girisi = cikis akimi + Iq)
EFF=0.90

# ======================= 1) PYRO DARBESI =======================
def pyro(Voc, Rb, Ip=10.0, t0=0.1, Tp=0.5, T=0.8, dt=10e-6):
    C=2*470e-6+10e-6+0.1e-6; Rfb=0.05        # C20/C21/C22/C23, FB3 DCR
    n=int(T/dt); t=np.arange(n)*dt
    vb=np.zeros(n); vin=np.zeros(n); v5=np.zeros(n); v33=np.zeros(n); rst=np.zeros(n)
    vc=Voc-0.45; on=True; rst_t=0.0
    for k in range(n):
        ip = Ip if t0<=t[k]<t0+Tp else 0.0
        # D3 akimi (pil -> kondansator bankasi), implisit cozum
        idd = max(0.0, (Voc - Rb*ip - 0.25 - vc)/(Rb + 0.08 + Rfb))
        vterm = Voc - Rb*(ip+idd)
        # buck: UVLO ~3.9V dusen / 4.2V yukselen, max duty ~%85
        if on and vc < 3.9: on=False
        if not on and vc > 4.2: on=True
        vbo = min(VBUCK, 0.85*vc) if on else 0.0
        v5k = max(0.0, vbo - 0.30)               # D4
        v33k = max(0.0, min(3.3, v5k - 0.10))    # AP2112 dropout @~100mA
        pin = (v5k*I5)/EFF if on else 0.0
        il = pin/max(vc,1.0)
        vc += (idd - il)/C*dt
        vb[k]=vterm; vin[k]=vc; v5[k]=v5k; v33[k]=v33k
        # TPS3828-33: esik 2.93V, 200ms reset suresi
        if v33k < 2.93: rst_t = 0.2
        else: rst_t = max(0.0, rst_t-dt)
        rst[k] = 1 if rst_t>0 else 0
    return t, vb, vin, v5, v33, rst

fig, ax = plt.subplots(2,2, figsize=(13,8), sharex=True)
for a,(Voc,Rb,ttl) in zip(ax.flat, [(7.4,0.10,'Nominal pil 7.4 V, toplam direnc 0.10 Ω (iyi pil)'),
                                     (7.4,0.20,'Nominal pil 7.4 V, 0.20 Ω (sinirda)'),
                                     (7.0,0.30,'Yari bos 7.0 V, 0.30 Ω (kotu pil/kablo)'),
                                     (6.6,0.15,'Bitmeye yakin 6.6 V, 0.15 Ω')]):
    t,vb,vin,v5,v33,rst = pyro(Voc,Rb)
    a.plot(t*1e3,vb,label='VBAT (XT30)',color='tab:red',alpha=.7)
    a.plot(t*1e3,vin,label='VIN_BUCK (D3 sonrasi)',color='tab:orange')
    a.plot(t*1e3,v5,label='5V_SYS',color='tab:blue')
    a.plot(t*1e3,v33,label='+3V3 (MCU)',color='tab:green',lw=2)
    if rst.any(): a.fill_between(t*1e3,0,9,where=rst>0,color='red',alpha=.12,label='MCU RESET')
    a.axvspan(100,600,color='gray',alpha=.07); a.set_title(ttl,fontsize=10); a.set_ylim(0,9)
    a.set_ylabel('V'); R[f'pyro_{Voc}_{Rb}']=(vin.min(), v33.min(), bool(rst.any()))
ax[0,0].legend(fontsize=8,loc='lower left'); ax[1,0].set_xlabel('zaman (ms)'); ax[1,1].set_xlabel('zaman (ms)')
fig.suptitle('1) Pyro atesleme darbesi: 10 A, 0.5 s (gri alan) — MCU beslemesi ayakta kaliyor mu?',fontweight='bold')
fig.tight_layout(); fig.savefig(f'{OUT}/01_pyro_darbesi.png'); plt.close(fig)

# guvenli bolge haritasi
Vocs=np.linspace(6.4,8.4,21); Rbs=np.linspace(0.02,0.40,20); M=np.zeros((len(Rbs),len(Vocs)))
for i,Rb in enumerate(Rbs):
    for j,Voc in enumerate(Vocs):
        t,vb,vin,v5,v33,rst = pyro(Voc,Rb,T=0.65,dt=50e-6); M[i,j]=v33.min()
fig,a=plt.subplots(figsize=(9,6))
cs=a.contourf(Vocs,Rbs*1000,M,levels=[0,2.93,3.2,3.29,3.31],colors=['#e74c3c','#f39c12','#f7dc6f','#58d68d'])
a.contour(Vocs,Rbs*1000,M,levels=[2.93],colors='k',linewidths=2)
cb=fig.colorbar(cs); cb.set_label('darbe sirasinda en dusuk +3V3 (V)')
a.set_xlabel('Pil acik devre gerilimi (V)  [2S: 8.4 dolu … 6.4 bos]'); a.set_ylabel('Pil + kablo + XT30 + anahtar toplam direnci (mΩ)')
a.set_title('1b) Pyro 10 A / 0.5 s: guvenli bolge (yesil = +3V3 hic dusmuyor, kirmizi = RESET)',fontsize=10)
fig.tight_layout(); fig.savefig(f'{OUT}/02_pyro_guvenli_bolge.png'); plt.close(fig)

# ======================= 2) BUCK (TPS563201) ANAHTARLAMA =======================
def buck(Vin=7.4, T=3.0e-3, dt=4e-9):
    L=3.3e-6; DCR=0.031; Co=2*12e-6; ESR=0.003; C5=25e-6; fsw=580e3
    n=int(T/dt); il=0.0; vo=0.0; v5=0.0; ilf=0.0; sw=False; ton_end=0; toff_min_end=0
    dec=25; rec=[]; nsw=0
    for k in range(n):
        t=k*dt
        vref = VREF_BUCK*min(1.0,t/1.0e-3)                       # 1 ms soft-start
        iload = 0.45 if 2.0e-3<=t<2.6e-3 else 0.15               # LoRa TX darbesi
        vfb = (vo + ESR*0 + 0.04*(il-ilf))*R14/(R13+R14)          # D-CAP2 benzeri dalga enjeksiyonu
        if sw and t>=ton_end: sw=False; toff_min_end=t+220e-9
        if (not sw) and t>=toff_min_end and vfb<vref:
            sw=True; ton_end=t+VBUCK/(Vin*fsw); nsw+=1
        vl = (Vin if sw else 0.0) - vo - il*DCR
        il += vl/L*dt
        if not sw and il<0: il=0.0                               # Eco-mode (diyot emulasyonu)
        ilf += (il-ilf)*dt/20e-6
        id4 = max(0.0,(vo-v5-0.25)/0.15)
        vo += (il-id4)/Co*dt
        v5 += (id4-iload)/C5*dt if v5>0 or id4>iload else 0
        if k%dec==0: rec.append((t,il,vo,v5,iload))
    return np.array(rec)
r=buck()
t,il,vo,v5,iload=r.T
fig,ax=plt.subplots(2,2,figsize=(13,8))
a=ax[0,0]; a.plot(t*1e3,vo,label='buck cikisi (FB noktasi)'); a.plot(t*1e3,v5,label='5V_SYS (D4 sonrasi)'); a.set_title('Acilis (1 ms soft-start) ve LoRa TX yuk basamagi (2.0–2.6 ms)',fontsize=10); a.legend(fontsize=8); a.set_xlabel('ms'); a.set_ylabel('V')
a2=a.twinx(); a2.plot(t*1e3,iload,'k--',lw=.8); a2.set_ylabel('yuk akimi (A)'); a2.set_ylim(0,2); a2.grid(False)
a=ax[0,1]; a.plot(t*1e3,il,lw=.5,color='tab:purple'); a.set_title('Bobin (L2) akimi',fontsize=10); a.set_xlabel('ms'); a.set_ylabel('A')
a.axhline(5.4,color='r',ls='--'); a.text(0.1,5.1,'SRP5030T-3R3M doyma ~5.4 A',color='r',fontsize=8); a.set_ylim(-0.2,6)
m=(t>2.40e-3)&(t<2.42e-3)
a=ax[1,0]; a.plot((t[m]-t[m][0])*1e6,il[m],color='tab:purple'); a.set_title('Zoom: bobin akimi dalgalanmasi (0.45 A yukte)',fontsize=10); a.set_xlabel('µs'); a.set_ylabel('A')
a=ax[1,1]; m2=(t>1.6e-3)&(t<1.95e-3); a.plot((t[m2])*1e3,(v5[m2]-v5[m2].mean())*1e3); a.set_title('5V_SYS dalgalanmasi (0.15 A, Eco-mode)',fontsize=10); a.set_xlabel('ms'); a.set_ylabel('mV (ortalamadan sapma)')
fig.suptitle(f'2) TPS563201 buck: VIN=7.4 V → {VBUCK:.2f} V, L2=3.3 µH, C25/C26=2×22 µF',fontweight='bold'); fig.tight_layout(); fig.savefig(f'{OUT}/03_buck_anahtarlama.png'); plt.close(fig)
ss=(t>1.5e-3)&(t<2.0e-3); tx=(t>2.0e-3)&(t<2.7e-3)
R['buck']=dict(v5_ss=v5[ss].mean(), v5_rip=(v5[ss].max()-v5[ss].min())*1e3, vo_ss=vo[ss].mean(), v5_min_tx=v5[tx].min(), v5_max_tx=v5[tx].max(), il_peak=il.max(),
               il_rip_tx=(il[(t>2.4e-3)&(t<2.42e-3)].max()-il[(t>2.4e-3)&(t<2.42e-3)].min()))

# ======================= 3) LDO + MONTE CARLO TOLERANS =======================
rng=np.random.default_rng(1); N=20000
vref=rng.uniform(0.749,0.787,N); r13=59e3*(1+rng.uniform(-.01,.01,N)); r14=10e3*(1+rng.uniform(-.01,.01,N))
vbk=vref*(1+r13/r14); vd4=rng.uniform(0.25,0.40,N); v5mc=vbk-vd4
v33mc=3.3*(1+rng.uniform(-0.02,0.02,N))                 # AP2112 ±2%
r16=100e3*(1+rng.uniform(-.01,.01,N)); r17=33e3*(1+rng.uniform(-.01,.01,N))
vb_true=7.4; vadc=vb_true*r17/(r16+r17); code=np.round(vadc/v33mc*4095)
vb_meas_noc=code/4095*3.3*(133/33)                      # VDDA'yi 3.30 kabul eden firmware
vrefint=1.21*(1+rng.uniform(-0.0,0.0,N))                # fabrika kalibrasyonlu VREFINT ile duzeltme
vb_meas_cal=code/4095*v33mc*(133/33)
fig,ax=plt.subplots(1,3,figsize=(15,4.6))
a=ax[0]; a.hist(vbk,80,color='tab:blue',alpha=.7,label='buck cikisi'); a.hist(v5mc,80,color='tab:orange',alpha=.7,label='5V_SYS (D4 sonrasi)'); a.set_title('Buck cikisi toleransi (R13/R14 %1, Vref ±%2.5)',fontsize=10); a.legend(fontsize=8); a.set_xlabel('V')
a=ax[1]
vin_s=np.linspace(2.5,5.5,200)
for il_,c in [(0.05,'tab:green'),(0.3,'tab:olive'),(0.6,'tab:red')]:
    vdo=0.25*il_/0.6+0.02; a.plot(vin_s,np.minimum(3.3,np.maximum(0,vin_s-vdo)),c,label=f'{il_*1000:.0f} mA')
a.axvspan(v5mc.min(),v5mc.max(),color='tab:orange',alpha=.15,label='5V_SYS calisma araligi'); a.set_title('AP2112K-3.3: giris → cikis (dropout)',fontsize=10); a.set_xlabel('5V_SYS (V)'); a.set_ylabel('+3V3 / +3V3_PER (V)'); a.legend(fontsize=8)
a=ax[2]; a.hist(vb_meas_noc-vb_true,80,alpha=.7,color='tab:red',label='VDDA=3.30 varsayilirsa'); a.hist(vb_meas_cal-vb_true,80,alpha=.7,color='tab:green',label='VREFINT ile kalibre'); a.set_title('Pil gerilimi olcum hatasi (gercek 7.40 V)',fontsize=10); a.set_xlabel('olcum hatasi (V)'); a.legend(fontsize=8)
fig.suptitle('3) Tolerans analizi (Monte Carlo, 20 000 kart) ve LDO',fontweight='bold'); fig.tight_layout(); fig.savefig(f'{OUT}/04_tolerans_ldo.png'); plt.close(fig)
R['mc']=dict(vb=(vbk.min(),vbk.max()), v5=(v5mc.min(),v5mc.max()), err_noc=(np.percentile(vb_meas_noc-vb_true,0.5),np.percentile(vb_meas_noc-vb_true,99.5)), err_cal=(np.percentile(vb_meas_cal-vb_true,0.5),np.percentile(vb_meas_cal-vb_true,99.5)))

# ======================= 4) PIL OLCUMU (R16/R17/C34) + VBUS ALGILAMA =======================
fig,ax=plt.subplots(1,3,figsize=(15,4.6))
vb=np.linspace(5.5,8.6,100); a=ax[0]; a.plot(vb,vb*33/133,label='VBAT_SENSE (PB1)'); a.axhline(3.3,color='r',ls='--',label='ADC ust siniri 3.3 V')
a2=a.twinx(); a2.plot(vb,np.round(vb*33/133/3.3*4095),color='tab:gray',lw=.8); a2.set_ylabel('ADC kodu (12 bit)'); a2.grid(False)
a.set_xlabel('VBAT (V)'); a.set_ylabel('V'); a.set_title('Pil bolucu 100k/33k: 8.4 V → 2.08 V',fontsize=10); a.legend(fontsize=8,loc='upper left')
# pyro sirasinda ADC'nin gordugu
t,vbt,vin,v5,v33,rst=pyro(7.4,0.10); tau=(100e3*33e3/133e3)*100e-9; y=np.zeros_like(vbt); y[0]=vbt[0]*33/133
for k in range(1,len(t)): y[k]=y[k-1]+(vbt[k]*33/133-y[k-1])*(t[1]-t[0])/tau
a=ax[1]; a.plot(t*1e3,vbt,label='VBAT (gercek)'); a.plot(t*1e3,y*133/33,label=f'ADC\'den hesaplanan (τ={tau*1e3:.1f} ms)'); a.set_xlim(90,130); a.set_xlabel('ms'); a.set_ylabel('V'); a.legend(fontsize=8); a.set_title('Pyro aninda pil olcumu (zoom)',fontsize=10)
vbus=np.linspace(0,5.6,100); a=ax[2]; a.plot(vbus,vbus*39/61,label='USB_VBUS_SENSE (PA9)'); a.axhline(3.6,color='r',ls='--',label='PA9 FT pin: 5 V toleransli'); a.axhline(2.0,color='tab:gray',ls=':',label='VIH (~2.0 V)')
a.axvspan(4.75,5.25,color='tab:green',alpha=.15,label='USB VBUS araligi'); a.set_xlabel('VBUS (V)'); a.set_ylabel('V'); a.legend(fontsize=8); a.set_title('VBUS algilama 22k/39k: 5 V → 3.20 V',fontsize=10)
fig.suptitle('4) Olcum devreleri: pil gerilimi ve USB takili algilama',fontweight='bold'); fig.tight_layout(); fig.savefig(f'{OUT}/05_olcum_devreleri.png'); plt.close(fig)
R['sense']=dict(tau_ms=tau*1e3, v84=8.4*33/133, vbus5=5*39/61, vbus525=5.25*39/61)

# ======================= 5) USB TAKMA ANI (hot-plug) =======================
def hotplug(Rf1, use_tvs=True, T=150e-6, dt=1e-9):
    Lc=0.7e-6; Rc=0.12; Lfb=0.3e-6; Rfb=0.05; C17=8e-6; C5=30e-6; Rload=5.0/0.30
    n=int(T/dt); i=0.0; v=0.0; v5=0.0; rec=[]
    for k in range(n):
        vs = 5.0
        itvs = max(0.0,(v-6.4)/0.064) if use_tvs else 0.0
        id2 = max(0.0,(v-v5-0.30)/0.10)
        i += (vs - v - i*(Rc+Rf1+Rfb))/(Lc+Lfb)*dt
        v += (i - itvs - id2)/C17*dt
        v5 += (id2 - v5/Rload)/C5*dt
        if k%50==0: rec.append((k*dt,v,i,v5))
    return np.array(rec)
fig,ax=plt.subplots(1,2,figsize=(13,4.6))
for Rf1,lab,c in [(0.40,'F1 tipik 0.40 Ω','tab:blue'),(0.15,'F1 min 0.15 Ω','tab:orange'),(0.0,'F1 yok (karsilastirma)','tab:red')]:
    r=hotplug(Rf1); ax[0].plot(r[:,0]*1e6,r[:,1],c,label=lab); ax[1].plot(r[:,0]*1e6,r[:,2],c,label=lab); R[f'hp_{Rf1}']=(r[:,1].max(), r[:,2].max())
r=hotplug(0.0,use_tvs=False); ax[0].plot(r[:,0]*1e6,r[:,1],'k:',label='F1 ve TVS yok'); R['hp_none']=r[:,1].max()
ax[0].axhline(6.4,color='gray',ls='--'); ax[0].text(100,6.5,'SMF5.0A iletime baslar',fontsize=8)
ax[0].set_title('VBUS_F gerilimi (C17 uzerinde)',fontsize=10); ax[0].set_xlabel('µs'); ax[0].set_ylabel('V'); ax[0].legend(fontsize=8)
ax[1].set_title('Kablodan cekilen ani akim',fontsize=10); ax[1].set_xlabel('µs'); ax[1].set_ylabel('A'); ax[1].legend(fontsize=8)
fig.suptitle('5) USB kablosu takildigi an: 1 m kablo (0.7 µH) + F1 + FB2 + C17 10 µF',fontweight='bold'); fig.tight_layout(); fig.savefig(f'{OUT}/06_usb_takma_ani.png'); plt.close(fig)

# ======================= 6) ESD 8 kV (IEC 61000-4-2) USB D+ hattinda =======================
def iec(t, kv=8):
    I1,I2,t1,t2,t3,t4,nn=16.6,9.3,1.1e-9,2e-9,12e-9,37e-9,1.8
    k1=np.exp(-t1/t2*(nn*t2/t1)**(1/nn)); k2=np.exp(-t3/t4*(nn*t4/t3)**(1/nn))
    f=lambda tt,ta,tb,I,kk: I/kk*(tt/ta)**nn/(1+(tt/ta)**nn)*np.exp(-tt/tb)
    return (f(t,t1,t2,I1,k1)+f(t,t3,t4,I2,k2))*kv/4
def esd(with_r6=True, dt=2e-12, T=120e-9):
    n=int(T/dt); t=np.arange(n)*dt; ig=iec(t)
    Lp=1.0e-9                                    # TVS paket+iz enduktansi
    Lser=70e-9 if with_r6 else 3e-9              # L1 ortak mod bobini (tek hat darbesi icin etkin)
    Rser=22.0 if with_r6 else 0.5                # R6
    Cpin=5e-12; vd=0.0; iser=0.0; vp=0.0; out=np.zeros((n,3)); ipre=0.0
    for k in range(n):
        # generator akimi -> TVS ve seri yol; TVS: 6.1V + 0.35 ohm
        itvs=max(0.0, ig[k]-iser)
        vt = (6.1+0.35*itvs if itvs>0 else 0.0) + Lp*(ig[k]-ipre)/dt; ipre=ig[k]
        imcu = max(0.0,(vp-3.3-0.6)/1.0)         # STM32 ic ESD diyodu VDD'ye
        iser += (vt - vp - iser*Rser)/Lser*dt
        vp += (iser - imcu)/Cpin*dt
        out[k]=(vt,vp,imcu)
    return t,ig,out
fig,ax=plt.subplots(1,3,figsize=(15,4.6))
t,ig,o1=esd(True); _,_,o0=esd(False)
ax[0].plot(t*1e9,ig); ax[0].set_title('IEC 61000-4-2 8 kV temas desarji akimi',fontsize=10); ax[0].set_xlabel('ns'); ax[0].set_ylabel('A')
ax[1].plot(t*1e9,o1[:,0],color='tab:orange'); ax[1].set_title('USBLC6 (U3) uzerindeki gerilim',fontsize=10); ax[1].set_xlabel('ns'); ax[1].set_ylabel('V')
ax[2].plot(t*1e9,o1[:,2],label='Sematikteki gibi (L1 + R6 22 Ω)',color='tab:green'); ax[2].plot(t*1e9,o0[:,2],label='L1 ve R6 olmasaydi',color='tab:red',alpha=.7)
ax[2].set_title('STM32 pinine (PA12) ulasan akim',fontsize=10); ax[2].set_xlabel('ns'); ax[2].set_ylabel('A'); ax[2].legend(fontsize=8)
fig.suptitle('6) USB D+ hattina 8 kV ESD: koruma zinciri J2 → U3 TVS → L1 → R6 → MCU',fontweight='bold'); fig.tight_layout(); fig.savefig(f'{OUT}/07_esd_8kV.png'); plt.close(fig)
dt_=t[1]-t[0]; R['esd']=dict(ig_pk=ig.max(), vtvs_pk=o1[:,0].max(), vtvs_30ns=o1[int(30e-9/dt_),0], imcu_pk=o1[:,2].max(), imcu_pk_nores=o0[:,2].max(), q_mcu=o1[:,2].sum()*dt_*1e9, q_mcu0=o0[:,2].sum()*dt_*1e9)

# ======================= 7) FILTRELER (frekans cevabi) =======================
f=np.logspace(3,9,800); w=2*np.pi*f
def Zc(C,esr,esl): return esr+1j*w*esl+1/(1j*w*C)
def par(*z): return 1/sum(1/x for x in z)
def Zfb(rdc,L,Rp,Cp): return rdc+par(1j*w*L,Rp+0*w,1/(1j*w*Cp))
fb1=Zfb(0.15,1.2e-6,650,0.8e-12)      # BLM18KG601SN1D yaklasik
fb2=Zfb(0.05,0.35e-6,250,0.6e-12)     # BLM21PG221SN1D yaklasik
Zs=0.05
# VDDA: FB1 -> C8 1uF || C9 100n || C10 100p
zl=par(Zc(0.8e-6,0.01,0.5e-9),Zc(100e-9,0.02,0.5e-9),Zc(100e-12,0.1,0.4e-9))
H_vdda=zl/(Zs+fb1+zl)
# VBUS: F1(0.4) + FB2 -> C17 10u || C18 100n
zl2=par(Zc(8e-6,0.005,0.8e-9),Zc(100e-9,0.02,0.5e-9)); H_vbus=zl2/(Zs+0.4+fb2+zl2)
# VIN_BUCK: FB3 -> C20/C21 470u elektrolitik || C22 10u || C23 100n  (buck gurultusunun pile/pyro hattina gitmesi)
zl3=par(Zc(470e-6,0.15,5e-9),Zc(470e-6,0.15,5e-9),Zc(8e-6,0.005,0.8e-9),Zc(100e-9,0.02,0.5e-9)); fb3=Zfb(0.05,0.35e-6,250,0.6e-12); H_vin=zl3/(0.1+fb3+zl3)
# damping onerisi: VDDA'ya 1 ohm + 4.7uF ekli
zl4=par(zl,Zc(4.7e-6,1.0,1e-9)); H_vdda2=zl4/(Zs+fb1+zl4)
fig,ax=plt.subplots(1,2,figsize=(14,5))
a=ax[0]; a.semilogx(f,np.abs(fb1),label='FB1 BLM18KG601SN1D'); a.semilogx(f,np.abs(fb2),label='FB2/FB3 BLM21PG221SN1D'); a.set_title('Ferrit empedansi |Z|',fontsize=10); a.set_xlabel('Hz'); a.set_ylabel('Ω'); a.legend(fontsize=8)
a=ax[1]
for H,lab,st in [(H_vdda,'VDDA (FB1 + C8/C9/C10)','-'),(H_vbus,'VBUS (F1+FB2 + C17/C18)','-'),(H_vin,'VIN_BUCK (FB3 + 2×470µF)','-'),(H_vdda2,'VDDA + oneri: 4.7µF/1Ω sonumleme','--')]:
    a.semilogx(f,20*np.log10(np.abs(H)),st,label=lab)
a.axhline(0,color='k',lw=.6); a.set_ylim(-110,25); a.set_title('Filtre gecis fonksiyonu (0 dB = gurultu aynen gecer, negatif = bastirilir)',fontsize=10); a.set_xlabel('Hz'); a.set_ylabel('dB'); a.legend(fontsize=8)
for fx,txt in [(580e3,'buck 580 kHz'),(433e6,'LoRa 433 MHz'),(868e6,'868')]: a.axvline(fx,color='gray',ls=':'); a.text(fx*1.05,15,txt,fontsize=7,rotation=90)
fig.suptitle('7) Ferrit filtreleri: hangi frekansta ne kadar bastiriyor?',fontweight='bold'); fig.tight_layout(); fig.savefig(f'{OUT}/08_filtreler.png'); plt.close(fig)
def at(H,fx): return 20*np.log10(np.abs(H[np.argmin(abs(f-fx))]))
R['filt']=dict(vdda_peak=(20*np.log10(np.abs(H_vdda)).max(), f[np.argmax(np.abs(H_vdda))]), vdda_580k=at(H_vdda,580e3), vdda_433M=at(H_vdda,433e6),
               vbus_peak=(20*np.log10(np.abs(H_vbus)).max(), f[np.argmax(np.abs(H_vbus))]), vin_580k=at(H_vin,580e3), vin_peak=(20*np.log10(np.abs(H_vin)).max(), f[np.argmax(np.abs(H_vin))]),
               vdda2_peak=20*np.log10(np.abs(H_vdda2)).max())

# ======================= 8) KRISTAL + RESET =======================
fig,ax=plt.subplots(1,2,figsize=(13,4.6))
esr=np.linspace(20,150,100); C0=3e-12; f0=8e6
for cs,c in [(3e-12,'tab:green'),(5e-12,'tab:blue'),(7e-12,'tab:red')]:
    CL=15e-12*15e-12/30e-12+cs; gmc=4*esr*(2*np.pi*f0)**2*(C0+CL)**2; ax[0].plot(esr,1e-3/gmc,c,label=f'parazitik {cs*1e12:.0f} pF → CL={CL*1e12:.1f} pF')
ax[0].axhline(5,color='r',ls='--'); ax[0].text(25,5.3,'AN2867 minimum kazanc marji = 5',color='r',fontsize=8)
ax[0].set_xlabel('kristal ESR (Ω)'); ax[0].set_ylabel('kazanc marji (gm / gm_kritik)'); ax[0].set_title('HSE 8 MHz: C13/C14 = 15 pF, kristal CL = 12 pF',fontsize=10); ax[0].legend(fontsize=8); ax[0].set_ylim(0,25)
# reset: 3V3 acilis
t=np.linspace(0,0.5,5000); v=3.3*np.clip((t-0.01)/0.002,0,1)   # LDO ~2ms rampa (buck SS sonrasi)
ax[1].plot(t*1e3,v,label='+3V3'); rs=np.where(v>2.93,1,0); idx=np.argmax(rs); tr=t[idx]+0.200
nrst=np.where(t>=tr,v,0); ax[1].plot(t*1e3,nrst,label='NRST (TPS3828: esik 2.93 V + 200 ms)',lw=2)
ax[1].axhline(2.93,color='gray',ls=':'); ax[1].set_xlabel('ms'); ax[1].set_ylabel('V'); ax[1].legend(fontsize=8); ax[1].set_title('Acilista reset: MCU besleme oturduktan 200 ms sonra baslar',fontsize=10)
fig.suptitle('8) Saat (HSE) kazanc marji ve reset/watchdog zamanlamasi',fontweight='bold'); fig.tight_layout(); fig.savefig(f'{OUT}/09_kristal_reset.png'); plt.close(fig)
R['xtal']={f'{e}ohm_cs5':1e-3/(4*e*(2*np.pi*f0)**2*(C0+12.5e-12)**2) for e in (40,60,80,100)}

for k,v in R.items(): print(k, v)
