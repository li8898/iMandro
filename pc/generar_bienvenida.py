# Regenera bienvenida.bmp y cabecera.bmp del instalador de iMandro
# con la versión indicada, en su color de identidad: el azul (1.9.7).
# Es la ventana de instalador con panel lateral (regla de Liesky del
# 2026-11-20) teñida del color de iMandro.
# Uso: python3 generar_bienvenida.py 1.9.7
import os
import sys

from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
version = sys.argv[1]

# --- Panel lateral de bienvenida (164x314) ---
img = Image.new("RGB", (164, 314))
alto = 314
for y in range(alto):
    t = y / alto
    r = int(0x17 + (0x0A - 0x17) * t)
    g = int(0x3A + (0x16 - 0x3A) * t)
    b = int(0x63 + (0x26 - 0x63) * t)
    for x in range(164):
        img.putpixel((x, y), (r, g, b))
logo = Image.open(os.path.join(AQUI, "icono.ico")).convert("RGBA")
logo.thumbnail((110, 110))
img.paste(logo, ((164 - logo.width) // 2, 26), logo)
d = ImageDraw.Draw(img)
f1 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/"
                        "DejaVuSans-Bold.ttf", 25)
f2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/"
                        "DejaVuSans.ttf", 12)
d.text((82, 150), "iMandro", font=f1, fill=(255, 255, 255),
       anchor="ma")
d.text((82, 188), f"Versión {version}", font=f2,
       fill=(0xBC, 0xD8, 0xFF), anchor="ma")
img.save(os.path.join(AQUI, "bienvenida.bmp"))
print("bienvenida.bmp · iMandro", version)

# --- Cabecera de las páginas interiores (150x57) ---
cab = Image.new("RGB", (150, 57))
for x in range(150):
    t = x / 150
    r = int(0x0A + (0x17 - 0x0A) * t)
    g = int(0x16 + (0x3A - 0x16) * t)
    b = int(0x26 + (0x63 - 0x26) * t)
    for y in range(57):
        cab.putpixel((x, y), (r, g, b))
logo2 = Image.open(os.path.join(AQUI, "icono.ico")).convert("RGBA")
logo2.thumbnail((40, 40))
cab.paste(logo2, (8, 8), logo2)
d2 = ImageDraw.Draw(cab)
d2.text((56, 20), "iMandro", font=ImageFont.truetype(
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 13),
    fill=(255, 255, 255))
cab.save(os.path.join(AQUI, "cabecera.bmp"))
print("cabecera.bmp · iMandro", version)
