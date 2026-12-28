"""Обложка: горящий Багдад + Чингисхан + крупный текст → out/thumbnail.jpg."""
import pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
R0 = pathlib.Path(__file__).resolve().parent.parent; W, H = 1920, 1080; BL = "/System/Library/Fonts/Supplemental/Arial Black.ttf"
G = R0 / "assets/gen"
op = lambda n: Image.open(next(G.glob(n + ".*"))).convert("RGB")  # noqa: E731
m = op("i_baghdad").resize((2060, 1150), Image.LANCZOS).crop((60, 0, 60 + W, H))
cv = ImageEnhance.Contrast(ImageEnhance.Color(m).enhance(1.3)).enhance(1.12).convert("RGBA")
yy, xx = np.mgrid[0:H, 0:W]
def dark(a, c=(8, 7, 8)):
    k = Image.new("RGBA", (W, H), c + (255,)); k.putalpha(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))); cv.alpha_composite(k)
dark(np.clip((yy - 430) / 420, 0, 1) ** 1.1 * .92); dark(np.clip((xx - 1080) / 300, 0, 1) * .97, (30, 22, 14))
p = op("p_chinggis"); s = 800 / p.width
p = p.resize((800, int(p.height * s)), Image.LANCZOS).crop((0, 90, 800, 90 + H))
p = ImageEnhance.Contrast(ImageEnhance.Color(ImageEnhance.Brightness(p).enhance(1.2)).enhance(1.2)).enhance(1.1).filter(ImageFilter.UnsharpMask(3, 70, 2))
a = np.clip(np.arange(800) / 190, 0, 1) ** 1.3
al = Image.fromarray((np.tile(a, (H, 1)) * 255).astype(np.uint8))
fl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fl.paste(p, (W - 740, 0), al); cv.alpha_composite(fl)
dark(np.clip((yy - 720) / 360, 0, 1) ** 1.1 * .8)
tl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(tl)
for t, z, y, c in [("ИЗ ПЛЕНА", 206, 570, (255, 205, 0)), ("В ПОВЕЛИТЕЛИ МИРА", 124, 838, (255, 255, 255))]:
    d.text((50, y), t, font=ImageFont.truetype(BL, z), fill=c, stroke_width=9, stroke_fill=(10, 10, 12))
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.putalpha(tl.split()[3]); cv.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)), (6, 10)); cv.alpha_composite(tl)
cv.convert("RGB").resize((1280, 720), Image.LANCZOS).save(R0 / "out/thumbnail.jpg", quality=94)
