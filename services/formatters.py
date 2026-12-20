"""Sayıları Türkçe biçimde yazan yardımcı fonksiyonlar.

Türkçede ondalık ayırıcı virgül, binlik ayırıcı noktadır: 1.234,5
Büyük tutarlar kısaltılır: 66.439.831 -> "66,4 Mn"
"""

MONTH_NAMES = [
    "Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran",
    "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık",
]
MONTH_ABBR = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]

# "-e göre" eki: Şubat'a göre, Eylül'e göre
_MONTH_DATIVE = {
    "Ocak": "Ocak’a", "Şubat": "Şubat’a", "Mart": "Mart’a", "Nisan": "Nisan’a",
    "Mayıs": "Mayıs’a", "Haziran": "Haziran’a", "Temmuz": "Temmuz’a", "Ağustos": "Ağustos’a",
    "Eylül": "Eylül’e", "Ekim": "Ekim’e", "Kasım": "Kasım’a", "Aralık": "Aralık’a",
}


def format_number(value, decimals=1):
    """1234.56 -> '1.234,6'"""
    text = f"{value:,.{decimals}f}"
    return text.replace(",", "X").replace(".", ",").replace("X", ".")


def split_amount(value):
    """Tutarı (sayı, birim) olarak döndürür: 66_439_831 -> ('66,4', 'Mn')."""
    abs_value = abs(value)
    if abs_value >= 1_000_000_000:
        return format_number(value / 1_000_000_000, 2), "Mr"
    if abs_value >= 1_000_000:
        decimals = 2 if abs_value < 10_000_000 else 1
        return format_number(value / 1_000_000, decimals), "Mn"
    if abs_value >= 1_000:
        return format_number(value / 1_000, 1), "bin"
    return format_number(value, 0), ""


def format_tl(value):
    """66_439_831 -> '₺66,4 Mn'"""
    number, unit = split_amount(value)
    return f"₺{number} {unit}".strip()


def split_kg(value):
    """127_578 -> ('127,6', 'bin kg')"""
    if abs(value) >= 1_000_000:
        return format_number(value / 1_000_000, 2), "Mn kg"
    if abs(value) >= 1_000:
        return format_number(value / 1_000, 1), "bin kg"
    return format_number(value, 0), "kg"


def format_kg(value):
    number, unit = split_kg(value)
    return f"{number} {unit}"


def format_pct(value, decimals=1):
    """37.66 -> '%37,7'"""
    return f"%{format_number(value, decimals)}"


def month_name(period):
    return f"{MONTH_NAMES[period.month - 1]}"


def month_dative(period):
    return _MONTH_DATIVE[MONTH_NAMES[period.month - 1]]


def period_label(period):
    """pd.Period -> 'Mart 2025' ya da 'Ç1 2025'"""
    if period is None:
        return ""
    if period.freqstr.startswith("Q"):
        return f"Ç{period.quarter} {period.year}"
    return f"{MONTH_NAMES[period.month - 1]} {period.year}"


def period_short(period):
    """pd.Period -> 'Mart' ya da 'Ç1'"""
    if period is None:
        return ""
    if period.freqstr.startswith("Q"):
        return f"Ç{period.quarter}"
    return MONTH_NAMES[period.month - 1]


def period_dative(period):
    if period.freqstr.startswith("Q"):
        return "önceki çeyreğe"
    return month_dative(period)


# --- Sayılara Türkçe ek getirme: 33’ten, 23’e, %57’sini ---
_DIGIT_WORDS = ["sıfır", "bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz"]
_TEN_WORDS = ["", "on", "yirmi", "otuz", "kırk", "elli", "altmış", "yetmiş", "seksen", "doksan"]
_VOWELS = "aeıioöuü"
_FRONT = "eiöü"
_VOICELESS = "çfhkpsşt"


def _last_word(n):
    n = abs(int(n))
    if n == 0:
        return "sıfır"
    if n % 1000 == 0:
        return "bin"
    if n % 100 == 0:
        return "yüz"
    if n % 10 == 0:
        return _TEN_WORDS[(n % 100) // 10]
    return _DIGIT_WORDS[n % 10]


def number_suffix(n, case):
    """Bir sayıya gelen eki döndürür.

    case: "den" (ayrılma: 33’ten), "e" (yönelme: 23’e), "si" (iyelik: %77’si),
          "sini" (iyelik+belirtme: %57’sini)
    """
    return word_suffix(_last_word(n), case)


def word_suffix(word, case):
    """Bir kelimeye gelen eki ünlü uyumuna göre seçer: İzmir -> 'den', Konya -> 'dan'."""
    word = word.lower().replace("i̇", "i")
    last_vowel = [ch for ch in word if ch in _VOWELS][-1]
    ends_with_vowel = word[-1] in _VOWELS
    front = last_vowel in _FRONT
    if case == "den":
        consonant = "t" if word[-1] in _VOICELESS else "d"
        return consonant + ("en" if front else "an")
    if case == "de":
        consonant = "t" if word[-1] in _VOICELESS else "d"
        return consonant + ("e" if front else "a")
    if case == "e":
        return ("y" if ends_with_vowel else "") + ("e" if front else "a")
    if case == "si":
        four = {"e": "i", "i": "i", "a": "ı", "ı": "ı", "o": "u", "u": "u", "ö": "ü", "ü": "ü"}[last_vowel]
        return ("s" if ends_with_vowel else "") + four
    if case == "sini":
        four = {"e": "i", "i": "i", "a": "ı", "ı": "ı", "o": "u", "u": "u", "ö": "ü", "ü": "ü"}[last_vowel]
        return ("s" if ends_with_vowel else "") + four + "n" + four
    raise ValueError(case)


def name_with_suffix(name, case):
    """name_with_suffix('İzmir', 'den') -> 'İzmir’den'"""
    return f"{name}’{word_suffix(name.split()[-1], case)}"


def with_suffix(n, case, prefix=""):
    """with_suffix(33, 'den') -> '33’ten'"""
    return f"{prefix}{n}’{number_suffix(n, case)}"
