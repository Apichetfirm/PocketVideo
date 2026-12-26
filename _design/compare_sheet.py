import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
d = Path(__file__).parent
pages = ["dashboard", "queue", "history", "settings"]
W = 900  # each tile width
font = ImageFont.truetype("C:/Windows/Fonts/LeelawUI.ttf", 30)
small = ImageFont.truetype("C:/Windows/Fonts/LeelawUI.ttf", 22)
for theme in ("dark", "light"):
    rows = []
    for p in pages:
        a = Image.open(d / "before_v134" / f"{theme}_{p}.png").convert("RGB")
        b = Image.open(d / "after" / f"{theme}_{p}.png").convert("RGB")
        a = a.resize((W, round(a.height * W / a.width)), Image.LANCZOS)
        b = b.resize((W, round(b.height * W / b.width)), Image.LANCZOS)
        rows.append((p, a, b))
    pad, head = 24, 70
    H = head + sum(max(a.height, b.height) + pad + 34 for _, a, b in rows)
    sheet = Image.new("RGB", (W * 2 + pad * 3, H), (28, 28, 30) if theme == "dark" else (235, 233, 228))
    g = ImageDraw.Draw(sheet)
    fg = (230, 230, 230) if theme == "dark" else (30, 30, 30)
    gold = (201, 163, 91) if theme == "dark" else (156, 122, 53)
    g.text((pad, 18), "BEFORE  (v1.3.4)", font=font, fill=fg)
    g.text((W + pad * 2, 18), "AFTER  (Graphite Gold)", font=font, fill=gold)
    y = head
    for p, a, b in rows:
        g.text((pad, y), p, font=small, fill=fg); y += 34
        sheet.paste(a, (pad, y)); sheet.paste(b, (W + pad * 2, y))
        y += max(a.height, b.height) + pad
    sheet.save(d / f"BEFORE-AFTER-{theme}.png", optimize=True)
print("ok")
