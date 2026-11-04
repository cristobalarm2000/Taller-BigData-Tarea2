# Proyecto Big Data — Logística y E-commerce (Olist)

**Análisis de Eficiencia en Logística de Última Milla.** Se cruzan las transacciones de Olist (Brasil, 2016-2018) con variables exógenas (clima y macroeconomía).

| Avance | Contenido | Archivo |
|---|---|---|
| 1 | 5 fuentes de datos distintas | `1_mostrar_fuentes.ipynb` (requiere `py scripts/0_preparar_datos.py` una vez) |
| 2 y 3 | 5 ingestas + 5 almacenamientos distintos | `2_3_ingesta_almacenamiento.ipynb` |
| Gobernanza | Catálogo, calidad, seguridad y control: se miden y comprueban sobre los 5 motores | `5_gobernanza.ipynb` + `documentos/avance_2_3_ingesta_almacenamiento/CATALOGO.md` |
| Presentación | 3 slides: ecosistema, consumo de los datos y gobernanza | `app/presentacion.py` (Streamlit) |

## Estructura del repositorio

```
Proyecto_BigData/
├── 1_mostrar_fuentes.ipynb              Avance 1: 5 fuentes de datos
├── 2_3_ingesta_almacenamiento.ipynb     Avances 2 y 3: 5 ingestas + 5 almacenamientos
├── 5_gobernanza.ipynb                   Gobernanza: catálogo, calidad, seguridad y control
├── README.md
├── requirements.txt                     Dependencias de Python
├── docker-compose.yml                   MongoDB, Redis e InfluxDB (con contraseña y solo en 127.0.0.1)
├── .env.example                         Plantilla de credenciales (se convierte en .env con scripts/crear_env.py)
├── .streamlit/config.toml               Tema visual de la presentación
├── app/                                 Presentación interactiva (Streamlit)
│   ├── presentacion.py                  Punto de entrada y navegación entre slides
│   ├── slide_ecosistema.py              Slide 01: ecosistema construido
│   ├── slide_consumo.py                 Slide 02: consumo de los datos
│   ├── datos.py                         Lectura de los 5 motores (con respaldo en capa plata)
│   └── componentes.py                   Estilos, bloques visuales y formato de gráficos
├── data/                                Fuentes originales (CSV de Kaggle + JSON y Parquet generados)
├── scripts/
│   ├── 0_preparar_datos.py              Genera el JSON y el Parquet de data/ (una sola vez)
│   ├── construir_capa_oro.py            Construye la capa oro: pedido integrado, alertas y modelo de riesgo
│   └── crear_env.py                     Crea el .env con credenciales aleatorias (una vez por PC)
└── documentos/
    ├── avance_1_fuentes/                Infografía, estrategia de las 5 fuentes y borrador inicial
    ├── avance_2_3_ingesta_almacenamiento/
    │   └── CATALOGO.md                  Catálogo de datos y gobernanza
    ├── auditoria_requisitos.md          Auditoría del proyecto contra los requisitos
    ├── guiones/                         Guion del pitch (2 min) y de la defensa (10 min)
    ├── pitch/pitch_2min.html            Presentación del pitch (se abre en el navegador, F = pantalla completa)
    └── planificacion/                   Estrategia del MVP para las fases siguientes

Generados al ejecutar (no se suben a git):
├── .env                                 Credenciales locales
├── datalake/                            landing/, bronce/, plata/, oro/, gobernanza/ y _manifiesto.json
├── warehouse.db                         Data Warehouse SQLite
└── auditoria_ingesta.log                Log de auditoría
```

Los notebooks quedan en la raíz a propósito: usan rutas relativas como `data/...`, así que deben ejecutarse desde la carpeta raíz del proyecto.

## Cómo ejecutar los Avances 2 y 3

Requisitos: Python 3 (`py`) y Docker Desktop abierto.

1. **Credenciales:** crear el `.env` con contraseñas y token aleatorios (no sobrescribe uno existente).
   ```powershell
   py scripts/crear_env.py
   ```
   También se puede copiar `.env.example` como `.env` y reemplazar a mano los valores `cambiar_...` (solo letras y números).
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

## Gobernanza: catálogo, calidad, seguridad y control

Con los motores arriba, el notebook de ingesta ya ejecutado y la capa oro construida (`py scripts/construir_capa_oro.py`), ejecutar `5_gobernanza.ipynb` ("Run All"), o desde la terminal:

```powershell
py -m jupyter nbconvert --to notebook --execute --inplace 5_gobernanza.ipynb
```

Mide y comprueba los cuatro pilares sobre los datos reales y deja el resultado en `datalake/gobernanza/` (`catalogo.json`, `calidad.json`, `seguridad.json`, `control.json` y `resumen.json`):

- **Catálogo:** inventario de los 5 motores contrastado con el diccionario de `CATALOGO.md`, con responsables, clasificación, frecuencia y retención.
- **Calidad:** completitud, unicidad, validez, consistencia y oportunidad, cada control con su umbral.
- **Seguridad:** secretos fuera de git, contraseñas, puertos solo locales, cada motor rechaza al usuario anónimo y búsqueda de datos personales en comentarios.
- **Control:** historial de ejecuciones desde el log, idempotencia, trazabilidad del warehouse hasta el archivo crudo (`id_lote`, MD5) y errores.

### Cómo leer los resultados de gobernanza

Cada control sale con un estado:

| Estado | Significa |
|---|---|
| `OK` | cumple su umbral |
| `ALERTA` | no cumple: es un hallazgo que hay que revisar |
| `INFO` | brecha conocida y aceptada para este MVP |

Resultado de la última ejecución:

| Pilar | Archivo | Resultado |
|---|---|---|
| Catálogo | `catalogo.json` | 5 conjuntos, 33 campos, 100 % documentados |
| Calidad | `calidad.json` | 49 controles (incluye la capa oro), 48 OK, puntaje 98 % |
| Seguridad | `seguridad.json` | 15 controles: 12 OK, 2 INFO, 1 ALERTA |
| Control | `control.json` | 8 ejecuciones sin errores, 12 de 12 controles OK |

Hallazgos reales, que se reportan y no se corrigen:

- **1.359 pedidos (1,37 %)** tienen la entrega al transportista anterior a la aprobación del pago. Es una incoherencia del dataset original y supera el umbral de 1 %.
- **2 comentarios de reseñas contienen un teléfono.** Falta enmascararlos en el buscador de comentarios de la presentación.
- **Brechas aceptadas (INFO):** una sola cuenta administradora y sin cifrado TLS. Ambas son necesarias antes de desplegar en una red.

### Seguridad endurecida: qué cambió y por qué

Antes, cualquier equipo de la misma red podía conectarse a MongoDB y Redis sin contraseña. Ahora:

- MongoDB, Redis e InfluxDB exigen contraseña o token.
- Los puertos se publican solo en `127.0.0.1`, es decir, únicamente desde el propio equipo.
- Redis guarda su contenido en disco y no pierde el clima al reiniciar.
- Las contraseñas viven en `.env`, que no se sube a git. Cada PC genera el suyo con `py scripts/crear_env.py`.

El uso diario no cambia. Las contraseñas solo se aplican cuando el volumen de Docker está vacío; por eso, si se cambian, hay que ejecutar `docker compose down -v`, volver a levantar y repetir el notebook 2_3.

## Instalar en otro PC (paso a paso)

El repositorio ya incluye `data/`, así que no hay que descargar nada más. Requisitos: Git, Python 3 (en Windows, `py`) y Docker Desktop.

1. **Clonar** el repositorio y abrir una terminal en su carpeta:
   ```powershell
   git clone <URL-del-repositorio>
   cd Taller-BigData-Tarea2
   ```
2. **Abrir Docker Desktop** y esperar a que diga "running".
3. **Crear las credenciales** (aleatorias, solo para este PC):
   ```powershell
   py scripts/crear_env.py
   ```
4. **Instalar las dependencias:**
   ```powershell
   py -m pip install -r requirements.txt
   ```
5. **Levantar los motores:**
   ```powershell
   docker compose up -d
   docker ps
   ```
   Deben verse `olist_mongodb`, `olist_redis` y `olist_influxdb` en estado `Up`.
6. **Ejecutar en este orden** (Run All en VS Code o con `nbconvert --execute --inplace`):
   1. `2_3_ingesta_almacenamiento.ipynb` (carga los 5 motores)
   2. `py scripts/construir_capa_oro.py` (capa oro: alertas y predicción)
   3. `5_gobernanza.ipynb` (verifica la gobernanza, incluida la capa oro)
7. **Abrir la presentación:**
   ```powershell
   py -m streamlit run app/presentacion.py
   ```
   Se abre en `http://localhost:8501`.

Para apagar: `Ctrl+C` en la terminal de Streamlit y `docker compose stop` (conserva los datos). Para volver a empezar: `docker compose down -v`, borrar `datalake/`, `warehouse.db` y `auditoria_ingesta.log`, y repetir desde el paso 5.

Si algo falla:

- **Docker apagado:** los notebooks registran el error en el log y la presentación usa los archivos de respaldo; abrir Docker Desktop y repetir el paso 5.
- **"authentication failed" o "NOAUTH":** el `.env` no coincide con los contenedores. Ejecutar `docker compose down -v` y `docker compose up -d` para que se creen con las credenciales actuales, y volver a ejecutar el notebook 2_3.
- **Puerto ocupado (27017, 6379, 8086 u 8501):** cerrar el programa que lo usa, o cambiar el puerto en `docker-compose.yml` y en el `.env`.
- **Falta una librería:** repetir el paso 4.

## Capa oro: alertas y predicción de atraso

Con el notebook de ingesta ya ejecutado, un solo comando construye la capa oro a partir de la capa plata:

```powershell
py scripts/construir_capa_oro.py
```

Escribe en `datalake/oro/`:

| Archivo | Contenido |
|---|---|
| `oro_pedido_integrado.parquet` | Un pedido por fila: fechas, días de atraso, plazo prometido, nota de la reseña, clima y dólar del día de compra (solo enero 2018, que es lo que cubren esas fuentes) y riesgo de atraso. |
| `oro_alertas.parquet` | Pedidos en curso con la fecha prometida vencida al corte (la última fecha del dataset), con su severidad. |
| `oro_modelo.json` | Métricas del modelo de riesgo de atraso. |

**Modelo:** `HistGradientBoostingClassifier` (scikit-learn) con cinco variables conocidas al comprar: plazo prometido, horas hasta aprobar el pago, día de la semana, hora y volumen de pedidos de la semana. Se entrena con el 75 % de los pedidos entregados y se evalúa con el 25 % restante.

Resultado: AUC 0,74. El 10 % de pedidos con mayor riesgo se atrasa 23 %, frente a 6,8 % en general (3,4 veces más). Hay 1.729 pedidos en curso con la fecha vencida.

**Limitación declarada:** se validó dentro del mismo periodo. Al separar por fechas el modelo no aprende, porque los atrasos se concentran en eventos puntuales (noviembre 2017, febrero y marzo 2018). Para producción falta validación temporal y variables de vendedor, transportista y distancia.

La slide 02 de Streamlit muestra estos resultados en la vista **Alertas y predicción**.

## Presentación: ecosistema y consumo de los datos

Tres slides interactivas en Streamlit que leen en vivo los 5 almacenamientos, la capa oro y los resultados de gobernanza.

- **01 · Ecosistema:** diagrama de arquitectura por capas (fuentes → ingesta → medallón → almacenamiento → consumo) con cifras en vivo, embudo de calidad (leídos → descartados → en destino) y el detalle de cada flujo: reglas, linaje y último registro de auditoría.
- **02 · Consumo:** mapa de consumo (motores → capa de servicio → canales → usuarios) con ocho canales en vivo, más seis vistas en vivo:
  - **Dashboard gerencial:** filtros, indicadores, tendencia mensual, plazos, nota según puntualidad y exportación a Excel (SQLite + MongoDB).
  - **Atención al cliente:** nota según atraso y buscador de comentarios (MongoDB).
  - **Pedido integrado (API):** un pedido con su recorrido, reseña, clima y dólar del día de compra, y la respuesta JSON que entregaría un servicio (SQLite + MongoDB + Redis + InfluxDB).
  - **Cobertura territorial:** mapa por estado (Data Lake).
  - **Contexto exógeno:** pedidos, clima y dólar de enero 2018 por día (Redis + InfluxDB).
  - **Alertas y predicción (capa oro):** pedidos en curso con la fecha prometida vencida y riesgo de atraso estimado por un modelo (Data Lake, `datalake/oro`).
  - Cierra con la hoja de materialización: hoy → capa oro → consumo publicado (próxima fase).
- **03 · Gobernanza:** lee los resultados de `5_gobernanza.ipynb` (`datalake/gobernanza/*.json`) con cuatro indicadores arriba y un selector de pilar. **Catálogo:** elegir un conjunto y ver su ficha y diccionario de campos (con filtro de campos sin documentar). **Calidad:** gráfico por dimensión y tabla de los 49 controles filtrable por dimensión y por estado. **Seguridad:** controles filtrables y búsqueda de datos personales. **Control:** elegir una ejecución para ver sus flujos, los controles y la trazabilidad de un lote hasta el archivo en bronce.

Requiere haber ejecutado antes el notebook de los Avances 2 y 3. Desde la raíz del repositorio:

```powershell
docker compose up -d
py -m streamlit run app/presentacion.py
```

Se abre en `http://localhost:8501`. Con `?slide=2` se abre directo en la segunda slide. Si Docker está apagado, la app sigue funcionando: usa los archivos de la capa plata e indica qué motores no están en línea.

### Notas

- Si se cambia el token de InfluxDB o las credenciales de MongoDB o Redis en `.env` después de haber levantado los contenedores por primera vez, hay que recrear los volúmenes: `docker compose down -v` y luego `docker compose up -d`. La configuración inicial (usuarios, token y `DOCKER_INFLUXDB_INIT_MODE=setup`) solo se aplica con el volumen vacío. Después hay que volver a ejecutar el notebook 2_3.
- Se puede ejecutar el notebook varias veces. La segunda vez, los flujos 3 (eventos) y 5 (incremental) informan que no hay datos nuevos, y los flujos 1, 2 y 4 quedan con los mismos conteos.
- Para empezar desde cero: `docker compose down -v`, borrar `datalake/`, `warehouse.db` y `auditoria_ingesta.log`, y volver a ejecutar.
