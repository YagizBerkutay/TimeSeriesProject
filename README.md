# 📊 Zaman Serisi Analiz Uygulaması

Bu uygulama, kod bilgisi olmayan kullanıcıların bile kolayca zaman serisi analizi yapabilmesi için geliştirilmiş kullanıcı dostu bir arayüze sahiptir.

## 🚀 Özellikler

### 📈 Veri Ön İşleme
- **Çoklu Dosya Formatı Desteği**: CSV ve Excel dosyaları
- **Otomatik Veri Temizleme**: Eksik verilerin otomatik işlenmesi
- **Veri Kalitesi Kontrolü**: Eksik veri tespiti ve raporlama
- **Aykırı Değer Analizi**: IQR ve Z-Score yöntemleri ile aykırı değer tespiti

### 📊 Veri Görselleştirme
- **Veri Genel Bakış**: Zaman aralığı, veri boyutu, istatistiksel özet
- **İstatistiksel Özet**: Detaylı istatistiksel analiz
- **Veri Kalitesi Raporu**: Eksik veriler, veri tipleri, bellek kullanımı

### 📈 Temel Grafikler
- **Zaman Serisi Grafiği**: Ham veri görselleştirmesi
- **Hareketli Ortalama**: 7, 30, 90 günlük hareketli ortalamalar
- **Dağılım Grafikleri**: Histogram ve Box Plot

### 🔄 Mevsimsellik Analizi
- **Mevsimsellik Grafikleri**: Aylık ve çeyreklik mevsimsellik
- **Mevsimsel Ayrıştırma**: Trend, mevsimsellik ve artık bileşenleri

### 🔗 Korelasyon Analizi
- **Otomatik Korelasyon (ACF)**: Zaman gecikmesi korelasyonları
- **Kısmi Otomatik Korelasyon (PACF)**: Kısmi korelasyon analizi

### 📊 İstatistiksel Testler
- **Durağanlık Testi**: Augmented Dickey-Fuller testi
- **Aykırı Değer Tespiti**: IQR ve Z-Score yöntemleri

## 🛠️ Kurulum

1. **Gerekli kütüphaneleri yükleyin:**
```bash
pip install -r requirements.txt
```

2. **Uygulamayı çalıştırın:**
```bash
python timeSeries.py
```

## 📖 Kullanım Kılavuzu

### 1. Dosya Seçimi
- "Dosya Seç" butonuna tıklayın
- CSV veya Excel dosyanızı seçin
- Desteklenen formatlar: `.csv`, `.xlsx`

### 2. Zaman Serisi Ayarları
- **Zaman Etiketi**: Tarih/saat bilgilerinin bulunduğu sütun adını girin
  - Örnek: "Tarih", "Date", "Zaman"
- **Hedef Etiket**: Analiz etmek istediğiniz sayısal değerlerin bulunduğu sütun adını girin
  - Örnek: "Satış", "Sales", "Değer"

### 3. Frekans Seçimi
- Verinizin zaman frekansını seçin:
  - **D**: Günlük
  - **W**: Haftalık
  - **M**: Aylık
  - **Q**: Çeyreklik
  - **Y**: Yıllık
  - **H**: Saatlik
  - **T**: Dakikalık
  - **S**: Saniyelik

### 4. Analiz Menüsü
Uygulama açıldıktan sonra sol paneldeki menüden istediğiniz analizi seçebilirsiniz:

#### 📊 Veri Özeti
- **Veri Genel Bakış**: Temel veri bilgileri
- **İstatistiksel Özet**: Detaylı istatistikler
- **Veri Kalitesi Raporu**: Veri kalitesi analizi

#### 📈 Temel Grafikler
- **Zaman Serisi Grafiği**: Ham veri görselleştirmesi
- **Hareketli Ortalama**: Trend analizi
- **Dağılım Grafiği**: Veri dağılımı analizi

#### 🔄 Mevsimsellik
- **Mevsimsellik Grafikleri**: Aylık/çeyreklik analiz
- **Mevsimsel Ayrıştırma**: Bileşen analizi

#### 🔗 Korelasyon
- **ACF**: Otomatik korelasyon
- **PACF**: Kısmi otomatik korelasyon

#### 📊 İstatistiksel Testler
- **Durağanlık Testi**: ADF testi
- **Aykırı Değer Tespiti**: Anomali analizi

## 🎯 Örnek Kullanım Senaryoları

### Satış Verisi Analizi
1. Satış verilerinizi CSV formatında hazırlayın
2. Zaman Etiketi: "Tarih", Hedef Etiket: "Satış" olarak ayarlayın
3. Frekans: "Günlük" seçin
4. Analiz menüsünden "Veri Genel Bakış" ile başlayın
5. "Hareketli Ortalama" ile trend analizi yapın
6. "Mevsimsellik Grafikleri" ile mevsimsel etkileri inceleyin

### Finansal Veri Analizi
1. Hisse senedi verilerinizi yükleyin
2. Zaman Etiketi: "Date", Hedef Etiket: "Close" olarak ayarlayın
3. "Durağanlık Testi" ile veri karakteristiğini öğrenin
4. "ACF/PACF" ile korelasyon yapısını analiz edin

## 💡 İpuçları

- **Veri Formatı**: Tarih sütununuzun standart tarih formatında olduğundan emin olun
- **Eksik Veriler**: Uygulama eksik verileri otomatik olarak işleyecektir
- **Kategori Analizi**: Verinizde kategori sütunu varsa otomatik olarak tespit edilir
- **Klavye Kısayolları**: Sol/Sağ ok tuşları ile kategoriler arası geçiş yapabilirsiniz

## 🔧 Teknik Detaylar

### Desteklenen Dosya Formatları
- CSV (Comma Separated Values)
- Excel (.xlsx)

### Veri Ön İşleme Yöntemleri
- **Eksik Veri Doldurma**: Forward fill, backward fill, interpolasyon, ortalama
- **Aykırı Değer Tespiti**: IQR (Interquartile Range), Z-Score
- **Durağanlık Testi**: Augmented Dickey-Fuller testi

### Görselleştirme Özellikleri
- **Responsive Tasarım**: Farklı ekran boyutlarına uyum
- **Kategori Desteği**: Çoklu kategori analizi
- **Profesyonel Grafikler**: Matplotlib ve Seaborn kullanımı

## 🐛 Sorun Giderme

### Yaygın Hatalar
1. **Dosya Bulunamadı**: Dosya yolunun doğru olduğundan emin olun
2. **Sütun Adı Hatası**: Sütun adlarının tam olarak eşleştiğini kontrol edin
3. **Tarih Formatı**: Tarih sütununun standart formatta olduğunu doğrulayın

### Performans İpuçları
- Büyük dosyalar için işlem süresi uzun olabilir
- Çok fazla kategori varsa analiz yavaşlayabilir
- Bellek kullanımı veri boyutuna göre artar

## 📞 Destek

Herhangi bir sorun yaşarsanız veya önerileriniz varsa, lütfen iletişime geçin.

---

**Not**: Bu uygulama eğitim ve analiz amaçlı geliştirilmiştir. Ticari kullanım için ek testler ve doğrulamalar gerekebilir. 