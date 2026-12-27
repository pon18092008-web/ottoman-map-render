"""Устойчивая геометрия: если GEOS не справился с точными координатами, повторяем на сетке 1 м."""
import shapely
import shapely.ops
from shapely.errors import GEOSException
from shapely.geometry.base import BaseGeometry


def _wrap(name):
    fn, sfn = getattr(BaseGeometry, name), getattr(shapely, name)

    def g(self, other, *a, **k):
        try:
            return fn(self, other, *a, **k)
        except GEOSException:
            print("robust:", name, flush=True)
            return sfn(shapely.make_valid(self), shapely.make_valid(other), grid_size=1.0)
    setattr(BaseGeometry, name, g)


for _n in ("difference", "intersection", "union"):
    _wrap(_n)
_uu = shapely.ops.unary_union


def unary_union(gs):
    try:
        return _uu(gs)
    except GEOSException:
        print("robust: unary_union", flush=True)
        return shapely.union_all([shapely.make_valid(g) for g in gs], grid_size=1.0)


shapely.ops.unary_union = unary_union
