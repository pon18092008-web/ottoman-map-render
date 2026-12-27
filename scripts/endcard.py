"""Плашки в конце: «напиши в комментариях» + лайк / ПОДПИСАТЬСЯ / колокольчик с курсором.
Перекодирует только хвост видео (с ключевого кадра), начало копируется без потерь.
python3 scripts/endcard.py in.mp4 out.mp4 [--preview T]"""
import math, os, subprocess, sys, json, pathlib
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1920, 1080, 60
FD = os.environ.get("FONT_DIR", "/System/Library/Fonts/Supplemental/")
F_B = lambda s: ImageFont.truetype(FD + "Arial Bold.ttf", s)
F_BI = lambda s: ImageFont.truetype(FD + "Arial Bold Italic.ttf", s)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from endcard_times import T_COM0, T_COM1, T_SUB, T_LIKE, T_SUBC, T_BELL  # noqa: E402

RED, GREY, DARK = (204, 0, 0), (90, 90, 96), (24, 24, 28)


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def back(x):  # с лёгким перелётом
    x = max(0.0, min(1.0, x))
    c = 1.70158
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def shadow(img, r=14, a=150, off=6):
    al = img.split()[3].point(lambda v: v * a // 255)
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sh.putalpha(al)
    sh = sh.filter(ImageFilter.GaussianBlur(r))
    out = Image.new("RGBA", (img.width, img.height), (0, 0, 0, 0))
    out.alpha_composite(sh, (0, off))
    out.alpha_composite(img)
    return out


def thumb(s, col):
    S = 4
    im = Image.new("RGBA", (s * S, s * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    u = s * S / 100
    d.rounded_rectangle([12 * u, 44 * u, 30 * u, 88 * u], 4 * u, fill=col)          # манжета
    d.polygon([(36 * u, 46 * u), (52 * u, 14 * u), (60 * u, 12 * u), (64 * u, 20 * u),
               (60 * u, 40 * u)], fill=col)                                          # большой палец
    d.rounded_rectangle([34 * u, 38 * u, 88 * u, 88 * u], 9 * u, fill=col)          # ладонь
    for y in (52, 64, 76):
        d.line([(60 * u, y * u), (88 * u, y * u)], fill=(0, 0, 0, 0), width=int(3 * u))
    return im.resize((s, s), Image.LANCZOS)


def bell(s, col, ang=0.0):
    S = 4
    im = Image.new("RGBA", (s * S, s * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    u = s * S / 100
    d.ellipse([44 * u, 8 * u, 56 * u, 20 * u], fill=col)
    d.pieslice([22 * u, 14 * u, 78 * u, 70 * u], 180, 360, fill=col)
    d.polygon([(22 * u, 42 * u), (78 * u, 42 * u), (86 * u, 76 * u), (14 * u, 76 * u)], fill=col)
    d.rounded_rectangle([10 * u, 72 * u, 90 * u, 82 * u], 4 * u, fill=col)
    d.ellipse([40 * u, 80 * u, 60 * u, 96 * u], fill=col)
    im = im.rotate(ang, resample=Image.BICUBIC, center=(50 * u, 12 * u))
    return im.resize((s, s), Image.LANCZOS)


def cursor(sc=1.0):
    S = 4
    s = int(56 * sc)
    im = Image.new("RGBA", (s * S, s * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    u = s * S / 56
    pts = [(4, 2), (4, 44), (14, 34), (22, 52), (30, 48), (22, 31), (36, 31)]
    pts = [(x * u, y * u) for x, y in pts]
    d.polygon(pts, fill=(255, 255, 255), outline=(0, 0, 0), width=int(2.5 * u))
    return shadow(im.resize((s, s), Image.LANCZOS), r=4, a=120, off=3)


def circle_btn(icon, bg=(255, 255, 255)):
    s = 104
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse([0, 0, s - 1, s - 1], fill=bg)
    im.alpha_composite(icon, ((s - icon.width) // 2, (s - icon.height) // 2))
    return im


def sub_btn(done):
    w, h = 470, 104
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], h // 2, fill=GREY if done else RED)
    txt = "SUBSCRIBED" if done else "SUBSCRIBE"
    f = F_B(40)
    tw = d.textlength(txt, font=f)
    icon_w = 46
    x0 = (w - tw - icon_w - 16) / 2
    if done:  # галочка
        d.line([(x0 + 6, h / 2), (x0 + 20, h / 2 + 14), (x0 + 42, h / 2 - 14)], fill=(255, 255, 255), width=8,
               joint="curve")
    else:     # кнопка «плей»
        d.rounded_rectangle([x0, h / 2 - 17, x0 + icon_w, h / 2 + 17], 9, fill=(255, 255, 255))
        d.polygon([(x0 + 18, h / 2 - 9), (x0 + 18, h / 2 + 9), (x0 + 32, h / 2)], fill=RED)
    d.text((x0 + icon_w + 16, h / 2), txt, font=f, fill=(255, 255, 255), anchor="lm")
    return im


def comment_plate():
    f1, f2 = F_BI(46), F_B(30)
    t1, t2 = "Who created the Empire: Caesar or Augustus?", "TELL US IN THE COMMENTS"
    tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    w = int(max(tmp.textlength(t1, font=f1), tmp.textlength(t2, font=f2)) + 190)
    h = 150
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 22, fill=(255, 255, 255, 245))
    # облачко
    d.rounded_rectangle([34, 36, 120, 100], 16, fill=RED)
    d.polygon([(52, 98), (52, 122), (76, 98)], fill=RED)
    for i in range(3):
        d.ellipse([52 + i * 22, 62, 64 + i * 22, 74], fill=(255, 255, 255))
    d.text((150, 56), t1, font=f1, fill=DARK, anchor="lm")
    d.text((150, 108), t2, font=f2, fill=RED, anchor="lm")
    return shadow(im)


COM = comment_plate()
LIKE0, LIKE1 = circle_btn(thumb(56, (30, 30, 34))), circle_btn(thumb(56, (255, 255, 255)), bg=(40, 110, 230))
SUB0, SUB1 = sub_btn(False), sub_btn(True)
CUR = cursor()

# раскладка панели (центр по горизонтали, над плашкой года)
GAP = 26
PW = 104 + GAP + 470 + GAP + 104
PX, PY = (W - PW) // 2, 850
XL, XS, XB = PX, PX + 104 + GAP, PX + 104 + GAP + 470 + GAP
CL = (XL + 52, PY + 52)
CS = (XS + 235, PY + 52)
CB = (XB + 52, PY + 52)


def pulse(t, tc, amp=0.14, d=0.35):
    x = (t - tc) / d
    return 1 + amp * math.sin(math.pi * x) if 0 <= x <= 1 else 1.0


def paste_c(fr, im, cx, cy, sc=1.0, a=1.0):
    if sc != 1.0:
        im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.LANCZOS)
    if a < 1.0:
        im = im.copy()
        im.putalpha(im.split()[3].point(lambda v: int(v * a)))
    fr.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


def frame(t):
    fr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # комментарии
    if T_COM0 <= t <= T_COM1:
        a = min(ease((t - T_COM0) / 0.35), ease((T_COM1 - t) / 0.3))
        dy = (1 - ease((t - T_COM0) / 0.45)) * 50
        paste_c(fr, COM, W / 2, 940 + dy, a=a)
    if t < T_SUB:
        return fr
    # панель подписки: выезжает снизу с перелётом
    k = back((t - T_SUB) / 0.5)
    a = ease((t - T_SUB) / 0.25)
    dy = (1 - k) * 200
    like = LIKE1 if t >= T_LIKE else LIKE0
    sub = SUB1 if t >= T_SUBC else SUB0
    bel_col = (255, 255, 255) if t >= T_BELL else (30, 30, 34)
    ang = 0.0
    if t >= T_BELL:
        x = t - T_BELL
        ang = 22 * math.sin(x * 22) * math.exp(-x * 2.2)
    bl = circle_btn(bell(58, bel_col, ang), bg=(240, 170, 0) if t >= T_BELL else (255, 255, 255))
    for im, c, tc, delay in ((shadow(like), CL, T_LIKE, 0.0), (shadow(sub), CS, T_SUBC, 0.06),
                             (shadow(bl), CB, T_BELL, 0.12)):
        kk = back((t - T_SUB - delay) / 0.5)
        paste_c(fr, im, c[0], c[1] + (1 - kk) * 200, sc=pulse(t, tc), a=a)
    # курсор: заезжает справа и кликает по очереди
    path = [(T_SUB + 0.3, (W + 80, H + 60)), (T_LIKE, (CL[0] + 8, CL[1] + 10)),
            (T_SUBC, (CS[0] + 60, CS[1] + 12)), (T_BELL, (CB[0] + 6, CB[1] + 12)),
            (T_BELL + 0.9, (CB[0] + 6, CB[1] + 12)), (T_BELL + 1.6, (W + 120, H + 120))]
    if t >= path[0][0]:
        for (ta, pa), (tb, pb) in zip(path, path[1:]):
            if ta <= t <= tb:
                e = ease((t - ta) / (tb - ta)) if tb > ta else 1
                x, y = pa[0] + (pb[0] - pa[0]) * e, pa[1] + (pb[1] - pa[1]) * e
                break
        else:
            x, y = path[-1][1]
        sc = 1.0
        for tc in (T_LIKE, T_SUBC, T_BELL):
            if 0 <= t - tc < 0.16:
                sc = 0.85
        if x < W + 60:
            c = CUR if sc == 1 else CUR.resize((int(CUR.width * sc), int(CUR.height * sc)), Image.LANCZOS)
            fr.alpha_composite(c, (int(x), int(y)))
    return fr


def keyframe_before(src, t):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-skip_frame", "nokey",
                          "-show_entries", "frame=pts_time", "-of", "csv=p=0",
                          "-read_intervals", "%.1f%%" % (t - 30), src], capture_output=True, text=True).stdout
    # ffprobe иногда добавляет пустые поля («1204.000000,») — берём только первое число строки
    vals = [x.split(",")[0].strip() for x in out.split()]
    ks = [float(v) for v in vals if v and float(v) <= t]
    return max(ks)


def main():
    src, dst = sys.argv[1], sys.argv[2]
    if "--preview" in sys.argv:
        t = float(sys.argv[sys.argv.index("--preview") + 1])
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", src, "-frames:v", "1",
                        "/tmp/_bg.png"], check=True)
        bg = Image.open("/tmp/_bg.png").convert("RGBA")
        bg.alpha_composite(frame(t))
        bg.convert("RGB").save(dst)
        return
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src],
                               capture_output=True, text=True).stdout)
    ks = keyframe_before(src, T_COM0 - 0.2)
    tmp = pathlib.Path(dst).parent / "_endcard"
    tmp.mkdir(exist_ok=True)
    head, tail, lst = tmp / "head.mp4", tmp / "tail.mp4", tmp / "list.txt"
    print("ключевой кадр", ks)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-map", "0:v", "-t", "%.6f" % ks, "-c", "copy",
                    str(head)], check=True)
    n = int(round((dur - ks) * FPS))
    p = subprocess.Popen(["nice", "-n", "10", "ffmpeg", "-v", "error", "-y", "-ss", "%.6f" % ks, "-i", src,
                          "-f", "rawvideo", "-pix_fmt", "rgba", "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-",
                          "-filter_complex", "[0:v][1:v]overlay=eof_action=pass:shortest=0,format=yuv420p[v]",
                          "-map", "[v]", "-frames:v", str(n), "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                          "-profile:v", "high", "-video_track_timescale", "15360", str(tail)], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(ks + i / FPS).tobytes())
    p.stdin.close()
    assert p.wait() == 0
    lst.write_text("file 'head.mp4'\nfile 'tail.mp4'\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", src,
                    "-map", "0:v", "-map", "1:a", "-c", "copy", "-movflags", "+faststart", dst], check=True)
    print("готово", dst)


if __name__ == "__main__":
    main()
