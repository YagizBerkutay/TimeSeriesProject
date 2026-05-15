#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Geliştirilmiş Tablo Görselleştirme Demo
Enhanced Table Visualization Demo

Bu script, zaman serisi analiz uygulamasının geliştirilmiş tablo özelliklerini gösterir.
This script demonstrates the enhanced table features of the time series analysis application.
"""

import pandas as pd
import numpy as np
import sys
import os
from datetime import datetime, timedelta

# Proje modüllerini import et
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from analysis_app_modern import ModernTimeSeriesAnalysisApp
from data_preprocessor import DataPreprocessor

def create_sample_data():
    """Örnek zaman serisi verisi oluşturur"""
    print("📊 Örnek veri oluşturuluyor...")
    
    # Tarih aralığı
    start_date = datetime(2020, 1, 1)
    end_date = datetime(2023, 12, 31)
    dates = pd.date_range(start=start_date, end=end_date, freq='D')
    
    # Ana trend
    trend = np.linspace(100, 150, len(dates))
    
    # Mevsimsellik (yıllık)
    seasonal = 10 * np.sin(2 * np.pi * np.arange(len(dates)) / 365.25)
    
    # Rastgele gürültü
    noise = np.random.normal(0, 5, len(dates))
    
    # Aykırı değerler ekle
    outliers = np.zeros(len(dates))
    outlier_indices = np.random.choice(len(dates), size=20, replace=False)
    outliers[outlier_indices] = np.random.normal(0, 30, 20)
    
    # Kategorik değişken
    categories = np.random.choice(['A', 'B', 'C'], size=len(dates))
    
    # Veriyi oluştur
    data = {
        'Tarih': dates,
        'Satis': trend + seasonal + noise + outliers,
        'Kategori': categories
    }
    
    df = pd.DataFrame(data)
    df.set_index('Tarih', inplace=True)
    
    print(f"✅ {len(df)} satır veri oluşturuldu")
    print(f"📅 Tarih aralığı: {df.index.min().strftime('%Y-%m-%d')} - {df.index.max().strftime('%Y-%m-%d')}")
    print(f"📊 Aykırı değer sayısı: {len(outlier_indices)}")
    
    return df

def main():
    """Ana fonksiyon"""
    print("🚀 Geliştirilmiş Tablo Görselleştirme Demo")
    print("=" * 50)
    
    try:
        # Örnek veri oluştur
        df = create_sample_data()
        
        # Veri ön işleme
        preprocessor = DataPreprocessor()
        
        # Aykırı değerleri tespit et
        outliers_iqr = preprocessor.detect_outliers(df['Satis'], method='iqr')
        outliers_zscore = preprocessor.detect_outliers(df['Satis'], method='zscore')
        
        print(f"\n🔍 Aykırı Değer Analizi:")
        print(f"   IQR Yöntemi: {outliers_iqr.sum()} aykırı değer")
        print(f"   Z-Score Yöntemi: {outliers_zscore.sum()} aykırı değer")
        
        # Modern analiz uygulamasını başlat
        print("\n🖥️ Modern analiz uygulaması başlatılıyor...")
        print("📋 Özellikler:")
        print("   • Geliştirilmiş tablo görselleştirme")
        print("   • Aykırı değer detay tabloları")
        print("   • İstatistiksel özet tabloları")
        print("   • Veri kalitesi raporu tabloları")
        print("   • Durağanlık testi sonuç tabloları")
        print("   • İlk 10 satır önizleme tablosu")
        
        app = ModernTimeSeriesAnalysisApp(
            df_final=df,
            target_label='Satis',
            categorical_column='Kategori'
        )
        
        print("\n✅ Uygulama başlatıldı!")
        print("💡 Kullanım:")
        print("   • Sol panelden analiz türünü seçin")
        print("   • Aykırı değer analizi için 'Aykırı Değer Analizi' butonuna tıklayın")
        print("   • Tabloları incelemek için sekmeleri kullanın")
        print("   • Sağ/sol ok tuşları ile kategoriler arası geçiş yapın")
        
        # Uygulamayı çalıştır
        app.run()
        
    except Exception as e:
        print(f"❌ Hata: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
