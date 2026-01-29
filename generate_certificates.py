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
    current_size = max_size
    try:
        # Jika font_path tidak diisi, coba cari Times New Roman secara otomatis
        path = font_path if font_path else "times.ttf" 
        font = ImageFont.truetype(path, current_size)
    except:
        return ImageFont.load_default()

    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]

    while text_width > max_width and current_size > 30:
        current_size -= 2
        font = ImageFont.truetype(path, current_size)
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        
    return font

def draw_texts_on_template(template_path, name, npp, font_path, out_path):
    with Image.open(template_path).convert("RGB") as im:
        draw = ImageDraw.Draw(im)
        W, H = im.size
        
        # --- 1. PROSES PEMBERSIHAN (MENUTUP TEKS LAMA) ---
        bg_color = im.getpixel((10, 10)) 
        draw.rectangle([W*0.15, H*0.25, W*0.85, H*0.44], fill=bg_color) 
        draw.rectangle([W*0.30, H*0.45, W*0.70, H*0.55], fill=bg_color)

        # --- 2. KONFIGURASI STYLE ---
        blue_bni = (65, 173, 229)
        nama_txt = name.upper()
        max_allowed_width = W * 0.75 
        
        # Menggunakan Times New Roman (pastikan file times.ttf ada di folder)
        # Jika di Windows, biasanya lokasinya di "C:/Windows/Fonts/times.ttf"
        f_path = font_path if font_path else "times.ttf"

        font_nama = get_dynamic_font(draw, nama_txt, f_path, 85, max_allowed_width)
        font_npp = get_dynamic_font(draw, str(npp), f_path, 65, max_allowed_width)

        # --- 3. PENEMPATAN TEKS (DENGAN ANCHOR BAWAH 'ms') ---
        # W // 2 = Tengah secara horizontal
        # H * 0.35 = Posisi 'lantai' atau bawah kalimat Nama
        # H * 0.48 = Posisi 'lantai' atau bawah kalimat NPP
        
        draw.text((W // 2, int(H * 0.42)), nama_txt, font=font_nama, fill=blue_bni, anchor="ms")
        draw.text((W // 2, int(H * 0.53)), str(npp), font=font_npp, fill=blue_bni, anchor="ms")

        im.save(out_path, "PNG")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--excel", "-e", required=True)
    parser.add_argument("--template", "-t", required=True)
    parser.add_argument("--font", "-f", default=None, help="Path ke times.ttf")
    parser.add_argument("--out", "-o", default="output")
    args = parser.parse_args()

    if not os.path.exists(args.out):
        os.makedirs(args.out)

    rows = read_from_xlsx(args.excel, ["NAMA", "NPP"])

    for idx, row in enumerate(rows, start=1):
        nama_caps = row['NAMA'].upper()
        npp = row['NPP']
        file_name = f"ADP CREDIT - 3 - {sanitize_filename(nama_caps)} - {sanitize_filename(npp)}.png"
        outpath = os.path.join(args.out, file_name)
        
        print(f"[{idx}] Generating: {file_name}")
        draw_texts_on_template(args.template, nama_caps, npp, args.font, outpath)

if __name__ == "__main__":
    main()