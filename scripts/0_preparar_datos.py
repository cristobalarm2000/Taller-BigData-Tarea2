"""Script de preparación (ejecutar 1 sola vez).

Lee los CSV originales de Olist (Kaggle) desde data/ y genera:
  - data/reseñas_clientes.json   (JSON Lines)
  - data/geolocalizacion.parquet (Parquet columnar)

Uso, desde la raíz del repositorio:
    py scripts/0_preparar_datos.py
"""
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"

# 1. Convertir el CSV de Reseñas a JSON
df_reviews = pd.read_csv(DATA / "olist_order_reviews_dataset.csv")
df_reviews.to_json(DATA / "reseñas_clientes.json", orient="records", lines=True, force_ascii=False)

# 2. Convertir el CSV Geoespacial a Parquet (formato columnar Big Data)
df_geo = pd.read_csv(DATA / "olist_geolocation_dataset.csv")
df_geo.to_parquet(DATA / "geolocalizacion.parquet")

print("Archivos JSON y Parquet generados con éxito.")
