"""Alola's walkable maps (11-30, the pilot): Ultra Moon's own walk area, drawn by its own 3D models (live 3D only).

The layout comes from alola_geo.json, which kanto_handoff/alola_rom_tools/alola_import.py writes from Jordan's Ultra Moon
file: the walk grid (the game's floor and walls at 105 units a tile, smgrid.py), doors (its warps), people by its own
numbers, and the live 3D scene each map stands in (assets/sm_3d, smexport3d.py: "sm_ground/<scene>.png" is its key).
This file adds what the file can't say in our words: who each person is and what they say, what each door opens, and the
story's scenes. People are fan-made 2D sprites (dev/builders/alola_people.py, al_*.png). A person left out of the tables
below is not placed. Decisions: kanto_handoff/questions/ALOLA.md; plan: ROADMAP_ALOLA.md."""
import json
import os

GEO = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "alola_geo.json"), encoding="utf-8"))
LETTERS = "ABCEFGHIJKLMOPQRSTUVWYZ"          # (building letters: not D, N or X)
FACE = {0: "u", 1: "d", 2: "l", 3: "r"}
LOOK = {}   # (Ultra Moon's person model -> its sheet: filled place by place as each is identified)


def _say(text, *lines, **kw):
    out = {"text": text, "action": "EVENT", "event": {"lines": list(lines)}}
    out.update(kw)
    return out


def _geo(key):
    return dict(GEO[key], cut=(0, 0))


def _place(g, people, extra_people=()):
    rows = [list(r) for r in g["rows"]]
    w, h = g["w"], g["h"]
    spots = []
    for p in g["people"]:
        opt = people.get(p["n"])
        if opt is None or not (0 <= p["x"] < w and 0 <= p["y"] < h):
            continue
        opts = [dict(o) for o in opt] if isinstance(opt, list) else [dict(opt)]
        for o in opts:
            look = LOOK.get(p["model"])
            if look and "_look" not in o:
                o["_look"] = look if look.startswith("mon:") else "sheet:" + look
        spots.append((p["y"], p["x"], opts if isinstance(opt, list) else opts[0]))
    for x, y, opt in extra_people:
        spots.append((y, x, opt))
    for y, x, _o in spots:
        rows[y][x] = "N"
    return rows, [o for _y, _x, o in sorted(spots, key=lambda t: (t[0], t[1]))]


def _picture(g):
    """The map's live 3D scene: Ultra Moon's own models (assets/sm_3d/<scene>.npz)."""
    return {"_picture": {"f": "sm_ground/%s.png" % g["scene"], "at": list(g["scene_at"]), "px": 32},
            "_buildings_in_picture": True, "_signs_in_picture": True, "_shadows": True}


def town(key, people, doors, rooms, exits=None, extra_people=(), signs=(), **more):
    """A town: each door warp named in doors {warp id: (kind, room)} becomes a one-row building round its door;
    exits {warp id: (char, area)}: a warp that leads to another place (the edge of town)."""
    g = _geo(key)
    rows, ppl = _place(g, people, extra_people)
    out, buildings, inside = {}, {}, {}
    letters = iter(LETTERS)
    for d in g["doors"]:
        x, y = d["x"], d["y"]
        if d["id"] in (exits or {}):
            ch, area = exits[d["id"]]
            rows[y][x] = ch
            out[ch] = area
            continue
        if d["id"] not in doors:
            continue
        kind, rname = doors[d["id"]][:2]
        L = next(letters)
        rows[y][x] = "D"
        for xx in (x - 1, x + 1):
            if 0 <= xx < g["w"] and rows[y][xx] == "c":
                rows[y][xx] = L
        buildings[L] = kind
        if rname:
            inside["%d,%d" % (x, y)] = rname
    m = {"art": ["".join(r) for r in rows], "exits": out, "buildings": buildings, "roofs": _picture(g),
         "signs": list(signs), "people": ppl, "rooms": rooms, "inside": inside, "edge_to": {}}
    m.update(more)
    return m


# ------------------------------------------------------------------------------------------------------------ Iki Town
# Ultra Moon world 1 (its own ground: the plaza, the stage, Hala's house, three houses on the terrace below), crop
# 128,84 .. 208,164. Warps: 301 north (Mahalo Trail), 302 / 307 south (Route 1), 303 / 304 / 305 the houses, 306
# Hala's house. The pilot's first step: the town walks; rooms, people and the opening come next (ROADMAP pilot).
IKI_TOWN = town("IKI_TOWN", {}, {}, {}, exits={302: ("v", "ALOLA_ROUTE_1")})

MAPS = {"IKI_TOWN": IKI_TOWN}
