#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Basit Aykırı Değer Test Scripti
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import matplotlib.pyplot as plt

def create_simple_test_data():
    """Basit test verisi oluşturur"""
    # Tarih aralığı
    dates = pd.date_range(start='2023-01-01', end='2023-12-31', freq='D')
    
    # Normal veri
    np.random.seed(42)
    normal_values = np.random.normal(100, 20, len(dates))
    
    # Aykırı değerler ekle
    outlier_indices = [50, 100, 150, 200, 250]
    outlier_values = [300, 350, 50, 400, 25]
    
    for idx, value in zip(outlier_indices, outlier_values):
        if idx < len(normal_values):
            normal_values[idx] = value
    
    # DataFrame oluştur
    df = pd.DataFrame({
        'date': dates,
        'value': normal_values
    })
    df.set_index('date', inplace=True)
    
    print(f"Test verisi oluşturuldu: {len(df)} satır")
    print(f"Veri aralığı: {df['value'].min():.2f} - {df['value'].max():.2f}")
    print(f"Aykırı değerler: {outlier_values}")
    
    return df

def detect_outliers(data, method='iqr'):
    """Aykırı değerleri tespit eder"""
    if method == 'iqr':
        Q1 = data.quantile(0.25)
        Q3 = data.quantile(0.75)
        IQR = Q3 - Q1
        outliers = (data < (Q1 - 1.5 * IQR)) | (data > (Q3 + 1.5 * IQR))
    elif method == 'zscore':
        z_scores = np.abs((data - data.mean()) / data.std())
        outliers = z_scores > 3
    else:
        outliers = pd.Series([False] * len(data), index=data.index)
    
    return outliers

def test_outlier_detection():
    """Aykırı değer tespitini test eder"""
    print("🔍 Aykırı Değer Tespiti Testi")
    print("=" * 40)
    
    # Test verisi oluştur
    df = create_simple_test_data()
    
    # Aykırı değerleri tespit et
    outliers_iqr = detect_outliers(df['value'], 'iqr')
    outliers_zscore = detect_outliers(df['value'], 'zscore')
    
    print(f"\n📊 IQR Aykırı Değerler: {outliers_iqr.sum()} adet")
    print(f"📊 Z-Score Aykırı Değerler: {outliers_zscore.sum()} adet")
    
    # Aykırı değerleri göster
    if outliers_iqr.sum() > 0:
        print("\n🔴 IQR Aykırı Değerler:")
        outlier_data = df[outliers_iqr]
        for idx, row in outlier_data.iterrows():
            print(f"   {idx.strftime('%Y-%m-%d')}: {row['value']:.2f}")
    
    if outliers_zscore.sum() > 0:
        print("\n🔴 Z-Score Aykırı Değerler:")
        outlier_data = df[outliers_zscore]
        for idx, row in outlier_data.iterrows():
            print(f"   {idx.strftime('%Y-%m-%d')}: {row['value']:.2f}")
    
    # Grafik oluştur
    plt.figure(figsize=(15, 6))
    
    # Box Plot
    plt.subplot(1, 2, 1)
    plt.boxplot(df['value'], patch_artist=True, showfliers=True,
               flierprops=dict(marker='o', markerfacecolor='red', markersize=10))
    plt.title('Box Plot - IQR Yöntemi')
    plt.ylabel('Değer')
    
    # Scatter Plot
    plt.subplot(1, 2, 2)
    normal_data = df[~outliers_zscore]
    outlier_data = df[outliers_zscore]
    
    plt.scatter(range(len(normal_data)), normal_data['value'], 
               color='blue', s=20, alpha=0.6, label='Normal Değerler')
    
    # Aykırı değerler için doğru indeksleri bul
    outlier_indices = [i for i, is_outlier in enumerate(outliers_zscore) if is_outlier]
    plt.scatter(outlier_indices, outlier_data['value'], 
               color='red', s=100, alpha=0.8, label='Aykırı Değerler')
    
    plt.title('Scatter Plot - Z-Score Yöntemi')
    plt.xlabel('Gözlem')
    plt.ylabel('Değer')
    plt.legend()
    
    plt.tight_layout()
    plt.show()
    
    print("\n✅ Test tamamlandı!")

if __name__ == "__main__":
    test_outlier_detection()
