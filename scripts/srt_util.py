"""Время фраз из SRT (те же функции, что в render.py)."""
import pathlib
import re
import sys


def srt_times(path):
    blocks = re.split(r"\n\s*\n", pathlib.Path(path).read_text(encoding="utf-8-sig").strip())
    out = []
    for b in blocks:
        lines = b.strip().splitlines()
        m = re.match(r"(\d+):(\d+):(\d+),(\d+) --> (\d+):(\d+):(\d+),(\d+)", lines[1])
        g = [int(x) for x in m.groups()]
        t0 = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000
        t1 = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
        out.append((t0, t1, " ".join(lines[2:])))
    return out


def letters(s):
    return re.sub(r"[^а-яёa-z]", "", s.lower())


def phrase_times(phrases, srt):
    """Фразы сценария → время по SRT: накопленное число букв, внутри блока — линейно
    (сервис иногда склеивает две фразы в один блок субтитров)."""
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    from vg import speakable
    pts = [(0, srt[0][0])]
    cum = 0
    for a, b, txt in srt:
        n = len(letters(txt))
        pts.append((cum, a))
        cum += n
        pts.append((cum, b))
    need = [len(letters(speakable(p))) for p in phrases]
    scale = cum / max(1, sum(need))

    def at(x):
        for (x0, t0), (x1, t1) in zip(pts, pts[1:]):
            if x0 <= x <= x1:
                return t0 if x1 == x0 else t0 + (t1 - t0) * (x - x0) / (x1 - x0)
        return pts[-1][1]
    res, c = [], 0.0
    for n in need:
        res.append((at(c + 0.01), at(c + n * scale)))
        c += n * scale
    return res


