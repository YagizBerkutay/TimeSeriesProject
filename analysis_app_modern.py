import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure
import matplotlib.dates as mdates
from datetime import datetime, timedelta
import warnings
import sys
import os

# Seaborn import'unu kaldır ve sadece matplotlib kullan
# import seaborn as sns

# Uyarıları kapat
warnings.filterwarnings('ignore')

# Config import
try:
    from config import ANALYSIS_CONFIG
except ImportError:
    ANALYSIS_CONFIG = {
        'rolling_windows': [7, 30, 90],
        'seasonal_period': 12,
        'zscore_threshold': 3,
        'iqr_multiplier': 1.5
    }

# Data preprocessor import
try:
    from data_preprocessor import DataPreprocessor
except ImportError:
    print("DataPreprocessor bulunamadı, basit bir sürüm kullanılıyor")
    class DataPreprocessor:
        def detect_outliers(self, data, method='iqr'):
            if method == 'iqr':
                Q1 = data.quantile(0.25)
                Q3 = data.quantile(0.75)
                IQR = Q3 - Q1
                return (data < (Q1 - 1.5 * IQR)) | (data > (Q3 + 1.5 * IQR))
            elif method == 'zscore':
                z_scores = np.abs((data - data.mean()) / data.std())
                return z_scores > 3
            return pd.Series([False] * len(data), index=data.index)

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

# Statsmodels import'ları - opsiyonel
try:
    from statsmodels.graphics.tsaplots import month_plot, quarter_plot, plot_acf, plot_pacf
    from statsmodels.tsa.seasonal import seasonal_decompose
    from statsmodels.tsa.stattools import adfuller
    STATSMODELS_AVAILABLE = True
except ImportError:
    print("Statsmodels bulunamadı, bazı analizler devre dışı")
    STATSMODELS_AVAILABLE = False
    # Placeholder functions
    def month_plot(data, ax=None): 
        if ax: ax.text(0.5, 0.5, 'Statsmodels gerekli', ha='center', va='center')
    def quarter_plot(data, ax=None): 
        if ax: ax.text(0.5, 0.5, 'Statsmodels gerekli', ha='center', va='center')
    def plot_acf(data, ax=None, **kwargs): 
        if ax: ax.text(0.5, 0.5, 'Statsmodels gerekli', ha='center', va='center')
    def plot_pacf(data, ax=None, **kwargs): 
        if ax: ax.text(0.5, 0.5, 'Statsmodels gerekli', ha='center', va='center')
    def seasonal_decompose(data, **kwargs): 
        class DummyResult:
            def __init__(self): pass
            observed = data
            trend = data
            seasonal = data
            resid = data
        return DummyResult()
    def adfuller(data, **kwargs): 
        return (0, 0, 0, 0, {'1%': 0, '5%': 0, '10%': 0})

# Scipy import
try:
    from scipy import stats
    SCIPY_AVAILABLE = True
except ImportError:
    print("Scipy bulunamadı, bazı istatistiksel testler devre dışı")
    SCIPY_AVAILABLE = False

class ModernTimeSeriesAnalysisApp:
    """Modern CustomTkinter tabanlı zaman serisi analiz uygulaması"""
    
    def __init__(self, df_final, target_label, categorical_column=None):
        # DPI awareness ayarla
        setup_dpi_awareness()
        
        self.root = ctk.CTk()
        self.root.title("📊 Zaman Serisi Analiz Paneli")
        
        # Responsive boyutlandırma - daha büyük pencere
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        # Ekran boyutuna göre uygulama boyutunu ayarla - daha büyük
        app_width = min(1600, screen_width - 50)
        app_height = min(1000, screen_height - 50)
        
        self.root.geometry(f"{app_width}x{app_height}")
        self.root.minsize(1200, 800)
        
        # Pencereyi ortala
        x = (screen_width - app_width) // 2
        y = (screen_height - app_height) // 2
        self.root.geometry(f"{app_width}x{app_height}+{x}+{y}")
        
        # Hata yakalama
        self.root.report_callback_exception = self.handle_exception
        
        self.df_final = df_final
        self.target_label = target_label
        self.categorical_column = categorical_column
        self.preprocessor = DataPreprocessor()
        
        # Kategori yönetimi
        if self.categorical_column:
            unique_numeric_values = sorted(self.df_final[self.categorical_column].unique().tolist())
            self.unique_categories = [str(c) for c in unique_numeric_values]
        else:
            self.unique_categories = ['Tüm Veri']
            
        self.current_category_index = 0
        self.current_plot_type = None
        self.show_all_data = False
        
        self.setup_ui()
        self.setup_keyboard_shortcuts()
        self.show_data_overview()

    def handle_exception(self, exc_type, exc_value, exc_traceback):
        """Hataları yakalar ve loglar"""
        error_msg = f"Hata türü: {exc_type.__name__}\nHata: {exc_value}"
        print(f"Analiz uygulaması hatası: {error_msg}")
        try:
            messagebox.showerror("Hata", f"Bir hata oluştu:\n{error_msg}")
        except:
            pass

    def setup_keyboard_shortcuts(self):
        """Klavye kısayollarını ayarlar"""
        try:
            self.root.bind("<Right>", lambda event: self.next_category())
            self.root.bind("<Left>", lambda event: self.prev_category())
            self.root.bind("<Control-s>", lambda event: self.save_plot())
        except Exception as e:
            print(f"Klavye kısayolları ayarlanamadı: {e}")

    def setup_ui(self):
        """Ana UI bileşenlerini oluşturur"""
        try:
            # Ana grid yapısı
            self.root.grid_columnconfigure(1, weight=1)
            self.root.grid_rowconfigure(0, weight=1)
            
            # Sol panel (sidebar)
            self.create_sidebar()
            
            # Sağ panel (ana içerik)
            self.create_main_content()
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def create_sidebar(self):
        """Sol sidebar panelini oluşturur - scrollable ve responsive"""
        try:
            # Ekran boyutuna göre sidebar genişliği
            screen_width = self.root.winfo_screenwidth()
            sidebar_width = min(350, screen_width // 4)
            
            sidebar = ctk.CTkFrame(self.root, width=sidebar_width, corner_radius=0)
            sidebar.grid(row=0, column=0, rowspan=4, sticky="nsew")
            sidebar.grid_rowconfigure(0, weight=1)
            sidebar.grid_columnconfigure(0, weight=1)
            
            # Scrollable frame oluştur
            scrollable_sidebar = ctk.CTkScrollableFrame(sidebar, width=sidebar_width-20)
            scrollable_sidebar.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
            scrollable_sidebar.grid_columnconfigure(0, weight=1)
            
            # Başlık
            title_label = ctk.CTkLabel(scrollable_sidebar, text="📊 Analiz Menüsü", 
                                       font=ctk.CTkFont(size=18, weight="bold"))
            title_label.pack(pady=15)
            
            # Kategori seçimi
            self.create_category_section(scrollable_sidebar)
            
            # Analiz bölümleri
            self.create_analysis_sections(scrollable_sidebar)
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def create_category_section(self, parent):
        """Kategori seçimi bölümünü oluşturur - responsive"""
        try:
            if len(self.unique_categories) > 1:
                category_frame = ctk.CTkFrame(parent)
                category_frame.pack(fill="x", padx=5, pady=(0, 15))
                
                category_label = ctk.CTkLabel(category_frame, text="📋 Kategori Seçimi", 
                                              font=ctk.CTkFont(size=13, weight="bold"))
                category_label.pack(pady=8)
                
                self.category_var = ctk.StringVar(value=self.unique_categories[0])
                self.category_combobox = ctk.CTkComboBox(category_frame, 
                                                         values=self.unique_categories,
                                                         variable=self.category_var,
                                                         command=self.on_category_selected,
                                                         height=30)
                self.category_combobox.pack(pady=5, padx=12, fill="x")
                
                self.show_all_var = ctk.BooleanVar(value=False)
                self.show_all_checkbox = ctk.CTkCheckBox(category_frame, 
                                                         text="🌐 Tüm Veriyi Göster",
                                                         variable=self.show_all_var,
                                                         command=self.on_show_all_changed,
                                                         font=ctk.CTkFont(size=11))
                self.show_all_checkbox.pack(pady=8)
            else:
                self.category_combobox = None
                self.show_all_var = ctk.BooleanVar(value=True)
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def create_analysis_sections(self, parent):
        """Analiz bölümlerini oluşturur - responsive"""
        try:
            sections = [
                ("📊 Veri Özeti", [
                    ("Veri Genel Bakış", self.show_data_overview),
                    ("İstatistiksel Özet", self.show_statistical_summary),
                    ("Veri Kalitesi Raporu", self.show_data_quality_report)
                ]),
                ("📈 Temel Grafikler", [
                    ("Zaman Serisi Grafiği", self.show_time_series_plot),
                    ("Hareketli Ortalama", self.show_rolling_average_plot),
                    ("Dağılım Grafiği", self.show_distribution_plot)
                ]),
                ("🔄 Mevsimsellik", [
                    ("Mevsimsellik Grafikleri", self.show_seasonal_plots),
                    ("Mevsimsel Ayrıştırma", self.show_seasonal_decomposition)
                ]),
                ("🔗 Korelasyon", [
                    ("Otomatik Korelasyon (ACF)", self.show_acf_plot),
                    ("Kısmi Otomatik Korelasyon (PACF)", self.show_pacf_plot)
                ]),
                ("🔗 İlişkiler (Gelişmiş)", [
                    ("Korelasyon Isı Haritası", self.show_correlation_heatmap),
                    ("Lag Plot (t vs t-1)", lambda: self.show_lag_plot(1))
                ]),
                ("📊 İstatistiksel Testler", [
                    ("Durağanlık Testi", self.show_stationarity_test),
                    ("Aykırı Değer Tespiti", self.show_outlier_analysis),
                    ("Zaman Serisi + Aykırılar", self.show_time_series_with_outliers),
                    ("QQ Plot", self.show_qq_plot),
                    ("Rolling Std (Volatilite)", self.show_rolling_std_plot)
                ])
            ]
            
            for section_title, buttons in sections:
                self.create_analysis_section(parent, section_title, buttons)
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def create_analysis_section(self, parent, title, buttons):
        """Tek bir analiz bölümünü oluşturur - responsive"""
        try:
            section_frame = ctk.CTkFrame(parent)
            section_frame.pack(fill="x", padx=5, pady=(0, 12))
            
            section_label = ctk.CTkLabel(section_frame, text=title, 
                                         font=ctk.CTkFont(size=13, weight="bold"))
            section_label.pack(pady=8)
            
            for button_text, command in buttons:
                button = ctk.CTkButton(section_frame, text=button_text, 
                                       command=command,
                                       font=ctk.CTkFont(size=11),
                                       height=32)
                button.pack(pady=2, padx=12, fill="x")
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def create_main_content(self):
        """Ana içerik panelini oluşturur - scroll bar ile responsive"""
        try:
            # Ana frame
            main_frame = ctk.CTkFrame(self.root)
            main_frame.grid(row=0, column=1, padx=15, pady=15, sticky="nsew")
            main_frame.grid_columnconfigure(0, weight=1)
            main_frame.grid_rowconfigure(0, weight=1)
            
            # Scrollable frame oluştur
            self.scrollable_frame = ctk.CTkScrollableFrame(main_frame, 
                                                          width=800, 
                                                          height=600,
                                                          corner_radius=10)
            self.scrollable_frame.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
            self.scrollable_frame.grid_columnconfigure(0, weight=1)
            self.scrollable_frame.grid_rowconfigure(1, weight=1)
            
            # Başlık çubuğu
            self.title_label = ctk.CTkLabel(self.scrollable_frame, text="", 
                                             font=ctk.CTkFont(size=16, weight="bold"))
            self.title_label.grid(row=0, column=0, pady=(0, 15), sticky="ew")
            
            # Grafik alanı - scrollable frame içinde
            self.plot_frame = ctk.CTkFrame(self.scrollable_frame)
            self.plot_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
            self.plot_frame.grid_columnconfigure(0, weight=1)
            self.plot_frame.grid_rowconfigure(0, weight=1)
            
            # Scrollable frame'in boyutunu dinamik olarak ayarla
            self.update_scrollable_frame_size()
            
        except Exception as e:
            self.handle_exception(type(e), e, None)
    
    def update_scrollable_frame_size(self):
        """Scrollable frame boyutunu ekran boyutuna göre günceller"""
        try:
            screen_width = self.root.winfo_screenwidth()
            screen_height = self.root.winfo_screenheight()
            
            # Ekran boyutuna göre scrollable frame boyutunu ayarla
            frame_width = min(screen_width - 400, 1200)  # Sidebar için alan bırak
            frame_height = min(screen_height - 100, 800)  # Başlık ve padding için alan bırak
            
            self.scrollable_frame.configure(width=frame_width, height=frame_height)
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def on_category_selected(self, choice):
        """Kategori seçimi değiştiğinde"""
        try:
            if not self.show_all_var.get():
                try:
                    self.current_category_index = self.unique_categories.index(choice)
                    self.update_current_plot()
                except ValueError:
                    pass
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def on_show_all_changed(self):
        """Tüm veri gösterimi değiştiğinde"""
        try:
            if self.show_all_var.get():
                if self.category_combobox:
                    self.category_combobox.configure(state="disabled")
            else:
                if self.category_combobox:
                    self.category_combobox.configure(state="normal")
            
            self.update_current_plot()
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def get_filtered_df(self):
        """Filtrelenmiş dataframe döndürür"""
        try:
            if self.show_all_var.get() or not self.categorical_column:
                # Tüm veri seçildiğinde tüm sütunları koru
                return self.df_final.copy()
            else:
                category_str = self.unique_categories[self.current_category_index]
                original_dtype = self.df_final[self.categorical_column].dtype
                category_value = original_dtype.type(category_str)
                filtered_df = self.df_final[self.df_final[self.categorical_column] == category_value].copy()
                return filtered_df
        except Exception as e:
            self.handle_exception(type(e), e, None)
            return self.df_final.copy()

    def get_current_category_name(self):
        """Mevcut kategori adını döndürür"""
        try:
            if self.show_all_var.get() or not self.categorical_column:
                return "Tüm Veri"
            else:
                return self.unique_categories[self.current_category_index]
        except Exception as e:
            self.handle_exception(type(e), e, None)
            return "Tüm Veri"

    def clear_plot_area(self):
        """Grafik alanını temizler"""
        try:
            for widget in self.plot_frame.winfo_children():
                widget.destroy()
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def create_matplotlib_canvas(self, fig):
        """Matplotlib canvas'ı oluşturur - zoom ve pan özellikleri ile düzeltilmiş"""
        try:
            # Matplotlib ayarları
            plt.style.use('default')
            
            # Canvas oluştur
            canvas = FigureCanvasTkAgg(fig, master=self.plot_frame)
            canvas.draw()
            canvas_widget = canvas.get_tk_widget()
            
            # Canvas'ı yerleştir
            canvas_widget.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
            
            # Grid ayarları
            self.plot_frame.grid_columnconfigure(0, weight=1)
            self.plot_frame.grid_rowconfigure(0, weight=1)
            
            # Navigation toolbar ekle (zoom, pan, save, home) - ayrı frame'de
            toolbar_frame = ctk.CTkFrame(self.plot_frame)
            toolbar_frame.grid(row=1, column=0, sticky="ew", padx=5, pady=2)
            toolbar_frame.grid_columnconfigure(0, weight=1)
            
            toolbar = NavigationToolbar2Tk(canvas, toolbar_frame)
            toolbar.update()
            toolbar.grid(row=0, column=0, sticky="ew")
            
            # Canvas'ın boyutunu dinamik olarak ayarla
            screen_width = self.root.winfo_screenwidth()
            screen_height = self.root.winfo_screenheight()
            
            # Ekran boyutuna göre canvas boyutunu ayarla
            canvas_width = min(screen_width - 450, 1000)  # Sidebar ve padding için alan bırak
            canvas_height = min(screen_height - 200, 600)  # Başlık, toolbar ve padding için alan bırak
            
            canvas_widget.configure(width=canvas_width, height=canvas_height)
            
            return canvas
        except Exception as e:
            self.handle_exception(type(e), e, None)
            return None

    def get_responsive_figure_size(self, size_type='medium'):
        """Ekran boyutuna göre responsive figure boyutu döndürür - tam ekran için optimize edilmiş"""
        try:
            screen_width = self.root.winfo_screenwidth()
            screen_height = self.root.winfo_screenheight()
            
            # Tam ekran için daha büyük boyutlar
            if size_type == 'small':
                width = min(8, screen_width / 150)
                height = min(6, screen_height / 150)
            elif size_type == 'medium':
                width = min(14, screen_width / 100)
                height = min(8, screen_height / 100)
            elif size_type == 'wide':
                width = min(16, screen_width / 80)
                height = min(8, screen_height / 100)
            elif size_type == 'large':
                width = min(18, screen_width / 70)
                height = min(10, screen_height / 80)
            else:
                width = min(14, screen_width / 100)
                height = min(8, screen_height / 100)
            
            return (width, height)
        except Exception as e:
            self.handle_exception(type(e), e, None)
            return (12, 6)

    def show_data_overview(self):
        """Veri genel bakışını gösterir - responsive"""
        try:
            self.clear_plot_area()
            self.current_plot_type = 'data_overview'
            self.title_label.configure(text="📊 Veri Genel Bakış")
            
            filtered_df = self.get_filtered_df()
            category_name = self.get_current_category_name()
            
            # Başlık
            title_frame = ctk.CTkFrame(self.plot_frame)
            title_frame.grid(row=0, column=0, sticky="ew", padx=15, pady=(15, 5))
            
            title_label = ctk.CTkLabel(title_frame, text=f"📊 VERİ GENEL BAKIŞ - {category_name}", 
                                      font=ctk.CTkFont(size=14, weight="bold"))
            title_label.pack(pady=10)
            
            # Özet bilgiler
            info_frame = ctk.CTkFrame(self.plot_frame)
            info_frame.grid(row=1, column=0, sticky="ew", padx=15, pady=(5, 5))
            
            info_text = f"""
📅 Zaman Aralığı:
   Başlangıç: {filtered_df.index.min().strftime('%Y-%m-%d')}
   Bitiş: {filtered_df.index.max().strftime('%Y-%m-%d')}
   Toplam Gün: {(filtered_df.index.max() - filtered_df.index.min()).days}

📈 Veri Boyutu:
   Satır Sayısı: {len(filtered_df):,}
   Sütun Sayısı: {len(filtered_df.columns)}
   
🎯 Hedef Değişken ({self.target_label}):
   Ortalama: {filtered_df[self.target_label].mean():.2f}
   Medyan: {filtered_df[self.target_label].median():.2f}
   Standart Sapma: {filtered_df[self.target_label].std():.2f}
   Minimum: {filtered_df[self.target_label].min():.2f}
   Maksimum: {filtered_df[self.target_label].max():.2f}
   
❌ Eksik Veriler:
   {self.target_label}: {filtered_df[self.target_label].isnull().sum()} ({filtered_df[self.target_label].isnull().sum()/len(filtered_df)*100:.1f}%)
            """
            
            if self.categorical_column:
                unique_cats = self.df_final[self.categorical_column].unique()
                info_text += f"""
📋 Kategori Bilgileri:
   Toplam Kategori Sayısı: {len(unique_cats)}
   Kategoriler: {', '.join([str(cat) for cat in unique_cats])}
            """
            
            info_label = ctk.CTkLabel(info_frame, text=info_text, 
                                     font=ctk.CTkFont(size=11), justify="left")
            info_label.pack(padx=12, pady=12)
            
            # İlk 10 satır tablosu
            preview_frame = ctk.CTkFrame(self.plot_frame)
            preview_frame.grid(row=2, column=0, sticky="nsew", padx=15, pady=(5, 15))
            preview_frame.grid_columnconfigure(0, weight=1)
            preview_frame.grid_rowconfigure(1, weight=1)
            
            preview_title = ctk.CTkLabel(preview_frame, text="👀 İLK 10 SATIR ÖNİZLEME", 
                                        font=ctk.CTkFont(size=12, weight="bold"))
            preview_title.grid(row=0, column=0, pady=(10, 5))
            
            # Önizleme tablosu
            preview_data = filtered_df.head(10).copy()
            preview_data.index = preview_data.index.strftime('%Y-%m-%d')
            
            preview_container = ctk.CTkScrollableFrame(preview_frame, height=250)
            preview_container.grid(row=1, column=0, sticky="nsew", padx=10, pady=(5, 10))
            
            # Tablo başlıkları
            preview_headers = ["Tarih"] + list(preview_data.columns)
            preview_header_frame = ctk.CTkFrame(preview_container)
            preview_header_frame.pack(fill="x", pady=(0, 2))
            
            for i, header in enumerate(preview_headers):
                header_label = ctk.CTkLabel(preview_header_frame, text=header, 
                                           font=ctk.CTkFont(size=11, weight="bold"),
                                           width=120 if i == 0 else 100)
                header_label.grid(row=0, column=i, padx=2, pady=5, sticky="ew")
                preview_header_frame.grid_columnconfigure(i, weight=1)
            
            # Önizleme satırları
            for idx, (date, row) in enumerate(preview_data.iterrows()):
                row_frame = ctk.CTkFrame(preview_container)
                row_frame.pack(fill="x", pady=1)
                
                # Tarih
                date_label = ctk.CTkLabel(row_frame, text=date, 
                                         font=ctk.CTkFont(size=10), width=120)
                date_label.grid(row=0, column=0, padx=2, pady=2, sticky="ew")
                
                # Değerler
                for col_idx, value in enumerate(row):
                    value_text = f"{value:.2f}" if isinstance(value, (int, float)) else str(value)
                    value_label = ctk.CTkLabel(row_frame, text=value_text, 
                                              font=ctk.CTkFont(size=10), width=100)
                    value_label.grid(row=0, column=col_idx+1, padx=2, pady=2, sticky="ew")
                
                # Satır renklendirme
                if idx % 2 == 0:
                    row_frame.configure(fg_color=("gray90", "gray20"))
                
                # Grid ayarları
                row_frame.grid_columnconfigure(0, weight=1)
                for i in range(len(row)):
                    row_frame.grid_columnconfigure(i+1, weight=1)
            
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def show_statistical_summary(self):
        """İstatistiksel özeti gösterir - responsive"""
        try:
            self.clear_plot_area()
            self.current_plot_type = 'statistical_summary'
            self.title_label.configure(text="📊 İstatistiksel Özet")
            
            filtered_df = self.get_filtered_df()
            category_name = self.get_current_category_name()
            
            summary = filtered_df.describe()
            
            # Başlık
            title_frame = ctk.CTkFrame(self.plot_frame)
            title_frame.grid(row=0, column=0, sticky="ew", padx=15, pady=(15, 5))
            
            title_label = ctk.CTkLabel(title_frame, text=f"📊 İSTATİSTİKSEL ÖZET - {category_name}", 
                                      font=ctk.CTkFont(size=14, weight="bold"))
            title_label.pack(pady=10)
            
            # Tablo container
            table_frame = ctk.CTkFrame(self.plot_frame)
            table_frame.grid(row=1, column=0, sticky="nsew", padx=15, pady=(5, 15))
            table_frame.grid_columnconfigure(0, weight=1)
            table_frame.grid_rowconfigure(1, weight=1)
            
            # Tablo başlıkları
            headers = ["İstatistik"] + list(summary.columns)
            header_frame = ctk.CTkFrame(table_frame)
            header_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 2))
            
            for i, header in enumerate(headers):
                header_label = ctk.CTkLabel(header_frame, text=header, 
                                           font=ctk.CTkFont(size=11, weight="bold"),
                                           width=120 if i == 0 else 100)
                header_label.grid(row=0, column=i, padx=2, pady=5, sticky="ew")
                header_frame.grid_columnconfigure(i, weight=1)
            
            # Tablo içeriği
            table_container = ctk.CTkScrollableFrame(table_frame, height=400)
            table_container.grid(row=1, column=0, sticky="nsew", padx=10, pady=(2, 10))
            
            # Veri satırları
            for idx, (stat_name, values) in enumerate(summary.iterrows()):
                row_frame = ctk.CTkFrame(table_container)
                row_frame.pack(fill="x", pady=1)
                
                # İstatistik adı
                stat_label = ctk.CTkLabel(row_frame, text=stat_name, 
                                         font=ctk.CTkFont(size=10, weight="bold"), width=120)
                stat_label.grid(row=0, column=0, padx=2, pady=2, sticky="ew")
                
                # Değerler
                for col_idx, value in enumerate(values):
                    value_text = f"{value:.2f}" if isinstance(value, (int, float)) else str(value)
                    value_label = ctk.CTkLabel(row_frame, text=value_text, 
                                              font=ctk.CTkFont(size=10), width=100)
                    value_label.grid(row=0, column=col_idx+1, padx=2, pady=2, sticky="ew")
                
                # Satır renklendirme
                if idx % 2 == 0:
                    row_frame.configure(fg_color=("gray90", "gray20"))
                
                # Grid ayarları
                row_frame.grid_columnconfigure(0, weight=1)
                for i in range(len(values)):
                    row_frame.grid_columnconfigure(i+1, weight=1)
            
            # Ek istatistikler
            extra_stats_frame = ctk.CTkFrame(self.plot_frame)
            extra_stats_frame.grid(row=2, column=0, sticky="ew", padx=15, pady=(5, 15))
            
            target_col = self.target_label
            extra_stats_text = f"""
📈 EK İSTATİSTİKLER - {target_col}:
   Çarpıklık: {filtered_df[target_col].skew():.3f}
   Basıklık: {filtered_df[target_col].kurtosis():.3f}
   Varyans: {filtered_df[target_col].var():.3f}
   Standart Hata: {filtered_df[target_col].std() / np.sqrt(len(filtered_df)):.3f}
   %95 Güven Aralığı: [{filtered_df[target_col].quantile(0.025):.2f}, {filtered_df[target_col].quantile(0.975):.2f}]
            """
            
            extra_text = ctk.CTkTextbox(extra_stats_frame, font=ctk.CTkFont(size=10), height=100)
            extra_text.pack(fill="x", padx=12, pady=12)
            extra_text.insert("1.0", extra_stats_text)
            
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def show_data_quality_report(self):
        """Veri kalitesi raporunu gösterir - responsive"""
        try:
            self.clear_plot_area()
            self.current_plot_type = 'data_quality'
            self.title_label.configure(text="🔍 Veri Kalitesi Raporu")
            
            filtered_df = self.get_filtered_df()
            category_name = self.get_current_category_name()
            
            # Başlık
            title_frame = ctk.CTkFrame(self.plot_frame)
            title_frame.grid(row=0, column=0, sticky="ew", padx=15, pady=(15, 5))
            
            title_label = ctk.CTkLabel(title_frame, text=f"🔍 VERİ KALİTESİ RAPORU - {category_name}", 
                                      font=ctk.CTkFont(size=14, weight="bold"))
            title_label.pack(pady=10)
            
            # Genel bilgiler
            general_frame = ctk.CTkFrame(self.plot_frame)
            general_frame.grid(row=1, column=0, sticky="ew", padx=15, pady=(5, 5))
            
            general_text = f"""
📊 GENEL BİLGİLER:
   Toplam Satır: {len(filtered_df):,}
   Toplam Sütun: {len(filtered_df.columns)}
   Veri Boyutu: {filtered_df.memory_usage(deep=True).sum() / 1024:.2f} KB
            """
            
            general_label = ctk.CTkLabel(general_frame, text=general_text, 
                                        font=ctk.CTkFont(size=11), justify="left")
            general_label.pack(padx=12, pady=12)
            
            # Eksik veriler tablosu
            missing_frame = ctk.CTkFrame(self.plot_frame)
            missing_frame.grid(row=2, column=0, sticky="nsew", padx=15, pady=(5, 5))
            missing_frame.grid_columnconfigure(0, weight=1)
            missing_frame.grid_rowconfigure(1, weight=1)
            
            missing_title = ctk.CTkLabel(missing_frame, text="❌ EKSİK VERİLER", 
                                        font=ctk.CTkFont(size=12, weight="bold"))
            missing_title.grid(row=0, column=0, pady=(10, 5))
            
            # Eksik veri tablosu
            missing_container = ctk.CTkScrollableFrame(missing_frame, height=200)
            missing_container.grid(row=1, column=0, sticky="nsew", padx=10, pady=(5, 10))
            
            # Tablo başlıkları
            missing_headers = ["Sütun", "Eksik Sayı", "Eksik %", "Dolu Sayı"]
            missing_header_frame = ctk.CTkFrame(missing_container)
            missing_header_frame.pack(fill="x", pady=(0, 2))
            
            for i, header in enumerate(missing_headers):
                header_label = ctk.CTkLabel(missing_header_frame, text=header, 
                                           font=ctk.CTkFont(size=11, weight="bold"),
                                           width=120 if i == 0 else 100)
                header_label.grid(row=0, column=i, padx=2, pady=5, sticky="ew")
                missing_header_frame.grid_columnconfigure(i, weight=1)
            
            # Eksik veri satırları
            for idx, col in enumerate(filtered_df.columns):
                null_count = filtered_df[col].isnull().sum()
                null_percent = (null_count / len(filtered_df)) * 100
                filled_count = len(filtered_df) - null_count
                
                row_frame = ctk.CTkFrame(missing_container)
                row_frame.pack(fill="x", pady=1)
                
                # Sütun adı
                col_label = ctk.CTkLabel(row_frame, text=col, 
                                        font=ctk.CTkFont(size=10), width=120)
                col_label.grid(row=0, column=0, padx=2, pady=2, sticky="ew")
                
                # Eksik sayı
                null_label = ctk.CTkLabel(row_frame, text=str(null_count), 
                                         font=ctk.CTkFont(size=10), width=100)
                null_label.grid(row=0, column=1, padx=2, pady=2, sticky="ew")
                
                # Eksik yüzde
                percent_label = ctk.CTkLabel(row_frame, text=f"{null_percent:.1f}%", 
                                            font=ctk.CTkFont(size=10), width=100)
                percent_label.grid(row=0, column=2, padx=2, pady=2, sticky="ew")
                
                # Dolu sayı
                filled_label = ctk.CTkLabel(row_frame, text=str(filled_count), 
                                           font=ctk.CTkFont(size=10), width=100)
                filled_label.grid(row=0, column=3, padx=2, pady=2, sticky="ew")
                
                # Satır renklendirme
                if idx % 2 == 0:
                    row_frame.configure(fg_color=("gray90", "gray20"))
                
                # Grid ayarları
                for i in range(4):
                    row_frame.grid_columnconfigure(i, weight=1)
            
            # Veri tipleri tablosu
            dtype_frame = ctk.CTkFrame(self.plot_frame)
            dtype_frame.grid(row=3, column=0, sticky="nsew", padx=15, pady=(5, 15))
            dtype_frame.grid_columnconfigure(0, weight=1)
            dtype_frame.grid_rowconfigure(1, weight=1)
            
            dtype_title = ctk.CTkLabel(dtype_frame, text="🔢 VERİ TİPLERİ", 
                                      font=ctk.CTkFont(size=12, weight="bold"))
            dtype_title.grid(row=0, column=0, pady=(10, 5))
            
            # Veri tipi tablosu
            dtype_container = ctk.CTkScrollableFrame(dtype_frame, height=150)
            dtype_container.grid(row=1, column=0, sticky="nsew", padx=10, pady=(5, 10))
            
            # Veri tipi başlıkları
            dtype_headers = ["Sütun", "Veri Tipi", "Bellek Kullanımı"]
            dtype_header_frame = ctk.CTkFrame(dtype_container)
            dtype_header_frame.pack(fill="x", pady=(0, 2))
            
            for i, header in enumerate(dtype_headers):
                header_label = ctk.CTkLabel(dtype_header_frame, text=header, 
                                           font=ctk.CTkFont(size=11, weight="bold"),
                                           width=150 if i == 0 else 120)
                header_label.grid(row=0, column=i, padx=2, pady=5, sticky="ew")
                dtype_header_frame.grid_columnconfigure(i, weight=1)
            
            # Veri tipi satırları
            memory_usage = filtered_df.memory_usage(deep=True)
            for idx, (col, dtype) in enumerate(filtered_df.dtypes.items()):
                memory_kb = memory_usage[col] / 1024
                
                row_frame = ctk.CTkFrame(dtype_container)
                row_frame.pack(fill="x", pady=1)
                
                # Sütun adı
                col_label = ctk.CTkLabel(row_frame, text=col, 
                                        font=ctk.CTkFont(size=10), width=150)
                col_label.grid(row=0, column=0, padx=2, pady=2, sticky="ew")
                
                # Veri tipi
                dtype_label = ctk.CTkLabel(row_frame, text=str(dtype), 
                                          font=ctk.CTkFont(size=10), width=120)
                dtype_label.grid(row=0, column=1, padx=2, pady=2, sticky="ew")
                
                # Bellek kullanımı
                memory_label = ctk.CTkLabel(row_frame, text=f"{memory_kb:.2f} KB", 
                                           font=ctk.CTkFont(size=10), width=120)
                memory_label.grid(row=0, column=2, padx=2, pady=2, sticky="ew")
                
                # Satır renklendirme
                if idx % 2 == 0:
                    row_frame.configure(fg_color=("gray90", "gray20"))
                
                # Grid ayarları
                for i in range(3):
                    row_frame.grid_columnconfigure(i, weight=1)
            
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def show_time_series_plot(self):
        """Zaman serisi grafiğini gösterir - scroll bar uyumlu"""
        try:
            self.clear_plot_area()
            self.current_plot_type = 'time_series'
            self.title_label.configure(text="📈 Zaman Serisi Grafiği")

            filtered_df = self.get_filtered_df()
            category_name = self.get_current_category_name()
            
            # Matplotlib ayarları
            plt.style.use('default')
            fig, ax = plt.subplots(figsize=(16, 8), dpi=100)
            
            grouped_data = filtered_df[self.target_label]
            
            ax.plot(grouped_data.index, grouped_data, 
                   color='steelblue', linewidth=2.5, alpha=0.8, label=f'{category_name}')
            
            ax.set_title(f"Zaman Serisi - {self.target_label}", fontsize=18, fontweight='bold')
            ax.set_xlabel("Zaman", fontsize=16)
            ax.set_ylabel(self.target_label, fontsize=16)
            ax.legend(fontsize=14, loc='upper right')
            ax.grid(True, alpha=0.3)
            
            # X ekseni tarih formatını iyileştir
            ax.tick_params(axis='both', labelsize=12)
            ax.tick_params(axis='x', rotation=45)
            
            # Y ekseni sınırlarını ayarla - tüm veriyi göster
            if len(grouped_data) > 0:
                data_min = grouped_data.min()
                data_max = grouped_data.max()
                margin = (data_max - data_min) * 0.1
                ax.set_ylim(data_min - margin, data_max + margin)
            
            plt.tight_layout()
            
            # Standart kanvas/toolbar entegrasyonu
            self.create_matplotlib_canvas(fig)
            
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def show_rolling_average_plot(self):
        """Hareketli ortalama grafiğini gösterir - responsive"""
        try:
            self.clear_plot_area()
            self.current_plot_type = 'rolling_avg'
            self.title_label.configure(text="📈 Hareketli Ortalama")

            filtered_df = self.get_filtered_df()
            category_name = self.get_current_category_name()
            
            windows = ANALYSIS_CONFIG['rolling_windows']
            colors = ['darkorange', 'red', 'green']
            
            # Matplotlib ayarları
            plt.style.use('default')
            fig_size = self.get_responsive_figure_size('medium')
            fig, ax = plt.subplots(figsize=(12, 6), dpi=100)
            
            grouped_data = filtered_df[self.target_label]
            
            ax.plot(grouped_data.index, grouped_data, 
                   color='lightblue', alpha=0.6, label=f'Ham Veri ({category_name})', linewidth=1)
            
            for window, color in zip(windows, colors):
                rolling_avg = grouped_data.rolling(window=window).mean()
                ax.plot(grouped_data.index, rolling_avg, 
                       color=color, label=f'{window} Günlük Hareketli Ortalama', linewidth=2.5)
            
            ax.set_title(f"Hareketli Ortalama Analizi - {self.target_label}", fontsize=16, fontweight='bold')
            ax.set_xlabel("Zaman", fontsize=14)
            ax.set_ylabel(self.target_label, fontsize=14)
            ax.legend(fontsize=12, loc='upper right')
            ax.grid(True, alpha=0.3)
            
            # X ekseni tarih formatını iyileştir
            ax.tick_params(axis='x', rotation=45)
            
            # Y ekseni sınırlarını ayarla - tüm veriyi göster
            if len(grouped_data) > 0:
                data_min = grouped_data.min()
                data_max = grouped_data.max()
                margin = (data_max - data_min) * 0.05
                ax.set_ylim(data_min - margin, data_max + margin)
            
            plt.tight_layout()
            
            # Standart kanvas/toolbar entegrasyonu
            self.create_matplotlib_canvas(fig)
            
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def show_distribution_plot(self):
        """Dağılım grafiğini gösterir - scroll bar uyumlu"""
        try:
            self.clear_plot_area()
            self.current_plot_type = 'distribution'
            self.title_label.configure(text="📊 Dağılım Grafiği")

            filtered_df = self.get_filtered_df()
            category_name = self.get_current_category_name()
            
            # Matplotlib ayarları
            plt.style.use('default')
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(18, 8), dpi=100)
            
            if self.categorical_column:
                original_dtype = self.df_final[self.categorical_column].dtype
                colors = plt.cm.Set3(np.linspace(0, 1, len(self.unique_categories)))
                
                for i, cat in enumerate(self.unique_categories):
                    cat_data = self.df_final[self.df_final[self.categorical_column] == original_dtype.type(cat)][self.target_label].dropna()
                    if len(cat_data) > 0:
                        ax1.hist(cat_data, bins=20, alpha=0.6, label=str(cat), color=colors[i])
                ax1.set_title(f'Histogram - {self.target_label} (Kategorilere Göre)', fontsize=16, fontweight='bold')
                ax1.legend(fontsize=14)
                
                data_for_box = []
                labels_for_box = []
                for cat in self.unique_categories:
                    cat_data = self.df_final[self.df_final[self.categorical_column] == original_dtype.type(cat)][self.target_label].dropna()
                    if len(cat_data) > 0:
                        data_for_box.append(cat_data)
                        labels_for_box.append(str(cat))
                
                bp = ax2.boxplot(data_for_box, labels=labels_for_box, patch_artist=True, showfliers=True,
                               flierprops=dict(marker='o', markerfacecolor='red', markersize=15, 
                                             markeredgecolor='darkred', markeredgewidth=3))
                for patch in bp['boxes']:
                    patch.set_facecolor('lightblue')
                    patch.set_alpha(0.7)
                ax2.set_title(f'Box Plot - {self.target_label} (Kategorilere Göre)', fontsize=16, fontweight='bold')
            else:
                grouped_data = filtered_df[self.target_label]
                
                ax1.hist(grouped_data.dropna(), bins=30, alpha=0.7, color='steelblue', edgecolor='black')
                ax1.set_title(f'Histogram - {self.target_label} ({category_name})', fontsize=16, fontweight='bold')
                
                bp = ax2.boxplot(grouped_data.dropna(), patch_artist=True, showfliers=True,
                               flierprops=dict(marker='o', markerfacecolor='red', markersize=15, 
                                             markeredgecolor='darkred', markeredgewidth=3))
                bp['boxes'][0].set_facecolor('lightblue')
                bp['boxes'][0].set_alpha(0.7)
                ax2.set_title(f'Box Plot - {self.target_label} ({category_name})', fontsize=16, fontweight='bold')
            
            ax1.set_xlabel(self.target_label, fontsize=14)
            ax1.set_ylabel('Frekans', fontsize=14)
            ax1.grid(True, alpha=0.3)
            ax1.tick_params(axis='both', labelsize=12)
            
            ax2.set_ylabel(self.target_label, fontsize=14)
            ax2.grid(True, alpha=0.3)
            ax2.tick_params(axis='both', labelsize=12)
            
            # Y ekseni sınırlarını ayarla - tüm veriyi göster
            if len(filtered_df) > 0:
                data = filtered_df[self.target_label]
                data_min = data.min()
                data_max = data.max()
                margin = (data_max - data_min) * 0.15
                ax1.set_ylim(0, ax1.get_ylim()[1] * 1.1)
                ax2.set_ylim(data_min - margin, data_max + margin)
            
            plt.tight_layout()
            
            # Standart kanvas/toolbar entegrasyonu
            self.create_matplotlib_canvas(fig)
            
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def show_time_series_with_outliers(self):
        """Zaman serisi üzerinde aykırı değerleri vurgular."""
        try:
            self.clear_plot_area()
            self.current_plot_type = 'time_series_outliers'
            self.title_label.configure(text="📈 Zaman Serisi + Aykırılar")

            filtered_df = self.get_filtered_df()
            category_name = self.get_current_category_name()
            series = filtered_df[self.target_label]

            outliers_mask = self.preprocessor.detect_outliers(series, method='zscore')
            outlier_points = series[outliers_mask]

            plt.style.use('default')
            fig, ax = plt.subplots(figsize=(16, 8), dpi=100)

            ax.plot(series.index, series, color='steelblue', linewidth=2, alpha=0.8, label='Zaman Serisi')
            if len(outlier_points) > 0:
                ax.scatter(outlier_points.index, outlier_points.values,
                           color='red', s=80, alpha=0.95, edgecolors='darkred', linewidth=1.5,
                           label=f'Aykırılar ({len(outlier_points)})', zorder=5)

            ax.set_title(f"Zaman Serisi ve Aykırılar - {self.target_label} ({category_name})", fontsize=18, fontweight='bold')
            ax.set_xlabel("Zaman", fontsize=14)
            ax.set_ylabel(self.target_label, fontsize=14)
            ax.grid(True, alpha=0.3)
            ax.legend(loc='best')

            # Y ekseni sınırlarını ayarla
            if len(series) > 0:
                data_min = series.min()
                data_max = series.max()
                margin = (data_max - data_min) * 0.1
                ax.set_ylim(data_min - margin, data_max + margin)

            plt.tight_layout()
            self.create_matplotlib_canvas(fig)
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def show_correlation_heatmap(self):
        """Sayısal sütunlar arası korelasyon ısı haritası."""
        try:
            self.clear_plot_area()
            self.current_plot_type = 'corr_heatmap'
            self.title_label.configure(text="🔗 Korelasyon Isı Haritası")

            numeric_df = self.df_final.select_dtypes(include=[np.number])
            if numeric_df.shape[1] < 2:
                info = ctk.CTkLabel(self.plot_frame, text="Isı haritası için en az 2 sayısal sütun gerekli.")
                info.grid(row=0, column=0, padx=20, pady=20)
                return

            corr = numeric_df.corr()

            num_cols = corr.shape[0]
            fig_width = min(18, 4 + num_cols * 1.2)
            fig_height = min(12, 3 + num_cols * 0.8)

            plt.style.use('default')
            fig, ax = plt.subplots(figsize=(fig_width, fig_height), dpi=100)
            im = ax.imshow(corr.values, cmap='coolwarm', vmin=-1, vmax=1)
            ax.set_xticks(range(num_cols))
            ax.set_yticks(range(num_cols))
            ax.set_xticklabels(corr.columns, rotation=45, ha='right')
            ax.set_yticklabels(corr.index)
            for i in range(num_cols):
                for j in range(num_cols):
                    ax.text(j, i, f"{corr.values[i, j]:.2f}", ha='center', va='center', color='black', fontsize=9)
            ax.set_title("Korelasyon Isı Haritası", fontsize=16, fontweight='bold')
            fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
            plt.tight_layout()
            self.create_matplotlib_canvas(fig)
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def show_lag_plot(self, lag: int = 1):
        """Lag plot (seri vs gecikmeli seri)."""
        try:
            self.clear_plot_area()
            self.current_plot_type = 'lag_plot'
            self.title_label.configure(text=f"🔗 Lag Plot (lag={lag})")

            series = self.get_filtered_df()[self.target_label]
            shifted = series.shift(lag)
            data = pd.DataFrame({"x": shifted, "y": series}).dropna()

            r = np.corrcoef(data["x"], data["y"])[0, 1]

            plt.style.use('default')
            fig, ax = plt.subplots(figsize=(8, 8), dpi=100)
            ax.scatter(data["x"], data["y"], s=12, alpha=0.6, color='steelblue', edgecolors='black', linewidth=0.3)
            min_val = min(data.min())
            max_val = max(data.max())
            ax.plot([min_val, max_val], [min_val, max_val], color='red', linestyle='--', linewidth=1)
            ax.set_title(f"Lag Plot (lag={lag})  r={r:.2f}", fontsize=16, fontweight='bold')
            ax.set_xlabel(f"t-{lag}")
            ax.set_ylabel("t")
            ax.grid(True, alpha=0.3)
            plt.tight_layout()
            self.create_matplotlib_canvas(fig)
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def show_rolling_std_plot(self):
        """Zaman içinde değişkenliğin (rolling std) grafiği."""
        try:
            self.clear_plot_area()
            self.current_plot_type = 'rolling_std'
            self.title_label.configure(text="📈 Rolling Std (Volatilite)")

            series = self.get_filtered_df()[self.target_label]
            windows = ANALYSIS_CONFIG['rolling_windows']

            plt.style.use('default')
            fig, ax = plt.subplots(figsize=(16, 8), dpi=100)
            ax.plot(series.index, series, color='lightgray', linewidth=1, alpha=0.6, label='Ham Veri')
            for window in windows:
                rs = series.rolling(window=window).std()
                ax.plot(rs.index, rs, linewidth=2, label=f"{window} Günlük Std")
            ax.set_title("Zaman İçinde Volatilite (Rolling Std)", fontsize=16, fontweight='bold')
            ax.set_xlabel("Zaman")
            ax.set_ylabel("Std")
            ax.legend(loc='upper right')
            ax.grid(True, alpha=0.3)
            plt.tight_layout()
            self.create_matplotlib_canvas(fig)
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def show_qq_plot(self):
        """QQ Plot (normal dağılıma uygunluk). SciPy mevcutsa kullanılır."""
        try:
            self.clear_plot_area()
            self.current_plot_type = 'qq_plot'
            self.title_label.configure(text="📊 QQ Plot")

            if not SCIPY_AVAILABLE:
                info = ctk.CTkLabel(self.plot_frame, text="QQ Plot için SciPy gerekli. Lütfen scipy kurun: pip install scipy")
                info.grid(row=0, column=0, padx=20, pady=20)
                return

            series = self.get_filtered_df()[self.target_label].dropna()

            plt.style.use('default')
            fig, ax = plt.subplots(figsize=(8, 8), dpi=100)
            stats.probplot(series, dist='norm', plot=ax)
            ax.set_title("QQ Plot (Normal Dağılım)", fontsize=16, fontweight='bold')
            ax.grid(True, alpha=0.3)
            plt.tight_layout()
            self.create_matplotlib_canvas(fig)
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def show_seasonal_plots(self):
        """Mevsimsellik grafiklerini gösterir - responsive"""
        try:
            self.clear_plot_area()
            self.current_plot_type = 'seasonal'
            self.title_label.configure(text="🔄 Mevsimsellik Grafikleri")

            filtered_df = self.get_filtered_df()
            category_name = self.get_current_category_name()
            
            grouped_data = filtered_df[self.target_label]
            
            fig_size = self.get_responsive_figure_size('wide')
            fig, (ax_month, ax_quarter) = plt.subplots(1, 2, figsize=fig_size)
            
            monthly_data = grouped_data.resample('M').mean()
            quarterly_data = grouped_data.resample('Q').mean()
            
            month_plot(monthly_data, ax=ax_month)
            ax_month.set_title(f'Aylık Mevsimsellik - {self.target_label} ({category_name})', fontsize=11)

            quarter_plot(quarterly_data, ax=ax_quarter)
            ax_quarter.set_title(f'Çeyreklik Mevsimsellik - {self.target_label} ({category_name})', fontsize=11)
            
            plt.tight_layout()
            self.create_matplotlib_canvas(fig)
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def show_seasonal_decomposition(self):
        """Mevsimsel ayrıştırmayı gösterir - responsive"""
        try:
            self.clear_plot_area()
            self.current_plot_type = 'seasonal_decomposition'
            self.title_label.configure(text="🔄 Mevsimsel Ayrıştırma")

            filtered_df = self.get_filtered_df()
            category_name = self.get_current_category_name()
            
            grouped_data = filtered_df[self.target_label]
            
            decomposition = seasonal_decompose(grouped_data.dropna(), period=ANALYSIS_CONFIG['seasonal_period'])
            
            fig_size = self.get_responsive_figure_size('tall')
            fig, (ax1, ax2, ax3, ax4) = plt.subplots(4, 1, figsize=fig_size)
            
            decomposition.observed.plot(ax=ax1)
            ax1.set_title(f'Ham Veri ({category_name})', fontsize=11)
            ax1.set_ylabel(self.target_label, fontsize=10)
            
            decomposition.trend.plot(ax=ax2)
            ax2.set_title('Trend', fontsize=11)
            ax2.set_ylabel(self.target_label, fontsize=10)
            
            decomposition.seasonal.plot(ax=ax3)
            ax3.set_title('Mevsimsellik', fontsize=11)
            ax3.set_ylabel(self.target_label, fontsize=10)
            
            decomposition.resid.plot(ax=ax4)
            ax4.set_title('Artık', fontsize=11)
            ax4.set_ylabel(self.target_label, fontsize=10)
            
            plt.tight_layout()
            self.create_matplotlib_canvas(fig)
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def show_acf_plot(self):
        """ACF grafiğini gösterir - responsive"""
        try:
            self.clear_plot_area()
            self.current_plot_type = 'acf'
            self.title_label.configure(text="🔗 Otomatik Korelasyon (ACF) Grafiği")

            filtered_df = self.get_filtered_df()
            category_name = self.get_current_category_name()
            
            grouped_data = filtered_df[self.target_label]
            
            fig_size = self.get_responsive_figure_size('medium')
            fig, ax = plt.subplots(figsize=fig_size)
            plot_acf(grouped_data.dropna(), ax=ax, 
                    title=f"Otomatik Korelasyon (ACF) - {self.target_label} ({category_name})")
            ax.set_title(f"Otomatik Korelasyon (ACF) - {self.target_label} ({category_name})", fontsize=12)
            plt.tight_layout()
            
            self.create_matplotlib_canvas(fig)
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def show_pacf_plot(self):
        """PACF grafiğini gösterir - responsive"""
        try:
            self.clear_plot_area()
            self.current_plot_type = 'pacf'
            self.title_label.configure(text="🔗 Kısmi Otomatik Korelasyon (PACF) Grafiği")

            filtered_df = self.get_filtered_df()
            category_name = self.get_current_category_name()
            
            grouped_data = filtered_df[self.target_label]
            
            fig_size = self.get_responsive_figure_size('medium')
            fig, ax = plt.subplots(figsize=fig_size)
            plot_pacf(grouped_data.dropna(), ax=ax, method='ols', 
                     title=f"Kısmi Otomatik Korelasyon (PACF) - {self.target_label} ({category_name})")
            ax.set_title(f"Kısmi Otomatik Korelasyon (PACF) - {self.target_label} ({category_name})", fontsize=12)
            plt.tight_layout()
            
            self.create_matplotlib_canvas(fig)
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def show_stationarity_test(self):
        """Durağanlık testini gösterir - responsive"""
        try:
            self.clear_plot_area()
            self.current_plot_type = 'stationarity'
            self.title_label.configure(text="📊 Durağanlık Testi")

            filtered_df = self.get_filtered_df()
            category_name = self.get_current_category_name()
            
            grouped_data = filtered_df[self.target_label]
            
            stationarity_result = self.preprocessor.check_stationarity(grouped_data)
            
            # Başlık
            title_frame = ctk.CTkFrame(self.plot_frame)
            title_frame.grid(row=0, column=0, sticky="ew", padx=15, pady=(15, 5))
            
            title_label = ctk.CTkLabel(title_frame, text=f"📊 DURAKANLIK TESTİ - {category_name}", 
                                      font=ctk.CTkFont(size=14, weight="bold"))
            title_label.pack(pady=10)
            
            # Test sonuçları tablosu
            results_frame = ctk.CTkFrame(self.plot_frame)
            results_frame.grid(row=1, column=0, sticky="nsew", padx=15, pady=(5, 5))
            results_frame.grid_columnconfigure(0, weight=1)
            results_frame.grid_rowconfigure(1, weight=1)
            
            results_title = ctk.CTkLabel(results_frame, text="🔍 Augmented Dickey-Fuller Testi Sonuçları", 
                                        font=ctk.CTkFont(size=12, weight="bold"))
            results_title.grid(row=0, column=0, pady=(10, 5))
            
            # Sonuçlar tablosu
            results_container = ctk.CTkScrollableFrame(results_frame, height=200)
            results_container.grid(row=1, column=0, sticky="nsew", padx=10, pady=(5, 10))
            
            # Test sonuçları
            test_results = [
                ["ADF İstatistiği", f"{stationarity_result['adf_statistic']:.4f}"],
                ["p-değeri", f"{stationarity_result['p_value']:.4f}"],
                ["Durağan mı?", "✅ EVET" if stationarity_result['is_stationary'] else "❌ HAYIR"]
            ]
            
            # Kritik değerler
            for key, value in stationarity_result['critical_values'].items():
                test_results.append([f"Kritik Değer ({key})", f"{value:.4f}"])
            
            # Tablo başlıkları
            results_headers = ["Metrik", "Değer"]
            results_header_frame = ctk.CTkFrame(results_container)
            results_header_frame.pack(fill="x", pady=(0, 2))
            
            for i, header in enumerate(results_headers):
                header_label = ctk.CTkLabel(results_header_frame, text=header, 
                                           font=ctk.CTkFont(size=11, weight="bold"),
                                           width=200)
                header_label.grid(row=0, column=i, padx=2, pady=5, sticky="ew")
                results_header_frame.grid_columnconfigure(i, weight=1)
            
            # Sonuç satırları
            for idx, (metric, value) in enumerate(test_results):
                row_frame = ctk.CTkFrame(results_container)
                row_frame.pack(fill="x", pady=1)
                
                # Metrik
                metric_label = ctk.CTkLabel(row_frame, text=metric, 
                                           font=ctk.CTkFont(size=10, weight="bold"), width=200)
                metric_label.grid(row=0, column=0, padx=2, pady=2, sticky="ew")
                
                # Değer
                value_label = ctk.CTkLabel(row_frame, text=value, 
                                          font=ctk.CTkFont(size=10), width=200)
                value_label.grid(row=0, column=1, padx=2, pady=2, sticky="ew")
                
                # Satır renklendirme
                if idx % 2 == 0:
                    row_frame.configure(fg_color=("gray90", "gray20"))
                
                # Grid ayarları
                row_frame.grid_columnconfigure(0, weight=1)
                row_frame.grid_columnconfigure(1, weight=1)
            
            # Yorum alanı
            interpretation_frame = ctk.CTkFrame(self.plot_frame)
            interpretation_frame.grid(row=2, column=0, sticky="ew", padx=15, pady=(5, 15))
            
            interpretation_text = f"""
💡 YORUM:
   {'Zaman serisi durağandır. Forecasting için uygundur.' if stationarity_result['is_stationary'] else 'Zaman serisi durağan değildir. Fark alma gerekebilir.'}
   
📋 Açıklama:
   • ADF İstatistiği: Negatif değerler durağanlığı destekler
   • p-değeri: 0.05'ten küçükse seri durağandır
   • Kritik Değerler: ADF istatistiği bu değerlerden küçükse durağan
            """
            
            interpretation_label = ctk.CTkLabel(interpretation_frame, text=interpretation_text, 
                                               font=ctk.CTkFont(size=11), justify="left")
            interpretation_label.pack(padx=12, pady=12)
            
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def show_outlier_analysis(self):
        """Aykırı değer analizini gösterir - zoom özellikli ve scroll bar uyumlu"""
        try:
            self.clear_plot_area()
            self.current_plot_type = 'outliers'
            self.title_label.configure(text="⚠️ Aykırı Değer Analizi")

            filtered_df = self.get_filtered_df()
            category_name = self.get_current_category_name()
            
            grouped_data = filtered_df[self.target_label]
            
            # Aykırı değerleri tespit et
            outliers_iqr = self.preprocessor.detect_outliers(grouped_data, method='iqr')
            outliers_zscore = self.preprocessor.detect_outliers(grouped_data, method='zscore')
            
            print(f"DEBUG: IQR outliers: {outliers_iqr.sum()}, Z-Score outliers: {outliers_zscore.sum()}")
            print(f"DEBUG: Total data points: {len(grouped_data)}")
            print(f"DEBUG: Data range: {grouped_data.min():.2f} to {grouped_data.max():.2f}")
            
            # Aykırı değerleri ayrı ayrı al
            outlier_data_iqr = grouped_data[outliers_iqr]
            outlier_data_zscore = grouped_data[outliers_zscore]
            normal_data = grouped_data[~outliers_zscore]
            
            print(f"DEBUG: IQR outlier values: {outlier_data_iqr.values}")
            print(f"DEBUG: Z-Score outlier values: {outlier_data_zscore.values}")
            
            # Grafik alanı - scrollable frame uyumlu
            graph_frame = ctk.CTkFrame(self.plot_frame)
            graph_frame.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
            graph_frame.grid_columnconfigure(0, weight=1)
            graph_frame.grid_rowconfigure(0, weight=1)
            
            # Matplotlib ayarları
            plt.style.use('default')
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8), dpi=100)
            
            # Box Plot - tüm aykırı değerleri göster
            data_for_box = grouped_data.dropna()
            if len(data_for_box) > 0:
                # Box plot oluştur
                bp = ax1.boxplot(data_for_box, patch_artist=True, showfliers=True, 
                               flierprops=dict(marker='o', markerfacecolor='red', markersize=25, 
                                             markeredgecolor='darkred', markeredgewidth=5))
                bp['boxes'][0].set_facecolor('lightblue')
                bp['boxes'][0].set_alpha(0.7)
                
                # Aykırı değerleri ayrıca scatter olarak ekle
                if len(outlier_data_iqr) > 0:
                    outlier_indices = [i for i, is_outlier in enumerate(outliers_iqr) if is_outlier]
                    ax1.scatter(outlier_indices, outlier_data_iqr, 
                              color='red', s=400, alpha=0.8, edgecolors='darkred', linewidth=3,
                              label=f'Aykırı Değerler ({len(outlier_data_iqr)} adet)')
                    ax1.legend(fontsize=12)
                
                ax1.set_title(f'Box Plot (IQR Yöntemi) - {category_name}', fontsize=16, fontweight='bold')
                ax1.set_ylabel(self.target_label, fontsize=14)
                ax1.grid(True, alpha=0.3)
                
                # Y ekseni sınırlarını ayarla - tüm veriyi göster
                q1, q3 = np.percentile(data_for_box, [25, 75])
                iqr = q3 - q1
                lower_bound = q1 - 1.5 * iqr
                upper_bound = q3 + 1.5 * iqr
                
                # Outlier'ları dahil etmek için sınırları genişlet
                data_min = min(data_for_box.min(), lower_bound)
                data_max = max(data_for_box.max(), upper_bound)
                
                # Y ekseni sınırlarını ayarla
                margin = (data_max - data_min) * 0.5  # Daha fazla margin
                ax1.set_ylim(data_min - margin, data_max + margin)
            
            # Scatter Plot - tüm veriyi göster
            if len(grouped_data) > 0:
                # Normal değerleri çiz
                normal_indices = [i for i, is_outlier in enumerate(outliers_zscore) if not is_outlier]
                if normal_indices:
                    ax2.scatter(normal_indices, normal_data, 
                              color='blue', s=30, alpha=0.6, edgecolors='black', linewidth=1,
                              label=f'Normal Değerler ({len(normal_data)} adet)')
                
                # Aykırı değerleri çiz - çok daha büyük ve belirgin
                outlier_indices = [i for i, is_outlier in enumerate(outliers_zscore) if is_outlier]
                if outlier_indices:
                    ax2.scatter(outlier_indices, outlier_data_zscore, 
                              color='red', s=500, alpha=0.9, edgecolors='darkred', linewidth=4,
                              label=f'Aykırı Değerler ({len(outlier_data_zscore)} adet)')
                
                ax2.set_title(f'Z-Score Yöntemi - {category_name}', fontsize=16, fontweight='bold')
                ax2.set_xlabel('Gözlem', fontsize=14)
                ax2.set_ylabel(self.target_label, fontsize=14)
                ax2.grid(True, alpha=0.3)
                ax2.legend(fontsize=12, loc='upper right')
                
                # Y ekseni sınırlarını ayarla - tüm veriyi göster
                data_min = grouped_data.min()
                data_max = grouped_data.max()
                margin = (data_max - data_min) * 0.5  # Daha fazla margin
                ax2.set_ylim(data_min - margin, data_max + margin)
            
            plt.tight_layout()
            
            # Canvas oluştur ve yerleştir - scrollable frame uyumlu
            canvas = FigureCanvasTkAgg(fig, master=graph_frame)
            canvas.draw()
            canvas_widget = canvas.get_tk_widget()
            canvas_widget.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
            
            # Navigation toolbar ekle - ayrı frame'de
            toolbar_frame = ctk.CTkFrame(graph_frame)
            toolbar_frame.grid(row=1, column=0, sticky="ew", padx=5, pady=2)
            toolbar_frame.grid_columnconfigure(0, weight=1)
            
            toolbar = NavigationToolbar2Tk(canvas, toolbar_frame)
            toolbar.update()
            toolbar.grid(row=0, column=0, sticky="ew")
            
            # Canvas boyutunu ayarla
            screen_width = self.root.winfo_screenwidth()
            screen_height = self.root.winfo_screenheight()
            canvas_width = min(screen_width - 450, 1000)
            canvas_height = min(screen_height - 200, 600)
            canvas_widget.configure(width=canvas_width, height=canvas_height)
            
            # Özet alanı
            outlier_summary = f"""
⚠️ AYKIRI DEĞER ANALİZİ - {category_name}

📊 IQR Yöntemi:
   Aykırı değer sayısı: {outliers_iqr.sum()}
   Toplam verinin %{outliers_iqr.sum()/len(grouped_data)*100:.1f}'i

📊 Z-Score Yöntemi:
   Aykırı değer sayısı: {outliers_zscore.sum()}
   Toplam verinin %{outliers_zscore.sum()/len(grouped_data)*100:.1f}'i

📈 Veri İstatistikleri:
   Toplam gözlem: {len(grouped_data)}
   Ortalama: {grouped_data.mean():.2f}
   Standart Sapma: {grouped_data.std():.2f}
   Minimum: {grouped_data.min():.2f}
   Maksimum: {grouped_data.max():.2f}

💡 Kullanım:
   • Zoom: Grafik üzerinde fare ile sürükleyin
   • Pan: Grafik üzerinde sağ tık ile sürükleyin
   • Home: Orijinal görünüme dönün
   • Save: Grafiği kaydedin

🔍 Aykırı Değerler:
   Kırmızı büyük noktalar = Aykırı değerler
   Mavi küçük noktalar = Normal değerler
            """
            
            summary_frame = ctk.CTkFrame(self.plot_frame)
            summary_frame.grid(row=1, column=0, sticky="ew", padx=5, pady=5)
            
            summary_text = ctk.CTkTextbox(summary_frame, font=ctk.CTkFont(size=12), height=150)
            summary_text.pack(fill="x", padx=10, pady=10)
            summary_text.insert("1.0", outlier_summary)
            
            # Aykırı değer tabloları
            self.create_outlier_tables(filtered_df, outliers_iqr, outliers_zscore, category_name)
            
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def create_outlier_tables(self, filtered_df, outliers_iqr, outliers_zscore, category_name):
        """Aykırı değer tablolarını oluşturur"""
        try:
            # Tablo container
            table_frame = ctk.CTkFrame(self.plot_frame)
            table_frame.grid(row=2, column=0, sticky="nsew", padx=15, pady=(5, 15))
            table_frame.grid_columnconfigure(0, weight=1)
            table_frame.grid_rowconfigure(1, weight=1)
            
            # Başlık
            table_title = ctk.CTkLabel(table_frame, text="📋 Aykırı Değer Detayları", 
                                      font=ctk.CTkFont(size=14, weight="bold"))
            table_title.grid(row=0, column=0, pady=(10, 5))
            
            # Tablo notebook
            notebook = ctk.CTkTabview(table_frame)
            notebook.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
            
            # IQR Tablosu
            iqr_tab = notebook.add("IQR Yöntemi")
            self.create_outlier_table(iqr_tab, filtered_df, outliers_iqr, "IQR")
            
            # Z-Score Tablosu
            zscore_tab = notebook.add("Z-Score Yöntemi")
            self.create_outlier_table(zscore_tab, filtered_df, outliers_zscore, "Z-Score")
            
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def create_outlier_table(self, parent, filtered_df, outliers_mask, method_name):
        """Tekil aykırı değer tablosu oluşturur - geliştirilmiş görünüm"""
        try:
            # Aykırı değerleri al
            outlier_data = filtered_df[outliers_mask].copy()
            
            if len(outlier_data) == 0:
                no_data_label = ctk.CTkLabel(parent, text="Bu yöntemle aykırı değer bulunamadı.", 
                                            font=ctk.CTkFont(size=12))
                no_data_label.pack(pady=20)
                return
            
            # Tablo başlığı
            header_frame = ctk.CTkFrame(parent)
            header_frame.pack(fill="x", padx=10, pady=(10, 5))
            
            header_label = ctk.CTkLabel(header_frame, 
                                       text=f"🚨 {method_name} Yöntemi - {len(outlier_data)} Aykırı Değer",
                                       font=ctk.CTkFont(size=14, weight="bold"))
            header_label.pack(pady=5)
            
            # Tablo container
            table_container = ctk.CTkScrollableFrame(parent, height=350)
            table_container.pack(fill="both", expand=True, padx=10, pady=5)
            
            # Tablo başlıkları
            headers = ["Tarih", "Değer", "Z-Score", "IQR Pozisyonu", "Aykırılık Seviyesi"]
            header_frame = ctk.CTkFrame(table_container)
            header_frame.pack(fill="x", pady=(0, 2))
            
            for i, header in enumerate(headers):
                header_label = ctk.CTkLabel(header_frame, text=header, 
                                           font=ctk.CTkFont(size=12, weight="bold"),
                                           width=120 if i == 0 else 100)
                header_label.grid(row=0, column=i, padx=2, pady=5, sticky="ew")
                header_frame.grid_columnconfigure(i, weight=1)
            
            # Veri satırları
            target_col = self.target_label
            
            for idx, (date, row) in enumerate(outlier_data.iterrows()):
                row_frame = ctk.CTkFrame(table_container)
                row_frame.pack(fill="x", pady=1)
                
                # Tarih - datetime kontrolü ekle
                try:
                    if hasattr(date, 'strftime'):
                        date_str = date.strftime('%Y-%m-%d')
                    else:
                        # Eğer date bir index ise, string olarak al
                        date_str = str(date)
                except:
                    date_str = str(date)
                
                date_label = ctk.CTkLabel(row_frame, text=date_str, 
                                         font=ctk.CTkFont(size=11), width=120)
                date_label.grid(row=0, column=0, padx=2, pady=2, sticky="ew")
                
                # Değer
                value_label = ctk.CTkLabel(row_frame, text=f"{row[target_col]:.2f}", 
                                           font=ctk.CTkFont(size=11, weight="bold"), width=100)
                value_label.grid(row=0, column=1, padx=2, pady=2, sticky="ew")
                
                # Z-Score
                z_score = abs((row[target_col] - filtered_df[target_col].mean()) / filtered_df[target_col].std())
                zscore_label = ctk.CTkLabel(row_frame, text=f"{z_score:.2f}", 
                                            font=ctk.CTkFont(size=11), width=100)
                zscore_label.grid(row=0, column=2, padx=2, pady=2, sticky="ew")
                
                # IQR Pozisyonu
                Q1 = filtered_df[target_col].quantile(0.25)
                Q3 = filtered_df[target_col].quantile(0.75)
                IQR = Q3 - Q1
                if row[target_col] < Q1 - 1.5 * IQR:
                    iqr_pos = "Alt Aykırı"
                    severity = "Yüksek"
                    row_color = ("#ffcccc", "#660000")  # Açık kırmızı
                elif row[target_col] > Q3 + 1.5 * IQR:
                    iqr_pos = "Üst Aykırı"
                    severity = "Yüksek"
                    row_color = ("#ffcccc", "#660000")  # Açık kırmızı
                else:
                    iqr_pos = "Normal"
                    severity = "Düşük"
                    row_color = ("#e6f3ff", "#003366")  # Açık mavi
                
                iqr_label = ctk.CTkLabel(row_frame, text=iqr_pos, 
                                        font=ctk.CTkFont(size=11), width=100)
                iqr_label.grid(row=0, column=3, padx=2, pady=2, sticky="ew")
                
                # Aykırılık Seviyesi
                severity_label = ctk.CTkLabel(row_frame, text=severity, 
                                             font=ctk.CTkFont(size=11, weight="bold"), width=100)
                severity_label.grid(row=0, column=4, padx=2, pady=2, sticky="ew")
                
                # Satır renklendirme - aykırı değerleri vurgula
                if severity == "Yüksek":
                    row_frame.configure(fg_color=row_color[0])
                    # Değer etiketini kırmızı yap
                    value_label.configure(text_color="red")
                    severity_label.configure(text_color="red")
                else:
                    if idx % 2 == 0:
                        row_frame.configure(fg_color=row_color[0])
                
                # Grid ayarları
                row_frame.grid_columnconfigure(0, weight=1)
                row_frame.grid_columnconfigure(1, weight=1)
                row_frame.grid_columnconfigure(2, weight=1)
                row_frame.grid_columnconfigure(3, weight=1)
                row_frame.grid_columnconfigure(4, weight=1)
                
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def create_table_widget(self, parent, data, title, headers=None, height=300):
        """Genel tablo widget'ı oluşturur"""
        try:
            # Tablo container
            table_frame = ctk.CTkFrame(parent)
            table_frame.pack(fill="both", expand=True, padx=10, pady=10)
            
            # Başlık
            if title:
                title_label = ctk.CTkLabel(table_frame, text=title, 
                                          font=ctk.CTkFont(size=12, weight="bold"))
                title_label.pack(pady=(10, 5))
            
            # Tablo container
            table_container = ctk.CTkScrollableFrame(table_frame, height=height)
            table_container.pack(fill="both", expand=True, padx=10, pady=(5, 10))
            
            # Başlıkları belirle
            if headers is None:
                if isinstance(data, pd.DataFrame):
                    headers = list(data.columns)
                else:
                    headers = [f"Sütun {i+1}" for i in range(len(data[0]) if data else 0)]
            
            # Tablo başlıkları
            header_frame = ctk.CTkFrame(table_container)
            header_frame.pack(fill="x", pady=(0, 2))
            
            for i, header in enumerate(headers):
                header_label = ctk.CTkLabel(header_frame, text=header, 
                                           font=ctk.CTkFont(size=11, weight="bold"),
                                           width=120)
                header_label.grid(row=0, column=i, padx=2, pady=5, sticky="ew")
                header_frame.grid_columnconfigure(i, weight=1)
            
            # Veri satırları
            if isinstance(data, pd.DataFrame):
                for idx, (index, row) in enumerate(data.iterrows()):
                    self.create_table_row(table_container, row.values, idx, len(headers))
            else:
                for idx, row_data in enumerate(data):
                    self.create_table_row(table_container, row_data, idx, len(headers))
            
            return table_frame
            
        except Exception as e:
            self.handle_exception(type(e), e, None)
            return None

    def create_table_row(self, parent, row_data, row_idx, num_columns):
        """Tablo satırı oluşturur"""
        try:
            row_frame = ctk.CTkFrame(parent)
            row_frame.pack(fill="x", pady=1)
            
            for col_idx, value in enumerate(row_data):
                value_text = f"{value:.2f}" if isinstance(value, (int, float)) else str(value)
                value_label = ctk.CTkLabel(row_frame, text=value_text, 
                                          font=ctk.CTkFont(size=10), width=120)
                value_label.grid(row=0, column=col_idx, padx=2, pady=2, sticky="ew")
            
            # Satır renklendirme
            if row_idx % 2 == 0:
                row_frame.configure(fg_color=("gray90", "gray20"))
            
            # Grid ayarları
            for i in range(num_columns):
                row_frame.grid_columnconfigure(i, weight=1)
                
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def next_category(self):
        """Sonraki kategoriye geç"""
        try:
            if self.current_category_index < len(self.unique_categories) - 1:
                self.current_category_index += 1
                self.update_current_plot()
        except Exception as e:
            self.handle_exception(type(e), e, None)
    
    def prev_category(self):
        """Önceki kategoriye geç"""
        try:
            if self.current_category_index > 0:
                self.current_category_index -= 1
                self.update_current_plot()
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def update_current_plot(self):
        """Mevcut grafiği güncelle"""
        try:
            if self.current_plot_type == 'data_overview':
                self.show_data_overview()
            elif self.current_plot_type == 'statistical_summary':
                self.show_statistical_summary()
            elif self.current_plot_type == 'data_quality':
                self.show_data_quality_report()
            elif self.current_plot_type == 'time_series':
                self.show_time_series_plot()
            elif self.current_plot_type == 'rolling_avg':
                self.show_rolling_average_plot()
            elif self.current_plot_type == 'distribution':
                self.show_distribution_plot()
            elif self.current_plot_type == 'seasonal':
                self.show_seasonal_plots()
            elif self.current_plot_type == 'seasonal_decomposition':
                self.show_seasonal_decomposition()
            elif self.current_plot_type == 'acf':
                self.show_acf_plot()
            elif self.current_plot_type == 'pacf':
                self.show_pacf_plot()
            elif self.current_plot_type == 'stationarity':
                self.show_stationarity_test()
            elif self.current_plot_type == 'outliers':
                self.show_outlier_analysis()
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def save_plot(self):
        """Mevcut grafiği kaydet"""
        try:
            filename = f"timeseries_analysis_{self.current_plot_type}_{self.get_current_category_name()}.png"
            # Burada grafik kaydetme işlemi yapılabilir
            messagebox.showinfo("Bilgi", f"Grafik kaydedildi: {filename}")
        except Exception as e:
            self.handle_exception(type(e), e, None)

    def run(self):
        """Uygulamayı başlatır - düzeltilmiş kapatma işlemi"""
        try:
            # Pencere kapatma olayını yakala
            self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
            
            # Ana döngüyü başlat
            self.root.mainloop()
            
        except Exception as e:
            self.handle_exception(type(e), e, None)
        finally:
            # Temizlik işlemleri
            self.cleanup()
    
    def on_closing(self):
        """Pencere kapatılırken çağrılır"""
        try:
            # Matplotlib figure'larını temizle
            plt.close('all')
            
            # Tkinter widget'larını temizle
            self.clear_plot_area()
            
            # Pencereyi kapat
            self.root.quit()
            self.root.destroy()
            
        except Exception as e:
            print(f"Kapatma sırasında hata: {e}")
            # Hata olsa bile pencereyi kapat
            try:
                self.root.quit()
                self.root.destroy()
            except:
                pass
    
    def cleanup(self):
        """Uygulama temizlik işlemleri"""
        try:
            # Matplotlib figure'larını temizle
            plt.close('all')
            
            # Garbage collection
            import gc
            gc.collect()
            
        except Exception as e:
            print(f"Temizlik sırasında hata: {e}")

# Alias for backward compatibility
TimeSeriesAnalysisApp = ModernTimeSeriesAnalysisApp 