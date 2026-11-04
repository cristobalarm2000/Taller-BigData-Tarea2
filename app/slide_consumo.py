"""Slide 02: cómo se materializa el consumo de los datos del ecosistema.

Estructura:
  1. Mapa de consumo: motores → capa de servicio → canales → usuarios.
  2. Selector de vistas: cada vista es un canal funcionando en vivo (y se resalta en el mapa).
  3. Franja "cómo se materializa": hoy → capa oro → producto publicado.
"""
import json
from html import escape
from io import BytesIO

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

import catalogo
import componentes as ui
import datos
from componentes import P

ESTADOS = {
    "delivered": "Entregado", "shipped": "Enviado", "canceled": "Cancelado", "unavailable": "No disponible",
    "invoiced": "Facturado", "processing": "En preparación", "created": "Creado", "approved": "Aprobado",
}
# Agrupación de estados para el filtro (3 grupos legibles en vez de 8 estados técnicos)
GRUPOS = {
    "Entregado": ["delivered"],
    "En curso": ["shipped", "invoiced", "processing", "created", "approved"],
    "Cancelado o no disponible": ["canceled", "unavailable"],
}
ETIQUETA_ORIGEN = {"motor": "consulta en vivo", "respaldo": "desde capa plata (motor no disponible)"}
MOTORES = [("sqlite", "SQLite"), ("mongodb", "MongoDB"), ("datalake", "Data Lake"),
           ("redis", "Redis"), ("influxdb", "InfluxDB")]
PERFIL = {
    "Gerencia": "decisiones y KPI", "Logística": "operación diaria", "Atención al cliente": "reclamos y calidad",
    "Finanzas y análisis": "tendencias y modelos", "Cliente final": "estado de su pedido",
}


# ================================================================= mapa de consumo
def _mapa(estado, vista):
    canales_sel = set(catalogo.VISTAS.get(vista, []))
    motores_sel = {m for c in catalogo.CANALES if c["nombre"] in canales_sel for m in c["motores"]}
    pares_sel = {(c["nombre"], u) for c in catalogo.CANALES if c["nombre"] in canales_sel for u in c["usuarios"]}

    x_mot, w_mot = 0, 156
    x_blo, w_blo = 228, 206
    x_can, w_can = 506, 262
    x_usu, w_usu = 958, 242
    top, alto = 36, 272
    filas = [70 + i * 52 for i in range(5)]
    puertos_mot = [104 + i * 22 for i in range(5)]
    canales_y = [52 + j * 34 for j in range(len(catalogo.CANALES))]
    # Los canales en vivo salen de la banda "consulta en vivo"; la API y los planificados, de la capa oro
    puertos_can = [66, 92, 118, 144, 170, 238, 262, 286]

    def curva(x1, y1, x2, y2):
        m = (x1 + x2) / 2
        return f"M{x1},{y1} C{m},{y1} {m},{y2} {x2},{y2}"

    vias, nodos = [], []
    for i, (clave, nombre) in enumerate(MOTORES):
        y, s = filas[i], (" sel" if clave in motores_sel else "")
        e = estado[clave]
        punto = {"motor": "ok", "respaldo": "resp"}.get(e["origen"], "off")
        vias.append(f'<path class="via{s}" d="{curva(x_mot + w_mot, y, x_blo, puertos_mot[i])}"/>')
        nodos += [
            f'<rect class="nodo{s}" x="{x_mot}" y="{y - 19}" width="{w_mot}" height="38"/>',
            f'<circle class="{punto}" cx="{x_mot + 14}" cy="{y - 6}" r="3.5"/>',
            f'<text class="t1" x="{x_mot + 24}" y="{y - 2}">{nombre}</text>',
            f'<text class="t2" x="{x_mot + 24}" y="{y + 12}">{ui.miles(e["registros"])} registros</text>',
        ]

    usuarios_y = dict(zip(catalogo.USUARIOS, filas))
    for j, c in enumerate(catalogo.CANALES):
        y = canales_y[j]
        plan = c["estado"] == "plan"
        s = " sel" if c["nombre"] in canales_sel else (" plan" if plan else "")
        vias.append(f'<path class="via{s}" d="{curva(x_blo + w_blo, puertos_can[j], x_can, y)}"/>')
        for u in c["usuarios"]:
            su = " sel" if (c["nombre"], u) in pares_sel else (" plan" if plan else "")
            vias.append(f'<path class="via{su}" d="{curva(x_can + w_can, y, x_usu, usuarios_y[u])}"/>')
        nodos += [
            f'<rect class="nodo{s}" x="{x_can}" y="{y - 13}" width="{w_can}" height="26"/>',
            f'<text class="t1{" plan" if plan else ""}" x="{x_can + 12}" y="{y + 5}">{escape(c["nombre"])}</text>',
        ]
        if plan:
            nodos.append(f'<text class="t2" x="{x_can + w_can - 10}" y="{y + 4}" text-anchor="end">próxima fase</text>')

    usuarios_sel = {u for _, u in pares_sel}
    for u, y in usuarios_y.items():
        s = " sel" if u in usuarios_sel else ""
        nodos += [
            f'<rect class="nodo{s}" x="{x_usu}" y="{y - 19}" width="{w_usu}" height="38"/>',
            f'<text class="t1" x="{x_usu + 12}" y="{y - 2}">{escape(u)}</text>',
            f'<text class="t2" x="{x_usu + 12}" y="{y + 12}">{escape(PERFIL[u])}</text>',
        ]

    corte = top + 160
    bloque = [
        f'<rect class="bloque" x="{x_blo}" y="{top}" width="{w_blo}" height="{alto}"/>',
        f'<line x1="{x_blo}" y1="{corte}" x2="{x_blo + w_blo}" y2="{corte}" stroke="#C9CFD5" stroke-dasharray="3 3"/>',
        f'<text class="tz" x="{x_blo + 14}" y="{top + 26}">CONSULTA EN VIVO</text>',
        f'<text class="t2" x="{x_blo + 14}" y="{top + 44}">lectura directa sobre la capa plata</text>',
        f'<text class="t2" x="{x_blo + 14}" y="{top + 60}">SQL · find · GET · Flux · Parquet</text>',
        f'<text class="tz" x="{x_blo + 14}" y="{corte + 26}">CAPA ORO</text>',
        f'<text class="t2" x="{x_blo + 14}" y="{corte + 44}">pedido integrado, alertas y</text>',
        f'<text class="t2" x="{x_blo + 14}" y="{corte + 60}">riesgo de atraso · Parquet</text>',
    ]
    en_linea = sum(1 for e in estado.values() if e["origen"] == "motor")
    n_vivo = len(catalogo.CANALES_VIVOS)
    cabeceras = [
        (x_mot, "MOTORES", f"{en_linea}/5 en línea"), (x_blo, "CAPA DE SERVICIO", "consulta en vivo y capa oro"),
        (x_can, "CANALES", f"{n_vivo} en vivo" + (f" · {len(catalogo.CANALES) - n_vivo} en diseño"
                                                  if n_vivo < len(catalogo.CANALES) else "")),
        (x_usu, "USUARIOS", f"{len(catalogo.USUARIOS)} perfiles"),
    ]
    cab = "".join(f'<text class="cab" x="{x}" y="14">{t}</text><text class="cab-n" x="{x}" y="28">{n}</text>'
                  for x, t, n in cabeceras)
    return ('<div class="ol-arq"><svg viewBox="0 0 1200 312" role="img" '
            'aria-label="Mapa de consumo: motores, capa de servicio, canales y usuarios">'
            f'{cab}{"".join(vias)}{"".join(bloque)}{"".join(nodos)}</svg></div>')


def _ficha(pregunta, consumidor, motores, frecuencia, consulta, lenguaje):
    """Ficha horizontal de la vista + botón que muestra la consulta real al motor."""
    izq, der = st.columns([6.2, 1], vertical_alignment="center")
    with izq:
        st.html(f"""<div class="ol-fh">
          <div><b>Pregunta de negocio</b><span class="preg">{escape(pregunta)}</span></div>
          <div><b>Consumidor</b><span>{escape(consumidor)}</span></div>
          <div><b>Motores</b><span>{escape(motores)}</span></div>
          <div><b>Frecuencia</b><span>{escape(frecuencia)}</span></div></div>""")
    with der:
        with st.popover("Ver consulta", width="stretch"):
            st.code(consulta, language=lenguaje)


# ================================================================= utilidades de pedidos
def _meses_disponibles(df):
    conteo = df["mes"].value_counts()  # se excluyen meses con muy pocos pedidos (bordes del dataset)
    return sorted(conteo[conteo >= 100].index)


def _restablecer():
    for clave in ("f_periodo", "f_estados"):  # al borrar el estado, los widgets vuelven a su valor por defecto
        st.session_state.pop(clave, None)


def _filtros(df):
    meses = _meses_disponibles(df)
    inicio = pd.Timestamp("2017-01-01") if pd.Timestamp("2017-01-01") in meses else meses[0]
    with st.container(border=True):
        c1, c2, c3 = st.columns([2.3, 2.1, 0.8], gap="medium", vertical_alignment="bottom")
        with c1:
            desde, hasta = st.select_slider("Período de compra", options=meses, key="f_periodo",
                                            value=(inicio, meses[-1]), format_func=ui.mes_corto)
        with c2:
            grupos = st.pills("Estado del pedido", list(GRUPOS), selection_mode="multi",
                              default=list(GRUPOS), key="f_estados")
        with c3:
            st.button("Restablecer", on_click=_restablecer, width="stretch")
    estados = [e for g in (grupos or list(GRUPOS)) for e in GRUPOS[g]]
    hasta_fin = hasta + pd.offsets.MonthEnd(0) + pd.Timedelta(days=1)
    f = df[(df["order_purchase_timestamp"] >= desde) & (df["order_purchase_timestamp"] < hasta_fin)
           & df["order_status"].isin(estados)]
    return f, desde, hasta


def _excel_atrasados(atrasados):
    salida = atrasados.head(5000).assign(estado=lambda d: d["order_status"].map(ESTADOS))
    salida = salida[["order_id", "estado", "order_purchase_timestamp", "order_estimated_delivery_date",
                     "order_delivered_customer_date", "dias_atraso"]].rename(columns={
        "order_id": "Pedido", "estado": "Estado", "order_purchase_timestamp": "Fecha de compra",
        "order_estimated_delivery_date": "Entrega estimada", "order_delivered_customer_date": "Entrega real",
        "dias_atraso": "Días de atraso"})
    buffer = BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        salida.to_excel(writer, index=False, sheet_name="Pedidos con atraso")
        hoja = writer.sheets["Pedidos con atraso"]
        for col, ancho in zip("ABCDEF", (36, 12, 20, 18, 20, 14)):
            hoja.column_dimensions[col].width = ancho
    return buffer.getvalue()


def _cotizacion_vigente(usd, dia):
    """Cotización del día o, si no hubo (fin de semana / feriado), la del último día hábil anterior."""
    previo = usd[usd["fecha"] <= dia]
    if previo.empty:
        return None, None
    return float(previo["cotacao"].iloc[-1]), previo["fecha"].iloc[-1]


# ================================================================= vista 1: dashboard gerencial
def _vista_dashboard(df, notas, origen_mongo):
    _ficha("¿Cuántos pedidos movemos, cuántos llegan tarde y cómo lo percibe el cliente?",
           "Gerencia · Logística", "SQLite + MongoDB", "Diaria (al cerrar cada lote)",
           "SELECT strftime('%Y-%m', order_purchase_timestamp) AS mes,\n"
           "       COUNT(*) AS pedidos,\n"
           "       AVG(order_delivered_customer_date > order_estimated_delivery_date) AS pct_atraso\n"
           "FROM pedidos_plata\nWHERE order_status = 'delivered'\nGROUP BY mes;", "sql")
    f, desde, hasta = _filtros(df)
    ent = f[f["entregado"]]
    cruce = ent.merge(notas, on="order_id")
    ui.franja_kpis([
        {"lbl": "Pedidos", "val": ui.miles(len(f)), "src": "SQLite · pedidos_plata"},
        {"lbl": "Entregados", "val": ui.pct(len(ent) / len(f)) if len(f) else "—", "unidad": "%",
         "src": "SQLite · order_status"},
        {"lbl": "Entregas con atraso", "val": ui.pct(ent["atrasado"].mean()) if len(ent) else "—", "unidad": "%",
         "alerta": True, "src": "entrega real > estimada"},
        {"lbl": "Plazo medio de entrega", "val": ui.dec(ent["dias_entrega"].mean()) if len(ent) else "—",
         "unidad": "días", "src": "compra → entrega"},
        {"lbl": "Nota media", "val": ui.dec(cruce["review_score"].mean(), 2) if len(cruce) else "—",
         "unidad": "/ 5", "src": "MongoDB · reviews" + ("" if origen_mongo == "motor" else " (plata)")},
    ])

    # Fila 1: tendencia mensual (ancho completo)
    ui.titulo_grafico("Volumen mensual y entregas con atraso",
                      f"{ui.mes_corto(desde)} – {ui.mes_corto(hasta)} · barras: pedidos · línea: % de entregas con atraso")
    m = f.groupby("mes").agg(pedidos=("order_id", "size"), atraso=("atrasado", "sum"),
                             entregados=("entregado", "sum")).reset_index()
    m["pct"] = (m["atraso"] / m["entregados"].where(m["entregados"] > 0)) * 100
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    etiqueta = [ui.mes_corto(x) for x in m["mes"]]
    fig.add_bar(x=m["mes"], y=m["pedidos"], name="Pedidos", marker_color=P["neutro"], customdata=etiqueta,
                hovertemplate="%{customdata}<br>%{y:,.0f} pedidos<extra></extra>")
    fig.add_scatter(x=m["mes"], y=m["pct"], name="% con atraso", mode="lines+markers", secondary_y=True,
                    line=dict(color=P["alerta"], width=2), marker=dict(size=5), customdata=etiqueta,
                    hovertemplate="%{customdata}<br>%{y:.1f}% con atraso<extra></extra>")
    ui.estilo_figura(fig, alto=300)
    fig.update_yaxes(title=None, secondary_y=False, tickformat=",.0f")
    fig.update_yaxes(title=None, secondary_y=True, ticksuffix="%", tickformat=".0f", showgrid=False, rangemode="tozero")
    ui.eje_meses(fig, m["mes"], cada=2 if len(m) > 8 else 1)
    ui.grafico(fig, key="g_mensual")

    # Fila 2: tres paneles compactos
    c1, c2, c3 = st.columns(3, gap="large")
    with c1:
        ui.titulo_grafico("Plazo de entrega", "días desde la compra · pedidos entregados")
        dias = ent["dias_entrega"].clip(upper=60)
        fig = go.Figure(go.Histogram(x=dias, xbins=dict(start=0, end=61, size=2), marker_color=P["neutro"],
                                     hovertemplate="%{x} días<br>%{y:,.0f} pedidos<extra></extra>"))
        if len(ent):
            fig.add_vline(x=float(ent["dias_entrega"].median()), line=dict(color=P["acento"], width=1.5))
        ui.estilo_figura(fig, alto=220, leyenda=False)
        fig.update_xaxes(ticksuffix=" d")
        ui.grafico(fig, key="g_plazo")
        ui.nota(f"Mediana: {ui.dec(ent['dias_entrega'].median()) if len(ent) else '—'} días (línea azul). "
                "Los plazos sobre 60 días se agrupan al final.")
    with c2:
        ui.titulo_grafico("Nota según puntualidad", "cruce SQLite × MongoDB por <code>order_id</code>")
        prom = cruce.groupby("atrasado")["review_score"].mean() if len(cruce) else pd.Series(dtype=float)
        valores = [prom.get(False, float("nan")), prom.get(True, float("nan"))]
        fig = go.Figure(go.Bar(y=["A tiempo", "Con atraso"], x=valores, orientation="h",
                               marker_color=[P["acento"], P["alerta"]],
                               text=[ui.dec(v, 2) if pd.notna(v) else "—" for v in valores], textposition="outside",
                               textfont=dict(family=ui.FUENTE, size=14, color=P["tinta"]),
                               hovertemplate="%{y}: %{x:.2f} / 5<extra></extra>"))
        ui.estilo_figura(fig, alto=220, leyenda=False)
        fig.update_xaxes(range=[0, 5.6], dtick=1)
        fig.update_yaxes(autorange="reversed", gridcolor="rgba(0,0,0,0)")
        ui.grafico(fig, key="g_puntualidad")
    with c3:
        ui.titulo_grafico("Estado de los pedidos", "pedidos del período por grupo de estado")
        conteo = {g: int(f["order_status"].isin(e).sum()) for g, e in GRUPOS.items()}
        total = sum(conteo.values()) or 1
        clases = {"Entregado": "dest", "En curso": "", "Cancelado o no disponible": "desc"}
        filas = "".join(
            f'<div class="ol-emb-fila {clases[g]}" style="grid-template-columns:1fr 5rem 3.6rem">'
            f'<div class="lbl" style="text-transform:none;letter-spacing:0;font-size:.84rem;color:var(--texto)">{g}'
            f'<div class="barra" style="margin-top:.35rem"><i style="width:{max(100 * v / total, 0.6):.1f}%"></i></div></div>'
            f'<div class="val">{ui.miles(v)}</div>'
            f'<div class="val" style="color:var(--tenue);font-size:.8rem">{ui.pct(v / total)}%</div></div>'
            for g, v in conteo.items())
        st.html(f'<div style="margin-top:1.4rem">{filas}</div>')

    # Fila 3: exportación operativa
    atrasados = f[f["atrasado"]].sort_values("dias_atraso", ascending=False)
    e1, e2 = st.columns([4, 1], vertical_alignment="center")
    with e1:
        st.html(f'<div class="ol-chart-t">Exportación operativa para logística</div>'
                f'<div class="ol-chart-s">{ui.miles(len(atrasados))} pedidos entregados con atraso en el período, '
                f'ordenados por días de atraso.</div>')
    with e2:
        st.download_button("Descargar Excel", data=_excel_atrasados(atrasados),
                           file_name=f"pedidos_atrasados_{desde:%Y%m}_{hasta:%Y%m}.xlsx",
                           mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                           width="stretch", disabled=atrasados.empty)


# ================================================================= vista 2: atención al cliente
def _vista_cliente(df, notas):
    _ficha("¿Qué dicen los clientes insatisfechos y cuánto pesa el atraso en su nota?",
           "Atención al cliente · Calidad", "MongoDB (+ SQLite para el cruce)", "Continua (micro-lotes)",
           "db.reviews.find({\n  review_score: { $in: [1, 2] },\n  review_comment_message: /atraso/i\n})"
           ".sort({ review_creation_date: -1 }).limit(6)", "javascript")
    izq, der = st.columns([1, 1.25], gap="large")
    with izq:
        cruce = df[df["entregado"]].merge(notas, on="order_id")
        a_tiempo = cruce[~cruce["atrasado"]]["review_score"]
        tarde = cruce[cruce["atrasado"]]["review_score"]
        ui.titulo_grafico("El atraso se refleja en la nota", "período completo · reseñas con comentario")
        st.html(f"""<div class="ol-comp">
            <div>A tiempo<b>{ui.dec(a_tiempo.mean(), 2) if len(a_tiempo) else '—'}</b></div>
            <div class="alerta">Con atraso<b>{ui.dec(tarde.mean(), 2) if len(tarde) else '—'}</b></div>
            <div>Reseñas cruzadas<b>{ui.miles(len(cruce))}</b></div></div>""")
        dist = pd.DataFrame({"A tiempo": a_tiempo.value_counts(normalize=True),
                             "Con atraso": tarde.value_counts(normalize=True)}).reindex([1, 2, 3, 4, 5]).fillna(0) * 100
        fig = go.Figure()
        for serie, color in (("A tiempo", P["acento"]), ("Con atraso", P["alerta"])):
            fig.add_bar(x=[str(n) for n in dist.index], y=dist[serie], name=serie, marker_color=color,
                        hovertemplate="Nota %{x}<br>%{y:.1f}% de las reseñas<extra>" + serie + "</extra>")
        ui.estilo_figura(fig, alto=280)
        fig.update_layout(barmode="group", bargroupgap=0.08)
        fig.update_yaxes(ticksuffix="%")
        fig.update_xaxes(title=dict(text="Nota (1 a 5)", font=dict(size=11, color=P["suave"])))
        ui.grafico(fig, key="g_notas")
    with der:
        ui.titulo_grafico("Buscador de comentarios",
                          "consulta directa a MongoDB · comentarios en portugués: pruebe "
                          "<code>atraso</code>, <code>chegou</code> o <code>recomendo</code>")
        b1, b2 = st.columns([1.5, 1], vertical_alignment="bottom")
        with b1:
            texto = st.text_input("Buscar en comentarios", placeholder="Palabra o frase", key="f_texto")
        with b2:
            sel = st.pills("Nota", [1, 2, 3, 4, 5], selection_mode="multi", default=[1, 2], key="f_notas")
        docs, total, origen_busq = datos.buscar_comentarios(texto.strip(), tuple(sel or []), limite=4)
        tarjetas = "".join(
            f"""<div class="ol-coment"><div class="meta"><span class="nota n{d['review_score']}">{d['review_score']}/5</span>
                <span>{pd.Timestamp(d['review_creation_date']):%d.%m.%Y}</span><span>pedido {escape(str(d['order_id'])[:8])}…</span></div>
                <p>{escape(str(d['review_comment_message']))}</p></div>"""
            for d in docs)
        st.html(f'<div class="ol-nota" style="margin-bottom:.3rem">{ui.miles(total)} coincidencias · '
                f'{ETIQUETA_ORIGEN[origen_busq]} · se muestran las {len(docs)} más recientes</div>'
                f'<div class="ol-coments">{tarjetas}</div>')


# ================================================================= vista 3: pedido integrado (API)
def _vista_pedido(df, notas):
    _ficha("¿Qué sabe el ecosistema de un pedido concreto, reuniendo las cinco fuentes?",
           "Cliente final (portal) · Atención al cliente (CRM)", "SQLite + MongoDB + Redis + InfluxDB",
           "Bajo demanda (cada consulta)",
           "GET /api/v1/pedidos/{order_id}\n\n"
           "-- SQLite:   SELECT * FROM pedidos_plata WHERE order_id = ?\n"
           "-- MongoDB:  db.reviews.findOne({ order_id })\n"
           "-- Redis:    GET clima:<fecha de compra>\n"
           "-- InfluxDB: from(bucket:\"divisas\") |> range(...) |> last()", "sql")
    clima, _ = datos.clima()
    usd, _ = datos.divisas()
    # Pedidos de enero 2018 (ventana con clima y dólar) que fueron entregados y tienen reseña
    base = df[(df["dia"] >= "2018-01-01") & (df["dia"] <= "2018-01-31") & df["entregado"]]
    base = base[base["order_id"].isin(set(notas["order_id"]))]

    c1, c2, c3 = st.columns([1.2, 2.4, 0.9], vertical_alignment="bottom")
    with c1:
        tipo = st.segmented_control("Tipo de pedido", ["Con atraso", "A tiempo"], default="Con atraso",
                                    key="f_tipo_pedido", width="stretch") or "Con atraso"
    candidatos = base[base["atrasado"] == (tipo == "Con atraso")]
    candidatos = candidatos.sort_values("dias_atraso" if tipo == "Con atraso" else "order_purchase_timestamp",
                                        ascending=tipo != "Con atraso").head(300)
    ids = candidatos["order_id"].tolist()
    if not ids:
        st.info("No hay pedidos de enero 2018 con reseña para este tipo.")
        return
    fechas = dict(zip(candidatos["order_id"], candidatos["order_purchase_timestamp"]))
    if st.session_state.get("f_pedido") not in ids:
        st.session_state["f_pedido"] = ids[0]
    with c2:
        oid = st.selectbox("Pedido (enero 2018, con reseña)", ids, key="f_pedido",
                           format_func=lambda i: f"{i[:12]}…  ·  comprado el {ui.dia_corto(fechas[i])}")
    with c3:
        def _azar():
            st.session_state["f_pedido"] = candidatos["order_id"].sample(1).iloc[0]
        st.button("Otro al azar", on_click=_azar, width="stretch")

    p = df[df["order_id"] == oid].iloc[0]
    reseña, _ = datos.reseña_de(oid)
    dia = p["dia"]
    fila_clima = clima[clima["fecha"] == dia]
    temp = float(fila_clima["temp_max"].iloc[0]) if len(fila_clima) else None
    lluvia = float(fila_clima["precipitacion"].iloc[0]) if len(fila_clima) else None
    cot, fecha_cot = _cotizacion_vigente(usd, dia)

    izq, der = st.columns([1.6, 1], gap="large")
    with izq:
        st.html(f'<div class="ol-chart-t">Pedido {escape(oid[:12])}…</div>'
                f'<div class="ol-chart-s">recorrido logístico según el Data Warehouse</div>')
        tarde = bool(p["atrasado"])

        def hito(nombre, valor, clase="ok"):
            texto = f"{valor:%d.%m · %H:%M}" if pd.notna(valor) else "—"
            return f'<div class="{clase}"><b>{nombre}</b><span>{texto}</span></div>'

        st.html('<div class="ol-tl">'
                + hito("Compra", p["order_purchase_timestamp"])
                + hito("Pago aprobado", p["order_approved_at"])
                + hito("Al transportista", p["order_delivered_carrier_date"])
                + f'<div class="ok"><b>Entrega prometida</b><span>{p["order_estimated_delivery_date"]:%d.%m}</span></div>'
                + hito("Entrega real", p["order_delivered_customer_date"], "tarde" if tarde else "ok")
                + "</div>")
        if tarde:
            atraso_txt, atraso_sub = f'+{int(p["dias_atraso"])} días', "de atraso"
        elif p["dias_atraso"] < 0:
            atraso_txt, atraso_sub = f'{abs(int(p["dias_atraso"]))} días antes', "de lo prometido"
        else:
            atraso_txt, atraso_sub = "A tiempo", "el día prometido"
        nota = int(reseña["review_score"]) if reseña and reseña.get("review_score") is not None else None
        comentario = (reseña.get("review_comment_message") or "") if reseña else ""
        st.html(f"""<div class="ol-mini">
          <div><b>Entrega</b><div class="v{' alerta' if tarde else ''}">{escape(atraso_txt)}</div>
            <small>{atraso_sub} · {ui.dec(p['dias_entrega'])} días desde la compra</small><div class="src">SQLite</div></div>
          <div><b>Reseña</b><div class="v{' alerta' if nota and nota <= 2 else ''}">{nota if nota else '—'} / 5</div>
            <small>{escape(comentario[:90])}{'…' if len(comentario) > 90 else ''}</small><div class="src">MongoDB</div></div>
          <div><b>Clima el día de compra</b><div class="v">{ui.dec(temp) + ' °C' if temp is not None else '—'}</div>
            <small>{ui.dec(lluvia) + ' mm de lluvia en São Paulo' if lluvia is not None else ''}</small>
            <div class="src">Redis · clima:{dia:%Y-%m-%d}</div></div>
          <div><b>Dólar vigente</b><div class="v">{'R$ ' + ui.dec(cot, 4) if cot else '—'}</div>
            <small>{'PTAX del ' + ui.dia_corto(fecha_cot) if fecha_cot is not None else 'sin cotización previa'}</small>
            <div class="src">InfluxDB · usd_brl</div></div>
        </div>""")
        ui.nota("Territorio: pendiente. Para ubicar el pedido en el mapa falta incorporar el dataset de clientes de "
                "Olist (código postal del cliente), que une pedidos con la geolocalización del Data Lake.")
    with der:
        respuesta = {
            "order_id": oid,
            "estado": ESTADOS.get(p["order_status"], p["order_status"]),
            "entrega": {
                "compra": f"{p['order_purchase_timestamp']:%Y-%m-%d %H:%M}",
                "prometida": f"{p['order_estimated_delivery_date']:%Y-%m-%d}",
                "real": f"{p['order_delivered_customer_date']:%Y-%m-%d %H:%M}",
                "dias_atraso": max(int(p["dias_atraso"]), 0),
            },
            "resena": {"nota": nota, "comentario": comentario or None} if reseña else None,
            "contexto_dia_compra": {
                "temp_max_c": temp, "precipitacion_mm": lluvia,
                "usd_brl": cot, "usd_brl_fecha": f"{fecha_cot:%Y-%m-%d}" if fecha_cot is not None else None,
            },
            "territorio": None,
            "_fuentes": ["sqlite.pedidos_plata", "mongodb.reviews", "redis.clima", "influxdb.usd_brl"],
        }
        st.html(f'<div class="ol-chart-t">Respuesta del servicio</div>'
                f'<div class="ol-chart-s"><code>GET /api/v1/pedidos/{escape(oid[:8])}…</code> · '
                f'así lo consumiría el portal de clientes o el CRM</div>')
        st.code(json.dumps(respuesta, ensure_ascii=False, indent=2), language="json", wrap_lines=True)


# ================================================================= vista 4: cobertura territorial
def _vista_territorio():
    _ficha("¿Dónde se concentran los destinos y qué zonas requieren otra estrategia de última milla?",
           "Logística · Planificación", "Data Lake (Parquet, capa plata)", "Por evento (archivo nuevo)",
           "pd.read_parquet('datalake/plata/geo/geolocalizacion.parquet')\n"
           "  .groupby('geolocation_zip_code_prefix')[['geolocation_lat', 'geolocation_lng']]\n"
           "  .mean()", "python")
    geo, total, fuera = datos.geo_agregado()
    izq, der = st.columns([2.3, 1], gap="large")
    with der:
        estados = sorted(geo["estado"].dropna().unique())
        uf = st.selectbox("Estado (UF)", ["Brasil completo"] + estados, key="f_uf")
        foco = geo if uf == "Brasil completo" else geo[geo["estado"] == uf]
        ranking = (geo.groupby("estado").agg(prefijos=("geolocation_zip_code_prefix", "size"),
                                             registros=("registros", "sum"))
                   .sort_values("registros", ascending=False))
        ranking["participación"] = ranking["registros"] / ranking["registros"].sum() * 100
        filas = "".join(
            f"<dt>{'<b>' if e == uf else ''}{e}{'</b>' if e == uf else ''}</dt>"
            f"<dd>{ui.dec(r['participación'])}% · {ui.miles(r['prefijos'])} prefijos</dd>"
            for e, r in ranking.head(10).iterrows())
        st.html(f'<div class="ol-sec" style="margin-top:.6rem">Concentración por estado</div>'
                f'<dl class="ol-dl" style="grid-template-columns:3rem 1fr">{filas}</dl>')
    with izq:
        ui.titulo_grafico("Cobertura territorial de la red de entregas",
                          f"{ui.miles(len(foco))} prefijos postales · {ui.miles(foco['registros'].sum())} coordenadas")
        fig = go.Figure()
        if uf != "Brasil completo":
            resto = geo[geo["estado"] != uf]
            fig.add_scattermap(lat=resto["lat"], lon=resto["lng"], mode="markers", hoverinfo="skip",
                               marker=dict(size=3, color=P["neutro"], opacity=0.35), name="Resto")
        fig.add_scattermap(
            lat=foco["lat"], lon=foco["lng"], mode="markers", name=uf,
            marker=dict(size=4, color=P["acento"], opacity=0.55),
            customdata=foco[["ciudad", "estado", "geolocation_zip_code_prefix", "registros"]],
            hovertemplate="%{customdata[0]} (%{customdata[1]})<br>Prefijo %{customdata[2]}"
                          "<br>%{customdata[3]} coordenadas<extra></extra>")
        if uf == "Brasil completo":
            centro, zoom = dict(lat=-15.0, lon=-49.5), 3.0
        else:
            centro, zoom = dict(lat=float(foco["lat"].median()), lon=float(foco["lng"].median())), 5.2
        ui.estilo_figura(fig, alto=440, leyenda=False)
        fig.update_layout(map=dict(style="carto-positron", center=centro, zoom=zoom), margin=dict(l=0, r=0, t=0, b=0))
        ui.grafico(fig, key="g_mapa")
        ui.nota(f"{ui.miles(fuera)} de {ui.miles(total)} coordenadas caen fuera de Brasil: son válidas en rango, "
                "pero se excluyen de la vista. Queda como observación de calidad para el procesamiento.")


# ================================================================= vista 5: contexto exógeno
def _vista_exogeno(df):
    _ficha("¿El clima o el tipo de cambio explican variaciones en la demanda y en los plazos?",
           "Finanzas · Análisis", "Redis + InfluxDB (+ SQLite)", "Interactiva / incremental",
           'GET clima:2018-01-15\n\nfrom(bucket: "divisas")\n  |> range(start: 2018-01-01)\n'
           '  |> filter(fn: (r) => r._measurement == "usd_brl")', "sql")
    clima, _ = datos.clima()
    usd, origen_usd = datos.divisas()
    enero = df[(df["dia"] >= "2018-01-01") & (df["dia"] <= "2018-01-31")]
    diario = enero.groupby("dia").agg(pedidos=("order_id", "size"), atraso=("atrasado", "sum"),
                                     entregados=("entregado", "sum")).reset_index()
    dias = list(pd.date_range("2018-01-01", "2018-01-31"))

    izq, der = st.columns([2.2, 1], gap="large")
    with izq:
        dia = st.select_slider("Día de enero 2018", options=dias, value=pd.Timestamp("2018-01-15"),
                               format_func=ui.dia_corto, key="f_dia")
        ui.titulo_grafico("Un mes de operación frente a sus variables exógenas",
                          "Pedidos (SQLite), clima de São Paulo (Redis) y dólar oficial (InfluxDB), alineados por día")
        fig = make_subplots(rows=4, cols=1, shared_xaxes=True, vertical_spacing=0.05,
                            subplot_titles=("Pedidos por día", "Temperatura máxima (°C)",
                                            "Precipitación (mm)", "USD/BRL · PTAX compra"))
        color_dia = [P["acento"] if d == dia else P["neutro"] for d in diario["dia"]]
        fig.add_bar(x=diario["dia"], y=diario["pedidos"], marker_color=color_dia, row=1, col=1,
                    customdata=[ui.dia_corto(d) for d in diario["dia"]],
                    hovertemplate="%{customdata}<br>%{y} pedidos<extra></extra>")
        dc = [ui.dia_corto(d) for d in clima["fecha"]]
        fig.add_scatter(x=clima["fecha"], y=clima["temp_max"], mode="lines", line=dict(color=P["alerta"], width=1.8),
                        row=2, col=1, customdata=dc, hovertemplate="%{customdata}<br>%{y:.1f} °C<extra></extra>")
        fig.add_bar(x=clima["fecha"], y=clima["precipitacion"], marker_color="#7C98B6", row=3, col=1,
                    customdata=dc, hovertemplate="%{customdata}<br>%{y:.1f} mm<extra></extra>")
        fig.add_scatter(x=usd["fecha"], y=usd["cotacao"], mode="lines+markers", line=dict(color=P["tinta"], width=1.8),
                        marker=dict(size=4), row=4, col=1, customdata=[ui.dia_corto(d) for d in usd["fecha"]],
                        hovertemplate="%{customdata}<br>R$ %{y:.4f}<extra></extra>")
        fig.add_vline(x=dia, line=dict(color=P["acento"], width=1, dash="dot"))
        ui.estilo_figura(fig, alto=500, leyenda=False)
        fig.update_layout(margin=dict(l=4, r=4, t=24, b=4))
        fig.update_annotations(font=dict(size=11, color=P["tenue"], family=ui.FUENTE), x=0, xanchor="left")
        ui.eje_dias(fig, pd.date_range("2018-01-01", "2018-01-29", freq="7D"),
                    range=["2017-12-31T12:00", "2018-01-31T12:00"])
        ui.grafico(fig, key="g_exogeno")
    with der:
        clave, valor, origen_get = datos.clima_get(dia)
        fila = diario[diario["dia"] == dia]
        n_ped = int(fila["pedidos"].iloc[0]) if len(fila) else 0
        ent = int(fila["entregados"].iloc[0]) if len(fila) else 0
        atr = (fila["atraso"].iloc[0] / ent) if ent else None
        cot, fecha_cot = _cotizacion_vigente(usd, dia)
        if cot is None:
            cot_txt, cot_nota = "—", "sin cotización previa (1 de enero es feriado)"
        else:
            cot_txt = f"R$ {ui.dec(cot, 4)}"
            cot_nota = ("cotización publicada ese día" if fecha_cot == dia
                        else f"sin cotización ese día; vigente la del {ui.dia_corto(fecha_cot)}")
        st.html(f"""
        <div class="ol-ficha">
          <div class="ol-eyebrow">Consulta puntual · {ui.dia_corto(dia)} 2018</div>
          <h3>Un día en el ecosistema</h3>
          <dl class="ol-dl">
            <dt>Pedidos</dt><dd>{ui.miles(n_ped)} comprados</dd>
            <dt>Con atraso</dt><dd>{ui.pct(atr) + '% de los entregados' if atr is not None else '—'}</dd>
            <dt>USD/BRL</dt><dd>{cot_txt}<br><span style="color:var(--tenue);font-size:.78rem">{cot_nota}</span></dd>
          </dl>
          <div class="ol-sec">Lectura clave-valor en Redis</div>
          <pre class="ol-mono">&gt; GET {clave}\n{escape(str(valor))}</pre>
          <div class="ol-nota">Clima: {ETIQUETA_ORIGEN[origen_get]} · Divisas: {ETIQUETA_ORIGEN[origen_usd]}</div>
        </div>""")


# ================================================================= vista 6: alertas y predicción (capa oro)
def _vista_alertas():
    _ficha("¿Qué pedidos en curso ya están fuera de plazo y qué tan probable es que un pedido llegue tarde?",
           "Logística · Gerencia · Análisis", "Data Lake (capa oro, Parquet)", "Tras cada lote",
           "pd.read_parquet('datalake/oro/oro_alertas.parquet')\n"
           "  .query(\"severidad in ['crítica', 'alta']\")\n"
           "  .sort_values('dias_vencido', ascending=False)", "python")
    alertas, modelo = datos.oro()
    if alertas is None:
        ui.nota("La capa oro todavía no existe. Ejecute en la terminal: py scripts/construir_capa_oro.py")
        return
    grave = alertas[alertas["severidad"].isin(["crítica", "alta"])]
    ui.franja_kpis([
        {"lbl": "Pedidos en alerta", "val": ui.miles(len(alertas)), "alerta": True,
         "src": "en curso con fecha prometida vencida"},
        {"lbl": "Vencidos hace más de 7 días", "val": ui.miles(len(grave)), "alerta": True,
         "src": f"corte {alertas['fecha_corte'].iloc[0]:%d.%m.%Y}"},
        {"lbl": "Acierto del modelo", "val": ui.dec(modelo["auc"], 2), "unidad": "AUC",
         "src": "1,0 perfecto · 0,5 azar"},
        {"lbl": "Riesgo en el 10 % superior", "val": ui.pct(modelo["tasa_atraso_decil_mas_riesgoso"]), "unidad": "%",
         "src": f"se atrasa, frente a {ui.pct(modelo['tasa_atraso_base'])} % en general"},
    ])
    izq, der = st.columns([1, 1.2], gap="large")
    with izq:
        ui.titulo_grafico("Alertas de atraso", "pedidos en curso con la fecha prometida vencida, por estado")
        por_estado = alertas["order_status"].map(ESTADOS).value_counts().sort_values()
        fig = go.Figure(go.Bar(y=por_estado.index, x=por_estado.values, orientation="h", marker_color=P["alerta"],
                               text=[ui.miles(v) for v in por_estado.values], textposition="outside",
                               textfont=dict(family=ui.FUENTE, size=13, color=P["tinta"]),
                               hovertemplate="%{y}: %{x:,.0f} pedidos<extra></extra>"))
        ui.estilo_figura(fig, alto=230, leyenda=False)
        fig.update_xaxes(range=[0, por_estado.max() * 1.18])
        fig.update_yaxes(gridcolor="rgba(0,0,0,0)")
        ui.grafico(fig, key="g_alertas")
        top = alertas.head(8).assign(
            Pedido=lambda d: d["order_id"].str[:10] + "…", Estado=lambda d: d["order_status"].map(ESTADOS),
            Prometida=lambda d: d["order_estimated_delivery_date"].dt.strftime("%d.%m.%Y"),
            Vencido=lambda d: d["dias_vencido"].astype(int).astype(str) + " d")[["Pedido", "Estado", "Prometida", "Vencido"]]
        st.dataframe(top, hide_index=True, width="stretch")
        ui.nota("Los pedidos más vencidos son los que logística debería llamar primero. El corte es la última fecha "
                "registrada en el dataset.")
    with der:
        ui.titulo_grafico("Predicción de atraso",
                          "% de pedidos que de verdad llegó tarde, según el riesgo que estimó el modelo (10 grupos)")
        tasas = [t * 100 for t in modelo["tasa_por_decil"]]
        base = modelo["tasa_atraso_base"] * 100
        fig = go.Figure(go.Bar(x=[f"{i}" for i in range(1, 11)], y=tasas,
                               marker_color=[P["alerta"] if i == 9 else P["neutro"] for i in range(10)],
                               text=[f"{t:.0f}%" for t in tasas], textposition="outside",
                               textfont=dict(family=ui.FUENTE, size=12, color=P["tinta"]),
                               hovertemplate="Grupo %{x}<br>%{y:.1f}% llegó tarde<extra></extra>"))
        fig.add_hline(y=base, line=dict(color=P["acento"], width=1.5, dash="dot"),
                      annotation_text=f"promedio {base:.1f}%", annotation_position="top left")
        ui.estilo_figura(fig, alto=330, leyenda=False)
        fig.update_xaxes(title="Grupo de riesgo (1 = menor · 10 = mayor)")
        fig.update_yaxes(ticksuffix="%", range=[0, max(tasas) * 1.2])
        ui.grafico(fig, key="g_riesgo")
        ui.nota(f"El 10 % de pedidos que el modelo marca como más riesgosos llega tarde "
                f"{ui.dec(modelo['mejora_decil_superior'])} veces más que el promedio. Variables: plazo prometido, "
                "demora en aprobar el pago, día y hora de compra y volumen semanal. "
                f"Limitación: {modelo['limitacion']}")


# ================================================================= slide
VISTAS_FN = {
    "Dashboard gerencial": lambda df, notas, origen: _vista_dashboard(df, notas, origen),
    "Atención al cliente": lambda df, notas, origen: _vista_cliente(df, notas),
    "Pedido integrado (API)": lambda df, notas, origen: _vista_pedido(df, notas),
    "Cobertura territorial": lambda df, notas, origen: _vista_territorio(),
    "Contexto exógeno": lambda df, notas, origen: _vista_exogeno(df),
    "Alertas y predicción": lambda df, notas, origen: _vista_alertas(),
}


def render():
    ui.encabezado_slide(
        "02", "Cómo se materializa el consumo",
        "Del almacenamiento al usuario: canales de consumo",
        "Cada canal lleva los datos del ecosistema a un usuario distinto. Seis canales consultan los motores en "
        "vivo y dos (alertas y predicción de atraso) leen la capa oro.",
    )
    estado = datos.estado_motores()
    nombres = list(catalogo.VISTAS)
    elegida = st.session_state.get("vista_sel") or nombres[0]
    st.markdown(_mapa(estado, elegida), unsafe_allow_html=True)  # st.html eliminaría el SVG
    st.html('<div class="ol-leyenda-arq"><span><i></i>disponible en esta demostración</span>'
            '<span><i class="sel"></i>vista seleccionada</span></div>')

    vista = st.segmented_control("Seleccione un consumo para verlo en vivo", nombres, default=nombres[0],
                                 key="vista_sel") or nombres[0]
    df = datos.pedidos()
    notas, origen_mongo = datos.reseñas()
    VISTAS_FN[vista](df, notas, origen_mongo)

    st.html("""
    <div class="ol-mat">
      <div><div class="paso">01 · HOY</div><h4>Consumo directo sobre los motores</h4>
        <p>Cada canal consulta su motor en vivo sobre la capa plata: dashboard, Excel, buscador, mapa,
        consulta por fecha y un prototipo de API que reúne cuatro fuentes por pedido.</p></div>
      <div><div class="paso">02 · CAPA ORO</div><h4>Pedido integrado, alertas y riesgo</h4>
        <p>Un script une pedidos, reseñas, clima y dólar por <code>order_id</code> y fecha, genera las alertas de
        atraso y calcula con un modelo el riesgo de cada pedido. Guarda tres archivos en <code>datalake/oro</code>.</p></div>
      <div class="futuro"><div class="paso">03 · PRÓXIMA FASE</div><h4>Consumo publicado</h4>
        <p>Dashboard gerencial y API de pedidos publicados sobre la capa oro, para el portal de clientes y el CRM,
        con alertas enviadas automáticamente y el modelo reentrenado con vendedor, transportista y distancia.</p></div>
    </div>""")
