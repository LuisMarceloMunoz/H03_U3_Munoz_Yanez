import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import json
import numpy as np
from referencia import seccion, referencia
P=json.loads((Path(__file__).resolve().parents[1]/'datos/modelo.json').read_text())

def test_seccion_homogenea():
    """Con Ec=Em la seccion es rectangular de 200x400 mm: ybar=200 y D=E*b*h^3/12."""
    s=seccion(P,P['Em_MPa'])
    assert np.isclose(s['ybar_mm'],200.)
    assert np.isclose(s['D_N_mm2'],P['Em_MPa']*200*400**3/12)

def test_equilibrio_y_linealidad():
    r1=referencia(P,8.,30000.); r2=referencia(P,16.,30000.)
    assert np.isclose(r1['RAy_N']+r1['RBy_N'],8.*5000.)
    for k in ['flecha_mm','sx_m_MPa','sx_c_MPa']:assert np.isclose(r2[k],2*r1[k])
    assert r1['sx_m_MPa']>0>r1['sx_c_MPa']   # traccion en madera, compresion en hormigon
