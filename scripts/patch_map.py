"""Вклеивает перерисованные куски (patch_<кадр>.mp4 из render.py --window) в map.mp4.

EP=full python3 scripts/patch_map.py
"""
import os
import pathlib
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
EP = os.environ.get("EP", "")
B = ROOT / "build" / EP if EP else ROOT / "build"
FPS = 30

patches = sorted(B.glob("patch_*.mp4"))
if not patches:
    raise SystemExit("нет patch_*.mp4")
inputs, chain, last = ["-i", str(B / "map.mp4")], [], "[0:v]"
for k, p in enumerate(patches, 1):
    t0 = int(p.stem.split("_")[1]) / FPS
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                             capture_output=True, text=True).stdout)
    inputs += ["-i", str(p)]
    chain.append("[%d:v]setpts=PTS-STARTPTS+%.4f/TB[p%d]" % (k, t0, k))
    chain.append("%s[p%d]overlay=eof_action=pass:enable='between(t,%.4f,%.4f)'[v%d]" % (last, k, t0, t0 + d - 0.5 / FPS, k))
    last = "[v%d]" % k
    print("кусок %s: %.2f–%.2f с" % (p.name, t0, t0 + d))
tmp = B / "map_patched.mp4"
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *inputs, "-filter_complex", ";".join(chain), "-map", last,
                "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS), str(tmp)],
               check=True)
tmp.replace(B / "map.mp4")
for p in patches:
    p.unlink()
print("map.mp4 обновлён")
