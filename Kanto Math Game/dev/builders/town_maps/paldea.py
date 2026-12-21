"""Paldea's walkable maps (12-06, the pilot): Pokemon Scarlet's own ground and models at 2 m a tile (rooms 1 m), live 3D.

The layout comes from paldea_geo.json, which kanto_handoff/paldea_rom_tools/paldea_import.py writes from Jordan's own
Scarlet file (the walk grid from the game's own ground and collision, cut by the file's own area outlines; doors paired
both ways; people with their spot at every story event; story spots, item balls, music) and each map's live 3D scene
(assets/3d/paldea, "sv_ground/<scene>.png"). Jordan OK'd the cuts 12-06 (ROADMAP_PALDEA, Pilot plan): Cabo Poco, Poco Path,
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
_BEDS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "paldea_sea_beds.json")
if os.path.exists(_BEDS):   # (12-17 Paldea lockdown: ground the export walks under Scarlet's own sea, its water over your head -
    for _k, _ts in json.load(open(_BEDS, encoding="utf-8")).items():   #  the Terarium's biomes most: water you swim,
        if _k in GEO:                                                    #  dev/tools/paldea_water_fix.py)
            _rows = [list(r) for r in GEO[_k]["rows"]]
            for _x, _y in _ts:
                if _rows[_y][_x] == ".":
                    _rows[_y][_x] = "o"
            GEO[_k]["rows"] = ["".join(r) for r in _rows]
LETTERS = "ABCEFGHIJKLMOPQRSTUVWYZ"          # (building letters: not D, N or X)
OPEN = '.",s'
KEYS = {"POCO_PATH": "PALDEA_ROUTE_1", "AREA_ONE_ROAD": "PALDEA_AREA_ONE_ROAD",
        "AREA_ONE_NORTH": "PALDEA_AREA_ONE_NORTH", "MESAGOZA_PLAZA": "PALDEA_MESAGOZA",
        "MESAGOZA_WEST": "PALDEA_MESAGOZA_WEST", "MESAGOZA_EAST": "PALDEA_MESAGOZA_EAST",
        "ACADEMY": "PALDEA_ACADEMY", "AREA_TWO": "PALDEA_AREA_TWO", "AREA_THREE": "PALDEA_AREA_THREE",
        "AREA_ONE_EAST": "PALDEA_AREA_ONE_EAST", "ARTAZON": "PALDEA_ARTAZON", "SEGIN_BASE": "PALDEA_SEGIN_BASE",
        "AREA_FOUR": "PALDEA_AREA_FOUR", "AREA_FIVE": "PALDEA_AREA_FIVE", "WEST_ONE_NORTH": "PALDEA_WEST_ONE_NORTH",
        "WEST_ONE_SOUTH": "PALDEA_WEST_ONE_SOUTH", "LEVINCIA": "PALDEA_LEVINCIA", "ZAPAPICO": "PALDEA_ZAPAPICO",
        "SCHEDAR_BASE": "PALDEA_SCHEDAR_BASE", "EAST_ONE": "PALDEA_EAST_ONE", "EAST_TWO": "PALDEA_EAST_TWO",
        "EAST_THREE": "PALDEA_EAST_THREE", "CASCARRAFA": "PALDEA_CASCARRAFA", "PORTO_MARINADA": "PALDEA_PORTO_MARINADA",
        "NAVI_BASE": "PALDEA_NAVI_BASE", "ASADO_DESERT": "PALDEA_ASADO_DESERT", "WEST_TWO": "PALDEA_WEST_TWO",
        "TAGTREE": "PALDEA_TAGTREE",
        "MEDALI": "PALDEA_MEDALI", "MONTENEVERA": "PALDEA_MONTENEVERA", "DALIZAPA": "PALDEA_DALIZAPA", "WEST_THREE": "PALDEA_WEST_THREE", "GLASEADO": "PALDEA_GLASEADO"}   # (geo key -> map key; Mesagoza and the Academy new keys too, 12-07: the menu-era
#  MESAGOZA / NARANJA_ACADEMY hold the menu story and the League - region-paldea's to fold in)
OUTSIDE = ("CABO_POCO", "POCO_PATH", "INLET_GROTTO", "LOS_PLATOS", "AREA_ONE_ROAD", "AREA_ONE_NORTH",
           "ACADEMY", "MESAGOZA_PLAZA", "MESAGOZA_WEST", "MESAGOZA_EAST", "AREA_TWO", "AREA_THREE", "AREA_ONE_EAST",
           "ARTAZON", "SEGIN_BASE", "AREA_FOUR", "AREA_FIVE", "WEST_ONE_NORTH", "WEST_ONE_SOUTH",
           "LEVINCIA", "ZAPAPICO", "SCHEDAR_BASE", "EAST_ONE", "EAST_TWO", "EAST_THREE",
           "CASCARRAFA", "PORTO_MARINADA", "NAVI_BASE", "ASADO_DESERT", "WEST_TWO", "TAGTREE",
           "MEDALI", "MONTENEVERA", "DALIZAPA", "WEST_THREE", "GLASEADO")
# Batch 7 (paldea-2 12-08): its maps' keys and the outdoor list
B7_KEYS = {"ALFORNADA": "PALDEA_ALFORNADA", "RUCHBAH_BASE": "PALDEA_RUCHBAH_BASE", "CAPH_BASE": "PALDEA_CAPH_BASE", "ALFORNADA_CAVERN": "PALDEA_ALFORNADA_CAVERN", "SOUTH_SIX": "PALDEA_SOUTH_SIX", "NORTH_THREE": "PALDEA_NORTH_THREE", "NORTH_TWO": "PALDEA_NORTH_TWO", "GLASEADO_NORTH": "PALDEA_GLASEADO_NORTH"}
KEYS.update(B7_KEYS)
OUTSIDE += tuple(B7_KEYS)
# Batch 8 (paldea-2 12-08): its maps' keys and the outdoor list
B8_KEYS = {"SOCARRAT_TRAIL": "PALDEA_SOCARRAT_TRAIL", "CASSEROYA": "PALDEA_CASSEROYA", "NORTH_ONE": "PALDEA_NORTH_ONE"}
KEYS.update(B8_KEYS)
OUTSIDE += tuple(B8_KEYS)
# Batch 9 (paldea-2 12-08): the League's hill (its roof a map of its own, met by the Elite Test hall's stairs only)
B9_KEYS = {"LEAGUE": "PALDEA_LEAGUE"}
KEYS.update(B9_KEYS)
OUTSIDE += tuple(B9_KEYS)
# Batch 11 (paldea-2 12-09, Jordan's "coastal ring"): the seas - every unowned water tile within 300 m of the coast and the
# islands, in twelve 30-degree pieces (paldea_rom_tools/paldea_import.py RING); joined to each other and to the coast's
# maps by sea (_sea_joins: surf ways out) and on land where a beach runs on (_seams)
SEA_KEYS = ("EAST_SEA_1", "EAST_SEA_2", "NORTH_SEA_1", "NORTH_SEA_2", "NORTH_SEA_3", "NORTH_SEA_4", "WEST_SEA_1",
            "WEST_SEA_2", "SOUTH_SEA_1", "SOUTH_SEA_2", "SOUTH_SEA_3", "SOUTH_SEA_4")
B11_KEYS = {k: "PALDEA_" + k for k in SEA_KEYS}
KEYS.update(B11_KEYS)
OUTSIDE += tuple(B11_KEYS)
EXIT_CHARS = "^v<>ghijklqtyz"   # (one per neighbouring map, in the order _seams meets them; the lowercase ones walk_town.MORE_EXIT_CHARS, Batch 2)


def _picture(g):
    return {"_picture": {"f": "sv_ground/%s.png" % g["scene"], "at": list(g["scene_at"]), "px": 32},
            "_buildings_in_picture": True, "_signs_in_picture": True, "_shadows": True}


def _base(key, room=False):
    g = GEO[key]
    m = {"art": [list(r) for r in g["rows"]], "exits": {}, "buildings": {}, "roofs": _picture(g), "signs": [],
         "people": [], "edge_to": {}}
    if room:
        m["theme"] = "room"
    if g.get("climbs"):   # (a ladder inside a building, climbed in sight: src/world/ladder_climb.py, 12-06)
        m["climbs"] = g["climbs"]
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
            if d.get("arrive") and d["to"] in KEYS:   # (a route's room: you come out where the geo says, e.g. the
                ax, ay = d["arrive"]                  #  lighthouse at (176,9), clear of the beech; "land" adds a row)
                m["land"] = {"%d,%d" % (o_x(out), o_y(out)): [ax, ay - 1]}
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


CAVE_MAPS = ("DALIZAPA",)
CAVE_MAPS += ("ALFORNADA_CAVERN",)   # (Batch 7: Alfornada Cavern, under the plateau)   # (Batch 6: a tunnel under another map's ground - its seams only where the two grounds meet)


def _walk_h(key):
    """A map's walked height per tile (its scene's prebake, 2 m units)."""
    import numpy as _np
    return _np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "assets", "3d", "paldea",
                                 GEO[key]["scene"] + ".npz"))["pre_wh"]


def _in_tunnel(key, x, y):
    t = GEO[key].get("tunnel")
    return bool(t) and t[y][x] == "1"


def _seams(maps):
    """Join every pair of outdoor maps wherever an open tile of one touches an open tile of the other in the world.
    Batch 6: a cave map (CAVE_MAPS) shares its tunnel's cells with the map over it - there both are kept in `where`,
    and a seam with a cave map is made only where the two tiles' walked heights are within 1.5 units (3 m)."""
    hts = {key: _walk_h(key) for key in maps if key in CAVE_MAPS or any(c in maps for c in CAVE_MAPS)}
    under = {}   # (cell -> [(key, x, y)] of every map there, for the cave maps' shared cells)
    where = {}
    for key in maps:
        for y, r in enumerate(GEO[key]["rows"]):
            for x, c in enumerate(r):
                if c in OPEN:
                    where[_cell(key, x, y)] = (key, x, y)
                    under.setdefault(_cell(key, x, y), []).append((key, x, y))

    def _hit(key, x, y, cell):
        """The other map's tile at cell that this tile may step to, or None."""
        for o in under.get(cell, ()) if (key in CAVE_MAPS or any(k in CAVE_MAPS for k, _x, _y in under.get(cell, ()))) else [where.get(cell)]:
            if not o or o[0] == key:
                continue
            if (key in CAVE_MAPS or o[0] in CAVE_MAPS) and abs(float(hts[key][y, x]) - float(hts[o[0]][o[2], o[1]])) > 1.5:
                continue
            if key in CAVE_MAPS and o[0] not in CAVE_MAPS and _in_tunnel(key, x, y):   # (only from its mouths)
                continue
            if o[0] in CAVE_MAPS and key not in CAVE_MAPS and _in_tunnel(o[0], o[1], o[2]):
                continue
            return o
        return None
    meets = {key: {} for key in maps}   # (Batch 2: each map's four biggest seams take ^ v < > - walked over like ground -
    for key in maps:                    #  and smaller ones the lowercase letters, in the order the scan meets them)
        for y, r in enumerate(GEO[key]["rows"]):
            for x, c in enumerate(r):
                if c in OPEN:
                    cx, cz = _cell(key, x, y)
                    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        hit = _hit(key, x, y, (cx + dx, cz + dz))
                        if hit and hit[0] != key:
                            meets[key][hit[0]] = meets[key].get(hit[0], 0) + 1
                            break
    big = {key: set(sorted(v, key=lambda o: -v[o])[:4]) for key, v in meets.items()}
    chars = {key: (iter(EXIT_CHARS[:4]), iter(EXIT_CHARS[4:])) for key in maps}
    char_to = {key: {} for key in maps}
    count = {}
    for key, m in maps.items():
        for y, r in enumerate(GEO[key]["rows"]):
            for x, c in enumerate(r):
                if c not in OPEN or m["art"][y][x] not in OPEN:
                    continue
                cx, cz = _cell(key, x, y)
                for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    hit = _hit(key, x, y, (cx + dx, cz + dz))
                    if not hit or hit[0] == key:
                        continue
                    other, x2, y2 = hit
                    if other not in char_to[key]:
                        ch = next(chars[key][0 if other in big[key] else 1])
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

# The rooms' cameras, from Scarlet's own tables (world/data/field/playables/field_interior_camera, read by
# kanto_handoff/paldea_rom_tools/svbfbs.py cameras; Jordan 12-06 "match the indoor cameras to Scarlet's"): a fixed turn,
# Pitch.Origin (down), Distance (m = tiles in a 1 m room), Offset.Y (the gaze above your feet). live3d.play_cam(room=).
SV_ROOM_CAMS = {
    "cam_t01_i01_01": {"yaw": 25.0, "pitch": 20.0, "dist": 3.9, "lift": 1.1},   # (your house: its own)
    "sample": {"yaw": 7.0, "pitch": 17.0, "dist": 4.8, "lift": 1.3},            # (a shared one: which rooms use it?)
}
# Which camera a room uses isn't in its own scenes (12-06). Your house's is its own; Nemona's house (no 3D yet) and the
# lighthouse keep the shared indoor camera until it's known - "sample" tried there: the low camera met the narrow walls
# and tipped straight down, worse than the shared one; interior_02 (paldea-2's pick of a default, 12 m back) stood outside
# the lighthouse looking at its outer walls. The table is likely in the game's code (paldea-2: no data file names them).
ROOM_CAM = {"home": "cam_t01_i01_01"}
for _m in (CP, PP):
    for _k, _r in _m["rooms"].items():
        if _k in ROOM_CAM:
            _r["cam3d"] = dict(SV_ROOM_CAMS[ROOM_CAM[_k]])
PP["labels"] = {"house": "LIGHTHOUSE"}

# ==================================================================================== Inlet Grotto, Area One, Los Platos
IG = _base("INLET_GROTTO")
AR = _base("AREA_ONE_ROAD")
LP = _base("LOS_PLATOS")
# Batch 1 (Jordan 12-07): Area One on from the road to the cliff top at Mesagoza's south bridge; Mesagoza in three (the
# Plaza holds the bridge, walked at its own 99 m over the valley, and the south gate - its archway opened), and the
# Academy's grounds. Mesagoza's walk grid is its own models' collision (paldea_rom_tools/svcity.py): the Academy's great
# stairs climbed, the roofs and the cliff behind the Academy kept off.
AN = _base("AREA_ONE_NORTH")
MZ = _base("MESAGOZA_PLAZA")
# (F13 12-12: the plaza's two fountains, objects_un_c01fountain01 at (2368.7, 1609.4) and (2416.5, 1610.2) from Mesagoza's
#  streaming scene (svscene LATER_SCENES), 12.4 m across: their basins shut)
for _fx, _fn in ((2368.7, 1609.4), (2416.5, 1610.2)):
    _cx, _cy = (_fx - GEO["MESAGOZA_PLAZA"]["origin"][0]) / 2.0, (GEO["MESAGOZA_PLAZA"]["origin"][1] - _fn) / 2.0
    for _y in range(int(_cy) - 4, int(_cy) + 5):
        for _x in range(int(_cx) - 4, int(_cx) + 5):
            if (_x + 0.5 - _cx) ** 2 + (_y + 0.5 - _cy) ** 2 <= 3.0 ** 2 and MZ["art"][_y][_x] in OPEN:
                MZ["art"][_y][_x] = "c"
MW = _base("MESAGOZA_WEST")
ME = _base("MESAGOZA_EAST")
AC = _base("ACADEMY")
MZ["parts"] = ME["parts"] = AC["parts"] = True   # (F13 12-13: the city's walk keeps its north-east terraces - Mesagoza East's three
#  restaurants - which each map reaches only across its seam with the next (paldea_import CITY_KEEP): pieces, reached
#  from their own ways in)

# The Academy: its door leads into the Entrance Hall; the other rooms are reached as in Scarlet, by the academy's map
# (Bulbapedia's walkthrough part 3: "approach the doorway ... to access a fast-travel map of the school"): a map board
# by each room's way in, a lift panel (common.py's "lift") listing the others; Entrance Hall's front doors lead out.
ACADEMY_DOOR = _door_of("ACADEMY", "ACADEMY_ENTRANCE")
_door(AC, *ACADEMY_DOOR, "house", "entrance", iter(LETTERS))
AC["labels"] = {"house": "ACADEMY"}
ACADEMY_ROOMS = [("entrance", "ACADEMY_ENTRANCE", "Entrance Hall"), ("homeroom", "ACADEMY_CLASS_1A", "Homeroom (Class 1-A)"),
                 ("director", "ACADEMY_DIRECTOR", "Director's Office"), ("dorm", "ACADEMY_DORM", "Your Dorm Room"),
                 ("cafeteria", "ACADEMY_CAFE", "Cafeteria"), ("store", "ACADEMY_SHOP", "School Store"),
                 ("schoolyard", "ACADEMY_GROUNDS", "Schoolyard"),
                 # (G7 12-15: the teachers' rooms, Scarlet's a_sch_office03 / room02 / room01 / room03 (its lab))
                 ("infirmary", "ACADEMY_INFIRMARY", "Infirmary"), ("art", "ACADEMY_ART", "Art Room"),
                 ("home_ec", "ACADEMY_HOME_EC", "Home Ec Room"), ("lab", "ACADEMY_LAB", "Biology Lab")]


def _entry(key):
    """A room's way in: the Entrance Hall's from its door, the others' from the geo."""
    g = GEO[key]
    if g.get("entry") and key != "ACADEMY_ENTRANCE":
        return tuple(g["entry"])
    d = next(d for d in GEO["ACADEMY"]["doors"] if d.get("to") == "ACADEMY_ENTRANCE")   # (where the Academy's door
    return tuple(d["arrive"])                                                               #  sets you down in the hall)


def _map_board(m, at):
    """The academy map's board on a shut tile beside the way in (south first: you face it coming in)."""
    x, y = at
    for dx, dy in ((0, 1), (1, 0), (-1, 0), (0, -1), (1, 1), (-1, 1)):
        xx, yy = x + dx, y + dy
        if 0 <= yy < len(m["art"]) and 0 <= xx < len(m["art"][0]) and m["art"][yy][xx] == "c":
            m["art"][yy][xx] = "!"
            return "%d,%d" % (xx, yy)
    for dx, dy in ((0, 1), (1, 0), (-1, 0), (0, -1)):   # (out in the open - the Schoolyard: a board standing beside you)
        xx, yy = x + dx, y + dy
        if 0 <= yy < len(m["art"]) and 0 <= xx < len(m["art"][0]) and m["art"][yy][xx] == ".":
            m["art"][yy][xx] = "!"
            return "%d,%d" % (xx, yy)
    raise ValueError("no room for the academy map by %s" % (at,))


_lift = [[label, rk, *_entry(gk)] for rk, gk, label in ACADEMY_ROOMS]
AC["rooms"] = {}
for _rk, _gk, _label in ACADEMY_ROOMS:
    _rm = _room(_gk) if _gk == "ACADEMY_ENTRANCE" else _base(_gk, room=True)
    if _gk == "ACADEMY_ENTRANCE":   # (12-07: the doors' threshold - a collision line at rows 54-55 - shut the strip inside the
        for _xx, _yy in ((45, 54), (45, 55), (47, 54), (47, 55)):   # front doors off from the hall; two steps either side of
            _rm["art"][_yy][_xx] = "."                               # the academy map's board open it, as Scarlet's doorway)
    _k = _map_board(_rm, _entry(_gk))
    _rm["signs"] = [["THE ACADEMY'S MAP", "Pick a room to go to."]]
    _rm["sign_events"] = {_k: {"text": "Academy map", "action": "EVENT", "event": {"lift": _lift, "ask": "WHERE TO?"}}}
    if _gk != "ACADEMY_ENTRANCE":   # (reached by the map alone: its way in is where you stand, and leave by the map)
        _rm["landings"] = [list(_entry(_gk))]
    AC["rooms"][_rk] = _rm

# ====================================================================== Batch 2: Areas Two and Three, Area One's east
# Jordan 12-07: whole file areas, one map each - South Province Area Two (a_w04, Cortondo inside it with no town edge of
# its own, the League's ground left out), Area Three (a_w08) and Area One's east field. Cortondo's insides: Katy's Gym
# lobby (a_t03_g01) and its four houses, one shared inside (a_com_house_a04) with each house's own people.
AT = _base("AREA_TWO")
A3 = _base("AREA_THREE")
AE = _base("AREA_ONE_EAST")
_letters = iter(LETTERS)
# Final pass F4b (12-10): every Gym lobby is Cortondo's room (Scarlet's lobbies all load a_t03_g01's objects;
# paldea_import.SHARED_LOBBY), so the seven others put their people where Katy's lobby does: the desk, and two open
# tiles either side of the walkway up from the door.
LOBBY_DESK, LOBBY_GUEST, LOBBY_GUEST_2 = (8, 8), (6, 11), (12, 11)


def _badges(n):
    return "world:paldea_story:badges_%d" % n


# Nemona's three battles come by how many Badges you have, whichever Gyms gave them (F8 12-12, as in Scarlet): the third Gym's
# lobby before its test, after the fifth Badge (Geeta watching), the seventh Gym's lobby before its test.
NEMONA_3 = [_badges(2), "not:" + _badges(5), "not:pd_nemona_3"]
NEMONA_5 = [_badges(5), "not:pd_nemona_5"]
NEMONA_7 = [_badges(6), "pd_nemona_5", "not:pd_nemona_7"]


def _no_nemona(conds, *more):
    """None of that battle waiting: what someone else says then (two lines true at once would open a menu)."""
    return {"any": [c[4:] if c.startswith("not:") else "not:" + c for c in conds] + list(more)}
GYM_DOOR = _door_of("AREA_TWO", "CORTONDO_GYM")
_door(AT, *GYM_DOOR, "gym", "gym", _letters)
AT["rooms"] = {"gym": _room("CORTONDO_GYM")}
for _i in (1, 2, 3, 4):
    _door(AT, *_door_of("AREA_TWO", "CORTONDO_HOUSE_%d" % _i), "house", "house_%d" % _i, _letters)
    AT["rooms"]["house_%d" % _i] = _room("CORTONDO_HOUSE_%d" % _i)
AT["labels"] = {"gym": "CORTONDO GYM"}

# ============================================== Batch 3: Artazon, the Segin base, Areas Four and Five, West Province One
# Jordan 12-07 (paldea2/batch3/BATCH3_BLOCKOUT.md): one map per file area; Artazon whole in its own map (Area Three re-cut
# at its outline), the Segin base a map of its own (its two gates its seams), West Province Area One in two along a cliff
# band near north 2200. Artazon's insides: Brassius's Gym lobby (a_t04_g01), three houses on one shared inside
# (a_com_house_a02, as the file's a_t04_i01) and the sandwich shop (a_com_sandwich01, a talk-only counter for now).
AZ = _base("ARTAZON")
SB = _base("SEGIN_BASE")
A4 = _base("AREA_FOUR")
A5 = _base("AREA_FIVE")
WN = _base("WEST_ONE_NORTH")
WS = _base("WEST_ONE_SOUTH")
_letters = iter(LETTERS)
ARTAZON_GYM_DOOR = _door_of("ARTAZON", "ARTAZON_GYM")
_door(AZ, *ARTAZON_GYM_DOOR, "gym", "gym", _letters)
AZ["rooms"] = {"gym": _room("ARTAZON_GYM")}
for _i in (1, 2, 3):
    _door(AZ, *_door_of("ARTAZON", "ARTAZON_HOUSE_%d" % _i), "house", "house_%d" % _i, _letters)
    AZ["rooms"]["house_%d" % _i] = _room("ARTAZON_HOUSE_%d" % _i)
_door(AZ, *_door_of("ARTAZON", "ARTAZON_SANDWICH"), "house", "sandwich", _letters)
AZ["rooms"]["sandwich"] = _room("ARTAZON_SANDWICH")
AZ["labels"] = {"gym": "ARTAZON GYM"}

# ============================================== Batch 4: Levincia, Zapapico, the Schedar base, East Province One to Three
# Jordan 12-07 (paldea2/batch4/BATCH4_BLOCKOUT.md): one map per file area, all whole (East One measured in game before any
# split); Area Three re-cut at the Schedar base's outline; the base's only ways in its two gates onto East One. Levincia's
# Gym lobby a_c03_g01 (Artazon's lobby model; the door objects_un_gym_door01_004 from town_c03_03's scene, svscene
# EXTRA_SCENES). Its shops wait on Jordan's shop rule (paldea2/batch4/SHOP_LIST.md).
LV = _base("LEVINCIA")
ZP = _base("ZAPAPICO")
SC = _base("SCHEDAR_BASE")
E1 = _base("EAST_ONE")
E2 = _base("EAST_TWO")
E3 = _base("EAST_THREE")
_letters = iter(LETTERS)
LEVINCIA_GYM_DOOR = _door_of("LEVINCIA", "LEVINCIA_GYM")
_door(LV, *LEVINCIA_GYM_DOOR, "gym", "gym", _letters)
LV["rooms"] = {"gym": _room("LEVINCIA_GYM")}
LV["labels"] = {"gym": "LEVINCIA GYM"}

# ===================================== Batch 5: Cascarrafa, Porto Marinada, the Navi base, the Asado Desert, West Two, Tagtree
# Jordan 12-07 (paldea2/batch5/BATCH5_BLOCKOUT.md): one map per file area, all whole; West One North re-cut at Cascarrafa's
# outline and East Three at the Navi base's; Porto Marinada takes West Two's ground round the town (the road up to its own
# Center, the lighthouse's foot); the base's only way in its gate onto Tagtree. Kofu's Gym lobby a_c02_g01 (Artazon's lobby
# model; the door objects_un_gym_door01_003 from town_c02's scene, svscene EXTRA_SCENES).
CA = _base("CASCARRAFA")
PM = _base("PORTO_MARINADA")
NB = _base("NAVI_BASE")
AD = _base("ASADO_DESERT")
W2 = _base("WEST_TWO")
TT = _base("TAGTREE")
_letters = iter(LETTERS)
CASCARRAFA_GYM_DOOR = _door_of("CASCARRAFA", "CASCARRAFA_GYM")
_door(CA, *CASCARRAFA_GYM_DOOR, "gym", "gym", _letters)
CA["rooms"] = {"gym": _room("CASCARRAFA_GYM")}
CA["labels"] = {"gym": "CASCARRAFA GYM"}

# ---- Batch 6 bases
MD = _base("MEDALI")
MV = _base("MONTENEVERA")
DZ = _base("DALIZAPA")
W3 = _base("WEST_THREE")
GL = _base("GLASEADO")
# Jordan 12-08 (paldea2/batch6/BATCH6_BLOCKOUT.md): one map per file area, all whole. Dalizapa Passage is the two mouths
# plus the tunnel under Glaseado (the cave-floor mode, paldea_import CAVES); Glaseado is a_w17 plus a_w19's south-east
# piece up to Montenevera, the Batch 8 Gym shut inside it. Larry's and Ryme's Gym lobbies a_t06_g01 / a_t08_g01
# (Artazon's lobby model, as Levincia's).
_letters = iter(LETTERS)
MEDALI_GYM_DOOR = _door_of("MEDALI", "MEDALI_GYM")
_door(MD, *MEDALI_GYM_DOOR, "gym", "gym", _letters)
MD["rooms"] = {"gym": _room("MEDALI_GYM")}
MD["labels"] = {"gym": "MEDALI GYM"}
_letters = iter(LETTERS)
MONTENEVERA_GYM_DOOR = _door_of("MONTENEVERA", "MONTENEVERA_GYM")
_door(MV, *MONTENEVERA_GYM_DOOR, "gym", "gym", _letters)
MV["rooms"] = {"gym": _room("MONTENEVERA_GYM")}
MV["labels"] = {"gym": "MONTENEVERA GYM"}

# ---- Batch 7 bases
AF = _base("ALFORNADA")
RB = _base("RUCHBAH_BASE")
CB = _base("CAPH_BASE")
AV = _base("ALFORNADA_CAVERN")
S6 = _base("SOUTH_SIX")
N3 = _base("NORTH_THREE")
N2 = _base("NORTH_TWO")
GN = _base("GLASEADO_NORTH")
# Jordan 12-08 (paldea2/batch7/BATCH7_BLOCKOUT.md): one map per file area, all whole. Alfornada Cavern is the tunnel under
# the plateau (paldea_import CAVES); North Two is a_w22's land; GLASEADO_NORTH is the rest of a_w19, built now so North
# Three is walked to (Batch 8's Center and slope test inside it). Tulip's Gym lobby a_t09_g01 (Artazon's lobby model).
_letters = iter(LETTERS)
ALFORNADA_GYM_DOOR = _door_of("ALFORNADA", "ALFORNADA_GYM")
_door(AF, *ALFORNADA_GYM_DOOR, "gym", "gym", _letters)
AF["rooms"] = {"gym": _room("ALFORNADA_GYM")}
AF["labels"] = {"gym": "ALFORNADA GYM"}
B7 = {"ALFORNADA": AF, "RUCHBAH_BASE": RB, "CAPH_BASE": CB, "ALFORNADA_CAVERN": AV, "SOUTH_SIX": S6, "NORTH_THREE": N3, "NORTH_TWO": N2, "GLASEADO_NORTH": GN}
# ---- Batch 8 bases (paldea-2 12-08, paldea2/batch8): one map per file area, all whole - Socarrat Trail, Casseroya
# Lake (the rest of a_w18: the lake and its islands), North Province Area One (a_w21)
SO = _base("SOCARRAT_TRAIL")
CS = _base("CASSEROYA")
N1 = _base("NORTH_ONE")
B8 = {"SOCARRAT_TRAIL": SO, "CASSEROYA": CS, "NORTH_ONE": N1}
# ---- Batch 9 (paldea-2 12-08, paldea2/batch9): the Pokemon League's hill, a_w03 whole
LG = _base("LEAGUE")
B9 = {"LEAGUE": LG}
B11 = {k: _base(k) for k in SEA_KEYS}   # (Batch 11: the coastal ring)



def _gate_gap(ka, A, kb, B, box, most=6):
    """Mesagoza's west and east gates (Batch 2): the city's own collision shuts the last few tiles of each archway, short
    of the area beyond. Where an open tile of A and one of B sit at most `most` tiles apart along a row with only shut
    tiles between, those tiles are opened (the scene's own ground under each, its stored pre_hit) - the archway walked
    through as in Scarlet. box (x0, y0, x1, y1): the gate's tiles in A's grid. F5 (12-10): the shut tiles may run on
    into B's grid (Area Three's cliff-shell re-import shut the first 2-5 tiles outside the east gate, cliff14_06's
    foot): those are opened in B's grid too."""
    import numpy as _np
    _sc = lambda k: _np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "assets", "3d",  # noqa: E731
                                          "paldea", GEO[k]["scene"] + ".npz"))["pre_hit"]
    hit, hit_b = _sc(ka), _sc(kb)
    rows = [list(r) for r in GEO[ka]["rows"]]
    ox, oz = GEO[kb]["origin"]
    bx, bz = round(ox / 2), round(oz / 2)
    other = [list(r) for r in GEO[kb]["rows"]]
    n = 0
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c not in OPEN or not (box[0] <= x <= box[2] and box[1] <= y <= box[3]):
                continue
            cx, cz = _cell(ka, x, y)
            for d in (1, -1):
                for k in range(2, most + 2):
                    tx, ty = cx + d * k - bx, bz - cz
                    if 0 <= ty < len(other) and 0 <= tx < len(other[0]) and other[ty][tx] in OPEN:
                        mid = []
                        for j in range(1, k):
                            a = x + d * j
                            if 0 <= a < len(r):
                                mid.append((0, y, a) if rows[y][a] == "c" and hit[y, a] else None)
                            else:
                                bxx = cx + d * j - bx
                                mid.append((1, ty, bxx) if 0 <= bxx < len(other[0]) and other[ty][bxx] == "c"
                                           and hit_b[ty, bxx] else None)
                        if all(mid):
                            for w, yy, xx in mid:
                                (rows if w == 0 else other)[yy][xx] = "."
                                (A if w == 0 else B)["art"][yy][xx] = "."
                                n += 1
                        break
                    if 0 <= x + d * k < len(r) and rows[y][x + d * k] in OPEN:
                        break
    GEO[ka]["rows"] = ["".join(r) for r in rows]
    GEO[kb]["rows"] = ["".join(r) for r in other]
    return n


GATES_OPENED = {"MESAGOZA_WEST": _gate_gap("MESAGOZA_WEST", MW, "AREA_TWO", AT, (0, 150, 12, 200)),
                "MESAGOZA_EAST": _gate_gap("MESAGOZA_EAST", ME, "AREA_THREE", A3, (85, 160, 97, 192), most=10)}   # (F5: 10 - the cliff foot outside)

SEAMS = _seams({"AREA_TWO": AT, "AREA_THREE": A3, "AREA_ONE_EAST": AE, "CABO_POCO": CP, "POCO_PATH": PP, "INLET_GROTTO": IG, "AREA_ONE_ROAD": AR, "LOS_PLATOS": LP,
                "AREA_ONE_NORTH": AN, "ACADEMY": AC, "MESAGOZA_PLAZA": MZ, "MESAGOZA_WEST": MW, "MESAGOZA_EAST": ME,
                "ARTAZON": AZ, "SEGIN_BASE": SB, "AREA_FOUR": A4, "AREA_FIVE": A5, "WEST_ONE_NORTH": WN, "WEST_ONE_SOUTH": WS,
                "LEVINCIA": LV, "ZAPAPICO": ZP, "SCHEDAR_BASE": SC, "EAST_ONE": E1, "EAST_TWO": E2, "EAST_THREE": E3,
                "CASCARRAFA": CA, "PORTO_MARINADA": PM, "NAVI_BASE": NB, "ASADO_DESERT": AD, "WEST_TWO": W2, "TAGTREE": TT, "MEDALI": MD, "MONTENEVERA": MV, "DALIZAPA": DZ, "WEST_THREE": W3, "GLASEADO": GL,
               **B7, **B8, **B9, **B11})

SEA_LETTERS = "wuapedfmnr"   # (Batch 11: a map's own surf ways out - dungeon.py art_recipe's "surf_exits", Hisui's way)


def _sea_joins(maps):
    """Where water runs on from one map into another's: a surf way out each side, a letter of its own per neighbour in the
    map's "surf_exits" (you swim across it). 12-15 (Scarlet's real sea level): the rivers and lakes cross between the land's
    own maps too, so every pair is joined, the walked towns with them (walk_town reads "surf_exits"); a fall on the line
    (more than 1.5 units, 3 m, from one side's water to the other's) isn't swum over."""
    wet, hts = {}, {}
    for key in maps:
        if key in CAVE_MAPS:
            continue
        for y, r in enumerate(GEO[key]["rows"]):
            for x, c in enumerate(r):
                if c == "o":
                    wet[_cell(key, x, y)] = (key, x, y)
    rank = {k: i for i, k in enumerate(list(SEA_KEYS) + [k for k in maps if k not in SEA_KEYS])}

    def _h(k, x, y):
        if k not in hts:
            hts[k] = _walk_h(k)
        return float(hts[k][y, x])
    count = {}
    for (cx, cz), (a, x, y) in sorted(wet.items(), key=lambda q: (rank[q[1][0]], q[1][2], q[1][1])):
        A = maps[a]
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            o = wet.get((cx + dx, cz + dz))
            if not o or o[0] == a or rank[o[0]] < rank[a] or A["art"][y][x] != "o":   # (each pair once: from its first map)
                continue
            b, x2, y2 = o
            B = maps[b]
            if B["art"][y2][x2] != "o" or a not in SEA_KEYS and abs(_h(a, x, y) - _h(b, x2, y2)) > 1.5:
                continue
            for m, k_to, (px, py), (qx, qy) in ((A, b, (x, y), (x2, y2)), (B, a, (x2, y2), (x, y))):
                tgt = KEYS.get(k_to, k_to)
                ch = next(c_ for c_ in SEA_LETTERS if m["exits"].get(c_) in (None, tgt))
                m["exits"][ch] = tgt
                m["art"][py][px] = ch
                m["edge_to"]["%d,%d" % (px, py)] = [qx, qy]
                if ch not in m.setdefault("surf_exits", []):
                    m["surf_exits"].append(ch)
            count[(a, b)] = count.get((a, b), 0) + 1
            break
    return count


SEA_JOINS = _sea_joins({"AREA_TWO": AT, "AREA_THREE": A3, "AREA_ONE_EAST": AE, "CABO_POCO": CP, "POCO_PATH": PP, "INLET_GROTTO": IG, "AREA_ONE_ROAD": AR, "LOS_PLATOS": LP,
                        "AREA_ONE_NORTH": AN, "MESAGOZA_PLAZA": MZ, "MESAGOZA_WEST": MW, "MESAGOZA_EAST": ME, "ARTAZON": AZ, "SEGIN_BASE": SB,
                        "AREA_FOUR": A4, "AREA_FIVE": A5, "WEST_ONE_NORTH": WN, "WEST_ONE_SOUTH": WS, "LEVINCIA": LV, "ZAPAPICO": ZP, "SCHEDAR_BASE": SC,
                        "EAST_ONE": E1, "EAST_TWO": E2, "EAST_THREE": E3, "CASCARRAFA": CA, "PORTO_MARINADA": PM, "NAVI_BASE": NB,
                        "ASADO_DESERT": AD, "WEST_TWO": W2, "TAGTREE": TT, "MEDALI": MD, "MONTENEVERA": MV, "WEST_THREE": W3, "GLASEADO": GL,
                        **B7, **B8, **B9, **B11})


def _shore_join(land, sea, A, B):
    """Two maps that meet only where one's shore ends at the other's water: out of the water onto the bank, and back in."""
    n = 0
    wet = {_cell(sea, x, y): (x, y) for y, r in enumerate(GEO[sea]["rows"]) for x, c in enumerate(r) if c == "o" and B["art"][y][x] == "o"}
    for y, r in enumerate(GEO[land]["rows"]):
        for x, c in enumerate(r):
            if c not in OPEN or A["art"][y][x] not in OPEN:
                continue
            cx, cz = _cell(land, x, y)
            o = next((wet[q] for q in ((cx + 1, cz), (cx - 1, cz), (cx, cz + 1), (cx, cz - 1)) if q in wet), None)
            if not o or B["art"][o[1]][o[0]] != "o":
                continue
            for m, k_to, (px, py), q in ((A, sea, (x, y), o), (B, land, o, (x, y))):
                tgt = KEYS.get(k_to, k_to)
                ch = next(c_ for c_ in SEA_LETTERS if m["exits"].get(c_) in (None, tgt))
                m["exits"][ch], m["art"][py][px], m["edge_to"]["%d,%d" % (px, py)] = tgt, ch, list(q)
                if ch not in m.setdefault("surf_exits", []):
                    m["surf_exits"].append(ch)
            n += 1
    return n


# (the stream under Cascarrafa's wall was walked in on until 12-15; Scarlet's is 2.5 m deep: swum to the city's bank)
SEA_JOINS[("CASCARRAFA", "WEST_TWO")] = _shore_join("CASCARRAFA", "WEST_TWO", CA, W2)
assert SEA_JOINS[("CASCARRAFA", "WEST_TWO")]
# (East Sea 2 and North Sea 1 were joined by hand on 12-09. Between them stands Paldea's mountain border, hundreds of metres high:
# at Scarlet's own sea level they don't meet, so since 12-15 the ring of seas is open there, as in the game.)



def _gates_only(ka, A, kb, B, gates, r=12):
    """Batch 3 (Jordan 12-07): the Segin base's only ways in are its two gates. Its outline runs through open ground (the
    file walls it with the event's barricades and an unseen fence), so every seam tile of A to B farther than r tiles from
    a gate (world (x, north) m) is shut, with its partner over the seam."""
    gt = [((gx - GEO[ka]["origin"][0]) / 2, (GEO[ka]["origin"][1] - gn) / 2) for gx, gn in gates]
    to_b, to_a = KEYS.get(kb, kb), KEYS.get(ka, ka)
    n = 0
    for k, (x2, y2) in list(A["edge_to"].items()):
        x, y = (int(v) for v in k.split(","))
        if A["exits"].get(A["art"][y][x]) != to_b or min(((x - a) ** 2 + (y - b) ** 2 for a, b in gt), default=1e9) <= r * r:
            continue
        A["edge_to"].pop(k)
        A["art"][y][x] = "c"
        n += 1
        for k2, t in list(B["edge_to"].items()):
            bx, by = (int(v) for v in k2.split(","))
            if t == [x, y] and B["exits"].get(B["art"][by][bx]) == to_a:
                B["edge_to"].pop(k2)
                B["art"][by][bx] = "c"
    for k2, (x, y) in list(B["edge_to"].items()):   # (B's seam tiles onto a shut tile of A)
        bx, by = (int(v) for v in k2.split(","))
        if B["exits"].get(B["art"][by][bx]) == to_a and A["art"][y][x] == "c":
            B["edge_to"].pop(k2)
            B["art"][by][bx] = "c"
    return n


SEGIN_GATES = ((1398.3, 2634.6), (1304.0, 2534.0))   # (the file's event_pos_ajito_aku_010_exit: east and west gates)
SEGIN_SHUT = _gates_only("SEGIN_BASE", SB, "WEST_ONE_NORTH", WN, SEGIN_GATES)
# Batch 4: the Schedar base the same - its two gates (event_pos_ajito_honoo_010_exit / exit2) both open onto East One; its
# edges with Artazon and Area Three shut whole (no gate there)
SCHEDAR_GATES = ((3698.2, 2031.1), (3559.0, 2145.0))
SCHEDAR_SHUT = (_gates_only("SCHEDAR_BASE", SC, "EAST_ONE", E1, SCHEDAR_GATES) + _gates_only("SCHEDAR_BASE", SC, "ARTAZON", AZ, ())
                + _gates_only("SCHEDAR_BASE", SC, "AREA_THREE", A3, ()))
# Batch 5: the Navi base - one gate (event_pos_ajito_doku_010_exit) onto Tagtree; its edge with East Three shut whole
NAVI_GATES = ((3195.8, 3273.4),)
NAVI_SHUT = _gates_only("NAVI_BASE", NB, "TAGTREE", TT, NAVI_GATES) + _gates_only("NAVI_BASE", NB, "EAST_THREE", E3, ())
# Batch 7: the Ruchbah and Caph bases - one gate each (event_pos_ajito_fairy / kakutou_010_exit) onto their areas
RUCHBAH_SHUT = _gates_only("RUCHBAH_BASE", RB, "NORTH_THREE", N3, ((2287.4, 4608.6),))
CAPH_SHUT = _gates_only("CAPH_BASE", CB, "NORTH_TWO", N2, ((4171.6, 3750.4),))


def _mouth(ka, A, at_a, kb, B, at_b):
    """Batch 7: a cave mouth joined by hand - tile at_a of map A steps to tile at_b of map B and back (Alfornada
    Cavern's entrance passages, 40-50 m each, have no floor in the walk grid: the tiles are the outside ground at the
    file's cave_entrance_trigger and the cave's first floor at the same height inside)."""
    for k, m, (x, y), o, (x2, y2) in ((ka, A, at_a, kb, at_b), (kb, B, at_b, ka, at_a)):
        assert m["art"][y][x] in OPEN, (k, x, y, m["art"][y][x])
        to = KEYS.get(o, o)
        ch = next((c for c, t in m["exits"].items() if t == to), None) or next(c for c in EXIT_CHARS if c not in m["exits"])
        m["exits"][ch] = to
        m["art"][y][x] = ch
        m["edge_to"]["%d,%d" % (x, y)] = [x2, y2]


def _mouth_aside(A, was, to, B):
    """12-12: a way out isn't walked through, so one made in a one-tile neck cuts the map in two (you came out on the
    side with no way on). It goes one tile aside, to `to`; the neck is ground again. B: the map it leads to."""
    (ax, ay), (bx, by) = was, to
    art = A["art"]
    assert "%d,%d" % was in A["edge_to"] and art[by][bx] in OPEN, (was, to, "the way out has moved")
    there = A["edge_to"].pop("%d,%d" % was)
    art[by][bx], art[ay][ax] = art[ay][ax], "."
    A["edge_to"]["%d,%d" % to] = there
    B["edge_to"]["%d,%d" % tuple(there)] = [bx, by]


# Alfornada Cavern's four mouths (paldea-2 12-08, measured in paldea2/batch7): by Alfornada's west side, two low on South
# Six's west cliffs, and the north end onto West One South.
_mouth("ALFORNADA", AF, (25, 53), "ALFORNADA_CAVERN", AV, (20, 184))
def _s6_ledge():
    """(12-11, F5 plan 2 group 4) South Six's low mouth is a ledge at 161-164 m on the sea cliff (x 86-97, y 156-166),
    by the file's cave_entrance_trigger (609.9, 161.1, -1175.9). The grid reads the flat ledge as cliff, and the old mouth
    (72,156) stood 30 m out to sea on the Indigo Disk Terarium's leaked ground. The ledge opens (only where it meets no
    open tile more than 4 m above or below it - the plateau is 130 m up); the cliff tile between it and the sea is a "/"
    face: swim there (Bombirdier), climb up (the herb), as in Scarlet."""
    h = _walk_h("SOUTH_SIX") * 2.0   # (2 m units -> m)
    art = S6["art"]
    got = {(x, y) for y in range(156, 167) for x in range(86, 98) if art[y][x] == "c" and 159.0 <= float(h[y, x]) <= 166.0}
    near = lambda x, y: ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))
    bad = True
    while bad:
        bad = {t for t in got if any(art[b][a] in OPEN and (a, b) not in got and abs(float(h[b, a]) - float(h[t[1], t[0]])) > 4.0
                                     for a, b in near(*t))}
        got -= bad
    for x, y in got:
        art[y][x] = "."
    for x, y in sorted(got):
        if art[y][x - 1] == "c" and art[y][x - 2] == "o":
            art[y][x - 1] = "/"
    return got


_s6_ledge()
for _x in (88, 89):   # (12-11 G4: the 122 m ledge west of the north low mouth, two balls on it, is reached over this cliff -
    assert S6["art"][107][_x] == "c", (_x, S6["art"][107][_x])   #  the old map walked to it over the Terarium's leaked
    S6["art"][107][_x] = "/"                                       #  ground; in Scarlet it is a climb from the 34 m shore)
_mouth("SOUTH_SIX", S6, (91, 162), "ALFORNADA_CAVERN", AV, (17, 154))   # (12-11 G4: on the ledge; was (72, 156), see _s6_ledge)
_mouth("SOUTH_SIX", S6, (89, 102), "ALFORNADA_CAVERN", AV, (29, 110))   # (12-12: was (28, 110), a tile with no floor that
#  _shut_holes shut: no way back out, and coming in you landed at the other low mouth, shut in without the climb)
_mouth("WEST_ONE_SOUTH", WS, (356, 391), "ALFORNADA_CAVERN", AV, (143, 11))


def _shut_outside(key, m, keep=()):
    """12-17: a house whose walk grid runs on round its walls (Cabo Poco's two: a lawn the room's model hasn't got, black):
    what isn't drawn is shut, then whatever the door no longer leads to."""
    _shut_air(key, m, keep, cut=True)
    art = m["art"]
    st = [(x, y) for y, r in enumerate(art) for x, c in enumerate(r) if c in m["exits"]]
    seen = set(st)
    while st:
        x, y = st.pop()
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if q not in seen and 0 <= q[1] < len(art) and 0 <= q[0] < len(art[0]) and art[q[1]][q[0]] in OPEN:
                seen.add(q)
                st.append(q)
    for y, r in enumerate(art):
        for x, c in enumerate(r):
            if c in OPEN and (x, y) not in seen:
                art[y][x] = "c"
    return len(seen)


def _shut_holes(key, m, water=False):
    """Batch 7: shut every walked tile the map's live scene has no floor under (the game shows a scene only when it
    covers every walked tile, else the flat picture). Alfornada Cavern's cave-mode export leaves 258 such tiles at its
    walls, so it drew flat."""
    from src.dungeon import live3d as _l3
    sc = _l3.Scene(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "assets", "3d", "paldea",
                                GEO[key]["scene"] + ".npz"), (0, 0))
    at = {(x, int(round(sc.wz(x, y)))): (x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c in OPEN or water and c in "o/"}   # (water: Surf's tiles count as walked too, G6 12-11)
    for _s in (m.get("edge_to") or {}) if water else ():   # (an edge crossing is walked too - the game counts it: G6 12-11, South Sea 1's 109)
        x, y = (int(v) for v in _s.split(","))
        at.setdefault((x, int(round(sc.wz(x, y)))), (x, y))
    for t in sc.holes(list(at)):
        x, y = at[t]
        m["art"][y][x] = "c"
        m["edge_to"].pop("%d,%d" % (x, y), None)
    return len(at)


def _shut_air(key, m, keep=(), cut=False, bare=False):
    """12-15 looks: shut the walked tiles whose middle has no drawn ground within a tile of its height - the floor heights run
    a little past Area Zero's ledges, and you stood on the cloud. Doors' and crossings' tiles are kept, and those in keep.
    cut (12-17): whether or not the ground still joins up without them (the caller joins it, or shuts what's left over).
    bare: only tiles with nothing drawn at all, at any height (a room's steps and beds stay)."""
    import numpy as np
    from src.dungeon import live3d as _l3
    d = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "assets", "3d", "paldea", GEO[key]["scene"] + ".npz"))
    wh, H, W = d["pre_wh"], len(m["art"]), len(m["art"][0])
    got = np.zeros((H, W), bool)
    for i in sorted({k[1:] for k in d.files if k[0] == "k" and k[1:].isdigit()}):
        if int(d["k" + i]) not in (0, 1, 5):
            continue
        T = np.asarray(_l3._part(d, i)[0], np.float64)[:, :3].reshape(-1, 3, 3)
        n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
        T = T[np.abs(n[:, 1]) / (np.linalg.norm(n, axis=1) + 1e-12) > 0.2]
        lo, hi = T[:, :, [0, 2]].min(1) - 0.5, T[:, :, [0, 2]].max(1) - 0.5
        lo, hi = np.maximum(np.ceil(lo - 0.02), 0).astype(int), np.minimum(np.floor(hi + 0.02), (W - 1, H - 1)).astype(int)
        for j in np.nonzero((hi >= lo).all(1))[0]:
            a, b, c = T[j]
            den = (b[2] - c[2]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[2] - c[2])
            if abs(den) < 1e-9:
                continue
            ys, xs = np.mgrid[lo[j, 1]:hi[j, 1] + 1, lo[j, 0]:hi[j, 0] + 1]
            u = ((b[2] - c[2]) * (xs + 0.5 - c[0]) + (c[0] - b[0]) * (ys + 0.5 - c[2])) / den
            v = ((c[2] - a[2]) * (xs + 0.5 - c[0]) + (a[0] - c[0]) * (ys + 0.5 - c[2])) / den
            ok = (u > -0.01) & (v > -0.01) & (u + v < 1.01) & (np.abs(u * a[1] + v * b[1] + (1 - u - v) * c[1] - wh[ys, xs]) < (99.0 if bare else 1.0))
            got[ys[ok], xs[ok]] = True
    out = [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c in OPEN and not got[y, x] and (x, y) not in keep and "%d,%d" % (x, y) not in m["edge_to"]]
    todo, shut = set(out), 0
    while todo:   # (a group at a time, and only where the ground round it still joins up without it within 25 tiles)
        grp, st = set(), [todo.pop()]
        while st:
            x, y = st.pop()
            grp.add((x, y))
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if q in todo:
                    todo.discard(q)
                    st.append(q)
        xs, ys = [x for x, _ in grp], [y for _, y in grp]
        bx = (max(0, min(xs) - 25), max(0, min(ys) - 25), min(W, max(xs) + 26), min(H, max(ys) + 26))
        free = lambda q: bx[0] <= q[0] < bx[2] and bx[1] <= q[1] < bx[3] and q not in grp and m["art"][q[1]][q[0]] not in "c/"   # (on foot: no Rock Climb)
        rim = {q for x, y in grp for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)) if free(q)}
        seen, st = set(), list(rim)[:1]
        while st:
            q = st.pop()
            if q in seen:
                continue
            seen.add(q)
            st += [n_ for n_ in ((q[0] + 1, q[1]), (q[0] - 1, q[1]), (q[0], q[1] + 1), (q[0], q[1] - 1)) if n_ not in seen and free(n_)]
        if cut or rim <= seen:
            shut += len(grp)
            for x, y in grp:
                m["art"][y][x] = "c"
    return len(out), shut


_shut_holes("ALFORNADA_CAVERN", AV, water=True)   # (G6 12-11: water and edge crossings too - one edge tile of its way out had no floor)
# (12-11, F5 plan 2 LOOK_PASS G3-2: South Six's low mouth (17,154) leads into a passage at 163-187 m that climbs east
#  UNDER the cavern's 228-290 m upper floor and comes out at the foot of the wall onto its 207 m floor, x=104 y 159-165
#  (traced on Scarlet's own cave floors, paldea2_look_pass/g3_fixes). One walk layer can't hold both, so the passage
#  is a pair of walk_town "links" (a step onto one end and you come out at the other); it used to join only across the
#  Terarium's sea planes, now left out.)
AV.setdefault("links", {}).update({"38,160": [0, 104, 162], "104,162": [0, 38, 160]})   # (floor 0: a pad on this map, not a room link)
def _shut_lone_climbs(m):
    """F13 12-12: a patch of climb faces touching no floor or water (a stray "/" sealed in a cave's rock: Torchlit's 57,82)
    is shut - no one reaches it, and its view looked into the rock."""
    art = m["art"]
    H, W = len(art), len(art[0])
    seen = set()
    for y0 in range(H):
        for x0 in range(W):
            if art[y0][x0] != "/" or (x0, y0) in seen:
                continue
            part, todo, ground = [], [(x0, y0)], False
            seen.add((x0, y0))
            while todo:
                x, y = todo.pop()
                part.append((x, y))
                for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if 0 <= nx < W and 0 <= ny < H and (nx, ny) not in seen:
                        c = art[ny][nx]
                        if c == "/":
                            seen.add((nx, ny))
                            todo.append((nx, ny))
                        elif c in OPEN or c == "o" or "%d,%d" % (nx, ny) in (m.get("exits") or {}):
                            ground = True
            if not ground:
                for x, y in part:
                    art[y][x] = "c"


_shut_holes("NORTH_ONE", N1)   # (Batch 8: one water tile at a lake edge with no floor in the scene - drew it flat)
for _k, _m in B11.items():   # (G6 fixes 12-11: land tiles with no floor in the sea's scene shut, as Scarlet has land or cliff there - the
    _shut_holes(_k, _m, water=True)   #  sea sheet's own gaps are patched in the scene: paldea_rom_tools/sea_patch.py; any hole drew the map flat)

# (12-08 looks, Jordan's round 2: a cave map's 3D scene keeps only what is under the ground, so past its walls - where
#  the game's cave has rock the scene left out - the sky showed through, white. A dark cave fog: what is past the walls
#  clears to the cave's dark, and the far end of a long tunnel fades into it, as in Scarlet's caves.)
CAVE_FOG = {"color": [22, 20, 26], "near": 22, "far": 48}
for _cm in (DZ, AV):
    _cm["fog3d"] = dict(CAVE_FOG)


def _fog_tiles(key, m):
    """12-11 (F5 plan 2, LOOK_PASS G3-5): a cave map that also holds outdoor ground (Dalizapa: its passage, and the snowy
    slopes at each end down to Medali and Zapapico, 22,361 tiles no other map has) - the cave's fog only over its
    tunnel's tiles (walk_town._fog_here); out on the slopes and at the town seams, the outdoors' own sky."""
    t = GEO[key].get("tunnel")
    if not t:
        return
    runs = []
    for y, r in enumerate(t):
        x = 0
        while x < len(r):
            if r[x] == "1":
                x1 = x
                while x1 + 1 < len(r) and r[x1 + 1] == "1":
                    x1 += 1
                runs.append([y, x, x1])
                x = x1 + 1
            else:
                x += 1
    if any(c in OPEN and t[y][x] != "1" for y, row in enumerate(m["art"]) for x, c in enumerate(row)):
        m["fog_tiles"] = runs


for _ck, _cm in (("DALIZAPA", DZ), ("ALFORNADA_CAVERN", AV)):
    _fog_tiles(_ck, _cm)

NEW_MAPS = ("AREA_TWO", "AREA_THREE", "AREA_ONE_EAST", "ARTAZON", "SEGIN_BASE", "AREA_FOUR", "AREA_FIVE", "WEST_ONE_NORTH",
            "WEST_ONE_SOUTH", "LEVINCIA", "ZAPAPICO", "SCHEDAR_BASE", "EAST_ONE", "EAST_TWO", "EAST_THREE",
            "CASCARRAFA", "PORTO_MARINADA", "NAVI_BASE", "ASADO_DESERT", "WEST_TWO", "TAGTREE",
            "MEDALI", "MONTENEVERA", "DALIZAPA", "WEST_THREE", "GLASEADO")
NEW_MAPS += tuple(B7)   # (Batch 7)
NEW_MAPS += tuple(B8)   # (Batch 8)
NEW_MAPS += tuple(B9)   # (Batch 9)
NEW_MAPS += tuple(B11)   # (Batch 11)


def _pocket_seams(maps):
    """Batch 2: whole-area maps meet the older ones along long outlines, and some seam tiles fall in a pocket of open
    ground cut off from the map's main body (its walkable part holding the most ways out) by a cliff or a wall - reached
    from the other map, as in Scarlet (an Area One Road ball sits in one, reached from Area Three): such a map is
    marked "split" (build_town_maps reaches it from each edge). A lowercase way out beside no ground at all is
    dropped, with its partner over the seam."""
    walk = OPEN + "/_()$027?'"
    while True:
        drop = set()
        for key, m in maps.items():
            art, ways = m["art"], set(m["exits"])
            H, W = len(art), len(art[0])
            comp, size = {}, []   # (the walkable parts, ways out not walked through: as build_town_maps.reachable)
            for y0 in range(H):
                for x0 in range(W):
                    if (x0, y0) in comp or art[y0][x0] not in walk:
                        continue
                    n = len(size)
                    todo, comp[(x0, y0)] = [(x0, y0)], n
                    size.append(0)
                    while todo:
                        x, y = todo.pop()
                        size[n] += 1
                        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                            if 0 <= q[0] < W and 0 <= q[1] < H and q not in comp and art[q[1]][q[0]] in walk:
                                comp[q] = n
                                todo.append(q)
            touch = {}
            for y in range(H):
                for x in range(W):
                    if art[y][x] in ways:
                        touch[(x, y)] = {comp[q] for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)) if q in comp}
            outs = [0] * len(size)
            for cs in touch.values():
                for c in cs:
                    outs[c] += 1
            main = max(range(len(size)), key=lambda c: (outs[c], size[c])) if size else None
            for k in list(m["edge_to"]):
                x, y = (int(v) for v in k.split(","))
                new = (key in NEW_MAPS or m["exits"][art[y][x]] in [KEYS.get(k, k) for k in NEW_MAPS])
                if art[y][x] in EXIT_CHARS[4:] and not touch.get((x, y)):   # (a lowercase way out is not walked over:
                    drop.add((key, x, y))                                    #  one beside no ground is never reached)
                elif new and main not in touch.get((x, y), ()):   # (a pocket reached over the seam from the other map,
                    m["split"] = True                             #  as in Scarlet: the map is walked from each edge)
        if not drop:
            return
        for key, x, y in drop:   # (the tile, and every tile over the seam that leads onto it)
            for k2, m2 in maps.items():
                for e, t in list(m2["edge_to"].items()):
                    x2, y2 = (int(v) for v in e.split(","))
                    if (k2, x2, y2) == (key, x, y) or (t == [x, y] and m2["exits"].get(m2["art"][y2][x2]) == KEYS.get(key, key)):
                        m2["edge_to"].pop(e)
                        m2["art"][y2][x2] = "."


_pocket_seams({"AREA_TWO": AT, "AREA_THREE": A3, "AREA_ONE_EAST": AE, "CABO_POCO": CP, "POCO_PATH": PP,
               "INLET_GROTTO": IG, "AREA_ONE_ROAD": AR, "LOS_PLATOS": LP, "AREA_ONE_NORTH": AN, "ACADEMY": AC,
               "MESAGOZA_PLAZA": MZ, "MESAGOZA_WEST": MW, "MESAGOZA_EAST": ME, "ARTAZON": AZ, "SEGIN_BASE": SB,
               "AREA_FOUR": A4, "AREA_FIVE": A5, "WEST_ONE_NORTH": WN, "WEST_ONE_SOUTH": WS, "LEVINCIA": LV, "ZAPAPICO": ZP,
               "SCHEDAR_BASE": SC, "EAST_ONE": E1, "EAST_TWO": E2, "EAST_THREE": E3, "CASCARRAFA": CA,
               "PORTO_MARINADA": PM, "NAVI_BASE": NB, "ASADO_DESERT": AD, "WEST_TWO": W2, "TAGTREE": TT, "MEDALI": MD, "MONTENEVERA": MV, "DALIZAPA": DZ, "WEST_THREE": W3, "GLASEADO": GL,
               **B7, **B8, **B9, **B11})
_mouth_aside(WS, (348, 405), (349, 405), S6)   # (12-12: West One South's corner onto South Six, in a one-tile neck)


# ================================================================================================================ story
# Scarlet / Violet's opening in our words (Bulbapedia's walkthrough parts 1-2; ROADMAP_PALDEA, Pilot plan). People stand
# where the file stands them for that story event (paldea_geo.json "people", event numbers in brackets). Flags pd_*;
# events src/world/story_events.py (paldea_*); Paldea's own pieces src/world/paldea_story.py. Sheets: pd_*.png
# (dev/builders/paldea_people.py, Jordan's sheets named by him 12-06). Mum walks as Black 2's Mom (b2_mom.png), as in every region.
STARTED = "received_starter_paldea"
MUM = "sheet:b2_mom.png"   # (Jordan 12-08: every region's Mom walks as Black 2's Mom)
NEMONA, ARVEN = "sheet:pd_nemona.png", "sheet:pd_arven.png"
NURSE, CLERK = "sheet:kx_nurse.png", "sheet:kx_clerk.png"
CLERK_M = "sheet:kx_gym_guide.png"   # (12-10, Sprites: the lobby's man is tr0920_staffm, the outdoor Gym Staff's model -> b2_c187)
CLERK_F = "sheet:g5_gym_staff.png"   # (12-10, Sprites / Jordan: the Gym lobby's woman, Scarlet's tr0930_stafff - Platinum's Battle Frontier
#  woman as a stand-in, as Galar's League staff; Artazon, Cascarrafa, Montenevera, Alfornada. kanto_handoff/standin_sprites/paldea.md)
BALL = "sheet:b2_item_ball.png"
SIDES = (("scarlet", "world:paldea_story:scarlet"), ("violet", "world:paldea_story:violet"))
# F5 plan 2 (12-11, LOOK_PASS G1-2): Cabo Poco's two ways out by land - Poco Path, and the beach into Area One East - are
# held until you have your first Pokemon, as in Scarlet (Nemona and her mum send you back). Nothing marks them.
for _to, _lines in ((KEYS.get("POCO_PATH", "POCO_PATH"), ["Nemona: Hey, wait up! You can't head out there without a Pokemon.",
                                                          "Nemona: Come round to my place - I've got some partner Pokemon to show you!"]),
                    (KEYS.get("AREA_ONE_EAST", "AREA_ONE_EAST"), ["Nemona's mum: Oh, not that way, dear! The wild Pokemon out there are no joke.",
                                                                  "Nemona's mum: Come by our house first. Nemona has something for you."])):
    _ts = [list(map(int, q.split(","))) for q in CP.get("edge_to", {})
           if CP["exits"].get(CP["art"][int(q.split(",")[1])][int(q.split(",")[0])]) == _to
           and CP["art"][int(q.split(",")[1])][int(q.split(",")[0])] not in (CP.get("surf_exits") or ())]
    if not _ts and _to == "PALDEA_AREA_ONE_EAST":   # (12-15: the beach runs into the sea there, as in Scarlet - nothing to walk
        continue                                     #  round; the swimming ride comes later)
    assert _ts, _to
    CP.setdefault("barred", []).append({"tiles": _ts, "until": {"condition": [STARTED]}, "look": "unseen", "lines": _lines})


def _open(m):
    return [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c in OPEN]


def _spot(m, x, y):
    """(x, y), or the nearest open tile."""
    H, W = len(m["art"]), len(m["art"][0])
    if 0 <= y < H and 0 <= x < W and m["art"][y][x] in OPEN:
        return x, y
    for d in range(1, H + W):   # (ring by ring - the same tile the whole-map search found, row-major first at a tie; the
        hit = [(a, b) for b in range(max(0, y - d), min(H, y + d + 1))   # Batch 2 maps are 512 tiles a side)
               for a in sorted({x - (d - abs(b - y)), x + (d - abs(b - y))}) if 0 <= a < W and m["art"][b][a] in OPEN]
        if hit:
            return hit[0]
    raise ValueError("no open tile")


def _hide(m, h, others=None):
    """One of the file's hidden items on its spot, or on the nearest open tile with none yet (F14, 12-12: items off the walked
    ground used to pile on one tile and all but the last were lost). More than 20 tiles off, the map that has that
    ground open takes it (others: {geo name: map}; the same world spot)."""
    def free(q, x, y, far):
        H, W, art, got = len(q["art"]), len(q["art"][0]), q["art"], q.setdefault("hidden", {})
        for d in range(far + 1):
            for b in range(max(0, y - d), min(H, y + d + 1)):
                for a in sorted({x - (d - abs(b - y)), x + (d - abs(b - y))}):
                    if 0 <= a < W and art[b][a] in OPEN and "%d,%d" % (a, b) not in got:
                        return d, a, b
        return None
    x, y, at = h["x"], h["y"], None
    hit = free(m, x, y, 20)
    if hit is None and others:
        g = GEO[h["map"]]
        tm = g.get("tile_m", 1.0)
        wx, wz = g["origin"][0] + x * tm, g["origin"][1] + y * tm
        for k, q in others.items():
            o = GEO.get(k) or {}
            if q is m or not o.get("outdoor") or not o.get("origin"):
                continue
            om = o.get("tile_m", 1.0)
            c = free(q, int((wx - o["origin"][0]) / om), int((wz - o["origin"][1]) / om), 4)
            if c and (at is None or c < at[0]):
                at = (c, q)
    if at:
        hit, m = at
    hit = hit or free(m, x, y, len(m["art"]) + len(m["art"][0]))
    m["hidden"]["%d,%d" % hit[1:]] = h["item"]


def _add(m, x, y, opt):
    """Someone on the map at (x, y) (or the nearest open tile), slotted in the reading order the walker pairs them by."""
    x, y = _spot(m, x, y)
    ns = sorted((b, a) for b, r in enumerate(m["art"]) for a, c in enumerate(r) if c == "N")
    m["art"][y][x] = "N"
    m["people"].insert(sum(1 for t in ns if t < (y, x)), opt)


def _at_desk(m, x, y, opts):
    """Someone (or something) on a desk tile itself, talked to from the floor in front: _add without the step to open floor."""
    ns = sorted((b, a) for b, r in enumerate(m["art"]) for a, c in enumerate(r) if c == "N")
    m["art"][y][x] = "N"
    m["people"].insert(sum(1 for t in ns if t < (y, x)), opts)


def _wet(m, x, y):
    """Someone to stand here in the water: the tile stays water under them (the map's "wet")."""
    if m["art"][y][x] == "o":
        m.setdefault("wet", []).append([x, y])


def _say(text, *lines, **kw):
    out = {"text": text, "action": "EVENT", "event": {"lines": list(lines)}}
    out.update(kw)
    return out


def _ev(text, look, event, cond=(), **kw):
    """Someone whose talk runs a story event (a story_events key)."""
    from src.world import story_events as _se
    out = {"text": text, "action": "EVENT", "_look": look, "event": json.loads(json.dumps(_se.EVENTS[event])),
           "_from_event": event, "condition": list(cond)}
    out.update(kw)
    return out


def _cast(m, sheet, at, lines, **kw):
    out = {"sheet": sheet, "from": list(_spot(m, *at)), "to": "player", "lines": list(lines)}
    out.update(kw)
    return out


def _here(m, sheet, at, lines, **kw):
    """Someone who appears where they stand and speaks there (indoors: no walking round desks and walls)."""
    return _cast(m, sheet, at, lines, to=list(_spot(m, *at)), **kw)


def _ball(m, x, y, flag, gift, name):
    _add(m, x, y, {"text": "Item ball", "action": "EVENT", "no_tag": True, "_look": BALL, "flag_condition": "not " + flag,
                   "event": {"lines": ["You found %s!" % name], "gift_item": gift, "flag": flag}})


def _zone(m, x, y, r=3):
    return [max(0, x - r), max(0, y - r), min(len(m["art"][0]) - 1, x + r), min(len(m["art"]) - 1, y + r)]


import sys   # noqa: E402
sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")))

# --------------------------------------------------------------------------------------------------------- your house
HOME = CP["rooms"]["home"]
HOME["scenes"] = [
    {"trigger": "enter", "condition": ["not:pd_woke"], "flag": "pd_woke", "cast": [],
     "call": ["(Your first morning in Paldea. Sunlight pours in from the sea - and today's the first day at the Academy!)"]},
]
_add(HOME, 10, 11, [
    _say("Mum", "Mum: Morning, sleepyhead! The Director said he'd come by himself with your papers.",
         "Mum: He's waiting just outside. Don't keep him waiting on your first day!", _look=MUM,
         condition=["not:pd_clavell"]),
    _say("Mum", "Mum: Go on down the hill - your new friend Nemona lives in the big house by the sea.", _look=MUM,
         condition=["pd_clavell", "not:" + STARTED]),
    {"text": "Mum", "action": "HEAL", "_look": MUM, "condition": [STARTED]},
])

# ---------------------------------------------------------------------------------------------- Cabo Poco: Clavell (0060)
CP["scenes"] = []
for _side, _c in SIDES:
    CP["scenes"].append(
        {"trigger": {"zone": _zone(CP, HOME_DOOR[0], HOME_DOOR[1] + 1, 3)}, "condition": ["not:pd_clavell", _c],
         "flag": "pd_clavell",
         "cast": [_cast(CP, "pd_clavell_%s.png" % _side, (28, 32),
                        ["Clavell: Ah, good morning! I am Clavell, Director of {academy}.",
                         "Clavell: Your enrolment papers are all in order. Welcome to the Academy!",
                         "Clavell: Every new student gets a partner Pokemon. I've brought three - they're waiting at "
                         "the big house down the hill.",
                         "Clavell: Shall we? Your neighbour Nemona is expecting us."], stay=True, leave=[99, 38])]})
    # Nemona's gate (0070 / 0088): the three partners, the pick
    CP["scenes"].append(
        {"trigger": {"zone": _zone(CP, 99, 38, 4)}, "condition": ["pd_clavell", "not:" + STARTED, _c],
         "flag": "pd_partners_shown",
         "cast": [_cast(CP, "pd_clavell_%s.png" % _side, (100, 38),
                        ["Clavell: Here they are! Sprigatito, the Grass Cat Pokemon. Fuecoco, the Fire Croc Pokemon.",
                         "Clavell: And Quaxly, the Duckling Pokemon. Choose the one you'd like as your partner."],
                        stay=True, then="event:paldea_starter")]})
_add(CP, 100, 38, [
    _ev("Director Clavell", "sheet:pd_clavell_%s.png" % s, "paldea_starter", ["pd_clavell", "not:" + STARTED, c])
    for s, c in SIDES] + [
    _say("Director Clavell", "Clavell: A fine choice. Look after one another!", _look="sheet:pd_clavell_%s.png" % s,
         condition=[STARTED, c]) for s, c in SIDES])
# Nemona: takes the one weak to yours, battles you on her back court (0090; the file's rival_backcourt_first_btpos)
CP["scenes"].append(
    {"trigger": "enter", "condition": [STARTED, "not:pd_nemona_met"], "flag": "pd_nemona_met",
     "cast": [_cast(CP, "pd_nemona.png", (100, 39),
                    ["Nemona: Hiya! I'm Nemona - your neighbour, and a student at the Academy too!",
                     "Nemona: Then I'll take this one. Ooh, I can't wait - let's battle! Meet me on my back court!"],
                    leave=[135, 39])]})
CP["scenes"].append(
    {"trigger": {"zone": _zone(CP, 135, 39, 3)}, "condition": [STARTED, "not:pd_nemona_battled"],
     "flag": "pd_nemona_battle_on",
     "cast": [_cast(CP, "pd_nemona.png", (136, 39), ["Nemona: Ready? Our very first battle - let's go!"], stay=True,
                    then="event:paldea_nemona_battle")]})
_add(CP, 136, 39, [
    _ev("Nemona", NEMONA, "paldea_nemona_battle", [STARTED, "not:pd_nemona_battled"]),
    _say("Nemona", "Nemona: Your mum's looking for you - she's by my front gate!", _look=NEMONA,
         condition=["pd_nemona_battled", "not:pd_sendoff"]),
])
# Mum's send-off with Nemona at the gate (0095): the Pokedex, money, Potions
CP["scenes"].append(
    {"trigger": {"zone": _zone(CP, 88, 38, 3)}, "condition": ["pd_nemona_battled", "not:pd_sendoff"],
     "flag": "pd_sendoff_on",
     "cast": [_cast(CP, MUM[6:], (88, 38), ["Mum: There you are! Nemona told me all about your battle!"], stay=True,
                    then="event:paldea_sendoff")]})
_add(CP, 88, 38, [
    _ev("Mum", MUM, "paldea_sendoff", ["pd_nemona_battled", "not:pd_sendoff"]),
    _say("Mum", "Mum: Off you go to Mesagoza! Poco Path is just up past the white stairs.", _look=MUM,
         condition=["pd_sendoff"]),
])
_add(CP, 89, 38, _say("Nemona", "Nemona: Come on, I'll show you the way to Poco Path!", _look=NEMONA,
                      condition=["pd_sendoff", "not:pd_balls"]))
# Cabo Poco's items (Bulbapedia part 1: Poke Ball behind the big tree, Potion behind your house, Antidote past the
# garden, Poke Ball north of the white stairway) on four of the file's ball spots near where it says
_ball(CP, 32, 28, "pd_cp_ball_1", {"balls": 1}, "a Poke Ball")
_ball(CP, 26, 46, "pd_cp_potion", {"POTION": 1}, "a Potion")
_ball(CP, 68, 29, "pd_cp_antidote", {"ANTIDOTE": 1}, "an Antidote")
_ball(CP, 89, 31, "pd_cp_ball_2", {"balls": 1}, "a Poke Ball")

# ------------------------------------------------------------------------------------- Poco Path: catching (0100-0125)
PP["scenes"] = [
    {"trigger": {"zone": _zone(PP, 74, 85, 4)}, "condition": ["pd_sendoff", "not:pd_balls"], "flag": "pd_balls_on",
     "cast": [_cast(PP, "pd_nemona.png", (74, 85),
                    ["Nemona: This is Poco Path! Lots of wild Pokemon live round here.",
                     "Nemona: Let me show you how to catch one!"], stay=True, then="event:paldea_balls")]},
]
_add(PP, 75, 86, [
    _ev("Nemona", NEMONA, "paldea_balls", ["pd_sendoff", "not:pd_balls"]),
    _say("Nemona", "Nemona: See that Lechonk snuffling about over there? Go for it!", _look=NEMONA,
         condition=["pd_balls", "not:pd_lechonk"]),
    _ev("Nemona", NEMONA, "paldea_more_balls", ["pd_lechonk", "not:pd_more_balls"]),
    _say("Nemona", "Nemona: Catch whatever you like! Meet me by the lighthouse up the path when you're ready.",
         _look=NEMONA, condition=["pd_more_balls", "not:pd_fell"]),
])
_add(PP, 77, 81, {"text": "Lechonk", "action": "EVENT", "_look": "mon:915", "no_tag": True,
                  "condition": ["pd_balls", "not:pd_lechonk"],
                  "event": json.loads(json.dumps(__import__("src.world.story_events", fromlist=["EVENTS"]).EVENTS["paldea_lechonk"])),
                  "_from_event": "paldea_lechonk"})   # (the key kept for the events check, as Galar's _ev does)
_add(PP, 114, 68, _say("Nemona", "Nemona: The lighthouse is just past here. Did you hear that? Something cried out "
                       "by the cliffs...", _look=NEMONA, condition=["pd_more_balls", "not:pd_fell"]))

# ---------------------------------------------------------------------- the cry, the fall (0130) and the beach (0135)
IG["scenes"] = [
    {"trigger": {"zone": _zone(IG, 46, 83, 4)}, "condition": ["pd_more_balls", "not:pd_fell"], "flag": "pd_cry",
     "cast": [_cast(IG, "pd_nemona.png", (42, 82),
                    ["(A strange, weak cry drifts up from the beach below...)",
                     "Nemona: Did you hear that? It came from down there - careful, that fence is all broken!"],
                    stay=True, then="event:paldea_fall")]},
]
PP["scenes"].append(
    {"trigger": {"zone": _zone(PP, 161, 53, 5)}, "condition": ["pd_fell", "not:pd_beach"], "flag": "pd_beach",
     "cast": [], "call": ["(Two Houndour are circling a strange, weak Pokemon lying on the sand.)",
                          "(Your partner leaps out - and the Houndour scatter into the cave.)",
                          "(The weak Pokemon looks up at you... {legend}. Its stomach rumbles.)",
                          "(You share Mum's sandwich with it. It perks right up, and follows you into the cave.)"]})
_add(PP, 163, 52, [
    _say(t, "(It nudges you towards the cave. It wants you to follow.)", _look="mon:%d" % pid,
         condition=["pd_beach", "not:pd_houndoom", c], no_tag=True)
    for t, pid, c in (("Koraidon", 1007, "world:paldea_story:scarlet"), ("Miraidon", 1008, "world:paldea_story:violet"))])

# ------------------------------------------------------------------- Inlet Grotto: the packs, Houndoom (0142), the climb
IG["scenes"] += [
    {"trigger": {"zone": _zone(IG, 47, 60, 4)}, "condition": ["pd_beach", "not:pd_houndoom"], "flag": "pd_houndoom_on",
     "cast": [], "call": ["(The Houndour pack closes in - and a huge Houndoom steps out of the dark!)"],
     "then": "event:paldea_houndoom"},
    {"trigger": {"zone": _zone(IG, 47, 60, 7)}, "condition": ["pd_houndoom", "not:pd_climbed"], "flag": "pd_climb_on",
     "cast": [],
     "call": ["(The cave falls quiet. The dragon looks up at the cliff, then back at you.)"],
     "then": "event:paldea_climb"},
]
_add(IG, 44, 58, {"text": "Houndoom", "action": "EVENT", "_look": "mon:229", "no_tag": True,
                  "condition": ["pd_beach", "not:pd_houndoom"],
                  "event": json.loads(json.dumps(__import__("src.world.story_events", fromlist=["EVENTS"]).EVENTS["paldea_houndoom"]))})
for _x, _y in ((47, 63), (48, 63), (46, 58), (45, 62)):   # (the pack, 0142 pm228_1-4)
    _add(IG, _x, _y, {"text": "Houndour", "action": "EVENT", "_look": "mon:228", "no_tag": True,
                      "condition": ["pd_beach", "not:pd_houndoom"], "event": {"lines": ["Houndour: Grrrr...!"]}})
for _t, _pid, _c in (("Koraidon", 1007, "world:paldea_story:scarlet"), ("Miraidon", 1008, "world:paldea_story:violet")):
    _add(IG, 49, 57, _ev(_t, "mon:%d" % _pid, "paldea_climb", ["pd_houndoom", "not:pd_climbed", _c], no_tag=True))
# Nemona at the top (0180): her number, TM032 Swift; Arven and the dragon at the lighthouse (legend 0090 / 0120)
_add(IG, 73, 47, [
    _ev("Nemona", NEMONA, "paldea_swift", ["pd_climbed", "not:pd_swift"]),
    _say("Nemona", "Nemona: Is that Pokemon okay? Someone's over by the lighthouse...", _look=NEMONA,
         condition=["pd_swift", "not:pd_legend"]),
])
IG["scenes"].append(
    {"trigger": {"zone": _zone(IG, 80, 45, 3)}, "condition": ["pd_swift", "not:pd_legend"], "flag": "pd_arven_met",
     "cast": [_cast(IG, "pd_arven.png", (80, 45),
                    ["???: Hey - is that... {legend}? Where did you find it?",
                     "Arven: I'm Arven. I've been looking after it. It's lost its strength - it can't even fight now.",
                     "Arven: But it likes you. Take its Poke Ball. Feed it well, okay? I'll be in Mesagoza."],
                    stay=True, then="event:paldea_legend", leave=[85, 43])]})
_add(IG, 80, 45, _ev("Arven", ARVEN, "paldea_legend", ["pd_swift", "not:pd_legend"]))

# ------------------------------------------------------------------------------ the lighthouse (0185 / 0190) and on
_add(PP, 175, 13, _say("Nemona", "Nemona: Look - from the top you can see Mesagoza! Los Platos is the first town on "
                       "the way. Let's go!", _look=NEMONA, condition=["pd_legend", "not:pd_lp"]))
_add(PP["rooms"]["lighthouse"], 10, 1, _say("Lighthouse", "(From up here the whole of the south of Paldea spreads out. "
                                            "Far to the north, Mesagoza glitters at the edge of the Great Crater.)",
                                            no_tag=True, _look="unseen"))

# --------------------------------------------------------------------------------- Los Platos (0210): the counters
_add(LP, 76, 46, {"text": "Pokemon Center", "action": "HEAL", "_look": NURSE})
_add(LP, 76, 45, {"text": "Shop", "action": "SHOP", "_look": CLERK})
_add(LP, 78, 46, [
    _ev("Nemona", NEMONA, "paldea_lp", ["pd_legend", "not:pd_lp"]),
    _say("Nemona", "Nemona: Mesagoza's up the road - the Academy's right at the top of the town!",
         _look=NEMONA, condition=["pd_lp"]),
])

# ============================================================================== Batch 1 (12-07): to the Treasure Hunt
# Bulbapedia's walkthrough parts 2-3 in our words; people where the file stands them for that event (paldea_geo.json:
# Area One North's battle court by the South Center = Nemona's second battle; the Academy's 0225 Penny and Team Star on
# the landing of the great stairs, 0300 the opening of the Treasure Hunt before the doors, 0305 Nemona at the stairs' top).
# Team Star Grunts and Jacq walk on drawn Gen 5 sheets (12-09, g5_star_grunt_f / _m, g5_jacq; dev/builders/paldea_sv_sheets.py).
GRUNT_F, GRUNT_M, JACQ = "sheet:g5_star_grunt_f.png", "sheet:g5_star_grunt_m.png", "sheet:g5_jacq.png"
PENNY, GEETA = "sheet:pd_penny.png", "sheet:pd_geeta.png"
CLAVELL = [("pd_clavell_%s.png" % s, c) for s, c in SIDES]

# -------------------------------------------------------------- Area One North: Nemona's second battle (Terastal)
AN["scenes"] = [
    {"trigger": {"zone": _zone(AN, 71, 23, 6)}, "condition": ["pd_lp", "not:pd_nemona_2"], "flag": "pd_nemona_2_on",
     "call": ["Nemona: Hey! Wait up!"],
     "cast": [_cast(AN, "pd_nemona.png", (72, 30),
                    ["Nemona: Phew - caught you! Mesagoza's just over that bridge.",
                     "Nemona: But first... I want to see how strong your team's got. Let's battle!"],
                    stay=True, then="event:paldea_nemona_2")]},
]
_add(AN, 72, 30, [
    _ev("Nemona", NEMONA, "paldea_nemona_2", ["pd_lp", "not:pd_nemona_2"]),
    _say("Nemona", "Nemona: Did you see Pawmi shine? That's Terastal! I'll sort out a Tera Orb for you, promise.",
         "Nemona: Go on in - Mesagoza's full of hills and stairs. I'll catch my breath and meet you inside!",
         _look=NEMONA, condition=["pd_nemona_2", "not:pd_mz_welcome"]),
])

# ---------------------------------------------------------------------------- Mesagoza: welcome (inside the gate)
MZ["scenes"] = [
    {"trigger": {"zone": _zone(MZ, 29, 128, 4)}, "condition": ["pd_nemona_2", "not:pd_mz_welcome"], "flag": "pd_mz_welcome",
     "cast": [_cast(MZ, "pd_nemona.png", (29, 136),
                    ["Nemona: Welcome to Mesagoza - the biggest city in Paldea!",
                     "Nemona: People have traded here for ages. Shops, cafes, even a hair salon - it's got everything.",
                     "Nemona: Have a look round! When you're done, meet me in front of the Academy - right at the top!"],
                    leave=[29, 100])]},
]

# ------------------------------------------------- the Academy's stairs: Penny, two Team Star Grunts, the Tera Orb
_add(AC, 47, 100, [
    _say("Penny", "Penny: ...", "Penny: I just want them to leave me alone.", _look=PENNY, condition=["not:pd_star_2"]),
])
_add(AC, 46, 101, [
    _ev("Team Star Grunt", GRUNT_F, "paldea_star_grunt_1", ["pd_nemona_2", "not:pd_star_1"]),
    _say("Team Star Grunt", "Grunt: Ugh. Whatever.", _look=GRUNT_F, condition=["pd_star_1", "not:pd_star_2"]),
])
_add(AC, 48, 101, [
    _say("Team Star Grunt", "Grunt: Oi! Back off, new kid - this is Team Star business!", _look=GRUNT_M,
         condition=["not:pd_tera_orb"]),
    _ev("Team Star Grunt", GRUNT_M, "paldea_star_grunt_2", ["pd_tera_orb", "not:pd_star_2"]),
])
AC["scenes"] = [
    {"trigger": {"zone": _zone(AC, 47, 106, 2)}, "condition": ["pd_nemona_2", "not:pd_star_1"], "flag": "pd_star_seen",
     "call": ["Grunt: C'mon, just join Team Star already! It's way more fun than class!",
              "Penny: N-no... I'm not interested.",
              "Grunt: Huh? Who're you? Wanna get in our way? Fine - let's battle!"],
     "then": "event:paldea_star_grunt_1"},
    {"trigger": {"zone": _zone(AC, 47, 106, 4)}, "condition": ["pd_star_1", "not:pd_tera_orb"], "flag": "pd_star_nemona",
     "cast": [_cast(AC, "pd_nemona.png", (47, 110),
                    ["Nemona: Team Star again?! As student council president I should sort this out myself...",
                     "Nemona: ...but this is the perfect chance for my present!"],
                    stay=True, then="event:paldea_tera_orb")]},
    {"trigger": {"zone": _zone(AC, 47, 106, 4)}, "condition": ["pd_tera_orb", "not:pd_star_2"], "flag": "pd_star_2_on",
     "call": ["Nemona: Send out your partner and Terastallize it - press TERA in the battle!",
              "Grunt: Two of you now? Fine! Bring it!"],
     "then": "event:paldea_star_grunt_2"},
    {"trigger": {"zone": _zone(AC, 47, 106, 6)}, "condition": ["pd_star_2", "not:pd_star_done"], "flag": "pd_star_done",
     "call": ["(The Grunts scramble off down the stairs.)"],
     "cast": [_cast(AC, "pd_nemona.png", (47, 108),
                    ["Nemona: A Pokemon's Tera Type isn't always its usual type, you know. You can use your Tera Orb once in each battle!",
                     "Nemona: Team Star are students who skip class and cause trouble. Even the teachers don't know what "
                     "to do about them..."], stay=True),
              _cast(AC, "pd_penny.png", (47, 100), ["Penny: ...Th-thanks."], leave=[47, 86]),
              {"as": 0, "lines": ["Nemona: She ran off! Come on - the Academy's right at the top!"], "leave": [47, 86]}]},
]

# ---------------------------------------------------- inside: the Entrance Hall (Clavell), Homeroom (Jacq), free time
HALL, HOMEROOM, OFFICE = AC["rooms"]["entrance"], AC["rooms"]["homeroom"], AC["rooms"]["director"]
DORM, CAFE = AC["rooms"]["dorm"], AC["rooms"]["cafeteria"]
HALL["scenes"] = [
    {"trigger": "enter", "condition": ["pd_star_done", "not:pd_hall", c], "flag": "pd_hall",
     "cast": [_here(HALL, "pd_nemona.png", (45, 54),
                    ["Nemona: Welcome to {academy}! You can sign up for classes at the front desk."], stay=True),
              _here(HALL, sh, (47, 53),
                    ["Clavell: Ah, there you are! How was the journey?",
                     "Nemona: Team Star Grunts were picking on a girl at the bottom of the stairs, Director!",
                     "Clavell: Team Star? In town? A girl with an Eevee backpack... that sounds like Penny.",
                     "Clavell: Nemona, please tell Mr. Jacq. And hurry, you two - Homeroom is about to start!"],
                    leave=[47, 45])],
     "room": ["homeroom", 9, 14]}
    for sh, c in CLAVELL]
HOMEROOM["scenes"] = [
    {"trigger": "enter", "condition": ["pd_hall", "not:pd_homeroom"], "flag": "pd_homeroom",
     "cast": [_here(HOMEROOM, JACQ[6:], (14, 6),
                    ["Jacq: Everyone, we have a new classmate! Any questions for our newest student?",
                     "Student: What's your favourite thing about Pokemon?",
                     "Nemona: Ooh, me! What do you want to do here at the Academy?",
                     "Jacq: Wonderful answers. I'm Jacq - your Homeroom teacher, and I teach Biology too.",
                     "Jacq: Take a seat in the second row. ...And that's the bell! Class dismissed."], stay=True),
              _here(HOMEROOM, "pd_nemona.png", (9, 12),
                    ["Nemona: I've got a meeting in the Staff Room. Use the Academy's map by the door to get around!"],
                    leave=[9, 14])]},
]
_add(HOMEROOM, 14, 6, {"text": "Mr. Jacq", "action": "EVENT", "_look": JACQ, "condition": ["pd_homeroom", "not:pd_class_now"], "event": {   # (G2 12-14:
    "world": "paldea_dex", "rewards": "paldea",   #  his Pokedex rewards, Bulbapedia's Jacq page)
    "lines": ["Jacq: Seven subjects, six lessons each - sign up for a class at the front desk whenever you like.",
              "Jacq: Now, let's have a look at your Pokedex!"]}})
# the Staff Room (the office's lower half, as the file's office01): Geeta and Nemona - Victory Road
_add(OFFICE, 6, 15, [_ev("Nemona", NEMONA, "paldea_victory_road", ["pd_homeroom", "not:pd_geeta"]), _say("Nemona", "Nemona: Eight Gyms, then the Champion Assessment. You can do it!", _look=NEMONA,
                         condition=["pd_geeta", "not:pd_professor"])])
OFFICE["scenes"] = [
    {"trigger": {"zone": _zone(OFFICE, 7, 15, 4)}, "condition": ["pd_homeroom", "not:pd_geeta"], "flag": "pd_geeta_on",
     "cast": [_here(OFFICE, "pd_geeta.png", (7, 17),
                    ["???: ...I'll leave it in your hands, then, Nemona."], leave=[7, 19])],
     "then": "event:paldea_victory_road"},
]
# the Cafeteria: Arven, the Herba Mystica - Path of Legends; Cassiopeia's call as you go
_HAS_BOOK = {"any": ["has_item:SCARLET_BOOK", "has_item:VIOLET_BOOK"]}
_add(CAFE, 8, 6, [
    _ev("Arven", ARVEN, "paldea_path_of_legends", ["pd_homeroom", "not:pd_arven_cafe"]),
    _say("Arven", _look=ARVEN, event={"lines": [   # (F12 12-14: your second copy of the book, as in Scarlet - one talk)
        "Arven: Hey - is that the book? Another copy... Funny. I used to read mine every night, looking for my parent in it.",
        "Arven: Now I just read it for the sandwiches they ate on the expedition. Keep that one safe, okay?"], "flag": "pd_ud_book_arven"},
         condition=["pd_arven_cafe", "pd_ud_book_swap", "not:pd_ud_book_arven", _HAS_BOOK]),
    _say("Arven", "Arven: The Titans' lairs are on your map now. Let's find that Herba Mystica.", _look=ARVEN,
         condition=["pd_arven_cafe", {"any": ["not:pd_ud_book_swap", "pd_ud_book_arven", ["not:has_item:SCARLET_BOOK",
                                                                                         "not:has_item:VIOLET_BOOK"]]}]),
])
CAFE["scenes"] = [
    {"trigger": "enter", "condition": ["pd_arven_cafe", "not:pd_cassiopeia_1"], "flag": "pd_cassiopeia_1",
     "call": ["(Your phone rings. Unknown caller...)",
              "???: Hello. You can call me Cassiopeia. I hacked your phone - sorry about that.",
              "Cassiopeia: I hear you've got real potential. Team Star must be stopped... I call it Operation Starfall.",
              "Cassiopeia: I'll be in touch.", "(The call ends.)"]},
]
# the Director's call: everyone's room hears it once Nemona and Arven are done
_PA = {"trigger": "enter", "condition": ["pd_geeta", "pd_arven_cafe", "not:pd_pa"], "flag": "pd_pa",
       "call": ["(Ding-dong! \"Would {player_name} please come to the Director's Office? Thank you.\")"]}
for _rk in ("entrance", "homeroom", "cafeteria", "store", "schoolyard", "dorm"):
    AC["rooms"][_rk].setdefault("scenes", []).append(dict(_PA))
# the Director's Office: a call to the Professor, then Nemona to your dorm
OFFICE["scenes"] += [
    {"trigger": "enter", "condition": ["pd_geeta", "pd_arven_cafe", "not:pd_professor", c], "flag": "pd_professor", "mark": "pd_pa",
     "cast": [_here(OFFICE, sh, (7, 9),
                    ["Clavell: Thank you for coming. A friend of mine wishes to speak with you - one moment.",
                     "(Clavell starts a video call. {professor} appears on the screen.)",
                     "{professor}: So you're the one {legend} chose. Look after it - it's very dear to me.",
                     "{professor}: Come and find me in Area Zero one day. Goodbye for now.",
                     "Clavell: Area Zero, at the heart of the Great Crater... Perhaps that's where the dragon came from.",
                     "Clavell: The Academy is always here for you. Enjoy your time with {legend}."], stay=True),
              _here(OFFICE, "pd_nemona.png", (7, 18),
                    ["Nemona: There you are! Mr. Jacq asked me to show you to your dorm room. Follow me!"])],
     "room": ["dorm", 11, 10]}
    for sh, c in CLAVELL]
_add(OFFICE, 7, 5, [_say("Director Clavell", "Clavell: The Treasure Hunt begins soon. Rest well!",
                         _look="sheet:" + sh, condition=["pd_professor", "not:pd_treasure_hunt", c]) for sh, c in CLAVELL])
# your dorm room: rest three days
DORM["scenes"] = [
    # (F12 12-14: after her Champion battle she walks you back to your room, and says her piece at the door)
    {"trigger": "enter", "condition": ["pd_nemona_dorm", "not:pd_nemona_dorm_talk"], "flag": "pd_nemona_dorm_talk",
     "cast": [_here(DORM, "pd_nemona.png", (10, 10),
                    ["Nemona: Best. Battle. EVER! We're both Champions now - so from here on, we're rivals for real!",
                     "Nemona: Get some rest, okay? I'll come find you for a rematch!"], leave=[11, 10]),
              {"you": [], "lines": ["(You flop onto the bed. Victory Road is done - you're a Champion!)"]}]},
    {"trigger": "enter", "condition": ["pd_professor", "not:pd_rested"], "flag": "pd_dorm_shown",
     "cast": [_here(DORM, "pd_nemona.png", (10, 10),
                    ["Nemona: Here's your room! Rest on your bed so your Pokemon can recover. See you soon!"],
                    leave=[11, 10])]},
    {"trigger": "enter", "condition": ["pd_rested", "not:pd_ceremony_called"], "flag": "pd_ceremony_called",
     "cast": [_here(DORM, "pd_nemona.png", (10, 10),
                    ["Nemona: Morning! Come on - everyone's gathering in front of the Academy. Take the map to the "
                     "Entrance Hall and head out the front doors!"], leave=[11, 10])]},
]
_add(DORM, 4, 5, _ev("Your bed", "unseen", "paldea_dorm_rest", ["pd_professor", "not:pd_rested"], no_tag=True))
# The Entrance Hall's copy of the book (F12 12-14, as in Scarlet - Bulbapedia's Scarlet Book page: on a shelf just right of
# the front doors; its pages in our own words, shortened). Scarlet's Scarlet Book, Violet's Violet Book.
_BOOK_PAGES = ["(The Great Crater of Paldea: the survey team sets out in fine weather. Clouds hide the crater's floor, where "
               "a treasure is said to sleep.)",
               "(Area Zero: plants, land and Pokemon unlike any seen outside. Strange symbols are carved into the ground "
               "where the team rests.)",
               "(Ledges spiral down the crater's walls. Legends say gems or wondrous fruit wait in the depths, with a guardian.)",
               None,
               "(Herba Mystica: herbs that fill you with strength. Wild Pokemon ate the ones the team planted, and grew huge - "
               "Titans.)",
               "(At the very bottom: a cave of shining crystal, so bright it hurts the eyes. Perhaps that light is the guardian.)"]
_MONSTER = {"SCARLET_BOOK": "(Monsters of Area Zero: huge, savage beasts in the lower strata. A photo shows one like a Donphan - "
                            "but far bigger, with great tusks.)",
            "VIOLET_BOOK": "(Monsters of Area Zero: strange, metallic beasts in the lower strata. A photo shows one like a Donphan - "
                           "but made of iron, with treads.)"}
_at_desk(HALL, 50, 55, [_say("Bookshelf", *["(A copy of the %s, on the shelf by the doors.)" % forms_label] +
                             [ln or _MONSTER[_bk] for ln in _BOOK_PAGES], _look="unseen", no_tag=True, condition=[_c])
                        for _bk, forms_label, _c in (("SCARLET_BOOK", "Scarlet Book", "world:paldea_story:scarlet"),
                                                     ("VIOLET_BOOK", "Violet Book", "world:paldea_story:violet"))])

# ----------------------------------------- outside the doors: the Treasure Hunt (0300), Nemona and Arven at the top (0305)
for sh, c in CLAVELL:
    AC["scenes"].append(
        {"trigger": {"zone": _zone(AC, 47, 56, 5)}, "condition": ["pd_rested", "not:pd_ceremony", c], "flag": "pd_ceremony",
         "cast": [_here(AC, sh, (47, 54),
                        ["Clavell: Good morning, students! Today our independent study project begins.",
                         "Clavell: Its theme is... a Treasure Hunt!",
                         "Clavell: Travel Paldea far and wide, and find your own treasure. Deepen what you have learned here.",
                         "Clavell: And do take care near the Great Crater! Off you go!"], stay=True)]})
AC["scenes"].append(
    {"trigger": {"zone": _zone(AC, 47, 88, 4)}, "condition": ["pd_ceremony", "not:pd_treasure_hunt"],
     "flag": "pd_treasure_hunt",
     "cast": [_cast(AC, "pd_nemona.png", (48, 88),
                    ["Nemona: There's no real treasure, you know - it's about seeing everything Paldea has!",
                     "Nemona: Gyms, helping people - things you can't do in a classroom. Start with a Gym! Mark one "
                     "on your map."], stay=True),
              _cast(AC, "pd_arven.png", (44, 86),
                    ["Arven: Hold on. Gyms? I need help with the Titans - the Herba Mystica won't wait."], stay=True),
              {"as": 0, "lines": ["Nemona: Gyms are more important!", "Arven: No way. Titans!"]},
              {"as": 0, "lines": ["(Your phone rings again - Cassiopeia.)",
                                    "Cassiopeia: Team Star has five squads, each with its own base. Beat every boss. "
                                    "I've marked the bases on your map.",
                                    "Cassiopeia: Whether you do it is up to you. Same as the Gyms and the Titans."]},
              {"as": 1, "lines": ["Arven: Find me some Herba Mystica and I'll make you the best sandwich ever.",
                                  "(At the word 'sandwich', {legend} bursts out of its Poke Ball!)",
                                  "Nemona: Huh? I think it wants you to ride on its back!",
                                  "Arven: The nearest Titan's out the east gate."], "leave": [90, 90]},
              {"as": 0, "lines": ["Nemona: The nearest Gym's out the west gate! See you out there!"],
               "leave": [4, 90]}]})

for _m in (AN, MZ, AC, *AC["rooms"].values()):   # (a scene of words alone - "call" and "then" - plays with no one walking in)
    for _sc in _m.get("scenes") or []:
        _sc.setdefault("cast", [])

# Mesagoza's two Centers (W, E): outdoor counters as in Scarlet (no inside), the file's own counter spots
for _m, _g in ((MW, "MESAGOZA_WEST"), (ME, "MESAGOZA_EAST")):
    _pts = {p["name"]: (p["x"], p["y"]) for p in GEO[_g]["points"] if p["kind"] == "counter"}
    _heal = _pts["pos_talk_kaifuku_1"]
    _shop = next(_pts[k] for k in ("pos_talk_shop_1", "pos_talk_shop") if _pts[k] != _heal)
    _add(_m, *_heal, {"text": "Pokemon Center", "action": "HEAL", "_look": NURSE})
    _add(_m, *_shop, {"text": "Shop", "action": "SHOP", "_look": CLERK})

# ---- Batch 2 (paldea-2): the Centers of Area Two (its own and Cortondo's) and Area Three - each nurse's counter spot with
# the nearest clerk's; Katy waits on her court; Cortondo's four houses' people (the file has none: the houses are shut in
# Scarlet - ours, Jordan 12-07)
for _m, _g in ((AT, "AREA_TWO"), (A3, "AREA_THREE"), (AZ, "ARTAZON"), (A4, "AREA_FOUR"), (A5, "AREA_FIVE"),
               (WN, "WEST_ONE_NORTH"), (WS, "WEST_ONE_SOUTH"), (LV, "LEVINCIA"), (ZP, "ZAPAPICO"), (E1, "EAST_ONE"),
               (E2, "EAST_TWO"), (E3, "EAST_THREE"), (CA, "CASCARRAFA"), (PM, "PORTO_MARINADA"), (AD, "ASADO_DESERT"),
               (W2, "WEST_TWO"), (TT, "TAGTREE"), (MD, "MEDALI"), (MV, "MONTENEVERA"), (DZ, "DALIZAPA"), (W3, "WEST_THREE"), (GL, "GLASEADO")) \
               + tuple((_v, _k) for _k, _v in B7.items()) + tuple((_v, _k) for _k, _v in B8.items()):   # (Batch 3: Artazon's, Areas Four / Five, West One's four; Batch 4's)
    _pts = [p for p in GEO[_g]["points"] if p["kind"] == "counter"]
    _heals = [p for p in _pts if p["name"].startswith("pos_talk_kaifuku")]
    for _h in _heals:
        _near = [p for p in _pts if p["name"].startswith("pos_talk_shop") and (p["x"], p["y"]) != (_h["x"], _h["y"])
                 and abs(p["x"] - _h["x"]) + abs(p["y"] - _h["y"]) < 8]
        if not _near:   # (Batch 3: a Center on an outline - Area Four's, West One's south one - its shop spots fell in the
            if _h["name"] != "pos_talk_kaifuku":   # next map's tiles: one nurse, the clerk on the other nurse spot)
                continue
            _near = [p for p in _heals if p is not _h and abs(p["x"] - _h["x"]) + abs(p["y"] - _h["y"]) < 8]
        _s = min(_near, key=lambda p: abs(p["x"] - _h["x"]) + abs(p["y"] - _h["y"]))
        _add(_m, _h["x"], _h["y"], {"text": "Pokemon Center", "action": "HEAL", "_look": NURSE})
        _add(_m, _s["x"], _s["y"], {"text": "Shop", "action": "SHOP", "_look": CLERK})
# ---- Hyper Training (12-14, Jordan via the hub: Bottle Caps work only here, never from the Bag): Montenevera's man with an
# Abomasnow, next to the Pokemon Center (Bulbapedia's Montenevera page; Exp. Candy M x2 on the snow heap near him). The
# file's own pair: tr0860_hunkm and the Pokemon at his side (npc_poke_base), north-east of the Center's counters.
_HT = next((p["x"], p["y"]) for p in GEO["MONTENEVERA"]["people"] if p["name"] == "tr0860_hunkm" and p["y"] < 40)
_HT_MON = next((p["x"], p["y"]) for p in GEO["MONTENEVERA"]["people"] if p["name"] == "npc_poke_base" and p["y"] < 40)
_add(MV, *_HT, {"text": "Hyper Trainer", "action": "EVENT", "_look": "sheet:b2_c64.png",
                "event": {"world": "hyper_training", "region": "PALDEA"}})
_add(MV, *_HT_MON, {"text": "Abomasnow", "action": "EVENT", "_look": "mon:460", "no_tag": True,
                    "event": {"lines": ["Abomasnow: Abooo! (It looks ready for a hard workout.)"]}})
KATY_COURT = next((p["x"], p["y"]) for p in GEO["AREA_TWO"]["points"] if p["name"].startswith("event_npc_gym_mushi"))
# ---- Katy's Gym Test, the olive roll (Jordan 12-07: "Walkable push puzzle"). The course from Scarlet's file
# (paldea_olive_course.json, paldea-2: rows[r][c] is AREA_TWO tile (c0 + c, r0 + r)): the olive is a crate you push a tile
# at a time (dungeon.py "boxes", its picture "box_look"); into the goal basket and it's in. Scarlet's four invisible walls
# round the course become a shut ring; you're let in and out by the Gym staff's pads (sign up at the lobby first). Hurdles,
# nets and the second basket are shut; the trainers' block walls stay shut (what's behind them is the Smoliv's pen). The
# staff puts the olive back at the start if it sticks.
_OC = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "paldea_olive_course.json"), encoding="utf-8"))
_C0, _R0 = _OC["c0"], _OC["r0"]
_COURSE = {(_C0 + c, _R0 + r): ch for r, row in enumerate(_OC["rows"]) for c, ch in enumerate(row) if ch not in " K"}
_SHUT = set("#hXB")
OLIVE_GOAL = sorted(t for t, ch in _COURSE.items() if ch == "G")
OLIVE_START = (110, 270)                     # (paldea-2's spots in AREA_TWO tiles: olive_course_spots_area_two.json)
for (_x, _y), _ch in _COURSE.items():
    AT["art"][_y][_x] = "c" if _ch in _SHUT else "."
OLIVE_RING = sorted({(_x + dx, _y + dy) for (_x, _y) in _COURSE for dx in (-1, 0, 1) for dy in (-1, 0, 1)} - set(_COURSE))
for _x, _y in OLIVE_RING:
    AT["art"][_y][_x] = "c"
OLIVE_STAFF = (113, 276)
OLIVE_LAND = (115, 273)                      # (in: by the start bridge)
OLIVE_EXIT = (117, 276)                      # (out: the course's corner nearest the staff)
_ring = set(OLIVE_RING)
OLIVE_PAD = min(((x, y) for x in range(105, 125) for y in range(270, 285) if AT["art"][y][x] in OPEN and (x, y) not in _ring
                 and abs(x - OLIVE_STAFF[0]) + abs(y - OLIVE_STAFF[1]) > 1
                 and any((x + dx, y + dy) in _ring for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))),
                key=lambda t: abs(t[0] - OLIVE_STAFF[0]) + abs(t[1] - OLIVE_STAFF[1]) * 2)
OLIVE_OUT = min(((x, y) for x in range(105, 125) for y in range(270, 285) if AT["art"][y][x] in OPEN and (x, y) not in _ring
                 and (x, y) != OLIVE_PAD and (x, y) not in _COURSE and abs(x - OLIVE_STAFF[0]) + abs(y - OLIVE_STAFF[1]) > 0),
                key=lambda t: abs(t[0] - OLIVE_PAD[0]) + abs(t[1] - OLIVE_PAD[1]) + (t[1] < OLIVE_PAD[1]))
AT["boxes"] = [list(OLIVE_START)]
AT["box_look"] = "img:tiles/paldea/olive.png"
AT["box_switches"] = [{"on": list(t), "flag": "pd_olive_goal", "gone": True, "lines": [
    "The giant olive rolled into the goal basket!", "Gym Staff: Goal! You've cleared Katy's Gym Test! Katy's waiting on her court."]}
    for t in OLIVE_GOAL]
AT.setdefault("warps", []).extend([
    {"at": list(OLIVE_PAD), "to": list(OLIVE_LAND), "kind": "lift", "lines": ["Gym Staff: Roll the olive into the goal basket. Good luck!"]},
    {"at": list(OLIVE_EXIT), "to": list(OLIVE_OUT), "kind": "lift"}])
AT.setdefault("barred", []).append({"tiles": [list(OLIVE_PAD)], "look": "unseen", "until": {"flag_condition": "pd_katy_signup"},
                                    "lines": ["Gym Staff: The olive course is for Gym challengers. Sign up at the Gym lobby first!"]})
OLIVE_BOX_FLAG = "boxes_PALDEA_AREA_TWO_0"
_add(AT, *OLIVE_STAFF, [
    _say("Gym Staff", "Gym Staff: This is Katy's olive course. Sign up at the Gym lobby to take the test!",
         _look="sheet:kx_gym_guide.png", condition=["not:pd_katy_signup"]),
    {"text": "Gym Staff", "action": "EVENT", "_look": "sheet:kx_gym_guide.png", "condition": ["pd_katy_signup", "not:pd_olive_goal"],
     "event": {"lines": ["Gym Staff: Step on the pad to go onto the course. Push the olive into the goal basket up the hill!",
                         "Gym Staff: Olive stuck? I've put it back at the start for you."], "unset_flags": [OLIVE_BOX_FLAG]}},
    _say("Gym Staff", "Gym Staff: Great rolling! Katy's waiting for you on her court.", _look="sheet:kx_gym_guide.png",
         condition=["pd_olive_goal"])])
_add(AT["rooms"]["gym"], 8, 8, [
    {"text": "Receptionist", "action": "EVENT", "_look": CLERK_M, "condition": ["not:pd_katy_signup"], "event": {
        "lines": ["Receptionist: Welcome to the Cortondo Gym! You're signed up for Katy's Gym Test.",
                  "Receptionist: Roll a giant olive into the goal basket on the course west of town. The Gym staff there will let you on."],
        "flag": "pd_katy_signup"}},
    _say("Receptionist", "Receptionist: Katy's Gym Test is the olive roll, on the course west of town.", _look=CLERK_M,
         condition=["pd_katy_signup"])])
# The course's two Gym Trainers (Scarlet's gym01 trainers: talk to battle, as everywhere in Paldea). Teams as Scarlet's.
for _nm, _sp, _sh, (_x, _y), _tm, _lv, _won in (
        ("Gym Trainer Esmeralda", "b2_ace_trainer_f.png", "kx_ace_f.png", (135, 265), [402], [13],
         "Kricketune and I got rolled right over!"),
        ("Gym Trainer Antonio", "b2_ace_trainer_m.png", "kx_ace_m.png", (127, 251), [48], [13],
         "Bugs, olives... I lost on both counts!")):
    _fl = "pd_katy_" + _nm.split()[-1].lower()
    _add(AT, _x, _y, {"text": _nm, "action": "EVENT", "_look": "sheet:" + _sh, "event": {
        "lines": ["%s: Katy's Gym Test isn't just about olives! Let's battle!" % _nm.split()[-1]], "flag": _fl,
        "battle": {"name": _nm, "class": "GYM_TRAINER", "sprite": _sp, "team": _tm, "levels": _lv, "rewards": {"balls": 1},
                   "dialogue": {"player_won": ["%s: %s" % (_nm.split()[-1], _won)]}},
        "done": ["%s: Push that olive with all you've got!" % _nm.split()[-1]]}})
_add(AT, *KATY_COURT, [
    _say("Katy", "Katy: Welcome to Cortondo! Before we battle, you'll want to try my Gym Test - the olive roll!",
         "Katy: Ask at the Gym lobby to sign up.", _look="sheet:pd_katy.png", condition=["not:pd_olive_goal"]),
    _ev("Katy", "sheet:pd_katy.png", "paldea_katy", ["pd_olive_goal", "not:pd_katy"]),
    _say("Katy", "Katy: You were sweet as pie out there! Good luck at the next Gym!", _look="sheet:pd_katy.png",
         condition=["pd_katy"])])
# ---- Nemona on Katy's court, once you've the Bug Badge (Scarlet's champ events after the first Gym; our words)
AT.setdefault("scenes", []).append(
    {"trigger": {"zone": _zone(AT, *KATY_COURT, 5)}, "condition": ["pd_katy", "not:pd_nemona_katy"], "flag": "pd_nemona_katy",
     "cast": [_cast(AT, "pd_nemona.png", (KATY_COURT[0] + 3, KATY_COURT[1] + 4),
                    ["Nemona: I saw the whole thing from the stands! Your first badge - that was amazing!",
                     "Nemona: Katy's tough, too. Her Teddiursa Terastallizing? I got goosebumps!",
                     "Nemona: Seven more Gyms to go. I can't wait to battle you again once you've got a few more!"],
                    leave=[KATY_COURT[0] + 3, KATY_COURT[1] + 14])]})
def _chase(m, mon, one, two, conds, flag, lines, after, shake=None):
    """A Titan worn down the first time makes off for its den, in front of you, straight over anything (F8 12-12, as in Scarlet);
    then Arven sends you after it."""
    dx, dy = two[0] - one[0], two[1] - one[1]
    k = 3 / max(1, abs(dx), abs(dy))
    at = (one[0] + round(dx * k), one[1] + round(dy * k))
    return {"trigger": {"zone": _zone(m, *one, 7)}, "condition": list(conds), "flag": flag,
            "cast": [dict({"sheet": mon, "from": list(at), "to": list(at), "lines": list(lines), "leave_path": [list(two)]},
                          **({"shake": shake} if shake else {})),
                     _cast(m, "pd_arven.png", (one[0] - 2, one[1] + 2), list(after), leave="back")]}


# ---- The Stony Cliff Titan: Klawf, with Arven (Area Three; Scarlet's nushi_iwa spots). Klawf fights, scuttles up to its
# hideout, eats the Herba Mystica there and fights again stronger (a Titan's aura); Arven feeds the herb to Mabosstiff after.
_KT = {p["name"]: (p["x"], p["y"]) for p in GEO["AREA_THREE"]["points"] if "nushi_iwa" in p["name"]}
KLAWF_ONE, KLAWF_TWO = _KT["nushi_iwa_trigger_in"], _KT["nushi_iwa_fp_1066"]
ARVEN_ONE = _KT["npc_event_nushi_iwa_030_friend"]
A3.setdefault("scenes", []).extend([
    {"trigger": {"zone": _zone(A3, *KLAWF_ONE, 4)}, "condition": ["pd_treasure_hunt", "not:pd_klawf_1"], "flag": "pd_klawf_1_on",
     "cast": [_cast(A3, "pd_arven.png", ARVEN_ONE,
                    ["Arven: There it is - the Stony Cliff Titan. Klawf.",
                     "Arven: The Herba Mystica I need is somewhere up here, and that thing's guarding it.",
                     "Arven: I'm no good at battling. Can you take it on? Watch out - it's huge!"],
                    stay=True, then="event:paldea_klawf_1")]},
    {"trigger": {"zone": _zone(A3, *KLAWF_TWO, 3)}, "condition": ["pd_klawf_1", "not:pd_klawf"], "flag": "pd_klawf_2_on",
     "cast": [_cast(A3, "pd_arven.png", (KLAWF_TWO[0] + 2, KLAWF_TWO[1] + 3),
                    ["Arven: This is its hideout! And look - that's the Herba Mystica!",
                     "Arven: Wait... it's eating it! Klawf's glowing - it's getting even stronger!"],
                    stay=True, then="event:paldea_klawf_2")]},
    _chase(A3, "mon:950", KLAWF_ONE, KLAWF_TWO, ["pd_klawf_1", "not:pd_klawf"], "pd_klawf_run",
           ["(Klawf scuttles away, straight up the cliff face!)"], ["Arven: It's getting away! It went up there - after it!"]),
])
_add(A3, *ARVEN_ONE, [
    _ev("Arven", ARVEN, "paldea_klawf_1", ["pd_treasure_hunt", "not:pd_klawf_1"]),
    _ev("Arven", ARVEN, "paldea_klawf_2", ["pd_klawf_1", "not:pd_klawf"]),
    _say("Arven", "Arven: The den's right behind me. Come on in - I'm making sandwiches!", _look=ARVEN, condition=["pd_klawf", "not:pd_klawf_den"]),
    _say("Arven", "Arven: One Herba Mystica down, four to go. Thanks, seriously.", _look=ARVEN, condition=["pd_klawf"])])
_HOUSE_FOLK = [
    ("kx_woman.png", "Woman", ["Woman: Cortondo's olives are the best in Paldea. Even the Smoliv think so."]),
    ("kx_man_1.png", "Old Man", ["Old Man: I've grown olives on these slopes all my life. The trees are older than I am!"]),
    ("kx_preschooler_f.png", "Girl", ["Girl: Katy bakes the yummiest treats. Her Gym smells like a bakery!"]),
    ("kx_gardener.png", "Gardener", ["Gardener: Rolling a giant olive into a goal - only in Cortondo, eh?"])]
for _i, (_sh, _nm, _ln) in enumerate(_HOUSE_FOLK, 1):
    _rm = AT["rooms"]["house_%d" % _i]
    _w = len(_rm["art"][0])
    _add(_rm, _w // 2, 2, _say(_nm, *_ln, _look="sheet:" + _sh))
# ---- Batch 3 (paldea-2): Artazon's three houses (the file's houses are shut - ours, as Cortondo's) and the sandwich
# shop's counter (talk only: Scarlet's sandwich making is on the skip list)
for _i, (_sh, _nm, _ln) in enumerate([
        ("kx_artist_f.png", "Artist", ["Artist: Brassius made the sculptures all over town. Art you can climb on - how lovely!"]),
        ("kx_man_1.png", "Old Man", ["Old Man: The Sunflora love it here. Artazon's sunflowers face the sun all day long."]),
        ("kx_preschooler_f.png", "Girl", ["Girl: The windmill in the middle of town is the Gym's battle court!"])], 1):
    _rm = AZ["rooms"]["house_%d" % _i]
    _add(_rm, len(_rm["art"][0]) // 2, 2, _say(_nm, *_ln, _look="sheet:" + _sh))
_SW = AZ["rooms"]["sandwich"]
_add(_SW, *_spot(_SW, len(_SW["art"][0]) // 2, 3), {   # (a meal's power: src/world/meals.py, Jordan 12-07)
    "text": "Every Wich Way", "action": "EVENT", "_look": CLERK,
    "event": {"world": "meals", "meal": "sandwich", "shop": "Every Wich Way",
              "lines": ["Clerk: Welcome to Every Wich Way! Every sandwich comes with a little boost for your adventure."]}})
_SW["title"] = "Every Wich Way"   # (the file's own sandwich room is Artazon's Every Wich Way - Bulbapedia's page, G5 12-11)
_SW["shop"] = {"name": "Every Wich Way", "kind": "sandwich", "room": "sandwich"}

# ---- Batch 3 story (12-07). Spots from Scarlet's file (paldea_batch3_spots.json, paldea-2: tiles in the built maps).
_B3 = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "paldea_batch3_spots.json"), encoding="utf-8"))
# Artazon: Brassius's Gym Test, the Sunflora hunt. Sign up at the Gym lobby, find ten Sunflora round town (the file has 30
# spots: every third is used - on the skip list), each falls in behind you (the map's "trail_followers"), then the staff by
# the Gym sends them home and Brassius battles you on the windmill court (Tera Grass Sudowoodo) for the Grass Badge, TM020.
SUNFLORA = [tuple(sp["stand"]) for sp in _B3["ARTAZON"]["sunflora"]][::3][:10]
SUNFLORA_FLAGS = ["pd_sunflora_%d" % i for i in range(1, len(SUNFLORA) + 1)]
BRASSIUS_COURT = tuple(_B3["ARTAZON"]["court"])
SUNFLORA_STAFF = tuple(_B3["ARTAZON"]["gym_staff"])
AZ["trail_followers"] = {"species": 192, "flags": SUNFLORA_FLAGS, "while": ["pd_brassius_signup"], "until": "pd_sunflora_done"}
for _i, ((_x, _y), _fl) in enumerate(zip(SUNFLORA, SUNFLORA_FLAGS), 1):
    _add(AZ, _x, _y, [
        _say("Sunflora", "Sunflora: Flora! (It's soaking up the sun.)", _look="mon:192", no_tag=True,
             condition=["not:pd_brassius_signup"]),
        {"text": "Sunflora", "action": "EVENT", "_look": "mon:192", "no_tag": True, "condition": ["pd_brassius_signup", "not:" + _fl],
         "event": {"lines": ["Sunflora: Flora flora! (It hopped up to follow you!)", "Sunflora found: %d of %d." % (_i, len(SUNFLORA))],
                   "flag": _fl}}])
_add(AZ["rooms"]["gym"], *LOBBY_DESK, [
    {"text": "Receptionist", "action": "EVENT", "_look": CLERK_F, "condition": ["not:pd_brassius_signup"], "event": {
        "lines": ["Receptionist: Welcome to the Artazon Gym! You're signed up for Brassius's Gym Test.",
                  "Receptionist: Ten Sunflora are hiding all over town. Find them all and bring them to the Gym staff outside."],
        "flag": "pd_brassius_signup"}},
    _say("Receptionist", "Receptionist: Find the ten Sunflora round town, then see the Gym staff outside.", _look=CLERK_F,
         condition=["pd_brassius_signup"])])
_add(AZ, *SUNFLORA_STAFF, [
    {"text": "Gym Staff", "action": "EVENT", "_look": "sheet:kx_gym_guide.png", "condition": ["pd_brassius_signup", "not:pd_sunflora_done"],
     "event": {"stages": [{"flag": "pd_sunflora_done", "requires": SUNFLORA_FLAGS, "lines": [
         "Gym Staff: All ten Sunflora! They look so happy following you.",
         "Gym Staff: I'll take them home. Brassius is waiting on the court by the windmill!"]}],
         "done": ["Gym Staff: Brassius's Gym Test: find ten Sunflora hiding round town and bring them back here!"]}},
    _say("Gym Staff", "Gym Staff: Sign up at the Gym lobby to take Brassius's test.", _look="sheet:kx_gym_guide.png",
         condition=["not:pd_brassius_signup"]),
    _say("Gym Staff", "Gym Staff: Brassius is on the court by the windmill. Go show him your art!", _look="sheet:kx_gym_guide.png",
         condition=["pd_sunflora_done"])])
_add(AZ, *BRASSIUS_COURT, [
    _say("Brassius", "Brassius: Ah, a challenger. First, my Gym Test - the Sunflora of Artazon await you.",
         _look="sheet:pd_brassius.png", condition=["not:pd_sunflora_done"]),
    _ev("Brassius", "sheet:pd_brassius.png", "paldea_brassius", ["pd_sunflora_done", "not:pd_brassius"]),
    _say("Brassius", "Brassius: Our battle still inspires me. Go and paint all of Paldea with your Pokemon!",
         _look="sheet:pd_brassius.png", condition=["pd_brassius"])])
# Brassius's court is a wooden stage on stilts with stairs up its south-west corner; the walk grid read the ground under it,
# so you walked (and the camera sat) beneath the stage. Its tiles walk at the stage's own height ("walk_h", from Artazon's
# scene: the deck's top, the stairs' treads); the stage's edge is then a drop the walker won't step off (12-07).
def _raised_deck(m, key, start, box, opened=()):
    import numpy as _npd
    data = _npd.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "assets", "3d", "paldea", "P_%s.npz" % key))
    tris = []
    for i in sorted({k[1:] for k in data.files if k[:1] in ("v", "q") and k[1:].isdigit()}):
        if int(data["k" + i]) != 1:
            continue
        if "v" + i in data.files:
            v = data["v" + i][:, :3].astype("f8")
        else:
            idx = data["x" + i].astype(_npd.int64) if "x" + i in data.files else _npd.cumsum(data["y" + i].astype(_npd.int64))
            st = data["s" + i].astype("f8")
            v = (data["q" + i].astype("f8") * st[3:6] + st[0:3])[idx]
        tris.append(v.reshape(-1, 3, 3))
    T = _npd.concatenate(tris)
    n = _npd.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    T = T[_npd.abs(n[:, 1]) > 0.35 * _npd.maximum(1e-9, _npd.linalg.norm(n, axis=1))]
    x0, y0, x1, y1 = box
    T = T[(T[:, :, 0].max(1) >= x0) & (T[:, :, 0].min(1) <= x1 + 1) & (T[:, :, 2].max(1) >= y0) & (T[:, :, 2].min(1) <= y1 + 1)]

    def tops(x, y):
        a, b, c = T[:, 0, [0, 2]], T[:, 1, [0, 2]], T[:, 2, [0, 2]]
        v0, v1, v2 = c - a, b - a, _npd.array([x + 0.5, y + 0.5]) - a
        d00, d01, d11 = (v0 * v0).sum(1), (v0 * v1).sum(1), (v1 * v1).sum(1)
        d20, d21 = (v2 * v0).sum(1), (v2 * v1).sum(1)
        den = d00 * d11 - d01 * d01
        ok = _npd.abs(den) > 1e-9
        den = _npd.where(ok, den, 1.0)
        u, w = (d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den
        hit = ok & (u >= -1e-3) & (w >= -1e-3) & (u + w <= 1 + 1e-3)
        return sorted(float(t) for t in (T[:, 0, 1] * (1 - u - w) + T[:, 2, 1] * u + T[:, 1, 1] * w)[hit])
    for x, y in opened:
        m["art"][y][x] = "."
    walk = set(OPEN) | {"N", "/"}
    out, seen, todo = {}, {tuple(start)}, [tuple(start)]
    while todo:
        x, y = todo.pop()
        ys = tops(x, y)
        if not ys:
            continue
        top = max(v for v in ys if v <= ys[0] + 2.6)
        if top < ys[0] + 0.25:   # (the ground: the stage stops here)
            continue
        out[(x, y)] = round(top, 3)
        if m["art"][y][x] == "/":   # (the stairs read as a steep face: walked)
            m["art"][y][x] = "."
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if q not in seen and x0 <= q[0] <= x1 and y0 <= q[1] <= y1 and m["art"][q[1]][q[0]] in walk:
                seen.add(q)
                todo.append(q)
    m.setdefault("walk_h", {}).update({"%d,%d" % t: h for t, h in sorted(out.items())})
    return out


ARTAZON_STAGE = _raised_deck(AZ, "ARTAZON", BRASSIUS_COURT, (48, 70, 76, 96), opened=[(58, 91)])
# The Segin base: Team Star's Dark crew. Once Cassiopeia's called, a grunt at either gate starts the Star Barrage (the file's
# first visit: 30 of the base's Pokemon, Lv10-15, ten minutes - wild_walkup.barrage_start, Jordan 12-07 "build them now"),
# then Giacomo comes down and battles you, and his Starmobile (Revavroom, Tera Dark) after.
_BD = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "paldea_star_barrage_dark.json"), encoding="utf-8"))
_lv = next(l for l in _BD["levels"] if l["ajitoDifficultEnum"] == 0)
_rng = __import__("random").Random(20231118)
_bag = [sp["national"] for sp in _BD["species"] for _ in range(sp["slots"])]
SEGIN_POOL = [[_bag.pop(_rng.randrange(len(_bag))), _rng.randint(_lv["minPokemonLv"], _lv["maxPokemonLv"])]
              for _ in range(_lv["clearPokemonNum"])]
SEGIN_BARRAGE = {"count": _lv["clearPokemonNum"], "seconds": 600, "pool": SEGIN_POOL, "flag": "pd_segin_barrage",
                 "win": ["Star Barrage cleared! Every Pokemon in the base is down!", "Grunt: No way... Boss! Boss, they got through!"],
                 "lose": ["Time's up! The base's Pokemon scattered back inside.", "Grunt: Ha! Come back when you're faster!"]}
_SEGIN = _B3["SEGIN_BASE"]
for _g in ("east", "west"):
    _gt = _SEGIN["gates"][_g]
    _add(SB, *_gt["grunts"][0], [
        _say("Team Star Grunt", "Grunt: This is the Segin Squad's base. Team Star business - beat it!", _look="sheet:g5_star_grunt_m.png",
             condition=["not:pd_cassiopeia_1"]),
        {"text": "Team Star Grunt", "action": "EVENT", "_look": "sheet:g5_star_grunt_m.png",
         "condition": ["pd_cassiopeia_1", "not:pd_segin_barrage"], "event": {
             "lines": ["Grunt: You wanna raid our base? Then it's a Star Barrage!",
                       "Grunt: Your team versus 30 of ours - you've got ten minutes. Go!"],
             "barrage": SEGIN_BARRAGE}},
        _say("Team Star Grunt", "Grunt: Our boss... he's really calling it quits?", _look="sheet:g5_star_grunt_m.png",
             condition=["pd_segin_barrage"])])
    _pl = tuple(_gt["player"])
    SB.setdefault("scenes", []).extend([
        {"trigger": {"zone": _zone(SB, *_pl, 6)}, "condition": ["pd_segin_barrage", "not:pd_giacomo_1"], "flag": "pd_giacomo_1_on_" + _g,
         "cast": [_cast(SB, "g5_giacomo.png", (_pl[0] + 4, _pl[1] + 2),
                        ["Giacomo: So you're the one who knocked out my whole crew.",
                         "Giacomo: I'm Giacomo, boss of the Segin Squad. Let's see if you can keep up with the beat."],
                        stay=True, then="event:paldea_giacomo")]},
        {"trigger": {"zone": _zone(SB, *_pl, 6)}, "condition": ["pd_giacomo_1", "not:pd_giacomo"], "flag": "pd_giacomo_2_on_" + _g,
         "cast": [_cast(SB, "g5_giacomo.png", (_pl[0] + 4, _pl[1] + 2),
                        ["Giacomo: The Starmobile's revving up. Final track!"], stay=True, then="event:paldea_starmobile")]}])
# Team Star's bosses again (G4 12-14, Bulbapedia's five boss pages, "Rematch"): once Penny is beaten, each boss battles
# you once a day at their own base - five at Lv 65, the ace at 66, no Starmobile.
STAR_REMATCH = {
    "Giacomo": ([332, 430, 943, 553, 983], [["BULLET-SEED", "SUCKER-PUNCH", "SPIKY-SHIELD", "THUNDER-PUNCH"],
                ["HURRICANE", "DARK-PULSE", "PSYCHIC", "TAILWIND"], ["PLAY-ROUGH", "CRUNCH", "PAYBACK", "ICE-FANG"],
                ["EARTHQUAKE", "CRUNCH", "DRAGON-CLAW", "FIRE-FANG"], ["KOWTOW-CLEAVE", "IRON-HEAD", "SWORDS-DANCE", "STONE-EDGE"]]),
    "Mela": ([324, 839, 229, 59, 936], [["BODY-PRESS", "YAWN", "FLARE-BLITZ", "STONE-EDGE"],
             ["HEAT-CRASH", "ROCK-BLAST", "BODY-PRESS", "EARTHQUAKE"], ["FIRE-BLAST", "DARK-PULSE", "SLUDGE-BOMB", "THUNDER-FANG"],
             ["FLARE-BLITZ", "EXTREME-SPEED", "CLOSE-COMBAT", "OVERHEAT"], ["AURA-SPHERE", "ARMOR-CANNON", "ENERGY-BALL", "PSYCHIC"]]),
    "Atticus": ([435, 89, 691, 748, 966], [["SUCKER-PUNCH", "TOXIC", "VENOSHOCK", "FLAMETHROWER"],
                ["SLUDGE-WAVE", "MINIMIZE", "DRAIN-PUNCH", "ACID-ARMOR"], ["DRAGON-PULSE", "VENOSHOCK", "TOXIC", "PROTECT"],
                ["BANEFUL-BUNKER", "HYDRO-PUMP", "VENOSHOCK", "BLIZZARD"], ["SPIN-OUT", "POISON-JAB", "ZEN-HEADBUTT", "OVERHEAT"]]),
    "Ortega": ([707, 184, 40, 858, 927], [["FLASH-CANNON", "DAZZLING-GLEAM", "REFLECT", "LIGHT-SCREEN"],
               ["AQUA-TAIL", "PLAY-ROUGH", "ICE-PUNCH", "BRICK-BREAK"], ["BODY-SLAM", "PLAY-ROUGH", "FIRE-PUNCH", "THUNDER-PUNCH"],
               ["PSYCHIC", "DAZZLING-GLEAM", "SHADOW-BALL", "MISTY-TERRAIN"], ["CRUNCH", "PLAY-ROUGH", "ICE-FANG", "FIRE-FANG"]]),
    "Eri": ([57, 454, 766, 448, 979], [["GUNK-SHOT", "STOMPING-TANTRUM", "CROSS-CHOP", "ROCK-SLIDE"],
            ["POISON-JAB", "BRICK-BREAK", "SUCKER-PUNCH", "ICE-PUNCH"], ["CLOSE-COMBAT", "GUNK-SHOT", "SEED-BOMB", "EARTHQUAKE"],
            ["DRAGON-PULSE", "AURA-SPHERE", "DARK-PULSE", "EXTREME-SPEED"], ["RAGE-FIST", "CLOSE-COMBAT", "ICE-PUNCH", "GUNK-SHOT"]])}


def _star_rematch(name, after):
    team, moves = STAR_REMATCH[name]
    look = "sheet:g5_%s.png" % name.lower()
    return {"text": name, "action": "EVENT", "_look": look, "condition": [after, "pd_penny"], "event": {
        "lines": ["%s: Back again? The training center's open - and a boss never turns down a challenge." % name],
        "daily": True, "flag": "pd_star_re_" + name.lower(), "heal": True,
        "done": ["%s: That's enough for today. Come back tomorrow and we'll go again." % name],
        "battle": {"name": name, "class": "BOSS", "sprite": name.lower() + ".png", "team": list(team), "levels": [65, 65, 65, 65, 66],
                   "team_moves": [list(m) for m in moves], "is_boss_battle": True, "rewards": {"balls": 3},
                   "dialogue": {"player_won": ["%s: Yeah... you really are the one who took down Team Star." % name]}}}}


_add(SB, *_SEGIN["stage_and_boss"]["giacomo_030"], [
    _ev("Giacomo", "sheet:g5_giacomo.png", "paldea_giacomo", ["pd_segin_barrage", "not:pd_giacomo_1"]),
    _ev("Giacomo", "sheet:g5_giacomo.png", "paldea_starmobile", ["pd_giacomo_1", "not:pd_giacomo"]),
    {"text": "Giacomo", "action": "EVENT", "_look": "sheet:g5_giacomo.png", "condition": ["pd_giacomo", "not:pd_segin_lp"], "event": {
        "lines": ["Giacomo: Hey. You did good in there. Go on - someone's calling you.",
                  "(Your phone buzzes.) Cassiopeia: Well done. Here's 5,000 LP for your trouble."],
        "gift_item": {"lp": 5000}, "flag": "pd_segin_lp"}},   # (Cassiopeia's LP after the base, as in Scarlet: 12-08)
    _star_rematch("Giacomo", "pd_segin_lp"),   # (G4 12-14: once a day after Penny)
    _say("Giacomo", "Giacomo: The Segin Squad's broken up. Guess I'll find a new sound.", _look="sheet:g5_giacomo.png",
         condition=["pd_segin_lp"])])
# The Open Sky Titan: Bombirdier, with Arven (West Province Area One, north; Scarlet's nushi_hiko spots). It fights at the
# cliff, flies up to its nest, eats the Herba Mystica there and fights again stronger. Its rock drops are on the skip list.
_BB = {k: tuple(v["stand"]) for k, v in _B3["WEST_ONE_NORTH"].items()}
BOMBIRDIER_ONE, BOMBIRDIER_TWO = _BB["battle_nushi_point"], _BB["pos_event_nushi_hikou_020"]
ARVEN_SKY = _BB["npc_event_nushi_hikou_030_friend"]
WN.setdefault("scenes", []).extend([
    {"trigger": {"zone": _zone(WN, *BOMBIRDIER_ONE, 4)}, "condition": ["pd_treasure_hunt", "not:pd_bombirdier_1"],
     "flag": "pd_bombirdier_1_on",
     "cast": [_cast(WN, "pd_arven.png", _BB["battle_nushi_start_point"],
                    ["Arven: Up there - that's the Open Sky Titan, Bombirdier!",
                     "Arven: It drops rocks on anyone who gets close to its nest. Careful!",
                     "Arven: There's a Herba Mystica up there, I know it. Can you battle it?"],
                    stay=True, then="event:paldea_bombirdier_1")]},
    {"trigger": {"zone": _zone(WN, *BOMBIRDIER_TWO, 3)}, "condition": ["pd_bombirdier_1", "not:pd_bombirdier"],
     "flag": "pd_bombirdier_2_on",
     "cast": [_cast(WN, "pd_arven.png", ARVEN_SKY,
                    ["Arven: Its nest! And there's the Herba Mystica!",
                     "Arven: Oh no, it's eating it! Bombirdier's glowing - here it comes!"],
                    stay=True, then="event:paldea_bombirdier_2")]},
    _chase(WN, "mon:962", BOMBIRDIER_ONE, BOMBIRDIER_TWO, ["pd_bombirdier_1", "not:pd_bombirdier"], "pd_bombirdier_run",
           ["(Bombirdier spreads its wings and flaps off, up over the cliff!)"],
           ["Arven: It's heading back to its nest! Up the path, quick!"]),
])
# (its rocks, on the way up: they come bouncing down past you. F8 12-12 - Scarlet's keep rolling, to be dodged: SKIPPED)
for _i, (_rx, _ry) in enumerate(((152, 446), (151, 431))):   # (in the gully that climbs to it)
    WN["scenes"].append({
        "trigger": {"zone": _zone(WN, _rx, _ry, 6)}, "condition": ["pd_treasure_hunt", "not:pd_bombirdier_1"],
        "flag": "pd_bombirdier_rocks_%d" % (_i + 1), "shake": 500,
        "cast": [{"sheet": "Object boulder.png", "from": [_rx + _bx, _ry - 8], "path": [[_rx + _bx, _ry + 9]],   # (right past you: F10 - they stopped short and were gone)
                  "concurrent": _bx > -2,
                  "lines": ["(Rocks! Something up there is dropping them down the mountain!)"] if _bx == -2 and not _i else []}
                 for _bx in (-2, 2)]})
_add(WN, *ARVEN_SKY, [
    _ev("Arven", ARVEN, "paldea_bombirdier_2", ["pd_bombirdier_1", "not:pd_bombirdier"]),
    _say("Arven", "Arven: Its den's right there in the rock. Come on in - picnic time!", _look=ARVEN,
         condition=["pd_bombirdier", "not:pd_bombirdier_den"]),   # (F13 tip 4: the den, its picnic)
    _say("Arven", "Arven: Two Herba Mystica down. Mabosstiff's getting stronger every day - thanks.", _look=ARVEN,
         condition=["pd_bombirdier"])])

# ---- Batch 4 story (12-07): Iono's Gym Test in Levincia, on her livestream (the map's "stream", stream_overlay.py). Scarlet's
# file (paldea2/batch4/IONO_STREAM.md): three rounds of finding "Mr. Walksabout" (Director Clavell in disguise) in a crowd,
# each round somewhere else in town; after rounds 1 and 2 one of her fans battles you. Here you walk the crowd and talk to
# him (the file points a cursor at a camera feed). The crowd Pokemon have no species in the file - ours, Electric types of
# the area; his disguise sheet and the round-3 boat (he stands on the quay below the bridge) are on the skip list.
_B4 = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "paldea_batch4_spots.json"), encoding="utf-8"))
_IO = _B4["LEVINCIA"]
IONO_COURT = tuple(_IO["iono"]["stand"])
WALKSABOUT = [("sheet:" + sh, [c]) for sh, c in CLAVELL]   # (Clavell in disguise: their own sheet, by version - Jordan 12-09)
WALKSABOUT_FLAGS = ["pd_walksabout_1", "pd_walksabout_2", "pd_walksabout_3"]
_CROWD = {"childf": "kx_lass", "infantf": "kx_lass", "youthm": "kx_teenager", "youthf": "kx_beauty", "adultm": "kx_man_1",
          "adultf": "kx_woman", "middlem": "kx_man_2", "middlef": "kx_woman_1", "ol": "kx_lady", "backpacker": "pd_backpacker",
          "s_youthm": "kx_schoolboy", "s_youthf": "kx_schoolgirl"}
_DECOYS = [172, 179, 403, 940, 938, 921]   # (Pichu, Mareep, Shinx, Wattrel, Tadbulb, Pawmi)
_NOPE = ["Iono: Bzzt! That's not him. Look again!", "Iono: Nope, wrong person! Chat's laughing at you!",
         "Iono: Not him! Mr. Walksabout's still hiding somewhere close."]
_ROUND_ON = [["pd_iono_signup", "not:pd_walksabout_1"], ["pd_walksabout_1", "not:pd_walksabout_2"],
             ["pd_walksabout_2", "not:pd_walksabout_3"]]
for _r, _on in enumerate(_ROUND_ON):
    _rd = _IO["rounds"]["round_%d" % (_r + 1)]
    for _j, _pp in enumerate(_rd["people"]):
        _sh = _CROWD.get(_pp["look"].split("_", 1)[1], "kx_man")
        _add(LV, *_pp["stand"], [_say("Passerby", "Passerby: Oh! Am I on Iono's stream?", _NOPE[_j % 3],
                                      _look="sheet:%s.png" % _sh, no_tag=True, condition=list(_on))])
    for _j, _pk in enumerate(_rd["pokemon"]):
        _sp = _DECOYS[(_j + _r * 2) % len(_DECOYS)]
        _add(LV, *_pk["stand"], [_say("Pokemon", "(It's someone's Pokemon, enjoying the crowd.)", _NOPE[(_j + 1) % 3],
                                      _look="mon:%d" % _sp, no_tag=True, condition=list(_on))])
    _wk = _rd["walksabout"]["stand"]
    if _r < 2:
        _add(LV, *_wk, [_ev("Passerby", _lk, "paldea_iono_fan_%d" % (_r + 1), _on + _lc, no_tag=True) for _lk, _lc in WALKSABOUT])
    else:
        _add(LV, *_wk, [{"text": "Passerby", "action": "EVENT", "_look": _lk, "no_tag": True, "condition": _on + _lc,
                         "event": {"lines": ["Mr. Walksabout: Well spotted! Down here by the water, too.",
                                             "Mr. Walksabout: Good luck finding your treasure!",
                                             "Iono: That's all three! My subscriber count's soaring!",
                                             "Iono: Head back to the Gym lobby, and then it's you and me on the court!"],
                                   "flag": "pd_walksabout_3"}} for _lk, _lc in WALKSABOUT])
_add(LV["rooms"]["gym"], *LOBBY_GUEST, [   # (Nemona's battle at the third Gym: she comes to the lobby before Iono's test, 12-08)
    _ev("Nemona", NEMONA, "paldea_nemona_3", NEMONA_3 + ["not:pd_iono"]),
    _say("Nemona", "Nemona: Go get that Electric Badge! I'll be cheering on the stream!", _look=NEMONA,
         condition=["pd_nemona_3", "not:pd_iono"])])
LV["stream"] = {
    "while": ["pd_iono_signup"], "until": "pd_iono_test", "title": "Iono's Hide-and-Seek!", "host": "Iono",
    "host_sprite": "iono.png", "flags": WALKSABOUT_FLAGS, "need": 3,
    "hints": ["Round 1: he's in the plaza outside the Gym. Find the gentleman trying very hard to look ordinary!",
              "Round 2: scene change! He's in the crowd by the Pokemon Center up north.",
              "Round 3: the battle court on the bridge. He's not on the court... try down by the water!"],
    "chat": [["ZapFan", "IONO!! hi from Mesagoza"], ["mareep_mom", "where is he where is he"],
             ["voltz", "check the guy by the fountain lol"], ["LevinciaLad", "first time watching, this is great"],
             ["bellibolt4ever", "he's always so well hidden"], ["kilowatt", "challenger looks nervous haha"],
             ["NoodleCat", "Iono your hair is amazing today"], ["Spark_77", "chat stop giving hints!!"]],
    "found_chat": [["ZapFan", "FOUND HIM"], ["voltz", "no way, so fast!"], ["kilowatt", "GG challenger"]],
    "done": "All found! Go back to the Gym lobby for the real battle."}
_add(LV["rooms"]["gym"], *LOBBY_DESK, [
    _say("Receptionist", "Receptionist: Welcome to the Levincia Gym! Oh - your friend over there's been waiting for you.",
         _look=CLERK_M, condition=NEMONA_3 + ["not:pd_iono_signup"]),   # (Nemona's third-Gym battle first, 12-08)
    {"text": "Receptionist", "action": "EVENT", "_look": CLERK_M, "condition": [_no_nemona(NEMONA_3), "not:pd_iono_signup"], "event": {
        "lines": ["Receptionist: Welcome to the Levincia Gym! Your Gym Test stars on one of Iono's live streams.",
                  "Receptionist: Find Mr. Walksabout hiding in the crowd, three times, to win her viewers over.",
                  "Receptionist: Iono's waiting on the battle court on the bridge to go live - or look for him yourself outside!"],
        "flag": "pd_iono_signup"}},
    {"text": "Receptionist", "action": "EVENT", "_look": CLERK_M, "condition": ["pd_iono_signup", "not:pd_iono_test"],
     "event": {"stages": [{"flag": "pd_iono_test", "requires": WALKSABOUT_FLAGS, "lines": [
         "Receptionist: Congratulations, you've passed the Gym Test! The viewers loved it.",
         "Receptionist: Iono's waiting for you on the battle court on the bridge."]}],
         "done": ["Receptionist: Find Mr. Walksabout three times on Iono's stream, then come back here."]}},
    _say("Receptionist", "Receptionist: Iono's on the battle court on the bridge. Good luck!", _look=CLERK_M,
         condition=["pd_iono_test"])])
_add(LV, *IONO_COURT, [
    _say("Iono", "Iono: Hiya! Wanna battle me? Sign up at the Gym lobby and pass my stream test first!",
         _look="sheet:pd_iono.png", condition=["not:pd_iono_signup"]),
    {"text": "Iono", "action": "EVENT", "_look": "sheet:pd_iono.png", "condition": ["pd_iono_signup", "not:pd_walksabout_3"],
     "event": {"world": "iono_hunt",   # (her stream's camera and a cursor: src/world/iono_hunt.py, F10 12-13)
               "lines": ["Iono: What's up, it's your streamer Iono! Today our challenger goes looking for Mr. Walksabout!",
                         "Iono: Keep your eyes on the camera, and pick him out of the crowd!"]}},
    _say("Iono", "Iono: What a stream! Check in at the Gym lobby, then it's you and me!", _look="sheet:pd_iono.png",
         condition=["pd_walksabout_3", "not:pd_iono_test"]),
    _ev("Iono", "sheet:pd_iono.png", "paldea_iono", ["pd_iono_test", "not:pd_iono"]),
    _say("Iono", "Iono: That battle got SO many views! Come back anytime, okay?", _look="sheet:pd_iono.png",
         condition=["pd_iono"])])
# The Schedar base: Team Star's Fire crew (East Province Area Three's own map, Jordan 12-07). Once Cassiopeia's called, a
# grunt at either gate starts the Star Barrage (the file's first visit: 30 of the base's Pokemon, Lv15-20, ten minutes),
# then Mela comes out and battles you, and her Starmobile (Revavroom, Tera Fire) after - TM038 Flame Charge.
_BF = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "paldea_star_barrage_fire.json"), encoding="utf-8"))
_lvf = next(l for l in _BF["levels"] if l["ajitoDifficultEnum"] == 0)
_rng = __import__("random").Random(20231119)
_bag = [sp["national"] for sp in _BF["species"] for _ in range(sp["slots"])]
SCHEDAR_POOL = [[_bag.pop(_rng.randrange(len(_bag))), _rng.randint(_lvf["minPokemonLv"], _lvf["maxPokemonLv"])]
                for _ in range(_lvf["clearPokemonNum"])]
SCHEDAR_BARRAGE = {"count": _lvf["clearPokemonNum"], "seconds": 600, "pool": SCHEDAR_POOL, "flag": "pd_schedar_barrage",
                   "win": ["Star Barrage cleared! Every Pokemon in the base is down!", "Grunt: Boss Mela's gonna be furious..."],
                   "lose": ["Time's up! The base's Pokemon scattered back inside.", "Grunt: Too slow! Come back with more fire!"]}
_SCH = {k: tuple(v["stand"]) for k, v in _B4["SCHEDAR_BASE"].items() if v["stand"] and v["map"] == "SCHEDAR_BASE"}
MELA_SPOT = _SCH["event_npc_ajito_honoo_030_honoo_boss"]
for _g, (_gr, _pl) in enumerate(((_SCH["event_npc_ajito_honoo_010_sitappa_d"], _SCH["event_pos_ajito_honoo_010_player"]),
                                 (_SCH["event_npc_ajito_honoo_010_sitappa_d2"], _SCH["event_pos_ajito_honoo_010_player2"]))):
    _add(SC, *_gr, [
        _say("Team Star Grunt", "Grunt: This is the Schedar Squad's base. Get lost before you get burned!", _look="sheet:g5_star_grunt_f.png",
             condition=["not:pd_cassiopeia_1"]),
        {"text": "Team Star Grunt", "action": "EVENT", "_look": "sheet:g5_star_grunt_f.png",
         "condition": ["pd_cassiopeia_1", "not:pd_schedar_barrage"], "event": {
             "lines": ["Grunt: You're here to raid us? Then it's a Star Barrage!",
                       "Grunt: Your team versus 30 of ours - ten minutes on the clock. Go!"],
             "barrage": SCHEDAR_BARRAGE}},
        _say("Team Star Grunt", "Grunt: Boss Mela lost? ...Wow.", _look="sheet:g5_star_grunt_f.png", condition=["pd_schedar_barrage"])])
_MP = _SCH["event_pos_ajito_honoo_030_player"]
SC.setdefault("scenes", []).extend([
    {"trigger": {"zone": _zone(SC, *_MP, 6)}, "condition": ["pd_schedar_barrage", "not:pd_mela_1"], "flag": "pd_mela_1_on",
     "cast": [_cast(SC, "g5_mela.png", MELA_SPOT,
                    ["Mela: So you're the one who torched my whole crew.",
                     "Mela: I'm Mela, boss of the Schedar Squad. Let's see if you can handle real fire!"],
                    stay=True, then="event:paldea_mela")]},
    {"trigger": {"zone": _zone(SC, *_MP, 6)}, "condition": ["pd_mela_1", "not:pd_mela"], "flag": "pd_mela_2_on",
     "cast": [_cast(SC, "g5_mela.png", MELA_SPOT, ["Mela: Starmobile, full throttle!"], stay=True,
                    then="event:paldea_schedar_starmobile")]}])
_add(SC, *MELA_SPOT, [
    _ev("Mela", "sheet:g5_mela.png", "paldea_mela", ["pd_schedar_barrage", "not:pd_mela_1"]),
    _ev("Mela", "sheet:g5_mela.png", "paldea_schedar_starmobile", ["pd_mela_1", "not:pd_mela"]),
    {"text": "Mela", "action": "EVENT", "_look": "sheet:g5_mela.png", "condition": ["pd_mela", "not:pd_schedar_lp"], "event": {
        "lines": ["Mela: Your phone's going off. Better answer it.",
                  "(Your phone buzzes.) Cassiopeia: Well done. Here's 6,000 LP for your trouble."],
        "gift_item": {"lp": 6000}, "flag": "pd_schedar_lp"}},   # (Cassiopeia's LP after the base, as in Scarlet: 12-08)
    _star_rematch("Mela", "pd_schedar_lp"),   # (G4 12-14: once a day after Penny)
    _say("Mela", "Mela: The Schedar Squad's finished. I'll... figure out what's next.", _look="sheet:g5_mela.png",
         condition=["pd_schedar_lp"])])
# The Lurking Steel Titan: Orthworm, with Arven (East Province Area Three; Scarlet's nushi_hagane spots). It fights in the
# valley, tunnels off to its den, eats the Herba Mystica there and fights again stronger.
_OW = {k: tuple(v["stand"]) for k, v in _B4["EAST_THREE"].items() if v["stand"]}
ORTHWORM_ONE, ORTHWORM_TWO = _OW["nushi_first_battle_point"], _OW["nushi_hagane_fp_1048_020"]
ARVEN_STEEL = _OW["npc_event_nushi_hagane_030_friend"]
E3.setdefault("scenes", []).extend([
    {"trigger": {"zone": _zone(E3, *ORTHWORM_ONE, 4)}, "condition": ["pd_treasure_hunt", "not:pd_orthworm_1"],
     "flag": "pd_orthworm_1_on",
     "cast": [_cast(E3, "pd_arven.png", _OW["nushi_hagane_trigger_in"],
                    ["Arven: There - something huge just moved under the sand!",
                     "Arven: That's the Lurking Steel Titan, Orthworm. Here it comes!"],
                    stay=True, then="event:paldea_orthworm_1")]},
    {"trigger": {"zone": _zone(E3, *ORTHWORM_TWO, 3)}, "condition": ["pd_orthworm_1", "not:pd_orthworm"],
     "flag": "pd_orthworm_2_on",
     "cast": [_cast(E3, "pd_arven.png", ARVEN_STEEL,
                    ["Arven: Its den - and a Herba Mystica!",
                     "Arven: It's eating it! Orthworm's glowing - get ready!"],
                    stay=True, then="event:paldea_orthworm_2")]},
    _chase(E3, "mon:968", ORTHWORM_ONE, ORTHWORM_TWO, ["pd_orthworm_1", "not:pd_orthworm"], "pd_orthworm_run",
           ["(The ground heaves - Orthworm tunnels off under the sand!)"],
           ["Arven: It's digging its way northeast. Follow the rumbling!"], shake=900),
])
_add(E3, *ARVEN_STEEL, [
    _ev("Arven", ARVEN, "paldea_orthworm_2", ["pd_orthworm_1", "not:pd_orthworm"]),
    _say("Arven", "Arven: Its den's just behind me. Come on in - picnic time!", _look=ARVEN,
         condition=["pd_orthworm", "not:pd_orthworm_den"]),   # (F13 tip 4: the den, its picnic)
    _say("Arven", "Arven: Three Herba Mystica. Mabosstiff's tail is wagging again!", _look=ARVEN,
         condition=["pd_orthworm"])])
# ---- F13 tip 4 (12-13): the Titans' dens. Every a_wNN_nushi room in Scarlet is the one shared cave, a_com_nushi01, with
# its picnic set: Arven makes the Herba Mystica sandwich for Mabosstiff there after each Titan. Its mouth is the file's
# ground_un_nushi_entrance01 - on the cliff by Bombirdier's nest and at Orthworm's second fight (paldea_import ROOMS).
# Shut till the Titan's beaten; the first time in, the picnic.
def _titan_den(_key, _m, _out, _beat, _herb, _lines, _after):
    """The den's door, shut till the Titan's beaten, its room and the picnic the first time in."""
    _used = set("".join("".join(r) for r in _m["art"])) | set(_m["buildings"])
    _d = _door_of(_out, _key)
    _door(_m, *_d, "den", "den", iter(c for c in "ZYWXVU" if c not in _used))
    _r = _room(_key)
    _r["title"] = "%s's den" % _herb
    _m.setdefault("rooms", {})["den"] = _r
    _m.setdefault("labels", {})["den"] = "Titan's den"   # (its name over the mouth: some face away from you)
    _m.setdefault("barred", []).append({"tiles": [list(_d)], "until": {"condition": [_beat]}, "look": "unseen",
                                        "lines": ["(A cave mouth. %s is still about - deal with the Titan first.)" % _herb]})
    _ex, _ey = GEO[_key]["entry"]
    _r.setdefault("scenes", []).append(
        {"trigger": {"zone": _zone(_r, _ex, _ey - 2, 2)}, "condition": [_beat, "not:%s_den" % _beat], "flag": "%s_den" % _beat,
         "cast": [_here(_r, "pd_arven.png", (13, 14), list(_lines), stay=True)]})
    _add(_r, 16, 15, _say("Mabosstiff", "(Mabosstiff wags its tail.)", _look="mon:943", no_tag=True, condition=[_beat]))
    _add(_r, 13, 14, _say("Arven", _after, _look=ARVEN, condition=["%s_den" % _beat]))


for _key, _m, _out, _beat, _herb in (
        ("OPEN_SKY_DEN", WN, "WEST_ONE_NORTH", "pd_bombirdier", "Bombirdier"),
        ("ORTHWORM_DEN", E3, "EAST_THREE", "pd_orthworm", "Orthworm")):
    _titan_den(_key, _m, _out, _beat, _herb,
               ["Arven: This is where %s was hiding the Herba Mystica." % _herb,
                "Arven: Perfect spot for a picnic. Hang on - sandwich coming right up!",
                "(Arven slices bread, piles on the Herba Mystica and passes the sandwich to Mabosstiff.)",
                "Arven: There you go, buddy. Eat up.",
                "(Mabosstiff munches it down. Its eyes are a little brighter.)",
                "Arven: ...Thanks. Really. I couldn't have got this far on my own."],
               "Arven: Mabosstiff's getting its strength back, bit by bit. Let's head out when you're ready.")
# (G14 12-15, Jordan: the other three dens, the same shared cave at their own mouths in Scarlet's file)
_titan_den("KLAWF_DEN", A3, "AREA_THREE", "pd_klawf", "Klawf",
           ["Arven: So this is Klawf's hideout. And there's plenty of Sweet Herba Mystica left!",
            "Arven: Sit down, sit down. You did the fighting, so I'll do the cooking.",
            "(Arven slices bread, piles on the Herba Mystica and passes the first sandwich to Mabosstiff.)",
            "Arven: Come on, bud... just one bite. Please.",
            "(Mabosstiff sniffs at it, then eats it, very slowly. One ear twitches.)",
            "Arven: Did you see that?! It ate the whole thing! ...The book was right. We have to find the rest!"],
           "Arven: First time it's finished a meal in ages. Thanks to you.")
# ---- Batch 5 story (12-07): Kofu's Gym Test, the Navi base, the Quaking Earth Titan. Spots: Scarlet's file (paldea2/batch5/
# batch5_spots.json, world metres -> each map's tiles). Kofu runs off to Porto Marinada's auction without his wallet; the
# lobby asks you to take it to him. At the market he has his Gym Trainer battle you, then gives you $50,000 to win the
# legendary Hoenn wakame - our auction is a short sum: each bid must beat the last and stay within the $50,000 (you keep
# the change, as in Scarlet). Then Kofu's on Cascarrafa's court. Not built (skip list): gym_mizu_020_other (761, 3111),
# the file's other spot for Kofu on West Two's road; the court's watching crowd; the base's drink machines and Clive.


def _w5(key, x, n):
    ox, on = GEO[key]["origin"]
    return int((x - ox) / 2), int((on - n) / 2)


KOFU = "sheet:pd_kofu.png"
_KOFU_PM = _w5("PORTO_MARINADA", 473, 3062)
_AUCTION_AT = _w5("PORTO_MARINADA", 505, 3067)
KOFU_COURT = _w5("CASCARRAFA", 1465, 2913)
KOFU_AUCTION = {"purse": 50000, "flag": "pd_kofu_auction", "lot": "legendary Hoenn wakame",
                "start": 10000, "raises": [5000, 10000], "large_rate": 0.3,   # (Scarlet's auction table, F10 12-13)
                "bidders": [{"name": "Woman", "budget": 2.5}, {"name": "Gentleman", "budget": 4.0}],
                "won": ["Kofu: You got it! Bellissimo! Now back to Cascarrafa - I'll meet you on the court!"]}
_add(CA["rooms"]["gym"], *LOBBY_DESK, [
    {"text": "Receptionist", "action": "EVENT", "_look": CLERK_F, "condition": ["not:pd_kofu_wallet"], "event": {
        "lines": ["Receptionist: Oh no - Kofu just ran off to the auction in Porto Marinada, and he forgot his wallet!",
                  "Receptionist: Could you take it to him? That's where his Gym Test is anyway.",
                  "You got Kofu's Wallet!"],
        "flag": "pd_kofu_wallet"}},
    _say("Receptionist", "Receptionist: Kofu's at the market in Porto Marinada, down the coast to the west.", _look=CLERK_F,
         condition=["pd_kofu_wallet", "not:pd_kofu_test"]),
    _say("Receptionist", "Receptionist: Kofu's back! He's waiting for you on the battle court.", _look=CLERK_F,
         condition=["pd_kofu_test", "not:pd_kofu"]),
    _say("Receptionist", "Receptionist: Congratulations on the Water Badge!", _look=CLERK_F, condition=["pd_kofu"])])
_add(PM, *_KOFU_PM, [
    _say("Kofu", "Kofu: Where's my wallet... the auction's about to start!", _look=KOFU, condition=["not:pd_kofu_wallet"]),
    _ev("Kofu", KOFU, "paldea_kofu_hugo", ["pd_kofu_wallet", "not:pd_kofu_hugo"]),
    _say("Kofu", "Kofu: Here's $50,000. Win me that wakame at the auction - the stall right there!", _look=KOFU,
         condition=["pd_kofu_hugo", "not:pd_kofu_auction"]),
    {"text": "Kofu", "action": "EVENT", "_look": KOFU, "condition": ["pd_kofu_auction", "not:pd_kofu_test"], "event": {
        "lines": ["Kofu: With this wakame, my broth will be the stuff of legends!",
                  "Kofu: Back to Cascarrafa - I'll be waiting on the battle court!"], "flag": "pd_kofu_test"}}])
_add(PM, *_AUCTION_AT, [
    _say("Auctioneer", "Auctioneer: Today's big lot: legendary wakame, all the way from Hoenn!", _look="sheet:kx_man_2.png",
         condition=["not:pd_kofu_hugo"]),
    {"text": "Auctioneer", "action": "EVENT", "_look": "sheet:kx_man_2.png", "condition": ["pd_kofu_hugo", "not:pd_kofu_auction"],
     "event": {"world": "paldea_story", "auction": KOFU_AUCTION,
               "lines": ["Auctioneer: Bidding's open for the legendary Hoenn wakame!"]}},
    _say("Auctioneer", "Auctioneer: Thanks for bidding! Pass Kofu's Gym Test and you're a regular here.", _look="sheet:kx_man_2.png",
         condition=["pd_kofu_auction", "not:pd_kofu_test"]),
    # (G5 12-14: after the Gym Test the market's auctions run every day - src/world/paldea_auction.py, Bulbapedia's
    #  "Porto Marinada Market" tables; venue 1 here, 2 and 3 at the booths either side - their spots are ours)
    {"text": "Auctioneer", "action": "EVENT", "_look": "sheet:kx_man_2.png", "condition": ["pd_kofu_test"],
     "event": {"world": "paldea_auction", "venue": 1}}])
for _vn, _vdx, _vlook in ((2, 3, "sheet:kx_woman_1.png"), (3, -3, "sheet:kx_man_1.png")):
    _add(PM, _AUCTION_AT[0] + _vdx, _AUCTION_AT[1], [
        _say("Auctioneer", "Auctioneer: The auctions here are for regulars. Kofu's Gym Test is the way in.", _look=_vlook,
             condition=["not:pd_kofu_test"]),
        {"text": "Auctioneer", "action": "EVENT", "_look": _vlook, "condition": ["pd_kofu_test"],
         "event": {"world": "paldea_auction", "venue": _vn}}])
# (Sign-off 7, Jordan 12-15: the fourth auction, the legends' own items; and Atticus's stall at the side - in Scarlet once Team Star's
#  stories and The Indigo Disk are told - selling ninja suits: src/world/paldea_ninja.py. Their spots are ours.)
_add(PM, _AUCTION_AT[0] + 6, _AUCTION_AT[1], [
    _say("Auctioneer", "Auctioneer: The auctions here are for regulars. Kofu's Gym Test is the way in.", _look="sheet:kx_man_2.png",
         condition=["not:pd_kofu_test"]),
    {"text": "Auctioneer", "action": "EVENT", "_look": "sheet:kx_man_2.png", "condition": ["pd_kofu_test"],
     "event": {"world": "paldea_auction", "venue": 4}}])
_add(PM, _AUCTION_AT[0] + 10, _AUCTION_AT[1] + 2, {"text": "Atticus", "action": "EVENT", "_look": "sheet:g5_atticus.png",
                                                  "condition": ["pd_atticus", "pd_ud_done"],
                                                  "event": {"world": "paldea_ninja", "lines": []}})
_add(CA, *KOFU_COURT, [
    _ev("Kofu", KOFU, "paldea_kofu", ["pd_kofu_test", "not:pd_kofu"]),
    _say("Kofu", "Kofu: What a feast of a battle! Come back hungry anytime.", _look=KOFU, condition=["pd_kofu"])])
# The Navi base: Team Star's Poison crew (its own map, its only way in the gate onto Tagtree). Once Cassiopeia's called,
# Atticus's friend Youssef battles you at the gate; then a grunt starts the Star Barrage (the file's first visit), and
# Atticus comes out - three Pokemon, then his Starmobile (Revavroom, Tera Poison) for TM102 Gunk Shot.
_BP = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "paldea_star_barrage_poison.json"), encoding="utf-8"))
_lvp = next(l for l in _BP["levels"] if l["ajitoDifficultEnum"] == 0)
_rng = __import__("random").Random(20231120)
_bag = [sp["national"] for sp in _BP["species"] for _ in range(sp["slots"])]
NAVI_POOL = [[_bag.pop(_rng.randrange(len(_bag))), _rng.randint(_lvp["minPokemonLv"], _lvp["maxPokemonLv"])]
             for _ in range(_lvp["clearPokemonNum"])]
NAVI_BARRAGE = {"count": _lvp["clearPokemonNum"], "seconds": 600, "pool": NAVI_POOL, "flag": "pd_navi_barrage",
                "win": ["Star Barrage cleared! Every Pokemon in the base is down!", "Grunt: Boss Atticus won't like this..."],
                "lose": ["Time's up! The base's Pokemon scattered back inside.", "Grunt: Too slow! Come back when you're ready."]}
NAVI_GATE = _w5("NAVI_BASE", 3182, 3248)
NAVI_GRUNT = _w5("NAVI_BASE", 3186, 3254)
ATTICUS_SPOT = _w5("NAVI_BASE", 3118, 3202)
_add(NB, *NAVI_GATE, [
    _say("Youssef", "Youssef: This is the Navi Squad's base. Atticus doesn't want visitors.", _look="sheet:@student_youssef",
         condition=["not:pd_cassiopeia_1"]),
    _ev("Youssef", "sheet:@student_youssef", "paldea_youssef", ["pd_cassiopeia_1", "not:pd_youssef"]),
    _say("Youssef", "Youssef: Atticus... I hope he's okay.", _look="sheet:@student_youssef", condition=["pd_youssef"])])
_add(NB, *NAVI_GRUNT, [
    _say("Team Star Grunt", "Grunt: Get past Youssef first, if you can!", _look="sheet:g5_star_grunt_m.png", condition=["not:pd_youssef"]),
    {"text": "Team Star Grunt", "action": "EVENT", "_look": "sheet:g5_star_grunt_m.png",
     "condition": ["pd_youssef", "not:pd_navi_barrage"], "event": {
         "lines": ["Grunt: So you want to raid the Navi Squad? Then it's a Star Barrage!",
                   "Grunt: Your team versus 30 of ours - ten minutes on the clock. Go!"],
         "barrage": NAVI_BARRAGE}},
    _say("Team Star Grunt", "Grunt: Boss Atticus lost? ...No way.", _look="sheet:g5_star_grunt_m.png", condition=["pd_navi_barrage"])])
NB.setdefault("scenes", []).extend([
    {"trigger": {"zone": _zone(NB, *_spot(NB, *ATTICUS_SPOT), 6)}, "condition": ["pd_navi_barrage", "not:pd_atticus_1"],
     "flag": "pd_atticus_1_on",
     "cast": [_cast(NB, "g5_atticus.png", ATTICUS_SPOT,
                    ["Atticus: So, the one who scattered my crew like petals in the wind.",
                     "Atticus: I am Atticus, boss of the Navi Squad. Let our battle be a poem!"],
                    stay=True, then="event:paldea_atticus")]},
    {"trigger": {"zone": _zone(NB, *_spot(NB, *ATTICUS_SPOT), 6)}, "condition": ["pd_atticus_1", "not:pd_atticus"],
     "flag": "pd_atticus_2_on",
     "cast": [_cast(NB, "g5_atticus.png", ATTICUS_SPOT, ["Atticus: Starmobile, sing your poison song!"], stay=True,
                    then="event:paldea_navi_starmobile")]}])
_add(NB, *ATTICUS_SPOT, [
    _ev("Atticus", "sheet:g5_atticus.png", "paldea_atticus", ["pd_navi_barrage", "not:pd_atticus_1"]),
    _ev("Atticus", "sheet:g5_atticus.png", "paldea_navi_starmobile", ["pd_atticus_1", "not:pd_atticus"]),
    {"text": "Atticus", "action": "EVENT", "_look": "sheet:g5_atticus.png", "condition": ["pd_atticus", "not:pd_navi_lp"], "event": {
        "lines": ["Youssef: Atticus... thank you. Team Star drove the bullies out. You helped us when no one else would.",
                  "Atticus: Our boss, who formed Team Star, has vanished. We guard the bases till they return - though none of us has met them.",
                  "(Your phone buzzes.) Cassiopeia: Well done. Here's 7,000 LP for your trouble.",
                  "Cassiopeia: Operation Starfall's real goal is Team Star's boss. Take down every base, and they'll show themselves.",
                  "Penny: Um... h-hi. Cassiopeia asked me to bring you some supplies. ...Wah! Your Pokemon popped out!",
                  "Penny: Taking down the boss matters to me too. ...Bye."],
        "gift_item": {"lp": 7000}, "flag": "pd_navi_lp"}},   # (Cassiopeia's LP after the base, as in Scarlet: 12-08)
    _star_rematch("Atticus", "pd_navi_lp"),   # (G4 12-14: once a day after Penny)
    _say("Atticus", "Atticus: The Navi Squad's verse is done. Yet a new one may begin.", _look="sheet:g5_atticus.png",
         condition=["pd_navi_lp"])])
# The Quaking Earth Titan (Asado Desert; Scarlet's nushi_jimen spots): Great Tusk in Scarlet, Iron Treads in Violet, by
# the side you picked. It fights by the trigger, breaks through the rock wall to its den, eats the Herba Mystica there and
# fights again stronger, with Arven.
TUSK_ONE = _w5("ASADO_DESERT", 646, 2839)
_TUSK_IN = _w5("ASADO_DESERT", 659, 2856)
TUSK_DEN = _w5("ASADO_DESERT", 544, 2736)
ARVEN_GROUND = _w5("ASADO_DESERT", 555, 2743)
for _side, _cond in SIDES:
    _ek = "paldea_great_tusk_" if _side == "scarlet" else "paldea_iron_treads_"
    _nm = "Great Tusk" if _side == "scarlet" else "Iron Treads"
    AD.setdefault("scenes", []).extend([
        {"trigger": {"zone": _zone(AD, *_spot(AD, *TUSK_ONE), 4)}, "condition": ["pd_treasure_hunt", "not:pd_tusk_1", _cond],
         "flag": "pd_tusk_1_on_" + _side,
         "cast": [_cast(AD, "pd_arven.png", _TUSK_IN,
                        ["Arven: Feel that rumbling? Something big's charging across the sand!",
                         "Arven: That's the Quaking Earth Titan, %s. Here it comes!" % _nm],
                        stay=True, then="event:" + _ek + "1")]},
        {"trigger": {"zone": _zone(AD, *_spot(AD, *TUSK_DEN), 3)}, "condition": ["pd_tusk_1", "not:pd_tusk", _cond],
         "flag": "pd_tusk_2_on_" + _side,
         "cast": [_cast(AD, "pd_arven.png", ARVEN_GROUND,
                        ["Arven: Its den's through the broken wall - and there's the Herba Mystica!",
                         "Arven: It's eating it! Here it comes again - stronger!"],
                        stay=True, then="event:" + _ek + "2")]},
        _chase(AD, "mon:984" if _side == "scarlet" else "mon:990", _spot(AD, *TUSK_ONE), _spot(AD, *TUSK_DEN),
               ["pd_tusk_1", "not:pd_tusk", _cond], "pd_tusk_run_" + _side,
               ["(%s turns and charges off across the desert - CRASH! - straight through a wall of rock!)" % _nm],
               ["Arven: Did you see that? It smashed right through! Its den must be behind that wall. Southwest - come on!"], shake=900)])
_add(AD, *ARVEN_GROUND, [
    _ev("Arven", ARVEN, "paldea_great_tusk_2", ["pd_tusk_1", "not:pd_tusk", "world:paldea_story:scarlet"]),
    _ev("Arven", ARVEN, "paldea_iron_treads_2", ["pd_tusk_1", "not:pd_tusk", "world:paldea_story:violet"]),
    _say("Arven", "Arven: The den's just over there, in the rock. Come in out of the sun - picnic time!", _look=ARVEN,
         condition=["pd_tusk", "not:pd_tusk_den"]),
    _say("Arven", "Arven: Four Herba Mystica! Mabosstiff's almost back to its old self.", _look=ARVEN, condition=["pd_tusk"])])
_titan_den("QUAKING_DEN", AD, "ASADO_DESERT", "pd_tusk", "The Titan",   # (G14: Great Tusk's, or Iron Treads')
           ["Arven: Phew. Out of the sun at last! And here it is - Sour Herba Mystica.",
            "Arven: I've been saving some good ham for this. Give me two minutes!",
            "(Arven slices bread, piles on the Herba Mystica and passes the sandwich to Mabosstiff.)",
            "(Mabosstiff gulps it down, then gets up on its own four feet and gives a hoarse bark!)",
            "Arven: You... you barked! I haven't heard that since - ha! Good dog. GOOD dog!",
            "Arven: One more. Just one more herb, and it'll be its old self again."],
           "Arven: It stood up all by itself! One more herb to go.")
# ---- Batch 1 content (paldea-2)
# Scarlet's own trainers, item balls and hidden items, from paldea_content.json (kanto_handoff/paldea_rom_tools/
# paldea_content.py: the world_trainer / world_item / c01_item scenes, trdata, common/trmsg and the hidden-item stream).
# Scarlet's trainers battle only when talked to (no eye contact - Elian says so), so these are talk-to battles that
# stand facing as in the file. Prize money is the engine's class rate (the file's own rates are in the json).
_CONTENT = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "paldea_content.json"),
                          encoding="utf-8"))
_BY_GEO = {"AREA_TWO": AT, "AREA_THREE": A3, "AREA_ONE_EAST": AE, "CABO_POCO": CP, "POCO_PATH": PP, "INLET_GROTTO": IG, "AREA_ONE_ROAD": AR, "LOS_PLATOS": LP, "AREA_ONE_NORTH": AN, "MESAGOZA_PLAZA": MZ,
           "MESAGOZA_WEST": MW, "MESAGOZA_EAST": ME, "ACADEMY": AC, "ARTAZON": AZ, "SEGIN_BASE": SB, "AREA_FOUR": A4,
           "AREA_FIVE": A5, "WEST_ONE_NORTH": WN, "WEST_ONE_SOUTH": WS, "LEVINCIA": LV, "ZAPAPICO": ZP, "SCHEDAR_BASE": SC,
           "EAST_ONE": E1, "EAST_TWO": E2, "EAST_THREE": E3, "CASCARRAFA": CA, "PORTO_MARINADA": PM, "NAVI_BASE": NB,
           "ASADO_DESERT": AD, "WEST_TWO": W2, "TAGTREE": TT, "MEDALI": MD, "MONTENEVERA": MV, "DALIZAPA": DZ, "WEST_THREE": W3, "GLASEADO": GL,
           **B7, **B8, **B9, **B11}
for _t in _CONTENT["trainers"]:
    _m = _BY_GEO[_t["map"]]
    _x, _y = _spot(_m, _t["x"], _t["y"])
    _fl = "pd_tr_" + _t["id"]
    _l = _t["lines"]
    _add(_m, _x, _y, {"text": _t["name"], "action": "EVENT", "_look": "sheet:%s.png" % _t["sheet"],
                      "event": {"lines": ["%s: %s" % (_t["name"], _l["start"])], "flag": _fl, "battle": {
                          "name": _t["name"], "class": _t["class"], "sprite": _t["sprite"] + ".png", "team": _t["team"],
                          "levels": _t["levels"], "rewards": {"balls": 1},
                          "dialogue": {"player_won": ["%s: %s" % (_t["name"], _l["lose"])]}},
                          "done": ["%s: %s" % (_t["name"], _l["after"])]}})
    _m.setdefault("moves", {})["%d,%d" % (_x, _y)] = {"m": "face", "d": _t["face"]}
# The League rep at the South Province Center (Area One North's counter): four of the area's trainers -> TM082
_REP_FOR = ("area01_trainer_deliverer", "area01_trainer_tanpan_1", "area01_trainer_sch_girl", "area01_trainer_mountain_1")
_REP_NAMES = ", ".join(t["name"] for i in _REP_FOR for t in _CONTENT["trainers"] if t["id"] == i)
_add(AN, 83, 27, {"text": "Pokemon Center", "action": "HEAL", "_look": NURSE})   # (the stand by Mesagoza's south gate: the file's
_add(AN, 84, 27, {"text": "Shop", "action": "SHOP", "_look": CLERK})   #  pokecen_woman and shop_man; F14 12-12, found by paldea_centers)
_add(AN, 82, 27, {"text": "League Rep", "action": "EVENT", "_look": "sheet:kx_clerk.png", "event": {
    "lines": ["League Rep: You beat the Trainers around here - %s! For the Pokemon League, take this TM!" % _REP_NAMES],
    "requires": ["pd_tr_" + i for i in _REP_FOR],
    "fail": ["League Rep: I'm with the Pokemon League. Battle the Trainers around this area - %s." % _REP_NAMES,
             "League Rep: Beat all four and come see me for a reward!"],
    "gift_item": {"TM082": 1}, "flag": "pd_rep_south1",
    "done": ["League Rep: Keep battling Trainers all over Paldea - every area has a rep like me!"]}})
for _b in _CONTENT["balls"]:
    _gift = {"balls": _b["num"]} if _b["item"] == "POKE_BALLS" else {_b["item"]: _b["num"]}
    _nm = _b["name"] if _b["num"] == 1 else "%s x%d" % (_b["name"], _b["num"])
    if _b["src"] in ("itemball_area24_3",):   # (12-15: the file's on the water's own face, no land within 50 tiles: surfed to)
        _wet(_BY_GEO[_b["map"]], _b["x"], _b["y"])
        _at_desk(_BY_GEO[_b["map"]], _b["x"], _b["y"], {
            "text": "Item ball", "action": "EVENT", "no_tag": True, "_look": BALL, "flag_condition": "not " + _b["flag"],
            "event": {"lines": ["You found %s!" % _nm.replace("é", "e")], "gift_item": _gift, "flag": _b["flag"]}})
        continue
    _ball(_BY_GEO[_b["map"]], _b["x"], _b["y"], _b["flag"], _gift, _nm.replace("é", "e"))
# The file's three balls of materials (the reader skips them: no item of ours has these names; sign-off 12-15), into the
# materials case (src/world/paldea_lp.py) the way a roaming Gimmighoul's coins go.
for _mk, _x, _y, _mat, _n in (("MESAGOZA_EAST", 94, 184, "Gimmighoul Coin", 15), ("WEST_THREE", 282, 223, "Murkrow Bauble", 1),
                              ("DALIZAPA", 247, 114, "Meditite Sweat", 1)):
    _fl = "pd_mat_" + _mk.lower()
    _add(_BY_GEO[_mk], _x, _y, {"text": "Item ball", "action": "EVENT", "no_tag": True, "_look": BALL, "flag_condition": "not " + _fl,
                                "event": {"world": "paldea_others", "material": _mat, "n": _n, "flag": _fl}})
# Nemona's house drew flat: four floor tiles by the side walls (row 2) have no floor triangles under their middles,
# so the live scene's "covers" test failed. Shut them and the whole house is drawn in Scarlet's 3D.
_NH = CP["rooms"]["nemona_house"]
HOUSE_IN = {_k: _shut_outside(_k, CP["rooms"][_r]) for _k, _r in (("CABO_POCO_HOUSE", "home"), ("NEMONA_HOUSE", "nemona_house"))}   # (12-17)
for _x, _y in ((1, 2), (2, 2), (3, 2), (28, 2)):
    if _NH["art"][_y][_x] == ".":
        _NH["art"][_y][_x] = "c"
for _h in _CONTENT["hidden"]:
    _hide(_BY_GEO[_h["map"]], _h, _BY_GEO)

# ---- Shops (paldea-2 12-07; Jordan's rule via region-paldea): cosmetic shops shut; restaurants, cafes, bakeries and the
# item shops open, each door into its kind's one shared room from the file - sandwich shops, cafes and bakeries into
# a_com_sandwich01 (Artazon's), restaurants into a_t06_g10 (Medali's Treasure Eatery), Sure Cans, Aquiesta, Chansey
# Supply and Delibird Presents into a_sch_shop01 (the Academy store) - each with its own name and clerk (the room's
# "shop": name, kind; the clerk runs region-paldea's meals event, {"world": "meals", "meal": kind}). Churros stands, crepe and ice-cream carts:
# counters outdoors. Doors the file doesn't place stay shut (dev/paldea/SKIPPED_TO_VERIFY.md). Data: paldea_shops.json.
_SHOPS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "paldea_shops.json"), encoding="utf-8"))
_TOWN_MAPS = {"MESAGOZA": ("MESAGOZA_PLAZA", "MESAGOZA_WEST", "MESAGOZA_EAST", "ACADEMY"),   # (ACADEMY: its part of the city holds three fronts)
              "CORTONDO": ("AREA_TWO",),
              "ARTAZON": ("ARTAZON",), "LEVINCIA": ("LEVINCIA",), "ZAPAPICO": ("ZAPAPICO",),
              "CASCARRAFA": ("CASCARRAFA",), "MEDALI": ("MEDALI",), "MONTENEVERA": ("MONTENEVERA",),
              "ALFORNADA": ("ALFORNADA",)}
_CLERK_AT = {"sandwich": (11, 3), "eatery": (12, 30), "store": (8, 2)}   # (behind each room's counter)
_SHOP_LINES = {"sandwich": "Clerk: Welcome to {name}! Take a seat - what can I get you?",
               "eatery": "Waiter: Welcome to {name}! A table for one? Right this way.",
               "store": "Clerk: Welcome to {name}! Have a look around."}


def _tile_at(key, x, n):
    ox, on = GEO[key]["origin"]
    return int((x - ox) / 2), int((on - n) / 2)


def _shop_map(town, x, n, r=3):
    """The town's map whose own open tiles lie nearest the spot (Mesagoza is three maps)."""
    best = None
    for key in _TOWN_MAPS[town]:
        tx, ty = _tile_at(key, x, n)
        rows = GEO[key]["rows"]
        near = sum(1 for yy in range(ty - r, ty + r + 1) for xx in range(tx - r, tx + r + 1)
                   if 0 <= yy < len(rows) and 0 <= xx < len(rows[0]) and rows[yy][xx] in OPEN)
        if near and (best is None or near > best[0]):
            best = (near, key, tx, ty)
    return best[1:] if best else None


def _door_tile(m, tx, ty, r=3):
    """A shut tile by the spot with open ground beside it (the shop's front), nearest first; or None."""
    art = m["art"]
    H, W = len(art), len(art[0])
    got = []
    for yy in range(ty - r, ty + r + 1):
        for xx in range(tx - r, tx + r + 1):
            if 0 < yy < H - 1 and 0 < xx < W - 1 and art[yy][xx] == "c" and \
                    any(art[yy + b][xx + a] in OPEN for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0))):
                got.append(((xx - tx) ** 2 + (yy - ty) ** 2, xx, yy))
    return min(got)[1:] if got else None


def _shop_room(kind, out_xy):
    g = _SHOPS["rooms"][kind]
    rm = _base(g, room=True)
    art = rm["art"]
    ex, ey = GEO[g].get("entry") or (GEO[g]["doors"][0]["x"], GEO[g]["doors"][0]["y"])
    vx, vy = max(((x, y) for y in range(len(art)) for x in range(len(art[0])) if art[y][x] in OPEN and abs(x - ex) <= 1),
                 key=lambda t: (t[1], -abs(t[0] - ex)))   # (the way out: the lowest open tile at the entrance)
    art[vy][vx] = "v"
    rm["exits"]["v"] = "OUT:%d,%d" % out_xy
    return rm


def _meal_clerk(name, kind, line):
    """A food counter: region-paldea's meals (src/world/meals.py), each chain's own menu (Scarlet's)."""
    meal = kind.lower()
    return {"text": name, "action": "EVENT", "_look": CLERK,
            "event": {"world": "meals", "meal": meal, "shop": name, "lines": [line]}}


# The item stores' shelves (Bulbapedia's Delibird Presents / Chansey Supply pages, 12-07): "ITEM@n" from n badges,
# "@post" after the League (mart.py). Delibird Presents: the same balls and goods at every branch, battle items by city;
# Chansey Supply the same everywhere. Items our game doesn't have, and the phone cases, are left off (STOCK_LEFT_OFF; skip
# list). Sure Cans and Aquiesta sell only sandwich ingredients (G9 12-15: their shelves, src/world/paldea_sandwich.py).
def _item_key(n):   # (not _k: later loops at the top of this file use _k as their key, and _stock runs after)
    import re as _re
    return _re.sub(r"[^A-Z0-9]+", "_", n.upper().replace("'", "").replace(".", "").replace("É", "E")).strip("_")


def _shelf(spec):
    out = []
    for part in spec.split(";"):
        name, _, need = part.strip().partition("@")
        out.append((name.strip(), need.strip()))
    return out


_DELIBIRD_ALL = _shelf("Poke Ball; Great Ball@1; Ultra Ball@5; Heal Ball; Net Ball@3; Repeat Ball@3; Nest Ball@3; Luxury Ball@4; "
                       "Dive Ball@5; Quick Ball@6; Dusk Ball@7; Timer Ball@8; Bottle Cap@6; Fire Stone@3; Thunder Stone@3; "
                       "Leaf Stone@3; Water Stone@3; Linking Cord@3; Sweet Apple@3; Tart Apple@3; Red Nectar@3; Yellow Nectar@3; Pink Nectar@3; "
                       "Purple Nectar@3; Smoke Ball; Soothe Bell; Everstone; Power Weight; Power Bracer; Power Belt; Power Lens; "
                       "Power Band; Power Anklet")
_DELIBIRD_CITY = {
    "MESAGOZA": _shelf("Miracle Seed; Charcoal; Mystic Water; Silk Scarf; Sharp Beak; Silver Powder; Muscle Band; Wise Glasses; "
                       "Punching Glove@4; Expert Belt@4; Focus Band; Focus Sash@4; Choice Band@post; Choice Specs@post; "
                       "Choice Scarf@4; Life Orb@post; Ability Shield; Clear Amulet@4; Rocky Helmet@4; Eviolite@post; "
                       "Assault Vest@post; Quick Claw; Razor Claw@4; Grip Claw@4; King's Rock@4; Weakness Policy@post; "
                       "Blunder Policy@post; Throat Spray@4; Destiny Knot@4"),
    "LEVINCIA": _shelf("Soft Sand; Black Glasses; Black Belt; Never-Melt Ice; Twisted Spoon; Metal Coat; Loaded Dice; Shell Bell; "
                       "Metronome; Scope Lens; Wide Lens; Zoom Lens@4; Safety Goggles@4; Protective Pads@4; Heavy-Duty Boots@4; "
                       "Covert Cloak; Red Card@post; Eject Button; Eject Pack@4; Adrenaline Orb@4; Room Service@post; "
                       "Iron Ball@post; Toxic Orb@post; Flame Orb@post; Lagging Tail@post; Black Sludge@4; Sticky Barb@post; "
                       "Ring Target@post; Binding Band@4"),
    "CASCARRAFA": _shelf("Magnet; Hard Stone; Poison Barb; Spell Tag; Dragon Fang; Normal Gem; Leftovers@4; Big Root; "
                         "Bright Powder@post; Light Clay; Utility Umbrella@4; Terrain Extender@post; Air Balloon@4; Shed Shell; "
                         "White Herb@4; Mental Herb@4; Power Herb@post; Mirror Herb; Absorb Bulb@4; Cell Battery@4; "
                         "Luminous Moss@4; Snowball@4; Heat Rock@4; Damp Rock@4; Smooth Rock@4; Icy Rock@4; Electric Seed@post; "
                         "Psychic Seed@post; Misty Seed@post; Grassy Seed@post")}
_CHANSEY = _shelf("X Attack; X Defense; X Sp. Atk; X Sp. Def; X Speed; X Accuracy; Dire Hit; Guard Spec.; Energy Powder; "
                  "Energy Root; Heal Powder; Revival Herb; HP Up@3; Protein@3; Iron@3; Calcium@3; Zinc@3; Carbos@3; PP Up@post; "
                  "Ability Capsule@post; " + "; ".join("%s Mint@6" % m for m in (
                      "Serious", "Lonely", "Adamant", "Naughty", "Brave", "Bold", "Impish", "Lax", "Relaxed", "Modest", "Mild",
                      "Rash", "Quiet", "Calm", "Gentle", "Careful", "Sassy", "Timid", "Hasty", "Jolly", "Naive")))
_RENAME = {"POKE_BALL": "POKE_BALLS"}
_PRICE = {'Poke Ball': None, 'Great Ball': 600, 'Ultra Ball': 800, 'Heal Ball': 300, 'Net Ball': 1000, 'Repeat Ball': 1000, 'Nest Ball': 1000, 'Luxury Ball': 3000, 'Dive Ball': 1000, 'Quick Ball': 1000, 'Dusk Ball': 1000, 'Timer Ball': 1000, 'Bottle Cap': 20000, 'Fire Stone': 3000, 'Thunder Stone': 3000, 'Leaf Stone': 3000, 'Water Stone': 3000, 'Sweet Apple': 2200, 'Tart Apple': 2200, 'Red Nectar': 300, 'Yellow Nectar': 300, 'Pink Nectar': 300, 'Purple Nectar': 300, 'Smoke Ball': 5000, 'Soothe Bell': 5000, 'Everstone': 3000, 'Power Weight': 10000, 'Power Bracer': 10000, 'Power Belt': 10000, 'Power Lens': 10000, 'Power Band': 10000, 'Power Anklet': 10000, 'Miracle Seed': 3000, 'Charcoal': 3000, 'Mystic Water': 3000, 'Silk Scarf': 3000, 'Sharp Beak': 3000, 'Silver Powder': 3000, 'Muscle Band': 8000, 'Wise Glasses': 8000, 'Punching Glove': 15000, 'Expert Belt': 30000, 'Focus Band': 10000, 'Focus Sash': 50000, 'Choice Band': 100000, 'Choice Specs': 100000, 'Choice Scarf': 100000, 'Life Orb': 50000, 'Ability Shield': 20000, 'Clear Amulet': 30000, 'Rocky Helmet': 50000, 'Eviolite': 50000, 'Assault Vest': 50000, 'Quick Claw': 8000, 'Razor Claw': 15000, 'Grip Claw': 10000, "King's Rock": 10000, 'Weakness Policy': 50000, 'Blunder Policy': 30000, 'Throat Spray': 20000, 'Destiny Knot': 20000, 'Soft Sand': 3000, 'Black Glasses': 3000, 'Black Belt': 3000, 'Never-Melt Ice': 3000, 'Twisted Spoon': 3000, 'Metal Coat': 3000, 'Loaded Dice': 20000, 'Shell Bell': 20000, 'Metronome': 15000, 'Scope Lens': 15000, 'Wide Lens': 20000, 'Zoom Lens': 10000, 'Safety Goggles': 20000, 'Protective Pads': 15000, 'Heavy-Duty Boots': 20000, 'Covert Cloak': 20000, 'Red Card': 30000, 'Eject Button': 30000, 'Eject Pack': 30000, 'Adrenaline Orb': 5000, 'Room Service': 20000, 'Iron Ball': 20000, 'Toxic Orb': 15000, 'Flame Orb': 15000, 'Lagging Tail': 20000, 'Black Sludge': 10000, 'Sticky Barb': 10000, 'Ring Target': 10000, 'Binding Band': 20000, 'Magnet': 3000, 'Hard Stone': 3000, 'Poison Barb': 3000, 'Spell Tag': 3000, 'Dragon Fang': 3000, 'Normal Gem': 15000, 'Leftovers': 20000, 'Big Root': 10000, 'Bright Powder': 30000, 'Light Clay': 20000, 'Utility Umbrella': 15000, 'Terrain Extender': 15000, 'Air Balloon': 15000, 'Shed Shell': 20000, 'White Herb': 20000, 'Mental Herb': 10000, 'Power Herb': 30000, 'Mirror Herb': 30000, 'Absorb Bulb': 5000, 'Cell Battery': 5000, 'Luminous Moss': 5000, 'Snowball': 5000, 'Heat Rock': 8000, 'Damp Rock': 8000, 'Smooth Rock': 8000, 'Icy Rock': 8000, 'Electric Seed': 30000, 'Psychic Seed': 30000, 'Misty Seed': 20000, 'Grassy Seed': 20000, 'X Attack': 1000, 'X Defense': 2000, 'X Sp. Atk': 1000, 'X Sp. Def': 2000, 'X Speed': 1000, 'X Accuracy': 1000, 'Dire Hit': 1000, 'Guard Spec.': 1500, 'Energy Powder': 500, 'Energy Root': 1200, 'Heal Powder': 300, 'Revival Herb': 2800, 'HP Up': 10000, 'Protein': 10000, 'Iron': 10000, 'Calcium': 10000, 'Zinc': 10000, 'Carbos': 10000, 'PP Up': 10000, 'Ability Capsule': 100000}   # (Bulbapedia's prices, sources/paldea; Mints $20,000)
STOCK_LEFT_OFF = set()


def _stock(shelf):
    from src.pokemon import items as _it
    out = []
    for name, need in shelf:
        key = _RENAME.get(_item_key(name), _item_key(name))
        # (the Linking Cord isn't Scarlet's: our stand-in for trading, on every region's shelf with the stones - without it
        #  Paldea had no Golem or Conkeldurr, 12-17)
        if key != "LINKING_CORD" and not _it.known(key) and _it.price(key) is None:   # (the evolution stones: priced, in the stone case)
            STOCK_LEFT_OFF.add(name)
            continue
        cost = 20000 if name.endswith(" Mint") else _PRICE.get(name)
        out.append(key + ("@" + need if need else "") + ("$%d" % cost if cost else ""))
    return out


def _store_clerk(s, line):
    """An item store's counter: its own shelves (Delibird Presents, Chansey Supply), or the ingredient shops' talk."""
    if s["name"] == "Delibird Presents":
        shelf = _DELIBIRD_ALL + _DELIBIRD_CITY.get(s["town"], _DELIBIRD_CITY["MESAGOZA"])
    elif s["name"] == "Chansey Supply":
        shelf = _CHANSEY
    else:   # (Sure Cans, Aquiesta: Bulbapedia's ingredients and prices - sandwiches at a picnic, G9 12-15)
        return _ingredient_clerk(s["name"], line + " Our shelves are all picnic ingredients - perfect for sandwiches!")
    return {"text": s["name"], "action": "EVENT", "_look": CLERK, "event": {"lines": [line], "stock": _stock(shelf)}}


def _ingredient_clerk(name, line):
    """A shelf of sandwich ingredients (src/world/paldea_sandwich.py stock: Bulbapedia's shops and prices)."""
    from src.world import paldea_sandwich as _sw
    return {"text": name, "action": "EVENT", "_look": CLERK,
            "event": {"lines": [line], "stock": ["%s$%d" % (k, pr) for k, pr in _sw.stock(name)]}}


SHOPS_OPENED, SHOPS_SKIPPED = [], []
_used = {}
for _s in _SHOPS["doors"]:
    _hit = _shop_map(_s["town"], *_s["at"]) or _shop_map(_s["town"], *_s["at"], r=6)   # (a front set back off the street)
    if not _hit:
        SHOPS_SKIPPED.append((_s["name"], _s["at"], "no map tile"))
        continue
    _key, _tx, _ty = _hit
    _m = _BY_GEO[_key]
    if any(abs(d["x"] - _tx) <= 2 and abs(d["y"] - _ty) <= 2 for d in GEO[_key]["doors"]) or \
            any(abs(a - _tx) <= 2 and abs(b - _ty) <= 2 for a, b in _used.get(_key, [])):   # (a door built already: Artazon's
        SHOPS_SKIPPED.append((_s["name"], _s["at"], "a door there already"))           #  sandwich shop, Mesagoza's doubles)
        continue
    _dt = _door_tile(_m, _tx, _ty) or _door_tile(_m, _tx, _ty, r=6)
    if not _dt:
        SHOPS_SKIPPED.append((_s["name"], _s["at"], "no shut tile by open ground"))
        continue
    _x, _y = _dt   # (a door in the picture's own wall: no building letter - 23 letters can't cover Mesagoza's fronts)
    _m["art"][_y][_x] = "D"
    _n = sum(1 for k in (_m.get("rooms") or {}) if k.startswith("shop_")) + 1
    _rk = "shop_%d" % _n
    _m.setdefault("inside", {})["%d,%d" % (_x, _y)] = _rk
    _rm = _shop_room(_s["room"], (_x, _y))
    _rm["shop"] = {"name": _s["name"], "kind": _s["kind"], "room": _s["room"]}
    _rm["title"] = _s["name"]   # (its own name over the door, not "Shop 16": the encyclopedia, 12-09)
    _line = _SHOP_LINES[_s["room"]].format(name=_s["name"])
    if _s["kind"].startswith("shop:"):
        _opt = _store_clerk(_s, _line)
    else:
        _opt = _meal_clerk(_s["name"], _s["kind"], _line)
    _add(_rm, *_spot(_rm, *_CLERK_AT[_s["room"]]), _opt)
    if _s["name"] == "Artisan Bakery":   # (G9 12-15: its ingredient shelf, and Deli Cioso's counter - Scarlet puts a Deli Cioso
        _cx, _cy = _CLERK_AT[_s["room"]]   #  beside every bakery of ours; its own doors aren't in the file's shop list)
        _add(_rm, *_spot(_rm, _cx - 3, _cy), _ingredient_clerk("Artisan Bakery", "Clerk: Sandwich makings, fresh from the oven's neighbours!"))
        _add(_rm, *_spot(_rm, _cx + 3, _cy), _ingredient_clerk("Deli Cioso", "Clerk: Welcome to Deli Cioso! Meats, fillets and more for your sandwiches."))
    _m.setdefault("rooms", {})[_rk] = _rm
    _used.setdefault(_key, []).append((_tx, _ty))
    SHOPS_OPENED.append((_key, _rk, _s["name"]))
for _c in _SHOPS["counters"]:
    _hit = _shop_map(_c["town"], *_c["at"])
    if not _hit:
        SHOPS_SKIPPED.append((_c["name"], _c["at"], "no map tile"))
        continue
    _key, _tx, _ty = _hit
    _add(_BY_GEO[_key], _tx, _ty, _meal_clerk(_c["name"], _c["kind"], "Vendor: Fresh %s at %s! Something sweet for the road?"
                                                % (_c["kind"], _c["name"]) if _c["kind"] != "kebab" else
                                                "Vendor: Chic Kebab! Hot off the grill - something tasty for the road?"))
    SHOPS_OPENED.append((_key, "counter", _c["name"]))

# ---- Final pass F2 (12-10): the Academy's School Store had no one at its counter, and Nemona's house stood empty.
# The School Store's shelf is Bulbapedia's Naranja Academy page (sources/paldea); Nemona's housekeeper is ours (the
# game's house has no one to talk to inside - SKIPPED_TO_VERIFY.md), pointing out the painting the page mentions.
_SCHOOL_STORE = _shelf("Fresh Water; Soda Pop; Lemonade; Moomoo Milk; Potion; Super Potion@1; Hyper Potion@4; Max Potion@7; "
                       "Full Restore@8; Poke Ball; Great Ball@1; Ultra Ball@5; Heal Ball@1; Net Ball@2; Repeat Ball@3; "
                       "Nest Ball@3; Luxury Ball@4; Dive Ball@5; Quick Ball@6; Dusk Ball@7; Timer Ball@8; Antidote; Burn Heal; "
                       "Ice Heal; Awakening; Paralyze Heal; Full Heal@7; Revive; Poke Doll")
_SS = AC["rooms"]["store"]
_add(_SS, *_spot(_SS, 6, 1), {"text": "School Store", "action": "EVENT", "_look": CLERK,
                              "event": {"lines": ["Clerk: Welcome to the School Store! Supplies for your adventure, and the bread's fresh."],
                                        "stock": _stock(_SCHOOL_STORE)}})
_add(_NH, *_spot(_NH, 17, 14), _say("Housekeeper", "Housekeeper: Welcome! Nemona's always out battling - she'll be thrilled you came by.",
                                    "Housekeeper: That painting? Nemona's parents bought it on a trip. Some say it's a Greninja.",
                                    _look=CLERK))

# ---- Batch 6 story (12-08): Larry's Gym Test in Medali (the secret menu), Larry at the Treasure Eatery, Nemona's battle
# with Geeta watching, Jacq's Lucky Egg, Ryme's Gym Test (three Double Battles on her stage) and Ryme. Spots: Scarlet's
# file (paldea2/batch6/BATCH6_TIP.md). Once you sign up in the lobby, four clues give the secret order: the Sugar-N-Ice
# cart's odd one out, the Squawkabilly's word, the grate by the amphitheater, the regular at the eatery's counter; three
# students battle you for hints. Tell the waiter the whole order (four picks, all right) and Larry battles you. Not built
# (skip list): the crowd's cheers in Ryme's battle; Nemona's battles at the third and seventh Gyms.
def _w6(key, x, n):
    ox, on = GEO[key]["origin"]
    return int((x - ox) / 2), int((on - n) / 2)


LARRY, RYME, GEETA, JACQ = "sheet:pd_larry.png", "sheet:pd_ryme.png", "sheet:pd_geeta.png", "sheet:g5_jacq.png"
_EAT = next(k for k, r in MD["rooms"].items() if (r.get("shop") or {}).get("name") == "Treasure Eatery")
EATERY = MD["rooms"][_EAT]
EATERY_DOOR = next(tuple(map(int, k.split(","))) for k, v in MD["inside"].items() if v == _EAT)
LARRY_MENU = {"flag": "pd_larry_menu", "asks": [
    ["What will you be ordering?", ["Grilled rice balls", "Grilled fish", "Steak", "Omelet", "Fried eggs"], "Grilled rice balls"],
    ["And what size serving?", ["Small serving", "Medium serving", "Large serving"], "Medium serving"],
    ["How do you want that cooked?", ["Lightly charred, Ember style", "Well cooked, Flamethrower style",
                                      "Extra crispy, Fire Blast style"], "Extra crispy, Fire Blast style"],
    ["Anything to garnish your order?", ["Cheese powder", "Lemon", "Nothing, thanks"], "Lemon"]],
    "right": ["Waiter: ...One secret-menu special, coming right up. The gentleman at the back will see you now."],
    "wrong": ["Waiter: Hmm. I'm afraid that's not on our secret menu.", "(Look for more clues around Medali.)"]}
_add(MD["rooms"]["gym"], *LOBBY_DESK, [
    {"text": "Receptionist", "action": "EVENT", "_look": CLERK_M, "condition": ["not:pd_larry_signup"], "event": {
        "lines": ["Receptionist: Welcome to the Medali Gym! Larry's Gym Test is a hunt for the secret menu.",
                  "Receptionist: Find the clues around town, then tell the waiter at the Treasure Eatery the secret order.",
                  "Receptionist: Other students are hunting too - battle them for the hints they were given!",
                  "Receptionist: Here's yours: speak to a regular at the Treasure Eatery."],
        "flag": "pd_larry_signup"}},
    _say("Receptionist", "Receptionist: The Treasure Eatery's just east of here. Good luck with the order!",
         _look=CLERK_M, condition=["pd_larry_signup", "not:pd_larry"]),
    _say("Receptionist", "Receptionist: Congratulations on the Normal Badge!", _look=CLERK_M, condition=["pd_larry"])])
for _who, _sh, (_x, _n), _ek, _fl, _hint in (
        ("Santiago", "sheet:kx_schoolboy.png", (1979.7, 3151.6), "paldea_medali_santiago", "pd_larry_hint_1",
         "My hint was about ice cream. One thing on Sugar-N-Ice's board doesn't belong there!"),
        ("Gisela", "sheet:kx_ace_f.png", (1968.2, 3226.3), "paldea_medali_gisela", "pd_larry_hint_2",
         "My hint was the blue bird Pokemon. Listen to what it says!"),
        ("Adara", "sheet:kx_ace_f.png", (2020.1, 3204.5), "paldea_medali_adara", "pd_larry_hint_3",
         "My hint was a dark spot with stairs all around it, by the amphitheater.")):
    _add(MD, *_w6("MEDALI", _x, _n), [
        _say(_who, "%s: I'm after Larry's secret menu. Sign up at the Gym and you can hunt too!" % _who, _look=_sh,
             condition=["not:pd_larry_signup"]),
        _ev(_who, _sh, _ek, ["pd_larry_signup", "not:" + _fl]),
        _say(_who, "%s: %s" % (_who, _hint), _look=_sh, condition=[_fl, "not:pd_larry_menu"]),   # (the hint, as often as you ask)
        _say(_who, "%s: You cracked it? Good luck with Larry!" % _who, _look=_sh, condition=[_fl, "pd_larry_menu"])])
SUGAR_CART, SQUAWK, GRATE = (62, 33), (78, 42), (35, 37)
_add(MD, SUGAR_CART[0] + 1, SUGAR_CART[1] + 1, [   # (the cart's board, beside its vendor - the shops block's)
    {"text": "Menu board", "action": "EVENT", "_look": "unseen", "condition": ["pd_larry_signup"], "event": {
        "lines": ["(Sugar-N-Ice's board: Vanilla, Strawberry, Mango... and Grilled Rice Balls?)",
                  "(That one's not ice cream at all.)", "(Clue: grilled rice balls!)"], "flag": "pd_clue_dish"}},
    _say("Menu board", "(Sugar-N-Ice's board: today's ice cream flavors.)", _look="unseen", condition=["not:pd_larry_signup"])])
_add(MD, *SQUAWK, [
    {"text": "Squawkabilly", "action": "EVENT", "_look": "mon:931", "condition": ["pd_larry_signup"], "event": {
        "lines": ["Squawkabilly: Squawk! MEDIUM! MEDIUM!", "(Clue: a medium serving!)"], "flag": "pd_clue_size"}},
    _say("Squawkabilly", "Squawkabilly: Squawk!", _look="mon:931", condition=["not:pd_larry_signup"])])
_add(MD, *GRATE, [
    {"text": "Grate", "action": "EVENT", "_look": "unseen", "condition": ["pd_larry_signup"], "event": {
        "lines": ["(Something's scratched on the wall behind the grate...)", "\"FIRE BLAST\"",
                  "(Clue: extra crispy, Fire Blast style!)"], "flag": "pd_clue_cook"}},
    _say("Grate", "(A dark grate, with steps all around it.)", _look="unseen", condition=["not:pd_larry_signup"])])
_add(EATERY, 4, 30, [
    {"text": "Regular", "action": "EVENT", "_look": "sheet:g5_eatery_regular.png", "condition": ["pd_larry_signup"], "event": {
        "lines": ["Regular: The secret menu? The regulars always have it with a squeeze of lemon.",
                  "(Clue: lemon!)"], "flag": "pd_clue_garnish"}},
    _say("Regular", "Regular: Best food in Medali, this place.", _look="sheet:g5_eatery_regular.png",
         condition=["not:pd_larry_signup"])])
_add(EATERY, 16, 30, [
    {"text": "Waiter", "action": "EVENT", "_look": CLERK, "condition": ["pd_larry_signup", "not:pd_larry_menu"],
     "event": {"world": "paldea_story", "menu": LARRY_MENU, "lines": ["Waiter: Welcome. Do you know what you'd like?"]}},
    _say("Waiter", "Waiter: Larry's at the back table. Bon appetit!", _look=CLERK, condition=["pd_larry_menu", "not:pd_larry"]),
    _say("Waiter", "Waiter: Come back anytime!", _look=CLERK, condition=["not:pd_larry_signup"]),
    _say("Waiter", "Waiter: Come back anytime!", _look=CLERK, condition=["pd_larry"])])
_add(EATERY, 22, 30, {"text": "Chef", "action": "EVENT", "_look": CLERK,   # (G3 12-14: Scarlet's Tera Shard chef - 50 of
                      "event": {"world": "paldea_tera_chef"}})              #  a type cook a Pokemon a new Tera Type)
LARRY_TABLE = (14, 20)
_add(EATERY, *LARRY_TABLE, [
    _say("Larry", "Larry: ...I'm just a regular guy eating lunch.", _look=LARRY, condition=["not:pd_larry_menu"]),
    _ev("Larry", LARRY, "paldea_larry", ["pd_larry_menu", "not:pd_larry"]),
    _say("Larry", "Larry: Work's done for the day. Now, lunch.", _look=LARRY, condition=["pd_larry"])])
# Nemona outside the eatery once you've the Normal Badge, with Geeta beside her (the Top Champion's watching).
_NEM6 = _spot(MD, EATERY_DOOR[0], EATERY_DOOR[1] + 2)
_add(MD, *_NEM6, [
    _ev("Nemona", NEMONA, "paldea_nemona_5", ["pd_larry"] + NEMONA_5),
    _say("Nemona", "Nemona: The Normal Badge! When you've got five Badges, come back - I've promised Geeta a real battle!", _look=NEMONA,
         condition=["pd_larry", "not:" + _badges(5)]),
    _say("Nemona", "Nemona: Geeta came all this way just to watch us! Wasn't that the best?", _look=NEMONA,
         condition=["pd_nemona_5"])])
_add(MD, _NEM6[0] + 2, _NEM6[1], [
    _say("Geeta", "Geeta: I'm Geeta, chair of the Pokemon League. Don't mind me - I'm only watching.", _look=GEETA,
         condition=["pd_larry"] + NEMONA_5),
    _say("Geeta", "Geeta: Keep collecting those Badges. I'll see you at the League.", _look=GEETA, condition=["pd_nemona_5"])])
# Montenevera: Jacq waits in the lobby with a Lucky Egg once you've five Badges; the receptionist signs you up; MC Sledge
# runs the stage's three Double Battles (one talk each, healed between); then Ryme on her stage.
_add(MV["rooms"]["gym"], *LOBBY_DESK, [
    {"text": "Receptionist", "action": "EVENT", "_look": CLERK_F, "condition": ["not:pd_ryme_signup"], "event": {
        "lines": ["Receptionist: Welcome to the Montenevera Gym! Ryme's Gym Test is on the stage outside.",
                  "Receptionist: Win three Double Battles in a row, and Ryme herself will take the mic!"],
        "flag": "pd_ryme_signup"}},
    _say("Receptionist", "Receptionist: The stage is just outside. Break a leg!", _look=CLERK_F,
         condition=["pd_ryme_signup", "not:pd_ryme"]),
    _say("Receptionist", "Receptionist: Congratulations on the Ghost Badge!", _look=CLERK_F, condition=["pd_ryme"])])
_add(MV["rooms"]["gym"], *LOBBY_GUEST, [
    _ev("Mr. Jacq", JACQ, "paldea_jacq_egg", ["pd_nemona_5", "not:pd_jacq_egg"]),
    _say("Mr. Jacq", "Mr. Jacq: Give that Lucky Egg to a Pokemon you want to train up!", _look=JACQ,
         condition=["pd_jacq_egg", "not:pd_ryme"])])
RYME_STAGE = (48, 78)
_SLEDGE = _spot(MV, RYME_STAGE[0] - 2, RYME_STAGE[1] + 3)
_RYME_STAGES = [dict(json.loads(json.dumps(__import__('src.world.story_events', fromlist=['EVENTS']).EVENTS[k])), flag=f, _from_event=k)   # (_from_event: the key, for the events check)
                for k, f in (("paldea_ryme_tas", "pd_ryme_1"), ("paldea_ryme_lani", "pd_ryme_2"), ("paldea_ryme_sledge", "pd_ryme_3"))]
_add(MV, *_SLEDGE, [
    _say("MC Sledge", "MC Sledge: Sign up at the Gym first, then come show the crowd what you've got!",
         _look="sheet:g5_mc_sledge.png", condition=["not:pd_ryme_signup"]),
    {"text": "MC Sledge", "action": "EVENT", "_look": "sheet:g5_mc_sledge.png", "condition": ["pd_ryme_signup", "not:pd_ryme_3"],
     "event": {"stages": _RYME_STAGES}},   # (after the first, the next comes by itself: the scenes below)
    _say("MC Sledge", "MC Sledge: Ryme's on! Make some noise!", _look="sheet:g5_mc_sledge.png", condition=["pd_ryme_3"])])
for _r in (1, 2):   # (back to back, as in Scarlet: the next Gym Trainer steps up as you come off the last battle, your team healed)
    MV.setdefault("scenes", []).append(
        {"trigger": {"zone": _zone(MV, *_SLEDGE, 2)}, "condition": ["pd_ryme_%d" % _r, "not:pd_ryme_%d" % (_r + 1)],
         "flag": "pd_ryme_next_%d" % _r, "every": True, "cast": [],
         "event": json.loads(json.dumps(_RYME_STAGES[_r]))})
for _dx, _dy, _look in ((-3, 4, "b2_c11"), (-1, 5, "b2_c20"), (2, 5, "b2_c21"), (4, 4, "b2_c12"),
                        (-4, 6, "b2_c30"), (-2, 7, "b2_c31"), (3, 7, "b2_c22"), (5, 6, "b2_c60")):   # (F12 12-13)
    _xy = _spot(MV, RYME_STAGE[0] + _dx, RYME_STAGE[1] + _dy)
    _add(MV, *_xy, _say("Fan", "Fan: RYME! RYME! RYME!", _look="sheet:%s.png" % _look, no_tag=True, condition=["pd_ryme_3", "not:pd_ryme"]))
    MV.setdefault("moves", {})["%d,%d" % _xy] = {"m": "march", "d": "u"}
MV.setdefault("scenes", []).append({"trigger": {"zone": _zone(MV, RYME_STAGE[0], RYME_STAGE[1] + 3, 3)},
                                    "condition": ["pd_ryme_3", "not:pd_ryme"], "flag": "pd_ryme_lights",
                                    "cast": [], "call": ["(The lights drop. The crowd roars. Ryme steps up to the mic...)",
                                                         "Ryme: Montenevera! You ready for a show?!"]})
_add(MV, *RYME_STAGE, [
    _say("Ryme", "Ryme: Pass the test first, then we'll drop the beat.", _look=RYME, condition=["not:pd_ryme_3"]),
    _ev("Ryme", RYME, "paldea_ryme", ["pd_ryme_3", "not:pd_ryme"]),
    _say("Ryme", "Ryme: That was a show to remember. Keep your rhythm going!", _look=RYME, condition=["pd_ryme"])])

# ---- Batch 7 story (12-08): Nemona before Tulip's test (the seventh Gym), Tulip's Emotional Spectrum Practice (two
# halves, a Gym Trainer after each), Tulip at the observatory; the Ruchbah base (Ortega) and the Caph base (Eri), each a
# Star Barrage from the file, the boss, then the Starmobile. Spots: Scarlet's file (paldea2/batch7/BATCH7_TIP.md). The
# practice goes to the beat: Dendra strikes a pose, you copy it before time runs out (src/states/dendra_practice.py, F10 12-13).
# Not built (skip list): Rika and Poppy at the Gym's door after the badge; the bosses' flashbacks.
def _w7(key, x, n):
    ox, on = GEO[key]["origin"]
    return int((x - ox) / 2), int((on - n) / 2)


TULIP, DENDRA, PSYCHIC = "sheet:pd_tulip.png", "sheet:g5_dendra.png", "sheet:kx_psychic.png"


def _emo(flag, seconds, poses, right):   # (to the beat: src/states/dendra_practice.py, F10 12-13)
    return {"flag": flag, "seconds": seconds, "poses": [list(p) for p in poses], "right": right}


TULIP_PRACTICE_1 = _emo("pd_tulip_1", 6, [
    ("Dendra flings her arms wide with a huge grin!", "Joy"),
    ("Dendra stamps her foot and scowls!", "Anger"),
    ("Dendra's eyes go wide and she jumps back!", "Surprise"),
    ("Dendra pumps both fists, bouncing on her toes!", "Excitement")],
    ["Dendra: Beautiful! The first half's done. Now, a battle to warm up those feelings!"])
TULIP_PRACTICE_2 = _emo("pd_tulip_3", 4, [
    ("Dendra bounces on her toes, fists pumping!", "Excitement"),
    ("Dendra gasps, hands flying to her cheeks!", "Surprise"),
    ("Dendra beams and twirls round!", "Joy"),
    ("Dendra crosses her arms with a fierce glare!", "Anger"),
    ("Dendra laughs and claps her hands!", "Joy")],
    ["Dendra: Flawless! That's the whole practice. One last battle!"])
_TULIP_DOOR = _door_of("ALFORNADA", "ALFORNADA_GYM")
_NEM7 = _spot(AF, _TULIP_DOOR[0], _TULIP_DOOR[1] + 2)
_add(AF, *_NEM7, [
    _ev("Nemona", NEMONA, "paldea_nemona_7", NEMONA_7 + ["not:pd_tulip"]),
    _say("Nemona", "Nemona: Go get that seventh Badge! I'll be cheering!", _look=NEMONA, condition=["pd_nemona_7", "not:pd_tulip"]),
    _say("Nemona", "Nemona: Seven Badges! Just one more to go!", _look=NEMONA,
         condition=["pd_tulip", _badges(7), "not:" + _badges(8)])])
_add(AF["rooms"]["gym"], *LOBBY_DESK, [
    _say("Receptionist", "Receptionist: Welcome to the Alfornada Gym! A friend of yours is waiting just outside.",
         _look=CLERK_F, condition=NEMONA_7 + ["not:pd_tulip_signup"]),
    {"text": "Receptionist", "action": "EVENT", "_look": CLERK_F, "condition": [_no_nemona(NEMONA_7), "not:pd_tulip_signup"], "event": {
        "lines": ["Receptionist: Tulip's Gym Test is her Emotional Spectrum Practice.",
                  "Receptionist: Find Dendra in the field just east of here, and copy every feeling she shows you!"],
        "flag": "pd_tulip_signup"}},
    _say("Receptionist", "Receptionist: Dendra's in the field east of the Gym. Good luck!", _look=CLERK_F,
         condition=["pd_tulip_signup", "not:pd_tulip"]),
    _say("Receptionist", "Receptionist: Congratulations on the Psychic Badge!", _look=CLERK_F, condition=["pd_tulip"])])
TULIP_FIELD = _w7("ALFORNADA", 928, 1102)
_add(AF, *TULIP_FIELD, [
    _say("Dendra", "Dendra: Hi! I run Tulip's Emotional Spectrum Practice. Sign up at the Gym first!", _look=DENDRA,
         condition=["not:pd_tulip_signup"]),
    {"text": "Dendra", "action": "EVENT", "_look": DENDRA, "condition": ["pd_tulip_signup", "not:pd_tulip_1"],
     "event": {"world": "paldea_story", "practice": TULIP_PRACTICE_1,
               "lines": ["Dendra: Ready? I'll show you a feeling - you copy it. First half, let's go!"]}},
    _say("Dendra", "Dendra: Gym Trainer Emily's waiting just beside me!", _look=DENDRA, condition=["pd_tulip_1", "not:pd_tulip_2"]),
    {"text": "Dendra", "action": "EVENT", "_look": DENDRA, "condition": ["pd_tulip_2", "not:pd_tulip_3"],
     "event": {"world": "paldea_story", "practice": TULIP_PRACTICE_2,
               "lines": ["Dendra: Second half! It gets faster - keep up!"]}},
    _say("Dendra", "Dendra: Gym Trainer Rafael's next!", _look=DENDRA, condition=["pd_tulip_3", "not:pd_tulip_4"]),
    _say("Dendra", "Dendra: You passed! Tulip's at the observatory, west of the Gym.", _look=DENDRA,
         condition=["pd_tulip_4", "not:pd_tulip"]),
    _say("Dendra", "Dendra: Your feelings were so bright today!", _look=DENDRA, condition=["pd_tulip"])])
_add(AF, TULIP_FIELD[0] - 2, TULIP_FIELD[1], [
    _say("Emily", "Emily: Practice with Dendra first, then we'll battle.", _look=PSYCHIC, condition=["not:pd_tulip_1"]),
    _ev("Emily", PSYCHIC, "paldea_tulip_emily", ["pd_tulip_1", "not:pd_tulip_2"]),
    _say("Emily", "Emily: Keep those feelings flowing!", _look=PSYCHIC, condition=["pd_tulip_2"])])
_add(AF, TULIP_FIELD[0] + 2, TULIP_FIELD[1], [
    _say("Rafael", "Rafael: Finish the whole practice, then come see me.", _look=PSYCHIC, condition=["not:pd_tulip_3"]),
    _ev("Rafael", PSYCHIC, "paldea_tulip_rafael", ["pd_tulip_3", "not:pd_tulip_4"]),
    _say("Rafael", "Rafael: Tulip will love your colors.", _look=PSYCHIC, condition=["pd_tulip_4"])])
TULIP_COURT = _w7("ALFORNADA", 865, 1130)
_add(AF, *TULIP_COURT, [
    _say("Tulip", "Tulip: Hello there. Pass Dendra's practice first, and then we'll battle.", _look=TULIP,
         condition=["not:pd_tulip_4"]),
    _ev("Tulip", TULIP, "paldea_tulip", ["pd_tulip_4", "not:pd_tulip"]),
    _say("Tulip", "Tulip: Every feeling has its own lovely color. Keep yours vivid.", _look=TULIP, condition=["pd_tulip"])])


def _barrage(kind, seed, flag, boss, more):
    _b = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "paldea_star_barrage_%s.json" % kind),
                        encoding="utf-8"))
    _l = next(l for l in _b["levels"] if l["ajitoDifficultEnum"] == 0)
    _r = __import__("random").Random(seed)
    _bg = [sp["national"] for sp in _b["species"] for _ in range(sp["slots"])]
    pool = [[_bg.pop(_r.randrange(len(_bg))), _r.randint(_l["minPokemonLv"], _l["maxPokemonLv"])] for _ in range(_l["clearPokemonNum"])]
    return {"count": _l["clearPokemonNum"], "seconds": 600, "pool": pool, "flag": flag,
            "win": ["Star Barrage cleared! Every Pokemon in the base is down!", "Grunt: Boss %s's not gonna like this..." % boss],
            "lose": ["Time's up! The base's Pokemon scattered back inside.", "Grunt: Too slow! " + more]}


# The Ruchbah base (Team Star's Fairy crew, North Province Area Three; its one gate onto North Three): once Cassiopeia's
# called, the grunt at the gate starts the Star Barrage (30 Pokemon, Lv30-40), then Ortega by the lighthouse - three
# Pokemon - and his Starmobile (Revavroom, Tera Fairy) for TM079 Dazzling Gleam.
RUCHBAH_BARRAGE = _barrage("fairy", 20231121, "pd_ruchbah_barrage", "Ortega", "Come back cuter next time!")
RUCHBAH_GRUNT = _w7("RUCHBAH_BASE", 2286, 4631)
ORTEGA_SPOT = _w7("RUCHBAH_BASE", 2227, 4800)
_ORTEGA_IN = _w7("RUCHBAH_BASE", 2247, 4787)
_add(RB, *RUCHBAH_GRUNT, [
    _say("Team Star Grunt", "Grunt: This is the Ruchbah Squad's base. Scram!", _look="sheet:g5_star_grunt_m.png",
         condition=["not:pd_cassiopeia_1"]),
    {"text": "Team Star Grunt", "action": "EVENT", "_look": "sheet:g5_star_grunt_m.png",
     "condition": ["pd_cassiopeia_1", "not:pd_ruchbah_barrage"], "event": {
         "lines": ["Grunt: You're raiding the Fairy crew? Then it's a Star Barrage!",
                   "Grunt: Your team versus 30 of ours - ten minutes on the clock. Go!"],
         "barrage": RUCHBAH_BARRAGE}},
    _say("Team Star Grunt", "Grunt: Boss Ortega lost? ...Seriously?", _look="sheet:g5_star_grunt_m.png", condition=["pd_ruchbah_barrage"])])
RB.setdefault("scenes", []).extend([
    {"trigger": {"zone": _zone(RB, *_spot(RB, *_ORTEGA_IN), 6)}, "condition": ["pd_ruchbah_barrage", "not:pd_ortega_1"],
     "flag": "pd_ortega_1_on",
     "cast": [_cast(RB, "g5_ortega.png", ORTEGA_SPOT,
                    ["Ortega: So you're the one who wrecked my whole crew? Not cool!",
                     "Ortega: I'm Ortega, boss of the Ruchbah Squad. You're going down!"],
                    stay=True, then="event:paldea_ortega")]},
    {"trigger": {"zone": _zone(RB, *_spot(RB, *_ORTEGA_IN), 6)}, "condition": ["pd_ortega_1", "not:pd_ortega"],
     "flag": "pd_ortega_2_on",
     "cast": [_cast(RB, "g5_ortega.png", ORTEGA_SPOT, ["Ortega: Starmobile, make it sparkle!"], stay=True,
                    then="event:paldea_ruchbah_starmobile")]}])
_add(RB, *ORTEGA_SPOT, [
    _ev("Ortega", "sheet:g5_ortega.png", "paldea_ortega", ["pd_ruchbah_barrage", "not:pd_ortega_1"]),
    _ev("Ortega", "sheet:g5_ortega.png", "paldea_ruchbah_starmobile", ["pd_ortega_1", "not:pd_ortega"]),
    {"text": "Ortega", "action": "EVENT", "_look": "sheet:g5_ortega.png", "condition": ["pd_ortega", "not:pd_ruchbah_lp"], "event": {
        "lines": ["Ortega: Ugh, your phone. Just answer it already.",
                  "(Your phone buzzes.) Cassiopeia: Well done. Here's 10,000 LP for your trouble."],
        "gift_item": {"lp": 10000}, "flag": "pd_ruchbah_lp"}},   # (Scarlet pays 5k/6k/7k/10k/20k by bases beaten - IGN, F3 12-10)
    _star_rematch("Ortega", "pd_ruchbah_lp"),   # (G4 12-14: once a day after Penny)
    _say("Ortega", "Ortega: Whatever. The Ruchbah Squad's done. ...Happy now?", _look="sheet:g5_ortega.png",
         condition=["pd_ruchbah_lp"])])
# The Caph base (Team Star's Fighting crew, North Province Area Two; its one gate onto North Two): the same, the Barrage's
# 30 Pokemon Lv40-50, then Eri on the hilltop - four Pokemon - and her Starmobile (Tera Fighting) for TM167 Close Combat.
CAPH_BARRAGE = _barrage("fighting", 20231122, "pd_caph_barrage", "Eri", "Toughen up and try again!")
CAPH_GRUNT = _w7("CAPH_BASE", 4183, 3733)
ERI_SPOT = _w7("CAPH_BASE", 4472, 3630)
_ERI_IN = _w7("CAPH_BASE", 4466, 3630)
_add(CB, *CAPH_GRUNT, [
    _say("Team Star Grunt", "Grunt: This is the Caph Squad's base. Turn around!", _look="sheet:g5_star_grunt_f.png",
         condition=["not:pd_cassiopeia_1"]),
    {"text": "Team Star Grunt", "action": "EVENT", "_look": "sheet:g5_star_grunt_f.png",
     "condition": ["pd_cassiopeia_1", "not:pd_caph_barrage"], "event": {
         "lines": ["Grunt: You're taking on the Fighting crew? Then it's a Star Barrage!",
                   "Grunt: Your team versus 30 of ours - ten minutes on the clock. Go!"],
         "barrage": CAPH_BARRAGE}},
    _say("Team Star Grunt", "Grunt: Boss Eri lost? ...I can't believe it.", _look="sheet:g5_star_grunt_f.png", condition=["pd_caph_barrage"])])
CB.setdefault("scenes", []).extend([
    {"trigger": {"zone": _zone(CB, *_spot(CB, *_ERI_IN), 6)}, "condition": ["pd_caph_barrage", "not:pd_eri_1"],
     "flag": "pd_eri_1_on",
     "cast": [_cast(CB, "g5_eri.png", ERI_SPOT,
                    ["Eri: You're the one who beat down my whole crew.",
                     "Eri: I'm Eri, boss of the Caph Squad. I'll protect them - with everything I've got!"],
                    stay=True, then="event:paldea_eri")]},
    {"trigger": {"zone": _zone(CB, *_spot(CB, *_ERI_IN), 6)}, "condition": ["pd_eri_1", "not:pd_eri"],
     "flag": "pd_eri_2_on",
     "cast": [_cast(CB, "g5_eri.png", ERI_SPOT, ["Eri: Starmobile - full power!"], stay=True,
                    then="event:paldea_caph_starmobile")]}])
_add(CB, *ERI_SPOT, [
    _ev("Eri", "sheet:g5_eri.png", "paldea_eri", ["pd_caph_barrage", "not:pd_eri_1"]),
    _ev("Eri", "sheet:g5_eri.png", "paldea_caph_starmobile", ["pd_eri_1", "not:pd_eri"]),
    {"text": "Eri", "action": "EVENT", "_look": "sheet:g5_eri.png", "condition": ["pd_eri", "not:pd_caph_lp"], "event": {
        "lines": ["Eri: Someone's calling you. Go on.",
                  "(Your phone buzzes.) Cassiopeia: Well done. Here's 20,000 LP for your trouble."],
        "gift_item": {"lp": 20000}, "flag": "pd_caph_lp"}},   # (Scarlet pays 5k/6k/7k/10k/20k by bases beaten - IGN, F3 12-10)
    _star_rematch("Eri", "pd_caph_lp"),   # (G4 12-14: once a day after Penny)
    _say("Eri", "Eri: The Caph Squad's finished. ...Thank you for not holding back.", _look="sheet:g5_eri.png",
         condition=["pd_caph_lp"])])


# ---- Batch 8 story (12-08): the Glaseado Gym (the eighth) and the False Dragon Titan. Spots: Scarlet's file (paldea2/
# batch8/BATCH8_TIP.md). Grusha's Gym Test is the Snow Slope Run: the Gym staff by the Center starts the clock
# (gym_koori_course_test's start), the goal is at the foot of the course (its gym_koori_goal) - 90 seconds, Scarlet's
# limit (src/world/paldea_story.py "slope"). Nemona waits in the lobby but doesn't battle (Scarlet's Nemona battles before
# the third, fifth and seventh Gyms only); after the Ice Badge she and Geeta send you on to the League. The False Dragon
# Titan (Casseroya Lake; Scarlet's nushi_dragon spots): a Tatsugiri on the east island calls Dondozo, which flees to its den
# on the west island, eats the Spicy Herba Mystica and fights again with Arven; then the Tatsugiri itself, the real Titan.
# The herb lets the ride climb (pd_ride_climb, hms.RIDE_FLAGS PALDEA).
# Not built (skip list): the course's flag gates (+5 s each missed), the course preview and the harder courses; Arven's
# phone call at the lake.
GRUSHA, GEETA8 = "sheet:pd_grusha.png", "sheet:pd_geeta.png"
GYM_STAFF8 = "sheet:kx_gym_guide.png"
SLOPE_STAFF = _w7("GLASEADO", 2864, 3764)
SLOPE_GOAL = _w7("GLASEADO", 2575, 3768)
GRUSHA_COURT = _w7("GLASEADO", 2928, 3850)
_letters = iter(LETTERS)
GLASEADO_GYM_DOOR = _door_of("GLASEADO", "GLASEADO_GYM")
_door(GL, *GLASEADO_GYM_DOOR, "gym", "gym", _letters)
GL["rooms"] = {"gym": _room("GLASEADO_GYM")}
GL["labels"] = {"gym": "GLASEADO GYM"}
_add(GL["rooms"]["gym"], *LOBBY_DESK, [
    {"text": "Receptionist", "action": "EVENT", "_look": CLERK_M, "condition": ["not:pd_slope_signup"], "event": {
        "lines": ["Receptionist: Grusha's Gym Test is the Snow Slope Run.",
                  "Receptionist: Ride down the course to the goal in 90 seconds. It starts west of the Pokemon Center - talk to our staff there!"],
        "flag": "pd_slope_signup"}},
    _say("Receptionist", "Receptionist: The Snow Slope Run starts west of the Pokemon Center. Good luck!", _look=CLERK_M,
         condition=["pd_slope_signup", "not:pd_slope"]),
    _say("Receptionist", "Receptionist: You passed the run! Grusha's waiting on the court up above the Gym.", _look=CLERK_M,
         condition=["pd_slope", "not:pd_grusha"]),
    _say("Receptionist", "Receptionist: Congratulations on the Ice Badge!", _look=CLERK_M, condition=["pd_grusha"])])
_add(GL["rooms"]["gym"], *LOBBY_GUEST, [
    _say("Nemona", "Nemona: Your last Gym! No battle this time - I just want to watch you win it!", _look=NEMONA,
         condition=[_badges(7), "not:pd_grusha"]),
    _say("Nemona", "Nemona: The Ice Badge! Come and find me here once you've got all eight!", _look=NEMONA,
         condition=["pd_grusha", "not:" + _badges(8)]),
    {"text": "Nemona", "action": "EVENT", "_look": NEMONA, "condition": ["pd_grusha", _badges(8), "not:pd_grusha_league"], "event": {
        "lines": ["Nemona: Eight Badges! You did it!",
                  "Geeta: Well done. With all eight, you may take the Pokemon League's Champion Assessment.",
                  "Geeta: The League stands northwest of Mesagoza. I look forward to it.",
                  "Nemona: The Champion Assessment! I'll be waiting for you there!"],
        "flag": "pd_grusha_league"}},
    _say("Nemona", "Nemona: See you at the Pokemon League - northwest of Mesagoza!", _look=NEMONA, condition=["pd_grusha_league"])])
_add(GL["rooms"]["gym"], *LOBBY_GUEST_2, [
    _say("Geeta", "Geeta: Eight Badges. The League awaits you, northwest of Mesagoza.", _look=GEETA8, condition=["pd_grusha", _badges(8)])])
# (Nemona in the other Gyms' lobbies by your Badges, F8 12-12; Montenevera's corner is Jacq's, so she stands across from him)
for _gm, _won in ((AT, "pd_katy"), (AZ, "pd_brassius"), (LV, "pd_iono"), (CA, "pd_kofu"), (MD, "pd_larry"), (MV, "pd_ryme"), (AF, "pd_tulip"), (GL, "pd_grusha")):
    _nem = []
    if _gm is not LV:
        _nem.append(_ev("Nemona", NEMONA, "paldea_nemona_3", NEMONA_3 + ["not:" + _won]))
    _nem.append(_ev("Nemona", NEMONA, "paldea_nemona_5", NEMONA_5 + ([] if _gm is not MD else ["not:pd_larry"])))
    if _gm is not AF:
        _nem.append(_ev("Nemona", NEMONA, "paldea_nemona_7", NEMONA_7 + ["not:" + _won]))
    _rm = _gm["rooms"]["gym"]
    _at = next((i for i, p in enumerate(_rm["people"]) if any(c.get("text") == "Nemona" for c in (p if isinstance(p, list) else [p]))), None)
    if _at is None:
        _add(_rm, *(LOBBY_GUEST_2 if _gm is MV else LOBBY_GUEST), _nem)
    else:   # (her own words of that lobby's come after the battles)
        _was = _rm["people"][_at]
        _was = _was if isinstance(_was, list) else [_was]
        for _c in _was:
            _c["condition"] = list(_c["condition"]) + [_no_nemona(NEMONA_5)] + ([_no_nemona(NEMONA_7, _won)] if _c.get("_from_event") is None else [])
        _rm["people"][_at] = _nem + _was
_add(GL, *SLOPE_STAFF, [
    _say("Gym Staff", "Gym Staff: This is the Snow Slope Run course. Sign up at the Gym first!", _look=GYM_STAFF8,
         condition=["not:pd_slope_signup"]),
    {"text": "Gym Staff", "action": "EVENT", "_look": GYM_STAFF8, "condition": ["pd_slope_signup", "not:pd_slope"],
     "event": {"world": "slope_run", "start": "gym",
               "lines": ["Gym Staff: Ready? Ride down the course, through the red gates, to the goal at the bottom.",
                         "Gym Staff: You've got 90 seconds, and every gate you miss adds 5 more. Take a look first!"]}},
    _say("Gym Staff", "Gym Staff: Great run! Grusha's waiting on the court above the Gym.", _look=GYM_STAFF8,
         condition=["pd_slope", "not:pd_grusha"]),
    {"text": "Gym Staff", "action": "EVENT", "_look": GYM_STAFF8, "condition": ["pd_grusha"],   # (the three courses, as often as
     "event": {"world": "slope_run", "pick": True,                                              #  you like: src/world/slope_run.py)
               "lines": ["Gym Staff: Want to ride the slope again? There's a prize for every course you clear!"]}}])
_add(GL, SLOPE_GOAL[0] + 2, SLOPE_GOAL[1], [
    _say("Course Staff", "Course Staff: This is the goal of the Snow Slope Run. Start from the top, by the Pokemon Center!",
         _look=GYM_STAFF8)])
_add(GL, *GRUSHA_COURT, [
    _say("Grusha", "Grusha: ...Clear the Snow Slope Run first. Then we'll talk.", _look=GRUSHA, condition=["not:pd_slope"]),
    _ev("Grusha", GRUSHA, "paldea_grusha", ["pd_slope", "not:pd_grusha"]),
    _say("Grusha", "Grusha: Stay warm out there. The League won't go easy on you either.", _look=GRUSHA, condition=["pd_grusha"])])
# The False Dragon Titan (Casseroya Lake): the "Taitaaan!" Tatsugiri on the east island, Dondozo's den on the west one.
DONDOZO_CALL = _w7("CASSEROYA", 1627, 3993)
DONDOZO_DEN = _w7("CASSEROYA", 1374, 4073)
ARVEN_DEN = _w7("CASSEROYA", 1390, 4060)
TATSU_DEN = _w7("CASSEROYA", 1377, 4090)
_add(CS, *DONDOZO_CALL, [
    _say("Tatsugiri", "Tatsugiri: Tatsu! Tatsu!", _look="mon:978", no_tag=True, condition=["not:pd_tusk"]),
    _ev("Tatsugiri", "mon:978", "paldea_dondozo_1", ["pd_tusk", "not:pd_dondozo_1"], no_tag=True)])
CS.setdefault("scenes", []).extend([
    {"trigger": {"zone": _zone(CS, *_spot(CS, *DONDOZO_DEN), 4)}, "condition": ["pd_dondozo_1", "not:pd_dondozo_2"],
     "flag": "pd_dondozo_2_on",
     "cast": [_cast(CS, "pd_arven.png", ARVEN_DEN,
                    ["Arven: There you are! Dondozo's den is right here - and look, the Spicy Herba Mystica!",
                     "Arven: Oh no, it's eating it! It's glowing - here it comes, stronger! I've got your back this time!"],
                    stay=True, then="event:paldea_dondozo_2")]},
    {"trigger": {"zone": _zone(CS, *_spot(CS, *DONDOZO_DEN), 4)}, "condition": ["pd_dondozo_2", "not:pd_dondozo"],
     "flag": "pd_tatsugiri_on",
     "cast": [_cast(CS, "pd_arven.png", ARVEN_DEN,
                    ["Tatsugiri: Taitaaan!", "Arven: That little Tatsugiri - it's glowing too! It was riding the Titan all along!",
                     "Arven: Here it comes!"],
                    stay=True, then="event:paldea_tatsugiri")]},
    {"trigger": {"zone": _zone(CS, *_spot(CS, *DONDOZO_DEN), 4)}, "condition": ["pd_dondozo", "not:pd_ride_climb"],
     "flag": "pd_ride_climb_on",
     "cast": [_cast(CS, "pd_arven.png", ARVEN_DEN,
                    ["Arven: We did it... The last Herba Mystica! That's all five!",
                     "Arven: Mabosstiff's waiting in the den. Come on in - I want to make this one count."],
                    stay=True)],
     "event": {"lines": ["Arven: Your ride gets a bite too. Spicy!",
                         "Your ride's claws grew strong - now it can climb up steep rock faces!"],
               "flag": "pd_ride_climb"}},
    {"trigger": {"zone": _zone(CS, *_spot(CS, *DONDOZO_CALL), 7)}, "condition": ["pd_dondozo_1", "not:pd_dondozo_2"],
     "flag": "pd_dondozo_run",   # (F8 12-12: it swims off in front of you)
     "cast": [{"sheet": "mon:977", "from": [DONDOZO_CALL[0] - 16, DONDOZO_CALL[1] - 4], "to": [DONDOZO_CALL[0] - 15, DONDOZO_CALL[1] - 4],
               "look": [DONDOZO_CALL[0] - 14, DONDOZO_CALL[1] - 4],   # (out in the lake, the view on it: from the bank it was behind the slope, F10)
               "lines": ["(Dondozo gulps down the little Tatsugiri and dives! A huge wave rolls off to the west.)"],
               "leave_path": [list(DONDOZO_DEN)], "shake": 700}]}])
_add(CS, *ARVEN_DEN, [
    _ev("Arven", ARVEN, "paldea_dondozo_2", ["pd_dondozo_1", "not:pd_dondozo_2"]),
    _ev("Arven", ARVEN, "paldea_tatsugiri", ["pd_dondozo_2", "not:pd_dondozo"]),
    _say("Arven", "Arven: The den's this way. Mabosstiff's waiting - come on!", _look=ARVEN, condition=["pd_dondozo", "not:pd_dondozo_den"]),
    _say("Arven", "Arven: All five Herba Mystica. Mabosstiff's back to his old self - I owe you one.",
         "Arven: Come find me at the lighthouse on Poco Path sometime. There's something I want to show you.", _look=ARVEN,
         condition=["pd_dondozo"])])
_titan_den("FALSE_DRAGON_DEN", CS, "CASSEROYA", "pd_dondozo", "Dondozo",   # (G14)
           ["Arven: The Spicy Herba Mystica. The last of the five.",
            "Arven: I've made this sandwich a hundred times in my head. Okay. Here goes.",
            "(Arven slices bread, piles on the Herba Mystica, and holds it out with both hands.)",
            "Arven: Mabosstiff, this one's for you.",
            "(Mabosstiff eats it all up - then leaps to its feet, bounds round the cave and bowls Arven over, barking!)",
            "Arven: Ha - hey! Stop it, that tickles! Look at you... You're all better!",
            "Arven: ...Thank you. I mean it. I used to think I had to do everything alone."],
           "Arven: Look at it run! I'd forgotten how fast it was.")
_add(CS, *TATSU_DEN, [
    _say("Tatsugiri", "Tatsugiri: Tatsu...", _look="mon:978", no_tag=True, condition=["pd_dondozo"])])

# ---- Batch 9 (paldea-2 12-08, paldea2/batch9/BATCH9_TIP.md): the three finales.
# Victory Road: the League's hill (a_w03 whole, its Center and Mart), the League's door on the porch -> Rika's interview
# room (a_pl02: a pick-list quiz, a wrong answer and you start again - Jordan 12-08) -> the Elite Test hall (a_pl11: Rika,
# Poppy, Larry and Hassel in turn, healed between) -> its north stairs -> the roof (its own small map, cut from the
# building's top - Jordan 12-08): Geeta. Then down to the front, where Nemona asks for a battle in Mesagoza's plaza.
# Path of Legends: Arven at the lighthouse lab. Starfall Street: Clive at the Academy's doors, Penny in the schoolyard
# (then her memory, Clive is Clavell, the five bosses - F12 12-14), Clavell's battle in his office, TM169 on the stairs.
# Not built (skip list): the night-time schoolyard; the flashbacks; Arven's parent's message in the lab; the dorm-room
# return after Nemona; Larry's Oricorio is the Baile form, not Pom-Pom.
RIKA, POPPY, HASSEL = "sheet:pd_rika.png", "sheet:pd_poppy.png", "sheet:pd_hassel.png"


def _se_ev(key):
    from src.world import story_events as _se
    return json.loads(json.dumps(_se.EVENTS[key]))


_letters = iter(LETTERS)
LEAGUE_DOOR = _door_of("LEAGUE", "LEAGUE_LOBBY")
_door(LG, *LEAGUE_DOOR, "league", "lobby", _letters)
LG["labels"] = {"league": "POKEMON LEAGUE"}
LOBBY = _room("LEAGUE_LOBBY")
_shut_holes("LEAGUE_LOBBY", LOBBY)   # (three tiles of the back walkway with no floor in the room's scene)
LOBBY["art"][1][6] = "^"   # (the way to the Elite Test hall: the back walkway, behind Rika's desk)
LOBBY["exits"]["^"] = "ROOM:elite"
LOBBY.setdefault("barred", []).append({"tiles": [[6, 1]], "until": {"condition": ["pd_interview"]}, "look": "unseen",
                                       "lines": ["(The way to the Elite Test is shut. Talk to the interviewer at the desk first.)"]})
ELITE = _base("LEAGUE_ELITE", room=True)
# (12-17: the hall's north doorway, drawn open, was shut by its sill: the way to the roof led round the hall's walls through the black)
ELITE["art"][30][23] = ELITE["art"][30][24] = "."
_ROOF_STAIRS = []
for _x in range(len(ELITE["art"][0])):
    if ELITE["art"][96][_x] in OPEN:   # (the hall's south end: back to the interview room)
        ELITE["art"][96][_x] = "v"
    if ELITE["art"][1][_x] in OPEN:    # (its north landing: the stairs up to the roof)
        ELITE["art"][1][_x] = "^"
        _ROOF_STAIRS.append([_x, 1])
ELITE["exits"] = {"v": "ROOM:lobby", "^": "PALDEA_LEAGUE_ROOF"}
ELITE.setdefault("barred", []).append({"tiles": _ROOF_STAIRS, "until": {"condition": ["pd_hassel"]}, "look": "unseen",
                                       "lines": ["(The stairs to the roof are shut. Pass the whole Elite Test first!)"]})
LG["rooms"] = {"lobby": LOBBY, "elite": ELITE}
_add(LOBBY, 7, 4, [
    _say("Rika", "Rika: Welcome to the Pokemon League! Come back for your interview once you've all eight Badges.",
         _look=RIKA, condition=["not:pd_grusha"]),
    _ev("Rika", RIKA, "paldea_rika_interview", ["pd_grusha", "not:pd_interview"]),
    _say("Rika", "Rika: The Elite Test's through the back. Go on in!", _look=RIKA, condition=["pd_interview", "not:pd_rika"]),
    _say("Rika", "Rika: Good luck with the rest of the Elite Test!", _look=RIKA, condition=["pd_rika"])])
_add(ELITE, 12, 33, [
    _ev("Rika", RIKA, "paldea_rika", ["not:pd_rika"]),
    _say("Rika", "Rika: Ground types can't hold you. Poppy's next!", _look=RIKA, condition=["pd_rika"])])
_add(ELITE, 19, 33, [
    _say("Poppy", "Poppy: Rika goes first! Then it's my turn!", _look=POPPY, condition=["not:pd_rika"]),
    _ev("Poppy", POPPY, "paldea_poppy", ["pd_rika", "not:pd_poppy"]),
    _say("Poppy", "Poppy: You're super duper strong!", _look=POPPY, condition=["pd_poppy"])])
_add(ELITE, 28, 33, [
    _say("Larry", "Larry: ...Wait your turn. Poppy's before me.", _look=LARRY, condition=["not:pd_poppy"]),
    _ev("Larry", LARRY, "paldea_larry_e4", ["pd_poppy", "not:pd_larry_e4"]),
    _say("Larry", "Larry: That's my shift done.", _look=LARRY, condition=["pd_larry_e4"])])
_add(ELITE, 35, 33, [
    _say("Hassel", "Hassel: Patience! I am the final stroke of the Elite Test.", _look=HASSEL, condition=["not:pd_larry_e4"]),
    _ev("Hassel", HASSEL, "paldea_hassel", ["pd_larry_e4", "not:pd_hassel"]),
    _say("Hassel", "Hassel: The roof awaits - up the north stairs!", _look=HASSEL, condition=["pd_hassel"])])
RF = _base("LEAGUE_ROOF")   # (the roof: Geeta's battle court, the Elite Four watching from its edge)
_RF_OPEN = [(x, y) for y, r in enumerate(RF["art"]) for x, c in enumerate(r) if c in OPEN]
LEAGUE_ROOF_DOWN = max(_RF_OPEN, key=lambda t: (t[1], -t[0]))   # (the stairs down: the court's south-west tip)
RF["art"][LEAGUE_ROOF_DOWN[1]][LEAGUE_ROOF_DOWN[0]] = "v"
RF["exits"]["v"] = "PALDEA_LEAGUE"
GEETA_ROOF = next((p["x"], p["y"]) for p in GEO["LEAGUE_ROOF"]["people"] if p["name"].endswith("0260_chairman"))
_add(RF, *GEETA_ROOF, [
    _ev("Geeta", GEETA, "paldea_geeta_champ", ["pd_hassel", "not:pd_geeta_champ"]),
    dict(_ev("Geeta", GEETA, "paldea_champion", ["pd_geeta_champ", "not:pd_champion"]),   # (down to the front:
         event=dict(_se_ev("paldea_champion"), land=[None, LEAGUE_DOOR[0], LEAGUE_DOOR[1] + 1])),   #  below the League's door)
    _say("Geeta", "Geeta: Congratulations again, Champion.", _look=GEETA, condition=["pd_champion"])])
for _end, _who, _look, _line in (("ground", "Rika", RIKA, "Rika: Show her what got you past all four of us!"),
                                 ("steel", "Poppy", POPPY, "Poppy: Go go go! You can do it!"),
                                 ("fly", "Larry", LARRY, "Larry: ...The Top Champion. Good luck."),
                                 ("dragon", "Hassel", HASSEL, "Hassel: Paint us a masterpiece!")):
    _p = next(p for p in GEO["LEAGUE_ROOF"]["people"] if p["name"].endswith("0260_" + _end))
    _add(RF, _p["x"], _p["y"], _say(_who, _line, _look=_look, condition=["pd_hassel"]))
_NEM_LG = next((p["x"], p["y"]) for p in GEO["LEAGUE"]["people"] if p["name"] == "event_npc_champ_0270_rival")
_GEETA_LG = next((p["x"], p["y"]) for p in GEO["LEAGUE"]["people"] if p["name"] == "event_npc_champ_0160_chairman")
_add(LG, *_GEETA_LG, [
    _say("Geeta", "Geeta: Welcome to the Pokemon League. Your Champion Assessment starts with an interview inside.",
         _look=GEETA, condition=["pd_grusha_league", "not:pd_interview"])])   # (as Nemona and m27, 12-09)
_add(LG, *_NEM_LG, [
    _say("Nemona", "Nemona: This is it - the Pokemon League! Go get 'em! I'll be right here!", _look=NEMONA,
         condition=["pd_grusha_league", "not:pd_champion"]),
    {"text": "Nemona", "action": "EVENT", "_look": NEMONA, "condition": ["pd_champion", "not:pd_nemona_ask"], "event": {
        "lines": ["Nemona: You're a Champion!! I knew it!",
                  "Nemona: So... now we're both Champions. You know what that means. Our battle - for real this time!",
                  "Nemona: Meet me in Mesagoza's central plaza, by the Pokemon Center. Don't keep me waiting!"],
        "flag": "pd_nemona_ask"}},
    _say("Nemona", "Nemona: Mesagoza's plaza, by the Center! Hurry!", _look=NEMONA, condition=["pd_nemona_ask", "not:pd_nemona_champ"])])
for _h in [p for p in GEO["LEAGUE"]["points"] if p["kind"] == "counter" and p["name"] in ("pos_talk_kaifuku", "pos_talk_shop")]:
    _add(LG, _h["x"], _h["y"], {"text": "Pokemon Center", "action": "HEAL", "_look": NURSE} if "kaifuku" in _h["name"]
         else {"text": "Shop", "action": "SHOP", "_look": CLERK})
_NEM_MZ = next((p["x"], p["y"]) for p in GEO["MESAGOZA_PLAZA"]["people"] if p["name"] == "event_npc_champ_0280_rival")
_add(MZ, *_NEM_MZ, [
    _ev("Nemona", NEMONA, "paldea_nemona_8", ["pd_nemona_ask", "not:pd_nemona_champ"]),
    _say("Nemona", "Nemona: Best. Battle. Ever. We're doing that again - soon!", _look=NEMONA, condition=["pd_nemona_champ"])])
# (F12 12-14, as in Scarlet - IGN's Victory Road end: after her battle you go back to your dorm room)
MZ.setdefault("scenes", []).append({
    "trigger": {"zone": _zone(MZ, *_NEM_MZ, 6)}, "condition": ["pd_nemona_champ", "not:pd_nemona_dorm"], "flag": "pd_nemona_dorm_on",
    "cast": [], "then": "event:paldea_nemona_dorm"})
# Path of Legends: Arven's lighthouse lab, once all five Herba Mystica are found
_add(PP["rooms"]["lighthouse"], 7, 4, [
    _ev("Arven", ARVEN, "paldea_arven_lab", ["pd_ride_climb", "not:path_of_legends_complete"]),   # (as m29, 12-09)
    _say("Arven", "Arven: Come by anytime. I'll have a sandwich ready.", _look=ARVEN, condition=["path_of_legends_complete"])])
# Starfall Street: all five Team Star squads beaten
_STARS = ["pd_giacomo", "pd_mela", "pd_atticus", "pd_ortega", "pd_eri"]
CLIVE = [("pd_clive_%s.png" % s, c) for s, c in SIDES]   # (F12 12-14, Bulbapedia's Penny page: Clive stays Clive till after Penny's battle)
_add(AC, 47, 60, [_ev("Clive", "sheet:" + sh, "paldea_clavell", _STARS + ["not:pd_clive", c]) for sh, c in CLIVE] +
     [_say("Clive", "Clive: The schoolyard, after dark. Cassiopeia's waiting!", _look="sheet:" + sh,
           condition=["pd_clive", "not:pd_penny", c]) for sh, c in CLIVE])
# (12-14, 12. Paldea's look: talked to from below, you stood over him and only his hair showed. Walking up to the doors
#  you're stopped two tiles under him, a free tile between, and he speaks from there: both in view, as in Rika's scene)
_CLIVE_YOU = (47, 62)
for sh, c in CLIVE:
    AC.setdefault("scenes", []).append({
        "trigger": {"zone": [44, 61, 50, 66]}, "condition": _STARS + ["not:pd_clive", c], "flag": "pd_clive_met",
        "cast": [{"you": [list(_CLIVE_YOU)], "face": "u"},
                 {"person": "Clive", "path": [[47, 60]], "face": "d"}],
        "then": "event:paldea_clavell"})
YARD =AC["rooms"]["schoolyard"]
_add(YARD, 59, 54, [
    _ev("Penny", PENNY, "paldea_penny", ["pd_clive", "not:pd_penny"]),
    _say("Penny", "Penny: The Director wants you in his office.", _look=PENNY, condition=["pd_penny", "not:pd_star_office"])])
# After Penny's battle, as in Scarlet (F12 12-14, Bulbapedia's Penny page; the words our own): her last call with the
# bosses as a flashback, then Clive is Director Clavell, then the five squad bosses walk out to her - "Hasta la vistar,
# Cassiopeia! And hello, Penny!" - and Team Star stays, running the Star Training Centers. (The schoolyard is a room: no
# night tint there - skip list.)
_PY = (59, 54)   # (Penny's spot. The tile under her is shut, so you talk to her from beside her, on her row - the bottom of the
_PU = (_PY[0], _PY[1] - 2)   #  view, under the words. So she steps up two first, and everyone else stands above that: all in view)
_CLV = (_PU[0] + 2, _PU[1] - 1)
_BOSSES = (("g5_giacomo.png", "Giacomo: Boss! We saw the whole battle!"), ("g5_mela.png", "Mela: You could've just called us, you know."),
           ("g5_atticus.png", "Atticus: Our lost star, found at last..."), ("g5_ortega.png", "Ortega: You're Penny?! For real?!"),
           ("g5_eri.png", "Eri: We never stopped waiting for you."))
_BSPOTS = [(_PU[0] - 4, _PU[1] - 3), (_PU[0] - 2, _PU[1] - 4), (_PU[0], _PU[1] - 4), (_PU[0] + 2, _PU[1] - 4), (_PU[0] + 4, _PU[1] - 3)]
for sh, c in SIDES:
    _cl, _cv = "pd_clive_%s.png" % sh, "pd_clavell_%s.png" % sh
    YARD.setdefault("scenes", []).append({
        "trigger": {"zone": _zone(YARD, _PY[0], _PY[1], 3)}, "condition": ["pd_penny", "not:pd_star_gather", c],
        "flag": "pd_star_gather",
        "cast": [{"person": "Penny", "path": [list(_PU)], "face": "d", "lines": ["Penny: ...Clive? You can come out now."]},
                 {"sheet": _cl, "from": [_CLV[0] + 6, _CLV[1]], "path": [list(_CLV)], "face": "d", "stay": True,
                  "lines": ["Clive: Got the whole battle on my phone, Penny. The bosses will see every second."]},
                 {"as": 0, "face": "d", "lines": ["Penny: ...Good. There's something I never told them. About the night I left."],
                  "then": "event:paldea_star_memory"},
                 {"as": 1, "lines": ["Clive: Your friends mean the world to you, don't they?",
                                     "Penny: They're my greatest treasure. ...Why?"], "leave_path": [list(_CLV)]},
                 {"sheet": _cv, "from": list(_CLV), "path": [list(_CLV)], "face": "d", "stay": True,
                  "lines": ["(Clive pulls off his wig and glasses. It's Director Clavell!)",
                            "Clavell: Forgive the disguise. Students talk to Clive in a way they'd never talk to a director.",
                            "Clavell: And I asked a few more students to come out tonight."]}] +
                [{"sheet": b, "from": [_BSPOTS[k][0], _BSPOTS[k][1] - 9], "path": [list(_BSPOTS[k])], "face": "d", "stay": True,
                  "lines": [ln], **({"concurrent": True} if k else {})} for k, (b, ln) in enumerate(_BOSSES)] +
                [{"as": 0, "face": "u", "lines": ["Penny: Giacomo... Mela... Atticus... Ortega... Eri..."]},
                 {"as": 5, "lines": ["Team Star: Hasta la vistar, Cassiopeia! And hello, Penny!"]},
                 {"as": 4, "lines": ["Clavell: I'm sorry I never saw the bullying. Team Star needn't disband - but rules were broken.",
                                     "Clavell: So, as your punishment: you'll all run your old bases as Star Training Centers.",
                                     "Clavell: Now, off you go. And you - come to my office, please."], "leave_path": [[_CLV[0] + 8, _CLV[1]]]}] +
                [{"as": 5 + k, "leave_path": [[_BSPOTS[k][0], _BSPOTS[k][1] - 9]]} for k in range(5)],
        "then": "event:paldea_star_dorm"})   # (F12 12-14, IGN's Starfall Street end: back to your dorm room, then the Director's call)
_add(OFFICE, 9, 6, [_ev("Director Clavell", "sheet:" + sh, "paldea_star_office", ["pd_star_gather", "not:pd_star_office", c])
                    for sh, c in CLAVELL])
# Penny's call and the school stairs, as in Scarlet (F12 12-14, Bulbapedia's Penny page; the words our own): the next time
# you step out of the Academy she calls, then waits at the foot of the stairs where you first met her. Walking down to her
# you stop two tiles under her (both in view, as at the doors); she tells how "Hasta la vistar" began and runs up the stairs.
_add(AC, 45, 100, _say("Penny", "Penny: ...Over here. Come down a bit?", _look=PENNY,
                       condition=["pd_penny_call", "not:starfall_street_complete"]))
AC["scenes"] += [
    {"trigger": "enter", "condition": ["pd_star_office", "not:pd_penny_call"], "flag": "pd_penny_call", "cast": [],
     "call": ["(Your phone rings. It's Penny.)",
              "Penny: Um... hi. It's me. Got a minute? Meet me at the bottom of the school stairs - where we first met.",
              "(The call ends.)"]},
    {"trigger": {"zone": [45, 102, 49, 110]}, "condition": ["pd_penny_call", "not:starfall_street_complete"],
     "flag": "pd_penny_stairs",
     "cast": [{"you": [[45, 102]], "face": "u"},
              {"person": "Penny", "path": [[45, 100]], "face": "d",
               "lines": ["Penny: You came. ...Hey, want to know where 'Hasta la vistar' came from?",
                         "Penny: The night we started Team Star, we wanted a goodbye nobody else had.",
                         "Penny: Someone stuck 'star' on the end of 'hasta la vista', and we laughed so hard we kept it.",
                         "Penny: Thanks - for all of it. I mean it. ...Hasta la vistar!"]},
              {"as": 1, "path": [[45, 93], [47, 93], [47, 86]], "gone": True}],
     "then": "event:paldea_penny_tm"}]
for _sc in AC["rooms"]["schoolyard"].get("scenes") or []:
    _sc.setdefault("cast", [])

# ---- Batch 10 (paldea-2 12-08, paldea2/batch10): The Way Home. Jordan 12-08: Area Zero in three levels (Bulbapedia's
# names: the Upper Field, the Lower Field down to the cloud layer, the Depths under it - each its own map, walked on the
# room's own collision, paldea_rom_tools/svzero.py), joined by drop spots (one way down, off a ledge's edge) and climb
# spots (back up, on the ride); the Zero Gate in West Province Area Three's new rim (the observatory's door -> its lobby ->
# the lift room -> the landing); the Zero Lab its own map (its hall; the time machine room by the hall's lift).
# Not built (skip list): the Booster Energy; Station 4's
# underground approach as its own cave; the lab rooms' later states (a_w23_i21_2, i22, i22_2);
# the credits; Area Zero's own per-level wild tables (one pool for all three).
B10_KEYS = {"AREA_ZERO_UPPER": "PALDEA_AREA_ZERO_UPPER", "AREA_ZERO_LOWER": "PALDEA_AREA_ZERO_LOWER",
            "AREA_ZERO_DEPTHS": "PALDEA_AREA_ZERO_DEPTHS"}
KEYS.update(B10_KEYS)
OUTSIDE += tuple(B10_KEYS)
ZU, ZL, ZD = _base("AREA_ZERO_UPPER"), _base("AREA_ZERO_LOWER"), _base("AREA_ZERO_DEPTHS")
ZERO_AIR = {_k: _shut_air(_k, _m) for _k, _m in (("AREA_ZERO_UPPER", ZU), ("AREA_ZERO_LOWER", ZL), ("AREA_ZERO_DEPTHS", ZD))}
#  (12-17: the Lower Field is the whole of Scarlet's now - the plain Station No. 3 stands on and the caves off it had been
#   taken for the cloud layer and left out; paldea_rom_tools/svzero.LOWER_GROUND)
ZD["fog3d"] = dict(CAVE_FOG)
SADA = "sheet:pd_sada.png"
TURO = "sheet:pd_turo.png"   # (Violet's AI Professor, 12-09; the battle picture a stand-in - skip list)
PROF = [(SADA, "world:paldea_story:scarlet"), (TURO, "world:paldea_story:violet")]
THREE = ["pd_nemona_champ", "path_of_legends_complete", "starfall_street_complete"]   # (The Way Home opens)


def _people(key, prefix):
    return [(p["x"], p["y"]) for p in GEO[key]["people"] if p["name"].startswith(prefix)]


# the Zero Gate: West Three's rim -> the observatory's lobby (Arven) -> its lift -> the lift room -> the landing
ZERO_GATE_DOOR = _door_of("WEST_THREE", "ZERO_GATE")
_door(W3, *ZERO_GATE_DOOR, "zero_gate", "zero_gate", iter(LETTERS))
W3.setdefault("labels", {})["zero_gate"] = "ZERO GATE"   # (back up from the landing: out at this door - the area data's
                                                         #  "door": "zero_gate" on Area Zero's way to West Three)
ZGATE = _room("ZERO_GATE")
ZLIFT = _base("ZERO_GATE_LIFT", room=True)
_gl = _spot(ZGATE, 29, 12)   # (the lobby's lift: event_elevator_point, room (9.3, -5.4))
ZGATE["art"][_gl[1]][_gl[0]] = "^"
ZGATE["exits"]["^"] = "ROOM:zero_lift"
ZGATE.setdefault("barred", []).append({"tiles": [list(_gl)], "until": {"condition": ["pd_zero_gate"]}, "look": "unseen",
                                       "lines": ["(The lift down into Area Zero is locked.)"]})
_ll = _spot(ZLIFT, 28, 27)   # (the lift room's own lift, back up)
ZLIFT["art"][_ll[1]][_ll[0]] = "v"
_lz = _spot(ZLIFT, 19, 1)    # (the room's far end: out onto the landing - event_pos_event_base, room (0.2, -30.7))
ZLIFT["art"][_lz[1]][_lz[0]] = "^"
ZLIFT["exits"] = {"v": "ROOM:zero_gate", "^": "PALDEA_AREA_ZERO_UPPER"}
ZLIFT["title"] = ZLIFT["place_name"] = "Zero Gate"   # (G5 12-11: its own name on the banner, not West Province's)
ZLIFT["lift_ways"] = ["zero_gate"]   # (its way back up is the lift, as in Scarlet: the guide says "Lift", not "Stairs")
W3.setdefault("rooms", {}).update({"zero_gate": ZGATE, "zero_lift": ZLIFT})
_add(ZGATE, 20, 8, [
    *[_say("Arven", "Arven: ...Not yet. %s first." % _left, _look=ARVEN, condition=THREE[:_i] + ["not:" + THREE[_i]])
      for _i, _left in enumerate(("Become Champion and battle Nemona", "Find all five Herba Mystica",
                                  "Deal with Team Star"))],
    _ev("Arven", ARVEN, "paldea_zero_gate", THREE + ["not:pd_zero_gate"]),
    _say("Arven", "Arven: The lift's open. Let's go.", _look=ARVEN, condition=["pd_zero_gate", "not:pd_zero_landing"])])
# the landing (Upper Field): the lift's foot - a way back up, and your friends
LANDING = _spot(ZU, 185, 61)
ZU["art"][LANDING[1]][LANDING[0]] = "^"
ZU["exits"]["^"] = "PALDEA_WEST_THREE"
_tr = _people("AREA_ZERO_UPPER", "event_npc_common_1050_")
# (G12 12-14: played - as you step off the lift, Arven comes down with you and Nemona and Penny run down after; the
#  Professor's voice comes over the radio. They then stand where the file has them. The lines are story_events'.)
from src.world import story_events as _se12   # noqa: E402
_LS = _se12.EVENTS["paldea_zero_landing"]["lines"]
_LTR = sorted(_tr)
ZU.setdefault("scenes", []).append({
    "trigger": "enter", "condition": ["pd_zero_gate", "not:pd_zero_landing"], "flag": "pd_zero_landing", "_from_event": "paldea_zero_landing",
    "cast": [_cast(ZU, NEMONA, LANDING, [_LS[0]], to=list(_LTR[1]), emote=True),
             _cast(ZU, PENNY, LANDING, [_LS[1]], to=list(_LTR[0])),
             _cast(ZU, ARVEN, LANDING, list(_LS[2:]), to=list(_LTR[2]))]})
for (_x, _y), (_who, _look) in zip(sorted(_tr), (("Penny", PENNY), ("Nemona", NEMONA), ("Arven", ARVEN))):
    _add(ZU, _x, _y, [
        _say(_who, "%s: Station No. 1 first - east of here, down the slope." % _who, _look=_look,
             condition=["pd_zero_landing", "not:pd_zero_lock1"])])
# Research Station No. 1 (Upper Field): Glimmora outside, the lock inside
_mon = next(p for p in GEO["AREA_ZERO_UPPER"]["points"] if p["name"] == "npc_poke_base" and p["h"] < -90)
_add(ZU, _mon["x"], _mon["y"], _ev("Glimmora", "mon:970", "paldea_zero_glimmora", ["pd_zero_landing", "not:pd_zero_st1_mon"], no_tag=True))
ZS = {}
_ZX = {1: 0, 2: 9, 3: 9, 4: 0}   # (Stations 2 and 3's file is wider: the same room nine tiles further east. Their terminal, bed, books
#                                   and panel had stood along its west wall - 12-17)
_ZLET = {id(ZU): iter(LETTERS), id(ZL): iter(LETTERS), id(ZD): iter(LETTERS)}   # (one run of building letters per level)
for _n, _key, _m in ((1, "ZERO_STATION_1", ZU), (2, "ZERO_STATION_2", ZL), (3, "ZERO_STATION_3", ZL), (4, "ZERO_STATION_4", ZD)):
    _d = _door_of(_key.replace("ZERO_STATION_%d" % _n, {1: "AREA_ZERO_UPPER", 2: "AREA_ZERO_LOWER", 3: "AREA_ZERO_LOWER",
                                                           4: "AREA_ZERO_DEPTHS"}[_n]), _key)
    _door(_m, *_d, "station", "station%d" % _n, _ZLET[id(_m)])
    _m.setdefault("labels", {})["station"] = "RESEARCH STATION"
    _r = _room(_key)
    _shut_holes(_key, _r)   # (F13 12-12: a few tiles past the station's walls - 47 down Stations 2 and 3's west edge - had no floor, so they drew flat)
    _m.setdefault("rooms", {})["station%d" % _n] = _r
    ZS[_n] = (_m, _d, _r)
    _need = {1: "pd_zero_st1_mon", 2: "pd_zero_st2_mon", 3: "pd_zero_st3_mon", 4: "pd_zero_lock3"}[_n]
    _m.setdefault("barred", []).append({"tiles": [list(_d)], "until": {"condition": [_need]}, "look": "unseen",
                                        "lines": ["(Something's prowling round the station. Deal with it first!)" if _n < 4
                                                  else "(The station's shut. Open the other three locks first.)"]})
    _add(_r, 14 + _ZX[_n], 6, [_ev("Terminal", "none", "paldea_zero_lock%d%s" % (_n, _sfx), [_need, "not:pd_zero_lock%d" % _n] + _c,
                         no_tag=True) for _sfx, _c in ((("", ["world:paldea_story:scarlet"]), ("_v", ["world:paldea_story:violet"]))
                                                       if _n == 2 else (("", []),))])
    # (G12 12-14: the Professor's messages played - a friend comes in with you and over to the terminal, then the button
    #  and the Professor's voice over the radio, as in Scarlet: no picture of the Professor till the Zero Lab)
    _fr = {1: (NEMONA, "Nemona: There's the terminal! Go on - press it!"), 2: (ARVEN, "Arven: The second lock... Wait. Is that a book on the desk?"),
           3: (PENNY, "Penny: Terminal's over here. ...The Professor will want to hear about this."),
           4: (NEMONA, "Nemona: Last one! This is it - press it!")}[_n]
    for _sfx, _c in ((("", ["world:paldea_story:scarlet"]), ("_v", ["world:paldea_story:violet"])) if _n == 2 else (("", []),)):
        _r.setdefault("scenes", []).append({
            "trigger": "talk", "who": "Terminal", "condition": [_need, "not:pd_zero_lock%d" % _n] + _c, "flag": "pd_zero_lock%d" % _n,
            "cast": [_cast(_r, _fr[0], (14 + _ZX[_n], 12), [_fr[1]], to=list(_spot(_r, 15 + _ZX[_n], 7)), face="u")],
            "then": "event:paldea_zero_lock%d%s" % (_n, _sfx)})
    _add(_r, 19 + _ZX[_n], 5, {"text": "Bed", "action": "HEAL", "_look": "none", "no_tag": True})   # ("none": nothing drawn on
    #  a route map's room - "unseen" is a town's; a stand-in person stood on them, 12. Paldea's look at batch 5)
# Each station's warp panel and journals (F12 12-14, as in Scarlet - Bulbapedia's Area Zero and Area Zero journals pages; the
# words our own). The panel is the hex pad in the middle of the floor: to the Zero Gate, or any station whose lock you've
# opened. The journals are the two books on the desk either side of the terminal: the Professor's diary, the third and
# fourth stations' by version (Scarlet's past and Koraidon, Violet's future and Miraidon).
_ZKEY = {id(ZU): "PALDEA_AREA_ZERO_UPPER", id(ZL): "PALDEA_AREA_ZERO_LOWER", id(ZD): "PALDEA_AREA_ZERO_DEPTHS"}
_PAD, _PAD_LAND = (14, 9), (14, 13)
_SC, _VI = "world:paldea_story:scarlet", "world:paldea_story:violet"
_JOURNALS = {
    1: [(None, "(A journal.) The crystals here are tied to a being whose shell is made of hexagonal plates. I call what they do "
               "\"Terastallizing.\""),
        (None, "(A journal.) My prototype Tera Orb won us funding, and a lab in the lighthouse near Cabo Poco. One day I'll come "
               "back down to the crater.")],
    2: [(None, "(A journal.) The Tera Project goes on! We move into the Zero Lab this month - a smaller team, and the crystals "
               "make every experiment unstable."),
        (None, "(A journal.) The crystals' power frightens our backers, but if we can harness it... paradise is ours to make.")],
    3: [(_SC, "(A journal.) The time machine works - a Pokemon from the ancient past! I've named it Koraidon. What a gift."),
        (_VI, "(A journal.) The time machine works - a Pokemon from the far future! I've named it Miraidon. What a gift."),
        (_SC, "(A journal.) More ancient Pokemon come through each day. The paradise in the book is almost real - "
              "the three of us, happy, forever."),
        (_VI, "(A journal.) More future Pokemon come through each day. The paradise in the book is almost real - "
              "the three of us, happy, forever.")],
    4: [(_SC, "(A journal, its pages torn.) Not enough hands, not enough time. He left not long after the boy was born. "
              "If only there were two of me."),
        (_VI, "(A journal, its pages torn.) Not enough hands, not enough time. She left not long after the boy was born. "
              "If only there were two of me."),
        (_SC, "(A journal, its pages torn.) My new assistant is as sharp as I am. Work has doubled. A second Koraidon came "
              "through the machine - this one is aggressive."),
        (_VI, "(A journal, its pages torn.) My new assistant is as sharp as I am. Work has doubled. A second Miraidon came "
              "through the machine - this one is aggressive.")]}


for _n, (_m, _d, _r) in ZS.items():
    _go = [{"text": "Zero Gate", "to": "PALDEA_WEST_THREE", "land_floor": ["zero_gate", 20, 16], "requires": ["pd_zero_gate"]}] + \
          [{"text": "Research Station No. %d" % _k, "to": _ZKEY[id(ZS[_k][0])], "land_floor": ["station%d" % _k, _PAD_LAND[0] + _ZX[_k], _PAD_LAND[1]],
            "requires": ["pd_zero_lock%d" % _k]} for _k in sorted(ZS) if _k != _n]
    _add(_r, _PAD[0] + _ZX[_n], _PAD[1], {"text": "Warp panel", "action": "EVENT", "_look": "none", "no_tag": True, "event": {
        "lines": ["(A warp panel. Where to?)"], "ask": "WARP TO?", "travel_choices": _go,
        "cancel": ["(You step off the panel.)"]}})
    _js = _JOURNALS[_n]
    _half = len(_js) // 2
    for (_jx, _jy), _part in (((12, 5), _js[:_half]), ((16, 5), _js[_half:])):
        _at_desk(_r, _jx + _ZX[_n], _jy, [_say("Journal", _ln, _look="none", no_tag=True, **({"condition": [_c]} if _c else {}))
                                for _c, _ln in _part])
# ...and the Zero Gate's own panel (as in Scarlet: the gate's warp to any station you've unlocked), just up from where the
# stations' panels set you down - the way back down to the stations by warp.
_add(ZGATE, 20, 14, {"text": "Warp panel", "action": "EVENT", "_look": "none", "no_tag": True, "event": {
    "lines": ["(A warp panel. Where to?)"], "ask": "WARP TO?", "cancel": ["(You step off the panel.)"],
    "travel_choices": [{"text": "Research Station No. %d" % _k, "to": _ZKEY[id(ZS[_k][0])],
                        "land_floor": ["station%d" % _k, _PAD_LAND[0] + _ZX[_k], _PAD_LAND[1]], "requires": ["pd_zero_lock%d" % _k]}
                       for _k in sorted(ZS)]}})
# Research Stations No. 2 and 3 (Lower Field): Scream Tail, Great Tusk
_pk = sorted(((p["x"], p["y"]) for p in GEO["AREA_ZERO_LOWER"]["points"] if p["name"] == "npc_poke_base"), key=lambda t: t[0])
_add(ZL, *_pk[0], [_ev(_nm, _lk, _key, ["pd_zero_lock1", "not:pd_zero_st2_mon", _c], no_tag=True)   # (Violet: Iron Bundle)
                   for _nm, _lk, _key, _c in (("Scream Tail", "mon:985", "paldea_zero_screamtail", "world:paldea_story:scarlet"),
                                              ("Iron Bundle", "mon:991", "paldea_zero_ironbundle", "world:paldea_story:violet"))])
_ST3 = _spot(ZL, 305, 222)   # (out on the grass in front of No. 3, by the file's own battle spot)
_add(ZL, *_ST3, [_ev(_nm, _lk, _key, ["pd_zero_lock2", "not:pd_zero_st3_mon", _c], no_tag=True)   # (Violet: Iron Treads)
                    for _nm, _lk, _key, _c in (("Great Tusk", "mon:984", "paldea_zero_greattusk", "world:paldea_story:scarlet"),
                                               ("Iron Treads", "mon:990", "paldea_zero_irontreads", "world:paldea_story:violet"))])
# the Zero Lab's door (Depths): the Paradox Pokemon swarm, your friends hold them off; the lab its own map
LOCKS = ["pd_zero_lock1", "pd_zero_lock2", "pd_zero_lock3", "pd_zero_lock4"]
# Research Station No. 4 (F12 12-14, as in Scarlet - IGN's Way Home, Bulbapedia's Area Zero): reached through the caves
# under the cloud layer, and wrecked - nothing guards it. Coming up to its door, the four of you see it.
_s4 = ZS[4][1]
ZD.setdefault("scenes", []).append({
    "trigger": {"zone": _zone(ZD, *_s4, 6)}, "condition": ["pd_zero_lock3", "not:pd_zero_st4_seen"], "flag": "pd_zero_st4_seen",
    "call": ["(Research Station No. 4. Its walls are scored and its windows smashed - something tore through here.)"],
    "cast": [_cast(ZD, NEMONA, (_s4[0] - 2, _s4[1] + 7), ["Nemona: Whoa... what happened to this place?"], emote=True, stay=True),   # (G12 12-14:
             _cast(ZD, PENNY, (_s4[0] + 2, _s4[1] + 7),                                                                          #  played)
                   ["Penny: Paradox Pokemon, I bet. The Professor's notes said they get rough down here."], stay=True),
             _cast(ZD, ARVEN, (_s4[0], _s4[1] + 8), ["Arven: Whatever did it is long gone. The lock's inside - let's go."])]})
LAB_DOOR = _door_of("AREA_ZERO_DEPTHS", "ZERO_LAB")
ZD["art"][LAB_DOOR[1]][LAB_DOOR[0]] = "l"
ZD["exits"]["l"] = "PALDEA_ZERO_LAB"
ZD.setdefault("barred", []).append({"tiles": [list(LAB_DOOR)], "until": {"condition": ["pd_zero_lab_open"]}, "look": "unseen",
                                    "lines": ["(The Zero Lab's door is sealed.)"]})
_sw = (LAB_DOOR[0] - 2, LAB_DOOR[1])   # (on the ramp at the door: Scarlet's own spots are on the floor under it, which the map has not; they
#                                          had landed on the ledge behind. F10 12-13)
_add(ZD, *_sw, [_say("Paradox Pokemon", "(Strange Pokemon circle the lab's door. Open all four locks first.)", _look="mon:986",
                     no_tag=True, condition=["not:pd_zero_lock4"]),
                *[_ev(_nm, "mon:%d" % _pid, "paldea_zero_lab_door" + _k + _v, LOCKS + ["not:pd_zero_lab_open", _side, *_got], no_tag=True)
                  for _v, _side, _three in (("", "world:paldea_story:scarlet", (("Great Tusk", 984), ("Brute Bonnet", 986), ("Flutter Mane", 987))),
                                            ("_v", "world:paldea_story:violet", (("Iron Treads", 990), ("Iron Hands", 992), ("Iron Jugulis", 993))))
                  for _k, (_nm, _pid), _got in zip(("", "_2", "_3"), _three, (["not:pd_zero_door_1"], ["pd_zero_door_1", "not:pd_zero_door_2"],
                                                                              ["pd_zero_door_2"]))]])
# (F8 12-12: three tag battles in a row, as in Scarlet - Nemona's, then straight on into Penny's and Arven's: the scene plays as
#  you come back from the one before; talk to the Pokemon if you lost one)
for _v, _side in (("", "world:paldea_story:scarlet"), ("_v", "world:paldea_story:violet")):
    for _n, _who, _lk, _was, _ln in (
            (2, "Penny", "pd_penny.png", "pd_zero_door_1", "Penny: Another one's coming. Um... together, then!"),
            (3, "Arven", "pd_arven.png", "pd_zero_door_2", "Arven: Here comes the next! Let's send it packing!")):
        ZD.setdefault("scenes", []).append({
            "trigger": {"zone": _zone(ZD, *_sw, 5)}, "condition": LOCKS + [_was, "not:" + ("pd_zero_door_2" if _n == 2 else "pd_zero_lab_open"), _side],
            "flag": "pd_zero_door_%d_on" % _n,
            "cast": [_cast(ZD, _lk, (_sw[0] + 2, _sw[1] + 2), [_ln], stay=True, then="event:paldea_zero_lab_door_%d%s" % (_n, _v))]})
for (_x, _y), (_who, _look) in zip(sorted(_people("AREA_ZERO_DEPTHS", "event_npc_common_1140_")),
                                   (("Penny", PENNY), ("Arven", ARVEN), ("Nemona", NEMONA))):
    _add(ZD, _x, _y, _say(_who, "%s: We've got this out here. Go!" % _who, _look=_look,
                          condition=["pd_zero_lab_open", "not:pd_zero_koraidon"]))
LAB = _base("ZERO_LAB", room=False)
LAB_IN = tuple(GEO["ZERO_LAB"]["entry"])
LAB["art"][LAB_IN[1]][LAB_IN[0]] = "v"
LAB["exits"]["v"] = "PALDEA_AREA_ZERO_DEPTHS"
_ld = _spot(LAB, 5, 9)   # (the hall's lift: event_elevator_point, room (-10.5, -5.8))
LAB["art"][_ld[1]][_ld[0]] = "^"
LAB["exits"]["^"] = "ROOM:deep"
LAB.setdefault("barred", []).append({"tiles": [list(_ld)], "until": {"condition": ["pd_zero_lab_talk"]}, "look": "unseen",
                                     "lines": ["(The lift won't move. Someone is waiting in the hall.)"]})
# Booster Energy on the hall floor (as in Scarlet - IGN's Way Home: an item in the Zero Lab's hall; the hall's east side, ours)
_ball(LAB, *_spot(LAB, 25, 8), "pd_zero_lab_booster", {"BOOSTER_ENERGY": 1}, "Booster Energy")
# The Professor's research note (sign-off 12-15: Scarlet's notes lie about this hall; words our own): the Poke Ball lock the AI
# Professor uses at the end. On the workbench south-west of the lift (a shut tile of the file's own).
_at_desk(LAB, 13, 11, [_say("Research note", "(The Professor's research note. \"The Ball lock works. While it runs, no Poke Ball opens but those "
                                "registered to my own ID.\")", "(\"If anyone ever comes to switch off the machine, their Pokemon won't "
                                "be able to help them...\")", _look="none", no_tag=True)])
DEEP = _base("ZERO_LAB_DEEP", room=True)
_dl = _spot(DEEP, 50, 2)   # (the time machine room's lift, back up)
DEEP["art"][_dl[1]][_dl[0]] = "v"
DEEP["exits"] = {"v": "ROOM:MAIN"}
LAB["rooms"] = {"deep": DEEP}
LAB["labels"] = {}
_add(LAB, 16, 12, [   # (in the hall, clear of the corridor from the door; Sada or Turo by your side)
    *[_ev("Professor", _lk, "paldea_ai_sada_talk", ["pd_zero_lab_open", "not:pd_zero_lab_talk", _c]) for _lk, _c in PROF],
    *[_say("Professor", "Professor: Take the lift down. I'll be waiting by the machine.", _look=_lk,
           condition=["pd_zero_lab_talk", "not:pd_ai_sada", _c]) for _lk, _c in PROF]])
_add(DEEP, 50, 30, [   # (12-17: out on the open floor in front of the machine; 50,40 is inside its tower, out of sight)
    _ev("AI Professor Sada", SADA, "paldea_ai_sada", ["pd_zero_lab_talk", "not:pd_ai_sada", "world:paldea_story:scarlet"], no_partner=True),
    _ev("AI Professor Turo", TURO, "paldea_ai_turo", ["pd_zero_lab_talk", "not:pd_ai_sada", "world:paldea_story:violet"], no_partner=True),
    _ev("Koraidon", "mon:1007", "paldea_zero_koraidon", ["pd_ai_sada", "not:pd_zero_koraidon", "world:paldea_story:scarlet"]),
    _ev("Miraidon", "mon:1008", "paldea_zero_miraidon", ["pd_ai_sada", "not:pd_zero_koraidon", "world:paldea_story:violet"]),
    {"text": "Arven", "action": "EVENT", "_look": ARVEN, "condition": ["pd_zero_koraidon", "not:pd_zero_home"],
                    "event": {"lines": ["Arven: ...It's over. Let's go home. The long way - together."], "flag": "pd_zero_home",
                              "scene": "credits", "region": "PALDEA",   # (F12 12-13, Jordan: a short animated roll first)
                              "travel": "PALDEA_ACADEMY", "land": ["director", 7, 14]}}])
# the ending: the Director's office after the credits - the region done (beat_paldea_champion: Mum's call, a new region)
_add(OFFICE, 9, 6, [_ev("Director Clavell", "sheet:" + sh, "paldea_way_home_end", ["pd_zero_home", "not:beat_paldea_champion", c])
                    for sh, c in CLAVELL])

# ---- F12 (paldea-2 12-13): story scenes animated (Jordan's cards 12-13: the flashbacks on their own sepia screen,
# src/states/story_scene.py). Each Team Star boss, talked to after their base, remembers how it began - their first line,
# the memory, then the rest (Cassiopeia's call and the LP). Words our own, after Scarlet's flashbacks: each boss bullied,
# then a letter from "the boss" (Cassiopeia - Penny), Team Star formed. Rika and Poppy meet you outside Alfornada's Gym
# once Tulip's badge is yours (IGN's Alfornada Gym page: "When you go to leave the Alfornada Gym, Rika will appear with Poppy").
BULLY = "sheet:kx_schoolboy.png"
F12_MEMORIES = {
    "pd_segin_lp": (SB, "Memories... Giacomo", ["sheet:g5_giacomo.png", BULLY], [
        [1, "Student: Sitting alone again? Too quiet to even talk back, huh."],
        [0, "Giacomo: ..."],
        [-1, "Every day was the same. Then a letter came, signed only \"the boss\"."],
        [0, "Giacomo: \"Stand together, and no one can push you around.\" ...Fine. Then I'll make the music for it."],
        [-1, "That was how Team Star began: kids who had been pushed aside, and a beat to march to."]]),
    "pd_schedar_lp": (SC, "Memories... Mela", ["sheet:g5_mela.png", BULLY], [
        [1, "Student: Out of the way. Nobody wants you here."],
        [0, "Mela: Say that again. Go on - I dare you."],
        [-1, "Mela never backed down, even when it was her the teachers blamed."],
        [0, "Mela: Then the boss said I didn't have to fight alone. So I got a crew - and we fought loud."]]),
    "pd_navi_lp": (NB, "Memories... Atticus", ["sheet:g5_atticus.png", BULLY], [
        [1, "Student: Writing poems again? How sad can you get?"],
        [0, "Atticus: Words are a blade as well, for one who learns to wield them."],
        [-1, "The jeers drove him from class after class - until the boss's letter found him."],
        [0, "Atticus: A family of the cast-out, bound by a code. I swore myself to it that very day."]]),
    "pd_ruchbah_lp": (RB, "Memories... Ortega", ["sheet:g5_ortega.png", BULLY], [
        [1, "Student: Spoiled rich kid. Bet your dad pays people to be your friends."],
        [0, "Ortega: I don't NEED friends! ...I don't."],
        [-1, "No one at the Academy would sit with him. Then the boss asked him to build something."],
        [0, "Ortega: Engines. Wheels. A Revavroom on every one. The Starmobiles were my idea - and the team loved them."]]),
    "pd_caph_lp": (CB, "Memories... Eri", ["sheet:g5_eri.png", BULLY], [
        [1, "Student: And who's going to stop us? You?"],
        [0, "Eri: Yes. Me."],
        [-1, "Eri stood between the bullies and the others, every single time."],
        [0, "Eri: The boss gave us a name to stand under. I made sure we could keep standing."],
        [-1, "And when the boss went away, Eri kept the promise anyway."]])}
for _flag, (_m, _title, _mcast, _beats) in F12_MEMORIES.items():
    _hit = [o for opts in _m["people"] for o in (opts if isinstance(opts, list) else [opts])
            if isinstance(o, dict) and isinstance(o.get("event"), dict) and o["event"].get("flag") == _flag]
    assert len(_hit) == 1, _flag
    _e = _hit[0]["event"]
    _e.update({"scene": "flashback", "title": _title, "cast": _mcast, "beats": _beats, "after": _e["lines"][1:]})
    _e["lines"] = _e["lines"][:1]
_RP = _spot(AF, _TULIP_DOOR[0], _TULIP_DOOR[1] + 7)   # (12-13: you're walked here, facing the door; they come to the steps
_RIKA_AT = _spot(AF, _TULIP_DOOR[0] + 1, _TULIP_DOOR[1] + 5)   #  above you - in view over the words, not under them)
_POPPY_AT = _spot(AF, _TULIP_DOOR[0] - 1, _TULIP_DOOR[1] + 5)
_RIKA_FROM, _POPPY_FROM = _spot(AF, _RP[0] + 6, _RP[1] - 2), _spot(AF, _RP[0] - 6, _RP[1] - 2)
AF.setdefault("scenes", []).append({
    "trigger": {"zone": _zone(AF, _TULIP_DOOR[0], _TULIP_DOOR[1] + 6, 3)}, "condition": ["pd_tulip", "not:pd_rika_poppy"],
    "flag": "pd_rika_poppy",
    "cast": [{"you": [list(_RP)], "face": "u"},
             {"sheet": RIKA[6:], "from": list(_RIKA_FROM), "path": [list(_RIKA_AT)], "face": "d", "stay": True,
              "lines": ["Rika: Well, well. You're the one who just walked off with Tulip's Badge?",
                        "Rika: I'm Rika - Elite Four, and the one who interviews challengers at the League."]},
             {"sheet": POPPY[6:], "from": list(_POPPY_FROM), "path": [list(_POPPY_AT)], "face": "d", "stay": True, "concurrent": True,   # (she walks on with Rika: both in view)
              "lines": ["Poppy: Poppy's Elite Four too! Poppy's gonna battle you, so get real strong, 'kay?"]},
             {"as": 1, "lines": ["Rika: One Badge left. Then we'll see you at the League - don't keep us waiting."],
              "leave_path": [list(_RIKA_FROM)]},
             {"as": 2, "lines": ["Poppy: Bye-bye!"], "leave_path": [list(_POPPY_FROM)]}]})


# ---- Batch 11 (paldea-2 12-09, paldea2/batch11): the post-game, as in Scarlet (Jordan 12-09). Geeta's Gym Inspections:
# each Leader on their own court again once Paldea's done (story events "paldea_insp_*", Scarlet's gym_<type>_leader_02
# teams); then Nemona on the Academy's front steps starts the first Academy Ace Tournament (src/world/paldea_ace.py:
# Arven, Jacq, Dendra, Geeta), and the Entrance Hall's front desk enters you again after that.
INSPECT = (("Katy", "paldea_katy"), ("Brassius", "paldea_brassius"), ("Iono", "paldea_iono"), ("Kofu", "paldea_kofu"),
           ("Larry", "paldea_larry"), ("Ryme", "paldea_ryme"), ("Tulip", "paldea_tulip"), ("Grusha", "paldea_grusha"))
for _who, _key in INSPECT:
    _hit = [(m, o, i) for m in (AT, AZ, LV, CA, EATERY, MV, AF, GL) for o in m["people"] if isinstance(o, list)
            for i, c in enumerate(o) if isinstance(c, dict) and c.get("_from_event") == _key]
    assert len(_hit) == 1, (_key, len(_hit))
    _m, _o, _i = _hit[0]
    _ins = "paldea_insp_" + _who.lower()
    _o.insert(_i + 1, _ev(_who, _o[_i]["_look"], _ins, ["beat_paldea_champion", "not:pd_insp_" + _who.lower()]))
    for _c in _o[_i + 2:]:   # (their after-the-badge words wait while the inspection's open: two shown would be a pick list)
        if isinstance(_c, dict) and not _c.get("_from_event"):
            _c["condition"] = list(_c.get("condition") or []) + [{"any": ["not:beat_paldea_champion", "pd_insp_" + _who.lower()]}]
INSPECTED = ["pd_insp_" + w.lower() for w, _k in INSPECT]
_add(OFFICE, 7, 5, [_say("Director Clavell", "Clavell: Geeta's Gym inspections - battle each of the eight Leaders again, at "
                         "their own Gyms. Nemona's planning something for when you're done!", _look="sheet:" + sh,
                         condition=["beat_paldea_champion", {"any": ["not:" + f for f in INSPECTED]}, c]) for sh, c in CLAVELL])
_add(AC, 50, 100, [
    _ev("Nemona", "sheet:pd_nemona.png", "paldea_ace_done", INSPECTED + ["not:pd_ace_told"]),
    {"text": "Nemona", "action": "EVENT", "_look": "sheet:pd_nemona.png", "condition": INSPECTED + ["pd_ace_told", "not:pd_ace_won"],
     "event": {"lines": ["Nemona: The Academy Ace Tournament starts right here, right now! Arven, Jacq, Dendra - and the"
                         " Top Champion herself. Ready?"], "world": "paldea_ace", "first": True}},
    _say("Nemona", "Nemona: That tournament was the best! Sign up at the front desk for another - I'll be there!",
         _look="sheet:pd_nemona.png", condition=["pd_ace_won"])])
_add(HALL, 45, 38, [   # (the front desk: under the hall's north counter)
    {"text": "Receptionist", "action": "EVENT", "_look": CLERK, "condition": ["pd_homeroom"],   # (G6 12-15: classes,
     "event": {"lines": [], "world": "paldea_classes", "desk": True}}])                          #  and the Ace Tournament)
# G6 (12-15): a class you signed up for at the desk - you're in your seat, the teacher walks to the front, and the lesson
# (or exam) runs (src/world/paldea_classes.py).
from src.world import paldea_classes as _PC   # noqa: E402
HOMEROOM["scenes"] += [
    {"trigger": "enter", "condition": ["world:paldea_classes:" + _s], "every": True,
     "cast": [_here(HOMEROOM, _PC.SUBJECTS[_s][1], (14, 6), ["%s: Take your seats, everyone - class is starting!" % _PC.SUBJECTS[_s][0]],
                    stay=True)],
     "event": {"lines": [], "world": "paldea_classes", "lesson": _s}}
    for _s in _PC.ORDER]
# G7 (12-15): the teachers' own stories (src/world/paldea_teachers.py) - each teacher in the room of their next step, or
# their own; one spot per teacher per room. The Staff Room is the Director's Office's lower half.
from src.world import paldea_teachers as _PT   # noqa: E402
_T_SPOTS = {"director": [(8, 16), (10, 16), (6, 17), (10, 17)], "cafeteria": [(12, 5), (16, 5)],
            "entrance": [(40, 44), (52, 44), (38, 48), (54, 48)], "store": [(12, 5)]}
for _troom in sorted({r for _w in _PT.ORDER for r in _PT.rooms_of(_w)}):
    _rmm = AC["rooms"][_troom]
    _who = [w for w in _PT.ORDER if _troom in _PT.rooms_of(w) and w != "clavell"]
    _ex, _ey = _entry(dict((rk, gk) for rk, gk, _l in ACADEMY_ROOMS)[_troom])
    _near = _T_SPOTS.get(_troom) or [(_ex + dx, _ey + dy) for dx, dy in ((-3, -4), (3, -4), (-5, -7), (5, -7))]
    for _i, _w in enumerate(_who):
        _add(_rmm, *_spot(_rmm, *_near[_i]), {"text": _PT.NAMES[_w], "action": "EVENT", "_look": "sheet:" + _PT.SHEETS[_w],
                                              "condition": ["world:paldea_teachers:%s:%s" % (_w, _troom)],
                                              "event": {"lines": [], "world": "paldea_teachers", "teacher": _w}})
# (G14 12-15: Director Clavell's own four talks, at his desk; when one is due it comes before his Gym inspection lines)
_add(OFFICE, 9, 6, [{"text": "Director Clavell", "action": "EVENT", "_look": "sheet:" + _PT.SHEETS["clavell"][s],
                     "condition": ["world:paldea_teachers:clavell:director", c],
                     "event": {"lines": [], "world": "paldea_teachers", "teacher": "clavell"}} for s, c in SIDES])


def _roof_over(key):
    """Per tile, the lowest thing drawn over your head (2 m units; inf: open sky): a cave's roof. Counted from 2.5 m up."""
    import numpy as np
    from src.dungeon import live3d as _l3
    d = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "assets", "3d", "paldea", GEO[key]["scene"] + ".npz"))
    wh = d["pre_wh"]
    H, W = wh.shape
    out = np.full((H, W), np.inf)
    for i in sorted({k[1:] for k in d.files if k[0] == "k" and k[1:].isdigit()}):
        if int(d["k" + i]) not in (0, 1, 5):
            continue
        T = np.asarray(_l3._part(d, i)[0], np.float64)[:, :3].reshape(-1, 3, 3)
        lo, hi = np.ceil(T[:, :, [0, 2]].min(1) - 0.5), np.floor(T[:, :, [0, 2]].max(1) - 0.5)
        lo, hi = np.maximum(lo, 0).astype(int), np.minimum(hi, (W - 1, H - 1)).astype(int)
        for j in np.nonzero((hi >= lo).all(1))[0]:
            a, b, c = T[j]
            den = (b[2] - c[2]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[2] - c[2])
            if abs(den) < 1e-9:
                continue
            ys, xs = np.mgrid[lo[j, 1]:hi[j, 1] + 1, lo[j, 0]:hi[j, 0] + 1]
            u = ((b[2] - c[2]) * (xs + 0.5 - c[0]) + (c[0] - b[0]) * (ys + 0.5 - c[2])) / den
            v = ((c[2] - a[2]) * (xs + 0.5 - c[0]) + (a[0] - c[0]) * (ys + 0.5 - c[2])) / den
            y = u * a[1] + v * b[1] + (1 - u - v) * c[1]
            ok = (u >= 0) & (v >= 0) & (u + v <= 1) & (y > wh[ys, xs] + 1.25)
            out[ys[ok], xs[ok]] = np.minimum(out[ys[ok], xs[ok]], y[ok])
    return out


def _level_links(ka, A, kb, B, ch_down, ch_up, every=14, drop=3.0, roof=False):
    """Drop spots from A (higher) to B and climb spots back: where an open tile of A has a neighbour cell that A has no
    open tile at, and B an open tile there at least `drop` m lower - A's tile drops you onto B's, B's climbs you to A's.
    Kept `every` tiles apart (chessboard) so the edges aren't all exits. roof: never through a cave's roof (12-17: the Lower
    Field's caves) - nothing drawn over B's tile below where you stand on A's. -> (drops, climbs)."""
    ha, hb, rb = _walk_h(ka), _walk_h(kb), _roof_over(kb) if roof else None
    bw = {}
    for y, r in enumerate(GEO[kb]["rows"]):
        for x, c in enumerate(r):
            if c in OPEN:
                bw[_cell(kb, x, y)] = (x, y)
    aw = {_cell(ka, x, y) for y, r in enumerate(GEO[ka]["rows"]) for x, c in enumerate(r) if c in OPEN}
    cand = []
    for y, r in enumerate(GEO[ka]["rows"]):
        for x, c in enumerate(r):
            if c not in OPEN or A["art"][y][x] not in OPEN:
                continue
            cx, cz = _cell(ka, x, y)
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (cx + dx, cz + dz)
                if n in aw or n not in bw:
                    continue
                x2, y2 = bw[n]
                if B["art"][y2][x2] in OPEN and (ha[y, x] - hb[y2, x2]) * 2.0 >= drop and (rb is None or rb[y2, x2] > ha[y, x] - 0.5):
                    cand.append((x, y, x2, y2))
                    break
    kept = []
    for x, y, x2, y2 in cand:
        if all(max(abs(x - a), abs(y - b)) >= every for a, b, _c, _d in kept):
            kept.append((x, y, x2, y2))
    for x, y, x2, y2 in kept:
        A["art"][y][x] = ch_down
        A["edge_to"]["%d,%d" % (x, y)] = [x2, y2]
        B["art"][y2][x2] = ch_up
        B["edge_to"]["%d,%d" % (x2, y2)] = [x, y]
    A["exits"][ch_down] = KEYS[kb]
    B["exits"][ch_up] = KEYS[ka]
    return len(kept)


ZERO_LINKS = {"upper-lower": _level_links("AREA_ZERO_UPPER", ZU, "AREA_ZERO_LOWER", ZL, "v", "<", roof=True),
              "lower-depths": _level_links("AREA_ZERO_LOWER", ZL, "AREA_ZERO_DEPTHS", ZD, "v", "<"),
              "upper-depths": _level_links("AREA_ZERO_UPPER", ZU, "AREA_ZERO_DEPTHS", ZD, "g", "h")}
for _m in (ZU, ZL, ZD):
    _m["rock_climb"] = True
    _m.setdefault("labels", {}).update({"v": "DROP DOWN", "<": "CLIMB UP"})
B10 = {"AREA_ZERO_UPPER": ZU, "AREA_ZERO_LOWER": ZL, "AREA_ZERO_DEPTHS": ZD}


def _zero_reach():
    """Area Zero as one place: its levels' pockets (on foot, or over a "/" wall on the ride) joined by the drop and climb
    spots, from the landing. A pocket none of them reach is shut (the bowl's far ledges the game's own paths never touch);
    every door and story spot must be in a reached one. Each level's own map check then starts from every way in
    ("parts"). -> {level: tiles shut}."""
    walk = OPEN + "/"
    lab, owner = {}, {}
    for k, m in B10.items():
        art = m["art"]
        H, W = len(art), len(art[0])
        L = [[0] * W for _ in range(H)]
        n = 0
        for y in range(H):
            for x in range(W):
                if (art[y][x] in walk or art[y][x] in m["exits"] or art[y][x] == "D") and not L[y][x]:
                    n += 1
                    L[y][x] = n
                    st = [(x, y)]
                    while st:
                        a, c = st.pop()
                        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                            u, v = a + dx, c + dy
                            if 0 <= u < W and 0 <= v < H and not L[v][u] and (art[v][u] in walk or art[v][u] in m["exits"]
                                                                                  or art[v][u] == "D"):
                                L[v][u] = n
                                st.append((u, v))
        lab[k] = L
    inv = {v: k for k, v in B10_KEYS.items()}
    seen = {("AREA_ZERO_UPPER", lab["AREA_ZERO_UPPER"][LANDING[1]][LANDING[0]])}
    todo = list(seen)
    while todo:
        k, p = todo.pop()
        m = B10[k]
        for t, to in m["edge_to"].items():
            x, y = map(int, t.split(","))
            if lab[k][y][x] != p:
                continue
            k2 = inv.get(m["exits"].get(m["art"][y][x]))
            if k2:
                q = (k2, lab[k2][to[1]][to[0]])
                if q not in seen:
                    seen.add(q)
                    todo.append(q)
    shut = {}
    for k, m in B10.items():
        n = 0
        for y, r in enumerate(m["art"]):
            for x, c in enumerate(r):
                if lab[k][y][x] and (k, lab[k][y][x]) not in seen:
                    if c in m["exits"] or c == "D":
                        raise AssertionError("%s: way out at %d,%d out of reach" % (k, x, y))
                    r[x] = "c"
                    n += 1
        for t in list(m["edge_to"]):
            x, y = map(int, t.split(","))
            if m["art"][y][x] not in m["exits"]:
                del m["edge_to"][t]
        for y, r in enumerate(m["art"]):   # (everyone - your friends, the Paradox Pokemon - beside a reached tile)
            for x, c in enumerate(r):
                if c == "N":
                    assert any((k, lab[k][y + dy][x + dx]) in seen for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                               if 0 <= y + dy < len(lab[k]) and 0 <= x + dx < len(r)), "%s: someone out of reach at %d,%d" % (k, x, y)
        m["parts"] = True
        shut[k] = n
    return shut


ZERO_SHUT = _zero_reach()
# (12-15 looks: the Navi base's edge with Glaseado Mountain too, a bare cliff we left open in Batch 7 - the file has one way
#  in, the gate onto Tagtree, as Batch 5 says)
NAVI_SHUT += _gates_only("NAVI_BASE", NB, "GLASEADO", GL, ())
for _m, _to in ((NB, "PALDEA_GLASEADO"), (GL, "PALDEA_NAVI_BASE")):
    for _ch in [c for c, v in _m["exits"].items() if v == _to and not any(c in r for r in _m["art"])]:
        del _m["exits"][_ch]

for _m in (CP, PP, IG, AR, LP, AN, AT, A3, AE, AZ, SB, A4, A5, WN, WS, LV, ZP, SC, E1, E2, E3, CA, PM, NB, AD, W2, TT, MD, MV, DZ, W3, GL) + tuple(B7.values()) + tuple(B8.values()) + tuple(B9.values()) + tuple(B11.values()):   # (the steep faces, "/": climbed on the ride once it can - hms.RIDE_FLAGS PALDEA)
    _m["rock_climb"] = True
MAPS = {"CABO_POCO": CP, "PALDEA_ROUTE_1": PP, "INLET_GROTTO": IG, "PALDEA_AREA_ONE_ROAD": AR, "LOS_PLATOS": LP,
        "PALDEA_AREA_ONE_NORTH": AN, "PALDEA_MESAGOZA": MZ, "PALDEA_MESAGOZA_WEST": MW, "PALDEA_MESAGOZA_EAST": ME,
        "PALDEA_ACADEMY": AC, "PALDEA_AREA_TWO": AT, "PALDEA_AREA_THREE": A3, "PALDEA_AREA_ONE_EAST": AE,
        "PALDEA_ARTAZON": AZ, "PALDEA_SEGIN_BASE": SB, "PALDEA_AREA_FOUR": A4, "PALDEA_AREA_FIVE": A5,
        "PALDEA_WEST_ONE_NORTH": WN, "PALDEA_WEST_ONE_SOUTH": WS, "PALDEA_LEVINCIA": LV, "PALDEA_ZAPAPICO": ZP,
        "PALDEA_SCHEDAR_BASE": SC, "PALDEA_EAST_ONE": E1, "PALDEA_EAST_TWO": E2, "PALDEA_EAST_THREE": E3,
        "PALDEA_CASCARRAFA": CA, "PALDEA_PORTO_MARINADA": PM, "PALDEA_NAVI_BASE": NB, "PALDEA_ASADO_DESERT": AD,
        "PALDEA_WEST_TWO": W2, "PALDEA_TAGTREE": TT,
        "PALDEA_MEDALI": MD, "PALDEA_MONTENEVERA": MV, "PALDEA_DALIZAPA": DZ, "PALDEA_WEST_THREE": W3, "PALDEA_GLASEADO": GL}
MAPS.update({B7_KEYS[_k]: _v for _k, _v in B7.items()})   # (Batch 7)
MAPS.update({B8_KEYS[_k]: _v for _k, _v in B8.items()})   # (Batch 8)
MAPS.update({B9_KEYS[_k]: _v for _k, _v in B9.items()})   # (Batch 9)
MAPS.update({B11_KEYS[_k]: _v for _k, _v in B11.items()})   # (Batch 11: the seas)
MAPS["PALDEA_LEAGUE_ROOF"] = RF   # (Batch 9: the roof, its own map)
MAPS.update({B10_KEYS[_k]: _v for _k, _v in B10.items()})   # (Batch 10)
MAPS["PALDEA_ZERO_LAB"] = LAB   # (Batch 10: the Zero Lab, its own map)

# ---- Batch 11 part B (paldea-2 12-09): the Ruin stakes and shrines, as in Scarlet (Bulbapedia's four shrine pages). Eight
# stakes of a colour round each shrine (the file's placements, world x / north m); pull all eight and the shrine's chains
# fall. Jordan 12-09: each shrine a cave room - its door in the cliff by Scarlet's shrine object, shut till its stakes are
# out; the Treasure of Ruin inside at Lv60, a wild battle you can catch it in, back the next day till caught (legend_back).
RUIN = (   # (shrine key, shrine's map key, the legend, dex no., colour, its stake picture, shrine at (x, n))
    ("se", "AREA_ONE_EAST", "Grasswither Shrine", "Wo-Chien", 1001, "purple", (3112.6, 902.9)),
    ("sw", "WEST_ONE_NORTH", "Icerend Shrine", "Chien-Pao", 1002, "yellow", (389.9, 2275.1)),
    ("nw", "SOCARRAT_TRAIL", "Groundblight Shrine", "Ting-Lu", 1003, "green", (1140.0, 4518.0)),
    ("ne", "NORTH_TWO", "Firescourge Shrine", "Chi-Yu", 1004, "light-blue", (4096.5, 3543.6)))
STAKES = {   # (paldea_rom_tools placements: the stakes, world x / north m)
    "se": [(2381.8, 1029.2), (3122.0, 929.8), (2827.6, 1292.7), (3627.3, 1715.3), (2735.1, 1521.9), (2859.1, 1717.6),
           (2542.2, 1208.1), (3222.9, 2029.9)],
    "sw": [(986.9, 1405.9), (980.9, 1522.4), (1414.1, 1106.0), (614.7, 2061.9), (1316.6, 2386.0), (929.3, 1856.0),
           (1658.5, 2313.9), (1567.4, 2759.0)],
    "nw": [(560.2, 4351.3), (628.9, 3617.7), (1303.4, 3365.5), (1467.1, 4572.8), (1438.6, 4018.9), (1396.0, 3806.4),
           (1210.5, 3261.9), (2337.8, 3708.3)],
    "ne": [(4086.9, 3565.9), (4138.4, 3828.2), (3456.7, 3541.6), (3656.6, 4036.2), (4416.8, 3359.8), (4305.9, 2844.6),
           (3383.6, 4572.9), (2900.3, 3302.6)]}
_BY_KEY = {k: v for k, v in MAPS.items()}   # (map key -> map: the walked outdoor maps)
_BY_KEY.update({k[7:]: v for k, v in MAPS.items() if k.startswith("PALDEA_")})


def _stake_spot(x, n):
    """The outdoor map with open ground nearest a stake, and the tile: (key, map, tx, ty)."""
    best = None
    for key, g in GEO.items():
        if not g.get("outdoor") or key not in _BY_KEY or key in SEA_KEYS:
            continue
        tx, ty = _tile_at(key, x, n)
        rows = g["rows"]
        if not (0 <= ty < len(rows) and 0 <= tx < len(rows[0])) or rows[ty][tx] == " ":
            continue
        try:
            sx, sy = _spot(_BY_KEY[key], tx, ty)
        except ValueError:
            continue
        d = abs(sx - tx) + abs(sy - ty)
        if best is None or d < best[0]:
            best = (d, key, sx, sy)
    return best[1], _BY_KEY[best[1]], best[2], best[3]


RUIN_FLAGS = {}   # (shrine key -> its eight stake flags)
RUIN_AT = {}   # (shrine key -> the map its door is on)
RUIN_CAUGHT = []
for _sk, _mk, _shrine, _leg, _pid, _col, (_sx, _sn) in RUIN:
    _pic = "img:tiles/paldea/stake_%s.png" % _col.replace("light-", "")
    _flags = ["pd_stake_%s%d" % (_sk, i) for i in range(8)]
    RUIN_FLAGS[_sk] = _flags
    _open = "pd_ruin_open_" + _sk
    _vf = "pd_ruin_" + _leg.lower().replace("-", "")
    RUIN_CAUGHT.append(_vf)
    _on = set()
    for _i, (_x, _n) in enumerate(STAKES[_sk]):
        _k, _m, _tx, _ty = _stake_spot(_x, _n)
        _on.add(_k)
        _add(_m, _tx, _ty, {"text": "Stake", "action": "EVENT", "no_tag": True, "_look": _pic,
                            "flag_condition": "not " + _flags[_i],
                            "event": {"lines": ["(A %s stake is driven deep into the ground. You pulled it out!)" % _col],
                                      "flag": _flags[_i], "world": "paldea_stakes", "stakes": _flags, "colour": _col}})   # (G3: the count left)
    for _k in sorted(_on):   # (the last stake out: a cry from far off, on whichever map it was)
        _m = _BY_KEY[_k]
        _m.setdefault("scenes", []).append({
            "trigger": {"zone": [0, 0, len(_m["art"][0]) - 1, len(_m["art"]) - 1]}, "condition": _flags + ["not:" + _open],
            "flag": _open, "cast": [],
            "call": ["(Somewhere far off, something let out a terrible cry...)",
                     "(All eight %s stakes are out. The %s's chains have fallen away!)" % (_col, _shrine),
                     "(Its seal is glowing now - the way inside is open.)"]})   # (G3 12-14: Scarlet's seal lights up)
    # the shrine: a door in the cliff by Scarlet's shrine object, onto its cave room
    _best = None   # (the map whose cliff face lies nearest Scarlet's shrine object: the shrines stand on map seams)
    for _k2, _g2 in GEO.items():
        if not _g2.get("outdoor") or _k2 not in _BY_KEY or _k2 in SEA_KEYS:
            continue
        _tx, _ty = _tile_at(_k2, _sx, _sn)
        if not (0 <= _ty < _g2["h"] and 0 <= _tx < _g2["w"]):
            continue
        _d2 = _door_tile(_BY_KEY[_k2], _tx, _ty, r=8)
        if _d2 and (_best is None or (_d2[0] - _tx) ** 2 + (_d2[1] - _ty) ** 2 < _best[0]):
            _best = ((_d2[0] - _tx) ** 2 + (_d2[1] - _ty) ** 2, _k2, _d2)
    assert _best, (_mk, _sx, _sn)
    _mk, _d = _best[1], _best[2]
    _m = _BY_KEY[_mk]
    RUIN_AT[_sk] = _mk
    _rk = "shrine_" + _sk
    _door(_m, *_d, "shrine", _rk, iter(c for c in LETTERS if c not in (_m.get("buildings") or {})))
    _m.setdefault("labels", {})["shrine"] = _shrine.upper()
    _m.setdefault("barred", []).append({"tiles": [list(_d)], "until": {"condition": _flags}, "look": "unseen",
                                        "lines": ["(A door sealed with four heavy chains. Eight %s stakes nearby hold them fast.)" % _col]})
    _rm = _room("RUIN_SHRINE_" + _sk.upper())   # (12-15, Jordan's sign-off 10: in 3D - Scarlet's cave shell and the shrine's own
    _rm["title"] = _shrine                      #  vault, open at the back: paldea_rom_tools svexport3d.room_models)
    _ex, _ey = GEO["RUIN_SHRINE_" + _sk.upper()]["entry"]
    _rm["art"][_ey][_ex] = "v"
    _rm["exits"]["v"] = "OUT:%d,%d" % _d
    _add(_rm, 13, 10, [
        {"text": _leg, "action": "EVENT", "color": "RED", "_look": "mon:%d" % _pid,
         "condition": [{"any": ["not:" + _vf, "legend_back:" + _vf]}],
         "event": {"world": "walked_legend",
                   "lines": ["(The sealed door creaks open... %s comes out, its eyes burning!)" % _leg],
                   "legend": {"id": _pid, "name": _leg, "level": 60, "victory_flag": _vf}}},
        _say("Shrine", "(The %s is quiet. Its door stands open.)" % _shrine, _look="unseen", no_tag=True,
             condition=[_vf, "not:legend_back:" + _vf])])   # (it waits in the vault's mouth)
    _m.setdefault("rooms", {})[_rk] = _rm
# ---- Batch 11 part C (paldea-2 12-09, Jordan's "fold into the walk"): the menu-only Area Zero goes (its entries left
# paldea_area_data.json); what it held comes onto the walked levels and the Zero Lab, open after the ending. Each level's
# own wild Pokemon (Bulbapedia's Area Zero tables, by version; the Paradox Pokemon only after the ending: area data
# "early" + "version_pools"). The legends: a wild battle you can catch it in, back the next day till caught - your own
# Koraidon / Miraidon in the lab's machine room (Serebii: Scarlet's is caught in Area Zero), the Paradox legends the old
# menu offered by the lab's door in the Depths (the DLC four and Terapagos keep the old menu's Blueberry gates).
def _zero_legend(name, pid, flag, level, cond, line):
    return {"text": name, "action": "EVENT", "color": "RED", "_look": "mon:%d" % pid,
            "condition": list(cond) + [{"any": ["not:" + flag, "legend_back:" + flag]}],
            "event": {"world": "walked_legend", "lines": [line],
                      "legend": {"id": pid, "name": name, "level": level, "victory_flag": flag}}}


_SC, _VI = "world:paldea_story:scarlet", "world:paldea_story:violet"
# (The menu-era Terapagos stood here at (54, 40): D4-D, the Indigo Disk's crystal chamber, has it now - paldea-2 12-10.)
_zx = sorted(t for t in ((x, y) for y, r in enumerate(ZD["art"]) for x, c in enumerate(r))
             if ZD["exits"].get(ZD["art"][t[1]][t[0]]) == "PALDEA_ZERO_LAB")
_zx = _zx[len(_zx) // 2]   # (the Zero Lab's door in the Depths: the legends stand round it)
for _i, (_nm, _pid, _fl, _cond) in enumerate((
        ("Walking Wake", 1009, "paradox_walking_wake_caught", ["beat_paldea_champion", _SC]),
        ("Iron Leaves", 1010, "paradox_iron_leaves_caught", ["beat_paldea_champion", _VI]),
        ("Gouging Fire", 1020, "paradox_gouging_fire_caught", ["pd_bb_perrin", _SC]),   # (G4 12-14: after Perrin's photos -
        ("Raging Bolt", 1021, "paradox_raging_bolt_caught", ["pd_bb_perrin", _SC]),     #  her Terarium tip, 200 in the
        ("Iron Boulder", 1022, "paradox_iron_boulder_caught", ["pd_bb_perrin", _VI]),   #  Blueberry Pokedex; Bulbapedia's
        ("Iron Crown", 1023, "paradox_iron_crown_caught", ["pd_bb_perrin", _VI]))):     #  Perrin page)
    _dx, _dy = ((-8, 6), (8, 6), (-14, 10), (14, 10), (-14, 10), (14, 10))[_i]
    _add(ZD, _zx[0] + _dx, _zx[1] + _dy, _zero_legend(_nm, _pid, _fl, 75, _cond,
                                                      "(A Paradox Pokemon prowls near the Zero Lab... %s attacks!)" % _nm))

# The other Koraidon / Miraidon (F3 12-10, Bulbapedia's Area Zero page): after The Way Home it waits on a raised spot at
# the very bottom of Area Zero - the Depths, out from the lab's door (the plateau's own spot is ours: SKIPPED) - Lv 72,
# back after a rest till caught (it was in the lab's machine room from the League title before).
_add(ZD, *_spot(ZD, _zx[0], _zx[1] + 16), [
    _zero_legend("Koraidon", 1007, "caught_koraidon", 72, ["pd_zero_koraidon", _SC],
                 "(The other Koraidon stands on the rise, alone. It wants to battle you - then come along in a Poke Ball.)"),
    _zero_legend("Miraidon", 1008, "caught_miraidon", 72, ["pd_zero_koraidon", _VI],
                 "(The other Miraidon stands on the rise, alone. It wants to battle you - then come along in a Poke Ball.)")])

for _sk, *_r in RUIN:   # (all four caught - none of them back: paldea_side_03's "The Ruin Legendaries" done)
    _rm = _BY_KEY[RUIN_AT[_sk]]["rooms"]["shrine_" + _sk]
    _rm.setdefault("scenes", []).append({
        "trigger": {"zone": [0, 0, 26, 31]}, "condition": RUIN_CAUGHT + ["not:legend_rematch_" + f for f in RUIN_CAUGHT]
        + ["not:pd_ruin_legends_caught"], "flag": "pd_ruin_legends_caught", "cast": [],
        "call": ["(Wo-Chien, Chien-Pao, Ting-Lu and Chi-Yu: all four Treasures of Ruin are with you now.)"]})

# ---- Batch 11 part D (paldea-2 12-09, Jordan's "reuse Galar's dens"): Tera Raid crystals. Galar's Max Raid den (action
# MAX_RAID: its next raid Pokemon stands on the map, jumbo; route_encounters.roll_raid / action_max_raid) with Paldea's
# own tables in the area data's MAX_RAID (Scarlet's raid tables, its star odds by progress, 6 stars after the Ace
# Tournament; the boss Terastallized; caught after the win). The game sets its crystals down at run time, so a few
# stand spread over each wild area (by its size), from the Tera Orb on (pd_tera_orb). No crystals in towns, bases,
# caves, the seas or Area Zero.
RAID_AREAS = ("POCO_PATH", "AREA_ONE_ROAD", "AREA_ONE_NORTH", "AREA_ONE_EAST", "AREA_TWO", "AREA_THREE", "AREA_FOUR",
              "AREA_FIVE", "SOUTH_SIX", "WEST_ONE_NORTH", "WEST_ONE_SOUTH", "WEST_TWO", "WEST_THREE", "EAST_ONE",
              "EAST_TWO", "EAST_THREE", "TAGTREE", "ASADO_DESERT", "GLASEADO", "GLASEADO_NORTH", "NORTH_ONE",
              "NORTH_TWO", "NORTH_THREE", "SOCARRAT_TRAIL", "CASSEROYA")
RAID_CRYSTALS = {}   # (map key -> its crystals' tiles)


def _walked(m, ground):
    """The tiles you can come to from the map's ways in, over this ground."""
    art, ways = m["art"], set(m.get("exits") or {}) | set(m.get("buildings") or {})
    seen = {(x, y) for y, r in enumerate(art) for x, c in enumerate(r) if c in ways}
    todo = list(seen)
    while todo:
        x, y = todo.pop()
        for a, b in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if (a, b) not in seen and 0 <= b < len(art) and 0 <= a < len(art[b]) and art[b][a] in ground:
                seen.add((a, b)); todo.append((a, b))
    return seen


def _crystal_spots(m, k, ride="/o$2"):
    """k open tiles you can get to (ride "": on foot) spread as far apart as they go (farthest point first, from the open ground's middle)."""
    art = m["art"]
    cand = [(x, y) for y in range(2, len(art) - 2, 3) for x in range(2, len(art[0]) - 2, 3) if art[y][x] in OPEN]
    if not cand:
        return []
    cx, cy = sum(x for x, _ in cand) / len(cand), sum(y for _, y in cand) / len(cand)
    got = [min(cand, key=lambda t: (t[0] - cx) ** 2 + (t[1] - cy) ** 2)]
    while len(got) < k:
        got.append(max(cand, key=lambda t: min(abs(t[0] - a) + abs(t[1] - b) for a, b in got)))
    can = _walked(m, OPEN + ride)
    return [t if t in can else min((c for c in cand if c in can and c not in got), key=lambda c: abs(c[0] - t[0]) + abs(c[1] - t[1]))
            for t in got]


for _key in RAID_AREAS:
    _m = MAPS[KEYS[_key]]   # (geo key -> its map: POCO_PATH is PALDEA_ROUTE_1)
    _n = sum(r.count(".") for r in _m["art"])
    _k = 2 if _n < 6000 and _key != "POCO_PATH" else 3 if _n < 20000 else 4   # (Poco Path: three still, its beach now sea)
    RAID_CRYSTALS[_key] = []
    for _x, _y in _crystal_spots(_m, _k):
        _cr = "%s_%d" % (_key, len(RAID_CRYSTALS[_key]) + 1)   # (its own raid each day: src/world/paldea_raids.py, F9 12-12)
        _add(_m, _x, _y, {"text": "Tera Raid Crystal", "action": "MAX_RAID", "no_tag": True, "crystal": _cr,
                          "condition": ["pd_tera_orb", "world:paldea_raids:" + _cr]})
        RAID_CRYSTALS[_key].append((_x, _y))

# ---- D1 part A (paldea-2 12-09, The Teal Mask; Jordan's cut paldea2/d1/D1A_BLOCKOUT.md: 12 maps, one per file area, the
# towns first; Crystal Pool in Infernal Pass, Loyalty Plaza in Apple Hills, Timeless Woods in Kitakami Wilds). Kitakami's
# arrival side, walked: Mossui Town (its Community Center a_t10_i01 a room), Kitakami Road, Apple Hills, Kitakami Hall,
# Reveler's Road - Scarlet's own ground and models in Kitakami's own frame (paldea_rom_tools/kitakami_import.py,
# SV_WORLD=su1). The walked maps take the menu-era keys; where one meets a Kitakami place not walked yet (D1-B's), its
# edge leads into that place's old menu area. The trip (Jordan: the school-trip bus, early, as in Scarlet): Briar in the
# Entrance Hall once the Treasure Hunt's on -> the bus stop on Kitakami Road -> Carmine at Mossui -> the night in the
# Community Center -> Kieran, then Carmine -> the first signpost (Loyalty Plaza). Kitakami's trainers:
# kitakami_content.json, each with Scarlet's two teams (before / after The Way Home = beat_paldea_champion).
K1_KEYS = {"MOSSUI_TOWN": "MOSSUI_TOWN", "KITAKAMI_HALL": "KITAKAMI_HALL", "KITAKAMI_ROAD": "KITAKAMI",
           "APPLE_HILLS": "APPLE_HILLS", "REVELERS_ROAD": "KITAKAMI_REVELERS_ROAD",
           # D1 part B (12-09): the rest of Kitakami walked - Infernal Pass (with Crystal Pool), Oni Mountain, Wistful
           # Fields, Mossfell Confluence, Fellhorn Gorge, Paradise Barrens, Kitakami Wilds (with Timeless Woods) - each
           # under its menu-era key; and the four caves as drawn, Paldea's cave maps (CAVE_MAPS: joined only at their mouths)
           "INFERNAL_PASS": "INFERNAL_PASS", "ONI_MOUNTAIN": "ONI_MOUNTAIN", "WISTFUL_FIELDS": "WISTFUL_FIELDS",
           "MOSSFELL_CONFLUENCE": "MOSSFELL_CONFLUENCE", "FELLHORN_GORGE": "FELLHORN_GORGE",
           "PARADISE_BARRENS": "KITAKAMI_PARADISE_BARRENS", "KITAKAMI_WILDS": "KITAKAMI_TIMELESS_WOODS",
           "ONI_MOUNTAIN_CAVE": "ONI_MOUNTAIN_CAVE", "CHILLING_WATERHEAD": "CHILLING_WATERHEAD", "ONIS_MAW": "ONIS_MAW",
           "DREADED_DEN": "DREADED_DEN",
           # (12-12, paldea_rom_tools/oni_cave_import.py: the cave's two floors over the pool, the high one open on the Crystal Pool)
           "ONI_MOUNTAIN_CAVE_MIDDLE": "ONI_MOUNTAIN_CAVE_MIDDLE", "ONI_MOUNTAIN_CAVE_TOP": "ONI_MOUNTAIN_CAVE_TOP"}
K_CAVES = ("ONI_MOUNTAIN_CAVE", "ONI_MOUNTAIN_CAVE_MIDDLE", "ONI_MOUNTAIN_CAVE_TOP", "CHILLING_WATERHEAD", "ONIS_MAW", "DREADED_DEN")
CAVE_MAPS += K_CAVES
KEYS.update(K1_KEYS)
OUTSIDE += tuple(K1_KEYS)
NEW_MAPS += tuple(K1_KEYS)
K1 = {k: _base(k) for k in K1_KEYS}
for _k, _m in K1.items():   # (D1-B: every walked tile the live scene covers - Kitakami Wilds' export left 20,861 bare)
    _shut_holes(_k, _m, water=True)
for _k in K_CAVES:   # (a cave's dark: what is past its walls clears to the cave's dark, as Paldea's caves)
    K1[_k]["fog3d"] = dict(CAVE_FOG)
    K1[_k]["theme"] = "cave"
K1_SEAMS = _seams(K1)
_pocket_seams(K1)


def _cave_mouths(caves, outs, most=6, maps=None):
    """D1-B: Kitakami's caves are walked inside the mountain's models (paldea_rom_tools svgrid.cave_floor, su1), all
    tunnel, so _seams joins none. Where a cave's floor is also an outdoor map's (Oni's Maw's open-air maw, 621 tiles):
    the outdoor map keeps it, the cave's tile shut. Then a mouth (_mouth) wherever a cave tile and an outdoor tile at
    most 4 m apart lie within 2 m of height - the best one per 20 m patch, `most` a cave."""
    maps = K1 if maps is None else maps   # (D3-B: the Terarium's caves pass their own maps)
    out = {}
    for k in outs:
        h = _walk_h(k)
        for y, r in enumerate(maps[k]["art"]):
            for x, c in enumerate(r):
                if c in OPEN:
                    cx, cz = _cell(k, x, y)
                    out.setdefault((cx, cz), []).append((k, x, y, float(h[y, x])))
    made = {}
    for cv in caves:
        m, h = maps[cv], _walk_h(cv)
        dup = [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r)
               if c in OPEN and any(abs(oh - float(h[y, x])) <= 1.0 for _k, _x, _y, oh in out.get(_cell(cv, x, y), ()))]
        if len(dup) > 50:   # (a few shared tiles are a mouth itself - Chilling Waterhead's 7: kept, the mouth made there)
            for x, y in dup:
                m["art"][y][x] = "c"
        best = {}
        for y, r in enumerate(m["art"]):
            for x, c in enumerate(r):
                if c not in OPEN:
                    continue
                cx, cz = _cell(cv, x, y)
                for dx in range(-2, 3):
                    for dz in range(-2, 3):
                        for k, ox, oy, oh in out.get((cx + dx, cz + dz), ()):
                            dh = abs(oh - float(h[y, x]))
                            if dh <= 1.0 and maps[k]["art"][oy][ox] in OPEN:
                                pk = (k, (cx + dx) // 10, (cz + dz) // 10)
                                sc = abs(dx) + abs(dz) + dh
                                if pk not in best or sc < best[pk][0]:
                                    best[pk] = (sc, k, (ox, oy), (x, y))
        made[cv] = []
        used = set()
        for sc, k, at_o, at_c in sorted(best.values()):
            if len(made[cv]) >= most or at_c in used or any(abs(at_c[0] - u[0]) + abs(at_c[1] - u[1]) < 6 for u in used):
                continue
            if maps[k]["art"][at_o[1]][at_o[0]] not in OPEN or m["art"][at_c[1]][at_c[0]] not in OPEN:
                continue
            _mouth(k, maps[k], at_o, cv, m, at_c)
            used.add(at_c)
            made[cv].append((k, at_o, at_c))
    return made


_DDh = _walk_h("DREADED_DEN")   # (12-09: the den's floor model is flat, 165-167 m - its two "/" tiles are a 1 m lip the grid read
for _y, _r in enumerate(K1["DREADED_DEN"]["art"]):   #  as a climbing wall, cutting the den in two: walked)
    for _x, _c in enumerate(_r):
        # (12-15 looks: the den's floor is 166.9-168.2 tiles up, under its cap; the 165-166 ones walked till now were the
        #  rim outside it, looking down the mountain, and half its real floor was shut)
        _r[_x] = "." if 166.85 <= float(_DDh[_y, _x]) <= 168.3 else "c"
K_MOUTHS = _cave_mouths(K_CAVES, [k for k in K1 if k not in K_CAVES])
for _cv in [c for c in K_CAVES if not K_MOUTHS.get(c)]:   # (12-09: a cave no mouth reached within 4 m - the Dreaded Den,
    _h, _best = _walk_h(_cv), None                       #  its floor 166 m and the stone bridge by its arch 10-12 m off:
    for _ok in [k for k in K1 if k not in K_CAVES]:      #  joined at the nearest ground within 12 m and 1 m of its height)
        _oh = _walk_h(_ok)
        _near = {}
        for _y, _r in enumerate(K1[_ok]["art"]):
            for _x, _c in enumerate(_r):
                if _c in OPEN:
                    _near.setdefault(_cell(_ok, _x, _y), []).append((_x, _y))
        for _y, _r in enumerate(K1[_cv]["art"]):
            for _x, _c in enumerate(_r):
                if _c not in OPEN:
                    continue
                _cx, _cz = _cell(_cv, _x, _y)
                for _dx in range(-6, 7):
                    for _dz in range(-6, 7):
                        for _ox, _oy in _near.get((_cx + _dx, _cz + _dz), ()):
                            _dh = abs(float(_oh[_oy, _ox]) - float(_h[_y, _x]))
                            _sc = abs(_dx) + abs(_dz) + _dh
                            if _dh <= 1.0 and (_best is None or _sc < _best[0]):
                                _best = (_sc, _ok, (_ox, _oy), (_x, _y))
    if _best:
        _mouth(_best[1], K1[_best[1]], _best[2], _cv, K1[_cv], _best[3])
        K_MOUTHS[_cv] = [(_best[1], _best[2], _best[3])]
# (12-12: Oni Mountain Cave's south mouth was in the neck between the mountain and the nook north of it)
_mouth_aside(K1["ONI_MOUNTAIN"], (284, 300), (283, 300), K1["ONI_MOUNTAIN_CAVE"])
# (12-15, G13: Chilling Waterhead's two ends, which Fezandipiti's chase goes in by and comes out of - the high one off the
#  ledge where it is sighted, floors at 160 tiles both sides, and the low one over Fellhorn Gorge, at 87; the cut left 3-6
#  tiles without a floor in each, so no mouth was found there)
_mouth("ONI_MOUNTAIN", K1["ONI_MOUNTAIN"], (398, 177), "CHILLING_WATERHEAD", K1["CHILLING_WATERHEAD"], (35, 51))
_mouth("ONI_MOUNTAIN", K1["ONI_MOUNTAIN"], (478, 170), "CHILLING_WATERHEAD", K1["CHILLING_WATERHEAD"], (112, 41))
# (12-12, F10's leftovers: the cave's two shafts, climbed on your ride once Dondozo's fallen - the pool's east shore up to the
#  middle hall, and the hall up to the high hall's ledge. Jumping down needs no climb)
for (_lo, _at_lo), (_hi, _at_hi) in ((("ONI_MOUNTAIN_CAVE", (41, 39)), ("ONI_MOUNTAIN_CAVE_MIDDLE", (39, 41))),
                                     (("ONI_MOUNTAIN_CAVE_MIDDLE", (43, 26)), ("ONI_MOUNTAIN_CAVE_TOP", (41, 24)))):
    _mouth(_lo, K1[_lo], _at_lo, _hi, K1[_hi], _at_hi)
    K1[_lo].setdefault("labels", {})[K1[_lo]["art"][_at_lo[1]][_at_lo[0]]] = "CLIMB UP"
    K1[_hi].setdefault("labels", {})[K1[_hi]["art"][_at_hi[1]][_at_hi[0]]] = "CLIMB DOWN"
    K1[_lo].setdefault("barred", []).append({"tiles": [list(_at_lo)], "until": {"condition": ["pd_ride_climb"]}, "look": "unseen",
                                             "lines": ["(A shaft climbs away into the dark. The rock's too steep for your ride... for now.)"]})


def _pocket_mouths(cv, m, got, most=4):
    """12-11 (F5 plan 2, LOOK_PASS G3-1): a cave pocket with no way out, cut off only because the floor it ran on into
    went to an outdoor map (Oni's Maw: its open-air crater is Oni Mountain's, 1,522 tiles; 1,105 of the Maw's floor in
    pockets around it was shut) - joined to that outdoor ground where the two meet, as in Scarlet, where the crater and
    the Maw's floor are one: up to `most` mouths a pocket (cave tile and outdoor tile at most 2 cells apart and 1 m of
    height), the best in each 20 m patch, 6 tiles apart. No wall is opened: only floor the game walks on."""
    h = _walk_h(cv)
    gs = set(got)
    best = {}
    for k in [k for k in K1 if k not in K_CAVES]:
        A, oh = K1[k], None
        bx, bz = _cell(k, 0, 0)
        for x, y in got:
            if m["art"][y][x] not in OPEN:
                continue
            cx, cz = _cell(cv, x, y)
            for dx in range(-2, 3):
                for dz in range(-2, 3):
                    ox, oy = cx + dx - bx, bz - (cz + dz)
                    if not (0 <= oy < len(A["art"]) and 0 <= ox < len(A["art"][0])) or A["art"][oy][ox] not in OPEN:
                        continue
                    oh = _walk_h(k) if oh is None else oh
                    dh = abs(float(oh[oy, ox]) - float(h[y, x]))
                    if dh <= 1.0:
                        pk = (k, (cx + dx) // 10, (cz + dz) // 10)
                        sc = abs(dx) + abs(dz) + dh
                        if pk not in best or sc < best[pk][0]:
                            best[pk] = (sc, k, (ox, oy), (x, y))
    used = []
    for sc, k, at_o, at_c in sorted(best.values()):
        if len(used) >= most or any(abs(at_c[0] - u[0]) + abs(at_c[1] - u[1]) < 6 for u in used):
            continue
        if K1[k]["art"][at_o[1]][at_o[0]] not in OPEN or m["art"][at_c[1]][at_c[0]] not in OPEN or at_c not in gs:
            continue
        _mouth(k, K1[k], at_o, cv, m, at_c)
        used.append(at_c)
        K_MOUTHS.setdefault(cv, []).append((k, at_o, at_c))
    return used


def _maw_junction():
    """12-12: where Oni Mountain Cave's south tunnel forks, the floor is also in Oni's Maw's map, and the seams made all
    ~110 tiles of it ways out in both: nobody could cross it, and from the south mouth you ended in the Maw's little west
    ledge with no way back but a climb. The fork is the cave's floor; the Maw keeps one way through, (58,41), by that ledge.
    Before the scraps are shut below: a pocket of the Maw the fork alone let out gets its own mouth on the mountain."""
    maw, cave = K1["ONIS_MAW"], K1["ONI_MOUNTAIN_CAVE"]
    door, there = (58, 41), (22, 76)
    up = next(c for c, t in maw["exits"].items() if t == "ONI_MOUNTAIN_CAVE")
    back = next(c for c, t in cave["exits"].items() if t == "ONIS_MAW")
    assert maw["art"][door[1]][door[0]] == up and cave["art"][there[1]][there[0]] == back, "the fork has moved"
    for m, ch, keep, to, put in ((maw, up, door, there, "c"), (cave, back, there, door, ".")):
        for y, r in enumerate(m["art"]):
            for x, c in enumerate(r):
                if c == ch and (x, y) != keep:
                    r[x] = put
                    m["edge_to"].pop("%d,%d" % (x, y), None)
        m["edge_to"]["%d,%d" % keep] = list(to)
    maw["art"][41][57] = "."   # (the ledge's last step to the door: the cave's floor too since its levels were redrawn)


_maw_junction()


for _k in K_CAVES:   # (a cave's floor no mouth reaches - Oni's Maw's pockets cut off by the maw it gave the mountain - and
    _m = K1[_k]      #  any scrap under 10 tiles, its mouth with it: shut, so its balls stand on floor you can walk to)
    _art = _m["art"]
    _on = OPEN + ("/o" if _k.startswith("ONI_MOUNTAIN_CAVE") else "")   # (12-12: its levels hold together by climbs and the pool)
    _piece = {}
    for _y0, _r0 in enumerate(_art):
        for _x0, _c0 in enumerate(_r0):
            if (_x0, _y0) in _piece or not (_c0 in _on or _c0 in _m["exits"]):
                continue
            _got, _todo = [(_x0, _y0)], [(_x0, _y0)]
            _piece[(_x0, _y0)] = 1
            while _todo:
                _x, _y = _todo.pop()
                for _dx, _dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    _n = (_x + _dx, _y + _dy)
                    if (_n not in _piece and 0 <= _n[1] < len(_art) and 0 <= _n[0] < len(_art[0])
                            and (_art[_n[1]][_n[0]] in _on or _art[_n[1]][_n[0]] in _m["exits"])):
                        _piece[_n] = 1
                        _got.append(_n)
                        _todo.append(_n)
            if _k == "ONIS_MAW" and {(56, 42), (57, 41)} & set(_got):   # (the ledge and its step up to the fork's door)
                continue
            if len(_got) >= 10 and not any(_art[_y][_x] in _m["exits"] for _x, _y in _got):
                _pocket_mouths(_k, _m, _got)   # (12-11 LOOK_PASS G3-1: Oni's Maw's pockets beside the crater)
            if len(_got) < 10 or not any(_art[_y][_x] in _m["exits"] for _x, _y in _got):
                for _x, _y in _got:
                    _art[_y][_x] = "c"
                    _m["edge_to"].pop("%d,%d" % (_x, _y), None)
    _shut_lone_climbs(_m)   # (after the pockets: a climb they leave sealed in the rock)
    _left = {c for r in _art for c in r}
    for _ch in [c for c in _m["exits"] if c not in _left]:
        del _m["exits"][_ch]
for _k in ("MOSSUI_TOWN", "KITAKAMI_HALL"):   # (a town's map climbs its "/" slopes only with this - a route's always does; 12-12,
    K1[_k]["rock_climb"] = True               #  the Journal lane: the Hall's side by Fellhorn Gorge had no way on)
MT, KR, AH, KH, RR = (K1[k] for k in ("MOSSUI_TOWN", "KITAKAMI_ROAD", "APPLE_HILLS", "KITAKAMI_HALL", "REVELERS_ROAD"))
_kl = iter(LETTERS)
_door(MT, *_door_of("MOSSUI_TOWN", "MOSSUI_COMMUNITY_CENTER"), "house", "center", _kl)
MT["rooms"] = {"center": _room("MOSSUI_COMMUNITY_CENTER")}
MT["labels"] = {"center": "COMMUNITY CENTER"}
KC = MT["rooms"]["center"]
_kpts = {p["name"]: (p["x"], p["y"]) for p in GEO["MOSSUI_TOWN"]["points"] if p["kind"] == "counter"}
_add(MT, *_kpts["pos_talk_kaifuku"], {"text": "Pokemon Center", "action": "HEAL", "_look": NURSE})   # (the tent's counter)
_add(MT, *_kpts["pos_talk_waza_1"], {"text": "Shop", "action": "SHOP", "_look": CLERK})
CARMINE, KIERAN, BRIAR = "sheet:g5_carmine.png", "sheet:g5_kieran.png", "sheet:g5_briar.png"   # (12-09: their own Gen 5 sheets, Black 2's repainted - sources/paldea/drawn)
_OLD, _NEW = "not:beat_paldea_champion", "beat_paldea_champion"
BUS_STOP = _spot(KR, 221, 132)   # (Kitakami Road: the open tile nearest the file's fly spot at the bus stop, (1011.7, 338.8) m)
K_HALL_SPOT = (52, 50)   # (the Entrance Hall, by the front doors: Briar)
_add(HALL, *K_HALL_SPOT, [
    {"text": "Briar", "action": "EVENT", "_look": BRIAR, "condition": ["pd_treasure_hunt", "not:pd_kt_trip"], "event": {
        "lines": ["Briar: Oh! You must be the student signed up for the school trip. I'm Briar - a teacher at Blueberry Academy.",
                  "Briar: Every year we team up with another school for a trip, and this year it's the land of Kitakami!",
                  "Briar: Here, I'll add Kitakami's Pokedex to your phone... done. The bus is waiting outside!",
                  "(You board the bus. Mountains, rice fields... a long ride later, the bus pulls up in Kitakami.)"],
        "flag": "pd_kt_trip", "travel": "KITAKAMI", "land": [None, *BUS_STOP]}},
    {"text": "Briar", "action": "EVENT", "_look": BRIAR, "condition": ["pd_kt_trip"], "event": {
        "lines": ["Briar: Heading back to Kitakami? The bus is right outside - hop on!"],
        "travel": "KITAKAMI", "land": [None, *BUS_STOP]}}])
_add(KR, BUS_STOP[0] + 2, BUS_STOP[1], {"text": "Bus Driver", "action": "EVENT", "_look": "sheet:b2_c68.png",
                                       "condition": ["pd_kt_carmine2"], "event": {
    "lines": ["Bus Driver: Back to the Academy in Paldea? All aboard!"], "travel": "PALDEA_ACADEMY", "land": ["entrance", 47, 50]}})
# (G12 12-14: played, not told - Briar counts heads by the bus, a classmate's carsick, and she sends you on ahead)
KR.setdefault("scenes", []).append({"trigger": "enter", "condition": ["pd_kt_trip", "not:pd_kt_arrived"], "flag": "pd_kt_arrived",
                                    "call": ["(The bus pulls up at the stop on Kitakami Road.)"],
                                    "cast": [_here(KR, BRIAR, (BUS_STOP[0] - 2, BUS_STOP[1]), ["Briar: Everyone off! Let me count heads..."], stay=True),
                                             _here(KR, "sheet:g5_student_naranja_f1.png", (BUS_STOP[0] - 3, BUS_STOP[1] + 1),
                                                   ["Student: Ugh... all those bends... I think I need to sit down."], stay=True),
                                             {"as": 0, "lines": ["Briar: Oh dear. We'll wait here till she feels better.",
                                                                 "Briar: Could you go on ahead to Mossui Town, up the road? Tell them the group's on its way!"]}]})
# Carmine at Mossui: as you come into town she runs up from the Community Center and battles you
_KC_DOOR = _door_of("MOSSUI_TOWN", "MOSSUI_COMMUNITY_CENTER")
_CARMINE_AT = (_KC_DOOR[0], _KC_DOOR[1] + 2)
for _sfx, _c in (("", _OLD), ("_strong", _NEW)):
    MT.setdefault("scenes", []).append({
        "trigger": "enter", "condition": ["pd_kt_arrived", "not:pd_kt_carmine1_on", _c], "flag": "pd_kt_carmine1_on",
        "cast": [_cast(MT, CARMINE, _CARMINE_AT, ["Carmine: Hey! You there - you're the Paldean exchange student, right?",
                                                   "Carmine: Everybody's talking about you. So let's see what you've got!"],
                       stay=True, then="event:kitakami_carmine_1" + _sfx)]})
_add(MT, *_CARMINE_AT, [_ev("Carmine", CARMINE, "kitakami_carmine_1", ["pd_kt_carmine1_on", "not:pd_kt_carmine1", _OLD]),
                        _ev("Carmine", CARMINE, "kitakami_carmine_1_strong", ["pd_kt_carmine1_on", "not:pd_kt_carmine1", _NEW]),
                        _say("Carmine", "Carmine: The Community Center's right there. Go on in - we'll talk tomorrow.",
                             _look=CARMINE, condition=["pd_kt_carmine1", "not:pd_kt_night"])])
# the Community Center: the receptionist; the double doors north to bed; the morning - Kieran, then Carmine
_add(KC, 16, 8, _say("Receptionist", "Receptionist: Welcome to the Kitakami Community Center! Your room's through the double doors.",
                     _look="sheet:b2_c79.png"))
K_BED = (12, 2)
K_BED_OPTS = [{"text": "Double doors", "action": "EVENT", "no_tag": True, "_look": "none",
               "condition": ["pd_kt_carmine1", "not:pd_kt_night"], "event": {
    "lines": ["(You turn in for the night...)", "(...The next morning. Voices in the hall - Carmine, and a quiet boy beside her.)"],
    "flag": "pd_kt_night", "heal": True}},
              {"text": "Double doors", "action": "EVENT", "no_tag": True, "_look": "none",   # (D1-D: after the third signpost)
               "condition": ["pd_kt_kieran3", "not:pd_kt_night2"], "event": {
    "lines": ["(You turn in for the night. Kieran didn't come back to the Community Center...)",
              "(...The next morning. Carmine wants to see you at the house.)"],
    "flag": "pd_kt_night2", "heal": True}}]
_add(KC, *K_BED, K_BED_OPTS)
_K_MORN = (8, 8)
KC.setdefault("scenes", []).append({
    "trigger": {"zone": _zone(KC, *K_BED, 3)}, "condition": ["pd_kt_night", "not:pd_kt_kieran1_on"], "flag": "pd_kt_kieran1_on",
    "cast": [_cast(KC, CARMINE, _K_MORN, ["Carmine: Morning! This is my little brother, Kieran. You two are partners for the field work.",
                                          "Carmine: The assignment: take a photo at three signposts round Kitakami. Here - a Roto-Stick for selfies!"], stay=True),
             _cast(KC, KIERAN, (_K_MORN[0] + 2, _K_MORN[1]), ["Kieran: H-hi. ...Before we go - will you battle me?"], stay=True)]})
_add(KC, _K_MORN[0] + 2, _K_MORN[1], [_ev("Kieran", KIERAN, "kitakami_kieran_1", ["pd_kt_kieran1_on", "not:pd_kt_kieran1", _OLD]),
                                      _ev("Kieran", KIERAN, "kitakami_kieran_1_strong", ["pd_kt_kieran1_on", "not:pd_kt_kieran1", _NEW]),
                                      _say("Kieran", "Kieran: The first signpost's at Loyalty Plaza - through Apple Hills, west of town.",
                                           _look=KIERAN, condition=["pd_kt_kieran1"])])
_add(KC, *_K_MORN, [{"text": "Carmine", "action": "EVENT", "_look": CARMINE, "condition": ["pd_kt_kieran1", "not:pd_kt_carmine2"],
                     "event": {"lines": ["Carmine: Not bad! Looks like you two'll get along fine.",   # (D1-C: her second battle is the
                                         "Carmine: Right - partners. Three signposts, one photo at each. Loyalty Plaza first, through Apple Hills."],
                               "flag": "pd_kt_carmine2"}},                                              #  shack's, as in Scarlet)
                    _say("Carmine", "Carmine: Loyalty Plaza first - through Apple Hills. Don't get lost!", _look=CARMINE,
                         condition=["pd_kt_carmine2"])])
# the first signpost: Loyalty Plaza (Apple Hills), the file's su1_world_slsignboard at (859.4, 609.9) m
K_SIGN_1 = (92, 35)
_sx, _sy = K_SIGN_1   # (the board stands on the plaza's open paving: its own tile, as the Schoolyard's map board)
AH["art"][_sy][_sx] = "!"
K_SIGN_1 = (_sx, _sy)
AH["signs"] = [["LOYALTY PLAZA", "The first of Kitakami's signposts."]]
AH["sign_events"] = {"%d,%d" % K_SIGN_1: {"text": "Signpost", "action": "EVENT", "event": {
    "requires": ["pd_kt_carmine2"], "fail": ["(LOYALTY PLAZA. The tale of the Loyal Three, who drove the ogre out of Kitakami.)"],
    "lines": ["(LOYALTY PLAZA. Long ago an ogre came to Kitakami and stole the villagers' treasures...)",
              "(...three Pokemon - Okidogi, Munkidori and Fezandipiti - drove it away, and the village honours them as the Loyal Three.)",
              "Kieran: Got the photo! The next signpost's on the far side of Mossui Town - at Kitakami Hall."],
    "flag": "pd_kt_sign1", "done": ["(LOYALTY PLAZA. The statues of the Loyal Three stand watch over the plaza.)"]}}}
# ---- D1 part C (paldea-2 12-09): the Teal Mask's story to the true tale of the ogre - IGN's "Second Signpost and The
# Dreaded Den" and "The Mask Festival" (to Grandpa's story; the third signpost, the Loyal Three and Ogerpon are D1-D).
# Jacq and his Egg on Reveler's Road, just out of Mossui (a Sinnoh starter, at random)
_rr_ch = next(c for c, t in RR["exits"].items() if t == "MOSSUI_TOWN")
_rr_seam = sorted((x, y) for y, r in enumerate(RR["art"]) for x, c in enumerate(r) if c == _rr_ch)
K_JACQ = _spot(RR, _rr_seam[len(_rr_seam) // 2][0] + 6, _rr_seam[len(_rr_seam) // 2][1])
_add(RR, *K_JACQ, [{"text": "Jacq", "action": "EVENT", "_look": "sheet:g5_jacq.png", "condition": ["pd_kt_sign1", "not:pd_kt_egg"], "event": {
    "lines": ["Jacq: Well, if it isn't my favourite student! I'm here with the school trip too - fancy a picnic under this tree?",
              "(...)", "Jacq: Huh? What's this? An Egg, right here by the basket! ...You hang on to it - I've a feeling it's meant for you."],
    "gift_egg": [387, 390, 393], "requires": ["party_room"], "fail": ["Jacq: Your party's full! Make some room and come back for this Egg."],
    "flag": "pd_kt_egg"}},
    {"text": "Jacq", "action": "EVENT", "_look": "sheet:g5_jacq.png", "condition": ["pd_kt_egg"], "event": {   # (G2 12-14: the
        "world": "paldea_dex", "rewards": "kitakami",   #  Kitakami Pokedex's diploma and the Glimmering Charm, Bulbapedia)
        "lines": ["Jacq: Take good care of that Egg! I'd wager it's one of Sinnoh's first partners.",
                  "Jacq: And how's your Kitakami Pokedex coming along?"]}}])
# the second signpost: Kitakami Hall, the file's su1_world_slsignboard at (1368.1, 804.1) m, up Reveler's Road
K_SIGN_2 = (int((1368.1 - 1300.0) / 2), int((900.0 - 804.1) / 2))
KH["art"][K_SIGN_2[1]][K_SIGN_2[0]] = "!"
KH["signs"] = [["KITAKAMI HALL", "The second of Kitakami's signposts."]]
KH["sign_events"] = {"%d,%d" % K_SIGN_2: {"text": "Signpost", "action": "EVENT", "event": {
    "requires": ["pd_kt_sign1"], "fail": ["(KITAKAMI HALL. A tale of the Loyal Three is painted on the board.)"],
    "lines": ["(KITAKAMI HALL. The villagers made masks of the ogre and held a festival, to thank the Loyal Three...)",
              "(...and the ogre was never seen again. They say it lived in the Dreaded Den, high on Oni Mountain.)",
              "Kieran: Got the second photo! ...Hey. Do you want to see the ogre's den? It's up the mountain - through the arch."],
    "flag": "pd_kt_sign2", "done": ["(KITAKAMI HALL. The masks of the festival hang under the eaves.)"]}}}
# Kieran at the Dreaded Den: on the stone bridge by its mouth he battles you, then you look in
OM, DD = K1["ONI_MOUNTAIN"], K1["DREADED_DEN"]
_dd_mouth = next((x, y) for y, r in enumerate(OM["art"]) for x, c in enumerate(r) if OM["exits"].get(c) == "DREADED_DEN")
K_KIERAN_DEN = _spot(OM, _dd_mouth[0] + 3, _dd_mouth[1] + 1)
for _sfx, _c in (("", _OLD), ("_strong", _NEW)):
    OM.setdefault("scenes", []).append({
        "trigger": {"zone": _zone(OM, *_dd_mouth, 6)}, "condition": ["pd_kt_sign2", "not:pd_kt_kieran2_on", _c],
        "flag": "pd_kt_kieran2_on",
        "cast": [_cast(OM, KIERAN, K_KIERAN_DEN, ["Kieran: This is it - the Dreaded Den. ...Before we go in, battle me again.",
                                                  "Kieran: I've been training. I want to see if I've caught up to you."],
                       stay=True, then="event:kitakami_kieran_2" + _sfx)]})
_add(OM, *K_KIERAN_DEN, [_ev("Kieran", KIERAN, "kitakami_kieran_2", ["pd_kt_kieran2_on", "not:pd_kt_kieran2", _OLD]),
                         _ev("Kieran", KIERAN, "kitakami_kieran_2_strong", ["pd_kt_kieran2_on", "not:pd_kt_kieran2", _NEW]),
                         _say("Kieran", "Kieran: The den's just in there. Let's take a look.", _look=KIERAN,
                              condition=["pd_kt_kieran2", "not:pd_kt_den"])])
DD.setdefault("scenes", []).append({"trigger": "enter", "condition": ["pd_kt_kieran2", "not:pd_kt_den"], "flag": "pd_kt_den", "cast": [],
                                    "call": ["(The Dreaded Den. It's tiny - hardly room for anything to live in here.)",
                                             "Kieran: This is where the ogre lived? ...It's so small. It must have been lonely.",
                                             "(Outside, the sun is going down. The Mask Festival's about to start - back to Mossui, to Kieran's house!)"]})
# Kieran and Carmine's house in Mossui (north-west, behind the Community Center; the file has no room for it - its scenes
# are at the door, as in Scarlet): the festival clothes; Grandpa's true story the morning after the festival
K_HOUSE = (27, 23)
K_SHACK = (31, 24)
K_HOUSE_OPTS = [
    {"text": "Kieran's house", "action": "EVENT", "no_tag": True, "_look": "none", "condition": ["pd_kt_den", "not:pd_kt_garb"], "event": {
        "lines": ["(Kieran and Carmine's house. Their grandma dresses you in Kitakami's festival clothes - and hands you the Teal Style Card.)",
                  "Carmine: Lookin' good! Now - masks. They're in the shack out back. Come on!"],
        "flag": "pd_kt_garb", "gift_item": {"TEAL_STYLE_CARD": 1}}},   # (F12 12-13: the card in the Bag)
    {"text": "Kieran's house", "action": "EVENT", "no_tag": True, "_look": "none", "condition": ["pd_kt_festival", "not:pd_kt_truth"], "event": {
        "lines": ["Grandpa: Ah, our guest. Sit down - there's something about the Loyal Three you ought to hear."],
        "scene": "flashback", "title": "Long ago, in Kitakami...",   # (F12 12-13: the true tale as a memory, Jordan's sepia screen)
        "cast": ["mon:1017", "sheet:kx_hiker.png", "mon:1014", "mon:1015", "mon:1016"],
        "beats": [[-1, "Long ago, an ogre and a man of the mountain lived quietly together, far from the village."],
                  [0, "(The little ogre wore a teal mask the man had carved for it.)"],
                  [2, "(Three Pokemon came down from the hills - they wanted the masks for themselves.)"],
                  [-1, "They stole the ogre's masks and struck down its friend. The ogre fought them only to win him back."],
                  [-1, "But the village saw the ogre fighting - and called the three thieves heroes."]],
        "after": ["Grandpa: The ogre never stole anything. The ogre was Ogerpon. The story we tell at the festival is backwards.",
                  "Grandpa: ...That child you met last night, with the mask? Perhaps you've met the 'ogre' already.",
                  "(Kieran's waiting by the shop. The last signpost is at Paradise Barrens.)"],
        "flag": "pd_kt_truth"}}]   # (D1-D adds its stages; placed after them - one thing to do at a time, no pick menu)
_add(MT, *K_SHACK, [_ev("Carmine", CARMINE, "kitakami_carmine_3" + _sfx, ["pd_kt_garb", "not:pd_kt_carmine3", _c])
                    for _sfx, _c in (("", _OLD), ("_strong", _NEW))]
     + [_say("Carmine", "Carmine: Festival's at Kitakami Hall - up Reveler's Road. Let's go!", _look=CARMINE,
             condition=["pd_kt_carmine3", "not:pd_kt_festival"])])
# the Kitakami Mask Festival at Kitakami Hall: Kieran by the apple stall, Ogre Oustin' (told, not played), the masked
# child who drops the Teal Mask; then home to sleep
K_FEST = _spot(KH, K_SIGN_2[0] + 6, K_SIGN_2[1] - 4)
K_CHILD = _spot(KH, K_SIGN_2[0] + 12, K_SIGN_2[1] - 10)
KH.setdefault("scenes", []).append({"trigger": "enter", "condition": ["pd_kt_carmine3", "not:pd_kt_fest_on"], "flag": "pd_kt_fest_on",
                                    "cast": [], "call": ["(Lanterns over Kitakami Hall, drums, and stalls everywhere - the Mask Festival!)",
                                                         "(Kieran waves from the apple stall.)"]})
_add(KH, *K_FEST, [
    {"text": "Kieran", "action": "EVENT", "_look": KIERAN, "condition": ["pd_kt_fest_on", "not:pd_kt_oustin"], "event": {
        "world": "ogre_oustin", "story": True,   # (the festival's round with Kieran: Easy, the Exp. Charm after - src/world/ogre_oustin.py)
        "lines": ["Kieran: You came! Here - candy apples. And look, they're running Ogre Oustin'! Let's play - I'll guard!"],
        "after": ["Kieran: That was fun! ...Huh? Who's that over there, in the big mask?"],
        "flag": "pd_kt_oustin"}},
    {"text": "Kieran", "action": "EVENT", "_look": KIERAN, "condition": ["pd_kt_mask", "not:pd_kt_festival"], "event": {
        "lines": ["Kieran: What a night. ...I'm beat. Let's head back to the Community Center.",
                  "(You turn in for the night...)", "(...The next morning. Kieran says his grandpa wants to talk to you.)"],
        "flag": "pd_kt_festival", "heal": True, "travel": "MOSSUI_TOWN", "land": ["center", K_BED[0], K_BED[1] + 2]}},
    _say("Kieran", "Kieran: That child... who was it?", _look=KIERAN, condition=["pd_kt_oustin", "not:pd_kt_mask"])])
# Ogre Oustin's stall, any time after the festival's round: Easy, then Normal and Hard as you clear them (Bulbapedia)
_add(KH, K_FEST[0] + 3, K_FEST[1], {"text": "Ogre Oustin' stall", "action": "EVENT", "_look": "sheet:b2_c79.png", "condition": ["pd_kt_oustin"],
                                    "event": {"world": "ogre_oustin", "lines": ["Stall keeper: Ogre Oustin'! Gather the Berries, mind the ogre. Fancy a round?"]}})
# (G12 12-14: the chase played - talk to the child and it runs; it stops, looks back, and runs again, out of sight)
KH.setdefault("scenes", []).append({
    "trigger": "talk", "who": "Masked child", "condition": ["pd_kt_oustin", "not:pd_kt_mask"], "flag": "pd_kt_mask",
    "cast": [{"person": "Masked child", "emote": True, "lines": ["(A small figure in a teal mask watches the festival from the shadows...)"]},
             {"person": "Masked child", "path": [list(_spot(KH, K_CHILD[0] + 3, K_CHILD[1] - 2))], "face": "d",
              "lines": ["(It runs! It stops a little way off and looks back at you...)"]},
             {"person": "Masked child", "path": [list(_spot(KH, K_CHILD[0] + 7, K_CHILD[1] - 6))], "gone": True,
              "lines": ["(...and darts away again, out of sight. Something's left on the ground: a big teal mask, carved from wood.)"]},
             _cast(KH, CARMINE, (K_FEST[0], K_FEST[1] + 1),
                   ["Carmine: Whoa, what's that? A Teal Mask?! Nobody makes those... Where'd you even find it?"])]})
_add(KH, *K_CHILD, {"text": "Masked child", "action": "EVENT", "_look": "mon:1017", "condition": ["pd_kt_oustin", "not:pd_kt_mask"], "event": {
    "lines": ["(A small figure in a teal mask watches the festival from the shadows...)", "(It runs! You follow - it darts away again...)",
              "(...and it's gone, leaving its mask behind. A big teal mask, carved from wood.)",
              "Carmine: Whoa, what's that? A Teal Mask?! Nobody makes those... Where'd you even find it?"],
    "flag": "pd_kt_mask"}})
# F12 (12-13): the Mask Festival's stalls and crowd at Kitakami Hall, from the festival's start till you go home to sleep
# (pd_kt_fest_on -> pd_kt_festival). Ours: Scarlet's stalls are models round the plaza; here three keepers and a crowd that
# wanders, Black 2 townsfolk sheets. The lanterns are still only in the scene's words (skip list).
FEST_ON = ["pd_kt_fest_on", "not:pd_kt_festival"]
for _dx, _dy, _who, _look, _line in (
        (-4, 2, "Candy apple stall", "b2_c29", "Stall keeper: Candy apples! Kitakami's own, dipped fresh. Mind they don't stick to your mask!"),
        (-6, -1, "Mask stall", "b2_c40", "Stall keeper: Every mask here's an ogre's face. Wear one tonight and the Loyal Three'll keep you safe!"),
        (2, 4, "Yakisoba stall", "b2_c50", "Stall keeper: Hot noodles! Nothing better on a festival night.")):
    _add(KH, K_SIGN_2[0] + _dx, K_SIGN_2[1] + _dy, _say(_who, _line, _look="sheet:%s.png" % _look, condition=FEST_ON))
for _n, (_dx, _dy, _look, _line) in enumerate((
        (-2, 5, "b2_c11", "Villager: The drums start at sundown. Every year the same - and every year I cry."),
        (3, -3, "b2_c12", "Villager: My grandson made his mask himself. It looks more like a Snorlax..."),
        (-7, 3, "b2_c20", "Villager: To the Loyal Three! ...Though I've never seen them myself."),
        (5, 2, "b2_c21", "Villager: The candy apples sell out first. Hurry!"),
        (-3, -4, "b2_c22", "Villager: Have you tried Ogre Oustin'? My little one won't stop playing."),
        (6, -2, "b2_c30", "Villager: Kitakami only fills up like this once a year."),
        (0, 7, "b2_c31", "Villager: Look at the lanterns... it's beautiful tonight."),
        (-5, 7, "b2_c60", "Villager: Visitors from Paldea? Welcome, welcome!"))):
    _xy = _spot(KH, K_SIGN_2[0] + _dx, K_SIGN_2[1] + _dy)
    _add(KH, *_xy, _say("Villager", _line, _look="sheet:%s.png" % _look, condition=FEST_ON))
    KH.setdefault("moves", {})["%d,%d" % _xy] = {"m": "wander", "r": [1, 1]}
# Kieran by the shop the morning after: on to the third signpost (D1-D)
_add(MT, _kpts["pos_talk_waza_1"][0] + 2, _kpts["pos_talk_waza_1"][1] + 3,
     _say("Kieran", "Kieran: The last signpost's at Paradise Barrens - past Wistful Fields, south-west of Loyalty Plaza.",
          _look=KIERAN, condition=["pd_kt_truth", "not:pd_kt_sign3"]))
# ---- D1 part D (paldea-2 12-09; Jordan's D1 runs to Ogerpon's catch, D2 is after the story): The Teal Mask to its end - IGN's "Third Signpost", "Fighting the Loyal Three" and "Fighting and
# Capturing Ogerpon"; teams from Bulbapedia's Paradise Barrens, Crystal Pool, Loyalty Plaza, Wistful Fields and Dreaded Den
# pages (before / after The Way Home, as every Kitakami battle). Part A: the third signpost to Munkidori at the den.
PB, IP, WF, FG, CW = (K1[k] for k in ("PARADISE_BARRENS", "INFERNAL_PASS", "WISTFUL_FIELDS", "FELLHORN_GORGE", "CHILLING_WATERHEAD"))
K_SIGN_3 = _spot(PB, *_tile_at("PARADISE_BARRENS", 443.4, 1479.7))   # (the file's su1_world_slsignboard, (443.4, 1479.7) m)
PB["art"][K_SIGN_3[1]][K_SIGN_3[0]] = "!"
PB["signs"] = [["PARADISE BARRENS", "The last of Kitakami's signposts."]]
PB["sign_events"] = {"%d,%d" % K_SIGN_3: {"text": "Signpost", "action": "EVENT", "event": {
    "requires": ["pd_kt_truth"], "fail": ["(PARADISE BARRENS. A tale of the Loyal Three is painted on the board.)"],
    "lines": ["(PARADISE BARRENS. The Loyal Three rest at Loyalty Plaza, honoured by the village forever...)",
              "Kieran: That's the last photo. Assignment done. ...Hey. You saw the ogre at the festival, didn't you? And you didn't tell me."],
    "flag": "pd_kt_sign3", "done": ["(PARADISE BARRENS. The last signpost of the Loyal Three's tale.)"]}}}
K_KIERAN_3 = _spot(PB, K_SIGN_3[0] + 2, K_SIGN_3[1] + 2)
for _sfx, _c in (("", _OLD), ("_strong", _NEW)):
    PB.setdefault("scenes", []).append({
        "trigger": {"zone": _zone(PB, *K_SIGN_3, 6)}, "condition": ["pd_kt_sign3", "not:pd_kt_kieran3_on", _c], "flag": "pd_kt_kieran3_on",
        "cast": [_cast(PB, KIERAN, K_KIERAN_3, ["Kieran: I wanted to see it more than anyone. And you kept it to yourself!",
                                                "Kieran: Battle me. Right now."], stay=True, then="event:kitakami_kieran_3" + _sfx)]})
_add(PB, *K_KIERAN_3, [_ev("Kieran", KIERAN, "kitakami_kieran_3" + _sfx, ["pd_kt_kieran3_on", "not:pd_kt_kieran3", _c])
                       for _sfx, _c in (("", _OLD), ("_strong", _NEW))])
# the morning after: Carmine at the house - Ogerpon's mask is cracked; a Crystal Cluster from the Crystal Pool would mend it
K_HOUSE_OPTS += [
    {"text": "Kieran's house", "action": "EVENT", "no_tag": True, "_look": "none", "condition": ["pd_kt_night2", "not:pd_kt_pool_on"], "event": {
        "lines": ["Carmine: Kieran's sulking in his room. Forget him for now - look at this mask. It's cracked.",
                  "Carmine: Grandpa says a Crystal Cluster from the Crystal Pool could mend it. That's up past Infernal Pass, on top of Oni Mountain. Let's go!"],
        "flag": "pd_kt_pool_on"}},
    {"text": "Kieran's house", "action": "EVENT", "no_tag": True, "_look": "none", "condition": ["pd_kt_milotic", "not:pd_kt_stolen"], "event": {
        "lines": ["Carmine: We're back - Kieran? ...KIERAN! He's gone, and the Teal Mask's gone with him!",
                  "Carmine: He'll have gone to Loyalty Plaza. Hurry!"],
        "flag": "pd_kt_stolen"}}]
# the Crystal Pool, inside Infernal Pass's ring road at the summit (the file's fly spot, (970.2, 1053.7) m): Carmine, and a Milotic
K_POOL = _spot(IP, *_tile_at("INFERNAL_PASS", 970.2, 1053.7))
_add(IP, *K_POOL, [_say("Carmine", "Carmine: There - in the pool! A Milotic, guarding the Crystal Cluster. Let's take it on together!",
                         _look=CARMINE, condition=["pd_kt_pool_on", "not:pd_kt_milotic"])]
     + [_say("Carmine", "Carmine: Got the Crystal Cluster! Back to the house - the mask's as good as fixed.", _look=CARMINE,
             condition=["pd_kt_milotic", "not:pd_kt_stolen"])])
_add(IP, K_POOL[0] + 2, K_POOL[1], [_ev("Milotic", "mon:350", "kitakami_milotic" + _sfx, ["pd_kt_pool_on", "not:pd_kt_milotic", _c], color="RED")
                                    for _sfx, _c in (("", _OLD), ("_strong", _NEW))])   # (the battle on Milotic itself, Carmine beside you)
# Loyalty Plaza: Kieran with the Teal Mask (F12 12-14: at the plaza itself, as in Scarlet - the file's Loyal Three Monument,
# objects_un_dlc1_slplaza01 at (938.4, 593.5) m, its story spots sdc01_0320/0330 just west of it: Kieran at (934.0, 594.2),
# Carmine at (929.5, 594.8). The orienteering signpost (K_SIGN_1) stands 40 m west, by the gateway.)
K_MONUMENT = _tile_at("APPLE_HILLS", 938.36, 593.48)
K_KIERAN_4 = _spot(AH, *_tile_at("APPLE_HILLS", 934.0, 594.2))
K_PLAZA = _spot(AH, K_KIERAN_4[0] - 4, K_KIERAN_4[1])   # (where you stop, facing him and the monument behind him)
K_VIEW_S = _spot(AH, K_MONUMENT[0], K_MONUMENT[1] + 4)   # (just south of it: Mochi Mayhem's crowd is placed from here)
K_VIEW = _spot(AH, K_MONUMENT[0] - 5, K_MONUMENT[1])   # (the monument's scenes: you before its steps on the west, facing east, the camera's
#  way - its front, the three small statues under the roof, Kieran and Carmine beside you all in view; 12-15 looks: it was the
#  south, where only the roof's side shows)
# The monument itself: Scarlet's own model (kanto_handoff/paldea_rom_tools, scratch monument_props.py ->
# assets/3d/unova/prop_sv_loyal_monument.npz, the model's whole parts; prop_sv_loyal_rubble.npz, the parts its demo d620
# leaves once it breaks). Whole till the Loyal Three wake, rubble till the "We Love Loyalty Plaza" drive rebuilds it
# (src/world/kitakami_drive.py), then whole again, as in Scarlet. It stands on its own 3 x 5 tiles, which it shuts.
_MON_TILES = [[K_MONUMENT[0] + dx, K_MONUMENT[1] + dy] for dy in range(-2, 3) for dx in range(-1, 2)]
_MON_SAY = {"lines": ["(The Loyal Three Monument. Statues of Okidogi, Munkidori and Fezandipiti stand over their resting place.)"]}
AH.setdefault("barred", []).extend([
    {"tiles": _MON_TILES, "look": "prop:sv_loyal_monument", "flag": "pd_kt_monument_broken", "on_bump": _MON_SAY},
    {"tiles": _MON_TILES, "look": "prop:sv_loyal_rubble", "when": {"condition": ["pd_kt_monument_broken"]}, "flag": "pd_kt_monument_fixed",
     "on_bump": {"lines": ["(All that's left of the Loyal Three Monument is broken stone.)"]}},
    {"tiles": _MON_TILES, "look": "prop:sv_loyal_monument", "when": {"condition": ["pd_kt_monument_fixed"]},
     "on_bump": {"lines": ["(The Loyal Three Monument, rebuilt - every scratch and mark just as it was.)"]}}])
for _sfx, _c in (("", _OLD), ("_strong", _NEW)):
    AH.setdefault("scenes", []).append({
        "trigger": {"zone": _zone(AH, *K_PLAZA, 6)}, "condition": ["pd_kt_stolen", "not:pd_kt_kieran4_on", _c], "flag": "pd_kt_kieran4_on",
        "cast": [{"you": [list(K_PLAZA)], "face": "r"},
                 _cast(AH, KIERAN, K_KIERAN_4, ["Kieran: Don't come any closer. Ogerpon was supposed to be MY friend.",
                                                "Kieran: If I beat you, the mask stays with me!"], to=list(K_KIERAN_4), face="l",
                       stay=True, then="event:kitakami_kieran_4" + _sfx)]})
_add(AH, *K_KIERAN_4, [_ev("Kieran", KIERAN, "kitakami_kieran_4" + _sfx, ["pd_kt_kieran4_on", "not:pd_kt_kieran4", _c])
                       for _sfx, _c in (("", _OLD), ("_strong", _NEW))])
# The Loyal Three Monument breaks (F12 12-14, as in Scarlet - Bulbapedia's Loyalty Plaza page; the words our own): Kieran
# strikes a fencepost, hands back the mask and runs home; the monument rumbles, shakes, and a pillar of purple light takes
# it (pd_kt_monument_broken: the rubble from then on); the Loyal Three stand on its rubble, Carmine runs up, and they
# race off towards Kitakami Hall. You stand facing it from the west, so the camera has all of them in view.
_L3 = ((1014, "Okidogi", (0, -2)), (1015, "Munkidori", (1, 0)), (1016, "Fezandipiti", (0, 2)))   # (spread across the
#  rubble side to side, as the camera looks at it from the west)
AH["scenes"].append({
    "trigger": {"zone": _zone(AH, *K_PLAZA, 9)}, "condition": ["pd_kt_kieran4", "not:pd_kt_loyal_wake"], "flag": "pd_kt_loyal_wake",
    "cast": [{"you": [list(K_VIEW)], "face": "r"},
             {"sheet": KIERAN, "from": list(K_KIERAN_4), "to": [K_VIEW[0], K_VIEW[1] + 1], "face": "u", "lines": [
                 "(Kieran slams his fist into one of the monument's stone fenceposts. A faint purple mist seeps out of it...)",
                 "Kieran: ...Here. Take the stupid mask. I don't want it anymore."], "leave": [K_VIEW[0] - 14, K_VIEW[1]]},
             {"you": [], "face": "r", "shake": 1600, "lines": [
                 "(A low rumble comes from the Loyal Three Monument...)", "(The ground shakes harder and harder -)",
                 "(- and a pillar of purple light bursts from the monument, straight up into the sky!)"],
              "set_flag": "pd_kt_monument_broken"}] +
            [{"sheet": "mon:%d" % _pid, "from": [K_MONUMENT[0] + _dx, K_MONUMENT[1] + _dy], "path": [[K_MONUMENT[0] + _dx, K_MONUMENT[1] + _dy]],
              "face": "l", "stay": True, "cry": _pid, "lines": ["(%s stands on the broken stones!)" % _nm], **({"concurrent": True} if _k else {})}
             for _k, (_pid, _nm, (_dx, _dy)) in enumerate(_L3)] +
            [{"sheet": CARMINE, "from": [K_VIEW[0] - 10, K_VIEW[1]], "to": [K_VIEW[0], K_VIEW[1] - 1], "face": "r", "stay": True,
              "lines": ["Carmine: What was that light?! ...No way. The Loyal Three? They're ALIVE?!",
                        "Carmine: H-hey! What do you want?"]},
             {"as": 3, "lines": ["(The Loyal Three mutter among themselves... then turn and race off towards Kitakami Hall!)"],
              "leave_path": [[K_MONUMENT[0] + 30, K_MONUMENT[1]]]},
             {"as": 4, "concurrent": True, "leave_path": [[K_MONUMENT[0] + 30, K_MONUMENT[1]]]},
             {"as": 5, "concurrent": True, "leave_path": [[K_MONUMENT[0] + 30, K_MONUMENT[1]]]},
             {"as": 6, "lines": ["Carmine: Kitakami Hall... Grandpa's there! Come on - we've got to warn the caretaker!"],
              "leave_path": [[K_VIEW[0] - 14, K_VIEW[1]]]}]})
# The monument rebuilt (F12 12-14, Bulbapedia's Caretaker page): once the drive reaches $1,000,000 the caretaker waits at the
# plaza to show you. (Scarlet's Hurray! emote and Flashy Festival Jinbei: no emotes or clothes here - skip list.)
AH["scenes"].append({
    "trigger": {"zone": _zone(AH, *K_PLAZA, 6)}, "condition": ["pd_kt_monument_fixed", "not:pd_kt_monument_seen"], "flag": "pd_kt_monument_seen",
    "cast": [{"you": [list(K_VIEW)], "face": "r"},
             {"sheet": "sheet:b2_c79.png", "from": [K_VIEW[0], K_VIEW[1] + 4], "to": [K_VIEW[0], K_VIEW[1] + 1], "face": "r",
              "lines": ["Caretaker: Ohhh... would you just look! Thanks to the \"We Love Loyalty Plaza\" drive, the old monument's reborn!",
                        "Caretaker: They copied every scratch and mark - you'd never know it isn't the very same stone!",
                        "Caretaker: Just what the village needed... to bring in more tourists for their photos! Hurray! Hurray!",
                        "Caretaker: Hmm... perhaps my next goal should be a stylish cafe at Loyalty Plaza..."],
              "leave": [K_VIEW[0] - 14, K_VIEW[1] + 1]}]})
# Kitakami Hall: the caretaker at the big shrine - the Loyal Three are after Ogerpon, at the Dreaded Den
K_CARETAKER = _spot(KH, K_SIGN_2[0] - 6, K_SIGN_2[1] - 6)
_add(KH, *K_CARETAKER, [{"text": "Caretaker", "action": "EVENT", "_look": "sheet:b2_c79.png", "condition": ["pd_kt_kieran4", "not:pd_kt_caretaker"], "event": {
    "lines": ["Caretaker: The Loyal Three came tearing through here! They went up Oni Mountain - towards the Dreaded Den.",
              "Caretaker: If that ogre's weak from losing its mask, they mean to finish it!",
              "(You hand the Teal Mask and the Crystal Cluster to Carmine, and run for the den.)"],
    "flag": "pd_kt_caretaker"}},
    _say("Caretaker", "Caretaker: The Loyal Three... I never thought I'd see them alive.", _look="sheet:b2_c79.png",
         condition=["pd_kt_caretaker", "not:pd_kt_ogerpon"]),
    {"text": "Caretaker", "action": "EVENT", "_look": "sheet:b2_c79.png", "condition": ["pd_kt_ogerpon"],   # (F12 12-14: the
     "event": {"world": "kitakami_drive"}}])   # "We Love Loyalty Plaza" drive, src/world/kitakami_drive.py, as in Scarlet)
# the Dreaded Den: Munkidori attacks as you come to the stone bridge (Kieran's den battle spot)
K_MUNKI_DEN = _spot(OM, K_KIERAN_DEN[0], K_KIERAN_DEN[1] + 2)
for _sfx, _c in (("", _OLD), ("_strong", _NEW)):
    OM.setdefault("scenes", []).append({
        "trigger": {"zone": _zone(OM, *_dd_mouth, 6)}, "condition": ["pd_kt_caretaker", "not:pd_kt_munki1_on", _c], "flag": "pd_kt_munki1_on",
        "cast": [_cast(OM, "mon:1015", K_MUNKI_DEN, ["(The Loyal Three stand before the Dreaded Den. Munkidori leaps at you!)"],
                       stay=True, then="event:kitakami_munkidori_1" + _sfx)]})
_add(OM, *K_MUNKI_DEN, [_ev("Munkidori", "mon:1015", "kitakami_munkidori_1" + _sfx, ["pd_kt_munki1_on", "not:pd_kt_munki1", _c], color="RED")
                        for _sfx, _c in (("", _OLD), ("_strong", _NEW))])
# Part B: Ogerpon comes to Mossui; three villagers say where the Loyal Three went
_K_HINTS = (("Boy", "sheet:b2_c1.png", _kpts["pos_talk_kaifuku"][0] + 3, _kpts["pos_talk_kaifuku"][1] + 4, "pd_kt_hint_oki",
             "Boy: A huge dog-thing went stomping off to Paradise Barrens - way up the north end!"),
            ("Old man", "sheet:b2_c79.png", 8, 40, "pd_kt_hint_munki",
             "Old man: The monkey one? It was by Wisteria Pond, at the far south-east of Wistful Fields."),
            ("Woman", "sheet:b2_c20.png", 41, 36, "pd_kt_hint_fez",
             "Woman: That beautiful bird? I saw it flying round the top of Oni Mountain, on the east side - by the big cave up there."))
for _nm, _lk, _hx, _hy, _hf, _hl in _K_HINTS:
    _add(MT, _hx, _hy, [{"text": _nm, "action": "EVENT", "_look": _lk, "condition": ["pd_kt_munki1", "not:" + _hf],
                          "event": {"lines": [_hl], "flag": _hf}},
                         _say(_nm, _hl, _look=_lk, condition=[_hf])])
MT.setdefault("scenes", []).append({"trigger": "enter", "condition": ["pd_kt_munki1", "not:pd_kt_og_town"], "flag": "pd_kt_og_town",
                                    "cast": [], "call": ["(Ogerpon follows you into Mossui Town, hiding behind you. The villagers stare...)",
                                                         "Carmine: Ask around - somebody must've seen where the Loyal Three went."]})
# the Loyal Three, grown huge like Titans (Carmine fights alongside you): their masks back. "big": the size each stands at in
# Scarlet's own scenes (sdc01_3gods_a / _b / _c: 3, 4.5 and 3.75 times)
_K_THREE = (("PARADISE_BARRENS", "Okidogi", "okidogi", 1014, 3.0, ["pd_kt_hint_oki"], "pd_kt_okidogi", _spot(PB, len(PB["art"][0]) // 2, 20)),
            ("WISTFUL_FIELDS", "Munkidori", "munkidori_2", 1015, 4.5, ["pd_kt_hint_munki"], "pd_kt_munki2",
             _spot(WF, len(WF["art"][0]) - 30, len(WF["art"]) - 30)),
            # (G13, 12-15: outside the cave's low mouth, over Fellhorn Gorge - the file's spot is (491, 158), across the seam)
            ("ONI_MOUNTAIN", "Fezandipiti", "fezandipiti", 1016, 3.75, ["pd_kt_hint_fez", "pd_kt_fez_seen"], "pd_kt_fezan", _spot(OM, 486, 158)))
K_THREE_AT = {}
for _gk, _nm, _ek, _pid, _big, _hf, _vf, _at in _K_THREE:
    K_THREE_AT[_nm] = (_gk, _at)
    _add(K1[_gk], *_at, [_ev(_nm, "mon:%d" % _pid, "kitakami_" + _ek + _sfx, _hf + ["not:" + _vf, _c], color="RED", big=_big)
                         for _sfx, _c in (("", _OLD), ("_strong", _NEW))])
# G13 (Jordan 12-15): Fezandipiti sighted, as Scarlet stages it (sdc01_3gods_c_before): stepping out on the mountain's high east
# ledge - its event spot, tile (410, 173) - you see it hanging in the air off the edge at (422, 177), 3.75 times its size, 327 m
# up; it calls, and flies off past you into the cave's high mouth. You follow it down through Chilling Waterhead and out of
# the low one, where Carmine catches up and the battle starts (sdc01_3gods_c).
K_FEZ_SKY, K_FEZ_MOUTH = [422, 177], [398, 177]
OM["scenes"].append({
    "trigger": {"zone": _zone(OM, 410, 173, 6)}, "condition": ["pd_kt_hint_fez", "not:pd_kt_fez_seen", "not:pd_kt_fezan"], "flag": "pd_kt_fez_seen",
    "cast": [{"sheet": "mon:1016", "from": K_FEZ_SKY, "to": K_FEZ_SKY, "fly": True, "big": 3.75, "air": 163.5, "cry": 1016,
              "look": [420, 181, 162.5], "wait": 70, "lines": ["Fezandipiti: Yip-ip-ippy!"], "stay": True},
             {"as": 0, "path": [K_FEZ_MOUTH], "fly": True, "big": 3.75, "air": [163.5, 161.2], "look": [406, 182, 161.0]},
             {"you": [], "face": "l", "look": "you",
              "lines": ["(Fezandipiti flew into the cave! It must come out somewhere on the far side - after it!)"]}]})
for _sfx, _c in (("", _OLD), ("_strong", _NEW)):
    OM["scenes"].append({
        "trigger": {"zone": _zone(OM, 483, 164, 6)}, "condition": ["pd_kt_fez_seen", "not:pd_kt_fez_on", "not:pd_kt_fezan", _c], "flag": "pd_kt_fez_on",
        "cast": [{"you": [], "look": [485, 162, 88.0], "wait": 80},   # (there it is, over the gorge)
                 _cast(OM, CARMINE, (479, 169), ["Carmine: There you are! And there's Fezandipiti - look at the size of it!",
                                                 "Carmine: No more flying off. Let's get that mask back, together!"], stay=True, look="you",
                       then="event:kitakami_fezandipiti" + _sfx)]})
MT["scenes"].append({"trigger": "enter", "condition": ["pd_kt_okidogi", "pd_kt_munki2", "pd_kt_fezan", "not:pd_kt_hailed"], "flag": "pd_kt_hailed",
                     "cast": [], "call": ["(The whole village has gathered. They've heard what the Loyal Three really were...)",
                                          "Villager: Ogerpon... we were wrong about you. For all these years. Thank you, ogre of Kitakami.",
                                          "Carmine: Come on - let's take Ogerpon home, to the Dreaded Den."]})
# the Dreaded Den: Kieran's last battle for Ogerpon, then Ogerpon itself - three masks, and the Teal Mask to catch it
for _sfx, _c in (("", _OLD), ("_strong", _NEW)):
    OM["scenes"].append({
        "trigger": {"zone": _zone(OM, *_dd_mouth, 6)}, "condition": ["pd_kt_hailed", "not:pd_kt_kieran5_on", _c], "flag": "pd_kt_kieran5_on",
        "cast": [_cast(OM, KIERAN, K_KIERAN_DEN, ["Kieran: Ogerpon wants to go with you. ...No. It should be me.",
                                                  "Kieran: Whoever wins takes Ogerpon. Battle me!"], stay=True, then="event:kitakami_kieran_5" + _sfx)]})
OM["people"][[i for i, o in enumerate(OM["people"]) if isinstance(o, list) and any(c.get("_from_event") == "kitakami_kieran_2" for c in o)][0]] += [
    _ev("Kieran", KIERAN, "kitakami_kieran_5" + _sfx, ["pd_kt_kieran5_on", "not:pd_kt_kieran5", _c]) for _sfx, _c in (("", _OLD), ("_strong", _NEW))]
_OG = []
for _ph, _mask in enumerate(("hearthflame", "wellspring", "cornerstone")):
    _OG += [_ev("Ogerpon (%s Mask)" % _mask.title(), "mon:1017:%s_mask" % ("fire", "water", "rock")[_ph], "kitakami_ogerpon_%s%s" % (_mask, _sfx),   # (its masks'
                                                                                                           #  own following sheets)
                ["pd_kt_kieran5"] + (["pd_kt_og_%s" % ("hearthflame", "wellspring")[_ph - 1]] if _ph else []) + ["not:pd_kt_og_" + _mask, _c],
                color="RED") for _sfx, _c in (("", _OLD), ("_strong", _NEW))]
for _lv, _c in ((20, _OLD), (70, _NEW)):
    _OG.append({"text": "Ogerpon", "action": "EVENT", "color": "RED", "_look": "mon:1017",
                "condition": ["pd_kt_og_cornerstone", {"any": ["not:pd_kt_ogerpon", "legend_back:pd_kt_ogerpon"]}, _c],
                "event": {"world": "walked_legend", "lines": ["(Ogerpon puts on the Teal Mask. Its last mask - it's tired, but it won't give up!)"],
                          "legend": {"id": 1017, "name": "Ogerpon", "level": _lv, "victory_flag": "pd_kt_ogerpon"}}})
_add(DD, *next((x, y) for y, r in enumerate(DD["art"]) for x, c in enumerate(r) if c in OPEN), _OG)
K_HOUSE_OPTS.append({"text": "Kieran's house", "action": "EVENT", "no_tag": True, "_look": "none",
                     "condition": ["pd_kt_ogerpon", "not:pd_kt_masks"], "event": {
    "lines": ["Grandpa: So Ogerpon chose you. Then these are Ogerpon's too - the three masks you won back from the Loyal Three. Take good care of them, and of Ogerpon."],
    "gift_item": {"HEARTHFLAME_MASK": 1, "WELLSPRING_MASK": 1, "CORNERSTONE_MASK": 1}, "flag": "pd_kt_masks"}})
# Loyalty Plaza: Carmine's last battle, with Ogerpon in your party; then the village, and the end of the school trip
_add(AH, *_spot(AH, *_tile_at("APPLE_HILLS", 929.5, 594.8)), [_ev("Carmine", CARMINE, "kitakami_carmine_4" + _sfx, ["pd_kt_masks", "party_has:1017", "not:pd_kt_carmine4", _c])
                                            for _sfx, _c in (("", _OLD), ("_strong", _NEW))]
     + [_say("Carmine", "Carmine: Bring Ogerpon along - I want to battle the both of you!", _look=CARMINE,
             condition=["pd_kt_masks", "not:party_has:1017", "not:pd_kt_carmine4"])])
MT["scenes"].append({"trigger": "enter", "condition": ["pd_kt_carmine4", "not:pd_kt_done"], "flag": "pd_kt_done",
                     "cast": [], "call": ["(A crowd outside the Community Center: the school trip's last day.)",
                                          "Carmine: Kitakami's going to miss you. And Ogerpon's got a real friend now.",
                                          "Kieran: ...I'm going to get stronger. Next time, I'll beat you. Wait and see.",
                                          "(The Teal Mask: the school trip to Kitakami is over.)"]})
_add(MT, *K_HOUSE, K_HOUSE_OPTS)
# ---- D2 (paldea-2 12-09): after The Teal Mask's story (pd_kt_done) - Bulbapedia's "After catching Ogerpon" sections:
# the Loyal Three back where they were beaten, Lv 70, to catch (Fezandipiti on Oni Mountain); the Kitakami Ogre Clan - seven
# at the file's sp_trainer spots (Kanemitsu and Raikiri, whose spots fall outside our maps, by hand), then Muramasa at Kitakami
# Hall; Perrin and the Bloodmoon Beast in the Timeless Woods; O'Nare of the Glitterati in Apple Hills.
_POST = "pd_kt_done"


def _people_with(m, key):
    """The person (option list) on map m holding the event `key`."""
    return [o for o in m["people"] if isinstance(o, list) and any(isinstance(c, dict) and c.get("_from_event") == key for c in o)][0]


def _legend(name, pid, lv, vf, lines, cond=None, look=None, rematch=False, hp_mult=None, title=None, moves=None):
    return {"text": name, "action": "EVENT", "color": "RED", "_look": look or "mon:%d" % pid,
            "condition": (cond or [_POST]) + [{"any": ["not:" + vf, "legend_back:" + vf]}],
            "event": {"world": "walked_legend", "lines": lines, "legend": dict({"id": pid, "name": name, "level": lv, "victory_flag": vf},
                                                                            **({"rematch": True} if rematch else {}),
                                                                            **({"hp_mult": hp_mult, "title": title or name} if hp_mult else {}),
                                                                            **({"moves": moves} if moves else {}))}}


for _nm, _gk, _pid, _ek in (("Okidogi", "PARADISE_BARRENS", 1014, "kitakami_okidogi"), ("Munkidori", "WISTFUL_FIELDS", 1015, "kitakami_munkidori_2")):
    _people_with(K1[_gk], _ek).append(_legend(_nm, _pid, 70, "pd_kt_catch_" + _nm.lower(),
                                             ["(%s is back, its usual size again - and it's spoiling for a fight!)" % _nm]))
K_FEZ_POST = _spot(OM, K_KIERAN_DEN[0] - 20, K_KIERAN_DEN[1] - 30)
_add(OM, *K_FEZ_POST, [_legend("Fezandipiti", 1016, 70, "pd_kt_catch_fezandipiti",
                               ["(Fezandipiti preens on the mountainside. It hasn't forgotten you - and it wants a rematch!)"])])
# the Kitakami Ogre Clan: masked trainers who think they're the real ogres; beat all seven and their boss turns up at the Hall
K_OGRE = {}
_OGRE_SPOTS = (("Masamune", "MOSSFELL_CONFLUENCE", (39, 68)), ("Hasebe", "FELLHORN_GORGE", (106, 120)),
               ("Kunitsuna", "ONI_MOUNTAIN", (362, 370)), ("Munechika", "ONI_MOUNTAIN", (56, 128)), ("Kotetsu", "ONI_MOUNTAIN_CAVE_MIDDLE", (45, 28)),
               ("Kanemitsu", "PARADISE_BARRENS", (len(PB["art"][0]) // 3, len(PB["art"]) // 2)),
               ("Raikiri", "APPLE_HILLS", (len(AH["art"][0]) // 2, len(AH["art"]) // 3)))
# (F13 12-13, Jordan via Sprites: Kotetsu is down the pit by the Crystal Pool, "a hole beside a pool that is never dark" -
#  our high cave opens on the pool's south-east side and its shaft drops to the middle hall at (43,26): he waits at its foot)
_OGRE_F = {"Raikiri", "Hasebe", "Kanemitsu", "Kotetsu"}   # (12-13: the masked sheets, dev/builders/paldea_walkers.py; who is
#  which as Bulbapedia's VS pictures: F_1 Raikiri, Kanemitsu, Kotetsu; F_2 Hasebe; M_1 the others; M_2 Muramasa)
for _nm, _gk, (_x, _y) in _OGRE_SPOTS:
    _at = _spot(K1[_gk], _x, _y)
    _oglook = "sheet:g5_ogre_clan_%s.png" % ("f" if _nm in _OGRE_F else "m")
    K_OGRE[_nm] = (_gk, _at)
    _add(K1[_gk], *_at, [_ev(_nm, _oglook, "kitakami_ogre_" + _nm.lower(), [_POST, "not:pd_kt_ogre_" + _nm.lower()], color="RED"),
                         _say(_nm, "%s: The Ogre Clan doesn't forget a defeat. ...Our boss waits at Kitakami Hall." % _nm,
                              _look=_oglook, condition=["pd_kt_ogre_" + _nm.lower()])])
_OGRE_ALL = ["pd_kt_ogre_" + n.lower() for n, _g, _a in _OGRE_SPOTS]
K_MURAMASA = _spot(KH, K_SIGN_2[0] + 6, K_SIGN_2[1])
_add(KH, *K_MURAMASA, [_ev("Muramasa", "sheet:g5_ogre_clan_m.png", "kitakami_ogre_muramasa", _OGRE_ALL + ["not:pd_kt_ogre_muramasa"], color="RED"),
                       _say("Muramasa", "Muramasa: The Ogre Clan is finished. ...Kitakami already has its ogre, it seems - and a kind one.",
                            _look="sheet:g5_ogre_clan_m.png", condition=["pd_kt_ogre_muramasa"])])
# Perrin the photographer (Scarlet: after 150 in the Kitakami Pokedex; src/world/paldea_dex.py) - a battle to prove yourself, then the Timeless Woods
PERRIN = "sheet:pd_perrin.png"   # (her fan sheet, dev/builders/paldea_perrin.py; was Black 2's class woman)
K_PERRIN = _spot(MT, K_HOUSE[0] + 8, K_HOUSE[1] + 4)
_add(MT, *K_PERRIN, [_ev("Perrin", PERRIN, "kitakami_perrin", [_POST, "world:paldea_dex:kitakami:150", "not:pd_kt_perrin"]),
                     _say("Perrin", "Perrin: A Trainer who knows Kitakami's Pokemon - fill 150 pages of your Kitakami Pokedex, then talk to me.",
                          _look=PERRIN, condition=[_POST, "not:world:paldea_dex:kitakami:150", "not:pd_kt_perrin"]),
                     _say("Perrin", "Perrin: The Bloodmoon Beast lives in the Timeless Woods. Meet me there!", _look=PERRIN,
                          condition=["pd_kt_perrin", "not:pd_kt_ursaluna"]),
                     {"text": "Perrin", "action": "EVENT", "_look": PERRIN, "condition": ["pd_kt_ursaluna", "not:pd_kt_perrin_done"], "event": {
                         "lines": ["Perrin: I got the shot! Thanks to you, I remember why I picked up a camera in the first place.",
                                   "Perrin: Take these - a Choice Scarf, and a Growlithe from Hisui. It's been my partner on the road."],
                         "gift_item": {"CHOICE_SCARF": 1}, "gift_pokemon": 2039, "gift_level": 15, "flag": "pd_kt_perrin_done"}},
                     _say("Perrin", "Perrin: Every photo I take now, I think of that night in the woods.", _look=PERRIN,
                          condition=["pd_kt_perrin_done"])])
KW = K1["KITAKAMI_WILDS"]
# (G14 12-15: Scarlet's own spots - s1_side02_0030 / _0035 / _0050 - and her photo survey, src/world/paldea_photos.py: the
#  meeting, where Ariados drops out of the trees; her tent; ten kinds photographed on a foggy night; then the Beast in the north)
K_WOODS, K_CAMP, K_BEAST = (425, 242), (429, 240), (416, 169)
GROWLITHE = "mon:2039"
_add(KW, *K_WOODS, [_say("Perrin", "Perrin: Watch yourself, partner! That Ariados is still up there!", _look=PERRIN,
                         condition=["pd_kt_perrin", "not:pd_kt_ariados"])])
_add(KW, K_WOODS[0] + 2, K_WOODS[1], [_say("Growlithe", "Growlithe: Growawan!", _look=GROWLITHE, no_tag=True, condition=["pd_kt_perrin", "not:pd_kt_ariados"])])
_add(KW, *K_CAMP, [{"text": "Perrin", "action": "EVENT", "_look": PERRIN, "condition": ["pd_kt_ariados", "not:pd_kt_photos"],
                    "event": {"world": "paldea_photos", "step": "camp", "lines": []}},
                   _say("Perrin", "Perrin: The sign's to the north, partner. Lead on - Growlithe and I are right behind you!", _look=PERRIN,
                        condition=["pd_kt_photos", "not:pd_kt_beast_seen", "not:pd_kt_ursaluna"]),
                   _say("Perrin", "Perrin: You're going back for the Beast? My camera's ready if you are!", _look=PERRIN,
                        condition=["pd_kt_beast_seen", "not:pd_kt_ursaluna"]),
                   _say("Perrin", "Perrin: I'm heading to Mossui this instant to get these developed. Time wasted is lost! Meet me there!", _look=PERRIN,
                        condition=["pd_kt_ursaluna", "not:pd_kt_perrin_done"])])
_add(KW, K_CAMP[0], K_CAMP[1] - 2, [_say("Growlithe", "Growlithe: Wow-ow!", _look=GROWLITHE, no_tag=True, condition=["pd_kt_ariados", "not:pd_kt_perrin_done"])])
_add(KW, K_WOODS[0] - 2, K_WOODS[1] - 1, [_ev("Ariados", "mon:168", "kitakami_ariados", ["pd_kt_meet", "not:pd_kt_ariados"], color="RED")])
_add(KW, *K_BEAST, [_legend("Ursaluna", 9001, 70, "pd_kt_ursaluna",   # (9001: Bloodmoon Ursaluna, its own form - F6 12-12)
                            ["(Under a blood-red moon, the huge Ursaluna bears down on you!)"], cond=[{"any": ["pd_kt_beast_seen", "pd_kt_ursaluna"]}],
                            look="mon:901:bloodmoon", rematch=True, hp_mult=5, title="The Bloodmoon Beast",
                            moves=["BLOOD-MOON", "EARTH-POWER", "SLASH", "CALM-MIND"])])   # (5x HP, a sure catch: F6; its Bloodmoon following sheet)
KW.setdefault("scenes", []).extend([
    {"trigger": {"zone": [K_WOODS[0] - 6, K_WOODS[1] - 8, K_WOODS[0] + 7, K_WOODS[1] + 6]},
     "condition": ["pd_kt_perrin", "not:pd_kt_meet", "not:pd_kt_ariados"], "flag": "pd_kt_meet",
     "cast": [
         {"you": [], "look": [K_WOODS[0] + 1, K_WOODS[1] + 2, None, 0], "wait": 30,
          "lines": ["Perrin: Yes... just like that! And now give me cute!", "Perrin: Who's my little star? You are! Oh, I need more film...",
                    "Growlithe: Growawan!"]},
         {"you": [], "look": "you",
          "lines": ["Perrin: Oh! Partner! You made it! How long were you - no. Don't tell me.",
                    "Perrin: So! This is the part of the woods where people say they've seen the Bloodmoon Beast.",
                    "Perrin: Always at night, and always in heavy fog. All sorts of rare Pokemon come out then.",
                    "(Rustle, rustle, rustle...)", "Perrin: Back for another photo, cutie pie?"]},
         {"sheet": "mon:168", "from": [K_WOODS[0] - 2, K_WOODS[1] - 1], "to": [K_WOODS[0] - 2, K_WOODS[1] - 1], "fly": True, "air": 83.0, "look": [K_WOODS[0] - 1, K_WOODS[1] + 2, None, 0], "wait": 40},
         {"as": 2, "path": [[K_WOODS[0] - 3, K_WOODS[1] - 1], [K_WOODS[0] - 2, K_WOODS[1] - 1]], "fly": True, "air": [83.0, 80.1], "cry": 168, "shake": 500,
          "lines": ["Ariados: Shaaa!", "Perrin: Gyah?! Ow, ow...", "(Growlithe stands between Perrin and the Ariados. It needs a hand!)"],
          "stay": True, "then": "event:kitakami_ariados"}]},
    {"trigger": {"zone": [K_BEAST[0] - 7, K_BEAST[1] - 2, K_BEAST[0] + 9, K_BEAST[1] + 12]},
     "condition": ["pd_kt_photos", "not:pd_kt_beast_seen", "not:pd_kt_ursaluna"], "flag": "pd_kt_beast_seen",
     "cast": [
         _cast(KW, "pd_perrin.png", (K_BEAST[0] + 5, K_BEAST[1] + 12), ["Perrin: The Searcher says it's somewhere around here... It's awfully quiet."], stay=True),
         {"you": [], "shake": 900, "lines": ["(STOMP... STOMP...)", "Perrin: Footsteps? Whatever that is, it's enormous..."]},
         {"sheet": "mon:901:bloodmoon", "from": [K_BEAST[0] + 4, K_BEAST[1]], "path": [list(K_BEAST)], "fly": True, "cry": 901,   # (out of the bush by its spot)
          "look": [K_BEAST[0] + 2, K_BEAST[1] - 2, None, 135], "shake": 900, "stay": True,
          "lines": ["Ursaluna: Wa-gaaaaah!", "Perrin: A red moon on its forehead! It's real! It's the Bloodmoon Beast!",
                    "Perrin: Hold still, big fella... just one photo...", "(FLASH!)", "Perrin: The auto flash! S-sorry!"]},
         {"as": 2, "cry": 901, "shake": 1200, "stay": True, "set_flag": "pd_kt_beast_seen", "lines": ["Ursaluna: GRRRAAAH!", "Perrin: Growlithe, are you... no? No. Partner! HELP!"]}],
     "run": "Ursaluna"}])
# The Glitterati, Billy and O'Nare (Bulbapedia's Glitterati page): seven meetings in order, from your arrival in Kitakami -
# O'Nare battles at the 1st, 4th and 7th, and they hand over treasure at the rest. Billy stands beside her (his model is
# Scarlet's Black Belt's, O'Nare's the Model's: stand-ins until masked / fancy sheets exist). Spots picked by the page's words.
ONARE, BILLY = "sheet:g5_onare.png", "sheet:g5_billy.png"   # (12-13: their own, dev/builders/paldea_walkers.py)
_shr = _tile_at("AREA_ONE_EAST", 3112.6, 902.9)   # (Grasswither Shrine)
_NT, _CA, _GN, _A3, _AE = (_BY_GEO[k] for k in ("NORTH_TWO", "CASSEROYA", "GLASEADO_NORTH", "AREA_THREE", "AREA_ONE_EAST"))
K_GLITTER = [("KITAKAMI_ROAD", KR, _spot(KR, 25, len(KR["art"]) // 2), "battle", "Overlooking the rice paddies"),
             ("NORTH_TWO", _NT, _spot(_NT, len(_NT["art"][0]) // 2, len(_NT["art"]) // 2), {"BIG_PEARL": 15}, "Fury Falls"),
             ("AREA_ONE_EAST", _AE, _spot(_AE, _shr[0] - 12, _shr[1] - 12), {"NUGGET": 15}, "Northwest of Grasswither Shrine"),
             ("APPLE_HILLS", AH, _spot(AH, len(AH["art"][0]) // 2, len(AH["art"]) * 2 // 3), "battle", "The orchard's south edge"),
             ("CASSEROYA", _CA, _spot(_CA, 30, len(_CA["art"]) - 30), {"PEARL_STRING": 10}, "Casseroya Lake's south-west"),
             ("GLASEADO_NORTH", _GN, _spot(_GN, len(_GN["art"][0]) * 2 // 3, 20), {"BIG_NUGGET": 10}, "Northern Glaseado Mountain"),
             ("AREA_THREE", _A3, _spot(_A3, len(_A3["art"][0]) // 2, 20), "battle", "The Great Crater's southern edge")]
_GL_SAY = ["O'Nare: Oh! It's you again, darling! Fancy that.",
           "O'Nare: Billy, look - our little friend from Kitakami!", "O'Nare: We simply MUST stop meeting like this. Ho ho!"]
for _n, (_gk, _m, _at, _what, _wh) in enumerate(K_GLITTER, 1):
    _need = ["pd_kt_arrived"] if _n == 1 else ["pd_gl_%d" % (_n - 1)]
    _cond = _need + ["not:pd_gl_%d" % _n]
    if _what == "battle":
        _o = _ev("O'Nare", ONARE, "glitterati_%d" % _n, _cond)
    else:
        _o = {"text": "O'Nare", "action": "EVENT", "_look": ONARE, "condition": _cond, "event": {
              "lines": [_GL_SAY[_n % 3], "O'Nare: We've no time for a battle today - but do take this. Pocket change, really!"],
              "gift_item": dict(_what), "flag": "pd_gl_%d" % _n}}
    _add(_m, *_at, [_o] + ([{"text": "O'Nare", "action": "EVENT", "_look": ONARE, "condition": ["pd_gl_7", "not:pd_gl_prize"], "event": {
        "lines": ["O'Nare: Splendid, simply splendid! Billy, the case, if you please.",
                  "Billy: For you. Do try not to spend it all in one place."], "gift_item": {"BIG_NUGGET": 25}, "flag": "pd_gl_prize"}},
                                 _say("O'Nare", "O'Nare: Paldea Realty is always hiring, darling. Do think about it!", _look=ONARE,
                                      condition=["pd_gl_prize"])] if _n == 7 else []))
    _add(_m, _at[0] + 1, _at[1], [_say("Billy", "Billy: My wife does love a battle. ...And spending. Mostly spending.", _look=BILLY,
                                       condition=_cond)])
K_GLITTER_AT = [(g, a) for g, _m, a, _w, _h in K_GLITTER]
# Kitakami's trainers (talk-to battles, as Scarlet's): the file's team, or its _strong twin after The Way Home
_KCON = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kitakami_content.json"), encoding="utf-8"))
for _t in _KCON["trainers"]:
    if _t["map"] not in K1:
        continue   # (D1-B's maps)
    _m = K1[_t["map"]]
    _x, _y = _spot(_m, _t["x"], _t["y"])
    _l = _t["lines"]
    _opts = []
    for _tm, _lv, _c in ((_t["team"], _t["levels"], _OLD), (_t["strong_team"] or _t["team"], _t["strong_levels"] or _t["levels"], _NEW)):
        _opts.append({"text": _t["name"], "action": "EVENT", "_look": "sheet:%s.png" % _t["sheet"], "condition": [_c],
                      "event": {"lines": ["%s: %s" % (_t["name"], _l["start"])], "flag": "pd_tr_" + _t["id"], "battle": {
                          "name": _t["name"], "class": _t["class"], "sprite": _t["sprite"] + ".png", "team": _tm,
                          "levels": _lv, "rewards": {"balls": 1},
                          "dialogue": {"player_won": ["%s: %s" % (_t["name"], _l["lose"])]}},
                          "done": ["%s: %s" % (_t["name"], _l["after"])]}})
    _add(_m, _x, _y, _opts)
    _m.setdefault("moves", {})["%d,%d" % (_x, _y)] = {"m": "face", "d": _t["face"]}
    for _dx, _dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):   # (12-10: a tile reached only through the trainer's spot - a
        _px, _py = _x + _dx, _y + _dy                       #  one-tile nook behind someone in a passage - is wall)
        if 0 <= _py < len(_m["art"]) and 0 <= _px < len(_m["art"][0]) and _m["art"][_py][_px] in OPEN and not any(
                _m["art"][_py + _ey][_px + _ex] in OPEN + "/" for _ex, _ey in ((1, 0), (-1, 0), (0, 1), (0, -1))
                if 0 <= _py + _ey < len(_m["art"]) and 0 <= _px + _ex < len(_m["art"][0])):
            _m["art"][_py][_px] = "c"
# D1-B: Kitakami's item balls and hidden items, from the file (kitakami_content.json: the item scene, the su1 hidden stream)
for _b in _KCON.get("balls", []):
    _gift = {"balls": _b["num"]} if _b["item"] == "POKE_BALLS" else {_b["item"]: _b["num"]}
    _nm = _b["name"] if _b["num"] == 1 else "%s x%d" % (_b["name"], _b["num"])
    _bm = K1[_b["map"]]
    _ball(_bm, *_spot(_bm, _b["x"], _b["y"]), _b["flag"], _gift, _nm.replace("é", "e"))
for _h in _KCON.get("hidden", []):
    _hide(K1[_h["map"]], _h)
# (12-10) Mossfell Confluence's Syrupy Apple stall: $500 an apple, Applin -> Dipplin (Bulbapedia's page). Its spot in
#  Scarlet is not read from the file yet: open ground by the Ogre Clan's spot (SKIPPED_TO_VERIFY).
_add(K1["MOSSFELL_CONFLUENCE"], 45, 70, {"text": "Apple stall", "action": "EVENT", "_look": "sheet:b2_c66.png",
                                         "event": {"lines": ["Fresh Syrupy Apples! Applin love them."],
                                                   "stock": ["SYRUPY_APPLE"]}})
MAPS.update({K1_KEYS[_k]: _v for _k, _v in K1.items()})   # (D1-A, D1-B)


# ---- D3 part B (paldea-2 12-10, The Indigo Disk; Jordan's cut paldea2/d3/D3A_BLOCKOUT.md, OK'd 12-10): the Terarium
# walked - Central Plaza (the file's hub + a 150 m ring, open all round into the biomes) and the four biomes (the file's
# quadrants, a_su0201-04), Chargestone Cavern and Torchlit Labyrinth as cave maps joined at their mouths, the 30 small
# caves walk-in hollows on their biome. Scarlet's own ground and models in the Terarium's frame (paldea_rom_tools/
# terarium_import.py, SV_WORLD=su2). Blueberry Academy's rooms (a_sch_2_*) hang off the plaza: the escalators at the
# Entrance Hall's south end come down to it; the other rooms by the academy map's lift, as Paldea's Academy. People,
# item balls and hidden items: terarium_content.json; wild Pokemon: dlc_area_data.json (terarium_wild.py).
T3_KEYS = {"TERARIUM_PLAZA": "TERARIUM_CENTRAL_PLAZA", "SAVANNA_BIOME": "SAVANNA_BIOME", "COASTAL_BIOME": "COASTAL_BIOME",
           "CANYON_BIOME": "CANYON_BIOME", "POLAR_BIOME": "POLAR_BIOME", "CHARGESTONE_CAVERN": "CHARGESTONE_CAVERN",
           "TORCHLIT_LABYRINTH": "TORCHLIT_LABYRINTH"}
T_CAVES = ("CHARGESTONE_CAVERN", "TORCHLIT_LABYRINTH")
CAVE_MAPS += T_CAVES
KEYS.update(T3_KEYS)
OUTSIDE += tuple(T3_KEYS)
NEW_MAPS += tuple(T3_KEYS)
T3 = {k: _base(k) for k in T3_KEYS}
for _k, _m in T3.items():
    _shut_holes(_k, _m, water=True)   # (G6 12-11: Torchlit's six stray water tiles in its walls, no floor under them, drew it flat)
for _k in T_CAVES:
    T3[_k]["fog3d"] = dict(CAVE_FOG)
    T3[_k]["theme"] = "cave"
T3_SEAMS = _seams(T3)
_pocket_seams(T3)
T_MOUTHS = _cave_mouths(T_CAVES, [k for k in T3 if k not in T_CAVES], maps=T3)


def _cave_close(caves, maps, mouths):
    """D3-B (Kitakami's D1-B steps, for any set of maps): a cave no mouth reached joined at the nearest ground within
    12 m and 1 m of its height; then every scrap of cave floor no mouth reaches (or under 10 tiles) shut."""
    for cv in [c for c in caves if not mouths.get(c)]:
        h, best = _walk_h(cv), None
        for ok in [k for k in maps if k not in caves]:
            oh = _walk_h(ok)
            near = {}
            for y, r in enumerate(maps[ok]["art"]):
                for x, c in enumerate(r):
                    if c in OPEN:
                        near.setdefault(_cell(ok, x, y), []).append((x, y))
            for y, r in enumerate(maps[cv]["art"]):
                for x, c in enumerate(r):
                    if c not in OPEN:
                        continue
                    cx, cz = _cell(cv, x, y)
                    for dx in range(-6, 7):
                        for dz in range(-6, 7):
                            for ox, oy in near.get((cx + dx, cz + dz), ()):
                                dh = abs(float(oh[oy, ox]) - float(h[y, x]))
                                sc = abs(dx) + abs(dz) + dh
                                if dh <= 1.0 and (best is None or sc < best[0]):
                                    best = (sc, ok, (ox, oy), (x, y))
        if best:
            _mouth(best[1], maps[best[1]], best[2], cv, maps[cv], best[3])
            mouths[cv] = [(best[1], best[2], best[3])]
    for k in caves:
        m = maps[k]
        art = m["art"]
        piece = {}
        for y0, r0 in enumerate(art):
            for x0, c0 in enumerate(r0):
                if (x0, y0) in piece or not (c0 in OPEN or c0 in m["exits"]):
                    continue
                got, todo = [(x0, y0)], [(x0, y0)]
                piece[(x0, y0)] = 1
                while todo:
                    x, y = todo.pop()
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        n = (x + dx, y + dy)
                        if (n not in piece and 0 <= n[1] < len(art) and 0 <= n[0] < len(art[0])
                                and (art[n[1]][n[0]] in OPEN or art[n[1]][n[0]] in m["exits"])):
                            piece[n] = 1
                            got.append(n)
                            todo.append(n)
                if len(got) < 10 or not any(art[y][x] in m["exits"] for x, y in got):
                    for x, y in got:
                        art[y][x] = "c"
                        m["edge_to"].pop("%d,%d" % (x, y), None)
        left = {c for r in art for c in r}
        for ch in [c for c in m["exits"] if c not in left]:
            del m["exits"][ch]


_cave_close(T_CAVES, T3, T_MOUTHS)
for _k in T_CAVES:
    _shut_lone_climbs(T3[_k])   # (after the pockets: a climb they leave sealed in the rock - Torchlit's 57,82)
T3["CANYON_BIOME"]["art"][120][394] = "."   # (12-12: Chargestone's mouth onto the Canyon Biome stood on a 3-tile scrap
_mouth("CANYON_BIOME", T3["CANYON_BIOME"], (394, 120), "CHARGESTONE_CAVERN", T3["CHARGESTONE_CAVERN"], (184, 276))
#  _cave_close shut, so you could go in there and not back out: now two tiles on, over the 2 m lip it was cut off by)
TP = T3["TERARIUM_PLAZA"]
TP["rock_climb"] = True   # (12-12: a town's map too, as Mossui Town and Kitakami Hall)
# The Terarium's Pokemon Centers: the file's counters (pos_talk_kaifuku: the healing machine; pos_talk_waza: the TM machine)
for _k, _m in T3.items():
    _seen = set()
    for _p in GEO[_k].get("points", []):
        if _p["kind"] != "counter" or (_p["x"], _p["y"]) in _seen:
            continue
        _seen.add((_p["x"], _p["y"]))
        if _p["name"].startswith("pos_talk_kaifuku"):
            _add(_m, *_spot(_m, _p["x"], _p["y"]), {"text": "Pokemon Center", "action": "HEAL", "_look": NURSE})
        elif _p["name"].startswith("pos_talk_waza"):
            _add(_m, *_spot(_m, _p["x"], _p["y"]), {"text": "Shop", "action": "SHOP", "_look": CLERK})


def _bb_door(m, near, most=8):
    """Blueberry's way down to the plaza (the file gives the plaza no door: placed by its Pokemon Center - on the
    final-pass list): the shut tile with open ground south of it nearest `near`."""
    best = None
    for y in range(max(1, near[1] - most), min(len(m["art"]) - 1, near[1] + most)):
        for x in range(max(1, near[0] - most), min(len(m["art"][0]) - 1, near[0] + most)):
            if m["art"][y][x] == "c" and m["art"][y + 1][x] in OPEN and m["art"][y][x - 1] == "c" and m["art"][y][x + 1] == "c":
                d = abs(x - near[0]) + abs(y - near[1])
                if best is None or d < best[0]:
                    best = (d, x, y)
    return best[1], best[2]


BB_DOOR = _bb_door(TP, next((p["x"], p["y"]) for p in GEO["TERARIUM_PLAZA"]["points"] if p["name"] == "pos_talk_kaifuku"))
_door(TP, *BB_DOOR, "house", "entrance", iter(LETTERS))
TP["labels"] = {"house": "BLUEBERRY ACADEMY"}
# Perrin in the Terarium (G4 12-14, Bulbapedia's Perrin page): taking the Academy's photos after the Blueberry League;
# with 200 in the Blueberry Pokedex she shows her photos of two Paradox Pokemon in Area Zero (Scarlet: Gouging Fire and
# Raging Bolt; Violet: Iron Boulder and Iron Crown), whose spots by the Zero Lab open then; both caught, a Sport Ball.
_PR = _spot(TP, 74, 94)
_PRC = "world:paldea_dex:blueberry:200"
_PR_OPTS = [_say("Perrin", "Perrin: Partner! I'm the Academy's photographer now - promo shots of the Terarium.",
                 "Perrin: I've got a hot tip for you... but first, show me 200 Pokemon in your Blueberry Pokedex. I'll be watching!",
                 _look=PERRIN, condition=["bb_league_champion", "not:" + _PRC, "not:pd_bb_perrin"])]
for _who, (_a, _fa), (_b, _fb) in ((_SC, ("Gouging Fire", "paradox_gouging_fire_caught"), ("Raging Bolt", "paradox_raging_bolt_caught")),
                                   (_VI, ("Iron Boulder", "paradox_iron_boulder_caught"), ("Iron Crown", "paradox_iron_crown_caught"))):
    _PR_OPTS += [
        {"text": "Perrin", "action": "EVENT", "_look": PERRIN, "condition": ["bb_league_champion", _PRC, "not:pd_bb_perrin", _who],
         "event": {"flag": "pd_bb_perrin", "lines": [
             "Perrin: 200! I knew it. Okay, the hot tip - look at these photos.",
             "(Two blurry shots, deep in Area Zero: a Pokemon no one's ever seen... %s and %s, Perrin calls them.)" % (_a, _b),
             "Perrin: They were by the Zero Lab. Find them for me, partner, and let me take their pictures!"]}},
        _say("Perrin", "Perrin: %s and %s, down by the Zero Lab in Area Zero. Catch them and come show me!" % (_a, _b),
             _look=PERRIN, condition=["pd_bb_perrin", _who, {"any": ["not:" + _fa, "not:" + _fb]}, "not:pd_bb_perrin_done"]),
        {"text": "Perrin", "action": "EVENT", "_look": PERRIN, "condition": ["pd_bb_perrin", _who, _fa, _fb, "not:pd_bb_perrin_done"],
         "event": {"flag": "pd_bb_perrin_done", "gift_item": {"SPORT_BALL": 1}, "lines": [
             "Perrin: You caught them both?! Hold still... *click* *click*... Perfect!",
             "Perrin: These are going on the cover. Here - it's not much, but it's a rare one."]}}]
_PR_OPTS.append(_say("Perrin", "Perrin: Every time I look at those photos, I think of you, partner.", _look=PERRIN,
                     condition=["pd_bb_perrin_done"]))
_add(TP, *_PR, _PR_OPTS)
BB_HALL_END = (47, 205)   # (the Entrance Hall's south end: the escalators' foot, down to the Terarium)
BB_HALL_LOBBY = (47, 30)   # (the lobby inside the front doors: the academy map's board)
BB_ROOMS = [("entrance", "BB_ENTRANCE", "Entrance Hall"), ("class_1", "BB_CLASS_1", "Classroom 1-4"),   # (Bulbapedia's
            ("class_2", "BB_CLASS_2", "Classroom 3-2"), ("cafe", "BB_CAFE", "Cafeteria"),               #  rooms; which
            ("shop", "BB_SHOP", "School Store"), ("dorm_1", "BB_DORM_1", "Your Dorm Room"),             #  model is which
            ("dorm_2", "BB_DORM_2", "Carmine's Dorm Room"), ("dorm_3", "BB_DORM_3", "Kieran's Dorm Room"),   # classroom
            ("club", "BB_CLUB_ROOM", "League Club Room")]                                              #  / dorm: final pass)


def _bb_entry(key):
    if key == "BB_ENTRANCE":
        return BB_HALL_LOBBY
    m = GEO[key]
    x, y = m["entry"]
    rows = m["rows"]
    if not (0 <= y < len(rows) and 0 <= x < len(rows[0]) and rows[y][x] in OPEN):   # (the room's door: its nearest open tile)
        x, y = min(((xx, yy) for yy, r in enumerate(rows) for xx, c in enumerate(r) if c in OPEN),
                   key=lambda t: abs(t[0] - x) + abs(t[1] - y))
    return x, y


_bb_lift = [[label, rk, *_bb_entry(gk)] for rk, gk, label in BB_ROOMS]
TP["rooms"] = {}
for _rk, _gk, _label in BB_ROOMS:
    _rm = _base(_gk, room=True)
    if _gk == "BB_ENTRANCE":
        _rm["art"][BB_HALL_END[1] + 1][BB_HALL_END[0]] = "v"
        _rm["exits"]["v"] = "OUT:%d,%d" % BB_DOOR
        _rm["landings"] = [list(BB_HALL_END)]
    else:
        _rm["landings"] = [list(_bb_entry(_gk))]
    _k = _map_board(_rm, _bb_entry(_gk))
    _rm["signs"] = [["THE ACADEMY'S MAP", "Pick a room to go to."]]
    _rm["sign_events"] = {_k: {"text": "Academy map", "action": "EVENT", "event": {"lift": _bb_lift, "ask": "WHERE TO?"}}}
    TP["rooms"][_rk] = _rm
TP["inside"]["%d,%d" % BB_DOOR] = "entrance"
TP.setdefault("land", {})["%d,%d" % BB_DOOR] = list(BB_HALL_END)
BB_HALL = TP["rooms"]["entrance"]
# The League Club Room's computer (the play-changing upgrades for BP: src/world/blueberry_club.py) on the desk by the
# north wall; the School Store's clerk (Blueberry's BP counter, battle_points.SHOPS "sv_blueberry") before her counter
BB_CLUB, BB_STORE, BB_CAFE = TP["rooms"]["club"], TP["rooms"]["shop"], TP["rooms"]["cafe"]
# (F13 12-12: the room's grid is a ring of corridor round its model (x 15-32, y 3-21: the carpeted room and the landing's hall
#  south of it), drawn as black - the coaches, the computer, the quest board and the TM seller stood out there. The ring is
#  shut, the landing's step opens into the room, the computer on the desk by the west wall, the board on that wall)
for _y, _r in enumerate(BB_CLUB["art"]):
    for _x, _c in enumerate(_r):
        if _c == "." and not (15 <= _x <= 32 and 3 <= _y <= 21):
            _r[_x] = "c"
BB_CLUB["art"][16][18] = "."
BB_CLUB["art"][8][15] = "!"
BB_CLUB["signs"].append(["LEAGUE CLUB COMPUTER", "Send BP to other clubs."])
BB_CLUB["sign_events"]["15,8"] = {"text": "Club computer", "action": "EVENT", "event": {"world": "blueberry_club", "club_pc": True}}
_add(BB_STORE, 5, 3, {"text": "School Store", "action": "EVENT", "_look": CLERK,
                      "event": {"world": "blueberry_club", "bp_shop": "sv_blueberry"}})
_add(BB_CAFE, 14, 4, {"text": "Cafeteria Cook", "action": "EVENT", "_look": "sheet:b2_c66.png",   # (G5 12-14: the menu, in BP)
                      "event": {"world": "meals", "meal": "bb cafeteria", "shop": "the Cafeteria",
                                "lines": ["Cook: Hungry? Eat up - there's always seconds at Blueberry! It's BP here."]}})

# The Terarium's trainers (the file's League Club members: one team each - the Terarium comes after The Way Home), on
# Blueberry's own student sheets (the younger ones 1-2, the older 3-4, picked from their name)
_TCON = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "terarium_content.json"), encoding="utf-8"))


def _bb_sheet(name, tid):
    import zlib
    g = "f" if tid.endswith("_f") or "_f_" in tid else "m"
    n = (1 if "youth" in tid else 3) + zlib.crc32(name.encode("utf-8")) % 2
    return "g5_student_blueberry_%s%d" % (g, n)


for _t in _TCON["trainers"]:
    _m = T3[_t["map"]]
    _x, _y = _spot(_m, _t["x"], _t["y"])
    _l = _t["lines"]
    _base_id = _t["id"].rstrip("0123456789").rstrip("_")
    _add(_m, _x, _y, {"text": _t["name"], "action": "EVENT", "_look": "sheet:%s.png" % _bb_sheet(_t["name"], _base_id),
                      "event": {"lines": ["%s: %s" % (_t["name"], _l["start"])], "flag": "pd_tr_" + _t["id"], "battle": {
                          "name": _t["name"], "class": _t["class"], "sprite": _t["sprite"] + ".png", "team": _t["team"],
                          "levels": _t["levels"], "rewards": {"balls": 1}, **({"double": True} if len(_t["team"]) > 1 else {}),
                          "dialogue": {"player_won": ["%s: %s" % (_t["name"], _l["lose"])]}},
                          "done": ["%s: %s" % (_t["name"], _l["after"])]}})
    _m.setdefault("moves", {})["%d,%d" % (_x, _y)] = {"m": "face", "d": _t["face"]}
for _b in _TCON.get("balls", []):
    _gift = {"balls": _b["num"]} if _b["item"] == "POKE_BALLS" else {_b["item"]: _b["num"]}
    _nm = _b["name"] if _b["num"] == 1 else "%s x%d" % (_b["name"], _b["num"])
    _bm = T3[_b["map"]]
    _ball(_bm, *_spot(_bm, _b["x"], _b["y"]), _b["flag"], _gift, _nm.replace("é", "e"))
for _h in _TCON.get("hidden", []):
    _hide(T3[_h["map"]], _h)
MAPS.update({T3_KEYS[_k]: _v for _k, _v in T3.items()})   # (D3-B)

# ---- D3 part C (paldea-2 12-10, The Indigo Disk's arrival; Jordan's picks: a flight scene after The Teal Mask takes you
# from the Academy to Blueberry, a desk at each academy flies you back and forth after; BB battles are doubles). IGN's
# "Welcome to Blueberry Academy" and "Clubbing with Old Friends" (sources/paldea), in our words: Director Cyrano in the
# Academy's Entrance Hall once The Teal Mask and The Way Home are done -> the flight (src/states/blueberry_flight.py) ->
# Lacey's welcome double in Blueberry's Entrance Hall -> the Terarium -> Lacey's class in the Coastal Biome (catch an Alolan
# form and show it) -> Carmine's double at the Central Plaza -> Drayton and the League Club Room (BP; the Catching Charm)
# -> Carmine in your dorm room -> the Elite Four and Kieran in the Cafeteria -> sign up at the front desk. Teams: the file's
# trdata (paldea_rom_tools/blueberry_teams.py -> blueberry_teams.json; moves and Tera Types where saved). Flags pd_bb_*.
BBT = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "blueberry_teams.json"), encoding="utf-8"))["trainers"]
KIERAN_CH = "sheet:g5_kieran_champion.png"   # (12-13: Kieran as Champion through the Indigo Disk, dev/builders/paldea_walkers.py)
LACEY, DRAYTON, CYRANO = ("sheet:g5_lacey.png", "sheet:g5_drayton.png",   # (stand-ins till their
                          "sheet:g5_cyrano.png")   #  own sheets: final pass; Cyrano's own, dev/builders/make_cyrano.py, Jordan 12-12)
BB_START = ["pd_kt_done", "beat_paldea_champion"]


def _bb_battle(tid, cls, sprite, won, lost=None, balls=6, double=True, boss=True):
    """A battle from the file's team (blueberry_teams.json): its levels, held items, moves and Tera Type by slot."""
    t = BBT[tid]
    b = {"name": t["name"], "class": cls, "sprite": sprite, "team": list(t["team"]), "levels": list(t["levels"]),
         "rewards": {"balls": balls}, "dialogue": {"player_won": list(won)}}
    if boss:
        b["is_boss_battle"] = True
    if lost:
        b["dialogue"]["player_lost"] = list(lost)
    if any(t["moves"]):
        b["team_moves"] = [m or [] for m in t["moves"]]
    if any(t["held"]):
        b["held"] = list(t["held"])
    if any(t["tera"]):
        b["tera"] = list(t["tera"])
    if double and len(t["team"]) > 1:
        b["double"] = True
    return b


# The Academy in Paldea: Director Cyrano by the front doors, and the exchange desk after
BB_CYRANO_AT = _spot(HALL, K_HALL_SPOT[0] - 8, K_HALL_SPOT[1])
_add(HALL, *BB_CYRANO_AT, [{"text": "Director Cyrano", "action": "EVENT", "_look": CYRANO, "color": "RED",
                            "condition": BB_START + ["not:pd_bb_flown"], "event": {
    "world": "blueberry_story", "fly": "BLUEBERRY", "land": ["entrance", BB_HALL_LOBBY[0], BB_HALL_LOBBY[1] + 3], "flag": "pd_bb_flown",
    "lines": ["Cyrano: Ah, you must be the student Director Clavell told me about! I'm Cyrano, director of Blueberry Academy.",
              "Cyrano: You've been chosen as our exchange student, yeah? Blueberry's out in the sea off Unova - a school that loves battling!",
              "Cyrano: My plane's waiting. Shall we go?"]}}])
BB_DESK_PALDEA = _spot(HALL, K_HALL_SPOT[0] + 8, K_HALL_SPOT[1])
_add(HALL, *BB_DESK_PALDEA, {"text": "Exchange Desk", "action": "EVENT", "_look": CLERK, "condition": ["pd_bb_flown"], "event": {
    "world": "blueberry_story", "fly": "BLUEBERRY", "land": ["entrance", BB_HALL_LOBBY[0], BB_HALL_LOBBY[1] + 3],
    "lines": ["Clerk: Off to Blueberry Academy? The exchange plane's ready when you are."]}})
# Blueberry's Entrance Hall: Lacey's welcome (a double, as every Blueberry battle), Cyrano's word, the front desk
BB_LACEY_1 = _bb_battle("fairy4_02_01", "BB_ELITE_FOUR", "lacey.png",
                        ["Lacey: Full marks! You really are as good as they say.",
                         "Lacey: Two Pokemon each, all at once - that's how we battle at Blueberry. You'll get used to it!"],
                        ["Lacey: A fail this time! Doubles take practice - try again!"])
_LANDED = (BB_HALL_LOBBY[0], BB_HALL_LOBBY[1] + 3)
BB_HALL.setdefault("scenes", []).append({
    "trigger": "enter", "condition": ["pd_bb_flown", "not:pd_bb_lacey1_on"], "flag": "pd_bb_lacey1_on",
    "cast": [_cast(BB_HALL, CYRANO, (_LANDED[0] - 2, _LANDED[1] + 1),
                   ["Cyrano: Welcome to Blueberry Academy! Most of it's under the sea - you'll see.",
                    "Cyrano: Lacey! You're one of our Elite Four. Show our new student around, yeah?"], stay=True),
             _cast(BB_HALL, LACEY, (_LANDED[0] + 3, _LANDED[1] + 4),
                   ["Lacey: Me? ...Fine. I'm Lacey, second year. Rules are rules: a new student gets a welcome battle!",
                    "Lacey: At Blueberry we battle in doubles. Ready? Let's play fair!"], stay=True,
                   event={"flag": "pd_bb_lacey1", "heal": True, "battle": BB_LACEY_1})]})
_add(BB_HALL, _LANDED[0] + 3, _LANDED[1] + 4, [
    {"text": "Lacey", "action": "EVENT", "_look": LACEY, "condition": ["pd_bb_lacey1_on", "not:pd_bb_lacey1"],
     "event": {"lines": ["Lacey: Ready for your welcome battle? Two Pokemon each!"], "flag": "pd_bb_lacey1", "heal": True, "battle": BB_LACEY_1}},
    _say("Lacey", "Lacey: The Terarium's down the escalators at the end of the hall. Our class is in the Coastal Biome - don't be late!",
         _look=LACEY, condition=["pd_bb_lacey1", "not:pd_bb_class1"])])
_add(BB_HALL, _LANDED[0] - 2, _LANDED[1] + 1, [
    {"text": "Director Cyrano", "action": "EVENT", "_look": CYRANO, "condition": ["pd_bb_lacey1", "not:pd_bb_card"], "event": {
        "lines": ["Cyrano: Here's your Blueberry uniform and student card. Head down the escalators to the Terarium, yeah?"],
        "gift_item": {"INDIGO_STYLE_CARD": 1}, "flag": "pd_bb_card"}},   # (F12 12-13: the card in the Bag)
    _say("Director Cyrano", "Cyrano: The Terarium's down the escalators. Off you go, yeah?",
         _look=CYRANO, condition=["pd_bb_card", "not:pd_bb_terarium"]),
    {"text": "Director Cyrano", "action": "EVENT", "_look": CYRANO, "condition": ["pd_bb_terarium"], "event": {   # (G2 12-14:
        "world": "paldea_dex", "rewards": "blueberry",   #  the Blueberry Pokedex's diploma, Bulbapedia's Diploma page)
        "lines": ["Cyrano: Settling in all right? Let's see that Blueberry Pokedex of yours, yeah?"]}}])
BB_DESK = _spot(BB_HALL, BB_HALL_LOBBY[0] - 8, BB_HALL_LOBBY[1] + 1)
_add(BB_HALL, *BB_DESK, [
    {"text": "Front Desk", "action": "EVENT", "_look": CLERK, "condition": ["pd_bb_cafe", "not:pd_bb_registered"], "event": {
        "lines": ["Clerk: Signing up for the League Club? Name, class... there. You're on the BB League's rankings!",
                  "Kieran: ...So you came all the way out here.",
                  "Kieran: I'm the Champion now. Beat the Elite Four if you want to battle me. I'll be waiting.",
                  "Drayton: Heh. Each of the Elite Four sets a trial first - you pay BP at their biome's plaza to take it.",
                  "Drayton: No BP? Blueberry Quests earn it. Off you go, Champ-to-be."],
        "flag": "pd_bb_registered"}},
    _say("Front Desk", "Clerk: You're signed up for the League Club. The BB League's rankings are on the boards.", _look=CLERK,
         condition=["pd_bb_registered"])])
BB_DESK_FLY = _spot(BB_HALL, BB_HALL_LOBBY[0] + 8, BB_HALL_LOBBY[1] + 1)
_add(BB_HALL, *BB_DESK_FLY, {"text": "Exchange Desk", "action": "EVENT", "_look": CLERK, "condition": ["pd_bb_lacey1"], "event": {
    "world": "blueberry_story", "fly": "PALDEA", "land": ["entrance", 47, 50],
    "lines": ["Clerk: Heading back to Paldea? The exchange plane's ready."]}})
# The Terarium: the first look (Cyrano's tour, in a few lines)
# (G12 12-14: played - Director Cyrano meets you at the escalators and walks you out into the plaza)
_TOUR = _spot(TP, BB_DOOR[0], BB_DOOR[1] + 7)
TP.setdefault("scenes", []).append({
    "trigger": {"zone": _zone(TP, BB_DOOR[0], BB_DOOR[1] + 2, 4)}, "condition": ["pd_bb_lacey1", "not:pd_bb_terarium"], "flag": "pd_bb_terarium",
    "call": ["(The escalators come down into a huge dome under the sea: the Terarium.)"],
    "cast": [_cast(TP, CYRANO, (BB_DOOR[0] + 3, BB_DOOR[1] + 3),
                   ["Cyrano: Welcome, welcome! Director Cyrano. Every new student gets my tour of the Terarium - come along!"],
                   emote=True, stay=True),
             {"as": 0, "path": [list(_TOUR)], "face": "u", "look": list(_TOUR),
              "lines": ["Cyrano: The Central Plaza! And all around it, four biomes - Savanna, Coastal, Canyon and Polar - each with its own Pokemon.",
                        "Cyrano: I've put the Blueberry Pokedex on your phone. And the Pokemon Centers out here look after themselves!"]},
             {"as": 0, "look": "you", "leave": list(_spot(TP, BB_DOOR[0] + 3, BB_DOOR[1] + 3)),
              "lines": ["Cyrano: Your first class is in the Coastal Biome, to the northeast. Off you go - and have fun!"]}]})
# Lacey's class at the Coastal Plaza: catch an Alolan form and show it to the instructor
BB_COASTAL_PLAZA = (101, 194)   # (the file's subarea_su2bigfourfairy, its middle; the other biomes' plazas the same way)
BB_PLAZAS = {"SAVANNA_BIOME": (74, 315), "COASTAL_BIOME": BB_COASTAL_PLAZA, "CANYON_BIOME": (241, 235), "POLAR_BIOME": (189, 259)}
_CO = T3["COASTAL_BIOME"]
_add(_CO, BB_COASTAL_PLAZA[0] - 2, BB_COASTAL_PLAZA[1] + 1, [
    {"text": "Instructor", "action": "EVENT", "_look": "sheet:g5_bb_instructor.png", "condition": ["pd_bb_terarium", "not:pd_bb_class1", "world:blueberry_story:alolan"], "event": {
        "lines": ["Instructor: An Alolan form! Same Pokemon, but Alola's sun and sea changed how it looks. Full marks!",
                  "Lacey: Nice work. Class dismissed! Oh - Blueberry Quests: little jobs that earn you Blueberry Points. BP pays for most things here.",
                  "Lacey: And someone's waiting for you at the Central Plaza. Go on!"],
        "flag": "pd_bb_class1"}},
    _say("Instructor", "Instructor: Today's assignment: catch an Alolan form and show it to me. Alolan Grimer and Muk live right here in the Coastal Biome!",
         "Instructor: (Bring it with you in your party.)", _look="sheet:g5_bb_instructor.png",
         condition=["pd_bb_terarium", "not:pd_bb_class1", "not:world:blueberry_story:alolan"])])
_add(_CO, BB_COASTAL_PLAZA[0] + 2, BB_COASTAL_PLAZA[1] + 1, [
    _say("Lacey", "Lacey: Welcome to class! Today's lesson is regional forms. Listen to the instructor!", _look=LACEY,
         condition=["pd_bb_terarium", "not:pd_bb_class1"])])
# Carmine at the Central Plaza's battle court (a double; her Sinistcha Terastallizes), then Drayton
BB_COURT = _spot(TP, 83, 74)
_add(TP, BB_COURT[0], BB_COURT[1] - 2, [
    {"text": "Carmine", "action": "EVENT", "_look": CARMINE, "color": "RED", "condition": ["pd_bb_class1", "not:pd_bb_carmine1"], "event": {
        "lines": ["Carmine: There you are! Somebody said a Paldean exchange student showed up - I knew it'd be you.",
                  "Carmine: So, you've learned how we battle here? Two at once. Let's see it!"],
        "flag": "pd_bb_carmine1", "heal": True,
        "battle": _bb_battle("sister_02_01", "PKMN_TRAINER", "carmine.png",
                             ["Carmine: Ugh! You're even better than in Kitakami.", "Drayton: Whoa, nice. Hey, new kid - you got a sec?"])}},
    _say("Carmine", "Carmine: Drayton's... a lot. But go see what he wants.", _look=CARMINE, condition=["pd_bb_carmine1", "not:pd_bb_club"])])
_CLUB_AT = _bb_entry("BB_CLUB_ROOM")
_add(TP, BB_COURT[0] + 2, BB_COURT[1] - 2, [
    {"text": "Drayton", "action": "EVENT", "_look": DRAYTON, "condition": ["pd_bb_carmine1", "not:pd_bb_club"], "event": {
        "lines": ["Drayton: Name's Drayton. That battle was something else. You're joining the League Club - I already put your name down.",
                  "Drayton: Clubhouse is this way. Come on."],
        "travel": "TERARIUM_CENTRAL_PLAZA", "land": ["club", _CLUB_AT[0], _CLUB_AT[1]]}}])
# The League Club Room: BP, the club's computer, the Catching Charm; then off to your dorm room, where Carmine waits
_DORM_AT = _bb_entry("BB_DORM_1")
BB_CLUB.setdefault("scenes", []).append({
    "trigger": "enter", "condition": ["pd_bb_carmine1", "not:pd_bb_club"], "flag": "pd_bb_club",
    "cast": [_here(BB_CLUB, DRAYTON, (_CLUB_AT[0] + 1, _CLUB_AT[1] - 2),
                   ["Drayton: Welcome to the League Club Room. We run the BB League from here.",
                    "Drayton: At Blueberry it's all BP - Blueberry Points. You earn them, then spend them or send them to other clubs on that computer.",
                    "Drayton: Here's a coupon to get you started. I sent most of it to the Baseball Club for you... what's left is yours.",
                    "Drayton: And take this. A Catching Charm - for, uh, catching. Later!"],
                   event={"world": "blueberry_story", "bp": 50, "gift_item": {"CATCHING_CHARM": 1}})],
    "room": ["dorm_1", _DORM_AT[0], _DORM_AT[1]]})
_D1 = TP["rooms"]["dorm_1"]
_D1.setdefault("scenes", []).append({
    "trigger": "enter", "condition": ["pd_bb_club", "not:pd_bb_dorm"], "flag": "pd_bb_dorm",
    "cast": [_cast(_D1, CARMINE, (_DORM_AT[0], _DORM_AT[1] + 1),
                   ["Carmine: Knock knock! ...So this is your room. Nice.",
                    "Carmine: Listen. Drayton's up to something, and Kieran... Kieran's not like he was in Kitakami. He doesn't even talk to me.",
                    "Carmine: Drayton wants you in the Cafeteria. I'll come too."])]})
# The Cafeteria: the Elite Four and the Champion - Kieran - vote on the exchange student
BB_CAFE_TABLE = _spot(BB_CAFE, 6, 9)
# (G12 12-14: the vote played - the Elite Four round the table, Kieran walks in last)
BB_CAFE.setdefault("scenes", []).append({
    "trigger": "talk", "who": "Drayton", "condition": ["pd_bb_dorm", "not:pd_bb_cafe"], "flag": "pd_bb_cafe",
    "cast": [{"person": "Drayton", "lines": ["Drayton: Yo. Meet the BB League's Elite Four - Crispin, Amarys, Lacey, and me."]},
             _here(BB_CAFE, "sheet:g5_crispin.png", (BB_CAFE_TABLE[0] - 2, BB_CAFE_TABLE[1]), ["Crispin: Fire it up! A new challenger!"], stay=True),
             _here(BB_CAFE, "sheet:g5_amarys.png", (BB_CAFE_TABLE[0] + 2, BB_CAFE_TABLE[1]), ["Amarys: ...Hello."], stay=True),
             _here(BB_CAFE, LACEY, (BB_CAFE_TABLE[0], BB_CAFE_TABLE[1] - 2), ["Lacey: Welcome! The League Club decides by vote."], stay=True),
             {"person": "Drayton", "lines": ["Drayton: The League Club votes on whether an exchange student can join. And the Champion gets the last word."]},
             _cast(BB_CAFE, KIERAN_CH, (BB_CAFE_TABLE[0] + 4, BB_CAFE_TABLE[1] + 4), ["Kieran: ..."], stay=True),
             _here(BB_CAFE, CARMINE, (BB_CAFE_TABLE[0] - 3, BB_CAFE_TABLE[1] + 2), ["Carmine: Kieran?! You're the Champion?"], stay=True),
             {"as": 5, "lines": ["Kieran: Let them join. Then I'll beat them in front of everyone."], "leave": list(_spot(BB_CAFE, BB_CAFE_TABLE[0] + 4, BB_CAFE_TABLE[1] + 4))}],
    "event": {"lines": ["Drayton: That's a yes! Go sign up at the front desk."], "flag": "pd_bb_cafe",
              "travel": "TERARIUM_CENTRAL_PLAZA", "land": ["entrance", BB_DESK[0] + 1, BB_DESK[1] + 1]}})
_add(BB_CAFE, *BB_CAFE_TABLE, [
    {"text": "Drayton", "action": "EVENT", "_look": DRAYTON, "condition": ["pd_bb_dorm", "not:pd_bb_cafe"], "event": {
        "lines": ["Drayton: Yo. Meet the BB League's Elite Four - Crispin, Amarys, Lacey, and me.",
                  "Crispin: Fire it up! A new challenger!", "Amarys: ...Hello.",
                  "Drayton: The League Club votes on whether an exchange student can join. And the Champion gets the last word.",
                  "Kieran: ...", "Carmine: Kieran?! You're the Champion?",
                  "Kieran: Let them join. Then I'll beat them in front of everyone.",
                  "Drayton: That's a yes! Go sign up at the front desk."],
        "flag": "pd_bb_cafe", "travel": "TERARIUM_CENTRAL_PLAZA", "land": ["entrance", BB_DESK[0] + 1, BB_DESK[1] + 1]}},
    _say("Drayton", "Drayton: Front desk, in the Entrance Hall. Go on.", _look=DRAYTON, condition=["pd_bb_cafe", "not:pd_bb_registered"])])

# ---- D3 parts D and E (paldea-2 12-10; Jordan's cards via the hub): Blueberry Quests on a board (the Entrance Hall's quest
# desk, the Club Room's board) pay BP; the Club Room's computer invites special coaches (200 BP each: src/world/
# blueberry_club.py COACHES, their su2_bukatu_* teams from Scarlet's file, doubles), Director Cyrano once ten have come; a
# TM seller for The Indigo Disk's TMs (battle_points.SHOPS "sv_blueberry_tms"). The biome upgrades are 3,000 BP (Scarlet's).
from src.world import blueberry_club as _bbc   # noqa: E402
_FIG = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "assets", "data", "dungeon_sprites.json"),
                      encoding="utf-8"))["figures"]


def _walker(name):
    """The sheet someone walks on elsewhere in Paldea (dungeon_sprites.json figures)."""
    return next(("sheet:" + v["sheet"] for k, v in sorted(_FIG.items()) if k.startswith("PALDEA") and k.split(":", 1)[1] == name
                 and isinstance(v, dict) and v.get("sheet")), None)


_BBQ_EV = {"world": "blueberry_club", "bbq": True}
_add(BB_HALL, *_spot(BB_HALL, BB_HALL_LOBBY[0] - 4, BB_HALL_LOBBY[1] + 1), {"text": "Quest Desk", "action": "EVENT", "_look": CLERK,
     "condition": ["pd_bb_class1"], "event": dict(_BBQ_EV, lines=["Clerk: Blueberry Quests! Finish one and come back for your BP."])})
BB_CLUB["art"][14][15] = "!"
BB_CLUB["signs"].append(["BLUEBERRY QUESTS", "The quest board: three quests at a time."])
BB_CLUB["sign_events"]["15,14"] = {"text": "Quest board", "action": "EVENT", "event": dict(_BBQ_EV)}
_add(BB_CLUB, 30, 10, {"text": "TM Seller", "action": "EVENT", "_look": CLERK, "condition": ["pd_bb_club"],
                      "event": {"world": "blueberry_club", "bp_shop": "sv_blueberry_tms",
                                "lines": ["Club member: The League Club's TMs - Draco Meteor, Steel Beam and the rest. BP only!"]}})
# (F13: round the carpet, clear of the desks, the sofa, Cyrano's desk and the shelves - the room's own floor)
_COACH_AT = ([(x, y) for y in (6, 8, 14) for x in range(18, 31, 2)] + [(18, 11), (20, 11), (22, 12), (29, 11)])


def _coach_battle(key, name, tid, sprite):
    first = tid if isinstance(tid, str) else next(iter(tid.values()))
    b = _bb_battle(first, "PKMN_TRAINER", sprite, ["%s: What a battle! You've got Blueberry's spirit, all right." % name])
    if not isinstance(tid, str):   # (Nemona's and Clavell's teams go by your starter, as in Scarlet)
        b["team_choice"] = {s: list(BBT[t]["team"]) for s, t in tid.items()}
    b["name"] = name
    return b


# Sign-off (c) (12-15): what each visitor gives the first time, the random rewards after, and their trade after three visits
# (one for Cyrano) are src/world/paldea_coaches.py's, by "visitor" (the Herba Mystica of G9 among them)
def _visitor(k, b):
    return dict(b, visitor=k)


def _club_trade(k, name, look, cond=()):
    return {"text": name, "action": "EVENT", "_look": look, "condition": ["world:paldea_coaches:trade:" + k] + list(cond),
            "event": {"world": "paldea_coaches", "who": k, "name": name.split()[-1]}}


# (those who stand nowhere else in Paldea by this name; the school nurse is Miriam's own look)
_COACH_OWN = {"jacq": "sheet:g5_jacq.png", "miriam": "sheet:g5_miriam.png",   # (12-13: Miriam's own, Sprites 8e34fad12)
              **{_c: "sheet:pd_%s.png" % _c for _c in ("raifort", "saguaro", "salvatore", "tyme")}}
for (_ck, _cn, _ct, _cs), _at in zip(_bbc.COACHES, _COACH_AT):
    _cx, _cy = _spot(BB_CLUB, *_at)
    _looks = ([("sheet:" + sh, [c]) for sh, c in CLAVELL] if _ck == "clavell"
              else [(_walker(_cn) or _COACH_OWN[_ck], [])])
    _add(BB_CLUB, _cx, _cy, [_club_trade(_ck, _cn, _lk, [_bbc.coach_flag(_ck)] + _lc) for _lk, _lc in _looks] + [
        {"text": _cn, "action": "EVENT", "_look": _lk, "condition": [_bbc.coach_flag(_ck), "not:pd_bb_cbeat_" + _ck] + _lc,
         "event": {"lines": ["%s: Thanks for the invite! I'm one of the club's special coaches now. Let's battle - doubles, Blueberry style!" % _cn],
                   "flag": "pd_bb_cbeat_" + _ck, "heal": True, "battle": _visitor(_ck, _coach_battle(_ck, _cn, _ct, _cs))}}
        for _lk, _lc in _looks] + [
        # (12-12: again once a day - Scarlet's coaches battle you as often as you ask)
        {"text": _cn, "action": "EVENT", "_look": _lk, "condition": ["pd_bb_cbeat_" + _ck] + _lc,
         "event": {"lines": ["%s: Coaching at Blueberry's fun! Ready for today's battle?" % _cn], "daily": True,
                   "flag": "pd_bb_cday_" + _ck, "done": ["%s: Great battle today! Come back tomorrow and we'll go again." % _cn],
                   "heal": True, "battle": _visitor(_ck, _coach_battle(_ck, _cn, _ct, _cs))}} for _lk, _lc in _looks])
    BB_CLUB.setdefault("moves", {})["%d,%d" % (_cx, _cy)] = {"m": "face", "d": "r"}
_add(BB_CLUB, *_spot(BB_CLUB, 23, 10), [
    {"text": "Director Cyrano", "action": "EVENT", "_look": CYRANO, "color": "RED",
     "condition": ["world:paldea_coaches:trades:10", "not:pd_bb_cyrano"], "event": {
         "lines": ["Cyrano: Ten trades in the Club Room? You've been busy making friends, yeah?",
                   "Cyrano: I was a Trainer before I was a director, you know. Let's have a battle - just for fun!"],
         "flag": "pd_bb_cyrano", "heal": True,
         "battle": _visitor("cyrano", _bb_battle("shiano", "PKMN_TRAINER", "cyrano.png", ["Cyrano: Ha! That's the stuff. Blueberry's lucky to have you."]))}},
    _club_trade("cyrano", "Director Cyrano", CYRANO, ["pd_bb_cyrano"]),
    _say("Director Cyrano", "Cyrano: Good battle, that. Come round the Club Room any time, yeah?", _look=CYRANO, condition=["pd_bb_cyrano"])])

# ---- D3 part F (paldea-2 12-10; IGN's four "Biome Elite Four" pages and "Facing the Blueberry League Club Champion", our
# words): each of the BB League's Elite Four waits at their biome's plaza with a trial desk (50 BP - Drayton's free); the
# trial (src/world/blueberry_trials.py), then a double battle with the file's team and their TM; with all four beaten,
# Kieran at Blueberry's front desk: the Champion's double (brother_02_01), a Master Ball, bb_league_champion (the flag the
# post-game's paradoxes and Briar's expedition already wait on). Crispin's trial: trades and battles for a spicy sandwich;
# Amarys's: the Canyon's flying course; Lacey's: her five questions (a wrong one, a student's battle); Drayton's: three
# students who battle only Pokemon caught in the Terarium.
CRISPIN, AMARYS = "sheet:g5_crispin.png", "sheet:g5_amarys.png"   # (12-13: their own, dev/builders/paldea_walkers.py)
# The Item Printer (G10 12-15, Bulbapedia: Reese of the Science Club, in the League Club Room; 200 BP installs it -
# src/world/paldea_printer.py). Her spot is ours; her sheet her own (dev/builders/paldea_named.py).
_add(BB_CLUB, *_spot(BB_CLUB, 30, 13), {"text": "Reese", "action": "EVENT", "_look": "sheet:g5_reese.png",
                                        "condition": ["pd_bb_club"], "event": {"world": "paldea_printer"}})
# Synclaire and the Synchro Machine (G11 12-15, Bulbapedia: from Synclaire in the Central Plaza after her trial test, once
# The Indigo Disk is done - here once Terapagos is caught). Her spot is ours; her sheet her own (dev/builders/paldea_named.py).
_add(TP, *_spot(TP, BB_DOOR[0] - 4, BB_DOOR[1] + 4), [
    {"text": "Synclaire", "action": "EVENT", "_look": "sheet:g5_synclaire.png", "condition": ["pd_ud_done"],
     "event": {"world": "paldea_synchro"}}])
# The League Club Room's rematches (G4 12-14, Bulbapedia's Lacey / Drayton / Crispin / Amarys / Carmine / Kieran pages):
# once Terapagos is caught, the BB Elite Four battle you here once a day with their Elite Four teams; after Mochi Mayhem
# Carmine and Kieran come too, with their Club Room teams (Lv 82-87; not in the file's table read, so built from the
# pages). Nemona, Arven and Penny are the coaches above. Scarlet has them drop in "sometimes"; ours are always there.
BBT["club_kieran"] = dict(BBT["brother_02_01"], levels=[85, 85, 86, 86, 86, 87])
BBT["club_carmine"] = {"name": "Carmine", "team": [262, 733, 877, 38, 560, 1013], "levels": [82, 82, 82, 82, 82, 83],
                       "held": [None, None, "FOCUS_SASH", None, None, "OCCA_BERRY"],
                       "moves": [["SUPER-FANG", "HOWL", "YAWN", "SUCKER-PUNCH"], ["BEAK-BLAST", "THROAT-CHOP", "FLAME-CHARGE", "DUAL-WINGBEAT"],
                                 ["AURA-WHEEL", "LASH-OUT", "THUNDER-WAVE", "SEED-BOMB"], ["FLAMETHROWER", "EXTRASENSORY", "WILL-O-WISP", "DISABLE"],
                                 ["BRICK-BREAK", "CRUNCH", "ICE-PUNCH", "BULK-UP"], ["MATCHA-GOTCHA", "HEX", "STUN-SPORE", "SCALD"]],
                       "tera": [None, None, None, None, None, "GRASS"]}
for (_rn, _rt, _rs, _rl, _rc), _rat in zip((
        ("Lacey", "fairy4_02_02", "lacey.png", LACEY, "pd_ud_done"), ("Drayton", "dragon4_02_01", "drayton.png", DRAYTON, "pd_ud_done"),
        ("Crispin", "hono4_02_01", "crispin.png", CRISPIN, "pd_ud_done"), ("Amarys", "hagane4_02_01", "amarys.png", AMARYS, "pd_ud_done"),
        ("Carmine", "club_carmine", "carmine.png", CARMINE, "pd_mochi_done"), ("Kieran", "club_kieran", "kieran.png", KIERAN_CH, "pd_mochi_done")),
        ((3, 6), (6, 6), (9, 6), (12, 6), (4, 11), (8, 11))):
    _rx, _ry = _spot(BB_CLUB, *_rat)
    _add(BB_CLUB, _rx, _ry, [_club_trade(_rn.lower(), _rn, _rl, [_rc]), {"text": _rn, "action": "EVENT", "_look": _rl, "condition": [_rc], "event": {
        "lines": ["%s: Hey! Up for today's battle? Club rules - one a day!" % _rn], "daily": True,
        "flag": "pd_bb_re_" + _rn.lower(), "heal": True,
        "done": ["%s: That was a good one. Same time tomorrow?" % _rn],
        "battle": _visitor(_rn.lower(), _bb_battle(_rt, "PKMN_TRAINER", _rs, ["%s: Whew! You're still the strongest in the club." % _rn]))}}])
    BB_CLUB.setdefault("moves", {})["%d,%d" % (_rx, _ry)] = {"m": "face", "d": "d"}

_STU = {"m": ["sheet:g5_student_blueberry_m%d.png" % i for i in (1, 2, 3, 4)], "f": ["sheet:g5_student_blueberry_f%d.png" % i for i in (1, 2, 3, 4)]}


_BB_GIRLS = ("Julienne", "Carmela", "Felicia", "Vanessa", "Winter")   # (Blueberry's uniform, boy's or girl's: Showdown's pictures, 12-12)


def _trial_battle(tid, won, cls="STUDENT", sprite=None):
    sprite = sprite or ("sd_juliana-bb.png" if BBT[tid]["name"] in _BB_GIRLS else "sd_florian-bb.png")
    b = _bb_battle(tid, cls, sprite, won, boss=False, balls=3)
    return b


def _e4(m, at, k, tid, sprite, tm, before, ready, won, after, look):
    """An Elite Four member: before their trial, during it, ready to battle, beaten."""
    on, fl = "pd_bb_%s_on" % k, "pd_bb_e4_" + k
    _add(m, *at, [
        _say(_bbt_name(tid), *before, _look=look, condition=["pd_bb_registered", "not:" + on]),
        {"text": _bbt_name(tid), "action": "EVENT", "_look": look, "condition": ready[0], "event": {
            "lines": list(ready[1]), "flag": fl, "heal": True,
            "battle": dict(_bb_battle(tid, "BB_ELITE_FOUR", sprite, won, balls=8), rewards={"balls": 8, tm: 1})}},
        _say(_bbt_name(tid), *after, _look=look, condition=[fl])])


def _sayf(text, *lines, flag, **kw):
    """Someone whose talk sets a flag (a trade)."""
    o = _say(text, *lines, **kw)
    o["event"]["flag"] = flag
    return o


def _bbt_name(tid):
    return BBT[tid]["name"]


def _desk(m, at, k):
    _add(m, *at, {"text": "Trial Desk", "action": "EVENT", "_look": CLERK, "condition": ["pd_bb_registered", "not:pd_bb_e4_" + k],
                  "event": {"world": "blueberry_trials", "pay": k}})


# Crispin, the Savanna Plaza: the spicy sandwich
_SV, _sx, _sy = T3["SAVANNA_BIOME"], BB_PLAZAS["SAVANNA_BIOME"][0], BB_PLAZAS["SAVANNA_BIOME"][1]
_ON = "pd_bb_crispin_on"
_desk(_SV, (_sx - 3, _sy), "crispin")
_e4(_SV, (_sx + 3, _sy), "crispin", "hono4_02_01", "crispin.png", "TM207",
    ["Crispin: Yo! Wanna battle me? Pay the desk and take my Elite Trial first!"],
    ([_ON, "world:blueberry_trials:sandwich", "not:pd_bb_e4_crispin"],
     ["(You make a sandwich: two jalapenos, onion, chorizo, mustard, mayonnaise and chili sauce...)",
      "Crispin: WHOA, that's HOT! That's the spiciest sandwich EVER! Trial passed! Now let's BATTLE!"]),
    ["Crispin: Argh! You're on fire! Take this - Temper Flare!"],
    ["Crispin: That battle was SCORCHING! Go take on the others!"], CRISPIN)
_add(_SV, _sx + 2, _sy + 1, _say("Crispin", "Crispin: My trial: make me a SUPER spicy sandwich - but no ingredients of your own!",
                                  "Crispin: Two jalapenos, an onion, chorizo, mustard, mayonnaise and chili sauce. Trade and battle the others for 'em!",
                                  _look=CRISPIN, condition=[_ON, "not:world:blueberry_trials:sandwich", "not:pd_bb_e4_crispin"]))
_add(_SV, _sx - 6, _sy + 3, [
    {"text": "Julienne", "action": "EVENT", "_look": _STU["f"][2], "condition": [_ON, "not:pd_bb_cr_salad"], "event": {
        "lines": ["Julienne: Ingredients? Beat me and I'll give you my potato salad."], "flag": "pd_bb_cr_salad", "heal": True,
        "battle": _trial_battle("honochallenge_02", ["Julienne: Fine! Here's the potato salad. (You got potato salad.)"])}}])
_add(_SV, _sx - 9, _sy, _sayf("Student", "Student: Potato salad?! I'll trade you an onion, a cucumber AND prosciutto for it!",
                             "(You traded the potato salad for an onion, a cucumber and prosciutto.)", _look=_STU["m"][0],
                             condition=[_ON, "pd_bb_cr_salad", "not:pd_bb_cr_onion"], flag="pd_bb_cr_onion"))
_add(_SV, _sx, _sy + 4, [
    {"text": "Roux", "action": "EVENT", "_look": _STU["m"][1], "condition": [_ON, "not:pd_bb_cr_jal1"], "event": {
        "lines": ["Roux: A jalapeno? Win it off me!"], "flag": "pd_bb_cr_jal1", "heal": True,
        "battle": _trial_battle("honochallenge_03", ["Roux: Hot stuff. Here's your jalapeno. (You got a jalapeno.)"])}}])
_add(_SV, _sx + 6, _sy + 4, _sayf("Student", "Student: A cucumber! I'll swap you chili sauce for it.",
                                 "(You traded the cucumber for chili sauce.)", _look=_STU["f"][0],
                                 condition=[_ON, "pd_bb_cr_onion", "not:pd_bb_cr_chili"], flag="pd_bb_cr_chili"))
_add(_SV, _sx - 3, _sy + 6, [
    {"text": "Carmela", "action": "EVENT", "_look": _STU["f"][3], "condition": [_ON, "not:pd_bb_cr_mayo"], "event": {
        "lines": ["Carmela: My mayonnaise? Only if you win!"], "flag": "pd_bb_cr_mayo", "heal": True,
        "battle": _trial_battle("honochallenge_01", ["Carmela: Okay, okay. Mayonnaise is yours. (You got mayonnaise.)"])}}])
_add(_SV, _sx + 3, _sy + 6, {"text": "Riddle Student", "action": "EVENT", "_look": _STU["m"][2], "condition": [_ON, "not:pd_bb_cr_eov"],
                             "event": {"world": "blueberry_trials", "trivia": True,
                                       "lines": ["Student: Riddle me this - I'm made of eggs, oil and vinegar. What am I?"]}})
_add(_SV, _sx + 9, _sy - 2, _sayf("Student", "Student: Eggs! I'll give you chorizo for some.", "(You traded eggs for chorizo.)",
                                 _look=_STU["m"][3], condition=[_ON, "pd_bb_cr_eov", "not:pd_bb_cr_chorizo"], flag="pd_bb_cr_chorizo"))
_add(_SV, _sx + 9, _sy, _sayf("Student", "Student: Prosciutto and olive oil? Here's a jalapeno for both.",
                             "(You traded the prosciutto and olive oil for a jalapeno.)", _look=_STU["m"][0],
                             condition=[_ON, "pd_bb_cr_eov", "pd_bb_cr_onion", "not:pd_bb_cr_jal2"], flag="pd_bb_cr_jal2"))
_add(_SV, _sx + 9, _sy + 2, _sayf("Student", "Student: Vinegar? Mustard or marmalade for it... mustard, right? Here!",
                                 "(You traded the vinegar for mustard.)", _look=_STU["f"][1],
                                 condition=[_ON, "pd_bb_cr_eov", "not:pd_bb_cr_mustard"], flag="pd_bb_cr_mustard"))
# Amarys, the Canyon Plaza: the flying course
_CN, _cx, _cy = T3["CANYON_BIOME"], BB_PLAZAS["CANYON_BIOME"][0], BB_PLAZAS["CANYON_BIOME"][1]
_desk(_CN, (_cx - 3, _cy), "amarys")
_e4(_CN, (_cx + 3, _cy), "amarys", "hagane4_02_01", "amarys.png", "TM225",
    ["Amarys: ...A challenger. The desk takes your BP. Then my trial."],
    (["pd_bb_amarys_trial", "not:pd_bb_e4_amarys"], ["Amarys: You flew it. Then we battle. ...Don't hold back."]),
    ["Amarys: ...You're strong. Here. Hard Press."],
    ["Amarys: ...Go on. The others are waiting."], AMARYS)
_add(_CN, _cx + 2, _cy + 1, {"text": "Amarys", "action": "EVENT", "_look": AMARYS, "condition": ["pd_bb_amarys_on", "not:pd_bb_amarys_trial"],
                             "event": {"world": "blueberry_trials", "rings": True,
                                       "lines": ["Amarys: My trial: fly the canyon course in 30 seconds. My herb lets your ride really fly.",
                                                 "Amarys: Fly through the Magnemite rings for more time. Ready? Go."]}})
# Amarys in Classroom 3-2 once the Indigo Disk's story is told: her supplements let your ride fly for good (as in Scarlet;
# src/world/paldea_rides.py, 12-12)
_C2 = TP["rooms"]["class_2"]
_add(_C2, *_spot(_C2, _bb_entry("BB_CLASS_2")[0], _bb_entry("BB_CLASS_2")[1] - 3), [
    {"text": "Amarys", "action": "EVENT", "_look": AMARYS, "condition": ["pd_ud_done", "not:pd_ride_fly"], "event": {
        "lines": ["Amarys: ...You came. I finished it - the herb blend from my trial. This one lasts.",
                  "({legend} leaped out of its Ball and ate every bite!)",
                  "Amarys: ...Good. It can fly now. Anywhere out in the wild.",
                  "(Your ride learned to Fly! Face whatever bars your way and press Space: it flies you over.)"],
        "flag": "pd_ride_fly"}},
    _say("Amarys", "Amarys: ...How's the sky? Face a cliff and press Space. It'll carry you over.", _look=AMARYS, condition=["pd_ride_fly"])])
# Lacey, the Coastal Plaza: her quiz (a wrong answer: that question's student battles you)
_LQ = [_trial_battle("fairychallenge_0%d" % i, ["%s: You win! Now get the next one right!" % BBT["fairychallenge_0%d" % i]["name"]])
       for i in range(1, 6)]
for _i, _b in enumerate(_LQ):
    _b["dialogue"]["intro"] = ["%s: Wrong answer! That one was my question - battle me!" % _b["name"]]
_cx2, _cy2 = BB_COASTAL_PLAZA
_desk(_CO, (_cx2 - 4, _cy2 - 2), "lacey")
_e4(_CO, (_cx2 + 4, _cy2 - 2), "lacey", "fairy4_02_02", "lacey.png", "TM227",
    ["Lacey: A challenger? Rules are rules: pay the desk, then take my Elite Trial!"],
    (["pd_bb_lacey_trial", "not:pd_bb_e4_lacey"], ["Lacey: Five out of five! Now for the real test - battle!"]),
    ["Lacey: Full marks! Here's Alluring Voice."],
    ["Lacey: You passed with flying colors. On to the next!"], LACEY)
_add(_CO, _cx2 + 3, _cy2 - 1, {"text": "Lacey", "action": "EVENT", "_look": LACEY, "condition": ["pd_bb_lacey_on", "not:pd_bb_lacey_trial"],
                               "event": {"world": "blueberry_trials", "quiz": True, "students": _LQ,
                                         "lines": ["Lacey: My Elite Trial is a quiz! Five questions. Ready?"]}})
# (Satoru, west of the plaza, tells you about the nap after a battle: the content file's trainer, as in Scarlet)
# Drayton, the Polar Plaza: three students, only Pokemon caught in the Terarium
_PO, _px, _py = T3["POLAR_BIOME"], BB_PLAZAS["POLAR_BIOME"][0], BB_PLAZAS["POLAR_BIOME"][1]
_desk(_PO, (_px - 3, _py), "drayton")
_e4(_PO, (_px + 3, _py), "drayton", "dragon4_02_01", "drayton.png", "TM226",
    ["Drayton: Wanna take me on? Sign up at the desk. It's free - on me."],
    (["pd_bb_dr_dragonchallenge_01", "pd_bb_dr_dragonchallenge_02", "pd_bb_dr_dragonchallenge_03", "not:pd_bb_e4_drayton"],
     ["Drayton: You beat all three with Terarium Pokemon? Heh. Swap your team back if you want. Then - let's go."]),
    ["Drayton: Whoa... You're the real deal. Take Dragon Cheer."],
    ["Drayton: That's the Elite Four done? Kieran'll be waiting at the front desk."], DRAYTON)
for _j, _tid in enumerate(("dragonchallenge_01", "dragonchallenge_02", "dragonchallenge_03")):
    _nm = BBT[_tid]["name"]
    _sh = (_STU["m"][3], _STU["f"][2], _STU["m"][1])[_j]
    _add(_PO, _px - 3 + 3 * _j, _py + 4, [
        {"text": _nm, "action": "EVENT", "_look": _sh,
         "condition": ["pd_bb_drayton_on", "world:blueberry_trials:terarium_party", "not:pd_bb_dr_" + _tid], "event": {
             "lines": ["%s: Drayton's trial! Your team's all caught in the Terarium? Then battle!" % _nm],
             "flag": "pd_bb_dr_" + _tid, "heal": True,
             "battle": _trial_battle(_tid, ["%s: Beaten by Terarium Pokemon... nice." % _nm])}},
        {"text": _nm, "action": "EVENT", "_look": _sh,
         "condition": ["pd_bb_drayton_on", "not:world:blueberry_trials:terarium_party", "not:pd_bb_dr_" + _tid],
         "event": {"world": "blueberry_trials", "party": True,
                   "lines": ["%s: Drayton's trial: only Pokemon you caught in the Terarium. Your whole party, yeah?" % _nm]}},
        _say(_nm, "%s: Good luck against Drayton!" % _nm, _look=_sh, condition=["pd_bb_dr_" + _tid])])
# Kieran, the Champion: at Blueberry's front desk once all four are beaten
_add(BB_HALL, BB_DESK[0] + 2, BB_DESK[1], [
    {"text": "Kieran", "action": "EVENT", "_look": KIERAN_CH, "color": "RED",
     "condition": ["world:blueberry_trials:e4", "not:bb_league_champion"], "event": {
         "lines": ["Clerk: You've beaten the Elite Four! Sign here to challenge the Champion... registered!",
                   "Kieran: ...Took you long enough.", "Kieran: I'm not the kid you beat in Kitakami. I'm the Champion now.",
                   "Kieran: This time, I win. Doubles. Let's go!"],
         "flag": "bb_league_champion", "heal": True,
         "battle": dict(_bb_battle("brother_02_01", "BB_CHAMPION", "sd_kieran-champion.png",
                              ["Kieran: ...No. No way. I... lost again?",
                               "Drayton: That's it! We've got a new Champion! Here - the League's prize. A Master Ball!"],
                              ["Kieran: See? I'm the strongest now!"]), rewards={"balls": 25, "MASTER_BALL": 1})}},
    _say("Kieran", "Kieran: ...Leave me alone.", _look=KIERAN_CH, condition=["bb_league_champion", "not:pd_mochi_done"])])   # (G4: the Club Room after)

# Jordan 12-08 (kanto_handoff/standin_sprites/README.md): a basic trainer class with no Paldea art of its own takes
# Black 2's own class sprite - the b2_c walking sheet and the b2_ battle picture (Unova's class->sheet pairs) - not a
# borrowed Kalos/HGSS one. Academy Students, Team Star and named people (Dendra, Jacq, the Star bosses, Mum) keep
# theirs till Jordan's own are made (standin_sprites/paldea.md).
_B2_CLASS = {   # class: (walking sheet, battle picture)
    "BLACK BELT": ("b2_c46", "b2_black_belt"), "HIKER": ("b2_c64", "b2_hiker"), "COURIER": ("b2_c68", "b2_depot_agent"),
    "BACKPACKER": ("b2_c48", "b2_backpacker_m"), "DRAGON TAMER": ("b2_c31", "b2_ace_trainer_f"),
    "YOUNGSTER": ("b2_c11", "b2_youngster"), "POKEMANIAC": ("b2_c24", "b2_pokefan_m"),
    "MUSICIAN": ("b2_c297", "b2_guitarist"), "WORKER": ("b2_c67", "b2_worker"), "SCIENTIST": ("b2_c73", "b2_scientist_m"),
    "BUSINESSMAN": ("b2_c52", "b2_clerk_m"), "OFFICE_LADY": ("b2_c53", "b2_clerk_f"), "ARTIST": ("b2_c17", "b2_lady"),
    "WAITRESS": ("b2_c43", "b2_waitress"), "WAITER": ("b2_c42", "b2_waiter"), "CHEF": ("b2_c66", "b2_baker"),
    "MODEL": ("b2_c45", "b2_socialite"), "JANITOR": ("b2_c69", "b2_janitor"), "DRIVER": ("b2_c68", "b2_depot_agent")}
_B2_SHEET = {   # everyone else on a borrowed class sheet (Center, shops, Gym staff, townsfolk)
    "kx_nurse": "b2_c78", "kx_clerk": "b2_c79", "kx_gym_guide": "b2_c187", "kx_ace_m": "b2_c30", "kx_ace_f": "b2_c31",
    "kx_artist_f": "b2_c17", "kx_beauty": "b2_c22", "kx_gardener": "b2_c25", "kx_gentleman": "b2_c44",
    "kx_lady": "b2_c17", "kx_lass": "b2_c15", "kx_man": "b2_c19", "kx_man_1": "b2_c19", "kx_man_2": "b2_c18",
    "kx_preschooler_f": "b2_c154", "kx_scientist_m": "b2_c73", "kx_teenager": "b2_c10", "kx_woman": "b2_c20",
    "kx_woman_1": "b2_c21", "kx_waitress": "b2_c43", "hg_waiter": "b2_c42", "hg_delivery": "b2_c68",
    "kx_worker_1": "b2_c69", "kx_worker_2": "b2_c67", "kx_youngster": "b2_c11", "kx_hiker": "b2_c64",
    "kx_blackbelt": "b2_c46", "kx_backpacker": "b2_c48", "kx_rising_star_m": "b2_c297",
    # Academy Students (Jordan 12-08: classes walk on Black 2's own sheet before any Gemini one): School Kid boy/girl
    "kx_schoolboy": "b2_c13", "kx_school_boy_t": "b2_c13", "kx_schoolgirl": "b2_c15", "kx_school_girl_t": "b2_c15"}
_B2_KEEP = ("Dendra", "Gisela", "Adara", "Jacq", "Mr. Jacq")   # (named: on Jordan's Gemini list)
_B2_BY_NAME = {"Emily": "b2_c184", "Rafael": "b2_c183", "Old Man": "b2_c28"}


# Jordan 12-09: the Academy's students walk on our own student sheets (dev/paldea/drawn_sheets/make_students.py; sources
# in sources/paldea/students): four boys and four girls, each drawn in Naranja's orange and Uva's purple - the game picks
# by Scarlet or Violet ("@student_m1" etc., src/states/overworld/dungeon.py scene_sheet). Each student keeps one look,
# picked from their name; the teens twice as often as the little ones and the older students. (Kitakami's people are
# not the Academy's: they stay as they are. Blueberry's own sheets, g5_student_blueberry_*, wait for the Indigo Disk.)
_STUDENT_PICK = ("1", "2", "1", "2", "3", "4")
_SCHOOL_STEMS = {"kx_schoolboy": "m", "kx_school_boy_t": "m", "kx_schoolgirl": "f", "kx_school_girl_t": "f"}
_ACADEMY_ON = [True]


def _student_look(who, g):
    import zlib
    return "@student_%s%s" % (g, _STUDENT_PICK[zlib.crc32(str(who).encode("utf-8")) % len(_STUDENT_PICK)])


def _b2_sheet(val, who, student=False):
    pre = "sheet:" if val.startswith("sheet:") else ""
    base = val[len(pre):]
    stem = base[:-4] if base.endswith(".png") else base
    if stem.startswith(("g5_student_", "@student_")):   # (a uniform already: Blueberry's students changed into the Academy's for their battles, 12-13)
        return val
    if who in ("Gisela", "Adara"):   # (Medali's two students, in Academy uniform)
        return pre + _student_look(who, "f")
    if _ACADEMY_ON[0] and (stem in _SCHOOL_STEMS or student):   # (a Student trainer on any sheet: a boy's or a girl's)
        girl = any(t in stem for t in ("girl", "lass", "_f", "woman", "lady", "beauty", "b2_c15"))
        return pre + _student_look(who, _SCHOOL_STEMS.get(stem) or ("f" if girl else "m"))
    if who in _B2_KEEP or who.startswith("Mr. Jacq") or stem.startswith("pd_clavell"):   # (Mr. Walksabout is a "Passerby" on Clavell's)
        return val
    new = _B2_BY_NAME.get(who) if stem in ("kx_psychic", "kx_man_1", "kx_punk_m") else None
    new = new or _B2_SHEET.get(stem)
    return pre + new + base[len(stem):] if new else val


def _b2_pass(o, who=""):
    if isinstance(o, dict):
        who = o.get("text") or o.get("name") or who
        bt = (o.get("event") or {}).get("battle") if isinstance(o.get("event"), dict) else None
        if isinstance(bt, dict) and bt.get("class") in _B2_CLASS and isinstance(o.get("_look"), str):
            o["_look"] = "sheet:%s.png" % _B2_CLASS[bt["class"]][0]
            bt["sprite"] = _B2_CLASS[bt["class"]][1] + ".png"
        for k in ("_look", "sheet"):
            if isinstance(o.get(k), str):
                o[k] = _b2_sheet(o[k], str(who).strip(), isinstance(bt, dict) and bt.get("class") == "STUDENT")
        for v in o.values():
            _b2_pass(v, who)
    elif isinstance(o, list):
        for v in o:
            _b2_pass(v, who)


# ---- D4 part B (paldea-2 12-10, The Indigo Disk; Jordan's cut paldea2/d4/D4A_BLOCKOUT.md, OK'd 12-10): the Area Zero
# Underdepths walked - two maps by height as Area Zero's (UNDERDEPTHS_UPPER above -22 m: the lift, the trail, crystal
# ledges, the treasure room; UNDERDEPTHS_LOWER -64 to -22 m: the cave floors, the pool), and the crystal chamber
# (Terapagos's room a_w23_d11) its own map. Scarlet's own rooms a_w23_d10 / d11 (paldea_rom_tools/underdepths_import.py).
# The Zero Lab's lift goes on down once the Indigo Disk opens it (pd_ud_open, D4-C). The levels join by drop and climb
# spots; every ledge Scarlet reaches only on the ride is joined to the trail by a climb spot of its own (Jordan's pick
# (a)); the ten pits drop you at their landings (pick 3). The five crystal clusters bar the way till their Stellar
# Pokemon is beaten (pd_ud_gem_a-e, D4-C). Item balls: underdepths_content.json (Tera Shards aren't ours: skip list);
# wild Pokemon: the file's fixed ones (Glimmora, Carbink, Glimmet, Gible), dlc_area_data.json.
UD_KEYS = {"UNDERDEPTHS_UPPER": "UNDERDEPTHS_UPPER", "UNDERDEPTHS_LOWER": "UNDERDEPTHS_LOWER",
           "CRYSTAL_CHAMBER": "UNDERDEPTHS_CHAMBER"}
KEYS.update(UD_KEYS)
NEW_MAPS += tuple(UD_KEYS)
UD = {k: _base(k) for k in UD_KEYS}
for _k, _m in UD.items():
    _shut_holes(_k, _m)
    _m["fog3d"] = dict(CAVE_FOG)
    _m["theme"] = "cave"
    _m["rock_climb"] = True
UU, UL, UC = UD["UNDERDEPTHS_UPPER"], UD["UNDERDEPTHS_LOWER"], UD["CRYSTAL_CHAMBER"]
# (12-17: Scarlet's pits have an unseen floor some 4 m under their fall triggers (cave01_04 at -48.7 m, cave01_01 at -28.2 m): the
#  game sends you back to a landing before you touch it. Read as ground, it was half the lower map, walked on in the dark.
#  What isn't drawn is shut; the rocks and crystals left standing in it get their climb spots below, _ud_join.)
UD_DARK = _shut_air("UNDERDEPTHS_LOWER", UL, cut=True)
_UCON = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "underdepths_content.json"), encoding="utf-8"))


def _ud_pt(key, kind, name=None):
    return [p for p in GEO[key]["points"] if p["kind"] == kind and (name is None or p["name"] == name)]


UD_LEVELS = _level_links("UNDERDEPTHS_UPPER", UU, "UNDERDEPTHS_LOWER", UL, "v", "<")
# the lift: the Zero Lab's hall, beside its lift to the machine room -> the Underdepths' lift (event_bg_elevator_base)
UD_LIFT = _spot(UU, *(lambda p: (p["x"], p["y"]))(_ud_pt("UNDERDEPTHS_UPPER", "lift")[0]))
_lab_ud = _spot(LAB, _ld[0] + 2, _ld[1])
_mouth("PALDEA_ZERO_LAB", LAB, _lab_ud, "UNDERDEPTHS_UPPER", UU, UD_LIFT)
LAB.setdefault("barred", []).append({"tiles": [list(_lab_ud)], "until": {"condition": ["pd_ud_open"]}, "look": "unseen",
                                     "lines": ["(A second lift, sealed. It answers to nothing you have.)"]})
LAB.setdefault("labels", {})[LAB["art"][_lab_ud[1]][_lab_ud[0]]] = "UNDERDEPTHS"
# the chamber: the map change at the far end of the pool's ring -> the chamber's way back
_cd = _ud_pt("UNDERDEPTHS_LOWER", "door")[0]
_bd = _ud_pt("CRYSTAL_CHAMBER", "door")[0]
UD_DOOR = _spot(UL, _cd["x"], _cd["y"])
UC_DOOR = _spot(UC, _bd["x"], _bd["y"])
_mouth("UNDERDEPTHS_LOWER", UL, UD_DOOR, "CRYSTAL_CHAMBER", UC, UC_DOOR)
UD_STORY_GEMS = ["pd_ud_gem_a", "pd_ud_gem_b", "pd_ud_gem_c", "pd_ud_gem_d"]   # (Garchomp's, E, is the treasure room's)
UL.setdefault("barred", []).append({"tiles": [list(UD_DOOR)], "until": {"condition": UD_STORY_GEMS}, "look": "unseen",
                                    "lines": ["(Crystals seal the passage. The way on opens once the clusters behind you "
                                              "are cleared.)"]})
# the pits (map_change_hole_<x>): one way, out at landing <x> (dest_hole_<x>)
_land = {p["name"][-1]: _spot(UU, p["x"], p["y"]) for p in _ud_pt("UNDERDEPTHS_UPPER", "landing")}
_pch = next(c for c in EXIT_CHARS if c not in UU["exits"])
UU["exits"][_pch] = KEYS["UNDERDEPTHS_UPPER"]
UD_PITS = []
for _p in _ud_pt("UNDERDEPTHS_UPPER", "pit"):
    _at = _spot(UU, _p["x"], _p["y"])
    _to = _land[_p["to"][-1]]
    if _at == _to or UU["art"][_at[1]][_at[0]] not in OPEN:
        continue
    UU["art"][_at[1]][_at[0]] = _pch
    UU["edge_to"]["%d,%d" % _at] = list(_to)
    UD_PITS.append(_at)
for _m in (UU, UL):
    _m.setdefault("labels", {}).update({"v": "DROP DOWN", "<": "CLIMB UP"})
UU["labels"][_pch] = "PIT"
# the five crystal clusters (gem01 A-E): barred where they stand till their Stellar Pokemon falls (D4-C) - their own
# collision and every open tile within UD_GEM_R tiles at their height (the tunnel they fill; their collision alone is
# 14-29 tiles, narrower than the trail here)
UD_GEMS = {}
UD_GEM_R = 4
for _k, _m in (("UNDERDEPTHS_UPPER", UU), ("UNDERDEPTHS_LOWER", UL)):
    _wh = _walk_h(_k)
    for _g in _ud_pt(_k, "gem"):
        _q = {tuple(q) for q in _g["tiles"]}
        _q |= {(x, y) for y in range(_g["y"] - UD_GEM_R, _g["y"] + UD_GEM_R + 1) for x in range(_g["x"] - UD_GEM_R, _g["x"] + UD_GEM_R + 1)
               if 0 <= y < len(_m["art"]) and 0 <= x < len(_m["art"][0]) and (x - _g["x"]) ** 2 + (y - _g["y"]) ** 2 <= UD_GEM_R ** 2
               and abs(float(_wh[y, x]) * 2.0 - _g["h"]) <= 6.0}
        _t = sorted([list(q) for q in _q if _m["art"][q[1]][q[0]] in OPEN])
        UD_GEMS[_g["letter"].lower()] = (_k, _t)
        _m.setdefault("barred", []).append({"tiles": _t, "until": {"condition": ["pd_ud_gem_" + _g["letter"].lower()]},
                                            "look": "unseen", "lines": ["(A wall of crystals blocks the way. Something "
                                                                        "glitters deep inside...)"]})


def _ud_reach(gems_open=True):
    """The Underdepths as one place from the lift: each map's pockets (on foot, over "/" on the ride, across the pool)
    joined by every exit's edge_to. gems_open False: the crystal clusters' tiles shut. -> ({(key, pocket)}, labels)."""
    walk = OPEN + "/o"
    lab = {}
    for k, m in UD.items():
        art = m["art"]
        shut = set()
        if gems_open is not True:   # (False: every cluster standing; a set of letters: those cleared, the rest standing)
            for gl, (gk, tl) in UD_GEMS.items():
                if gk == k and (not gems_open or gl not in gems_open):
                    shut |= {tuple(q) for q in tl}
        H, W = len(art), len(art[0])
        L = [[0] * W for _ in range(H)]
        n = 0
        ok = lambda x, y: (x, y) not in shut and (art[y][x] in walk or art[y][x] in m["exits"])   # noqa: E731
        for y in range(H):
            for x in range(W):
                if ok(x, y) and not L[y][x]:
                    n += 1
                    L[y][x] = n
                    st = [(x, y)]
                    while st:
                        a, c = st.pop()
                        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                            u, v = a + dx, c + dy
                            if 0 <= u < W and 0 <= v < H and not L[v][u] and ok(u, v):
                                L[v][u] = n
                                st.append((u, v))
        lab[k] = L
    inv = {KEYS[k]: k for k in UD_KEYS}
    seen = {("UNDERDEPTHS_UPPER", lab["UNDERDEPTHS_UPPER"][UD_LIFT[1]][UD_LIFT[0]])}
    todo = list(seen)
    while todo:
        k, p = todo.pop()
        m = UD[k]
        for t, to in m["edge_to"].items():
            x, y = map(int, t.split(","))
            if lab[k][y][x] != p:
                continue
            k2 = inv.get(m["exits"].get(m["art"][y][x]))
            if k2 and lab[k2][to[1]][to[0]]:
                q = (k2, lab[k2][to[1]][to[0]])
                if q not in seen:
                    seen.add(q)
                    todo.append(q)
    return seen, lab


def _ud_join(least=40):
    """Jordan's pick (a): every ledge of `least` tiles or more that the trail doesn't reach gets a climb spot of its own -
    its tile nearest any reached tile (either map, by their shared cells) and that reached tile step to each other (as
    _mouth). Smaller scraps no spot reaches are shut. -> spots added."""
    import numpy as _np
    added = 0
    gem = {(k, *q) for k, tl in UD_GEMS.values() for q in tl}   # (12-17: never on a cluster's own tiles)
    while True:
        seen, lab = _ud_reach()
        got, out = [], {}
        for k, m in UD.items():
            for y, r in enumerate(m["art"]):
                for x, c in enumerate(r):
                    p = lab[k][y][x]
                    if not p or c not in OPEN:
                        continue
                    cx, cz = _cell(k, x, y)
                    if (k, p) in seen:
                        if k == "CRYSTAL_CHAMBER" or (k, x, y) in gem:
                            continue
                        got.append((cx, cz, k, x, y))
                    else:
                        out.setdefault((k, p), []).append((cx if (k, x, y) not in gem else 1e6, cz, k, x, y))
        big = {q: v for q, v in out.items() if len(v) >= least and q[0] != "CRYSTAL_CHAMBER"}   # (12-17: only by its own passage)
        if not big:
            for (k, p), v in out.items():   # (the scraps: shut)
                for _cx, _cz, _k, x, y in v:
                    UD[k]["art"][y][x] = "c"
            return added
        G = _np.array([(a, b) for a, b, *_ in got], float)
        best = None
        for q, v in big.items():
            P = _np.array([(a, b) for a, b, *_ in v], float)
            for i in range(0, len(P), 400):
                d = ((P[i:i + 400, None, :] - G[None, :, :]) ** 2).sum(-1)
                j = int(d.argmin())
                a, b = divmod(j, len(G))
                if best is None or d.flat[j] < best[0]:
                    best = (d.flat[j], v[i + a], got[b])
        _d, (_c1, _c2, ku, xu, yu), (_c3, _c4, kr, xr, yr) = best
        for k, (x, y), o, to in ((kr, (xr, yr), ku, (xu, yu)), (ku, (xu, yu), kr, (xr, yr))):   # (as _mouth, but each map's
            m = UD[k]                                                                            #  joins on a char of their own)
            ch = _UD_JOIN.get((k, o))
            if ch is None:
                ch = _UD_JOIN[(k, o)] = next(c for c in EXIT_CHARS if c not in m["exits"])
                m["exits"][ch] = KEYS[o]
                m.setdefault("labels", {})[ch] = "CLIMB"
            assert m["art"][y][x] in OPEN, (k, x, y)
            m["art"][y][x] = ch
            m["edge_to"]["%d,%d" % (x, y)] = list(to)
        added += 1


_UD_JOIN = {}
UD_JOINED = _ud_join()
UU["labels"][next(c for c, t in UU["exits"].items() if t == "PALDEA_ZERO_LAB")] = "ZERO LAB"
UL["labels"][next(c for c, t in UL["exits"].items() if t == KEYS["CRYSTAL_CHAMBER"])] = "CRYSTAL CHAMBER"
UC.setdefault("labels", {})[next(c for c, t in UC["exits"].items() if t == KEYS["UNDERDEPTHS_LOWER"])] = "UNDERDEPTHS"
for _k, _m in UD.items():
    assert set(_m["labels"]) >= set(_m["exits"]), (_k, _m["exits"], _m["labels"])
    _m["parts"] = True
_seen, _lab = _ud_reach()
for _k, _m in UD.items():
    for _y, _r in enumerate(_m["art"]):
        for _x, _c in enumerate(_r):
            if _c in OPEN and _lab[_k][_y][_x]:
                assert (_k, _lab[_k][_y][_x]) in _seen, "%s: %d,%d out of reach" % (_k, _x, _y)
assert not any(KEYS["CRYSTAL_CHAMBER"] in _m["exits"].values() for _k, _m in UD.items() if _k == "UNDERDEPTHS_UPPER"), "a climb into the crystal chamber"
_seen0, _lab0 = _ud_reach(gems_open=False)   # (with the clusters standing, the chamber is out of reach: they bar the way)
UD_GATED = {_k: sum(1 for _y, _r in enumerate(_m["art"]) for _x, _c in enumerate(_r)   # (open tiles reached with the clusters
                   if _c in OPEN and _lab0[_k][_y][_x] and (_k, _lab0[_k][_y][_x]) in _seen0)   #  standing, per map)
            for _k, _m in UD.items()}
for _b in _UCON["balls"]:
    _gift = {"balls": _b["num"]} if _b["item"] == "POKE_BALLS" else {_b["item"]: _b["num"]}
    _nm = _b["name"] if _b["num"] == 1 else "%s x%d" % (_b["name"], _b["num"])
    _bm = UD[_b["map"]]
    _ball(_bm, *_spot(_bm, _b["x"], _b["y"]), _b["flag"], _gift, _nm.replace("é", "e"))
# ---- D4 part C (paldea-2 12-10; IGN's "The Hidden Treasure of Area Zero", Bulbapedia's Area Zero Underdepths): the
# expedition. After Kieran, Briar calls you to Classroom 1-4 (Kieran, Carmine, Geeta and Rika: Geeta gives you the Indigo
# Disk); Briar, Carmine and Kieran wait in the Entrance Hall and fly you all to the Great Crater, by the Zero Lab's door. The
# lab's console won't open till the disk goes in; in the hall the second lift goes on down (pd_ud_open). Under Area Zero,
# the Professor's notes on Terapagos and the Stellar type; then each crystal cluster's Stellar Pokemon (Bulbapedia's: levels
# and moves; none can be caught) - Glimmora, Noivern, Sandy Shocks (Violet: Iron Thorns), the optional Garchomp (the
# treasure room) and Garganacl by the crystal tree - each beaten clears its cluster (pd_ud_gem_a-e). The chamber and
# Terapagos are D4-D. Our own flags (pd_ud_*): the menu-era "briar_expedition" stays unset (it would wake the old menu
# Terapagos in the lab's deep room - skip list).
UD_STELLAR = {   # letter: [(name, id, level, moves, version condition)]
    "a": [("Glimmora", 970, 78, ["ROCK-SLIDE", "POWER-GEM", "ACID-ARMOR", "SLUDGE-WAVE"], None)],
    "b": [("Noivern", 715, 78, ["ROOST", "TAILWIND", "HURRICANE", "BOOMBURST"], None)],
    "c": [("Sandy Shocks", 989, 79, ["DISCHARGE", "EARTH-POWER", "MIRROR-COAT", "GRAVITY"], _SC),
          ("Iron Thorns", 995, 79, ["WILD-CHARGE", "PIN-MISSILE", "EARTHQUAKE", "STEALTH-ROCK"], _VI)],
    "e": [("Garchomp", 445, 80, ["DRAGON-CLAW", "DIG", "SANDSTORM", "TAKE-DOWN"], None)],
    "d": [("Garganacl", 934, 80, ["HAMMER-ARM", "HEAVY-SLAM", "EARTHQUAKE", "STONE-EDGE"], None)]}
UD_ORDER = "abced"   # (the way the clusters open, as Scarlet's walk: E, Garchomp's, is off the spiral before the pool)
UD_BRIAR_SAYS = {
    "a": "Briar: That crystal cluster... it's pure Terastal energy. And that Glimmora is glowing with it - look out!",
    "b": "Briar: Another cluster - and a Noivern up on the crystals. It's Terastallized too!",
    "c": "Briar: Up the crystal ramp! It's another Stellar one - be careful!",
    "e": "Briar: A hidden passage... and a Garchomp shining like a star. What's it guarding?",
    "d": "Briar: The crystal tree! Something's moving on the island - a Garganacl!"}


def _ud_stellar_spot(letter, cleared):
    """The open tile nearest a cluster's middle that the expedition reaches with the clusters in `cleared` gone."""
    k, _t = UD_GEMS[letter]
    g = next(p for p in _ud_pt(k, "gem") if p["letter"].lower() == letter)
    seen, lab = _ud_reach(set(cleared))
    m = UD[k]
    bar = {tuple(q) for _l, (kk, tl) in UD_GEMS.items() if kk == k for q in tl}
    best = min(((x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r)
                if c in OPEN and (x, y) not in bar and lab[k][y][x] and (k, lab[k][y][x]) in seen),
               key=lambda q: (q[0] - g["x"]) ** 2 + (q[1] - g["y"]) ** 2)
    return k, best, ((best[0] - g["x"]) ** 2 + (best[1] - g["y"]) ** 2) ** 0.5


UD_STELLAR_AT = {}
for _i, _l in enumerate(UD_ORDER):
    _k, _at, _d = _ud_stellar_spot(_l, UD_ORDER[:_i])
    assert _d <= 12, ("cluster %s: its Stellar Pokemon %.0f tiles off" % (_l, _d))
    UD_STELLAR_AT[_l] = (_k, _at, round(_d, 1))
    _here_now = []   # (both versions' Pokemon on one spot: Sandy Shocks / Iron Thorns)
    for _nm, _id, _lv, _mv, _c in UD_STELLAR[_l]:
        _won = ["The Stellar %s fell - and the crystal cluster faded away!" % _nm]
        _won += ({"a": ["Briar: Beating the Stellar Pokemon clears the crystals! So that's how we go on."],
                  "e": ["Carmine: The crystals by the spiral are gone too... there's a ledge up there!"],
                  "d": ["Kieran: The way's open. It's down there... I know it is."]}.get(_l) or [])
        _here_now.append({"text": _nm, "action": "EVENT", "_look": "mon:%d" % _id, "no_tag": True,
                            "condition": ["pd_ud_open", "not:pd_ud_gem_" + _l] + ([_c] if _c else []),
                            "event": {"lines": [UD_BRIAR_SAYS[_l], "(The %s is surrounded by a dazzling glow!)" % _nm],
                                      "flag": "pd_ud_gem_" + _l, "heal": True, "battle": {
                                "name": "Stellar " + _nm, "class": "POKEMON", "sprite": "mon:%d" % _id, "team": [_id],
                                "levels": [_lv], "tera": ["STELLAR"], "movesets": {str(_id): _mv}, "rewards": {"balls": 0},
                                "is_boss_battle": True, "no_catch": True,
                                "dialogue": {"player_won": _won,
                                             "player_lost": ["Briar: Are you all right? Rest up - the crystals aren't going anywhere."]}}}})
    _add(UD[_k], *_at, _here_now if len(_here_now) > 1 else _here_now[0])
# Classroom 1-4: Briar's briefing, Geeta and Rika, the Indigo Disk
_C14 = TP["rooms"]["class_1"]
_C14_IN = _bb_entry("BB_CLASS_1")
_C14.setdefault("scenes", []).append({
    "trigger": "enter", "condition": ["bb_league_champion", "not:pd_ud_brief"], "flag": "pd_ud_brief",
    "cast": [_here(_C14, BRIAR, (9, 4), ["Briar: You came! Thank you. Kieran, Carmine - you too. Sit, sit!",
                                         "Briar: My ancestor Heath wrote of a treasure deep in Area Zero... and I believe it's real. "
                                         "Terapagos - the Pokemon behind Terastal itself."]),
             _here(_C14, KIERAN_CH, (3, 8), ["Kieran: If it's real, I'm going. With a Pokemon like that... nobody could beat me."]),
             _here(_C14, CARMINE, (4, 5), ["Carmine: Kieran! ...Fine. If he's going, I'm going."]),
             _here(_C14, GEETA, (14, 5), ["Geeta: Area Zero is closed to all but a few. But this one is the Champion of Paldea - "
                                          "and of Blueberry, it seems.",
                                          "Geeta: The Zero Lab's system answers to this. Take it: the Indigo Disk.",
                                          "(You received the Indigo Disk!)"]),
             _here(_C14, RIKA, (15, 8), ["Rika: The Director signed off on it too. Meet Briar at the Entrance Hall when you're ready. "
                                         "Mind the deep end, yeah?"])]})
_add(_C14, 9, 4, _say("Briar", "Briar: The others are waiting in the Entrance Hall. The treasure of Area Zero - at last!",
                      _look=BRIAR, condition=["pd_ud_brief", "not:pd_ud_trip"]))
# the Entrance Hall: the three of them, then the flight to the Great Crater - by the Zero Lab's door
UD_LAND = _spot(ZD, LAB_DOOR[0], LAB_DOOR[1] + 3)
_EX = (BB_HALL_LOBBY[0] - 3, BB_HALL_LOBBY[1] + 6)
_add(BB_HALL, *_EX, {"text": "Briar", "action": "EVENT", "_look": BRIAR, "condition": ["pd_ud_brief", "not:pd_ud_trip"],
                     "event": {"lines": ["Briar: Everyone here? Kieran, Carmine... and our Champion. Then let's go!",
                                         "Carmine: Area Zero, here we come.",
                                         "(A long flight later, the four of you climb down into the Great Crater...)"],
                               "flag": "pd_ud_trip", "travel": "PALDEA_AREA_ZERO_DEPTHS", "land": [None, UD_LAND[0], UD_LAND[1]]}})
_add(BB_HALL, _EX[0] - 1, _EX[1], _say("Carmine", "Carmine: Briar's buzzing. Talk to her when you're ready to go.", _look=CARMINE,
                                       condition=["pd_ud_brief", "not:pd_ud_trip"]))
_add(BB_HALL, _EX[0] + 1, _EX[1], _say("Kieran", "Kieran: ...", _look=KIERAN_CH, condition=["pd_ud_brief", "not:pd_ud_trip"]))
# the Zero Lab's door: shut while the expedition's on, till the Indigo Disk goes in the console
ZD.setdefault("barred", []).append({"tiles": [list(LAB_DOOR)], "until": {"condition": [{"any": ["not:pd_ud_trip", "pd_ud_lab"]}]},
                                    "look": "unseen", "lines": ["(The door won't open. The console beside it blinks.)"]})
UD_CONSOLE = _spot(ZD, LAB_DOOR[0] + 2, LAB_DOOR[1] + 1)
_add(ZD, *UD_CONSOLE, {"text": "Control console", "action": "EVENT", "_look": "unseen", "no_tag": True,
                       "condition": ["pd_ud_trip", "not:pd_ud_lab"], "event": {
    "lines": ["(ACCESS DENIED.)", "Briar: Try the disk Geeta gave you!",
              "(You slot the Indigo Disk into the console. ...ACCESS GRANTED. The door slides open.)"], "flag": "pd_ud_lab"}})
for _dx, (_who, _lk, _ln) in zip((-2, -1, 1), (("Briar", BRIAR, "Briar: The Zero Lab! The Professor's lab - I can't believe I'm here."),
                                              ("Carmine", CARMINE, "Carmine: Creepy down here. Let's get the door open."),
                                              ("Kieran", KIERAN_CH, "Kieran: Hurry up."))):
    _add(ZD, UD_LAND[0] + _dx, UD_LAND[1] + 1, _say(_who, _ln, _look=_lk, condition=["pd_ud_trip", "not:pd_ud_open"]))
# (G12 12-14: the climb down played - the three of them come down the slope behind you to the Zero Lab's door)
ZD.setdefault("scenes", []).append({
    "trigger": "enter", "condition": ["pd_ud_trip", "not:pd_ud_landed"], "flag": "pd_ud_landed",
    "cast": [_cast(ZD, BRIAR, (UD_LAND[0] - 2, UD_LAND[1] + 6),
                   ["Briar: The Great Crater... and the Zero Lab! The Professor's own lab. I can't believe I'm here!"], stay=True),
             _cast(ZD, CARMINE, (UD_LAND[0] - 1, UD_LAND[1] + 7), ["Carmine: Creepy down here. That's the door, right? Let's get it open."], stay=True),
             _cast(ZD, KIERAN_CH, (UD_LAND[0] + 1, UD_LAND[1] + 7), ["Kieran: ...Hurry up."])]})
# the lab's hall: the lift goes further down
LAB.setdefault("scenes", []).append({
    "trigger": "enter", "condition": ["pd_ud_lab", "not:pd_ud_open"], "flag": "pd_ud_open",
    "cast": [_cast(LAB, BRIAR, (_ld[0] + 4, _ld[1] + 2), ["Briar: The disk's woken something up... the lift's display shows a floor "
                                                          "below the time machine!"]),
             _cast(LAB, CARMINE, (_ld[0] + 5, _ld[1] + 3), ["Carmine: Further down? How deep does this go?"]),
             _cast(LAB, KIERAN_CH, (_ld[0] + 6, _ld[1] + 2), ["Kieran: Down. That's where it is. Come on - the new lift!"])]})
# under Area Zero: the Professor's notes; the three by the lift
_UDL = UD_LIFT
UU.setdefault("scenes", []).append({
    "trigger": "enter", "condition": ["pd_ud_open", "not:pd_ud_notes"], "flag": "pd_ud_notes",
    "call": ["(Notes lie by the lift - the Professor's. \"Terapagos... a Pokemon that may be the source of the Terastal phenomenon.\")",
             "(\"Its Tera Type: Stellar. Every type at once - and none of them.\")",
             "Briar: Stellar... Look, the way on is full of crystals. Let's see how deep this goes!"], "cast": []})
for _dx, (_who, _lk, _ln) in zip((2, 3, 4), (("Briar", BRIAR, "Briar: Each crystal cluster has a Stellar Pokemon by it. Beat it and the crystals fade!"),
                                            ("Carmine", CARMINE, "Carmine: Watch out for the Glimmora floating around down here."),
                                            ("Kieran", KIERAN_CH, "Kieran: Keep going. It's down there somewhere."))):
    _add(UU, *_spot(UU, _UDL[0] + _dx, _UDL[1] + 1), _say(_who, _ln, _look=_lk, condition=["pd_ud_open", "not:pd_ud_gem_d"]))

# ---- D4 part D (paldea-2 12-10; IGN's "The Hidden Treasure of Area Zero", Bulbapedia's Area Zero Underdepths): the
# crystal chamber. Kieran pulls the crystal free - Terapagos - and catches it with his Master Ball; he battles you with it
# (Lv 85, twice its HP; Bulbapedia's three moves). Briar has him Terastallize it: it goes berserk in its Stellar Form, and you
# and Carmine (Sinistcha, Lv 75) battle it together (four times its HP), straight after - no heal. Beaten, it's yours
# (Gotcha!). Back at Blueberry, a rest in your dorm, then Briar in Classroom 1-4: her book, the Stellar Pokemon now in the
# Terarium, and a man asking for you at the front gate (the epilogue, D5). The menu-era Terapagos (the lab's deep room) and
# Blueberry's "Briar's Expedition" menu button are gone.
UC_TP = _spot(UC, 21, 10)   # (the crystal: the chamber's north end, across from its way in)
UC_KIERAN = _spot(UC, 21, 13)
TP_MOVES = ["ZEN-HEADBUTT", "EARTH-POWER", "WATER-PULSE"]
UD_KIERAN_TP = {"name": "Kieran", "class": "PKMN_TRAINER", "sprite": "sd_kieran-champion.png", "team": [1024], "levels": [85],
                "movesets": {"1024": list(TP_MOVES)}, "hp_mult": 2, "boss": {"title": "Terapagos, the Indigo Disk"},   # (F8 12-12)
                "is_boss_battle": True, "rewards": {"balls": 0},
                "dialogue": {"player_won": ["Kieran: No... Not even with Terapagos?!",
                                            "Briar: Wait - Kieran! Something's missing. It's a Tera Pokemon... it needs Tera energy!",
                                            "Briar: Terastallize it! Let's see what it can really do!"],
                             "player_lost": ["Kieran: See? With Terapagos, I'm the strongest!",
                                             "Carmine: Kieran... (Rest up and try again.)"]}}
UD_STELLAR_TP = {"name": "Terapagos", "class": "POKEMON", "sprite": "mon:1024", "team": [1024], "levels": [85],
                 "tera": ["STELLAR"], "movesets": {"1024": ["TERA-STARSTORM"] + TP_MOVES}, "hp_mult": 4, "no_catch": True,
                 "is_boss_battle": True, "rewards": {"balls": 0},   # (its shields and phases: src/world/paldea_bosses.py, F8 12-12;
                 "boss": {"title": "Terapagos, the Hidden Treasure of Area Zero", "rules": "terapagos",   # lost: back to before
                          "lost_clears": ["pd_ud_kieran", "pd_ud_berserk"]},                              # Kieran's battle)
                 "battle_options": {"double": True, "partner": {
                     "name": "Carmine", "class": "PKMN_TRAINER", "sprite": "carmine.png", "team": [1013], "levels": [75],
                     "movesets": {"1013": ["MATCHA-GOTCHA", "LIFE-DEW", "SHADOW-BALL", "RAGE-POWDER"]}}},
                 "dialogue": {"player_won": ["Terapagos's glow fades... It's worn out!",
                                             "Carmine: Now! Throw a Poke Ball!"],
                              "player_lost": ["Carmine: It's too strong! Pull back - we'll try again!"]}}
UC.setdefault("scenes", []).extend([
    {"trigger": "enter", "condition": ["pd_ud_gem_d", "not:pd_ud_found"], "flag": "pd_ud_found",
     "cast": [_here(UC, BRIAR, (17, 22), ["Briar: This is it... the deepest part of the Underdepths. Look - in the middle!"]),
              _here(UC, CARMINE, (25, 22), ["Carmine: A crystal... shaped like a little shell?"]),
              _here(UC, KIERAN_CH, UC_KIERAN, ["Kieran: It's mine. I found it first!",
                                            "(Kieran pulls the crystal free - and it shines. A small Pokemon blinks awake: Terapagos!)",
                                            "(Kieran threw the Master Ball! ...Gotcha! Terapagos was caught!)",
                                            "Carmine: Kieran! You can't just -",
                                            "Kieran: With this, I'll beat you. Battle me - right here, right now."])]},
    {"trigger": "enter", "condition": ["pd_ud_kieran", "not:pd_ud_stellar", "not:pd_ud_berserk"], "flag": "pd_ud_berserk",
     "cast": [_here(UC, KIERAN_CH, UC_KIERAN, ["Kieran: Fine. Terapagos - Terastallize!",
                                            "(Terapagos glows brighter and brighter... it grows huge, a dome of every colour - its Stellar Form!)",
                                            "Kieran: Terapagos, return! ...It won't go back in the ball!",
                                            "Briar: It's out of control! It's - it's beautiful..."]),
              _here(UC, CARMINE, (UC_KIERAN[0] + 2, UC_KIERAN[1] + 1),
                    ["Carmine: Snap out of it, Briar! We've gotta stop it - together, Champ!",
                     "Carmine: Sinistcha, you're up!"],
                    event={"lines": ["(Terapagos rages in its Stellar Form!)"], "flag": "pd_ud_stellar", "battle": UD_STELLAR_TP})]},
    # (F8 12-12: straight on, no time to heal or change your team, as in Scarlet. The scene's own flag lands only at its end,
    #  so the condition looks at the battle's too: won, it doesn't replay; lost, Kieran's battle is back)
    {"trigger": "enter", "condition": ["pd_ud_stellar", "not:pd_ud_terapagos"], "flag": "pd_ud_terapagos",
     "cast": [_here(UC, CARMINE, (UC_KIERAN[0] + 2, UC_KIERAN[1] + 1), [
         "(You threw a Poke Ball! ...1... 2... 3... Gotcha! Terapagos was caught!)",
         "Kieran: ...It's yours. It chose you. Just like everything else.",
         "Carmine: Kieran. You were awful. ...But you came back. Let's go home - all of us.",
         "Briar: The treasure of Area Zero... thank you. All three of you.",
         "(The expedition climbs back up to the Zero Lab, and the long way home to Blueberry Academy. You sleep for a whole day.)"],
                     event={"gift_pokemon": 1024, "gift_level": 85, "gift_no_shiny": True, "flag": "pd_ud_terapagos",
                            "travel": "TERARIUM_CENTRAL_PLAZA", "land": ["dorm_1", *_bb_entry("BB_DORM_1")]})]}])
_add(UC, *UC_KIERAN, [
    {"text": "Kieran", "action": "EVENT", "_look": KIERAN_CH, "condition": ["pd_ud_found", "not:pd_ud_kieran"],
     "event": {"lines": ["Kieran: Ready? Terapagos - let's go!"], "flag": "pd_ud_kieran", "battle": UD_KIERAN_TP}},
    _say("Kieran", "Kieran: ...", _look=KIERAN_CH, condition=["pd_ud_kieran", "not:pd_ud_terapagos"])])
_add(UC, *UC_TP, {"text": "Terapagos", "action": "EVENT", "_look": "mon:1024", "no_tag": True,
                  "condition": ["pd_ud_berserk", "not:pd_ud_stellar"],
                  "event": {"lines": ["(Terapagos rages in its Stellar Form!)", "Carmine: Come on, Champ - together!"],
                            "flag": "pd_ud_stellar", "battle": UD_STELLAR_TP}})
# your dorm, then Briar in Classroom 1-4: her book, the Stellar Pokemon in the Terarium, someone at the front gate
_D1.setdefault("scenes", []).append({
    "trigger": "enter", "condition": ["pd_ud_terapagos", "not:pd_ud_rested"], "flag": "pd_ud_rested",
    "call": ["(You wake up in your dorm room, rested at last.)",
             "(A message from Briar: \"Come see me in Classroom 1-4 when you're up!\")"], "cast": []})
_C14.setdefault("scenes", []).append({
    "trigger": "enter", "condition": ["pd_ud_terapagos", "not:pd_ud_done"], "flag": "pd_ud_done",
    "cast": [_here(_C14, BRIAR, (9, 4), ["Briar: You're up! I've been writing all night - here, the first copy of my book. "
                                         "The Hidden Treasure of Area Zero, by Briar!",
                                         "Briar: And news from the Terarium: Pokemon glowing with Stellar energy have turned up in the biomes!",
                                         "Briar: Oh, and someone was asking for you at the front gate. A man in a coat... I didn't catch his name."]),
             _here(_C14, CARMINE, (4, 5), ["Carmine: Kieran's sleeping it off. He said to say... thanks. Sort of."],
                   event={"gift_item": {"BRIARS_BOOK": 1}})]})   # (F12 12-14: Briar's book in your Bag - for the Professor, below)
# ---- The rift (12-17, Jordan's pick of kanto_handoff/questions/PALDEA_RIFT.md: 1, "The Other Professor"). After The Indigo
# Disk a white mist lies on the Crystal Pool. First the games' own scene (Bulbapedia's Crystal Pool page; the book's trade had
# stood in the Underdepths): your version's Professor, from a time when the machine isn't built yet, trades their book for
# Briar's. Then ours: the OTHER version's Professor walks out of it. In their timeline they built the machine, and it won't
# shut down: it pulls the two times together. Arven comes to meet them, and the mist stays, a way into their Area Zero - the
# same crater under another light (night_tint.json), with the other version's Paradox Pokemon living there (area data).
#   batch 1: the pool, the way through, the three levels   batch 2: the stations, three battles   batch 3: the lab, the ending
RIFT = _spot(IP, 190, 138)   # (the pool's north-west bank, open ground all round)
_RIFT_OK = ["pd_ud_done", "not:pd_mochi_night"]
_NO_BOOK = {"any": ["pd_ud_book_swap", "not:has_item:BRIARS_BOOK"]}   # (traded - in the Underdepths before 12-17 too - or never had it)
RIFT_YOU = _spot(IP, 199, 139)   # (where you stand for both scenes; the view west past you, the rift behind whoever is speaking)
_RIFT_LOOK = [200.2, 139.6, None, 75.0]


def _before(x, y, look, face="l"):
    """The scene's first step: you to your mark, the view set."""
    return {"you": [[x, y]], "face": face, "look": look}


RIFT_SIDES = (   # (condition, your Professor, their look, your book; the other Professor, their look, their dragon, your dragon)
    (_SC, "Sada", SADA, "SCARLET_BOOK", "Turo", TURO, "Miraidon", "Koraidon", "future", "Iron Treads, Iron Bundle, Iron Valiant"),
    (_VI, "Turo", TURO, "VIOLET_BOOK", "Sada", SADA, "Koraidon", "Miraidon", "past", "Great Tusk, Scream Tail, Roaring Moon"))
ZO_KEYS = {"AREA_ZERO_UPPER": "PALDEA_OTHER_AREA_ZERO_UPPER", "AREA_ZERO_LOWER": "PALDEA_OTHER_AREA_ZERO_LOWER",
           "AREA_ZERO_DEPTHS": "PALDEA_OTHER_AREA_ZERO_DEPTHS"}


def _other_level(k):
    """A level of the other Area Zero: ours as built (its ground, drops, climbs, stations), with nobody on it yet."""
    import copy
    m = copy.deepcopy(B10[k])
    for r in [m] + list((m.get("rooms") or {}).values()):
        r["art"] = [["." if c == "N" else c for c in row] for row in r["art"]]
        r["people"] = []
        for q in ("scenes", "barred", "wet"):
            r.pop(q, None)
    m["exits"] = {ch: ZO_KEYS[next(g for g, v in B10_KEYS.items() if v == to)] for ch, to in m["exits"].items() if to in B10_KEYS.values()}
    for y, row in enumerate(m["art"]):   # (no lift up to a Zero Gate, no way into the lab yet)
        for x, c in enumerate(row):
            if c in "^l" and c not in m["exits"]:
                row[x] = "."
    return m


OU, OL, OD = (_other_level(k) for k in ("AREA_ZERO_UPPER", "AREA_ZERO_LOWER", "AREA_ZERO_DEPTHS"))
ZO = {"AREA_ZERO_UPPER": OU, "AREA_ZERO_LOWER": OL, "AREA_ZERO_DEPTHS": OD}
MAPS.update({ZO_KEYS[_k]: _v for _k, _v in ZO.items()})
# (batch 2: a station opens once you have its code - the lock before it - and, from the second on, whatever prowls round it is beaten)
RIFT_DOORS = {1: ["pd_rift_codes"], 2: ["pd_rift_lock1", "pd_rift_guard2"], 3: ["pd_rift_lock2", "pd_rift_guard3"],
              4: ["pd_rift_lock3", "pd_rift_guard4"]}
for _n, _m in ((1, OU), (2, OL), (3, OL), (4, OD)):
    _m.setdefault("barred", []).append({"tiles": [list(ZS[_n][1])], "until": {"condition": RIFT_DOORS[_n]}, "look": "unseen",
                                        "lines": ["(Research Station No. %d. The door's shut, and its panel wants a code.)" % _n if _n == 1 else
                                                  "(Research Station No. %d. The door's shut - and something has left tracks all round it.)" % _n]})
OD.setdefault("barred", []).append({"tiles": [list(LAB_DOOR)], "until": {"condition": ["pd_rift_lock4"]}, "look": "unseen",
                                    "lines": ["(The Zero Lab's door is sealed. Behind it, something hums.)"]})
RIFT_IN = _spot(OU, 187, 82)   # (where the mist lets you out: the top shelf, the rim and the clouds in view)
_rift_out = _spot(OU, RIFT_IN[0] - 3, RIFT_IN[1] - 3)


def _either(m, at, opt):
    """A person of one side on the tile the other side's already has (two versions, one spot)."""
    ns = sorted((y, x) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == "N")
    i = next((i for i, t in enumerate(ns) if t == (at[1], at[0])), None)
    if i is None:
        _add(m, *at, [opt])
    else:
        m["people"][i].append(opt)


def _mist(lines, **kw):
    return dict({"text": "The mist", "action": "EVENT", "_look": "none", "no_tag": True, "event": dict({"lines": lines, "rift": True}, **kw)})


_add(IP, *RIFT, [
    dict(_mist(["(White mist, and lights moving in it. It's cool on your hand.)"]), condition=_RIFT_OK + ["not:pd_rift_met"]),
    dict(_mist(["(You step into the mist...)"], travel=ZO_KEYS["AREA_ZERO_UPPER"], land_floor=[0, *RIFT_IN]), condition=_RIFT_OK + ["pd_rift_met"])])
_add(OU, *_rift_out, _mist(["(You step back into the mist...)"], travel="INFERNAL_PASS", land_floor=[0, RIFT[0] + 3, RIFT[1] + 1]))
for _c, _own, _olk, _bk, _oth, _look, _their, _mine, _when, _names in RIFT_SIDES:
    _p, _o = "Professor " + _own, "Professor " + _oth
    _gone = "He" if _oth == "Turo" else "She"
    IP.setdefault("scenes", []).extend([
        {"trigger": {"zone": _zone(IP, *RIFT, 9)}, "condition": _RIFT_OK + ["has_item:BRIARS_BOOK", "not:pd_ud_book_swap", _c],
         "flag": "pd_ud_book_swap", "call": ["(A white mist is lying over the Crystal Pool. Somebody is walking in it.)"],
         "cast": [_before(*RIFT_YOU, _RIFT_LOOK), _cast(IP, _olk, RIFT, [
             "???: Oh! I beg your pardon. I was sure I was alone out here.",
             "%s: I'm %s. I study the crystals in Area Zero... or I will, once someone pays for it." % (_p, _p.split()[-1]),
             "%s: One day I'd like to build a time machine there. Don't laugh! It's only drawings so far." % _p,
             "%s: That book you're carrying - who's Briar? I know every book on Area Zero, and I've never seen that one." % _p,
             "%s: Trade with me! Mine for yours. I've read mine until the cover came loose." % _p,
             "(You handed over BRIAR'S BOOK.)"], to=[RIFT_YOU[0] - 2, RIFT_YOU[1]], face="r", emote=True, leave=list(RIFT),
             event={"take_item": {"BRIARS_BOOK": 1}, "gift_item": {_bk: 1}, "flag": "pd_ud_book_swap",
                    "lines": ["%s: Not built yet, where I'm from. Already built, where you are... How many of us are there, I wonder?" % _p]})]},
        {"trigger": {"zone": _zone(IP, *RIFT, 9)}, "condition": _RIFT_OK + [_NO_BOOK, "not:pd_rift_met", _c], "flag": "pd_rift_met",
         "call": ["(The mist isn't lifting. It's getting thicker - and there's somebody else in it.)"],
         "cast": [
             _before(*RIFT_YOU, _RIFT_LOOK),
             _cast(IP, _look, RIFT, [
                 "???: Hello? Is someone there? I was at my desk a minute ago, and now there's a lake.",
                 "%s: I'm %s. This is... Kitakami? That's the far side of the world from my lab!" % (_o, _oth),
                 "%s: And that's a %s you travel with. Not a %s. Then this isn't my time at all." % (_o, _mine, _their),
                 "(You tell the Professor about the Zero Lab, about %s's machine, and about Arven.)" % _own,
                 "%s: ...So here it was %s who stayed and built it. In my time %s left, and I'm the one who never came up from the lab."
                 % (_o, _own, "she" if _own == "Sada" else "he"),
                 "%s: My Arven is at home. He'll have dinner on. Yours... would he want to see me? Ask him. Please." % _o,
                 "(You rang Arven. It was quiet for a long while. Then: \"Don't move. I'm coming.\")"], to=[RIFT_YOU[0] - 2, RIFT_YOU[1]], face="r", emote=True, stay=True),
             _cast(IP, ARVEN, (RIFT[0] + 18, RIFT[1] + 1), [
                 "Arven: ...You look just like the photo at home. The one from before I can remember."],
                   to=[RIFT_YOU[0] - 1, RIFT_YOU[1] + 2], face="l", stay=True, fade=30),
             {"as": 1, "lines": [
                 "%s: You're taller than mine. ...I'm not the one who left you, Arven. I can't say sorry for %s." % (_o, "him" if _oth == "Turo" else "her"),
                 "%s: But mine cooks for two every night, and half the time I don't come up to eat it. That one I can be sorry for." % _o], "stay": True},
             {"as": 2, "lines": ["Arven: ...Then go home and eat it. What's stopping you?"], "stay": True},
             {"as": 1, "lines": [
                 "%s: The machine. It won't shut down, and every day it drags your time and mine closer together. That's what this mist is." % _o,
                 "%s: There's a lock in each of my four stations, and a guard on the machine that I built too well. I can't get past it alone." % _o],
              "stay": True},
             {"as": 2, "lines": ["Arven: Four locks and a machine that won't quit. We've done that before, haven't we, buddy?",
                                 "Arven: Come on. I'm not losing both of them to that thing."], "leave": list(RIFT)},
             {"as": 1, "lines": ["%s: The mist will hold. Walk into it when you're ready - it comes out at the top of my Area Zero." % _o],
              "leave": list(RIFT)}]}])
    OU.setdefault("scenes", []).append({
        "trigger": "enter", "condition": ["pd_rift_met", "not:pd_rift_in", _c], "flag": "pd_rift_in",
        "cast": [
            _before(*RIFT_IN, [RIFT_IN[0] + 1.6, RIFT_IN[1] - 0.6, None, 190.0], "d"),
            _cast(OU, _look, _rift_out, [
                "%s: Here we are. My Area Zero. The same crater as yours, but the light has been like this since the machine ran wild." % _o,
                "%s: What lives here came through it from the %s - %s... I named every one of them." % (_o, _when, _names),
                "%s: They aren't wicked, only lost. If one of them wants to go with you, let it. It will be safer." % _o],
                to=[RIFT_IN[0] + 1, RIFT_IN[1] + 3], stay=True),
            _cast(OU, ARVEN, _rift_out, [
                "Arven: No Zero Gate up there, and no lift. The mist's the only way home, then. Good thing it stays put."],
                to=[RIFT_IN[0] + 3, RIFT_IN[1] + 1], stay=True),
            {"as": 1, "lines": ["%s: My stations need codes, and I changed them all when the trouble began. The first one I do remember." % _o,
                                "%s: Station No. 1, down the slope. Arven and I will go ahead - and go carefully. It's rougher the deeper you get." % _o],
             "event": {"lines": ["(You got the code for Station No. 1.)"], "flag": "pd_rift_codes"}}]})
    _either(OU, (RIFT_IN[0] + 1, RIFT_IN[1] + 4), {   # (a save that came through before the codes were ready)
        "text": _o, "action": "EVENT", "_look": _look, "condition": ["pd_rift_in", "not:pd_rift_codes", _c], "event": {
            "lines": ["%s: I have it! The code for Station No. 1, down the slope. Arven and I will go ahead." % _o,
                      "(You got the code for Station No. 1.)"], "flag": "pd_rift_codes"}})
_add(OU, RIFT_IN[0] + 4, RIFT_IN[1] + 1, _say("Arven", "Arven: It's all the same as ours. Same grass, same rocks... and then that light. Gives me the creeps.",
                                              _look=ARVEN, condition=["pd_rift_in", "not:pd_rift_codes"]))
# The four stations (batch 2). In each: the Professor's own notes on the desk, a bed, the warp panel (the mist and the stations
# you've opened) and the lock, where the Professor and Arven come up beside you. At the doors of the second, third and fourth
# stands one of that time's later Paradox Pokemon: met once, back after a rest till caught (_zero_legend), and the door opens
# once it's beaten. Levels climb on from the crater's 74-78.
RIFT_ROOMS = {1: OU["rooms"]["station1"], 2: OL["rooms"]["station2"], 3: OL["rooms"]["station3"], 4: OD["rooms"]["station4"]}
#   (you at the terminal, the Professor, Arven; then where the two of them wait)
RIFT_MARKS = {1: ((14, 7), (16, 7), (12, 7), (11, 10), (17, 10)), 4: ((15, 7), (17, 7), (13, 7), (11, 10), (16, 10))}
RIFT_MARKS[2] = RIFT_MARKS[3] = tuple((x + 9, y) for x, y in RIFT_MARKS[1])
RIFT_GUARD_AT = {2: _spot(OL, *_pk[0]), 3: _spot(OL, *_ST3), 4: _spot(OD, ZS[4][1][0], ZS[4][1][1] + 6)}
RIFT_GUARDS = ((2, 82, "Iron Leaves", 1010, "Walking Wake", 1009), (3, 83, "Iron Boulder", 1022, "Gouging Fire", 1020),
               (4, 84, "Iron Crown", 1023, "Raging Bolt", 1021))
for _n, _lv, _fut, _fid, _pst, _pid in RIFT_GUARDS:
    for _c, _nm, _id in ((_SC, _fut, _fid), (_VI, _pst, _pid)):
        _either({2: OL, 3: OL, 4: OD}[_n], RIFT_GUARD_AT[_n], _zero_legend(
            _nm, _id, "pd_rift_guard%d" % _n, _lv, ["pd_rift_lock%d" % (_n - 1), _c],
            "(%s stands at the station's door. It has seen you, and it isn't moving aside!)" % _nm))
for _n, _r in RIFT_ROOMS.items():
    _go = [{"text": "The mist", "to": ZO_KEYS["AREA_ZERO_UPPER"], "land_floor": [0, *RIFT_IN]}] + \
          [{"text": "Research Station No. %d" % _k, "to": ZO_KEYS[{1: "AREA_ZERO_UPPER", 4: "AREA_ZERO_DEPTHS"}.get(_k, "AREA_ZERO_LOWER")],
            "land_floor": ["station%d" % _k, _PAD_LAND[0] + _ZX[_k], _PAD_LAND[1]], "requires": ["pd_rift_lock%d" % _k]} for _k in RIFT_ROOMS if _k != _n]
    _add(_r, _PAD[0] + _ZX[_n], _PAD[1], {"text": "Warp panel", "action": "EVENT", "_look": "none", "no_tag": True, "event": {
        "lines": ["(A warp panel. Where to?)"], "ask": "WARP TO?", "travel_choices": _go, "cancel": ["(You step off the panel.)"]}})
    _add(_r, 19 + _ZX[_n], 5, {"text": "Bed", "action": "HEAL", "_look": "none", "no_tag": True})
for _c, _own, _olk, _bk, _oth, _look, _their, _mine, _when, _names in RIFT_SIDES:
    _o, _she, _her = "Professor " + _oth, "she" if _own == "Sada" else "he", "her" if _own == "Sada" else "his"
    _notes = {
        1: ("The light has changed over the whole crater. The machine did that. I sent the team home today. I should have gone with them.",
            "%s has left. We argued about the hours I keep, and %s was right. Arven asks when %s's coming back. I say I don't know." % (_own, _she, _she)),
        2: ("Missed dinner again. Arven left me a plate by the station door - he'd carried it all the way down here! I told him never to do that again. "
            "It was very good.",
            "I've built a guard for the machine: Pokemon from the %s, on watch day and night. Now I can sleep. (Underneath: I can't sleep.)" % _when),
        3: ("Two skies over the crater tonight. Under the other one somebody was working at my desk, and I could swear it was %s." % _own,
            "The shutdown needs four locks open and the guard beaten. I made very sure I could never do it alone. What was I so afraid of?"),
        4: ("The guard has stopped answering me. It keeps everyone from the machine, and that means me. It's only doing what I asked.",
            "Changed the last code. I won't forget this one.")}
    _locks = {
        1: (["%s: Lock one. I built these so that nobody could switch the machine off in a temper. Not even me." % _o],
            ["Arven: Did you have a lot of tempers?"],
            ["%s: I had a lot of deadlines. ...It comes to the same thing, I think." % _o,
             "%s: Here's the code for No. 2, one level down. But watch the door. Something has moved in there, and it isn't in any of my notes." % _o]),
        2: (["%s: You beat it! I never saw one like that come through. The machine is reaching further than it should." % _o],
            ["Arven: That note. Your Arven carried a plate down here? Past all of THAT?"],
            ["%s: Every week, until I changed the codes. I told him it was for his own good." % _o,
             "%s: No. 3 next, at the far end of this level. ...He found another way in twice, you know. I never told him I was impressed." % _o]),
        3: (["%s: One more after this. I can hear the machine from here." % _o],
            ["Arven: That desk you saw, under the other sky. I think that was ours. I think that was %s." % ("Mum" if _own == "Sada" else "Dad")],
            ["%s: There was a photo on it. A small boy, and a smaller Maschiff. I took it for mine." % _o,
             "Arven: ...There was a photo?",
             "%s: There was. Right where %s'd see it. ...Come. No. 4 is down in the Depths." % (_o, _she)]),
        4: (["%s: The last lock, and I've forgotten the code. I've tried my birthday. I've tried the day the machine first ran." % _o],
            ["Arven: ...Try the day he was born."],
            ["(The last lock slides open.)",
             "%s: How did you know that?" % _o,
             "Arven: It's my birthday too. I'd have noticed.",
             "%s: Four locks. Only the guard is left now, in the lab. Rest here first, both of you." % _o])}
    for _n, _r in RIFT_ROOMS.items():
        _half = _notes[_n]
        for (_jx, _jy), _ln in zip(((12, 5), (16, 5)), _half):
            _hit = [o for o in _r["people"] if isinstance(o, list) and o and o[0].get("text") == "Note" and o[0].get("_at") == [_jx, _jy]]
            _one = _say("Note", "(The Professor's note.) " + _ln, _look="none", no_tag=True, condition=[_c])
            _one["_at"] = [_jx, _jy]
            if _hit:
                _hit[0].append(_one)
            else:
                _at_desk(_r, _jx + _ZX[_n], _jy, [_one])
        _a, _b, _d = _locks[_n]
        _r.setdefault("scenes", []).append({
            "trigger": "talk", "who": "Terminal", "condition": ["not:pd_rift_lock%d" % _n, _c], "flag": "pd_rift_lock%d" % _n,
            "cast": [{"you": [list(RIFT_MARKS[_n][0])], "face": "u", "look": [RIFT_MARKS[_n][0][0], 10]},   # (the view down a little: they stand clear of the words)
                     _cast(_r, _look, (14 + _ZX[_n], 12), _a, to=list(RIFT_MARKS[_n][1]), face="l", stay=True),
                     _cast(_r, ARVEN, (14 + _ZX[_n], 12), _b, to=list(RIFT_MARKS[_n][2]), face="r", stay=True),
                     {"as": 1, "lines": _d, "event": {"flag": "pd_rift_lock%d" % _n, "lines": ["(Lock %d of 4 is open.)" % _n]}}]})
        _next = {1: "No. 2 is one level down. Mind what's at the door.", 2: "No. 3 is at the far end of this level.",
                 3: "No. 4 is down in the Depths, through the caves.", 4: "Rest a while. The lab's the last of it."}[_n]
        _after = (["pd_rift_lock%d" % _n] + (["not:pd_rift_lock%d" % (_n + 1)] if _n < 4 else ["not:pd_rift_guard"]))
        _either(_r, RIFT_MARKS[_n][3], _say(_o, "%s: %s" % (_o, _next), _look=_look, condition=_after + [_c]))
# The other Zero Lab (batch 3): the hall, the lift down, and the machine with its guard. The guard has taken the Professor's face
# and battles with that time's Paradox Pokemon; only a registered hand may stop the machine, and the one name left on its list is
# Arven's. The machine goes quiet, that time's own dragon comes away with you, and the goodbye is at the Crystal Pool. The mist
# stays, and the Professor is home for dinner.
import copy as _copy   # noqa: E402
OLAB = _copy.deepcopy(LAB)
for _r in (OLAB, OLAB["rooms"]["deep"]):
    _r["art"] = [["." if c == "N" else c for c in row] for row in _r["art"]]
    _r["people"] = []
    for _q in ("scenes", "barred", "wet"):
        _r.pop(_q, None)
for _ch in [c for c, to in OLAB["exits"].items() if to not in ("ROOM:deep", "PALDEA_AREA_ZERO_DEPTHS")]:   # (no way down to the Underdepths)
    OLAB["exits"].pop(_ch)
    OLAB["art"] = [["." if c == _ch else c for c in row] for row in OLAB["art"]]
OLAB["exits"]["v"], OLAB["edge_to"], OLAB["labels"] = ZO_KEYS["AREA_ZERO_DEPTHS"], {}, {}
MAPS["PALDEA_OTHER_ZERO_LAB"] = OLAB
OD["art"][LAB_DOOR[1]][LAB_DOOR[0]] = "l"
OD["exits"]["l"] = "PALDEA_OTHER_ZERO_LAB"
OLAB.setdefault("barred", []).append({"tiles": [list(_ld)], "until": {"condition": ["pd_rift_lab"]}, "look": "unseen",
                                      "lines": ["(The lift won't move yet.)"]})
ODEEP = OLAB["rooms"]["deep"]
_at_desk(OLAB, 13, 11, [_say("Note", "(The Professor's note.) Scanner set up. Registered to stop the machine: myself.",
                             "(Underneath:) And Arven. He's five. He wanted to press the big button, so I let it read his hand.", _look="none", no_tag=True)])
RIFT_TEAMS = {"Turo": ([990, 992, 993, 995, 994, 1006], "sd_turo-ai.png"), "Sada": ([984, 986, 988, 989, 987, 1005], "sd_sada-ai.png")}
for _c, _own, _olk, _bk, _oth, _look, _their, _mine, _when, _names in RIFT_SIDES:
    _o, _tid = "Professor " + _oth, 1008 if _their == "Miraidon" else 1007
    _dad = "Dad" if _oth == "Turo" else "Mum"
    _team, _face = RIFT_TEAMS[_oth]
    OLAB.setdefault("scenes", []).append({
        "trigger": "enter", "condition": ["pd_rift_lock4", "not:pd_rift_lab", _c], "flag": "pd_rift_lab",
        "cast": [{"you": [[15, 33]], "face": "u", "look": [15, 35]},
                 _cast(OLAB, _look, (16, 37), ["%s: My lab. I've slept here more nights than I've slept at home." % _o], to=[16, 31], face="d", stay=True),
                 _cast(OLAB, ARVEN, (15, 37), ["Arven: It's the same as ours. Even the hum."], to=[16, 33], face="l", stay=True),
                 {"as": 1, "stay": True, "lines": ["%s: The guard is by the machine, down the lift. It won't listen to me. I told it to trust nobody, and it took me at my word." % _o]},
                 {"as": 2, "stay": True, "lines": ["Arven: Then it can not trust three of us at once. Lead on, buddy."]}]})
    _either(OLAB, (16, 12), _say(_o, "%s: The lift's over there. We're right behind you." % _o, _look=_look, condition=["pd_rift_lab", "not:pd_rift_quiet", _c]))
    ODEEP.setdefault("scenes", []).extend([
        {"trigger": {"zone": [34, 22, 66, 50]}, "condition": ["pd_rift_lab", "not:pd_rift_face", _c], "flag": "pd_rift_face",
         "cast": [{"you": [[50, 33]], "face": "u", "look": [50, 35]},
                  _cast(ODEEP, _look, (49, 25), ["%s: There it is. ...It's wearing my face. I never taught it that." % _o], to=[48, 33], face="u", stay=True),
                  _cast(ODEEP, ARVEN, (51, 25), ["Arven: Don't look at me. I've done this once already."], to=[52, 33], face="u", stay=True),
                  {"as": 1, "stay": True, "lines": ["The guard: THIS MACHINE IS PROTECTED. STEP BACK, ALL OF YOU.", "%s: It's me! I built you!" % _o,
                                      "The guard: YOU BUILT ME TO KEEP YOU OUT."]}]},
        {"trigger": "enter", "condition": ["pd_rift_guard", "not:pd_rift_quiet", _c], "flag": "pd_rift_quiet",
         "cast": [{"you": [[50, 33]], "face": "u", "look": [50, 35]},
                  _cast(ODEEP, _look, (48, 35), ["The guard: ...DEFEATED. THE MACHINE MAY BE STOPPED BY A REGISTERED HAND ONLY.",
                                                 "%s: Mine! Here... No. It's struck me off the list." % _o], to=[48, 33], face="u", stay=True),
                  _cast(ODEEP, ARVEN, (52, 35), ["The guard: ONE USER REMAINS. NAME: ARVEN."], to=[52, 33], face="u", stay=True),
                  {"as": 1, "stay": True, "lines": ["%s: ...He was five. He wanted to press the big button, so I let it read his hand. I never took him off." % _o]},
                  {"as": 2, "stay": True, "lines": ["Arven: Move over, then.", "(Arven puts a hand on the panel. The hum drops, and drops, and stops.)",
                                      "Arven: ...There. Big button pressed."]},
                  {"sheet": "mon:%d" % _tid, "from": [50, 20], "to": [50, 30], "face": "d", "stay": True, "cry": _tid, "lines": [
                      "(Out of the dark behind the machine comes a %s: this time's own.)" % _their]},
                  {"as": 1, "stay": True, "lines": ["%s: You stayed down here with it all this while? ...Waiting for somebody to leave with, I think." % _o,
                                      "(%s looks at your %s's Ball, and then at you. It has made up its mind.)" % (_their, _mine)],
                   "event": {"gift_pokemon": _tid, "gift_level": 80, "flag": "pd_rift_quiet"}},
                  {"as": 1, "stay": True, "lines": ["%s: Look after each other. Now come on, you two. I'll walk you back to the mist." % _o]}],
         "event": {"travel": "INFERNAL_PASS", "land_floor": [0, *RIFT_YOU]}}])
    _either(ODEEP, (50, 30), {
        "text": "The guard", "no_partner": True, "action": "EVENT", "_look": _look, "condition": ["pd_rift_lab", "not:pd_rift_guard", _c], "event": {
            "heal": True, "lines": ["The guard: LAST WARNING. STEP BACK FROM THE MACHINE."], "flag": "pd_rift_guard", "battle": {
                "name": "Protection System", "class": "BOSS", "sprite": _face, "team": _team, "levels": [86, 86, 86, 87, 87, 88],
                "is_boss_battle": True, "rewards": {"balls": 10},
                "dialogue": {"player_won": ["The guard: PROTECTION... FAILED."],
                             "player_lost": ["The guard: MACHINE SECURE.", "Arven: Not yet! Get your breath back, and we'll go again!"]}}}})
    IP["scenes"].append({
        "trigger": "enter", "condition": ["pd_rift_quiet", "not:pd_rift_done", _c], "flag": "pd_rift_done",
        "cast": [_before(*RIFT_YOU, _RIFT_LOOK),
                 _cast(IP, _look, (RIFT[0] + 3, RIFT[1] + 1), [
                     "%s: The machine's asleep, and the mist is still here. I suppose our two times have got used to each other." % _o],
                     to=[RIFT_YOU[0] - 2, RIFT_YOU[1]], face="r", stay=True),
                 _cast(IP, ARVEN, (RIFT[0] + 4, RIFT[1] + 3), ["Arven: So you could come back."], to=[RIFT_YOU[0] - 2, RIFT_YOU[1] + 2], face="r", stay=True),
                 {"as": 1, "stay": True, "lines": ["%s: So could you." % _o]},
                 {"as": 2, "stay": True, "lines": ["(Arven digs about in that big backpack and holds out a sandwich in paper.)",
                                     "Arven: For the other me. Tell him it's all in the pickles. And tell him... no, just the pickles."]},
                 {"as": 1, "lines": ["%s: I'll tell him who made it. Then I'm going to sit down at that table and eat my dinner while it's hot." % _o,
                                     "%s: Thank you. Both of you. And take these, for the road." % _o],
                  "event": {"gift_item": {"BOOSTER_ENERGY": 5}, "flag": "pd_rift_done"}, "leave": list(RIFT)},
                 {"as": 2, "lines": ["Arven: ...%s's face, and %s said sorry. Funny old day." % (_dad, "he" if _oth == "Turo" else "she"),
                                     "Arven: I'm starving. Come round the Academy kitchen later, yeah? I'll make you one too."], "leave": [RIFT_YOU[0] + 10, RIFT_YOU[1]]}]})
    _either(OU, (RIFT_IN[0] + 1, RIFT_IN[1] + 4), _say(
        _o, "%s: Just taking the air. Home by six, these days. Arven says it was four minutes past yesterday. He's counting." % _o,
        "%s: Walk wherever you like. They still live here, every one of them, and they seem calmer now it's quiet." % _o,
        _look=_look, condition=["pd_rift_done", _c]))
    _either(OLAB, (16, 12), _say(_o, "%s: Nothing hums. Isn't it wonderful?" % _o, _look=_look, condition=["pd_rift_done", _c]))
for _n, _r in RIFT_ROOMS.items():
    _add(_r, 15 if _n == 4 else 14 + _ZX[_n], 6, {"text": "Terminal", "action": "EVENT", "_look": "none", "no_tag": True, "condition": ["not:pd_rift_lock%d" % _n],
                     "event": {"lines": ["(The lock's terminal hums.)"]}})
    _add(_r, *RIFT_MARKS[_n][4], _say("Arven", {1: "Arven: Same beds, same desks. It's like walking round in somebody's dream.",
                                    2: "Arven: He's a braver cook than I am, this other me. Those stairs, with a hot plate?",
                                    3: "Arven: ...There was a photo. Huh.",
                                    4: "Arven: One more. Then that Professor's going home for dinner, if I have to carry them up myself."}[_n],
                          _look=ARVEN, condition=["pd_rift_lock%d" % _n] + (["not:pd_rift_lock%d" % (_n + 1)] if _n < 4 else ["not:pd_rift_guard"])))
    for o in _r["people"]:
        for c in (o if isinstance(o, list) else []):
            c.pop("_at", None)
_add(_C14, 9, 4, _say("Briar", "Briar: Stellar Pokemon in the Terarium! I'll be out there taking notes all week.",
                      _look=BRIAR, condition=["pd_ud_done"]))
# ---- D5 part A (paldea-2 12-10; IGN's "Pokemon Scarlet and Violet Epilogue", Mochi Mayhem): getting together. Jordan's
# picks (12-10 cards): the Mythical Pecha Berry is an item you're given first - ours comes as a parcel at the Academy's
# Entrance Hall once the Indigo Disk story is done and the Ace Tournament won (Scarlet's is a Mystery Gift); showing it at
# Peachy's stand in Mossui starts the epilogue: Arven's call, the get-together at home in Cabo Poco (Kieran's letter), the
# meeting at Mesagoza's south gate, the ride to Kitakami, Kieran's house (Nemona battles Kieran), Carmine with purple eyes
# and the night in the Community Center - the TV remote, and Nemona gone. pd_mochi_night is set from that night till the
# morning after (D5-C clears it): the night tint hook (region/systems) keys on it.
_MOCHI_OK = ["pd_ud_done", "pd_ace_won"]
M_PARCEL = _spot(HALL, K_HALL_SPOT[0] + 4, K_HALL_SPOT[1] + 2)
_add(HALL, *M_PARCEL, [
    {"text": "Delivery Worker", "action": "EVENT", "_look": CLERK, "condition": _MOCHI_OK + ["not:pd_mochi_berry"], "event": {
        "lines": ["Delivery Worker: Parcel for you! All the way from Kitakami, it says - no sender's name, though.",
                  "(Inside, wrapped in paper: a peach-pink berry, glowing faintly. A Mythical Pecha Berry!)",
                  "Delivery Worker: Smells like the mochi they sell at that little stand in Mossui. Peachy's, I think it's called."],
        "gift_item": {"MYTHICAL_PECHA_BERRY": 1}, "flag": "pd_mochi_berry"}},
    _say("Delivery Worker", "Delivery Worker: All delivered! Have a good one.", _look=CLERK, condition=["pd_mochi_berry"])])
# Peachy's stand, beside the Community Center
M_PEACHY = _spot(MT, _KC_DOOR[0] + 4, _KC_DOOR[1] + 1)
PEACHY = "sheet:g5_peachy.png"
_add(MT, *M_PEACHY, [
    _say("Peachy", "Peachy: Welcome to Peachy's! Kitakami's own mochi - sweet as anything!", _look=PEACHY,
         condition=[{"any": ["not:pd_mochi_berry", "pd_mochi_start"]}]),
    {"text": "Peachy", "action": "EVENT", "_look": PEACHY, "condition": ["pd_mochi_berry", "not:pd_mochi_start"], "event": {
        "lines": ["Peachy: Welcome to Peachy's! ...Oh? That berry you're holding...",
                  "(The little ornament hanging over the stand - a pink, shell-shaped thing - seems to glint at the Mythical Pecha Berry.)",
                  "Peachy: Funny. My old ornament's never done that before.",
                  "(Your phone rings. It's Arven!)",
                  "Arven: Hey! You busy? Come home to Cabo Poco, quick - we're all here. Nemona, Penny, me... it's a surprise!"],
        "flag": "pd_mochi_start"}}])
# home: Arven, Penny and Nemona; Mum's letter from Kieran
HOME.setdefault("scenes", []).append({
    "trigger": "enter", "condition": ["pd_mochi_start", "not:pd_mochi_party"], "flag": "pd_mochi_party",
    "cast": [_here(HOME, ARVEN, (7, 9), ["Arven: There you are! I made sandwiches. Lots of sandwiches.",
                                         "Arven: Figured it's been ages since we all hung out. Not since... you know. Area Zero."]),
             _here(HOME, PENNY, (9, 8), ["Penny: Um, hi. Nemona dragged me here. ...It's nice, though."]),
             _here(HOME, NEMONA, (12, 9), ["Nemona: Finally! So - tell us EVERYTHING about Blueberry Academy!"]),
             _here(HOME, MUM, (10, 11), ["Mum: Oh, before I forget - a letter came for you, all the way from Kitakami!",
                                         "(It's from Kieran: \"Carmine and I are home in Kitakami for the break. Come and visit - "
                                         "bring as many friends as you like.\")",
                                         "Nemona: Kitakami?! Their Champion's there? I'm coming!",
                                         "Arven: ...Guess we're all going, then. Let's meet at Mesagoza's south gate."])]})
_add(HOME, 7, 9, _say("Arven", "Arven: Mesagoza's south gate. I'll pack the sandwiches.", _look=ARVEN,
                      condition=["pd_mochi_party", "not:pd_mochi_trip"]))
# Mesagoza's south gate: everyone, then the ride to Kitakami
M_GATE = _spot(MZ, 29, 168)
_add(MZ, *M_GATE, [
    {"text": "Arven", "action": "EVENT", "_look": ARVEN, "condition": ["pd_mochi_party", "not:pd_mochi_trip"], "event": {
        "lines": ["Nemona: There you are! Ready? Kitakami, here we come!",
                  "Penny: I looked it up. It's really far. ...I brought snacks.",
                  "Arven: All right, everyone. Let's go.",
                  "(A long ride later - mountains, rice fields - the four of you step off the bus on Kitakami Road.)"],
        "flag": "pd_mochi_trip", "travel": "KITAKAMI", "land": [None, *BUS_STOP]}}])
_add(MZ, M_GATE[0] + 1, M_GATE[1] - 1, _say("Nemona", "Nemona: Kitakami's Champion... I can't WAIT!", _look=NEMONA,
                                             condition=["pd_mochi_party", "not:pd_mochi_trip"]))
_add(MZ, M_GATE[0] - 1, M_GATE[1] - 1, _say("Penny", "Penny: ...Do they have Eevee in Kitakami?", _look=PENNY,
                                             condition=["pd_mochi_party", "not:pd_mochi_trip"]))
KR.setdefault("scenes", []).append({"trigger": "enter", "condition": ["pd_mochi_trip", "not:pd_mochi_arrived"],
                                    "flag": "pd_mochi_arrived", "cast": [],
                                    "call": ["Nemona: So THIS is Kitakami! Look at those mountains!",
                                             "Arven: Kieran's house is in Mossui Town, behind the Community Center. Lead the way."]})
# Kieran's house: Kieran meets your friends; Nemona won't wait for a battle
K_HOUSE_OPTS.append({"text": "Kieran's house", "action": "EVENT", "no_tag": True, "_look": "none",
                     "condition": ["pd_mochi_arrived", "not:pd_mochi_meet"], "event": {
    "lines": ["Kieran: Champ! You came! And... these are your friends from Paldea?",
              "Nemona: I'm Nemona - Paldea's Champion Ranked! You're Blueberry's Champion, right? Battle me!",
              "Kieran: ...Right now? Er - okay. Sure. Outside!",
              "Arven: Here we go. ...Meet them back at the Community Center - they'll be a while."],
    "flag": "pd_mochi_meet"}})
# the Community Center: how the battle went; Carmine, not herself
M_KIERAN = _spot(MT, _KC_DOOR[0] - 2, _KC_DOOR[1] + 1)
_add(MT, *M_KIERAN, [
    {"text": "Kieran", "action": "EVENT", "_look": KIERAN, "condition": ["pd_mochi_meet", "not:pd_mochi_result"], "event": {
        "lines": ["Kieran: Your friend Nemona's... intense. She won. Just barely. Then she wanted to go again.",
                  "Kieran: She's really strong. I'm glad I got to battle her. ...Huh? Sis?"],
        "flag": "pd_mochi_result"}},
    _say("Kieran", "Kieran: Something's wrong with Carmine... Let's just get some sleep. Inside.", _look=KIERAN,
         condition=["pd_mochi_carmine", "not:pd_mochi_night"])])
MT.setdefault("scenes", []).append({
    "trigger": {"zone": _zone(MT, *M_KIERAN, 3)}, "condition": ["pd_mochi_result", "not:pd_mochi_carmine"], "flag": "pd_mochi_carmine",
    "cast": [_here(MT, CARMINE, (M_KIERAN[0] - 1, M_KIERAN[1] + 2),
                   ["Carmine: Mochiii... mochi, mochi...",
                    "(Carmine's eyes glow a dull purple. She flaps her arms and bobs her head - a chicken dance?)",
                    "Carmine: Mochi... mochi... (She wanders off into the dark.)",
                    "Kieran: S-sis? ...What was that? She's never - that's not her.",
                    "Kieran: ...Let's go inside. Everyone's staying at the Community Center tonight."])]})
# the night: the TV remote (the plant at the far right); Nemona by the door, saying nothing - then gone
M_REMOTE = (21, 12)
KC.setdefault("scenes", []).append({
    "trigger": "enter", "condition": ["pd_mochi_carmine", "not:pd_mochi_remote", "not:pd_mochi_night"], "flag": "pd_mochi_night",
    "cast": [],
    "call": ["(Night falls over Kitakami. Everyone's settling in at the Community Center.)",
             "Arven: Movie night! ...Who's got the TV remote?",
             "Penny: Not me. Let's all look. You take that side of the room."]})
for _nm, _w, _at, _ln in (("Arven", ARVEN, (4, 6), "Arven: It's not over here..."),
                          ("Penny", PENNY, (6, 11), "Penny: Not under the cushions..."),
                          ("Kieran", KIERAN, (14, 11), "Kieran: I'm sure it was right here...")):
    _add(KC, *_at, _say(_nm, _ln, _look=_w, condition=["pd_mochi_night", "not:pd_mochi_remote"]))
_add(KC, 8, 14, _say("Nemona", "Nemona: ......", _look=NEMONA, condition=["pd_mochi_night", "not:pd_mochi_remote"]))
_add(KC, *M_REMOTE, {"text": "Potted plant", "action": "EVENT", "no_tag": True, "_look": "unseen",
                     "condition": ["pd_mochi_night", "not:pd_mochi_remote"], "event": {
    "lines": ["(Tucked among the leaves of the big potted plant: the TV remote!)",
              "Arven: Nice! Okay, now we can - ...wait. Where's Nemona?",
              "Penny: She was right by the door. She didn't say anything all evening...",
              "Kieran: Her eyes - did you see her eyes? Same as Carmine's. Champ, come on - outside!"],
    "flag": "pd_mochi_remote"}})
# ---- D5 part B (paldea-2 12-10; IGN's epilogue walkthrough; teams from Scarlet's trdata, blueberry_teams.json's s2_side_*,
# pepper_02_01, botan_02_01): the mochi spreads. Outside with Kieran: two orchard workers with purple eyes - a double, Kieran
# beside you (his epilogue team, s2_side_brother); he patches your team up after. Kitakami Hall: Grandma feeds Grandpa the
# mochi - a double against them. Arven's call back to Peachy's: Pecharunt shows itself, shoots mochi, and Arven and Penny
# eat it - a double against them; Pecharunt flees towards Loyalty Plaza (D5-C). Every battle stands on a person (a scene's
# flag lands only at its end). Jordan 12-10: possessed villagers around Mossui too, optional - ours (SKIPPED).
def _mochi_tag(tid, tid2, cls, sprite, sprite2, won, lost=None, balls=8):
    """A tag double from the file's teams: you and Kieran against tid and tid2."""
    b = _bb_battle(tid, cls, sprite, won, lost, balls=balls, double=False)
    t2 = _bb_battle(tid2, cls, sprite2, [], balls=balls, double=False, boss=False)
    t2 = {k: v for k, v in t2.items() if k != "dialogue"}
    if sprite2 is None:   # (both drawn in the first one's picture)
        t2.update(sprite=sprite, in_first_picture=True)
    kp = _bb_battle("s2_side_brother", "PKMN_TRAINER", "kieran.png", [], double=False, boss=False)
    kp = {k: v for k, v in kp.items() if k not in ("dialogue", "rewards", "is_boss_battle")}
    b["battle_options"] = {"double": True, "partner": kp, "second_trainer": t2}
    return b


M_WORKERS = _spot(MT, M_KIERAN[0] - 8, M_KIERAN[1] + 5)
MT.setdefault("scenes", []).append({
    "trigger": "enter", "condition": ["pd_mochi_remote", "not:pd_mochi_out"], "flag": "pd_mochi_out",
    "cast": [_here(MT, KIERAN, (M_KIERAN[0], M_KIERAN[1]), ["Kieran: Nemona! ...She's not out here either.",
                                                           "Kieran: Hey - those two from the orchard. Let's ask them!"])]})
_add(MT, *M_WORKERS, [
    {"text": "Aya", "action": "EVENT", "_look": "sheet:g5_aya.png", "condition": ["pd_mochi_out", "not:pd_mochi_workers"], "event": {
        "lines": ["Kieran: Excuse me - have you seen a girl go by? Green hair, really loud...",
                  "Aya: Mochi... mochiii...", "Shige: More... mochi...",
                  "(Their eyes glow a dull purple - the same as Carmine's!)",
                  "Kieran: They're like sis! Champ - they're coming at us!"],
        "flag": "pd_mochi_workers",
        "battle": _mochi_tag("s2_side_villager02", "s2_side_villager01", "KITAKAMI_TRAINER", "exdy_gardener.png", "b2_worker.png",
                             ["Aya: Mochi... ...Huh? Where am I?",
                              "Kieran: They - they've gone to sleep, standing up. Come here, Champ - let me patch your team up first.",
                              "Kieran: Nemona went up the road - towards Kitakami Hall. Come on!"])}},
    _say("Aya", "Aya: ...Zzz... mochi...", _look="sheet:g5_aya.png", condition=["pd_mochi_workers", "not:pd_mochi_done"])])
_add(MT, M_WORKERS[0] + 1, M_WORKERS[1], [
    _say("Shige", "Shige: More... mochi...", _look="sheet:g5_shige.png", condition=["pd_mochi_out", "not:pd_mochi_workers"]),
    _say("Shige", "Shige: ...Zzz...", _look="sheet:g5_shige.png", condition=["pd_mochi_workers", "not:pd_mochi_done"])])
# (Kieran heals you after the workers: the battle's rewards can't, so the heal rides on his next words, as a nurse's)
_add(MT, M_KIERAN[0] - 2, M_KIERAN[1] + 3, {
    "text": "Kieran", "action": "EVENT", "_look": KIERAN, "condition": ["pd_mochi_workers", "not:pd_mochi_grand_on"], "event": {
        "lines": ["Kieran: Your team's all patched up. Kitakami Hall - up Reveler's Road. Let's go!"], "heal": True}})
# Kitakami Hall: Grandma's mochi
M_GRANDMA, M_GRANDPA = _spot(KH, 24, 46), _spot(KH, 21, 46)
KH.setdefault("scenes", []).append({
    "trigger": "enter", "condition": ["pd_mochi_workers", "not:pd_mochi_grand_on"], "flag": "pd_mochi_grand_on",
    "cast": [_here(KH, "sheet:g5_yukito.png", M_GRANDPA, ["Grandpa: Oh! It's you two. What are you doing out so late?"]),
             _here(KH, "sheet:g5_hideko.png", M_GRANDMA, ["Grandma: Mochi... Have some mochi, dear... It's so sweet...",
                                                       "Grandpa: Mochi? At this hour? ...Well, maybe just one. (munch)",
                                                       "(Grandpa's eyes go a dull purple.)",
                                                       "Kieran: Grandpa, no! It's the mochi - the mochi's doing it!"])]})
_add(KH, *M_GRANDMA, [
    {"text": "Grandma", "action": "EVENT", "_look": "sheet:g5_hideko.png", "condition": ["pd_mochi_grand_on", "not:pd_mochi_grand"],
     "event": {"lines": ["Grandma: Mochi... mochi for everyone...", "Kieran: Sorry, Grandma, Grandpa... We have to!"],
               "flag": "pd_mochi_grand",
               "battle": _mochi_tag("s2_side_grandmother", "s2_side_grandfather", "KITAKAMI_TRAINER", "sd_yukito-hideko.png", None,   # (one picture of both)
                                    ["Grandma: Mochi... ...zzz...",
                                     "(Your phone rings. It's Arven - and he's shouting.)",
                                     "Arven: Something's floating around in Mossui! Penny saw it too - by Peachy's! Get back here!",
                                     "Kieran: The mochi stand... Champ, come on!"])}},
    _say("Grandma", "Grandma: ...Zzz...", _look="sheet:g5_hideko.png", condition=["pd_mochi_grand", "not:pd_mochi_done"])])
_add(KH, *M_GRANDPA, _say("Grandpa", "Grandpa: ...Zzz... mochi...", _look="sheet:g5_yukito.png",
                          condition=["pd_mochi_grand_on", "not:pd_mochi_done"]))
# Peachy's: Pecharunt; Arven and Penny
M_ARVEN = _spot(MT, M_PEACHY[0] - 1, M_PEACHY[1] + 2)
M_PENNY = _spot(MT, M_PEACHY[0] + 1, M_PEACHY[1] + 2)
MT["scenes"].append({
    "trigger": "enter", "condition": ["pd_mochi_grand", "not:pd_mochi_peach"], "flag": "pd_mochi_peach",
    "cast": [_here(MT, ARVEN, M_ARVEN, ["Arven: There! Over the stand - see it?!"]),
             _here(MT, PENNY, M_PENNY, ["Penny: It's... a Pokemon? In a shell?"]),
             _here(MT, "mon:1025", (M_PEACHY[0], M_PEACHY[1] - 2),
                   ["(A small Pokemon floats above Peachy's stand, giggling. Pecharunt!)",
                    "Kieran: That's it - it's behind the mochi! Everyone, don't eat any -",
                    "(Pecharunt flicks a shower of glowing purple mochi at everyone!)",
                    "Arven: Mmph - (munch) ...mochi...", "Penny: ...mochi...",
                    "(Arven and Penny's eyes glow purple. Pecharunt giggles and floats off into the dark.)"])]})
_add(MT, *M_ARVEN, [
    {"text": "Arven", "action": "EVENT", "_look": ARVEN, "condition": ["pd_mochi_peach", "not:pd_mochi_friends"], "event": {
        "lines": ["Arven: Mochi... more... mochi...", "Penny: ...Battle... for mochi...",
                  "Kieran: Not them too! Champ - we've got to snap them out of it!"],
        "flag": "pd_mochi_friends",
        "battle": _mochi_tag("pepper_02_01", "botan_02_01", "PKMN_TRAINER", "arven.png", "penny.png",
                             ["Arven: ...Mochi... ...zzz...",
                              "Kieran: They're asleep. ...That Pokemon. It went towards Loyalty Plaza - I'm going after it!",
                              "(Kieran runs off into the night. Loyalty Plaza is through Apple Hills, west of town.)"])}},
    _say("Arven", "Arven: ...Zzz... sandwich...", _look=ARVEN, condition=["pd_mochi_friends", "not:pd_mochi_done"])])
_add(MT, *M_PENNY, _say("Penny", "Penny: ...Zzz...", _look=PENNY, condition=["pd_mochi_peach", "not:pd_mochi_done"]))
# Peachy, after: a heal (IGN: "stop again to heal up")
_add(MT, M_PEACHY[0] + 2, M_PEACHY[1], {"text": "Peachy", "action": "EVENT", "_look": PEACHY,
                                         "condition": ["pd_mochi_friends", "not:pd_mochi_done"], "event": {
    "lines": ["Peachy: My mochi did that?! ...Here, rest your team a moment. Then go and stop it!"], "heal": True}})
# Possessed villagers around Mossui (Jordan 12-10: optional, real Kitakami folk, Lv 70s-80 - ours)
MOCHI_VILLAGERS = [   # (name, sheet, portrait, (x, y), team, levels)
    ("Farmer Masao", "sheet:b2_c69.png", "exdy_gardener.png", (20, 30), [45, 1011], [77, 77]),
    ("Villager Chiyo", "sheet:b2_c29.png", "sd_madame-gen8.png", (40, 34), [24, 262, 38], [76, 76, 77]),
    ("Villager Genta", "sheet:b2_c49.png", "b2_fisherman.png", (58, 44), [317, 62], [78, 78]),
    ("Villager Hana", "sheet:b2_c16.png", "kimono_girl.png", (66, 30), [182, 542, 168], [76, 76, 77]),
    ("Villager Tetsu", "sheet:b2_c25.png", "oldman.png", (30, 52), [110, 949], [79, 80]),
]
for _nm, _sh, _pt, _at, _tm, _lv in MOCHI_VILLAGERS:
    _f = "pd_mochi_v_" + _nm.split()[-1].lower()
    _add(MT, *_at, [
        {"text": _nm, "action": "EVENT", "_look": _sh, "condition": ["pd_mochi_remote", "not:pd_mochi_done", "not:" + _f], "event": {
            "lines": [_nm.split()[-1] + ": Mochi... give me... mochi...", "(Purple eyes. They've eaten it too!)"],
            "flag": _f,
            "battle": {"name": _nm, "class": "KITAKAMI_TRAINER", "sprite": _pt, "team": list(_tm), "levels": list(_lv),
                       "rewards": {"balls": 4}, "dialogue": {"player_won": [_nm.split()[-1] + ": Mochi... ...zzz..."]}}}},
        _say(_nm, _nm.split()[-1] + ": ...Zzz... mochi...", _look=_sh, condition=[_f, "not:pd_mochi_done"])])
# ---- D5 part C (paldea-2 12-10; IGN's epilogue walkthrough, "Fighting and Catching Pecharunt"): Loyalty Plaza. The
# possessed village crowds the plaza, Carmine among them; Kieran's cornered by the signpost and Nemona stands in the way -
# her battle (rival_02_01*, by your starter, as the coaches'). Then Pecharunt, out of tricks: Jordan 12-10, a real catch
# battle (a legend battle: knocked out uncaught, it's back the next day). The morning: everyone themselves again,
# pd_mochi_night cleared (the night tint off), pd_mochi_done - Mochi Mayhem complete; Nemona, Arven and Penny can be invited
# to the League Club from now (src/world/blueberry_club.py AFTER_MOCHI).
M_PLAZA = (K_VIEW_S[0], K_VIEW_S[1] + 5)   # (sign-off 12-15: before the monument, as in Scarlet; it was the signpost, 40 tiles west.
#  Pecharunt floats at the shrine's foot, Nemona guards it three tiles south, you come from the south: the shrine's own tiles are shut)
M_NEMONA = _spot(AH, M_PLAZA[0], M_PLAZA[1] - 3)
M_PECHA = _spot(AH, M_PLAZA[0], M_PLAZA[1] - 6)
_CROWD = [(-5, -4), (-6, -1), (-5, 2), (5, -4), (6, -1), (5, 2), (-3, -6), (3, -6)]
for _i, (_dx, _dy) in enumerate(_CROWD):
    _add(AH, M_PLAZA[0] + _dx, M_PLAZA[1] + _dy, _say("Villager", "Villager: Mochi... mochi...", _look=("sheet:b2_c25.png", "sheet:b2_c29.png",
         "sheet:b2_c69.png", "sheet:b2_c16.png", "sheet:b2_c49.png", "sheet:b2_c23.png", "sheet:b2_c64.png", "sheet:b2_c10.png")[_i],
         condition=["pd_mochi_friends", "not:pd_mochi_pecharunt"]))
AH.setdefault("scenes", []).append({
    "trigger": {"zone": _zone(AH, *M_PLAZA, 8)}, "condition": ["pd_mochi_friends", "not:pd_mochi_plaza"], "flag": "pd_mochi_plaza",
    "cast": [_here(AH, KIERAN, (M_PLAZA[0] - 2, M_PLAZA[1] - 5), ["Kieran: Champ! Over here - they're everywhere!",
                                                                 "(The whole village fills the plaza, eyes glowing purple, swaying and chanting.)"]),
             _here(AH, CARMINE, (M_PLAZA[0] + 2, M_PLAZA[1] - 5), ["Carmine: Mochi... mochi...",
                                                                  "Kieran: Sis is with them. And - up there! That Pokemon!"]),
             _here(AH, "mon:1025", M_PECHA, ["(Pecharunt floats above the Loyal Three's statues, giggling.)",
                                            "Kieran: And Nemona's right in front of it. ...She's guarding it!"])]})
_NEM = {"906": "rival_02_01kusa", "909": "rival_02_01hono", "912": "rival_02_01mizu"}
_nemona_b = _bb_battle(_NEM["906"], "PKMN_TRAINER", "nemona.png",
                       ["Nemona: Mochi... ...Huh? Wh- where am I? Why's everyone - ?",
                        "Kieran: Nemona! You're back! ...Champ - look out, the Pokemon!"], double=False)
_nemona_b["team_choice"] = {s: list(BBT[t]["team"]) for s, t in _NEM.items()}
_add(AH, *M_NEMONA, [
    {"text": "Nemona", "action": "EVENT", "_look": NEMONA, "color": "RED", "condition": ["pd_mochi_plaza", "not:pd_mochi_nemona"],
     "event": {"lines": ["Nemona: ...Mochi. ...Battle. ...BATTLE!",
                         "(Even possessed, Nemona wants nothing more than a battle with you.)"],
               "flag": "pd_mochi_nemona", "battle": _nemona_b}},
    _say("Nemona", "Nemona: My head... What happened? ...Go get it!", _look=NEMONA, condition=["pd_mochi_nemona", "not:pd_mochi_done"])])
_add(AH, *M_PECHA, {"text": "Pecharunt", "action": "EVENT", "color": "RED", "_look": "mon:1025",
                    "condition": ["pd_mochi_nemona", {"any": ["not:pd_mochi_pecharunt", "legend_back:pd_mochi_pecharunt"]}],
                    "event": {"world": "walked_legend",
                              "lines": ["(Pecharunt's out of tricks. Its shell shudders - and it flies at you!)"],
                              "legend": {"id": 1025, "name": "Pecharunt", "level": 88, "victory_flag": "pd_mochi_pecharunt",
                                         "rematch": True, "title": "Pecharunt", "hp_mult": 2, "mint": "TIMID", "no_shiny": True,
                                         "moves": ["NASTY-PLOT", "TOXIC", "MALIGNANT-CHAIN", "SHADOW-BALL"],   # (Scarlet's file)
                                         "worn": ["(Pecharunt's shell cracks open - and out it tumbles, worn out!)"]}}})   # (F8 12-12)
# the morning
AH["scenes"].append({
    "trigger": {"zone": _zone(AH, *M_PLAZA, 10)}, "condition": ["pd_mochi_pecharunt", "not:pd_mochi_morning"], "flag": "pd_mochi_morning",
    "cast": [_here(AH, KIERAN, (M_PLAZA[0] - 2, M_PLAZA[1] - 5), ["(The purple light fades from everyone's eyes. One by one, the villagers sit down, yawning.)",
                                                                 "Kieran: It's over... I think it's over."]),
             _here(AH, CARMINE, (M_PLAZA[0] + 2, M_PLAZA[1] - 5), ["Carmine: Ugh... why does my mouth taste like peaches?"]),
             _here(AH, NEMONA, M_NEMONA, ["Nemona: Did I battle you? I don't remember any of it! We'll have to do it again!"]),
             _here(AH, ARVEN, (M_PLAZA[0] - 1, M_PLAZA[1] + 2), ["Arven: Never eating mochi again. ...Okay, maybe Peachy's. Someday."]),
             _here(AH, PENNY, (M_PLAZA[0] + 1, M_PLAZA[1] + 2),
                   ["Penny: That was the worst sleepover ever. ...Kind of fun, though.",
                    "(The sun comes up over Kitakami. Everyone's back to themselves.)",
                    "Kieran: Hey... come visit Blueberry, all of you. The League Club would love to battle Paldea's best."],
                   event={"lines": ["(Nemona, Arven and Penny can be invited to Blueberry's League Club now.)"],
                          "unset_flags": ["pd_mochi_night"], "flag": "pd_mochi_done", "heal": True})]})
# ---- Final pass (paldea-2, 12-10): Scarlet's League Reps (IGN's "Pokemon League Rep Rewards"): one beside each area's
# Pokemon Center (Casseroya: no Center - by its trainers, Scarlet's is at Watchtower No. 2), its reward for beating every
# Trainer the file puts in that area (svfield's areaNN). Area One's (TM082 Thunder Wave) is above. The spots are ours.
_REPS = (   # (flag, file areas, only on these maps (None: any), Center's map, which Center (None: nearest the trainers), reward, area)
    ("pd_rep_south2", ("area04",), None, "AREA_TWO", None, "TM027", "South Province (Area Two)"),
    ("pd_rep_south3", ("area08",), None, "AREA_THREE", None, "SHELL_BELL", "South Province (Area Three)"),
    ("pd_rep_south4", ("area05",), None, "AREA_FOUR", None, "ROCKY_HELMET", "South Province (Area Four)"),
    ("pd_rep_south5", ("area07",), None, "AREA_FIVE", None, "EVIOLITE", "South Province (Area Five)"),
    ("pd_rep_south6", ("area06",), None, "ALFORNADA", None, "TM165", "South Province (Area Six)"),
    ("pd_rep_east1", ("area15",), None, "EAST_ONE", None, "LOADED_DICE", "East Province (Area One)"),
    ("pd_rep_east2", ("area16",), None, "EAST_TWO", None, "TM084", "East Province (Area Two)"),
    ("pd_rep_east3", ("area14",), None, "EAST_THREE", None, "PUNCHING_GLOVE", "East Province (Area Three)"),
    ("pd_rep_west1", ("area09",), None, "WEST_ONE_NORTH", None, "CLEAR_AMULET", "West Province (Area One)"),
    ("pd_rep_asado", ("area10",), None, "CASCARRAFA", (30, 31), "TM149", "the Asado Desert"),
    ("pd_rep_west2", ("area11",), None, "PORTO_MARINADA", None, "FOCUS_SASH", "West Province (Area Two)"),
    ("pd_rep_west3", ("area12",), None, "MEDALI", (90, 34), "AMULET_COIN", "West Province (Area Three)"),
    ("pd_rep_dalizapa", ("area17",), ("DALIZAPA",), "DALIZAPA", None, "EXPERT_BELT", "Dalizapa Passage"),
    ("pd_rep_glaseado", ("area17", "area19"), ("GLASEADO", "GLASEADO_NORTH", "WEST_THREE"), "GLASEADO", None, "TM143",
     "Glaseado Mountain"),
    ("pd_rep_north1", ("area21",), None, "NORTH_ONE", None, "TM150", "North Province (Area One)"),
    ("pd_rep_north2", ("area22",), None, "NORTH_TWO", None, "TM156", "North Province (Area Two)"),
    ("pd_rep_north3", ("area20",), None, "NORTH_THREE", None, "TM159", "North Province (Area Three)"),
    ("pd_rep_casseroya", ("area18",), None, "CASSEROYA", None, "TM142", "Casseroya Lake"))
REP_FLAGS = {}   # (flag -> the trainer flags it needs: checks read it)
for _fl, _ar, _only, _g, _at, _gift, _nm in _REPS:
    _ts = [t for t in _CONTENT["trainers"] if t["id"].split("_")[0] in _ar and (_only is None or t["map"] in _only)]
    _need = ["pd_tr_" + t["id"] for t in _ts]
    REP_FLAGS[_fl] = _need
    _m = _BY_GEO[_g]
    _mine = [t for t in _ts if t["map"] == _g] or _ts
    _cx, _cy = sum(t["x"] for t in _mine) / len(_mine), sum(t["y"] for t in _mine) / len(_mine)
    _hs = [(p["x"], p["y"]) for p in GEO[_g]["points"] if p["name"] == "pos_talk_kaifuku"]
    _h = _at or (min(_hs, key=lambda h: (h[0] - _cx) ** 2 + (h[1] - _cy) ** 2) if _hs else (int(_cx), int(_cy)))
    _x, _y = _spot(_m, _h[0] + 3, _h[1])
    _add(_m, _x, _y, {"text": "League Rep", "action": "EVENT", "_look": "sheet:kx_clerk.png", "event": {
        "lines": ["League Rep: You've beaten every Trainer in %s! For the Pokemon League - take this!" % _nm],
        "requires": _need,
        "fail": ["League Rep: I'm with the Pokemon League. There are %d Trainers out in %s." % (len(_need), _nm),
                 "League Rep: Beat every one of them and come see me for a reward!"],
        "gift_item": {_gift: 1}, "flag": _fl,
        "done": ["League Rep: Keep battling Trainers all over Paldea - every area has a rep like me!"]}})

MAPS.update({UD_KEYS[_k]: _v for _k, _v in UD.items()})   # (D4-B)

# ---- F9 (12-12): the TM Machine of every Pokemon Center - the green end of its counter, the file's own spot (pos_talk_waza;
# a Center whose spot fell in the next map's tiles: the machine itself, paldea_spots.json) - src/world/paldea_lp.py
_SPOTS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "paldea_spots.json"), encoding="utf-8"))
_BY_ANY = {_k: MAPS[KEYS.get(_k, _k)] for _k in GEO if KEYS.get(_k, _k) in MAPS}
_BY_ANY.update({_k: _v for _g in (K1, T3) for _k, _v in _g.items()})
TM_MACHINES = []   # (geo name, x, y: the checks')
for _g, _m in _BY_ANY.items():
    _pts = [(p["x"], p["y"]) for p in GEO[_g].get("points", []) if p["name"].startswith("pos_talk_waza")] \
        + [tuple(p) for p in _SPOTS["machines"].get(_g, [])]
    _ns = sorted((b, a) for b, r in enumerate(_m["art"]) for a, c in enumerate(r) if c == "N")   # (a stand whose machine fell
    _pts += [(a + 2, b) for (b, a), p in zip(_ns, _m["people"])                                   #  in the next map - Area Four's -
             if any(d.get("action") == "HEAL" and d["text"] == "Pokemon Center"                   #  and the Terarium's rest stops:
                    for d in (p if isinstance(p, list) else [p]))]                                #  beside the nurse)
    _made = []
    for _x, _y in _pts:
        if any(abs(_x - a) + abs(_y - b) < 12 for a, b in _made):
            continue
        _made.append((_x, _y))
        _x, _y = _spot(_m, _x, _y)
        _add(_m, _x, _y, {"text": "TM Machine", "action": "EVENT", "_look": "unseen",
                          "event": {"world": "paldea_lp", "machine": True}})
        TM_MACHINES.append((_g, _x, _y))
for _g, _k in (("KITAKAMI_ROAD", 2), ("APPLE_HILLS", 2), ("REVELERS_ROAD", 2), ("WISTFUL_FIELDS", 2), ("FELLHORN_GORGE", 2),
               ("INFERNAL_PASS", 2), ("ONI_MOUNTAIN", 2), ("MOSSFELL_CONFLUENCE", 3), ("PARADISE_BARRENS", 2), ("KITAKAMI_WILDS", 2),
               ("SAVANNA_BIOME", 4), ("COASTAL_BIOME", 4), ("CANYON_BIOME", 4), ("POLAR_BIOME", 4)):   # (the add-ons' Tera Raids)
    RAID_CRYSTALS[_g] = []
    for _x, _y in _crystal_spots(_BY_ANY[_g], _k):
        _cr = "%s_%d" % (_g, len(RAID_CRYSTALS[_g]) + 1)
        _add(_BY_ANY[_g], _x, _y, {"text": "Tera Raid Crystal", "action": "MAX_RAID", "no_tag": True, "crystal": _cr,
                                   "condition": ["pd_tera_orb", "world:paldea_raids:" + _cr]})
        RAID_CRYSTALS[_g].append((_x, _y))
# The rest of the Paldea dex in either version (Jordan's dex rule; src/world/paldea_others.py): a Gimmighoul in its chest on each
# old watchtower (the file's own towers, paldea_spots.json), Zapapico's armor collector, Clavell's other two partners, and
# after The Way Home a Tera crystal in Area Zero for each Paradox Pokemon of the other version (Scarlet's came as event raids).
CHESTS = []
for _g, _pts in _SPOTS["towers"].items():
    for _x, _y in _pts:
        _m, _fl = _BY_ANY[_g], "pd_chest_%d" % (len(CHESTS) + 1)
        _x, _y = _spot(_m, _x, _y)
        _add(_m, _x, _y, {"text": "Old Chest", "action": "EVENT", "_look": "mon:999", "no_tag": True, "condition": ["not:" + _fl],
                          "event": {"world": "walked_legend", "lines": ["(An old chest full of coins... Something's inside it!)"],
                                    "legend": {"id": 999, "name": "Gimmighoul", "level": 5 + 5 * (len(CHESTS) % 9),
                                               "victory_flag": _fl}}})
        CHESTS.append((_g, _x, _y))
# (G3 12-14: Scarlet's Roaming Form Gimmighoul - 1-3 coins each, once a day by the real clock; Scarlet's wander every town and
#  sight, ours sit by each mainland town's Center, and the Ten Sights' two each come on top in Scarlet.)
ROAMERS = []
for _g in ("CABO_POCO", "LOS_PLATOS", "MESAGOZA_WEST", "MESAGOZA_EAST", "MESAGOZA_PLAZA", "ARTAZON", "LEVINCIA", "CORTONDO",
           "CASCARRAFA", "PORTO_MARINADA", "ZAPAPICO", "MEDALI", "MONTENEVERA", "ALFORNADA", "DALIZAPA", "GLASEADO"):
    _hit = [(x, y) for g, x, y in TM_MACHINES if g == _g]
    if not _hit or _g in [r[0] for r in ROAMERS]:
        continue
    _m = _BY_ANY[_g]
    _x, _y = _spot(_m, _hit[0][0] - 3, _hit[0][1] + 2)
    _fl = "pd_roamer_%d" % (len(ROAMERS) + 1)
    _add(_m, _x, _y, {"text": "Gimmighoul", "action": "EVENT", "_look": "mon:999", "no_tag": True,
                      "event": {"world": "paldea_others", "roamer": True, "daily": True, "flag": _fl,
                                "lines": ["(A little Gimmighoul with a coin on its back! It dropped its coins and scurried off!)"],
                                "done": ["(The Gimmighoul isn't here. It'll be back tomorrow, coin and all.)"]}})
    ROAMERS.append((_g, _x, _y))
_x, _y = next((x, y) for g, x, y in TM_MACHINES if g == "ZAPAPICO")
_add(ZP, *_spot(ZP, _x + 6, _y + 4), {"text": "Armor Collector", "action": "EVENT", "_look": "sheet:kx_clerk.png",
                                      "event": {"world": "paldea_others", "swap": True, "gives": ["AUSPICIOUS_ARMOR", "MALICIOUS_ARMOR"]}})
_add(OFFICE, 7, 5, [{"text": "Director Clavell", "action": "EVENT", "_look": "sheet:" + sh,
                     "condition": ["beat_paldea_champion", "not:pd_other_starters"] + INSPECTED + [c],
                     "event": {"world": "paldea_others", "starters": True, "gives": [906, 909, 912]}} for sh, c in CLAVELL])
for _g in OFFICE.get("people", []):   # (a talk of his own that is due comes first: G14)
    for _o in (_g if isinstance(_g, list) else [_g]):
        if isinstance(_o, dict) and _o.get("text") == "Director Clavell" and "beat_paldea_champion" in (_o.get("condition") or []):
            _o["condition"] = list(_o["condition"]) + ["not:world:paldea_teachers:clavell:director"]
for _ids, _who, _post in (((990, 991, 992, 993, 994, 995, 1006, 1008, 1010), _SC, "pd_zero_koraidon"), ((1022, 1023), _SC, "pd_bb_perrin"),
                          ((984, 985, 986, 987, 988, 989, 1005, 1007, 1009), _VI, "pd_zero_koraidon"), ((1020, 1021), _VI, "pd_bb_perrin")):
    for _i, _pid in enumerate(_ids):
        _m = (ZU, ZL, ZD)[_i % 3] if len(_ids) > 2 else ZD
        _at = _crystal_spots(_m, 5, "")[_i // 3 if len(_ids) > 2 else 3 + _i]
        _cr = "ZERO_%d" % _pid
        _add(_m, *_at, {"text": "Strange Tera Crystal", "action": "MAX_RAID", "no_tag": True, "crystal": _cr, "raid": [5, str(_pid)],
                        "condition": ["pd_tera_orb", _post, _who, "world:paldea_raids:" + _cr]})
for _g in ("MESAGOZA_WEST", "MESAGOZA_EAST", "MOSSUI_TOWN", "TERARIUM_PLAZA"):   # (where today's mass outbreaks are: the League's staff
    _x, _y = next((x, y) for g, x, y in TM_MACHINES if g == _g)                  #  beside these Centers; Scarlet marks its map)
    _add(_BY_ANY[_g], _x + 2, _y + 2, {"text": "Outbreak News", "action": "EVENT", "_look": "sheet:kx_clerk.png",
                                       "event": {"swarm_news": "PALDEA", "lines": []}})
# The 7-star crystal (G10 12-15): Scarlet's weekly "Unrivaled" event raids on one black crystal of ours by Mesagoza West's
# Pokemon Center, once you're Champion (src/world/paldea_seven.py; route_encounters reads "seven").
_x7, _y7 = next((x, y) for g, x, y in TM_MACHINES if g == "MESAGOZA_WEST")
_add(MW, *_spot(MW, _x7 + 5, _y7 + 3), {"text": "Black Tera Crystal", "action": "MAX_RAID", "no_tag": True, "crystal": "SEVEN_STAR",
                                         "seven": True,
                                         "condition": ["pd_tera_orb", "beat_paldea_champion", "world:paldea_raids:SEVEN_STAR"]})


# ---- F11b (paldea-2 12-12): Snacksworth inside Blueberry's front doors once the Indigo Disk's story is told (the file stands
# him there: s2_sub_012, tr1820_sweets), and the legends his treats call, each at its own spot in Scarlet's file (src/world/
# paldea_snacks.py has the table). In place of the menu-era Terarium's "Snacksworth" buttons.
from src.world import paldea_snacks as _snk   # noqa: E402
_add(BB_HALL, *_spot(BB_HALL, 62, 37), {"text": "Snacksworth", "action": "EVENT", "_look": "sheet:g5_snacksworth.png",   # (a man in
                                        "condition": ["pd_ud_done"], "event": {"world": "paldea_snacks", "lines": []}})   # a coat: stand-in)
SNACK_AT = {}
for _key, _pid, _nm, _lv, _who, _g, (_x, _y), _where, _tera, _moves in _snk.LEGENDS:
    _m = RF if _g == "LEAGUE_ROOF" else _BY_ANY[_g]
    _sea = 0 <= _y < len(_m["art"]) and 0 <= _x < len(_m["art"][0]) and _m["art"][_y][_x] == "o"   # (12-15, Scarlet's sea level:
    SNACK_AT[_key] = _at = (_x, _y) if _sea else _spot(_m, _x, _y)   #  Lugia, Kyogre and Latias wait out on the water, surfed to)
    assert abs(_at[0] - _x) + abs(_at[1] - _y) <= 6, (_key, _at)
    _o = _legend(_nm, _pid, _lv, _snk.flag(_key), ["(%s came for the treat! It turns to face you...)" % _nm],
                 cond=["pd_ud_done", "world:paldea_snacks:" + _key], moves=_moves)
    _o["event"]["legend"].update({"tera": _tera, "no_shiny": True})
    if _sea:
        _wet(_m, *_at)
        _at_desk(_m, *_at, _o)
    else:
        _add(_m, *_at, _o)


_KITAKAMI = set(K1_KEYS.values())
for _k, _m in MAPS.items():
    _ACADEMY_ON[0] = _k not in _KITAKAMI
    _b2_pass(_m)
_ACADEMY_ON[0] = True
# Trainer battle pictures (F7, 12-12; Jordan's pick): every class Showdown drew for Gen 9 wears its sprite (paldea_looks.py;
# dev/builders/paldea_portraits.py fetches them). Last, so it has the final word over the classes' older stand-ins above.
import importlib.util as _ilu   # noqa: E402  (paldea_looks.py beside this file, however this one's loaded)
_spec = _ilu.spec_from_file_location("paldea_looks", os.path.join(os.path.dirname(os.path.abspath(__file__)), "paldea_looks.py"))
_looks = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(_looks)
_looks.portraits(MAPS)
# Sign-off 11 (Jordan 12-15): the Black Fog haunts the fog of Dalizapa Passage (src/world/black_fog.py).
_add(DZ, *_spot(DZ, 293, 98), {"text": "The Black Fog", "action": "EVENT", "color": "PURPLE", "_look": "mon:93:black_fog",
                              "condition": ["world:black_fog:dalizapa"], "event": {"world": "walked_legend", "lines": [
                                  "The air turns ice-cold. Black fog pours through the passage...",
                                  "Two huge eyes open in the mist. A giant Haunter rises: the Black Fog!",
                                  "Long ago people worshipped it as a god. It feeds on dreams. Don't let it get yours!"],
                                  "legend": {"id": 10501, "name": "Black Fog", "level": 50, "victory_flag": "black_fog_banished_dalizapa",
                                             "fog": "dalizapa", "no_catch": True, "won": [
                                                 "The Black Fog is too proud to ever be caught.",
                                                 "It Self-Destructs in a burst of black mist... and is gone.",
                                                 "But a cold whisper lingers: it will rise again in another haunted place."],
                                             "rewards": {"balls": 10, "RARE_CANDY": 3}}}})
# Sign-off 13 (Jordan 12-15): Scarlet's 110 fixed wild Tera Pokemon, each on its own spot of the file, back every midnight, and
# the Terarium's twelve Stellar crystals after The Indigo Disk (paldea_tera.json; src/world/paldea_tera.py).
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "paldea_tera.json"), encoding="utf-8") as _f:
    _TERA = json.load(_f)
_TERA_IN = {"t_su1_area04_08": "ONIS_MAW", "area06_05": "ALFORNADA_CAVERN", "area06_06": "ALFORNADA_CAVERN", "area06_14": "SOUTH_SIX",
            "t_su2_area04_32": "CHARGESTONE_CAVERN", "t_su2_area04_34": "CHARGESTONE_CAVERN", "t_su2_area02_33": "TORCHLIT_LABYRINTH",
            "t_su2_area02_27": "COASTAL_BIOME", "area17_23": "DALIZAPA"}   # (two maps over one another there: Bulbapedia's place)
_TERA_FORM = {128: 2057, 89: 2016, 75: 2013}   # (Combat Breed Tauros, Alolan Muk and Graveler: our numbers)
_T3_KEYS = ("SAVANNA_BIOME", "COASTAL_BIOME", "CANYON_BIOME", "POLAR_BIOME", "CHARGESTONE_CAVERN", "TORCHLIT_LABYRINTH")
TERA_AT = {}   # spot -> (geo name, x, y, how far from the file's own spot)
_TERA_CAN = {}


def _tera_place(key, at):
    """The file's spot on our maps: the one whose reachable ground (or, for one that swims, water) is nearest."""
    mons = [k for k in _BY_ANY if (k in _T3_KEYS if ("su2" in key or key.startswith("stellar")) else k in K1 if "su1" in key else k not in K1 and k not in T3)]
    best = None
    for g in [_TERA_IN[key]] if key in _TERA_IN else mons:
        geo, m = GEO[g], _BY_ANY[g]
        if not geo.get("origin") or not (geo.get("outdoor") or key in _TERA_IN) or "ZERO" in g:
            continue
        x, y = int((at[0] - geo["origin"][0]) / geo["tile_m"]), int((geo["origin"][1] + at[2]) / geo["tile_m"])
        if not (-20 <= x < len(m["art"][0]) + 20 and -20 <= y < len(m["art"]) + 20):
            continue
        if g not in _TERA_CAN:
            _TERA_CAN[g] = _walked(m, OPEN + "/o$2")
        near = [(abs(a - x) + abs(b - y), b, a) for b in range(max(0, y - 40), min(len(m["art"]), y + 41))
                for a in range(max(0, x - 40), min(len(m["art"][0]), x + 41)) if (a, b) in _TERA_CAN[g] and m["art"][b][a] in OPEN + "o"]
        if near and (best is None or min(near)[0] < best[0]):
            d, b, a = min(near)
            best = (d, g, a, b)
    assert best, key
    return best


def _tera_one(key, e, cond, spot=None):
    t = {"key": spot or key, "id": _TERA_FORM.get(e["id"], e["id"]) if e.get("form") else e["id"], "level": e["level"], "tera": e["tera"]}
    if e["moves"]:
        t["moves"] = e["moves"]
    return {"text": "Tera Pokemon", "action": "EVENT", "_look": "mon:%d" % t["id"], "no_tag": True, "condition": cond,
            "event": {"world": "paldea_tera", "tera": t}}


for _key, _e in _TERA["spots"].items():
    _d, _g, _x, _y = _tera_place(_key, _e["at"])
    TERA_AT[_key] = (_g, _x, _y, _d)
    _wet(_BY_ANY[_g], _x, _y)
    _at_desk(_BY_ANY[_g], _x, _y, _tera_one(_key, _e, ["world:paldea_tera:" + _key]))
for _key, _e in _TERA["stellar"].items():
    _key = "stellar_" + _key
    _d, _g, _x, _y = _tera_place(_key, _e["at"])
    TERA_AT[_key] = (_g, _x, _y, _d)
    _wet(_BY_ANY[_g], _x, _y)
    _at_desk(_BY_ANY[_g], _x, _y, [_tera_one(_key, _o, ["pd_ud_done", "world:paldea_tera:%s:%d/%d" % (_key, _i, len(_e["mons"]))])
                                   for _i, _o in enumerate(_e["mons"])])
# G8 (12-15): where a picnic can be set up, as in Scarlet - out in the fields (zones a_w, a_r, and Kitakami's a_su), not
# in towns or Team Star's bases (src/world/paldea_picnic.py). Each map's geo entry by its 3D picture, P_<name>.png.
_NO_PICNIC = ("MOSSUI_TOWN", "KITAKAMI_HALL", "LEAGUE", "LEAGUE_ROOF")   # (the League: its grounds, a building's)
for _m in MAPS.values():
    _pn = os.path.basename(str(((_m.get("roofs") or {}).get("_picture") or {}).get("f") or ""))[2:-4]
    _gz = str((GEO.get(_pn) or {}).get("zone") or "")
    if _gz.startswith(("a_w", "a_r", "a_su")) and not _pn.endswith("_BASE") and _pn not in _NO_PICNIC and (GEO.get(_pn) or {}).get("outdoor"):
        _m["picnic"] = True
# 12-17: the rooms' and the Dalizapa Passage's walk grids ran on a little past the floor the game draws (behind a shelf, under
# a wall, off a cave ledge's rim: you stood on black). Those tiles are shut where the ground still joins up without them.


def _named_tiles(v, got):
    """Every [x, y] and "x,y" written anywhere in a map (crossings, scenes, people): never shut."""
    if isinstance(v, dict):
        for k, q in v.items():
            if isinstance(k, str) and k.count(",") == 1 and k.replace(",", "").isdigit():
                got.add(tuple(int(n) for n in k.split(",")))
            _named_tiles(q, got)
    elif isinstance(v, (list, tuple)):
        if len(v) >= 2 and all(isinstance(q, int) for q in v[:3]):
            got.add(tuple(v[:2]))
            got.add(tuple(v[-2:]))
        else:
            for q in v:
                _named_tiles(q, got)
    return got


_SHUT_AIR = {}
_to_dz = {tuple(_t) for _m in MAPS.values() for _s, _t in (_m.get("edge_to") or {}).items()}   # (wherever another map sets you down)
for _m in MAPS.values():
    for _rm in [*(_m.get("rooms") or {}).values()] + ([_m] if _m is DZ else []):
        _pn = os.path.basename(str(((_rm.get("roofs") or {}).get("_picture") or {}).get("f") or ""))[2:-4]
        if _pn not in GEO or not isinstance(_rm["art"][0], list) or len(_rm["art"]) != len(GEO[_pn]["rows"]):
            continue
        if _pn == "LEAGUE_ELITE":   # (the hall's corners past its walls)
            _shut_outside(_pn, _rm, [(_x, _y) for _y in range(98) for _x in range(21, 27)])   # (the doorways' sills stay)
        _SHUT_AIR[_pn] = _shut_air(_pn, _rm, _named_tiles({k: v for k, v in _rm.items() if k != "art"}, set()) | (_to_dz if _rm is DZ else set()), bare=_rm is not DZ)
for _m in MAPS.values():
    _m["art"] = ["".join(r) for r in _m["art"]]
    for _rm in (_m.get("rooms") or {}).values():
        _rm["art"] = ["".join(r) for r in _rm["art"]]


if __name__ == "__main__":
    print("gates opened", GATES_OPENED)
    print("Underdepths: levels", UD_LEVELS, "joins", UD_JOINED, "pits", len(UD_PITS), "gated", UD_GATED)
    print("Stellar Pokemon:", UD_STELLAR_AT)
    print("shut, nothing drawn there (found, shut):", {k: v for k, v in sorted(_SHUT_AIR.items()) if v[0]}, "houses", HOUSE_IN, "Underdepths", UD_DARK)
    print("wild Tera over 8 tiles from the file's spot:", {k: v for k, v in TERA_AT.items() if v[3] > 8})
    print("wild Tera by map:", sorted((v[0], k) for k, v in TERA_AT.items()))
    for (a, b), n in sorted(SEAMS.items()):
        print("%s -> %s: %d tiles" % (a, b, n))
