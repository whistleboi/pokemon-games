"""Soaring in the Sky's grounds from our own painted maps (Jordan 12-21: "remake the soaring map now, using the new regional
maps"; a time rift near Jubilife into Hisui, and the same above Black City / White Forest into Unova two years ago; in Hisui
and in the past "the area outside ... would not be soarable": back through the rift).

Three grounds, each in assets/graphics/soaring3d/<name>/ (read by src/world/soaring3d.py, src/states/overworld/soaring3d.py):
- painted: today's world, the painted world map (dev/builders/painted_world.py) painted again without its frame, words,
  clouds and sea beasts, at Z = 3 (7680 x 4320). Hoenn keeps its old world units (the Mirage places, the rift and the storm
  stay where they were): the world is scaled and placed so Hoenn's painted towns fall on the old map picture's points.
- hisui: Hisui's painted map (region_maps HISUI's file, traced from Legends: Arceus's own), Hisui about Sinnoh's size.
- unova_past: Unova's painted Town Map, with its places of two years ago, the size today's Unova is on the world.
Each: t0_<col>_<row>.jpg and t1 (its half) in 512-pixel tiles, w2.jpg / w3.jpg (its quarter and eighth), cells.png (the
place each patch belongs to: 16-bit, red + 256 green; clouded till you've been there) and world.json (with the rifts).

    python dev/builders/make_soaring_painted.py "<sources>/maps" [painted|hisui|unova_past ...]   (all three: about 4 minutes)
"""
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(GAME, "assets", "graphics", "soaring3d")
TILE = 512
Z = 3                                   # the world painted three times the world map's size
MAP_SCALE, MAP_X0, MAP_Z0 = 88.4, -13391.0, -12234.0   # Hoenn's old map picture in world units (src/world/soaring3d.py)
REACH = 13000                           # world units: farther than this from every place is no place's
RIFT_N = 1600                           # world units north of the town a rift hangs
NONE, SEA_OF = 65535, 60000
NAMES = {"painted": "the world", "hisui": "Hisui", "unova_past": "Unova two years ago"}


def data():
    with open(os.path.join(GAME, "assets", "data", "map_points.json"), encoding="utf-8") as f:
        return json.load(f)


def to_world(d, region, at):
    """A spot on a region's own Town Map on the world map (its 2560-wide frame): src/states/world_map.py's spot()."""
    for box, s, a, to in d["world"]["parts"][region]["parts"]:
        if box is None or box[0] <= at[0] < box[2] and box[1] <= at[1] < box[3]:
            return to[0] + (at[0] - a[0]) * s, to[1] + (at[1] - a[1]) * s
    return None


def own_points(entry):
    """A region's places today (not another time's), each cave floor at its cave."""
    out = dict(entry.get("points") or {})
    out.update({k: out[h] for k, h in (entry.get("same") or {}).items() if h in out})
    return out


def cells(seeds, size, cell, reach_px, water, regions):
    """Each cell's place (its seed's number) within reach of it; open sea farther off goes with its nearest place's region
    (clear once you've been anywhere there); far land is no one's (always cloud). 16-bit, as red + 256 green."""
    w, h = (size[0] + cell - 1) // cell, (size[1] + cell - 1) // cell
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    xx, yy = xx * cell + cell / 2, yy * cell + cell / 2
    best = np.full((h, w), 1e12, np.float32)
    idx = np.full((h, w), NONE, np.int32)
    for i, (_k, _r, sx, sy) in enumerate(seeds):
        dd = (xx - sx) ** 2 + (yy - sy) ** 2
        m = dd < best
        best[m] = dd[m]
        idx[m] = i
    far = best > reach_px ** 2
    region_of = np.array([regions.index(r) for _k, r, _x, _y in seeds], np.int32)
    wet = np.zeros((h, w), bool)
    wet[:min(h, water.shape[0]), :min(w, water.shape[1])] = water[:h, :w]
    idx[far & wet] = SEA_OF + region_of[idx[far & wet]]
    idx[far & ~wet] = NONE
    rgb = np.zeros((h, w, 3), np.uint8)
    rgb[..., 0], rgb[..., 1] = idx & 255, idx >> 8
    return Image.fromarray(rgb)


def save(name, img, seeds, unit, origin, per, cell, reach_px, water, regions, rifts, edge, peaks=()):
    out = os.path.join(OUT, name)
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        if f.startswith(("t0_", "t1_", "w2", "w3")):
            os.remove(os.path.join(out, f))
    W, H = img.size
    half = img.resize((W // 2, H // 2), Image.LANCZOS)
    for lvl, pic in (("t0", img), ("t1", half)):
        for ty in range(0, pic.height, TILE):
            for tx in range(0, pic.width, TILE):
                pic.crop((tx, ty, min(pic.width, tx + TILE), min(pic.height, ty + TILE))).save(
                    os.path.join(out, f"{lvl}_{tx // TILE}_{ty // TILE}.jpg"), quality=88)
    half.resize((W // 4, H // 4), Image.LANCZOS).save(os.path.join(out, "w2.jpg"), quality=90)
    img.resize((W // 8, H // 8), Image.LANCZOS).save(os.path.join(out, "w3.jpg"), quality=92)
    size = (round(W / per), round(H / per))
    cells(seeds, size, cell, reach_px, water, regions).save(os.path.join(out, "cells.png"))
    meta = {"layout": name, "name": NAMES[name], "source": "dev/builders/make_soaring_painted.py", "map_px": list(size),
            "ground_px": [W, H], "tile": TILE, "per_map_px": per, "unit_per_map_px": unit, "origin": list(origin),
            "cell": cell, "reach": reach_px, "regions": regions, "sea_of": SEA_OF, "none": NONE, "ids16": True, "ext": "jpg",
            "edge": edge, "rifts": rifts, "seeds": seeds, "peaks": list(peaks)}
    with open(os.path.join(out, "world.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(meta, f, indent=1)
    print("wrote", name, (W, H), "places", len(seeds), "rifts", [r["key"] for r in rifts], "peaks", len(peaks))


def present_unit(d):
    """(units per world-map pixel, origin): Hoenn's painted towns on the old map picture's points (scale and shift fitted)."""
    h = d["region_maps"]["HOENN"]
    old, new = h["pixel_points"], h["points"]
    keys = [k for k in old if k in new]
    a = np.array([old[k] for k in keys], float)
    b = np.array([to_world(d, "HOENN", new[k]) for k in keys], float)
    am, bm = a.mean(0), b.mean(0)
    s = ((a - am) * (b - bm)).sum() / ((a - am) ** 2).sum()   # (world-map pixels a map-picture pixel)
    u = MAP_SCALE / s
    # world = origin + u * b  must be  MAP_X0 + MAP_SCALE * a  on average
    origin = (MAP_X0 + MAP_SCALE * am[0] - u * bm[0], MAP_Z0 + MAP_SCALE * am[1] - u * bm[1])
    return u, origin


def rift(key, to, at, look, unit):
    return {"key": key, "to": to, "at": [round(at[0], 1), round(at[1] - RIFT_N / unit, 1)], "alt": 2600, "look": look}


def painted(maps):
    sys.path.insert(0, HERE)
    import painted_world as PW
    PW.Z = Z
    img, c = PW.paint(maps, ground=True)
    d = data()
    u, origin = present_unit(d)
    import glob
    towns = set()   # (today's world clears by its towns, as the old one did: a region's sea once you've been anywhere there)
    for fn in glob.glob(os.path.join(GAME, "assets", "data", "*area_data.json")):
        with open(fn, encoding="utf-8") as fh:
            prog = (json.load(fh) or {}).get("STORY_PROGRESSION") or {}
        towns |= {k for k, a in prog.items() if isinstance(a, dict) and (a.get("area_type") == "town" or a.get("fly_island") or a.get("fly_point"))}
    seeds, regions = [], []
    for region in d["world"]["parts"]:
        if region == "HISUI":
            continue
        for k, at in own_points(d["region_maps"].get(region) or {}).items():
            p = to_world(d, region, at) if k in towns else None
            if p:
                seeds.append([k, region, round(p[0], 1), round(p[1], 1)])
                regions += [] if region in regions else [region]
    at = {k: (x, y) for k, _r, x, y in seeds}
    rifts = [rift("painted>hisui", "hisui", at["JUBILIFE_CITY"], "hisui_rift", u),
             rift("painted>unova_past", "unova_past", at["BLACK_CITY"], "past_rift", u)]
    cell = 2
    water = (c == PW.SEA)[Z * cell // 2::Z * cell, Z * cell // 2::Z * cell]
    # the mountains, standing in 3D (Jordan 12-21: "standing mountains that appear 3D"): x, z, base radius, height (world units), look
    k = u / Z
    peaks = [[round(origin[0] + x * k), round(origin[1] + y * k), round(s * k * 1.05), round(s * k * 1.15), look] for x, y, s, look in PW.STOOD]
    save("painted", img, seeds, u, origin, Z, cell, REACH / u, water, regions, rifts, 9000, peaks)
    return u


def small(name, pic, points, region, unit, home, look, art=None):
    """art: (region's painter module, its tracing picture): painted again here with its mountains left off, to stand in 3D."""
    peaks = []
    if art:
        sys.path.insert(0, HERE)
        import painted_map as pm
        pm.use(art[0])
        pm.STAND = []
        img = pm.paint(Image.open(art[1]), names=False).convert("RGB")
        k = unit
        ox, oz = -img.width * unit / 2, -img.height * unit / 2
        peaks = [[round(ox + x * k), round(oz + y * k), round(min(2600, s * k * .95)), round(min(3400, s * k * 1.05)), lk] for x, y, s, lk in pm.STAND]
        pm.STAND = None
        assert img.size == Image.open(pic).size, (img.size, pic)
    else:
        img = Image.open(pic).convert("RGB")
    seeds = [[k, region, float(x), float(y)] for k, (x, y) in points.items()]
    a = np.asarray(img).astype(int)
    cell = 4
    s = a[cell // 2::cell, cell // 2::cell]
    water = s[..., 2] > s[..., 0] + 12
    at = dict((k, (x, y)) for k, _r, x, y in seeds)
    W, H = img.size
    save(name, img, seeds, unit, (-W * unit / 2, -H * unit / 2), 1, cell, REACH / unit, water, [region],
         [rift(f"{name}>painted", "painted", at[home], look, unit)], 1200, peaks)


def main():
    maps = sys.argv[1]
    which = sys.argv[2:] or ["painted", "hisui", "unova_past"]
    d = data()
    u = present_unit(d)[0]
    if "painted" in which:
        painted(maps)
    if "hisui" in which:   # (Hisui as big as Sinnoh is on the world)
        hb = d["world"]["boxes"]["SINNOH"][0]
        pts = d["region_maps"]["HISUI"]["points"]
        xs = [p[0] for p in pts.values()]
        small("hisui", os.path.join(GAME, "assets", d["region_maps"]["HISUI"]["file"]), pts, "HISUI",   # (its painted map: hisui_painted.jpg, 12-21)
              (hb[2] - hb[0]) * u / ((max(xs) - min(xs)) * 1.15), "HISUI_JUBILIFE", "hisui_rift", ("hisui", os.path.join(maps, "hisui_1024.png")))
    if "unova_past" in which:   # (the same size as today's Unova on the world)
        s = d["world"]["parts"]["UNOVA"]["parts"][0][1]
        small("unova_past", os.path.join(GAME, "assets", "graphics", "region_maps", "unova_painted.jpg"),
              d["region_maps"]["UNOVA"]["eras"]["past"], "UNOVA", s * u, "PAST_BLACK_CITY", "past_rift", ("unova", os.path.join(maps, "unova_1024.png")))


if __name__ == "__main__":
    main()
