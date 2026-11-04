"""Slide 03: gobernanza medida sobre los datos reales (catálogo, calidad, seguridad y control).

Lee los JSON que deja el notebook 5_gobernanza.ipynb en datalake/gobernanza/ (no recalcula nada: muestra lo verificado).
Estructura: franja de 4 indicadores → selector de pilar → detalle interactivo del pilar elegido.
"""
from html import escape

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import componentes as ui
import datos
from componentes import P

PILARES = {
    "Catálogo": "¿Qué datos tenemos, dónde están y quién responde por ellos?",
    "Calidad": "¿Podemos confiar en los datos? Cada control tiene un umbral.",
    "Seguridad": "¿Quién puede entrar y qué información sensible hay expuesta?",
    "Control": "¿Qué se ejecutó, cuándo y se puede rastrear hasta el archivo original?",
}
COLOR_ESTADO = {"OK": P["acento"], "ALERTA": P["alerta"], "INFO": P["tenue"]}


def _estilo_estado(tabla):
    """Pinta la columna Estado según el resultado del control."""
    return tabla.style.map(lambda v: f"color:{COLOR_ESTADO.get(v, P['tinta'])};font-weight:600", subset=["Estado"])


def _tabla_controles(controles, clave):
    """Tabla de controles con filtro por estado; devuelve nada (dibuja en pantalla)."""
    df = pd.DataFrame(controles).rename(columns={"dimension": "Dimensión", "objeto": "Objeto", "control": "Control",
                                                 "estado": "Estado", "valor": "Valor", "esperado": "Esperado",
                                                 "detalle": "Detalle"})
    df["Valor"] = df["Valor"].astype(str)
    df["Esperado"] = df["Esperado"].astype(str)
    c1, c2 = st.columns([1.4, 1], vertical_alignment="bottom")
    with c1:
        dimensiones = sorted(df["Dimensión"].unique())
        elegidas = st.pills("Dimensión", dimensiones, selection_mode="multi", default=dimensiones, key=f"dim_{clave}")
    with c2:
        solo = st.toggle("Solo lo que no está en OK", key=f"solo_{clave}")
    f = df[df["Dimensión"].isin(elegidas or dimensiones)]
    if solo:
        f = f[f["Estado"] != "OK"]
    st.caption(f"{len(f)} de {len(df)} controles")
    st.dataframe(_estilo_estado(f), hide_index=True, width="stretch", height=min(430, 38 + 35 * max(len(f), 1)))


# ----------------------------------------------------------------- pilares
def _catalogo(cat):
    ids = {d["id"]: d for d in cat["datasets"]}
    nombre = st.selectbox("Conjunto de datos", list(ids), format_func=lambda i: f"{ids[i]['nombre']} · {ids[i]['motor']}",
                          key="gob_dataset")
    d = ids[nombre]
    izq, der = st.columns([1, 1.7], gap="large")
    with izq:
        st.html(f"""<div class="ol-ficha">
          <div class="ol-eyebrow">Ficha del conjunto</div><h3>{escape(d['nombre'])}</h3>
          <dl class="ol-dl">
            <dt>Ubicación</dt><dd>{escape(d['ubicacion'])}</dd>
            <dt>Registros</dt><dd>{ui.miles(d['registros'])}</dd>
            <dt>Responsable de negocio</dt><dd>{escape(d['responsable_negocio'])}</dd>
            <dt>Responsable técnico</dt><dd>{escape(d['responsable_tecnico'])}</dd>
            <dt>Clasificación</dt><dd>{escape(d['clasificacion'])}</dd>
            <dt>Datos personales</dt><dd>{escape(d['datos_personales'])}</dd>
            <dt>Frecuencia</dt><dd>{escape(d['frecuencia'])}</dd>
            <dt>Retención</dt><dd>{escape(d['retencion_propuesta'])}</dd>
          </dl></div>""")
    with der:
        campos = pd.DataFrame(d["campos"])
        n_doc = int(campos["documentado"].sum())
        ui.titulo_grafico("Diccionario de campos", f"{n_doc} de {len(campos)} campos documentados · "
                          "el catálogo se arma desde el motor real y se compara con el diccionario escrito")
        solo = st.toggle("Mostrar solo campos sin documentar", key="gob_sin_doc")
        vista = campos[~campos["documentado"]] if solo else campos
        vista = vista.assign(Documentado=vista["documentado"].map({True: "sí", False: "NO"}))
        vista = vista[["campo", "tipo", "descripcion", "Documentado"]].rename(
            columns={"campo": "Campo", "tipo": "Tipo", "descripcion": "Descripción"})
        if vista.empty:
            ui.nota("Todos los campos de este conjunto están documentados.")
        else:
            st.dataframe(vista, hide_index=True, width="stretch", height=min(400, 38 + 35 * len(vista)))
        if d["sin_documentar"] or d["documentado_inexistente"]:
            ui.nota(f"Sin documentar: {escape(', '.join(d['sin_documentar']) or '—')} · Documentados que ya no existen: "
                    f"{escape(', '.join(d['documentado_inexistente']) or '—')}")


def _calidad(cal):
    izq, der = st.columns([1, 2], gap="large")
    with izq:
        ui.titulo_grafico("Calidad por dimensión", "% de controles que cumplen su umbral")
        dims = cal["por_dimension_pct"]
        fig = go.Figure(go.Bar(y=list(dims), x=list(dims.values()), orientation="h",
                               marker_color=[P["acento"] if v >= 100 else P["alerta"] for v in dims.values()],
                               text=[f"{v:.0f}%" for v in dims.values()], textposition="outside",
                               textfont=dict(family=ui.FUENTE, size=13, color=P["tinta"]),
                               hovertemplate="%{y}: %{x:.1f}%<extra></extra>"))
        ui.estilo_figura(fig, alto=250, leyenda=False)
        fig.update_xaxes(range=[0, 118], ticksuffix="%")
        fig.update_yaxes(autorange="reversed", gridcolor="rgba(0,0,0,0)")
        ui.grafico(fig, key="g_calidad")
        por_obj = pd.DataFrame(cal["controles"]).groupby("objeto")["estado"].apply(lambda s: f"{(s == 'OK').sum()}/{len(s)}")
        filas = "".join(f"<dt>{escape(o)}</dt><dd>{v} en OK</dd>" for o, v in por_obj.items())
        st.html(f'<div class="ol-sec" style="margin-top:.4rem">Por motor</div><dl class="ol-dl" style="grid-template-columns:11rem 1fr">{filas}</dl>')
    with der:
        ui.titulo_grafico("Controles medidos", f"{len(cal['controles'])} controles · incluye la capa oro (Data Lake · oro)")
        _tabla_controles(cal["controles"], "cal")


def _seguridad(seg):
    izq, der = st.columns([2.2, 1], gap="large")
    with izq:
        ui.titulo_grafico("Controles de seguridad", "secretos, red, autenticación y datos personales · comprobados automáticamente")
        _tabla_controles(seg["controles"], "seg")
    with der:
        pii = seg["pii_comentarios"]
        filas = "".join(f"<dt>{escape(k)}</dt><dd>{v} comentarios</dd>" for k, v in pii.items())
        st.html(f"""<div class="ol-ficha"><div class="ol-eyebrow">Datos personales en reseñas</div>
          <h3>Búsqueda en los comentarios</h3>
          <dl class="ol-dl" style="grid-template-columns:8rem 1fr">{filas}</dl></div>""")
        ui.nota("Los teléfonos detectados se ven hoy en el buscador de comentarios de la slide 02. Siguiente paso: "
                "enmascararlos. Brechas aceptadas en este MVP: una sola cuenta administradora y sin cifrado TLS.")


def _control(con):
    ejecs = pd.DataFrame(con["historial"])
    fechas = sorted(ejecs["ejecucion"].unique(), reverse=True)
    izq, der = st.columns([1.5, 1], gap="large")
    with izq:
        eleg = st.selectbox("Ejecución del pipeline", fechas, key="gob_ejec")
        det = ejecs[ejecs["ejecucion"] == eleg]
        ui.titulo_grafico("Flujos de esa ejecución", "leídas → descartadas → cargadas, según el log de auditoría")
        tabla = det[["flujo", "estado", "leidas", "descartadas", "cargadas", "duracion_s", "errores"]].rename(columns={
            "flujo": "Flujo", "estado": "Estado", "leidas": "Leídas", "descartadas": "Descartadas",
            "cargadas": "Cargadas", "duracion_s": "Duración (s)", "errores": "Errores"})
        st.dataframe(_estilo_estado(tabla), hide_index=True, width="stretch")
        ui.titulo_grafico("Controles de ejecución y trazabilidad", "idempotencia, lotes, manifiesto MD5 y errores")
        _tabla_controles(con["controles"], "con")
    with der:
        lote = pd.DataFrame(con["lotes_pedidos"])
        ult = lote.iloc[-1]
        st.html(f"""<div class="ol-ficha"><div class="ol-eyebrow">Trazabilidad de un pedido</div>
          <h3>Del warehouse al archivo crudo</h3>
          <dl class="ol-dl" style="grid-template-columns:6.5rem 1fr">
            <dt>id_lote</dt><dd>{escape(str(ult['id_lote']))}</dd>
            <dt>Archivo bronce</dt><dd style="word-break:break-all">{escape(ult['archivo_bronce'])}</dd>
            <dt>Cargado</dt><dd>{escape(str(ult['fecha_carga']))}</dd>
            <dt>Filas</dt><dd>{ui.miles(ult['filas'])}</dd>
          </dl></div>""")
        ui.nota(f"{len(lote)} lotes de pedidos cargados. Cada fila del warehouse (y de la capa oro) guarda su "
                "<code>id_lote</code>, que coincide con el nombre del archivo en bronce.")


# ----------------------------------------------------------------- slide
def render():
    ui.encabezado_slide(
        "03", "Gobernanza", "Catálogo, calidad, seguridad y control",
        "La gobernanza se mide: cada pilar se verifica con código sobre los datos reales y deja su resultado en "
        "datalake/gobernanza. Elija un pilar para ver el detalle.",
    )
    g = {n: datos.gobernanza(n) for n in ("resumen", "catalogo", "calidad", "seguridad", "control")}
    if any(v is None for v in g.values()):
        ui.nota("Todavía no hay resultados de gobernanza. Ejecute el notebook <code>5_gobernanza.ipynb</code> "
                "(Run All) o: <code>py -m jupyter nbconvert --to notebook --execute --inplace 5_gobernanza.ipynb</code>")
        return
    res = g["resumen"]
    sec = res["seguridad"]
    ui.franja_kpis([
        {"lbl": "Catálogo documentado", "val": ui.dec(res["catalogo"]["cobertura_documentacion_pct"], 0), "unidad": "%",
         "src": f"{res['catalogo']['campos_en_motor']} campos · {res['catalogo']['conjuntos']} conjuntos"},
        {"lbl": "Calidad", "val": ui.dec(res["calidad"]["puntaje_global_pct"], 1), "unidad": "%",
         "src": f"{res['calidad']['ok']} de {res['calidad']['controles']} controles en OK",
         "alerta": res["calidad"]["alertas"] > 0},
        {"lbl": "Seguridad", "val": f"{sec['OK']}/{sec['controles']}", "unidad": "OK",
         "src": f"{sec['ALERTA']} alerta · {sec['INFO']} brechas aceptadas", "alerta": sec["ALERTA"] > 0},
        {"lbl": "Control", "val": str(res["control"]["ejecuciones"]), "unidad": "ejecuciones",
         "src": f"{res['control']['ok']} de {res['control']['controles']} controles en OK"},
    ])
    pilar = st.segmented_control("Pilar de gobernanza", list(PILARES), default="Catálogo", key="pilar_gob") or "Catálogo"
    st.html(f'<div class="ol-nota" style="margin:.2rem 0 .8rem"><b>{pilar}:</b> {PILARES[pilar]}</div>')
    {"Catálogo": lambda: _catalogo(g["catalogo"]), "Calidad": lambda: _calidad(g["calidad"]),
     "Seguridad": lambda: _seguridad(g["seguridad"]), "Control": lambda: _control(g["control"])}[pilar]()
    ui.nota(f"Verificación generada el {escape(res['generado_en'].replace('T', ' '))} · se vuelve a medir ejecutando "
            "5_gobernanza.ipynb. Los hallazgos (por ejemplo, 1,37 % de pedidos con fechas incoherentes) se reportan, no se ocultan.")
