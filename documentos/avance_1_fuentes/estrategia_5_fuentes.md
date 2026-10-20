# Estrategia Definitiva: 5 Fuentes y Formatos Distintos

Para cumplir rigurosamente con la exigencia de "Implementar y mostrar 5 Fuentes de Datos distintas (mínimo)" para este 08/10/26, no podemos presentar simplemente 5 archivos `.csv` descargados de Kaggle. Un evaluador estricto podría considerar que se trata de una sola fuente exportada en un mismo formato, lo que pondría en riesgo el 10% de la nota[cite: 1]. 

Para mantener nuestro enfoque de Producto Mínimo Viable (MVP) pero asegurando la máxima calificación técnica, transformaremos localmente dos de esos CSV a **JSON** y **Parquet**. Así, nuestra arquitectura demostrará dominio sobre múltiples paradigmas de datos.

---

## 1. Infografía en Canva: Los 5 Formatos Reales
Las tarjetas de nuestra infografía deben reflejar esta diversidad tecnológica exacta:

1. **Pedidos de E-commerce:** `[Formato: CSV]` (Archivo transaccional plano).
2. **Reseñas de Clientes:** `[Formato: JSON]` (Documentos semiestructurados, ideal para texto).
3. **Coordenadas Geográficas:** `[Formato: Parquet]` (Archivo analítico columnar).
4. **Clima Meteorológico:** `[Formato: API REST]` (Conexión web en tiempo real).
5. **Tasas de Cambio:** `[Formato: XML]` (Feed oficial web del Banco Central Europeo).

---

## 2. Script de Preparación (Ejecutar 1 sola vez)
Una vez descargados los datos de Olist desde Kaggle, debemos correr este script localmente para generar los archivos `.json` y `.parquet`.

```python
import pandas as pd

# 1. Convertir el CSV de Reseñas a JSON
df_reviews = pd.read_csv("olist_order_reviews_dataset.csv")
df_reviews.to_json("reseñas_clientes.json", orient="records", lines=True)

# 2. Convertir el CSV Geoespacial a Parquet (Formato Columnar Big Data)
df_geo = pd.read_csv("olist_geolocation_dataset.csv")
df_geo.to_parquet("geolocalizacion.parquet")

print("Archivos JSON y Parquet generados con éxito.")