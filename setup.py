from setuptools import setup, find_packages

setup(
    name="mei",
    version="1.0.0",
    packages=find_packages(),
    description="Motor de Estabilización Intencional - Agente Coherencial",
    author="Tu Nombre",
    install_requires=[
        "numpy",
        "matplotlib",
        "dash",
        "plotly"
    ]
)