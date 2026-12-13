# Ecosistema Big Data: logística de última milla (Olist)

![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-app-FF4B4B?logo=streamlit&logoColor=white)

Proyecto universitario que construye un ecosistema de datos completo para analizar **por qué se atrasan las entregas** de un e-commerce. Cruza las transacciones de [Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) (Brasil, 2016-2018) con variables externas de clima y tipo de cambio.

Incluye 5 fuentes, 5 mecanismos de ingesta, 5 motores de almacenamiento, una capa oro con alertas y predicción, gobernanza verificada de forma automática y una aplicación de consumo en Streamlit.

## Arquitectura

```mermaid
flowchart LR
    subgraph F[Fuentes]
        F1[Pedidos<br/>CSV]
        F2[Reseñas<br/>JSON]
        F3[Geolocalización<br/>Parquet]
        F4[Clima<br/>API REST]
        F5[Dólar<br/>XML]
    end
    subgraph A[Almacenamiento]
        A1[(SQLite<br/>warehouse)]
        A2[(MongoDB<br/>documentos)]
        A3[(Data Lake<br/>Parquet)]
        A4[(Redis<br/>clave-valor)]
        A5[(InfluxDB<br/>series de tiempo)]
    end
    F1 -->|por lotes| A1
    F2 -->|micro-lotes| A2
    F3 -->|por eventos| A3
    F4 -->|API| A4
    F5 -->|incremental| A5
    A --> O[Capa oro<br/>alertas y riesgo]
    A --> S[Streamlit]
    O --> S
    A --> G[Gobernanza]
    G --> S
```

| # | Fuente | Formato | Ingesta | Almacenamiento |
|---|---|---|---|---|
| 1 | Pedidos (Olist) | CSV | Por lotes | SQLite (Data Warehouse) |
| 2 | Reseñas de clientes (Olist) | JSON | Micro-lotes (streaming simulado) | MongoDB (documental) |
| 3 | Geolocalización (Olist) | Parquet | Basada en eventos | Data Lake local |
| 4 | Clima de São Paulo ([Open-Meteo](https://open-meteo.com/)) | API REST | Bajo demanda | Redis (clave-valor) |
| 5 | Dólar USD/BRL (Banco Central de Brasil, PTAX) | XML | Incremental | InfluxDB (series de tiempo) |

El data lake sigue un esquema por capas: *landing → bronce → plata → oro*, con identificador de lote y huella MD5 para rastrear cada dato hasta su archivo de origen.

## Inicio rápido

**Requisitos:** Git, Python 3.12 o superior, Docker Desktop abierto y conexión a internet. Los datos de Olist ya vienen en `data/`; el clima y el dólar se descargan al ejecutar.

Probado en Windows 11. Los comandos usan `py`; en Linux o macOS (no probado) reemplazar por `python3` y activar el entorno con `source .venv/bin/activate`.

```bash
# 1. Clonar
git clone https://github.com/cristobalarm2000/Taller-BigData-Tarea2.git
cd Taller-BigData-Tarea2

# 2. Crear un entorno virtual e instalar dependencias (tarda unos minutos)
py -m venv .venv
.venv\Scripts\activate
py -m pip install -r requirements.txt

# 3. Crear credenciales aleatorias (.env)
py scripts/crear_env.py

# 4. Levantar MongoDB, Redis e InfluxDB
docker compose up -d

# 5. Ingesta y almacenamiento (ejecutar este comando DOS veces:
#    la segunda demuestra que repetir la carga no duplica datos)
py -m jupyter nbconvert --to notebook --execute --inplace 2_3_ingesta_almacenamiento.ipynb

# 6. Capa oro (alertas y predicción)
py scripts/construir_capa_oro.py

# 7. Gobernanza
py -m jupyter nbconvert --to notebook --execute --inplace 5_gobernanza.ipynb

# 8. Aplicación
py -m streamlit run app/presentacion.py
```

La aplicación queda en <http://localhost:8501>, visible solo desde el propio equipo.

- Si se vuelve a ejecutar el paso 5, hay que repetir el 6 y el 7; si no, los controles de calidad avisan que la capa oro quedó desactualizada.
- Los avisos de `nbconvert` sobre *Proactor event loop* y *TCP without encryption* son normales en Windows.

 Los notebooks también se pueden ejecutar con *Run All* en VS Code o Jupyter, siempre desde la carpeta raíz.

Los notebooks están guardados con sus salidas, así que se pueden revisar en GitHub sin ejecutar nada:

| Notebook | Contenido |
|---|---|
| [1_mostrar_fuentes.ipynb](1_mostrar_fuentes.ipynb) | Las 5 fuentes de datos en su formato original |
| [2_3_ingesta_almacenamiento.ipynb](2_3_ingesta_almacenamiento.ipynb) | Las 5 ingestas y los 5 almacenamientos, con validaciones y log de auditoría |
| [5_gobernanza.ipynb](5_gobernanza.ipynb) | Catálogo, calidad, seguridad y control medidos sobre los datos reales |

## La aplicación

Tres vistas interactivas que leen los 5 motores, la capa oro y los resultados de gobernanza.

| Vista | Qué muestra |
|---|---|
| **01 · Ecosistema** | Arquitectura por capas con cifras en vivo, embudo de calidad y detalle de cada flujo |
| **02 · Consumo** | Dashboard gerencial con exportación a Excel, atención al cliente, pedido integrado (respuesta tipo API), mapa de cobertura, contexto de clima y dólar, y alertas y predicción |
| **03 · Gobernanza** | Indicadores por pilar, ficha de cada conjunto de datos, controles filtrables y trazabilidad de un lote |

Si Docker está apagado, la aplicación usa los archivos de la capa plata e indica qué motores no están en línea. Con `?slide=2` en la URL se abre directo en la segunda vista.

## Resultados

### Alertas y predicción de atraso

- **1.729 pedidos** en curso con la fecha prometida vencida (al corte, la última fecha del dataset).
- Un modelo `HistGradientBoostingClassifier` estima el riesgo de atraso con datos conocidos al comprar (plazo prometido, horas hasta aprobar el pago, día, hora y volumen semanal). **AUC 0,74**.
- El 10 % de pedidos con mayor riesgo se atrasa un **23 %**, frente a un 6,8 % en general (3,4 veces más).

### Gobernanza

| Pilar | Resultado |
|---|---|
| Catálogo | 5 conjuntos y 33 campos, 100 % documentados ([ver catálogo](documentos/CATALOGO.md)) |
| Calidad | 49 controles en 5 dimensiones, 48 correctos (98 %) |
| Seguridad | 15 controles: 12 correctos, 2 brechas aceptadas y 1 alerta |
| Control | 12 de 12 controles correctos (historial, idempotencia y trazabilidad) |

Medidas de seguridad: los tres motores exigen contraseña o token, los puertos solo escuchan en `127.0.0.1` y las credenciales viven en un `.env` que no se sube al repositorio.

## Limitaciones conocidas

- **Modelo:** se validó dentro del mismo periodo. Al separar por fechas no aprende, porque los atrasos se concentran en eventos puntuales. Faltan validación temporal y variables de vendedor, transportista y distancia.
- **Variables externas:** clima y dólar cubren solo enero de 2018, y el clima es de São Paulo.
- **Calidad del dato:** 1,37 % de los pedidos registra la entrega al transportista antes de la aprobación del pago. Viene del dataset original y se reporta sin corregir.
- **Datos personales:** 2 comentarios de reseñas contienen un teléfono y el buscador todavía no los enmascara.
- **Seguridad:** hay una sola cuenta administradora y no se usa TLS. El proyecto está pensado para ejecutarse en un equipo local, no en una red.
- **Operación:** las ingestas se ejecutan a mano; no hay un planificador.

## Estructura del repositorio

```
├── 1_mostrar_fuentes.ipynb          5 fuentes de datos
├── 2_3_ingesta_almacenamiento.ipynb 5 ingestas y 5 almacenamientos
├── 5_gobernanza.ipynb               Gobernanza
├── app/                             Aplicación Streamlit
├── data/                            Fuentes originales
├── scripts/
│   ├── 0_preparar_datos.py          Regenera el JSON y el Parquet de data/ (opcional)
│   ├── construir_capa_oro.py        Pedido integrado, alertas y modelo de riesgo
│   └── crear_env.py                 Crea el .env con credenciales aleatorias
├── documentos/
│   ├── CATALOGO.md                  Catálogo de datos y gobernanza
│   ├── infografia_fuentes.pdf       Infografía de las 5 fuentes
│   └── presentaciones/              Pitch (2 min) y defensa (10 min) en HTML
├── docker-compose.yml               MongoDB, Redis e InfluxDB
├── requirements.txt
└── .env.example                     Plantilla de credenciales
```

Las presentaciones HTML se ven descargándolas y abriéndolas en el navegador (tecla `F` para pantalla completa en el pitch).

Al ejecutar el proyecto se generan `datalake/`, `warehouse.db`, `auditoria_ingesta.log` y `.env`, que no se versionan.

## Solución de problemas

| Problema | Solución |
|---|---|
| `authentication failed` o `NOAUTH` | El `.env` no coincide con los contenedores: `docker compose down -v`, `docker compose up -d` y repetir el paso 5 |
| Puerto ocupado (27017, 6379, 8086 u 8501) | Cerrar el programa que lo usa, o cambiar el puerto en `docker-compose.yml` y en `.env` |
| `container name "/olist_..." is already in use` | Hay contenedores de otra copia del proyecto: detenerlos y eliminarlos con `docker rm -f olist_mongodb olist_redis olist_influxdb` (los volúmenes de datos se conservan) |
| PowerShell no permite activar `.venv` | Ejecutar antes `Set-ExecutionPolicy -Scope Process RemoteSigned` |
| Motores sin conexión | Abrir Docker Desktop y ejecutar `docker compose up -d` |
| Empezar de cero | `docker compose down -v`, borrar `datalake/`, `warehouse.db` y `auditoria_ingesta.log`, y repetir desde el paso 4 |

Para apagar: `Ctrl+C` en la terminal de Streamlit y `docker compose stop` (conserva los datos).

## Datos y créditos

- [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), publicado en Kaggle bajo licencia [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
- Clima: [Open-Meteo](https://open-meteo.com/).
- Tipo de cambio: [Banco Central do Brasil, PTAX](https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/aplicacao).

## Autores

- Cristóbal Rojas ([@cristobalarm2000](https://github.com/cristobalarm2000))
- Nicholas Espinoza
