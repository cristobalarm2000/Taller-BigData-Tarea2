"""Presentación del ecosistema Big Data de Olist (3 slides interactivas).

Ejecutar desde la raíz del repositorio:
    py -m streamlit run app/presentacion.py
"""
import streamlit as st

st.set_page_config(
    page_title="Olist · Ecosistema Big Data",
    page_icon=":material/hub:",
    layout="wide",
    initial_sidebar_state="collapsed",
)

import componentes as ui  # noqa: E402  (después de set_page_config)
import datos  # noqa: E402
import slide_consumo  # noqa: E402
import slide_ecosistema  # noqa: E402
import slide_gobernanza  # noqa: E402

SLIDES = [
    ("01  Ecosistema", slide_ecosistema.render),
    ("02  Consumo", slide_consumo.render),
    ("03  Gobernanza", slide_gobernanza.render),
]
NOMBRES = [s[0] for s in SLIDES]


def ir_a(indice):
    st.session_state["nav"] = NOMBRES[indice]


ui.inyectar_estilos()
# Permite abrir una slide directamente: http://localhost:8501/?slide=2
if "nav" not in st.session_state:
    pedida = st.query_params.get("slide", "1")
    st.session_state["nav"] = NOMBRES[int(pedida) - 1] if pedida in ("1", "2", "3") else NOMBRES[0]

marca, nav = st.columns([2, 1.2], vertical_alignment="center")
with marca:
    ui.barra_superior(datos.estado_motores())
with nav:
    st.segmented_control("Diapositiva", NOMBRES, key="nav", label_visibility="collapsed", width="stretch")
st.html('<div class="ol-regla"></div>')

# Si se vuelve a pulsar la opción activa, el control queda vacío: se conserva la última slide
actual = NOMBRES.index(st.session_state["nav"]) if st.session_state["nav"] else st.session_state.get("_ultima", 0)
st.session_state["_ultima"] = actual

SLIDES[actual][1]()

ui.pie(actual + 1, len(SLIDES))
a, _, b = st.columns([1, 4, 1])
with a:
    st.button("← Anterior", on_click=ir_a, args=(actual - 1,), disabled=actual == 0, width="stretch")
with b:
    st.button("Siguiente →", on_click=ir_a, args=(actual + 1,), disabled=actual == len(SLIDES) - 1,
              width="stretch", type="primary")
