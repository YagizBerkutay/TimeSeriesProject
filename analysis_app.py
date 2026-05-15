import tkinter as tk
from tkinter import ttk
import pandas as pd
from config import COLORS
from data_preprocessor import DataPreprocessor
from plot_manager import PlotManager
from gui_components import SectionFrame, ButtonFactory, TextDisplay, ErrorHandler

class TimeSeriesAnalysisApp:
    """Zaman serisi analiz uygulaması ana sınıfı"""
    
    def __init__(self, root, df_final, target_label, categorical_column):
        self.root = root
        self.root.title("📊 Zaman Serisi Analiz ve Görselleştirme")
        self.root.geometry("1700x1000")
        self.root.configure(bg=COLORS['light'])
        
        self.df_final = df_final
        self.target_label = target_label
        self.categorical_column = categorical_column
        self.preprocessor = DataPreprocessor()
        self.plot_manager = PlotManager()
        
        # Kategori yönetimi
        if self.categorical_column:
            unique_numeric_values = sorted(self.df_final[self.categorical_column].unique().tolist())
            self.unique_categories = [str(c) for c in unique_numeric_values]
        else:
            self.unique_categories = ['Tüm Veri']
            
        self.current_category_index = 0
        self.current_plot_type = None 
        
        self.create_widgets()
        self.setup_keyboard_shortcuts()
        self.show_data_overview()

    def create_widgets(self):
        """Ana widget'ları oluşturur"""
        main_container = tk.Frame(self.root, bg=COLORS['light'])
        main_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        # Başlık
        title_frame = tk.Frame(main_container, bg=COLORS['primary'], height=60)
        title_frame.pack(fill=tk.X, pady=(0, 15))
        title_frame.pack_propagate(False)
        
        title_label = tk.Label(title_frame, text="📊 Zaman Serisi Analiz Paneli", 
                                font=("Helvetica", 18, "bold"), 
                                fg=COLORS['white'], bg=COLORS['primary'])
        title_label.pack(expand=True)

        # Ana içerik
        content_frame = tk.Frame(main_container, bg=COLORS['white'])
        content_frame.pack(fill=tk.BOTH, expand=True)

        # Kontrol paneli
        self.control_frame = tk.Frame(content_frame, bg=COLORS['white'], width=380)
        self.control_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 15))
        self.control_frame.pack_propagate(False)

        # Grafik alanı
        self.plot_frame = tk.Frame(content_frame, bg=COLORS['white'])
        self.plot_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.create_control_panel()
        self.create_plot_area()
        
    def create_control_panel(self):
        """Kontrol panelini oluşturur"""
        control_title = tk.Label(self.control_frame, text="🎛️ Analiz Menüsü", 
                                 font=("Helvetica", 16, "bold"), 
                                 fg=COLORS['primary'], bg=COLORS['white'])
        control_title.pack(pady=(0, 20))
        
        # Veri özeti bölümü
        self.create_section("📊 Veri Özeti", [
            ("Veri Genel Bakış", self.show_data_overview),
            ("İstatistiksel Özet", self.show_statistical_summary),
            ("Veri Kalitesi Raporu", self.show_data_quality_report)
        ])
        
        # Temel grafikler bölümü
        self.create_section("📈 Temel Grafikler", [
            ("Zaman Serisi Grafiği", self.show_time_series_plot),
            ("Hareketli Ortalama", self.show_rolling_average_plot),
            ("Dağılım Grafiği", self.show_distribution_plot)
        ])
        
        # Mevsimsellik bölümü
        self.create_section("🔄 Mevsimsellik", [
            ("Mevsimsellik Grafikleri", self.show_seasonal_plots),
            ("Mevsimsel Ayrıştırma", self.show_seasonal_decomposition)
        ])
        
        # Korelasyon bölümü
        self.create_section("🔗 Korelasyon", [
            ("Otomatik Korelasyon (ACF)", self.show_acf_plot),
            ("Kısmi Otomatik Korelasyon (PACF)", self.show_pacf_plot)
        ])
        
        # İstatistiksel testler bölümü
        self.create_section("📊 İstatistiksel Testler", [
            ("Durağanlık Testi", self.show_stationarity_test),
            ("Aykırı Değer Tespiti", self.show_outlier_analysis)
        ])

    def create_section(self, title, buttons):
        """Bölüm oluşturur"""
        section = SectionFrame(self.control_frame, title)
        section.pack(fill=tk.X, pady=(0, 15))
        
        for button_text, command in buttons:
            button = ButtonFactory.create_button(section.frame, button_text, command)
            button.pack(fill=tk.X, padx=10, pady=2)
    
    def create_plot_area(self):
        """Grafik alanını oluşturur"""
        self.plot_title_label = tk.Label(self.plot_frame, text="", 
                                         font=("Helvetica", 16, "bold"),
                                         fg=COLORS['primary'], bg=COLORS['white'])
        self.plot_title_label.pack(side=tk.TOP, pady=(0, 10))
        
        # Navigasyon çubuğu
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
            self.show_all_data_var = tk.BooleanVar(value=True)
        
        self.canvas_frame = tk.Frame(self.plot_frame, bg=COLORS['white'])
        self.canvas_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

    def setup_keyboard_shortcuts(self):
        """Klavye kısayollarını ayarlar"""
        self.root.bind("<Right>", lambda event: self.next_category())
        self.root.bind("<Left>", lambda event: self.prev_category())

    def _on_show_all_data_changed(self):
        """Tüm veri gösterimi değiştiğinde"""
        if self.show_all_data_var.get():
            if self.category_combobox:
                self.category_combobox.config(state='disabled')
        else:
            if self.category_combobox:
                self.category_combobox.config(state='readonly')
        
        self._update_current_plot()

    def _on_category_selected(self, event):
        """Kategori seçildiğinde"""
        if self.show_all_data_var.get(): 
            return
        
        selected_category_str = self.category_combobox.get()
        if selected_category_str:
            try:
                self.current_category_index = self.unique_categories.index(selected_category_str)
                self._update_current_plot()
            except ValueError:
                pass

    def _clear_plot_area(self):
        """Grafik alanını temizler"""
        for widget in self.canvas_frame.winfo_children():
            widget.destroy()

    def _get_filtered_df(self):
        """Filtrelenmiş dataframe'i döndürür"""
        if self.show_all_data_var.get() or not self.categorical_column:
            df_to_plot = self.df_final.copy()
            if self.categorical_column:
                df_to_plot = df_to_plot.groupby(df_to_plot.index)[self.target_label].sum().to_frame()
            return df_to_plot
        else:
            category_str = self.unique_categories[self.current_category_index]
            self.category_combobox.set(category_str)
            
            original_dtype = self.df_final[self.categorical_column].dtype
            category_value = original_dtype.type(category_str)
            filtered_df = self.df_final[self.df_final[self.categorical_column] == category_value].copy()
            return filtered_df
    
    def _get_current_category_name(self):
        """Mevcut kategori adını döndürür"""
        if self.show_all_data_var.get() or not self.categorical_column:
            return "Tüm Veri"
        else:
            return self.unique_categories[self.current_category_index]

    def show_data_overview(self):
        """Veri genel bakışını gösterir"""
        self._clear_plot_area()
        self.current_plot_type = 'data_overview'
        self.plot_title_label.config(text="📊 Veri Genel Bakış")
        
        filtered_df = self._get_filtered_df()
        category_name = self._get_current_category_name()
        
        info_text = self._generate_data_overview_text(filtered_df, category_name)
        TextDisplay.create_text_widget(self.canvas_frame, info_text, font_size=11)

    def _generate_data_overview_text(self, filtered_df, category_name):
        """Veri özeti metnini oluşturur"""
        info_text = f"""
📊 VERİ ÖZETİ - {category_name}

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
        
        if hasattr(self, 'show_all_data_var') and self.show_all_data_var.get() and self.categorical_column:
            unique_cats = self.df_final[self.categorical_column].unique()
            info_text += f"""
📋 Kategori Bilgileri:
   Toplam Kategori Sayısı: {len(unique_cats)}
   Kategoriler: {', '.join([str(cat) for cat in unique_cats])}
        """
        
        return info_text

    def show_statistical_summary(self):
        """İstatistiksel özeti gösterir"""
        self._clear_plot_area()
        self.current_plot_type = 'statistical_summary'
        self.plot_title_label.config(text="📊 İstatistiksel Özet")
        
        filtered_df = self._get_filtered_df()
        category_name = self._get_current_category_name()
        
        summary = filtered_df.describe()
        summary_text = f"📊 İSTATİSTİKSEL ÖZET - {category_name}\n\n{summary.to_string()}"
        
        TextDisplay.create_text_widget(self.canvas_frame, summary_text, font_size=10)

    def show_data_quality_report(self):
        """Veri kalitesi raporunu gösterir"""
        self._clear_plot_area()
        self.current_plot_type = 'data_quality'
        self.plot_title_label.config(text="🔍 Veri Kalitesi Raporu")
        
        filtered_df = self._get_filtered_df()
        category_name = self._get_current_category_name()
        
        quality_report = self._generate_quality_report(filtered_df, category_name)
        TextDisplay.create_text_widget(self.canvas_frame, quality_report, font_size=10)

    def _generate_quality_report(self, filtered_df, category_name):
        """Kalite raporu metnini oluşturur"""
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
        
        return quality_report

    def show_time_series_plot(self):
        """Zaman serisi grafiğini gösterir"""
        self._clear_plot_area()
        self.current_plot_type = 'time_series'
        self.plot_title_label.config(text="📈 Zaman Serisi Grafiği")
        
        filtered_df = self._get_filtered_df()
        category_name = self._get_current_category_name()

        graph_frame = tk.Frame(self.canvas_frame, bg=COLORS['light'], relief=tk.RAISED, bd=1)
        graph_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        try:
            fig = self.plot_manager.create_time_series_plot(
                filtered_df, self.target_label, category_name, 
                self.show_all_data_var.get(), self.df_final, 
                self.categorical_column, self.unique_categories
            )
            self.plot_manager.create_canvas(fig, graph_frame)
            
        except Exception as e:
            error_label = tk.Label(graph_frame, text=f"Grafik oluşturulurken hata oluştu:\n{str(e)}", 
                                     font=("Helvetica", 12), fg=COLORS['error'], bg=COLORS['white'])
            error_label.pack(expand=True)

    def show_rolling_average_plot(self):
        """Hareketli ortalama grafiğini gösterir"""
        self._clear_plot_area()
        self.current_plot_type = 'rolling_avg'
        self.plot_title_label.config(text="📈 Hareketli Ortalama")

        filtered_df = self._get_filtered_df()
        category_name = self._get_current_category_name()
        
        graph_frame = tk.Frame(self.canvas_frame, bg=COLORS['light'], relief=tk.RAISED, bd=1)
        graph_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        fig = self.plot_manager.create_rolling_average_plot(filtered_df, self.target_label, category_name)
        self.plot_manager.create_canvas(fig, graph_frame)
        
    def show_distribution_plot(self):
        """Dağılım grafiğini gösterir"""
        self._clear_plot_area()
        self.current_plot_type = 'distribution'
        self.plot_title_label.config(text="📊 Dağılım Grafiği")

        filtered_df = self._get_filtered_df()
        category_name = self._get_current_category_name()
        
        graph_frame = tk.Frame(self.canvas_frame, bg=COLORS['light'], relief=tk.RAISED, bd=1)
        graph_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        try:
            fig = self.plot_manager.create_distribution_plot(
                filtered_df, self.target_label, category_name,
                self.show_all_data_var.get(), self.df_final,
                self.categorical_column, self.unique_categories
            )
            self.plot_manager.create_canvas(fig, graph_frame)
            
        except Exception as e:
            error_label = tk.Label(graph_frame, text=f"Grafik oluşturulurken hata oluştu:\n{str(e)}", 
                                  font=("Helvetica", 12), fg=COLORS['error'], bg=COLORS['white'])
            error_label.pack(expand=True)

    def show_seasonal_plots(self):
        """Mevsimsellik grafiklerini gösterir"""
        self._clear_plot_area()
        self.current_plot_type = 'seasonal'
        self.plot_title_label.config(text="🔄 Mevsimsellik Grafikleri")

        filtered_df = self._get_filtered_df()
        category_name = self._get_current_category_name()
        
        graph_frame = tk.Frame(self.canvas_frame, bg=COLORS['light'], relief=tk.RAISED, bd=1)
        graph_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        fig = self.plot_manager.create_seasonal_plots(filtered_df, self.target_label, category_name)
        self.plot_manager.create_canvas(fig, graph_frame)

    def show_seasonal_decomposition(self):
        """Mevsimsel ayrıştırma grafiğini gösterir"""
        self._clear_plot_area()
        self.current_plot_type = 'seasonal_decomposition'
        self.plot_title_label.config(text="🔄 Mevsimsel Ayrıştırma")

        filtered_df = self._get_filtered_df()
        category_name = self._get_current_category_name()
        
        graph_frame = tk.Frame(self.canvas_frame, bg=COLORS['light'], relief=tk.RAISED, bd=1)
        graph_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        fig = self.plot_manager.create_seasonal_decomposition(filtered_df, self.target_label, category_name)
        self.plot_manager.create_canvas(fig, graph_frame)

    def show_acf_plot(self):
        """ACF grafiğini gösterir"""
        self._clear_plot_area()
        self.current_plot_type = 'acf'
        self.plot_title_label.config(text="🔗 Otomatik Korelasyon (ACF) Grafiği")

        filtered_df = self._get_filtered_df()
        category_name = self._get_current_category_name()
        
        graph_frame = tk.Frame(self.canvas_frame, bg=COLORS['light'], relief=tk.RAISED, bd=1)
        graph_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        fig = self.plot_manager.create_acf_plot(filtered_df, self.target_label, category_name)
        self.plot_manager.create_canvas(fig, graph_frame)

    def show_pacf_plot(self):
        """PACF grafiğini gösterir"""
        self._clear_plot_area()
        self.current_plot_type = 'pacf'
        self.plot_title_label.config(text="🔗 Kısmi Otomatik Korelasyon (PACF) Grafiği")

        filtered_df = self._get_filtered_df()
        category_name = self._get_current_category_name()
        
        graph_frame = tk.Frame(self.canvas_frame, bg=COLORS['light'], relief=tk.RAISED, bd=1)
        graph_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        fig = self.plot_manager.create_pacf_plot(filtered_df, self.target_label, category_name)
        self.plot_manager.create_canvas(fig, graph_frame)

    def show_stationarity_test(self):
        """Durağanlık testini gösterir"""
        self._clear_plot_area()
        self.current_plot_type = 'stationarity'
        self.plot_title_label.config(text="📊 Durağanlık Testi")

        filtered_df = self._get_filtered_df()
        category_name = self._get_current_category_name()
        
        grouped_data = filtered_df[self.target_label]
        stationarity_result = self.preprocessor.check_stationarity(grouped_data)
        
        result_text = self._generate_stationarity_text(stationarity_result, category_name)
        TextDisplay.create_text_widget(self.canvas_frame, result_text, font_size=11)

    def _generate_stationarity_text(self, stationarity_result, category_name):
        """Durağanlık testi metnini oluşturur"""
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
        
        return result_text

    def show_outlier_analysis(self):
        """Aykırı değer analizini gösterir"""
        self._clear_plot_area()
        self.current_plot_type = 'outliers'
        self.plot_title_label.config(text="⚠️ Aykırı Değer Analizi")

        filtered_df = self._get_filtered_df()
        category_name = self._get_current_category_name()
        
        grouped_data = filtered_df[self.target_label]
        
        outliers_iqr = self.preprocessor.detect_outliers(grouped_data, method='iqr')
        outliers_zscore = self.preprocessor.detect_outliers(grouped_data, method='zscore')
        
        # Grafik
        graph_frame = tk.Frame(self.canvas_frame, bg=COLORS['light'], relief=tk.RAISED, bd=1)
        graph_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(10, 5))
        
        fig = self.plot_manager.create_outlier_plots(filtered_df, self.target_label, category_name, outliers_zscore)
        self.plot_manager.create_canvas(fig, graph_frame)
        
        # Özet
        outlier_summary = self._generate_outlier_summary(outliers_iqr, outliers_zscore, grouped_data, category_name)
        
        summary_frame = tk.Frame(self.canvas_frame, bg=COLORS['light'], relief=tk.RAISED, bd=1)
        summary_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=(5, 10))
        
        summary_text = tk.Text(summary_frame, wrap=tk.WORD, font=("Consolas", 10), height=8,
                               bg=COLORS['white'], fg=COLORS['dark'],
                               relief=tk.FLAT, bd=0,
                               padx=15, pady=10)
        summary_text.pack(fill=tk.X)
        summary_text.insert(tk.END, outlier_summary)
        summary_text.config(state=tk.DISABLED)

    def _generate_outlier_summary(self, outliers_iqr, outliers_zscore, grouped_data, category_name):
        """Aykırı değer özeti metnini oluşturur"""
        return f"""
⚠️ AYKIRI DEĞER ANALİZİ - {category_name}

📊 IQR Yöntemi:
   Aykırı değer sayısı: {outliers_iqr.sum()}
   Toplam verinin %{outliers_iqr.sum()/len(grouped_data)*100:.1f}'i

📊 Z-Score Yöntemi:
   Aykırı değer sayısı: {outliers_zscore.sum()}
   Toplam verinin %{outliers_zscore.sum()/len(grouped_data)*100:.1f}'i
        """

    def next_category(self):
        """Sonraki kategoriye geçer"""
        if self.current_category_index < len(self.unique_categories) - 1:
            self.current_category_index += 1
            self._update_current_plot()
    
    def prev_category(self):
        """Önceki kategoriye geçer"""
        if self.current_category_index > 0:
            self.current_category_index -= 1
            self._update_current_plot()

    def _update_current_plot(self):
        """Mevcut grafiği günceller"""
        plot_methods = {
            'data_overview': self.show_data_overview,
            'statistical_summary': self.show_statistical_summary,
            'data_quality': self.show_data_quality_report,
            'time_series': self.show_time_series_plot,
            'rolling_avg': self.show_rolling_average_plot,
            'distribution': self.show_distribution_plot,
            'seasonal': self.show_seasonal_plots,
            'seasonal_decomposition': self.show_seasonal_decomposition,
            'acf': self.show_acf_plot,
            'pacf': self.show_pacf_plot,
            'stationarity': self.show_stationarity_test,
            'outliers': self.show_outlier_analysis
        }
        
        if self.current_plot_type in plot_methods:
            plot_methods[self.current_plot_type]() 