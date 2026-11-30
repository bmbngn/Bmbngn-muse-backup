import markdown, base64, pathlib, re, html as h
from PIL import Image
import io

BASE = pathlib.Path(__file__).parent
HIDDEN = pathlib.Path.home() / "workspace/goals/sellable-crypto-trading-book/hidden_files"
SRC_MD = HIDDEN / "book-manuscript-v2.md"
MEDIA = BASE / "media"
MEDIA.mkdir(parents=True, exist_ok=True)
OUT = BASE / "index.html"

text = SRC_MD.read_text(encoding="utf-8")

# Chapter headings ## B01 -- X become H1 so each chapter starts a fresh page
text = re.sub(r"^## ((?:[A-Z]\d{2}) \u2014 .+)$", r"# \1", text, flags=re.M)

# TOC entries from chapter headings
chapters = re.findall(r"^# ((?:[A-Z]\d{2}) \u2014 .+)$", text, flags=re.M)
print("chapters:", len(chapters))

def img_uri(rel):
    # rel like v2-charts/B01/schematic.png -> compressed webp in MEDIA, cached
    name = rel.replace("/", "_").rsplit(".", 1)[0] + ".jpg"
    dest = MEDIA / name
    if not dest.exists():
        im = Image.open(HIDDEN / rel).convert("RGB")
        w = 1100
        if im.width > w:
            im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
        im.save(dest, quality=80, optimize=True, progressive=True)
    data = base64.b64encode(dest.read_bytes()).decode()
    return f"data:image/jpeg;base64,{data}"

img_map = {}
def repl(m):
    alt, path = m.group(1), m.group(2)
    token = f"IMGTOKEN{len(img_map)}END"
    img_map[token] = (alt, img_uri(path))
    return f"![{alt}]({token})"
text = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", repl, text)
print("images:", len(img_map))

md = markdown.Markdown(extensions=["tables", "fenced_code", "sane_lists"])
body = md.convert(text)
for token, (alt, uri) in img_map.items():
    body = body.replace(f'src="{token}"', f'src="{uri}" alt="{h.escape(alt)}"')

toc_items = "".join(f"<li>{h.escape(c)}</li>" for c in chapters)
toc = f'<div class="toc"><h1>Contents</h1><p class="toc-note">Front matter: Introduction and Methods. Then 100 pattern chapters, each with its description and who wrote it, the full combined checklist and who set each condition, the with-vs-without results table (global and Bitcoin, pooled and per timeframe), the psychology, three real charts, and caveats. The closing chapter gathers the confirmation-candle test, the machine-learning test, and what would change the verdict.</p><ol class="toc-list">{toc_items}</ol></div>'

CSS = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; print-color-adjust: exact; -webkit-print-color-adjust: exact; }
body { margin:0; font-family:'Noto Serif','Liberation Serif',serif; color:#1a1a1a; font-size:10.5pt; line-height:1.55; }
.page { min-height:297mm; padding:2cm 2cm 2.2cm 2cm; page-break-after:always; }
.page:last-child { page-break-after:auto; }
.flow { padding:0; }
h1 { font-family:'Liberation Sans','Noto Sans',sans-serif; font-size:17pt; line-height:1.25; margin:0.4em 0 0.4em; color:#111; page-break-before:always; }
h1:first-of-type { page-break-before:avoid; }
h2 { font-family:'Liberation Sans','Noto Sans',sans-serif; font-size:12.5pt; margin:1.1em 0 0.4em; color:#1f3a2e; }
h3 { font-family:'Liberation Sans','Noto Sans',sans-serif; font-size:11pt; margin:1em 0 0.3em; color:#1f3a2e; }
p { margin:0 0 0.7em; text-align:justify; }
ul,ol { margin:0 0 0.8em 1.2em; padding:0; }
li { margin-bottom:0.3em; }
table { border-collapse:collapse; width:100%; font-family:'Liberation Sans','Noto Sans',sans-serif; font-size:8pt; line-height:1.3; margin:0.8em 0 1.2em; }
th { background:#1f3a2e; color:#fff; padding:4px 4px; text-align:left; font-weight:700; }
td { padding:3px 4px; border-bottom:0.5pt solid #ccc; vertical-align:top; }
tr:nth-child(even) td { background:#f4f6f4; }
img { display:block; width:100%; max-width:100%; height:auto; max-height:7.2cm; object-fit:contain; margin:0.6em 0 0.2em; }
em { color:#333; }
strong { color:#111; }
hr { border:none; border-top:0.5pt solid #bbb; margin:1.5em 0; }
.cover { min-height:297mm; padding:2.5cm 2cm; display:flex; flex-direction:column; justify-content:center; background:#10231b; color:#f5f1e6; page-break-after:always; }
.cover .kicker { font-family:'Liberation Sans',sans-serif; letter-spacing:0.18em; font-size:9pt; text-transform:uppercase; color:#c9a86a; }
.cover h1 { color:#f5f1e6; font-size:32pt; page-break-before:avoid; margin:0.3em 0 0.2em; }
.cover .sub { font-size:13.5pt; line-height:1.45; color:#e8e0c8; font-style:italic; }
.cover .meta { margin-top:2em; font-family:'Liberation Sans',sans-serif; font-size:10pt; color:#cbbf9a; line-height:1.8; }
.cover .rule { width:60px; height:3px; background:#c9a86a; margin:1.2em 0; }
.toc { page-break-before:always; }
.toc h1 { page-break-before:avoid; }
.toc-note { font-size:10pt; }
.toc-list { font-family:'Liberation Sans','Noto Sans',sans-serif; font-size:8.5pt; line-height:1.5; columns:2; column-gap:2em; margin-left:1.4em; }
.toc-list li { margin-bottom:0.15em; break-inside:avoid; }
.footer-note { font-size:8.5pt; color:#666; font-family:'Liberation Sans',sans-serif; }
"""

html_doc = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>What 25 Million Candles Taught Us v2</title><style>{CSS}</style></head><body>
<div class="cover"><div class="kicker">A measurement, not a system</div><h1>What 25 Million Candles Taught Us</h1><div class="rule"></div><div class="sub">A test of 100 candlestick patterns - shape alone, then with the textbooks' full checklists</div><div class="meta">100 candlestick patterns &middot; 200 coins &middot; 1,000 days<br>25,918,541 candles &middot; 725 textbook conditions, each named for who set it<br><br>No secrets. Just measurements.</div></div>
<div class="page flow"><div style="padding:2cm 2cm 2.2cm 2cm">{toc}{body}<p class="footer-note">Data: 200 coins with 1,000 days of candles each, 1 March 2024 - 27 November 2026; 25,918,541 candles across six timeframes (15m, 1h, 4h, 12h, 1d, 3d). This book is not financial advice. No pattern, coin, trade or strategy is recommended and no profit is promised.</p></div></div>
</body></html>"""
OUT.write_text(html_doc, encoding="utf-8")
print(f"wrote {OUT} {len(html_doc)} bytes")
