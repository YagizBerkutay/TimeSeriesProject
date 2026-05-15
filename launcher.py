#!/usr/bin/env python3
"""
Zaman Serisi Analiz Uygulaması - Launcher
==========================================

Bu script kullanıcıların klasik ve modern UI versiyonları arasında seçim yapmasını sağlar.
"""

import sys
import os
import subprocess

def check_dependencies():
    """Gerekli bağımlılıkları kontrol eder"""
    try:
        import pandas
        import numpy
        import matplotlib
        import seaborn
        import statsmodels
        import scipy
        import sklearn
        print("✅ Temel bağımlılıklar mevcut")
        return True
    except ImportError as e:
        print(f"❌ Eksik bağımlılık: {e}")
        print("Lütfen 'pip install -r requirements.txt' komutunu çalıştırın.")
        return False

def check_customtkinter():
    """CustomTkinter'ın mevcut olup olmadığını kontrol eder"""
    try:
        import customtkinter
        print("✅ CustomTkinter mevcut - Modern UI kullanılabilir")
        return True
    except ImportError:
        print("⚠️ CustomTkinter mevcut değil - Sadece klasik UI kullanılabilir")
        return False

def show_menu():
    """Ana menüyü gösterir"""
    print("\n" + "="*60)
    print("📊 ZAMAN SERİSİ ANALİZ UYGULAMASI")
    print("="*60)
    print("Lütfen kullanmak istediğiniz versiyonu seçin:")
    print()
    print("1. 🎨 Modern UI (CustomTkinter)")
    print("   - Daha modern ve güzel arayüz")
    print("   - Gelişmiş tema desteği")
    print("   - Daha iyi kullanıcı deneyimi")
    print()
    print("2. 📱 Klasik UI (Tkinter)")
    print("   - Geleneksel arayüz")
    print("   - Tüm sistemlerde çalışır")
    print("   - Daha az bağımlılık")
    print()
    print("3. 📋 Bağımlılıkları Kontrol Et")
    print("4. ❌ Çıkış")
    print()

def run_modern_ui():
    """Modern UI'yi başlatır"""
    try:
        print("🚀 Modern UI başlatılıyor...")
        from main_app_modern import main
        main()
    except ImportError as e:
        print(f"❌ Modern UI başlatılamadı: {e}")
        print("CustomTkinter yüklü değil. Lütfen 'pip install customtkinter' komutunu çalıştırın.")
    except Exception as e:
        print(f"❌ Hata oluştu: {e}")

def run_classic_ui():
    """Klasik UI'yi başlatır"""
    try:
        print("🚀 Klasik UI başlatılıyor...")
        from main_app import main
        main()
    except ImportError as e:
        print(f"❌ Klasik UI başlatılamadı: {e}")
    except Exception as e:
        print(f"❌ Hata oluştu: {e}")

def check_dependencies_detailed():
    """Detaylı bağımlılık kontrolü yapar"""
    print("\n🔍 BAĞIMLILIK KONTROLÜ")
    print("-" * 40)
    
    dependencies = [
        ("pandas", "Veri işleme"),
        ("numpy", "Sayısal hesaplamalar"),
        ("matplotlib", "Grafik oluşturma"),
        ("seaborn", "İstatistiksel grafikler"),
        ("statsmodels", "Zaman serisi analizi"),
        ("scipy", "Bilimsel hesaplamalar"),
        ("sklearn", "Makine öğrenmesi"),
        ("openpyxl", "Excel dosya desteği"),
        ("customtkinter", "Modern UI (opsiyonel)")
    ]
    
    all_good = True
    for dep, desc in dependencies:
        try:
            __import__(dep)
            print(f"✅ {dep:<15} - {desc}")
        except ImportError:
            print(f"❌ {dep:<15} - {desc}")
            all_good = False
    
    if not all_good:
        print("\n💡 Eksik bağımlılıkları yüklemek için:")
        print("   pip install -r requirements.txt")
    
    return all_good

def main():
    """Ana fonksiyon"""
    print("🔍 Sistem kontrol ediliyor...")
    
    # Temel bağımlılıkları kontrol et
    if not check_dependencies():
        input("\nDevam etmek için Enter'a basın...")
        return
    
    # CustomTkinter kontrolü
    has_customtkinter = check_customtkinter()
    
    while True:
        show_menu()
        
        if not has_customtkinter:
            print("⚠️ Modern UI mevcut değil (CustomTkinter yüklü değil)")
            print("   Sadece klasik UI seçeneği kullanılabilir.\n")
        
        try:
            choice = input("Seçiminizi yapın (1-4): ").strip()
            
            if choice == "1":
                if has_customtkinter:
                    run_modern_ui()
                else:
                    print("❌ Modern UI mevcut değil. Lütfen CustomTkinter'ı yükleyin.")
                    print("   pip install customtkinter")
            elif choice == "2":
                run_classic_ui()
            elif choice == "3":
                check_dependencies_detailed()
            elif choice == "4":
                print("👋 Görüşürüz!")
                break
            else:
                print("❌ Geçersiz seçim. Lütfen 1-4 arasında bir sayı girin.")
                
        except KeyboardInterrupt:
            print("\n👋 Görüşürüz!")
            break
        except Exception as e:
            print(f"❌ Beklenmeyen hata: {e}")
        
        input("\nDevam etmek için Enter'a basın...")

if __name__ == "__main__":
    main() 