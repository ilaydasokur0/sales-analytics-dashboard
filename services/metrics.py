"""Dashboard ekranlarında gösterilen tüm sayıları hesaplar.

Arayüz kodu (components/) burada hesaplanan değerleri yalnızca gösterir;
böylece hesaplar test edilebilir ve arayüzden bağımsız kalır.
"""
import math

import pandas as pd

from services import analysis as sa
from services.formatters import (
    format_number,
    format_pct,
    format_tl,
    month_name,
    with_suffix,
    period_dative,
    period_label,
    period_short,
)

METRICS = {
    "Ciro": {"column": "total_amount", "unit": "Mn ₺", "scale": 1_000_000},
    "Kilogram": {"column": "quantity", "unit": "bin kg", "scale": 1_000},
}


def _safe_div(a, b):
    return 0 if not b else a / b


def pct_change(current, previous):
    if previous in (None, 0) or pd.isna(previous):
        return None
    return (current - previous) / previous * 100


def summarize(df):
    """Bir veri dilimi için temel göstergeler."""
    revenue = sa.get_total_sales(df)
    quantity = sa.get_total_quantity(df)
    invoices = sa.get_total_invoice_count(df)
    return {
        "revenue": revenue,
        "quantity": quantity,
        "invoices": invoices,
        "avg_invoice": _safe_div(revenue, invoices),
        "customers": sa.get_total_customer_count(df),
        "cities": sa.get_total_city_count(df),
        "unit_price": _safe_div(revenue, quantity),
    }


def monthly_table(df):
    """Ay bazında göstergeler (index: pd.Period, freq M)."""
    if df.empty:
        return pd.DataFrame(columns=["revenue", "quantity", "invoices", "customers", "cities", "unit_price"])
    month = df["invoice_date"].dt.to_period("M")
    grouped = df.groupby(month)
    table = pd.DataFrame({
        "revenue": grouped["total_amount"].sum(),
        "quantity": grouped["quantity"].sum(),
        "invoices": grouped["invoice_id"].nunique(),
        "customers": grouped["customer_id"].nunique(),
        "cities": grouped["city"].nunique(),
    })
    table["unit_price"] = table["revenue"] / table["quantity"]
    return table


def ranked(df, group_col, value_col):
    if df.empty:
        return pd.Series(dtype=float)
    return df.groupby(group_col)[value_col].sum().sort_values(ascending=False)


def top_share(series, n=3):
    total = series.sum()
    return _safe_div(series.head(n).sum(), total) * 100


def _months_of(period):
    """Bir dönemin (ay ya da çeyrek) içindeki ayları döndürür."""
    if period is None:
        return []
    if period.freqstr.startswith("Q"):
        start = period.asfreq("M", how="start")
        return [start + i for i in range(3)]
    return [period]


def build_view_model(sales_df, filters, current_df, previous_df, comparison_enabled,
                     current_period, previous_period, metric="Ciro"):
    """Özet ve Detay ekranlarının ihtiyaç duyduğu her şeyi tek sözlükte toplar."""
    metric_info = METRICS[metric]
    value_col = metric_info["column"]

    base_df = sa.filter_data(
        sales_df,
        city=None if filters["city"] == "Hepsi" else filters["city"],
        customer=None if filters["customer"] == "Hepsi" else filters["customer"],
        product=None if filters["product"] == "Hepsi" else filters["product"],
    )

    has_comparison = bool(comparison_enabled and previous_period is not None and not previous_df.empty)
    current = summarize(current_df)
    previous = summarize(previous_df) if has_comparison else None

    monthly = monthly_table(base_df)
    all_months = list(pd.period_range(sales_df["invoice_date"].min(), sales_df["invoice_date"].max(), freq="M"))
    monthly = monthly.reindex(all_months)

    # Seçili ve karşılaştırılan aylar (trend grafiğinde renklendirme için)
    if filters.get("selected_periods"):
        freq = "Q" if filters.get("period_type") == "quarter" else "M"
        selected_months = []
        for key in filters["selected_periods"]:
            selected_months += _months_of(pd.Period(key, freq=freq))
    else:
        selected_months = []
    comparison_months = _months_of(previous_period) if has_comparison else []

    # Dönem ortalaması: karşılaştırma ay ise aylık, çeyrek ise çeyreklik ortalama
    is_quarter = filters.get("period_type") == "quarter"
    n_periods = monthly["revenue"].notna().sum()
    if is_quarter:
        n_periods = max(1, math.ceil(n_periods / 3))
    base_total = summarize(base_df)
    period_avg = {
        "revenue": _safe_div(base_total["revenue"], n_periods),
        "quantity": _safe_div(base_total["quantity"], n_periods),
        "invoices": _safe_div(base_total["invoices"], n_periods),
        "avg_invoice": base_total["avg_invoice"],
    }
    selected_month_count = max(1, current_df["invoice_date"].dt.to_period("M").nunique()) if not current_df.empty else 1

    customers = ranked(current_df, "customer_name", value_col)
    cities = ranked(current_df, "city", value_col)
    products = ranked(current_df, "product_name", value_col)
    all_cities = sorted(sales_df["city"].dropna().unique())
    missing_cities = [c for c in all_cities if c not in cities.index] if filters["city"] == "Hepsi" else []

    revenue_customers = ranked(current_df, "customer_name", "total_amount")
    year_customers = ranked(base_df, "customer_name", "total_amount")

    pl_share = sa.get_amount_share(current_df, "pl_status") if not current_df.empty else pd.Series(dtype=float)
    type_share = sa.get_amount_share(current_df, "product_type") if not current_df.empty else pd.Series(dtype=float)

    city_change = None
    if has_comparison:
        cur = ranked(current_df, "city", value_col)
        prev = ranked(previous_df, "city", value_col)
        change = cur.subtract(prev, fill_value=0)
        change = change[change != 0].sort_values()
        city_change = change

    vm = {
        "metric": metric,
        "metric_info": metric_info,
        "current": current,
        "previous": previous,
        "has_comparison": has_comparison,
        "current_period": current_period,
        "previous_period": previous_period,
        "period_avg": period_avg,
        "is_quarter": is_quarter,
        "selected_month_count": selected_month_count,
        "monthly": monthly,
        "selected_months": selected_months,
        "comparison_months": comparison_months,
        "customers": customers,
        "cities": cities,
        "products": products,
        "missing_cities": missing_cities,
        "city_total": len(all_cities),
        "top3_share": top_share(revenue_customers),
        "top3_share_year": top_share(year_customers),
        "top3_names": list(revenue_customers.head(3).index),
        "pl_share": pl_share,
        "type_share": type_share,
        "city_change": city_change,
        "filters": filters,
    }
    vm["title_period"] = describe_period(vm)
    vm["insights"] = build_insights(vm)
    return vm


def describe_period(vm):
    filters = vm["filters"]
    parts = []
    periods = filters.get("selected_periods") or []
    if vm["current_period"] is not None and len(periods) == 1:
        parts.append(period_label(vm["current_period"]))
        if vm["has_comparison"]:
            parts.append(f"{period_short(vm['previous_period'])} ile karşılaştırma")
    elif len(periods) > 1:
        unit = "çeyrek" if vm["is_quarter"] else "ay"
        parts.append(f"{len(periods)} {unit} seçili (toplam)")
    else:
        parts.append("Tüm dönem")
    for key in ("city", "customer", "product"):
        if filters.get(key) and filters[key] != "Hepsi":
            parts.append(filters[key])
    return " · ".join(parts)


def build_insights(vm):
    """'Bu dönemde ne oldu?' kutusundaki üç cümle."""
    cur = vm["current"]
    if cur["invoices"] == 0:
        return ["Seçili filtrelerde satış yok.", "", ""]

    sentences = []
    monthly = vm["monthly"]["revenue"].dropna()

    if vm["has_comparison"]:
        prev = vm["previous"]
        change = pct_change(cur["revenue"], prev["revenue"])
        direction = "düşük" if change < 0 else "yüksek"
        avg = vm["period_avg"]["revenue"]
        avg_change = pct_change(cur["revenue"], avg)
        unit_word = "çeyrek" if vm["is_quarter"] else "yıl"
        first = f"Ciro {period_dative(vm['previous_period'])} göre {format_pct(abs(change))} {direction}"
        if avg_change is not None:
            side = "altında" if avg_change < 0 else "üstünde"
            amount = f"%{format_number(abs(avg_change), 0)}"
            if abs(avg_change) < abs(change) / 2:
                first += f", ama {unit_word} ortalamasının yalnızca {amount} {side}."
            else:
                first += f"; {unit_word} ortalamasının da {amount} {side}."
        else:
            first += "."
        if not vm["is_quarter"] and not monthly.empty:
            if vm["previous_period"] == monthly.idxmax():
                first += f" {month_name(vm['previous_period'])} yılın en yüksek ayıydı."
            elif vm["current_period"] == monthly.idxmax():
                first += f" {month_name(vm['current_period'])} yılın en yüksek ayı."
            elif vm["current_period"] == monthly.idxmin():
                first += f" {month_name(vm['current_period'])} yılın en düşük ayı."
        sentences.append(first)

        # Ciro = fatura sayısı × ortalama fatura. Hangisi daha çok değişti?
        count_ratio = _safe_div(cur["invoices"], prev["invoices"])
        avg_ratio = _safe_div(cur["avg_invoice"], prev["avg_invoice"])
        avg_change_inv = pct_change(cur["avg_invoice"], prev["avg_invoice"]) or 0
        verb = "azaldı" if avg_change_inv < 0 else "arttı"
        count_verb = "indi" if cur["invoices"] < prev["invoices"] else "çıktı"
        if count_ratio > 0 and avg_ratio > 0 and abs(math.log(count_ratio)) >= abs(math.log(avg_ratio)):
            sentences.append(
                f"{'Düşüşü' if cur['revenue'] < prev['revenue'] else 'Artışı'} çoğunlukla fatura sayısı belirliyor: {with_suffix(prev['invoices'], 'den')} {with_suffix(cur['invoices'], 'e')} {count_verb}. "
                f"Ortalama fatura {format_pct(abs(avg_change_inv))} {verb}."
            )
        else:
            sentences.append(
                f"{'Düşüşü' if cur['revenue'] < prev['revenue'] else 'Artışı'} çoğunlukla ortalama fatura tutarı belirliyor: {format_pct(abs(avg_change_inv))} {verb}. "
                f"Fatura sayısı {prev['invoices']} → {cur['invoices']}."
            )
    else:
        months = vm["selected_month_count"]
        if vm["selected_months"]:
            monthly = monthly[monthly.index.isin(vm["selected_months"])]
        sentences.append(
            f"Seçili dönemde ciro {format_tl(cur['revenue'])}, {cur['invoices']} fatura. "
            f"Aylık ortalama {format_tl(cur['revenue'] / months)}."
        )
        if not monthly.empty and months > 1:
            sentences.append(
                f"En yüksek ay {month_name(monthly.idxmax())} ({format_tl(monthly.max())}), "
                f"en düşük ay {month_name(monthly.idxmin())} ({format_tl(monthly.min())})."
            )
        else:
            sentences.append(f"Ortalama fatura {format_tl(cur['avg_invoice'])}; {cur['customers']} aktif müşteri.")

    if len(vm["top3_names"]) >= 3 and vm["filters"]["customer"] == "Hepsi":
        text = f"İlk 3 müşteri cironun {with_suffix(round(vm['top3_share']), 'sini', '%')} oluşturuyor"
        if vm["filters"].get("selected_periods"):
            text += f"; yıl genelinde bu oran %{format_number(vm['top3_share_year'], 0)}."
        else:
            text += f" ({', '.join(vm['top3_names'])})."
        sentences.append(text)
    else:
        top_product = vm["products"].index[0] if not vm["products"].empty else "-"
        sentences.append(f"En çok satan ürün {top_product}.")
    return sentences
