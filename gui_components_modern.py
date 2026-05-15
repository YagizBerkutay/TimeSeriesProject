import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
import sys
import os
from config import COLORS, FONTS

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

class ModernFrequencyDialog:
    """Modern CustomTkinter tabanlı frekans seçimi dialog'u"""
    
    def __init__(self, parent):
        self.parent = parent
        self.result = None
        
        self.freq_options = {
            'D': 'Günlük',
            'W': 'Haftalık', 
            'M': 'Aylık',
            'Q': 'Çeyreklik',
            'Y': 'Yıllık',
            'H': 'Saatlik',
            'T': 'Dakikalık',
            'S': 'Saniyelik'
        }

    def show(self):
        """Dialog'u gösterir ve seçilen frekansı döndürür"""
        # DPI awareness ayarla
        setup_dpi_awareness()
        
        # Dialog penceresi oluştur
        self.dialog = ctk.CTkToplevel(self.parent)
        self.dialog.title("⏰ Frekans Seçimi")
        
        # Responsive boyutlandırma
        screen_width = self.dialog.winfo_screenwidth()
        screen_height = self.dialog.winfo_screenheight()
        
        dialog_width = min(450, screen_width - 100)
        dialog_height = min(550, screen_height - 100)
        
        self.dialog.geometry(f"{dialog_width}x{dialog_height}")
        self.dialog.resizable(False, False)
        
        # Modal dialog yap
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        
        # Pencereyi ortala
        self.center_window(dialog_width, dialog_height)
        
        # UI bileşenlerini oluştur
        self.create_widgets()
        
        # Klavye kısayolları
        self.dialog.bind('<Return>', lambda e: self.confirm())
        self.dialog.bind('<Escape>', lambda e: self.cancel())
        
        # Dialog'u göster ve bekle
        self.dialog.focus_set()
        self.dialog.wait_window()
        
        return self.result

    def center_window(self, width, height):
        """Pencereyi ekranın ortasına yerleştirir"""
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (height // 2)
        self.dialog.geometry(f"{width}x{height}+{x}+{y}")

    def create_widgets(self):
        """UI bileşenlerini oluşturur - responsive"""
        # Ana container
        main_frame = ctk.CTkFrame(self.dialog)
        main_frame.pack(fill="both", expand=True, padx=15, pady=15)
        
        # Başlık
        title_label = ctk.CTkLabel(main_frame, text="⏰ Zaman Frekansı Seçimi", 
                                   font=ctk.CTkFont(size=18, weight="bold"))
        title_label.pack(pady=(15, 10))
        
        # Açıklama
        desc_label = ctk.CTkLabel(main_frame, text="Verinizin zaman frekansını seçin:", 
                                  font=ctk.CTkFont(size=13))
        desc_label.pack(pady=(0, 15))
        
        # Frekans seçenekleri
        self.create_frequency_options(main_frame)
        
        # Butonlar
        self.create_buttons(main_frame)

    def create_frequency_options(self, parent):
        """Frekans seçeneklerini oluşturur - responsive"""
        options_frame = ctk.CTkFrame(parent)
        options_frame.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        
        self.freq_var = ctk.StringVar(value='D')
        
        for i, (key, value) in enumerate(self.freq_options.items()):
            radio_btn = ctk.CTkRadioButton(options_frame, 
                                          text=f"{key} - {value}",
                                          variable=self.freq_var,
                                          value=key,
                                          font=ctk.CTkFont(size=11))
            radio_btn.pack(anchor="w", padx=15, pady=3)

    def create_buttons(self, parent):
        """Butonları oluşturur - responsive"""
        button_frame = ctk.CTkFrame(parent)
        button_frame.pack(fill="x", pady=(0, 15))
        
        # İptal butonu
        cancel_btn = ctk.CTkButton(button_frame, text="❌ İptal", 
                                   command=self.cancel,
                                   font=ctk.CTkFont(size=13, weight="bold"),
                                   fg_color="red",
                                   height=35)
        cancel_btn.pack(side="left", padx=(15, 8), pady=15, fill="x", expand=True)
        
        # Onay butonu
        confirm_btn = ctk.CTkButton(button_frame, text="✅ Onayla", 
                                    command=self.confirm,
                                    font=ctk.CTkFont(size=13, weight="bold"),
                                    fg_color="green",
                                    height=35)
        confirm_btn.pack(side="right", padx=(8, 15), pady=15, fill="x", expand=True)

    def confirm(self):
        """Onaylama işlemi"""
        self.result = self.freq_var.get()
        self.dialog.destroy()

    def cancel(self):
        """İptal işlemi"""
        self.result = None
        self.dialog.destroy()

class ModernErrorHandler:
    """Modern hata yönetimi sınıfı"""
    
    @staticmethod
    def show_error(title, message):
        """Hata mesajı gösterir"""
        messagebox.showerror(title, message)
    
    @staticmethod
    def show_warning(title, message):
        """Uyarı mesajı gösterir"""
        messagebox.showwarning(title, message)
    
    @staticmethod
    def show_info(title, message):
        """Bilgi mesajı gösterir"""
        messagebox.showinfo(title, message)
    
    @staticmethod
    def ask_yes_no(title, message):
        """Evet/Hayır sorusu sorar"""
        return messagebox.askyesno(title, message)

class ModernProgressDialog:
    """Modern ilerleme dialog'u - responsive"""
    
    def __init__(self, parent, title="İşlem Devam Ediyor"):
        self.parent = parent
        self.title = title
        self.dialog = None
        self.progress_bar = None
        self.status_label = None

    def show(self):
        """İlerleme dialog'unu gösterir - responsive"""
        # DPI awareness ayarla
        setup_dpi_awareness()
        
        self.dialog = ctk.CTkToplevel(self.parent)
        self.dialog.title(self.title)
        
        # Responsive boyutlandırma
        screen_width = self.dialog.winfo_screenwidth()
        screen_height = self.dialog.winfo_screenheight()
        
        dialog_width = min(380, screen_width - 100)
        dialog_height = min(130, screen_height - 100)
        
        self.dialog.geometry(f"{dialog_width}x{dialog_height}")
        self.dialog.resizable(False, False)
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        
        # Pencereyi ortala
        x = (screen_width - dialog_width) // 2
        y = (screen_height - dialog_height) // 2
        self.dialog.geometry(f"{dialog_width}x{dialog_height}+{x}+{y}")
        
        # UI bileşenleri
        main_frame = ctk.CTkFrame(self.dialog)
        main_frame.pack(fill="both", expand=True, padx=15, pady=15)
        
        self.status_label = ctk.CTkLabel(main_frame, text="İşlem başlatılıyor...", 
                                         font=ctk.CTkFont(size=13))
        self.status_label.pack(pady=(0, 15))
        
        self.progress_bar = ctk.CTkProgressBar(main_frame)
        self.progress_bar.pack(fill="x", pady=(0, 15))
        self.progress_bar.set(0)
        
        self.dialog.focus_set()

    def update_progress(self, value, status_text=None):
        """İlerleme çubuğunu günceller"""
        if self.progress_bar:
            self.progress_bar.set(value)
        if status_text and self.status_label:
            self.status_label.configure(text=status_text)
        self.dialog.update()

    def close(self):
        """Dialog'u kapatır"""
        if self.dialog:
            self.dialog.destroy()

class ModernSettingsDialog:
    """Modern ayarlar dialog'u - responsive"""
    
    def __init__(self, parent):
        self.parent = parent
        self.result = {}

    def show(self):
        """Ayarlar dialog'unu gösterir - responsive"""
        # DPI awareness ayarla
        setup_dpi_awareness()
        
        self.dialog = ctk.CTkToplevel(self.parent)
        self.dialog.title("⚙️ Analiz Ayarları")
        
        # Responsive boyutlandırma
        screen_width = self.dialog.winfo_screenwidth()
        screen_height = self.dialog.winfo_screenheight()
        
        dialog_width = min(550, screen_width - 100)
        dialog_height = min(450, screen_height - 100)
        
        self.dialog.geometry(f"{dialog_width}x{dialog_height}")
        self.dialog.resizable(False, False)
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        
        # Pencereyi ortala
        x = (screen_width - dialog_width) // 2
        y = (screen_height - dialog_height) // 2
        self.dialog.geometry(f"{dialog_width}x{dialog_height}+{x}+{y}")
        
        # UI bileşenleri
        self.create_widgets()
        
        # Klavye kısayolları
        self.dialog.bind('<Return>', lambda e: self.confirm())
        self.dialog.bind('<Escape>', lambda e: self.cancel())
        
        self.dialog.focus_set()
        self.dialog.wait_window()
        
        return self.result

    def create_widgets(self):
        """UI bileşenlerini oluşturur - responsive"""
        main_frame = ctk.CTkFrame(self.dialog)
        main_frame.pack(fill="both", expand=True, padx=15, pady=15)
        
        # Başlık
        title_label = ctk.CTkLabel(main_frame, text="⚙️ Analiz Ayarları", 
                                   font=ctk.CTkFont(size=18, weight="bold"))
        title_label.pack(pady=(15, 25))
        
        # Ayarlar
        self.create_settings(main_frame)
        
        # Butonlar
        self.create_buttons(main_frame)

    def create_settings(self, parent):
        """Ayar seçeneklerini oluşturur - responsive"""
        settings_frame = ctk.CTkFrame(parent)
        settings_frame.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        
        # Grafik boyutu
        size_label = ctk.CTkLabel(settings_frame, text="Grafik Boyutu:", 
                                  font=ctk.CTkFont(size=13, weight="bold"))
        size_label.pack(anchor="w", padx=15, pady=(15, 5))
        
        self.size_var = ctk.StringVar(value="medium")
        size_combo = ctk.CTkComboBox(settings_frame, 
                                     values=["small", "medium", "large", "wide", "tall"],
                                     variable=self.size_var,
                                     height=30)
        size_combo.pack(anchor="w", padx=15, pady=(0, 15))
        
        # Hareketli ortalama pencereleri
        window_label = ctk.CTkLabel(settings_frame, text="Hareketli Ortalama Pencereleri:", 
                                    font=ctk.CTkFont(size=13, weight="bold"))
        window_label.pack(anchor="w", padx=15, pady=(15, 5))
        
        self.window_entry = ctk.CTkEntry(settings_frame, placeholder_text="7, 30, 90", height=30)
        self.window_entry.pack(anchor="w", padx=15, pady=(0, 15))
        
        # Mevsimsel periyot
        period_label = ctk.CTkLabel(settings_frame, text="Mevsimsel Periyot:", 
                                    font=ctk.CTkFont(size=13, weight="bold"))
        period_label.pack(anchor="w", padx=15, pady=(15, 5))
        
        self.period_entry = ctk.CTkEntry(settings_frame, placeholder_text="12", height=30)
        self.period_entry.pack(anchor="w", padx=15, pady=(0, 15))

    def create_buttons(self, parent):
        """Butonları oluşturur - responsive"""
        button_frame = ctk.CTkFrame(parent)
        button_frame.pack(fill="x", pady=(0, 15))
        
        # Varsayılan butonu
        default_btn = ctk.CTkButton(button_frame, text="🔄 Varsayılan", 
                                    command=self.set_defaults,
                                    font=ctk.CTkFont(size=11),
                                    height=32)
        default_btn.pack(side="left", padx=(15, 8), pady=15, fill="x", expand=True)
        
        # İptal butonu
        cancel_btn = ctk.CTkButton(button_frame, text="❌ İptal", 
                                   command=self.cancel,
                                   font=ctk.CTkFont(size=11),
                                   fg_color="red",
                                   height=32)
        cancel_btn.pack(side="left", padx=8, pady=15, fill="x", expand=True)
        
        # Kaydet butonu
        save_btn = ctk.CTkButton(button_frame, text="💾 Kaydet", 
                                 command=self.confirm,
                                 font=ctk.CTkFont(size=11),
                                 fg_color="green",
                                 height=32)
        save_btn.pack(side="right", padx=(8, 15), pady=15, fill="x", expand=True)

    def set_defaults(self):
        """Varsayılan ayarları yükler"""
        self.size_var.set("medium")
        self.window_entry.delete(0, "end")
        self.window_entry.insert(0, "7, 30, 90")
        self.period_entry.delete(0, "end")
        self.period_entry.insert(0, "12")

    def confirm(self):
        """Ayarları kaydeder"""
        try:
            self.result = {
                'figure_size': self.size_var.get(),
                'rolling_windows': [int(x.strip()) for x in self.window_entry.get().split(',')],
                'seasonal_period': int(self.period_entry.get())
            }
            self.dialog.destroy()
        except ValueError:
            ModernErrorHandler.show_error("Hata", "Lütfen geçerli sayısal değerler girin.")

    def cancel(self):
        """İptal eder"""
        self.result = {}
        self.dialog.destroy()

# Backward compatibility aliases
FrequencyDialog = ModernFrequencyDialog
ErrorHandler = ModernErrorHandler
ProgressDialog = ModernProgressDialog
SettingsDialog = ModernSettingsDialog 