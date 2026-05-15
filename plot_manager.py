import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import tkinter as tk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from statsmodels.graphics.tsaplots import month_plot, quarter_plot, plot_acf, plot_pacf
from statsmodels.tsa.seasonal import seasonal_decompose
from config import COLORS, FIGURE_SIZES, ROLLING_WINDOWS, ROLLING_COLORS

class PlotManager:
    """Grafik oluşturma ve yönetimi için sınıf"""
    
    def __init__(self):
        plt.style.use('seaborn-v0_8-whitegrid')
        plt.rcParams['figure.facecolor'] = COLORS['white']
        plt.rcParams['axes.facecolor'] = COLORS['light']
    
    def create_time_series_plot(self, filtered_df, target_label, category_name, show_all_data, df_final=None, categorical_column=None, unique_categories=None):
        """Zaman serisi grafiği oluşturur"""
        fig, ax = plt.subplots(figsize=FIGURE_SIZES['time_series'])
        
        if show_all_data and categorical_column and df_final is not None and unique_categories is not None:
            colors = plt.cm.Set3(np.linspace(0, 1, len(unique_categories)))
            for i, cat in enumerate(unique_categories):
                original_dtype = df_final[categorical_column].dtype
                cat_value = original_dtype.type(cat)
                cat_df = df_final[df_final[categorical_column] == cat_value]
                if len(cat_df) > 0:
                    ax.plot(cat_df.index, cat_df[target_label], 
                             label=f"{cat}", color=colors[i], linewidth=1, alpha=0.8)
        else:
            if len(filtered_df) > 0:
                ax.plot(filtered_df.index, filtered_df[target_label], 
                         label=f"Ham Veri ({category_name})", 
                         color='steelblue', linewidth=1)
        
        ax.set_title(f"Zaman Serisi Grafiği - {target_label}")
        ax.set_xlabel("Zaman")
        ax.set_ylabel(target_label)
        ax.legend()
        ax.grid(True, alpha=0.3)
        plt.tight_layout()
        
        return fig
    
    def create_rolling_average_plot(self, filtered_df, target_label, category_name):
        """Hareketli ortalama grafiği oluşturur"""
        fig, ax = plt.subplots(figsize=FIGURE_SIZES['time_series'])
        
        grouped_data = filtered_df[target_label]
        
        ax.plot(grouped_data.index, grouped_data, 
                 color='lightblue', alpha=0.6, label=f'Ham Veri ({category_name})', linewidth=0.8)
        
        for window, color in zip(ROLLING_WINDOWS, ROLLING_COLORS):
            rolling_avg = grouped_data.rolling(window=window).mean()
            ax.plot(grouped_data.index, rolling_avg, 
                     color=color, label=f'{window} Günlük Hareketli Ortalama', linewidth=2)
        
        ax.set_title(f"Hareketli Ortalama Analizi - {target_label}")
        ax.set_xlabel("Zaman")
        ax.set_ylabel(target_label)
        ax.legend()
        ax.grid(True, alpha=0.3)
        plt.tight_layout()
        
        return fig
    
    def create_distribution_plot(self, filtered_df, target_label, category_name, show_all_data, df_final=None, categorical_column=None, unique_categories=None):
        """Dağılım grafiği oluşturur"""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=FIGURE_SIZES['distribution'])
        
        if show_all_data and categorical_column and df_final is not None and unique_categories is not None:
            original_dtype = df_final[categorical_column].dtype
            colors = plt.cm.Set3(np.linspace(0, 1, len(unique_categories)))
            
            data_for_box = []
            labels_for_box = []
            
            for i, cat in enumerate(unique_categories):
                cat_data = df_final[df_final[categorical_column] == original_dtype.type(cat)][target_label].dropna()
                if len(cat_data) > 0:
                    ax1.hist(cat_data, bins=20, alpha=0.6, label=str(cat), color=colors[i])
                    data_for_box.append(cat_data)
                    labels_for_box.append(str(cat))
            
            ax1.set_title(f'Histogram - {target_label} (Kategorilere Göre)')
            ax1.legend()
            
            if data_for_box:
                ax2.boxplot(data_for_box, labels=labels_for_box)
                ax2.set_title(f'Box Plot - {target_label} (Kategorilere Göre)')
        else:
            data = filtered_df[target_label].dropna()
            if len(data) > 0:
                ax1.hist(data, bins=30, alpha=0.7, color='skyblue', edgecolor='black')
                ax1.set_title(f'Histogram - {target_label}')
                
                ax2.boxplot(data)
                ax2.set_title(f'Box Plot - {target_label}')
        
        ax1.set_xlabel(target_label)
        ax1.set_ylabel('Frekans')
        ax1.grid(True, alpha=0.3)
        
        ax2.set_ylabel(target_label)
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        return fig
    
    def create_seasonal_plots(self, filtered_df, target_label, category_name):
        """Mevsimsellik grafikleri oluşturur"""
        fig, (ax_month, ax_quarter) = plt.subplots(1, 2, figsize=FIGURE_SIZES['seasonal'])
        
        grouped_data = filtered_df[target_label]
        
        monthly_data = grouped_data.resample('M').mean()
        quarterly_data = grouped_data.resample('Q').mean()
        
        month_plot(monthly_data, ax=ax_month)
        ax_month.set_title(f'Aylık Mevsimsellik - {target_label} ({category_name})')

        quarter_plot(quarterly_data, ax=ax_quarter)
        ax_quarter.set_title(f'Çeyreklik Mevsimsellik - {target_label} ({category_name})')
        
        plt.tight_layout()
        return fig
    
    def create_seasonal_decomposition(self, filtered_df, target_label, category_name):
        """Mevsimsel ayrıştırma grafiği oluşturur"""
        grouped_data = filtered_df[target_label]
        decomposition = seasonal_decompose(grouped_data.dropna(), period=12)
        
        fig, (ax1, ax2, ax3, ax4) = plt.subplots(4, 1, figsize=FIGURE_SIZES['decomposition'])
        
        decomposition.observed.plot(ax=ax1)
        ax1.set_title(f'Ham Veri ({category_name})')
        ax1.set_ylabel(target_label)
        
        decomposition.trend.plot(ax=ax2)
        ax2.set_title('Trend')
        ax2.set_ylabel(target_label)
        
        decomposition.seasonal.plot(ax=ax3)
        ax3.set_title('Mevsimsellik')
        ax3.set_ylabel(target_label)
        
        decomposition.resid.plot(ax=ax4)
        ax4.set_title('Artık')
        ax4.set_ylabel(target_label)
        
        plt.tight_layout()
        return fig
    
    def create_acf_plot(self, filtered_df, target_label, category_name):
        """ACF grafiği oluşturur"""
        fig, ax = plt.subplots(figsize=FIGURE_SIZES['acf_pacf'])
        
        grouped_data = filtered_df[target_label]
        plot_acf(grouped_data.dropna(), ax=ax, 
                 title=f"Otomatik Korelasyon (ACF) - {target_label} ({category_name})")
        plt.tight_layout()
        
        return fig
    
    def create_pacf_plot(self, filtered_df, target_label, category_name):
        """PACF grafiği oluşturur"""
        fig, ax = plt.subplots(figsize=FIGURE_SIZES['acf_pacf'])
        
        grouped_data = filtered_df[target_label]
        plot_pacf(grouped_data.dropna(), ax=ax, method='ols', 
                  title=f"Kısmi Otomatik Korelasyon (PACF) - {target_label} ({category_name})")
        plt.tight_layout()
        
        return fig
    
    def create_outlier_plots(self, filtered_df, target_label, category_name, outliers_zscore):
        """Aykırı değer grafikleri oluşturur"""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=FIGURE_SIZES['outliers'])
        
        grouped_data = filtered_df[target_label]
        
        ax1.boxplot(grouped_data.dropna())
        ax1.set_title(f'Box Plot (IQR Yöntemi) - {category_name}')
        ax1.set_ylabel(target_label)
        
        ax2.scatter(range(len(grouped_data)), grouped_data, 
                    c=outliers_zscore, cmap='viridis', alpha=0.6)
        ax2.set_title(f'Z-Score Yöntemi - {category_name} (Kırmızı: Aykırı Değer)')
        ax2.set_xlabel('Gözlem')
        ax2.set_ylabel(target_label)
        
        plt.tight_layout()
        return fig
    
    def create_canvas(self, fig, parent):
        """Matplotlib figürünü Tkinter canvas'a dönüştürür"""
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        plt.close(fig)
        return canvas 