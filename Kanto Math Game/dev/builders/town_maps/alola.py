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


def route(key, people, exits=None, trainers=None, **more):
    """A route, walked on the route maps (dungeon.py): exits {warp id: (char, area)} as town(); trainers later."""
    g = _geo(key)
    rows, ppl = _place(g, people)
    out = {}
    for d in g["doors"]:
        if d["id"] in (exits or {}):
            ch, area = exits[d["id"]]
            rows[d["y"]][d["x"]] = ch
            out[ch] = area
    m = {"art": ["".join(r) for r in rows], "exits": out, "roofs": _picture(g), "signs": [], "people": ppl, "edge_to": {}}
    m.update(more)
    return m


def _link(a_key, a, b_key, b):
    """Join two maps that meet in the file's world (one's crop ends where the other's begins): every tile on the line
    open on both sides becomes a way across ("v" / "^" for a south / north edge, "<" / ">" west / east), with edge_to
    naming the tile you step onto."""
    ga, gb = GEO[a_key], GEO[b_key]
    ra, rb = [list(r) for r in a["art"]], [list(r) for r in b["art"]]
    (ax, az), (bx, bz) = ga["origin"], gb["origin"]
    if az + ga["h"] == bz:        # a above b
        pairs = [((x, ga["h"] - 1), (x + ax - bx, 0), "v", "^") for x in range(ga["w"])]
    elif bz + gb["h"] == az:      # b above a
        pairs = [((x, 0), (x + ax - bx, gb["h"] - 1), "^", "v") for x in range(ga["w"])]
    elif ax + ga["w"] == bx:      # a west of b
        pairs = [((ga["w"] - 1, y), (0, y + az - bz), ">", "<") for y in range(ga["h"])]
    else:                         # b west of a
        pairs = [((0, y), (gb["w"] - 1, y + az - bz), "<", ">") for y in range(ga["h"])]
    n = 0
    for (x1, y1), (x2, y2), ca, cb in pairs:
        if not (0 <= x2 < gb["w"] and 0 <= y2 < gb["h"]):
            continue
        if ra[y1][x1] in '.",s' and rb[y2][x2] in '.",s':
            ra[y1][x1], rb[y2][x2] = ca, cb
            a["edge_to"]["%d,%d" % (x1, y1)] = [x2, y2]
            b["edge_to"]["%d,%d" % (x2, y2)] = [x1, y1]
            n += 1
    if n:
        a["exits"][ca], b["exits"][cb] = b_key, a_key
    a["art"], b["art"] = ["".join(r) for r in ra], ["".join(r) for r in rb]
    return n


def _edge(m, side, area):
    """The map's open tiles on one side (a crop's edge where the next place is still a menu): a way out to area."""
    rows = [list(r) for r in m["art"]]
    ch = {"w": "<", "e": ">", "n": "^", "s": "v"}[side]
    H, W = len(rows), len(rows[0])
    cells = ([(0, y) for y in range(H)] if side == "w" else [(W - 1, y) for y in range(H)] if side == "e" else
             [(x, 0) for x in range(W)] if side == "n" else [(x, H - 1) for x in range(W)])
    for x, y in cells:
        if rows[y][x] in '.",s':
            rows[y][x] = ch
    m["exits"][ch] = area
    m["art"] = ["".join(r) for r in rows]


# ------------------------------------------------------------------------------------------------------------ Iki Town
# Ultra Moon world 1 (its own ground: the plaza, the stage, Hala's house, three houses on the terrace below), crop
# 128,84 .. 208,164. Warps: 301 north (Mahalo Trail), 302 / 307 south (Route 1), 303 / 304 / 305 the houses, 306
# Hala's house. The pilot's first step: the town walks; rooms, people and the opening come next (ROADMAP pilot).
IKI_TOWN = town("IKI_TOWN", {}, {}, {}, split=True)   # (split: its east trail is reached from Route 1, as in the game)

# ------------------------------------------------------------------------------------------------------------- Route 1
# Ultra Moon world 0 (Melemele's big world: Route 1, the Hau'oli outskirts, the beach), crop 160,135 .. 300,235: from
# Iki Town's south gate to your house and Kukui's lab by the sea. Zones 0 (the outskirts) and 3 (the north). Hau'oli
# City is still a menu: the road west leads to it.
ALOLA_ROUTE_1 = route("ALOLA_ROUTE_1", {})
_link("IKI_TOWN", IKI_TOWN, "ALOLA_ROUTE_1", ALOLA_ROUTE_1)

MAPS = {"IKI_TOWN": IKI_TOWN, "ALOLA_ROUTE_1": ALOLA_ROUTE_1}


# ===================================================================================================== batch 1 (alola-ahead)
# The Trainers' School (Route 1's own yard + its building), Route 1's Pokemon Center, Hau'oli City with its rooms.
# Ultra Moon: Route 1 is field set 0 (zone 0's warps 303 -> 77 the Center, 305 -> 62 the school's hall), Hau'oli City
# field set 3 (zone 13 the shopping district, 14 the marina); each room its own field set (alola_import PLACES, by zone).
# Warps lead by zone ("dest", smevents): a room's way out is its warp back to the outdoor zone; its other warps lead to
# the rooms named in links {warp id: room key}.
_LINK_CH = "^<>ghijkqr"


def _room(key, people, outside, links=None, signs=(), **more):
    """A room (alola_geo key): its warp(s) back to the outdoor zone (smevents "dest" = outside) are "v" -> OUT below the
    door it was entered by (set when the town is built: _rooms_out), its warps named in links {warp id: room key} lead
    to those rooms; a warp neither names stays shut."""
    g = _geo(key)
    rows, ppl = _place(g, people)
    exits, chars = {}, iter(_LINK_CH)
    for d in g["doors"]:
        if d.get("dest") == outside:
            ch, tgt = "v", "OUT:?"
        elif links and d["id"] in links:
            tgt = "ROOM:" + links[d["id"]]
            ch = next((c for c, t in exits.items() if t == tgt), None) or next(chars)
        else:
            continue
        rows[d["y"]][d["x"]] = ch
        exits[ch] = tgt
    m = {"theme": "room", "art": ["".join(r) for r in rows], "exits": exits, "buildings": {}, "roofs": _picture(g),
         "people": ppl, "signs": list(signs)}
    m.update(more)
    return m


def _rooms_out(m, door_of):
    """Each room's "OUT:?" -> "OUT:x,y", the outdoor map's door tile it was entered by (door_of {room: (x, y)}; an
    upstairs room has no OUT of its own)."""
    for name, (x, y) in door_of.items():
        r = m["rooms"][name]
        r["exits"] = {c: ("OUT:%d,%d" % (x, y) if t == "OUT:?" else t) for c, t in r["exits"].items()}


def _route_door(m, key, warp, name):
    """A route's door into one of its rooms (dungeon.with_rooms): warp's tile in the route's geo becomes "D"."""
    d = next(d for d in GEO[key]["doors"] if d["id"] == warp)
    rows = [list(r) for r in m["art"]]
    rows[d["y"]][d["x"]] = "D"
    m["art"] = ["".join(r) for r in rows]
    m.setdefault("inside", {})["%d,%d" % (d["x"], d["y"])] = name
    m.setdefault("rooms", {})
    return d["x"], d["y"]


_CENTER = {1: {"text": "Nurse", "action": "HEAL", "_look": "sheet:al_nurse.png"},
           8: {"text": "Shop", "action": "SHOP"}, 9: {"text": "Shop ", "action": "SHOP"}}   # (Ultra Moon's Center: the
#  nurse is person 1, script 66; the two Mart clerks 8 / 9, script 64 - the same in Route 1's and Hau'oli's)

# ---------------------------------------------------------------------- Route 1: the Trainers' School + the Pokemon Center
# The school's hall (zone 62) <- Route 1 door 305; its warps 302 / 303 into the west hall (55): classroom 58 off it, the
# stairs (55's 304) up to the 2F hall (56): classrooms 59 and 60, the east wing (57) and classroom 61 off that.
ALOLA_ROUTE_1["rooms"] = {
    "school": _room("ALOLA_SCHOOL_62", {}, 0, {302: "school_hall", 303: "school_hall"}),
    "school_hall": _room("ALOLA_SCHOOL_55", {}, None, {301: "school", 302: "school", 303: "school_58",
                                                         304: "school_2f"}),
    "school_58": _room("ALOLA_SCHOOL_58", {}, None, {301: "school_hall"}),
    "school_2f": _room("ALOLA_SCHOOL_56", {}, None, {301: "school_hall", 302: "school_60", 303: "school_59",
                                                       304: "school_2f_east"}),
    "school_59": _room("ALOLA_SCHOOL_59", {}, None, {301: "school_2f"}),
    "school_60": _room("ALOLA_SCHOOL_60", {}, None, {301: "school_2f"}),
    "school_2f_east": _room("ALOLA_SCHOOL_57", {}, None, {301: "school_2f", 302: "school_61"}),
    "school_61": _room("ALOLA_SCHOOL_61", {}, None, {301: "school_2f_east"}),
    "center": _room("ALOLA_R1_ROOM_77", _CENTER, 0),
}
_rooms_out(ALOLA_ROUTE_1, {"school": _route_door(ALOLA_ROUTE_1, "ALOLA_ROUTE_1", 305, "school"),
                           "center": _route_door(ALOLA_ROUTE_1, "ALOLA_ROUTE_1", 303, "center")})

# ------------------------------------------------------------------------------------------------------------ Hau'oli City
# Ultra Moon field set 3, crop 45,145 .. 160,250: the shopping district (zone 13) and the marina's pier (14). Route 1 (its
# zone 12 beachfront included) meets it on world column 160. Doors by zone: 306 -> 48 the Tourist Bureau, 307 -> 66 the
# apparel shop, 308 -> 67 the salon, 309 -> 63 the shopping mall (64 / 65 upstairs; closed this early: not opened),
# 310 -> 78 the Pokemon Center, 311 -> 71 City Hall, 312 -> 74 the malasada shop, 303 -> 70 the police station,
# 304 -> 51 Ilima's house (52 upstairs, 53 his room), 305 -> 75 the Alola Photo Club (left out, questions/ALOLA.md 6),
# 313 -> 68 the ferry terminal (the ferry not running yet). 302 north: Route 2 (zone 7; a menu till batch 2).
HAUOLI_CITY = town("HAUOLI_CITY", {}, {
    306: ("house", "tourist_bureau"), 307: ("house", "boutique"), 308: ("house", "salon"), 310: ("center", "center"),
    311: ("house", "city_hall"), 312: ("house", "malasada"), 303: ("house", "police"), 304: ("house", "ilima"),
    313: ("house", "marina"),
}, {
    "tourist_bureau": _room("HAUOLI_ROOM_48", {}, 13),
    "boutique": _room("HAUOLI_ROOM_66", {}, 13),
    "salon": _room("HAUOLI_ROOM_67", {}, 13),
    "center": _room("HAUOLI_ROOM_78", _CENTER, 13),
    "city_hall": _room("HAUOLI_ROOM_71", {}, 13),
    "malasada": _room("HAUOLI_ROOM_74", {}, 13),
    "police": _room("HAUOLI_ROOM_70", {}, 13),
    "ilima": _room("HAUOLI_ROOM_51", {}, 13, {302: "ilima_2f"}),
    "ilima_2f": _room("HAUOLI_ROOM_52", {}, None, {303: "ilima", 304: "ilima_room"}),
    "ilima_room": _room("HAUOLI_ROOM_53", {}, None, {305: "ilima_2f"}),
    "marina": _room("HAUOLI_ROOM_68", {}, 14),
}, exits={302: ("^", "ALOLA_ROUTE_2")})
_rooms_out(HAUOLI_CITY, {r: tuple(int(v) for v in xy.split(",")) for xy, r in HAUOLI_CITY["inside"].items()})


def _link_near(a_key, a, b_key, b, reach=4):
    """_link for a west / east seam where the two field sets' walls don't meet tile for tile (each set's walls are cut
    round its own zone: Hau'oli's set 3 and Route 1's set 0 across the diagonal beachfront road): every open tile on
    a's east edge leads to the nearest open tile on b's west edge within reach rows, and back the same way."""
    ga, gb = GEO[a_key], GEO[b_key]
    assert ga["origin"][0] + ga["w"] == gb["origin"][0], "a must be west of b"
    dz = ga["origin"][1] - gb["origin"][1]
    ra, rb = [list(r) for r in a["art"]], [list(r) for r in b["art"]]
    ok = '.",s'
    ea = [y for y in range(ga["h"]) if ra[y][ga["w"] - 1] in ok]
    eb = [y for y in range(gb["h"]) if rb[y][0] in ok]
    n = 0
    for src, dst, sx_, dx_, ch, own, other, off in ((ea, eb, ga["w"] - 1, 0, ">", a, b, dz), (eb, ea, 0, ga["w"] - 1, "<", b, a, -dz)):
        for y in src:
            near = min(dst, key=lambda v: abs(v - (y + off)), default=None)
            if near is None or abs(near - (y + off)) > reach:
                continue
            (ra if own is a else rb)[y][sx_] = ch
            own["edge_to"]["%d,%d" % (sx_, y)] = [dx_, near]
            n += 1
    if n:
        a["exits"][">"], b["exits"]["<"] = b_key, a_key
    a["art"], b["art"] = ["".join(r) for r in ra], ["".join(r) for r in rb]
    return n


_link_near("HAUOLI_CITY", HAUOLI_CITY, "ALOLA_ROUTE_1", ALOLA_ROUTE_1)
MAPS["HAUOLI_CITY"] = HAUOLI_CITY

# (Last, once every map is in MAPS - open tiles over gaps in the file's 3D scene (crop edges, ground another world holds):
#  live3d's covers() would fall back to flat tiles. Listed from the game's own Scene.holes(), alola_holes.json.)
for _k, _tiles in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "alola_holes.json"),
                                 encoding="utf-8"))["holes"].items():
    _m = MAPS[_k]
    _rows = [list(r) for r in _m["art"]]
    for _x, _y in _tiles:
        if _rows[_y][_x] in '."s<>^v':
            if _rows[_y][_x] in "<>^v":
                _m.get("edge_to", {}).pop("%d,%d" % (_x, _y), None)
            _rows[_y][_x] = "c"
    _m["art"] = ["".join(r) for r in _rows]
