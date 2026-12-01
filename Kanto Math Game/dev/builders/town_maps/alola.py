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


def _doors(g, rows, doors, exits):
    """Ways out at the file's warps: exits {warp id: (char, area)}; doors {warp id: (kind, room)} -> a one-row building
    round its door tile ("D") whose inside is that room. Returns exits, buildings, inside."""
    out, buildings, inside = {}, {}, {}
    letters = iter(LETTERS)
    for d in g["doors"]:
        x, y = d["x"], d["y"]
        if d["id"] in (exits or {}):
            ch, area = exits[d["id"]]
            rows[y][x] = ch
            out[ch] = area
            continue
        if d["id"] not in (doors or {}) or "%d,%d" % (x, y) in inside:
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
    return out, buildings, inside


def room(key, people, out, links=None, extra_people=(), signs=(), scenes=None):
    """A building's room (the file's own interior zone): out (warp id in the room, "OUT:x,y" of the outside door it
    pairs with) - its way back out; links {warp id: (char, "ROOM:name")}: its warps to other rooms of the building."""
    g = _geo(key)
    rows, ppl = _place(g, people, extra_people)
    exits = {}
    for d in g["doors"]:
        if d["id"] == out[0]:
            ch, tgt = "v", out[1]
        elif links and d["id"] in links:
            ch, tgt = links[d["id"]]
        else:
            continue
        rows[d["y"]][d["x"]] = ch
        exits[ch] = tgt
    m = {"theme": "room", "art": ["".join(r) for r in rows], "exits": exits, "buildings": {}, "roofs": _picture(g),
         "people": ppl, "signs": list(signs)}
    if scenes:
        m["scenes"] = scenes
    return m


def _out(town_key, warp):
    """"OUT:x,y": the town's door tile for warp id (you come out beside it)."""
    d = next(d for d in GEO[town_key]["doors"] if d["id"] == warp)
    return "OUT:%d,%d" % (d["x"], d["y"])


def town(key, people, doors, rooms, exits=None, extra_people=(), signs=(), **more):
    """A town: each door warp named in doors {warp id: (kind, room)} becomes a one-row building round its door;
    exits {warp id: (char, area)}: a warp that leads to another place (the edge of town)."""
    g = _geo(key)
    rows, ppl = _place(g, people, extra_people)
    out, buildings, inside = _doors(g, rows, doors, exits)
    m = {"art": ["".join(r) for r in rows], "exits": out, "buildings": buildings, "roofs": _picture(g),
         "signs": list(signs), "people": ppl, "rooms": rooms, "inside": inside, "edge_to": {}}
    m.update(more)
    return m


def route(key, people, exits=None, doors=None, rooms=None, trainers=None, **more):
    """A route, walked on the route maps (dungeon.py): exits / doors as town() (routes take rooms too: dungeon.py
    with_rooms); trainers later."""
    g = _geo(key)
    rows, ppl = _place(g, people)
    out, buildings, inside = _doors(g, rows, doors, exits)
    m = {"art": ["".join(r) for r in rows], "exits": out, "roofs": _picture(g), "signs": [], "people": ppl, "edge_to": {}}
    if rooms:
        m.update(buildings=buildings, rooms=rooms, inside=inside)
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


# ---------------------------------------------------------------------------------------------- the opening (USUM, 11-30)
# Bulbapedia's USUM walkthrough part 1, in our words: Mom sends you out; on the outskirts' hill a Yungoos jumps out and
# three Pokemon chase it off; Kukui lets you pick one; Hau battles you at Iki Town's stairs; the kahuna is away, so up
# Mahalo Trail: Lillie, Nebby and the Spearow on Plank Bridge, the fall, Tapu Koko, the Sparkling Stone; back in Iki
# Town Hala comes home, Kukui gives the Pokedex; home to Mom. Flags sm_*; story events src/world/story_events.py.
MOM, KUKUI, HAU, HALA, LILLIE = "pm_mom.png", "al_kukui.png", "al_hau.png", "al_hala.png", "al_lillie.png"
STARTED = "received_starter_alola"
HOME_MOM = [
    _say("Mom", "Alola! Our very first morning in our new home. Go on out and explore, sweetie!",
         "Professor Kukui said the island kahuna lives in Iki Town, up the hill to the north. Say hello for us!",
         _look="sheet:" + MOM, condition=["not:" + STARTED]),
    _say("Mom", "You've got a Pokemon! Aren't you two the cutest pair. Meowth, come and say hello!",
         _look="sheet:" + MOM, condition=[STARTED, "not:sm_hala_met"]),
    _say("Mom", "What a day! You both look worn out. Get some rest - tomorrow's the festival in Iki Town!",
         _look="sheet:" + MOM, condition=["sm_hala_met"]),
]
HOME_SCENES = [
    {"trigger": "enter", "condition": ["not:sm_home_morning"], "flag": "sm_home_morning", "cast": [],
     "call": ["Mrrowr! (Meowth pads in and nudges you awake.)",
              "Mom: Alola, sleepyhead! Our first day in Alola - come and see!"]},
    {"trigger": "enter", "condition": ["sm_hala_met", "not:sm_day1_done"], "flag": "sm_day1_done", "cast": [],
     "call": ["Mom: Welcome home! So this is your partner... Meowth, be nice!",
              "Mom: You both look worn out. Off to bed - the festival's tomorrow!"]},
]
OUTSKIRTS_SCENES = [
    {"trigger": {"zone": [86, 1, 91, 4]}, "condition": ["sm_home_morning", "not:" + STARTED], "flag": "sm_yungoos",
     "call": ["(A wild Yungoos leaps out of the tall grass at you!)",
              "(Three Pokemon dash out and chase it away: a Rowlet, a Litten and a Popplio!)"],
     "cast": [{"sheet": KUKUI, "from": [90, 8], "to": "player",
               "lines": ["Professor Kukui: Woo! You OK, cousin? Alola! I'm Professor Kukui. We talked before you moved.",
                         "Kukui: These three are gifts from Melemele's kahuna, Hala. One of them is going to be your partner.",
                         "Kukui: Go on - pick the one you like best!"],
               "then": "event:sm_starter", "stay": True}]},
    {"trigger": "enter", "condition": [STARTED, "not:sm_kukui_iki"], "flag": "sm_kukui_iki", "cast": [],
     "call": ["Kukui: Great choice! Your partner's a gift from the kahuna, so let's go and thank him properly.",
              "Kukui: Iki Town's up the hill to the north, along Route 1. I'll meet you there!"]},
]
ROUTE_1_SCENES = [
    {"trigger": {"zone": [13, 0, 19, 6]}, "condition": [STARTED, "not:sm_hau_battled"], "flag": "sm_hau_meet",
     "cast": [{"sheet": HAU, "from": [16, 1], "to": "player",
               "lines": ["Boy: Alola! Hey, you've got a Pokemon! I'm Hau - Tutu's the kahuna here!",
                         "Hau: Kukui let you pick first? No worries - I'll take this one. It's weak to yours, so it's fair!",
                         "Hau: Hey, wanna battle? It'll be my first ever!"],
               "heal": True, "then": "event:sm_hau_battle", "stay": True}]},
]
IKI_SCENES = [
    {"trigger": "enter", "condition": ["sm_hau_battled", "not:sm_iki_arrived"], "flag": "sm_iki_arrived", "cast": [],
     "call": ["Kukui: Huh, no kahuna. He must be out on his rounds.",
              "Kukui: While we wait, why not head up Mahalo Trail? Tapu Koko's ruins are at the top - up the stairs, past the stage."]},
    {"trigger": "enter", "condition": ["sm_tapu_koko", "not:sm_hala_met"], "flag": "sm_hala_met",
     "cast": [{"sheet": HALA, "from": [23, 24], "to": "player",
               "lines": ["Big man: Ho ho! I saw Tapu Koko flying about... was it you it came for?",
                         "Lillie: It saved us on the bridge. Nebby - my Pokemon - and this Trainer fell...",
                         "Hala: I'm Hala, kahuna of Melemele. Welcome to Alola!",
                         "Kukui: And here's a gift from me, cousin: a Pokedex, and your Trainer Passport."],
               "then": "event:sm_pokedex", "stay": True},
              {"as": 0, "lines": ["Hala: That stone... it's shining. A Sparkling Stone, from Tapu Koko itself!",
                                  "Hala: May I borrow it for a day? Come to the festival tomorrow - all will be clear."],
               "leave": [21, 23]}]},
]
MAHALO_SCENES = [
    {"trigger": {"zone": [0, 40, 79, 48]}, "condition": ["sm_iki_arrived", "not:sm_lillie_seen"], "flag": "sm_lillie_seen",
     "cast": [], "call": ["(A girl in a white hat hurries up the path ahead, whispering to her bag.)",
                          "Girl: Nebby, stay inside! Please... someone might see you!"]},
]
BRIDGE_SCENES = [
    {"trigger": "enter", "condition": ["sm_lillie_seen", "not:sm_bridge_plea"], "flag": "sm_bridge_plea",
     "cast": [{"sheet": LILLIE, "from": [17, 63], "to": "player", "heal": True,
               "lines": ["Girl: Oh no - Nebby! It jumped out onto the bridge, and the Spearow are after it!",
                         "Girl: I'm not a Trainer... I can't battle them. Please, help Nebby!",
                         "Girl: Here - let me make your Pokemon feel better first."],
               "stay": True}]},
    {"trigger": {"zone": [17, 54, 20, 58]}, "condition": ["sm_bridge_plea", "not:sm_spearow_beaten"], "flag": "sm_spearow_dive",
     "cast": [], "call": ["(A Spearow dives at you!)"], "then": "event:sm_spearow"},
    {"trigger": {"zone": [17, 44, 20, 48]}, "condition": ["sm_spearow_beaten", "not:sm_tapu_koko"], "flag": "sm_tapu_koko",
     "shake": True, "cast": [],
     "call": ["(You shield Nebby from the Spearow - and Nebby glows. The old bridge snaps!)",
              "(You fall toward the river... and a crackling yellow Pokemon swoops down and catches you both.)",
              "(Tapu Koko! It looks you over, cries out, and flies away.)",
              "Girl: Nebby! You mustn't use your power... Thank you so much. I'm Lillie.",
              "Lillie: Nebby found this when we fell. Please, take it. And please don't tell anyone about Nebby!",
              "Lillie: Let's go back down to Iki Town, before more Spearow come."], "then": "event:sm_sparkling_stone"},
]

# ------------------------------------------------------------------------------------------------------------ Iki Town
# Ultra Moon world 1 (its own ground: the plaza, the stage, Hala's house, three houses on the terrace below), crop
# 128,84 .. 208,164. Warps: 301 north (Mahalo Trail), 302 / 307 south (Route 1), 303 / 304 / 305 the houses, 306
# Hala's house. The pilot's first step: the town walks; rooms, people and the opening come next (ROADMAP pilot).
# Rooms (11-30: which is which from each zone's own text and its warps' partner ids): Hala's house = zone 39 (warp 301
# out to the town's 306; 302 / 303 / 304 to the side rooms 40 / 41 / 42); the small houses 43 / 44 / 45 (out to 303 /
# 304 / 305).
IKI_ROOMS = {
    "hala": room("IKI_TOWN_ROOM_39", {}, (301, _out("IKI_TOWN", 306)),
                 links={302: ("1", "ROOM:hala_40"), 303: ("3", "ROOM:hala_41"), 304: ("4", "ROOM:hala_42")}),
    "hala_40": room("IKI_TOWN_ROOM_40", {}, (0, ""), links={305: ("v", "ROOM:hala")}),
    "hala_41": room("IKI_TOWN_ROOM_41", {}, (0, ""), links={306: ("v", "ROOM:hala")}),
    "hala_42": room("IKI_TOWN_ROOM_42", {}, (0, ""), links={307: ("v", "ROOM:hala")}),
    "house_43": room("IKI_TOWN_ROOM_43", {}, (301, _out("IKI_TOWN", 303))),
    "house_44": room("IKI_TOWN_ROOM_44", {}, (301, _out("IKI_TOWN", 304))),
    "house_45": room("IKI_TOWN_ROOM_45", {}, (301, _out("IKI_TOWN", 305))),
}
IKI_TOWN = town("IKI_TOWN", {}, {306: ("house", "hala"), 303: ("house", "house_43"), 304: ("house", "house_44"),
                                 305: ("house", "house_45")}, IKI_ROOMS, exits={301: ("^", "MAHALO_TRAIL")}, scenes=IKI_SCENES,
                split=True)   # (split: its east trail is reached from Route 1, as in the game)

# ------------------------------------------------------------------------------------------------------------- Route 1
# Ultra Moon field set 0 (Melemele's big world), split as USUM names it (11-30):
#   ALOLA_ROUTE_1, crop 160,135 .. 300,165: Route 1 proper (zone 3), from Iki Town's south gate down to the outskirts.
#   HAUOLI_OUTSKIRTS, crop 160,165 .. 300,235: "Route 1 - Hau'oli Outskirts" (zone 0), a town map: your house, Kukui's
#   lab, the beach, the road west to Hau'oli City (still a menu: batch 1 joins it).
# Doors (the warps' own destination zones, smevents "dest"): 301 -> 36 your house (37 and 38 off it), 302 -> 46 Kukui's
# lab (47 below), 303 -> 77 the Pokemon Center, 305 -> 62 the Trainers' School (batch 1), 304 -> 12, 306 -> 26.
ALOLA_ROUTE_1 = route("ALOLA_ROUTE_1", {}, scenes=ROUTE_1_SCENES)
OUTSKIRTS_ROOMS = {
    "home": room("ALOLA_R1_ROOM_36", {}, (302, _out("HAUOLI_OUTSKIRTS", 301)),
                 links={305: ("1", "ROOM:home_37"), 304: ("3", "ROOM:home_38")}, extra_people=[(11, 8, HOME_MOM)],
                 scenes=HOME_SCENES),
    "home_37": room("ALOLA_R1_ROOM_37", {}, (0, ""), links={307: ("v", "ROOM:home")}),
    "home_38": room("ALOLA_R1_ROOM_38", {}, (0, ""), links={308: ("v", "ROOM:home")}),
    "lab": room("ALOLA_R1_ROOM_46", {}, (301, _out("HAUOLI_OUTSKIRTS", 302)), links={302: ("3", "ROOM:lab_b1")}),
    "lab_b1": room("ALOLA_R1_ROOM_47", {}, (0, ""), links={301: ("3", "ROOM:lab")}),
}
HAUOLI_OUTSKIRTS = town("HAUOLI_OUTSKIRTS", {}, {301: ("house", "home"), 302: ("house", "lab")}, OUTSKIRTS_ROOMS,
                        scenes=OUTSKIRTS_SCENES,
                        split=True)   # (split: its parts are reached through Route 1 and Hau'oli, as in the game)
_link("IKI_TOWN", IKI_TOWN, "ALOLA_ROUTE_1", ALOLA_ROUTE_1)
_link("ALOLA_ROUTE_1", ALOLA_ROUTE_1, "HAUOLI_OUTSKIRTS", HAUOLI_OUTSKIRTS)
_edge(HAUOLI_OUTSKIRTS, "w", "HAUOLI_CITY")

# --------------------------------------------------------------------------------------------------------- Mahalo Trail
# Field set 13 (zone 19): the winding path from Iki Town's north stairs (warp 301) up to Plank Bridge (302 -> zone 20,
# field set 14: MAHALO_BRIDGE; its 302 north leads on to the Ruins of Conflict, later).
MAHALO_TRAIL = town("MAHALO_TRAIL", {}, {}, {}, exits={301: ("v", "IKI_TOWN"), 302: ("^", "MAHALO_BRIDGE")},
                    scenes=MAHALO_SCENES)
MAHALO_BRIDGE = town("MAHALO_BRIDGE", {}, {}, {}, exits={301: ("v", "MAHALO_TRAIL")}, scenes=BRIDGE_SCENES)

MAPS = {"MAHALO_TRAIL": MAHALO_TRAIL, "MAHALO_BRIDGE": MAHALO_BRIDGE, "IKI_TOWN": IKI_TOWN, "ALOLA_ROUTE_1": ALOLA_ROUTE_1, "HAUOLI_OUTSKIRTS": HAUOLI_OUTSKIRTS}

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
