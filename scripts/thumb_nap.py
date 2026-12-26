"""Обложка: карта империи (кадр) + Наполеон Давида + крупный текст → out/thumbnail.jpg. Аргумент: кадр карты."""
import pathlib, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
R0 = pathlib.Path(__file__).resolve().parent.parent; W, H = 1920, 1080; BL = "/System/Library/Fonts/Supplemental/Arial Black.ttf"
m = Image.open(sys.argv[1]).convert("RGB").resize((W, H), Image.LANCZOS)
z = 1.12; m = m.resize((int(W * z), int(H * z)), Image.LANCZOS).crop((90, 0, 90 + W, H))
cv = ImageEnhance.Contrast(ImageEnhance.Color(m).enhance(1.25)).enhance(1.12).convert("RGBA")
yy, xx = np.mgrid[0:H, 0:W]
def dark(a):
    k = Image.new("RGBA", (W, H), (8, 8, 12, 255)); k.putalpha(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))); cv.alpha_composite(k)
dark(np.clip((yy - 560) / 420, 0, 1) ** 1.2 * .86); dark(np.clip((xx - 1050) / 700, 0, 1) ** 1.2 * .5)
p = Image.open(R0 / "build/pd/nap_cut.png"); s = .86; p = p.resize((int(p.width * s), int(p.height * s)), Image.LANCZOS); al = p.split()[3]
q = np.clip((np.asarray(p.convert("RGB")).astype(np.float32) / 255) ** .8 * 1.1, 0, 1); q = Image.fromarray((q * 255).astype(np.uint8))
q = ImageEnhance.Contrast(ImageEnhance.Color(q).enhance(1.3)).enhance(1.1).filter(ImageFilter.UnsharpMask(3, 70, 2))
p = q.convert("RGBA"); p.putalpha(al); X, Y = 770, -40
lay = Image.new("L", (W, H), 0); lay.paste(al, (X, Y))
for c, bl, g in [((0, 0, 0), 34, 1.0), ((255, 214, 90), 9, .95)]:
    gl = Image.new("RGBA", (W, H), c + (255,)); gl.putalpha(lay.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(bl)).point(lambda v: int(v * g))); cv.alpha_composite(gl)
fl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fl.paste(p, (X, Y)); cv.alpha_composite(fl)
dark(np.clip((yy - 640) / 400, 0, 1) ** 1.1 * .85)
tl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(tl)
for t, z, y, c in [("ОДИН", 220, 575, (255, 205, 0)), ("ПРОТИВ ЕВРОПЫ", 142, 830, (255, 255, 255))]:
    d.text((50, y), t, font=ImageFont.truetype(BL, z), fill=c, stroke_width=9, stroke_fill=(10, 10, 12))
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.putalpha(tl.split()[3]); cv.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)), (6, 10)); cv.alpha_composite(tl)
cv.convert("RGB").resize((1280, 720), Image.LANCZOS).save(R0 / "out/thumbnail.jpg", quality=94)
