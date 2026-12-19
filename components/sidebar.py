import pandas as pd
import streamlit as st

from services import analysis as sa


FILTER_WIDGET_KEYS = (
    "filter_months",
    "filter_quarters",
    "filter_city",
    "filter_customer",
    "filter_product",
)

TURKISH_MONTH_ABBR = [
    "Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara",
]
MONTH_NAMES = [
    "Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran",
    "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık",
]

QUARTER_LABELS = ["Ç1", "Ç2", "Ç3", "Ç4"]

GRID_COLUMNS = 4


def _quarter_month_keys(quarter_key):
    quarter_period = pd.Period(quarter_key, freq="Q")
    start_month = quarter_period.asfreq("M", how="start")
    return {str(start_month + offset) for offset in range(3)}

def clear_sidebar_filters():
    st.session_state["filter_months"] = []
    st.session_state["filter_quarters"] = []
    
    for key in ["filter_city", "filter_customer", "filter_product"]:
        st.session_state[key] = "Hepsi"
        st.session_state[f"sb_{key}"] = "Hepsi"
        widget_key = f"sb_{key}"
        if widget_key in st.session_state:
            st.session_state[widget_key] = "Hepsi"


def _validated_select(label, options, key):
    current_val = st.session_state.get(key, "Hepsi")
    
    if current_val not in options and current_val != "Hepsi":
        options = ["Hepsi", current_val] + [o for o in options if o != "Hepsi"]

    try:
        idx = options.index(current_val)
    except ValueError:
        idx = 0

    val = st.sidebar.selectbox(
        label,
        options,
        index=idx,
        key=f"sb_{key}",
        format_func=lambda option: "Tümü" if option == "Hepsi" else option,
    )
    st.session_state[key] = val
    return val


def _render_month_grid(month_periods):
    period_keys = [str(p) for p in month_periods]

    valid_selected = [k for k in st.session_state.get("filter_months", []) if k in period_keys]
    st.session_state["filter_months"] = valid_selected
    selected_keys = set(valid_selected)

    quarter_highlight_keys = set()
    for quarter_key in st.session_state.get("filter_quarters", []):
        quarter_highlight_keys |= _quarter_month_keys(quarter_key)

    st.sidebar.markdown('<div class="side-label">AY</div>', unsafe_allow_html=True)

    with st.sidebar.container(key="month_grid"):
        for row_start in range(0, len(month_periods), GRID_COLUMNS):
            row = list(zip(period_keys, month_periods))[row_start:row_start + GRID_COLUMNS]
            cols = st.columns(GRID_COLUMNS, gap="small")
            for col, (period_key, period) in zip(cols, row):
                is_selected = period_key in selected_keys or period_key in quarter_highlight_keys
                clicked = col.button(
                    TURKISH_MONTH_ABBR[period.month - 1],
                    key=f"month_btn_{period_key}",
                    type="primary" if is_selected else "secondary",
                    width="stretch",
                )
                if clicked:
                    current = set(st.session_state.get("filter_months", []))
                    if period_key in current:
                        current.discard(period_key)
                    else:
                        current.add(period_key)
                        st.session_state["filter_quarters"] = []
                    st.session_state["filter_months"] = sorted(current)
                    st.rerun()

    selected = sorted(st.session_state.get("filter_months", []))
    return [pd.Period(k, freq="M") for k in selected]


def _render_quarter_grid(quarter_periods):
    period_keys = [str(p) for p in quarter_periods]

    valid_selected = [k for k in st.session_state.get("filter_quarters", []) if k in period_keys]
    st.session_state["filter_quarters"] = valid_selected
    selected_keys = set(valid_selected)

    st.sidebar.markdown('<div class="side-label">ÇEYREK</div>', unsafe_allow_html=True)

    with st.sidebar.container(key="quarter_grid"):
        for row_start in range(0, len(quarter_periods), GRID_COLUMNS):
            row = list(zip(period_keys, quarter_periods))[row_start:row_start + GRID_COLUMNS]
            cols = st.columns(GRID_COLUMNS, gap="small")
            for col, (period_key, period) in zip(cols, row):
                is_selected = period_key in selected_keys
                clicked = col.button(
                    QUARTER_LABELS[period.quarter - 1],
                    key=f"quarter_btn_{period_key}",
                    type="primary" if is_selected else "secondary",
                    width="stretch",
                )
                if clicked:
                    current = set(st.session_state.get("filter_quarters", []))
                    if period_key in current:
                        current.discard(period_key)
                    else:
                        current.add(period_key)
                        st.session_state["filter_months"] = []
                    st.session_state["filter_quarters"] = sorted(current)
                    st.rerun()

    selected = sorted(st.session_state.get("filter_quarters", []))
    return [pd.Period(k, freq="Q") for k in selected]


def _render_comparison_status(selected_months, selected_quarters, month_periods, quarter_periods):
    """Ay ızgarasının altındaki 'Seçili: Mart · Karşılaştırma: Şubat' satırı."""
    if selected_quarters:
        selected, available, labels = selected_quarters, quarter_periods, QUARTER_LABELS
        name = lambda p: labels[p.quarter - 1]
    elif selected_months:
        selected, available = selected_months, month_periods
        name = lambda p: MONTH_NAMES[p.month - 1]
    else:
        message = "Seçili: tüm dönem"
        st.sidebar.markdown(f'<div class="side-hint">{message}</div>', unsafe_allow_html=True)
        return

    if len(selected) > 1:
        message = f"Seçili: {', '.join(name(p) for p in selected)} (toplam) · Karşılaştırma yok"
    else:
        previous_period = selected[0] - 1
        if str(previous_period) in {str(p) for p in available}:
            message = f"Seçili: {name(selected[0])} · Karşılaştırma: {name(previous_period)}"
        else:
            message = f"Seçili: {name(selected[0])} · Önceki dönem verisi yok"

    st.sidebar.markdown(f'<div class="side-hint">{message}</div>', unsafe_allow_html=True)


def apply_sidebar_filters(df):
    min_date = df["invoice_date"].dropna().min().date()
    max_date = df["invoice_date"].dropna().max().date()
    month_periods = list(pd.period_range(start=min_date, end=max_date, freq="M"))
    quarter_periods = list(pd.period_range(start=min_date, end=max_date, freq="Q"))

    # İlk açılışta en son ay seçili gelir (önceki ayla karşılaştırma görünsün diye).
    if "filter_months" not in st.session_state and "filter_quarters" not in st.session_state:
        st.session_state["filter_months"] = [str(month_periods[-1])]

    with st.sidebar.container(key="side_head", horizontal=True, vertical_alignment="center"):
        st.markdown('<div class="side-title">FİLTRELER</div>', unsafe_allow_html=True)
        st.button("Temizle", key="clear_filters", on_click=clear_sidebar_filters, type="tertiary")

    years = sorted({p.year for p in month_periods})
    year_text = str(years[0]) if len(years) == 1 else f"{years[0]} – {years[-1]}"
    st.sidebar.markdown(
        f'<div class="side-label">YIL</div><div class="side-box">{year_text}</div>',
        unsafe_allow_html=True,
    )

    selected_months = _render_month_grid(month_periods)
    quarter_keys = {str(p) for p in quarter_periods}
    pending_quarters = sorted(
        pd.Period(k, freq="Q") for k in st.session_state.get("filter_quarters", []) if k in quarter_keys
    )
    _render_comparison_status(selected_months, pending_quarters, month_periods, quarter_periods)
    selected_quarters = _render_quarter_grid(quarter_periods)

    if selected_quarters:
        period_type = "quarter"
        active_periods = sorted(selected_quarters)
        selected_periods = [str(p) for p in active_periods]
        start_date = min(p.start_time.date() for p in active_periods)
        end_date = min(max(p.end_time.date() for p in active_periods), max_date)

        if len(active_periods) == 1:
            prev_period = active_periods[0] - 1
            prev_start_date = prev_period.start_time.date()
            prev_end_date = prev_period.end_time.date()
            comparison_available = str(prev_period) in [str(p) for p in quarter_periods]
            quarter_label = f"{QUARTER_LABELS[active_periods[0].quarter - 1]} {active_periods[0].year}"
        else:
            prev_start_date = None
            prev_end_date = None
            comparison_available = False
            quarter_label = f"{len(active_periods)} Çeyrek Seçili"

        month_label = "Hepsi"

    elif selected_months:
        period_type = "month"
        active_periods = sorted(selected_months)
        selected_periods = [str(p) for p in active_periods]
        start_date = min(p.start_time.date() for p in active_periods)
        end_date = min(max(p.end_time.date() for p in active_periods), max_date)

        if len(active_periods) == 1:
            prev_period = active_periods[0] - 1
            prev_start_date = prev_period.start_time.date()
            prev_end_date = prev_period.end_time.date()
            comparison_available = str(prev_period) in [str(p) for p in month_periods]
            month_label = TURKISH_MONTH_ABBR[active_periods[0].month - 1]
        else:
            prev_start_date = None
            prev_end_date = None
            comparison_available = False
            month_label = "Hepsi"

        quarter_label = "Hepsi"

    else:
        period_type = None
        selected_periods = []
        start_date = min_date
        end_date = max_date
        prev_start_date = min_date
        prev_end_date = max_date
        comparison_available = False
        month_label = "Hepsi"
        quarter_label = "Hepsi"

    def make_options(series: pd.Series):
        values = sorted(series.dropna().unique().tolist())
        return ["Hepsi"] + values if values else ["Hepsi"]

    city_options = make_options(df["city"])
    city = _validated_select("İl", city_options, "filter_city")

    df_city = df if city == "Hepsi" else df[df["city"] == city]
    customer_options = make_options(df_city["customer_name"]) if not df_city.empty else ["Hepsi"]
    customer = _validated_select("Müşteri", customer_options, "filter_customer")

    df_customer = df_city if customer == "Hepsi" else df_city[df_city["customer_name"] == customer]
    product_options = make_options(df_customer["product_name"]) if not df_customer.empty else ["Hepsi"]
    product = _validated_select("Ürün", product_options, "filter_product")

    invoice_count = df["invoice_id"].nunique()
    st.sidebar.markdown(
        f'<div class="side-foot">Veri: {invoice_count} fatura, '
        f'{min_date.day} {TURKISH_MONTH_ABBR[min_date.month - 1]} – '
        f'{max_date.day} {TURKISH_MONTH_ABBR[max_date.month - 1]} {max_date.year}<br>'
        f'Kaynak: sentetik örnek veri</div>',
        unsafe_allow_html=True,
    )

    filtered_df = sa.filter_data(
        df,
        city=None if city == "Hepsi" else city,
        customer=None if customer == "Hepsi" else customer,
        product=None if product == "Hepsi" else product,
        start_date=start_date,
        end_date=end_date,
        periods=selected_periods if selected_periods else None,
        period_freq="Q" if period_type == "quarter" else "M",
    )

    return filtered_df, {
        "start_date": start_date,
        "end_date": end_date,
        "prev_start_date": prev_start_date,
        "prev_end_date": prev_end_date,
        "comparison_available": comparison_available,
        "month_label": month_label,
        "quarter_label": quarter_label,
        "period_type": period_type,
        "selected_periods": selected_periods,
        "city": city,
        "customer": customer,
        "product": product,
    }