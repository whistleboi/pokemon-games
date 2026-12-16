"""The mainland's water Pokemon (region-paldea 12-15, Scarlet's real sea level): what you meet swimming off each coast and on
the rivers and lakes between. The seas (paldea_area_data.json's PALDEA_*_SEA tables), Kitakami (kitakami_surf.py) and the
Terarium have their own.

A map's table is Scarlet's own wild rows (wild_paldea.json, svcontent.wild) for the water biomes - 8 lakeside, 9 riverside, 10
open sea - the swimmers only (the birds, bugs and beasts by the water stay on land), the rows of its area number, or of any
area, whose levels reach the map's; weight = the row's biome weight, fresh water and sea by how much of each the map has.
South Province (Area Six) and Casseroya Lake keep the tables they had, with the file's other swimmers added.
The shared table has both versions' (Skrelp and Clauncher); each version swaps in its own ("version_pools", as the seas do, by
paldea_version_split.py's rule): _SURF_SCARLET_ without Violet's, _SURF_VIOLET_ without Scarlet's.
    python dev/builders/paldea_surf.py <wild_paldea.json>     (kanto_handoff/paldea_rom_tools/cache)
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, "..", "..", "assets", "data", "paldea_area_data.json")
GEO = os.path.join(HERE, "town_maps", "paldea_geo.json")
sys.path.insert(0, HERE)
from paldea_version_split import split  # noqa: E402
SWIM = {54, 55, 79, 80, 90, 91, 129, 130, 134, 147, 148, 183, 184, 211, 283, 298, 339, 340, 370, 418, 419, 456, 457, 550, 594, 602,
        603, 690, 691, 692, 693, 747, 748, 779, 833, 834, 846, 847, 938, 939, 963, 976, 977, 978}
# map -> (its place, Scarlet's area number, the level met there: the place's; a town's is its area's)
MAPS = {"CABO_POCO": ("CABO_POCO", 1, 5), "POCO_PATH": ("PALDEA_ROUTE_1", 1, 5), "AREA_ONE_NORTH": ("PALDEA_AREA_ONE_NORTH", 1, 5),
        "AREA_ONE_ROAD": ("PALDEA_AREA_ONE_ROAD", 1, 5), "INLET_GROTTO": ("INLET_GROTTO", 1, 5), "LOS_PLATOS": ("LOS_PLATOS", 1, 5),
        "AREA_ONE_EAST": ("PALDEA_AREA_ONE_EAST", 1, 7), "AREA_TWO": ("PALDEA_AREA_TWO", 4, 10), "AREA_THREE": ("PALDEA_AREA_THREE", 8, 12),
        "ARTAZON": ("PALDEA_ARTAZON", 8, 12), "AREA_FOUR": ("PALDEA_AREA_FOUR", 5, 16), "AREA_FIVE": ("PALDEA_AREA_FIVE", 7, 18),
        "WEST_ONE_NORTH": ("PALDEA_WEST_ONE_NORTH", 9, 16), "WEST_ONE_SOUTH": ("PALDEA_WEST_ONE_SOUTH", 9, 16),
        "EAST_ONE": ("PALDEA_EAST_ONE", 15, 20), "EAST_TWO": ("PALDEA_EAST_TWO", 16, 23), "LEVINCIA": ("PALDEA_LEVINCIA", 16, 23),
        "EAST_THREE": ("PALDEA_EAST_THREE", 14, 26), "TAGTREE": ("PALDEA_TAGTREE", 13, 28), "ASADO_DESERT": ("PALDEA_ASADO_DESERT", 10, 21),
        "WEST_TWO": ("PALDEA_WEST_TWO", 11, 24), "PORTO_MARINADA": ("PALDEA_PORTO_MARINADA", 11, 24), "WEST_THREE": ("PALDEA_WEST_THREE", 12, 27),
        "GLASEADO": ("PALDEA_GLASEADO", 17, 37), "GLASEADO_NORTH": ("PALDEA_GLASEADO_NORTH", 19, 42), "NORTH_THREE": ("PALDEA_NORTH_THREE", 20, 46),
        "NORTH_TWO": ("PALDEA_NORTH_TWO", 22, 52), "NORTH_ONE": ("PALDEA_NORTH_ONE", 21, 50), "SOCARRAT_TRAIL": ("PALDEA_SOCARRAT_TRAIL", 18, 56),
        "SOUTH_SIX": ("PALDEA_SOUTH_SIX", 6, 40), "CASSEROYA": ("PALDEA_CASSEROYA", 18, 55)}
KEEP = {"SOUTH_SIX", "CASSEROYA"}
SEA_UP = 13.5   # (the sea's face, 27 m, in the scenes' 2 m units)


def sea_share(g):
    """How much of a map's water is the sea (its walked heights at the sea's own face)."""
    import numpy as np
    h = np.load(os.path.join(HERE, "..", "..", "assets", "3d", "paldea", g["scene"] + ".npz"))["pre_wh"]
    wet = np.array([list(r) for r in g["rows"]]) == "o"
    if not wet.any():
        return None
    return float((abs(h[:wet.shape[0], :wet.shape[1]][wet] - SEA_UP) < .05).mean())


def table(rows, area, level, sea):
    out = {}
    for r in rows:
        if r["nat"] not in SWIM or r["areas"] and area not in r["areas"] or not r["min"] - 4 <= level <= r["max"] + 4:
            continue
        b = dict(map(tuple, r["biomes"]))
        w = (1 - sea) * max(b.get(8, 0), b.get(9, 0)) + sea * b.get(10, 0)
        if w > 0:
            k = str(r["nat"])
            out[k] = max(out.get(k, 0), max(1, round(w)))
    return dict(sorted(out.items(), key=lambda q: (-q[1], int(q[0]))))


def main():
    rows = json.load(open(sys.argv[1], encoding="utf-8"))
    geo = json.load(open(GEO, encoding="utf-8"))
    raw = open(PATH, "rb").read().decode("utf-8")
    crlf = "\r\n" in raw
    s = raw.replace("\r\n", "\n")
    had = json.loads(s)
    for name, (place, area, level) in MAPS.items():
        sea = sea_share(geo[name])
        if sea is None:
            continue
        t = table(rows, area, level, sea)
        key = "%s_SURF_PERCENTAGES" % place
        if name in KEEP:
            t = dict(had[key], **{k: v for k, v in t.items() if k not in had[key]})
        assert len(t) >= 3, (name, t)
        line = '  "%s": %s,' % (key, json.dumps(t))
        s, n = re.subn(r'\n  "%s": \{[^\n]*\},' % key, lambda _m: "\n" + line, s)
        if not n:
            anchor = '\n  "PALDEA_CASSEROYA_SURF_PERCENTAGES":'
            assert s.count(anchor) == 1, "the Casseroya Surf table moved"
            s = s.replace(anchor, "\n" + line + anchor)
        sides = {v: (key.replace("_PERCENTAGES", "_%s_PERCENTAGES" % v), p) for v, p in split(key, t).items()}
        s = re.sub(r'\n  "%s_SURF_(?:SCARLET|VIOLET)_PERCENTAGES": \{[^\n]*\},' % place, "", s)
        s = s.replace("\n" + line, "\n" + line + "".join('\n  "%s": %s,' % (k, json.dumps(p)) for k, p in sides.values()), 1)
        m = re.search(r'\n    "%s": \{[^\n]*' % place, s)
        assert m, place
        if m.group(0).endswith("{"):   # (an entry written over many lines: Cabo Poco, Inlet Grotto)
            assert not sides, (place, "a version's own in a many-line entry")
            s = re.sub(r'(\n    "%s": \{)(?:\n      "surf_pool_percentages": "[A-Z_0-9]*",)?' % place,
                       lambda q: q.group(1) + '\n      "surf_pool_percentages": "%s",' % key, s, count=1)
            continue
        e = re.sub(r'"surf_pool_percentages": "[A-Z_0-9]*", ', "", m.group(0))
        e = e.replace('": {', '": {"surf_pool_percentages": "%s", ' % key, 1)
        vp = {v: {k: n for k, n in q.items() if k != key} for v, q in (had["STORY_PROGRESSION"][place].get("version_pools") or {}).items()}
        for v, (k, _p) in sides.items():
            vp.setdefault(v, {})[key] = k
        e = re.sub(r'"version_pools": \{(?:[^{}]|\{[^{}]*\})*\}, ', "", e)
        if any(vp.values()):
            e = e.replace(', ', ', "version_pools": %s, ' % json.dumps(vp), 1)
        s = s[:m.start()] + e + s[m.end():]
        print("%-16s sea %3d%%  %s" % (name, sea * 100, t))
    json.loads(s)
    open(PATH, "wb").write((s.replace("\n", "\r\n") if crlf else s).encode("utf-8"))


if __name__ == "__main__":
    main()
