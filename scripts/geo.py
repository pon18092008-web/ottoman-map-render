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
CLIP = box(-179.99, -58, 179.99, 83)


def proj_xy(lon, lat):
    return _tr.transform(lon, lat)


def _project(g):
    return transform(lambda x, y, z=None: _tr.transform(x, y), g)


def read_shp(path):
    """Минимальный читатель .shp: полигоны (5) и полилинии (3)."""
    data = pathlib.Path(path).read_bytes()
    pos, out = 100, []
    while pos < len(data):
        _, length = struct.unpack(">ii", data[pos:pos + 8])
        rec = data[pos + 8: pos + 8 + length * 2]
        pos += 8 + length * 2
        st = struct.unpack("<i", rec[:4])[0]
        if st not in (3, 5):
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
    land = land.difference(natural_lakes())
    rivers = unary_union([g.intersection(CLIP) for g in read_shp(GEO / "rivers" / "ne_50m_rivers_lake_centerlines.shp")])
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


def lonlat_poly(coords):
    """Полигон по списку (lon, lat) → в проекции (для ручных областей: Ингрия, Левобережье и т.п.)."""
    return _clean(_project(Polygon(coords)))


if __name__ == "__main__":
    d = load()
    for y, p in d["years"].items():
        print(y, len(p), sorted(p)[:8])
