# Estrategia de Almacenamiento: 5 Enfoques Distintos (Logística MVP)

**Objetivo:** Cumplir con el Punto 3 de la Tarea 02 (Implementar y mostrar 5 Almacenamientos de Datos distintos) para el 22/10/26, utilizando tecnologías que no requieran instalaciones complejas ni servidores pesados.

---

## ¿Cumple esto con lo previsto en la Tarea?
Sí. En Big Data, "almacenamientos distintos" no significa tener 5 bases de datos SQL de distintas marcas (como MySQL, PostgreSQL, Oracle), sino demostrar el uso de **paradigmas o arquitecturas de almacenamiento diferentes** (relacional, NoSQL, orientada a columnas, archivos planos, nube). Esta propuesta cubre exactamente eso, minimizando la carga técnica.

## Los 5 Almacenamientos (Enfoque MVP)

### 1. Almacenamiento Relacional (SQL): `SQLite`
* **Qué guardaremos:** Las tablas estructuradas del e-commerce (Pedidos, Clientes).
* **Por qué es la opción más fácil:** Viene integrado por defecto en Python (`import sqlite3`). No hay que instalar ningún motor de base de datos como MySQL o PostgreSQL. Crea un simple archivo `.db` en nuestra carpeta del proyecto, pero nos permite hacer consultas SQL reales (JOIN, GROUP BY, etc.).

### 2. Almacenamiento NoSQL (Documentos): `MongoDB Atlas`
* **Qué guardaremos:** Los datos en formato JSON (como las reseñas de los clientes o respuestas de la API de feriados).
* **Por qué es la opción más fácil:** Usaremos la versión "Atlas" que está en la nube. Con una cuenta gratuita, no necesitamos instalar el programa MongoDB localmente. Nos conectamos desde Python con la librería `pymongo` y guardamos los JSON tal cual llegan, sin necesidad de crearles una estructura estricta.

### 3. Sistema de Archivos Local (Data Lake - Capa Cruda): `CSV Locales`
* **Qué guardaremos:** Los archivos originales tal como los descargamos de Kaggle o extraídos en la primera ingesta, sin ninguna modificación.
* **Por qué es la opción más fácil:** Arquitectónicamente, una carpeta organizada en el disco duro (ej. `/data/raw/`) cuenta como un sistema de almacenamiento primario ("Data Lake"). Esto demuestra que sabemos guardar la información histórica antes de procesarla.

### 4. Almacenamiento Columnar Analítico: `Formato Parquet`
* **Qué guardaremos:** Las tablas de datos una vez que las limpiemos de nulos y crucemos la información usando Pandas en Python.
* **Por qué es la opción más fácil:** Parquet es el formato rey en Big Data. A diferencia del CSV (que lee por filas), Parquet lee por columnas y comprime los datos enormemente. En Pandas, es tan fácil como usar el comando `df.to_parquet('datos_listos.parquet')`.

### 5. Almacenamiento de Objetos en la Nube: `Google Cloud Storage (GCS) o Amazon S3`
* **Qué guardaremos:** El archivo Parquet final, copias de seguridad de la base de datos o incluso la infografía del proyecto.
* **Por qué es la opción más fácil:** Demostraremos que sabemos sacar los datos de nuestro computador local hacia la nube (Cloud). Ambas plataformas (Google y Amazon) ofrecen capas gratuitas (Free Tier) y tienen librerías de Python muy bien documentadas para subir un archivo con unas pocas líneas de código.

---

### Resumen de Justificación para los Profesores:
1. **SQLite:** Paradigma Relacional / Transaccional local.
2. **MongoDB Atlas:** Paradigma NoSQL Documental en la nube.
3. **Archivos CSV:** Sistema de archivos plano / Data Lake crudo.
4. **Parquet:** Paradigma de almacenamiento columnar/analítico.
5. **GCS / S3:** Paradigma de almacenamiento de objetos distribuidos.