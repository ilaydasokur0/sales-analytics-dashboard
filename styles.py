import streamlit as st

# Renkler: lacivert #0A2B47, zemin #E7EEF6, vurgu (teal) #00A8B5
CSS = """
<style>
:root {
    --bg: #E7EEF6;
    --navy: #0A2B47;
    --accent: #00A8B5;
    --accent-dark: #00838D;
    --ink: #0A2B47;
    --muted: #5B6F82;
    --line: rgba(10, 43, 71, 0.09);
    --down: #C2474F;
}

html, body, .stApp, [data-testid="stMarkdownContainer"], [data-testid="stMarkdownContainer"] *,
.stButton p, [data-testid="stButtonGroup"] p, .stSelectbox input, .stSelectbox label p {
    font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif !important;
}
[data-testid="stMarkdownContainer"] { margin-bottom: 0 !important; }
.stApp { background: var(--bg); color: var(--ink); }
header[data-testid="stHeader"], div[data-testid="stToolbar"], div[data-testid="stDecoration"],
div[data-testid="stStatusWidget"], footer { display: none !important; }

/* ---------- Ana alan ---------- */
[data-testid="stMainBlockContainer"], .block-container {
    max-width: none !important;
    padding: 18px 24px 12px !important;
}
[data-testid="stMain"] [data-testid="stVerticalBlock"] { gap: 12px; }
[data-testid="stMain"] [data-testid="stHorizontalBlock"] { gap: 12px; }
[data-testid="stMain"] .stMarkdown p { margin: 0; }
[data-testid="stMarkdownContainer"] { line-height: normal; }
.element-container:has(> .stMarkdown:empty) { display: none; }

/* Başlık satırı */
.st-key-page_head { align-items: center; gap: 10px; }
.st-key-page_head > div:first-child { flex: 1 1 auto !important; width: auto !important; min-width: 0; }
.page-title { display: flex; align-items: center; gap: 16px; flex-wrap: wrap; }
.page-h1 { font-size: 22px; font-weight: 700; color: var(--navy); letter-spacing: -0.01em; line-height: 1.3; }
.page-sub { font-size: 13.5px; color: var(--muted); }

/* Segment kontrolleri (Ciro/Kilogram, Özet/Detay) */
.st-key-metric, .st-key-view { width: auto !important; flex: none !important; }
.st-key-metric [data-testid="stButtonGroup"], .st-key-view [data-testid="stButtonGroup"] {
    background: #fff; border: 1px solid var(--line); border-radius: 10px; padding: 3px; gap: 4px;
}
.st-key-metric button, .st-key-view button {
    border: none !important; border-radius: 8px !important; background: transparent !important;
    color: var(--muted) !important; min-height: 0 !important; padding: 6px 13px !important;
    font-size: 13px !important; box-shadow: none !important;
}
.st-key-metric button p, .st-key-view button p { font-size: 13px !important; }
.st-key-metric button[aria-checked="true"] { background: var(--bg) !important; color: var(--navy) !important; font-weight: 600 !important; }
.st-key-view button[aria-checked="true"] { background: var(--navy) !important; color: #fff !important; font-weight: 600 !important; }
.st-key-metric button[aria-checked="true"] p, .st-key-view button[aria-checked="true"] p { font-weight: 600 !important; }

/* ---------- Kartlar ---------- */
.card, .st-key-card_customers, .st-key-card_cities {
    background: #fff; border-radius: 14px; border: 1px solid var(--line); padding: 14px 18px; min-width: 0;
}
.st-key-card_customers, .st-key-card_cities { gap: 0 !important; }
.card-head { display: flex; justify-content: space-between; align-items: baseline; gap: 12px; margin-bottom: 8px; }
.card-title { font-size: 14.5px; font-weight: 650; color: var(--ink); line-height: 1.3; }
.card-sub { font-size: 12px; color: var(--muted); }
.card-note { margin: 8px 0 0 !important; font-size: 12.5px !important; color: var(--muted); line-height: 1.45 !important; }
.muted { color: var(--muted); }
.empty { font-size: 13px; color: var(--muted); padding: 12px 0; }
.nowrap { white-space: nowrap; }

.grid4 { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; }
.grid3 { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; }
.grid-3-2 { display: grid; grid-template-columns: minmax(0, 3fr) minmax(0, 2fr); gap: 12px; }

/* Özet kutusu */
.insight { display: grid; grid-template-columns: 170px repeat(3, minmax(0, 1fr)); gap: 18px; align-items: start;
           font-size: 13px; line-height: 1.45; color: var(--ink); }
.insight-title { font-size: 14.5px; font-weight: 650; }

/* KPI kartları */
.kpi { min-width: 0; background: #fff; border-radius: 14px; border: 1px solid var(--line);
       border-top: 3px solid var(--navy); padding: 12px 16px; }
.kpi-label { display: flex; align-items: center; font-size: 12.5px; color: var(--muted); margin-bottom: 4px; }
.kpi-value { display: flex; align-items: baseline; gap: 5px; }
.kpi-value .num { font-size: 26px; font-weight: 650; color: var(--ink); letter-spacing: -0.01em;
                  font-variant-numeric: tabular-nums; line-height: 1.15; }
.kpi-value .unit { font-size: 13px; color: var(--muted); }
.kpi-compare { margin-top: 6px; font-size: 12.5px; color: var(--muted); font-variant-numeric: tabular-nums;
               white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.kpi-extra { margin-top: 2px; font-size: 12px; color: var(--muted); }
.delta { font-weight: 600; }
.info { display: inline-flex; align-items: center; justify-content: center; width: 15px; height: 15px;
        border-radius: 50%; border: 1px solid #9AABBC; color: #7A8A99; font-size: 10px; font-weight: 700;
        margin-left: 6px; cursor: help; font-family: Georgia, serif; font-style: italic; }

/* Sparkline kartları */
.spark-card { padding: 14px 18px 12px; }
.spark-card .kpi-label { margin-bottom: 6px; }
.spark-head { display: flex; justify-content: space-between; align-items: baseline; gap: 12px; flex-wrap: wrap; }
.spark-head .kpi-compare { margin-top: 0; }
.spark-wrap { margin-top: 10px; }
.spark { width: 100%; height: auto; display: block; }
.spark-axis { display: flex; justify-content: space-between; font-size: 11px; color: var(--muted); margin-top: 2px; }

/* Trend grafiği */
.trend { width: 100%; height: auto; display: block; }

/* Yatay çubuk listeleri */
.bar-list { display: flex; flex-direction: column; gap: 7px; }
.bar-list.dense { gap: 5px; }
.bar-row { display: grid; grid-template-columns: 112px minmax(0, 1fr) 86px; align-items: center; gap: 10px; font-size: 13px; }
.bar-name { color: var(--ink); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.bar-track { height: 10px; background: #EEF2F7; border-radius: 3px; overflow: hidden; }
.bar-fill { display: block; height: 100%; border-radius: 3px; }
.bar-val { text-align: right; color: var(--ink); font-variant-numeric: tabular-nums; white-space: nowrap; }
.st-key-more_customers, .st-key-more_cities { margin-top: 8px; }
.st-key-more_customers button, .st-key-more_cities button {
    padding: 0 !important; min-height: 0 !important; color: var(--accent-dark) !important; font-weight: 600 !important;
}
.st-key-more_customers button p, .st-key-more_cities button p { font-size: 12.5px !important; font-weight: 600 !important; }

/* Şehir bazında değişim */
.div-list { display: flex; flex-direction: column; gap: 7px; }
.div-row { display: grid; grid-template-columns: 76px minmax(0, 1fr) 84px; align-items: center; gap: 10px; font-size: 13px; }
.div-track { position: relative; height: 16px; }
.div-zero { position: absolute; top: -3px; bottom: -3px; width: 1px; background: rgba(10, 43, 71, 0.35); }
.div-bar { position: absolute; top: 2px; bottom: 2px; }
.div-bar.neg { background: #D98A90; border-radius: 3px 0 0 3px; }
.div-bar.pos { background: var(--accent); border-radius: 0 3px 3px 0; }
.div-val { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }

/* %100 çubuklar */
.stack-col { display: flex; flex-direction: column; gap: 16px; margin-top: 4px; }
.stack-title { display: flex; align-items: center; font-size: 13px; color: var(--ink); font-weight: 600; margin-bottom: 8px; }
.stack-bar { display: flex; height: 14px; border-radius: 4px; overflow: hidden; gap: 2px; }
.stack-bar span { display: block; }
.stack-legend { display: flex; justify-content: space-between; margin-top: 8px; font-size: 13px;
                font-variant-numeric: tabular-nums; color: var(--ink); }
.stack-legend i { display: inline-block; width: 8px; height: 8px; border-radius: 2px; margin-right: 6px; }

/* ---------- Kenar çubuğu ---------- */
section[data-testid="stSidebar"] { background: var(--navy) !important; width: 240px !important; min-width: 240px !important; }
section[data-testid="stSidebar"] > div { background: var(--navy) !important; }
[data-testid="stSidebarHeader"] { height: 0 !important; min-height: 0 !important; padding: 0 !important; }
[data-testid="stSidebarHeader"] [data-testid="stSidebarCollapseButton"] { position: absolute; top: 6px; right: 6px; z-index: 5; }
[data-testid="stSidebarUserContent"] { padding: 22px 18px 18px !important; }
section[data-testid="stSidebar"] [data-testid="stSidebarContent"] { padding-top: 0 !important; }
section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] { gap: 8px; }
section[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] { gap: 6px !important; flex-wrap: nowrap !important; }
section[data-testid="stSidebar"] [data-testid="stColumn"] { min-width: 0 !important; width: auto !important; flex: 1 1 0 !important; }
section[data-testid="stSidebar"] .stMarkdown p { margin: 0; }

.st-key-side_head { justify-content: space-between !important; align-items: center; margin-bottom: 2px; }
.st-key-side_head > div { width: auto !important; flex: none !important; }
.side-title { font-size: 12px; letter-spacing: 0.1em; font-weight: 700; color: var(--accent); }
.st-key-clear_filters button { padding: 0 !important; min-height: 0 !important; }
.st-key-clear_filters button p { font-size: 12.5px !important; color: rgba(255, 255, 255, 0.7) !important;
    text-decoration: underline !important; text-underline-offset: 3px; }
.side-label { font-size: 11px; letter-spacing: 0.08em; color: var(--accent); font-weight: 700; margin: 14px 0 6px; }
.side-box { padding: 9px 12px; border-radius: 8px; background: rgba(255, 255, 255, 0.07);
            border: 1px solid rgba(255, 255, 255, 0.12); font-size: 13.5px; color: #fff; }
.side-hint { font-size: 12px; color: rgba(255, 255, 255, 0.6); margin: 2px 0 10px; line-height: 1.4; }
.side-foot { font-size: 11.5px; line-height: 1.5; color: rgba(255, 255, 255, 0.5); margin-top: 28px; }

.st-key-month_grid button, .st-key-quarter_grid button {
    min-height: 0 !important; padding: 6px 0 !important; border-radius: 8px !important; border: none !important;
    background: rgba(255, 255, 255, 0.07) !important; color: rgba(255, 255, 255, 0.82) !important; box-shadow: none !important;
}
.st-key-month_grid button p, .st-key-quarter_grid button p { font-size: 12.5px !important; }
.st-key-month_grid button:hover, .st-key-quarter_grid button:hover { background: rgba(255, 255, 255, 0.14) !important; }
.st-key-month_grid button[kind="primary"], .st-key-quarter_grid button[kind="primary"] {
    background: #fff !important; color: var(--navy) !important; box-shadow: inset 0 0 0 2px var(--accent) !important;
}
.st-key-month_grid button[kind="primary"] p, .st-key-quarter_grid button[kind="primary"] p { font-weight: 650 !important; }
.st-key-month_grid [data-testid="stVerticalBlock"], .st-key-quarter_grid [data-testid="stVerticalBlock"] { gap: 6px; }

section[data-testid="stSidebar"] .stSelectbox label p { font-size: 12px !important; color: rgba(255, 255, 255, 0.65) !important; }
section[data-testid="stSidebar"] .stSelectbox [role="group"] {
    background: rgba(255, 255, 255, 0.07) !important; border: 1px solid rgba(255, 255, 255, 0.12) !important;
    border-radius: 8px !important; min-height: 38px; box-shadow: none !important;
}
section[data-testid="stSidebar"] .stSelectbox input { color: #fff !important; font-size: 13.5px !important; background: transparent !important; }
section[data-testid="stSidebar"] .stSelectbox button { color: rgba(255, 255, 255, 0.7) !important; background: transparent !important; }
section[data-testid="stSidebar"] .stSelectbox { margin-top: 4px; }

/* ---------- Kısa ekranlar (ör. 1280×800 laptop): kaydırma olmasın diye boşlukları daralt ---------- */
@media (max-height: 840px) {
    [data-testid="stMainBlockContainer"], .block-container { padding: 12px 24px 6px !important; }
    [data-testid="stMain"] [data-testid="stVerticalBlock"], [data-testid="stMain"] [data-testid="stHorizontalBlock"] { gap: 10px; }
    .grid4, .grid3, .grid-3-2 { gap: 10px; }
    .card, .st-key-card_customers, .st-key-card_cities { padding: 12px 16px; }
    .kpi { padding: 10px 16px; }
    .spark-card { padding: 12px 16px 10px; }
    .spark-wrap { margin-top: 6px; }
    .spark { max-height: 36px; }
    .bar-list { gap: 6px; }
    .bar-list.dense { gap: 4px; }
    .div-list { gap: 5px; }
    .stack-col { gap: 12px; }
    .card-head { margin-bottom: 6px; }
    .trend { max-height: 222px; }
}
</style>
"""


def load_css():
    st.markdown(CSS, unsafe_allow_html=True)
