"""Контрольные кадры в облаке: python3 scripts/stills.py <часть> <всего> [доля сцены] → out_check/s_NNN.jpg"""
import os
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import render as R  # noqa: E402

part, total = int(sys.argv[1]), int(sys.argv[2])
at = float(sys.argv[3]) if len(sys.argv) > 3 else 0.72
only = pathlib.Path("check.txt").read_text().split() if pathlib.Path("check.txt").exists() else []
want = [int(x) for x in only] or list(range(1, len(R.SCENES) + 1))
tl = R.make_timeline()
r = R.Renderer(tl)
os.makedirs("out_check", exist_ok=True)
for n in want[part::total]:
    s = tl.scenes[n - 1]
    im = r.frame(s["t0"] + (s["t1"] - s["t0"]) * at)
    im.save("out_check/s_%03d.jpg" % n, quality=88)
    print(n, flush=True)
