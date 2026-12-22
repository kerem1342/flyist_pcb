"""PDF sayfalarini PNG'ye cevirir (PyMuPDF).
Kullanim: py -E -P _araclar_pdf_goruntu.py <pdf> <cikis_klasoru> [sayfalar: 3,5-7] [dpi=150]
Sayfa verilmezse yalnizca sayfa sayisini ve her sayfanin ilk satirini yazar."""
import sys, pymupdf
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
pdf, out = sys.argv[1], sys.argv[2]
d = pymupdf.open(pdf)
if len(sys.argv) < 4:
    print("sayfa:", d.page_count)
    for i, p in enumerate(d):
        print(i + 1, (p.get_text().strip().splitlines() or [""])[0][:90])
    sys.exit()
pages = set()
for part in sys.argv[3].split(","):
    a, _, b = part.partition("-")
    pages.update(range(int(a), int(b or a) + 1))
dpi = int(sys.argv[4]) if len(sys.argv) > 4 else 150
for n in sorted(pages):
    f = f"{out}/sayfa_{n}.png"
    d[n - 1].get_pixmap(dpi=dpi).save(f)
    print(f)
