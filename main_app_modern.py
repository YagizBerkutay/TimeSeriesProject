import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
import pandas as pd
import numpy as np
import os
import sys
from config import COLORS, FONTS, APP_TITLE, APP_WIDTH, APP_HEIGHT, CATEGORICAL_KEYWORDS
from data_preprocessor import DataPreprocessor
from gui_components_modern import FrequencyDialog, ErrorHandler
from analysis_app_modern import ModernTimeSeriesAnalysisApp

# DPI awareness ayarları
def setup_dpi_awareness():
    """DPI awareness ayarlarını yapılandırır"""
    try:
        if sys.platform.startswith('win'):
            # Windows için DPI awareness
            try:
                import ctypes
                ctypes.windll.shcore.SetProcessDpiAwareness(1)
            except:
                try:
                    ctypes.windll.user32.SetProcessDPIAware()
                except:
                    pass
    except Exception:
        pass

class ModernMainApp:
    """Modern CustomTkinter tabanlı ana uygulama sınıfı"""
    
    def __init__(self):
        # DPI awareness ayarla
        setup_dpi_awareness()
        
        self.root = ctk.CTk()
        self.root.title(APP_TITLE)
        
        # Responsive boyutlandırma
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        # Ekran boyutuna göre uygulama boyutunu ayarla
        app_width = min(1200, screen_width - 100)
        app_height = min(800, screen_height - 100)
        
        self.root.geometry(f"{app_width}x{app_height}")
        self.root.minsize(800, 600)
        
        # Pencereyi ortala
        x = (screen_width - app_width) // 2
        y = (screen_height - app_height) // 2
        self.root.geometry(f"{app_width}x{app_height}+{x}+{y}")
        
        # Hata yakalama
        self.root.report_callback_exception = self.handle_exception
        
        self.file_path = None
        self.preprocessor = DataPreprocessor()
        
        self.setup_ui()
        self.setup_keyboard_shortcuts()

    def handle_exception(self, exc_type, exc_value, exc_traceback):
        """Hataları yakalar ve loglar"""
        error_msg = f"Hata türü: {exc_type.__name__}\nHata: {exc_value}"
        print(f"Uygulama hatası: {error_msg}")
        try:
            messagebox.showerror("Hata", f"Bir hata oluştu:\n{error_msg}")
        except:
            pass

    def setup_keyboard_shortcuts(self):
        """Klavye kısayollarını ayarlar"""
        try:
            self.root.bind('<Return>', self.run_analysis_event)
            self.root.bind('<Control-o>', self.select_file_event)
        except Exception as e:
            print(f"Klavye kısayolları ayarlanamadı: {e}")

    def run_analysis_event(self, event):
        """Enter tuşu ile analiz başlatma"""
        try:
            self.run_analysis()
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def select_file_event(self, event):
        """Ctrl+O ile dosya seçimi"""
        try:
            self.select_file()
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def setup_ui(self):
        """Ana UI bileşenlerini oluşturur"""
        try:
            # Ana grid yapısı - responsive
            self.root.grid_columnconfigure(1, weight=1)
            self.root.grid_rowconfigure(0, weight=1)
            
            # Sol panel (sidebar) - responsive genişlik
            self.create_sidebar()
            
            # Sağ panel (ana içerik)
            self.create_main_content()
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def create_sidebar(self):
        """Sol sidebar panelini oluşturur - responsive"""
        try:
            # Ekran boyutuna göre sidebar genişliği
            screen_width = self.root.winfo_screenwidth()
            sidebar_width = min(300, screen_width // 4)
            
            sidebar = ctk.CTkFrame(self.root, width=sidebar_width, corner_radius=0)
            sidebar.grid(row=0, column=0, rowspan=4, sticky="nsew")
            sidebar.grid_rowconfigure(4, weight=1)
            sidebar.grid_columnconfigure(0, weight=1)
            
            # Logo ve başlık - responsive font boyutu
            logo_label = ctk.CTkLabel(sidebar, text="📊", font=ctk.CTkFont(size=32))
            logo_label.grid(row=0, column=0, padx=15, pady=(15, 5))
            
            title_label = ctk.CTkLabel(sidebar, text="Zaman Serisi\nAnaliz", 
                                       font=ctk.CTkFont(size=20, weight="bold"))
            title_label.grid(row=1, column=0, padx=15, pady=(0, 20))
            
            # Dosya seçimi bölümü
            self.create_file_section(sidebar)
            
            # Ayarlar bölümü
            self.create_settings_section(sidebar)
            
            # Başlat butonu
            self.create_start_button(sidebar)
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def create_file_section(self, parent):
        """Dosya seçimi bölümünü oluşturur - responsive"""
        try:
            file_frame = ctk.CTkFrame(parent)
            file_frame.grid(row=2, column=0, padx=15, pady=(0, 15), sticky="ew")
            file_frame.grid_columnconfigure(0, weight=1)
            
            file_label = ctk.CTkLabel(file_frame, text="📁 Dosya Seçimi", 
                                      font=ctk.CTkFont(size=14, weight="bold"))
            file_label.pack(pady=8)
            
            self.file_path_label = ctk.CTkLabel(file_frame, text="Henüz dosya seçilmedi", 
                                                font=ctk.CTkFont(size=11),
                                                text_color="gray",
                                                wraplength=250)
            self.file_path_label.pack(pady=3)
            
            select_file_btn = ctk.CTkButton(file_frame, text="📂 Dosya Seç", 
                                            command=self.select_file,
                                            font=ctk.CTkFont(size=12, weight="bold"),
                                            height=35)
            select_file_btn.pack(pady=8, padx=10, fill="x")
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def create_settings_section(self, parent):
        """Ayarlar bölümünü oluşturur - responsive"""
        try:
            settings_frame = ctk.CTkFrame(parent)
            settings_frame.grid(row=3, column=0, padx=15, pady=(0, 15), sticky="ew")
            settings_frame.grid_columnconfigure(0, weight=1)
            
            settings_label = ctk.CTkLabel(settings_frame, text="⚙️ Analiz Ayarları", 
                                          font=ctk.CTkFont(size=14, weight="bold"))
            settings_label.pack(pady=8)
            
            # Zaman etiketi
            time_label = ctk.CTkLabel(settings_frame, text="Zaman Etiketi:", 
                                      font=ctk.CTkFont(size=11, weight="bold"))
            time_label.pack(anchor="w", padx=12, pady=(8, 3))
            
            self.timestamp_entry = ctk.CTkEntry(settings_frame, 
                                                placeholder_text="Örn: Tarih, Date, Zaman",
                                                font=ctk.CTkFont(size=11),
                                                height=30)
            self.timestamp_entry.pack(fill="x", padx=12, pady=(0, 8))
            
            # Hedef etiket
            target_label = ctk.CTkLabel(settings_frame, text="Hedef Etiketi:", 
                                        font=ctk.CTkFont(size=11, weight="bold"))
            target_label.pack(anchor="w", padx=12, pady=(8, 3))
            
            self.target_entry = ctk.CTkEntry(settings_frame, 
                                             placeholder_text="Örn: Satış, Sales, Değer",
                                             font=ctk.CTkFont(size=11),
                                             height=30)
            self.target_entry.pack(fill="x", padx=12, pady=(0, 12))
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def create_start_button(self, parent):
        """Başlat butonunu oluşturur - responsive"""
        try:
            start_btn = ctk.CTkButton(parent, text="🚀 Analizi Başlat", 
                                      command=self.run_analysis,
                                      font=ctk.CTkFont(size=14, weight="bold"),
                                      height=45)
            start_btn.grid(row=4, column=0, padx=15, pady=15, sticky="ew")
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def create_main_content(self):
        """Ana içerik panelini oluşturur - responsive"""
        try:
            main_frame = ctk.CTkFrame(self.root)
            main_frame.grid(row=0, column=1, padx=15, pady=15, sticky="nsew")
            main_frame.grid_columnconfigure(0, weight=1)
            main_frame.grid_rowconfigure(1, weight=1)
            
            # Hoş geldin mesajı - responsive font
            welcome_label = ctk.CTkLabel(main_frame, 
                                         text="Zaman Serisi Analiz Uygulamasına Hoş Geldiniz!",
                                         font=ctk.CTkFont(size=20, weight="bold"))
            welcome_label.grid(row=0, column=0, pady=15)
            
            # Yardım kartları - responsive grid
            self.create_help_cards(main_frame)
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def create_help_cards(self, parent):
        """Yardım kartlarını oluşturur - responsive"""
        try:
            cards_frame = ctk.CTkFrame(parent)
            cards_frame.grid(row=1, column=0, padx=15, pady=15, sticky="nsew")
            
            # Responsive grid yapısı
            cards_frame.grid_columnconfigure((0, 1), weight=1)
            cards_frame.grid_rowconfigure((0, 1), weight=1)
            
            # Kart 1: Dosya Formatları
            card1 = ctk.CTkFrame(cards_frame)
            card1.grid(row=0, column=0, padx=8, pady=8, sticky="nsew")
            card1.grid_columnconfigure(0, weight=1)
            card1.grid_rowconfigure(1, weight=1)
            
            card1_title = ctk.CTkLabel(card1, text="📄 Desteklenen Formatlar", 
                                       font=ctk.CTkFont(size=14, weight="bold"))
            card1_title.grid(row=0, column=0, pady=8)
            
            card1_text = ctk.CTkLabel(card1, 
                                      text="• CSV (.csv)\n• Excel (.xlsx)\n• Tarih sütunu standart formatta olmalı",
                                      font=ctk.CTkFont(size=11),
                                      justify="left",
                                      wraplength=200)
            card1_text.grid(row=1, column=0, pady=8, padx=12, sticky="nsew")
            
            # Kart 2: Kullanım
            card2 = ctk.CTkFrame(cards_frame)
            card2.grid(row=0, column=1, padx=8, pady=8, sticky="nsew")
            card2.grid_columnconfigure(0, weight=1)
            card2.grid_rowconfigure(1, weight=1)
            
            card2_title = ctk.CTkLabel(card2, text="💡 Kullanım", 
                                       font=ctk.CTkFont(size=14, weight="bold"))
            card2_title.grid(row=0, column=0, pady=8)
            
            card2_text = ctk.CTkLabel(card2, 
                                      text="• Zaman Etiketi: Tarih/saat sütunu\n• Hedef Etiket: Analiz edilecek değer\n• Ctrl+O: Dosya seç\n• Enter: Analizi başlat",
                                      font=ctk.CTkFont(size=11),
                                      justify="left",
                                      wraplength=200)
            card2_text.grid(row=1, column=0, pady=8, padx=12, sticky="nsew")
            
            # Kart 3: Özellikler
            card3 = ctk.CTkFrame(cards_frame)
            card3.grid(row=1, column=0, padx=8, pady=8, sticky="nsew")
            card3.grid_columnconfigure(0, weight=1)
            card3.grid_rowconfigure(1, weight=1)
            
            card3_title = ctk.CTkLabel(card3, text="🔧 Analiz Özellikleri", 
                                       font=ctk.CTkFont(size=14, weight="bold"))
            card3_title.grid(row=0, column=0, pady=8)
            
            card3_text = ctk.CTkLabel(card3, 
                                      text="• Zaman serisi grafikleri\n• Mevsimsellik analizi\n• Durağanlık testleri\n• Aykırı değer tespiti\n• Korelasyon analizi",
                                      font=ctk.CTkFont(size=11),
                                      justify="left",
                                      wraplength=200)
            card3_text.grid(row=1, column=0, pady=8, padx=12, sticky="nsew")
            
            # Kart 4: İpuçları
            card4 = ctk.CTkFrame(cards_frame)
            card4.grid(row=1, column=1, padx=8, pady=8, sticky="nsew")
            card4.grid_columnconfigure(0, weight=1)
            card4.grid_rowconfigure(1, weight=1)
            
            card4_title = ctk.CTkLabel(card4, text="💭 İpuçları", 
                                       font=ctk.CTkFont(size=14, weight="bold"))
            card4_title.grid(row=0, column=0, pady=8)
            
            card4_text = ctk.CTkLabel(card4, 
                                      text="• Verilerinizin temiz olduğundan emin olun\n• Tarih formatının tutarlı olması önemli\n• Büyük veri setleri için sabırlı olun\n• Sonuçları dikkatle yorumlayın",
                                      font=ctk.CTkFont(size=11),
                                      justify="left",
                                      wraplength=200)
            card4_text.grid(row=1, column=0, pady=8, padx=12, sticky="nsew")
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def select_file(self):
        """Dosya seçimi dialog'u - otomatik sütun tespiti ile"""
        try:
            self.file_path = filedialog.askopenfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("Excel files", "*.xlsx"), ("All files", "*.*")]
            )
            if self.file_path:
                if len(self.file_path) > 40:
                    display_path = "..." + self.file_path[-37:]
                else:
                    display_path = self.file_path
                self.file_path_label.configure(text=f"Seçilen: {display_path}")
                
                # Dosya seçildikten sonra sütunları otomatik tespit et
                self.auto_detect_columns()
                
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def auto_detect_columns(self):
        """Seçilen dosyadan sütunları otomatik tespit eder"""
        try:
            if not self.file_path:
                return
                
            # Dosyayı oku (timestamp olmadan)
            if self.file_path.endswith('.csv'):
                df = pd.read_csv(self.file_path)
            elif self.file_path.endswith('.xlsx'):
                df = pd.read_excel(self.file_path)
            else:
                return
            
            # Sütun isimlerini al
            columns = df.columns.tolist()
            
            # Tarih sütununu tespit et
            timestamp_keywords = ['date', 'tarih', 'time', 'zaman', 'datetime', 'timestamp', 'tarih_zaman']
            detected_timestamp = None
            
            for col in columns:
                col_lower = col.lower()
                if any(keyword in col_lower for keyword in timestamp_keywords):
                    detected_timestamp = col
                    break
            
            # Eğer tarih sütunu bulunamazsa, ilk sütunu kullan
            if not detected_timestamp and len(columns) > 0:
                detected_timestamp = columns[0]
            
            # Hedef sütunu tespit et (sayısal sütunlar arasından)
            numeric_columns = df.select_dtypes(include=[np.number]).columns.tolist()
            detected_target = None
            
            # Hedef sütun anahtar kelimeleri
            target_keywords = ['sales', 'satis', 'price', 'fiyat', 'value', 'deger', 'amount', 'miktar', 'quantity', 'adet', 'revenue', 'gelir', 'profit', 'kar']
            
            for col in numeric_columns:
                col_lower = col.lower()
                if any(keyword in col_lower for keyword in target_keywords):
                    detected_target = col
                    break
            
            # Eğer hedef sütun bulunamazsa, ilk sayısal sütunu kullan
            if not detected_target and len(numeric_columns) > 0:
                detected_target = numeric_columns[0]
            
            # Entry'leri güncelle
            if detected_timestamp:
                self.timestamp_entry.delete(0, tk.END)
                self.timestamp_entry.insert(0, detected_timestamp)
            
            if detected_target:
                self.target_entry.delete(0, tk.END)
                self.target_entry.insert(0, detected_target)
            
            # Kullanıcıya bilgi ver
            info_text = f"✅ Otomatik tespit edilen sütunlar:\n📅 Tarih: {detected_timestamp}\n🎯 Hedef: {detected_target}"
            messagebox.showinfo("Sütun Tespiti", info_text)
            
        except Exception as e:
            print(f"Sütun tespiti sırasında hata: {e}")
            # Hata durumunda sessizce devam et

    def run_analysis(self):
        """Analizi başlatır"""
        try:
            if not self.file_path:
                messagebox.showwarning("Uyarı", "Lütfen bir CSV veya Excel dosyası seçin.")
                return

            timestamp_label = self.timestamp_entry.get().strip()
            target_label = self.target_entry.get().strip()

            if not timestamp_label or not target_label:
                messagebox.showwarning("Uyarı", "Lütfen tüm etiketleri girin.")
                return
            
            # Veri yükleme
            df = self.preprocessor.prepare_data(self.file_path, timestamp_label)
            
            # Kategorik sütun tespiti
            categorical_column = self.preprocessor.detect_categorical_column(df, CATEGORICAL_KEYWORDS)
            
            # Frekans seçimi
            frequency_dialog = FrequencyDialog(self.root)
            frequency = frequency_dialog.show()
            
            if not frequency:
                return
            
            # Veri işleme
            df_processed = df.copy()
            
            if categorical_column:
                df_final = self.preprocessor.process_categorical_data(
                    df_processed, categorical_column, target_label, frequency
                )
            else:
                df_final = self.preprocessor.process_single_column_data(
                    df_processed, target_label, frequency
                )
            
            # Ana pencereyi kapat ve analiz penceresini aç
            self.root.destroy()
            analysis_app = ModernTimeSeriesAnalysisApp(df_final, target_label, categorical_column)
            analysis_app.run()
            
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def run(self):
        """Uygulamayı başlatır"""
        try:
            self.root.mainloop()
        except Exception as e:
            self.handle_exception(type(e), e, None)

def main():
    """Ana fonksiyon"""
    try:
        app = ModernMainApp()
        app.run()
    except Exception as e:
        print(f"Uygulama başlatılamadı: {e}")
        messagebox.showerror("Kritik Hata", f"Uygulama başlatılamadı:\n{e}")

if __name__ == "__main__":
    main() 