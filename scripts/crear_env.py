"""Crea el archivo .env con credenciales aleatorias (ejecutar 1 sola vez en cada PC).

Parte de .env.example y reemplaza los valores "cambiar_..." por contraseñas y un token
generados con `secrets`. Si ya existe un .env, no lo sobrescribe.

Uso, desde la raíz del repositorio:
    py scripts/crear_env.py
"""
import secrets
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PLANTILLA = RAIZ / ".env.example"
DESTINO = RAIZ / ".env"

if DESTINO.exists():
    print(".env ya existe: no se modifica. Bórrelo primero si quiere generar credenciales nuevas.")
    raise SystemExit(0)

lineas = []
for linea in PLANTILLA.read_text(encoding="utf-8").splitlines():
    if linea.startswith("INFLUXDB_TOKEN="):
        linea = f"INFLUXDB_TOKEN={secrets.token_hex(24)}"
    elif linea.startswith(("INFLUXDB_PASSWORD=", "MONGO_PASSWORD=", "REDIS_PASSWORD=")):
        # token_hex solo usa 0-9 y a-f: seguro dentro de una URI
        linea = f"{linea.split('=', 1)[0]}={secrets.token_hex(12)}"
    lineas.append(linea)

DESTINO.write_text("\n".join(lineas) + "\n", encoding="utf-8")
print("Archivo .env creado con credenciales aleatorias.")
print("Siguiente paso: docker compose up -d")
