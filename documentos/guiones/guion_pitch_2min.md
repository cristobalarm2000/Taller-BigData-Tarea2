# Guion del pitch (máximo 2 minutos, dos voces)

**Presentación:** `documentos/pitch/pitch_2min.html`. Se abre con doble clic en el navegador.
- Avanzar: flecha derecha, espacio o clic. Retroceder: flecha izquierda o clic en el cuarto izquierdo de la pantalla.
- **F** activa la pantalla completa; úsenla para grabar.
- La barra inferior muestra los nombres del equipo en todas las slides. Aun así, el enunciado pide que **ustedes aparezcan en cámara todo el tiempo**: graben con los dos visibles (por ejemplo, la presentación compartida y sus cámaras encendidas).

**Voces:** **Nicholas** y **Cristóbal**. Pueden intercambiar los turnos; el reparto es una sugerencia.
**Largo:** unas 270 palabras habladas. A un ritmo cómodo (unas 135 palabras por minuto) dura 2:00. Ensayen con cronómetro: si pasan de 2:00, recorten la slide 4.
**Entrega:** video mp4 a rodrigo.pinochet@usm.cl.
**Contacto en la slide 8:** crojasmi@usm.cl y nespinozag@usm.cl.

Las acotaciones entre corchetes no se leen.

---

## Slide 1 · Portada · 0:00 a 0:13

**Nicholas:** [mirando a cámara, con energía] ¡Hola! Soy Nicholas Espinoza.

**Cristóbal:** Y yo, Cristóbal Rojas. Les hablamos de ese pedido que prometieron para el martes y llegó el viernes.

**Nicholas:** [señalando el mapa] Cada punto de este mapa es una coordenada real de Brasil.

## Slide 2 · Problema · 0:13 a 0:33

**Cristóbal:** Casi el 7 % de las entregas llega tarde, y se paga: la nota del cliente baja de 4,3 a 2,3.

**Nicholas:** La información para anticiparlo existe: pedidos, reseñas, clima, dólar. Pero vive aislada, y la logística se entera cuando el cliente ya se quejó.

## Slide 3 · Objetivo · 0:33 a 0:44

**Nicholas:** Nuestro objetivo: ver el atraso antes de que sea una mala reseña, integrando cinco fuentes, con calidad medida y datos auditables.

## Slide 4 · Mercado · 0:44 a 0:55

**Cristóbal:** El e-commerce brasileño facturó más de 204 mil millones de reales en 2024, un 10,5 % más. Lo necesita cualquier tienda que prometa una fecha de entrega.

## Slide 5 · Aportes de valor · 0:55 a 1:12

**Cristóbal:** A gerencia le damos un panel de puntualidad; a atención al cliente, la historia de cada pedido; y a logística, alertas y un modelo de riesgo: el 10 % más riesgoso se atrasa tres veces más que el promedio.

## Slide 6 · Ecosistema Big Data · 1:12 a 1:35

**Nicholas:** Cinco fuentes entran por cinco modalidades, pasan por bronce, plata y oro, y se guardan en cinco motores distintos.

**Cristóbal:** Y sobre todo corre la gobernanza: catálogo completo, calidad del 98 %, acceso con credenciales y trazabilidad hasta el archivo original.

## Slide 7 · Financiación · 1:35 a 1:51

**Nicholas:** Somos dos y partimos pequeño: buscamos 9 mil dólares de capital semilla para seis meses, sobre todo para dedicarnos al proyecto, más nube, datos y un piloto con un cliente real, para medir cuántos reclamos se evitan.

## Slide 8 · Cierre · 1:51 a 2:00

**Cristóbal:** Gracias. Convertimos datos dispersos en entregas más puntuales.

**Nicholas:** Escríbannos a crojasmi@usm.cl o nespinozag@usm.cl.

---

## Consejos de grabación

- Mirar a la cámara en las frases con cifras (7 %, 4,3 a 2,3, 204 mil millones, tres veces más, 98 %).
- Pausa corta después de "llegó el viernes": es el gancho.
- Pasar de una voz a otra sin silencio, para no perder segundos.
- Al decir "cada punto de este mapa", dejar que el mapa termine de dibujarse (tarda unos 2,5 segundos).
- Si pasan de 2:00: quiten la slide 4 y digan "más de 200 mil millones de reales" dentro de la slide 2.

## De dónde salen los números

- 6,8 % de atrasos y notas 4,29 / 2,27: calculados sobre los datos del proyecto (pedidos entregados y reseñas). Es la misma definición de atraso que usa el dashboard de Streamlit (entrega real posterior a la fecha prometida).
- Tres veces más (en rigor 3,4): el 10 % de pedidos con mayor riesgo según el modelo se atrasa 23 %, frente a 6,8 % en general. Sale de `datalake/oro/oro_modelo.json`.
- 98 % de calidad: `datalake/gobernanza/calidad.json` (48 de 49 controles en OK).
- 204 mil millones de reales y 10,5 %: balance 2024 de ABComm, publicado por Mercado & Consumo (enero 2025).
- Mapa: es una muestra de 24.000 de las 1.000.163 coordenadas del dataset de geolocalización de Olist (cada coordenada corresponde a un prefijo de código postal, no a una entrega concreta).
- Financiación: **estimación para el pitch**, no una cotización. Un ingeniero/a de datos de nivel medio en Latinoamérica cuesta US$ 45.000 a 62.000 al año, por eso pedimos solo un apoyo parcial (US$ 450 al mes por persona). La nube (unos US$ 150 al mes) y los datos externos son costos pequeños de un servicio gestionado. Si les preguntan por qué tan poco: es un capital semilla para validar con un cliente, no para construir una empresa.
