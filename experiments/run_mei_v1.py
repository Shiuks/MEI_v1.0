import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from mei.core import SistemaCoherencialCompleto
import numpy as np
import random
import matplotlib.pyplot as plt

sistema = SistemaCoherencialCompleto()
hist_coherencia = []
hist_tension = []

random.seed(42)

for ciclo in range(60):
    base = 25 + (ciclo - 20) * 0.4 if 20 <= ciclo < 45 else 25 + 5 * np.sin(ciclo / 10)
    datos = {
        "temperatura": [base + random.uniform(-1,1) for _ in range(3)],
        "humedad": [60 + random.uniform(-10,10) for _ in range(2)],
        "presion": [1013 + random.uniform(-3,3) for _ in range(2)]
    }
    if ciclo == 35:
        print("   ¡ANOMALÍA BRUSCA!")
        datos["temperatura"] = [base + 40, base - 15, base + 5]

    res = sistema.ciclo_cognitivo_completo(datos)
    tension = max([e['magnitud'] for e in sistema.C3.historial[-5:] if e.get('tipo_regla') == 'temporal'], default=0)
    hist_coherencia.append(res['coherencia_global'])
    hist_tension.append(tension)

    print(f"Ciclo {ciclo:2d} → Coh: {res['coherencia_global']:.3f} | Tensión: {tension:.3f}")

# Gráfica
plt.figure(figsize=(12,6))
plt.subplot(2,1,1); plt.plot(hist_coherencia, 'g-', linewidth=2); plt.axhline(0.7, color='orange', linestyle='--'); plt.axvline(35, color='red'); plt.title("Coherencia Global"); plt.grid()
plt.subplot(2,1,2); plt.plot(hist_tension, 'purple', linewidth=2); plt.axvline(35, color='red'); plt.title("Tensión Temporal"); plt.grid()
plt.tight_layout(); plt.savefig('mei_experiment.png'); plt.show()

print("¡Experimento completado! Ver mei_experiment.png")