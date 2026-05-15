# Zaman Serisi Analiz Uygulaması - Modüler Versiyon

Bu proje, zaman serisi verilerini analiz etmek ve görselleştirmek için geliştirilmiş modüler bir Python uygulamasıdır.

## 🏗️ Proje Yapısı

```
Time Series Project/
├── config.py                 # Konfigürasyon ve sabitler
├── data_preprocessor.py      # Veri ön işleme işlemleri
├── gui_components.py         # GUI bileşenleri ve dialog'lar
├── plot_manager.py           # Grafik oluşturma ve yönetimi
├── analysis_app.py           # Ana analiz uygulaması
├── main_app.py               # Ana uygulama başlatıcı
├── timeSeries_modular.py     # Modüler versiyon ana dosyası
├── timeSeries.py             # Orijinal tek dosya versiyonu
└── README_modular.md         # Bu dosya
```

## 📦 Modüller ve Sorumlulukları

### 1. `config.py`
- **Sorumluluk**: Uygulama genelinde kullanılan sabitler ve konfigürasyon
- **İçerik**:
  - Renk paleti
  - Kategorik sütun anahtar kelimeleri
  - Frekans seçenekleri
  - Grafik boyutları

### 2. `data_preprocessor.py`
- **Sorumluluk**: Veri ön işleme işlemleri
- **İçerik**:
  - Veri yükleme ve hazırlama
  - Eksik veri işleme
  - Aykırı değer tespiti
  - Durağanlık testi
  - Kategorik veri işleme

### 3. `gui_components.py`
- **Sorumluluk**: GUI bileşenleri ve yardımcı sınıflar
- **İçerik**:
  - Frekans seçimi dialog'u
  - Temel frame sınıfları
  - Buton fabrikası
  - Metin gösterimi
  - Hata işleme

### 4. `plot_manager.py`
- **Sorumluluk**: Grafik oluşturma ve yönetimi
- **İçerik**:
  - Zaman serisi grafikleri
  - Dağılım grafikleri
  - Mevsimsellik grafikleri
  - Korelasyon grafikleri
  - Canvas oluşturma

### 5. `analysis_app.py`
- **Sorumluluk**: Ana analiz uygulaması
- **İçerik**:
  - Analiz paneli
  - Kategori yönetimi
  - Grafik gösterimi
  - İstatistiksel analizler

### 6. `main_app.py`
- **Sorumluluk**: Ana uygulama başlatıcı
- **İçerik**:
  - Dosya seçimi
  - Ayarlar paneli
  - Uygulama başlatma

## 🚀 Kullanım

### Gereksinimler
```bash
pip install -r requirements.txt
```

### Çalıştırma
```bash
python timeSeries_modular.py
```

## ✨ Modüler Yapının Avantajları

### 1. **Kod Organizasyonu**
- Her modül belirli bir sorumluluğa sahip
- Kod daha okunabilir ve anlaşılır
- Mantıksal gruplandırma

### 2. **Bakım Kolaylığı**
- Hata ayıklama daha kolay
- Değişiklikler izole edilmiş
- Test edilebilirlik artmış

### 3. **Yeniden Kullanılabilirlik**
- Modüller bağımsız olarak kullanılabilir
- Başka projelerde tekrar kullanılabilir
- Genişletme kolaylığı

### 4. **Takım Çalışması**
- Farklı geliştiriciler farklı modüller üzerinde çalışabilir
- Çakışma riski azalır
- Kod gözden geçirme daha kolay

### 5. **Performans**
- Sadece gerekli modüller yüklenir
- Bellek kullanımı optimize edilmiş
- Başlatma süresi kısalır

## 🔧 Geliştirme

### Yeni Özellik Ekleme
1. İlgili modülü belirleyin
2. Yeni fonksiyon/metod ekleyin
3. Gerekirse yeni modül oluşturun
4. Test edin

### Hata Ayıklama
- Her modül bağımsız olarak test edilebilir
- Hata kaynağı daha kolay tespit edilir
- Modüler yapı sayesinde etki alanı sınırlı

## 📊 Özellikler

- **Veri Yükleme**: CSV ve Excel dosyaları
- **Veri Ön İşleme**: Eksik veri, aykırı değer işleme
- **Görselleştirme**: Çeşitli zaman serisi grafikleri
- **İstatistiksel Analiz**: Durağanlık testi, korelasyon analizi
- **Kategori Yönetimi**: Çoklu kategori desteği
- **Modern GUI**: Kullanıcı dostu arayüz

## 🤝 Katkıda Bulunma

1. Fork yapın
2. Feature branch oluşturun (`git checkout -b feature/AmazingFeature`)
3. Commit yapın (`git commit -m 'Add some AmazingFeature'`)
4. Push yapın (`git push origin feature/AmazingFeature`)
5. Pull Request oluşturun

## 📞 İletişim
berkutay.ayhan@gmail.com

Sorularınız için issue açabilir veya pull request gönderebilirsiniz. Ayrıca yukarıda belirttiğim mailden iletişime geçebilirsiniz.

---

## 📝 Lisans

Bu proje MIT lisansı altında lisanslanmıştır. Detaylar için [LICENSE](LICENSE) dosyasına bakın.

---

**Not**: Bu proje eğitim amaçlı geliştirilmiştir.