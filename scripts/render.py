"""Рендер анимированной карты по сценам → build/map.mp4 (без звука и без ИИ-вставок).

uv run --with numpy --with pillow --with shapely --with pyproj python scripts/render.py [--still N] [--fps 30]
"""
import argparse
import json
import math
import os
import multiprocessing as mp
import pathlib
import re
import subprocess
import sys

import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import robust  # noqa: E402,F401 — до shapely.ops
from PIL import ImageEnhance, Image, ImageChops, ImageDraw, ImageFilter, ImageFont
from shapely.ops import unary_union
from shapely.geometry import GeometryCollection, LineString, MultiPolygon, Point, Polygon, box

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import geo  # noqa: E402
from tr_en import tr  # noqa: E402  — надписи по-английски
import importlib  # noqa: E402
import os  # noqa: E402

EP = os.environ.get("EP", "")  # пусто — пилот; EP=full — полная версия (build/full, scenes_full.py)
_sc = importlib.import_module("scenes_" + EP if EP else "scenes")
CITY, LAYERS_SPEC, SCENES = _sc.CITY, _sc.LAYERS_SPEC, _sc.SCENES

ROOT = geo.ROOT
B = ROOT / "build" / EP if EP else ROOT / "build"
W, H = 1920, 1080
SS = 2  # суперсэмплинг для сглаживания
FONT_DIR = os.environ.get("FONT_DIR", "/System/Library/Fonts/Supplemental/")

# ---------- палитра в духе образца ----------
OCEAN = (20, 22, 26)
LAND = (78, 81, 86)
COLORS = {
    "mongol": (206, 40, 62), "yuan": (206, 40, 62), "nyuan": (206, 40, 62), "golden": (222, 140, 40),
    "chagatai": (96, 150, 84), "ilkhan": (92, 128, 206), "tatar": (150, 106, 66), "kerait": (70, 124, 156),
    "naiman": (156, 146, 84), "merkit": (122, 96, 140), "jin": (124, 98, 168), "song": (180, 150, 70),
    "xixia": (56, 140, 150), "dali": (100, 150, 110), "uyghur": (190, 120, 60), "karakhitai": (96, 150, 84),
    "khwarazm": (60, 98, 186), "abbasid": (34, 104, 64), "ayyubid": (205, 180, 70), "mamluk": (205, 180, 70),
    "hungary": (110, 144, 200), "poland": (176, 110, 150), "cuman": (160, 130, 90), "bulgar": (122, 104, 90),
    "japan": (214, 208, 196), "daiviet": (196, 120, 64), "ming": (180, 150, 70), "timurid": (40, 130, 120),
    "mughal": (72, 140, 90), "crimea": (214, 150, 40), "goryeo": (138, 160, 116), "georgia": (170, 90, 110),
    "rum": (90, 130, 130), "kazan": (110, 150, 100), "astra": (190, 110, 60), "nogai": (150, 140, 90), "kazakh": (90, 130, 160),
    "genoa": (196, 60, 60), "venice": (60, 140, 150), "alan": (130, 110, 90),
    "ottoman": (200, 38, 48),
}
# имя полигона — «NAME» или «NAME <SUBJECTO>»; цвета задаются правилами слоёв в scenes.py
NAME2KEY = []


def polity_key(name, rules=()):
    if name in COLORS:  # области, созданные правками, называются прямо ключом цвета
        return name
    for pat, k in list(rules) + NAME2KEY:
        if re.search(pat, name):
            return k
    return None


def names(*ns):
    """Правило «ровно эти страны» (по NAME, с любым подданством)."""
    return r"^(?:%s)(?: <|$)" % "|".join(re.escape(n) for n in ns)



def _font(file, size, want=None):
    path = FONT_DIR + file if not file.startswith("/") else file
    if path.endswith(".ttc") and want:
        for i in range(20):
            try:
                f = ImageFont.truetype(path, size, index=i)
            except OSError:
                break
            if want.lower() == " ".join(f.getname()).lower().split(" ", 2)[-1] or want.lower() in " ".join(f.getname()).lower():
                return f
    return ImageFont.truetype(path, size)


def fonts(scale):
    s = scale
    bi, b = "Arial Bold Italic.ttf", "Arial Bold.ttf"  # есть кириллица
    return {
        "title": _font(bi, int(64 * s)), "title_s": _font(bi, int(44 * s)), "badge": _font(bi, int(30 * s)),
        "label": _font(b, int(18 * s)), "card_name": _font(bi, int(30 * s)), "card_years": _font(b, int(20 * s)),
        "big": _font(b, int(54 * s)), "country": _font(bi, int(40 * s)), "plate": _font(b, int(24 * s)),
        "plate_sub": _font(b, int(15 * s)), "stat": _font(b, int(30 * s)),
    }


# ---------- время фраз из SRT ----------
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


# ---------- слои карты ----------
def tidy(g, land, min_area=4e8):
    """Обрезка по суше (без заплывов в море) и удаление тонких щепок после вычитаний."""
    g0 = g.intersection(land)
    g = g0.buffer(-2500).buffer(2500).intersection(land)
    keep = [p for p in polys(g) if p.area > min_area]
    if min_area < 4e8:  # мелкие владения (Гонконг) буфер съедает целиком — возвращаем их как есть
        keep += [p for p in polys(g0) if 2e7 < p.area <= 4e8 and not p.intersects(g)]
    return unary_union(keep) if keep else GeometryCollection()


REAL_LAKES = [(33, -1), (29.5, -6), (34.5, -12), (-87.5, 47.5), (-87, 44), (-82.5, 44.8), (-81, 42.2), (-77.8, 43.6),
              (-97.5, 52.5), (-121, 66), (-114, 61.7), (-69.3, -15.8), (36, 3.5), (37.3, 12), (14, 13),
              (31.5, 60.9), (35.4, 61.6), (27.5, 58.6), (31.3, 58.3), (37.7, 60.2), (28.6, 61.8), (25.6, 61.6),
              (13.3, 58.9), (14.6, 58.3), (17.2, 59.4), (34.6, 63.8), (32.5, 67.7), (29.0, 63.1), (108.0, 53.5),
              (74.5, 46.4), (77.3, 42.4), (60.0, 45.0), (90.0, 70.0), (45.3, 40.3), (27.8, 61.2), (37.5, 61.4)]


def absorb(base, land, frag=8e9, gap=6e10, keep=None):
    """Обрывки страны внутри чужих земель (<8 тыс. км²) и щели между странами (<60 тыс. км²)
    отдаём соседу с самой длинной общей границей. Острова без соседей не трогаем."""
    for n in base:  # сначала по суше, иначе «морские» заплывы соседей ложно считаются границей
        base[n] = base[n].intersection(land)
    allg = unary_union(list(base.values()))
    pieces = [(None, q) for q in polys(land.difference(allg)) if 2e7 < q.area < gap]
    for n, g in base.items():
        parts = polys(g)
        big = max((q.area for q in parts), default=0)
        pieces += [(n, q) for q in parts if q.area < frag and q.area < big and not (keep and keep(n, q))]
    lakes = []
    # только настоящие озёра; щели на месте водохранилищ XX века (Рыбинское, Куйбышевское, Каховское…) заливаем сушей
    real = unary_union([Point(*geo.proj_xy(lo, la)).buffer(40000) for lo, la in REAL_LAKES])
    for owner, q in pieces:
        ring = q.buffer(3000).difference(q)
        if owner is None and q.area > 8e8 and q.intersects(real) and ring.intersection(allg).area > 0.85 * ring.area:
            lakes.append(q)  # щель, со всех сторон окружённая странами, — это озеро
            continue
        best, score = None, 0.0
        for n, g in base.items():
            if n == owner:
                continue
            sc = ring.intersection(g).area
            if sc > score:
                best, score = n, sc
        if best is None or score < 0.15 * ring.area:
            continue
        if owner is not None:
            base[owner] = base[owner].difference(q.buffer(10))
        base[best] = unary_union([base[best], q.buffer(10)])
    return unary_union(lakes) if lakes else GeometryCollection()


def resolve_spec(name):
    """«from» — слой-родитель: берём его основу, правки и правила цвета, добавляем свои (свои — приоритетнее)."""
    spec = LAYERS_SPEC[name]
    if "from" not in spec:
        return spec["base"], list(spec.get("edits", [])), list(spec.get("keys", []))
    base, edits, keys = resolve_spec(spec["from"])
    return base, edits + list(spec.get("edits", [])), list(spec.get("keys", [])) + keys


_BL = {}


def _bl_init(data):
    _BL["data"] = data


def _bl_one(lname):
    return lname, build_layer(_BL["data"], lname)


def build_layers(data):
    """Слои независимы — считаем параллельно (мир целиком: ~1–2 мин на слой)."""
    with mp.get_context("fork").Pool(int(os.environ.get("PROCS", 3)), initializer=_bl_init, initargs=(data,)) as pool:
        return dict(pool.imap_unordered(_bl_one, [n for n in LAYERS_SPEC if not n.endswith("_")]))


def area_of(data, c):
    """Область правки: список (lon, lat); ("year", год, шаблон, [исключения]) — контур из карты другого года;
    ("and"|"minus"|"or", A, B) — пересечение/разность/объединение областей."""
    if c and c[0] == "year":
        _, yy, pat, excl = c
        poly = unary_union([g for n, g in data["years"][yy].items() if re.search(pat, n)])
        for ex in excl:
            poly = poly.difference(area_of(data, ex))
        return poly
    if c and c[0] == "exact":
        return geo.lonlat_poly(c[1], True)
    if c and c[0] in ("and", "minus", "or"):
        a, b = area_of(data, c[1]), area_of(data, c[2])
        return {"and": a.intersection, "minus": a.difference, "or": a.union}[c[0]](b)
    return geo.lonlat_poly(c)


def build_layer(data, lname):
    if True:
        year, edits, rules = resolve_spec(lname)
        pk = lambda n: polity_key(n, rules)  # noqa: E731
        base = dict(data["years"][year])
        hatches, kept = [], []
        for target, coords, mode, *victim in edits:
            poly = area_of(data, coords).intersection(data["land"])
            if mode == "islands":  # только острова целиком внутри рамки (материк не трогаем) — снять с владельца
                box_ = geo.lonlat_poly(coords)
                isl = unary_union([p for p in polys(data["land"]) if p.within(box_)])
                for n in list(base):
                    if pk(n) == target:
                        base[n] = base[n].difference(isl)
                continue
            if mode == "solid":
                for n in list(base):
                    base[n] = base[n].difference(poly)
                if target == "none":  # просто «ничья» земля (серая)
                    continue
                same = [n for n in base if pk(n) == target]  # к самой большой стране этого цвета
                name = max(same, key=lambda n: base[n].area) if same else target
                base[name] = base.get(name, GeometryCollection()).union(poly)
                kept.append((target, poly))
            else:  # hatch: территория занята — штриховка цветом захватчика поверх земли жертвы
                vk = victim[0] if victim else None
                own = unary_union([g for n, g in base.items() if pk(n) == vk]) if vk else data["land"]
                hatches.append((target, poly.intersection(own)))
        # куски, заданные правкой вручную (Константинополь 1400–1453 и т.п.), соседу не отдаём
        keep = lambda n, q: any(t == pk(n) and q.intersection(g).area > 0.5 * q.area for t, g in kept)  # noqa: E731
        lakes = absorb(base, data["land"], keep=keep)
        groups = {}  # одна страна — один контур, без внутренних границ (Россия + Финляндия + правки)
        for n, g in base.items():
            k = pk(n)
            if k:
                groups.setdefault(k, []).append(g)
        pol = [(k, tidy(unary_union(gs), data["land"], 2e7)) for k, gs in groups.items()]
        return {"polities": [(k, g) for k, g in pol if not g.is_empty], "hatch": hatches, "lakes": lakes}


def cached_layers(data):
    """Слои считаются долго (вычитания, озёра) — кэшируем на диск по содержимому LAYERS_SPEC и кода."""
    import hashlib
    import pickle
    h = hashlib.sha1((repr(LAYERS_SPEC) + '' +
                      repr(sorted(geo.CACHE.stat().st_mtime_ns for _ in [0]))).encode()).hexdigest()[:12]
    f = pathlib.Path(os.environ["LAYERS_PKL"]) if os.environ.get("LAYERS_PKL") else B / ("layers_%s.pkl" % h)
    if f.exists():
        return pickle.loads(f.read_bytes())
    layers = build_layers(data)
    B.mkdir(parents=True, exist_ok=True)
    f.write_bytes(pickle.dumps(layers))
    return layers


# ---------- примитивы ----------
class Cam:
    def __init__(self, lon, lat, width_km):
        self.x, self.y = geo.proj_xy(lon, lat)
        self.w = width_km * 1000

    @staticmethod
    def lerp(a, b, t):
        c = Cam.__new__(Cam)
        # зум интерполируем в логарифме — движение выглядит ровным
        c.w = math.exp(math.log(a.w) + (math.log(b.w) - math.log(a.w)) * t)
        c.x = a.x + (b.x - a.x) * t
        c.y = a.y + (b.y - a.y) * t
        return c

    def to_px(self, x, y):
        k = W * SS / self.w
        return ((x - self.x) * k + W * SS / 2, H * SS / 2 - (y - self.y) * k)

    def view(self):
        hw, hh = self.w / 2 * 1.05, self.w * H / W / 2 * 1.05
        return box(self.x - hw, self.y - hh, self.x + hw, self.y + hh)


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def polys(g):
    if g.is_empty:
        return []
    if isinstance(g, Polygon):
        return [g]
    if isinstance(g, (MultiPolygon, GeometryCollection)):
        return [p for gg in g.geoms for p in polys(gg)]
    return []


def draw_geom(dr, cam, g, fill=None, outline=None, width=1):
    for p in polys(g):
        ext = [cam.to_px(x, y) for x, y in p.exterior.coords]
        if len(ext) > 2:
            dr.polygon(ext, fill=fill)
            if outline:
                dr.line(ext + [ext[0]], fill=outline, width=width)


_noise_cache = {}


def noise_tile():
    """Бесшовный фрактальный шум (через FFT — периодичен по краям, швов нет)."""
    if "t" not in _noise_cache:
        rng = np.random.default_rng(7)
        n = 512
        fx = np.fft.fftfreq(n)[:, None]
        fy = np.fft.fftfreq(n)[None, :]
        f = np.sqrt(fx ** 2 + fy ** 2)
        f[0, 0] = 1
        spec = np.fft.fft2(rng.normal(size=(n, n))) / f ** 1.7
        spec[0, 0] = 0
        acc = np.real(np.fft.ifft2(spec)).astype(np.float32)
        _noise_cache["t"] = acc / np.abs(acc).max()
    return _noise_cache["t"]


_relief = {}
RELIEF_GAIN = 1.5  # насколько сильно тени гор темнят/осветляют цвет страны


def texture(cam):
    """Тень рельефа (Natural Earth SR) под текущую камеру → множитель яркости суши (без лесов и пустынь)."""
    if "sr" not in _relief:
        import relief
        _relief["sr"], _relief["gt"] = relief.load()
    im, (x0, y0, px) = _relief["sr"], _relief["gt"]
    hw, hh = cam.w / 2, cam.w * H / W / 2
    ext = ((cam.x - hw - x0) / px, (y0 - cam.y - hh) / px, (cam.x + hw - x0) / px, (y0 - cam.y + hh) / px)
    sr = np.asarray(im.transform((W, H), Image.EXTENT, ext, Image.BICUBIC, fillcolor=int(RELIEF_FLAT)), np.float32)
    return np.clip((sr / RELIEF_FLAT) ** RELIEF_GAMMA, 0.45, 1.18)


RELIEF_FLAT, RELIEF_GAMMA = 206.0, 1.9  # ровная суша в SR_50M ≈ 206; гамма усиливает горы, как на образце
OCEAN = (17, 19, 23)
LAND = (104, 106, 110)
BORDER = (236, 236, 236)


# ---------- «живая» карта на близких камерах ----------
LIVE_FULL_KM, LIVE_NONE_KM = 1300, 2600  # ширина кадра: ближе первой — полностью живая, дальше второй — серая
LIVE_TINT = 120  # прозрачность заливки стран поверх спутниковой природы


def live_k(cam):
    return 0.0  # пользователь попросил оставить серую карту и на близких планах
    w = cam.w / 1000
    return ease((LIVE_NONE_KM - w) / (LIVE_NONE_KM - LIVE_FULL_KM))


def bm_crop(cam):
    """Кусок Blue Marble под камеру, слегка приглушённый под стиль канала."""
    if "bm" not in _relief:
        import relief
        _relief["bm"], _relief["bmgt"] = relief.load_bm()
    im, (x0, y0, px) = _relief["bm"], _relief["bmgt"]
    hw, hh = cam.w / 2, cam.w * H / W / 2
    ext = ((cam.x - hw - x0) / px, (y0 - cam.y - hh) / px, (cam.x + hw - x0) / px, (y0 - cam.y + hh) / px)
    a = np.asarray(im.transform((W, H), Image.EXTENT, ext, Image.BICUBIC), np.float32)
    g = a.mean(axis=2, keepdims=True)
    a = g + (a - g) * 0.8  # чуть меньше насыщенности
    a = (a - 128) * 1.08 + 128 + 6
    return np.clip(a, 0, 255).astype(np.uint8)


def clouds(cam, t):
    """Медленно плывущие тени облаков (множитель яркости) — карта «дышит». Облака привязаны к земле."""
    n = noise_tile()
    N = n.shape[0]
    U = 900000.0 / 256  # метров на клетку шума
    fx = (cam.x + (np.arange(W) - W / 2) * cam.w / W) / U + t * 2.5
    fy = (-cam.y + (np.arange(H) - H / 2) * cam.w / W) / U + t * 1.0
    x0 = np.floor(fx).astype(np.int64); y0 = np.floor(fy).astype(np.int64)
    dx = (fx - x0).astype(np.float32)[None, :]; dy = (fy - y0).astype(np.float32)[:, None]
    x0 %= N; y0 %= N; x1 = (x0 + 1) % N; y1 = (y0 + 1) % N
    v = (n[y0[:, None], x0[None, :]] * (1 - dx) + n[y0[:, None], x1[None, :]] * dx) * (1 - dy) + \
        (n[y1[:, None], x0[None, :]] * (1 - dx) + n[y1[:, None], x1[None, :]] * dx) * dy
    return 1.0 - 0.16 * np.clip(v * 1.6, 0, 1)


def stripes(color, alpha=200):
    im = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    step = 16 * SS
    for x in range(-H * SS, W * SS, step):
        dr.line([(x, H * SS), (x + H * SS, 0)], fill=color + (alpha,), width=6 * SS)
    return im


def rounded(dr, xy, r, fill, outline=None, width=1):
    dr.rounded_rectangle(xy, r, fill=fill, outline=outline, width=width)


def bezier(p0, p2, bend):
    mx, my = (p0[0] + p2[0]) / 2, (p0[1] + p2[1]) / 2
    dx, dy = p2[0] - p0[0], p2[1] - p0[1]
    p1 = (mx - dy * bend, my + dx * bend)
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in np.linspace(0, 1, 60)]


# ---------- плашки как на образце: названия стран с ромбом-флагом, «регион + год», цифры ----------
# (ключ цвета, точка-столица, название, с какого года слоя, по какой год)
COUNTRY_NAMES = _sc.COUNTRY_NAMES


def layer_year(lname):
    if lname == "PEAK":
        return 1279
    m = re.match(r"-?\d{1,4}", lname)
    return int(m.group()) if m else 1997


def flag_img(key, year, n=64):
    """Простой флаг в квадрате n×n — для ромба-эмблемы."""
    im = Image.new("RGB", (n, n), (240, 240, 240))
    d = ImageDraw.Draw(im)
    def hstripes(*cols):
        h = n / len(cols)
        for i, c in enumerate(cols):
            d.rectangle((0, i * h, n, (i + 1) * h), fill=c)
    def vstripes(*cols):
        w = n / len(cols)
        for i, c in enumerate(cols):
            d.rectangle((i * w, 0, (i + 1) * w, n), fill=c)
    red, blue, white = (200, 16, 46), (1, 33, 105), (255, 255, 255)
    def sun_moon(bg, fg):  # солнце над полумесяцем (как в соёмбо) — знак монгольских ханов
        d.rectangle((0, 0, n, n), fill=bg)
        d.ellipse((n * 0.38, n * 0.2, n * 0.62, n * 0.44), fill=fg)
        d.pieslice((n * 0.3, n * 0.36, n * 0.7, n * 0.76), 0, 180, fill=fg)
        d.pieslice((n * 0.36, n * 0.36, n * 0.64, n * 0.64), 0, 180, fill=bg)
    gold, crimson = (250, 205, 70), (150, 20, 34)
    if key == "macedon":  # вергинская звезда
        d.rectangle((0, 0, n, n), fill=crimson)
        for q in range(16):
            a = q * math.pi / 8
            r = n * (0.36 if q % 2 == 0 else 0.27)
            w = 0.13
            d.polygon([(n / 2 + math.cos(a) * r, n / 2 + math.sin(a) * r), (n / 2 + math.cos(a + w * 2) * n * 0.13, n / 2 + math.sin(a + w * 2) * n * 0.13),
                       (n / 2 + math.cos(a - w * 2) * n * 0.13, n / 2 + math.sin(a - w * 2) * n * 0.13)], fill=gold)
        d.ellipse((n * 0.4, n * 0.4, n * 0.6, n * 0.6), fill=gold); return im
    if key == "persia":  # крылатый диск
        d.rectangle((0, 0, n, n), fill=(96, 40, 128))
        for k in range(3):
            y = n * (0.42 + 0.07 * k); w = n * (0.33 - 0.07 * k)
            d.rectangle((n / 2 - w, y, n / 2 + w, y + n * 0.045), fill=gold)
        d.ellipse((n * 0.39, n * 0.34, n * 0.61, n * 0.56), fill=gold); d.ellipse((n * 0.45, n * 0.40, n * 0.55, n * 0.50), fill=(96, 40, 128)); return im
    if key == "sparta":
        d.rectangle((0, 0, n, n), fill=(178, 34, 42))
        d.line([(n * 0.32, n * 0.72), (n * 0.5, n * 0.26), (n * 0.68, n * 0.72)], fill=white, width=n // 10); return im
    if key == "de":
        if year < 1806:  # имперское знамя: чёрный орёл на золоте
            d.rectangle((0, 0, n, n), fill=(250, 210, 40)); d.ellipse((n * 0.3, n * 0.3, n * 0.7, n * 0.7), fill=(20, 20, 20))
        elif year < 1919:
            hstripes((20, 20, 20), white, (221, 0, 0))
        else:
            hstripes((20, 20, 20), (221, 0, 0), (255, 206, 0))
        return im
    if key == "prussia":
        hstripes((20, 20, 20), white); return im
    if key == "teutonic":
        d.rectangle((0, 0, n, n), fill=white)
        d.rectangle((n * 0.42, n * 0.15, n * 0.58, n * 0.85), fill=(20, 20, 20)); d.rectangle((n * 0.15, n * 0.42, n * 0.85, n * 0.58), fill=(20, 20, 20))
        return im
    if key in ("denmark", "sweden"):
        bg, fg = ((200, 16, 46), white) if key == "denmark" else ((0, 106, 167), (254, 204, 0))
        d.rectangle((0, 0, n, n), fill=bg)
        d.rectangle((n * 0.3, 0, n * 0.44, n), fill=fg); d.rectangle((0, n * 0.43, n, n * 0.57), fill=fg); return im
    if key == "belgium":
        vstripes((20, 20, 20), (253, 218, 36), (239, 51, 64)); return im
    if key == "swiss":
        d.rectangle((0, 0, n, n), fill=(218, 41, 28))
        d.rectangle((n * 0.42, n * 0.22, n * 0.58, n * 0.78), fill=white); d.rectangle((n * 0.22, n * 0.42, n * 0.78, n * 0.58), fill=white)
        return im
    if key in ("rome", "west", "antony", "pompey"):
        c = {"antony": (110, 60, 150), "pompey": (40, 70, 160)}.get(key, (176, 24, 40))
        d.rectangle((0, 0, n, n), fill=c)
        d.ellipse((n * 0.27, n * 0.27, n * 0.73, n * 0.73), outline=(250, 205, 70), width=max(3, n // 9))
        d.ellipse((n * 0.44, n * 0.44, n * 0.56, n * 0.56), fill=(250, 205, 70)); return im
    if key in ("east", "byz"):
        d.rectangle((0, 0, n, n), fill=(140, 30, 100))
        d.rectangle((n * 0.44, n * 0.2, n * 0.56, n * 0.8), fill=(250, 205, 70))
        d.rectangle((n * 0.28, n * 0.36, n * 0.72, n * 0.48), fill=(250, 205, 70)); return im
    if key == "carthage":
        d.rectangle((0, 0, n, n), fill=(96, 60, 140))
        d.polygon([(n * 0.5, n * 0.42), (n * 0.68, n * 0.8), (n * 0.32, n * 0.8)], fill=(250, 205, 70))
        d.ellipse((n * 0.4, n * 0.2, n * 0.6, n * 0.4), fill=(250, 205, 70))
        d.rectangle((n * 0.3, n * 0.44, n * 0.7, n * 0.5), fill=(250, 205, 70)); return im
    if key in ("ottoman", "arab"):
        bg = (200, 20, 30) if key == "ottoman" else (30, 120, 70)
        d.rectangle((0, 0, n, n), fill=bg)
        d.ellipse((n * 0.22, n * 0.25, n * 0.72, n * 0.75), fill=white)
        d.ellipse((n * 0.33, n * 0.29, n * 0.77, n * 0.71), fill=bg); return im
    if key in ("golden", "crimea"):
        sun_moon((214, 150, 30), (120, 20, 20)); return im
    if key in ("mongol", "yuan", "nyuan"):
        sun_moon((176, 26, 44), (255, 214, 90)); return im
    if key == "japan":
        d.rectangle((0, 0, n, n), fill=(60, 56, 70)); d.ellipse((n * 0.3, n * 0.3, n * 0.7, n * 0.7), fill=(240, 238, 230)); return im
    if key == "chagatai":
        sun_moon((70, 130, 70), white); return im
    if key == "ilkhan":
        sun_moon((60, 90, 170), (255, 214, 90)); return im
    if key == "abbasid":
        d.rectangle((0, 0, n, n), fill=(20, 20, 20)); return im  # чёрные знамёна Аббасидов
    if key in ("mamluk", "ayyubid"):
        d.rectangle((0, 0, n, n), fill=(232, 196, 40)); return im  # жёлтые знамёна мамлюков
    if key == "hungary":
        hstripes((200, 30, 40), white, (200, 30, 40), white, (200, 30, 40), white, (200, 30, 40), white); return im
    if key == "poland":
        d.rectangle((0, 0, n, n), fill=(200, 30, 40)); d.ellipse((n * 0.35, n * 0.3, n * 0.65, n * 0.7), fill=white); return im
    if key == "timurid":
        d.rectangle((0, 0, n, n), fill=(30, 30, 30))
        for cx, cy in ((0.5, 0.33), (0.36, 0.6), (0.64, 0.6)):  # три кольца Тимура
            d.ellipse((n * (cx - 0.11), n * (cy - 0.11), n * (cx + 0.11), n * (cy + 0.11)), outline=(250, 210, 80), width=max(2, n // 18))
        return im
    if key in ("song", "ming"):
        d.rectangle((0, 0, n, n), fill=(250, 205, 30)); d.ellipse((n * 0.35, n * 0.35, n * 0.65, n * 0.65), fill=(200, 20, 30)); return im
    if key == "habsburg":
        d.rectangle((0, 0, n, n), fill=(250, 210, 40)); d.ellipse((n * 0.3, n * 0.3, n * 0.7, n * 0.7), fill=(20, 20, 20)); return im
    if key == "venice":
        d.rectangle((0, 0, n, n), fill=(150, 20, 40)); d.ellipse((n * 0.33, n * 0.33, n * 0.67, n * 0.67), fill=(250, 205, 70)); return im
    if key == "greece":
        hstripes(*([(13, 94, 175), white] * 4 + [(13, 94, 175)])); d.rectangle((0, 0, n * 0.45, n * 0.45), fill=(13, 94, 175))
        d.rectangle((n * 0.18, 0, n * 0.27, n * 0.45), fill=white); d.rectangle((0, n * 0.18, n * 0.45, n * 0.27), fill=white); return im
    if key == "ally":  # страны под властью Наполеона: золотой орёл условно — ромб
        d.rectangle((0, 0, n, n), fill=(70, 116, 186)); d.polygon([(n * 0.5, n * 0.3), (n * 0.7, n * 0.5), (n * 0.5, n * 0.7), (n * 0.3, n * 0.5)], fill=gold); return im
    if key == "france" and year >= 1794:
        vstripes((0, 35, 149), white, (237, 41, 57)); return im
    if key == "italy":
        vstripes((0, 146, 70), white, (206, 43, 55)); return im
    if key == "serbia" and year >= 1800:
        hstripes((198, 54, 60), (12, 64, 118), white); return im
    if key == "bulgaria" and year >= 1878:
        hstripes(white, (0, 150, 110), (214, 38, 18)); return im
    if key == "romania":
        vstripes((0, 43, 127), (252, 209, 22), (206, 17, 38)); return im
    if key == "germany":
        hstripes((20, 20, 20), white, (221, 0, 0)); return im
    if key == "armenia":
        hstripes((217, 0, 18), (0, 51, 160), (242, 168, 0)); return im
    if key == "safavid":
        d.rectangle((0, 0, n, n), fill=(30, 120, 70)); d.ellipse((n * 0.32, n * 0.32, n * 0.68, n * 0.68), fill=(250, 205, 70)); return im
    if key == "spain" and year < 925:  # Астурия: Крест Победы
        d.rectangle((0, 0, n, n), fill=(0, 70, 150))
        d.rectangle((n * 0.44, n * 0.18, n * 0.56, n * 0.82), fill=(250, 205, 70))
        d.rectangle((n * 0.26, n * 0.36, n * 0.74, n * 0.47), fill=(250, 205, 70)); return im
    if key in ("spain", "leon") and year < 1506:  # Кастилия и Леон: четверочастный щит
        q = (200, 16, 46) if key == "spain" else white
        r_ = white if key == "spain" else (150, 40, 120)
        d.rectangle((0, 0, n, n), fill=q)
        d.rectangle((n / 2, 0, n, n / 2), fill=r_); d.rectangle((0, n / 2, n / 2, n), fill=r_)
        return im
    if key == "aragon":
        vstripes(*([(250, 205, 30), (200, 16, 46)] * 4 + [(250, 205, 30)])); return im
    if key == "navarre":
        d.rectangle((0, 0, n, n), fill=(200, 16, 46))
        d.ellipse((n * 0.28, n * 0.28, n * 0.72, n * 0.72), outline=(250, 205, 70), width=max(3, n // 10)); return im
    if key == "andalus":
        if year < 1031:  # белое знамя Омейядов
            d.rectangle((0, 0, n, n), fill=white); d.ellipse((n * 0.36, n * 0.36, n * 0.64, n * 0.64), fill=(30, 120, 70))
        else:  # красное знамя Насридов
            d.rectangle((0, 0, n, n), fill=(190, 20, 30)); d.rectangle((0, n * 0.42, n, n * 0.58), fill=(250, 205, 70))
        return im
    if key == "morocco":
        d.rectangle((0, 0, n, n), fill=(190, 30, 40))
        if year >= 1915:
            d.text((n * 0.32, n * 0.18), "*", fill=(0, 98, 51))
        return im
    if key in ("hre", "habsburg"):
        d.rectangle((0, 0, n, n), fill=(250, 210, 40)); d.ellipse((n * 0.3, n * 0.3, n * 0.7, n * 0.7), fill=(20, 20, 20)); return im
    if key == "papal":
        vstripes((250, 205, 30), white); return im
    if key == "genoa":
        d.rectangle((0, 0, n, n), fill=white); d.rectangle((n * 0.42, 0, n * 0.58, n), fill=(200, 16, 46)); d.rectangle((0, n * 0.42, n, n * 0.58), fill=(200, 16, 46)); return im
    if key in ("savoy", "sardinia"):
        d.rectangle((0, 0, n, n), fill=(200, 16, 46))
        d.rectangle((n * 0.42, 0, n * 0.58, n), fill=white); d.rectangle((0, n * 0.42, n, n * 0.58), fill=white); return im
    if key == "netherlands" and year < 1660:
        hstripes((240, 120, 30), white, (33, 70, 139)); return im
    if key == "visigoth":
        d.rectangle((0, 0, n, n), fill=(120, 30, 110))
        d.rectangle((n * 0.44, n * 0.2, n * 0.56, n * 0.8), fill=(250, 205, 70))
        d.rectangle((n * 0.28, n * 0.36, n * 0.72, n * 0.48), fill=(250, 205, 70)); return im
    if key == "hisp":
        d.rectangle((0, 0, n, n), fill=(240, 206, 120)); return im
    if key in COLORS and key not in ("japan", "mughal", "britain", "spain", "portugal", "netherlands", "usa",
                                     "russia", "china", "boer", "france", "ottoman"):
        d.rectangle((0, 0, n, n), fill=COLORS[key]); d.ellipse((n * 0.38, n * 0.38, n * 0.62, n * 0.62), fill=white); return im
    if key in ("britain", "dominion") and year >= 1707:
        d.rectangle((0, 0, n, n), fill=blue)
        d.line((0, 0, n, n), fill=white, width=n // 5); d.line((0, n, n, 0), fill=white, width=n // 5)
        if year >= 1801:
            d.line((0, 0, n, n), fill=red, width=n // 15); d.line((0, n, n, 0), fill=red, width=n // 15)
        d.rectangle((n * 0.39, 0, n * 0.61, n), fill=white); d.rectangle((0, n * 0.39, n, n * 0.61), fill=white)
        d.rectangle((n * 0.44, 0, n * 0.56, n), fill=red); d.rectangle((0, n * 0.44, n, n * 0.56), fill=red)
    elif key == "britain":
        d.rectangle((n * 0.42, 0, n * 0.58, n), fill=red); d.rectangle((0, n * 0.42, n, n * 0.58), fill=red)
    elif key == "scotland":
        d.rectangle((0, 0, n, n), fill=(0, 94, 184))
        d.line((0, 0, n, n), fill=white, width=n // 6); d.line((0, n, n, 0), fill=white, width=n // 6)
    elif key == "ireland":
        if year >= 1922:
            vstripes((22, 155, 98), white, (255, 136, 62))
        else:
            d.rectangle((0, 0, n, n), fill=(22, 155, 98))
    elif key == "france":
        if year >= 1790:
            vstripes((0, 35, 149), white, (237, 41, 57))
        else:  # королевский: золотые лилии на синем
            d.rectangle((0, 0, n, n), fill=(20, 50, 150))
            for cx, cy in ((0.35, 0.33), (0.65, 0.33), (0.5, 0.64)):
                d.ellipse((n * (cx - 0.09), n * (cy - 0.09), n * (cx + 0.09), n * (cy + 0.09)), fill=(250, 205, 70))
    elif key == "spain":
        if year >= 1785:
            d.rectangle((0, 0, n, n), fill=(170, 21, 27)); d.rectangle((0, n * 0.25, n, n * 0.75), fill=(241, 191, 0))
        else:
            d.line((0, 0, n, n), fill=(190, 30, 40), width=n // 7); d.line((0, n, n, 0), fill=(190, 30, 40), width=n // 7)
    elif key == "portugal":
        vstripes((0, 102, 0), (255, 0, 0), (255, 0, 0)) if year >= 1910 else vstripes((0, 56, 168), white)
    elif key == "netherlands":
        hstripes((174, 28, 40), white, (33, 70, 139))
    elif key == "russia":
        if year >= 1922:
            d.rectangle((0, 0, n, n), fill=(204, 0, 0)); d.text((n * 0.2, n * 0.12), "★", fill=(255, 215, 0))
        else:
            hstripes(white, (0, 57, 166), (213, 43, 30))
    elif key == "usa":
        for i in range(7):
            d.rectangle((0, i * n / 7, n, i * n / 7 + n / 14), fill=(178, 34, 52))
        d.rectangle((0, 0, n * 0.48, n * 0.5), fill=(60, 59, 110))
    elif key == "germany":
        hstripes((0, 0, 0), white, (221, 0, 0)) if year < 1919 else hstripes((0, 0, 0), (221, 0, 0), (255, 206, 0))
    elif key == "ottoman":
        d.rectangle((0, 0, n, n), fill=(227, 10, 23))
        d.ellipse((n * 0.22, n * 0.25, n * 0.72, n * 0.75), fill=white)
        d.ellipse((n * 0.33, n * 0.29, n * 0.77, n * 0.71), fill=(227, 10, 23))
    elif key == "china":
        d.rectangle((0, 0, n, n), fill=(250, 205, 30))
        d.ellipse((n * 0.6, n * 0.15, n * 0.8, n * 0.35), fill=(200, 20, 30))
    elif key == "japan":
        d.ellipse((n * 0.28, n * 0.28, n * 0.72, n * 0.72), fill=(188, 0, 45))
    elif key == "italy":
        vstripes((0, 146, 70), white, (206, 43, 55))
    elif key == "boer":
        hstripes((200, 30, 40), white, (0, 50, 130)); d.rectangle((0, 0, n * 0.3, n), fill=(0, 120, 60))
    elif key == "mughal":
        d.rectangle((0, 0, n, n), fill=(40, 120, 60))
    return im


def emblem(key, year, size):
    """Ромб с флагом в жёлто-чёрной окантовке (как эмблемы стран на образце)."""
    n = 4 * size
    fl = flag_img(key, year, n)
    out = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    dia = [(n / 2, 0), (n, n / 2), (n / 2, n), (0, n / 2)]
    m = Image.new("L", (n, n), 0)
    ImageDraw.Draw(m).polygon(dia, fill=255)
    out.paste(fl, (0, 0), m)
    d = ImageDraw.Draw(out)
    d.polygon(dia, outline=(30, 26, 20, 255), width=n // 9)
    inner = [(n / 2, n * 0.07), (n * 0.93, n / 2), (n / 2, n * 0.93), (n * 0.07, n / 2)]
    d.polygon(inner, outline=(246, 196, 52, 255), width=n // 22)
    return out.resize((size, size), Image.LANCZOS)


def plate(dr, x, y, txt, font, fill=(250, 250, 248), fg=(18, 18, 18), al=255, sub=None, sub_font=None, anchor="c"):
    """Прямоугольная плашка с текстом (белая — регион/цифра, жёлтая — потери); снизу — тёмная плашка с годом."""
    tb = dr.textbbox((0, 0), txt, font=font)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    pw, ph = tw + 22 * SS, th + 16 * SS
    x0 = x - pw / 2 if anchor == "c" else x
    y0 = y - ph / 2
    dr.rectangle((x0 + 3 * SS, y0 + 4 * SS, x0 + pw + 3 * SS, y0 + ph + 4 * SS), fill=(0, 0, 0, int(al * 0.35)))
    dr.rectangle((x0, y0, x0 + pw, y0 + ph), fill=fill + (al,))
    dr.text((x0 + 11 * SS, y0 + 8 * SS - tb[1]), txt, font=font, fill=fg + (al,))
    if sub:
        sb = dr.textbbox((0, 0), sub, font=sub_font)
        sw, sh = sb[2] - sb[0], sb[3] - sb[1]
        sx0 = x0 + pw / 2 - sw / 2 - 7 * SS
        sy0 = y0 + ph
        dr.rectangle((sx0, sy0, sx0 + sw + 14 * SS, sy0 + sh + 8 * SS), fill=(20, 20, 20, al))
        dr.text((sx0 + 7 * SS, sy0 + 4 * SS - sb[1]), sub, font=sub_font, fill=(246, 196, 52, al))


# ---------- значки как на образце: жетоны войск, корабли, огонь восстаний ----------
FLAG_KEYS = set(COLORS)
SIDE_COLORS = {"zulu": (120, 78, 40), "mahdi": (34, 34, 34), "maori": (128, 40, 34), "arab": (20, 112, 64),
               "rebel": (160, 24, 30), "afghan": (30, 30, 30), "argentina": (116, 172, 223), "sepoy": (226, 120, 30),
               "nawab": (40, 120, 60), "red": (190, 20, 20), "rus": (96, 96, 104), "knights": (230, 230, 232),
               "magyars": (120, 90, 50), "saka": (120, 96, 62), "huns": (90, 70, 50), "herero": (110, 70, 40)}
_SPR = {}


def side_fill(side, year, n):
    if side in FLAG_KEYS:
        return flag_img(side, year, n).convert("RGBA")
    im = Image.new("RGBA", (n, n), SIDE_COLORS.get(side, COLORS.get(side, (90, 90, 90))) + (255,))
    d = ImageDraw.Draw(im)  # белые скрещённые сабли
    w = max(2, n // 11)
    d.line((n * 0.26, n * 0.26, n * 0.74, n * 0.74), fill=(255, 255, 255), width=w)
    d.line((n * 0.26, n * 0.74, n * 0.74, n * 0.26), fill=(255, 255, 255), width=w)
    d.line((n * 0.62, n * 0.78, n * 0.78, n * 0.62), fill=(255, 255, 255), width=w)
    d.line((n * 0.22, n * 0.62, n * 0.38, n * 0.78), fill=(255, 255, 255), width=w)
    return im


def unit_token(side, year, d):
    k = ("tok", side, year >= 1801, year >= 1707, year >= 1922, d)
    if k in _SPR:
        return _SPR[k]
    n = d * 4
    out = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    dr = ImageDraw.Draw(out)
    dr.ellipse((0, 0, n - 1, n - 1), fill=(20, 20, 20, 255))
    dr.ellipse((n * 0.06, n * 0.06, n * 0.94, n * 0.94), fill=(246, 240, 226, 255))
    m = Image.new("L", (n, n), 0)
    ImageDraw.Draw(m).ellipse((n * 0.15, n * 0.15, n * 0.85, n * 0.85), fill=255)
    out.paste(side_fill(side, year, n), (0, 0), m)
    ImageDraw.Draw(out).ellipse((n * 0.15, n * 0.15, n * 0.85, n * 0.85), outline=(20, 20, 20, 255), width=max(2, n // 40))
    out = out.resize((d, d), Image.LANCZOS)
    _SPR[k] = out
    return out


def ship_sprite(side, year, w, steam=None, left=False):
    steam = year >= 1860 if steam is None else steam
    k = ("ship", side, year >= 1801, year >= 1707, steam, w, left, year < 1000)
    if k in _SPR:
        return _SPR[k]
    n = 4
    W_, H_ = w * n, int(w * 1.15) * n
    out = Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
    dr = ImageDraw.Draw(out)
    ol = (16, 16, 16, 255)
    light = side == "britain" or side == "dominion"
    if year < 1000:  # античная галера: длинный низкий корпус, таран, вёсла, один прямой парус
        hull_c = (92, 58, 34, 255)
        sail_c = (232, 214, 176, 255) if side not in COLORS else tuple(min(255, c + 40) for c in COLORS[side]) + (255,)
        hy = H_ * 0.74
        dr.polygon([(W_ * 0.02, hy - H_ * 0.05), (W_ * 0.10, hy - H_ * 0.12), (W_ * 0.88, hy - H_ * 0.12),
                    (W_ * 0.99, hy - H_ * 0.20), (W_ * 0.93, hy + H_ * 0.03), (W_ * 0.80, hy + H_ * 0.08),
                    (W_ * 0.12, hy + H_ * 0.08)], fill=hull_c, outline=ol, width=n * 2)
        for q in range(9):  # вёсла
            x = W_ * (0.18 + q * 0.075)
            dr.line((x, hy + H_ * 0.02, x - W_ * 0.035, hy + H_ * 0.2), fill=ol, width=n * 2)
        x = W_ * 0.5
        dr.line((x, H_ * 0.22, x, hy - H_ * 0.12), fill=ol, width=n * 3)
        dr.polygon([(x - W_ * 0.2, H_ * 0.26), (x + W_ * 0.2, H_ * 0.26), (x + W_ * 0.22, hy - H_ * 0.2),
                    (x - W_ * 0.22, hy - H_ * 0.2)], fill=sail_c, outline=ol, width=n * 2)
    elif not steam:
        hull_c = (92, 58, 34, 255)
        sail_c = (250, 248, 240, 255) if light else (214, 196, 160, 255)
        top = H_ * 0.30
        hy = H_ * 0.78
        dr.polygon([(W_ * 0.04, hy - H_ * 0.08), (W_ * 0.96, hy - H_ * 0.10), (W_ * 0.82, hy + H_ * 0.10),
                    (W_ * 0.16, hy + H_ * 0.10)], fill=hull_c, outline=ol, width=n * 2)
        for mx, sc in ((0.28, 0.8), (0.5, 1.0), (0.72, 0.8)):
            x = W_ * mx
            dr.line((x, top + (1 - sc) * H_ * 0.25, x, hy - H_ * 0.08), fill=ol, width=n * 2)
            for j, (a, b) in enumerate(((0.0, 0.42), (0.48, 0.88))):
                y0 = top + (1 - sc) * H_ * 0.25 + (hy - H_ * 0.12 - top - (1 - sc) * H_ * 0.25) * a
                y1 = top + (1 - sc) * H_ * 0.25 + (hy - H_ * 0.12 - top - (1 - sc) * H_ * 0.25) * b
                hw = W_ * 0.10 * sc * (1.0 if j else 0.8)
                dr.polygon([(x - hw, y0), (x + hw, y0), (x + hw * 1.08, y1), (x - hw * 1.08, y1)],
                           fill=sail_c, outline=ol, width=n * 2)
    else:
        hull_c = (196, 200, 206, 255) if light else (70, 70, 76, 255)
        ol = (12, 12, 12, 255) if light else (225, 225, 225, 255)
        hy = H_ * 0.80
        dr.polygon([(0, hy - H_ * 0.10), (W_, hy - H_ * 0.10), (W_ * 0.88, hy + H_ * 0.08), (W_ * 0.08, hy + H_ * 0.08)],
                   fill=hull_c, outline=ol, width=n * 2)
        dr.rectangle((W_ * 0.30, hy - H_ * 0.26, W_ * 0.70, hy - H_ * 0.10), fill=hull_c, outline=ol, width=n * 2)
        dr.rectangle((W_ * 0.40, hy - H_ * 0.40, W_ * 0.50, hy - H_ * 0.26), fill=hull_c, outline=ol, width=n * 2)
        dr.rectangle((W_ * 0.54, hy - H_ * 0.36, W_ * 0.62, hy - H_ * 0.26), fill=hull_c, outline=ol, width=n * 2)
        dr.line((W_ * 0.12, hy - H_ * 0.14, W_ * 0.30, hy - H_ * 0.20), fill=ol, width=n * 3)
        dr.line((W_ * 0.70, hy - H_ * 0.20, W_ * 0.88, hy - H_ * 0.14), fill=ol, width=n * 3)
    out = out.resize((w, int(w * 1.15)), Image.LANCZOS)
    if left:
        out = out.transpose(Image.FLIP_LEFT_RIGHT)
    _SPR[k] = out
    return out


def flame_sprite(d, ph):
    """Огонь восстания: тёмно-красный круг с языком пламени; ph — фаза мерцания 0..1."""
    n = d * 4
    out = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    dr = ImageDraw.Draw(out)
    dr.ellipse((0, 0, n - 1, n - 1), fill=(20, 20, 20, 255))
    dr.ellipse((n * 0.06, n * 0.06, n * 0.94, n * 0.94), fill=(150, 18, 24, 255))
    fl = 1.0 + 0.10 * math.sin(ph * 2 * math.pi)
    sw = 0.05 * math.sin(ph * 2 * math.pi * 2 + 1)
    def tongue(cx, cy, r, h, col):
        pts = []
        for i in range(41):
            a = math.pi * i / 40  # нижняя половина — круг
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        pts.append((cx - r, cy))
        pts.append((cx - r * 0.55, cy - h * 0.45))
        pts.append((cx + (sw * n), cy - h))
        pts.append((cx + r * 0.55, cy - h * 0.45))
        pts.append((cx + r, cy))
        dr.polygon(pts, fill=col)
    tongue(n * 0.5, n * 0.62, n * 0.22, n * 0.46 * fl, (255, 128, 24, 255))
    tongue(n * 0.5, n * 0.66, n * 0.12, n * 0.26 * fl, (255, 226, 90, 255))
    return out.resize((d, d), Image.LANCZOS)


# ---------- маршрут армии и счётчик ----------
class Track:
    """Линия одного похода: сглаженная ломаная через города."""
    def __init__(self, names_):
        pts = [geo.proj_xy(*CITY[c]) for c in names_]
        self.world, self.cum, self.at = [pts[0]], [0.0], [0]
        for i in range(len(pts) - 1):
            p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
            lim = math.dist(p1, p2) * 0.35  # касательные ограничены, чтобы на разворотах не было петель
            def tan(a, b):
                v = ((b[0] - a[0]) / 2, (b[1] - a[1]) / 2)
                m = math.hypot(*v) or 1
                return (v[0] / m * min(m, lim), v[1] / m * min(m, lim))
            m1, m2 = tan(p0, p2), tan(p1, p3)
            for q in range(1, 13):
                t = q / 12
                h = (2 * t ** 3 - 3 * t * t + 1, t ** 3 - 2 * t * t + t, -2 * t ** 3 + 3 * t * t, t ** 3 - t * t)
                pt = tuple(h[0] * p1[k] + h[1] * m1[k] + h[2] * p2[k] + h[3] * m2[k] for k in (0, 1))
                a = self.world[-1]
                lat = math.atan(math.exp(((pt[1] + a[1]) / 2) / 6378137)) * 2 - math.pi / 2
                self.cum.append(self.cum[-1] + math.dist(a, pt) * math.cos(lat))
                self.world.append(pt)
            self.at.append(len(self.world) - 1)

    def dist(self, idx):
        return self.cum[self.at[idx]]

    def upto(self, d):
        n = int(np.searchsorted(self.cum, d))
        if n <= 0:
            return [self.world[0]]
        if n >= len(self.world):
            return self.world
        r = (d - self.cum[n - 1]) / max(1e-6, self.cum[n] - self.cum[n - 1])
        a, b = self.world[n - 1], self.world[n]
        return self.world[:n] + [(a[0] + (b[0] - a[0]) * r, a[1] + (b[1] - a[1]) * r)]


def fmt_n(v):
    return "{:,}".format(int(v))


# ---------- схемы битв ----------
_BBG = {}


def battle_bg(name):
    if name in _BBG:
        return _BBG[name]
    spec = _sc.BATTLES[name]
    n = noise_tile()
    y, x = np.mgrid[0:H, 0:W]
    v = n[(y // 2) % 512, (x // 2) % 512] * 0.6 + n[(y * 2) % 512, (x * 2) % 512] * 0.25
    base = np.array((112, 106, 88), np.float32) * (1 + 0.32 * v)[..., None]
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).resize((W * SS, H * SS), Image.BILINEAR)

    def paint(shape, col, edge):  # закраска с мягкой кромкой и тем же зерном
        nonlocal im
        m = Image.new("L", im.size, 0)
        shape(ImageDraw.Draw(m))
        glow = m.filter(ImageFilter.GaussianBlur(9 * SS))
        im = Image.composite(Image.new("RGB", im.size, edge), im, glow.point(lambda q: int(q * 0.75)))
        tex = np.array(col, np.float32) * (1 + 0.18 * v)[..., None]
        t_ = Image.fromarray(np.clip(tex, 0, 255).astype(np.uint8)).resize(im.size, Image.BILINEAR)
        im = Image.composite(t_, im, m)
    for kind, pts, *w in spec["bg"]:
        P2 = [(a * SS, b * SS) for a, b in pts]
        if kind == "sea":
            paint(lambda d: d.polygon(P2, fill=255), (34, 58, 78), (170, 160, 130))
        elif kind == "land":
            paint(lambda d: d.polygon(P2, fill=255), (118, 110, 90), (190, 178, 140))
        elif kind == "hill":
            paint(lambda d: d.polygon(P2, fill=255), (76, 72, 62), (60, 56, 48))
            d = ImageDraw.Draw(im)
            rng = np.random.default_rng(3)
            xs, ys = [p[0] for p in P2], [p[1] for p in P2]
            for _ in range(70):
                cx, cy = rng.uniform(min(xs) + 60 * SS, max(xs)), rng.uniform(min(ys), max(ys))
                if Polygon(P2).buffer(-40 * SS).contains(Point(cx, cy)):
                    r = rng.uniform(16, 34) * SS
                    d.polygon([(cx - r, cy + r * 0.6), (cx, cy - r * 0.8), (cx + r * 0.15, cy + r * 0.6)], fill=(104, 98, 84))
                    d.polygon([(cx, cy - r * 0.8), (cx + r, cy + r * 0.6), (cx + r * 0.15, cy + r * 0.6)], fill=(52, 49, 43))
        elif kind == "rise":  # пологая высота
            paint(lambda d: d.polygon(P2, fill=255), (134, 126, 100), (74, 68, 54))
        elif kind == "wood":
            paint(lambda d: d.polygon(P2, fill=255), (62, 74, 54), (40, 48, 36))
            d = ImageDraw.Draw(im)
            rng = np.random.default_rng(4)
            xs, ys = [p[0] for p in P2], [p[1] for p in P2]
            for _ in range(260):
                cx, cy = rng.uniform(min(xs), max(xs)), rng.uniform(min(ys), max(ys))
                if Polygon(P2).buffer(-14 * SS).contains(Point(cx, cy)):
                    r = rng.uniform(9, 15) * SS
                    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(48, 62, 42), outline=(34, 44, 30))
        elif kind == "wall":  # вал с башнями
            wd = w[0] * SS
            d0 = ImageDraw.Draw(im)
            d0.line(P2, fill=(48, 40, 30), width=int(wd * 2.6), joint="curve")
            d0.line(P2, fill=(178, 142, 92), width=int(wd * 1.3), joint="curve")
            for cx, cy in P2[:-1:4]:
                d0.rectangle((cx - wd, cy - wd, cx + wd, cy + wd), fill=(206, 172, 118), outline=(40, 30, 22), width=2 * SS)
        elif kind == "road":
            paint(lambda d: d.line(P2, fill=255, width=w[0] * SS, joint="curve"), (164, 148, 112), (70, 62, 46))
        elif kind == "town":  # усадьба или деревня: точки — дома
            d = ImageDraw.Draw(im)
            for cx, cy in P2:
                r = 13 * SS
                d.rectangle((cx - r, cy - r * 0.8, cx + r, cy + r * 0.8), fill=(150, 84, 62), outline=(40, 28, 22), width=2 * SS)
                d.line((cx - r, cy, cx + r, cy), fill=(96, 52, 40), width=2 * SS)
        elif kind == "river":
            dense = []
            for i in range(len(P2) - 1):
                p0, p1, p2, p3 = P2[max(0, i - 1)], P2[i], P2[i + 1], P2[min(len(P2) - 1, i + 2)]
                for q in range(20):
                    t = q / 20
                    dense.append(tuple(0.5 * (2 * p1[k] + (p2[k] - p0[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t * t +
                                              (3 * p1[k] - p0[k] - 3 * p2[k] + p3[k]) * t ** 3) for k in (0, 1)))
            dense.append(P2[-1])
            paint(lambda d: d.line(dense, fill=255, width=w[0] * SS, joint="curve"), (44, 76, 100), (168, 158, 128))
    a = np.asarray(im.resize((W, H), Image.LANCZOS), np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    dd = ((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2
    a *= np.clip(1.05 - 0.28 * dd, 0.5, 1)[..., None]
    _BBG[name] = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    return _BBG[name]


FACE = {"p_subutai": (0.14, 0.03, 0.74), "p_jebe": (0.14, 0.03, 0.8), "p_batu": (0.14, 0.03, 0.76), "p_hulegu": (0.1, 0.02, 0.8), "p_qutuz": (0.1, 0.03, 0.8)}  # квадрат лица: x, y, ширина (доли)


def battle_block(side, kind, w, h):
    k = ("blk", side, kind, w, h)
    if k in _SPR:
        return _SPR[k]
    n = 2
    col = COLORS[side]
    dark = tuple(int(c * 0.45) for c in col)
    lite = tuple(int(c + (255 - c) * 0.62) for c in col)
    im = Image.new("RGBA", (w * n + 8, h * n + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    W_, H_ = w * n, h * n
    if kind == "lead":
        im = unit_token(side, 14, w * n).copy()
    elif kind.startswith("face:"):  # герой: портрет в круге
        D = w * n
        p = Image.open(next((ROOT / "assets/gen").glob(kind[5:] + ".*"))).convert("RGB")
        x0, y0, sz = (lambda f_: (f_[0] * p.width, f_[1] * p.height, f_[2] * p.width))(FACE[kind[5:]])
        p = p.crop((int(x0), int(y0), int(x0 + sz), int(y0 + sz))).resize((D, D), Image.LANCZOS).convert("RGBA")
        m = Image.new("L", (D, D), 0)
        ImageDraw.Draw(m).ellipse((6, 6, D - 7, D - 7), fill=255)
        im = Image.new("RGBA", (D, D), (0, 0, 0, 0))
        im.paste(p, (0, 0), m)
        ImageDraw.Draw(im).ellipse((4, 4, D - 5, D - 5), outline=(246, 196, 52, 255), width=10)
    elif kind == "mole":
        d.rectangle((0, 0, W_, H_), fill=(156, 142, 112, 255), outline=(70, 62, 48, 255), width=6)
        rng = np.random.default_rng(5)
        for _ in range(int(W_ * H_ / 900)):
            x, y, r = rng.uniform(8, W_ - 8), rng.uniform(8, H_ - 8), rng.uniform(4, 10)
            c = int(rng.uniform(100, 180))
            d.ellipse((x - r, y - r * 0.7, x + r, y + r * 0.7), fill=(c, int(c * 0.92), int(c * 0.76), 255))
    elif kind == "city":
        d.rounded_rectangle((0, 0, W_, H_), 60, fill=(196, 182, 150, 255), outline=(70, 60, 46, 255), width=14)
        rng = np.random.default_rng(8)
        for gx in range(5):
            for gy in range(7):
                x, y = W_ * (0.13 + gx * 0.155), H_ * (0.09 + gy * 0.118)
                q = rng.uniform(0.7, 1)
                d.rectangle((x, y, x + W_ * 0.105 * q, y + H_ * 0.075 * q), fill=(int(170 * q), int(100 * q), int(70 * q), 255), outline=(60, 44, 34, 255), width=2)
        for q in range(6):  # башни стены
            for ex in (0, W_ - 34):
                d.rectangle((ex, H_ * (0.08 + q * 0.155), ex + 34, H_ * (0.08 + q * 0.155) + 38), fill=(222, 208, 176, 255), outline=(60, 50, 40, 255), width=3)
    elif kind == "tower":
        d.polygon([(W_ * 0.2, 0), (W_ * 0.8, 0), (W_, H_), (0, H_)], fill=(112, 74, 42, 255), outline=(30, 20, 12, 255), width=5)
        for q in (0.25, 0.5, 0.75):
            d.line((W_ * 0.12, H_ * q, W_ * 0.88, H_ * q), fill=(48, 30, 16, 255), width=4)
        d.rectangle((W_ * 0.4, H_ * 0.08, W_ * 0.6, H_ * 0.2), fill=(20, 14, 10, 255))
    elif kind in ("shipv", "shiph"):  # колонна (сверху вниз) или строй кораблей в ряд
        sw = min(W_, H_)
        cnt = max(1, int(max(W_, H_) / (sw * (0.92 if kind == "shipv" else 1.04))))
        for q in range(cnt):
            sp = ship_sprite(side, 14, int(sw * 0.95), None, side == "rome")
            im.alpha_composite(sp, (0, min(int(q * H_ / cnt), max(0, im.height - sp.height))) if kind == "shipv" else (min(int(q * W_ / cnt), im.width - sp.width), 0))
    elif kind in ("fleet", "ship"):
        cnt = 6 if kind == "fleet" else 1
        sw = int(W_ / 3.4) if cnt > 1 else W_
        for q in range(cnt):
            sp = ship_sprite(side, 14, sw, None, side == "rome")
            im.alpha_composite(sp, (min(int((q % 3) * sw * 1.12), im.width - sp.width) if cnt > 1 else 0, max(0, min(int((q // 3) * H_ * 0.45), im.height - sp.height))))
    else:
        d.rounded_rectangle((0, 0, W_, H_), 14, fill=col + (255,), outline=(18, 18, 18, 255), width=5)
        if kind == "inf":
            st = 26
            for x in range(20, W_ - 12, st):
                for y in range(20, H_ - 12, st):
                    d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=lite + (255,), outline=dark + (255,), width=2)
        elif kind == "cav":
            for x in range(26, W_ - 16, 40):
                for y in range(28, H_ - 12, 38):
                    d.polygon([(x - 14, y + 11), (x, y - 14), (x + 14, y + 11)], fill=lite + (255,), outline=dark + (255,))
        elif kind == "ele":
            horiz = W_ > H_
            m = max(3, (W_ if horiz else H_) // 110)
            for q in range(m):
                cx, cy = (W_ * (q + 0.5) / m, H_ / 2) if horiz else (W_ / 2, H_ * (q + 0.5) / m)
                g, o = (190, 190, 194, 255), (30, 30, 32, 255)
                d.ellipse((cx - 34, cy - 24, cx + 22, cy + 22), fill=g, outline=o, width=4)
                for lx in (-24, -8, 8):
                    d.rectangle((cx + lx - 5, cy + 14, cx + lx + 7, cy + 36), fill=g, outline=o, width=3)
                d.ellipse((cx + 8, cy - 28, cx + 42, cy + 8), fill=g, outline=o, width=4)
                d.line([(cx + 38, cy - 8), (cx + 46, cy + 12), (cx + 40, cy + 26)], fill=o, width=13, joint="curve")
                d.line([(cx + 38, cy - 8), (cx + 46, cy + 12), (cx + 40, cy + 26)], fill=g, width=7, joint="curve")
                d.line([(cx + 32, cy + 2), (cx + 46, cy + 4)], fill=(255, 250, 230, 255), width=5)
        elif kind == "cha":
            for x in range(30, W_ - 20, 62):
                d.ellipse((x - 14, H_ / 2 - 14, x + 14, H_ / 2 + 14), outline=lite + (255,), width=5)
                d.line((x - 26, H_ / 2, x + 26, H_ / 2), fill=(240, 240, 240, 255), width=4)
    im = im.resize((max(1, im.width // n), max(1, im.height // n)), Image.LANCZOS)
    _SPR[k] = im
    return im


# ---------- рендер одного кадра ----------
class Renderer:
    def __init__(self, timeline):
        self.data = geo.load()
        self.layers = cached_layers(self.data)
        self.tl = timeline
        self.F = fonts(SS)
        self.imgs = {}
        self.river = self.data["rivers"]
        self.tracks = {k: Track(v) for k, v in _sc.TRACKS.items()}
        self.modern = geo._project(unary_union(geo.read_shp(geo.GEO / "borders" / "b.shp")).intersection(geo.CLIP)).simplify(1500)
        self._names = {}
        self._full = {}
        self.nat_lakes = geo._clean(geo._project(unary_union([geo.natural_lakes(), geo.inland_seas()]).intersection(geo.CLIP)).simplify(1500))  # Каспий и Арал всегда вода

    def img(self, name):
        if name not in self.imgs:
            p = next((q for q in (ROOT / "assets" / "gen").glob(name + ".*") if q.suffix in (".jpg", ".png")), None)
            if p is None:
                if not os.environ.get("PLACEHOLDER"):
                    raise FileNotFoundError(name)
                self.imgs[name] = Image.new("RGB", (1600, 1000), (70, 60, 50))
                ImageDraw.Draw(self.imgs[name]).text((800, 500), name, font=_font("Arial Bold.ttf", 90), fill="white", anchor="mm")
                return self.imgs[name]
            self.imgs[name] = Image.open(p).convert("RGB")
        return self.imgs[name]

    def full_pic(self, s, t):
        """Картина на весь экран с медленным приближением. full = (файл, x, y центра приближения 0..1[, зум])."""
        name, fx, fy, *z = s["full"]
        src = self.img(name)
        if name not in self._full:
            r_ = max(W * 1.35 / src.width, H * 1.35 / src.height)
            self._full[name] = src.resize((int(src.width * r_) + 1, int(src.height * r_) + 1), Image.LANCZOS) if r_ < 1 else src
            if len(self._full) > 6:
                self._full.pop(next(iter(self._full)))
        im = self._full[name]
        p = (t - s["f0"]) / max(1.0, s["f1"] - s["f0"])
        zoom = 1.0 + (z[0] if z else 0.12) * p
        k = min(im.width / W, im.height / H) / zoom
        vw, vh = W * k, H * k
        x0 = min(max(fx * im.width - vw / 2, 0), im.width - vw)
        y0 = min(max(fy * im.height - vh / 2, 0), im.height - vh)
        out = im.transform((W, H), Image.EXTENT, (x0, y0, x0 + vw, y0 + vh), Image.BICUBIC)
        people = s.get("hero") or s.get("trio")
        if people:  # за карточкой героя картина размыта и притушена
            out = out.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BICUBIC)
        a = np.asarray(out, np.float32) * (0.35 + 0.65 * self.tl.vignette[..., None]) * (0.5 if people else 1.0)
        out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
        lt = t - s["t0"]
        if s.get("hero"):
            self.hero(out, s, lt, p)
        elif s.get("trio"):
            self.trio(out, s, lt)
        if s.get("cap"):
            self.cap(out, tr(s["cap"]), lt)
        return out

    def _bust(self, name, w, h, zoom=1.0, top=0.03):
        """Портрет в рамке w×h с мягкой тенью."""
        src = self.img(name)
        r_ = max(w / src.width, h / src.height) * zoom
        vw, vh = w / r_, h / r_
        x0, y0 = (src.width - vw) / 2, min(src.height * top * zoom, src.height - vh)
        ph = src.transform((w, h), Image.EXTENT, (x0, y0, x0 + vw, y0 + vh), Image.BICUBIC).convert("RGBA")
        m = Image.new("L", (w * 2, h * 2), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), 36, fill=255)
        m = m.resize((w, h), Image.LANCZOS)
        card = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0))
        sh = Image.new("L", card.size, 0)
        ImageDraw.Draw(sh).rounded_rectangle((30, 36, w + 30, h + 40), 24, fill=190)
        card.putalpha(sh.filter(ImageFilter.GaussianBlur(14)))
        fr = Image.new("RGBA", (w + 8, h + 8), (0, 0, 0, 0))
        ImageDraw.Draw(fr).rounded_rectangle((0, 0, w + 7, h + 7), 21, fill=(246, 196, 52, 255))
        card.alpha_composite(fr, (26, 26))
        card.paste(ph, (30, 30), m)
        return card

    def hero(self, im, s, lt, p):
        """Карточка героя: hero = (портрет, имя, годы, [факты]) — факты выходят по очереди вместе с голосом."""
        name, title, years, facts = s["hero"]
        im.alpha_composite(self._bust(name, 560, 800, 1.0 + 0.05 * p), (150, 110))
        dr = ImageDraw.Draw(im)
        x = 830
        f = _font("Arial Bold Italic.ttf", 82)
        while dr.textlength(tr(title), font=f) > 1000:
            f = f.font_variant(size=f.size - 2)
        dr.text((x + 3, 253), tr(title), font=f, fill=(0, 0, 0, 170), anchor="lm")
        dr.text((x, 250), tr(title), font=f, fill=(255, 255, 255, 255), anchor="lm")
        dr.text((x, 325), tr(years), font=_font("Arial Bold.ttf", 34), fill=(246, 196, 52, 255), anchor="lm")
        dr.line((x, 372, x + 960, 372), fill=(246, 196, 52, 200), width=3)
        d = max(1.0, s["t1"] - s["t0"])
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        y = 455
        for j, txt in enumerate(facts):
            al = ease((lt - 0.35 - j * d * 0.72 / len(facts)) / 0.45)
            ff = _font("Arial Bold.ttf", 46)
            lines, cur = [], ""
            for w_ in tr(txt).split():
                if od.textlength((cur + " " + w_).strip(), font=ff) > 900:
                    lines.append(cur)
                    cur = w_
                else:
                    cur = (cur + " " + w_).strip()
            lines.append(cur)
            if al > 0:
                dx = int(26 * (1 - al))
                od.rectangle((x + dx, y - 22, x + dx + 8, y + 22 + 58 * (len(lines) - 1)), fill=(214, 40, 58, int(255 * al)))
                for q, ln in enumerate(lines):
                    od.text((x + 34 + dx, y + q * 58), ln, font=ff, fill=(255, 255, 255, int(255 * al)), anchor="lm")
            y += 58 * len(lines) + 34
        im.alpha_composite(ov)
        if s.get("badge"):
            self.fbadge(im, s)

    def trio(self, im, s, lt):
        """Несколько портретов в ряд: trio = [(портрет, имя, годы), …]."""
        n = len(s["trio"])
        w, h, gap = 430, 610, 90
        x0 = (W - n * w - (n - 1) * gap) // 2
        d = max(1.0, s["t1"] - s["t0"])
        for j, (name, title, years) in enumerate(s["trio"]):
            al = ease((lt - 0.1 - j * min(0.8, d * 0.18)) / 0.45)
            if al <= 0:
                continue
            c = Image.new("RGBA", (w + 60, h + 160), (0, 0, 0, 0))
            c.alpha_composite(self._bust(name, w, h))
            dr = ImageDraw.Draw(c)
            f = _font("Arial Bold Italic.ttf", 44)
            while dr.textlength(tr(title), font=f) > w + 40:
                f = f.font_variant(size=f.size - 1)
            dr.text((w / 2 + 30, h + 82), tr(title), font=f, fill=(255, 255, 255, 255), anchor="mm")
            dr.text((w / 2 + 30, h + 128), tr(years), font=_font("Arial Bold.ttf", 28), fill=(246, 196, 52, 255), anchor="mm")
            c.putalpha(c.getchannel("A").point(lambda v: int(v * al)))
            im.alpha_composite(c, (x0 + j * (w + gap) - 30, int(80 + 30 * (1 - al))))

    def cap(self, im, txt, lt):
        """Крупная подпись под картиной."""
        al = ease((lt - 0.35) / 0.4)
        if al <= 0:
            return
        f = _font("Arial Bold.ttf", 50)
        dr = ImageDraw.Draw(im)
        while dr.textlength(txt, font=f) > W - 260:
            f = f.font_variant(size=f.size - 2)
        w = int(dr.textlength(txt, font=f)) + 72
        pl = Image.new("RGBA", (w * 2, 176), (0, 0, 0, 0))
        ImageDraw.Draw(pl).rounded_rectangle((0, 0, w * 2 - 1, 175), 20, fill=(250, 214, 64, 255))
        pl = pl.resize((w, 88), Image.LANCZOS)
        ImageDraw.Draw(pl).text((w / 2, 44), txt, font=f, fill=(18, 18, 18, 255), anchor="mm")
        if al < 1:
            pl.putalpha(pl.getchannel("A").point(lambda v: int(v * al)))
        im.alpha_composite(pl, (int(W / 2 - w / 2), int(915 + 20 * (1 - al))))

    def quote(self, im, s, lt):
        """Цитата героя крупно внизу: quote = (текст по-английски, подпись)."""
        txt, who = s["quote"]
        al = ease((lt - 0.15) / 0.6)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dr = ImageDraw.Draw(ov)
        f, fw = _font("Arial Bold Italic.ttf", 46), _font("Arial Bold.ttf", 24)
        lines, cur = [], ""
        for w_ in ("“" + txt + "”").split():
            if dr.textlength((cur + " " + w_).strip(), font=f) > 1350:
                lines.append(cur)
                cur = w_
            else:
                cur = (cur + " " + w_).strip()
        lines.append(cur)
        h_ = len(lines) * 60 + 90
        y0 = H - h_ - 70
        for q in range(y0 - 130, H):  # мягкое затемнение снизу
            dr.line((0, q, W, q), fill=(8, 9, 12, int(225 * min(1.0, (q - y0 + 130) / 170))))
        for j, ln in enumerate(lines):
            dr.text((W / 2, y0 + 30 + j * 60), ln, font=f, fill=(255, 255, 255, 255), anchor="mm")
        dr.text((W / 2, y0 + 30 + len(lines) * 60 + 6), "— " + who, font=fw, fill=(246, 196, 52, 255), anchor="mm")
        if al < 1:
            ov.putalpha(ov.getchannel("A").point(lambda v: int(v * al)))
        im.alpha_composite(ov)

    def map_layer(self, cam, lname, tex):
        """Серая суша с рельефом, страны — плотной заливкой (рельеф просвечивает), тонкие светлые границы."""
        L = self.layers[lname]
        view = cam.view()
        im = Image.new("RGB", (W * SS, H * SS), OCEAN)
        dr = ImageDraw.Draw(im)
        lm = Image.new("L", im.size, 0)
        land = self.data["land"].intersection(view)
        draw_geom(dr, cam, land, fill=LAND)
        draw_geom(ImageDraw.Draw(lm), cam, land, fill=255)
        for key, g in L["polities"]:
            g = g.intersection(view)
            if not g.is_empty:
                draw_geom(dr, cam, g, fill=COLORS[key])
        for key, g in L["hatch"]:
            g = g.intersection(view)
            if g.is_empty:
                continue
            mask = Image.new("L", im.size, 0)
            draw_geom(ImageDraw.Draw(mask), cam, g, fill=255)
            st = stripes(COLORS[key], 235)
            im.paste(st.convert("RGB"), (0, 0), ImageChops.multiply(mask, st.getchannel("A")))
        lk = unary_union([L["lakes"], self.nat_lakes]).intersection(view)
        if not lk.is_empty:
            draw_geom(dr, cam, lk, fill=OCEAN)
            draw_geom(ImageDraw.Draw(lm), cam, lk, fill=0)
        rv = self.river.intersection(view)
        for ln in getattr(rv, "geoms", [rv]):
            if ln.geom_type == "LineString" and len(ln.coords) > 1:
                dr.line([cam.to_px(x, y) for x, y in ln.coords], fill=(46, 84, 128), width=max(2, int((4.2 if cam.w < 3.5e6 else 2.6) * SS)), joint="curve")
        for key, g in L["polities"]:
            g = g.intersection(view)
            for q in polys(g):
                pts = [cam.to_px(x, y) for x, y in q.exterior.coords]
                if len(pts) > 2:
                    dr.line(pts, fill=BORDER, width=SS)
        a = np.asarray(im.resize((W, H), Image.LANCZOS), np.float32)
        m = np.asarray(lm.resize((W, H), Image.LANCZOS), np.float32)[..., None] / 255.0
        a = a * (1 - m) + a * tex[..., None] * m
        k = live_k(cam)
        if k > 0:  # близко — «живая» карта: спутниковая природа, страны полупрозрачно, тени облаков
            a = a * (1 - k) + self.live_layer(cam, L, view) * k
        return np.clip(a, 0, 255)

    def live_layer(self, cam, L, view):
        bm = bm_crop(cam)
        ov = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
        dr = ImageDraw.Draw(ov)
        for key, g in L["polities"]:
            g = g.intersection(view)
            if not g.is_empty:
                draw_geom(dr, cam, g, fill=COLORS[key] + (LIVE_TINT,))
        for key, g in L["hatch"]:
            g = g.intersection(view)
            if g.is_empty:
                continue
            mask = Image.new("L", ov.size, 0)
            draw_geom(ImageDraw.Draw(mask), cam, g, fill=255)
            st = stripes(COLORS[key], 150)
            ov.paste(st, (0, 0), ImageChops.multiply(mask, st.getchannel("A")))
        for key, g in L["polities"]:
            for q in polys(g.intersection(view)):
                pts = [cam.to_px(x, y) for x, y in q.exterior.coords]
                if len(pts) > 2:
                    dr.line(pts, fill=BORDER + (235,), width=SS)
        ov = ov.resize((W, H), Image.LANCZOS)
        base = Image.fromarray(bm).convert("RGBA")
        base.alpha_composite(ov)
        out = np.asarray(base.convert("RGB"), np.float32)
        return out * clouds(cam, getattr(self, "_now", 0.0))[..., None]

    def frame(self, t):
        self._now = t
        s, i = self.tl.scene_at(t)
        prev = self.tl.scenes[i - 1] if i > 0 else s
        lt = t - s["t0"]
        who = lambda q: (q["hero"][0] if q.get("hero") else None, tuple(c[0] for c in q.get("trio", [])))  # noqa: E731
        same_full = s.get("full") and prev is not s and prev.get("full") and prev["full"][0] == s["full"][0] and who(prev) == who(s)
        if s.get("full") and (same_full or lt >= 0.5 or prev is s):  # карта под картиной не видна — не считаем её
            im = self.full_pic(s, t)
            if s.get("badge") and s.get("fbadge"):
                self.fbadge(im, s)
            if s.get("quote"):
                self.quote(im, s, lt)
            return im.convert("RGB")
        im = self.map_frame(s, prev, i, t, lt)
        if s.get("full"):
            top = self.full_pic(s, t)
            src = self.full_pic(prev, t) if prev.get("full") else im
            im = Image.blend(src, top, ease(lt / 0.5))
        elif prev is not s and prev.get("full") and lt < 0.5:
            im = Image.blend(self.full_pic(prev, t), im, ease(lt / 0.5))
        if s.get("quote"):
            self.quote(im, s, lt)
        return im.convert("RGB")

    def fbadge(self, im, s):
        txt = tr(s["badge"])
        dr = ImageDraw.Draw(im)
        f = _font("Arial Bold Italic.ttf", 34)
        w_ = dr.textlength(txt, font=f)
        dr.rounded_rectangle((48, 44, 48 + w_ + 48, 104), 22, fill=(24, 24, 26), outline=(120, 104, 60), width=2)
        dr.text((72 + w_ / 2, 74), txt, font=f, fill=(246, 196, 52), anchor="mm")

    def map_frame(self, s, prev, i, t, lt):
        # камера: плавный переход за первые 1.4 с сцены + лёгкий дрейф
        cam_a, cam_b = Cam(*prev["cam"]), Cam(*s["cam"])
        k = ease(lt / min(1.4, max(0.4, s["t1"] - s["t0"])))
        cam = Cam.lerp(cam_a, cam_b, k)
        drift = 1 - 0.012 * min(lt, 6) / 6
        cam.w *= drift
        tex = texture(cam)
        a = self.map_layer(cam, s["layer"], tex)
        if s.get("reveal"):  # волна присоединения: новый слой проявляется с запада на восток
            b = self.map_layer(cam, s["reveal"], tex)
            edge = -0.1 + 1.25 * ease(lt / max(0.5, s["t1"] - s["t0"] - 0.3))
            if s.get("reveal_dir", "e") == "w":  # волна с востока на запад
                xs = np.linspace(0, 1, W, dtype=np.float32)
                m = np.clip((edge - (1 - xs)) / 0.08, 0, 1)[None, :, None]
            elif s.get("reveal_dir", "e") == "s":
                ys = np.linspace(0, 1, H, dtype=np.float32)
                m = np.clip((edge - ys) / 0.1, 0, 1)[:, None, None]
            else:
                xs = np.linspace(0, 1, W, dtype=np.float32)
                m = np.clip((edge - xs) / 0.08, 0, 1)[None, :, None]
            a = a * (1 - m) + b * m
        prev_layer = prev.get("reveal", prev["layer"])
        if prev_layer != s["layer"] and lt < 0.8:
            b = self.map_layer(cam, prev_layer, tex)
            m = ease(lt / 0.8)
            a = b * (1 - m) + a * m
        # виньетка
        a *= self.tl.vignette[..., None]
        im = Image.fromarray(a.astype(np.uint8)).convert("RGBA")
        pb = prev.get("battle") if prev is not s else None
        if s.get("battle"):
            self.battle(im, s, prev, lt, t)
        else:
            if s.get("modern"):
                self.modern_borders(im, cam, lt, prev.get("modern"))
            if not s.get("notrk"):
                self.draw_track(im, cam, s, prev, lt)
        self.overlays(im, cam, s, lt, t)
        if pb and not s.get("battle") and lt < 0.6:  # выход из схемы — растворением
            top = Image.new("RGBA", (W, H))
            self.battle(top, prev, prev, 99, t)
            im = Image.blend(top, im, ease(lt / 0.6))
        self.hud(im, s, prev, lt)
        if s.get("chart"):
            self.army_chart(im, s, prev, lt)
        elif prev is not s and prev.get("chart") and not prev.get("full") and lt < 0.5:
            self.army_chart(im, prev, prev, 99, 1 - ease(lt / 0.5))
        return im

    def army_chart(self, im, s, prev, lt, al=1.0):
        """Столбики: как таяла главная армия в 1812 году; chart = сколько столбиков уже показано."""
        n, was = s["chart"], prev.get("chart", 0) if prev is not s else s["chart"]
        data = _sc.ARMY_1812
        if not prev.get("chart") or (prev.get("full") and prev is not s):
            al *= ease(lt / 0.5)
        w, h = 620, 330
        c = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
        dr = ImageDraw.Draw(c)
        dr.rounded_rectangle((2, 2, w * 2 - 3, h * 2 - 3), 28, fill=(20, 20, 23, 248), outline=(246, 196, 52, 255), width=4)
        dr.text((36, 46), "MAIN ARMY, 1812", font=_font("Arial Bold.ttf", 34), fill=(246, 196, 52, 255), anchor="lm")
        dr.text((w * 2 - 36, 46), "approx. men", font=_font("Arial Bold.ttf", 28), fill=(176, 176, 182, 255), anchor="rm")
        base, top, step = h * 2 - 72, 150, (w * 2 - 60) / len(data)
        dr.line((30, base, w * 2 - 30, base), fill=(110, 110, 118, 255), width=3)
        fn, fp = _font("Arial Bold.ttf", 40), _font("Arial Bold.ttf", 26)
        for q, (place, men) in enumerate(data):
            cx = 30 + step * (q + 0.5)
            x0, x1 = cx - step * 0.36, cx + step * 0.36
            full_h = (base - top) * men / data[0][1]
            if q >= n:
                continue
            g = 1.0 if q < was else ease((lt - 0.3) / 1.0)
            if g <= 0:
                continue
            if q:  # пунктиром — сколько было в начале похода
                dr.rectangle((x0, top, x1, base - 2), fill=(48, 48, 55, int(255 * g)))
            last = q == n - 1
            dr.rectangle((x0, min(base - full_h * g, base - 3), x1, base - 2), fill=(214, 64, 58, 255) if last and q else (62, 108, 216, 255))
            dr.text((cx, base - full_h * g - 24), "%dK" % (men // 1000), font=fn, fill=(255, 255, 255, int(255 * g)), anchor="mm")
            dr.text((cx, base + 34), place, font=fp, fill=(220, 220, 226, int(255 * g)), anchor="mm")
        c = c.resize((w, h), Image.LANCZOS)
        if al < 1:
            c.putalpha(c.getchannel("A").point(lambda v: int(v * max(0.0, al))))
        im.alpha_composite(c, (40, 36))

    def country_names(self, s):
        """Названия крупных стран в кадре: подпись в «полюсе недоступности» той части страны, где столица."""
        from shapely.ops import polylabel
        key_ = (s["layer"], tuple(s["cam"]), bool(s.get("title")), tuple(s.get("labels", [])),
                bool(s.get("portrait")), bool(s.get("inset")), s.get("inset_at"), s.get("reveal"), s.get("names_off", False))
        if key_ in self._names:
            return self._names[key_]
        res = []
        if not s.get("names_off") and not s.get("battle"):
            cam = Cam(*s["cam"])
            view = cam.view()
            yr = layer_year(s["layer"])
            k = W / cam.w
            pol = dict(self.layers[s["layer"]]["polities"]) if False else {}
            for key, g in self.layers[s["layer"]]["polities"]:
                pol[key] = g
            busy = [(690, 960, 1230, H)]  # занятые прямоугольники: плашка с годом, счётчик, карточки, подписи
            at = lambda ll: [q / SS for q in cam.to_px(*geo.proj_xy(*ll))]  # noqa: E731
            for lab in s.get("labels", []):
                cx, cy = at(CITY[lab])
                busy.append((cx - 24, cy - 26, cx + 46 + 13 * len(tr(lab)), cy + 26))
            for txt, lonlat in [(st[0], st[1]) for st in s.get("stats", [])] + [(rg[0], rg[2]) for rg in s.get("regions", [])]:
                cx, cy = at(lonlat)
                busy.append((cx - 11 * len(tr(txt)) - 20, cy - 32, cx + 11 * len(tr(txt)) + 20, cy + 32))
            for mk in s.get("marks", []):
                cx, cy = at(mk[1])
                busy.append((cx - 36, cy - 36, cx + 36, cy + 36))
            for u in s.get("units", []):
                for ll in [u[3]] + ([u[5]["to"]] if len(u) > 5 and u[5].get("to") else []):
                    cx, cy = at(ll)
                    busy.append((cx - 100, cy - 60, cx + 100, cy + 45))
            if s.get("title"):
                cx, cy = at(s["title"][1])
                busy.append((cx - 24 * len(tr(s["title"][0])), cy - 60, cx + 24 * len(tr(s["title"][0])), cy + 60))
            if not s.get("nohud"):
                busy.append((1530, 0, W, 225))
            if s.get("chart"):
                busy.append((0, 0, 680, 385))
            if s.get("portrait"):
                busy.append((0, 80, 430, 620))
            if s.get("inset"):
                busy.append((0, 580, 660, H) if s.get("inset_at") == "l" else (1260, 580, W, H))
            for key, cap, name, y0, y1, *rad in COUNTRY_NAMES:
                name = tr(name)
                if not (y0 <= yr <= y1) or key not in pol:
                    continue
                if s.get("reveal") and not (y0 <= layer_year(s["reveal"]) <= y1):
                    continue  # во время присоединения подпись завоёванной страны не держим
                pt = Point(*geo.proj_xy(*cap))
                comp = [q for q in polys(pol[key]) if q.distance(pt) < 60000]
                if not comp:
                    continue
                piece = unary_union(comp).intersection(view)
                if s.get("reveal"):  # подпись — только там, где страна остаётся и после волны
                    piece = piece.intersection(unary_union([g for k2, g in self.layers[s["reveal"]]["polities"] if k2 == key]))
                if rad:  # подпись только для своей части общего контура (Новая Испания / Перу)
                    piece = piece.intersection(pt.buffer(rad[0] * 1000))
                parts = [q for q in polys(piece)]
                if not parts:
                    continue
                big = max(parts, key=lambda q: q.area)
                if big.area * k * k < 0.045 * (W * SS) * (H * SS) / (SS * SS):
                    continue
                c = polylabel(big, tolerance=cam.w / 400)
                x0, y0 = (q / SS for q in cam.to_px(c.x, c.y))
                hw = len(name) * 11.5 + 14
                spots = sorted(((dx, dy) for dx in range(-600, 601, 60) for dy in range(-360, 361, 40)), key=lambda q: q[0] ** 2 + 1.5 * q[1] ** 2)
                inv = cam.to_px(0, 0), cam.to_px(1000, 1000)
                sx, sy = (inv[1][0] - inv[0][0]) / 1000 / SS, (inv[1][1] - inv[0][1]) / 1000 / SS
                best = None
                for dx, dy in spots:
                    fx, fy = x0 + dx, y0 + dy
                    r = (fx - hw, fy - 90, fx + hw, fy + 28)
                    if r[0] < 12 or r[2] > W - 12 or r[1] < 8 or r[3] > H - 12:
                        continue
                    if any(r[0] < q[2] and r[2] > q[0] and r[1] < q[3] and r[3] > q[1] for q in busy):
                        continue
                    if all(big.contains(Point(c.x + (dx + e * hw * 0.6) / sx, c.y + dy / sy)) for e in (-1, 0, 1)) or (dx, dy) == (0, 0):
                        best = (fx, fy, r)
                        break
                if not best:
                    continue
                x, y = best[0] * SS, best[1] * SS
                busy.append(best[2])
                res.append((key, name, (x, y), yr))
        self._names[key_] = res
        return res

    # ---------- поход, счётчик, схемы, нынешние границы ----------
    def draw_track(self, im, cam, s, prev, lt):
        """Поход: trk = (имя похода, номер точки). Новый поход рисуется с начала, trk_from — с какой точки вести линию."""
        if not s.get("trk"):
            return
        name, idx = s["trk"]
        tr_ = self.tracks[name]
        pv = prev.get("trk")
        i0 = s["trk_from"] if "trk_from" in s else (min(pv[1], idx) if pv and pv[0] == name else 0)
        if prev is s:
            i0 = idx
        a, b = tr_.dist(i0), tr_.dist(idx)
        p = ease((lt - 0.3) / max(1.0, (s["t1"] - s["t0"]) * 0.8))
        pts = tr_.upto(a + (b - a) * p)
        ov = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
        dr = ImageDraw.Draw(ov)
        q = [cam.to_px(*w_) for w_ in pts]
        if len(q) > 1:
            dr.line(q, fill=(255, 246, 226, 235), width=9 * SS, joint="curve")
            dr.line(q, fill=(200, 22, 40, 255), width=5 * SS, joint="curve")
        x, y = q[-1]
        tok = unit_token(_sc.TRACK_SIDE.get(name, "ottoman"), 14, 42 * SS)
        if tok.width < x < W * SS - tok.width and tok.height < y < H * SS - tok.height:
            ov.alpha_composite(tok, (int(x - tok.width / 2), int(y - tok.height / 2)))
        im.alpha_composite(ov.resize((W, H), Image.LANCZOS))

    def modern_borders(self, im, cam, lt, already):
        al = 1.0 if already else ease(lt / 1.2)
        ov = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
        dr = ImageDraw.Draw(ov)
        g = self.modern.intersection(cam.view())
        for ln in getattr(g, "geoms", [g]):
            if ln.geom_type == "LineString" and len(ln.coords) > 1:
                dr.line([cam.to_px(x, y) for x, y in ln.coords], fill=(20, 24, 60, int(255 * al)), width=4 * SS, joint="curve")
        im.alpha_composite(ov.resize((W, H), Image.LANCZOS))

    def hud(self, im, s, prev, lt):
        if s.get("nohud") or not s.get("hud") or s.get("battle"):
            return
        fresh = prev.get("nohud") or prev is s
        al = ease(lt / 0.5) if fresh else 1.0
        age, rank, army = s["hud"]
        pa = prev.get("hud") or s["hud"]
        if army is not None and pa[2]:
            army = pa[2] + (army - pa[2]) * ease(lt / 1.5)
        rows = [("AGE", str(age)), ("RANK", rank), (s.get("hud_lbl") or ("MAIN ARMY" if s.get("chart") else "ARMY"), "—" if not army or army < 500 else "≈ " + fmt_n(round(army / 1000) * 1000))]
        w, h = 350, 158
        c = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
        dr = ImageDraw.Draw(c)
        dr.rounded_rectangle((2, 2, w * 2 - 3, h * 2 - 3), 28, fill=(20, 20, 23, 226), outline=(246, 196, 52, 255), width=4)
        f1, f2 = _font("Arial Bold.ttf", 32), _font("Arial Bold Italic.ttf", 46)
        for q, (a, b) in enumerate(rows):
            y = 56 + q * 100
            dr.text((32, y), a, font=f1, fill=(176, 176, 182, 255), anchor="lm")
            dr.text((w * 2 - 32, y), b, font=f2, fill=(246, 196, 52, 255) if q == 0 else (255, 255, 255, 255), anchor="rm")
            if q:
                dr.line((32, y - 50, w * 2 - 32, y - 50), fill=(70, 70, 76, 255), width=2)
        c = c.resize((w, h), Image.LANCZOS)
        if al < 1:
            c.putalpha(c.getchannel("A").point(lambda v: int(v * al)))
        im.alpha_composite(c, (W - w - 40, 36))

    def battle(self, im, s, prev, lt, t):
        name, ph = s["battle"]
        spec = _sc.BATTLES[name]
        same = prev is not s and prev.get("battle") and prev["battle"][0] == name
        p0 = prev["battle"][1] if same else ph
        k = ease(lt / 2.0) if same and p0 != ph else 1.0
        out = battle_bg(name).copy()
        A, Z = spec["phases"][p0], spec["phases"][ph]
        dead0, dead1 = spec.get("dead", {}).get(p0, []), spec.get("dead", {}).get(ph, [])
        dr = ImageDraw.Draw(out)
        ft, fs = _font("Arial Bold Italic.ttf", 24), _font("Arial Bold.ttf", 17)
        for txt, x, y in spec["tags"]:
            dr.text((x + 1, y + 2), txt, font=ft, fill=(0, 0, 0, 130), anchor="mm")
            dr.text((x, y), txt, font=ft, fill=(226, 222, 206, 235), anchor="mm")
        arr = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
        ad = ImageDraw.Draw(arr)
        order = sorted(spec["units"], key=lambda u: {"mole": 0, "city": 1}.get(spec["units"][u][1], 2))
        texts = []
        for u in order:
            side, kind, w, h, label = spec["units"][u]
            a, z = A.get(u), Z.get(u)
            if not a and not z:
                continue
            al = 1.0
            if a is None:
                a = z if kind != "mole" else (z[0] + z[2] / 2, z[1], 10, z[3])
                al = ease(lt / 0.8) if kind != "mole" else 1.0
            if z is None:
                z, al = a, 1 - k
                if al <= 0:
                    continue
            a = tuple(a) + (() if len(a) == 4 else (w, h))
            z = tuple(z) + (() if len(z) == 4 else (w, h))
            kk = ease(lt / 3.0) if kind == "mole" and same else k
            x, y, w_, h_ = (a[i] + (z[i] - a[i]) * kk for i in range(4))
            d0, d1 = (0.42 if u in dead0 else 1.0), (0.42 if u in dead1 else 1.0)
            al *= d0 + (d1 - d0) * k
            if kind in ("inf", "cav", "ele", "cha") and al > 0.5:  # строй чуть дышит
                y += math.sin(t * 2.1 + x * 0.01) * 1.6
                x += math.sin(t * 1.3 + y * 0.013) * 1.2
            if kind in ("fleet", "ship", "shipv", "shiph"):
                y += math.sin(t * 1.8 + x * 0.01) * 4
            stp = 4 if (a[2:] != z[2:] and k < 1) or kind == "mole" else 1
            spr = battle_block(side, kind, max(8, int(w_ / stp) * stp), max(8, int(h_ / stp) * stp))
            px, py = int(x - spr.width / 2), int(y - spr.height / 2)
            if kind not in ("mole", "city"):
                sh = Image.new("RGBA", spr.size, (0, 0, 0, 0))
                sh.putalpha(spr.getchannel("A").point(lambda v: int(v * 0.4 * al)))
                out.alpha_composite(sh, (max(0, px + 5), max(0, py + 8)))
            if al < 1:
                spr = spr.copy()
                spr.putalpha(spr.getchannel("A").point(lambda v: int(v * al)))
            out.alpha_composite(spr, (max(0, px), max(0, py)))
            if label and u not in spec.get("mute", {}).get(ph, []):
                up = y < 540 and kind != "city"
                ty = y - h_ / 2 - 16 if up else y + h_ / 2 + 18
                if kind == "city":
                    ty = y - h_ / 2 - 22
                texts.append((x, ty, label, al))
        for x, y, label, al in texts:
            tw = dr.textlength(label, font=fs)
            tag = Image.new("RGBA", (int(tw) + 18, 26), (0, 0, 0, 0))
            td = ImageDraw.Draw(tag)
            td.rounded_rectangle((0, 0, tag.width - 1, 25), 6, fill=(18, 18, 20, int(205 * al)))
            td.text((tag.width / 2, 13), label, font=fs, fill=(255, 255, 255, int(255 * al)), anchor="mm")
            out.alpha_composite(tag, (max(0, int(x - tag.width / 2)), max(0, int(y - 13))))
        if p0 != ph or not same:
            q = ease((lt - 0.2) / 1.2)
            fade_a = 1 - ease((lt - 3.2) / 0.8)
            for x0, y0, x1, y1, bend in spec["arrows"][ph]:
                if q <= 0 or fade_a <= 0:
                    continue
                seg = bezier((x0 * SS, y0 * SS), (x1 * SS, y1 * SS), bend)[:max(3, int(60 * q))]
                ca = int(235 * fade_a)
                ad.line(seg, fill=(20, 20, 20, int(150 * fade_a)), width=15 * SS, joint="curve")
                ad.line(seg, fill=(255, 255, 255, ca), width=8 * SS, joint="curve")
                (xa, ya), (xb, yb) = seg[-2], seg[-1]
                an, Lh = math.atan2(yb - ya, xb - xa), 32 * SS
                ad.polygon([(xb + math.cos(an) * Lh * 0.5, yb + math.sin(an) * Lh * 0.5), (xb + math.cos(an + 2.5) * Lh, yb + math.sin(an + 2.5) * Lh),
                            (xb + math.cos(an - 2.5) * Lh, yb + math.sin(an - 2.5) * Lh)], fill=(255, 255, 255, ca))
            out.alpha_composite(arr.resize((W, H), Image.LANCZOS))
        for j, (x, y) in enumerate(spec.get("fires", {}).get(ph, [])):
            if lt < 0.8 + 0.25 * j and p0 != ph:
                continue
            spr = flame_sprite(int(64 * (1 + 0.06 * math.sin(t * 9 + j))), (t * 1.7 + j * 0.37) % 1.0)
            out.alpha_composite(spr, (int(x - spr.width / 2), int(y - spr.height / 2)))
        dr = ImageDraw.Draw(out)
        title = tr(spec["title"])
        f = _font("Arial Bold Italic.ttf", 50)
        dr.text((W / 2 + 3, 63), title, font=f, fill=(0, 0, 0, 150), anchor="mm")
        dr.text((W / 2, 60), title, font=f, fill=(255, 255, 255, 255), anchor="mm")
        if s.get("note"):  # цифры под схемой
            nf = _font("Arial Bold.ttf", 34)
            na = ease((lt - 0.4) / 0.4)
            nw = dr.textlength(tr(s["note"]), font=nf)
            pl = Image.new("RGBA", (int(nw) + 48, 60), (250, 214, 64, int(255 * na)))
            ImageDraw.Draw(pl).text((pl.width / 2, 30), tr(s["note"]), font=nf, fill=(18, 18, 18, int(255 * na)), anchor="mm")
            out.alpha_composite(pl, (int(W / 2 - pl.width / 2), 990))
        if not same and lt < 0.6 and prev is not s:
            out = Image.blend(im, out, ease(lt / 0.6))
        im.paste(out)

    # ---------- оверлеи ----------
    def overlays(self, im, cam, s, lt, t):
        dur = s["t1"] - s["t0"]
        fade = min(1.0, lt / 0.35)
        ov = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
        dr = ImageDraw.Draw(ov)
        F = self.F
        for (a_name, b_name, bend, *rest) in s.get("arrows", []):
            delay = rest[0] if rest else 0.0
            p = ease((lt - delay) / 1.2)
            if p <= 0:
                continue
            A = cam.to_px(*geo.proj_xy(*CITY[a_name]))
            B = cam.to_px(*geo.proj_xy(*CITY[b_name]))
            pts = bezier(A, B, bend)
            n = max(2, int(len(pts) * p))
            seg = pts[:n]
            if n < 3:
                continue
            dr.line(seg, fill=(20, 20, 20, 160), width=14 * SS, joint="curve")
            dr.line(seg, fill=(255, 255, 255, 255), width=8 * SS, joint="curve")
            (x1, y1), (x2, y2) = seg[-2], seg[-1]
            ang = math.atan2(y2 - y1, x2 - x1)
            L = 34 * SS * min(1.0, 0.3 + p * 3)  # наконечник растёт вместе со стрелкой
            head = [(x2 + math.cos(ang) * L * 0.5, y2 + math.sin(ang) * L * 0.5),
                    (x2 + math.cos(ang + 2.5) * L, y2 + math.sin(ang + 2.5) * L),
                    (x2 + math.cos(ang - 2.5) * L, y2 + math.sin(ang - 2.5) * L)]
            dr.polygon(head, fill=(255, 255, 255, 255), outline=(20, 20, 20, 200))
        if s.get("route"):
            pts = [None if c == "|" else cam.to_px(*geo.proj_xy(*CITY[c])) for c in s["route"]]
            p = ease(lt / max(1.0, dur * 0.8))
            seglist = [(pts[j], pts[j + 1]) for j in range(len(pts) - 1) if pts[j] and pts[j + 1]]
            total = sum(math.dist(a_, b_) for a_, b_ in seglist)
            drawn, path = 0.0, []
            for a_, b_ in seglist:
                d = math.dist(a_, b_)
                if drawn + d <= total * p:
                    path.append((a_, b_))
                    drawn += d
                else:
                    r = (total * p - drawn) / d
                    path.append((a_, (a_[0] + (b_[0] - a_[0]) * r, a_[1] + (b_[1] - a_[1]) * r)))
                    break
            for (x0, y0), (x1, y1) in path:  # пунктир
                d = math.dist((x0, y0), (x1, y1))
                steps = max(1, int(d / (22 * SS)))
                for q in range(steps):
                    if q % 2 == 0:
                        dr.line([(x0 + (x1 - x0) * q / steps, y0 + (y1 - y0) * q / steps),
                                 (x0 + (x1 - x0) * (q + 1) / steps, y0 + (y1 - y0) * (q + 1) / steps)],
                                fill=(255, 255, 255, 235), width=5 * SS)
        for mk in s.get("marks", []):
            x, y = cam.to_px(*geo.proj_xy(*mk[1]))
            r = 26 * SS * (0.6 + 0.4 * ease(lt / 0.4))
            if mk[0] == "x":
                dr.ellipse((x - r, y - r, x + r, y + r), fill=(245, 240, 230, int(240 * fade)), outline=(200, 30, 40, 255), width=4 * SS)
                q = r * 0.55
                dr.line((x - q, y - q, x + q, y + q), fill=(200, 30, 40, 255), width=6 * SS)
                dr.line((x - q, y + q, x + q, y - q), fill=(200, 30, 40, 255), width=6 * SS)
            elif mk[0] == "?":
                dr.ellipse((x - r, y - r, x + r, y + r), fill=(245, 240, 230, int(240 * fade)), outline=(60, 40, 20, 255), width=3 * SS)
                dr.text((x, y), "?", font=F["badge"], fill=(120, 30, 30, 255), anchor="mm")
            elif mk[0] == "pulse":
                for ring in range(3):
                    ph = ((lt * 0.8 + ring / 3) % 1.0)
                    rr = r * (0.4 + ph * 1.8)
                    dr.ellipse((x - rr, y - rr, x + rr, y + rr), outline=(255, 230, 120, int(255 * (1 - ph))), width=3 * SS)
        # войска, флоты, огонь восстаний (как на образце)
        for u in s.get("units", []):
            kind, side, yr_u, lonlat, cnt = u[:5]
            o = u[5] if len(u) > 5 else {}
            delay = o.get("delay", 0.0)
            if lt < delay:
                continue
            x0, y0 = cam.to_px(*geo.proj_xy(*lonlat))
            if o.get("to"):
                x1, y1 = cam.to_px(*geo.proj_xy(*o["to"]))
                mv = ease((lt - delay - 0.4) / max(1.5, dur * 0.75 - delay))
                x, y = x0 + (x1 - x0) * mv, y0 + (y1 - y0) * mv
            else:
                x1, y1 = x0, y0
                x, y = x0, y0
            for j in range(cnt):
                a_ = ease((lt - delay - 0.09 * j) / 0.35)
                if a_ <= 0:
                    continue
                if kind == "army":
                    d = 44 * SS
                    per = min(cnt, 4)
                    r_, c_ = divmod(j, per)
                    rowlen = min(per, cnt - r_ * per)
                    px = x + (c_ - (rowlen - 1) / 2) * d * 1.02 + (r_ % 2) * d * 0.25
                    py = y + r_ * d * 0.92
                    spr = unit_token(side, yr_u, int(d * (0.6 + 0.4 * a_)))
                elif kind == "ship":
                    w = 78 * SS
                    left = (x1 < x0 - 1) or o.get("left", False)
                    col, row = j % 3, j // 3
                    px = x + (col - 1) * w * 1.05 * (1 if cnt > 1 else 0) + (row % 2) * w * 0.5
                    py = y + row * w * 0.75 + (col % 2) * w * 0.28
                    py += math.sin(t * 2.2 + j * 1.7) * 2.5 * SS  # покачивание на волнах
                    spr = ship_sprite(side, yr_u, int(w), o.get("steam"), left)
                    if a_ < 1:
                        spr = spr.copy()
                        spr.putalpha(spr.getchannel("A").point(lambda v, a=a_: int(v * a)))
                    ov.alpha_composite(spr, (int(px - spr.width / 2), int(py - spr.height / 2)))
                    if j == 0 or j == cnt - 1 and cnt > 3:  # ромб-флаг над флотом
                        em = emblem(side, yr_u, 34 * SS) if side in FLAG_KEYS else unit_token(side, yr_u, 34 * SS)
                        ov.alpha_composite(em, (int(px - em.width / 2), int(py - spr.height / 2 - em.height * 0.9)))
                    continue
                else:  # "fire": огонь восстания / пожар
                    d = 46 * SS
                    ofs = [(0, 0), (1.1, 0.5), (-1.0, 0.7), (0.2, 1.2), (-0.4, -1.0)][j % 5]
                    px, py = x + ofs[0] * d, y + ofs[1] * d
                    ph = (t * 1.7 + j * 0.37) % 1.0
                    spr = flame_sprite(int(d * (0.6 + 0.4 * a_) * (1 + 0.06 * math.sin(t * 9 + j))), ph)
                    glow = int(110 * a_ * (0.75 + 0.25 * math.sin(t * 6 + j)))
                    gr = d * 0.95
                    dr.ellipse((px - gr, py - gr, px + gr, py + gr), fill=(255, 110, 20, glow // 3))
                if a_ < 1:
                    spr = spr.copy()
                    spr.putalpha(spr.getchannel("A").point(lambda v, a=a_: int(v * a)))
                ov.alpha_composite(spr, (int(px - spr.width / 2), int(py - spr.height / 2)))
        # названия стран (как на образце: ромб-флаг и крупный белый курсив с тенью)
        prev_names = {n for _, n, _, _ in self.country_names(self.tl.scenes[self.tl.scenes.index(s) - 1])} \
            if self.tl.scenes.index(s) > 0 else set()
        for key, name, (x0, y0), yr in ([] if s.get("battle") else self.country_names(s)):
            ofs = (cam.to_px(*self._world_of(s, x0, y0)))
            x, y = ofs
            al = 255 if name in prev_names else int(255 * fade)
            f = F["country"]
            dr.text((x + 3 * SS, y + 4 * SS), name, font=f, fill=(0, 0, 0, int(al * 0.45)), anchor="mm")
            dr.text((x, y), name, font=f, fill=(255, 255, 255, al), anchor="mm")
            em = emblem(key, yr, 46 * SS)
            if al < 255:
                em.putalpha(em.getchannel("A").point(lambda v, a=al: v * a // 255))
            ov.alpha_composite(em, (int(x - 23 * SS), int(y - 60 * SS - 23 * SS)))
        for reg in s.get("regions", []):
            txt, sub, lonlat = reg
            x, y = cam.to_px(*geo.proj_xy(*lonlat))
            plate(dr, x, y, tr(txt), F["plate"], al=int(255 * fade), sub=tr(sub) or None, sub_font=F["plate_sub"])
        for k_, st in enumerate(s.get("stats", [])):
            txt, lonlat, kind = st
            pp = ease((lt - 0.3 - 0.4 * k_) / 0.4)
            if pp <= 0:
                continue
            x, y = cam.to_px(*geo.proj_xy(*lonlat))
            fill = (250, 214, 64) if kind == "y" else (250, 250, 248)
            hw = dr.textlength(tr(txt), font=F["stat"]) / 2 + 30 * SS  # плашка всегда целиком в кадре
            x = min(max(x, hw + 20 * SS), W * SS - hw - 20 * SS)
            y = min(max(y, 70 * SS), (H - 150) * SS)
            plate(dr, x, y, tr(txt), F["stat"], fill=fill, al=int(255 * pp))
        for lab in s.get("labels", []):
            name = lab
            x, y = cam.to_px(*geo.proj_xy(*CITY[name]))
            txt = tr(name).upper()
            al = int(255 * fade)
            dr.ellipse((x - 7 * SS, y - 7 * SS, x + 7 * SS, y + 7 * SS), fill=(255, 255, 255, al), outline=(30, 30, 30, al), width=2 * SS)
            tb = dr.textbbox((0, 0), txt, font=F["label"])
            tw, th = tb[2] - tb[0], tb[3] - tb[1]
            bx, by = x + 14 * SS, y - th / 2 - 8 * SS
            rounded(dr, (bx, by, bx + tw + 20 * SS, by + th + 16 * SS), 5 * SS, fill=(250, 250, 248, al))
            dr.text((bx + 10 * SS, by + 8 * SS - tb[1]), txt, font=F["label"], fill=(20, 20, 20, al))
        if s.get("title"):
            txt, lonlat = s["title"]
            txt = tr(txt)
            x, y = cam.to_px(*geo.proj_xy(*lonlat))
            f = F["title"]
            al = int(255 * fade)
            dr.text((x + 4 * SS, y + 5 * SS), txt, font=f, fill=(0, 0, 0, int(120 * fade)), anchor="mm")
            dr.text((x, y), txt, font=f, fill=(255, 255, 255, al), anchor="mm")
        if s.get("badge"):
            txt = tr(s["badge"])
            f = F["badge"]
            tb = dr.textbbox((0, 0), txt, font=f)
            tw, th = tb[2] - tb[0], tb[3] - tb[1]
            cx, cy = W * SS / 2, H * SS - 62 * SS
            if s.get("battle"):  # на схеме битвы низ по центру занят подписями — дата слева вверху
                cx, cy = 48 * SS + tw / 2 + 26 * SS, 74 * SS
            rounded(dr, (cx - tw / 2 - 26 * SS, cy - th / 2 - 14 * SS, cx + tw / 2 + 26 * SS, cy + th / 2 + 16 * SS),
                    24 * SS, fill=(24, 24, 26, 235), outline=(70, 66, 50, 255), width=2 * SS)
            dr.text((cx, cy), txt, font=f, fill=(246, 196, 52, 255), anchor="mm")
        if s.get("pie"):
            p = ease(lt / 1.2)
            cx, cy, r = W * SS - 150 * SS, 150 * SS, 70 * SS
            dr.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(40, 40, 44, 230), outline=(250, 250, 250, 255), width=4 * SS)
            dr.pieslice((cx - r, cy - r, cx + r, cy + r), -90, -90 + 90 * p, fill=COLORS["ottoman"] + (255,))
            dr.text((cx - r - 20 * SS, cy), "1/4", font=F["big"], fill=(255, 255, 255, 255), anchor="rm")
        im.alpha_composite(ov.resize((W, H), Image.LANCZOS))
        if s.get("portrait"):
            self.card(im, s["portrait"], lt, dur)
        if s.get("inset"):
            self.inset(im, s["inset"], lt, dur, s.get("inset_at"))

    def _world_of(self, s, x, y):
        """Пиксель на целевой камере сцены → координаты мира (подпись едет вместе с картой)."""
        c = Cam(*s["cam"])
        k = W * SS / c.w
        return (c.x + (x - W * SS / 2) / k, c.y - (y - H * SS / 2) / k)

    def card(self, im, spec, lt, dur):
        name, title, years = spec
        title, years = tr(title), tr(years)
        p = ease(lt / 0.5) * (1 - ease((lt - (dur - 0.35)) / 0.35)) if not spec_keep(spec) else ease(lt / 0.5)
        cw, ch = 330, 440
        x = int(48 - (1 - p) * 120)
        y = 120
        src = self.img(name)
        sw, sh = src.size
        r = max(cw / sw, ch / sh)
        ph = src.resize((int(sw * r) + 1, int(sh * r) + 1), Image.LANCZOS)
        ph = ph.crop(((ph.width - cw) // 2, int((ph.height - ch) * 0.15), (ph.width - cw) // 2 + cw, int((ph.height - ch) * 0.15) + ch))
        card = Image.new("RGBA", (cw + 12, ch + 12), (0, 0, 0, 0))
        d = ImageDraw.Draw(card)
        d.rounded_rectangle((0, 0, cw + 11, ch + 11), 14, fill=(235, 230, 215, 255))
        mask = Image.new("L", (cw, ch), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, cw - 1, ch - 1), 10, fill=255)
        card.paste(ph, (6, 6), mask)
        grad = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        gd = ImageDraw.Draw(grad)
        for yy in range(ch // 2, ch):
            gd.line((0, yy, cw, yy), fill=(0, 0, 0, int(220 * (yy - ch / 2) / (ch / 2))))
        card.alpha_composite(Image.composite(grad, Image.new("RGBA", (cw, ch), (0, 0, 0, 0)), mask), (6, 6))
        f1 = fonts(1)
        d = ImageDraw.Draw(card)
        fn = f1["card_name"]
        while d.textlength(title, font=fn) > cw - 30 and fn.size > 16:  # длинное имя — мельче шрифт
            fn = fn.font_variant(size=fn.size - 1)
        d.text((24, ch - 62 + (f1["card_name"].size - fn.size) // 2), title, font=fn, fill=(255, 255, 255, 255))
        d.text((26, ch - 24), years, font=f1["card_years"], fill=(246, 196, 52, 255))
        sh_ = Image.new("RGBA", card.size, (0, 0, 0, 0))
        sh_.putalpha(card.getchannel("A").point(lambda v: int(v * 0.5)))
        sh_ = sh_.filter(ImageFilter.GaussianBlur(12))
        a = card.getchannel("A").point(lambda v: int(v * p))
        card.putalpha(a)
        sha = sh_.getchannel("A").point(lambda v: int(v * p))
        sh_.putalpha(sha)
        im.alpha_composite(sh_, (x + 8, y + 12))
        im.alpha_composite(card, (x, y))

    def inset(self, im, name, lt, dur, at=None):
        p = ease(lt / 0.5) * (1 - ease((lt - (dur - 0.35)) / 0.35))
        src = self.img(name)
        k_ = src.width / src.height  # высокая гравюра — рамка выше и уже
        iw, ih = (560, 315) if k_ > 1.6 else (int((250000 * k_) ** 0.5) // 2 * 2, int((250000 / k_) ** 0.5) // 2 * 2)
        z = 1.0 + 0.06 * min(1, lt / max(dur, 1))
        sw, sh = src.size
        r = max(iw / sw, ih / sh) * z
        ph = src.resize((int(sw * r) + 1, int(sh * r) + 1), Image.LANCZOS)
        ph = ph.crop(((ph.width - iw) // 2, (ph.height - ih) // 2, (ph.width - iw) // 2 + iw, (ph.height - ih) // 2 + ih))
        card = Image.new("RGBA", (iw + 10, ih + 10), (0, 0, 0, 0))
        d = ImageDraw.Draw(card)
        d.rounded_rectangle((0, 0, iw + 9, ih + 9), 16, fill=(245, 245, 240, 255))
        mask = Image.new("L", (iw, ih), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, iw - 1, ih - 1), 12, fill=255)
        card.paste(ph, (5, 5), mask)
        card.putalpha(card.getchannel("A").point(lambda v: int(v * p)))
        x, y = (70 if at == "l" else W - iw - 70, H - ih - 150) if not isinstance(at, tuple) else at
        y = int(y + (1 - p) * 40)
        im.alpha_composite(card, (x, y))


def spec_keep(spec):
    return False


# ---------- таймлайн ----------
class Timeline:
    def __init__(self, scenes, times, total):
        self.scenes = []
        for j, (sc, (t0, t1)) in enumerate(zip(scenes, times)):
            s = dict(sc)
            s["t0"] = t0 if j else 0.0
            s["t1"] = times[j + 1][0] if j + 1 < len(times) else total
            self.scenes.append(s)
        # наследование: если поле не задано — берём из предыдущей сцены
        for j in range(1, len(self.scenes)):
            for k in ("cam", "layer", "badge", "hud", "trk", "nohud"):
                if k not in self.scenes[j] and k in self.scenes[j - 1]:
                    self.scenes[j][k] = self.scenes[j - 1][k]
        for j, s in enumerate(self.scenes):  # одна картина на несколько фраз — одно непрерывное приближение
            if s.get("full"):
                a = b = j
                while a > 0 and (self.scenes[a - 1].get("full") or [0])[0] == s["full"][0]:
                    a -= 1
                while b + 1 < len(self.scenes) and (self.scenes[b + 1].get("full") or [0])[0] == s["full"][0]:
                    b += 1
                s["f0"], s["f1"] = self.scenes[a]["t0"], self.scenes[b]["t1"] + 0.5
        yy, xx = np.mgrid[0:H, 0:W]
        d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
        self.vignette = np.clip(1.08 - 0.32 * d ** 2, 0.55, 1.0).astype(np.float32)
        self.total = total

    def scene_at(self, t):
        for i, s in enumerate(self.scenes):
            if s["t0"] <= t < s["t1"]:
                return s, i
        return self.scenes[-1], len(self.scenes) - 1


_R = None


def _init(tl):
    global _R
    _R = Renderer(tl)


def _render(t):
    return _R.frame(t).tobytes()


def make_timeline():
    phrases = json.loads((B / "voice/phrases.json").read_text())
    assert len(phrases) == len(SCENES), "сцен %d, фраз %d" % (len(SCENES), len(phrases))
    times = [tuple(x) for x in json.loads((B / "voice/times.json").read_text())]
    assert len(times) == len(phrases)
    total = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                  str(B / "voice/voice.mp3")], capture_output=True, text=True).stdout) + 1.5
    tl = Timeline(SCENES, times, total)
    (B / "timeline.json").write_text(json.dumps(
        [{"i": i + 1, "t0": round(s["t0"], 2), "t1": round(s["t1"], 2), "clip": s.get("clip"), "text": phrases[i]}
         for i, s in enumerate(tl.scenes)], ensure_ascii=False, indent=1))
    return tl


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--still", type=int, help="кадр из середины сцены N (с 1) → build/still_N.png")
    ap.add_argument("--at", type=float, default=0.5, help="позиция внутри сцены для --still, 0..1")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--procs", type=int, default=int(os.environ.get("PROCS", 3)))
    ap.add_argument("--frames", type=int, nargs=2, help="кадры [f0, f1) → patch_<f0>.mp4 (для облака)")
    ap.add_argument("--window", type=float, nargs=2, help="перерисовать только отрезок [t0, t1] с → patch_<t0>.mp4")
    a = ap.parse_args()
    tl = make_timeline()
    if a.still:
        s = tl.scenes[a.still - 1]
        r = Renderer(tl)
        im = r.frame(s["t0"] + (s["t1"] - s["t0"]) * a.at)
        out = B / ("still_%02d.png" % a.still)
        im.save(out)
        print(out)
        return
    n = int(tl.total * a.fps)
    out = B / "map.mp4"
    frames = [i / a.fps for i in range(n)]
    if a.window or a.frames:
        f0, f1 = a.frames if a.frames else (int(a.window[0] * a.fps), int(a.window[1] * a.fps))
        frames = frames[f0:f1]
        out = B / ("patch_%06d.mp4" % f0)
    ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H),
                           "-r", str(a.fps), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                           "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
    with mp.get_context("fork").Pool(a.procs, initializer=_init, initargs=(tl,)) as pool:
        for k, buf in enumerate(pool.imap(_render, frames, chunksize=4)):
            ff.stdin.write(buf)
            if k % 150 == 0:
                print("кадр %d/%d" % (k, n), flush=True)
    ff.stdin.close()
    ff.wait()
    print(out)


if __name__ == "__main__":
    main()
