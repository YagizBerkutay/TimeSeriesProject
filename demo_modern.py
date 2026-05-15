#!/usr/bin/env python3
"""
Zaman Serisi Analiz Uygulaması - Modern UI Demo
===============================================

Bu script örnek zaman serisi verisi oluşturur ve modern UI'yi test eder.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

def generate_sample_data():
    """Örnek zaman serisi verisi oluşturur"""
    print("📊 Örnek veri oluşturuluyor...")
    
    # Tarih aralığı oluştur
    start_date = datetime(2022, 1, 1)
    end_date = datetime(2023, 12, 31)
    dates = pd.date_range(start=start_date, end=end_date, freq='D')
    
    # Temel trend ve mevsimsellik
    trend = np.linspace(100, 200, len(dates))
    seasonal = 50 * np.sin(2 * np.pi * np.arange(len(dates)) / 365.25)
    noise = np.random.normal(0, 10, len(dates))
    
    # Ana veri
    sales = trend + seasonal + noise
    
    # Mağaza kategorileri
    stores = ['Mağaza A', 'Mağaza B', 'Mağaza C']
    
    # Veri çerçeveleri oluştur
    data_frames = []
    
    for i, store in enumerate(stores):
        # Her mağaza için farklı trend ve mevsimsellik
        store_trend = trend + (i * 20)
        store_seasonal = seasonal * (0.8 + i * 0.2)
        store_noise = np.random.normal(0, 8, len(dates))
        store_sales = store_trend + store_seasonal + store_noise
        
        df = pd.DataFrame({
            'Tarih': dates,
            'Satış': store_sales,
            'Mağaza': store
        })
        data_frames.append(df)
    
    # Tüm verileri birleştir
    final_df = pd.concat(data_frames, ignore_index=True)
    
    # CSV dosyasına kaydet
    filename = 'sample_timeseries_data.csv'
    final_df.to_csv(filename, index=False)
    
    print(f"✅ Örnek veri oluşturuldu: {filename}")
    print(f"   - Toplam satır: {len(final_df):,}")
    print(f"   - Tarih aralığı: {final_df['Tarih'].min().strftime('%Y-%m-%d')} - {final_df['Tarih'].max().strftime('%Y-%m-%d')}")
    print(f"   - Mağaza sayısı: {len(stores)}")
    print(f"   - Ortalama satış: {final_df['Satış'].mean():.2f}")
    
    return filename

def show_usage_instructions():
    """Kullanım talimatlarını gösterir"""
    print("\n" + "="*60)
    print("🎯 KULLANIM TALİMATLARI")
    print("="*60)
    print()
    print("1. Modern UI'yi başlatın:")
    print("   python launcher.py")
    print()
    print("2. 'Modern UI' seçeneğini seçin")
    print()
    print("3. Dosya seçimi:")
    print("   - 'sample_timeseries_data.csv' dosyasını seçin")
    print()
    print("4. Analiz parametreleri:")
    print("   - Zaman Etiketi: 'Tarih'")
    print("   - Hedef Etiketi: 'Satış'")
    print()
    print("5. Frekans seçimi:")
    print("   - 'D' (Günlük) seçin")
    print()
    print("6. Analiz yapın:")
    print("   - Sol panelden analiz türünü seçin")
    print("   - Kategori filtreleme kullanın")
    print("   - Sonuçları inceleyin")
    print()
    print("💡 İpuçları:")
    print("   - Klavye kısayollarını kullanın (→, ←, Ctrl+S)")
    print("   - Farklı kategoriler arasında geçiş yapın")
    print("   - Tüm analiz türlerini deneyin")
    print()

def main():
    """Ana fonksiyon"""
    print("🚀 Zaman Serisi Analiz Uygulaması - Modern UI Demo")
    print("="*60)
    
    # Örnek veri oluştur
    data_file = generate_sample_data()
    
    # Kullanım talimatlarını göster
    show_usage_instructions()
    
    # Modern UI'yi başlatma seçeneği
    try:
        choice = input("Modern UI'yi şimdi başlatmak ister misiniz? (y/n): ").strip().lower()
        
        if choice in ['y', 'yes', 'evet', 'e']:
            print("\n🚀 Modern UI başlatılıyor...")
            from main_app_modern import main as run_modern_ui
            run_modern_ui()
        else:
            print("\n👋 Demo tamamlandı. Modern UI'yi daha sonra başlatabilirsiniz.")
            print("   python launcher.py")
            
    except ImportError:
        print("\n❌ Modern UI başlatılamadı.")
        print("   CustomTkinter yüklü değil. Lütfen 'pip install customtkinter' komutunu çalıştırın.")
    except KeyboardInterrupt:
        print("\n👋 Demo iptal edildi.")
    except Exception as e:
        print(f"\n❌ Hata oluştu: {e}")

if __name__ == "__main__":
    main() 