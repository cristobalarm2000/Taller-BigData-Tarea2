# Proyecto Big Data — Logística y E-commerce (Olist)

**Análisis de Eficiencia en Logística de Última Milla.** Se cruzan las transacciones de Olist (Brasil, 2016-2018) con variables exógenas (clima y macroeconomía).

| Avance | Contenido | Archivo |
|---|---|---|
| 1 | 5 fuentes de datos distintas | `1_mostrar_fuentes.ipynb` (requiere `py scripts/0_preparar_datos.py` una vez) |
| 2 y 3 | 5 ingestas + 5 almacenamientos distintos | `2_3_ingesta_almacenamiento.ipynb` |
| Gobernanza | Diccionario de datos, calidad, linaje, seguridad | `documentos/avance_2_3_ingesta_almacenamiento/CATALOGO.md` |

## Estructura del repositorio

```
Proyecto_BigData/
├── 1_mostrar_fuentes.ipynb              Avance 1: 5 fuentes de datos
├── 2_3_ingesta_almacenamiento.ipynb     Avances 2 y 3: 5 ingestas + 5 almacenamientos
├── README.md
├── requirements.txt                     Dependencias de Python
├── docker-compose.yml                   MongoDB, Redis e InfluxDB
├── .env.example                         Plantilla de credenciales (copiar como .env)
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

### Notas

- Si se cambia el token en `.env` después de haber levantado InfluxDB por primera vez, hay que recrear su volumen: `docker compose down -v` y luego `docker compose up -d`. La configuración inicial (`DOCKER_INFLUXDB_INIT_MODE=setup`) solo corre con el volumen vacío.
- Se puede ejecutar el notebook varias veces. La segunda vez, los flujos 3 (eventos) y 5 (incremental) informan que no hay datos nuevos, y los flujos 1, 2 y 4 quedan con los mismos conteos.
- Para empezar desde cero: `docker compose down -v`, borrar `datalake/`, `warehouse.db` y `auditoria_ingesta.log`, y volver a ejecutar.
