import time
import numpy as np
from copy import deepcopy
from collections import deque

# Utilidades
def obtener_tiempo_actual():
    return time.time()

# C0: Detector
class DetectorDecoherenciaBinaria:
    def C0(self, A, B, R):
        es_coherente = R(A, B)
        if es_coherente:
            return (True, 0.0, None)
        magnitud = 1.0
        fuente = {'tipo': 'decoherencia_binaria', 'elementos': {'A': A, 'B': B},
                  'regla': getattr(R, '__name__', str(R)), 'timestamp': obtener_tiempo_actual()}
        return (False, magnitud, fuente)

# Reglas
def R_IGUALDAD(A, B): return A == B
def R_UMBRAL(A, B, umbral=0.1):
    try: return abs(A - B) <= umbral
    except: return False

def R_TENDENCIA(historial_valores, valor_actual, ventana=5, umbral_desviacion=3.0):
    if len(historial_valores) < ventana:
        return True, 0.0
    recientes = np.array(historial_valores[-ventana:])
    diferencias = np.diff(recientes)
    tendencia_reciente = np.mean(diferencias) if len(diferencias) > 0 else 0.0
    salto_actual = valor_actual - recientes[-1]
    desviacion = abs(salto_actual - tendencia_reciente)
    coherente = desviacion <= umbral_desviacion
    magnitud = min(desviacion / (umbral_desviacion * 3), 1.0)
    return coherente, magnitud

def R_VELOCIDAD_MAXIMA(historial_valores, valor_actual, max_vel=10.0):
    if len(historial_valores) == 0:
        return True, 0.0
    cambio = abs(valor_actual - historial_valores[-1])
    coherente = cambio <= max_vel
    magnitud = min(cambio / max_vel, 1.0) if cambio > max_vel else 0.0
    return coherente, magnitud

# C1: Estabilizador
class EstabilizadorCoherencia:
    def E_PROMEDIO(self, A, B, R, fuente=None):
        if isinstance(A, (int, float)) and isinstance(B, (int, float)):
            promedio = (A + B) / 2
            return (promedio, promedio, f"Promediado -> {promedio}")
        return (A, B, "No numérico")

    def C1(self, A, B, R, E=None):
        detector = DetectorDecoherenciaBinaria()
        coherente, magnitud, fuente = detector.C0(A, B, R)
        if coherente:
            return (A, B, None, 0.0)
        if E is None: E = self.E_PROMEDIO
        A_n, B_n, accion = E(A, B, R, fuente)
        return (A_n, B_n, accion, magnitud)

# C4: Red
class NodoC3:
    def __init__(self, c3, dominio=None, peso_red=1.0):
        self.nodo = c3
        self.dominio = dominio
        self.peso_red = peso_red

class RedCoherencialMultinodal:
    def __init__(self):
        self.nodos = []
        self.historial_global = []
        self.coherencia_global = 1.0

    def agregar_nodo(self, nodo_c3, dominio=None):
        self.nodos.append(NodoC3(nodo_c3, dominio))

    def _negociar_coherencia(self, estados_nodos):
        if not estados_nodos:
            return {'coherente_global': True, 'nivel_coherencia': 1.0, 'nodos_activos': 0}
        total_confianza = sum(e['confianza'] for e in estados_nodos) or 1.0
        nivel = sum((1.0 - e['magnitud']) * e['confianza'] for e in estados_nodos) / total_confianza
        return {'coherente_global': nivel > 0.7, 'nivel_coherencia': nivel, 'nodos_activos': len(estados_nodos)}

    def _actualizar_pesos_red(self, estados, negociada):
        self.historial_global.append({'estados': estados, 'coherencia': negociada, 'timestamp': obtener_tiempo_actual()})
        self.coherencia_global = negociada['nivel_coherencia']

    def propagar_coherencia(self, entrada_global):
        estados_nodos = []
        for i, nodo_conf in enumerate(self.nodos):
            if not nodo_conf.dominio:
                continue
            dominio = nodo_conf.dominio
            valores = entrada_global.get(dominio, [])
            if not isinstance(valores, list) or len(valores) < 2:
                continue
            valor_promedio = np.mean(valores)

            coherente, magnitud, regla_usada, tipo = nodo_conf.nodo.evaluar_con_temporalidad(
                dominio, valor_promedio, valores
            )

            estados_nodos.append({
                'id_nodo': i,
                'coherente': coherente,
                'magnitud': magnitud,
                'regla_usada': regla_usada,
                'confianza': nodo_conf.peso_red
            })

        negociada = self._negociar_coherencia(estados_nodos)
        self._actualizar_pesos_red(estados_nodos, negociada)
        return negociada

# C3 Extendida
class MaquinaCoherenciaTemporalExtendida:
    def __init__(self, reglas_basicas, reglas_temporales):
        self.reglas_basicas = reglas_basicas
        self.reglas_temporales = reglas_temporales
        self.todos_las_reglas = reglas_basicas + reglas_temporales
        self.pesos_reglas = {r: 1.0 for r in self.todos_las_reglas}
        self.historial = []
        self.memoria_dominio = {}

    def evaluar_con_temporalidad(self, dominio, valor_actual_promedio, valor_lista_actual):
        resultados = []
        detector = DetectorDecoherenciaBinaria()

        for R in self.reglas_basicas:
            if len(valor_lista_actual) >= 2:
                A, B = valor_lista_actual[0], valor_lista_actual[1]
                coherente, mag, fuente = detector.C0(A, B, R)
                score = (1.0 - mag) * self.pesos_reglas[R]
                resultados.append((score, R, coherente, mag, fuente, "estatica"))

        hist = self.memoria_dominio.setdefault(dominio, deque(maxlen=20))
        valor_prom = np.mean(valor_lista_actual)

        for R_temp in self.reglas_temporales:
            if R_temp.__name__ == "R_TENDENCIA":
                coherente, mag = R_TENDENCIA(list(hist), valor_prom)
            elif R_temp.__name__ == "R_VELOCIDAD_MAXIMA":
                coherente, mag = R_VELOCIDAD_MAXIMA(list(hist), valor_prom, max_vel=8.0)
            else:
                coherente, mag = True, 0.0
            score = (1.0 - mag) * self.pesos_reglas.get(R_temp, 1.0)
            resultados.append((score, R_temp, coherente, mag, None, "temporal"))

        resultados.sort(reverse=True, key=lambda x: x[0])
        score, R_usada, coherente, mag, fuente, tipo = resultados[0]

        hist.append(valor_prom)
        self.historial.append({
            'dominio': dominio, 'valor_prom': valor_prom, 'R_usada': R_usada,
            'coherente': coherente, 'magnitud': mag, 'tipo_regla': tipo, 'timestamp': time.time()
        })

        return coherente, mag, R_usada, tipo

    def aprender(self):
        desempeño = {R: 0.0 for R in self.todos_las_reglas}
        for e in self.historial[-100:]:
            R = e['R_usada']
            if e['coherente']:
                desempeño[R] += 2.0 if e['tipo_regla'] == 'temporal' else 1.0
            else:
                desempeño[R] -= e['magnitud']
        for R in self.todos_las_reglas:
            self.pesos_reglas[R] = max(0.3, desempeño.get(R, 0) + 1.0)

# Sistema principal (simplificado para v1.0)
class SistemaCoherencialCompleto:
    def __init__(self):
        self.C1 = EstabilizadorCoherencia()
        self.C4 = RedCoherencialMultinodal()
        self.C3 = MaquinaCoherenciaTemporalExtendida([R_UMBRAL, R_IGUALDAD], [R_TENDENCIA, R_VELOCIDAD_MAXIMA])
        self.estado_actual = {}
        self.historial_acciones = []

        for dom in ["temperatura", "humedad", "presion"]:
            self.C4.agregar_nodo(self.C3, dominio=dom)

    def _generar_acciones(self, estado):
        acciones = []
        for k, v in estado.items():
            if isinstance(v, list) and len(v) >= 2:
                media = np.mean(v)
                acciones.append({k: [media] * len(v)})
        return acciones or [{k: v} for k, v in list(estado.items())[:1]]

    def ciclo_cognitivo_completo(self, datos):
        self.estado_actual = datos
        coh = self.C4.propagar_coherencia(datos)

        if not coh['coherente_global']:
            acciones = self._generar_acciones(datos)
            # Simulación simple de plan
            if acciones:
                accion = acciones[0]
                self.historial_acciones.append(accion)
                for k, v in accion.items():
                    self.estado_actual[k] = v

        self.C3.aprender()
        return {'coherencia_global': coh['nivel_coherencia'], 'acciones_consideradas': len(acciones) if 'acciones' in locals() else 0}