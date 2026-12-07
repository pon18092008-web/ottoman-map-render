"""Шортсы 1080×1920 из out/british_empire.mp4: видео по центру на размытом фоне, заголовок сверху, субтитры снизу.

python3 scripts/shorts.py [номер]
"""
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "out" / "british_empire.mp4"
TL = ROOT / "build" / "timeline.json"
OUT = ROOT / "out" / "shorts"
import os
FONTS = os.environ.get("FONT_DIR", "/System/Library/Fonts/Supplemental")

# (файл, заголовок, начало, конец) — время по полному видео, границы фраз из build/timeline.json
SHORTS = [
    ("01_chetvert_mira", "КАК ОСТРОВ ЗАХВАТИЛ\\NЧЕТВЕРТЬ МИРА?", 0.0, 30.2),
    ("02_drake_armada", "ПИРАТЫ КОРОЛЕВЫ\\NПРОТИВ ИСПАНИИ", 62.28, 99.13),
    ("03_poterya_ameriki", "КАК БРИТАНИЯ\\NПОТЕРЯЛА АМЕРИКУ", 344.81, 402.04),
    ("04_irlandiya_golod", "ГОЛОД, КОТОРЫЙ\\NОПУСТОШИЛ ИРЛАНДИЮ", 581.67, 602.04),
    ("05_opium_gonkong", "ПОЧЕМУ ГОНКОНГ\\NБЫЛ БРИТАНСКИМ?", 602.04, 660.37),
    ("06_kabul", "ИЗ 16 000\\NДОШЁЛ ОДИН", 735.47, 764.6),
    ("07_suec", "КАНАЛ, КУПЛЕННЫЙ\\NЗА 4 МИЛЛИОНА", 779.95, 818.83),
    ("08_roanok", "КОЛОНИЯ, КОТОРАЯ\\NБЕССЛЕДНО ИСЧЕЗЛА", 102.6, 119.06),
    ("09_plessi", "3 000 ПРОТИВ\\N50 000", 287.86, 320.73),
    ("10_avstraliya", "КАК ТЮРЬМА СТАЛА\\NКОНТИНЕНТОМ", 431.68, 462.22),
    ("11_belyi_dom", "БРИТАНЦЫ СОЖГЛИ\\NБЕЛЫЙ ДОМ", 494.38, 512.07),
    ("12_zulusy", "ЗУЛУСЫ ПРОТИВ\\NИМПЕРИИ", 821.07, 835.06),
    ("13_cherchill", "ОДНИ ПРОТИВ\\NГИТЛЕРА", 1069.41, 1101.26),
    ("14_folklendy", "ФЛОТ ЗА 13 000 КМ\\NРАДИ ОСТРОВОВ", 1224.57, 1240.17),
]


def ts(t):
    h, r = divmod(max(t, 0), 3600)
    m, s = divmod(r, 60)
    return "%d:%02d:%05.2f" % (h, m, s)


def srt():
    """Фразы сценария (с цифрами) по времени из timeline.json, порезанные на куски до ~30 знаков."""
    import json
    out = []
    for ph in json.loads(TL.read_text()):
        words, chunks, cur = ph["text"].split(), [], ""
        for w in words:
            if cur and len(cur) + 1 + len(w) > 30:
                chunks.append(cur)
                cur = w
            else:
                cur = (cur + " " + w).strip()
        chunks.append(cur)
        tot = sum(len(c) for c in chunks)
        a, span = ph["t0"], ph["t1"] - ph["t0"] - 0.25
        for c in chunks:
            b = a + span * len(c) / tot
            out.append((a, b, c))
            a = b
    return out


def ass(title, t0, t1, subs):
    dur = t1 - t0 + 0.6
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Title,Arial,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,0,0,1,6,3,8,60,60,230,1
Style: Sub,Arial,74,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,0,0,1,5,2,8,50,50,1250,1
Style: Cta,Arial,54,&H0000D7FF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,0,0,1,4,2,8,60,60,1600,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = ["Dialogue: 0,%s,%s,Title,,0,0,0,,{\\fad(250,0)}%s" % (ts(0), ts(dur), title)]
    for a, b, txt in subs:
        if a >= t0 - 0.3 and a < t1 - 0.2:
            ev.append("Dialogue: 0,%s,%s,Sub,,0,0,0,,%s" % (ts(a - t0), ts(min(b, t1) - t0 + 0.05), txt))
    ev.append("Dialogue: 0,%s,%s,Cta,,0,0,0,,{\\fad(300,0)}Полная история — на канале ▶" % (ts(dur - 3.5), ts(dur)))
    return head + "\n".join(ev) + "\n"


def make(k):
    name, title, t0, t1 = SHORTS[k]
    OUT.mkdir(parents=True, exist_ok=True)
    a = OUT / (name + ".ass")
    a.write_text(ass(title, t0, t1, srt()), encoding="utf-8")
    dur = t1 - t0 + 0.6
    fc = ("[0:v]split[a][b];"
          "[a]scale=270:480:force_original_aspect_ratio=increase,crop=270:480,boxblur=8:2,"
          "scale=1080:1920,eq=brightness=-0.18:saturation=0.8[bg];"
          "[b]scale=1080:-2[fg];"
          "[bg][fg]overlay=0:(H-h)/2-40,ass='%s':fontsdir='%s',"
          "fade=t=out:st=%.2f:d=0.4[v];"
          "[0:a]afade=t=out:st=%.2f:d=0.5[au]" % (a, FONTS, dur - 0.4, dur - 0.5))
    out = OUT / (name + ".mp4")
    src, ss = SRC, t0
    seg = ROOT / "segs" / (name + ".mp4")  # в облаке: кусок, вырезанный без перекодирования с ключевого кадра K
    if seg.exists():
        src, ss = seg, t0 - float((ROOT / "segs" / (name + ".k")).read_text())
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", "%.3f" % ss, "-t", "%.3f" % dur, "-i", str(src),
                    "-filter_complex", fc, "-map", "[v]", "-map", "[au]", "-r", "60",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)], check=True)
    print(out, "%.1f с" % dur)


if __name__ == "__main__":
    ks = [int(x) - 1 for x in sys.argv[1:]] or range(len(SHORTS))
    for k in ks:
        make(k)
