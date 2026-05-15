#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Modern Time Series Analysis App Test Script
Tests the improved scrollable frame functionality and outlier detection
"""

import sys
import os
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import matplotlib.pyplot as plt

# Add the current directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from analysis_app_modern import ModernTimeSeriesAnalysisApp
from main_app_modern import ModernMainApp

def create_test_data():
    """Test verisi oluşturur - aykırı değerler ile"""
    print("📊 Test verisi oluşturuluyor...")
    
    # Tarih aralığı
    start_date = datetime(2020, 1, 1)
    end_date = datetime(2023, 12, 31)
    dates = pd.date_range(start=start_date, end=end_date, freq='D')
    
    # Normal veri
    np.random.seed(42)
    n_days = len(dates)
    
    # Trend + mevsimsellik + gürültü
    trend = np.linspace(100, 200, n_days)
    seasonal = 20 * np.sin(2 * np.pi * np.arange(n_days) / 365.25)
    noise = np.random.normal(0, 10, n_days)
    
    # Normal değerler
    normal_values = trend + seasonal + noise
    
    # Aykırı değerler ekle
    outlier_indices = [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000]
    outlier_values = [350, 400, 50, 450, 30, 500, 25, 550, 20, 600]
    
    for idx, value in zip(outlier_indices, outlier_values):
        if idx < len(normal_values):
            normal_values[idx] = value
    
    # Kategorik veri ekle
    categories = ['A', 'B', 'C']
    category_data = np.random.choice(categories, n_days)
    
    # DataFrame oluştur - tarih sütunu olarak
    df = pd.DataFrame({
        'date': dates,
        'sales': normal_values,
        'category': category_data
    })
    
    # Tarih sütununu index olarak ayarla
    df.set_index('date', inplace=True)
    
    print(f"✅ Test verisi oluşturuldu: {len(df)} satır")
    print(f"📈 Veri aralığı: {df['sales'].min():.2f} - {df['sales'].max():.2f}")
    print(f"🎯 Aykırı değerler: {len(outlier_indices)} adet")
    print(f"📅 Tarih aralığı: {df.index.min().strftime('%Y-%m-%d')} - {df.index.max().strftime('%Y-%m-%d')}")
    
    return df

def test_direct_analysis():
    """Analiz uygulamasını doğrudan test eder"""
    print("\n🔬 Doğrudan Analiz Testi Başlatılıyor...")
    
    try:
        # Test verisi oluştur
        df = create_test_data()
        
        # Analiz uygulamasını başlat
        print("🚀 ModernTimeSeriesAnalysisApp başlatılıyor...")
        analysis_app = ModernTimeSeriesAnalysisApp(
            df_final=df,
            target_label='sales',
            categorical_column='category'
        )
        
        print("✅ Analiz uygulaması başlatıldı")
        print("📋 Kullanılabilir özellikler:")
        print("   • Scroll bar ile kaydırma")
        print("   • Zoom ve pan özellikleri")
        print("   • Aykırı değer tespiti")
        print("   • Kategori filtreleme")
        print("   • Responsive tasarım")
        
        # Uygulamayı çalıştır
        analysis_app.run()
        
    except Exception as e:
        print(f"❌ Test sırasında hata: {e}")
        import traceback
        traceback.print_exc()

def test_main_app():
    """Ana uygulamayı test eder"""
    print("\n🏠 Ana Uygulama Testi Başlatılıyor...")
    
    try:
        # Test verisi oluştur ve kaydet
        df = create_test_data()
        test_file = "test_data.csv"
        df.to_csv(test_file, index=False)
        print(f"💾 Test verisi kaydedildi: {test_file}")
        
        # Ana uygulamayı başlat
        print("🚀 ModernMainApp başlatılıyor...")
        main_app = ModernMainApp()
        
        print("✅ Ana uygulama başlatıldı")
        print("📋 Test adımları:")
        print("   1. 'Dosya Seç' butonuna tıklayın")
        print("   2. 'test_data.csv' dosyasını seçin")
        print("   3. Otomatik sütun tespitini bekleyin")
        print("   4. 'Analizi Başlat' butonuna tıklayın")
        print("   5. Frekans seçin (örn: Günlük)")
        print("   6. Analiz penceresinde aykırı değerleri kontrol edin")
        
        # Uygulamayı çalıştır
        main_app.run()
        
    except Exception as e:
        print(f"❌ Test sırasında hata: {e}")
        import traceback
        traceback.print_exc()

def test_outlier_detection():
    """Aykırı değer tespitini test eder"""
    print("\n🔍 Aykırı Değer Tespiti Testi...")
    
    try:
        # Test verisi oluştur
        df = create_test_data()
        
        # Aykırı değer tespiti
        from data_preprocessor import DataPreprocessor
        preprocessor = DataPreprocessor()
        
        # IQR yöntemi
        outliers_iqr = preprocessor.detect_outliers(df['sales'], method='iqr')
        print(f"📊 IQR Aykırı Değerler: {outliers_iqr.sum()} adet")
        
        # Z-Score yöntemi
        outliers_zscore = preprocessor.detect_outliers(df['sales'], method='zscore')
        print(f"📊 Z-Score Aykırı Değerler: {outliers_zscore.sum()} adet")
        
        # Aykırı değerleri göster
        if outliers_iqr.sum() > 0:
            print("🔴 IQR Aykırı Değerler:")
            outlier_data = df[outliers_iqr]
            for idx, row in outlier_data.iterrows():
                print(f"   {row.name.strftime('%Y-%m-%d')}: {row['sales']:.2f}")
        
        if outliers_zscore.sum() > 0:
            print("🔴 Z-Score Aykırı Değerler:")
            outlier_data = df[outliers_zscore]
            for idx, row in outlier_data.iterrows():
                print(f"   {row.name.strftime('%Y-%m-%d')}: {row['sales']:.2f}")
        
        print("✅ Aykırı değer tespiti tamamlandı")
        
    except Exception as e:
        print(f"❌ Aykırı değer testi sırasında hata: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("🧪 Modern Time Series Analysis App Test Suite")
    print("=" * 50)
    
    # Test seçenekleri
    print("\nTest seçenekleri:")
    print("1. Doğrudan Analiz Uygulaması")
    print("2. Ana Uygulama (Dosya Seçimi ile)")
    print("3. Aykırı Değer Tespiti Testi")
    print("4. Tüm Testler")
    
    try:
        choice = input("\nSeçiminizi yapın (1-4): ").strip()
        
        if choice == "1":
            test_direct_analysis()
        elif choice == "2":
            test_main_app()
        elif choice == "3":
            test_outlier_detection()
        elif choice == "4":
            test_outlier_detection()
            test_direct_analysis()
        else:
            print("❌ Geçersiz seçim. Doğrudan analiz uygulaması başlatılıyor...")
            test_direct_analysis()
            
    except KeyboardInterrupt:
        print("\n👋 Test iptal edildi.")
    except Exception as e:
        print(f"❌ Beklenmeyen hata: {e}")
        print("Doğrudan analiz uygulaması başlatılıyor...")
        test_direct_analysis()
