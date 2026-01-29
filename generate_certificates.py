import argparse
import os
import re
from openpyxl import load_workbook
from PIL import Image, ImageDraw, ImageFont

def sanitize_filename(name: str) -> str:
    name = name.strip()
    name = re.sub(r"[^A-Za-z0-9 _-]", "", name)
    return name

def read_from_xlsx(path: str, columns: list) -> list:
    wb = load_workbook(path, data_only=True, read_only=True)
    ws = wb.active
    headers = [str(c.value).strip() if c.value is not None else "" for c in next(ws.iter_rows(max_row=1))]
    
    col_indices = {col: headers.index(col) for col in columns if col in headers}
    if len(col_indices) < len(columns):
        raise ValueError(f"Kolom tidak lengkap. Pastikan ada: {columns}")

    result = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        if not any(row): continue
        result.append({col: str(row[idx]) if row[idx] is not None else "" for col, idx in col_indices.items()})
    return result

def get_dynamic_font(draw, text, font_path, max_size, max_width):
    """Mencari ukuran font terbaik agar tidak melebihi lebar maksimal."""
    current_size = max_size
    path = font_path if font_path else "times.ttf" 
    
    try:
        font = ImageFont.truetype(path, current_size)
    except:
        return ImageFont.load_default(), current_size

    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]

    while text_width > max_width and current_size > 25:
        current_size -= 2
        font = ImageFont.truetype(path, current_size)
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        
    return font, current_size

def draw_texts_on_template(template_path, name, npp, font_path, out_path):
    with Image.open(template_path).convert("RGB") as im:
        draw = ImageDraw.Draw(im)
        W, H = im.size
        
        # --- 1. PROSES PEMBERSIHAN (MENUTUP TEKS LAMA) ---
        bg_color = im.getpixel((10, 10)) 
        draw.rectangle([W*0.15, H*0.25, W*0.85, H*0.44], fill=bg_color) 
        draw.rectangle([W*0.30, H*0.45, W*0.70, H*0.55], fill=bg_color)

        # --- 2. KONFIGURASI STYLE & PROPORSIONAL FONT ---
        blue_bni = (65, 173, 229)
        nama_txt = name.upper()
        max_allowed_width = W * 0.75 
        f_path = font_path if font_path else "times.ttf"

        # Tentukan ukuran maksimal yang sama untuk keduanya
        MAX_SIZE = 75 

        # Dapatkan font nama hasil scaling
        font_nama, size_final = get_dynamic_font(draw, nama_txt, f_path, MAX_SIZE, max_allowed_width)
        
        # NPP menggunakan size_final yang sama persis dengan Nama
        try:
            font_npp = ImageFont.truetype(f_path, size_final)
        except:
            font_npp = ImageFont.load_default()

        # --- 3. PENEMPATAN TEKS (ANCHOR BAWAH 'ms') ---
        # Posisi Y Nama (Lantai teks di 42% tinggi gambar)
        draw.text((W // 2, int(H * 0.42)), nama_txt, font=font_nama, fill=blue_bni, anchor="ms")
        
        # Posisi Y NPP (Lantai teks di 48% tinggi gambar)
        npp_txt = str(npp)
        draw.text((W // 2, int(H * 0.48)), npp_txt, font=font_npp, fill=blue_bni, anchor="mt")

        im.save(out_path, "PNG")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--excel", "-e", required=True, help="File Excel data")
    parser.add_argument("--template", "-t", required=True, help="Template PNG")
    parser.add_argument("--font", "-f", default=None, help="Path ke times.ttf atau timesbd.ttf")
    parser.add_argument("--out", "-o", default="output", help="Folder hasil")
    args = parser.parse_args()

    if not os.path.exists(args.out):
        os.makedirs(args.out)

    try:
        rows = read_from_xlsx(args.excel, ["NAMA", "NPP"])
    except Exception as e:
        print(f"Error membaca Excel: {e}")
        return

    for idx, row in enumerate(rows, start=1):
        nama_caps = row['NAMA'].upper()
        npp = row['NPP']
        
        file_name = f"ADP CREDIT - 3 - {sanitize_filename(nama_caps)} - {sanitize_filename(npp)}.png"
        outpath = os.path.join(args.out, file_name)
        
        print(f"[{idx}/{len(rows)}] Generating: {file_name}")
        draw_texts_on_template(args.template, nama_caps, npp, args.font, outpath)

    print(f"\nSelesai! {len(rows)} sertifikat telah dibuat di folder '{args.out}'.")

if __name__ == "__main__":
    main()