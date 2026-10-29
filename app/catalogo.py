"""Catálogo de consumo: canales, usuarios y vistas. Lo usan las dos slides para que digan lo mismo."""

USUARIOS = ["Gerencia", "Logística", "Atención al cliente", "Finanzas y análisis", "Cliente final"]

# estado: "vivo" = disponible en esta demostración · "plan" = se materializa en la próxima fase
CANALES = [
    {"nombre": "Dashboard gerencial", "estado": "vivo", "motores": ["sqlite", "mongodb"], "usuarios": ["Gerencia"]},
    {"nombre": "Excel operativo", "estado": "vivo", "motores": ["sqlite"], "usuarios": ["Logística"]},
    {"nombre": "Buscador de comentarios", "estado": "vivo", "motores": ["mongodb"], "usuarios": ["Atención al cliente"]},
    {"nombre": "Mapa de cobertura", "estado": "vivo", "motores": ["datalake"], "usuarios": ["Logística"]},
    {"nombre": "Consulta por fecha", "estado": "vivo", "motores": ["sqlite", "redis", "influxdb"],
     "usuarios": ["Finanzas y análisis"]},
    {"nombre": "API de pedido integrado", "estado": "vivo", "motores": ["sqlite", "mongodb", "redis", "influxdb"],
     "usuarios": ["Cliente final", "Atención al cliente"]},
    {"nombre": "Alertas de atraso", "estado": "plan", "motores": ["sqlite"], "usuarios": ["Logística", "Gerencia"]},
    {"nombre": "Predicción de atraso", "estado": "plan",
     "motores": ["sqlite", "mongodb", "redis", "influxdb"], "usuarios": ["Finanzas y análisis"]},
]

# Vistas de la slide 02 → canales que muestran
VISTAS = {
    "Dashboard gerencial": ["Dashboard gerencial", "Excel operativo"],
    "Atención al cliente": ["Buscador de comentarios"],
    "Pedido integrado (API)": ["API de pedido integrado"],
    "Cobertura territorial": ["Mapa de cobertura"],
    "Contexto exógeno": ["Consulta por fecha"],
}

CANALES_VIVOS = [c["nombre"] for c in CANALES if c["estado"] == "vivo"]
