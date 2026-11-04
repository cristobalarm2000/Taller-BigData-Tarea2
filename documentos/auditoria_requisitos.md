# Auditoría del proyecto contra los requisitos

Criterio: basta con que exista algo de cada punto y que se entienda su estructura. Estado: **Cumple**, **Parcial** (existe, con una brecha conocida) o **Falta**.

| Requisito | Estado | Evidencia en el proyecto | Brecha |
|---|---|---|---|
| **Fuentes en su formato original** | Cumple | 5 fuentes: CSV (pedidos), JSON (reseñas), Parquet (geolocalización), API REST (clima), XML (dólar). `1_mostrar_fuentes.ipynb`, `data/` | Ninguna |
| **Ingesta: conexión** | Cumple | Conexiones a SQLite, MongoDB, Redis, InfluxDB, API de clima y feed XML en `2_3_ingesta_almacenamiento.ipynb` | Ninguna |
| **Ingesta: extracción, validación, control y transferencia** | Cumple | Cada uno de los 5 flujos extrae, valida con reglas, registra descartes en el log y transfiere al destino | Ninguna |
| **Almacenamiento** | Cumple | 5 almacenamientos distintos: warehouse SQLite, MongoDB, data lake Parquet, Redis, InfluxDB | Ninguna |
| **Procesamiento: limpieza** | Cumple | Nulos, tipos y duplicados en la capa plata | Ninguna |
| **Procesamiento: enriquecimiento** | Cumple | Vista de pedido integrado: pedido + reseña + clima + dólar del día | Se hace al consumir, no como etapa propia |
| **Procesamiento: agregación y análisis** | Cumple | Indicadores y tendencia en Streamlit; `scripts/construir_capa_oro.py` deja tablas persistidas y un modelo de riesgo de atraso (AUC 0,74) | El modelo se validó dentro del mismo periodo |
| **Trazabilidad y calidad: bronce, plata, oro** | Cumple | Landing, bronce y plata con `id_lote`, MD5 y manifiesto; capa oro en `datalake/oro` (pedido integrado, alertas y métricas del modelo) | La capa oro no pasa aún por los controles de calidad del notebook 5 |
| **Modalidad operativa** | Cumple | 5 modalidades: lotes, micro-lotes, eventos, API REST e incremental | Son ejecuciones bajo demanda, sin planificador automático |
| **Ecosistema de almacenamiento** | Cumple | Motores distintos por tipo de dato, con Docker Compose | Ninguna |
| **Gobernanza: catálogo** | Cumple | `CATALOGO.md` y `catalogo.json`: 33 campos, 100 % documentados, con responsable, clasificación, frecuencia y retención | Ninguna |
| **Gobernanza: calidad** | Cumple | `calidad.json`: 49 controles en 5 dimensiones (incluye la capa oro), 48 OK (98 %) | 1 alerta real: 1,37 % de pedidos con despacho anterior a la aprobación |
| **Gobernanza: seguridad** | Parcial | `seguridad.json`: 15 controles, 12 OK. Credenciales, puertos locales, rechazo anónimo | 1 alerta (teléfonos en comentarios). Sin cuentas por rol ni TLS |
| **Gobernanza: control** | Cumple | `control.json`: 8 ejecuciones, idempotencia, trazabilidad al archivo crudo | Ninguna |

## Conclusión

Hay evidencia en todos los puntos. Las brechas son tres y están identificadas:

1. **Capa oro:** ya existe, pero falta medirla con la gobernanza y publicarla como servicio. Se reentrenará el modelo con vendedor, transportista y distancia como parte de la financiación.
2. **Seguridad avanzada:** cuentas por rol y cifrado TLS.
3. **Datos personales:** enmascarar los teléfonos de los comentarios en el buscador de Streamlit.
