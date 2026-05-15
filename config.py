import customtkinter as ctk
import sys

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

# DPI awareness'ı başlangıçta ayarla
setup_dpi_awareness()

# CustomTkinter tema ayarları
ctk.set_appearance_mode("dark")  # "dark" veya "light"
ctk.set_default_color_theme("blue")  # "blue", "green", "dark-blue"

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
    'error': '#ef4444',
    'info': '#06b6d4',
    'purple': '#8b5cf6',
    'pink': '#ec4899',
    'orange': '#f97316',
    'yellow': '#eab308',
    'gray': '#6b7280',
    'gray_light': '#e5e7eb',
    'gray_dark': '#374151'
}

# CustomTkinter tema renkleri
CTK_COLORS = {
    'primary': ['#1e3a8a', '#3b82f6'],
    'secondary': ['#3b82f6', '#60a5fa'],
    'accent': ['#60a5fa', '#93c5fd'],
    'success': ['#10b981', '#34d399'],
    'warning': ['#f59e0b', '#fbbf24'],
    'error': ['#ef4444', '#f87171'],
    'info': ['#06b6d4', '#22d3ee'],
    'purple': ['#8b5cf6', '#a78bfa'],
    'pink': ['#ec4899', '#f472b6'],
    'orange': ['#f97316', '#fb923c'],
    'yellow': ['#eab308', '#facc15'],
    'gray': ['#6b7280', '#9ca3af'],
    'dark': ['#111827', '#1f2937'],
    'light': ['#f8fafc', '#f1f5f9'],
    'white': ['#ffffff', '#f8fafc']
}

# Kategorik sütun anahtar kelimeleri
CATEGORICAL_KEYWORDS = ['Store', 'Product', 'Item', 'Category', 'Region', 'City', 'Type', 'Brand', 'Location']

# Grafik ayarları
PLOT_STYLE = 'seaborn-v0_8-whitegrid'
FIGURE_FACECOLOR = COLORS['white']
AXES_FACECOLOR = COLORS['light']

# Uygulama ayarları
APP_TITLE = "📊 Zaman Serisi Analiz Uygulaması"
APP_VERSION = "2.0.0"
APP_WIDTH = 1400
APP_HEIGHT = 900

# Font ayarları
FONTS = {
    'title': ('Helvetica', 20, 'bold'),
    'subtitle': ('Helvetica', 16, 'bold'),
    'heading': ('Helvetica', 14, 'bold'),
    'body': ('Helvetica', 12),
    'small': ('Helvetica', 10),
    'code': ('Consolas', 11)
}

# Grafik boyutları
FIGURE_SIZES = {
    'small': (8, 5),
    'medium': (12, 6),
    'large': (14, 8),
    'wide': (16, 6),
    'tall': (10, 12)
}

# Analiz ayarları
ANALYSIS_CONFIG = {
    'default_frequency': 'D',
    'rolling_windows': [7, 30, 90],
    'lag_periods': [1, 7, 30],
    'seasonal_period': 12,
    'outlier_threshold': 1.5,
    'max_features': 10
} 