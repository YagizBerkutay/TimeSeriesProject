import tkinter as tk
from tkinter import ttk, messagebox
from config import COLORS, FREQUENCY_OPTIONS

class FrequencyDialog:
    """Frekans seçimi için dialog penceresi"""
    
    def __init__(self, root):
        self.root = root
        self.selected_freq = None
        
    def show(self):
        """Dialog'u gösterir ve seçilen frekansı döndürür"""
        dialog = tk.Toplevel(self.root)
        dialog.title("⏰ Frekans Seçimi")
        dialog.geometry("450x400")
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.configure(bg=COLORS['light'])
        
        # Pencereyi merkeze yerleştir
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (450 // 2)
        y = (dialog.winfo_screenheight() // 2) - (400 // 2)
        dialog.geometry(f"450x400+{x}+{y}")
        
        # Başlık
        title_frame = tk.Frame(dialog, bg=COLORS['primary'], height=60)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)
        
        title_label = tk.Label(title_frame, text="⏰ Zaman Frekansı Seçimi", 
                                font=("Helvetica", 16, "bold"), 
                                fg=COLORS['white'], bg=COLORS['primary'])
        title_label.pack(expand=True)
        
        # İçerik
        content_frame = tk.Frame(dialog, bg=COLORS['white'])
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        desc_label = tk.Label(content_frame, text="Verinizin zaman frekansını seçin:", 
                                font=("Helvetica", 12, "bold"), 
                                fg=COLORS['dark'], bg=COLORS['white'])
        desc_label.pack(pady=(0, 20))
        
        # Radio butonlar
        radio_frame = tk.Frame(content_frame, bg=COLORS['white'])
        radio_frame.pack(fill=tk.BOTH, expand=True)
        
        selected_freq = tk.StringVar(value='D')
        
        for key, value in FREQUENCY_OPTIONS.items():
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
        
        # Butonlar
        button_frame = tk.Frame(content_frame, bg=COLORS['white'])
        button_frame.pack(fill=tk.X, pady=(20, 0))
        
        def confirm():
            self.selected_freq = selected_freq.get()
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
        
        return self.selected_freq

class BaseFrame:
    """Temel frame sınıfı"""
    
    def __init__(self, parent, bg=COLORS['white']):
        self.frame = tk.Frame(parent, bg=bg)
        
    def pack(self, **kwargs):
        return self.frame.pack(**kwargs)
        
    def pack_forget(self):
        return self.frame.pack_forget()

class SectionFrame(BaseFrame):
    """Bölüm frame'i"""
    
    def __init__(self, parent, title, bg=COLORS['light']):
        super().__init__(parent, bg)
        self.frame.configure(relief=tk.RAISED, bd=1)
        
        # Başlık
        section_title = tk.Label(self.frame, text=title, 
                                 font=("Helvetica", 12, "bold"), 
                                 fg=COLORS['primary'], bg=bg)
        section_title.pack(pady=8)

class ButtonFactory:
    """Buton oluşturucu sınıf"""
    
    @staticmethod
    def create_button(parent, text, command, **kwargs):
        """Standart buton oluşturur"""
        default_kwargs = {
            'font': ("Helvetica", 10),
            'bg': COLORS['white'],
            'fg': COLORS['dark'],
            'relief': tk.FLAT,
            'bd': 1,
            'padx': 15,
            'pady': 6,
            'cursor': "hand2",
            'anchor': tk.W
        }
        default_kwargs.update(kwargs)
        
        button = tk.Button(parent, text=text, command=command, **default_kwargs)
        
        # Hover efektleri
        button.bind("<Enter>", lambda e, b=button: b.configure(bg=COLORS['accent'], fg=COLORS['white']))
        button.bind("<Leave>", lambda e, b=button: b.configure(bg=COLORS['white'], fg=COLORS['dark']))
        
        return button

class TextDisplay:
    """Metin gösterimi için yardımcı sınıf"""
    
    @staticmethod
    def create_text_widget(parent, text, font_size=10, height=None):
        """Metin widget'ı oluşturur"""
        text_frame = tk.Frame(parent, bg=COLORS['light'], relief=tk.RAISED, bd=1)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        text_widget = tk.Text(text_frame, wrap=tk.WORD, 
                              font=("Consolas", font_size),
                              bg=COLORS['white'], fg=COLORS['dark'],
                              relief=tk.FLAT, bd=0,
                              padx=15, pady=15)
        
        if height:
            text_widget.configure(height=height)
            
        text_widget.pack(fill=tk.BOTH, expand=True)
        text_widget.insert(tk.END, text)
        text_widget.config(state=tk.DISABLED)
        
        return text_widget

class ErrorHandler:
    """Hata işleme sınıfı"""
    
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