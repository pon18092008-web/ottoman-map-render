"""Озвучка по главам: # — глава (пауза), > — цитата другим голосом, ~N — тишина N секунд.
python3 scripts/vg_parts.py → build/voice/{voice.mp3,voice.srt,phrases.json}; готовые куски не перезаказываются."""
import concurrent.futures as cf
import hashlib
import json
import pathlib
import re
import subprocess
import sys
import time
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import vg  # noqa: E402

ROOT = vg.ROOT
P, D = ROOT / "build/voice_parts", ROOT / "build/voice"
QUOTE = "onwK4e9ZLuTAKqWW03F9"  # Daniel — другой голос для цитат
GAP, QGAP = 0.85, 0.45


def parse():
    """→ [("say", голос, [фразы]) | ("gap", с)]"""
    out, cur = [], []

    def flush():
        nonlocal cur
        if cur:
            out.append(("say", vg.VOICE_ID, cur))
            cur = []
    for l in (ROOT / "script/text.txt").read_text().splitlines():
        l = l.strip()
        if not l:
            continue
        if l[0] == "#":
            flush()
            out.append(("gap", GAP)) if out else None
        elif l[0] == "~":
            flush()
            out.append(("gap", float(l[1:])))
        elif l[0] == ">":
            flush()
            out += [("gap", QGAP), ("say", QUOTE, [l[1:].strip()]), ("gap", QGAP)]
        else:
            cur.append(l)
    flush()
    return out


def make(voice, lines, key):
    text = "\n\n".join(vg.speakable(l) for l in lines)
    h = hashlib.sha1((voice + text).encode()).hexdigest()[:12]
    mp3, srt, idf = P / (h + ".mp3"), P / (h + ".srt"), P / (h + ".id")
    if mp3.exists() and srt.exists():
        return h
    cid = idf.read_text() if idf.exists() else str(uuid.uuid4())
    idf.write_text(cid)
    t = vg.call("POST", "/api/v1/client/tasks", key, {
        "text": text, "voice_id": voice, "voice_source": "elevenlabs", "model_id": "sonic-3.6",
        "voice_engine_settings": {"speed": 100, "volume": 100}, "filename": "voice.mp3", "include_timestamps": True,
        "timestamps_granularity": "sentence", "client_task_id": cid, "result_format": "single"})["task"]
    while t["status"] in ("queued", "running"):
        time.sleep(3)
        t = vg.call("GET", "/api/v1/client/tasks/" + t["task_id"], key)["task"]
    if t["status"] != "done":
        idf.unlink(missing_ok=True)  # отказ (например, лимит) — следующая попытка с новым номером
        raise RuntimeError("%s: %s" % (lines[0][:40], t.get("error_message") or t["status"]))
    srt.write_bytes(vg.fetch(t["timestamps_url"]))
    mp3.write_bytes(vg.fetch(t["public_download_url"]))
    print("✓", lines[0][:50], flush=True)
    return h


def dur(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)], capture_output=True, text=True).stdout)


def ts(x):
    ms = int(round(x * 1000))
    return "%02d:%02d:%02d,%03d" % (ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000)


def main():
    P.mkdir(parents=True, exist_ok=True)
    D.mkdir(parents=True, exist_ok=True)
    key, parts = vg.env(), parse()
    say = [p for p in parts if p[0] == "say"]
    if "--test" in sys.argv:
        say = [p for p in say if p[1] == QUOTE][:2] + say[:1]
    with cf.ThreadPoolExecutor(3) as ex:
        ids = dict(zip([id(p) for p in say], ex.map(lambda p: make(p[1], p[2], key), say)))
    if "--test" in sys.argv:
        return
    from srt_util import srt_times, phrase_times
    t, k, srt, inp, times, phrases = 0.0, 0, [], [], [], []
    for p in parts:
        if p[0] == "gap":
            inp.append(("gap", p[1]))
            t += p[1]
            continue
        h = ids[id(p)]
        wav = P / (h + ".wav")
        if not wav.exists():
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(P / (h + ".mp3")), "-ar", "48000", "-ac", "1", str(wav)], check=True)
        s = srt_times(P / (h + ".srt"))
        for a, b in phrase_times(p[2], s):
            times.append((t + a, t + b))
        for a, b, x in s:
            k += 1
            srt.append("%d\n%s --> %s\n%s\n" % (k, ts(t + a), ts(t + b), x))
        phrases += p[2]
        inp.append(("wav", wav))
        t += dur(wav)
    import wave
    with wave.open(str(D / "voice.wav"), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(48000)
        for kind, v in inp:
            if kind == "gap":
                w.writeframes(b"\0\0" * int(v * 48000))
            else:
                with wave.open(str(v)) as r:
                    w.writeframes(r.readframes(r.getnframes()))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(D / "voice.wav"), "-b:a", "192k", str(D / "voice.mp3")], check=True)
    (D / "voice.srt").write_text("\n".join(srt))
    (D / "phrases.json").write_text(json.dumps(phrases, ensure_ascii=False, indent=1))
    (D / "times.json").write_text(json.dumps(times))
    print("фраз", len(phrases), "длина %.1f мин" % (t / 60))


if __name__ == "__main__":
    main()
