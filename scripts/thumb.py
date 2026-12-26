"""Превью для YouTube в стиле канала: карта + белые стрелки + флаг + портрет справа + крупный текст.
uv run --with numpy --with pillow python scripts/thumb.py → out/thumbnail.jpg (1280×720)"""
import math, os, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

ROOT = pathlib.Path(__file__).resolve().parent.parent
W, H = 1920, 1080
FD = os.environ.get("FONT_DIR", "/System/Library/Fonts/Supplemental/")
WHO = os.environ.get("WHO", "suleiman")
SUF = "" if WHO == "suleiman" else "_" + WHO
SHIFT = 0

# ---------- карта ----------
m = Image.open(ROOT / "build/thumb_map.png").convert("RGB")
bg = Image.new("RGB", (W, H), (14, 15, 18))
bg.paste(m, (SHIFT, 0))
bg = ImageEnhance.Color(bg).enhance(1.25)
bg = ImageEnhance.Contrast(bg).enhance(1.08)
cv = bg.convert("RGBA")

# затемнение снизу-слева под текст и справа под портрет
grad = np.zeros((H, W), np.float32)
yy, xx = np.mgrid[0:H, 0:W]
grad += np.clip((yy - 640) / 440, 0, 1) ** 1.4 * 0.75
grad += np.clip((xx - 1250) / 670, 0, 1) ** 1.6 * 0.55
sh = Image.fromarray((np.clip(grad, 0, 0.85) * 255).astype(np.uint8))
dark = Image.new("RGBA", (W, H), (8, 8, 10, 255))
dark.putalpha(sh)
cv.alpha_composite(dark)


def P(x, y):
    return (x + SHIFT, y)


# ---------- стрелки из Стамбула ----------
LON = P(1078, 292)  # Стамбул
TARGETS = [P(700, 95), P(120, 585), P(1360, 60), P(1415, 640)]  # Буда, Алжир, Крым, Сирия
BENDS = [0.2, -0.18, -0.25, 0.12]


def bezier(a, b, bend, n=80):
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    dx, dy = b[0] - a[0], b[1] - a[1]
    cx, cy = mx - dy * bend, my + dx * bend
    pts = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * a[0] + 2 * (1 - t) * t * cx + t * t * b[0]
        y = (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * cy + t * t * b[1]
        pts.append((x, y))
    return pts


S = 3
arr = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
ad = ImageDraw.Draw(arr)
for tgt, bend in zip(TARGETS, BENDS):
    pts = bezier(LON, tgt, bend)
    # укорачиваем начало у Лондона
    pts = pts[7:]
    (x1, y1), (x2, y2) = pts[-6], pts[-1]
    ang = math.atan2(y2 - y1, x2 - x1)
    hl, hw = 52, 34
    base = (x2 - hl * math.cos(ang), y2 - hl * math.sin(ang))
    body = [p for p in pts if math.hypot(p[0] - x2, p[1] - y2) > hl * 0.8]
    ad.line([(x * S, y * S) for x, y in body], fill=(255, 255, 255, 255), width=15 * S, joint="curve")
    ad.ellipse([(body[0][0] - 7.5) * S, (body[0][1] - 7.5) * S, (body[0][0] + 7.5) * S, (body[0][1] + 7.5) * S],
               fill=(255, 255, 255, 255))
    nx, ny = -math.sin(ang), math.cos(ang)
    head = [(x2, y2), (base[0] + nx * hw, base[1] + ny * hw), (base[0] - nx * hw, base[1] - ny * hw)]
    ad.polygon([(x * S, y * S) for x, y in head], fill=(255, 255, 255, 255))
arr = arr.resize((W, H), Image.LANCZOS)
ash = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ash.putalpha(arr.split()[3].point(lambda v: v * 170 // 255))
ash = ash.filter(ImageFilter.GaussianBlur(7))
cv.alpha_composite(ash, (4, 7))
cv.alpha_composite(arr)


# ---------- османский флаг над Стамбулом ----------
def vexillum(w, h):
    S = 4
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w * S, h * S], fill=(200, 16, 46, 255), outline=(255, 255, 255, 255), width=4 * S)
    cx, cy, r = w * S * 0.40, h * S * 0.5, h * S * 0.30
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, 255))
    r2 = r * 0.8
    d.ellipse([cx + r * 0.25 - r2, cy - r2, cx + r * 0.25 + r2, cy + r2], fill=(200, 16, 46, 255))
    sx, sy, R1, R2 = w * S * 0.66, cy, h * S * 0.15, h * S * 0.06
    pts = [(sx + (R1 if k % 2 == 0 else R2) * math.cos(math.pi * k / 5), sy + (R1 if k % 2 == 0 else R2) * math.sin(math.pi * k / 5)) for k in range(10)]
    d.polygon(pts, fill=(255, 255, 255, 255))
    return im.resize((w, h), Image.LANCZOS)


fl = vexillum(168, 112)
fsh = Image.new("RGBA", (fl.width + 40, fl.height + 40), (0, 0, 0, 0))
fsh.alpha_composite(Image.merge("RGBA", (*Image.new("RGB", fl.size, (0, 0, 0)).split(), fl.split()[3].point(lambda v: v * 160 // 255))), (20, 26))
fsh = fsh.filter(ImageFilter.GaussianBlur(8))
fx, fy = LON[0] - fl.width // 2 - 10, LON[1] - fl.height - 60
cv.alpha_composite(fsh, (fx - 20, fy - 20))
cv.alpha_composite(fl, (fx, fy))
# точка Лондона
d = ImageDraw.Draw(cv)
d.ellipse([LON[0] - 11, LON[1] - 11, LON[0] + 11, LON[1] + 11], fill=(255, 255, 255), outline=(20, 20, 20), width=4)

# ---------- портрет (хромакей) ----------
p = np.asarray(Image.open(ROOT / ("assets/gen_thumb/t_%s.png" % WHO)).convert("RGB")).astype(np.float32)
r, g, b = p[..., 0], p[..., 1], p[..., 2]
spill = g - np.maximum(r, b)
alpha = 1 - np.clip((spill - 18) / 70, 0, 1)
# ключуем только фон, связанный с краем кадра (изумруды на тюрбане не трогаем)
bgm = Image.fromarray(((alpha < 0.5) * 255).astype(np.uint8))
ImageDraw.floodfill(bgm, (0, 0), 128); ImageDraw.floodfill(bgm, (bgm.width - 1, 0), 128)
alpha = np.where(np.asarray(bgm) == 255, 1.0, alpha)
alpha *= np.clip(np.arange(p.shape[1]) / (p.shape[1] * 0.16), 0, 1)[None, :] ** 1.5  # мягкий левый край
g2 = np.minimum(g, np.maximum(r, b) * 1.02)  # убираем зелёный ореол
p[..., 1] = g2
pa = np.dstack([p, alpha[..., None] * 255]).astype(np.uint8)
por = Image.fromarray(pa, "RGBA")
a = por.split()[3].filter(ImageFilter.GaussianBlur(1.2))
por.putalpha(a)
ph = 1060
por = por.resize((int(por.width * ph / por.height), ph), Image.LANCZOS)
por = ImageEnhance.Contrast(por).enhance(1.06)
px, py = W - por.width + 150, H - ph + 50
# мягкая тень и тёплое свечение позади
glow = Image.new("RGBA", por.size, (0, 0, 0, 0))
glow.putalpha(por.split()[3].point(lambda v: v * 200 // 255))
glow = glow.filter(ImageFilter.GaussianBlur(26))
cv.alpha_composite(glow, (px - 18, py + 6))
cv.alpha_composite(por, (px, py))

# ---------- текст ----------
F = ImageFont.truetype(FD + "Arial Black.ttf", 112)
lines = [[("КАК 400 ШАТРОВ", (255, 255, 255))],
         [("СТАЛИ ИМПЕРИЕЙ", (255, 205, 0)), ("?", (255, 255, 255))]]
sizes = [112, 138]
x0, y = 46, 735
tl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
td = ImageDraw.Draw(tl)
for ln, sz in zip(lines, sizes):
    f = ImageFont.truetype(FD + "Arial Black.ttf", sz)
    x = x0
    for txt, col in ln:
        td.text((x, y), txt, font=f, fill=col + (255,), stroke_width=7, stroke_fill=(10, 10, 12, 255))
        x += td.textlength(txt, font=f) + (4 if txt != "?" else 0)
    y += int(sz * 1.02)
tsh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
tsh.putalpha(tl.split()[3].point(lambda v: v * 200 // 255))
tsh = tsh.filter(ImageFilter.GaussianBlur(12))
cv.alpha_composite(tsh, (6, 10))
cv.alpha_composite(tl)

out = cv.convert("RGB").resize((1280, 720), Image.LANCZOS)
(ROOT / "out").mkdir(exist_ok=True)
out.save(ROOT / ("out/thumbnail%s.jpg" % SUF), quality=95)
cv.convert("RGB").save(ROOT / ("out/thumbnail%s_1920.png" % SUF))
print("ok")
