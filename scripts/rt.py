"""RoyalTechno: пакетная генерация картинок/видео по списку задач, по правилам API.

python3 scripts/rt.py assets/jobs.json assets/
jobs.json: [{"name": "peter", "model": "nano-banana-pro", "input": {...}}, ...]
Вход может ссылаться на готовую картинку: "start_image_url": "@peter" → output.url задачи peter.

Правила (https://royaltechno.ai/api-docs#rules): один цикл опроса, ETag/If-None-Match,
5 с для картинок, 10 с для видео; Idempotency-Key на каждую задачу хранится в state.json —
повторный запуск не создаёт дублей и не платит дважды; 4xx — стоп, 503/429 — пауза по Retry-After.
"""
import json
import os
import pathlib
import sys
import time
import urllib.error
import urllib.request
import uuid

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = "https://api.royaltechno.cc"
UA = "video-pipeline/1.0"
MAX_IN_FLIGHT = 6
VIDEO = ("veo", "seedance", "omni", "grok")


def key():
    for line in (ROOT / ".env").read_text().splitlines():
        k, _, v = line.partition("=")
        os.environ.setdefault(k.strip(), v.strip())
    return os.environ["ROYALTECHNO_API_KEY"]


def http(method, path, body=None, headers=None):
    h = {"Authorization": "Bearer " + key(), "User-Agent": UA, "Content-Type": "application/json", **(headers or {})}
    req = urllib.request.Request(BASE + path, method=method, headers=h,
                                 data=json.dumps(body).encode() if body is not None else None)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, dict(r.headers), json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        txt = e.read().decode(errors="replace")
        try:
            data = json.loads(txt)
        except ValueError:
            data = {"error": {"message": txt[:300]}}
        return e.code, dict(e.headers), data


def download(url, dst):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=300) as r:
        dst.write_bytes(r.read())


def main():
    jobs = json.loads(pathlib.Path(sys.argv[1]).read_text())
    out = pathlib.Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    sfile = out / "state.json"
    state = json.loads(sfile.read_text()) if sfile.exists() else {}

    def save():
        sfile.write_text(json.dumps(state, ensure_ascii=False, indent=1))

    def resolve(inp):
        r = {}
        for k, v in inp.items():
            if isinstance(v, str) and v.startswith("@"):
                src = state.get(v[1:], {})
                if src.get("status") != "succeeded":
                    return None  # зависимость ещё не готова
                v = src["url"]
            r[k] = v
        return r

    etags = {}
    while True:
        pending = [j for j in jobs if state.get(j["name"], {}).get("status") not in ("succeeded", "failed")]
        if not pending:
            break
        active = [j for j in pending if state.get(j["name"], {}).get("id")]
        # отправка новых, пока окно не заполнено
        for j in pending:
            if len(active) >= MAX_IN_FLIGHT:
                break
            st = state.setdefault(j["name"], {})
            if st.get("id"):
                continue
            inp = resolve(j["input"])
            if inp is None:
                continue
            st.setdefault("idem", str(uuid.uuid4()))
            save()
            code, hdr, data = http("POST", "/v1/jobs", {"model": j["model"], "input": inp},
                                   {"Idempotency-Key": st["idem"]})
            if code in (200, 201):
                st["id"] = data["id"]
                st["status"] = data.get("status")
                active.append(j)
                print("→ %-14s %s" % (j["name"], data["id"]), flush=True)
            elif code in (429, 503):
                wait = int(hdr.get("Retry-After") or 30)
                print("  %s: %s, жду %d с" % (j["name"], code, wait), flush=True)
                time.sleep(wait)
                break
            else:
                st["status"] = "failed"
                st["error"] = data.get("error")
                print("✗ %-14s HTTP %s %s" % (j["name"], code, data.get("error")), flush=True)
            save()
        # один цикл опроса для всех активных
        for j in active:
            st = state[j["name"]]
            h = {"If-None-Match": etags[st["id"]]} if st["id"] in etags else {}
            code, hdr, data = http("GET", "/v1/jobs/" + st["id"], headers=h)
            if code == 304:
                continue
            if code != 200:
                print("  опрос %s: HTTP %s" % (j["name"], code), flush=True)
                continue
            if hdr.get("ETag"):
                etags[st["id"]] = hdr["ETag"]
            st["status"] = data["status"]
            if data["status"] == "succeeded":
                url = data["output"]["url"]
                st["url"] = url
                ext = pathlib.Path(url.split("?")[0]).suffix or ".bin"
                download(url, out / (j["name"] + ext))
                st["file"] = j["name"] + ext
                print("✓ %-14s %s" % (j["name"], st["file"]), flush=True)
            elif data["status"] == "failed":
                st["error"] = data.get("error")
                print("✗ %-14s %s" % (j["name"], (data.get("error") or {}).get("message")), flush=True)
            save()
        anyvideo = any(m in j["model"] for j in active for m in VIDEO)
        time.sleep(10 if anyvideo else 5)
    bad = [n for n, s in state.items() if s.get("status") == "failed"]
    print("Готово. Ошибки: %s" % (bad or "нет"))


if __name__ == "__main__":
    main()
