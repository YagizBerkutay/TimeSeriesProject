import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
from tkinter import ttk
from statsmodels.graphics.tsaplots import month_plot, quarter_plot, plot_acf, plot_pacf
from statsmodels.tsa.seasonal import seasonal_decompose
from statsmodels.tsa.stattools import adfuller
import seaborn as sns
from scipy import stats
from sklearn.preprocessing import StandardScaler, MinMaxScaler, RobustScaler
from sklearn.decomposition import PCA
from sklearn.feature_selection import SelectKBest, f_regression
import warnings
warnings.filterwarnings('ignore')

# Modern renk paleti
COLORS = {
    'primary': '#1e3a8a',
    'secondary': '#3b82f6',
    'accent': '#60a5fa',
    'dark': '#111827',
    'light': '#f8fafc',
    'white': '#ffffff',
    'success': '#10b981',
    'warning': '#f59e0b',
    'error': '#ef4444'
}

plt.style.use('seaborn-v0_8-whitegrid')
plt.rcParams['figure.facecolor'] = COLORS['white']
plt.rcParams['axes.facecolor'] = COLORS['light']

class DataPreprocessor:
    def __init__(self):
        self.preprocessing_steps = []
        self.scalers = {}
        self.feature_importance = {}
        
    def detect_outliers(self, data, method='iqr'):
        """Aykırı değerleri tespit eder"""
        if method == 'iqr':
            Q1 = data.quantile(0.25)
            Q3 = data.quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            outliers = (data < lower_bound) | (data > upper_bound)
        elif method == 'zscore':
            z_scores = np.abs(stats.zscore(data.dropna()))
            outliers = z_scores > 3
        return outliers
    
    def handle_outliers(self, data, method='remove'):
        """Aykırı değerleri işler"""
        outliers = self.detect_outliers(data)
        if method == 'remove':
            return data[~outliers]
        elif method == 'cap':
            Q1 = data.quantile(0.25)
            Q3 = data.quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            data_capped = data.copy()
            data_capped[data_capped < lower_bound] = lower_bound
            data_capped[data_capped > upper_bound] = upper_bound
            return data_capped
        return data
    
    def check_stationarity(self, data):
        """Zaman serisinin durağanlığını kontrol eder"""
        result = adfuller(data.dropna())
        return {
            'adf_statistic': result[0],
            'p_value': result[1],
            'critical_values': result[4],
            'is_stationary': result[1] < 0.05
        }
    
    def scale_features(self, df, method='standard', columns=None):
        """Özellikleri ölçeklendirir"""
        if columns is None:
            columns = df.select_dtypes(include=[np.number]).columns
        
        df_scaled = df.copy()
        
        if method == 'standard':
            scaler = StandardScaler()
        elif method == 'minmax':
            scaler = MinMaxScaler()
        elif method == 'robust':
            scaler = RobustScaler()
        else:
            raise ValueError("Geçersiz ölçeklendirme yöntemi")
        
        df_scaled[columns] = scaler.fit_transform(df[columns])
        self.scalers[method] = scaler
        self.preprocessing_steps.append(f"Feature scaling: {method}")
        
        return df_scaled
    
    def create_lag_features(self, df, target_column, lags=[1, 7, 30]):
        """Gecikme özellikleri oluşturur"""
        df_lagged = df.copy()
        
        for lag in lags:
            df_lagged[f'{target_column}_lag_{lag}'] = df[target_column].shift(lag)
        
        self.preprocessing_steps.append(f"Lag features created: {lags}")
        return df_lagged
    
    def create_rolling_features(self, df, target_column, windows=[7, 14, 30]):
        """Hareketli ortalama özellikleri oluşturur"""
        df_rolling = df.copy()
        
        for window in windows:
            df_rolling[f'{target_column}_rolling_mean_{window}'] = df[target_column].rolling(window=window).mean()
            df_rolling[f'{target_column}_rolling_std_{window}'] = df[target_column].rolling(window=window).std()
            df_rolling[f'{target_column}_rolling_min_{window}'] = df[target_column].rolling(window=window).min()
            df_rolling[f'{target_column}_rolling_max_{window}'] = df[target_column].rolling(window=window).max()
        
        self.preprocessing_steps.append(f"Rolling features created: {windows}")
        return df_rolling
    
    def create_seasonal_features(self, df):
        """Mevsimsel özellikler oluşturur"""
        df_seasonal = df.copy()
        
        if isinstance(df.index, pd.DatetimeIndex):
            df_seasonal['year'] = df.index.year
            df_seasonal['month'] = df.index.month
            df_seasonal['day'] = df.index.day
            df_seasonal['day_of_week'] = df.index.dayofweek
            df_seasonal['quarter'] = df.index.quarter
            df_seasonal['is_weekend'] = df.index.dayofweek.isin([5, 6]).astype(int)
        
        self.preprocessing_steps.append("Seasonal features created")
        return df_seasonal
    
    def remove_duplicates(self, df):
        """Tekrarlanan satırları kaldırır"""
        initial_rows = len(df)
        df_cleaned = df.drop_duplicates()
        removed_rows = initial_rows - len(df_cleaned)
        
        if removed_rows > 0:
            self.preprocessing_steps.append(f"Removed {removed_rows} duplicate rows")
        
        return df_cleaned
    
    def handle_infinite_values(self, df, method='replace'):
        """Sonsuz değerleri işler"""
        df_cleaned = df.copy()
        numeric_cols = df_cleaned.select_dtypes(include=[np.number]).columns
        
        if method == 'replace':
            df_cleaned[numeric_cols] = df_cleaned[numeric_cols].replace([np.inf, -np.inf], np.nan)
        elif method == 'remove':
            df_cleaned = df_cleaned.replace([np.inf, -np.inf], np.nan)
            df_cleaned = df_cleaned.dropna()
        
        self.preprocessing_steps.append(f"Infinite values handled: {method}")
        return df_cleaned
    
    def normalize_data(self, df, method='zscore'):
        """Veriyi normalize eder"""
        df_normalized = df.copy()
        numeric_cols = df_normalized.select_dtypes(include=[np.number]).columns
        
        if method == 'zscore':
            df_normalized[numeric_cols] = (df_normalized[numeric_cols] - df_normalized[numeric_cols].mean()) / df_normalized[numeric_cols].std()
        elif method == 'minmax':
            df_normalized[numeric_cols] = (df_normalized[numeric_cols] - df_normalized[numeric_cols].min()) / (df_normalized[numeric_cols].max() - df_normalized[numeric_cols].min())
        
        self.preprocessing_steps.append(f"Data normalized: {method}")
        return df_normalized
    
    def feature_selection(self, df, target_column, k=10):
        """Özellik seçimi yapar"""
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        feature_cols = [col for col in numeric_cols if col != target_column]
        
        if len(feature_cols) > k:
            selector = SelectKBest(score_func=f_regression, k=k)
            X = df[feature_cols].fillna(0)
            y = df[target_column].fillna(0)
            
            selector.fit(X, y)
            selected_features = X.columns[selector.get_support()].tolist()
            
            self.feature_importance = dict(zip(feature_cols, selector.scores_))
            self.preprocessing_steps.append(f"Feature selection: {k} features selected")
            
            return df[selected_features + [target_column]]
        
        return df
    
    def detect_and_handle_skewness(self, df, threshold=1.0):
        """Çarpıklık tespit eder ve düzeltir"""
        df_skewed = df.copy()
        numeric_cols = df_skewed.select_dtypes(include=[np.number]).columns
        
        for col in numeric_cols:
            skewness = df_skewed[col].skew()
            if abs(skewness) > threshold:
                if skewness > 0:
                    df_skewed[col] = np.log1p(df_skewed[col] - df_skewed[col].min() + 1)
                else:
                    df_skewed[col] = np.sqrt(df_skewed[col] - df_skewed[col].min())
        
        self.preprocessing_steps.append(f"Skewness correction applied (threshold: {threshold})")
        return df_skewed
    
    def create_interaction_features(self, df, target_column):
        """Etkileşim özellikleri oluşturur"""
        df_interaction = df.copy()
        numeric_cols = df_interaction.select_dtypes(include=[np.number]).columns
        feature_cols = [col for col in numeric_cols if col != target_column]
        
        if len(feature_cols) >= 2:
            for i in range(len(feature_cols)):
                for j in range(i+1, len(feature_cols)):
                    col1, col2 = feature_cols[i], feature_cols[j]
                    df_interaction[f'{col1}_x_{col2}'] = df_interaction[col1] * df_interaction[col2]
        
        self.preprocessing_steps.append("Interaction features created")
        return df_interaction
    
    def get_preprocessing_summary(self):
        """Ön işleme adımlarının özetini döndürür"""
        return {
            'steps': self.preprocessing_steps,
            'scalers': list(self.scalers.keys()),
            'feature_importance': self.feature_importance
        }
    
    def reset_preprocessing(self):
        """Ön işleme durumunu sıfırlar"""
        self.preprocessing_steps = []
        self.scalers = {}
        self.feature_importance = {}

def get_frequency_choice_gui(root):
    freq_options = {
        'D': 'Günlük',
        'W': 'Haftalık',
        'M': 'Aylık',
        'Q': 'Çeyreklik',
        'Y': 'Yıllık',
        'H': 'Saatlik',
        'T': 'Dakikalık',
        'S': 'Saniyelik'
    }
    
    dialog = tk.Toplevel(root)
    dialog.title("⏰ Frekans Seçimi")
    dialog.geometry("450x400")
    dialog.transient(root)
    dialog.grab_set()
    dialog.configure(bg=COLORS['light'])
    
    dialog.update_idletasks()
    x = (dialog.winfo_screenwidth() // 2) - (450 // 2)
    y = (dialog.winfo_screenheight() // 2) - (400 // 2)
    dialog.geometry(f"450x400+{x}+{y}")
    
    title_frame = tk.Frame(dialog, bg=COLORS['primary'], height=60)
    title_frame.pack(fill=tk.X)
    title_frame.pack_propagate(False)
    
    title_label = tk.Label(title_frame, text="⏰ Zaman Frekansı Seçimi", 
                            font=("Helvetica", 16, "bold"), 
                            fg=COLORS['white'], bg=COLORS['primary'])
    title_label.pack(expand=True)
    
    content_frame = tk.Frame(dialog, bg=COLORS['white'])
    content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
    
    desc_label = tk.Label(content_frame, text="Verinizin zaman frekansını seçin:", 
                            font=("Helvetica", 12, "bold"), 
                            fg=COLORS['dark'], bg=COLORS['white'])
    desc_label.pack(pady=(0, 20))
    
    radio_frame = tk.Frame(content_frame, bg=COLORS['white'])
    radio_frame.pack(fill=tk.BOTH, expand=True)
    
    selected_freq = tk.StringVar(value='D')
    
    for i, (key, value) in enumerate(freq_options.items()):
        radio_frame_row = tk.Frame(radio_frame, bg=COLORS['white'])
        radio_frame_row.pack(fill=tk.X, pady=2)
        
        radio_btn = tk.Radiobutton(radio_frame_row, text=f"{key} - {value}", 
                                    variable=selected_freq, value=key,
                                    font=("Helvetica", 11),
                                    fg=COLORS['dark'], bg=COLORS['white'],
                                    selectcolor=COLORS['accent'],
                                    activebackground=COLORS['white'],
                                    activeforeground=COLORS['primary'])
        radio_btn.pack(anchor=tk.W, padx=10)
        
        radio_btn.bind("<Enter>", lambda e, rb=radio_btn: rb.configure(fg=COLORS['primary']))
        radio_btn.bind("<Leave>", lambda e, rb=radio_btn: rb.configure(fg=COLORS['dark']))
    
    button_frame = tk.Frame(content_frame, bg=COLORS['white'])
    button_frame.pack(fill=tk.X, pady=(20, 0))
    
    def confirm():
        dialog.destroy()
    
    def on_enter(event):
        confirm()
    
    dialog.bind('<Return>', on_enter)
    dialog.bind('<Escape>', lambda e: dialog.destroy())
    
    confirm_button = tk.Button(button_frame, text="✅ Onayla", command=confirm,
                                font=("Helvetica", 12, "bold"),
                                bg=COLORS['success'], fg=COLORS['white'],
                                relief=tk.FLAT, padx=30, pady=10,
                                cursor="hand2")
    confirm_button.pack()
    
    dialog.focus_set()
    
    dialog.wait_window()
    return selected_freq.get()

def prepareData_gui(file_path, timestampLabel):
    try:
        if file_path.endswith('.csv'):
            df = pd.read_csv(file_path, index_col=timestampLabel, parse_dates=True)
        elif file_path.endswith('.xlsx'):
            df = pd.read_excel(file_path, index_col=timestampLabel, parse_dates=True)
        else:
            messagebox.showerror("Hata", "Desteklenmeyen dosya formatı. Lütfen CSV veya Excel dosyası seçin.")
            return None
            
        if not isinstance(df.index, pd.DatetimeIndex):
            df.index = pd.to_datetime(df.index, errors='coerce')
            
        null_counts = df.isnull().sum()
        if null_counts.sum() > 0:
            messagebox.showinfo("Bilgi", f"Verinizde {null_counts.sum()} eksik değer bulundu.\nBu değerler otomatik olarak işlenecek.")
            
        return df
    except FileNotFoundError:
        messagebox.showerror("Hata", f"Belirtilen dosya yolu bulunamadı: {file_path}")
        return None
    except Exception as e:
        messagebox.showerror("Hata", f"Veri okuma sırasında bir hata oluştu: {e}")
        return None

def handleMissingData_gui(df, method='ffill_bfill', limit=None):
    df_cleaned = df.copy()
    numeric_cols = df_cleaned.select_dtypes(include=np.number).columns
    initial_null_count = df_cleaned.loc[:, numeric_cols].isnull().sum().sum()
    
    if method == 'ffill_bfill':
        df_cleaned.loc[:, numeric_cols] = df_cleaned.loc[:, numeric_cols].ffill().bfill()
    elif method == 'interpolate':
        df_cleaned.loc[:, numeric_cols] = df_cleaned.loc[:, numeric_cols].interpolate(method='linear')
    elif method == 'mean':
        for col in numeric_cols:
            df_cleaned[col].fillna(df_cleaned[col].mean(), inplace=True)
    else:
        messagebox.showwarning("Uyarı", f"'{method}' geçersiz bir doldurma yöntemi. Veri olduğu gibi döndürülüyor.")
        return df_cleaned
        
    final_null_count = df_cleaned.loc[:, numeric_cols].isnull().sum().sum()
    print(f"\nEksik veriler işleniyor... (Başlangıç: {initial_null_count}, Sonuç: {final_null_count})")
    return df_cleaned

class TimeSeriesPlotApp:
    def __init__(self, root, df_final, targetLabel, categorical_column):
        self.root = root
        self.root.title("📊 Zaman Serisi Analiz ve Görselleştirme")
        self.root.geometry("1700x1000")
        
        self.root.configure(bg=COLORS['light'])
        
        self.df_final = df_final
        self.targetLabel = targetLabel
        self.categorical_column = categorical_column
        self.preprocessor = DataPreprocessor()
        
        if self.categorical_column:
            unique_numeric_values = sorted(self.df_final[self.categorical_column].unique().tolist())
            self.unique_categories = [str(c) for c in unique_numeric_values]
        else:
            self.unique_categories = ['Tüm Veri']
            
        self.current_category_index = 0
        self.current_plot_type = None 
        
        self.create_widgets()

        self.root.bind("<Right>", lambda event: self.next_category())
        self.root.bind("<Left>", lambda event: self.prev_category())

        self.show_data_overview()

    def create_widgets(self):
        main_container = tk.Frame(self.root, bg=COLORS['light'])
        main_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        title_frame = tk.Frame(main_container, bg=COLORS['primary'], height=60)
        title_frame.pack(fill=tk.X, pady=(0, 15))
        title_frame.pack_propagate(False)
        
        title_label = tk.Label(title_frame, text="📊 Zaman Serisi Analiz Paneli", 
                                font=("Helvetica", 18, "bold"), 
                                fg=COLORS['white'], bg=COLORS['primary'])
        title_label.pack(expand=True)

        content_frame = tk.Frame(main_container, bg=COLORS['white'])
        content_frame.pack(fill=tk.BOTH, expand=True)

        self.control_frame = tk.Frame(content_frame, bg=COLORS['white'], width=380)
        self.control_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 15))
        self.control_frame.pack_propagate(False)

        self.plot_frame = tk.Frame(content_frame, bg=COLORS['white'])
        self.plot_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.create_control_panel()
        self.create_plot_area()
        
    def create_control_panel(self):
        control_title = tk.Label(self.control_frame, text="🎛️ Analiz Menüsü", 
                                 font=("Helvetica", 16, "bold"), 
                                 fg=COLORS['primary'], bg=COLORS['white'])
        control_title.pack(pady=(0, 20))
        
        self.create_section("📊 Veri Özeti", [
            ("Veri Genel Bakış", self.show_data_overview),
            ("İstatistiksel Özet", self.show_statistical_summary),
            ("Veri Kalitesi Raporu", self.show_data_quality_report)
        ])
        
        self.create_section("📈 Temel Grafikler", [
            ("Zaman Serisi Grafiği", self.show_time_series_plot),
            ("Hareketli Ortalama", self.show_rolling_average_plot),
            ("Dağılım Grafiği", self.show_distribution_plot)
        ])
        
        self.create_section("🔄 Mevsimsellik", [
            ("Mevsimsellik Grafikleri", self.show_seasonal_plots),
            ("Mevsimsel Ayrıştırma", self.show_seasonal_decomposition)
        ])
        
        self.create_section("🔗 Korelasyon", [
            ("Otomatik Korelasyon (ACF)", self.show_acf_plot),
            ("Kısmi Otomatik Korelasyon (PACF)", self.show_pacf_plot)
        ])
        
        self.create_section("📊 İstatistiksel Testler", [
            ("Durağanlık Testi", self.show_stationarity_test),
            ("Aykırı Değer Tespiti", self.show_outlier_analysis)
        ])

    def create_section(self, title, buttons):
        section_frame = tk.Frame(self.control_frame, bg=COLORS['light'], relief=tk.RAISED, bd=1)
        section_frame.pack(fill=tk.X, pady=(0, 15))
        
        section_title = tk.Label(section_frame, text=title, 
                                 font=("Helvetica", 12, "bold"), 
                                 fg=COLORS['primary'], bg=COLORS['light'])
        section_title.pack(pady=8)
        
        for button_text, command in buttons:
            button = tk.Button(section_frame, text=button_text, command=command,
                                font=("Helvetica", 10),
                                bg=COLORS['white'], fg=COLORS['dark'],
                                relief=tk.FLAT, bd=1,
                                padx=15, pady=6,
                                cursor="hand2",
                                anchor=tk.W)
            button.pack(fill=tk.X, padx=10, pady=2)
            
            button.bind("<Enter>", lambda e, b=button: b.configure(bg=COLORS['accent'], fg=COLORS['white']))
            button.bind("<Leave>", lambda e, b=button: b.configure(bg=COLORS['white'], fg=COLORS['dark']))
    
    def create_plot_area(self):
        self.plot_title_label = tk.Label(self.plot_frame, text="", 
                                         font=("Helvetica", 16, "bold"),
                                         fg=COLORS['primary'], bg=COLORS['white'])
        self.plot_title_label.pack(side=tk.TOP, pady=(0, 10))
        
        nav_frame = tk.Frame(self.plot_frame, bg=COLORS['light'], relief=tk.RAISED, bd=1)
        nav_frame.pack(side=tk.TOP, fill=tk.X, pady=(0, 15))
        
        if len(self.unique_categories) > 1:
            category_label = tk.Label(nav_frame, text="📋 Kategori Seç:", 
                                      font=("Helvetica", 11, "bold"),
                                      fg=COLORS['dark'], bg=COLORS['light'])
            category_label.pack(side=tk.LEFT, padx=15, pady=10)
            
            self.category_combobox = ttk.Combobox(nav_frame, values=self.unique_categories, 
                                                  state='readonly', font=("Helvetica", 10))
            self.category_combobox.pack(side=tk.LEFT, padx=5, pady=10)
            self.category_combobox.set(self.unique_categories[0])
            self.category_combobox.bind("<<ComboboxSelected>>", self._on_category_selected)
            
            separator = tk.Label(nav_frame, text="|", 
                                 font=("Helvetica", 12, "bold"),
                                 fg=COLORS['dark'], bg=COLORS['light'])
            separator.pack(side=tk.LEFT, padx=10, pady=10)
            
            self.show_all_data_var = tk.BooleanVar(value=False)
            self.show_all_data_checkbox = tk.Checkbutton(nav_frame, text="🌐 Tüm Veriyi Göster", 
                                                         variable=self.show_all_data_var,
                                                         command=self._on_show_all_data_changed,
                                                         font=("Helvetica", 10, "bold"),
                                                         fg=COLORS['dark'], bg=COLORS['light'],
                                                         selectcolor=COLORS['accent'])
            self.show_all_data_checkbox.pack(side=tk.LEFT, padx=10, pady=10)
        else:
            self.category_combobox = None
            self.show_all_data_var = tk.BooleanVar(value=True) # Tek kategori varsa tüm veriyi göster
        
        self.canvas_frame = tk.Frame(self.plot_frame, bg=COLORS['white'])
        self.canvas_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

    def _on_show_all_data_changed(self):
        if self.show_all_data_var.get():
            if self.category_combobox:
                self.category_combobox.config(state='disabled')
        else:
            if self.category_combobox:
                self.category_combobox.config(state='readonly')
        
        self._update_current_plot()

    def _on_category_selected(self, event):
        if self.show_all_data_var.get(): return # Tüm veri seçiliyken kategori değişmesin
        
        selected_category_str = self.category_combobox.get()
        if selected_category_str:
            try:
                self.current_category_index = self.unique_categories.index(selected_category_str)
                self._update_current_plot()
            except ValueError:
                pass

    def _clear_plot_area(self):
        for widget in self.canvas_frame.winfo_children():
            widget.destroy()

    def _get_filtered_df(self):
        if self.show_all_data_var.get() or not self.categorical_column:
            # Tüm veriyi veya kategorik sütun yoksa tüm veriyi kullan
            df_to_plot = self.df_final.copy()
            if self.categorical_column:
                # Tüm veriyi gösterirken, resample edilmiş ve birleştirilmiş dataframe'in toplamını al
                df_to_plot = df_to_plot.groupby(df_to_plot.index)[self.targetLabel].sum().to_frame()
                
            return df_to_plot
        else:
            category_str = self.unique_categories[self.current_category_index]
            self.category_combobox.set(category_str)
            
            original_dtype = self.df_final[self.categorical_column].dtype
            category_value = original_dtype.type(category_str)
            filtered_df = self.df_final[self.df_final[self.categorical_column] == category_value].copy()
            return filtered_df
    
    def _get_current_category_name(self):
        if self.show_all_data_var.get() or not self.categorical_column:
            return "Tüm Veri"
        else:
            return self.unique_categories[self.current_category_index]

    def show_data_overview(self):
        self._clear_plot_area()
        self.current_plot_type = 'data_overview'
        self.plot_title_label.config(text="📊 Veri Genel Bakış")
        
        filtered_df = self._get_filtered_df()
        category_name = self._get_current_category_name()
        
        info_text = f"""
📊 VERİ ÖZETİ - {category_name}

📅 Zaman Aralığı:
   Başlangıç: {filtered_df.index.min().strftime('%Y-%m-%d')}
   Bitiş: {filtered_df.index.max().strftime('%Y-%m-%d')}
   Toplam Gün: {(filtered_df.index.max() - filtered_df.index.min()).days}

📈 Veri Boyutu:
   Satır Sayısı: {len(filtered_df):,}
   Sütun Sayısı: {len(filtered_df.columns)}
   
🎯 Hedef Değişken ({self.targetLabel}):
   Ortalama: {filtered_df[self.targetLabel].mean():.2f}
   Medyan: {filtered_df[self.targetLabel].median():.2f}
   Standart Sapma: {filtered_df[self.targetLabel].std():.2f}
   Minimum: {filtered_df[self.targetLabel].min():.2f}
   Maksimum: {filtered_df[self.targetLabel].max():.2f}
   
❌ Eksik Veriler:
   {self.targetLabel}: {filtered_df[self.targetLabel].isnull().sum()} ({filtered_df[self.targetLabel].isnull().sum()/len(filtered_df)*100:.1f}%)
        """
        
        if hasattr(self, 'show_all_data_var') and self.show_all_data_var.get() and self.categorical_column:
            unique_cats = self.df_final[self.categorical_column].unique()
            info_text += f"""
📋 Kategori Bilgileri:
   Toplam Kategori Sayısı: {len(unique_cats)}
   Kategoriler: {', '.join([str(cat) for cat in unique_cats])}
        """
        
        text_frame = tk.Frame(self.canvas_frame, bg=COLORS['light'], relief=tk.RAISED, bd=1)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        text_widget = tk.Text(text_frame, wrap=tk.WORD, font=("Consolas", 11),
                              bg=COLORS['white'], fg=COLORS['dark'],
                              relief=tk.FLAT, bd=0,
                              padx=15, pady=15)
        text_widget.pack(fill=tk.BOTH, expand=True)
        text_widget.insert(tk.END, info_text)
        text_widget.config(state=tk.DISABLED)

    def show_statistical_summary(self):
        self._clear_plot_area()
        self.current_plot_type = 'statistical_summary'
        self.plot_title_label.config(text="📊 İstatistiksel Özet")
        
        filtered_df = self._get_filtered_df()
        category_name = self._get_current_category_name()
        
        summary = filtered_df.describe()
        
        text_frame = tk.Frame(self.canvas_frame, bg=COLORS['light'], relief=tk.RAISED, bd=1)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        text_widget = tk.Text(text_frame, wrap=tk.WORD, font=("Consolas", 10),
                              bg=COLORS['white'], fg=COLORS['dark'],
                              relief=tk.FLAT, bd=0,
                              padx=15, pady=15)
        text_widget.pack(fill=tk.BOTH, expand=True)
        text_widget.insert(tk.END, f"📊 İSTATİSTİKSEL ÖZET - {category_name}\n\n")
        text_widget.insert(tk.END, summary.to_string())
        text_widget.config(state=tk.DISABLED)

    def show_data_quality_report(self):
        self._clear_plot_area()
        self.current_plot_type = 'data_quality'
        self.plot_title_label.config(text="🔍 Veri Kalitesi Raporu")
        
        filtered_df = self._get_filtered_df()
        category_name = self._get_current_category_name()
        
        quality_report = f"""
🔍 VERİ KALİTESİ RAPORU - {category_name}

📊 Genel Bilgiler:
   Toplam Satır: {len(filtered_df):,}
   Toplam Sütun: {len(filtered_df.columns)}
   Veri Boyutu: {filtered_df.memory_usage(deep=True).sum() / 1024:.2f} KB

❌ Eksik Veriler:
"""
        
        for col in filtered_df.columns:
            null_count = filtered_df[col].isnull().sum()
            null_percent = (null_count / len(filtered_df)) * 100
            quality_report += f"   {col}: {null_count} ({null_percent:.1f}%)\n"
        
        quality_report += f"""
🔢 Veri Tipleri:
"""
        for col, dtype in filtered_df.dtypes.items():
            quality_report += f"   {col}: {dtype}\n"
        
        text_frame = tk.Frame(self.canvas_frame, bg=COLORS['light'], relief=tk.RAISED, bd=1)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        text_widget = tk.Text(text_frame, wrap=tk.WORD, font=("Consolas", 10),
                              bg=COLORS['white'], fg=COLORS['dark'],
                              relief=tk.FLAT, bd=0,
                              padx=15, pady=15)
        text_widget.pack(fill=tk.BOTH, expand=True)
        text_widget.insert(tk.END, quality_report)
        text_widget.config(state=tk.DISABLED)

    def show_time_series_plot(self):
        self._clear_plot_area()
        self.current_plot_type = 'time_series'
        self.plot_title_label.config(text="📈 Zaman Serisi Grafiği")
        
        filtered_df = self._get_filtered_df()
        category_name = self._get_current_category_name()

        graph_frame = tk.Frame(self.canvas_frame, bg=COLORS['light'], relief=tk.RAISED, bd=1)
        graph_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        try:
            fig_ts, ax_ts = plt.subplots(figsize=(12, 6))
            
            if self.show_all_data_var.get() and self.categorical_column:
                colors = plt.cm.Set3(np.linspace(0, 1, len(self.unique_categories)))
                for i, cat in enumerate(self.unique_categories):
                    # Orijinal tipte veri çek
                    original_dtype = self.df_final[self.categorical_column].dtype
                    cat_value = original_dtype.type(cat)
                    cat_df = self.df_final[self.df_final[self.categorical_column] == cat_value]
                    if len(cat_df) > 0:
                        ax_ts.plot(cat_df.index, cat_df[self.targetLabel], 
                                     label=f"{cat}", color=colors[i], linewidth=1, alpha=0.8)
            else:
                if len(filtered_df) > 0:
                    ax_ts.plot(filtered_df.index, filtered_df[self.targetLabel], 
                                 label=f"Ham Veri ({category_name})", 
                                 color='steelblue', linewidth=1)
            
            ax_ts.set_title(f"Zaman Serisi Grafiği - {self.targetLabel}")
            ax_ts.set_xlabel("Zaman")
            ax_ts.set_ylabel(self.targetLabel)
            ax_ts.legend()
            ax_ts.grid(True, alpha=0.3)
            plt.tight_layout()
            
            canvas_ts = FigureCanvasTkAgg(fig_ts, master=graph_frame)
            canvas_ts.draw()
            canvas_ts.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)
            plt.close(fig_ts)
            
        except Exception as e:
            error_label = tk.Label(graph_frame, text=f"Grafik oluşturulurken hata oluştu:\n{str(e)}", 
                                     font=("Helvetica", 12), fg=COLORS['error'], bg=COLORS['white'])
            error_label.pack(expand=True)

    def show_rolling_average_plot(self):
        self._clear_plot_area()
        self.current_plot_type = 'rolling_avg'
        self.plot_title_label.config(text="📈 Hareketli Ortalama")

        filtered_df = self._get_filtered_df()
        category_name = self._get_current_category_name()
        
        graph_frame = tk.Frame(self.canvas_frame, bg=COLORS['light'], relief=tk.RAISED, bd=1)
        graph_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        windows = [7, 30, 90]
        colors = ['darkorange', 'red', 'green']
        
        fig_rolling, ax_rolling = plt.subplots(figsize=(12, 6))
        
        grouped_data = filtered_df[self.targetLabel]
        
        ax_rolling.plot(grouped_data.index, grouped_data, 
                         color='lightblue', alpha=0.6, label=f'Ham Veri ({category_name})', linewidth=0.8)
        
        for window, color in zip(windows, colors):
            rolling_avg = grouped_data.rolling(window=window).mean()
            ax_rolling.plot(grouped_data.index, rolling_avg, 
                             color=color, label=f'{window} Günlük Hareketli Ortalama', linewidth=2)
        
        ax_rolling.set_title(f"Hareketli Ortalama Analizi - {self.targetLabel}")
        ax_rolling.set_xlabel("Zaman")
        ax_rolling.set_ylabel(self.targetLabel)
        ax_rolling.legend()
        ax_rolling.grid(True, alpha=0.3)
        plt.tight_layout()
        
        canvas_rolling = FigureCanvasTkAgg(fig_rolling, master=graph_frame)
        canvas_rolling.draw()
        canvas_rolling.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        plt.close(fig_rolling)
        
    def show_distribution_plot(self):
        self._clear_plot_area()
        self.current_plot_type = 'distribution'
        self.plot_title_label.config(text="📊 Dağılım Grafiği")

        filtered_df = self._get_filtered_df()
        category_name = self._get_current_category_name()
        
        # Grafik alanı oluştur
        graph_frame = tk.Frame(self.canvas_frame, bg=COLORS['light'], relief=tk.RAISED, bd=1)
        graph_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        try:
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
            
            # Eğer tüm veri seçiliyse ve kategorik sütun varsa, kategorilere göre dağılım göster
            if self.show_all_data_var.get() and self.categorical_column:
                # Orijinal veri tipini al
                original_dtype = self.df_final[self.categorical_column].dtype
                
                colors = plt.cm.Set3(np.linspace(0, 1, len(self.unique_categories)))
                for i, cat in enumerate(self.unique_categories):
                    cat_data = self.df_final[self.df_final[self.categorical_column] == original_dtype.type(cat)][self.targetLabel].dropna()
                    if len(cat_data) > 0:
                        ax1.hist(cat_data, bins=20, alpha=0.6, label=str(cat), color=colors[i])
                ax1.set_title(f'Histogram - {self.targetLabel} (Kategorilere Göre)')
                ax1.legend()
                
                data_for_box = []
                labels_for_box = []
                for cat in self.unique_categories:
                    cat_data = self.df_final[self.df_final[self.categorical_column] == original_dtype.type(cat)][self.targetLabel].dropna()
                    if len(cat_data) > 0:
                        data_for_box.append(cat_data)
                        labels_for_box.append(str(cat))
                
                if data_for_box:
                    ax2.boxplot(data_for_box, labels=labels_for_box)
                    ax2.set_title(f'Box Plot - {self.targetLabel} (Kategorilere Göre)')
            else:
                data = filtered_df[self.targetLabel].dropna()
                if len(data) > 0:
                    ax1.hist(data, bins=30, alpha=0.7, color='skyblue', edgecolor='black')
                    ax1.set_title(f'Histogram - {self.targetLabel}')
                    
                    ax2.boxplot(data)
                    ax2.set_title(f'Box Plot - {self.targetLabel}')
            
            ax1.set_xlabel(self.targetLabel)
            ax1.set_ylabel('Frekans')
            ax1.grid(True, alpha=0.3)
            
            ax2.set_ylabel(self.targetLabel)
            ax2.grid(True, alpha=0.3)
            
            plt.tight_layout()
            canvas = FigureCanvasTkAgg(fig, master=graph_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)
            plt.close(fig)
            
        except Exception as e:
            error_label = tk.Label(graph_frame, text=f"Grafik oluşturulurken hata oluştu:\n{str(e)}", 
                                  font=("Helvetica", 12), fg=COLORS['error'], bg=COLORS['white'])
            error_label.pack(expand=True)

    def show_seasonal_plots(self):
        self._clear_plot_area()
        self.current_plot_type = 'seasonal'
        self.plot_title_label.config(text="🔄 Mevsimsellik Grafikleri")

        filtered_df = self._get_filtered_df()
        category_name = self._get_current_category_name()
        
        graph_frame = tk.Frame(self.canvas_frame, bg=COLORS['light'], relief=tk.RAISED, bd=1)
        graph_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        grouped_data = filtered_df[self.targetLabel]
        
        fig_seasonal, (ax_month, ax_quarter) = plt.subplots(1, 2, figsize=(12, 5))
        
        monthly_data = grouped_data.resample('M').mean()
        quarterly_data = grouped_data.resample('Q').mean()
        
        month_plot(monthly_data, ax=ax_month)
        ax_month.set_title(f'Aylık Mevsimsellik - {self.targetLabel} ({category_name})')

        quarter_plot(quarterly_data, ax=ax_quarter)
        ax_quarter.set_title(f'Çeyreklik Mevsimsellik - {self.targetLabel} ({category_name})')
        
        plt.tight_layout()
        canvas_seasonal = FigureCanvasTkAgg(fig_seasonal, master=graph_frame)
        canvas_seasonal.draw()
        canvas_seasonal.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        plt.close(fig_seasonal)

    def show_seasonal_decomposition(self):
        self._clear_plot_area()
        self.current_plot_type = 'seasonal_decomposition'
        self.plot_title_label.config(text="🔄 Mevsimsel Ayrıştırma")

        filtered_df = self._get_filtered_df()
        category_name = self._get_current_category_name()
        
        graph_frame = tk.Frame(self.canvas_frame, bg=COLORS['light'], relief=tk.RAISED, bd=1)
        graph_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        grouped_data = filtered_df[self.targetLabel]
        
        decomposition = seasonal_decompose(grouped_data.dropna(), period=12)
        
        fig, (ax1, ax2, ax3, ax4) = plt.subplots(4, 1, figsize=(12, 10))
        
        decomposition.observed.plot(ax=ax1)
        ax1.set_title(f'Ham Veri ({category_name})')
        ax1.set_ylabel(self.targetLabel)
        
        decomposition.trend.plot(ax=ax2)
        ax2.set_title('Trend')
        ax2.set_ylabel(self.targetLabel)
        
        decomposition.seasonal.plot(ax=ax3)
        ax3.set_title('Mevsimsellik')
        ax3.set_ylabel(self.targetLabel)
        
        decomposition.resid.plot(ax=ax4)
        ax4.set_title('Artık')
        ax4.set_ylabel(self.targetLabel)
        
        plt.tight_layout()
        canvas = FigureCanvasTkAgg(fig, master=graph_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        plt.close(fig)

    def show_acf_plot(self):
        self._clear_plot_area()
        self.current_plot_type = 'acf'
        self.plot_title_label.config(text="🔗 Otomatik Korelasyon (ACF) Grafiği")

        filtered_df = self._get_filtered_df()
        category_name = self._get_current_category_name()
        
        graph_frame = tk.Frame(self.canvas_frame, bg=COLORS['light'], relief=tk.RAISED, bd=1)
        graph_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        grouped_data = filtered_df[self.targetLabel]
        
        fig, ax = plt.subplots(figsize=(12, 6))
        plot_acf(grouped_data.dropna(), ax=ax, 
                 title=f"Otomatik Korelasyon (ACF) - {self.targetLabel} ({category_name})")
        plt.tight_layout()
        
        canvas = FigureCanvasTkAgg(fig, master=graph_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        plt.close(fig)

    def show_pacf_plot(self):
        self._clear_plot_area()
        self.current_plot_type = 'pacf'
        self.plot_title_label.config(text="🔗 Kısmi Otomatik Korelasyon (PACF) Grafiği")

        filtered_df = self._get_filtered_df()
        category_name = self._get_current_category_name()
        
        graph_frame = tk.Frame(self.canvas_frame, bg=COLORS['light'], relief=tk.RAISED, bd=1)
        graph_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        grouped_data = filtered_df[self.targetLabel]
        
        fig, ax = plt.subplots(figsize=(12, 6))
        plot_pacf(grouped_data.dropna(), ax=ax, method='ols', 
                  title=f"Kısmi Otomatik Korelasyon (PACF) - {self.targetLabel} ({category_name})")
        plt.tight_layout()
        
        canvas = FigureCanvasTkAgg(fig, master=graph_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        plt.close(fig)

    def show_stationarity_test(self):
        self._clear_plot_area()
        self.current_plot_type = 'stationarity'
        self.plot_title_label.config(text="📊 Durağanlık Testi")

        filtered_df = self._get_filtered_df()
        category_name = self._get_current_category_name()
        
        grouped_data = filtered_df[self.targetLabel]
        
        stationarity_result = self.preprocessor.check_stationarity(grouped_data)
        
        result_text = f"""
📊 DURAKANLIK TESTİ SONUÇLARI - {category_name}

🔍 Augmented Dickey-Fuller Testi:
   ADF İstatistiği: {stationarity_result['adf_statistic']:.4f}
   p-değeri: {stationarity_result['p_value']:.4f}
   
📈 Kritik Değerler:
"""
        
        for key, value in stationarity_result['critical_values'].items():
            result_text += f"   {key}: {value:.4f}\n"
        
        result_text += f"""
🎯 Sonuç:
   Durağan mı?: {'✅ EVET' if stationarity_result['is_stationary'] else '❌ HAYIR'}
   
💡 Yorum:
   {'Zaman serisi durağandır. Forecasting için uygundur.' if stationarity_result['is_stationary'] else 'Zaman serisi durağan değildir. Fark alma gerekebilir.'}
        """
        
        text_frame = tk.Frame(self.canvas_frame, bg=COLORS['light'], relief=tk.RAISED, bd=1)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        text_widget = tk.Text(text_frame, wrap=tk.WORD, font=("Consolas", 11),
                              bg=COLORS['white'], fg=COLORS['dark'],
                              relief=tk.FLAT, bd=0,
                              padx=15, pady=15)
        text_widget.pack(fill=tk.BOTH, expand=True)
        text_widget.insert(tk.END, result_text)
        text_widget.config(state=tk.DISABLED)

    def show_outlier_analysis(self):
        self._clear_plot_area()
        self.current_plot_type = 'outliers'
        self.plot_title_label.config(text="⚠️ Aykırı Değer Analizi")

        filtered_df = self._get_filtered_df()
        category_name = self._get_current_category_name()
        
        grouped_data = filtered_df[self.targetLabel]
        
        outliers_iqr = self.preprocessor.detect_outliers(grouped_data, method='iqr')
        outliers_zscore = self.preprocessor.detect_outliers(grouped_data, method='zscore')
        
        graph_frame = tk.Frame(self.canvas_frame, bg=COLORS['light'], relief=tk.RAISED, bd=1)
        graph_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(10, 5))
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
        
        ax1.boxplot(grouped_data.dropna())
        ax1.set_title(f'Box Plot (IQR Yöntemi) - {category_name}')
        ax1.set_ylabel(self.targetLabel)
        
        ax2.scatter(range(len(grouped_data)), grouped_data, 
                    c=outliers_zscore, cmap='viridis', alpha=0.6)
        ax2.set_title(f'Z-Score Yöntemi - {category_name} (Kırmızı: Aykırı Değer)')
        ax2.set_xlabel('Gözlem')
        ax2.set_ylabel(self.targetLabel)
        
        plt.tight_layout()
        canvas = FigureCanvasTkAgg(fig, master=graph_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        plt.close(fig)
        
        outlier_summary = f"""
⚠️ AYKIRI DEĞER ANALİZİ - {category_name}

📊 IQR Yöntemi:
   Aykırı değer sayısı: {outliers_iqr.sum()}
   Toplam verinin %{outliers_iqr.sum()/len(grouped_data)*100:.1f}'i

📊 Z-Score Yöntemi:
   Aykırı değer sayısı: {outliers_zscore.sum()}
   Toplam verinin %{outliers_zscore.sum()/len(grouped_data)*100:.1f}'i
        """
        
        summary_frame = tk.Frame(self.canvas_frame, bg=COLORS['light'], relief=tk.RAISED, bd=1)
        summary_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=(5, 10))
        
        summary_text = tk.Text(summary_frame, wrap=tk.WORD, font=("Consolas", 10), height=8,
                               bg=COLORS['white'], fg=COLORS['dark'],
                               relief=tk.FLAT, bd=0,
                               padx=15, pady=10)
        summary_text.pack(fill=tk.X)
        summary_text.insert(tk.END, outlier_summary)
        summary_text.config(state=tk.DISABLED)

    def next_category(self):
        if self.current_category_index < len(self.unique_categories) - 1:
            self.current_category_index += 1
            self._update_current_plot()
    
    def prev_category(self):
        if self.current_category_index > 0:
            self.current_category_index -= 1
            self._update_current_plot()

    def _update_current_plot(self):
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

class MainApp:
    def __init__(self, root):
        self.root = root
        self.root.title("📊 Zaman Serisi Analiz Uygulaması")
        self.root.geometry("900x700")
        
        self.root.configure(bg=COLORS['light'])
        
        self.file_path = None
        
        self.create_widgets()
        self.root.bind('<Return>', self.run_analysis_event)

    def run_analysis_event(self, event):
        self.run_analysis()

    def create_widgets(self):
        main_container = tk.Frame(self.root, bg=COLORS['light'])
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        title_frame = tk.Frame(main_container, bg=COLORS['primary'], height=80)
        title_frame.pack(fill=tk.X, pady=(0, 20))
        title_frame.pack_propagate(False)
        
        title_label = tk.Label(title_frame, text="📊 Zaman Serisi Analiz Uygulaması", 
                                font=("Helvetica", 20, "bold"), 
                                fg=COLORS['white'], bg=COLORS['primary'])
        title_label.pack(expand=True)
        
        content_frame = tk.Frame(main_container, bg=COLORS['white'])
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        left_panel = tk.Frame(content_frame, bg=COLORS['white'], width=400)
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 20))
        left_panel.pack_propagate(False)
        
        file_section = tk.Frame(left_panel, bg=COLORS['white'], relief=tk.RAISED, bd=1)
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
        
        settings_section = tk.Frame(left_panel, bg=COLORS['white'], relief=tk.RAISED, bd=1)
        settings_section.pack(fill=tk.X, pady=(0, 20))
        
        settings_title = tk.Label(settings_section, text="⚙️ Analiz Ayarları", 
                                   font=("Helvetica", 14, "bold"), 
                                   fg=COLORS['primary'], bg=COLORS['white'])
        settings_title.pack(pady=10)
        
        time_label = tk.Label(settings_section, text="Zaman Etiketi:", 
                              font=("Helvetica", 11, "bold"), 
                              fg=COLORS['dark'], bg=COLORS['white'])
        time_label.pack(anchor=tk.W, padx=15, pady=(10, 5))
        
        self.timestamp_entry = tk.Entry(settings_section, 
                                        font=("Helvetica", 11),
                                        relief=tk.SOLID, bd=1,
                                        bg=COLORS['light'], fg=COLORS['dark'])
        self.timestamp_entry.pack(fill=tk.X, padx=15, pady=(0, 10))
        
        target_label = tk.Label(settings_section, text="Hedef Etiketi:", 
                                font=("Helvetica", 11, "bold"), 
                                fg=COLORS['dark'], bg=COLORS['white'])
        target_label.pack(anchor=tk.W, padx=15, pady=(10, 5))
        
        self.target_entry = tk.Entry(settings_section, 
                                     font=("Helvetica", 11),
                                     relief=tk.SOLID, bd=1,
                                     bg=COLORS['light'], fg=COLORS['dark'])
        self.target_entry.pack(fill=tk.X, padx=15, pady=(0, 15))
        
        right_panel = tk.Frame(content_frame, bg=COLORS['white'])
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        help_section = tk.Frame(right_panel, bg=COLORS['light'], relief=tk.RAISED, bd=1)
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
        
        start_button = tk.Button(right_panel, text="🚀 Analizi Başlat", 
                                 command=self.run_analysis,
                                 font=("Helvetica", 14, "bold"),
                                 bg=COLORS['success'], fg=COLORS['white'],
                                 relief=tk.FLAT, padx=30, pady=15,
                                 cursor="hand2")
        start_button.pack(pady=20)

    def select_file(self):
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
        if not self.file_path:
            messagebox.showwarning("Uyarı", "Lütfen bir CSV veya Excel dosyası seçin.")
            return

        timestampLabel = self.timestamp_entry.get().strip()
        targetLabel = self.target_entry.get().strip()

        if not timestampLabel or not targetLabel:
            messagebox.showwarning("Uyarı", "Lütfen tüm etiketleri girin.")
            return
        
        self.root.destroy()
        
        new_root = tk.Tk()
        
        frequency = get_frequency_choice_gui(new_root)
        
        df = prepareData_gui(self.file_path, timestampLabel)
        
        if df is None:
            new_root.destroy()
            return
        
        categorical_keywords = ['Store', 'Product', 'Item', 'Category', 'Region', 'City', 'Type']
        categorical_column = None
        for col in df.columns:
            if any(keyword.lower() in col.lower() for keyword in categorical_keywords):
                categorical_column = col
                break
        
        df_processed = df.copy()
        
        if categorical_column:
            df_list = []
            unique_categories = df_processed[categorical_column].unique()
            for cat in unique_categories:
                cat_df = df_processed[df_processed[categorical_column] == cat].copy()
                cat_df.loc[cat_df[targetLabel] == 0, targetLabel] = np.nan
                cat_df_resampled = cat_df.resample(frequency).sum()
                cat_df_cleaned = handleMissingData_gui(cat_df_resampled)
                cat_df_cleaned[categorical_column] = cat
                df_list.append(cat_df_cleaned)
            df_final = pd.concat(df_list)
        else:
            df_processed.loc[df_processed[targetLabel] == 0, targetLabel] = np.nan
            df_resampled = df_processed.resample(frequency).sum()
            df_final = handleMissingData_gui(df_resampled)

        TimeSeriesPlotApp(new_root, df_final, targetLabel, categorical_column)
        new_root.mainloop()

if __name__ == "__main__":
    root = tk.Tk()
    app = MainApp(root)
    root.mainloop()