import tkinter as tk
from tkinter import filedialog, scrolledtext, ttk, messagebox
from collections import Counter
import time
import math
import os
from docx import Document
import pdfplumber
import matplotlib.pyplot as plt

# --- 1. Fungsi Logika Inti ---

class Node:
    """Node untuk representasi pohon Huffman."""
    def __init__(self, kar, frek):
        self.kar = kar
        self.frek = frek
        self.kiri = None
        self.kanan = None

def bangun_tree(kar_frek):
    """Membangun pohon Huffman dari frekuensi karakter."""
    nodes = [Node(kar, frek) for kar, frek in kar_frek.items()]
    while len(nodes) > 1:
        nodes = sorted(nodes, key=lambda x: x.frek)
        kiri = nodes.pop(0)
        kanan = nodes.pop(0)
        node_baru = Node(None, kiri.frek + kanan.frek)
        node_baru.kiri = kiri
        node_baru.kanan = kanan
        nodes.append(node_baru)
    return nodes[0] if nodes else None

def buat_kode(node, angka="", kode=None):
    """Membuat kode biner Huffman secara rekursif dari pohon."""
    if kode is None:
        kode = {}
    if node is None:
        return {}
    if node.kar is not None:
        # Jika hanya ada 1 karakter, berikan kode "0"
        kode[node.kar] = angka or "0"
    
    buat_kode(node.kiri, angka + "0", kode)
    buat_kode(node.kanan, angka + "1", kode)
    return kode

# --- 2. Fungsi Perhitungan Statistik ---

def acl(kode, kar_frek, total_kar):
    """Menghitung Average Codeword Length (ACL)."""
    average = sum(len(kode[kar]) * (frek / total_kar) for kar, frek in kar_frek.items())
    return average

def entropi(kar_frek, total_kar):
    """Menghitung Entropi Shannon."""
    if total_kar == 0: return 0
    entropy = -sum((frek / total_kar) * math.log2(frek / total_kar) for frek in kar_frek.values())
    return entropy

def huffman_stats(teks):
    """Fungsi utama untuk menghitung semua statistik dari teks input."""
    waktu_mulai = time.time()
    kar_frek = Counter(teks)
    total_kar = sum(kar_frek.values())
    
    tree = bangun_tree(kar_frek)
    kode = buat_kode(tree)
    
    # Perhitungan Parameter
    average = acl(kode, kar_frek, total_kar)
    entropy_val = entropi(kar_frek, total_kar)
    efisiensi = (entropy_val / average) * 100 
    waktu_proses = time.time() - waktu_mulai
    
    return {
        "kar_frek": kar_frek,
        "total_kar": total_kar,
        "tree": tree,
        "kode": kode,
        "average": average,
        "entropy": entropy_val,
        "efisiensi": efisiensi,
        "waktu_proses": waktu_proses
    }

# --- 3. Fungsi Handler dan Visualisasi ---

def buka_file_handler(filepath):
    """Membaca konten file berdasarkan ekstensinya dengan penanganan error menggunakan pdfplumber untuk PDF."""
    try:
        if filepath.endswith('.txt'):
            with open(filepath, 'r', encoding='utf-8') as file:
                return file.read()
        elif filepath.endswith('.docx'):
            doc = Document(filepath)
            return '\n'.join(p.text for p in doc.paragraphs)
        elif filepath.endswith('.pdf'):
            # Membuka PDF menggunakan pdfplumber
            teks_halaman = []
            with pdfplumber.open(filepath) as pdf:
                for page in pdf.pages:
                    teks_halaman.append(page.extract_text() or '')
            return '\n'.join(teks_halaman)
    except Exception as e:
        messagebox.showerror("Error Membaca File", f"Gagal membuka file: {filepath}\n\nError: {e}")
        return None
    return ""

def proses_dan_tampilkan(teks, app_instance):
    """Memproses teks dan memperbarui seluruh elemen GUI."""
    if not teks:
        messagebox.showwarning("Input Kosong", "Silakan masukkan teks atau buka file terlebih dahulu.")
        return

    stats = huffman_stats(teks)
    sortir_frek = sorted(stats["kar_frek"].items(), key=lambda x: x[1], reverse=True)
    
    # Update area output
    app_instance.output_teks.config(state=tk.NORMAL)
    app_instance.output_teks.delete(1.0, tk.END)
    
    for kar, frek in sortir_frek:
        prob = frek / stats["total_kar"] if stats["total_kar"] > 0 else 0
        kode_biner = stats['kode'].get(kar, 'N/A')
        app_instance.output_teks.insert(tk.END, f"'{kar}': {frek:<5} | Prob: {prob:.8f} | Biner: {kode_biner}\n")
    
    app_instance.output_teks.config(state=tk.DISABLED)

    # Update label statistik menggunakan StringVar
    app_instance.stat_vars["acl"].set(f"{stats['average']:.2f}")
    app_instance.stat_vars["entropi"].set(f"{stats['entropy']:.2f}")
    app_instance.stat_vars["efisiensi"].set(f"{stats['efisiensi']:.2f}%")
    app_instance.stat_vars["total_kar"].set(f"{stats['total_kar']:,}")
    app_instance.stat_vars["waktu"].set(f"{stats['waktu_proses']:.4f} detik")

    # Visualisasi tree
    visualisasi_tree(stats["tree"])

def visualisasi_tree(root):
    """Menggambar pohon Huffman menggunakan Matplotlib."""
    if root is None:
        messagebox.showinfo("Visualisasi", "Pohon Huffman kosong, tidak bisa divisualisasikan.")
        return
        
    fig, ax = plt.subplots(figsize=(10, 7))
    fig.canvas.manager.set_window_title('Huffman Tree')
    ax.axis('off')
    
    def plot_node(node, x, y, dx):
        if node is not None:
            char_display = f"{node.kar}" if node.kar else f""
            ax.text(x, y, char_display, ha="center", va="center", bbox=dict(facecolor='white', edgecolor='black', boxstyle='round,pad=0.4'), fontsize=14)
            
            if node.kiri:
                nx, ny = x - dx, y - 1.5
                ax.plot([x, nx], [y, ny], color="skyblue", linestyle="-")
                ax.text((x + nx) / 2, (y + ny) / 2 + 0.1, '0', ha='center', va='center', fontsize=12, color='black')
                plot_node(node.kiri, nx, ny, dx / 2)
                
            if node.kanan:
                nx, ny = x + dx, y - 1.5
                ax.plot([x, nx], [y, ny], color="skyblue", linestyle="-")
                ax.text((x + nx) / 2, (y + ny) / 2 + 0.1, '1', ha='center', va='center', fontsize=12, color='black')
                plot_node(node.kanan, nx, ny, dx / 2)

    plot_node(root, x=0, y=0, dx=4)
    plt.title("Huffman Tree", fontsize=16)
    plt.show()

# --- 4. GUI ---

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Huffman")
        self.geometry("900x550")
        self.config(bg='#F0F0F0')
        self.create_widgets()

    def create_widgets(self):
        # Frame Utama
        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Frame Kiri (Input)
        input_frame = ttk.LabelFrame(main_frame, text="Input Data", padding="10")
        input_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        file_button = ttk.Button(input_frame, text="Buka File (.txt, .docx, .pdf)", command=self.buka_file_aksi)
        file_button.pack(fill=tk.X, pady=(0, 5))
        self.labelfile = ttk.Label(input_frame, text="Tidak ada file yang dipilih.", wraplength=300)
        self.labelfile.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(input_frame, text="Masukkan Teks Manual:").pack(fill=tk.X, anchor="w")
        self.text_manual = scrolledtext.ScrolledText(input_frame, wrap=tk.WORD, height=8, width=40)
        self.text_manual.pack(fill=tk.BOTH, expand=True, pady=(5, 10))
        process_button = ttk.Button(input_frame, text="Proses Teks Manual", command=self.input_manual_aksi)
        process_button.pack(fill=tk.X)

        # Frame Kanan (Output)
        output_frame = ttk.LabelFrame(main_frame, text="Hasil Analisis", padding="10")
        output_frame.grid(row=0, column=1, sticky="nsew")

        self.output_teks = scrolledtext.ScrolledText(output_frame, wrap=tk.WORD, height=10, width=50, state=tk.DISABLED, font=("Courier New", 9))
        self.output_teks.pack(fill=tk.BOTH, expand=True)

        # Frame Bawah (Statistik)
        stats_frame = ttk.LabelFrame(main_frame, text="Parameter Kinerja", padding="10")
        stats_frame.grid(row=1, column=0, columnspan=2, sticky="nsew", pady=(10, 0))
        
        self.stat_vars = {
            "acl": tk.StringVar(value="-"), "entropi": tk.StringVar(value="-"),
            "efisiensi": tk.StringVar(value="-"), "total_kar": tk.StringVar(value="-"),
            "waktu": tk.StringVar(value="-")
        }
        
        headers = ["ACL", "Entropi", "Efisiensi", "Total Karakter", "Waktu Proses"]
        keys = ["acl", "entropi", "efisiensi", "total_kar", "waktu"]

        for i, (header, key) in enumerate(zip(headers, keys)):
            stats_frame.columnconfigure(i, weight=1)
            
            header_label = ttk.Label(stats_frame, text=header, font=("", 10, "bold"), anchor="center")
            header_label.grid(row=0, column=i, pady=(0,5), sticky="ew")
            
            value_label = ttk.Label(stats_frame, textvariable=self.stat_vars[key], anchor="center", background="white", relief="sunken", padding=5)
            value_label.grid(row=1, column=i, sticky="ew", padx=2)

        main_frame.columnconfigure(0, weight=1, minsize=350)
        main_frame.columnconfigure(1, weight=1, minsize=450)
        main_frame.rowconfigure(0, weight=1)

    def buka_file_aksi(self):
        filepath = filedialog.askopenfilename(filetypes=[
            ("Semua File Didukung", "*.txt *.docx *.pdf"),
            ("File Teks", "*.txt"), 
            ("File Word", "*.docx"), 
            ("File PDF", "*.pdf")
        ])
        if filepath:
            teks = buka_file_handler(filepath)
            if teks is not None:
                self.labelfile.config(text=os.path.basename(filepath))
                self.text_manual.delete(1.0, tk.END)
                self.text_manual.insert(tk.END, teks)
                proses_dan_tampilkan(teks, self)
        else:
            self.labelfile.config(text="Tidak ada file yang dipilih.")
            
    def input_manual_aksi(self):
        teks = self.text_manual.get("1.0", tk.END).strip()
        self.labelfile.config(text="Input dari teks manual.")
        proses_dan_tampilkan(teks, self)

# --- 5. Jalankan Aplikasi ---
if __name__ == "__main__":
    app = App()
    app.mainloop()