# Batch Certificate Generator

Skrip ini menghasilkan sertifikat dengan mengisi nama-nama dari file Excel (.xlsx) ke template gambar.

Cara pakai singkat:

1. Pasang dependensi:

```bash
python -m pip install -r requirements.txt
```

2. Siapkan:
- Template sertifikat (PNG/JPG) — tempatkan area kosong untuk nama.
- File Excel (.xlsx) dengan daftar nama (kolom pertama atau dengan header).
- (Opsional) file font `.ttf` untuk tampilan yang konsisten.

3. Contoh perintah:

```bash
python generate_certificates.py -e peserta.xlsx -t template.png -f fonts/YourFont.ttf -c 1 -p 1000,700 -o hasil
```

Opsi penting:
- `--excel` / `-e`: path ke file .xlsx
- `--template` / `-t`: path ke template gambar
- `--font` / `-f`: path ke .ttf (opsional)
- `--fontsize`: ukuran font (default 72)
- `--column` / `-c`: nama header atau indeks kolom (1-based) yang berisi nama
- `--pos` / `-p`: posisi X,Y dari titik referensi (default 1000,700)
- `--align`: `left`, `center`, atau `right` (default center)
- `--out` / `-o`: folder output

Jika butuh, saya bisa menambahkan fitur PDF output, watermark, atau menyesuaikan posisi/format teks.

---

## Setup Contoh: ADP CREDIT -3

Untuk setup dengan file `PESERTA ADP CREDIT -3.xlsx` dan template `SERTIFIKAT ADP CREDIT -3.png`:

### 1. Buat file Excel contoh (opsional)

Jika belum punya file Excel, jalankan:

```bash
python example_setup.py
```

Ini akan membuat `PESERTA ADP CREDIT -3.xlsx` dengan contoh peserta.

### 2. Siapkan template sertifikat

- Buat desain sertifikat di PowerPoint atau editor gambar.
- Ekspor/simpan sebagai `SERTIFIKAT ADP CREDIT -3.png` (atau .jpg).
- Tentukan posisi kosong untuk nama di template (catat koordinat X,Y).

### 3. (Opsional) Jika template dari PowerPoint

Jika template ada di file `.pptx`, gunakan `export_ppt.py` untuk ekspor slide ke PNG:

```bash
python export_ppt.py --ppt "SERTIFIKAT ADP CREDIT -3.pptx" --slide 1 --out "SERTIFIKAT ADP CREDIT -3.png"
```

### 4. (Opsional) Jika daftar nama dari JPEG

Jika daftar peserta hanya dalam gambar JPEG, ekstrak ke Excel terlebih dahulu:

```bash
python ocr_extract_names.py -i "PESERTA ADP CREDIT -3.jpg" -o "PESERTA ADP CREDIT -3.xlsx" --tesseract-cmd "C:\\Program Files\\Tesseract-OCR\\tesseract.exe"
```

### 5. Hasilkan sertifikat

Setelah template dan Excel siap:

```bash
python generate_certificates.py -e "PESERTA ADP CREDIT -3.xlsx" -t "SERTIFIKAT ADP CREDIT -3.png" --column "Nama Peserta" --fontsize 60 --pos 1000,700 --color 0,0,0 -o "hasil_sertifikat"
```

**Opsi penting:**
- `--column "Nama Peserta"` — gunakan nama header dari Excel (atau `1` untuk kolom pertama)
- `--fontsize` — ukuran font nama
- `--pos` — koordinat X,Y untuk menempatkan nama (edit sesuai template)
- `--color` — warna RGB teks (0,0,0 = hitam)
- `-o` — folder output

### Contoh lengkap

```bash
# Setup pertama kali
python -m pip install -r requirements.txt

# Buat file Excel contoh
python example_setup.py

# (Asumsi template sudah ada: SERTIFIKAT ADP CREDIT -3.png)

# Hasilkan sertifikat (folder output: hasil_sertifikat)
python generate_certificates.py -e "PESERTA ADP CREDIT -3.xlsx" -t "SERTIFIKAT ADP CREDIT -3.png" --column "Nama Peserta" --fontsize 60 --pos 1000,700 -o hasil_sertifikat

# Cek folder hasil_sertifikat untuk file PNG yang dihasilkan
ls hasil_sertifikat
```

---

## Tips

- **Kualitas font**: Gunakan `.ttf` bermutu untuk hasil profesional (dengan opsi `--font`).
- **Watermark**: Tambahkan logo/background di template desain (bukan di skrip).
- **Batch naming**: Nama file output otomatis dari nama peserta (spasi→underscore, karakter khusus dihapus).
- **Edit koordinat**: Jika nama tidak tepat, sesuaikan `--pos` (X,Y) dan `--fontsize` hingga sempurna.
