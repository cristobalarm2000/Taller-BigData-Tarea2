# Catálogo de datos — MVP Olist (Avances 2 y 3: Ingesta y Almacenamiento)

Documento de gobernanza del pipeline implementado en `2_3_ingesta_almacenamiento.ipynb`.
Cubre: diccionario de datos, reglas de calidad bronce → plata, modalidad operativa, linaje, y control y seguridad.

Arquitectura medallón:

```
data/ (fuentes Avance 1, solo lectura)
   │
   ├──► datalake/landing/   zona de aterrizaje (simula un bucket S3)
   ├──► datalake/bronce/    copia cruda e inmutable de todo lo que entra
   └──► datalake/plata/     datos validados y transformados
              │
              └──► motores de destino: SQLite · MongoDB · Data Lake · Redis · InfluxDB
```

---

## (a) Diccionario de datos de los 5 almacenamientos

Los conteos corresponden a la ejecución verificada del notebook.

### 1. Data Warehouse — SQLite

| Atributo | Valor |
|---|---|
| Ubicación | `warehouse.db`, tabla `pedidos_plata` (índice `idx_pedidos_order_id`) |
| Motor / formato | SQLite 3 (relacional, archivo `.db`) |
| Fuente de origen | `data/olist_orders_dataset.csv` (Kaggle Olist) |
| Categoría del curso | Ingesta III.1 Batch → IV. Data Warehouse |
| Registros | 99.441 |

| Campo | Tipo | Descripción |
|---|---|---|
| `order_id` | TEXT (clave, indexado, único) | Identificador del pedido |
| `customer_id` | TEXT | Identificador del cliente |
| `order_status` | TEXT | Estado (delivered, shipped, canceled, …) |
| `order_purchase_timestamp` | TIMESTAMP | Fecha/hora de compra |
| `order_approved_at` | TIMESTAMP | Aprobación del pago |
| `order_delivered_carrier_date` | TIMESTAMP | Entrega al transportista |
| `order_delivered_customer_date` | TIMESTAMP | Entrega al cliente |
| `order_estimated_delivery_date` | TIMESTAMP | Fecha estimada de entrega |
| `ingested_at` | TEXT (ISO 8601, UTC) | Linaje: momento de la ingesta |
| `archivo_bronce` | TEXT | Linaje: archivo de bronce del que proviene la fila |
| `id_lote` | TEXT (`YYYYMMDD_HHMMSS`) | Linaje: identificador del lote; coincide con el sufijo del nombre del archivo en bronce |
| `fecha_carga` | TEXT (`YYYY-MM-DD HH:MM:SS`, hora local) | Linaje: fecha y hora del lote (la misma marca de `id_lote`) |

### 2. NoSQL Documental — MongoDB

| Atributo | Valor |
|---|---|
| Ubicación | `mongodb://localhost:27017/`, base `ecommerce`, colección `reviews` |
| Motor / formato | MongoDB 7 (documentos BSON) |
| Fuente de origen | `data/reseñas_clientes.json` (JSON Lines) |
| Categoría del curso | Ingesta III.3 Micro-batching → IV. NoSQL Documental |
| Registros | 40.950 documentos (de 99.224 recibidos) |
| Índices | `order_id`; único compuesto `(review_id, order_id)` |

| Campo | Tipo | Descripción |
|---|---|---|
| `_id` | ObjectId | Generado por MongoDB (no se usa `review_id`: viene repetido en el dataset) |
| `review_id` | string | Identificador de la reseña |
| `order_id` | string | Pedido evaluado (clave de cruce con `pedidos_plata`) |
| `review_score` | int (1–5) | Calificación |
| `review_comment_title` | string \| null | Título del comentario |
| `review_comment_message` | string | Texto del comentario (siempre no vacío) |
| `review_creation_date` | date | Fecha de envío de la encuesta |
| `review_answer_timestamp` | date | Fecha de respuesta |
| `ingested_at` | date (UTC) | Linaje: momento de ingesta del micro-lote |
| `lote` | int | Linaje: número de micro-lote (1–100) |

### 3. Data Lake / Object Storage — sistema de archivos medallón

| Atributo | Valor |
|---|---|
| Ubicación | `datalake/plata/geo/geolocalizacion.parquet` |
| Motor / formato | Sistema de archivos (simula S3) + Apache Parquet columnar |
| Fuente de origen | `data/geolocalizacion.parquet` → subido a `datalake/landing/` |
| Categoría del curso | Ingesta III.6 Basada en eventos → IV. Data Lake (Object Storage) |
| Registros | 1.000.163 |
| Control | `datalake/_manifiesto.json` (nombre, MD5, fecha de proceso, conteos) |

| Campo | Tipo | Descripción |
|---|---|---|
| `geolocation_zip_code_prefix` | int64 (clave) | Prefijo de código postal (5 dígitos) |
| `geolocation_lat` | float64 | Latitud, rango [-90, 90] |
| `geolocation_lng` | float64 | Longitud, rango [-180, 180] |
| `geolocation_city` | string | Ciudad |
| `geolocation_state` | string | Estado (UF) |

### 4. Clave-Valor — Redis

| Atributo | Valor |
|---|---|
| Ubicación | `localhost:6379`, claves `clima:YYYY-MM-DD`; respaldo en `datalake/plata/clima_kv.json` |
| Motor / formato | Redis 7 (clave → string JSON) |
| Fuente de origen | API Open-Meteo Archive (São Paulo, -23.5505 / -46.6333), enero 2018 |
| Categoría del curso | Ingesta III.5 API HTTP/REST → IV. Clave-Valor |
| Registros | 31 claves |

| Elemento | Tipo | Descripción |
|---|---|---|
| clave `clima:YYYY-MM-DD` | string | Día (zona horaria America/Sao_Paulo) |
| `temp_max` | float (°C) | Temperatura máxima a 2 m |
| `precipitacion` | float (mm) | Precipitación acumulada del día |

Ejemplo: `clima:2018-01-20 → {"temp_max": 27.7, "precipitacion": 13.2}`

### 5. Series Temporales — InfluxDB

| Atributo | Valor |
|---|---|
| Ubicación | `http://localhost:8086`, org `olist`, bucket `divisas`, measurement `usd_brl`; copia en `datalake/plata/divisas_usd_brl.parquet` |
| Motor / formato | InfluxDB 2.7 (line protocol, consultas Flux) |
| Fuente de origen | API PTAX OData del Banco Central do Brasil (XML), enero 2018 |
| Categoría del curso | Ingesta III.4 Incremental / CDC → IV. Series Temporales |
| Registros | 22 puntos (días hábiles de enero 2018) |

| Elemento | Tipo | Descripción |
|---|---|---|
| `_time` | timestamp (UTC, ms) | `dataHoraCotacao` (hora de Brasília convertida a UTC) |
| tag `fonte` | string | `BCB_PTAX` |
| field `cotacao_compra` | float (BRL por USD) | Tasa PTAX de compra |

---

## (b) Reglas de validación y transformación bronce → plata

| Flujo | Validación (calidad) | Transformación | Resultado verificado |
|---|---|---|---|
| 1 Pedidos | Descarta `order_id` nulo; descarta `order_id` duplicado (conserva el primero) | 5 columnas de fecha → `datetime` (`errors="coerce"`); agrega `ingested_at`, `archivo_bronce`, `id_lote` y `fecha_carga` | 0 nulos, 0 duplicados |
| 2 Reseñas | Por micro-lote: conserva solo `review_comment_message` no nulo y no vacío tras `strip()` | Deduplica por `(review_id, order_id)` dentro del lote y entre lotes; fechas → `datetime`; `NaN → None`; agrega `ingested_at` y `lote` | 58.274 descartadas sin comentario, 0 duplicadas |
| 3 Geolocalización | Esquema: deben existir `geolocation_zip_code_prefix`, `geolocation_lat`, `geolocation_lng` (si falta alguna → error y no se actualiza el manifiesto). Rangos: lat ∈ [-90, 90], lng ∈ [-180, 180] (nulos también se descartan) | Escritura en Parquet de plata | 0 fuera de rango |
| 4 Clima | Deben llegar exactamente las 31 fechas del 2018-01-01 al 2018-01-31; sin nulos en temperatura ni precipitación (si no, error) | JSON de la API → diccionario `{fecha: {temp_max, precipitacion}}` | 31 días, 0 nulos |
| 5 Divisas | Descarta cotizaciones nulas; controla que la cantidad esté cerca de los días hábiles del rango (lun–vie menos el feriado del 1 de enero; aviso en el log si no) | `pd.read_xml` con namespace OData `m:`; `dataHoraCotacao → datetime`, `cotacaoCompra → float`; orden e índice por timestamp; zona horaria Brasil → UTC | 22 cotizaciones para 22 días hábiles |

---

## (c) Modalidad operativa de cada flujo y justificación

| Flujo | Modalidad | Por qué se eligió |
|---|---|---|
| 1 Pedidos | **Por lotes** (batch) | El archivo transaccional es un volcado histórico completo; se procesa de una vez, como un cierre diario. La carga `replace` lo hace reproducible. |
| 2 Reseñas | **Tiempo real (simulado)** | Las reseñas llegan de a una en un e-commerce real. Se leen como flujo de eventos en micro-lotes de 1.000 (`chunksize`), igual que un consumidor Kafka / Spark Structured Streaming, validando y cargando cada lote apenas llega. |
| 3 Geolocalización | **Por evento** | El catálogo geográfico cambia rara vez; reprocesarlo en cada corrida sería caro (1 M de filas). Solo se dispara cuando aparece o cambia un archivo en `landing/` (patrón S3 + AWS Lambda). |
| 4 Clima | **Interactiva** | Se consulta una API REST bajo demanda (request/response), con reintentos. La clave por día permite lecturas puntuales muy rápidas para enriquecer pedidos. |
| 5 Divisas | **Híbrida** (lote + incremental) | Se ejecuta como lote, pero solo trae lo que falta desde la marca de agua (CDC simplificado). Evita volver a pedir datos ya cargados y reduce la carga sobre la API del BCB. |

---

## (d) Linaje

| Flujo | Fuente | Landing / Bronce | Plata | Destino |
|---|---|---|---|---|
| 1 | `data/olist_orders_dataset.csv` | `bronce/olist_orders_dataset_<ts>.csv` | DataFrame validado | SQLite `warehouse.db` → `pedidos_plata` |
| 2 | `data/reseñas_clientes.json` | `bronce/reseñas_clientes_<ts>.json` | Micro-lotes validados | MongoDB `ecommerce.reviews` |
| 3 | `data/geolocalizacion.parquet` | `landing/geolocalizacion.parquet` → `bronce/geolocalizacion_<ts>.parquet` | `plata/geo/geolocalizacion.parquet` | Data Lake (la propia capa plata) + `_manifiesto.json` |
| 4 | API Open-Meteo Archive | `bronce/clima_historico_raw.json` | `plata/clima_kv.json` | Redis `clima:YYYY-MM-DD` |
| 5 | API PTAX BCB (XML OData) | `bronce/cotacion_historica_raw_<ts>.xml` | `plata/divisas_usd_brl.parquet` | InfluxDB `divisas/usd_brl` |

`<ts>` = marca de tiempo de la ejecución (`YYYYMMDD_HHMMSS`). En los flujos 1 y 2 cada fila guarda además su propio linaje (`archivo_bronce`, `id_lote`, `fecha_carga`, `ingested_at`, `lote`).

---

## (e) Control y seguridad

- **Credenciales en `.env`:** usuario, contraseña y token de InfluxDB, usuario y contraseña de MongoDB (dentro de `MONGO_URI`) y contraseña de Redis se leen con `python-dotenv`. `.env` está en `.gitignore`; el repositorio solo incluye `.env.example` sin secretos reales. `docker-compose.yml` lee las mismas variables, y `scripts/crear_env.py` genera un `.env` con credenciales aleatorias.
- **Acceso a los motores:** los tres exigen credenciales (MongoDB con usuario y contraseña, Redis con `--requirepass`, InfluxDB con token) y sus puertos solo escuchan en `127.0.0.1`, de modo que no quedan expuestos a la red.
- **Log de auditoría (`auditoria_ingesta.log`):** formato `fecha | nivel | flujo | mensaje`. Cada flujo registra inicio, filas leídas, filas descartadas con su motivo, filas cargadas, duración y errores con traza completa (`logging.exception`). Cada flujo va en `try/except`: un fallo (p. ej. Docker apagado) queda registrado y no detiene los demás.
- **Idempotencia:** re-ejecutar el notebook deja los mismos conteos. Flujo 1 usa `if_exists="replace"`; flujo 2 vacía la colección antes de cargar y tiene un índice único `(review_id, order_id)`; flujo 4 usa `SET`, que sobrescribe la misma clave.
- **Manifiesto (flujo 3):** `datalake/_manifiesto.json` guarda nombre, MD5, fecha de proceso y conteos de cada archivo ingerido. Un archivo con el mismo MD5 no se vuelve a procesar. El manifiesto solo se actualiza si la ingesta terminó bien.
- **Marca de agua (flujo 5):** la última fecha cargada del measurement `usd_brl` define desde dónde consultar (límite fijo 2018-01-31). Si no falta nada, no se llama a la API.
- **Trazabilidad:** bronce guarda una copia cruda de cada archivo y de cada respuesta de API antes de cualquier transformación. Los archivos originales de `data/` nunca se mueven ni se modifican: la "subida" a `landing/` es una copia.
- **Coherencia temporal:** Clima y Divisas usan una ventana fija (enero 2018), alineada con las transacciones de Olist, y nunca la fecha de hoy.
- **Robustez de red:** `get_con_reintentos` hace hasta 3 intentos con espera creciente y `timeout=30`. MongoDB y Redis usan timeouts de conexión de 5 s para fallar rápido.

---

## (f) Clasificación, responsables y retención

Metadatos de gestión de cada conjunto. Se publican de forma estructurada en `datalake/gobernanza/catalogo.json` (notebook `5_gobernanza.ipynb`), que además contrasta este diccionario con los campos que existen realmente en cada motor.

| Conjunto | Responsable de negocio | Responsable técnico | Clasificación | Datos personales | Frecuencia | Retención (propuesta) |
|---|---|---|---|---|---|---|
| Pedidos (SQLite) | Logística | Ingeniería de datos | Interna | No directos (`customer_id` está seudonimizado) | Diaria, por lotes | Plata: histórico completo; bronce: 12 meses |
| Reseñas (MongoDB) | Atención al cliente | Ingeniería de datos | Confidencial | Posibles: el comentario es texto libre | Continua, micro-lotes | 24 meses; comentarios enmascarados al consumirlos |
| Geolocalización (Data Lake) | Logística y planificación | Ingeniería de datos | Pública | No (coordenadas por prefijo postal) | Por evento | Indefinida |
| Clima (Redis) | Finanzas y análisis | Ingeniería de datos | Pública | No | Bajo demanda (API) | Reconstruible desde bronce |
| Divisas (InfluxDB) | Finanzas y análisis | Ingeniería de datos | Pública | No | Diaria, incremental | Indefinida |

---

## (g) Política de seguridad y verificación de gobernanza

El notebook `5_gobernanza.ipynb` comprueba de forma automática (sin guardar contraseñas ni datos personales, solo conteos) los cuatro pilares y deja el resultado en `datalake/gobernanza/*.json`:

| Pilar | Qué verifica | Archivo |
|---|---|---|
| Catálogo | Campos reales de los 5 motores frente a este diccionario (campos sin documentar o documentados que ya no existen); responsables y clasificación | `catalogo.json` |
| Calidad | Completitud, unicidad, validez, consistencia (entre capas y entre motores) y oportunidad, cada control con su umbral | `calidad.json` |
| Seguridad | `.env` ignorado y no versionado, ningún secreto real en archivos versionados, contraseñas fuertes y distintas, puertos solo locales, cada motor rechaza al usuario anónimo, datos personales en comentarios | `seguridad.json` |
| Control | Historial de ejecuciones desde el log, idempotencia, trazabilidad del warehouse hasta el archivo crudo (`id_lote` y MD5), errores y frescura | `control.json` |

Hallazgos conocidos que el control reporta y no corrige (el dato original se conserva):

- **Calidad:** 1.359 pedidos (1,37 %) tienen una entrega al transportista anterior a la aprobación del pago. Es una incoherencia del dataset de origen; supera el umbral de 1 % y queda como `ALERTA`.
- **Datos personales:** 2 de 40.950 comentarios contienen un teléfono. Mitigación propuesta: enmascarar teléfonos y correos al mostrar comentarios en cualquier canal de consumo.
- **Brechas aceptadas para el MVP (`INFO`):** una sola cuenta administradora para el pipeline y la presentación (mejora: usuario de solo lectura para el consumo) y sin cifrado TLS, porque el tráfico no sale del equipo (puertos en `127.0.0.1`). Ambas son obligatorias antes de un despliegue en red.
