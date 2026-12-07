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
KEYS = {"POCO_PATH": "PALDEA_ROUTE_1", "AREA_ONE_ROAD": "PALDEA_AREA_ONE_ROAD",
        "AREA_ONE_NORTH": "PALDEA_AREA_ONE_NORTH", "MESAGOZA_PLAZA": "PALDEA_MESAGOZA",
        "MESAGOZA_WEST": "PALDEA_MESAGOZA_WEST", "MESAGOZA_EAST": "PALDEA_MESAGOZA_EAST",
        "ACADEMY": "PALDEA_ACADEMY"}   # (geo key -> map key; Mesagoza and the Academy new keys too, 12-07: the menu-era
#  MESAGOZA / NARANJA_ACADEMY hold the menu story and the League - region-paldea's to fold in)
OUTSIDE = ("CABO_POCO", "POCO_PATH", "INLET_GROTTO", "LOS_PLATOS", "AREA_ONE_ROAD", "AREA_ONE_NORTH",
           "ACADEMY", "MESAGOZA_PLAZA", "MESAGOZA_WEST", "MESAGOZA_EAST")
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
MW = _base("MESAGOZA_WEST")
ME = _base("MESAGOZA_EAST")
AC = _base("ACADEMY")

# The Academy: its door leads into the Entrance Hall; the other rooms are reached as in Scarlet, by the academy's map
# (Bulbapedia's walkthrough part 3: "approach the doorway ... to access a fast-travel map of the school"): a map board
# by each room's way in, a lift panel (common.py's "lift") listing the others; Entrance Hall's front doors lead out.
ACADEMY_DOOR = _door_of("ACADEMY", "ACADEMY_ENTRANCE")
_door(AC, *ACADEMY_DOOR, "house", "entrance", iter(LETTERS))
AC["labels"] = {"house": "ACADEMY"}
ACADEMY_ROOMS = [("entrance", "ACADEMY_ENTRANCE", "Entrance Hall"), ("homeroom", "ACADEMY_CLASS_1A", "Homeroom (Class 1-A)"),
                 ("director", "ACADEMY_DIRECTOR", "Director's Office"), ("dorm", "ACADEMY_DORM", "Your Dorm Room"),
                 ("cafeteria", "ACADEMY_CAFE", "Cafeteria"), ("store", "ACADEMY_SHOP", "School Store"),
                 ("schoolyard", "ACADEMY_GROUNDS", "Schoolyard")]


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
    _k = _map_board(_rm, _entry(_gk))
    _rm["signs"] = [["THE ACADEMY'S MAP", "Pick a room to go to."]]
    _rm["sign_events"] = {_k: {"text": "Academy map", "action": "EVENT", "event": {"lift": _lift, "ask": "WHERE TO?"}}}
    if _gk != "ACADEMY_ENTRANCE":   # (reached by the map alone: its way in is where you stand, and leave by the map)
        _rm["landings"] = [list(_entry(_gk))]
    AC["rooms"][_rk] = _rm

SEAMS = _seams({"CABO_POCO": CP, "POCO_PATH": PP, "INLET_GROTTO": IG, "AREA_ONE_ROAD": AR, "LOS_PLATOS": LP,
                "AREA_ONE_NORTH": AN, "ACADEMY": AC, "MESAGOZA_PLAZA": MZ, "MESAGOZA_WEST": MW, "MESAGOZA_EAST": ME})


# ================================================================================================================ story
# Scarlet / Violet's opening in our words (Bulbapedia's walkthrough parts 1-2; ROADMAP_PALDEA, Pilot plan). People stand
# where the file stands them for that story event (paldea_geo.json "people", event numbers in brackets). Flags pd_*;
# events src/world/story_events.py (paldea_*); Paldea's own pieces src/world/paldea_story.py. Sheets: pd_*.png
# (dev/builders/paldea_people.py, Jordan's sheets named by him 12-06). Mum is every region's Mom (pm_mom.png).
STARTED = "received_starter_paldea"
MUM = "sheet:pm_mom.png"
NEMONA, ARVEN = "sheet:pd_nemona.png", "sheet:pd_arven.png"
NURSE, CLERK = "sheet:kx_nurse.png", "sheet:kx_clerk.png"
BALL = "sheet:b2_item_ball.png"
SIDES = (("scarlet", "world:paldea_story:scarlet"), ("violet", "world:paldea_story:violet"))


def _open(m):
    return [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c in OPEN]


def _spot(m, x, y):
    """(x, y), or the nearest open tile."""
    if 0 <= y < len(m["art"]) and 0 <= x < len(m["art"][0]) and m["art"][y][x] in OPEN:
        return x, y
    return min(_open(m), key=lambda t: abs(t[0] - x) + abs(t[1] - y))


def _add(m, x, y, opt):
    """Someone on the map at (x, y) (or the nearest open tile), slotted in the reading order the walker pairs them by."""
    x, y = _spot(m, x, y)
    ns = sorted((b, a) for b, r in enumerate(m["art"]) for a, c in enumerate(r) if c == "N")
    m["art"][y][x] = "N"
    m["people"].insert(sum(1 for t in ns if t < (y, x)), opt)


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
                  "event": json.loads(json.dumps(__import__("src.world.story_events", fromlist=["EVENTS"]).EVENTS["paldea_lechonk"]))})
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
    _say("Nemona", "Nemona: Mesagoza's up the road - the Academy's right at the top of the town! (Batch 1.)",
         _look=NEMONA, condition=["pd_lp"]),
])

# Mesagoza's two Centers (W, E): outdoor counters as in Scarlet (no inside), the file's own counter spots
for _m, _g in ((MW, "MESAGOZA_WEST"), (ME, "MESAGOZA_EAST")):
    _pts = {p["name"]: (p["x"], p["y"]) for p in GEO[_g]["points"] if p["kind"] == "counter"}
    _heal = _pts["pos_talk_kaifuku_1"]
    _shop = next(_pts[k] for k in ("pos_talk_shop_1", "pos_talk_shop") if _pts[k] != _heal)
    _add(_m, *_heal, {"text": "Pokemon Center", "action": "HEAL", "_look": NURSE})
    _add(_m, *_shop, {"text": "Shop", "action": "SHOP", "_look": CLERK})

# ---- Batch 1 content (paldea-2)
# Scarlet's own trainers, item balls and hidden items, from paldea_content.json (kanto_handoff/paldea_rom_tools/
# paldea_content.py: the world_trainer / world_item / c01_item scenes, trdata, common/trmsg and the hidden-item stream).
# Scarlet's trainers battle only when talked to (no eye contact - Elian says so), so these are talk-to battles that
# stand facing as in the file. Prize money is the engine's class rate (the file's own rates are in the json).
_CONTENT = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "paldea_content.json"),
                          encoding="utf-8"))
_BY_GEO = {"INLET_GROTTO": IG, "AREA_ONE_ROAD": AR, "LOS_PLATOS": LP, "AREA_ONE_NORTH": AN, "MESAGOZA_PLAZA": MZ,
           "MESAGOZA_WEST": MW, "MESAGOZA_EAST": ME, "ACADEMY": AC}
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
    _ball(_BY_GEO[_b["map"]], _b["x"], _b["y"], _b["flag"], _gift, _nm.replace("é", "e"))
for _h in _CONTENT["hidden"]:
    _m = _BY_GEO[_h["map"]]
    _m.setdefault("hidden", {})["%d,%d" % _spot(_m, _h["x"], _h["y"])] = _h["item"]

for _m in (CP, PP, IG, AR, LP, AN):   # (the steep faces, "/": climbed on the ride once it can - hms.RIDE_FLAGS PALDEA)
    _m["rock_climb"] = True
MAPS = {"CABO_POCO": CP, "PALDEA_ROUTE_1": PP, "INLET_GROTTO": IG, "PALDEA_AREA_ONE_ROAD": AR, "LOS_PLATOS": LP,
        "PALDEA_AREA_ONE_NORTH": AN, "PALDEA_MESAGOZA": MZ, "PALDEA_MESAGOZA_WEST": MW, "PALDEA_MESAGOZA_EAST": ME,
        "PALDEA_ACADEMY": AC}
for _m in MAPS.values():
    _m["art"] = ["".join(r) for r in _m["art"]]
    for _rm in (_m.get("rooms") or {}).values():
        _rm["art"] = ["".join(r) for r in _rm["art"]]

if __name__ == "__main__":
    for (a, b), n in sorted(SEAMS.items()):
        print("%s -> %s: %d tiles" % (a, b, n))
