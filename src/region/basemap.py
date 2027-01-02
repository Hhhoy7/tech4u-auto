"""خريطة تضاريس ملوّنة (ميركاتور) من بيانات ارتفاع مفتوحة (Terrain Tiles) وألوان Blue Marble من ناسا."""
import io, json, math, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
W = ROOT / "output/region"

(W / "tiles").mkdir(parents=True, exist_ok=True)
if not (W / "marble.jpg").exists():  # من حزمة three-globe
    urllib.request.urlretrieve("https://unpkg.com/three-globe/example/img/earth-blue-marble.jpg", W / "marble.jpg")

def build(Z, X0, X1, Y0, Y1):
    def tile(xy):
        x, y = xy; f = W / f"tiles/{Z}_{x}_{y}.png"
        if not f.exists():
            for n in range(5):
                try:
                    f.write_bytes(urllib.request.urlopen(f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x}/{y}.png", timeout=60).read())
                    break
                except OSError:
                    if n == 4:
                        raise
        return x, y, np.asarray(Image.open(f).convert("RGB"), np.float32)

    h = np.zeros(((Y1 - Y0) * 256, (X1 - X0) * 256), np.float32)
    with ThreadPoolExecutor(16) as ex:
        for x, y, a in ex.map(tile, [(x, y) for x in range(X0, X1) for y in range(Y0, Y1)]):
            h[(y - Y0) * 256:(y - Y0 + 1) * 256, (x - X0) * 256:(x - X0 + 1) * 256] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    H, Wd = h.shape
    N = 256 * 2 ** Z
    lon = (np.arange(Wd) + X0 * 256) / N * 360 - 180
    lat = np.degrees(np.arctan(np.sinh(math.pi * (1 - 2 * (np.arange(H) + Y0 * 256) / N))))

    # ألوان الأرض من Blue Marble بعد إعادة إسقاطها
    m = Image.open(W / "marble.jpg").convert("RGB"); mw, mh = m.size
    box = (int((lon[0] + 180) / 360 * mw), 0, int((lon[-1] + 180) / 360 * mw) + 1, mh)
    cols = np.asarray(m.crop(box).resize((Wd, mh), Image.BICUBIC), np.float32)
    rows = np.clip(((90 - lat) / 180 * mh).astype(int), 0, mh - 1)
    c = cols[rows] / 255

    def ramp(v, stops):
        xs = [s[0] for s in stops]
        return np.stack([np.interp(v, xs, [s[1][i] for s in stops]) for i in range(3)], -1).astype(np.float32) / 255

    hyp = ramp(h, [(-50, (96, 128, 78)), (150, (170, 160, 96)), (500, (214, 176, 112)), (1200, (188, 130, 84)), (2500, (148, 96, 74)), (4500, (238, 232, 224))])
    lum = c @ np.array([.3, .6, .1], np.float32)
    sat = np.clip(lum[..., None] + (c - lum[..., None]) * 1.5, 0, 1)
    land = np.clip(sat * 1.15 + .04, 0, 1) * .55 + hyp * .45
    gy, gx = np.gradient(h)
    k = np.cos(np.radians(lat))[:, None] * 40075000 / N
    sx, sy = gx / k * 14, gy / k * 14
    shade = (sx * .6 + sy * .6 + .55) / np.sqrt(1 + sx ** 2 + sy ** 2) / .55
    land = np.clip(land * (.32 + .68 * np.clip(shade, .15, 1.75))[..., None], 0, 1)
    sea = ramp(h, [(-5000, (6, 22, 48)), (-2500, (9, 44, 78)), (-800, (14, 74, 108)), (-100, (28, 118, 136)), (0, (66, 160, 160))])
    sea = np.clip(sea * (.9 + .1 * np.clip(shade, .3, 1.6))[..., None], 0, 1)
    img = np.where((h <= 0)[..., None], sea, land)
    return Image.fromarray((img * 255).astype(np.uint8)), {"n": N, "x0": X0 * 256, "y0": Y0 * 256, "w": Wd, "h": H}

# الأساس: من المغرب إلى الهند
im, meta = build(6, 28, 49, 18, 34)
im.save(W / "base.jpg", quality=92)
im.resize((1344, 1024)).save(W / "base_preview.jpg")
# رقعة دقيقة لبلاد الشام بحواف متدرجة
det, d = build(8, 148, 158, 99, 110)
a = np.minimum.outer(np.minimum(np.arange(d["h"]), np.arange(d["h"])[::-1]), np.minimum(np.arange(d["w"]), np.arange(d["w"])[::-1]))
det.putalpha(Image.fromarray((np.clip(a / 220, 0, 1) * 255).astype(np.uint8)))
det.save(W / "levant.webp", quality=92)
meta["levant"] = {"x": d["x0"] / 4 - meta["x0"], "y": d["y0"] / 4 - meta["y0"], "w": d["w"] / 4, "h": d["h"] / 4}
json.dump(meta, open(W / "base.json", "w"))
print(meta)
