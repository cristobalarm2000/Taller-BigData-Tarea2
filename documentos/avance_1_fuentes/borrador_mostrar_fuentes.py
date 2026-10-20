import pandas as pd
import requests

# 1. FUENTE ESTRUCTURADA: CSV (Archivo Plano Transaccional)
print("--- FUENTE 1: PEDIDOS (Formato: CSV) ---")
df_pedidos = pd.read_csv("olist_orders_dataset.csv")
display(df_pedidos.head(2))

# 2. FUENTE SEMIESTRUCTURADA: JSON (Documentos / Texto)
print("\n--- FUENTE 2: RESEÑAS DE CLIENTES (Formato: JSON Local) ---")
df_reviews_json = pd.read_json("reseñas_clientes.json", orient="records", lines=True)
display(df_reviews_json[['review_id', 'review_score', 'review_comment_message']].dropna().head(2))

# 3. FUENTE ANALÍTICA COLUMNAR: Parquet (Datos Espaciales)
print("\n--- FUENTE 3: GEOLOCALIZACIÓN (Formato: Parquet) ---")
df_geo_parquet = pd.read_parquet("geolocalizacion.parquet")
display(df_geo_parquet[['geolocation_zip_code_prefix', 'geolocation_lat', 'geolocation_lng']].head(2))

# 4. FUENTE SEMIESTRUCTURADA EN TIEMPO REAL: API REST (JSON web)
print("\n--- FUENTE 4: CLIMA METEOROLÓGICO (Formato: API JSON) ---")
url_clima = "[https://api.open-meteo.com/v1/forecast?latitude=-23.5505&longitude=-46.6333&current_weather=true](https://api.open-meteo.com/v1/forecast?latitude=-23.5505&longitude=-46.6333&current_weather=true)"
respuesta_api = requests.get(url_clima).json()
print(f"Temperatura en centro logístico: {respuesta_api['current_weather']['temperature']}°C")

# 5. FUENTE FINANCIERA INSTITUCIONAL: XML (Web scraping directo)
print("\n--- FUENTE 5: TASAS DE CAMBIO (Formato: XML Oficial BCE) ---")
url_xml = "[https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml](https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml)"
df_xml = pd.read_xml(url_xml, xpath=".//*[@currency]")
display(df_xml[['currency', 'rate']].head(2))