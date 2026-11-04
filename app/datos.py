"""Capa de consumo: lectura (solo lectura) de los 5 almacenamientos del ecosistema.

Cada función consulta primero el motor real. Si el motor no responde (por ejemplo,
Docker apagado), usa la copia validada de la capa plata del data lake y lo informa
con el campo `origen`, para que la presentación nunca quede vacía.
"""
import json
import os
import re
import socket
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlparse

import pandas as pd
import pyarrow.parquet as pq
import streamlit as st
from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parent.parent
DATA = RAIZ / "data"
DATALAKE = RAIZ / "datalake"
BRONCE = DATALAKE / "bronce"
PLATA = DATALAKE / "plata"
WAREHOUSE = RAIZ / "warehouse.db"
LOG = RAIZ / "auditoria_ingesta.log"
GEO_PLATA = PLATA / "geo" / "geolocalizacion.parquet"

# Credenciales desde .env (mismo archivo que usa el notebook de ingesta)
load_dotenv(RAIZ / ".env")
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
REDIS_PASSWORD = os.getenv("REDIS_PASSWORD")
INFLUX_URL = os.getenv("INFLUXDB_URL", "http://localhost:8086")
INFLUX_TOKEN = os.getenv("INFLUXDB_TOKEN", "")
INFLUX_ORG = os.getenv("INFLUXDB_ORG", "olist")
INFLUX_BUCKET = os.getenv("INFLUXDB_BUCKET", "divisas")

ZONA_BR = "America/Sao_Paulo"
# Recuadro geográfico de Brasil, solo para la vista del mapa
BRASIL_LAT = (-34.0, 5.5)
BRASIL_LNG = (-74.5, -34.0)


# ----------------------------------------------------------------- conexiones
def _puerto_abierto(host, puerto):
    try:
        socket.create_connection((host, puerto), timeout=1).close()
        return True
    except OSError:
        return False


@st.cache_data(ttl=30, show_spinner=False)
def disponibilidad():
    """Comprobación rápida (y en paralelo) de los motores en Docker.

    Evita esperar los reintentos de cada cliente cuando un motor está apagado.
    """
    mongo, influx = urlparse(MONGO_URI), urlparse(INFLUX_URL)
    destinos = {
        "mongodb": (mongo.hostname or "localhost", mongo.port or 27017),
        "redis": (REDIS_HOST, REDIS_PORT),
        "influxdb": (influx.hostname or "localhost", influx.port or 8086),
    }
    with ThreadPoolExecutor(max_workers=3) as pool:
        resultados = {k: pool.submit(_puerto_abierto, *v) for k, v in destinos.items()}
    return {k: r.result() for k, r in resultados.items()}


def _exigir(motor):
    if not disponibilidad()[motor]:
        raise ConnectionError(f"{motor} no disponible")


def _sqlite():
    """Conexión de solo lectura al Data Warehouse (no crea el archivo si falta)."""
    return sqlite3.connect(f"file:{WAREHOUSE.as_posix()}?mode=ro", uri=True)


@st.cache_resource
def _coleccion_mongo():
    import pymongo

    cliente = pymongo.MongoClient(MONGO_URI, serverSelectionTimeoutMS=1500)
    return cliente["ecommerce"]["reviews"]


@st.cache_resource
def _redis():
    import redis
    from redis.backoff import NoBackoff
    from redis.retry import Retry

    return redis.Redis(
        host=REDIS_HOST, port=REDIS_PORT, password=REDIS_PASSWORD, decode_responses=True,
        socket_connect_timeout=1.5, socket_timeout=1.5, retry=Retry(NoBackoff(), 0),
    )


def _influx_query(flux):
    from influxdb_client import InfluxDBClient

    _exigir("influxdb")
    with InfluxDBClient(url=INFLUX_URL, token=INFLUX_TOKEN, org=INFLUX_ORG, timeout=3000) as cliente:
        return cliente.query_api().query_data_frame(flux, org=INFLUX_ORG)


FLUX_USD_BRL = f"""
from(bucket: "{INFLUX_BUCKET}")
  |> range(start: 2018-01-01T00:00:00Z, stop: 2018-02-01T03:00:00Z)
  |> filter(fn: (r) => r._measurement == "usd_brl" and r._field == "cotacao_compra")
  |> pivot(rowKey: ["_time"], columnKey: ["_field"], valueColumn: "_value")
"""


# ----------------------------------------------------------------- estado general
@st.cache_data(ttl=20, show_spinner=False)
def estado_motores():
    """Disponibilidad y número de registros de cada motor de destino."""
    estado = {}

    try:
        with _sqlite() as con:
            n = con.execute("SELECT COUNT(*) FROM pedidos_plata").fetchone()[0]
        estado["sqlite"] = {"origen": "motor", "registros": n}
    except Exception:
        estado["sqlite"] = {"origen": "sin datos", "registros": 0}

    try:
        _exigir("mongodb")
        estado["mongodb"] = {"origen": "motor", "registros": _coleccion_mongo().count_documents({})}
    except Exception:
        estado["mongodb"] = {"origen": "respaldo", "registros": len(reseñas()[0])}

    try:
        estado["datalake"] = {"origen": "motor", "registros": pq.ParquetFile(GEO_PLATA).metadata.num_rows}
    except Exception:
        estado["datalake"] = {"origen": "sin datos", "registros": 0}

    try:
        _exigir("redis")
        estado["redis"] = {"origen": "motor", "registros": len(list(_redis().scan_iter("clima:*")))}
    except Exception:
        estado["redis"] = {"origen": "respaldo", "registros": len(clima()[0])}

    try:
        df = _influx_query(FLUX_USD_BRL)
        estado["influxdb"] = {"origen": "motor", "registros": len(df)}
    except Exception:
        estado["influxdb"] = {"origen": "respaldo", "registros": len(divisas()[0])}

    return estado


def _ultimo_numero(lineas, flujo, patron):
    """Último valor que calza con `patron` en las líneas del log de un flujo (o None)."""
    for linea in reversed(lineas):
        if f"| {flujo} |" in linea:
            m = re.search(patron, linea)
            if m:
                return [int(g) for g in m.groups()]
    return None


@st.cache_data(ttl=60, show_spinner=False)
def descartes_calidad():
    """Filas descartadas por las validaciones bronce → plata, por motor (log + manifiesto)."""
    lineas = LOG.read_text(encoding="utf-8").splitlines() if LOG.exists() else []
    pedidos = _ultimo_numero(lineas, "F1_PEDIDOS_BATCH", r"Filas descartadas: (\d+) por order_id nulo, (\d+) por")
    reseñas_ = _ultimo_numero(lineas, "F2_RESENAS_MICROBATCH", r"Totales: recibidos=\d+, descartados=(\d+)")
    divisas_ = _ultimo_numero(lineas, "F5_DIVISAS_INCREMENTAL", r"Filas descartadas por valores nulos: (\d+)")
    try:
        manifiesto = json.loads((DATALAKE / "_manifiesto.json").read_text(encoding="utf-8"))
        geo = sum(int(v.get("descartadas", 0)) for v in manifiesto.values())
    except Exception:
        geo = 0
    return {
        "sqlite": sum(pedidos or [0]),
        "mongodb": sum(reseñas_ or [0]),
        "datalake": geo,
        "redis": 0,  # la validación de clima rechaza el lote completo si falla, no filas sueltas
        "influxdb": sum(divisas_ or [0]),
    }


@st.cache_data(ttl=60, show_spinner=False)
def zonas_medallon():
    """Cantidad de archivos en cada zona del data lake."""
    def contar(carpeta):
        return sum(1 for p in carpeta.rglob("*") if p.is_file()) if carpeta.exists() else 0

    return {"landing": contar(DATALAKE / "landing"), "bronce": contar(BRONCE), "plata": contar(PLATA)}


def ultima_ejecucion():
    """Fecha y hora de la última ejecución del pipeline según el log de auditoría."""
    if not LOG.exists():
        return None
    lineas = [l for l in LOG.read_text(encoding="utf-8").splitlines() if "Inicio de ejecución" in l]
    return pd.Timestamp(lineas[-1].split(",")[0]) if lineas else None


def log_flujo(flujo, n=4):
    """Últimas n líneas del log de auditoría para un flujo (sin milisegundos ni nivel)."""
    if not LOG.exists():
        return []
    salida = []
    for linea in LOG.read_text(encoding="utf-8").splitlines():
        partes = [p.strip() for p in linea.split("|")]
        if len(partes) >= 4 and partes[2] == flujo:
            salida.append((partes[0].split(",")[0][11:], " | ".join(partes[3:])))
    return salida[-n:]


# ----------------------------------------------------------------- 1. SQLite
@st.cache_data(ttl=600, show_spinner=False)
def pedidos():
    """Pedidos del Data Warehouse con las métricas logísticas derivadas."""
    consulta = """
        SELECT order_id, order_status, order_purchase_timestamp, order_approved_at,
               order_delivered_carrier_date, order_delivered_customer_date, order_estimated_delivery_date
        FROM pedidos_plata
    """
    with _sqlite() as con:
        df = pd.read_sql(consulta, con)
    for col in ("order_purchase_timestamp", "order_approved_at", "order_delivered_carrier_date",
                "order_delivered_customer_date", "order_estimated_delivery_date"):
        df[col] = pd.to_datetime(df[col], errors="coerce")
    compra = df["order_purchase_timestamp"]
    entrega = df["order_delivered_customer_date"]
    df["mes"] = compra.dt.to_period("M").dt.to_timestamp()
    df["dia"] = compra.dt.normalize()
    df["entregado"] = df["order_status"].eq("delivered") & entrega.notna()
    df["dias_entrega"] = ((entrega - compra).dt.total_seconds() / 86400).where(df["entregado"])
    df["dias_atraso"] = (entrega.dt.normalize() - df["order_estimated_delivery_date"]).dt.days.where(df["entregado"])
    df["atrasado"] = df["entregado"] & (df["dias_atraso"] > 0)
    return df


# ----------------------------------------------------------------- 2. MongoDB
def _reseñas_respaldo():
    """Respaldo: última copia de bronce, con la misma regla de validación del flujo 2."""
    copias = sorted(BRONCE.glob("reseñas_clientes_*.json")) or [DATA / "reseñas_clientes.json"]
    df = pd.read_json(copias[-1], lines=True)
    texto = df["review_comment_message"]
    return df[texto.notna() & (texto.astype("string").str.strip() != "")]


@st.cache_data(ttl=300, show_spinner=False)
def reseñas():
    """(order_id, review_score) de las reseñas con comentario."""
    try:
        _exigir("mongodb")
        docs = _coleccion_mongo().find({}, {"_id": 0, "order_id": 1, "review_score": 1})
        return pd.DataFrame(list(docs)), "motor"
    except Exception:
        return _reseñas_respaldo()[["order_id", "review_score"]], "respaldo"


@st.cache_data(ttl=60, show_spinner=False)
def buscar_comentarios(texto, notas, limite=6):
    """Búsqueda de texto en los comentarios (consulta directa a MongoDB)."""
    notas = [int(n) for n in notas] or [1, 2, 3, 4, 5]
    filtro = {"review_score": {"$in": notas}}
    if texto:
        filtro["review_comment_message"] = {"$regex": re.escape(texto), "$options": "i"}
    campos = {"_id": 0, "order_id": 1, "review_score": 1, "review_comment_message": 1, "review_creation_date": 1}
    try:
        _exigir("mongodb")
        col = _coleccion_mongo()
        total = col.count_documents(filtro)
        docs = list(col.find(filtro, campos).sort("review_creation_date", -1).limit(limite))
        return docs, total, "motor"
    except Exception:
        df = _reseñas_respaldo()
        df = df[df["review_score"].isin(notas)]
        if texto:
            df = df[df["review_comment_message"].str.contains(re.escape(texto), case=False, na=False)]
        df = df.sort_values("review_creation_date", ascending=False)
        return df.head(limite)[list(campos)[1:]].to_dict("records"), len(df), "respaldo"


@st.cache_data(ttl=60, show_spinner=False)
def reseña_de(order_id):
    """Reseña completa de un pedido (documento de MongoDB), o None si no tiene comentario."""
    campos = {"_id": 0, "review_id": 1, "review_score": 1, "review_comment_title": 1,
              "review_comment_message": 1, "review_creation_date": 1}
    try:
        _exigir("mongodb")
        return _coleccion_mongo().find_one({"order_id": order_id}, campos), "motor"
    except Exception:
        df = _reseñas_respaldo()
        fila = df[df["order_id"] == order_id]
        if fila.empty:
            return None, "respaldo"
        doc = fila.iloc[0][list(campos)[1:]].to_dict()
        return {k: (None if pd.isna(v) else v) for k, v in doc.items()}, "respaldo"


# ----------------------------------------------------------------- 3. Data Lake
@st.cache_data(show_spinner=False)
def geo_agregado():
    """Centroide por prefijo postal desde la capa plata del data lake."""
    df = pd.read_parquet(GEO_PLATA)
    total = len(df)
    dentro = df["geolocation_lat"].between(*BRASIL_LAT) & df["geolocation_lng"].between(*BRASIL_LNG)
    fuera = int((~dentro).sum())
    agg = (
        df[dentro]
        .groupby("geolocation_zip_code_prefix")
        .agg(
            lat=("geolocation_lat", "mean"),
            lng=("geolocation_lng", "mean"),
            estado=("geolocation_state", "first"),
            ciudad=("geolocation_city", "first"),
            registros=("geolocation_lat", "size"),
        )
        .reset_index()
    )
    return agg, total, fuera


# ----------------------------------------------------------------- 4. Redis
@st.cache_data(ttl=120, show_spinner=False)
def clima():
    """Clima diario de enero 2018 (clave-valor)."""
    try:
        _exigir("redis")
        cliente = _redis()
        claves = sorted(cliente.scan_iter("clima:*"))
        if not claves:
            raise LookupError("sin claves")
        valores = cliente.mget(claves)
        datos = {c.split(":", 1)[1]: json.loads(v) for c, v in zip(claves, valores)}
        origen = "motor"
    except Exception:
        datos = json.loads((PLATA / "clima_kv.json").read_text(encoding="utf-8"))
        origen = "respaldo"
    df = pd.DataFrame.from_dict(datos, orient="index").rename_axis("fecha").reset_index()
    df["fecha"] = pd.to_datetime(df["fecha"])
    return df, origen


def clima_get(fecha):
    """Valor crudo de una clave, tal como lo devuelve un GET en Redis."""
    clave = f"clima:{fecha:%Y-%m-%d}"
    try:
        _exigir("redis")
        return clave, _redis().get(clave), "motor"
    except Exception:
        datos = json.loads((PLATA / "clima_kv.json").read_text(encoding="utf-8"))
        return clave, json.dumps(datos.get(f"{fecha:%Y-%m-%d}")), "respaldo"


# ----------------------------------------------------------------- 5. InfluxDB
@st.cache_data(ttl=120, show_spinner=False)
def divisas():
    """Serie USD/BRL (PTAX compra) de enero 2018, en hora de Brasil."""
    try:
        df = _influx_query(FLUX_USD_BRL)
        df = pd.DataFrame({
            "momento": pd.to_datetime(df["_time"]).dt.tz_convert(ZONA_BR).dt.tz_localize(None),
            "cotacao": df["cotacao_compra"].astype(float),
        })
        origen = "motor"
    except Exception:
        df = pd.read_parquet(PLATA / "divisas_usd_brl.parquet").reset_index()
        df = df.rename(columns={"dataHoraCotacao": "momento", "cotacaoCompra": "cotacao"})
        origen = "respaldo"
    df["fecha"] = df["momento"].dt.normalize()
    return df.sort_values("momento").reset_index(drop=True), origen


# ----------------------------------------------------------------- gobernanza (JSON del notebook 5)
@st.cache_data(ttl=30, show_spinner=False)
def gobernanza(nombre):
    """Resultado de un pilar (catalogo, calidad, seguridad, control, resumen); None si no se ha ejecutado el notebook 5."""
    ruta = DATALAKE / "gobernanza" / f"{nombre}.json"
    return json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else None


# ----------------------------------------------------------------- capa oro (Data Lake)
@st.cache_data(ttl=60, show_spinner=False)
def oro():
    """(alertas, modelo) de la capa oro; (None, None) si aún no se ejecutó scripts/construir_capa_oro.py."""
    alertas, modelo = DATALAKE / "oro" / "oro_alertas.parquet", DATALAKE / "oro" / "oro_modelo.json"
    if not (alertas.exists() and modelo.exists()):
        return None, None
    return pd.read_parquet(alertas), json.loads(modelo.read_text(encoding="utf-8"))
