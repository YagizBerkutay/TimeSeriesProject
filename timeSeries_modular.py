#!/usr/bin/env python3
"""
Zaman Serisi Analiz Uygulaması - Modüler Versiyon
==================================================

Bu uygulama zaman serisi verilerini analiz etmek ve görselleştirmek için geliştirilmiştir.
Modüler yapı sayesinde kod daha düzenli, bakımı kolay ve genişletilebilir hale getirilmiştir.

Modüller:
- config.py: Konfigürasyon ve sabitler
- data_preprocessor.py: Veri ön işleme işlemleri
- gui_components.py: GUI bileşenleri ve dialog'lar
- plot_manager.py: Grafik oluşturma ve yönetimi
- analysis_app.py: Ana analiz uygulaması
- main_app.py: Ana uygulama başlatıcı

Kullanım:
    python timeSeries_modular.py
"""

from main_app import main

if __name__ == "__main__":
    main() 