"""Финальная сборка: карта + ИИ-вставки + голос + музыка → out/pilot.mp4

python3 scripts/compose.py
"""
import json
import os
import pathlib
import re
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
EP = os.environ.get("EP", "")
B = ROOT / "build" / EP if EP else ROOT / "build"
FADE = 0.35
SFX_VOL = 1.75  # эффекты громко


def run(cmd):
    subprocess.run(cmd, check=True)


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                                capture_output=True, text=True).stdout)


def cropbox(p):
    """Находит чёрные полосы (леттербокс) у ИИ-ролика."""
    r = subprocess.run(["ffmpeg", "-ss", "1", "-i", str(p), "-t", "3", "-vf", "cropdetect=24:2:0", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    m = re.findall(r"crop=(\d+):(\d+):(\d+):(\d+)", r)
    return tuple(int(x) for x in m[-1]) if m else None


def mood(s):
    """Настроение музыки по сцене: b — бой и марш, c — потери и смерть, a — всё остальное."""
    i = s["i"]
    import scenes
    sc = scenes.SCENES[i - 1]
    if sc.get("battle") or 36 <= i <= 45 or 57 <= i <= 65 or 145 <= i <= 149 or 159 <= i <= 161 or 171 <= i <= 180 or 193 <= i <= 200 or 222 <= i <= 223:
        return "b"
    if i == 30 or 151 <= i <= 155 or 214 <= i <= 219 or 163 <= i <= 166 or 181 <= i <= 186 or 224 == i or 228 <= i <= 232 or 244 <= i <= 262 or i == 273:
        return "c"
    return "a"


def music_bed(total):
    """Куски по 30 с подбираются под настроение сцен, внутри настроения варианты идут по кругу."""
    tl = json.loads((B / "timeline.json").read_text())
    seq, length, used = [], 0.0, {"a": 0, "b": 0, "c": 0}
    while length < total + 2:
        w = {"a": 0.0, "b": 0.0, "c": 0.0}
        for s in tl:
            w[mood(s)] += max(0.0, min(s["t1"], length + 27) - max(s["t0"], length))
        m = max(w, key=w.get)
        p = B / "music" / ("music_%s%d.mp3" % (m, used[m] % 4))
        used[m] += 1
        seq.append(p)
        length += dur(p) - (3 if seq[1:] else 0)
    print("музыка:", " ".join(p.stem[-2:] for p in seq))
    out = B / "music_bed.wav"
    inputs = sum([["-i", str(p)] for p in seq], [])
    if len(seq) == 1:
        run(["ffmpeg", "-loglevel", "error", "-y", *inputs, str(out)])
        return out
    chain, last = [], "[0:a]"
    for k in range(1, len(seq)):
        lab = "[m%d]" % k
        chain.append("%s[%d:a]acrossfade=d=3:c1=tri:c2=tri%s" % (last, k, lab))
        last = lab
    run(["ffmpeg", "-loglevel", "error", "-y", *inputs, "-filter_complex", ";".join(chain), "-map", last, str(out)])
    return out


def main():
    tl = json.loads((B / "timeline.json").read_text())
    total = dur(B / "map.mp4")
    bed = music_bed(total)
    inputs = ["-i", str(B / "map.mp4"), "-i", str(B / "voice/voice.mp3"), "-i", str(bed), "-i", str(B / "sfx.wav")]
    vf, af, vlast = [], [], "[0:v]"
    amb = []
    k = 4
    for s in tl:
        if not s.get("clip"):
            continue
        import importlib
        SCENES = importlib.import_module("scenes_" + EP if EP else "scenes").SCENES
        delay = SCENES[s["i"] - 1].get("clip_delay", 0.0)
        t0, t1 = s["t0"] + delay, s["t1"]
        d = t1 - t0
        src = ROOT / "assets/gen" / (s["clip"] + ".mp4")
        cb = cropbox(src)
        crop = ""
        if cb and cb[1] < 700:  # есть полосы: режем их и подгоняем под 16:9 по центру
            w, h, x, y = cb
            nw = int(h * 16 / 9) // 2 * 2
            crop = "crop=%d:%d:%d:%d," % (nw, h, x + (w - nw) // 2, y)
        inputs += ["-i", str(src)]
        vf.append("[%d:v]trim=0:%.3f,setpts=PTS-STARTPTS,%sscale=1920:1080:force_original_aspect_ratio=increase,"
                  "crop=1920:1080,fps=60,format=yuva420p,fade=in:st=0:d=%.2f:alpha=1,fade=out:st=%.3f:d=%.2f:alpha=1,"
                  "setpts=PTS+%.3f/TB[c%d]" % (k, d, crop, FADE, d - FADE, FADE, t0, k))
        vf.append("%s[c%d]overlay=eof_action=pass:enable='between(t,%.3f,%.3f)'[v%d]" % (vlast, k, t0, t1, k))
        vlast = "[v%d]" % k
        # родной звук ИИ-ролика (ветер, вёсла) — тихо, под голосом
        af.append("[%d:a]atrim=0:%.3f,asetpts=PTS-STARTPTS,afade=in:d=0.3,afade=out:st=%.3f:d=0.4,volume=0.35,"
                  "adelay=%d|%d[a%d]" % (k, d, d - 0.4, t0 * 1000, t0 * 1000, k))
        amb.append("[a%d]" % k)
        k += 1
    # голос + музыка с приглушением под речь
    af.append("[1:a]aformat=sample_rates=48000:channel_layouts=stereo,loudnorm=I=-16:TP=-2:LRA=7,aresample=48000,asplit=3[vo][vok][vok2]")  # выравниваем только голос
    af.append("[2:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=0.9,afade=in:d=1.5,"
              "afade=out:st=%.2f:d=2.5[mus]" % (total - 2.5))
    af.append("[mus][vok]sidechaincompress=threshold=0.06:ratio=2:attack=30:release=600[duck]")
    # звуковые эффекты (scripts/sfx.py) — поверх, слегка приглушаются под речь
    af.append("[3:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=%.2f[sfx0]" % SFX_VOL)
    af.append("[sfx0][vok2]sidechaincompress=threshold=0.05:ratio=2.5:attack=20:release=300[sfx]")
    af.append("[vo][duck][sfx]%samix=inputs=%d:normalize=0:duration=longest,alimiter=limit=0.89:level=false[aout]"
              % ("".join(amb), 3 + len(amb)))
    out = ROOT / "out" / ((EP or "alexander_raw") + ".mp4")
    out.parent.mkdir(exist_ok=True)
    # без ИИ-вставок картинку не трогаем: копируем поток карты как есть
    vcodec = ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p"] if vf else ["-c:v", "copy"]
    run(["ffmpeg", "-loglevel", "error", "-y", *inputs, "-filter_complex", ";".join(vf + af),
         "-map", vlast if vf else "0:v", "-map", "[aout]", "-t", "%.3f" % total, *vcodec,
         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)])
    print(out, "%.1f с" % dur(out))


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    main()
