"""Referencia Euler-Bernoulli, independiente del solver; unidades N-mm-MPa."""
def seccion(p,Ec):
    """Devuelva ybar_mm y D_N_mm2 usando ambas capas de ancho b."""
    b,hm,hc,Em=p['b_mm'],p['hm_mm'],p['hc_mm'],p['Em_MPa']
    capas=[(Em,b*hm,hm/2,b*hm**3/12),(Ec,b*hc,hm+hc/2,b*hc**3/12)]   # (E, A, y_centroide, I_propia)
    ybar=sum(E*A*y for E,A,y,_ in capas)/sum(E*A for E,A,_,_ in capas)
    D=sum(E*(I+A*(y-ybar)**2) for E,A,y,I in capas)                  # Steiner ponderado por E
    return dict(ybar_mm=ybar,D_N_mm2=D)

def referencia(p,q,Ec):
    """Devuelva flecha_mm (magnitud), RAy_N, RBy_N, sx_m_MPa y sx_c_MPa.
    Las tensiones corresponden a x=L/2; y=hm/2 y y=hm+hc/2.
    No use esta funcion para sustituir salidas del solver.
    """
    L,hm,hc=p['L_mm'],p['hm_mm'],p['hc_mm']
    s=seccion(p,Ec); ybar,D=s['ybar_mm'],s['D_N_mm2']
    M=q*L**2/8                                   # momento en x=L/2 (positivo: compresion arriba)
    sx=lambda E,y:-E*M*(y-ybar)/D                # sigma_xx = -E*M*(y-ybar)/D
    return dict(flecha_mm=5*q*L**4/(384*D),RAy_N=q*L/2,RBy_N=q*L/2,
                sx_m_MPa=sx(p['Em_MPa'],hm/2),sx_c_MPa=sx(Ec,hm+hc/2),**s)

if __name__=='__main__':
    import json
    from pathlib import Path
    p=json.loads((Path(__file__).resolve().parents[1]/'datos/modelo.json').read_text())
    print(json.dumps(referencia(p,p['q_N_mm'],p['Ec_MPa']),indent=2))
