import markdown, base64, pathlib, re, html as h

BASE = pathlib.Path(__file__).parent
SRC_MD = pathlib.Path.home() / "workspace/goals/sellable-crypto-trading-book/hidden_files/book-manuscript.md"
MEDIA = BASE / "media"
OUT = BASE / "index.html"

text = SRC_MD.read_text(encoding="utf-8").replace("*End of manuscript.*","")

# Map chart refs to data URIs
def img_uri(name):
    p = MEDIA / name
    if not p.exists():
        # try hidden charts dir
        alt = pathlib.Path.home() / "workspace/goals/sellable-crypto-trading-book/hidden_files/charts" / name
        p = alt
    data = base64.b64encode(p.read_bytes()).decode()
    return f"data:image/png;base64,{data}"

# Replace markdown image paths charts/xxx.png -> placeholder token, convert after md render
# Extract images first
img_map = {}
def repl(m):
    alt, path = m.group(1), m.group(2)
    fname = pathlib.Path(path).name
    token = f"IMGTOKEN{fname.replace('.','_').replace('-','_')}"
    img_map[token] = (alt, img_uri(fname))
    return f"![{alt}]({token})"
text = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", repl, text)

# Remove first H1 title block duplication - keep it, we'll style cover separately; strip leading title lines for body and build cover manually
lines = text.splitlines()
# Body markdown = full text; markdown lib will render h1 etc.
md = markdown.Markdown(extensions=["tables","fenced_code","sane_lists"])
body = md.convert(text)

# Replace tokens with data URIs in src attributes
for token,(alt,uri) in img_map.items():
    body = body.replace(f'src="{token}"', f'src="{uri}" alt="{h.escape(alt)}"')

CSS = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; print-color-adjust: exact; -webkit-print-color-adjust: exact; }
body { margin:0; font-family:'Noto Serif','Liberation Serif',serif; color:#1a1a1a; font-size:10.5pt; line-height:1.55; }
.page { min-height:297mm; padding:2cm 2cm 2.2cm 2cm; page-break-after:always; }
.page:last-child { page-break-after:auto; }
.flow { padding:0; }
h1 { font-family:'Liberation Sans','Noto Sans',sans-serif; font-size:20pt; line-height:1.2; margin:0.6em 0 0.4em; color:#111; page-break-before:always; }
h1:first-of-type { page-break-before:avoid; }
h2 { font-family:'Liberation Sans','Noto Sans',sans-serif; font-size:13pt; margin:1.2em 0 0.4em; color:#1f3a2e; }
h3 { font-family:'Liberation Sans','Noto Sans',sans-serif; font-size:11pt; margin:1em 0 0.3em; }
p { margin:0 0 0.7em; text-align:justify; }
ul,ol { margin:0 0 0.8em 1.2em; padding:0; }
li { margin-bottom:0.3em; }
table { border-collapse:collapse; width:100%; font-family:'Liberation Sans','Noto Sans',sans-serif; font-size:8pt; line-height:1.35; margin:0.8em 0 1.2em; break-inside:auto; }
th { background:#1f3a2e; color:#fff; padding:4px 5px; text-align:left; font-weight:700; }
td { padding:3px 5px; border-bottom:0.5pt solid #ccc; vertical-align:top; }
tr:nth-child(even) td { background:#f4f6f4; }
img { display:block; width:100%; max-width:100%; height:auto; max-height:7.5cm; object-fit:contain; margin:0.6em 0; }
em { color:#333; }
strong { color:#111; }
hr { border:none; border-top:0.5pt solid #bbb; margin:1.5em 0; }
.cover { min-height:297mm; padding:2.5cm 2cm; display:flex; flex-direction:column; justify-content:center; background:#10231b; color:#f5f1e6; page-break-after:always; }
.cover .kicker { font-family:'Liberation Sans',sans-serif; letter-spacing:0.18em; font-size:9pt; text-transform:uppercase; color:#c9a86a; }
.cover h1 { color:#f5f1e6; font-size:34pt; page-break-before:avoid; margin:0.3em 0 0.2em; }
.cover .sub { font-size:14pt; line-height:1.4; color:#e8e0c8; font-style:italic; }
.cover .meta { margin-top:2em; font-family:'Liberation Sans',sans-serif; font-size:10pt; color:#cbbf9a; line-height:1.8; }
.cover .rule { width:60px; height:3px; background:#c9a86a; margin:1.2em 0; }
.footer-note { font-size:8.5pt; color:#666; font-family:'Liberation Sans',sans-serif; }
blockquote { border-left:3px solid #c9a86a; margin:0.8em 0; padding:0.2em 0 0.2em 1em; }
code { font-size:9pt; }
"""

# Split body at first h1 to insert cover before it: simpler - prepend cover, keep body as flow pages using automatic breaks.
# Wrap body in a single .page.flow container with padding via CSS on inner div
html_doc = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>What 25 Million Candles Taught Us</title><style>{CSS}</style></head><body>
<div class="cover"><div class="kicker">A measurement, not a system</div><h1>What 25 Million Candles Taught Us</h1><div class="rule"></div><div class="sub">The crypto trading patterns that don't work - and what actually happens next</div><div class="meta">100 candlestick patterns &middot; 200 coins &middot; 1,000 days<br>25,918,541 bars tested with machine learning<br><br>No secrets. Just measurements.</div></div>
<div class="page flow"><div style="padding:2cm 2cm 2.2cm 2cm">{body}<p class="footer-note">Data: Binance Vision public spot klines, 1 March 2024 - 27 November 2026. Tokenised-stock data: Gate, Binance, OKX, Bitget, KuCoin and Kraken perpetuals; underlying prices from Yahoo Finance. This book is not financial advice. No coin, trade or strategy is recommended and no profit is promised.</p></div></div>
</body></html>"""
OUT.write_text(html_doc, encoding="utf-8")
print(f"wrote {OUT} {len(html_doc)} bytes, images={len(img_map)}")
