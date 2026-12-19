"""Özet ekranı: özet cümleler, 4 KPI, aylık trend, ilk 5 müşteri ve şehir."""
import streamlit as st

from components import ui
from services.formatters import format_kg, format_number, format_tl, period_short, split_amount, split_kg


def _avg_label(vm):
    if vm["has_comparison"]:
        return "Çeyrek ort." if vm["is_quarter"] else "Yıl ort."
    return "Aylık ort."


def _kpi_row(vm):
    cur, prev, avg = vm["current"], vm["previous"], vm["period_avg"]
    has_cmp = vm["has_comparison"]
    prev_name = period_short(vm["previous_period"]) if has_cmp else ""
    months = vm["selected_month_count"]

    def compare(text):
        return f"{prev_name}: {text}" if has_cmp else "Karşılaştırma yok"

    def extra(avg_value, current_total, fmt):
        if has_cmp:
            return f"{_avg_label(vm)} {fmt(avg_value)}"
        return f"Aylık ort. {fmt(current_total / months)}"

    revenue_num, revenue_unit = split_amount(cur["revenue"])
    kg_num, kg_unit = split_kg(cur["quantity"])
    avg_num, avg_unit = split_amount(cur["avg_invoice"])

    cards = [
        ui.kpi_card(
            "Ciro", "Faturalardaki satır tutarlarının toplamı",
            f"₺{revenue_num}", revenue_unit,
            ui.delta_html(cur["revenue"], prev["revenue"] if has_cmp else None),
            compare(format_tl(prev["revenue"])) if has_cmp else compare(""),
            extra(avg["revenue"], cur["revenue"], format_tl),
        ),
        ui.kpi_card(
            "Satış miktarı", "Satılan ürünlerin toplam ağırlığı (kg)",
            kg_num, kg_unit,
            ui.delta_html(cur["quantity"], prev["quantity"] if has_cmp else None),
            compare(format_kg(prev["quantity"]).replace(" kg", "")) if has_cmp else compare(""),
            extra(avg["quantity"], cur["quantity"], format_kg),
        ),
        ui.kpi_card(
            "Fatura sayısı", "Dönemde kesilen tekil fatura adedi",
            str(cur["invoices"]), "adet",
            ui.delta_html(cur["invoices"], prev["invoices"] if has_cmp else None, percent=False),
            compare(str(prev["invoices"])) if has_cmp else compare(""),
            extra(avg["invoices"], cur["invoices"], lambda v: format_number(v, 0)),
        ),
        ui.kpi_card(
            "Ortalama fatura", "Ciro ÷ fatura sayısı",
            f"₺{avg_num}", avg_unit,
            ui.delta_html(cur["avg_invoice"], prev["avg_invoice"] if has_cmp else None),
            compare(format_tl(prev["avg_invoice"])) if has_cmp else compare(""),
            f"{_avg_label(vm) if has_cmp else 'Dönem ort.'} {format_tl(avg['avg_invoice'])}",
        ),
    ]
    st.markdown(f'<div class="grid4">{"".join(cards)}</div>', unsafe_allow_html=True)


def trend_card(vm):
    info = vm["metric_info"]
    column = "revenue" if vm["metric"] == "Ciro" else "quantity"
    series = vm["monthly"][column]
    months = list(series.index)
    values = [None if v != v else v / info["scale"] for v in series.tolist()]  # NaN -> None
    present = [v for v in values if v is not None]
    avg = sum(present) / len(present) if present else None
    legend = "Koyu: seçili ay"
    if vm["comparison_months"]:
        legend += " · açık koyu: karşılaştırma ayı"
    legend += " · kesikli: yıl ortalaması"
    title = f"Aylık {vm['metric'].lower()}, {months[0].year}" if months else "Aylık"
    unit_label = "Ciro (Mn ₺)" if vm["metric"] == "Ciro" else "Miktar (bin kg)"
    svg = ui.trend_chart(months, values, vm["selected_months"], vm["comparison_months"], avg, unit_label, "Yıl ort.")
    st.markdown(f'<div class="card">{ui.card_header(title, legend)}{svg}</div>', unsafe_allow_html=True)


def _go_detail():
    st.session_state["view"] = "Detay"


def _top_card(key, title, series, total_count, vm):
    info = vm["metric_info"]
    head = series.head(5)
    subtitle = f"İlk {len(head)} / {total_count} · {info['unit']} · pay"
    with st.container(key=key):
        st.markdown(ui.bar_list(title, subtitle, head, info["scale"], series.sum()), unsafe_allow_html=True)
        st.button("Tümünü gör →", key=key.replace("card_", "more_"), type="tertiary", on_click=_go_detail)


def render_summary(vm):
    st.markdown(ui.insight_box(vm["insights"]), unsafe_allow_html=True)
    _kpi_row(vm)
    trend_card(vm)
    left, right = st.columns(2, gap="small")
    with left:
        _top_card("card_customers", "Müşteriler", vm["customers"], len(vm["customers"]), vm)
    with right:
        _top_card("card_cities", "Şehirler", vm["cities"], len(vm["cities"]), vm)
