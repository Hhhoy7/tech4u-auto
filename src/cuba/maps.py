"""مسارات SVG للخرائط من world-atlas (ملفات output/cuba/atlas)."""
import json
from pathlib import Path


def rings(topo):
    sx, sy = topo["transform"]["scale"]; tx, ty = topo["transform"]["translate"]
    arcs = []
    for a in topo["arcs"]:
        x = y = 0; pts = []
        for dx, dy in a:
            x += dx; y += dy; pts.append((x * sx + tx, y * sy + ty))
        arcs.append(pts)

    def ring(ids):
        out = []
        for i in ids:
            p = arcs[i] if i >= 0 else arcs[~i][::-1]
            out += p[1:] if out else p
        return out

    for g in topo["objects"]["countries"]["geometries"]:
        polys = g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]] if g["type"] == "Polygon" else []
        yield g.get("properties", {}).get("name", ""), [ring(r) for p in polys for r in p]


def paths(file, box, size, names=None):
    """box = (غرب, جنوب, شرق, شمال)؛ size = (عرض, ارتفاع)."""
    w, s, e, n = box; W, H = size
    k = min(W / (e - w), H / (n - s)); ox = (W - (e - w) * k) / 2; oy = (H - (n - s) * k) / 2
    proj = lambda lon, lat: (ox + (lon - w) * k, oy + (n - lat) * k)
    out = []
    for name, rs in rings(json.loads(Path(file).read_text())):
        d = ""
        if name == "Antarctica":
            continue
        for r in rs:
            if max(x for x, _ in r) - min(x for x, _ in r) > 300:  # حلقة تعبر خط الطول 180
                r = [(x + 360 if x < 0 else x, y) for x, y in r]
            if max(x for x, _ in r) < w - 30 or min(x for x, _ in r) > e + 30:
                continue
            d += "M" + "L".join("%.1f %.1f" % proj(*p) for p in r) + "Z"
        if d:
            out.append({"name": name, "d": d, "hot": bool(names and name in names)})
    return out, proj
