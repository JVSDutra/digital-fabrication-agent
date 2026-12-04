# Gera docs/habilidades-solidworks.pdf a partir de docs/habilidades.html e das saídas da demo.
# Uso: python docs/montar_pdf.py <pasta OUT da demo>
import os, subprocess, sys
import pymupdf
from PIL import Image

DOCS = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]
IMG = os.path.join(DOCS, "img")
os.makedirs(IMG, exist_ok=True)


def recorta(src, dst, margem=20):
    im = Image.open(src).convert("RGB")
    # fundo do SolidWorks é degradê claro: o modelo e as linhas são os pixels escuros
    caixa = im.convert("L").point(lambda v: 255 if v < 150 else 0).getbbox()
    l, t, r, b = caixa
    im.crop((max(l-margem, 0), max(t-margem, 0), min(r+margem, im.width), min(b+margem, im.height))).save(dst)


recorta(os.path.join(OUT, "prints", "01_flange_iso.png"), os.path.join(IMG, "flange.png"))
recorta(os.path.join(OUT, "prints", "02_conjunto_iso.png"), os.path.join(IMG, "conjunto.png"))
pg = pymupdf.open(os.path.join(OUT, "saidas", "Flange_Exemplo_desenho.pdf"))[0]
pg.get_pixmap(dpi=150).save(os.path.join(IMG, "desenho_bruto.png"))
recorta(os.path.join(IMG, "desenho_bruto.png"), os.path.join(IMG, "desenho.png"), 40)
os.remove(os.path.join(IMG, "desenho_bruto.png"))

edge = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
pdf = os.path.join(DOCS, "habilidades-solidworks.pdf")
subprocess.run([edge, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                "--print-to-pdf=" + pdf, "file:///" + os.path.join(DOCS, "habilidades.html").replace("\\", "/")],
               check=True, capture_output=True)
n = pymupdf.open(pdf).page_count
print("ok", pdf, n, "páginas")
