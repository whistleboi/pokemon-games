"""Paldea's walkable maps (12-06, the pilot): Pokemon Scarlet's own ground and models at 2 m a tile (rooms 1 m), live 3D.

The layout comes from paldea_geo.json, which kanto_handoff/paldea_rom_tools/paldea_import.py writes from Jordan's own
Scarlet file (the walk grid from the game's own ground and collision, cut by the file's own area outlines; doors paired
both ways; people with their spot at every story event; story spots, item balls, music) and each map's live 3D scene
(assets/sv_3d, "sv_ground/<scene>.png"). Jordan OK'd the cuts 12-06 (ROADMAP_PALDEA, Pilot plan): Cabo Poco, Poco Path,
Inlet Grotto, Los Platos and Area One Road (only the walk from the grotto to Los Platos; the rest of South Province
Area One comes in batch 1), with your house, Nemona's house and the lighthouse as 1 m rooms.

Scarlet's maps don't meet on straight lines like Galar's: each is a box round its outline, the boxes overlap, and each
tile is open in one map only. _seams joins two maps wherever an open tile of one touches an open tile of the other in
the world (rows run south from each map's origin, 2 m a tile).

Map keys: Paldea's menu-era area keys (CABO_POCO, PALDEA_ROUTE_1 = Poco Path, INLET_GROTTO, LOS_PLATOS), so the walked
maps take their place; PALDEA_AREA_ONE_ROAD is new (paldea_area_data.json).
"""
import json
import os

GEO = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "paldea_geo.json"), encoding="utf-8"))
LETTERS = "ABCEFGHIJKLMOPQRSTUVWYZ"          # (building letters: not D, N or X)
OPEN = '.",s'
KEYS = {"POCO_PATH": "PALDEA_ROUTE_1", "AREA_ONE_ROAD": "PALDEA_AREA_ONE_ROAD"}   # (geo key -> map key)
OUTSIDE = ("CABO_POCO", "POCO_PATH", "INLET_GROTTO", "LOS_PLATOS", "AREA_ONE_ROAD")
EXIT_CHARS = "^v<>"   # (one per neighbouring map, in the order _seams meets them)


def _picture(g):
    return {"_picture": {"f": "sv_ground/%s.png" % g["scene"], "at": list(g["scene_at"]), "px": 32},
            "_buildings_in_picture": True, "_signs_in_picture": True, "_shadows": True}


def _base(key, room=False):
    g = GEO[key]
    m = {"art": [list(r) for r in g["rows"]], "exits": {}, "buildings": {}, "roofs": _picture(g), "signs": [],
         "people": [], "edge_to": {}}
    if room:
        m["theme"] = "room"
    return m


def _door(m, x, y, kind, room, letters):
    """A one-row building round a door tile: its inside is room."""
    m["art"][y][x] = "D"
    L = next(letters)
    for xx in (x - 1, x + 1):
        if 0 <= xx < len(m["art"][0]) and m["art"][y][xx] == "c":
            m["art"][y][xx] = L
    m["buildings"][L] = kind
    m.setdefault("inside", {})["%d,%d" % (x, y)] = room


def _room(key):
    """A room: its door back outside ("v" -> OUT at the outdoor door)."""
    m = _base(key, room=True)
    for d in GEO[key]["doors"]:
        if d.get("to") in OUTSIDE:
            m["art"][d["y"]][d["x"]] = "v"
            out = next(o for o in GEO[d["to"]]["doors"] if o.get("to") == key)
            m["exits"]["v"] = "OUT:%d,%d" % (o_x(out), o_y(out))
    return m


def o_x(d):
    return d["x"]


def o_y(d):
    return d["y"]


def _door_of(key, to):
    return next((d["x"], d["y"]) for d in GEO[key]["doors"] if d.get("to") == to)


def _cell(key, x, y):
    """A map tile's world cell (2 m): x east, y south from the map's origin."""
    ox, oz = GEO[key]["origin"]
    return round(ox / 2) + x, round(oz / 2) - y


def _seams(maps):
    """Join every pair of outdoor maps wherever an open tile of one touches an open tile of the other in the world."""
    where = {}
    for key in maps:
        for y, r in enumerate(GEO[key]["rows"]):
            for x, c in enumerate(r):
                if c in OPEN:
                    where[_cell(key, x, y)] = (key, x, y)
    chars = {key: iter(EXIT_CHARS) for key in maps}
    char_to = {key: {} for key in maps}
    count = {}
    for key, m in maps.items():
        for y, r in enumerate(GEO[key]["rows"]):
            for x, c in enumerate(r):
                if c not in OPEN or m["art"][y][x] not in OPEN:
                    continue
                cx, cz = _cell(key, x, y)
                for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    hit = where.get((cx + dx, cz + dz))
                    if not hit or hit[0] == key:
                        continue
                    other, x2, y2 = hit
                    if other not in char_to[key]:
                        ch = next(chars[key])
                        char_to[key][other] = ch
                        m["exits"][ch] = KEYS.get(other, other)
                    m["art"][y][x] = char_to[key][other]
                    m["edge_to"]["%d,%d" % (x, y)] = [x2, y2]
                    count[(key, other)] = count.get((key, other), 0) + 1
                    break
    return count


# ============================================================================================================ Cabo Poco
CP = _base("CABO_POCO")
_letters = iter(LETTERS)
HOME_DOOR, NEMONA_DOOR = _door_of("CABO_POCO", "CABO_POCO_HOUSE"), _door_of("CABO_POCO", "NEMONA_HOUSE")
_door(CP, *HOME_DOOR, "home", "home", _letters)
_door(CP, *NEMONA_DOOR, "house", "nemona_house", _letters)
CP["rooms"] = {"home": _room("CABO_POCO_HOUSE"), "nemona_house": _room("NEMONA_HOUSE")}

# =========================================================================================================== Poco Path
PP = _base("POCO_PATH")
LIGHTHOUSE_DOOR = _door_of("POCO_PATH", "POCO_PATH_LIGHTHOUSE")
_door(PP, *LIGHTHOUSE_DOOR, "house", "lighthouse", iter(LETTERS))
PP["rooms"] = {"lighthouse": _room("POCO_PATH_LIGHTHOUSE")}
PP["labels"] = {"house": "LIGHTHOUSE"}

# ==================================================================================== Inlet Grotto, Area One, Los Platos
IG = _base("INLET_GROTTO")
AR = _base("AREA_ONE_ROAD")
LP = _base("LOS_PLATOS")

SEAMS = _seams({"CABO_POCO": CP, "POCO_PATH": PP, "INLET_GROTTO": IG, "AREA_ONE_ROAD": AR, "LOS_PLATOS": LP})

MAPS = {"CABO_POCO": CP, "PALDEA_ROUTE_1": PP, "INLET_GROTTO": IG, "PALDEA_AREA_ONE_ROAD": AR, "LOS_PLATOS": LP}
for _m in MAPS.values():
    _m["rock_climb"] = True   # (the "/" steep slopes: Koraidon / Miraidon climbs them after the False Dragon Titan, hms.RIDE_FLAGS)
    _m["art"] = ["".join(r) for r in _m["art"]]
    for _rm in (_m.get("rooms") or {}).values():
        _rm["art"] = ["".join(r) for r in _rm["art"]]

if __name__ == "__main__":
    for (a, b), n in sorted(SEAMS.items()):
        print("%s -> %s: %d tiles" % (a, b, n))
