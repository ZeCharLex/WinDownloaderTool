import tkinter as tk
from tkinter import ttk, messagebox
import json
import webbrowser
import os

# İçe aktarılan kütüphanelerden eksik olanları ekleyin
try:
    from ttkthemes import ThemedStyle
    from ttkbootstrap import Style
    from PIL import Image, ImageTk
    # Bu kütüphaneler yoksa, çalışması için pip install ttkthemes ttkbootstrap pillow yapılması gerekir.
except ImportError:
    messagebox.showerror("Hata", "Gerekli kütüphaneler (ttkthemes, ttkbootstrap, pillow) kurulu değil. Lütfen pip install ttkthemes ttkbootstrap pillow komutunu çalıştırın.")
    exit()

# Veri dosyalarının yollarını tanımlama
DATA_FILE = "programs.json"
SETTINGS_FILE = "settings.json"
programs = []
settings = {}
selected_program = None

# JSON dosyasından verileri yükleme fonksiyonu
def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as file:
                return json.load(file)
        except (json.JSONDecodeError, FileNotFoundError):
            return []
    return []

# JSON dosyasına verileri kaydetme fonksiyonu
def save_data(data):
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)
    except IOError:
        messagebox.showerror("Hata", "Programlar dosyası kaydedilemedi.")

# JSON dosyasından ayarları yükleme fonksiyonu
def load_settings():
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8") as file:
                return json.load(file)
        except (json.JSONDecodeError, FileNotFoundError):
            return {}
    return {}

# JSON dosyasına ayarları kaydetme fonksiyonu
def save_settings(data):
    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)
    except IOError:
        messagebox.showerror("Hata", "Ayarlar dosyası kaydedilemedi.")

# Yeni bir program ekleme fonksiyonu
def add_program():
    name = name_entry.get().strip()
    link = link_entry.get().strip()
    password = password_entry.get().strip()

    if not name or not link:
        messagebox.showwarning("Uyarı", "Program adı ve indirme bağlantısı zorunludur.")
        return

    global programs
    programs.append({"name": name, "link": link, "password": password})
    save_data(programs)
    update_treeview()
    
    # Giriş alanlarını temizle ve ana görünümü göster
    name_entry.delete(0, tk.END)
    link_entry.delete(0, tk.END)
    password_entry.delete(0, tk.END)
    show_main_view()

# Seçili programı silme fonksiyonu
def delete_program():
    global programs
    selected_item = tree.selection()
    if not selected_item:
        messagebox.showwarning("Uyarı", "Lütfen silmek için bir program seçin.")
        return

    # Seçili öğenin dizinini al ve listeden sil
    item_index = tree.index(selected_item[0])
    del programs[item_index]
    save_data(programs)
    update_treeview()
    hide_info_panel()

# Seçili programın bağlantısını varsayılan tarayıcıda açma
def open_link():
    if not selected_program:
        return
    
    try:
        webbrowser.open(selected_program["link"])
    except webbrowser.Error:
        messagebox.showerror("Hata", "Tarayıcıda bağlantı açılamadı.")

# Bağlantıyı panoya kopyalama fonksiyonu
def copy_link_to_clipboard():
    if not selected_program:
        return
    
    root.clipboard_clear()
    root.clipboard_append(selected_program["link"])
    messagebox.showinfo("Başarılı", "Bağlantı panoya kopyalandı!")

# Şifreyi panoya kopyalama fonksiyonu
def copy_password_to_clipboard():
    if not selected_program:
        return

    password = selected_program["password"]
    if password:
        root.clipboard_clear()
        root.clipboard_append(password)
        messagebox.showinfo("Başarılı", "Şifre panoya kopyalandı!")
    else:
        messagebox.showwarning("Uyarı", "Seçilen programın şifresi yok.")

# Treeview widget'ını güncel program listesiyle yenileme
def update_treeview(search_query=""):
    for item in tree.get_children():
        tree.delete(item)

    query = search_query.lower()
    for program in programs:
        name = program["name"]
        if query in name.lower():
            tree.insert("", "end", values=(name,))

# Arama girişine göre treeview'ı filtreleme
def filter_treeview(event=None):
    search_query = search_entry.get().strip()
    update_treeview(search_query)

# Seçilen öğenin detaylarını gösterme
def on_tree_select(event=None):
    global selected_program
    selected_item = tree.selection()
    if not selected_item:
        hide_info_panel()
        return

    item_index = tree.index(selected_item[0])
    selected_program = programs[item_index]
    
    program_name_label.config(text=selected_program["name"])
    show_info_panel()

def show_info_panel():
    info_panel_frame.pack(fill=tk.BOTH, expand=True)

def hide_info_panel():
    global selected_program
    selected_program = None
    info_panel_frame.pack_forget()

def show_add_program_view():
    main_view_frame.pack_forget()
    settings_view_frame.pack_forget()
    add_program_view_frame.pack(fill=tk.BOTH, expand=True)

def show_settings_view():
    main_view_frame.pack_forget()
    add_program_view_frame.pack_forget()
    settings_view_frame.pack(fill=tk.BOTH, expand=True)

def show_main_view():
    add_program_view_frame.pack_forget()
    settings_view_frame.pack_forget()
    main_view_frame.pack(fill=tk.BOTH, expand=True)
    hide_info_panel()

# --- GUI Kurulumu ---
# Ana pencereyi oluşturma
root = tk.Tk()
root.title("Modern İndirme Yöneticisi")
root.geometry("800x600")
root.resizable(True, True)

# ttkbootstrap ile modern, koyu tema stilini uygulama
style = Style(theme='darkly')
style.configure("TFrame", background=style.colors.bg)
style.configure("TLabel", background=style.colors.bg, foreground=style.colors.fg)
style.configure("Treeview", background=style.colors.bg, foreground=style.colors.fg, fieldbackground=style.colors.bg, borderwidth=0)
style.configure("Treeview.Heading", background=style.colors.bg, foreground=style.colors.fg, borderwidth=0)
style.map("Treeview", background=[("selected", style.colors.info)])

# Kaydırma çubuğu stilini özelleştirme
style.configure("Vertical.TScrollbar",
    troughcolor="#333",  # Kaydırma çubuğunun arka plan rengi
    background="#555",   # Kaydırma çubuğu rengi
    arrowcolor="#e0e0e0",
    bordercolor="#333",
    relief="flat"
)
style.map("Vertical.TScrollbar",
    background=[('pressed', '#777'), ('active', '#666')]
)

# Ana container çerçevesi
container_frame = ttk.Frame(root, padding=20)
container_frame.pack(fill=tk.BOTH, expand=True)

# --- Ana Görünüm ---
main_view_frame = ttk.Frame(container_frame)

# Sol panel için PanedWindow
paned_window = ttk.PanedWindow(main_view_frame, orient=tk.HORIZONTAL)
paned_window.pack(fill=tk.BOTH, expand=True)

# Sol taraf (Program Listesi)
left_panel_frame = ttk.Frame(paned_window, style="TFrame")
paned_window.add(left_panel_frame, weight=1)

# Arama çerçevesi
search_frame = ttk.Frame(left_panel_frame)
search_frame.pack(fill=tk.X, pady=10)
search_entry = ttk.Entry(search_frame, style="TEntry")
search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
search_entry.bind("<KeyRelease>", filter_treeview)
search_label = ttk.Label(search_frame, text="Ara:")
search_label.pack(side=tk.LEFT)

# Treeview (Program Listesi)
tree_frame = ttk.Frame(left_panel_frame)
tree_frame.pack(fill=tk.BOTH, expand=True)
columns = ("Program Adı",)
tree = ttk.Treeview(tree_frame, columns=columns, show="headings")
tree.heading("Program Adı", text="Program Adı")
tree.column("Program Adı", width=250, anchor=tk.W)
tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
tree.bind("<<TreeviewSelect>>", on_tree_select)
scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview, style="Vertical.TScrollbar")
tree.configure(yscrollcommand=scrollbar.set)
scrollbar.pack(side="right", fill="y")

# Sol panel butonları
left_buttons_frame = ttk.Frame(left_panel_frame, style="TFrame")
left_buttons_frame.pack(fill=tk.X, pady=10)
add_new_button = ttk.Button(left_buttons_frame, text="Yeni Program Ekle", command=show_add_program_view, style="TButton")
add_new_button.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
settings_button = ttk.Button(left_buttons_frame, text="Ayarlar", command=show_settings_view, style="TButton")
settings_button.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)

# Sağ taraf (Bilgi Paneli)
info_panel_frame = ttk.Frame(paned_window, width=300, style="TFrame")
paned_window.add(info_panel_frame, weight=0)

program_name_label = ttk.Label(info_panel_frame, text="Program Seçin", font=("Helvetica", 14, "bold"), wraplength=280)
program_name_label.pack(pady=20, fill=tk.X, anchor="center")

# Bilgi paneli butonları
info_buttons_frame = ttk.Frame(info_panel_frame, style="TFrame")
info_buttons_frame.pack(fill=tk.X, padx=10, pady=10)
download_button = ttk.Button(info_buttons_frame, text="İndir", command=open_link, style="TButton")
download_button.pack(pady=5, fill=tk.X)
copy_link_button = ttk.Button(info_buttons_frame, text="Bağlantıyı Kopyala", command=copy_link_to_clipboard, style="TButton")
copy_link_button.pack(pady=5, fill=tk.X)
copy_password_button = ttk.Button(info_buttons_frame, text="Şifreyi Kopyala", command=copy_password_to_clipboard, style="TButton")
copy_password_button.pack(pady=5, fill=tk.X)
delete_button = ttk.Button(info_buttons_frame, text="Sil", command=delete_program, style="danger.TButton")
delete_button.pack(pady=5, fill=tk.X)

# --- Program Ekleme Görünümü ---
add_program_view_frame = ttk.Frame(container_frame, style="TFrame")
add_title_label = ttk.Label(add_program_view_frame, text="Yeni Program Ekle", font=("Helvetica", 18, "bold"))
add_title_label.pack(pady=20)
add_fields_frame = ttk.Frame(add_program_view_frame, style="TFrame")
add_fields_frame.pack(pady=10)
name_label = ttk.Label(add_fields_frame, text="Program Adı:")
name_label.grid(row=0, column=0, padx=5, pady=5, sticky="w")
name_entry = ttk.Entry(add_fields_frame, style="TEntry")
name_entry.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
link_label = ttk.Label(add_fields_frame, text="Bağlantı:")
link_label.grid(row=1, column=0, padx=5, pady=5, sticky="w")
link_entry = ttk.Entry(add_fields_frame, style="TEntry")
link_entry.grid(row=1, column=1, padx=5, pady=5, sticky="ew")
password_label = ttk.Label(add_fields_frame, text="Şifre (Opsiyonel):")
password_label.grid(row=2, column=0, padx=5, pady=5, sticky="w")
password_entry = ttk.Entry(add_fields_frame, style="TEntry")
password_entry.grid(row=2, column=1, padx=5, pady=5, sticky="ew")
add_fields_frame.grid_columnconfigure(1, weight=1)
add_buttons_frame = ttk.Frame(add_program_view_frame, style="TFrame")
add_buttons_frame.pack(pady=20)
add_button = ttk.Button(add_buttons_frame, text="Ekle", command=add_program, style="success.TButton")
add_button.pack(side=tk.LEFT, padx=5)
cancel_button = ttk.Button(add_buttons_frame, text="Vazgeç", command=show_main_view, style="danger.TButton")
cancel_button.pack(side=tk.LEFT, padx=5)

# --- Ayarlar Görünümü ---
settings_view_frame = ttk.Frame(container_frame, style="TFrame")
settings_title_label = ttk.Label(settings_view_frame, text="Ayarlar", font=("Helvetica", 18, "bold"))
settings_title_label.pack(pady=20)
settings_label = ttk.Label(settings_view_frame, text="Ayarlar bu alanda yer alacaktır.")
settings_label.pack(pady=10)
settings_back_button = ttk.Button(settings_view_frame, text="Geri", command=show_main_view, style="info.TButton")
settings_back_button.pack(pady=20)

# Başlangıçta mevcut verileri yükleme
programs = load_data()
settings = load_settings()
update_treeview()

# Uygulamayı ana görünümle başlatma
show_main_view()

# Uygulamayı çalıştırma
root.mainloop()
