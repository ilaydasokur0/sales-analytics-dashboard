# 📊 Satış Analiz Dashboard

Python ve Streamlit kullanılarak geliştirilen bu proje, satış verilerinin etkileşimli olarak analiz edilmesini sağlayan bir dashboard uygulamasıdır. Kullanıcılar tarih (ay/çeyrek, çoklu seçim), il, müşteri ve ürün filtreleriyle verileri inceleyebilir; KPI kartları, performans grafikleri ve çeşitli analiz ekranları üzerinden satış performansını değerlendirebilir.

## 🚀 Özellikler

- **Kaydırmasız iki ekran**: *Özet* ekranı tek bakışta durumu gösterir; ayrıntılar *Detay* ekranındadır (1440×900 ve 1280×800 ekranlarda kaydırma gerekmez)
- **Otomatik özet ("Bu dönemde ne oldu?")**: Seçili döneme göre üç cümlelik yorum üretir; örneğin cirodaki değişimin fatura sayısından mı yoksa ortalama fatura tutarından mı geldiğini söyler
- **Karşılaştırmalı KPI kartları**: Ciro, satış miktarı, fatura sayısı ve ortalama fatura; önceki aya/çeyreğe göre değişim ve yıl ortalaması ile birlikte. Metrik tanımları kart başlığındaki bilgi ikonunda
- **Aylık trend**: Seçili ay koyu, karşılaştırılan ay açık koyu, yıl ortalaması kesikli çizgi; Ciro/Kilogram geçişi
- **Sıralamalar**: Müşteri, şehir ve ürün için yatay çubuklarla ilk 10 ve pay yüzdesi
- **Şehir bazında değişim**: Önceki döneme göre hangi şehrin ne kadar düştüğü/arttığı
- **Ciro dağılımı**: PL / PL değil, Sıvı / Toz ve müşteri yoğunlaşması (ilk 3 müşterinin payı)
- **Dinamik filtreleme**: Ay ve çeyrek (çoklu seçim), il, müşteri, ürün. İlk açılışta en son ay seçili gelir
- **Türkçe sayı biçimi**: ₺66,4 Mn, 127,6 bin kg, %37,7
- **Testler**: `pytest` ile biçimlendirme fonksiyonları ve farklı filtrelerle uygulamanın hatasız açılması test edilir

## 🗂️ Veri Kaynağı

Bu repoda dashboard, `generators/` altındaki script'lerle (`customer_generator.py`, `product_generator.py`, `invoice_generator.py`, `detail_generator.py`) üretilen **örnek/sahte veri** üzerinde çalışır. Tüm örnek veri seti, `main.py` çalıştırılarak tek seferde (sabit bir random seed ile, tekrarlanabilir şekilde) üretilir ve `data/` klasörüne CSV olarak yazılır.

> Projenin gerçek SAP REST API'lerinden (KPA/Customer/Product servisleri) canlı veri çeken bir entegrasyon sürümü de geliştirildi ve şirket içinde test edildi; ancak müşteri/şirket verisi içerdiği için o entegrasyon kodu ve gerçek veri **bu genel (public) repoya dahil edilmemiştir**. Bu repoda yalnızca örnek veriyle çalışan sürüm paylaşılmaktadır.

## 🛠️ Kullanılan Teknolojiler

- Python
- Streamlit
- Pandas
- NumPy
- HTML, CSS ve SVG (kartlar ve grafikler)
- Pytest

## 📷 Ekran Görüntüleri

### Özet
![Özet ekranı](docs/screenshots/ozet.png)

### Detay
![Detay ekranı](docs/screenshots/detay.png)

## 📁 Proje Yapısı

```
sales_dashboard/
│
├── components/
│   ├── sidebar.py       # Filtreler (ay/çeyrek ızgarası, il, müşteri, ürün)
│   ├── summary.py       # Özet ekranı
│   ├── detail.py        # Detay ekranı
│   └── ui.py            # Kart, çubuk, trend ve sparkline HTML/SVG parçaları
├── config/              # Sabitler, dosya yolları
├── data/                # Örnek/üretilmiş CSV veri dosyaları
├── docs/screenshots/    # README ekran görüntüleri
├── generators/          # Sahte/örnek veri üretici script'ler
├── services/
│   ├── analysis.py      # Veri yükleme, filtreleme, temel hesaplar
│   ├── dashboard_data.py# Seçili dönem ve önceki dönem verisi
│   ├── metrics.py       # Ekranlardaki tüm göstergeler ve otomatik özet cümleleri
│   └── formatters.py    # Türkçe sayı/tarih biçimlendirme
├── tests/               # pytest testleri
├── app.py               # Uygulamanın giriş noktası
├── main.py              # Örnek veri setini sabit bir seed ile üreten script
├── requirements.txt
└── styles.py            # Tema (CSS)
```

## ▶️ Çalıştırma

```bash
pip install -r requirements.txt --upgrade

# Örnek veri setini üret (data/ klasörünü doldurur)
python main.py

# Dashboard'u başlat
streamlit run app.py

# Testleri çalıştır
python -m pytest
```
