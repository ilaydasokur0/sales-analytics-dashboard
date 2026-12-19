import services.analysis as sa


def get_month_comparison_frames(df, filters):
    # Seçili filtre bir çeyrekse "Q" bazında, değilse (ay ya da "Hepsi")
    # "M" bazında en güncel dönemi ve bir önceki dönemi bulur.
    freq = "Q" if filters.get("period_type") == "quarter" else "M"
    selected_periods = filters.get("selected_periods") or []

    base_df = sa.filter_data(
        df,
        city=None if filters["city"] == "Hepsi" else filters["city"],
        customer=None if filters["customer"] == "Hepsi" else filters["customer"],
        product=None if filters["product"] == "Hepsi" else filters["product"],
    )

    # "Hepsi" (hiçbir ay/çeyrek seçili değil): tüm tarih aralığı, karşılaştırma yok.
    if filters.get("period_type") is None:
        selected_df = sa.filter_data(
            base_df,
            start_date=filters["start_date"],
            end_date=filters["end_date"],
        )
        return selected_df, selected_df.iloc[0:0], False, None, None

    # Birden fazla ay/çeyrek seçili: seçilenlerin TOPLAMI (birleşimi)
    # gösterilir, önceki döneme göre karşılaştırma kapatılır.
    if len(selected_periods) > 1:
        selected_df = sa.filter_data(base_df, periods=selected_periods, period_freq=freq)
        return selected_df, selected_df.iloc[0:0], False, None, None

    # Tek ay / tek çeyrek seçili: mevcut (önceki dönemle karşılaştırmalı) davranış.
    selected_df = sa.filter_data(base_df, periods=selected_periods, period_freq=freq)

    if selected_df.empty:
        return selected_df, selected_df, True, None, None

    latest_period = selected_df["invoice_date"].dt.to_period(freq).max()

    base_periods = base_df["invoice_date"].dt.to_period(freq)
    previous_candidates = base_periods[base_periods < latest_period]
    previous_period = (
        previous_candidates.max()
        if not previous_candidates.empty
        else None
    )

    current_df = selected_df[
        selected_df["invoice_date"].dt.to_period(freq) == latest_period
    ]

    previous_df = (
        base_df[base_periods == previous_period]
        if previous_period is not None
        else base_df.iloc[0:0]
    )

    return (
        current_df,
        previous_df,
        previous_period is not None,
        latest_period,
        previous_period,
    )