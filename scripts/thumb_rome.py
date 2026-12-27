"""Обложка: карта империи (кадр) + Цезарь + крупный текст → out/thumbnail.jpg. Аргумент: кадр карты."""
import pathlib, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
R0 = pathlib.Path(__file__).resolve().parent.parent; W, H = 1920, 1080; BL = "/System/Library/Fonts/Supplemental/Arial Black.ttf"
m = Image.open(sys.argv[1]).convert("RGB").resize((W, H), Image.LANCZOS)
z = 1.25; m = m.resize((int(W * z), int(H * z)), Image.LANCZOS).crop((30, 60, 30 + W, 60 + H))
cv = ImageEnhance.Contrast(ImageEnhance.Color(m).enhance(1.25)).enhance(1.15).convert("RGBA")
yy, xx = np.mgrid[0:H, 0:W]
def dark(a):
    k = Image.new("RGBA", (W, H), (8, 8, 12, 255)); k.putalpha(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))); cv.alpha_composite(k)
dark(np.clip((yy - 540) / 420, 0, 1) ** 1.2 * .88); dark(np.clip((xx - 1000) / 700, 0, 1) ** 1.2 * .6)
p = np.asarray(Image.open(R0 / "assets/gen/t_caesar.jpg").convert("RGB")).astype(np.float32)
g = p[..., 1] - np.maximum(p[..., 0], p[..., 2]); a = 1 - np.clip((g - 14) / 60, 0, 1)
p[..., 1] = np.minimum(p[..., 1], np.maximum(p[..., 0], p[..., 2]) * 1.02)
q = Image.fromarray(np.clip(p, 0, 255).astype(np.uint8)); al = Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3))
bb = al.point(lambda v: 255 if v > 128 else 0).getbbox(); q, al = q.crop(bb), al.crop(bb)
s = float(sys.argv[2]) / q.width; sz = (int(q.width * s), int(q.height * s)); q, al = q.resize(sz, Image.LANCZOS), al.resize(sz, Image.LANCZOS)
q = ImageEnhance.Contrast(ImageEnhance.Color(q).enhance(1.2)).enhance(1.12).filter(ImageFilter.UnsharpMask(3, 70, 2))
X, Y = W - sz[0] + int(sys.argv[3]), 24
lay = Image.new("L", (W, H), 0); lay.paste(al, (X, Y))
for c, bl, k in [((0, 0, 0), 34, 1.0), ((255, 214, 90), 9, .95)]:
    gl = Image.new("RGBA", (W, H), c + (255,)); gl.putalpha(lay.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(bl)).point(lambda v: int(v * k))); cv.alpha_composite(gl)
fl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fl.paste(q, (X, Y), al); cv.alpha_composite(fl)
dark(np.clip((yy - 700) / 380, 0, 1) ** 1.1 * .8)
tl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(tl)
for t, z, y, c in [("23 УДАРА", 214, 560, (255, 205, 0)), ("СОЗДАЛИ ИМПЕРИЮ", 128, 838, (255, 255, 255))]:
    d.text((50, y), t, font=ImageFont.truetype(BL, z), fill=c, stroke_width=9, stroke_fill=(10, 10, 12))
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.putalpha(tl.split()[3]); cv.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)), (6, 10)); cv.alpha_composite(tl)
(R0 / "out").mkdir(exist_ok=True); cv.convert("RGB").resize((1280, 720), Image.LANCZOS).save(R0 / "out/thumbnail.jpg", quality=94)
