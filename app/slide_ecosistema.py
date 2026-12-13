"""Slide 01: el ecosistema construido (fuente → ingesta → medallón → motor)."""
from html import escape

import streamlit as st

import catalogo
import componentes as ui
import datos

FLUJOS = [
    {
        "clave": "sqlite", "nombre": "Pedidos", "formato": "CSV · 99 mil pedidos 2016-2018",
        "ingesta": "III.1 Batch", "modalidad": "Por lotes", "medallon": "BP",
        "motor": "SQLite", "ecosistema": "Data Warehouse", "log": "F1_PEDIDOS_BATCH",
        "porque": "Histórico transaccional completo: se carga en un solo lote y queda disponible para SQL analítico (agregaciones, cruces, KPI).",
        "reglas": ["order_id no nulo", "order_id único", "5 columnas de fecha convertidas a datetime", "Linaje por fila: id_lote, fecha_carga, archivo_bronce, ingested_at"],
        "linaje": "data/olist_orders_dataset.csv\n→ bronce/olist_orders_dataset_<ts>.csv\n→ warehouse.db · pedidos_plata",
    },
    {
        "clave": "mongodb", "nombre": "Reseñas", "formato": "JSON Lines · texto libre",
        "ingesta": "III.3 Micro-batching", "modalidad": "Tiempo real (simulado)", "medallon": "BP",
        "motor": "MongoDB", "ecosistema": "NoSQL Documental", "log": "F2_RESENAS_MICROBATCH",
        "porque": "Las reseñas llegan de a una y son semiestructuradas: se consumen en micro-lotes de 1.000 y se guardan como documentos sin esquema rígido.",
        "reglas": ["Comentario no nulo ni vacío", "Únicos por (review_id, order_id)", "NaN → null; fechas a datetime", "Metadatos: ingested_at y número de lote"],
        "linaje": "data/reseñas_clientes.json\n→ bronce/reseñas_clientes_<ts>.json\n→ 100 micro-lotes → ecommerce.reviews",
    },
    {
        "clave": "datalake", "nombre": "Geolocalización", "formato": "Parquet · 1 M coordenadas",
        "ingesta": "III.6 Basada en eventos", "modalidad": "Por evento", "medallon": "LBP",
        "motor": "Data Lake", "ecosistema": "Object Storage (medallón)", "log": "F3_GEO_EVENTOS",
        "porque": "El catálogo geográfico casi no cambia: solo se procesa cuando se sube un archivo nuevo o modificado (patrón S3 + Lambda).",
        "reglas": ["Esquema: zip, lat y lng obligatorios", "lat ∈ [-90, 90] · lng ∈ [-180, 180]", "Manifiesto MD5 evita reprocesar"],
        "linaje": "data/geolocalizacion.parquet\n→ landing/ (subida simulada)\n→ bronce/geolocalizacion_<ts>.parquet\n→ plata/geo/geolocalizacion.parquet",
    },
    {
        "clave": "redis", "nombre": "Clima", "formato": "API REST JSON · Open-Meteo",
        "ingesta": "III.5 API HTTP/REST", "modalidad": "Interactiva", "medallon": "BP",
        "motor": "Redis", "ecosistema": "Clave-Valor", "log": "F4_CLIMA_API_REST",
        "porque": "Consulta bajo demanda a una API; la clave por día permite enriquecer cada pedido con su clima en una lectura directa.",
        "reglas": ["31 días exactos de enero 2018", "Sin nulos en temperatura ni precipitación", "Clave clima:YYYY-MM-DD → JSON"],
        "linaje": "archive-api.open-meteo.com\n→ bronce/clima_historico_raw.json\n→ plata/clima_kv.json → Redis",
    },
    {
        "clave": "influxdb", "nombre": "Divisas", "formato": "XML OData · BCB PTAX",
        "ingesta": "III.4 Incremental / CDC", "modalidad": "Híbrida", "medallon": "BP",
        "motor": "InfluxDB", "ecosistema": "Series Temporales", "log": "F5_DIVISAS_INCREMENTAL",
        "porque": "Una cotización diaria es una serie temporal; la marca de agua solo pide a la API los días que aún no están cargados.",
        "reglas": ["Sin cotizaciones nulas", "Control de días hábiles (22 en enero 2018)", "Hora de Brasilia convertida a UTC"],
        "linaje": "olinda.bcb.gov.br (PTAX)\n→ bronce/cotacion_historica_raw_<ts>.xml\n→ plata/divisas_usd_brl.parquet → InfluxDB",
    },
]

ETIQUETA_ORIGEN = {"motor": "en vivo", "respaldo": "capa plata", "sin datos": "sin datos"}


def _fila(i, f, estado, seleccion):
    e = estado[f["clave"]]
    clase = "sel" if f["nombre"] == seleccion else ("dim" if seleccion else "")
    med = "".join(
        f'<i class="{"on" if letra in f["medallon"] else ""}" title="{titulo}">{letra}</i>'
        for letra, titulo in (("L", "landing"), ("B", "bronce"), ("P", "plata"))
    )
    return f"""
    <div class="ol-pipe-row fila {clase}">
      <div class="ol-c1"><span class="n">{i:02d}</span>
        <div><span class="ol-pp">{escape(f["nombre"])}</span><span class="ol-ps">{escape(f["formato"])}</span></div></div>
      <div><span class="ol-pp">{escape(f["ingesta"])}</span><span class="ol-ps">{escape(f["modalidad"])}</span></div>
      <div><div class="ol-med">{med}</div></div>
      <div><span class="ol-pp">{escape(f["motor"])}</span><span class="ol-ps">{escape(f["ecosistema"])}</span></div>
      <div class="ol-reg"><div class="num">{ui.miles(e["registros"])}</div>
        <div class="org">{ui.punto(e["origen"])} {ETIQUETA_ORIGEN[e["origen"]]}</div></div>
    </div>"""


def _diagrama(estado, seleccion):
    filas = "".join(_fila(i, f, estado, seleccion) for i, f in enumerate(FLUJOS, start=1))
    return f"""
    <div class="ol-pipe">
      <div class="ol-pipe-row head"><div>Fuente</div><div>Ingesta</div><div>Medallón</div>
        <div>Almacenamiento</div><div style="text-align:right">Registros en destino</div></div>
      {filas}
    </div>
    <div class="ol-leyenda"><div><b>L</b> landing</div><div><b>B</b> bronce · copia cruda inmutable</div>
      <div><b>P</b> plata · validado y transformado</div></div>"""


def _ficha(i, f, estado):
    e = estado[f["clave"]]
    reglas = "".join(f"<li>{escape(r)}</li>" for r in f["reglas"])
    log = "".join(f"<div><span>{h}</span>{escape(m)}</div>" for h, m in datos.log_flujo(f["log"], 4))
    return f"""
    <div class="ol-ficha">
      <div class="ol-eyebrow">Flujo {i:02d} · {escape(f["ingesta"])}</div>
      <h3>{escape(f["nombre"])} → {escape(f["motor"])}</h3>
      <p>{escape(f["porque"])}</p>
      <dl class="ol-dl">
        <dt>Modalidad</dt><dd>{escape(f["modalidad"])}</dd>
        <dt>Ecosistema</dt><dd>{escape(f["ecosistema"])}</dd>
        <dt>En destino</dt><dd>{ui.miles(e["registros"])} registros · {ETIQUETA_ORIGEN[e["origen"]]}</dd>
      </dl>
      <div class="ol-sec">Reglas de calidad (bronce → plata)</div>
      <ul class="ol-lista">{reglas}</ul>
      <div class="ol-sec">Linaje</div>
      <pre class="ol-mono">{escape(f["linaje"])}</pre>
      <div class="ol-sec">Último registro de auditoría</div>
      <div class="ol-log">{log or "<div>Sin registros todavía.</div>"}</div>
    </div>"""


CORTO = [  # (fuente, formato, ingesta, modalidad) para el diagrama de arquitectura
    ("Pedidos", "CSV", "III.1 Batch", "por lotes"),
    ("Reseñas", "JSON Lines", "III.3 Micro-batching", "tiempo real simulado"),
    ("Geolocalización", "Parquet", "III.6 Por eventos", "por evento"),
    ("Clima", "API REST", "III.5 API REST", "interactiva"),
    ("Divisas", "XML OData", "III.4 Incremental", "híbrida"),
]


def _arquitectura(estado, sel):
    """Diagrama por capas: 5 fuentes convergen en el medallón y se abren a 5 motores y al consumo."""
    zonas = datos.zonas_medallon()
    filas_y = [62 + i * 54 for i in range(5)]          # centro de cada fila
    puertos = [126 + i * 22 for i in range(5)]          # entradas/salidas de los bloques centrales
    x_src, x_ing, x_med, x_eng, x_con = 0, 212, 468, 712, 974
    w_src, w_ing, w_med, w_eng, w_con = 168, 192, 176, 196, 226
    top, alto = 36, 262

    def curva(x1, y1, x2, y2):
        m = (x1 + x2) / 2
        return f"M{x1},{y1} C{m},{y1} {m},{y2} {x2},{y2}"

    vias, nodos = [], []
    for i, ((fuente, formato, ingesta, modalidad), f) in enumerate(zip(CORTO, FLUJOS)):
        y = filas_y[i]
        s = " sel" if i == sel else ""
        e = estado[f["clave"]]
        punto = {"motor": "ok", "respaldo": "resp"}.get(e["origen"], "off")
        vias += [
            f'<path class="via{s}" d="M{x_src + w_src},{y} L{x_ing},{y}"/>',
            f'<path class="via{s}" d="{curva(x_ing + w_ing, y, x_med, puertos[i])}"/>',
            f'<path class="via{s}" d="{curva(x_med + w_med, puertos[i], x_eng, y)}"/>',
            f'<path class="via{s}" d="{curva(x_eng + w_eng, y, x_con, puertos[i])}"/>',
        ]
        nodos += [
            f'<rect class="nodo{s}" x="{x_src}" y="{y - 19}" width="{w_src}" height="38"/>',
            f'<text class="t1" x="{x_src + 12}" y="{y - 2}">{escape(fuente)}</text>',
            f'<text class="t2" x="{x_src + 12}" y="{y + 12}">{escape(formato)}</text>',
            f'<rect class="nodo{s}" x="{x_ing}" y="{y - 19}" width="{w_ing}" height="38"/>',
            f'<text class="t1" x="{x_ing + 12}" y="{y - 2}">{escape(ingesta)}</text>',
            f'<text class="t2" x="{x_ing + 12}" y="{y + 12}">{escape(modalidad)}</text>',
            f'<rect class="nodo{s}" x="{x_eng}" y="{y - 19}" width="{w_eng}" height="38"/>',
            f'<circle class="{punto}" cx="{x_eng + 14}" cy="{y - 6}" r="3.5"/>',
            f'<text class="t1" x="{x_eng + 24}" y="{y - 2}">{escape(f["motor"])}</text>',
            f'<text class="t2" x="{x_eng + 24}" y="{y + 12}">{escape(f["ecosistema"])}</text>',
            f'<text class="num" x="{x_eng + w_eng - 10}" y="{y - 2}" text-anchor="end">{ui.miles(e["registros"])}</text>',
        ]

    # Bloque central: zonas del medallón
    b1, b2 = top + 64, top + 160
    medallon = [
        f'<rect class="bloque" x="{x_med}" y="{top}" width="{w_med}" height="{alto}"/>',
        f'<line x1="{x_med}" y1="{b1}" x2="{x_med + w_med}" y2="{b1}" stroke="#E3E1DC"/>',
        f'<line x1="{x_med}" y1="{b2}" x2="{x_med + w_med}" y2="{b2}" stroke="#E3E1DC"/>',
        f'<text class="tz" x="{x_med + 14}" y="{top + 26}">LANDING</text>',
        f'<text class="t2" x="{x_med + 14}" y="{top + 44}">{zonas["landing"]} archivo · dispara eventos</text>',
        f'<text class="tz" x="{x_med + 14}" y="{b1 + 30}">BRONCE</text>',
        f'<text class="t2" x="{x_med + 14}" y="{b1 + 48}">{zonas["bronce"]} copias crudas inmutables</text>',
        f'<text class="t2" x="{x_med + 14}" y="{b1 + 64}">trazabilidad completa</text>',
        f'<text class="tz" x="{x_med + 14}" y="{b2 + 30}">PLATA</text>',
        f'<text class="t2" x="{x_med + 14}" y="{b2 + 48}">{zonas["plata"]} conjuntos validados</text>',
        f'<text class="t2" x="{x_med + 14}" y="{b2 + 64}">reglas de calidad aplicadas</text>',
    ]
    # Bloque final: canales de consumo
    consumo = [f'<rect class="bloque" x="{x_con}" y="{top}" width="{w_con}" height="{alto}"/>',
               f'<text class="tz" x="{x_con + 16}" y="{top + 26}">EN VIVO</text>']
    n_plan = len(catalogo.CANALES) - len(catalogo.CANALES_VIVOS)
    paso = 25 if n_plan else 28  # sin pie de "en diseño" la lista usa todo el alto del bloque
    for i, canal in enumerate(catalogo.CANALES_VIVOS):
        consumo.append(f'<text class="t1" x="{x_con + 16}" y="{top + 54 + i * paso}">{escape(canal)}</text>')
    if n_plan:
        consumo += [
            f'<line x1="{x_con}" y1="{top + 206}" x2="{x_con + w_con}" y2="{top + 206}" stroke="#E3E1DC"/>',
            f'<text class="t2" x="{x_con + 16}" y="{top + 228}">+ {n_plan} canales en diseño</text>',
            f'<text class="t2" x="{x_con + 16}" y="{top + 246}">detalle en la slide 02</text>',
        ]

    en_linea = sum(1 for e in estado.values() if e["origen"] == "motor")
    cabeceras = [
        (x_src, "FUENTES", "5"), (x_ing, "INGESTA", "5 mecanismos"), (x_med, "MEDALLÓN", "3 zonas"),
        (x_eng, "ALMACENAMIENTO", f"{en_linea}/5 en línea"), (x_con, "CONSUMO", f"{len(catalogo.CANALES_VIVOS)} canales en vivo"),
    ]
    cab = "".join(
        f'<text class="cab" x="{x}" y="14">{t}</text>'
        f'<text class="cab-n" x="{x}" y="28">{n}</text>' for x, t, n in cabeceras
    )
    return (
        '<div class="ol-arq"><svg viewBox="0 0 1200 304" role="img" '
        'aria-label="Arquitectura del ecosistema: fuentes, ingesta, medallón, almacenamiento y consumo">'
        f'{cab}{"".join(vias)}{"".join(medallon)}{"".join(consumo)}{"".join(nodos)}</svg></div>'
    )


def _embudo(estado):
    """Embudo de calidad: leídos = en destino + descartados por las validaciones."""
    desc = datos.descartes_calidad()
    destino = sum(e["registros"] for e in estado.values())
    descartados = sum(desc.values())
    leidos = destino + descartados
    ultima = datos.ultima_ejecucion()
    detalle = " · ".join(
        f"{n} {ui.miles(desc[k])}" for k, n in
        (("mongodb", "reseñas sin comentario"), ("sqlite", "pedidos inválidos"), ("datalake", "coordenadas fuera de rango"))
        if desc[k] or k == "mongodb"
    )

    def fila(clase, etiqueta, valor, ancho):
        return (f'<div class="ol-emb-fila {clase}"><div class="lbl">{etiqueta}</div>'
                f'<div class="barra"><i style="width:{max(ancho, 0.4):.2f}%"></i></div>'
                f'<div class="val">{ui.miles(valor)}</div></div>')

    return f"""
    <div class="ol-embudo">
      <div>
        {fila("", "Registros leídos", leidos, 100)}
        {fila("desc", "Descartados", descartados, 100 * descartados / leidos if leidos else 0)}
        {fila("dest", "En destino", destino, 100 * destino / leidos if leidos else 0)}
        <div class="ol-emb-nota">{ui.pct(descartados / leidos if leidos else 0)}% descartado por las reglas de calidad: {detalle}.</div>
      </div>
      <div class="ol-emb-meta">
        <b>Última ejecución</b><span>{f"{ultima:%d.%m.%Y · %H:%M}" if ultima else "—"}</span>
        <b style="margin-top:.5rem">Ventana exógena</b><span>enero 2018</span>
      </div>
    </div>"""


def render():
    estado = datos.estado_motores()
    ui.encabezado_slide(
        "01", "Lo que estamos construyendo",
        "Un ecosistema de cinco flujos, de la fuente al motor",
        "Cada fuente entra por un mecanismo de ingesta distinto, pasa por la arquitectura medallón "
        "y aterriza en el almacenamiento que mejor se ajusta a su forma de uso.",
    )

    # El flujo elegido más abajo se resalta también en el diagrama (el widget guarda su valor en sesión)
    nombres = [f["nombre"] for f in FLUJOS]
    elegido = st.session_state.get("flujo_sel", nombres[0])
    # st.html elimina los SVG al sanear; st.markdown con HTML permitido los conserva
    st.markdown(_arquitectura(estado, nombres.index(elegido) if elegido in nombres else None),
                unsafe_allow_html=True)
    st.html(_embudo(estado))

    izq, der = st.columns([2.15, 1], gap="large")
    with izq:
        seleccion = st.segmented_control("Seleccione un flujo para ver su detalle", nombres,
                                         default=nombres[0], key="flujo_sel")
        st.html(_diagrama(estado, seleccion))
    with der:
        if seleccion:
            i = [f["nombre"] for f in FLUJOS].index(seleccion)
            st.html(_ficha(i + 1, FLUJOS[i], estado))
        else:
            st.html('<div class="ol-ficha"><p>Seleccione un flujo para ver sus reglas, linaje y auditoría.</p></div>')

    st.html("""
    <div class="ol-gob">
      <div><b>Seguridad</b>Credenciales en <code>.env</code>, fuera del repositorio.</div>
      <div><b>Auditoría</b>Cada flujo registra filas leídas, descartadas y cargadas.</div>
      <div><b>Idempotencia</b>Re-ejecutar el pipeline deja los mismos conteos.</div>
      <div><b>Por evento</b>Un manifiesto MD5 evita reprocesar archivos.</div>
      <div><b>Incremental</b>La marca de agua consulta solo lo que falta.</div>
    </div>""")
