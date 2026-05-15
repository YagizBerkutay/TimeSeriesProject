import tkinter as tk
from tkinter import filedialog
from config import COLORS, CATEGORICAL_KEYWORDS
from data_preprocessor import DataPreprocessor
from gui_components import FrequencyDialog, ErrorHandler
from analysis_app import TimeSeriesAnalysisApp

class MainApp:
    """Ana uygulama sınıfı"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("📊 Zaman Serisi Analiz Uygulaması")
        self.root.geometry("900x700")
        self.root.configure(bg=COLORS['light'])
        
        self.file_path = None
        self.preprocessor = DataPreprocessor()
        
        self.create_widgets()
        self.setup_keyboard_shortcuts()

    def setup_keyboard_shortcuts(self):
        """Klavye kısayollarını ayarlar"""
        self.root.bind('<Return>', self.run_analysis_event)

    def run_analysis_event(self, event):
        """Enter tuşu ile analiz başlatma"""
        self.run_analysis()

    def create_widgets(self):
        """Ana widget'ları oluşturur"""
        main_container = tk.Frame(self.root, bg=COLORS['light'])
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Başlık
        title_frame = tk.Frame(main_container, bg=COLORS['primary'], height=80)
        title_frame.pack(fill=tk.X, pady=(0, 20))
        title_frame.pack_propagate(False)
        
        title_label = tk.Label(title_frame, text="📊 Zaman Serisi Analiz Uygulaması", 
                                font=("Helvetica", 20, "bold"), 
                                fg=COLORS['white'], bg=COLORS['primary'])
        title_label.pack(expand=True)
        
        # Ana içerik
        content_frame = tk.Frame(main_container, bg=COLORS['white'])
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Sol panel
        left_panel = tk.Frame(content_frame, bg=COLORS['white'], width=400)
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 20))
        left_panel.pack_propagate(False)
        
        self.create_file_section(left_panel)
        self.create_settings_section(left_panel)
        
        # Sağ panel
        right_panel = tk.Frame(content_frame, bg=COLORS['white'])
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        self.create_help_section(right_panel)
        self.create_start_button(right_panel)

    def create_file_section(self, parent):
        """Dosya seçimi bölümünü oluşturur"""
        file_section = tk.Frame(parent, bg=COLORS['white'], relief=tk.RAISED, bd=1)
        file_section.pack(fill=tk.X, pady=(0, 20))
        
        file_title = tk.Label(file_section, text="📁 Dosya Seçimi", 
                              font=("Helvetica", 14, "bold"), 
                              fg=COLORS['primary'], bg=COLORS['white'])
        file_title.pack(pady=10)
        
        self.file_label = tk.Label(file_section, text="Henüz dosya seçilmedi", 
                                    font=("Helvetica", 10), 
                                    fg=COLORS['dark'], bg=COLORS['light'],
                                    wraplength=350, justify=tk.LEFT)
        self.file_label.pack(pady=5, padx=10, fill=tk.X)
        
        file_button = tk.Button(file_section, text="📂 Dosya Seç", 
                                command=self.select_file,
                                font=("Helvetica", 11, "bold"),
                                bg=COLORS['secondary'], fg=COLORS['white'],
                                relief=tk.FLAT, padx=20, pady=8,
                                cursor="hand2")
        file_button.pack(pady=10)

    def create_settings_section(self, parent):
        """Ayarlar bölümünü oluşturur"""
        settings_section = tk.Frame(parent, bg=COLORS['white'], relief=tk.RAISED, bd=1)
        settings_section.pack(fill=tk.X, pady=(0, 20))
        
        settings_title = tk.Label(settings_section, text="⚙️ Analiz Ayarları", 
                                   font=("Helvetica", 14, "bold"), 
                                   fg=COLORS['primary'], bg=COLORS['white'])
        settings_title.pack(pady=10)
        
        # Zaman etiketi
        time_label = tk.Label(settings_section, text="Zaman Etiketi:", 
                              font=("Helvetica", 11, "bold"), 
                              fg=COLORS['dark'], bg=COLORS['white'])
        time_label.pack(anchor=tk.W, padx=15, pady=(10, 5))
        
        self.timestamp_entry = tk.Entry(settings_section, 
                                        font=("Helvetica", 11),
                                        relief=tk.SOLID, bd=1,
                                        bg=COLORS['light'], fg=COLORS['dark'])
        self.timestamp_entry.pack(fill=tk.X, padx=15, pady=(0, 10))
        
        # Hedef etiket
        target_label = tk.Label(settings_section, text="Hedef Etiketi:", 
                                font=("Helvetica", 11, "bold"), 
                                fg=COLORS['dark'], bg=COLORS['white'])
        target_label.pack(anchor=tk.W, padx=15, pady=(10, 5))
        
        self.target_entry = tk.Entry(settings_section, 
                                     font=("Helvetica", 11),
                                     relief=tk.SOLID, bd=1,
                                     bg=COLORS['light'], fg=COLORS['dark'])
        self.target_entry.pack(fill=tk.X, padx=15, pady=(0, 15))

    def create_help_section(self, parent):
        """Yardım bölümünü oluşturur"""
        help_section = tk.Frame(parent, bg=COLORS['light'], relief=tk.RAISED, bd=1)
        help_section.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        help_title = tk.Label(help_section, text="💡 Kullanım Kılavuzu", 
                              font=("Helvetica", 14, "bold"), 
                              fg=COLORS['primary'], bg=COLORS['light'])
        help_title.pack(pady=10)
        
        help_text = """
• Zaman Etiketi: Tarih/saat bilgilerinin bulunduğu sütun adı
  Örnek: "Tarih", "Date", "Zaman"

• Hedef Etiket: Analiz etmek istediğiniz sayısal değerlerin 
  bulunduğu sütun adı
  Örnek: "Satış", "Sales", "Değer"

• Desteklenen formatlar: CSV (.csv), Excel (.xlsx)

• Veri formatı: Tarih sütununun standart tarih 
  formatında olduğundan emin olun
        """
        
        help_label = tk.Label(help_section, text=help_text, 
                              font=("Helvetica", 10), 
                              fg=COLORS['dark'], bg=COLORS['light'],
                              justify=tk.LEFT, wraplength=400)
        help_label.pack(pady=10, padx=15)

    def create_start_button(self, parent):
        """Başlat butonunu oluşturur"""
        start_button = tk.Button(parent, text="🚀 Analizi Başlat", 
                                 command=self.run_analysis,
                                 font=("Helvetica", 14, "bold"),
                                 bg=COLORS['success'], fg=COLORS['white'],
                                 relief=tk.FLAT, padx=30, pady=15,
                                 cursor="hand2")
        start_button.pack(pady=20)

    def select_file(self):
        """Dosya seçimi dialog'u"""
        self.file_path = filedialog.askopenfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("Excel files", "*.xlsx"), ("All files", "*.*")]
        )
        if self.file_path:
            if len(self.file_path) > 50:
                display_path = "..." + self.file_path[-47:]
            else:
                display_path = self.file_path
            self.file_label.config(text=f"Seçilen: {display_path}")
            
    def run_analysis(self):
        """Analizi başlatır"""
        if not self.file_path:
            ErrorHandler.show_warning("Uyarı", "Lütfen bir CSV veya Excel dosyası seçin.")
            return

        timestamp_label = self.timestamp_entry.get().strip()
        target_label = self.target_entry.get().strip()

        if not timestamp_label or not target_label:
            ErrorHandler.show_warning("Uyarı", "Lütfen tüm etiketleri girin.")
            return
        
        try:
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
            new_root = tk.Tk()
            TimeSeriesAnalysisApp(new_root, df_final, target_label, categorical_column)
            new_root.mainloop()
            
        except Exception as e:
            ErrorHandler.show_error("Hata", str(e))
            return

def main():
    """Ana fonksiyon"""
    root = tk.Tk()
    app = MainApp(root)
    root.mainloop()

if __name__ == "__main__":
    main() 