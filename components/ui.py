"""Tasarımdaki parçaları HTML olarak üreten küçük fonksiyonlar.

Her fonksiyon sadece bir HTML metni döndürür; ekrana basma işi
components/summary.py ve components/detail.py içinde yapılır.
Stiller styles.py içindeki CSS sınıflarındadır.
"""
from html import escape

from services.formatters import MONTH_ABBR, format_number

NAVY = "#0A2B47"
TEAL = "#00A8B5"
TEAL_DARK = "#00838D"
MUTED = "#5B6F82"
DOWN = "#C2474F"
NEUTRAL = "#7A8A99"
LIGHT_BAR = "#C7D4E1"
COMPARE_BAR = "#8FA6BD"
SECOND = "#9DB6CC"


def _one_line(html_text):
    """st.markdown boş satırları ve girintiyi Markdown sanmasın diye HTML'i tek satıra indirir."""
    return " ".join(line.strip() for line in html_text.splitlines() if line.strip())


def info_icon(tip):
    return f'<span class="info" title="{escape(tip)}">i</span>'


def delta_html(current, previous, *, percent=True, higher_is_good=True):
    """▼ %37,7 (kırmızı), ▲ %5 (koyu teal), değişim yok (gri)."""
    if previous is None:
        return ""
    diff = current - previous
    if abs(diff) < 1e-9:
        return f'<span class="delta" style="color:{NEUTRAL}">Değişim yok</span>'
    good = (diff > 0) == higher_is_good
    color = TEAL_DARK if good else DOWN
    arrow = "▲" if diff > 0 else "▼"
    if percent and previous:
        amount = f"%{format_number(abs(diff) / previous * 100, 1)}"
    else:
        amount = format_number(abs(diff), 0)
    return f'<span class="delta" style="color:{color}">{arrow} {amount}</span>'


def kpi_card(label, tip, value, unit, delta, compare_text, extra_text):
    compare = f'{delta} {escape(compare_text)}' if compare_text else delta
    return _one_line(f"""
    <div class="kpi">
      <div class="kpi-label">{escape(label)}{info_icon(tip)}</div>
      <div class="kpi-value"><span class="num">{value}</span><span class="unit">{escape(unit)}</span></div>
      <div class="kpi-compare">{compare}</div>
      <div class="kpi-extra">{escape(extra_text)}</div>
    </div>""")


def sparkline(values, selected_indexes=(), width=300, height=46):
    pad = 6
    clean = [v for v in values if v is not None]
    if len(clean) < 2:
        return ""
    lo, hi = min(clean), max(clean)
    rng = (hi - lo) or 1
    step = (width - 2 * pad) / max(1, len(values) - 1)

    def y(v):
        return height - pad - (v - lo) / rng * (height - 2 * pad)

    points = [(pad + i * step, y(v)) for i, v in enumerate(values) if v is not None]
    path = " ".join(f"{'M' if i == 0 else 'L'}{x:.1f} {yy:.1f}" for i, (x, yy) in enumerate(points))
    avg_y = y(sum(clean) / len(clean))
    dots = "".join(
        f'<circle cx="{pad + i * step:.1f}" cy="{y(values[i]):.1f}" r="3.5" fill="{NAVY}" stroke="#fff" stroke-width="1.5"/>'
        for i in selected_indexes if 0 <= i < len(values) and values[i] is not None
    )
    return (
        f'<svg class="spark" viewBox="0 0 {width} {height}" aria-hidden="true">'
        f'<line x1="{pad}" x2="{width - pad}" y1="{avg_y:.1f}" y2="{avg_y:.1f}" stroke="{TEAL}" stroke-width="1" stroke-dasharray="3 3"/>'
        f'<path d="{path}" fill="none" stroke="{SECOND}" stroke-width="1.6" stroke-linejoin="round"/>{dots}</svg>'
    )


def spark_card(label, tip, value, unit, delta, compare_text, values, selected_indexes, first_label, last_label):
    compare = f'{delta} · {escape(compare_text)}' if compare_text else delta
    return _one_line(f"""
    <div class="kpi spark-card">
      <div class="kpi-label">{escape(label)}{info_icon(tip)}</div>
      <div class="spark-head">
        <div class="kpi-value"><span class="num">{value}</span><span class="unit">{escape(unit)}</span></div>
        <div class="kpi-compare nowrap">{compare}</div>
      </div>
      <div class="spark-wrap">{sparkline(values, selected_indexes)}</div>
      <div class="spark-axis"><span>{first_label}</span><span>Kesikli: dönem ort.</span><span>{last_label}</span></div>
    </div>""")


def card_header(title, subtitle=""):
    return (
        f'<div class="card-head"><div class="card-title">{escape(title)}</div>'
        f'<span class="card-sub">{escape(subtitle)}</span></div>'
    )


def insight_box(sentences):
    cells = "".join(f"<div>{escape(s)}</div>" for s in sentences)
    return _one_line(f"""
    <div class="card insight">
      <div><div class="insight-title">Bu dönemde ne oldu?</div><div class="card-sub">Otomatik özet</div></div>
      {cells}
    </div>""")


def bar_list(title, subtitle, series, scale, total, note=None, dense=False):
    """Yatay çubuklarla sıralı liste (ilk n kayıt)."""
    if series.empty:
        body = '<div class="empty">Veri yok</div>'
    else:
        top = series.iloc[0] or 1
        rows = []
        for i, (name, value) in enumerate(series.items()):
            width = max(0.0, value / top * 100)
            share = value / total * 100 if total else 0
            color = NAVY if i < 3 else "#5C7894"
            rows.append(
                f'<div class="bar-row"><span class="bar-name">{escape(str(name))}</span>'
                f'<span class="bar-track"><span class="bar-fill" style="width:{width:.1f}%;background:{color}"></span></span>'
                f'<span class="bar-val">{format_number(value / scale, 1)} <span class="muted">· %{format_number(share, 0)}</span></span></div>'
            )
        body = "".join(rows)
    note_html = f'<p class="card-note">{escape(note)}</p>' if note else ""
    cls = "bar-list dense" if dense else "bar-list"
    return f'{card_header(title, subtitle)}<div class="{cls}">{body}</div>{note_html}'


def stacked_share(title, parts, tip=None, right_note=None):
    """%100 yığılmış çubuk: parts = [(etiket, yüzde), ...] (en fazla 2)."""
    if not parts:
        return ""
    colors = [NAVY, SECOND]
    segs = "".join(
        f'<span style="width:{p:.1f}%;background:{colors[i % 2]}"></span>' for i, (_, p) in enumerate(parts)
    )
    if right_note is not None:
        legend = f'<span>{escape(parts[0][0])} %{format_number(parts[0][1], 0)}</span><span class="muted">{escape(right_note)}</span>'
    else:
        legend = "".join(
            f'<span><i style="background:{colors[i % 2]}"></i>{escape(label)} %{format_number(p, 1)}</span>'
            for i, (label, p) in enumerate(parts)
        )
    icon = info_icon(tip) if tip else ""
    return _one_line(f"""
    <div class="stack">
      <div class="stack-title">{escape(title)}{icon}</div>
      <div class="stack-bar">{segs}</div>
      <div class="stack-legend">{legend}</div>
    </div>""")


def _nice_max(value):
    if value <= 0:
        return 1
    for step in (1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10):
        magnitude = 10 ** (len(str(int(value))) - 1)
        candidate = step * magnitude
        if candidate >= value * 1.08:
            return candidate
    return value * 1.2


def trend_chart(months, values, selected, compared, avg, unit_label, avg_label):
    """Aylık sütun grafiği (SVG). months: pd.Period listesi, values: aynı uzunlukta (None olabilir)."""
    W, H = 1100, 258
    L, R, T, B = 52, 70, 20, 42
    pw, ph = W - L - R, H - T - B
    present = [v for v in values if v is not None]
    ymax = _nice_max(max(present) if present else 1)

    def y(v):
        return T + ph * (1 - v / ymax)

    out = [f'<svg class="trend" viewBox="0 0 {W} {H}" role="img" aria-label="Aylık {escape(unit_label)}">']
    for k in range(5):
        g = ymax * k / 4
        stroke = "rgba(10,43,71,0.18)" if k == 0 else "rgba(10,43,71,0.07)"
        out.append(f'<line x1="{L}" x2="{W - R}" y1="{y(g):.1f}" y2="{y(g):.1f}" stroke="{stroke}"/>')
        out.append(f'<text x="{L - 10}" y="{y(g) + 4:.1f}" text-anchor="end" font-size="12" fill="{MUTED}">{format_number(g, 0)}</text>')
    n = max(1, len(months))
    slot = pw / n
    bw = slot * 0.56
    for i, (m, v) in enumerate(zip(months, values)):
        cx = L + slot * i + slot / 2
        is_sel = m in selected
        is_cmp = m in compared
        fill = NAVY if is_sel else (COMPARE_BAR if is_cmp else LIGHT_BAR)
        weight = 600 if is_sel else 400
        color = NAVY if is_sel else MUTED
        if v is not None:
            out.append(f'<rect x="{cx - bw / 2:.1f}" y="{y(v):.1f}" width="{bw:.1f}" height="{y(0) - y(v):.1f}" rx="3" fill="{fill}"/>')
            out.append(
                f'<text x="{cx:.1f}" y="{y(v) - 7:.1f}" text-anchor="middle" font-size="12" font-weight="{weight}" '
                f'fill="{color}" stroke="#fff" stroke-width="4" paint-order="stroke">{format_number(v, 1)}</text>'
            )
        out.append(
            f'<text x="{cx:.1f}" y="{H - B + 20}" text-anchor="middle" font-size="12.5" font-weight="{weight}" '
            f'fill="{color}">{MONTH_ABBR[m.month - 1]}</text>'
        )
    if avg is not None:
        out.append(f'<line x1="{L}" x2="{W - R}" y1="{y(avg):.1f}" y2="{y(avg):.1f}" stroke="{TEAL}" stroke-width="1.5" stroke-dasharray="5 4"/>')
        out.append(f'<text x="{W - R + 8}" y="{y(avg) - 3:.1f}" font-size="12" fill="{TEAL_DARK}">{escape(avg_label)}</text>')
        out.append(f'<text x="{W - R + 8}" y="{y(avg) + 12:.1f}" font-size="12" font-weight="600" fill="{TEAL_DARK}">{format_number(avg, 1)}</text>')
    out.append(
        f'<text transform="translate(14 {T + ph / 2}) rotate(-90)" text-anchor="middle" font-size="12" fill="{MUTED}">{escape(unit_label)}</text>'
    )
    year = months[0].year if months else ""
    out.append(f'<text x="{L + pw / 2}" y="{H - 4}" text-anchor="middle" font-size="12" fill="{MUTED}">Ay ({year})</text>')
    out.append("</svg>")
    return "".join(out)


def diverging_bars(changes, scale, unit):
    """Şehir bazında değişim: negatifler sola (kırmızı), pozitifler sağa (teal)."""
    if changes is None or changes.empty:
        return '<div class="empty">Karşılaştırma için tek bir ay ya da çeyrek seçin.</div>'
    neg = abs(min(changes.min(), 0))
    pos = max(changes.max(), 0)
    total = neg + pos or 1
    zero = 4 + 92 * neg / total  # sıfır çizgisinin yüzde konumu
    rows = []
    for name, v in changes.items():
        if v < 0:
            width = abs(v) / total * 92
            bar = f'<span class="div-bar neg" style="right:{100 - zero:.1f}%;width:{width:.1f}%"></span>'
            color, sign = DOWN, "−"
        else:
            width = v / total * 92
            bar = f'<span class="div-bar pos" style="left:{zero:.1f}%;width:{width:.1f}%"></span>'
            color, sign = TEAL_DARK, "+"
        rows.append(
            f'<div class="div-row"><span class="bar-name">{escape(str(name))}</span>'
            f'<span class="div-track"><span class="div-zero" style="left:{zero:.1f}%"></span>{bar}</span>'
            f'<span class="div-val" style="color:{color}">{sign}{format_number(abs(v) / scale, 1)} {escape(unit)}</span></div>'
        )
    return f'<div class="div-list">{"".join(rows)}</div>'
