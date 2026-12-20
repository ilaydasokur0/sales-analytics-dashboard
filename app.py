import pandas as pd
import streamlit as st

import services.analysis as sa
from components.detail import render_detail
from components.sidebar import apply_sidebar_filters
from components.summary import render_summary
from services.dashboard_data import get_month_comparison_frames
from services.metrics import build_view_model
from styles import load_css

st.set_page_config(
    page_title="Satış Analiz Dashboard",
    page_icon="📊",
    initial_sidebar_state="expanded",
    layout="wide",
)
load_css()


@st.cache_data(show_spinner=False)
def get_sales_data():
    return sa.load_data()


try:
    sales_df = get_sales_data()
except (FileNotFoundError, KeyError, pd.errors.ParserError) as error:
    st.error(f"Veri dosyaları yüklenemedi: {error}")
    st.stop()

# ---------------- FİLTRELER ---------------- #
filtered_df, active_filters = apply_sidebar_filters(sales_df)

current_df, previous_df, comparison_enabled, current_period, previous_period = get_month_comparison_frames(
    sales_df, active_filters
)

if "metric" not in st.session_state:
    st.session_state["metric"] = "Ciro"
if "view" not in st.session_state:
    st.session_state["view"] = "Özet"

# Segment kontrolü boş bırakılamasın: seçim kaldırılırsa önceki değere dön
for key, default in (("metric", "Ciro"), ("view", "Özet")):
    if st.session_state.get(key) is None:
        st.session_state[key] = st.session_state.get(f"_{key}_last", default)
    st.session_state[f"_{key}_last"] = st.session_state[key]

vm = build_view_model(
    sales_df, active_filters, current_df, previous_df, comparison_enabled,
    current_period, previous_period, metric=st.session_state["metric"],
)

# ---------------- BAŞLIK ---------------- #
with st.container(key="page_head", horizontal=True, vertical_alignment="center"):
    st.markdown(
        f'<div class="page-title"><div class="page-h1">Satış Analiz Dashboard</div>'
        f'<div class="page-sub">{vm["title_period"]}</div></div>',
        unsafe_allow_html=True,
    )
    st.segmented_control("Ölçü", ["Ciro", "Kilogram"], key="metric", label_visibility="collapsed")
    st.segmented_control("Görünüm", ["Özet", "Detay"], key="view", label_visibility="collapsed")

if current_df.empty:
    st.warning("Seçilen filtrelerde veri bulunamadı. Filtreleri genişletip tekrar deneyin.")
    st.stop()

if st.session_state["view"] == "Detay":
    render_detail(vm)
else:
    render_summary(vm)
