import pandas as pd
import numpy as np

def analyze_specific_store(file_path, timestamp_label, store_column, store_id_to_analyze, target_label):
    """
    Belirli bir mağazanın verisini inceler ve potansiyel sorunları (NaN/0 değerleri, boşluklar) analiz eder.

    Args:
        file_path (str): CSV dosyasının yolu.
        timestamp_label (str): Zaman sütununun adı.
        store_column (str): Mağaza ID'lerinin bulunduğu sütun adı.
        store_id_to_analyze (int): İncelenecek mağazanın ID'si.
        target_label (str): Hedef (satış) sütununun adı.
    """
    try:
        # Veriyi oku
        df = pd.read_csv(file_path, index_col=timestamp_label, parse_dates=True)
        
        # Belirli mağazayı filtrele
        store_df = df[df[store_column] == store_id_to_analyze].copy()
        
        if store_df.empty:
            print(f"Hata: {store_id_to_analyze} ID'li mağaza veri setinde bulunamadı.")
            return
            
        print(f"\n--- {store_id_to_analyze} ID'li mağaza için analiz ---")
        
        # Veri setini baştan sona sırala (zaman serisi için önemli)
        store_df.sort_index(inplace=True)
        
        # 1. Eksik (NaN) değerleri kontrol et
        null_count = store_df[target_label].isnull().sum()
        print(f"Hedef sütunda (Target: '{target_label}') toplam eksik (NaN) değer sayısı: {null_count}")
        
        if null_count > 0:
            print("Tespit: Hedef sütunda eksik NaN değerleri bulunuyor.")

        # 2. Sıfır değerleri kontrol et
        zero_count = (store_df[target_label] == 0).sum()
        print(f"Hedef sütunda (Target: '{target_label}') toplam sıfır (0) değer sayısı: {zero_count}")
        
        if zero_count > 0:
            print(f"Tespit: Hedef sütunda {zero_count} adet sıfır değeri bulunuyor.")
            # Sıfır değerlerinin bulunduğu tarih aralığını bul
            zero_dates = store_df[store_df[target_label] == 0].index
            if len(zero_dates) > 0:
                print(f"Sıfır değerlerinin bulunduğu ilk 5 tarih:")
                for date in zero_dates[:5]:
                    print(f" - {date.strftime('%Y-%m-%d')}")
        
        # 3. Zaman serisindeki boşlukları (irregular index) kontrol et
        time_diff = store_df.index.to_series().diff().dt.days
        if time_diff.max() > 1:
            print("\nTespit: Zaman serisi indeksinde 1 günden uzun boşluklar bulunuyor.")
            long_gaps = time_diff[time_diff > 1].dropna()
            if not long_gaps.empty:
                print("1 günden uzun boşlukların olduğu ilk 5 tarih:")
                for date in long_gaps.index[:5]:
                    print(f" - {date.strftime('%Y-%m-%d')} tarihinden sonra")

        # Sonuç özeti
        print("\nAnaliz tamamlandı. Potansiyel sorunlar yukarıda listelendi.")

    except FileNotFoundError:
        print(f"Hata: Dosya yolu bulunamadı: {file_path}")
    except Exception as e:
        print(f"Bir hata oluştu: {e}")

# --- Kodu çalıştırmak için ---
if __name__ == "__main__":
    # Kendi dosya yolunu, sütun isimlerini ve mağaza ID'sini buraya gir
    # Örneğin: 'walmart-sales-dataset-of-45stores.csv'
    # 'Date'
    # 'Store'
    # 89
    # 'Sales'

    walmart_file_path = r"D:\İndirilenler\train (2).csv"
    walmart_timestamp_label = "Date"
    walmart_store_column = "Store"
    store_id_to_check = 89
    walmart_target_label = "Sales"
    
    analyze_specific_store(walmart_file_path, walmart_timestamp_label, walmart_store_column, store_id_to_check, walmart_target_label)