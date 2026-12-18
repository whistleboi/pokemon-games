"""paldea_lockdown_pics.py - pictures of the worst spots paldea_lockdown.py found: each a crop of the map seen from above, its
ground shaded by height (the game's standing height where the sweep walked), water blue, shut tiles grey, the problem tiles
marked (red: a cliff you walk off; magenta: walked under water; yellow: swum with no water drawn or off the water; cyan:
a seam's step or gap; white: crossing step).

    python dev/tools/paldea_lockdown_pics.py LOCKDOWN.json OUTDIR [N]      (game folder)"""
import json
import os
import pickle
import sys

import numpy as np
from PIL import Image, ImageDraw

GEO = json.load(open("dev/builders/town_maps/paldea_geo.json", encoding="utf-8"))
TM = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
MARK = {"cliff_walk": (230, 40, 40), "under_water": (230, 40, 230), "swim_dry": (250, 220, 40), "swim_off": (250, 160, 30),
        "nofloor": (0, 0, 0), "seam": (40, 230, 230)}
SCALE = 4


def heights(name, rep, dump):
    e = GEO[name]
    wh = np.load("assets/3d/paldea/%s.npz" % e["scene"])["pre_wh"].astype("f8")
    pn = rep.get("place")
    if pn in dump:
        for (x, y), v in dump[pn][2].items():
            if 0 <= y < wh.shape[0] and 0 <= x < wh.shape[1]:
                wh[y, x] = v[0]
    return wh


def art_of(rep):
    m = TM[rep["map"]]
    return (m["rooms"][rep["room"]] if rep.get("room") else m)["art"]


def crop(name, rep, dump, marks, title, out, box=None):
    wh = heights(name, rep, dump)
    art = np.array([list(r) for r in art_of(rep)])
    H, W = wh.shape
    pts = [tuple(p[:2]) for k, ps in marks.items() for p in ps]
    if box is None:
        if pts:   # the densest 120 x 90 window
            P = np.array(pts)
            best = max(P[:: max(1, len(P) // 400)], key=lambda c: int(((abs(P[:, 0] - c[0]) < 60) & (abs(P[:, 1] - c[1]) < 45)).sum()))
            cx, cy = int(best[0]), int(best[1])
        else:
            cx, cy = W // 2, H // 2
        box = (max(0, cx - 60), max(0, cy - 45), min(W, cx + 60), min(H, cy + 45))
    x0, y0, x1, y1 = box
    sub = wh[y0:y1, x0:x1]
    ok = sub == sub
    lo, hi = (np.nanpercentile(sub[ok], 2), np.nanpercentile(sub[ok], 98)) if ok.any() else (0, 1)
    t = np.clip((np.nan_to_num(sub, nan=lo) - lo) / max(1e-6, hi - lo), 0, 1)
    gy, gx = np.gradient(np.nan_to_num(sub, nan=lo))
    shade = np.clip(0.75 + 0.25 * (-gx - gy) / 2, 0.4, 1.0)
    rgb = np.stack([60 + 150 * t, 120 + 100 * t, 50 + 60 * t], -1) * shade[..., None]
    a = art[y0:y1, x0:x1]
    rgb[a == "c"] = rgb[a == "c"] * 0.35 + 60
    rgb[a == "o"] = (40, 90, 190)
    img = Image.fromarray(rgb.clip(0, 255).astype(np.uint8)).resize(((x1 - x0) * SCALE, (y1 - y0) * SCALE), Image.NEAREST)
    d = ImageDraw.Draw(img)
    for k, ps in marks.items():
        col = MARK.get(k, (255, 255, 255))
        for p in ps:
            x, y = p[0] - x0, p[1] - y0
            if 0 <= x < x1 - x0 and 0 <= y < y1 - y0:
                d.rectangle([x * SCALE, y * SCALE, x * SCALE + SCALE - 1, y * SCALE + SCALE - 1], outline=col, fill=col)
    bar = Image.new("RGB", (img.width, 22), (20, 20, 28))
    ImageDraw.Draw(bar).text((6, 5), "%s  tiles %d-%d, %d-%d  heights %.0f-%.0f m" % (title, x0, x1, y0, y1, lo * 2, hi * 2), fill=(255, 255, 255))
    full = Image.new("RGB", (img.width, img.height + 22))
    full.paste(bar, (0, 0))
    full.paste(img, (0, 22))
    full.save(out)
    return out


def main():
    src, outd = sys.argv[1], sys.argv[2]
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    os.makedirs(outd, exist_ok=True)
    L = json.load(open(src, encoding="utf-8"))
    S = L["scenes"]
    dump = pickle.load(open("dev/checks/out/dump_sv.pkl", "rb"))
    made = []
    for kind in ("cliff_walk", "under_water", "swim_dry", "swim_off"):
        worst = sorted((n_ for n_ in S if S[n_].get("counts", {}).get(kind)), key=lambda n_: -S[n_]["counts"][kind])[:n]
        for name in worst:
            out = os.path.join(outd, "%s_%s.png" % (kind, name.lower()))
            made.append(crop(name, S[name], dump, {kind: S[name][kind]}, "%s - %s: %d" % (name, kind, S[name]["counts"][kind]), out))
    seams = sorted(((k, v) for k, v in L["seams"].items() if "|" in k), key=lambda kv: -(kv[1].get("step", 0) + kv[1].get("gap", 0) + kv[1].get("water", 0)))[:n]
    for k, v in seams:
        a = k.split("|")[0]
        pts = v["tiles"]["step"] + v["tiles"]["gap"] + v["tiles"]["water"]
        if a in S and pts:
            made.append(crop(a, S[a], dump, {"seam": pts}, "seam %s: step %d, gap %d, water %d" % (k, v["step"], v["gap"], v["water"]),
                             os.path.join(outd, "seam_%s.png" % k.replace("|", "__").lower())))
    print("\n".join(made))


if __name__ == "__main__":
    main()
