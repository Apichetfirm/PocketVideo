from PIL import Image, ImageDraw, ImageFont
N = 1024
S = N / 100
def grad(c1, c2, diag=True):
    g = Image.new("RGBA", (N, N)); d = ImageDraw.Draw(g)
    for y in range(N):
        k = y / (N - 1)
        d.line((0, y, N, y), fill=tuple(round(a*(1-k)+b*k) for a, b in zip(c1, c2)) + (255,))
    return g
def base(c1, c2):
    m = Image.new("L", (N, N)); ImageDraw.Draw(m).rounded_rectangle([4*S, 4*S, 96*S, 96*S], radius=24*S, fill=255)
    c = Image.new("RGBA", (N, N)); c.paste(grad(c1, c2), (0, 0), m); return c
def r(x0, y0, x1, y1): return [x0*S, y0*S, x1*S, y1*S]
TRI = [(43*S, 35*S), (43*S, 65*S), (67*S, 50*S)]
GOLD1, GOLD2 = (226, 192, 120), (176, 132, 62)
INK1, INK2 = (38, 38, 42), (14, 14, 16)
def A():  # graphite tile, gold outline screen, gold play (matches line icons)
    c = base(INK1, INK2); d = ImageDraw.Draw(c)
    d.rounded_rectangle(r(20, 24, 80, 76), radius=12*S, outline=GOLD1+(255,), width=round(5*S))
    d.polygon(TRI, fill=GOLD1+(255,))
    return c
def B():  # gold tile, black screen, gold play
    c = base(GOLD1, GOLD2); d = ImageDraw.Draw(c)
    d.rounded_rectangle(r(20, 24, 80, 76), radius=12*S, fill=INK2+(255,))
    d.polygon(TRI, fill=GOLD1+(255,))
    return c
def C():  # graphite tile, solid gold screen with gradient, black play cutout
    c = base(INK1, INK2)
    m = Image.new("L", (N, N)); md = ImageDraw.Draw(m)
    md.rounded_rectangle(r(20, 24, 80, 76), radius=12*S, fill=255); md.polygon(TRI, fill=0)
    c.paste(grad(GOLD1, GOLD2), (0, 0), m)
    return c
icons = {"A": A(), "B": B(), "C": C()}
for k, im in icons.items(): im.save(f"logo_{k}.png")
# sheet: each concept large + 64/32/16 on dark and light
font = ImageFont.truetype("C:/Windows/Fonts/LeelawUI.ttf", 34)
W, H = 3 * 420 + 40, 640
sheet = Image.new("RGB", (W, H), (240, 238, 233)); g = ImageDraw.Draw(sheet)
names = {"A": "A  เส้นทอง (เข้ากับไอคอนเส้น)", "B": "B  พื้นทอง จอดำ", "C": "C  จอทองทึบ play ดำ"}
for i, (k, im) in enumerate(icons.items()):
    x = 20 + i * 420
    g.text((x, 16), names[k], font=font, fill=(30, 30, 30))
    sheet.paste(im.resize((300, 300), Image.LANCZOS), (x + 50, 70), im.resize((300, 300), Image.LANCZOS))
    for row, bg in enumerate([(18, 18, 20), (247, 246, 243)]):
        y = 400 + row * 110
        g.rectangle([x, y, x + 400, y + 100], fill=bg)
        xx = x + 20
        for s in (64, 32, 16):
            t = im.resize((s, s), Image.LANCZOS); sheet.paste(t, (xx, y + 50 - s // 2), t); xx += s + 40
sheet.save("LOGO-CANDIDATES.png")
print("ok")
