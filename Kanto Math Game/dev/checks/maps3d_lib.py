# Shared map checks for regions cut from a 3D game into walkable maps (Checks 12-06, lifted from hisui_live3d for Galar).
# One table line a batch instead of a copied section each: _field_batch (an area's outdoor maps), _rooms (rooms off
# them), _caves (caves cut as their own maps). Run it in the suite's globals after check(), g and the geo are set:
#     _geo = json.load(open("dev/builders/town_maps/<region>_geo.json", encoding="utf-8"))
#     M3D_SCENES = "la_ground"   # (the scene folder live3d.scene_of reads: la_ground for Hisui)
#     exec(open("dev/checks/maps3d_lib.py", encoding="utf-8").read())
# The geo: {map key: {"area", "outdoor", "origin": [x, z], "w", "h", "rows": [...], "scene", "doors": [{"to", "x", "y"}],
# "places"}}, tiles "." open, '"' tall grass, "s" (sand / shallow), "o" water - as hisui_import.py writes it.
from src.dungeon import live3d as _l3

_fl = {}


def _scene(e):
    # (Checks 12-14, memory: live3d._keep holds the scenes of the last three areas you were in, by current_area_key - here
    #  that never changed, so every scene stayed: galar_live3d 9 GB. Each scene is its own "area" while it loads, so the
    #  oldest let go as in the game; one asked for again loads again)
    _was = story.current_area_key
    story.current_area_key = "_m3d:" + str(e["scene"])
    try:
        _s = _l3.scene_of(g, "%s/%s.png" % (M3D_SCENES, e["scene"]), at=(0, 0))
        if _s is not None:   # (what a check may still ask of a scene let go: its file, indoors or out, its sky)
            _M3D_SEEN[_s.path] = types.SimpleNamespace(path=_s.path, indoor=_s.indoor, sky_pic=_s.sky_pic)
        return _s
    finally:
        story.current_area_key = _was


import types
_M3D_SEEN = {}


def _joins(a, b, fl=None):
    """Tiles open on both sides of the line two maps share (of fl, or the last _field_batch's maps)."""
    fl = _fl if fl is None else fl
    ea, eb = fl[a], fl[b]
    (ax, az), (bx, bz) = ea["origin"], eb["origin"]
    n = 0
    if az + ea["h"] == bz:
        for x in range(max(ax, bx), min(ax + ea["w"], bx + eb["w"])):
            n += ea["rows"][-1][x - ax] in '.s"' and eb["rows"][0][x - bx] in '.s"'
    elif ax + ea["w"] == bx:
        for z in range(max(az, bz), min(az + ea["h"], bz + eb["h"])):
            n += ea["rows"][z - az][-1] in '.s"' and eb["rows"][z - bz][0] in '.s"'
    return n


def _field_batch(area, n_maps, min_pairs, tiles=None, ground='."', skip=(), least=1000):
    """One batch's field maps: count, no overlap (and the exact tile total when given), each drawn live with least
    (default 1,000; Galar's small 2 m maps ~150) ground tiles, and at least min_pairs shared edges with open ground on both sides. skip: maps of the area that stand
    apart (Hisui's Temple of Sinnoh). Returns the maps."""
    global _fl
    fl = {k: e for k, e in _geo.items() if e["area"] == area and e.get("outdoor") and k not in skip}
    cells, over = set(), 0
    for e in fl.values():
        x0, z0 = e["origin"]
        for z in range(z0, z0 + e["h"]):
            for x in range(x0, x0 + e["w"]):
                over += (x, z) in cells
                cells.add((x, z))
    check(len(fl) == n_maps and over == 0 and (tiles is None or len(cells) == tiles),
          f"{area}: {len(fl)} maps, none overlapping, {len(cells)} tiles" + (f" (want {tiles})" if tiles else ""))
    bad = [k for k, e in fl.items() if _scene(e) is None or sum(sum(r.count(c) for c in ground) for r in e["rows"]) < least]
    check(not bad, f"{area}: each draws live from its own scene, {least:,}+ tiles of {ground!r} ({bad or 'all'})")
    _fl = fl
    pairs = [(a, b) for a in fl for b in fl if a != b and _joins(a, b, fl) > 0]
    check(len(pairs) >= min_pairs, f"{area}: neighbours meet with open ground on {len(pairs)} shared edges (want {min_pairs}+)")
    return fl


def _rooms(pairs, least=15):
    """Rooms that open off a batch's field maps: drawn indoors, least+ open tiles, and each one's door pairs with the map outside."""
    for k, out in pairs:
        e = _geo[k]
        sc = _scene(e)
        n = sum(r.count(".") for r in e["rows"])
        to = {d.get("to") for d in e["doors"]}
        back = {d.get("to") for d in _geo[out]["doors"]}
        check(sc is not None and sc.indoor and n >= least and out in to and k in back,
              f"{k}: drawn indoors, {n} open, its door pairs with {out}'s")


def _caves(pairs):
    """Caves cut as their own maps: drawn indoors, and every way out named reached across their own floor."""
    for k, outs in pairs:
        e = _geo[k]
        sc = _scene(e)
        R, ds = e["rows"], [d for d in e["doors"] if d.get("to") in outs]
        seen, st = {(ds[0]["x"], ds[0]["y"])} if ds else set(), [(ds[0]["x"], ds[0]["y"])] if ds else []
        while st:
            x, y = st.pop()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (x + dx, y + dy)
                if 0 <= n[1] < len(R) and 0 <= n[0] < len(R[0]) and R[n[1]][n[0]] == "." and n not in seen:
                    seen.add(n)
                    st.append(n)
        ok = {d["to"] for d in ds if (d["x"], d["y"]) in seen}
        check(sc is not None and sc.indoor and ok == set(outs),
              f"{k}: drawn as a cave, its ways out {sorted(ok)} joined by its own floor ({len(seen)} tiles)")
