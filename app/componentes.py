"""Sistema visual de la presentación: paleta, estilos, bloques HTML y formato de gráficos."""
from html import escape

import streamlit as st

P = {
    "tinta": "#16202A",
    "texto": "#2B3640",
    "tenue": "#5B6672",
    "suave": "#8A949E",
    "regla": "#E3E1DC",
    "regla_fina": "#EEECE8",
    "papel": "#FAFAF8",
    "panel": "#FFFFFF",
    "acento": "#1D4E89",
    "acento_suave": "#E9EFF7",
    "alerta": "#B5562B",
    "alerta_suave": "#F7ECE5",
    "ok": "#2F6B4F",
    "neutro": "#C3CBD3",
}
FUENTE = "IBM Plex Sans, Segoe UI, sans-serif"
MONO = "IBM Plex Mono, Consolas, monospace"
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&display=swap');
:root {{
  --tinta:{P['tinta']}; --texto:{P['texto']}; --tenue:{P['tenue']}; --suave:{P['suave']};
  --regla:{P['regla']}; --regla-fina:{P['regla_fina']}; --panel:{P['panel']};
  --acento:{P['acento']}; --acento-suave:{P['acento_suave']};
  --alerta:{P['alerta']}; --alerta-suave:{P['alerta_suave']}; --ok:{P['ok']};
  --mono:{MONO};
}}
[data-testid="stHeader"] {{ background: transparent; height: 0; }}
[data-testid="stMainBlockContainer"], .block-container {{
  padding-top: 1.6rem; padding-bottom: 2rem; max-width: 1320px;
}}
[data-testid="stTabs"] button p {{ font-size: 0.92rem; font-weight: 500; }}
[data-testid="stTabs"] [data-baseweb="tab-list"] {{ gap: 1.6rem; border-bottom: 1px solid var(--regla); }}
[data-testid="stWidgetLabel"] p {{ font-size: 0.72rem; letter-spacing: .08em; text-transform: uppercase;
  color: var(--tenue); font-weight: 500; }}

/* --- barra superior --- */
.ol-top {{ display:flex; gap:2rem; align-items:center; }}
.ol-regla {{ border-top:1px solid var(--tinta); margin-top:.2rem; }}
.ol-marca {{ font-size:.78rem; letter-spacing:.14em; text-transform:uppercase; color:var(--tinta); font-weight:600; }}
.ol-marca span {{ color:var(--suave); font-weight:400; margin-left:.6rem; letter-spacing:.06em; }}
.ol-estado {{ font-size:.78rem; color:var(--tenue); display:flex; gap:.5rem; align-items:center; }}
.ol-punto {{ width:7px; height:7px; border-radius:50%; display:inline-block; background:var(--ok); }}
.ol-punto.resp {{ background:#C9A227; }} .ol-punto.off {{ background:var(--alerta); }}

/* --- encabezado de slide --- */
.ol-slide-head {{ display:grid; grid-template-columns: 5.2rem 1fr; gap:0 1.2rem; margin:1.2rem 0 1.3rem; }}
.ol-num {{ font-family:var(--mono); font-size:2.6rem; line-height:1; color:var(--acento); font-weight:500; }}
.ol-eyebrow {{ font-size:.72rem; letter-spacing:.14em; text-transform:uppercase; color:var(--tenue); font-weight:500; }}
.ol-titulo {{ font-size:1.85rem; line-height:1.2; color:var(--tinta); font-weight:600; margin:.2rem 0 .4rem; }}
.ol-lede {{ font-size:1rem; color:var(--tenue); max-width:62rem; margin:0; }}

/* --- franja de indicadores --- */
.ol-kpis {{ display:grid; border-top:1px solid var(--regla); border-bottom:1px solid var(--regla); margin-bottom:1.4rem; }}
.ol-kpi {{ padding:.95rem 1.1rem .9rem; border-left:1px solid var(--regla); }}
.ol-kpi:first-child {{ border-left:none; padding-left:0; }}
.ol-kpi .lbl {{ font-size:.7rem; letter-spacing:.1em; text-transform:uppercase; color:var(--tenue); font-weight:500; }}
.ol-kpi .val {{ font-size:1.9rem; font-weight:600; color:var(--tinta); font-variant-numeric:tabular-nums;
  line-height:1.15; margin:.25rem 0 .2rem; }}
.ol-kpi .val small {{ font-size:.95rem; color:var(--tenue); font-weight:500; margin-left:.15rem; }}
.ol-kpi.alerta .val {{ color:var(--alerta); }}
.ol-kpi .src {{ font-family:var(--mono); font-size:.7rem; color:var(--suave); }}

/* --- diagrama del pipeline --- */
.ol-pipe {{ border-top:1px solid var(--tinta); }}
.ol-pipe-row {{ display:grid; grid-template-columns: 1.25fr 1.2fr .75fr 1.3fr .95fr; align-items:center;
  border-bottom:1px solid var(--regla); }}
.ol-pipe-row.head {{ font-size:.68rem; letter-spacing:.12em; text-transform:uppercase; color:var(--tenue);
  font-weight:500; padding:.55rem 0; border-bottom:1px solid var(--regla); }}
.ol-pipe-row.head > div {{ padding:0 .9rem; }}
.ol-pipe-row.head > div:first-child {{ padding-left:2.6rem; }}
.ol-pipe-row.fila > div {{ padding:.85rem .9rem; position:relative; }}
.ol-pipe-row.fila > div:not(:last-child)::after {{ content:"→"; position:absolute; right:-.35rem; top:50%;
  transform:translateY(-50%); color:var(--neutro, #C3CBD3); font-size:.85rem; }}
.ol-pipe-row.fila.sel {{ background:var(--acento-suave); box-shadow: inset 3px 0 0 var(--acento); }}
.ol-pipe-row.fila.dim {{ opacity:.72; }}
.ol-c1 {{ display:flex; gap:.8rem; align-items:baseline; }}
.ol-c1 .n {{ font-family:var(--mono); font-size:.75rem; color:var(--suave); width:1.1rem; }}
.ol-pp {{ font-size:.95rem; font-weight:500; color:var(--tinta); display:block; }}
.ol-ps {{ font-size:.78rem; color:var(--tenue); display:block; margin-top:.1rem; }}
.ol-med {{ display:flex; gap:3px; }}
.ol-med i {{ font-style:normal; font-family:var(--mono); font-size:.66rem; width:1.35rem; height:1.35rem;
  display:inline-flex; align-items:center; justify-content:center; border:1px solid var(--regla); color:var(--suave); }}
.ol-med i.on {{ background:var(--tinta); border-color:var(--tinta); color:#fff; }}
.ol-reg {{ text-align:right; }}
.ol-reg .num {{ font-family:var(--mono); font-size:1rem; color:var(--tinta); font-weight:500; }}
.ol-reg .org {{ font-size:.72rem; color:var(--tenue); display:flex; gap:.35rem; align-items:center; justify-content:flex-end; margin-top:.15rem; }}
.ol-leyenda {{ font-size:.74rem; color:var(--suave); margin-top:.55rem; display:flex; gap:1.2rem; }}
.ol-leyenda b {{ font-family:var(--mono); font-weight:500; color:var(--tenue); }}

/* --- fichas laterales --- */
.ol-ficha {{ border-top:1px solid var(--tinta); padding-top:.8rem; }}
.ol-ficha h3 {{ font-size:1.2rem; font-weight:600; color:var(--tinta); margin:.25rem 0 .45rem; }}
.ol-ficha p {{ font-size:.9rem; color:var(--texto); margin:0 0 .8rem; line-height:1.5; }}
.ol-sec {{ font-size:.68rem; letter-spacing:.12em; text-transform:uppercase; color:var(--tenue); font-weight:500;
  margin:1rem 0 .4rem; padding-top:.7rem; border-top:1px solid var(--regla); }}
.ol-dl {{ display:grid; grid-template-columns: 7.2rem 1fr; gap:.3rem .8rem; font-size:.86rem; margin:0 !important; padding:0 !important; }}
.ol-dl dt, .ol-dl dd {{ margin:0 !important; padding:0 !important; }}
.ol-dl dt {{ color:var(--tenue); font-weight:400; }} .ol-dl dd {{ color:var(--tinta); }}
.ol-lista {{ margin:0 !important; padding:0 !important; list-style:none; font-size:.86rem; color:var(--texto); }}
.ol-lista li {{ margin:0 !important; padding:.18rem 0 .18rem 1rem; position:relative; }}
.ol-lista li::before {{ content:""; position:absolute; left:0; top:.68rem; width:.45rem; height:1px; background:var(--tenue); }}
.ol-mono {{ font-family:var(--mono); font-size:.72rem; color:var(--texto); background:#F3F2EE; padding:.6rem .7rem;
  line-height:1.6; white-space:pre; overflow-x:auto; margin:0; border-left:2px solid var(--regla); }}
.ol-log {{ font-family:var(--mono); font-size:.72rem; color:var(--tenue); line-height:1.55; }}
.ol-log div {{ display:grid; grid-template-columns: 4.1rem 1fr; gap:.5rem; padding:.12rem 0; }}
.ol-log span {{ color:var(--suave); }}

/* --- franja de gobernanza --- */
.ol-gob {{ display:grid; grid-template-columns: repeat(5, 1fr); margin-top:1.6rem; border-top:1px solid var(--regla); }}
.ol-gob div {{ padding:.85rem 1rem 0 0; font-size:.82rem; color:var(--texto); line-height:1.45; }}
.ol-gob b {{ display:block; font-size:.68rem; letter-spacing:.12em; text-transform:uppercase; color:var(--acento);
  font-weight:600; margin-bottom:.25rem; }}

/* --- bloques de gráfico --- */
.ol-chart-t {{ font-size:1rem; font-weight:600; color:var(--tinta); margin:.2rem 0 0; }}
.ol-chart-s {{ font-size:.82rem; color:var(--tenue); margin:.15rem 0 0; }}
.ol-nota {{ font-size:.74rem; color:var(--suave); margin-top:.2rem; }}
.ol-nota code, .ol-chart-s code {{ font-family:var(--mono); font-size:.72rem; background:none; color:var(--tenue); padding:0; }}
.ol-comp {{ display:flex; gap:2.2rem; margin:.7rem 0 .2rem; }}
.ol-comp div {{ font-size:.78rem; color:var(--tenue); }}
.ol-comp b {{ display:block; font-size:1.6rem; font-weight:600; color:var(--tinta); font-variant-numeric:tabular-nums; }}
.ol-comp .alerta b {{ color:var(--alerta); }}

/* --- comentarios --- */
.ol-coments {{ display:grid; grid-template-columns: 1fr 1fr; gap:0 1.6rem; }}
.ol-coment {{ border-top:1px solid var(--regla); padding:.75rem 0 .8rem; }}
.ol-coment .meta {{ font-family:var(--mono); font-size:.7rem; color:var(--suave); display:flex; gap:.8rem; }}
.ol-coment .nota {{ color:#fff; background:var(--tenue); padding:0 .35rem; }}
.ol-coment .nota.n1, .ol-coment .nota.n2 {{ background:var(--alerta); }}
.ol-coment .nota.n5, .ol-coment .nota.n4 {{ background:var(--acento); }}
.ol-coment p {{ font-size:.88rem; color:var(--texto); margin:.35rem 0 0; line-height:1.45; }}

/* --- diagrama de arquitectura (slide 01) --- */
.ol-arq {{ margin:.2rem 0 0; }}
.ol-arq svg {{ width:100%; height:auto; display:block; font-family:{FUENTE}; }}
.ol-arq .cab {{ font-size:11.5px; letter-spacing:.12em; fill:var(--tenue); font-weight:500; }}
.ol-arq .cab-n {{ font-size:12px; fill:var(--acento); font-weight:600; font-family:{MONO}; }}
.ol-arq .nodo {{ fill:var(--panel); stroke:var(--regla); stroke-width:1; }}
.ol-arq .nodo.sel {{ stroke:var(--acento); stroke-width:1.5; }}
.ol-arq .bloque {{ fill:#F3F2EE; stroke:var(--regla); }}
.ol-arq .t1 {{ font-size:14px; fill:var(--tinta); font-weight:500; }}
.ol-arq .t2 {{ font-size:11.5px; fill:var(--tenue); }}
.ol-arq .tz {{ font-size:10px; letter-spacing:.12em; fill:var(--tinta); font-weight:600; }}
.ol-arq .num {{ font-size:13.5px; fill:var(--tinta); font-family:{MONO}; font-weight:500; }}
.ol-arq .via {{ fill:none; stroke:#CDD3D9; stroke-width:1.2; }}
.ol-arq .via.sel {{ stroke:var(--acento); stroke-width:1.8; stroke-dasharray:4 6;
  animation: ol-flujo 1.1s linear infinite; }}
.ol-arq .ok {{ fill:var(--ok); }} .ol-arq .resp {{ fill:#C9A227; }} .ol-arq .off {{ fill:var(--alerta); }}
@keyframes ol-flujo {{ to {{ stroke-dashoffset:-20; }} }}
@media (prefers-reduced-motion: reduce) {{ .ol-arq .via.sel {{ animation:none; stroke-dasharray:none; }} }}

.ol-arq .nodo.plan {{ fill:transparent; stroke:#B9C1C9; stroke-dasharray:3 3; }}
.ol-arq .t1.plan {{ fill:var(--tenue); font-weight:400; }}
.ol-arq .via.plan {{ stroke-dasharray:2 4; stroke:#D5DADF; }}
.ol-leyenda-arq {{ display:flex; gap:1.6rem; font-size:.76rem; color:var(--tenue); margin:.4rem 0 1.4rem; }}
.ol-leyenda-arq i {{ display:inline-block; width:22px; height:12px; vertical-align:-1px; margin-right:.45rem;
  border:1px solid var(--regla); background:var(--panel); }}
.ol-leyenda-arq i.plan {{ border:1px dashed #9AA3AC; background:transparent; }}
.ol-leyenda-arq i.sel {{ border:1.5px solid var(--acento); }}

/* --- ficha horizontal de consumo (slide 02) --- */
.ol-fh {{ display:grid; grid-template-columns: 1.3fr 1fr 1fr 1fr; border-top:1px solid var(--tinta);
  border-bottom:1px solid var(--regla); margin:.6rem 0 1.1rem; }}
.ol-fh > div {{ padding:.7rem 1rem .75rem 0; }}
.ol-fh b {{ display:block; font-size:.66rem; letter-spacing:.12em; text-transform:uppercase; color:var(--tenue);
  font-weight:500; margin-bottom:.2rem; }}
.ol-fh span {{ font-size:.9rem; color:var(--tinta); }}
.ol-fh .preg {{ font-size:1rem; font-weight:500; }}

/* --- pedido integrado (slide 02) --- */
.ol-tl {{ display:grid; grid-template-columns: repeat(5, 1fr); margin:.4rem 0 1rem; }}
.ol-tl div {{ border-top:2px solid var(--regla); padding:.55rem .6rem 0 0; position:relative; }}
.ol-tl div.ok {{ border-top-color:var(--acento); }}
.ol-tl div.tarde {{ border-top-color:var(--alerta); }}
.ol-tl div::before {{ content:""; position:absolute; top:-6px; left:0; width:10px; height:10px; border-radius:50%;
  background:var(--panel); border:2px solid var(--regla); }}
.ol-tl div.ok::before {{ border-color:var(--acento); background:var(--acento); }}
.ol-tl div.tarde::before {{ border-color:var(--alerta); background:var(--alerta); }}
.ol-tl b {{ display:block; font-size:.66rem; letter-spacing:.1em; text-transform:uppercase; color:var(--tenue); font-weight:500; }}
.ol-tl span {{ font-family:var(--mono); font-size:.82rem; color:var(--tinta); }}
.ol-mini {{ display:grid; grid-template-columns: repeat(4, 1fr); gap:0; border-top:1px solid var(--regla); }}
.ol-mini > div {{ padding:.75rem 1rem .8rem 0; border-right:1px solid var(--regla); margin-right:1rem; }}
.ol-mini > div:last-child {{ border-right:none; }}
.ol-mini b {{ display:block; font-size:.66rem; letter-spacing:.12em; text-transform:uppercase; color:var(--tenue); font-weight:500; }}
.ol-mini .v {{ font-size:1.35rem; font-weight:600; color:var(--tinta); font-variant-numeric:tabular-nums; margin:.2rem 0 .1rem; }}
.ol-mini .v.alerta {{ color:var(--alerta); }}
.ol-mini small {{ font-size:.74rem; color:var(--tenue); display:block; line-height:1.4; }}
.ol-mini .src {{ font-family:var(--mono); font-size:.68rem; color:var(--suave); margin-top:.3rem; }}
.ol-mini .pend .v {{ font-size:.95rem; font-weight:500; color:var(--tenue); }}

/* --- franja de materialización (slide 02) --- */
.ol-mat {{ display:grid; grid-template-columns: repeat(3, 1fr); margin-top:1.8rem; border-top:1px solid var(--tinta); }}
.ol-mat > div {{ padding:.9rem 1.4rem 0 0; position:relative; }}
.ol-mat .paso {{ font-family:var(--mono); font-size:.72rem; color:var(--acento); }}
.ol-mat h4 {{ font-size:1rem; font-weight:600; color:var(--tinta); margin:.15rem 0 .35rem; }}
.ol-mat p {{ font-size:.84rem; color:var(--texto); line-height:1.5; margin:0; }}
.ol-mat > div.futuro .paso {{ color:var(--suave); }}

/* --- embudo de calidad (slide 01) --- */
.ol-embudo {{ display:grid; grid-template-columns: 1fr 15rem; gap:0 2.4rem; align-items:end;
  border-top:1px solid var(--regla); border-bottom:1px solid var(--regla); padding:.9rem 0 1rem; margin:1rem 0 1.6rem; }}
.ol-emb-fila {{ display:grid; grid-template-columns: 9.5rem 1fr 7.5rem; align-items:center; gap:1rem; padding:.22rem 0; }}
.ol-emb-fila .lbl {{ font-size:.7rem; letter-spacing:.1em; text-transform:uppercase; color:var(--tenue); font-weight:500; }}
.ol-emb-fila .barra {{ height:10px; background:var(--regla-fina); position:relative; }}
.ol-emb-fila .barra i {{ position:absolute; left:0; top:0; bottom:0; background:var(--tinta); }}
.ol-emb-fila.desc .barra i {{ background:var(--alerta); }}
.ol-emb-fila.dest .barra i {{ background:var(--acento); }}
.ol-emb-fila .val {{ font-family:var(--mono); font-size:.95rem; color:var(--tinta); text-align:right; font-weight:500; }}
.ol-emb-fila.desc .val {{ color:var(--alerta); }}
.ol-emb-nota {{ font-size:.76rem; color:var(--tenue); padding-left:10.5rem; margin-top:.25rem; }}
.ol-emb-meta {{ font-size:.8rem; color:var(--tenue); line-height:1.7; border-left:1px solid var(--regla); padding-left:1.2rem; }}
.ol-emb-meta b {{ display:block; font-size:.68rem; letter-spacing:.12em; text-transform:uppercase; color:var(--tenue); font-weight:500; }}
.ol-emb-meta span {{ font-family:var(--mono); color:var(--tinta); font-size:.9rem; }}

/* --- pie --- */
.ol-pie {{ display:flex; justify-content:space-between; font-size:.74rem; color:var(--suave);
  border-top:1px solid var(--regla); padding-top:.7rem; margin-top:1.8rem; }}
.ol-pie b {{ font-family:var(--mono); color:var(--tinta); font-weight:500; }}
</style>
"""


def inyectar_estilos():
    st.html(CSS)


# ----------------------------------------------------------------- formato
def miles(n):
    return f"{int(n):,}".replace(",", ".")


def dec(x, d=1):
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def pct(x, d=1):
    return dec(100 * x, d)


def mes_corto(ts):
    return f"{MESES[ts.month - 1]} {ts.year}"


def dia_corto(ts):
    return f"{ts.day} {MESES[ts.month - 1]}"


def eje_meses(fig, meses, cada=2, **kwargs):
    """Etiquetas de mes en español (Plotly no trae el idioma español en Streamlit)."""
    marcas = list(meses)[::cada]
    textos = [f"{MESES[m.month - 1]}<br>{m.year}" if (i == 0 or m.month <= cada) else MESES[m.month - 1]
              for i, m in enumerate(marcas)]
    fig.update_xaxes(tickvals=marcas, ticktext=textos, **kwargs)


def eje_dias(fig, dias, **kwargs):
    marcas = list(dias)
    fig.update_xaxes(tickvals=marcas, ticktext=[dia_corto(d) for d in marcas], **kwargs)


# ----------------------------------------------------------------- bloques HTML
def punto(origen):
    clase = {"motor": "", "respaldo": "resp"}.get(origen, "off")
    return f'<span class="ol-punto {clase}"></span>'


def barra_superior(estado):
    en_linea = sum(1 for e in estado.values() if e["origen"] == "motor")
    origen = "motor" if en_linea == 5 else "respaldo"
    texto = "5 de 5 motores en línea" if en_linea == 5 else f"{en_linea} de 5 motores en línea · resto desde capa plata"
    st.html(f"""
    <div class="ol-top">
      <div class="ol-marca">Olist · Logística de última milla<span>Ecosistema Big Data</span></div>
      <div class="ol-estado">{punto(origen)} {texto}</div>
    </div>""")


def encabezado_slide(numero, seccion, titulo, lede):
    st.html(f"""
    <div class="ol-slide-head">
      <div class="ol-num">{numero}</div>
      <div>
        <div class="ol-eyebrow">{escape(seccion)}</div>
        <div class="ol-titulo">{escape(titulo)}</div>
        <p class="ol-lede">{escape(lede)}</p>
      </div>
    </div>""")


def franja_kpis(kpis):
    """kpis: lista de dicts {lbl, val, unidad?, src, alerta?}."""
    celdas = ""
    for k in kpis:
        clase = "ol-kpi alerta" if k.get("alerta") else "ol-kpi"
        unidad = "<small>%s</small>" % k["unidad"] if k.get("unidad") else ""
        celdas += (
            f'<div class="{clase}"><div class="lbl">{escape(k["lbl"])}</div>'
            f'<div class="val">{k["val"]}{unidad}</div>'
            f'<div class="src">{escape(k["src"])}</div></div>'
        )
    st.html(f'<div class="ol-kpis" style="grid-template-columns:repeat({len(kpis)},1fr)">{celdas}</div>')


def titulo_grafico(titulo, subtitulo=""):
    st.html(f'<div class="ol-chart-t">{escape(titulo)}</div>'
            + (f'<div class="ol-chart-s">{subtitulo}</div>' if subtitulo else ""))


def nota(texto):
    st.html(f'<div class="ol-nota">{texto}</div>')


def ficha_consumo(consumidor, pregunta, motor, consulta, frecuencia, salida):
    st.html(f"""
    <div class="ol-ficha">
      <div class="ol-eyebrow">Ficha de consumo</div>
      <h3>{escape(consumidor)}</h3>
      <p>{escape(pregunta)}</p>
      <dl class="ol-dl">
        <dt>Motor</dt><dd>{escape(motor)}</dd>
        <dt>Frecuencia</dt><dd>{escape(frecuencia)}</dd>
        <dt>Entrega</dt><dd>{escape(salida)}</dd>
      </dl>
      <div class="ol-sec">Consulta</div>
      <pre class="ol-mono">{escape(consulta)}</pre>
    </div>""")


def pie(pagina, total):
    st.html(f"""
    <div class="ol-pie">
      <div>Fuentes: Olist (Kaggle) · Open-Meteo Archive · Banco Central do Brasil (PTAX) &nbsp;·&nbsp; Taller de Big Data, Tarea 02</div>
      <div><b>{pagina:02d}</b> / {total:02d}</div>
    </div>""")


# ----------------------------------------------------------------- gráficos
def estilo_figura(fig, alto=360, leyenda=True):
    fig.update_layout(
        height=alto,
        margin=dict(l=8, r=8, t=30 if leyenda else 8, b=8),
        font=dict(family=FUENTE, size=12, color=P["tenue"]),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        hoverlabel=dict(bgcolor="white", bordercolor=P["regla"], font=dict(family=FUENTE, color=P["tinta"], size=12)),
        legend=dict(orientation="h", x=0, y=1.02, yanchor="bottom", title=None, font=dict(size=12, color=P["texto"])),
        showlegend=leyenda,
        bargap=0.28,
    )
    fig.update_xaxes(showgrid=False, linecolor=P["regla"], ticks="outside", tickcolor=P["regla"], ticklen=4,
                     tickfont=dict(color=P["tenue"]), automargin=True)
    fig.update_yaxes(gridcolor=P["regla_fina"], zeroline=False, showline=False, tickfont=dict(color=P["suave"]),
                     automargin=True)
    return fig


def grafico(fig, key=None):
    st.plotly_chart(fig, theme=None, width="stretch", key=key,
                    config={"displayModeBar": False, "locale": "es"})
