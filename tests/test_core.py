import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from mei.core import SistemaCoherencialCompleto, R_IGUALDAD

def test_deteccion_coherencia():
    sistema = SistemaCoherencialCompleto()
    datos_coherentes = {"temperatura": [25, 25, 25]}
    res = sistema.ciclo_cognitivo_completo(datos_coherentes)
    assert res['coherencia_global'] >= 0.5, "Debe detectar coherencia básica"

def test_regla_igualdad():
    assert R_IGUALDAD(25, 25) == True
    assert R_IGUALDAD(25, 26) == False

def test_temporalidad():
    sistema = SistemaCoherencialCompleto()
    # Datos con tendencia
    datos = {"temperatura": [25, 26, 27]}
    res1 = sistema.ciclo_cognitivo_completo(datos)
    # Salto brusco
    datos2 = {"temperatura": [27, 70, 28]}
    res2 = sistema.ciclo_cognitivo_completo(datos2)
    assert res2['coherencia_global'] < res1['coherencia_global'], "Debe penalizar salto"

if __name__ == '__main__':
    test_deteccion_coherencia()
    test_regla_igualdad()
    test_temporalidad()
    print("¡Todos los tests PASAN! MEI v1.0 es estable.")