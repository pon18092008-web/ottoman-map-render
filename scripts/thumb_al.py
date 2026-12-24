"""Обложка: держава Александра + путь + мозаика + крупный текст → out/thumbnail.jpg (1280×720)"""
import pathlib, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import render as r, scenes as sc
R0 = r.ROOT; W, H = 1920, 1080; BL = "/System/Library/Fonts/Supplemental/Arial Black.ttf"
if __name__ == "__main__":
    R = r.Renderer(r.make_timeline()); cam = r.Cam(57.0, 27.6, 7300)
    m = Image.fromarray(np.clip(R.map_layer(cam, "-323", r.texture(cam)), 0, 255).astype(np.uint8)).convert("RGB").resize((W, H), Image.LANCZOS)
    cv = ImageEnhance.Contrast(ImageEnhance.Color(m).enhance(1.25)).enhance(1.12).convert("RGBA")
    pts = []
    for n in sc.TRACK:
        c = n if isinstance(n, tuple) else sc.CITY[n]
        x, y = cam.to_px(*r.geo.proj_xy(*c)); pts.append((x / r.SS, y / r.SS))
    ln = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ln)
    d.line(pts, fill=(255, 255, 255, 255), width=15, joint="curve"); d.line(pts, fill=(200, 16, 24, 255), width=9, joint="curve")
    d.ellipse([pts[0][0] - 17, pts[0][1] - 17, pts[0][0] + 17, pts[0][1] + 17], fill=(255, 255, 255), outline=(200, 16, 24), width=7)
    cv.alpha_composite(ln)
    yy, xx = np.mgrid[0:H, 0:W]
    a = np.clip((yy - 560) / 420, 0, 1) ** 1.2 * .86
    k = Image.new("RGBA", (W, H), (8, 8, 12, 255)); k.putalpha(Image.fromarray((a * 255).astype(np.uint8))); cv.alpha_composite(k)
    p = Image.open(R0 / "build/pd/x_mosaic.jpg").convert("RGB"); w, h = p.size
    p = p.crop((int(w * .13), 0, int(w * .62), int(h * .97))); s = 1090 / p.height
    p = p.resize((int(p.width * s), 1090), Image.LANCZOS); p = ImageEnhance.Contrast(ImageEnhance.Color(ImageEnhance.Brightness(p).enhance(1.1)).enhance(1.35)).enhance(1.2)
    al = np.clip(np.arange(p.width) / (p.width * .30), 0, 1) ** 1.3
    p = p.convert("RGBA"); p.putalpha(Image.fromarray((np.tile(al, (p.height, 1)) * 255).astype(np.uint8)))
    cv.alpha_composite(p, (W - p.width, 0) if p.width < W else (0, 0))
    tl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(tl)
    for t, z, y, c in [("12 ЛЕТ", 210, 600, (255, 205, 0)), ("БЕЗ ПОРАЖЕНИЙ", 134, 840, (255, 255, 255))]:
        d.text((50, y), t, font=ImageFont.truetype(BL, z), fill=c, stroke_width=9, stroke_fill=(10, 10, 12))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.putalpha(tl.split()[3]); cv.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)), (6, 10)); cv.alpha_composite(tl)
    (R0 / "out").mkdir(exist_ok=True); cv.convert("RGB").resize((1280, 720), Image.LANCZOS).save(R0 / "out/thumbnail.jpg", quality=94)
