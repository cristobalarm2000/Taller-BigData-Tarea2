# Plan de Proyecto Alternativo: Logística y Encomiendas (Enfoque MVP)

**Objetivo:** Cumplir estrictamente la rúbrica de la Tarea 2 apostando por la simplicidad, datos pre-limpios y conceptos fáciles de entender.

**El "Truco" para simplificar:** Usaremos el **"Brazilian E-Commerce Public Dataset by Olist"** disponible en Kaggle. Es un dataset famoso, súper documentado, que ya viene separado en varias tablas (pedidos, reseñas, productos, geolocalización), lo que nos permite simular distintas fuentes de origen casi sin esfuerzo.

## 1. Las 5 Fuentes de Datos (Fáciles y sin complicaciones)

Para cumplir con los 5 orígenes y formatos distintos, dividiremos el ecosistema de la siguiente manera:

1. **Órdenes y Tiempos de Entrega (Formato: CSV)**
   * **Fuente:** Archivo `olist_orders_dataset.csv` (Kaggle).
   * **Por qué es fácil:** Tiene fechas exactas (compra, despacho, entrega estimada, entrega real). Si la entrega real > estimada, hay retraso. Matemáticas de nivel básico.
2. **Feriados Públicos (Formato: API REST / JSON)**
   * **Fuente:** `Nager.Date API` (https://date.nager.at/Api).
   * **Por qué es fácil (¡Súper MVP!):** A diferencia del clima, esta API **no requiere API Key**, no tiene límites estrictos y es muy fácil de consultar con Python. Los feriados retrasan la logística. Cruzar un feriado con una fecha de entrega es un *join* directo por día, sin importar la hora.
3. **Reseñas de Clientes (Formato: JSON)**
   * **Fuente:** Archivo `olist_order_reviews_dataset.csv` convertido a JSON (lo puedes convertir con un script de 2 líneas en Python o buscar una versión ya en JSON en Kaggle).
   * **Por qué es fácil:** Tiene un puntaje del 1 al 5. Si el pedido se atrasó, el puntaje baja. No tienes ni que hacer análisis de texto complejo, solo promediar las estrellas numéricas.
4. **Zonas de Reparto (Formato: GeoJSON o CSV Espacial)**
   * **Fuente:** Archivo `olist_geolocation_dataset.csv` de Kaggle.
   * **Por qué es fácil:** Solo tiene Códigos Postales, Latitud y Longitud. Sirve perfecto para pintar un mapa rápido de dónde ocurren más entregas o atrasos.
5. **Categorías de Productos (Formato: Excel o XML)**
   * **Fuente:** El archivo de traducción de categorías de productos de Olist, que puedes guardar como `.xlsx` o `.xml`.
   * **Por qué es fácil:** Es una tabla pequeña que solo sirve para agrupar (ej. "Electrónica tiene más retrasos que Ropa"). Cumple el requisito de un 5to formato distinto sin agregar peso al procesamiento.

## 2. Por qué este enfoque salva el semestre (Simplificaciones)

* **Ingesta (Fase 2):** Bajar CSVs de Kaggle es directo. La API de Nager.Date es tan simple que la petición en Python toma 5 líneas de código y no pelearán con contraseñas o tokens.
* **Almacenamiento (Fase 3):** Los CSV y Excel van directo a SQLite (base de datos relacional que viene nativa en Python, sin instalar nada pesado). Los JSON de reseñas van a MongoDB local (muy fácil de levantar).
* **Procesamiento (Fase 4):** Sin zonas horarias. Solo usaremos Pandas para calcular: `Dias_de_Demora = Fecha_Entrega - Fecha_Prometida`. Si el resultado es positivo, hay atraso. Fin del problema.
* **Consumo (Fase 5):** Power BI o un simple dashboard en Streamlit con tres gráficos: 1) Mapa de entregas, 2) Tasa de atrasos por categoría, 3) Satisfacción (estrellas) vs Días de atraso.

## 3. Estructura de la Infografía para este Jueves

Para el entregable de esta semana, el diagrama es muy lineal:
* **Título:** Análisis de Eficiencia en Logística de Última Milla.
* **Idea Central:** "Cómo los atrasos en envíos y los días feriados afectan la calificación de 1 a 5 estrellas de los clientes".
* **Visual:** Dibuja las 5 fuentes (Pedidos CSV, Feriados API, Reseñas JSON, Coordenadas Geo, Productos XML) convergiendo en un embudo hacia la base de datos.