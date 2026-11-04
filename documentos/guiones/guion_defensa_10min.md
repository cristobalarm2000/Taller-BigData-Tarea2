# Guion de exposición y defensa (máximo 10 minutos, dos voces)

**Qué pide el enunciado:** mostrar presencialmente todo lo implementado en un máximo de 10 minutos.
**Apoyo:** la presentación de Streamlit (`py -m streamlit run app/presentacion.py`) y los notebooks `2_3_ingesta_almacenamiento.ipynb` y `5_gobernanza.ipynb`.
**Voces:** **Nicholas** (ingesta y almacenamiento) y **Cristóbal** (consumo y gobernanza); pueden intercambiarlos. Las acotaciones entre corchetes no se leen.

## Preparación (hacer antes de entrar, 10 minutos antes)

1. Abrir Docker Desktop y ejecutar `docker compose up -d`; comprobar con `docker ps` que están los 3 contenedores.
2. Haber ejecutado, en este orden: `2_3_ingesta_almacenamiento.ipynb`, `py scripts/construir_capa_oro.py` y `5_gobernanza.ipynb`. El notebook 5 mide también la capa oro; si se ejecuta antes, la marcará como inexistente. La presentación, los JSON de gobernanza y la vista de alertas y predicción dependen de eso.
3. Dejar abierto: Streamlit en `http://localhost:8501`, el notebook 5 con sus resultados visibles y la terminal en la carpeta del proyecto.
4. Plan B si Docker falla: Streamlit sigue funcionando con la capa plata y avisa qué motores no están en línea; los notebooks ya ejecutados muestran las salidas guardadas.

## Cronograma

| Tiempo | Tema | Quién | Qué se muestra |
|---|---|---|---|
| 0:00 a 1:00 | Historia y problema | Nicholas | Slide del pitch o Streamlit slide 01 |
| 1:00 a 2:30 | Las 5 fuentes e ingestas | Nicholas | Notebook 2_3, tabla de flujos |
| 2:30 a 4:00 | Medallón y 5 almacenamientos | Nicholas | Streamlit slide 01, diagrama |
| 4:00 a 6:30 | Consumo en vivo | Cristóbal | Streamlit slide 02 |
| 6:30 a 9:00 | Gobernanza | Cristóbal | Streamlit slide 03 (y notebook 5 si preguntan) |
| 9:00 a 10:00 | Límites, próximos pasos y cierre | Ambos | Slide de financiación |

---

## 0:00 a 1:00 · La historia (Nicholas)

**Nicholas:** Vamos a contarles la historia de un paquete. Alguien compra, y promete una fecha. Si llega tarde, la nota del cliente baja de 4,3 a 2,3, y eso pasa en casi el 7 % de los más de 99 mil pedidos que analizamos. Nuestro proyecto es el camino de los datos que permite verlo a tiempo: entran, se guardan, se ordenan, se consumen y se gobiernan.

## 1:00 a 2:30 · Cinco fuentes, cinco formas de ingerir (Nicholas)

[Mostrar la tabla de flujos del notebook 2_3 o la slide 01 de Streamlit, bloque de flujos.]

**Nicholas:** Cada fuente tiene un formato original distinto y cada una entra con una modalidad distinta, porque no es lo mismo un archivo que una API.

- **Pedidos (CSV)**: ingesta por lotes, 99.441 pedidos al warehouse SQL. Cada lote queda marcado con `id_lote` y fecha de carga, que coincide con el nombre del archivo en bronce.
- **Reseñas (JSON)**: micro-lotes hacia MongoDB, 40.950 documentos.
- **Geolocalización (Parquet)**: ingesta por eventos hacia el data lake. Un manifiesto con MD5 detecta archivos nuevos y evita cargar dos veces el mismo.
- **Clima (API REST)**: consulta a una API hacia Redis, 31 claves, una por día.
- **Dólar (XML)**: ingesta incremental con marca de agua hacia InfluxDB, 22 cotizaciones; solo trae lo nuevo.

**Nicholas:** Lo importante: en cada ingesta hay conexión, extracción, validación, control y transferencia. Lo que se descarta queda registrado con su motivo.

## 2:30 a 4:00 · Medallón y almacenamiento (Nicholas)

[Slide 01 de Streamlit, diagrama de capas con cifras en vivo.]

**Nicholas:** Los datos pasan por landing, bronce y plata. En bronce se conserva el original, sin tocar; en plata queda limpio y tipado. Esa separación es lo que nos da trazabilidad: desde un pedido en el warehouse podemos volver al archivo exacto del que salió.

**Nicholas:** Y elegimos un motor por tipo de dato: SQL para consultas analíticas, MongoDB para documentos de texto, Parquet para volumen columnar, Redis para consultas rápidas por clave, e InfluxDB para series de tiempo. No usamos cinco motores por lujo; cada uno responde a una pregunta distinta.

**Nicholas:** [Ver el embudo] Leídos, descartados y en destino: cada cifra cuadra con el log.

## 4:00 a 6:30 · Consumo en vivo (Cristóbal)

[Streamlit, slide 02.]

**Cristóbal:** Ahora lo que ve quien usa los datos. Primero el dashboard gerencial: filtro por periodo, y se ve la puntualidad, el plazo promedio y cómo cae la nota según el atraso. Se exporta a Excel con un clic.

**Cristóbal:** [Ir a Atención al cliente] Aquí buscamos comentarios en MongoDB, para entender qué dicen los clientes cuando el pedido se atrasa.

**Cristóbal:** [Ir a Pedido integrado] Este es mi favorito: un solo pedido cruza cuatro motores. Sale su recorrido del warehouse, la reseña de Mongo, el clima del día de la compra desde Redis y el dólar de ese día desde Influx. Es lo que devolvería una API a otro sistema.

**Cristóbal:** [Ir a Alertas y predicción] Y esto sale de la capa oro. A la izquierda, las alertas: pedidos en curso cuya fecha prometida ya venció, 1.729, que logística debería llamar primero. A la derecha, la predicción: un modelo estima el riesgo de atraso de cada pedido. Dividimos los pedidos en diez grupos por riesgo y el grupo más riesgoso se atrasa 23 %, frente a 6,8 % en general: tres veces más que el promedio, con un AUC de 0,74.

**Cristóbal:** También hay un mapa por estado y la vista de contexto exógeno.

## 6:30 a 9:00 · Gobernanza (Cristóbal)

[Streamlit, slide 03: recorrer los cuatro pilares con el selector. Plan B: el notebook 5 con sus resultados.]

**Cristóbal:** La gobernanza no es un documento, es algo que se ejecuta y se mide. Tiene cuatro pilares.

1. **Catálogo** (30 s): inventariamos los cinco motores y los comparamos con el diccionario escrito. 33 campos, 100 % documentados. Si alguien agrega un campo sin documentarlo, el control lo detecta. Cada conjunto tiene responsable, clasificación, frecuencia y retención.
2. **Calidad** (45 s): 49 controles en cinco dimensiones (completitud, unicidad, validez, consistencia y oportunidad), cada uno con su umbral, e incluyen la capa oro. 48 aprobados, 98 %. Y el que falla es un hallazgo real: 1.359 pedidos, el 1,37 %, tienen el despacho anterior a la aprobación del pago. Es una incoherencia del dataset original y la mostramos, no la escondimos.
3. **Seguridad** (45 s): MongoDB, Redis e InfluxDB exigen credenciales y escuchan solo en la máquina local. Las contraseñas están en un archivo que no se sube a git. Y lo comprobamos: [mostrar el control] intentar entrar sin contraseña es rechazado. Además buscamos datos personales en los comentarios y encontramos dos teléfonos, que es la alerta abierta.
4. **Control** (30 s): el log se convierte en historial de ejecuciones, 8 corridas sin errores, con idempotencia verificada: correr dos veces deja los mismos conteos. Y la trazabilidad de punta a punta, del `id_lote` al archivo crudo.

**Cristóbal:** Si queremos instalar esto en otro computador: se clona el repositorio, se crea el `.env` con un script, se levanta Docker y se ejecutan los notebooks. Está paso a paso en el README.

## 9:00 a 10:00 · Límites y cierre (ambos)

**Nicholas:** Seamos honestos con lo que falta. La capa oro es un primer paso: el modelo se validó dentro del mismo periodo y solo usa variables del pedido; falta validación temporal y datos de vendedor, transportista y distancia. Hay una sola cuenta administradora y no hay cifrado TLS, algo imprescindible antes de desplegar en red. Y los teléfonos de los comentarios habría que enmascararlos.

**Cristóbal:** Todo eso es la hoja de ruta, y es lo que financiaríamos: nube, mejorar el modelo de riesgo, enviar las alertas automáticamente, seguridad por roles y un piloto con un cliente real.

**Nicholas:** Gracias. Quedamos atentos a sus preguntas.

---

## Preguntas probables y respuestas

**¿Por qué cinco motores si son 100 mil registros? ¿No es exagerado?**
Para el volumen actual no hace falta, y lo sabemos. Lo hicimos porque el proyecto pide mostrar el ecosistema y porque cada motor responde a un patrón de acceso distinto. Los datos están en capas y con contratos claros, así que la arquitectura escala cuando el volumen lo requiera: el diseño es lo que se mantiene, no el tamaño.

**¿Qué es lo "Big Data" de esto?**
La variedad (cinco formatos y paradigmas: relacional, documentos, columnar, clave-valor, series de tiempo), la velocidad con modalidades por eventos e incrementales, y la veracidad con la gobernanza. El volumen es el eje que escalaría en la nube.

**¿Cómo saben que los datos son confiables?**
Porque se miden: 49 controles con umbral y un historial de ejecuciones. Y porque podemos rastrear cualquier pedido hasta su archivo crudo con `id_lote` y MD5.

**¿Por qué no corrigieron los 1.359 pedidos con fechas incoherentes?**
Porque son un hallazgo sobre el dato original, y corregirlo sin conocer el origen sería inventar información. Lo dejamos reportado con su porcentaje. La decisión de excluirlos o corregirlos le toca al dueño del dato.

**¿Qué pasa con la privacidad?**
Los datos de Olist están anonimizados, pero los comentarios pueden traer datos personales: detectamos dos teléfonos. El siguiente paso es enmascararlos en el buscador de comentarios.

**¿Qué falta del procesamiento?**
Hay limpieza y tipado en la capa plata, y una capa oro construida con un script (`scripts/construir_capa_oro.py`): une pedidos, reseñas, clima y dólar, genera las alertas y calcula el riesgo de atraso. Falta publicarla como servicio y reentrenar el modelo con más variables.

**¿Por qué el clima y el dólar son solo de enero 2018?**
Fue una ventana de prueba para demostrar el patrón de ingesta (API REST hacia Redis y carga incremental hacia InfluxDB); es un parámetro, no un límite técnico. Por eso el modelo de riesgo no los usa todavía y solo el 7 % de los pedidos tiene clima y dólar. Ampliar el periodo está planificado y es barato (unos cientos de filas). Además, el clima es solo de São Paulo; por ciudad hace falta el dataset de clientes.

**¿Funciona en otro computador?**
Sí. Con Git, Python y Docker: `py scripts/crear_env.py`, `docker compose up -d`, ejecutar el notebook 2_3, `py scripts/construir_capa_oro.py` y el notebook 5, y abrir Streamlit. El detalle está en el README.

**¿Qué pasa si el Docker se cae durante la demo?**
La presentación sigue funcionando con los archivos de la capa plata e indica qué motores están fuera de línea.

## Reparto de tiempos si se acorta o se alarga

- Si van atrasados: salten el mapa y el contexto exógeno de la slide 02, y resuman medallón en una frase.
- Si sobra tiempo: demuestren el rechazo sin contraseña en vivo, o busquen un pedido por `id_lote` en `datalake/bronce/`.
