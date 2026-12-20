import pandas as pd

from services.formatters import format_kg, format_number, format_pct, format_tl, period_label


def test_format_number_uses_turkish_separators():
    assert format_number(1234.56) == "1.234,6"
    assert format_number(1234567.891, 2) == "1.234.567,89"


def test_format_tl_abbreviates():
    assert format_tl(66_439_831) == "₺66,4 Mn"
    assert format_tl(2_888_688) == "₺2,89 Mn"
    assert format_tl(833_475_384) == "₺833,5 Mn"
    assert format_tl(1_250_000_000) == "₺1,25 Mr"
    assert format_tl(520.8) == "₺521"


def test_format_kg():
    assert format_kg(127_578) == "127,6 bin kg"


def test_format_pct():
    assert format_pct(37.66) == "%37,7"


def test_period_label():
    assert period_label(pd.Period("2025-03", freq="M")) == "Mart 2025"
    assert period_label(pd.Period("2025Q1", freq="Q")) == "Ç1 2025"


def test_number_suffix():
    from services.formatters import with_suffix
    assert with_suffix(33, "den") == "33’ten"
    assert with_suffix(23, "e") == "23’e"
    assert with_suffix(79, "den") == "79’dan"
    assert with_suffix(68, "e") == "68’e"
    assert with_suffix(40, "e") == "40’a"
    assert with_suffix(57, "sini", "%") == "%57’sini"
    assert with_suffix(45, "sini", "%") == "%45’ini"
    assert with_suffix(33, "sini", "%") == "%33’ünü"
    assert with_suffix(40, "sini", "%") == "%40’ını"
    assert with_suffix(30, "sini", "%") == "%30’unu"
    assert with_suffix(77, "si", "%") == "%77’si"
    assert with_suffix(45, "si", "%") == "%45’i"


def test_name_suffix():
    from services.formatters import name_with_suffix
    assert name_with_suffix("İzmir", "den") == "İzmir’den"
    assert name_with_suffix("Konya", "den") == "Konya’dan"
    assert name_with_suffix("Bursa", "de") == "Bursa’da"
    assert name_with_suffix("Kocaeli", "de") == "Kocaeli’de"
    assert name_with_suffix("İstanbul", "den") == "İstanbul’dan"
    assert name_with_suffix("Adana", "den") == "Adana’dan"
