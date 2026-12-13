import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts"))
import render, geo
tl = render.make_timeline()
i = [k for k, s in enumerate(tl.scenes) if s.get("layer") == "1790"][0]
s = tl.scenes[i]
cam = (-18.5, 10.0, 22000)
s.update(cam=cam, names_off=True, badge="", labels=[], arrows=[], marks=[], units=[], stats=[], regions=[])
for k in ("title", "portrait", "inset", "clip", "reveal", "route", "plate"):
    s.pop(k, None)
tl.scenes[i - 1].update(cam=cam)
r = render.Renderer(tl)
im = r.frame(s["t1"] - 0.05)
im.save(render.B / "thumb_map.png")
c = render.Cam(*cam)
for n, lo, la in [("Madrid", -3.7, 40.4), ("Seville", -6.0, 37.4), ("Mexico", -99.1, 19.4), ("Lima", -77.0, -12.0),
                  ("Havana", -82.4, 23.1), ("BuenosAires", -58.4, -34.6), ("Bogota", -74.1, 4.7), ("SanFrancisco", -122.4, 37.8),
                  ("NewOrleans", -90.1, 30.0), ("Potosi", -65.7, -19.6)]:
    x, y = c.to_px(*geo.proj_xy(lo, la))
    print(n, round(x / render.SS), round(y / render.SS))
print(i, im.size)
