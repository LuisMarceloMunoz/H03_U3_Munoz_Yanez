"""Postproceso: regenera verificacion.csv, tabla de convergencia, tablas LaTeX y figuras
exclusivamente desde los CSV/JSON de salidas/. No contiene resultados escritos a mano.
Uso: python src/postproceso.py --malla M2  (barrido de la malla elegida; resto: ejecucion mas reciente)
     python src/postproceso.py --convergencia salidas/convergencia_X --parametrico salidas/parametrico_Y --apdl salidas/apdl_Z
"""
import argparse
import csv
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from malla_2d import crear_malla, fuerzas_superiores
from referencia import referencia

ROOT=Path(__file__).resolve().parents[1]
SAL=ROOT/'salidas'; INF=ROOT/'informe'; FIG=INF/'figures'
VARS=['u_c_mm','RAy_N','RBy_N','sx_m_MPa','sx_c_MPa']
APDL_KEYS=dict(u_c_mm='UMID',RAy_N='RAY',RBy_N='RBY',sx_m_MPa='SXM',sx_c_MPa='SXC')
TOL_EQ=0.1          # % desequilibrio (criterio docente)
TOL_CONV=dict(u_c_mm=2.0,sx_m_MPa=5.0,sx_c_MPa=5.0)   # % cambio M2->M3 (criterio docente)
TOL_INTERFAZ=1e-4   # % APDL vs PyMAPDL: mismas entradas, mismo motor
TOL_LINEAL=1e-3     # % escalamiento lineal con q (precision numerica del solver)
COLORES=['#257de0','#f47230','#00b894']   # paleta categorica validada (3 primeras)

def ultima(prefijo,malla=None):
    dirs=sorted(d for d in SAL.glob(prefijo+'_*') if d.is_dir())
    if malla:dirs=[d for d in dirs if any(r['malla']==malla for r in csv.DictReader((d/'resultados.csv').open(encoding='utf-8')))]
    if not dirs:raise SystemExit(f'No hay salidas/{prefijo}_*: ejecute esa fase primero.')
    return dirs[-1]

def leer(path):
    rows=list(csv.DictReader((path/'resultados.csv').open(encoding='utf-8')))
    for r in rows:
        for k in ['nx','nym','nyc','nelem','nnodos']:
            r[k]=int(r[k]) if r.get(k) not in (None,'') else None
        for k in ['q_N_mm','Ec_MPa']+VARS:
            r[k]=float(r[k]) if r.get(k) not in (None,'') else None
    return rows

def cambio(fina,previa):return 100*abs(fina-previa)/abs(fina)
def si(ok):return 'si' if ok else 'no'

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--convergencia');ap.add_argument('--parametrico');ap.add_argument('--apdl')
    ap.add_argument('--malla',choices=['M1','M2','M3'],help='malla elegida para el barrido')
    a=ap.parse_args()
    dconv=Path(a.convergencia) if a.convergencia else ultima('convergencia')
    dpar=Path(a.parametrico) if a.parametrico else ultima('parametrico',a.malla)
    dapdl=Path(a.apdl) if a.apdl else ultima('apdl')
    p=json.loads((ROOT/'datos/modelo.json').read_text())
    L=p['L_mm']
    conv=leer(dconv); par=leer(dpar)
    apdl=json.loads((dapdl/'resultados_apdl.json').read_text())
    ver=[]
    def fila(caso,prueba,valor,ref,tol,unidad,cumple,obs):
        ver.append(dict(caso=caso,prueba=prueba,valor=valor,referencia=ref,tolerancia=tol,
                        unidad=unidad,cumple=cumple,observacion=obs))
    todos=conv+par
    # Casos fallidos: se registran y se excluyen de figuras y conclusiones
    for r in todos:
        if r['estado']!='ok':fila(r['caso'],'estado_ejecucion','','','','','excluido',r['error'])
    ok=[r for r in todos if r['estado']=='ok']
    # 1) Resultante nodal de la carga suministrada = -qL ; 2) equilibrio de reacciones
    for r in ok:
        m=crear_malla(r['nx'],r['nym'],r['nyc'],L,p['hm_mm'],p['hc_mm'])
        res=sum(f for _,f in fuerzas_superiores(m,r['q_N_mm'])); qL=r['q_N_mm']*L
        fila(r['caso'],'resultante_nodal',f'{res:.6f}',f'{-qL:.6f}',f'{1e-6*qL:.2e}','N',
             si(abs(res+qL)<=1e-6*qL),'referencia analitica -q*L; fuerzas de malla_2d.fuerzas_superiores')
        eR=100*abs(r['RAy_N']+r['RBy_N']-qL)/abs(qL)
        fila(r['caso'],'equilibrio_eR',f'{eR:.3e}','0',TOL_EQ,'%',si(eR<=TOL_EQ),
             f"RAy={r['RAy_N']:.4f} N; RBy={r['RBy_N']:.4f} N; qL={qL:.1f} N (analitica)")
    # 3) APDL vs PyMAPDL en M1, mismas entradas
    m1=next((r for r in conv if r['malla']=='M1' and r['estado']=='ok'),None)
    dif_interfaz=[]
    if m1:
        for k in VARS:
            va=float(apdl[APDL_KEYS[k]]); vp=m1[k]; d=100*abs(vp-va)/abs(va); dif_interfaz.append(d)
            fila('CONV_M1',f'apdl_vs_pymapdl_{k}',f'{d:.3e}','0',TOL_INTERFAZ,'%',si(d<=TOL_INTERFAZ),
                 f'PyMAPDL={vp:.8g}; APDL={va:.8g} ({dapdl.name}); ambos son salidas del motor')
    # 4) Cambios entre mallas sucesivas
    cm={r['malla']:r for r in conv if r['estado']=='ok'}
    cambios={}
    for prev,fina in [('M1','M2'),('M2','M3')]:
        if prev in cm and fina in cm:
            for k in TOL_CONV:
                c=cambio(cm[fina][k],cm[prev][k]); cambios[(fina,k)]=c
                oficial=prev=='M2'
                fila(f'CONV_{prev}->{fina}',f'cambio_{k}',f'{c:.3f}','0',TOL_CONV[k],'%',si(c<=TOL_CONV[k]),
                     'criterio docente M2->M3' if oficial else 'informativo: suficiencia de M1')
    # 5) Escalamiento lineal con q a Ec fijo (malla del barrido)
    pok=[r for r in par if r['estado']=='ok']
    dif_lineal=[]
    for ec in sorted({r['Ec_MPa'] for r in pok}):
        grupo=[r for r in pok if r['Ec_MPa']==ec]
        base=next((r for r in grupo if abs(r['q_N_mm']-p['q_N_mm'])<1e-9),None)
        if not base:continue
        for r in grupo:
            if r is base:continue
            for k in ['u_c_mm','RAy_N','sx_m_MPa','sx_c_MPa']:
                esperado=base[k]*r['q_N_mm']/base['q_N_mm']; d=cambio(r[k],esperado); dif_lineal.append(d)
                fila(r['caso'],f'linealidad_q_{k}',f'{d:.3e}','0',TOL_LINEAL,'%',si(d<=TOL_LINEAL),
                     f"comparado con {base['caso']} escalado por q={r['q_N_mm']}/{base['q_N_mm']}")
    # 6) Reproducibilidad: caso base del barrido = caso de convergencia en la misma malla
    msel=pok[0]['malla'] if pok else None
    pbase=next((r for r in pok if abs(r['q_N_mm']-p['q_N_mm'])<1e-9 and abs(r['Ec_MPa']-p['Ec_MPa'])<1e-9),None)
    if pbase and msel in cm:
        for k in VARS:
            d=cambio(pbase[k],cm[msel][k])
            fila(pbase['caso'],f'repetibilidad_{k}',f'{d:.3e}','0',TOL_INTERFAZ,'%',si(d<=TOL_INTERFAZ),
                 f'igual a CONV_{msel} (otra sesion, mismas entradas)')
    # 6b) Si existe un barrido en la malla siguiente: cambio numerico en los 9 casos (separa malla de parametros)
    dif_barrido=[];sig={'M1':'M2','M2':'M3'}.get(msel)
    otros=[d for d in sorted(SAL.glob('parametrico_*')) if d!=dpar and sig and
           any(r['malla']==sig for r in csv.DictReader((d/'resultados.csv').open(encoding='utf-8')))]
    if otros:
        fino={r['caso']:r for r in leer(otros[-1]) if r['estado']=='ok'}
        for r in pok:
            if r['caso'] not in fino:continue
            for k in TOL_CONV:
                c=cambio(fino[r['caso']][k],r[k]);dif_barrido.append(c)
                fila(r['caso'],f'cambio_barrido_{msel}->{sig}_{k}',f'{c:.3f}','0',TOL_CONV[k],'%',si(c<=TOL_CONV[k]),
                     f'misma combinacion (q,Ec) en {otros[-1].name}; cambio solo numerico')
    # 7) Diferencia con Euler-Bernoulli (informativa, sin umbral)
    for r in ok:
        eb=referencia(p,r['q_N_mm'],r['Ec_MPa'])
        for k,ke,fe in [('u_c_mm','flecha_mm',abs(r['u_c_mm'])),('sx_m_MPa','sx_m_MPa',r['sx_m_MPa']),('sx_c_MPa','sx_c_MPa',r['sx_c_MPa'])]:
            d=100*(fe-eb[ke])/abs(eb[ke])
            fila(r['caso'],f'euler_bernoulli_{k}',f'{fe:.6g}',f'{eb[ke]:.6g}','sin umbral','mm' if k=='u_c_mm' else 'MPa',
                 'no_aplica',f'diferencia {d:+.2f} %; referencia analitica EB (|u| para desplazamiento)')
    SAL.mkdir(exist_ok=True)
    with (SAL/'verificacion.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=['caso','prueba','valor','referencia','tolerancia','unidad','cumple','observacion'])
        w.writeheader();w.writerows(ver)
    # Tabla de convergencia (CSV + LaTeX)
    eb0=referencia(p,p['q_N_mm'],p['Ec_MPa'])
    tabla=[]
    for nombre in ['M1','M2','M3']:
        if nombre not in cm:continue
        r=cm[nombre]; qL=r['q_N_mm']*L
        tabla.append(dict(malla=nombre,nelem=r['nelem'],nnodos=r['nnodos'],u_c_mm=r['u_c_mm'],RAy_N=r['RAy_N'],
            RBy_N=r['RBy_N'],sx_m_MPa=r['sx_m_MPa'],sx_c_MPa=r['sx_c_MPa'],
            eR_pct=100*abs(r['RAy_N']+r['RBy_N']-qL)/qL,
            c_u_pct=cambios.get((nombre,'u_c_mm'),''),c_sxm_pct=cambios.get((nombre,'sx_m_MPa'),''),
            c_sxc_pct=cambios.get((nombre,'sx_c_MPa'),'')))
    with (SAL/'tabla_convergencia.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(tabla[0]));w.writeheader();w.writerows(tabla)
    n=lambda v,d:'--' if v=='' else f'\\num{{{v:.{d}f}}}'
    lin=[r'\begin{tabular}{lrrrrrrrr}',r'\toprule',
         r'Malla & Elem. & $u_y$ [mm] & $R_{Ay}$ [N] & $R_{By}$ [N] & $\sigma_m$ [MPa] & $\sigma_c$ [MPa] & $c_u$ [\%] & $c_{\sigma}$ [\%] \\',r'\midrule']
    for t in tabla:
        cs='--' if t['c_sxm_pct']=='' else f"{n(t['c_sxm_pct'],2)} / {n(t['c_sxc_pct'],2)}"
        lin.append(f"{t['malla']} & {t['nelem']} & {n(t['u_c_mm'],4)} & {n(t['RAy_N'],1)} & {n(t['RBy_N'],1)} & "
                   f"{n(t['sx_m_MPa'],4)} & {n(t['sx_c_MPa'],4)} & {n(t['c_u_pct'],2)} & {cs} \\\\")
    lin+= [r'\midrule',f"EB (analítica) & -- & {n(-eb0['flecha_mm'],4)} & {n(eb0['RAy_N'],1)} & {n(eb0['RBy_N'],1)} & "
           f"{n(eb0['sx_m_MPa'],4)} & {n(eb0['sx_c_MPa'],4)} & -- & -- \\\\",r'\bottomrule',r'\end{tabular}']
    (INF/'tabla_convergencia.tex').write_text('\n'.join(lin)+'\n',encoding='utf-8')
    # Tabla resumen de verificacion (LaTeX)
    def resumen(pref):
        rs=[v for v in ver if v['prueba'].startswith(pref) and v['cumple'] in ('si','no')]
        return (max(float(v['valor']) for v in rs) if rs else float('nan')),all(v['cumple']=='si' for v in rs),len(rs)
    filas=[]
    for pref,txt,crit in [('equilibrio_eR','Equilibrio $e_R$, todos los casos',r'$\le 0{,}1$\,\%'),
                          ('apdl_vs_pymapdl','APDL vs PyMAPDL, M1 (5 salidas)',r'$\le 10^{-4}$\,\%'),
                          ('linealidad_q','Escalamiento lineal con $q$ ($E_c$ fijo)',r'$\le 10^{-3}$\,\%'),
                          ('repetibilidad','Caso base barrido = convergencia',r'$\le 10^{-4}$\,\%')]:
        mx,cumple,cnt=resumen(pref)
        filas.append(f"{txt} & {crit} & máx. \\num{{{mx:.1e}}}\\,\\% ({cnt}) & {si(cumple)} \\\\")
    for k,txt in [('u_c_mm',r'Cambio M2$\to$M3 de $|u_y|$'),('sx_m_MPa',r'Cambio M2$\to$M3 de $\sigma_m$'),('sx_c_MPa',r'Cambio M2$\to$M3 de $\sigma_c$')]:
        c=cambios.get(('M3',k))
        if c is not None:filas.append(f"{txt} & $\\le {TOL_CONV[k]:.0f}$\\,\\% & \\num{{{c:.2f}}}\\,\\% & {si(c<=TOL_CONV[k])} \\\\")
    if dif_barrido:
        filas.append(f"Cambio {msel}$\\to${sig}, 9 casos del barrido & $\\le 2$ / $5$\\,\\% & máx. \\num{{{max(dif_barrido):.2f}}}\\,\\% & {si(all(v['cumple']=='si' for v in ver if v['prueba'].startswith('cambio_barrido')))} \\\\")
    tv=[r'\begin{tabular}{llll}',r'\toprule',r'Prueba & Criterio & Resultado & Cumple \\',r'\midrule',*filas,r'\bottomrule',r'\end{tabular}']
    (INF/'tabla_verificacion.tex').write_text('\n'.join(tv)+'\n',encoding='utf-8')
    # Macros con valores para el texto del informe
    mac={}
    if msel in cm:
        r=cm[msel]
        mac.update(mallaSel=msel,uSel=f"{abs(r['u_c_mm']):.3f}",smSel=f"{r['sx_m_MPa']:.3f}",scSel=f"{r['sx_c_MPa']:.3f}",
                   difUeb=f"{100*(abs(r['u_c_mm'])-eb0['flecha_mm'])/eb0['flecha_mm']:+.1f}",
                   difSmeb=f"{100*(r['sx_m_MPa']-eb0['sx_m_MPa'])/abs(eb0['sx_m_MPa']):+.1f}",
                   difSceb=f"{100*(r['sx_c_MPa']-eb0['sx_c_MPa'])/abs(eb0['sx_c_MPa']):+.1f}")
    mac.update(uEB=f"{eb0['flecha_mm']:.3f}",smEB=f"{eb0['sx_m_MPa']:.3f}",scEB=f"{eb0['sx_c_MPa']:.3f}",
               ybarEB=f"{eb0['ybar_mm']:.1f}",DEB=f"{eb0['D_N_mm2']:.3e}",
               maxInterfaz=f"{max(dif_interfaz):.1e}" if dif_interfaz else 'nan',
               maxLineal=f"{max(dif_lineal):.1e}" if dif_lineal else 'nan',
               nFallos=str(sum(r['estado']!='ok' for r in todos)),
               dirConv=dconv.name.replace('_',r'\_'),dirPar=dpar.name.replace('_',r'\_'),dirApdl=dapdl.name.replace('_',r'\_'))
    nom={'u_c_mm':'U','sx_m_MPa':'Sm','sx_c_MPa':'Sc'}
    for (fina,k),c in cambios.items():mac['c'+nom[k]+{'M2':'Dos','M3':'Tres'}[fina]]=f'{c:.2f}'
    for mm,t in [('M1','Uno'),('M2','Dos'),('M3','Tres')]:
        if mm in cm:mac['difUeb'+t]=f"{100*(abs(cm[mm]['u_c_mm'])-eb0['flecha_mm'])/eb0['flecha_mm']:+.2f}"
    mac['nVer']=str(len(ver))
    if dif_barrido:mac['maxBarrido']=f'{max(dif_barrido):.2f}'
    for ec in sorted({r['Ec_MPa'] for r in pok}):
        g={r['q_N_mm']:r for r in pok if r['Ec_MPa']==ec}
        tag={24000.:'A',30000.:'B',36000.:'C'}.get(ec)
        if tag and 8.0 in g:
            mac[f'uEc{tag}']=f"{abs(g[8.0]['u_c_mm']):.3f}"; mac[f'smEc{tag}']=f"{g[8.0]['sx_m_MPa']:.3f}"; mac[f'scEc{tag}']=f"{g[8.0]['sx_c_MPa']:.3f}"
    def tex(v):
        try:float(v);return f'\\num{{{v}}}'
        except ValueError:return v
    (INF/'valores.tex').write_text('% Generado por src/postproceso.py; no editar a mano.\n'+
        ''.join(f'\\newcommand{{\\{k}}}{{{tex(v)}}}\n' for k,v in mac.items()),encoding='utf-8')
    # Figuras (solo casos ok)
    FIG.mkdir(parents=True,exist_ok=True)
    plt.rcParams.update({'font.size':8,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,
                         'grid.color':'#e3e3e3','grid.linewidth':0.6,'axes.edgecolor':'#666666','lines.linewidth':1.6})
    fig,axs=plt.subplots(1,3,figsize=(6.4,1.55),constrained_layout=True)
    ne=[cm[k]['nelem'] for k in ['M1','M2','M3'] if k in cm]
    for ax,(k,ke,tit,fn) in zip(axs,[('u_c_mm','flecha_mm',r'$|u_y|$ en $(L/2,0)$ [mm]',abs),
                                     ('sx_m_MPa','sx_m_MPa',r'$\sigma_{xx}$ madera, $y=150$ [MPa]',lambda v:v),
                                     ('sx_c_MPa','sx_c_MPa',r'$\sigma_{xx}$ hormigón, $y=350$ [MPa]',lambda v:v)]):
        ys=[fn(cm[m][k]) for m in ['M1','M2','M3'] if m in cm]
        ax.plot(ne,ys,'o-',color=COLORES[0],ms=4,label='PLANE182')
        ax.axhline(eb0[ke],color='#666666',ls='--',lw=1,label='Euler–Bernoulli')
        for x,y,m in zip(ne,ys,[m for m in ['M1','M2','M3'] if m in cm]):ax.annotate(m,(x,y),textcoords='offset points',xytext=(0,5),ha='center',fontsize=7)
        ax.set_xscale('log');ax.set_xticks(ne);ax.set_xticklabels([str(v) for v in ne]);ax.minorticks_off()
        ax.margins(y=0.25);ax.set_xlim(ne[0]/1.6,ne[-1]*1.6);ax.set_xlabel('N.º de elementos');ax.set_title(tit,fontsize=8)
    axs[0].legend(fontsize=7,frameon=False,loc='best')
    fig.savefig(FIG/'convergencia.pdf');plt.close(fig)
    fig,axs=plt.subplots(1,2,figsize=(6.4,1.6),constrained_layout=True)
    for i,ec in enumerate(sorted({r['Ec_MPa'] for r in pok})):
        g=sorted((r for r in pok if r['Ec_MPa']==ec),key=lambda r:r['q_N_mm'])
        axs[0].plot([r['q_N_mm'] for r in g],[abs(r['u_c_mm']) for r in g],'o-',color=COLORES[i],ms=4,label=f'$E_c$={ec:.0f} MPa')
    axs[0].set_xlabel('$q$ [N/mm]');axs[0].set_ylabel(r'$|u_y|$ en $(L/2,0)$ [mm]');axs[0].margins(y=0.45);axs[0].legend(fontsize=7,frameon=False,loc='upper left')
    axs[0].set_title(f'Barrido en {msel}',fontsize=8)
    ecs=sorted({r['Ec_MPa'] for r in pok})
    for i,(k,nom) in enumerate([('sx_m_MPa','madera ($y=150$)'),('sx_c_MPa','hormigón ($y=350$)')]):
        axs[1].plot([r['Ec_MPa'] for r in pok],[r[k]/r['q_N_mm'] for r in pok],'o',color=COLORES[i],ms=4,label=nom,mfc='none')
        axs[1].plot(ecs,[referencia(p,1.0,e)[k] for e in ecs],'--',color=COLORES[i],lw=1)
    axs[1].axhline(0,color='#666666',lw=0.6)
    axs[1].set_xlabel('$E_c$ [MPa]');axs[1].set_ylabel(r'$\sigma_{xx}/q$ [MPa/(N/mm)]')
    axs[1].set_title('Puntos: MAPDL (3 valores de $q$); trazos: EB',fontsize=8);axs[1].legend(fontsize=7,frameon=False)
    fig.savefig(FIG/'sensibilidad.pdf');plt.close(fig)
    (SAL/'postproceso_fuentes.txt').write_text(''.join(f'{k}=salidas/{d.name}\n' for k,d in [('convergencia',dconv),('parametrico',dpar),('apdl',dapdl)]),encoding='utf-8')
    n_no=sum(v['cumple']=='no' for v in ver)
    print(f'verificacion.csv: {len(ver)} filas, {n_no} incumplen. Fuentes: {dconv.name}, {dpar.name}, {dapdl.name}')

if __name__=='__main__':main()
