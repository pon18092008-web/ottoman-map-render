"""Превью «Германская империя»: кадр карты + портрет Бисмарка с градиентом + флаг + крупный текст.
uv run --with numpy --with pillow python scripts/thumb_de.py → out/thumbnail.jpg (1280×720)"""
import os, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

ROOT = pathlib.Path(__file__).resolve().parent.parent
W, H = 1920, 1080
FD = os.environ.get("FONT_DIR", "/System/Library/Fonts/Supplemental/")
FLAG_AT = tuple(int(v) for v in os.environ.get("FLAG_AT", "0,0").split(","))  # точка Берлина на кадре

bg = Image.open(ROOT / "build/thumb_map.png").convert("RGB").resize((W, H), Image.LANCZOS)
bg = ImageEnhance.Color(bg).enhance(1.3)
bg = ImageEnhance.Contrast(bg).enhance(1.1)
cv = bg.convert("RGBA")

yy, xx = np.mgrid[0:H, 0:W]
grad = np.clip((yy - 600) / 480, 0, 1) ** 1.3 * 0.8 + np.clip((xx - 1150) / 770, 0, 1) ** 1.5 * 0.6
dark = Image.new("RGBA", (W, H), (8, 8, 10, 255))
dark.putalpha(Image.fromarray((np.clip(grad, 0, 0.88) * 255).astype(np.uint8)))
cv.alpha_composite(dark)

# ---------- флаг Германской империи над Берлином ----------
def flag(w, h):
    S = 4
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for k, c in enumerate([(12, 12, 12), (255, 255, 255), (221, 0, 0)]):
        d.rectangle([0, k * h * S // 3, w * S, (k + 1) * h * S // 3], fill=c + (255,))
    d.rectangle([0, 0, w * S - 1, h * S - 1], outline=(255, 255, 255, 255), width=4 * S)
    return im.resize((w, h), Image.LANCZOS)

if FLAG_AT != (0, 0):
    fl = flag(168, 112)
    bx, by = FLAG_AT
    fx, fy = bx - fl.width // 2, by - fl.height - 50
    sh = Image.new("RGBA", (fl.width + 60, fl.height + 60), (0, 0, 0, 0))
    sh.paste((0, 0, 0, 150), (30, 36, 30 + fl.width, 36 + fl.height))
    sh = sh.filter(ImageFilter.GaussianBlur(9))
    cv.alpha_composite(sh, (fx - 30, fy - 30))
    d = ImageDraw.Draw(cv)
    d.line([(bx, by), (bx, fy + fl.height)], fill=(255, 255, 255), width=5)
    cv.alpha_composite(fl, (fx, fy))
    d.ellipse([bx - 12, by - 12, bx + 12, by + 12], fill=(255, 255, 255), outline=(20, 20, 20), width=4)

# ---------- портрет с мягким градиентом ----------
p = Image.open(ROOT / "assets/gen/p_bismarck.jpg").convert("RGB")
ph = 1120
p = p.resize((int(p.width * ph / p.height), ph), Image.LANCZOS)
p = ImageEnhance.Contrast(p).enhance(1.12)
pw = p.width
ax = np.clip(np.arange(pw) / (pw * 0.42), 0, 1) ** 1.6
ay = np.clip(np.arange(ph) / (ph * 0.10), 0, 1)
a = (ax[None, :] * ay[:, None] * 255).astype(np.uint8)
por = p.convert("RGBA")
por.putalpha(Image.fromarray(a))
px, py = W - pw + 40, H - ph + 60
cv.alpha_composite(por, (px, py))

# ---------- текст ----------
lines = [([("КАК 300 КНЯЖЕСТВ", (255, 255, 255))], 108),
         ([("СТАЛИ ИМПЕРИЕЙ", (255, 205, 0)), ("?", (255, 255, 255))], 132)]
x0, y = 46, 770
tl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
td = ImageDraw.Draw(tl)
for ln, sz in lines:
    f = ImageFont.truetype(FD + "Arial Black.ttf", sz)
    x = x0
    for txt, col in ln:
        td.text((x, y), txt, font=f, fill=col + (255,), stroke_width=7, stroke_fill=(10, 10, 12, 255))
        x += td.textlength(txt, font=f) + 4
    y += int(sz * 1.02)
tsh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
tsh.putalpha(tl.split()[3].point(lambda v: v * 200 // 255))
tsh = tsh.filter(ImageFilter.GaussianBlur(12))
cv.alpha_composite(tsh, (6, 10))
cv.alpha_composite(tl)

cv.convert("RGB").resize((1280, 720), Image.LANCZOS).save(ROOT / "out/thumbnail.jpg", quality=95)
print("ok")
