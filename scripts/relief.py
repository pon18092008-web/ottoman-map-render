"""Затенённый рельеф Natural Earth (SR_50M, равнопромежуточная) → проекция Миллера, build/relief.npy.

Кадр берёт из него кусок под камеру (relief_crop) и умножает цвета суши на тень.
"""
import math
import pathlib

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "relief" / "SR_50M.tif"
OUT = ROOT / "build" / "relief.npy"
R = 6378137.0
LAT_N, LAT_S = 83.0, -58.0


def mill_y(lat):
    return 1.25 * R * math.log(math.tan(math.pi / 4 + 0.4 * math.radians(lat)))


NAT_SRC = ROOT / "assets" / "ne1" / "NE1_50M_SR" / "NE1_50M_SR.tif"
NAT_OUT = ROOT / "build" / "nature.npy"


def build(src_path=SRC, out=None, mode="L"):
    out_path = out or OUT
    Image.MAX_IMAGE_PIXELS = None
    src = np.asarray(Image.open(src_path).convert(mode), np.float32)
    sh, sw = src.shape[:2]
    px = 2 * math.pi * R / sw  # метров на пиксель по x (как у исходника на экваторе)
    y0, y1 = mill_y(LAT_N), mill_y(LAT_S)
    rows = int((y0 - y1) / px)
    ys = y0 - (np.arange(rows) + 0.5) * px
    lat = np.degrees(2.5 * np.arctan(np.exp(0.8 * ys / R)) - 0.625 * math.pi)
    sr = np.clip((90 - lat) / 180 * sh - 0.5, 0, sh - 1)
    i0 = np.floor(sr).astype(int)
    i1 = np.minimum(i0 + 1, sh - 1)
    f = (sr - i0).reshape((-1,) + (1,) * (src.ndim - 1))
    res = src[i0] * (1 - f) + src[i1] * f
    out_path.parent.mkdir(parents=True, exist_ok=True)
    np.save(out_path, res.astype(np.uint8))
    np.save(out_path.with_suffix(".meta.npy"), np.array([-math.pi * R, y0, px]))
    return res


def load_nature():
    """Природные цвета Natural Earth I (леса, пустыни, льды + тень гор) в проекции Миллера."""
    if not NAT_OUT.exists():
        build(NAT_SRC, NAT_OUT, "RGB")
    a = np.load(NAT_OUT)
    x0, y0, px = np.load(NAT_OUT.with_suffix(".meta.npy"))
    return Image.fromarray(a), (x0, y0, px)


def load():
    if not OUT.exists():
        build()
    a = np.load(OUT)
    x0, y0, px = np.load(OUT.with_suffix(".meta.npy"))
    return Image.fromarray(a), (x0, y0, px)


if __name__ == "__main__":
    a = build()
    print(a.shape, np.percentile(a, [1, 25, 50, 75, 99]))


BM_SRC = ROOT / "assets" / "bm" / "bm.jpg"
BM_OUT = ROOT / "build" / "bluemarble.npy"
BM_WIDTH = 16200  # 2.5 км/пиксель — хватает на самые близкие камеры


def build_bm():
    """Спутниковый снимок NASA Blue Marble (суша + рельеф дна) → проекция Миллера, по кускам (экономим память)."""
    Image.MAX_IMAGE_PIXELS = None
    im = Image.open(BM_SRC).convert("RGB")
    if im.size[0] != BM_WIDTH:
        im = im.resize((BM_WIDTH, BM_WIDTH // 2), Image.LANCZOS)
    src = np.asarray(im)
    del im
    sh, sw = src.shape[:2]
    px = 2 * math.pi * R / sw
    y0, y1 = mill_y(LAT_N), mill_y(LAT_S)
    rows = int((y0 - y1) / px)
    out = np.empty((rows, sw, 3), np.uint8)
    for a in range(0, rows, 400):
        ys = y0 - (np.arange(a, min(rows, a + 400)) + 0.5) * px
        lat = np.degrees(2.5 * np.arctan(np.exp(0.8 * ys / R)) - 0.625 * math.pi)
        sr = np.clip((90 - lat) / 180 * sh - 0.5, 0, sh - 1)
        i0 = np.floor(sr).astype(int)
        i1 = np.minimum(i0 + 1, sh - 1)
        f = (sr - i0)[:, None, None].astype(np.float32)
        out[a:a + len(ys)] = (src[i0] * (1 - f) + src[i1] * f + 0.5).astype(np.uint8)
    BM_OUT.parent.mkdir(parents=True, exist_ok=True)
    np.save(BM_OUT, out)
    np.save(BM_OUT.with_suffix(".meta.npy"), np.array([-math.pi * R, y0, px]))


def load_bm():
    if not BM_OUT.exists():
        build_bm()
    a = np.load(BM_OUT)
    x0, y0, px = np.load(BM_OUT.with_suffix(".meta.npy"))
    return Image.fromarray(a), (x0, y0, px)
