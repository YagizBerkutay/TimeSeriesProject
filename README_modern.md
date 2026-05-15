# 📊 Zaman Serisi Analiz Uygulaması - Modern UI

Modern CustomTkinter tabanlı zaman serisi analiz uygulaması. Bu uygulama, zaman serisi verilerini analiz etmek ve görselleştirmek için geliştirilmiş kapsamlı bir araçtır.

## ✨ Özellikler

### 🎨 Modern Arayüz
- **CustomTkinter** tabanlı modern ve şık arayüz
- **Dark/Light tema** desteği
- **Responsive tasarım** - farklı ekran boyutlarına uyum
- **Modern renk paleti** ve tipografi
- **Smooth animasyonlar** ve geçişler

### 📊 Analiz Özellikleri
- **Zaman serisi grafikleri** - temel ve gelişmiş görselleştirmeler
- **Mevsimsellik analizi** - aylık ve çeyreklik mevsimsellik grafikleri
- **Mevsimsel ayrıştırma** - trend, mevsimsellik ve artık bileşenleri
- **Durağanlık testleri** - Augmented Dickey-Fuller testi
- **Aykırı değer tespiti** - IQR ve Z-Score yöntemleri
- **Korelasyon analizi** - ACF ve PACF grafikleri
- **Hareketli ortalama** - farklı pencerelerle analiz
- **Dağılım analizi** - histogram ve box plot

### 🔧 Veri İşleme
- **Çoklu format desteği** - CSV, Excel (.xlsx)
- **Otomatik veri temizleme** - eksik değer işleme
- **Kategorik veri desteği** - farklı kategoriler için ayrı analiz
- **Frekans seçimi** - günlük, haftalık, aylık vb.
- **Veri kalitesi raporu** - detaylı veri analizi

### 🚀 Kullanıcı Deneyimi
- **Sezgisel navigasyon** - kolay kullanım
- **Klavye kısayolları** - hızlı erişim
- **Gerçek zamanlı güncelleme** - anlık sonuçlar
- **Hata yönetimi** - kullanıcı dostu hata mesajları
- **İlerleme göstergeleri** - uzun işlemler için

## 🛠️ Kurulum

### Gereksinimler
- Python 3.8 veya üzeri
- pip (Python paket yöneticisi)

### Adım 1: Bağımlılıkları Yükleyin
```bash
pip install -r requirements.txt
```

### Adım 2: Uygulamayı Başlatın
```bash
# Launcher ile (önerilen)
python launcher.py

# Doğrudan modern UI
python main_app_modern.py

# Klasik UI
python main_app.py
```

## 📁 Proje Yapısı

```
Time Series Project/
├── main_app_modern.py          # Modern ana uygulama
├── analysis_app_modern.py      # Modern analiz uygulaması
├── gui_components_modern.py    # Modern GUI bileşenleri
├── config.py                   # Konfigürasyon ve sabitler
├── data_preprocessor.py        # Veri ön işleme
├── launcher.py                 # Uygulama başlatıcı
├── requirements.txt            # Bağımlılıklar
├── README_modern.md           # Bu dosya
└── [klasik dosyalar]          # Eski versiyon dosyaları
```

## 🎯 Kullanım

### 1. Veri Hazırlama
- CSV veya Excel dosyanızı hazırlayın
- Tarih/saat sütununun standart formatta olduğundan emin olun
- Hedef değişken sütununun sayısal olduğundan emin olun

### 2. Uygulamayı Başlatma
```bash
python launcher.py
```

### 3. Modern UI Seçimi
- Launcher menüsünden "Modern UI" seçeneğini seçin
- Dosya seçin ve analiz parametrelerini girin
- Frekans seçimi yapın

### 4. Analiz Yapma
- Sol panelden analiz türünü seçin
- Kategori filtreleme (varsa) kullanın
- Sonuçları inceleyin ve yorumlayın

## 🎨 Tema Özelleştirme

### Tema Değiştirme
```python
# config.py dosyasında
ctk.set_appearance_mode("dark")  # "dark" veya "light"
ctk.set_default_color_theme("blue")  # "blue", "green", "dark-blue"
```

### Renk Paleti Özelleştirme
```python
# config.py dosyasında COLORS sözlüğünü düzenleyin
COLORS = {
    'primary': '#1e3a8a',
    'secondary': '#3b82f6',
    'accent': '#60a5fa',
    # ... diğer renkler
}
```

## ⌨️ Klavye Kısayolları

| Kısayol | İşlev |
|---------|-------|
| `Ctrl+O` | Dosya seç |
| `Enter` | Analizi başlat |
| `→` | Sonraki kategori |
| `←` | Önceki kategori |
| `Ctrl+S` | Grafik kaydet |

## 🔧 Gelişmiş Ayarlar

### Analiz Parametreleri
```python
# config.py dosyasında ANALYSIS_CONFIG'i düzenleyin
ANALYSIS_CONFIG = {
    'default_frequency': 'D',
    'rolling_windows': [7, 30, 90],
    'lag_periods': [1, 7, 30],
    'seasonal_period': 12,
    'outlier_threshold': 1.5,
    'max_features': 10
}
```

### Grafik Boyutları
```python
# config.py dosyasında FIGURE_SIZES'i düzenleyin
FIGURE_SIZES = {
    'small': (8, 5),
    'medium': (12, 6),
    'large': (14, 8),
    'wide': (16, 6),
    'tall': (10, 12)
}
```

## 📊 Desteklenen Veri Formatları

### CSV Dosyaları
```csv
Tarih,Satış,Mağaza
2023-01-01,100,A
2023-01-02,150,A
2023-01-03,120,A
```

### Excel Dosyaları (.xlsx)
- Aynı format CSV ile
- Çoklu sayfa desteği
- Otomatik format algılama

### Veri Gereksinimleri
- **Tarih sütunu**: Standart tarih formatı (YYYY-MM-DD)
- **Hedef sütun**: Sayısal değerler
- **Kategorik sütun** (opsiyonel): Metin veya sayısal kategoriler

## 🚀 Performans Optimizasyonu

### Büyük Veri Setleri İçin
- Veri ön işleme ile boyutu küçültün
- Gereksiz sütunları kaldırın
- Uygun frekans seçin

### Bellek Yönetimi
- Grafikleri kapatın (otomatik)
- Uzun analizlerde ilerleme çubuğunu kullanın
- Sistem kaynaklarını izleyin

## 🐛 Sorun Giderme

### Yaygın Sorunlar

#### CustomTkinter Yükleme Hatası
```bash
pip install customtkinter
```

#### Matplotlib Backend Hatası
```python
import matplotlib
matplotlib.use('TkAgg')
```

#### Veri Okuma Hatası
- Dosya formatını kontrol edin
- Tarih sütununun doğru olduğundan emin olun
- Dosya yolunu kontrol edin

### Hata Raporlama
Hata durumunda:
1. Hata mesajını not edin
2. Python versiyonunu kontrol edin
3. Bağımlılıkları güncelleyin
4. GitHub issues'da rapor edin

## 🔄 Versiyon Geçmişi

### v2.0.0 (Modern UI)
- CustomTkinter entegrasyonu
- Modern tema sistemi
- Gelişmiş kullanıcı deneyimi
- Responsive tasarım

### v1.0.0 (Klasik UI)
- Temel zaman serisi analizi
- Tkinter tabanlı arayüz
- Temel grafik özellikleri

## 🤝 Katkıda Bulunma

1. Fork yapın
2. Feature branch oluşturun (`git checkout -b feature/amazing-feature`)
3. Commit yapın (`git commit -m 'Add amazing feature'`)
4. Push yapın (`git push origin feature/amazing-feature`)
5. Pull Request oluşturun

## 📄 Lisans

Bu proje MIT lisansı altında lisanslanmıştır. Detaylar için `LICENSE` dosyasına bakın.

## 📞 İletişim

- **Proje Linki**: [GitHub Repository]
- **Sorunlar**: [GitHub Issues]
- **Öneriler**: [GitHub Discussions]

## 🙏 Teşekkürler

- **CustomTkinter** ekibine modern UI framework'ü için
- **Pandas** ve **NumPy** ekibine veri işleme için
- **Matplotlib** ve **Seaborn** ekibine görselleştirme için
- **Statsmodels** ekibine zaman serisi analizi için

---

**Not**: Bu uygulama eğitim ve araştırma amaçlı geliştirilmiştir. Ticari kullanım için ek testler ve doğrulamalar gerekebilir. 