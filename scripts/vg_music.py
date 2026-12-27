"""VoiceGen: фоновая музыка. python3 scripts/vg_music.py build/music <длина_мс>"""
import json
import os
import pathlib
import sys
import time
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from vg import call, env, fetch  # noqa: E402

PROMPT = ("Cinematic documentary underscore for a history video about the rise of the Russian Empire: "
          "slow, dark and majestic, low strings and cellos, soft orchestral percussion, distant choir pads, "
          "subtle Russian folk feel, steady tension that builds gently, no vocals, no lyrics, "
          "stays quiet in the background under narration")


def main():
    dst = pathlib.Path(sys.argv[1])
    dst.mkdir(parents=True, exist_ok=True)
    length = int(sys.argv[2]) if len(sys.argv) > 2 else 150000
    key = env()
    idf = dst / "client_request_id.txt"
    rid = idf.read_text().strip() if idf.exists() else str(uuid.uuid4())
    idf.write_text(rid)
    t = call("POST", "/api/v1/client/media/music", key, {
        "prompt": os.environ.get("MUSIC_PROMPT", PROMPT), "force_instrumental": True, "music_length_ms": length, "n_variants": int(sys.argv[3]) if len(sys.argv) > 3 else 2, "model_id": "music_v2",
        "name": "empire_pilot", "client_request_id": rid})
    t = t.get("task", t)
    while t["status"] in ("queued", "running"):
        time.sleep(5)
        t = call("GET", "/api/v1/client/media/tasks/%s" % t["id"], key)
        t = t.get("task", t)
        print(" ", t["status"], t.get("progress"), flush=True)
    if t["status"] not in ("completed", "partially_completed"):
        sys.exit("музыка: %s %s" % (t["status"], t.get("error_message")))
    for f in t["files"]:
        if f.get("download_url"):
            (dst / ("music_%s%d.mp3" % (os.environ.get("MUSIC_TAG", ""), f["index"]))).write_bytes(fetch(f["download_url"]))
            print("✓", dst / ("music_%d.mp3" % f["index"]))


if __name__ == "__main__":
    main()
