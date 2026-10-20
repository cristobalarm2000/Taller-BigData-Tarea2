# Estrategia Técnica MVP: Ingesta, Procesamiento, Consumo y Defensa

**Proyecto:** Análisis de Eficiencia en Logística de Última Milla (Olist Dataset)
**Objetivo:** Cumplir los requisitos de las fases 2, 4, 5 y 6 de la Tarea 02 con métodos simples, directos y distintos entre sí, usando principalmente Python (Pandas).

---

## Fase 2: 5 Ingestas de Datos Distintas (Para el 15/10/26)
*Concepto: Una "ingesta distinta" no es solo traer datos de otro lugar, sino usar un **método o herramienta diferente** para extraerlos.*

1. **Extracción Automatizada vía API de Kaggle:**
   * **Método:** Usar la librería oficial `kaggle` en Python (`kaggle datasets download`).
   * **Qué extrae:** El dataset principal de órdenes y clientes (`olist_orders_dataset.csv`).
   * **Por qué es válido:** Demuestra automatización de descargas de repositorios oficiales.
2. **Petición HTTP a API REST (`requests`):**
   * **Método:** Usar la librería `requests.get()` en Python.
   * **Qué extrae:** Días feriados desde la API pública `Nager.Date` en formato JSON.
   * **Por qué es válido:** Demuestra el consumo dinámico de datos web en tiempo real.
3. **Web Scraping Simple (`pandas.read_html`):**
   * **Método:** Extraer una tabla directamente desde el HTML de una página web.
   * **Qué extrae:** Una tabla de Wikipedia con los códigos de los Estados de Brasil y sus nombres completos (para cruzar con el dataset de Olist).
   * **Por qué es válido:** Demuestra extracción de datos no preparados desde la web.
4. **Lectura de Archivo Local Estructurado (`pandas.read_csv`):**
   * **Método:** Ingesta tradicional desde el disco duro.
   * **Qué extrae:** El archivo de geolocalización o la traducción de categorías de productos.
   * **Por qué es válido:** Demuestra la ingesta básica (batch) de archivos planos.
5. **Parseo de Archivo JSON Local (`json.load`):**
   * **Método:** Leer y estructurar un archivo de texto anidado.
   * **Qué extrae:** Las reseñas de los clientes transformadas previamente a un archivo `.json`.
   * **Por qué es válido:** Demuestra manejo de ingesta de archivos semiestructurados.

---

## Fase 4: 5 Procesamientos de Datos Distintos (Para el 29/10/26)
*Concepto: Aplicar diferentes transformaciones a los datos crudos para generar valor. Todo esto se hace de forma muy sencilla con `pandas`.*

1. **Limpieza y Manejo de Nulos (Data Cleaning):**
   * **Acción:** Usar `df.dropna()` o `df.fillna()`. Algunos pedidos cancelados no tienen "fecha de entrega". Hay que filtrarlos para que no arruinen el cálculo de atrasos.
2. **Transformación de Tipos de Datos (Casting & Datetime):**
   * **Acción:** Usar `pd.to_datetime()`. Convertir las columnas de texto (ej. "2018-05-15 10:00:00") a formato de fecha y hora para poder realizar operaciones matemáticas con ellas.
3. **Ingeniería de Características (Feature Engineering / Cálculos):**
   * **Acción:** Crear una nueva columna `df['Dias_Atraso'] = df['Fecha_Entrega_Real'] - df['Fecha_Estimada']`. Esta es la métrica estrella del trabajo.
4. **Cruce de Tablas (Merges / Joins):**
   * **Acción:** Usar `pd.merge()`. Unir la tabla de "Órdenes" con la de "Reseñas" usando el `order_id` para ver si un pedido atrasado tiene mala calificación.
5. **Agregación y Agrupación (Group By):**
   * **Acción:** Usar `df.groupby('Categoria').mean()`. Calcular el promedio de estrellas o días de atraso por cada categoría de producto.

---

## Fase 5: 5 Consumos de Datos Distintos (Para el 05/11/26)
*Concepto: Cómo el usuario final visualiza o utiliza los datos que procesamos.*
*Herramienta recomendada: Power BI (es visual, fácil y no requiere programar gráficos) o un Notebook con Seaborn/Matplotlib.*

1. **Consumo de Indicadores (Tarjetas / KPIs):**
   * **Visualización:** Un número gigante indicando el "Porcentaje Total de Pedidos Atrasados" o el "Promedio de Estrellas del E-commerce".
2. **Consumo Temporal (Gráfico de Líneas - Series de Tiempo):**
   * **Visualización:** Evolución de la cantidad de atrasos mes a mes cruzada con los feriados.
3. **Consumo Categórico (Gráfico de Barras):**
   * **Visualización:** Top 5 categorías de productos con peores tiempos de entrega.
4. **Consumo Geoespacial (Mapa):**
   * **Visualización:** Un mapa de calor (Heatmap) en Power BI usando las latitudes y longitudes, marcando en rojo los estados o códigos postales con más demoras.
5. **Consumo Operativo (Exportación Analítica):**
   * **Visualización:** Un archivo Excel (`.xlsx`) automatizado que se genere al final del pipeline con la lista de "Los 100 peores pedidos de la semana" para que logística los revise. ¡Esto cuenta como un consumo de datos empresarial real!

---

## Fase 6: Defensa de la Tarea (Para el 12/11/26) - El 50% de la nota
*Estrategia para presentar:*

* **El "Storytelling":** No expongan el código línea por línea. Cuenten la historia de un paquete. "Primero, el usuario compra (ingesta), los datos se guardan esperando ser analizados (almacenamiento), cruzamos el viaje del paquete con factores externos como feriados (procesamiento), y le mostramos a gerencia dónde estamos fallando (consumo)".
* **Justificación del MVP:** Si el profesor pregunta por qué usaron SQLite y CSVs en vez de Hadoop o clústeres gigantes, respondan con visión de negocio: *"Aplicamos el principio de costo-eficiencia. Para el volumen actual del e-commerce (100k registros), montar una arquitectura compleja de Big Data sería un desperdicio de recursos. Diseñamos un pipeline escalable pero ajustado a la necesidad actual del negocio."* (Esto demuestra madurez de Ingeniería de Datos).