"""Геоданные: чтение shapefile/GeoJSON, проекция, кэш. Без сторонних GIS-пакетов кроме shapely/pyproj."""
import json
import pathlib
import pickle
import struct

from pyproj import Transformer
from shapely.geometry import LineString, MultiLineString, MultiPolygon, Polygon, box, shape
from shapely.ops import transform, unary_union

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEO = ROOT / "assets" / "geo"
CACHE = ROOT / "build" / "geo_cache.pkl"
# Цилиндрическая проекция Миллера: «прямая» карта мира, параллели горизонтальны, меридианы вертикальны
PROJ = "+proj=mill +lon_0=0 +R=6378137 +units=m"
_tr = Transformer.from_crs("EPSG:4326", PROJ, always_xy=True)
# весь мир без Антарктиды и крайнего севера
CLIP = box(-22, -12, 158, 76)  # от Атлантики до Японии и Явы


def proj_xy(lon, lat):
    return _tr.transform(lon, lat)


def _project(g):
    return transform(lambda x, y, z=None: _tr.transform(x, y), g)


def read_shp(path, keep=False):
    """Минимальный читатель .shp: полигоны (5) и полилинии (3)."""
    data = pathlib.Path(path).read_bytes()
    pos, out = 100, []
    while pos < len(data):
        _, length = struct.unpack(">ii", data[pos:pos + 8])
        rec = data[pos + 8: pos + 8 + length * 2]
        pos += 8 + length * 2
        st = struct.unpack("<i", rec[:4])[0]
        if st not in (3, 5):
            if keep:  # пустая запись: сохраняем номер, чтобы совпадало с .dbf
                out.append(MultiLineString([]))
            continue
        nparts, npts = struct.unpack("<ii", rec[36:44])
        parts = list(struct.unpack("<%di" % nparts, rec[44:44 + 4 * nparts])) + [npts]
        pts = struct.unpack("<%dd" % (2 * npts), rec[44 + 4 * nparts: 44 + 4 * nparts + 16 * npts])
        rings = [[(pts[2 * i], pts[2 * i + 1]) for i in range(parts[k], parts[k + 1])] for k in range(nparts)]
        if st == 3:
            out.append(MultiLineString([r for r in rings if len(r) > 1]))
        else:
            polys = []
            for r in rings:  # внешние кольца по часовой стрелке в shp; дыры игнорируем (мелочь для 1:50m)
                if len(r) >= 4:
                    p = Polygon(r)
                    a = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(r, r[1:]))
                    if a < 0:
                        polys.append(p.buffer(0))
            out.append(unary_union(polys) if polys else None)
    if keep:
        return [g if g is not None else MultiLineString([]) for g in out]
    return [g for g in out if g is not None and not g.is_empty]


def read_dbf(path):
    """Минимальный читатель .dbf: список словарей полей."""
    data = pathlib.Path(path).read_bytes()
    n, hlen, rlen = struct.unpack("<IHH", data[4:12])
    fields, pos = [], 32
    while data[pos] != 0x0D:
        name = data[pos:pos + 11].split(b"\0")[0].decode()
        fields.append((name, data[pos + 16]))
        pos += 32
    out = []
    for i in range(n):
        rec, off, row = data[hlen + i * rlen: hlen + (i + 1) * rlen], 1, {}
        for name, ln in fields:
            row[name] = rec[off:off + ln].decode("utf-8", "replace").strip()
            off += ln
        out.append(row)
    return out


def natural_lakes():
    """Природные озёра (без водохранилищ XX века) — их вычитаем из суши."""
    f = GEO / "lakes" / "ne_50m_lakes"
    shapes = read_shp(str(f) + ".shp")
    rows = read_dbf(str(f) + ".dbf")
    # read_shp выкидывает пустые записи — у озёр их нет, порядок совпадает
    assert len(shapes) == len(rows), (len(shapes), len(rows))
    keep = [g for g, r in zip(shapes, rows) if r.get("featurecla", "").lower().startswith("lake")
            and g.area > 0.3]  # только крупные: Великие озёра, Виктория, Байкал, Ладога…
    return unary_union(keep)


RIVERS = {"Huang", "Chang Jiang", "Yangtze", "Jinsha", "Amu Darya", "Panj", "Syr Darya", "Naryn", "Indus", "Heilong Jiang", "Amur", "Argun’", "Selenga", "Irtysh", "Ertis", "Ertix", "Ob", "Ural", "Kama", "Tarim", "Ganges", "Yamuna", "Han", "Hong", "Songhua", "Tobol", "Yenisey", "Angara", "Lena", "Danube", "Donau", "Rhin", "Waal", "Tisa", "Mur", "Dniester", "Nile", "Rosetta Branch", "Damietta Branch", "Euphrates", "Firat", "Al Furat", "Dicle", "Tigris", "Po", "Volga", "Don",
          "Dnipro", "Dnepre", "Dnieper", "Rhine", "Rhein", "Elbe", "Oder", "Odra", "Vistula", "Wisła", "Neman", "Nemunas", "Nyoman", "Seine", "Loire", "Rhône", "Rhone", "Garonne", "Ebro",
          "Tajo", "Tagus", "Tejo", "Douro", "Duero", "Daugava", "Zapadnaya Dvina", "Berezina", "Byerazino", "Inn", "Drava", "Sava", "Tisza", "Shatt al-Arab", "Moselle"}


NEMAN = [(26.4, 53.45), (25.3, 53.55), (24.5, 53.6), (23.83, 53.68), (23.95, 54.1), (24.05, 54.4), (23.95, 54.75), (23.88, 54.9), (23.3, 55.05), (22.77, 55.07), (21.9, 55.08), (21.35, 55.3)]
BEREZINA = [(28.0, 54.95), (28.2, 54.6), (28.35, 54.33), (28.5, 54.2), (28.85, 53.85), (28.95, 53.45), (29.25, 53.13), (29.6, 52.75), (30.3, 52.5)]
MOSKVA = [(35.6, 55.5), (36.1, 55.6), (36.8, 55.7), (37.6, 55.74), (38.2, 55.45), (38.85, 55.08)]


def inland_seas():
    """Каспий — дыра в контуре Евразии (read_shp дыры выкидывает), древний Арал — во всю прежнюю ширину."""
    data, pos, out = (GEO / "land" / "ne_50m_land.shp").read_bytes(), 100, []
    while pos < len(data):
        _, length = struct.unpack(">ii", data[pos:pos + 8])
        rec = data[pos + 8: pos + 8 + length * 2]
        pos += 8 + length * 2
        nparts, npts = struct.unpack("<ii", rec[36:44])
        parts = list(struct.unpack("<%di" % nparts, rec[44:44 + 4 * nparts])) + [npts]
        pts = struct.unpack("<%dd" % (2 * npts), rec[44 + 4 * nparts: 44 + 4 * nparts + 16 * npts])
        for k in range(nparts):
            r = [(pts[2 * i], pts[2 * i + 1]) for i in range(parts[k], parts[k + 1])]
            if sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(r, r[1:])) > 0:
                out.append(Polygon(r).buffer(0))
    f = GEO / "lakes" / "ne_50m_lakes"
    out += [g for g, r in zip(read_shp(str(f) + ".shp"), read_dbf(str(f) + ".dbf")) if r.get("name") in ("Lake Van", "Lake Urmia")]
    out.append(Polygon([(58.2, 43.7), (58.25, 45.4), (58.9, 46.1), (59.9, 46.5), (61.0, 46.9), (61.8, 46.6), (61.1, 45.7), (61.2, 44.7), (60.6, 43.9), (59.5, 43.5)]))
    return unary_union(out)


def _clean(g):
    """После проекции и упрощения контуры бывают самопересекающимися — чиним."""
    from shapely.validation import make_valid
    g = make_valid(g)
    polys = [p for p in getattr(g, "geoms", [g]) if p.geom_type in ("Polygon", "MultiPolygon")]
    return unary_union(polys).buffer(0) if polys else g


def load():
    if CACHE.exists():
        return pickle.loads(CACHE.read_bytes())
    land = unary_union([g.intersection(CLIP) for g in read_shp(GEO / "land" / "ne_50m_land.shp")])
    land = land.difference(unary_union([natural_lakes(), inland_seas()]))
    rf = GEO / "rivers" / "ne_50m_rivers_lake_centerlines"
    rs, rr = read_shp(str(rf) + ".shp", True), read_dbf(str(rf) + ".dbf")
    assert len(rs) == len(rr), (len(rs), len(rr))
    rivers = unary_union([g.intersection(CLIP) for g, r in zip(rs, rr) if r.get("name") in RIVERS])
    years = {}
    for f in sorted(GEO.glob("world_*.geojson")):
        ys = f.stem.split("_")[1]
        y = -int(ys[2:]) if ys.startswith("bc") else int(ys)
        polities = {}
        for feat in json.loads(f.read_text())["features"]:
            pr = feat["properties"]
            name = (pr.get("NAME") or "").strip()
            if not name or not feat.get("geometry"):
                continue
            subj = (pr.get("SUBJECTO") or "").strip()
            if subj and subj != name:  # «Египет <Великобритания>»: по подданству красим колонии
                name = "%s <%s>" % (name, subj)
            g = shape(feat["geometry"]).buffer(0).intersection(CLIP)
            if g.is_empty:
                continue
            polities[name] = unary_union([polities[name], g]) if name in polities else g
        years[y] = {n: _clean(_project(g).simplify(1500)) for n, g in polities.items()}
    res = {"land": _clean(_project(land).simplify(1500)), "rivers": _project(rivers).simplify(1500), "years": years}
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_bytes(pickle.dumps(res))
    return res


def _wob(x, y):
    """Плавное смещение точки, зависящее только от её места: общие границы соседей остаются общими."""
    from math import sin
    dx = 0.075 * sin(3.1 * y + 1.3 * x) + 0.05 * sin(7.3 * y - 2.1 * x + 1) + 0.028 * sin(17.1 * y + 9.7 * x + 2)
    dy = 0.065 * sin(2.9 * x - 1.1 * y + 4) + 0.045 * sin(6.7 * x + 3.3 * y + 2) + 0.025 * sin(16.3 * x - 8.9 * y)
    k = min(1.0, max(0.0, (x - 58) / 6))  # в степи и Азии длинные линии изгибаем сильнее
    dx += k * (0.2 * sin(1.25 * y + 0.5 * x + 1) + 0.09 * sin(2.3 * y - 0.9 * x))
    dy += k * (0.17 * sin(1.15 * x - 0.4 * y + 2) + 0.08 * sin(2.1 * x + 1.2 * y))
    return x + dx, y + dy


def lonlat_poly(coords, exact=False):
    """Полигон по списку (lon, lat) → в проекции. Длинные прямые дробятся и слегка изгибаются, чтобы границы выглядели живыми."""
    if exact:
        return _clean(_project(Polygon(coords)))
    out = []
    for (x0, y0), (x1, y1) in zip(coords, coords[1:] + coords[:1]):
        n = max(1, int(max(abs(x1 - x0), abs(y1 - y0)) / 0.08))
        out += [_wob(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
    return _clean(_project(Polygon(out).buffer(0)))


if __name__ == "__main__":
    d = load()
    for y, p in d["years"].items():
        print(y, len(p), sorted(p)[:8])
