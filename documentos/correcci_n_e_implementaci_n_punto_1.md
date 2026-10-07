# Corrección de Infografía y Plan de Implementación (Punto 1)

**Objetivo:** Ajustar el diseño generado por IA para que cumpla estrictamente con la rúbrica ("mostrar 5 Fuentes de Datos distintas") y generar la evidencia de "implementación" para asegurar el 10% de la nota este jueves.

## 1. Correcciones de Texto para la Infografía (Canva)

El diseño actual muestra las *fases* del proyecto en las tarjetas centrales. Debemos cambiar esos textos para que cada tarjeta represente una **Fuente de Datos** distinta.

Edita las tarjetas con esta información:

*   **Tarjeta 1 (Arriba Izquierda):**
    *   **Título:** Pedidos y Envíos `[CSV]`
    *   **Texto:** Historial estructurado de compras y tiempos de entrega (Kaggle Olist).
*   **Tarjeta 2 (Arriba Derecha):**
    *   **Título:** Reseñas de Clientes `[Texto]`
    *   **Texto:** Comentarios libres y puntajes de satisfacción del comprador.
*   **Tarjeta 3 (Abajo Izquierda):**
    *   **Título:** Clima en Tiempo Real `[API/JSON]`
    *   **Texto:** Datos meteorológicos para evaluar causas de retrasos en las rutas.
*   **Tarjeta 4 (Abajo Centro):**
    *   **Título:** Coordenadas Espaciales `[GeoJSON]`
    *   **Texto:** Latitud y longitud de códigos postales para mapeo de envíos.
*   **Tarjeta 5 (Abajo Derecha):**
    *   **Título:** Calendario de Feriados `[XML/Tabular]`
    *   **Texto:** Fechas festivas oficiales que impactan la congestión logística.

*(Nota: El diagrama inferior de la línea de tiempo - Captura, Procesa, Analiza, Actúa - está perfecto y debe mantenerse, ya que muestra el flujo general).*

---

## 2. Evidencia de "Implementación" (El Entregable)

La rúbrica exige "Implementar y mostrar". Entregar solo la imagen no basta. Debemos demostrarle al profesor que ya tenemos los datos.

**Paso a paso para el equipo:**

1.  **Crear el Repositorio:** Abran un repositorio en GitHub llamado `Taller-BigData-Tarea2`.
2.  **Descargar los Datos:** Entren a Kaggle, busquen "Brazilian E-Commerce Public Dataset by Olist" y descarguen los archivos CSV en una carpeta llamada `data`.
3.  **Crear el Script de Evidencia:** Creen un archivo de Jupyter Notebook llamado `1_mostrar_fuentes.ipynb`.

Copia y pega el siguiente código en el notebook para demostrar que tienen acceso a las fuentes principales:

```python
import pandas as pd

# 1. Demostrar Fuente Estructurada (CSV)
print("--- FUENTE 1: PEDIDOS (CSV) ---")
df_pedidos = pd.read_csv("data/olist_orders_dataset.csv")
display(df_pedidos.head(3))

# 2. Demostrar Fuente de Texto No Estructurado (Reseñas)
print("--- FUENTE 2: RESEÑAS (TEXTO) ---")
df_reviews = pd.read_csv("data/olist_order_reviews_dataset.csv")
display(df_reviews[['review_score', 'review_comment_message']].head(3))

# 3. Demostrar Fuente Geoespacial (Coordenadas)
print("--- FUENTE 3: GEOLOCALIZACIÓN (ESPACIAL) ---")
df_geo = pd.read_csv("data/olist_geolocation_dataset.csv")
display(df_geo.head(3))

# Nota para el profesor:
# "Las fuentes 4 (API REST de Clima JSON) y 5 (Feriados XML) 
# serán consumidas dinámicamente mediante la librería 'requests' 
# en la etapa de Ingesta correspondiente al Punto 2."
```

**Qué entregar el Jueves:**
*   El PDF/PNG de la infografía corregida.
*   El enlace al repositorio de GitHub con el código anterior ejecutado (para que se vean las tablas).