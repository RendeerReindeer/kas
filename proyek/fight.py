import csv
import os
import time
from datetime import datetime

# ====== Warna Terminal ======
RESET = "\033[0m"
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
BOLD = "\033[1m"

# ====== Data Awal (misalnya 30 siswa) ======
JUMLAH_SISWA = 36
kas_kelas = {}
data_terubah = False  # Menandakan apakah ada perubahan data yang belum disimpan
file_csv = None  # Akan di-set nanti saat load file CSV

# ====== Fungsi utilitas ======
def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")

def loading(text="Memproses"):
    print(YELLOW + text, end="", flush=True)
    for _ in range(3):
        print(".", end="", flush=True)
        time.sleep(0.3)
    print(RESET)

def input_int(prompt, error_message, valid_range=None):
    while True:
        try:
            value = int(input(prompt))
            if valid_range and value not in valid_range:
                print(RED + "❌ Pilihan tidak valid!" + RESET)
                continue
            return value
        except ValueError:
            print(RED + error_message + RESET)

def format_bulan(bulan):
    bulan = bulan.strip().lower()
    bulan_dict = {
        '1': 'Januari', '2': 'Februari', '3': 'Maret', '4': 'April', '5': 'Mei', '6': 'Juni',
        '7': 'Juli', '8': 'Agustus', '9': 'September', '10': 'Oktober', '11': 'November', '12': 'Desember',
        'jan': 'Januari', 'feb': 'Februari', 'mar': 'Maret', 'apr': 'April', 'mei': 'Mei', 'jun': 'Juni',
        'jul': 'Juli', 'agu': 'Agustus', 'sep': 'September', 'okt': 'Oktober', 'nov': 'November', 'des': 'Desember'
    }
    return bulan_dict.get(bulan, None)

# ====== Fungsi Membuat CSV Template Awal ======
def buat_csv_awal(file_csv):
    if not os.path.exists(file_csv):
        with open(file_csv, mode="w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["Absen", "Nama", "Bulan", "Tanggal", "Jumlah", "Status"])
            for absen in range(1, JUMLAH_SISWA + 1):
                writer.writerow([absen, f"Siswa {absen}", "", "", "", ""])
        print(GREEN + f"✅ File {file_csv} baru telah dibuat sebagai template awal." + RESET)
        time.sleep(1)

# ====== Fungsi Load CSV ======
def load_csv(file):
    global kas_kelas, data_terubah
    kas_kelas = {}
    if os.path.exists(file):
        with open(file, newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                absen = int(row['Absen'])
                nama = row['Nama']
                pembayaran = {}
                if row['Bulan']:
                    pembayaran[row['Bulan']] = {
                        "tanggal": row['Tanggal'],
                        "jumlah": float(row['Jumlah']),
                        "status": row['Status']
                    }
                kas_kelas[absen] = {
                    "nama": nama,
                    "pembayaran": pembayaran
                }
        print(GREEN + f"✅ File {file} berhasil di-load." + RESET)
    else:
        buat_csv_awal(file)
        load_csv(file)  # load ulang setelah buat template

# ====== Fungsi Input Pembayaran ======
def input_pembayaran():
    global data_terubah
    clear_screen()
    print(BOLD + CYAN + "=== INPUT PEMBAYARAN KAS ===" + RESET)
    absen = input_int("Masukkan nomor absen siswa: ", "Nomor absen tidak valid!", range(1, JUMLAH_SISWA + 1))
    
    bulan_input = input("Masukkan bulan pembayaran (1-12 atau nama bulan): ").strip().lower()
    bulan = format_bulan(bulan_input)
    if not bulan:
        print(RED + "❌ Nama bulan tidak valid!" + RESET)
        return
    
    tanggal = datetime.now().strftime("%Y-%m-%d")  # Ambil tanggal hari ini
    jumlah = float(input("Masukkan jumlah pembayaran: "))
    status = input("Masukkan status pembayaran (Lunas/Belum): ").capitalize()

    if bulan not in kas_kelas[absen]["pembayaran"]:
        kas_kelas[absen]["pembayaran"][bulan] = []
    
    # Menambahkan pembayaran ke bulan
    kas_kelas[absen]["pembayaran"][bulan].append({
        "tanggal": tanggal,
        "jumlah": jumlah,
        "status": status
    })
    
    data_terubah = True  # Tandai data berubah
    loading("Menyimpan data")
    print(GREEN + f"✅ Data pembayaran untuk Siswa {absen} bulan {bulan} berhasil disimpan!" + RESET)
    input(YELLOW + "\nTekan Enter untuk kembali ke menu..." + RESET)

# ====== Fungsi Export CSV ======
def export_csv(file_csv):
    global data_terubah
    clear_screen()
    with open(file_csv, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["Absen", "Nama", "Bulan", "Tanggal", "Jumlah", "Status"])
        for absen, data in kas_kelas.items():
            for bulan, pembayaran_list in data["pembayaran"].items():
                for pembayaran in pembayaran_list:
                    writer.writerow([absen, data["nama"], bulan, pembayaran["tanggal"], pembayaran["jumlah"], pembayaran["status"]])
    loading("Mengekspor data")
    print(GREEN + f"✅ Data berhasil diekspor ke {file_csv}" + RESET)
    data_terubah = False  # Tandai data sudah diekspor
    input(YELLOW + "\nTekan Enter untuk kembali ke menu..." + RESET)

# ====== Fungsi Konfirmasi Keluar ======
def konfirmasi_keluar():
    global data_terubah
    if data_terubah:
        konfirmasi = input(RED + "⚠️ Ada data yang belum disimpan. Apakah Anda yakin ingin keluar? (y/n): " + RESET)
        if konfirmasi.lower() != "y":
            return False
    return True

# ====== Fungsi Laporan Bulanan ======
def laporan_bulanan():
    clear_screen()
    bulan_input = input("Masukkan bulan yang ingin dilihat (1-12 atau nama bulan): ").strip().lower()
    bulan = format_bulan(bulan_input)
    if not bulan:
        print(RED + "❌ Nama bulan tidak valid!" + RESET)
        return
    
    total = 0
    print(BOLD + f"\n📘 LAPORAN PEMBAYARAN BULAN {bulan}" + RESET)
    print("-" * 50)
    print(f"{'Absen':<6}{'Nama':<20}{'Jumlah':<10}{'Status'}")
    print("-" * 50)

    for absen, data in kas_kelas.items():
        pembayaran = data["pembayaran"].get(bulan)
        if pembayaran:
            jumlah = sum(p["jumlah"] for p in pembayaran)
            status = "Lunas" if all(p["status"] == "Lunas" for p in pembayaran) else "Belum"
            total += jumlah
        else:
            jumlah = 0
            status = "Belum"
        warna = GREEN if status == "Lunas" else RED
        print(f"{absen:<6}{data['nama']:<20}{jumlah:<10}{warna}{status}{RESET}")

    print("-" * 50)
    print(f"Total Pembayaran: Rp{total:.0f}")
    input(YELLOW + "Tekan Enter untuk kembali ke menu..." + RESET)

# ====== Fungsi Cek Status Siswa ======
def cek_status_siswa():
    clear_screen()
    absen = input_int("Masukkan nomor absen siswa: ", "Nomor absen tidak valid!", range(1, JUMLAH_SISWA + 1))
    
    siswa = kas_kelas[absen]
    print(BOLD + f"\n📋 STATUS PEMBAYARAN Siswa {siswa['nama']}" + RESET)
    print("-" * 50)
    
    for bulan, pembayaran_list in siswa["pembayaran"].items():
        print(f"Bulan: {bulan}")
        for pembayaran in pembayaran_list:
            print(f"Tanggal: {pembayaran['tanggal']}, Jumlah: {pembayaran['jumlah']}, Status: {pembayaran['status']}")
    input(YELLOW + "Tekan Enter untuk kembali ke menu..." + RESET)

# ====== Menu Utama ======
def print_menu():
    print(BOLD + CYAN + "=" * 35 + RESET)
    print(BOLD + "     💰 APLIKASI KAS KELAS CLI     " + RESET)
    print(CYAN + "=" * 35 + RESET)

    if data_terubah:
        print(RED + "❌ Data belum diekspor!" + RESET)
    else:
        print(GREEN + "✔️ Data sudah diekspor." + RESET)

def main():
    global file_csv
    clear_screen()
    print_menu()

    file_csv = input("Masukkan nama file CSV kas kelas Anda (misal: kas_kelas.csv): ")
    load_csv(file_csv)

    while True:
        print_menu()
        print("[1] 💵 Input Pembayaran")
        print("[2] 📅 Lihat Laporan Bulanan")
        print("[3] 🔍 Cek Status Siswa")
        print("[4] 💾 Export Data ke CSV")
        print("[5] 🚪 Keluar")
        print("-" * 35)
        pilihan = input("Pilih menu (1-5): ")

        if pilihan == "1":
            input_pembayaran()
        elif pilihan == "2":
            laporan_bulanan()  # Fungsi laporan_bulanan() bisa kamu implementasikan
        elif pilihan == "3":
            cek_status_siswa()  # Fungsi cek_status_siswa() bisa kamu implementasikan
        elif pilihan == "4":
            export_csv(file_csv)
        elif pilihan == "5":
            if konfirmasi_keluar():
                print(GREEN + "👋 Terima kasih sudah menggunakan aplikasi kas kelas!" + RESET)
                time.sleep(1)
                break
        else:
            print(RED + "❌ Pilihan tidak valid! Coba lagi." + RESET)
            time.sleep(1)

if __name__ == "__main__":
    main()
