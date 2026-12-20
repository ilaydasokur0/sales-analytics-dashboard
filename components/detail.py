"""Detay ekranı: ikincil göstergeler, tam listeler, şehir bazında değişim, ciro dağılımı."""
import streamlit as st

from components import ui
from services.formatters import MONTH_ABBR, format_number, name_with_suffix, period_short, with_suffix


def _spark_cards(vm):
    cur, prev = vm["current"], vm["previous"]
    has_cmp = vm["has_comparison"]
    monthly = vm["monthly"]
    months = list(monthly.index)
    selected = [i for i, m in enumerate(months) if m in vm["selected_months"]]
    first = MONTH_ABBR[months[0].month - 1] if months else ""
    last = MONTH_ABBR[months[-1].month - 1] if months else ""
    prev_name = period_short(vm["previous_period"]) if has_cmp else ""

    def series(column):
        return [None if v != v else float(v) for v in monthly[column].tolist()]

    def compare(text):
        return f"{prev_name}: {text}" if has_cmp else ""

    def delta(current, previous, **kw):
        return ui.delta_html(current, previous, **kw) if has_cmp else '<span class="muted">Karşılaştırma yok</span>'

    cards = [
        ui.spark_card(
            "Aktif müşteri", "Dönemde en az bir faturası olan müşteri",
            str(cur["customers"]), "müşteri",
            delta(cur["customers"], prev["customers"] if has_cmp else None, percent=False),
            compare(str(prev["customers"])) if has_cmp else "",
            series("customers"), selected, first, last,
        ),
        ui.spark_card(
            "Satış yapılan şehir", "En az bir satış yapılan şehir sayısı",
            str(cur["cities"]), f"/ {vm['city_total']} şehir",
            delta(cur["cities"], prev["cities"] if has_cmp else None, percent=False),
            compare(str(prev["cities"])) if has_cmp else "",
            series("cities"), selected, first, last,
        ),
        ui.spark_card(
            "Ort. birim fiyat", "Ciro ÷ satış miktarı",
            f"₺{format_number(cur['unit_price'], 1)}", "/ kg",
            delta(cur["unit_price"], prev["unit_price"] if has_cmp else None),
            compare(f"₺{format_number(prev['unit_price'], 1)}") if has_cmp else "",
            series("unit_price"), selected, first, last,
        ),
    ]
    st.markdown(f'<div class="grid3">{"".join(cards)}</div>', unsafe_allow_html=True)


def _lists(vm):
    info = vm["metric_info"]
    scale = info["scale"]
    unit = info["unit"]

    def subtitle(series, n=10):
        shown = min(n, len(series))
        prefix = f"{shown} / {len(series)}" if shown == len(series) else f"İlk {shown} / {len(series)}"
        return f"{prefix} · {unit} · pay"

    customers, cities, products = vm["customers"], vm["cities"], vm["products"]
    city_note = None
    if vm["missing_cities"]:
        names = ", ".join(vm["missing_cities"])
        city_note = f"{name_with_suffix(names, 'de')} bu dönemde satış yok." if len(vm["missing_cities"]) == 1 else f"Bu dönemde satış olmayan şehirler: {names}."
    product_note = None
    if len(products) > 10:
        share = products.head(10).sum() / products.sum() * 100
        product_note = f"İlk 10 ürün toplamın {with_suffix(round(share), 'sini', '%')} oluşturuyor."

    cards = [
        ui.bar_list("Müşteriler", subtitle(customers), customers.head(10), scale, customers.sum(), dense=True),
        ui.bar_list("Şehirler", subtitle(cities), cities.head(10), scale, cities.sum(), note=city_note, dense=True),
        ui.bar_list("Ürünler", subtitle(products), products.head(10), scale, products.sum(), note=product_note, dense=True),
    ]
    st.markdown(
        '<div class="grid3">' + "".join(f'<div class="card">{c}</div>' for c in cards) + "</div>",
        unsafe_allow_html=True,
    )


def _change_card(vm):
    info = vm["metric_info"]
    unit_short = "Mn" if vm["metric"] == "Ciro" else "bin kg"
    if vm["has_comparison"]:
        title = f"{period_short(vm['previous_period'])} → {period_short(vm['current_period'])} {vm['metric'].lower()} değişimi, şehir bazında"
    else:
        title = f"{vm['metric']} değişimi, şehir bazında"
    body = ui.diverging_bars(vm["city_change"], info["scale"], unit_short)
    note = ""
    change = vm["city_change"]
    if change is not None and not change.empty:
        total = change.sum()
        sign = "−" if total < 0 else "+"
        text = f"Toplam değişim {sign}{format_number(abs(total) / info['scale'], 1)} {info['unit']}."
        losers = change[change < 0]
        gainers = change[change > 0]
        if total < 0 and len(losers) >= 3:
            share = losers.head(3).sum() / losers.sum() * 100
            text += f" Düşüşlerin {with_suffix(round(share), 'si', '%')} {', '.join(losers.head(3).index[:2])} ve {name_with_suffix(losers.index[2], 'den')} geliyor"
            text += f"; {gainers.index[-1]} {'tek artan şehir' if len(gainers) == 1 else 'en çok artan şehir'}." if len(gainers) else "."
        note = f'<p class="card-note">{text}</p>'
    return f'<div class="card">{ui.card_header(title, info["unit"])}{body}{note}</div>'


def _distribution_card(vm):
    parts = []
    pl = vm["pl_share"]
    if not pl.empty:
        pl = pl.sort_values(ascending=False)
        parts.append(ui.stacked_share("Marka tipi (ciro payı)", [(k.replace("PL Değil", "PL değil"), v) for k, v in pl.items()]))
    pt = vm["type_share"]
    if not pt.empty:
        pt = pt.sort_values(ascending=False)
        parts.append(ui.stacked_share("Ürün tipi (ciro payı)", list(pt.items())))
    if vm["filters"]["customer"] == "Hepsi" and len(vm["customers"]) >= 3:
        share = vm["top3_share"]
        parts.append(ui.stacked_share(
            "Müşteri yoğunlaşması", [("İlk 3 müşteri", share), ("Diğer", 100 - share)],
            tip="İlk 3 müşterinin ciro payı",
            right_note=f"yıl geneli %{format_number(vm['top3_share_year'], 0)}",
        ))
    sub = vm["title_period"].split(" · ")[0]
    return f'<div class="card">{ui.card_header("Ciro dağılımı", sub)}<div class="stack-col">{"".join(parts)}</div></div>'


def render_detail(vm):
    _spark_cards(vm)
    _lists(vm)
    st.markdown(f'<div class="grid-3-2">{_change_card(vm)}{_distribution_card(vm)}</div>', unsafe_allow_html=True)
