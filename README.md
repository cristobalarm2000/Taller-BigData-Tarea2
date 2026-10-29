# Proyecto Big Data — Logística y E-commerce (Olist)

**Análisis de Eficiencia en Logística de Última Milla.** Se cruzan las transacciones de Olist (Brasil, 2016-2018) con variables exógenas (clima y macroeconomía).

| Avance | Contenido | Archivo |
|---|---|---|
| 1 | 5 fuentes de datos distintas | `1_mostrar_fuentes.ipynb` (requiere `py scripts/0_preparar_datos.py` una vez) |
| 2 y 3 | 5 ingestas + 5 almacenamientos distintos | `2_3_ingesta_almacenamiento.ipynb` |
| Gobernanza | Diccionario de datos, calidad, linaje, seguridad | `documentos/avance_2_3_ingesta_almacenamiento/CATALOGO.md` |
| Presentación | 2 slides: ecosistema construido y consumo de los datos | `app/presentacion.py` (Streamlit) |

## Estructura del repositorio

```
Proyecto_BigData/
├── 1_mostrar_fuentes.ipynb              Avance 1: 5 fuentes de datos
├── 2_3_ingesta_almacenamiento.ipynb     Avances 2 y 3: 5 ingestas + 5 almacenamientos
├── README.md
├── requirements.txt                     Dependencias de Python
├── docker-compose.yml                   MongoDB, Redis e InfluxDB
├── .env.example                         Plantilla de credenciales (copiar como .env)
├── .streamlit/config.toml               Tema visual de la presentación
├── app/                                 Presentación interactiva (Streamlit)
│   ├── presentacion.py                  Punto de entrada y navegación entre slides
│   ├── slide_ecosistema.py              Slide 01: ecosistema construido
│   ├── slide_consumo.py                 Slide 02: consumo de los datos
│   ├── datos.py                         Lectura de los 5 motores (con respaldo en capa plata)
│   └── componentes.py                   Estilos, bloques visuales y formato de gráficos
├── data/                                Fuentes originales (CSV de Kaggle + JSON y Parquet generados)
├── scripts/
│   └── 0_preparar_datos.py              Genera el JSON y el Parquet de data/ (una sola vez)
└── documentos/
    ├── avance_1_fuentes/                Infografía, estrategia de las 5 fuentes y borrador inicial
    ├── avance_2_3_ingesta_almacenamiento/
    │   └── CATALOGO.md                  Catálogo de datos y gobernanza
    └── planificacion/                   Estrategia del MVP para las fases siguientes

Generados al ejecutar (no se suben a git):
├── .env                                 Credenciales locales
├── datalake/                            landing/, bronce/, plata/ y _manifiesto.json
├── warehouse.db                         Data Warehouse SQLite
└── auditoria_ingesta.log                Log de auditoría
```

Los notebooks quedan en la raíz a propósito: usan rutas relativas como `data/...`, así que deben ejecutarse desde la carpeta raíz del proyecto.

## Cómo ejecutar los Avances 2 y 3

Requisitos: Python 3 (`py`) y Docker Desktop abierto.

1. **Credenciales:** copiar `.env.example` como `.env` y cambiar la contraseña (mínimo 8 caracteres) y el token de InfluxDB.
   ```powershell
   Copy-Item .env.example .env
   ```
2. **Levantar los motores** (MongoDB, Redis e InfluxDB):
   ```powershell
   docker compose up -d
   ```
3. **Instalar dependencias:**
   ```powershell
   py -m pip install -r requirements.txt
   ```
4. **Ejecutar el notebook** `2_3_ingesta_almacenamiento.ipynb` completo (en VS Code / Jupyter: "Run All"), o desde la terminal:
   ```powershell
   py -m jupyter nbconvert --to notebook --execute --inplace 2_3_ingesta_almacenamiento.ipynb
   ```

El notebook crea `datalake/` (landing, bronce, plata), `warehouse.db` y `auditoria_ingesta.log`. Ninguno se sube a git.

## Presentación: ecosistema y consumo de los datos

Dos slides interactivas en Streamlit que leen en vivo los 5 almacenamientos.

- **01 · Ecosistema:** diagrama de arquitectura por capas (fuentes → ingesta → medallón → almacenamiento → consumo) con cifras en vivo, embudo de calidad (leídos → descartados → en destino) y el detalle de cada flujo: reglas, linaje y último registro de auditoría.
- **02 · Consumo:** mapa de consumo (motores → capa de servicio → canales → usuarios) que distingue los canales disponibles hoy de los que se materializan en la próxima fase, más cinco vistas en vivo:
  - **Dashboard gerencial:** filtros, indicadores, tendencia mensual, plazos, nota según puntualidad y exportación a Excel (SQLite + MongoDB).
  - **Atención al cliente:** nota según atraso y buscador de comentarios (MongoDB).
  - **Pedido integrado (API):** un pedido con su recorrido, reseña, clima y dólar del día de compra, y la respuesta JSON que entregaría un servicio (SQLite + MongoDB + Redis + InfluxDB).
  - **Cobertura territorial:** mapa por estado (Data Lake).
  - **Contexto exógeno:** pedidos, clima y dólar de enero 2018 por día (Redis + InfluxDB).
  - Cierra con la hoja de materialización: hoy → capa oro → producto publicado.

Requiere haber ejecutado antes el notebook de los Avances 2 y 3. Desde la raíz del repositorio:

```powershell
docker compose up -d
py -m streamlit run app/presentacion.py
```

Se abre en `http://localhost:8501`. Con `?slide=2` se abre directo en la segunda slide. Si Docker está apagado, la app sigue funcionando: usa los archivos de la capa plata e indica qué motores no están en línea.

### Notas

- Si se cambia el token en `.env` después de haber levantado InfluxDB por primera vez, hay que recrear su volumen: `docker compose down -v` y luego `docker compose up -d`. La configuración inicial (`DOCKER_INFLUXDB_INIT_MODE=setup`) solo corre con el volumen vacío.
- Se puede ejecutar el notebook varias veces. La segunda vez, los flujos 3 (eventos) y 5 (incremental) informan que no hay datos nuevos, y los flujos 1, 2 y 4 quedan con los mismos conteos.
- Para empezar desde cero: `docker compose down -v`, borrar `datalake/`, `warehouse.db` y `auditoria_ingesta.log`, y volver a ejecutar.
