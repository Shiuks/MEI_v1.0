import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from dash import Dash, html, dcc, Input, Output
import plotly.graph_objs as go
from mei.core import SistemaCoherencialCompleto
import numpy as np
import random
import time

app = Dash(__name__)
sistema = SistemaCoherencialCompleto()
ciclo_actual = 0

app.layout = html.Div([
    html.H1("MEI v1.0 – Dashboard en Vivo", style={'textAlign': 'center'}),
    dcc.Graph(id='graph-coherencia'),
    html.Div(id='stats'),
    dcc.Interval(id='interval-component', interval=2*1000, n_intervals=0)  # Cada 2s
])

def generar_datos(ciclo):
    base = 25 + (ciclo - 20) * 0.4 if 20 <= ciclo < 45 else 25 + 5 * np.sin(ciclo / 10)
    datos = {
        "temperatura": [base + random.uniform(-1,1) for _ in range(3)],
        "humedad": [60 + random.uniform(-10,10) for _ in range(2)],
        "presion": [1013 + random.uniform(-3,3) for _ in range(2)]
    }
    if ciclo % 35 == 0:
        datos["temperatura"] = [base + 40, base - 15, base + 5]
    return datos

@app.callback([Output('graph-coherencia', 'figure'), Output('stats', 'children')], [Input('interval-component', 'n_intervals')])
def update_graph(n):
    global ciclo_actual
    ciclo_actual = n
    datos = generar_datos(n)
    res = sistema.ciclo_cognitivo_completo(datos)
    
    tension = max([e['magnitud'] for e in sistema.C3.historial[-10:] if e.get('tipo_regla') == 'temporal'], default=0)
    
    fig = go.Figure()
    # Simular historial
    coherencias = [res['coherencia_global']] + [0.8] * 49  # Placeholder para live
    fig.add_trace(go.Scatter(y=coherencias[-50:], mode='lines', name='Coherencia'))
    fig.add_hline(y=0.7, line_dash="dash", line_color="orange")
    fig.update_layout(title=f"Coherencia Global - Ciclo {n}", yaxis_range=[0,1.1])
    
    stats = html.Div([
        html.P(f"Ciclo: {n}"),
        html.P(f"Coherencia: {res['coherencia_global']:.3f}"),
        html.P(f"Tensión Temporal: {tension:.3f}"),
        html.P(f"Acciones: {len(sistema.historial_acciones)}")
    ])
    
    return fig, stats

if __name__ == '__main__':
    app.run_server(debug=True, host='127.0.0.1', port=8050)