"""Звуковые эффекты по сценам → build/sfx.wav (синтез, без внешних файлов).

uv run --with numpy --with scipy python scripts/sfx.py [--preview T0 T1]
События: перелёт камеры — «вжух»; присоединение земель — низкий удар с гулом; стрелки — короткий свист;
войска — барабаны; корабли — плеск; пожар — треск; битва (x) — лязг металла; точка-пульс — мягкий «пинг»;
портрет/картинка — шорох; смена года на плашке — щелчок; цифры — «поп»; заголовок — кинематографичный удар;
в конце — клики курсора и колокольчик.
"""
import json
import math
import pathlib
import sys
import wave

import numpy as np
from scipy.signal import butter, sosfilt

sys.path.insert(0, str(pathlib.Path(__file__).parent))
ROOT = pathlib.Path(__file__).resolve().parent.parent
B = ROOT / "build"
SR = 48000
RNG = np.random.default_rng(11)


def env(n, a, d, curve=4.0):
    """Атака a и экспоненциальное затухание (в долях от n)."""
    t = np.linspace(0, 1, n, dtype=np.float32)
    att = np.clip(t / max(a, 1e-4), 0, 1)
    dec = np.exp(-curve * np.clip((t - a) / max(d, 1e-4), 0, None))
    return att * dec


def bp(x, lo, hi, order=2):
    sos = butter(order, [lo / (SR / 2), min(hi, SR / 2 - 100) / (SR / 2)], btype="band", output="sos")
    return sosfilt(sos, x).astype(np.float32)


def lp(x, f, order=2):
    return sosfilt(butter(order, f / (SR / 2), output="sos"), x).astype(np.float32)


def norm(x, peak):
    m = np.abs(x).max()
    return x / m * peak if m > 0 else x


def whoosh(d=0.9, f0=300, f1=2400, peak=0.35):
    """Вжух: шум через полосовой фильтр, центр частоты едет вверх и обратно, пик посередине."""
    n = int(d * SR)
    noise = RNG.normal(size=n).astype(np.float32)
    out = np.zeros(n, np.float32)
    seg = 1024
    for i in range(0, n, seg):
        p = i / n
        fc = f0 + (f1 - f0) * math.sin(math.pi * p) ** 1.5
        out[i:i + seg] = bp(noise[max(0, i - 2048):i + seg], fc * 0.6, fc * 1.6)[-min(seg, n - i):]
    e = np.sin(np.pi * np.linspace(0, 1, n)) ** 2.2
    return norm(out * e, peak)


def boom(d=1.8, f0=70, f1=38, peak=0.6, rumble=0.35):
    """Низкий удар с падением тона + гул (присоединение земель, заголовок)."""
    n = int(d * SR)
    t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t * 6)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * env(n, 0.005, 0.35, 5)
    click = lp(RNG.normal(size=n).astype(np.float32), 900) * env(n, 0.001, 0.02, 8) * 0.6
    rum = lp(RNG.normal(size=n).astype(np.float32), 120, 4) * env(n, 0.08, 0.9, 3) * rumble * 6
    return norm(body + click + rum, peak)


def drum(peak=0.45):
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    f = 55 + 60 * np.exp(-t * 30)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.3, 6)
    skin = bp(RNG.normal(size=n).astype(np.float32), 150, 1200) * env(n, 0.001, 0.05, 8) * 0.5
    return norm(body + skin, peak)


def drums(k=3, gap=0.32, peak=0.42):
    out = np.zeros(int((gap * (k - 1) + 0.6) * SR), np.float32)
    for i in range(k):
        h = drum(peak * (1.0 if i == k - 1 else 0.8))
        s = int(i * gap * SR)
        out[s:s + len(h)] += h
    return out


def clash(peak=0.3):
    """Лязг металла: негармонические частоты + шумовой удар."""
    n = int(1.2 * SR)
    t = np.arange(n) / SR
    parts = [(1830, 1.0), (2710, 0.7), (3920, 0.5), (5240, 0.35), (1250, 0.4)]
    ring = sum(a * np.sin(2 * np.pi * f * t + RNG.uniform(0, 6)) * np.exp(-t * (6 + f / 900)) for f, a in parts)
    hit = bp(RNG.normal(size=n).astype(np.float32), 1500, 9000) * env(n, 0.001, 0.03, 8)
    return norm(ring * 0.5 + hit, peak)


def crackle(d=1.6, peak=0.22):
    n = int(d * SR)
    out = np.zeros(n, np.float32)
    for _ in range(int(d * 45)):
        s = RNG.integers(0, n - 400)
        L = RNG.integers(40, 300)
        out[s:s + L] += RNG.normal(size=L).astype(np.float32) * np.exp(-np.arange(L) / (L / 4)) * RNG.uniform(0.2, 1)
    roar = lp(RNG.normal(size=n).astype(np.float32), 500) * 0.25
    out = bp(out, 800, 7000) + roar
    return norm(out * np.sin(np.pi * np.linspace(0, 1, n)) ** 0.6, peak)


def splash(peak=0.22):
    n = int(1.1 * SR)
    w = bp(RNG.normal(size=n).astype(np.float32), 300, 3500) * env(n, 0.05, 0.6, 4)
    return norm(w, peak)


def ping(f=880, peak=0.14):
    n = int(0.9 * SR)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2.01 * t)
    return norm(s * np.exp(-t * 6) * np.clip(t / 0.003, 0, 1), peak)


def click(peak=0.18):
    n = int(0.06 * SR)
    s = bp(RNG.normal(size=n).astype(np.float32), 1800, 6000) * env(n, 0.001, 0.15, 10)
    return norm(s, peak)


def pop(peak=0.16):
    n = int(0.18 * SR)
    t = np.arange(n) / SR
    f = 500 + 900 * np.exp(-t * 40)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 28)
    return norm(s, peak)


def rustle(peak=0.16):
    return whoosh(0.45, 1500, 5000, peak)


def bell(peak=0.22):
    n = int(2.0 * SR)
    t = np.arange(n) / SR
    s = sum(a * np.sin(2 * np.pi * 1320 * r * t) * np.exp(-t * (2.5 + r)) for r, a in
            [(1, 1), (2.41, 0.5), (3.0, 0.35), (4.5, 0.2), (0.5, 0.3)])
    return norm(s * np.clip(t / 0.002, 0, 1), peak)


def cam_dist(a, b):
    """Насколько сильно камера переехала: сдвиг центра в ширинах кадра + изменение зума."""
    import geo
    ax, ay = geo.proj_xy(a[0], a[1])
    bx, by = geo.proj_xy(b[0], b[1])
    w = max(a[2], b[2]) * 1000
    return math.hypot(ax - bx, ay - by) / w + abs(math.log(b[2] / a[2]))


def build(total):
    import importlib
    SC = importlib.import_module("scenes").SCENES
    tl = json.loads((B / "timeline.json").read_text())
    out = np.zeros(int((total + 3) * SR), np.float32)
    last = {}

    def put(snd, t, kind=None, gap=0.0, vol=1.0):
        if kind:
            if t - last.get(kind, -99) < gap:
                return
            last[kind] = t
        s = int(t * SR)
        if s < 0 or s >= len(out):
            return
        e = min(len(out), s + len(snd))
        out[s:e] += snd[:e - s] * vol

    prev = None
    for sc in tl:
        s = SC[sc["i"] - 1]
        t0 = sc["t0"]
        if prev is not None and s.get("cam") and prev.get("cam") and tuple(s["cam"]) != tuple(prev["cam"]):
            d = cam_dist(prev["cam"], s["cam"])
            if d > 0.25:  # заметный перелёт — «вжух», сильнее при большом перелёте
                put(whoosh(0.7 + min(0.6, d * 0.2), 250, 1800 + min(1500, d * 400), 0.18 + min(0.17, d * 0.05)),
                    t0 - 0.15, "whoosh", 0.9)
        if s.get("reveal"):
            put(boom(peak=0.5), t0 + 0.05, "boom", 1.5)
        if s.get("title"):
            put(boom(2.4, 60, 32, 0.62, 0.5), t0 + 0.02, "boom", 0.5)
        if s.get("battle"):  # схемы битв: вход — удар, смена фазы — барабаны, свист стрел и лязг
            import scenes as _S
            name, ph = s["battle"]
            pb = (prev or {}).get("battle")
            if not pb or pb[0] != name:
                put(boom(2.2, 62, 34, 0.55, 0.5), t0 + 0.02, "boom", 0.5)
                put(drums(4), t0 + 0.7, "drums", 1.0)
            elif pb[1] != ph:
                put(drums(4, 0.28), t0 + 0.1, "drums", 1.0)
                if _S.BATTLES[name]["arrows"][ph]:
                    put(whoosh(0.6, 500, 3000, 0.2), t0 + 0.2, "arrow", 0.3)
                if name == "trafalgar":
                    put(splash(), t0 + 0.3, "splash", 1.0)
                elif name != "laffrey":  # у Лаффре никто не стрелял — без лязга
                    put(clash(0.26), t0 + 1.3, "clash", 0.8)
                    put(clash(0.18), t0 + 1.95, "clash", 0.5)
                if _S.BATTLES[name].get("fires", {}).get(ph):
                    put(crackle(2.4), t0 + 0.8, "fire", 1.0)
        for ar in s.get("arrows", []):
            dl = ar[3] if len(ar) > 3 else 0.0
            put(whoosh(0.55, 600, 3200, 0.16), t0 + dl, "arrow", 0.35)
        for u in s.get("units", []):
            kind = u[0]
            dl = (u[5] or {}).get("delay", 0.0) if len(u) > 5 and isinstance(u[5], dict) else 0.0
            if kind == "army":
                put(drums(3 if u[4] < 4 else 4), t0 + 0.1 + dl, "drums", 1.4)
            elif kind == "ship":
                put(splash(), t0 + 0.2 + dl, "splash", 1.2)
            elif kind == "fire":
                put(crackle(min(2.5, sc["t1"] - t0)), t0 + 0.1 + dl, "fire", 1.5)
        for mk in s.get("marks", []):
            if mk[0] == "x":
                put(clash(), t0 + 0.15, "clash", 1.0)
            elif mk[0] == "pulse":
                put(ping(), t0 + 0.1, "ping", 1.0)
            elif mk[0] == "?":
                put(ping(660, 0.12), t0 + 0.1, "ping", 1.0)
        if s.get("portrait") and (prev is None or s.get("portrait") != prev.get("portrait")):
            put(rustle(), t0 + 0.02, "card", 0.8)
        if s.get("full") and (prev is None or s["full"][0] != (prev.get("full") or [None])[0]):
            put(rustle(0.14), t0 + 0.02, "card", 0.8)
        if s.get("inset") and (prev is None or s.get("inset") != prev.get("inset")):
            put(rustle(0.14), t0 + 0.02, "card", 0.8)
        if s.get("badge") and (prev is None or s.get("badge") != prev.get("badge")):
            put(click(), t0 + 0.05, "click", 0.6)
        for k_, st in enumerate(s.get("stats", [])):
            put(pop(), t0 + 0.3 + 0.4 * k_, None)
        prev = s
    # концовка: клики курсора по «лайк / подписка / колокольчик» + звон
    import endcard_times as et
    for t in (et.T_LIKE, et.T_SUBC, et.T_BELL):
        put(click(0.3), t, None)
    put(bell(), et.T_BELL + 0.05, None)
    put(pop(0.18), et.T_COM0 + 0.05, None)
    put(whoosh(0.5, 800, 3000, 0.14), et.T_SUB, None)
    return out


def main():
    import subprocess
    total = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                  str(B / "voice/voice.mp3")], capture_output=True, text=True).stdout) + 1.5
    out = build(total)
    out = lp(out, 14000)
    peak = np.abs(out).max()
    if peak > 0.95:
        out *= 0.95 / peak
    pcm = (np.clip(out, -1, 1) * 32767).astype(np.int16)
    st = np.repeat(pcm[:, None], 2, axis=1)
    with wave.open(str(B / "sfx.wav"), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(st.tobytes())
    print(B / "sfx.wav", "%.1f с" % (len(out) / SR))


if __name__ == "__main__":
    main()
