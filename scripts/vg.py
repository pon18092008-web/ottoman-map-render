"""VoiceGen: озвучка сценария шаблоном «спикер» + SRT по предложениям.

python3 scripts/vg.py script/pilot_script.md build/voice
"""
import json
import os
import pathlib
import re
import sys
import time
import urllib.request
import uuid

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = "https://api.qw1voicegencore.pro"
VOICE_ID = "TUQNWEvVPBLzMBSVDPUA"  # Alex Bell - Deep and Confident (ElevenLabs, ru)
VOICE_SOURCE = "elevenlabs"
# template_id не используем: шаблон отключает include_timestamps


def env():
    for line in (ROOT / ".env").read_text().splitlines():
        k, _, v = line.partition("=")
        os.environ.setdefault(k.strip(), v.strip())
    return os.environ["VOICEGEN_API_KEY"]


def call(method, path, key, body=None, raw=False):
    req = urllib.request.Request(BASE + path if path.startswith("/") else path, method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Authorization": "Bearer " + key, "User-Agent": "video-pipeline/1.0",
                                          "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            data = r.read()
    except urllib.error.HTTPError as e:
        sys.exit("HTTP %s %s: %s" % (e.code, path, e.read().decode(errors="replace")[:800]))
    return data if raw else json.loads(data)


def fetch(url):
    url = url if url.startswith("http") else BASE + url
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "video-pipeline/1.0"}),
                                timeout=180) as r:
        return r.read()


# Cartesia не склоняет годы: «В 1610 году» → «в одна тысяча шестьсот десять году».
# Поэтому годы в озвучке пишем словами в нужном падеже (сценарий остаётся с цифрами).
SAY = [
    ("8 ноября 1519 года", "Восьмого ноября тысяча пятьсот девятнадцатого года"),
    ("2 января 1492 года", "второго января тысяча четыреста девяносто второго года"),
    ("3 августа 1492 года", "Третьего августа тысяча четыреста девяносто второго года"),
    ("12 октября", "двенадцатого октября"),
    ("13 августа 1521 года", "Тринадцатого августа тысяча пятьсот двадцать первого года"),
    ("VIII века", "восьмого века"), ("XIII века", "тринадцатого века"), ("XVIII века", "восемнадцатого века"),
    ("XIX век", "Девятнадцатый век"),
    ("Карл V", "Карл Пятый"), ("Филипп II", "Филипп Второй"), ("Карл II", "Карл Второй"),
    ("Тупака Амару II", "Тупака Амару Второго"),
    ("98-го года", "девяносто восьмого года"),
]


_HUND = ["", "сто", "двести", "триста", "четыреста", "пятьсот", "шестьсот", "семьсот", "восемьсот", "девятьсот"]
_TENS = ["", "", "двадцать", "тридцать", "сорок", "пятьдесят", "шестьдесят", "семьдесят", "восемьдесят", "девяносто"]
_ORD1 = ["", "первый", "второй", "третий", "четвёртый", "пятый", "шестой", "седьмой", "восьмой", "девятый",
         "десятый", "одиннадцатый", "двенадцатый", "тринадцатый", "четырнадцатый", "пятнадцатый", "шестнадцатый",
         "семнадцатый", "восемнадцатый", "девятнадцатый"]
_ORD10 = ["", "", "двадцатый", "тридцатый", "сороковой", "пятидесятый", "шестидесятый", "семидесятый",
          "восьмидесятый", "девяностый"]
_ORD100 = ["", "сотый", "двухсотый", "трёхсотый", "четырёхсотый", "пятисотый", "шестисотый", "семисотый",
           "восьмисотый", "девятисотый"]


def _decline(word, case):
    if case == "nom":
        return word
    if word.endswith("ий"):  # третий
        return word[:-2] + {"gen": "ьего", "dat": "ьему", "prep": "ьем", "ins": "ьим"}[case]
    return word[:-2] + {"gen": "ого", "dat": "ому", "prep": "ом", "ins": "ым"}[case]


def year_words(y, case):
    """1721, gen → «тысяча семьсот двадцать первого» (порядковое числительное в падеже)."""
    th, h, r = y // 1000, (y // 100) % 10, y % 100
    parts = [] if th == 0 else (["тысяча"] if th == 1 else ["две тысячи"])
    if r == 0:
        last = _ORD100[h] if h else "тысячный"
        return " ".join(parts + [_decline(last, case)])
    if h:
        parts.append(_HUND[h])
    if r < 20:
        last = _ORD1[r]
    elif r % 10 == 0:
        last = _ORD10[r // 10]
    else:
        parts.append(_TENS[r // 10])
        last = _ORD1[r % 10]
    return " ".join(parts + [_decline(last, case)])


def _years(text):
    def rep(m):
        pre, y, suf = m.group(1) or "", int(m.group(2)), m.group(3)
        if suf.startswith("-м"):
            return pre + year_words(y, "prep")
        case = {"год": "nom", "года": "gen", "году": "dat" if pre.strip().lower() == "к" else "prep",
                "годом": "ins"}[suf.strip()]
        return pre + year_words(y, case) + " " + suf.strip()
    return re.sub(r"(\b[Кк] )?(\d{1,4})( год(?:ом|ам|у|а)?\b|-м\b)", rep, text)


def speakable(text):
    for a, b in SAY:
        text = text.replace(a, b)
    text = _years(text)
    if text and text[-1] not in ".!?»:":
        text += "."
    left = re.findall(r"\d+", text)
    if left:
        sys.exit("Год без словесной формы в SAY: %s — «%s»" % (left, text))
    return text


def phrases(md):
    """Строки вида «N. текст [экран]» → чистый текст фраз."""
    out = []
    for line in md.splitlines():
        m = re.match(r"\s*\d+\.\s+(.*)", line)
        if m:
            out.append(re.sub(r"\[.*?\]", "", m.group(1)).strip())
    return out


def main():
    src, dst = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    dst.mkdir(parents=True, exist_ok=True)
    key = env()
    lines = phrases(src.read_text())
    (dst / "phrases.json").write_text(json.dumps(lines, ensure_ascii=False, indent=1))
    idfile = dst / "client_task_id.txt"  # повтор после обрыва — тот же ID, без дубля
    cid = idfile.read_text().strip() if idfile.exists() else str(uuid.uuid4())
    idfile.write_text(cid)
    task = call("POST", "/api/v1/client/tasks", key, {
        "text": "\n\n".join(speakable(l) for l in lines), "voice_id": VOICE_ID, "voice_source": VOICE_SOURCE, "model_id": "sonic-3.6",
        "voice_engine_settings": {"speed": 100, "volume": 100}, "filename": "voice.mp3",
        "include_timestamps": True, "timestamps_granularity": "sentence",
        "client_task_id": cid, "result_format": "single"})["task"]
    print("task", task["task_id"], task["status"], flush=True)
    while task["status"] in ("queued", "running"):
        time.sleep(3)
        task = call("GET", "/api/v1/client/tasks/" + task["task_id"], key)["task"]
        print(" ", task["status"], task.get("progress"), flush=True)
    if task["status"] != "done":
        sys.exit("ошибка: %s" % (task.get("error_message") or task["status"]))
    # Ссылки подписанные и ведут на S3: качаем БЕЗ заголовка авторизации
    (dst / "voice.mp3").write_bytes(fetch(task["public_download_url"]))
    if task.get("timestamps_url"):
        (dst / "voice.srt").write_bytes(fetch(task["timestamps_url"]))
    print("готово:", dst / "voice.mp3")


if __name__ == "__main__":
    main()
