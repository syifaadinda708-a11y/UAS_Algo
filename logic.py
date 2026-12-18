"""Logika program gaya terminal. Setiap 'input()' diganti 'yield prompt'
supaya bisa dipakai di UI Android (tidak ada blocking input)."""


def ask(prompt):
    teks = yield prompt
    return teks.strip()


# ---------- util ----------
def input_int(out, prompt, mn, mx):
    while True:
        s = yield from ask(prompt)
        try:
            n = int(s)
            if mn <= n <= mx:
                return n
            out(f"  [!] Nilai harus antara {mn} dan {mx}.")
        except ValueError:
            out("  [!] Input harus berupa bilangan bulat.")


def input_angka(out, prompt):
    while True:
        s = yield from ask(prompt)
        try:
            return float(s.replace(",", "."))
        except ValueError:
            out("  [!] Input harus berupa angka.")


def input_teks(out, prompt):
    while True:
        s = yield from ask(prompt)
        if s:
            return s
        out("  [!] Tidak boleh kosong.")


def input_positif(out, prompt):
    while True:
        s = yield from ask(prompt)
        try:
            n = int(s)
            if n > 0:
                return n
            out("  [!] Nilai harus lebih dari 0.")
        except ValueError:
            out("  [!] Input harus berupa bilangan bulat.")


def rupiah(angka):
    return "Rp" + f"{angka:,}".replace(",", ".")


# ---------- SOAL 1: matriks ----------
def isi_matriks(out):
    baris = yield from input_int(out, "Masukkan jumlah baris (1-5): ", 1, 5)
    kolom = yield from input_int(out, "Masukkan jumlah kolom (1-5): ", 1, 5)
    matriks = []
    for i in range(baris):
        row = []
        for j in range(kolom):
            row.append((yield from input_angka(out, f"Input elemen [{i}][{j}]: ")))
        matriks.append(row)
    return matriks


def tampil_matriks(out, m):
    out("\nIsi Matriks:")
    for row in m:
        out("  ".join(f"{x:8g}" for x in row))


def analisis(out, m):
    total = 0
    maks = mini = m[0][0]
    n = 0
    total_kolom = [0] * len(m[0])
    out("")
    for i in range(len(m)):
        tb = 0
        for j in range(len(m[i])):
            x = m[i][j]
            total += x
            tb += x
            total_kolom[j] += x
            n += 1
            if x > maks:
                maks = x
            if x < mini:
                mini = x
        out(f"Total baris {i}: {tb:g}")
    for j in range(len(total_kolom)):
        out(f"Total kolom {j}: {total_kolom[j]:g}")
    out(f"\nTotal = {total:g} | Rata-rata = {total / n:.2f}")
    out(f"Nilai Maksimum = {maks:g} | Nilai Minimum = {mini:g}")


def transpose(m):
    return [[m[i][j] for i in range(len(m))] for j in range(len(m[0]))]


def app_matriks(out):
    m = None
    while True:
        out("\n=== APLIKASI ANALISIS NILAI MATRIK / ARRAY (CLI) ===")
        out("1. Input Matriks Baru")
        out("2. Tampilkan Matriks")
        out("3. Analisis (Total, Rata-rata, Max, Min)")
        out("4. Transpose Matriks")
        out("0. Kembali ke Menu Utama")
        p = yield from ask("Pilih menu [0-4]: ")
        if p == "0":
            return
        elif p == "1":
            m = yield from isi_matriks(out)
        elif p in ("2", "3", "4"):
            if m is None:
                out("  [!] Matriks belum diisi. Pilih menu 1 dulu.")
            elif p == "2":
                tampil_matriks(out, m)
            elif p == "3":
                analisis(out, m)
            else:
                m = transpose(m)
                out("Matriks berhasil di-transpose.")
                tampil_matriks(out, m)
        else:
            out("  [!] Menu tidak valid.")


# ---------- SOAL 2: kasir ----------
MAKS_ITEM = 20


def total_belanja(harga, qty):
    t = 0
    for i in range(len(harga)):
        t += harga[i] * qty[i]
    return t


def tampil_daftar(out, nama, harga, qty):
    if len(nama) == 0:
        out("  [!] Daftar belanja masih kosong.")
        return
    out(f"\n{'No':<3}|{'Item':<14}|{'Qty':<4}|{'Harga':<10}|Subtotal")
    out("-" * 48)
    for i in range(len(nama)):
        sub = harga[i] * qty[i]
        out(f"{i+1:<3}|{nama[i][:13]:<14}|{qty[i]:<4}|"
            f"{rupiah(harga[i]):<10}|{rupiah(sub)}")
    out("-" * 48)
    out(f"Total Bayar: {rupiah(total_belanja(harga, qty))}")


def app_kasir(out):
    nama, harga, qty = [], [], []
    while True:
        out("\n=== SISTEM KASIR SEDERHANA (TERMINAL) ===")
        out("1. Tambah Item (Nama, Harga, Qty)")
        out("2. Tampilkan Daftar Belanja & Total")
        out("3. Proses Pembayaran & Cetak Struk")
        out("4. Kembali ke Menu Utama")
        p = yield from ask("Pilih menu [1-4]: ")
        if p == "1":
            if len(nama) >= MAKS_ITEM:
                out(f"  [!] Daftar penuh (maks {MAKS_ITEM} item).")
                continue
            n = yield from input_teks(out, "Nama item : ")
            h = yield from input_positif(out, "Harga     : ")
            q = yield from input_positif(out, "Qty       : ")
            nama.append(n); harga.append(h); qty.append(q)
            out(f"  Item '{n}' berhasil ditambahkan.")
        elif p == "2":
            tampil_daftar(out, nama, harga, qty)
        elif p == "3":
            if len(nama) == 0:
                out("  [!] Belum ada item untuk dibayar.")
                continue
            tampil_daftar(out, nama, harga, qty)
            total = total_belanja(harga, qty)
            while True:
                bayar = yield from input_positif(out, "Uang dibayar: ")
                if bayar >= total:
                    break
                out(f"  [!] Uang kurang {rupiah(total - bayar)}.")
            out("\n====== STRUK PEMBELIAN ======")
            for i in range(len(nama)):
                out(f"{nama[i][:13]:<14}{qty[i]} x {rupiah(harga[i])}"
                    f" = {rupiah(harga[i] * qty[i])}")
            out("-" * 31)
            out(f"{'Total':<10}{rupiah(total)}")
            out(f"{'Bayar':<10}{rupiah(bayar)}")
            out(f"{'Kembali':<10}{rupiah(bayar - total)}")
            out("==== TERIMA KASIH ====")
            nama.clear(); harga.clear(); qty.clear()
        elif p == "4":
            return
        else:
            out("  [!] Menu tidak valid, pilih 1-4.")


# ---------- menu utama ----------
def main_menu(out):
    while True:
        out("\n###### UAS ALGORITMA DASAR ######")
        out("1. Analisis Matriks / Array (Soal 1)")
        out("2. Sistem Kasir Sederhana (Soal 2)")
        out("0. Keluar")
        p = yield from ask("Pilih menu [0-2]: ")
        if p == "1":
            yield from app_matriks(out)
        elif p == "2":
            yield from app_kasir(out)
        elif p == "0":
            out("Terima kasih!")
            return
        else:
            out("  [!] Menu tidak valid.")


class Session:
    """Penghubung generator <-> UI."""
    def __init__(self, out):
        self.out = out
        self.gen = main_menu(out)
        self.prompt = next(self.gen)
        self.selesai = False

    def kirim(self, teks):
        self.out(f"{self.prompt}{teks}")
        try:
            self.prompt = self.gen.send(teks)
        except StopIteration:
            self.selesai = True
