# Plan: ampliar clima y dólar a todo el periodo de los pedidos

**Estado:** propuesto, no ejecutado. Se aplica solo si el equipo lo aprueba.

## 1. Qué se cambia y por qué

Hoy el clima (Redis) y el dólar (InfluxDB) cubren solo **enero 2018**. Los pedidos van del **2016-09-04 al 2018-10-17**, así que solo 7.269 de 99.441 pedidos (7,3 %) tienen clima y 7.195 tienen dólar. Efectos de la limitación:

- La capa oro deja vacíos esas columnas en el 93 % de los pedidos.
- El modelo de riesgo de atraso no puede usar clima ni dólar.
- El pedido integrado y la vista de contexto exógeno solo funcionan para un mes.

La ventana de enero 2018 es un parámetro de la ingesta (`FECHA_INICIO` y `FECHA_FIN` en el notebook 2_3), no un límite técnico. Ampliarla es barato en datos:

| Dato | Hoy | Propuesto |
|---|---|---|
| Ventana | 2018-01-01 a 2018-01-31 | **2016-09-01 a 2018-10-31** (790 días) |
| Clima en Redis | 31 claves `clima:AAAA-MM-DD` | 790 claves |
| Dólar en InfluxDB | 22 cotizaciones | unas 540 (días hábiles; lo exacto lo da el Banco Central) |
| Cobertura de pedidos | 7,3 % | 100 % (clima de São Paulo) |

## 2. Qué NO cambia

- Las otras tres ingestas (pedidos, reseñas, geolocalización).
- Los esquemas: siguen siendo `clima:AAAA-MM-DD → {temp_max, precipitacion}` y el measurement `usd_brl`.
- La seguridad, la infraestructura y el pitch en su estructura.
- `1_mostrar_fuentes.ipynb` (solo demuestra las fuentes).

## 3. Riesgos y decisiones previas

| Riesgo | Detalle | Decisión |
|---|---|---|
| **Marca de agua de InfluxDB** | El flujo 5 solo carga fechas posteriores a la última cargada. Como ya hay datos hasta 2018-01-31, **no traería los meses anteriores**. | Borrar el measurement `usd_brl` (o recrear volúmenes con `docker compose down -v`) antes de la ingesta. Después se vuelve a probar la carga incremental ejecutando dos veces. |
| **Feriados** | La validación actual descuenta el 1 de enero. En 2 años hay unos 20 feriados brasileños. | Cambiar la regla a "al menos 95 % de los días hábiles lunes a viernes" y avisar en el log. |
| **Límites de la API de clima** | Open-Meteo gratuito tiene cupo diario de consultas. Una consulta para 790 días es pequeña. | Una sola petición para todo el rango. Si falla, dividir por años. |
| **Clima de una sola ciudad** | Es de São Paulo y se aplicaría a todo Brasil. | Declararlo como limitación. El clima por ciudad requiere el dataset de clientes de Olist (no está en el proyecto). Queda como fase aparte. |
| **El modelo puede no mejorar** | Un clima de una sola ciudad es una señal débil. | Probar y conservar solo si el AUC sube al menos 0,01 (hoy 0,739). Si no, se informa que se evaluó y se descartó. |
| **Cifras que cambian** | Varios documentos citan 31 claves y 22 cotizaciones. | Ver sección 6. |

## 4. Pasos, en orden

**Paso 0. Respaldo.** Hacer commit de lo actual antes de empezar, para poder volver atrás.

**Paso 1. Ingesta** (`2_3_ingesta_almacenamiento.ipynb`)
- Celda de configuración: `FECHA_INICIO = date(2016, 9, 1)` y `FECHA_FIN = date(2018, 10, 31)`; actualizar el comentario de la ventana.
- Flujo 4 (clima): la validación "31 días de enero" pasa a ser "todos los días del rango, sin nulos"; mensajes del log y de error con el rango real; celda de evidencia con `GET clima:2018-01-15` sigue válida.
- Flujo 5 (dólar): consultas Flux con rangos fijos (`2017-12-01` a `2018-02-02`) pasan a derivarse de `FECHA_INICIO` y `FECHA_FIN`; regla de días hábiles con tolerancia del 95 %; consulta de evidencia de enero.
- Antes de ejecutar: borrar el measurement `usd_brl` en InfluxDB.

**Paso 2. Capa oro** (`scripts/construir_capa_oro.py`)
- Eliminar la regla que deja vacíos clima y dólar fuera de enero 2018.
- Quedan como columnas completas (`temp_max`, `precipitacion`, `usd_brl`).
- Experimento del modelo: entrenar con y sin las tres variables, comparar el AUC y la mejora del 10 % superior. Conservar solo si mejora.
- Registrar en `oro_modelo.json` si se usaron o no.

**Paso 3. Streamlit** (`app/`)
- `datos.py`: la consulta Flux `FLUX_USD_BRL` deja de tener rango fijo; los docstrings de `clima()` y `divisas()` dejan de decir "enero 2018".
- `slide_consumo.py`, vista pedido integrado: quitar el filtro de enero y ofrecer un selector de mes (con la lista de candidatos por mes); texto "Pedido (enero 2018, con reseña)" pasa a ser el periodo elegido; quitar la nota del 1 de enero como feriado fijo.
- `slide_consumo.py`, vista contexto exógeno: reemplazar el "Día de enero 2018" por un selector de mes y un día dentro de ese mes (los cuatro gráficos siguen mostrando un mes legible) y un interruptor para ver toda la serie (790 puntos, que sigue siendo liviano).
- `slide_ecosistema.py`: textos de las reglas del flujo 4 y 5 ("31 días exactos de enero 2018", "22 en enero 2018") y el campo "Ventana exógena".
- Mapa de consumo y ficha: la consulta de ejemplo `clima:2018-01-15` se mantiene como ejemplo.

**Paso 4. Gobernanza** (`5_gobernanza.ipynb`)
- Config: `FECHA_FIN` y la fecha de inicio pasan a la nueva ventana.
- Calidad: "una clave por día" calcula los esperados desde el rango; los rangos Flux fijos de enero se reemplazan; los días hábiles esperados se calculan con tolerancia del 95 %; la marca de agua final debe ser `FECHA_FIN`.
- **Control nuevo en capa oro:** "pedidos con clima y dólar disponibles ≥ 95 %" (Completitud). Hoy fallaría (7 %); con la ampliación debería dar OK.
- Catálogo: las filas de Redis e InfluxDB cambian de cantidad; el diccionario escrito no cambia.

**Paso 5. Reejecutar en orden:** `docker compose up -d` → notebook 2_3 → `py scripts/construir_capa_oro.py` → notebook 5 → Streamlit. Ejecutar el notebook 2_3 una segunda vez para comprobar que los flujos 3, 4 (conteo igual) y 5 (sin datos nuevos) son idempotentes.

**Paso 6. Documentación** (ver sección 6 para la lista).

**Paso 7. Pitch y guiones.** Actualizar cifras y la tarjeta "Datos externos" de la financiación.

## 5. Impacto en cada parte del proyecto

| Parte | Impacto | Qué cambia |
|---|---|---|
| Ingesta flujos 4 y 5 | Alto | Ventana, validaciones y rangos. |
| Redis / InfluxDB | Medio | Más datos (790 claves y unas 540 cotizaciones). Siguen siendo livianos. |
| Capa plata | Medio | `clima_kv.json` y `divisas_usd_brl.parquet` crecen. |
| Capa oro | Alto | Clima y dólar completos; modelo posiblemente con más variables. |
| Modelo de riesgo | Medio | Puede cambiar AUC y mejora del 10 % superior; se informa el resultado real. |
| Alertas | Ninguno | Dependen solo de la fecha prometida. |
| Dashboard, atención, mapa | Ninguno | No usan clima ni dólar. |
| Pedido integrado | Alto (positivo) | Funciona para cualquier pedido, no solo los de enero. |
| Contexto exógeno | Alto | Pasa de un mes fijo a todo el periodo, con selector. |
| Gobernanza | Medio | Controles de ventana y control nuevo de cobertura. |
| Pitch y defensa | Bajo | Cifras de clima y dólar; la tarjeta de financiación. |

## 6. Cifras y documentos que hay que actualizar

| Dónde | Hoy | Después |
|---|---|---|
| `slide_ecosistema.py` reglas flujos 4 y 5 | 31 días de enero · 22 días hábiles | rango completo · días hábiles del rango |
| `CATALOGO.md` secciones de clima y divisas (registros, fuente, reglas) | 31 claves · 22 puntos · "enero 2018" | 790 claves · unas 540 cotizaciones · nuevo rango |
| `CATALOGO.md` "coherencia temporal" y "marca de agua" | límite fijo 2018-01-31 | límite fijo 2018-10-31 |
| `README.md` capa oro y contexto exógeno | "solo enero 2018" | "todo el periodo" |
| `guion_defensa_10min.md` | 31 claves · 22 cotizaciones · respuesta sobre enero 2018 | cifras nuevas; la pregunta sobre la ventana se responde como limitación resuelta |
| `guion_pitch_2min.md` / pitch HTML, slide 7 | "datos externos de todo el periodo y de más ciudades" | "más ciudades y más fuentes" (ya no "todo el periodo") |
| `auditoria_requisitos.md` | sin mención | quitar cualquier referencia a la limitación |
| `oro_modelo.json`, `calidad.json` | AUC 0,739 · 49 controles · 98 % | recalculados; actualizar las cifras que cite el pitch y el guion |

## 7. Verificación (criterio de éxito)

1. Redis tiene 790 claves; InfluxDB tiene cotizaciones desde 2016-09 hasta 2018-10.
2. El notebook 2_3 se ejecuta dos veces sin errores y con los mismos conteos.
3. En la capa oro, al menos el 95 % de los pedidos tiene clima y dólar.
4. El notebook 5 termina sin errores; los nuevos controles están en OK. Si la calidad baja de 98 %, se explica cuál control cambió.
5. Las dos slides de Streamlit se renderizan sin excepciones con Docker arriba y apagado.
6. Las cifras de pitch, guiones, README y auditoría coinciden con los JSON.

## 8. Esfuerzo estimado y orden de prioridad

Entre 2 y 3 horas de trabajo y unos 10 minutos de ingesta, repartidos así:

| Fase | Contenido | Prioridad |
|---|---|---|
| A | Pasos 0 a 2: ingesta y capa oro | Imprescindible |
| B | Paso 4: gobernanza | Imprescindible (si no, el notebook 5 marca errores) |
| C | Paso 3: Streamlit | Imprescindible para mostrarlo |
| D | Pasos 6 y 7: documentación, pitch y guiones | Imprescindible antes de grabar |
| E (opcional) | Clima por ciudad con el dataset de clientes de Olist | Fase aparte, no entra en este plan |

Si el tiempo apremia, el mínimo defendible es no hacer nada de esto y presentar la ventana de enero 2018 como piloto, con la respuesta ya incluida en el guion de la defensa.
