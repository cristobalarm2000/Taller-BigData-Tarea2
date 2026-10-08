# Guion: Presentación del notebook `1_mostrar_fuentes.ipynb`

**Duración estimada:** 3 a 4 minutos · **Idea central:** tenemos 5 fuentes de datos distintas, en 5 formatos distintos, y ya comprobamos que podemos leerlas.

---

## Apertura (20 s)

> "Nuestro proyecto analiza la eficiencia en logística de última milla: cómo los atrasos en los envíos afectan la calificación de los clientes. Para eso necesitamos datos de distintos orígenes. En este notebook mostramos que ya tenemos acceso a **5 fuentes, cada una con un formato diferente**."

*(Mostrar la tabla resumen del inicio del notebook.)*

---

## Fuente 1: Pedidos, formato CSV (30 s)

> "La primera es un **CSV**: el historial de pedidos de Olist, un e-commerce brasileño. Es un archivo plano y estructurado. Cada fila es un pedido, con fechas de compra, de envío y de entrega estimada y real. Con esas fechas podemos saber si un pedido llegó atrasado."

## Fuente 2: Reseñas, formato JSON (30 s)

> "La segunda es un **JSON** con las reseñas de los clientes. Es una fuente semiestructurada: cada reseña es un documento con su puntaje de 1 a 5 y un comentario en texto libre. Esto nos permitirá relacionar el atraso con la satisfacción."

## Fuente 3: Geolocalización, formato Parquet (30 s)

> "La tercera es un archivo **Parquet** con coordenadas: código postal, latitud y longitud. Parquet es un formato columnar, pensado para análisis de grandes volúmenes. Nos servirá para ubicar en un mapa dónde ocurren las entregas y los atrasos."

## Fuente 4: Clima, API REST (30 s)

> "La cuarta es una **API REST**, que entrega datos en tiempo real. Consultamos Open-Meteo y obtuvimos la temperatura actual de São Paulo. A diferencia de las anteriores, estos datos no están guardados en un archivo: se piden por internet cada vez."

## Fuente 5: Tasas de cambio, formato XML (30 s)

> "La quinta es un **XML** oficial del Banco Central Europeo, con tasas de cambio. Es un formato de etiquetas, distinto a los anteriores, y también se obtiene desde la web."

---

## Cierre (30 s)

> "En resumen, tenemos datos **estructurados** (CSV), **semiestructurados** (JSON, API y XML) y **columnares** (Parquet), provenientes de archivos locales y de la web. En la siguiente etapa, estas fuentes pasarán por herramientas de **ingesta**, para traerlas al sistema, y de **almacenamiento**, para guardarlas de forma ordenada y poder analizarlas."

---

## Consejos para la presentación

- Antes de exponer, ejecuta el notebook completo para que todas las tablas estén visibles. Las fuentes 4 y 5 necesitan internet.
- No leas el código línea por línea. Basta con mostrar la tabla o el resultado de cada fuente.
- Si te preguntan por qué algunas fuentes están en JSON o Parquet: se convirtieron desde CSV con `scripts/0_preparar_datos.py` para demostrar distintos formatos.
