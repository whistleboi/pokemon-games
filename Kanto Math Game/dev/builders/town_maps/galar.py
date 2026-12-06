"""Galar's walkable maps (12-06, the pilot): Pokemon Shield's own ground and models at 2 m a tile (rooms 1 m), live 3D.

The layout comes from galar_geo.json, which kanto_handoff/galar_rom_tools/galar_import.py writes from Jordan's own Shield
file (the walk grid from the game's own floor / wall collision; doors from its warps, paired both ways; people with their
spot at every story stage; signs, triggers, items) and each map's live 3D scene (assets/sw_3d, "sw_ground/<scene>.png").
This file adds what the file can't say in our words: who each person is and what they say, what each door opens, the
story. People are fan-made 2D sheets (dev/builders/galar_people.py, gl_*.png); stand-ins (kx_ townsfolk) are listed in
STAND_INS until Jordan's sheets come (questions/GALAR.md 11). Plan: kanto_handoff/ROADMAP_GALAR.md.

Map keys: Galar's menu-era area keys (POSTWICK, GALAR_ROUTE_1, WEDGEHURST, GALAR_ROUTE_2, SLUMBERING_WEALD), so the walked
maps take their place; Route 2's lakeside strip is a map of its own (GALAR_ROUTE_2_LAKESIDE).

The pilot (Sword / Shield's opening, in our words): you wake in Postwick; Mum sends you out - Hop is waiting, his brother
Leon (the Champion) comes home today; along Route 1 to Wedgehurst station, where Leon steps off the train to a crowd;
back to Postwick, where in Hop's garden Leon lets you pick your first partner (Grookey, Scorbunny or Sobble); Hop picks
the one weak to yours and battles you.
Batch 1 (12-06; Bulbapedia's walkthrough parts 1-2): a crash - the Wooloo has broken the Slumbering Weald's gate and run
in; you and Hop follow it through the mist (three wild Pokemon on the way), a Pokemon you can't touch fights you in the
fog (src/world/galar_story.py), you black out and Leon brings you home. Next day Leon and Sonia at Wedgehurst's lab (the
Pokedex), Route 2 (Leon's 20 Poke Balls, three trainers), Professor Magnolia's house: Hop's second battle, Leon's
endorsement, the Wishing Stars - the Dynamax Band next morning; Hop's TM at the station, Mum's goodbye, the train (on to
the Wild Area, its menu till batch 2). Flags gl_*; events src/world/story_events.py (galar_*).
"""
import json
import os
import sys

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")))
from src.world import story_events as _se   # noqa: E402 (a person's event written out from its key: story_events.EVENTS)

GEO = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "galar_geo.json"), encoding="utf-8"))
LETTERS = "ABCEFGHIJKLMOPQRSTUVWYZ"          # (building letters: not D, N or X)
OPEN = '.",s'
STARTED = "received_starter_galar"
KEYS = {"ROUTE_1": "GALAR_ROUTE_1", "ROUTE_2": "GALAR_ROUTE_2", "ROUTE_2_LAKESIDE": "GALAR_ROUTE_2_LAKESIDE",
        "WILD_AREA_SOUTH": "WILD_AREA"}   # (geo key -> map key where the plain name is taken)

# The cast's sheets (gl_*.png: dev/builders/galar_people.py).
HOP, LEON, SONIA = "sheet:gl_hop.png", "sheet:gl_leon.png", "sheet:gl_sonia.png"
MAGNOLIA = "sheet:kx_lady.png"   # (stand-in till her sheet: PEOPLE_LOOKS.md)
ROSE = "sheet:gl_rose.png"
# Stand-ins till their sheets (PEOPLE_LOOKS.md): Bede, Team Yell, League staff, the railway, Ball Guy.
BEDE, YELL, STAFF = "sheet:kx_schoolboy.png", "sheet:kx_punk_m.png", "sheet:kx_worker_1.png"
RAILMAN, BALL_GUY = "sheet:kx_worker_2.png", "sheet:kx_preschooler_m.png"
BALL = "sheet:b2_item_ball.png"
# Stand-ins till Jordan's sheets (the file's model -> our look); kx_ = Kalos's fan townsfolk.
STAND_INS = {
    "tr0000_00_mother": "sheet:kx_woman.png", "tr0006_00_rivalMother": "sheet:kx_woman_1.png",
    "tr0145_00_infantM": "sheet:kx_preschooler_m.png", "tr0146_00_infantF": "sheet:kx_preschooler_f.png",
    "tr0147_00_childrenM": "sheet:kx_schoolboy.png", "tr0148_00_childrenF": "sheet:kx_schoolgirl.png",
    "tr0149_00_youngM": "sheet:kx_man_1.png", "tr0150_00_youngF": "sheet:kx_woman_1.png",
    "tr0151_00_middleM": "sheet:kx_man.png", "tr0152_00_middleF": "sheet:kx_woman.png",
    "tr0153_00_oldM": "sheet:kx_gentleman.png", "tr0154_00_oldF": "sheet:kx_lady.png",
    "tr0155_00_muscle": "sheet:kx_blackbelt.png", "tr0042_00_breederM": "sheet:kx_breeder_m.png",
    "tr0138_00_pc": "sheet:kx_nurse.png", "tr0142_00_clerkM": "sheet:kx_clerk.png",
    "tr0035_00_waiter": "sheet:kx_butler.png", "tr0051_00_women": "sheet:kx_stylist.png",
    "tr0048_00_angler": "sheet:kx_fisher.png", "tr0049_00_wondervogel": "sheet:kx_hiker.png",
    "tr0043_00_breederF": "sheet:kx_breeder_f.png", "tr0024_00_leagueStaffM": "sheet:kx_worker_1.png",
    "tr0050_00_backpacker": "sheet:kx_backpacker.png",
}
_WA_LOOK_NAME = {"tr0048_00_angler": "Fisher", "tr0049_00_wondervogel": "Hiker", "tr0043_00_breederF": "Pokemon Breeder",
                 "tr0024_00_leagueStaffM": "League staff"}
# Hop's first battle (Wooloo Lv 3, then the starter weak to yours, Lv 5: Bulbapedia's walkthrough, part 1; the same as
# story_events galar_hop_battle).
HOP_BATTLE = {"flag": "gl_hop_battled", "heal": True, "battle": {
    "name": "{rival_name}", "class": "PKMN_TRAINER", "sprite": "{rival_character}", "team": [831, 810], "levels": [3, 5],
    "team_choice": {"810": [831, 816], "813": [831, 810], "816": [831, 813]}, "rewards": {"balls": 5},
    "dialogue": {"player_won": ["Hop: Aw, no way! You're a natural - Lee was right about you!"],
                 "player_lost": ["Hop: Yes! My first win! Don't worry, mate - you'll get me next time."]}}}
MUM, HOPS_MUM = STAND_INS["tr0000_00_mother"], STAND_INS["tr0006_00_rivalMother"]

# What townsfolk say (our words), by the file's look; a second line for a second person of the same look.
CHAT = {
    "tr0145_00_infantM": ["I'm gonna be Champion like Leon when I grow up!", "Wooloo are soooo fluffy!"],
    "tr0146_00_infantF": ["Leon's Charizard is the coolest Pokemon in the whole world!", "Do you have a Pokemon? Can I see?"],
    "tr0147_00_childrenM": ["Every kid in Galar wants an endorsement for the Gym Challenge.", "I watched Leon's match on telly three times!"],
    "tr0148_00_childrenF": ["The Wild Area's past the station. Grown-ups say it's full of strong Pokemon!",
                            "The Pokemon Center here sells stuff too - the counter's on the right."],
    "tr0149_00_youngM": ["Galar loves its Pokemon battles. Stadiums in every big city!", "The train from Wedgehurst goes all the way to Motostoke."],
    "tr0150_00_youngF": ["Professor Magnolia lives up on Route 2. She studies Dynamax!", "The Champion grew up just down the road in Postwick, you know."],
    "tr0151_00_middleM": ["Postwick's sheep farms go back generations. Wooloo wool's the best in Galar.", "Fine weather for a walk on Route 1."],
    "tr0152_00_middleF": ["My Yamper always barks at the trains. Silly thing.", "Have you tried the boutique? Very fashionable."],
    "tr0153_00_oldM": ["When I was young, there were no stadiums. Just Trainers and the open fields.", "The Slumbering Weald? Best stay well clear of it."],
    "tr0154_00_oldF": ["Wedgehurst's a quiet town, but we love a good battle on the telly.", "There's an old tale about a hero and two great Pokemon..."],
    "tr0155_00_muscle": ["Training's all about the basics. Run, battle, eat, sleep!"],
    "tr0042_00_breederM": ["Raising Pokemon is all about patience. And a good brush."],
}


def _say(text, *lines, **kw):
    out = {"text": text, "action": "EVENT", "event": {"lines": list(lines)}}
    out.update(kw)
    return out


def _ev(text, look, event, cond=(), **kw):
    if isinstance(event, str):   # (a story_events key: its data, as a person's event must be a dict)
        event = json.loads(json.dumps(_se.EVENTS[event]))
    out = {"text": text, "action": "EVENT", "_look": look, "event": event, "condition": list(cond)}
    out.update(kw)
    return out


def _picture(g):
    return {"_picture": {"f": "sw_ground/%s.png" % g["scene"], "at": list(g["scene_at"]), "px": 32},
            "_buildings_in_picture": True, "_signs_in_picture": True, "_shadows": True}


def _base(key, room=False):
    g = GEO[key]
    m = {"art": [list(r) for r in g["rows"]], "exits": {}, "buildings": {}, "roofs": _picture(g), "signs": [],
         "people": [], "edge_to": {}}
    if room:
        m["theme"] = "room"
    return m


def _open(m):
    return [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c in OPEN]


def _add(m, x, y, opt):
    """Someone on the map at (x, y) (or the nearest open tile), slotted in the reading order the walker pairs them by."""
    if not (0 <= y < len(m["art"]) and 0 <= x < len(m["art"][0]) and m["art"][y][x] in OPEN):
        x, y = min(_open(m), key=lambda t: abs(t[0] - x) + abs(t[1] - y))
    ns = sorted((b, a) for b, r in enumerate(m["art"]) for a, c in enumerate(r) if c == "N")
    i = sum(1 for t in ns if t < (y, x))
    m["art"][y][x] = "N"
    m["people"].insert(i, opt)


def _door(m, x, y, kind, room, letters):
    """A one-row building round a door tile: its inside is room."""
    m["art"][y][x] = "D"
    L = next(letters)
    for xx in (x - 1, x + 1):
        if 0 <= xx < len(m["art"][0]) and m["art"][y][xx] == "c":
            m["art"][y][xx] = L
    m["buildings"][L] = kind
    m.setdefault("inside", {})["%d,%d" % (x, y)] = room


def _link(a_key, a, b_key, b, chars=None):
    """Join two maps that meet in the file's world on one line (above / below or side by side): every tile open on both
    sides. chars: the two exit letters (a's, b's) where the usual ones are taken on a map."""
    ga, gb = GEO[a_key], GEO[b_key]
    (ax, az), (bx, bz) = ga["origin"], gb["origin"]
    if az + ga["h"] == bz:
        pairs = [((x, ga["h"] - 1), (x + ax - bx, 0), "v", "^") for x in range(ga["w"])]
    elif bz + gb["h"] == az:
        pairs = [((x, 0), (x + ax - bx, gb["h"] - 1), "^", "v") for x in range(ga["w"])]
    elif ax + ga["w"] == bx:
        pairs = [((ga["w"] - 1, y), (0, y + az - bz), ">", "<") for y in range(ga["h"])]
    elif bx + gb["w"] == ax:
        pairs = [((0, y), (gb["w"] - 1, y + az - bz), "<", ">") for y in range(ga["h"])]
    else:
        raise ValueError("%s and %s don't meet" % (a_key, b_key))
    if chars:
        pairs = [(t1, t2) + tuple(chars) for t1, t2, _ca, _cb in pairs]
    n = 0
    for (x1, y1), (x2, y2), ca, cb in pairs:
        if 0 <= x2 < gb["w"] and 0 <= y2 < gb["h"] and a["art"][y1][x1] in OPEN and b["art"][y2][x2] in OPEN:
            a["art"][y1][x1], b["art"][y2][x2] = ca, cb
            a["edge_to"]["%d,%d" % (x1, y1)] = [x2, y2]
            b["edge_to"]["%d,%d" % (x2, y2)] = [x1, y1]
            n += 1
    assert n, "%s / %s: no open tile on the shared line" % (a_key, b_key)
    a["exits"][ca], b["exits"][cb] = KEYS.get(b_key, b_key), KEYS.get(a_key, a_key)


OUTSIDE = ("POSTWICK", "WEDGEHURST", "ROUTE_2", "WILD_AREA_SOUTH", "MOTOSTOKE")


def _room(key, out_xy, links=()):
    """A room: its door back outside ("v" -> OUT at the town's door) and its stairs to other rooms (ROOM:name)."""
    m = _base(key, room=True)
    chars = iter("^<>ghijkqr")
    seen = set()
    for d in GEO[key]["doors"]:
        if (d["x"], d["y"]) in seen:
            continue
        seen.add((d["x"], d["y"]))
        if d.get("to") in OUTSIDE:
            m["art"][d["y"]][d["x"]] = "v"
            m["exits"]["v"] = "OUT:%d,%d" % out_xy
        elif d.get("to") in dict(links):
            ch = next(chars)
            m["art"][d["y"]][d["x"]] = ch
            m["exits"][ch] = "ROOM:" + dict(links)[d["to"]]
    return m


def _folk(m, key, skip=()):
    """The file's townsfolk at their everyday spot (the last story stand before the pilot's end), each with a line."""
    used = {}
    for p in GEO[key]["people"]:
        if p["name"] in skip or p.get("who") or p["look"] not in STAND_INS or p["look"] not in CHAT:
            continue
        st = [s for s in p["stages"] if s["arg"] <= 200 and s["x"] >= 0]
        x, y = (st[-1]["x"], st[-1]["y"]) if st else (p["x"], p["y"])
        if x < 0 or y < 0:
            continue
        lines = CHAT[p["look"]]
        n = used.get(p["look"], 0)
        used[p["look"]] = n + 1
        _add(m, x, y, _say("Townsperson", lines[n % len(lines)], _look=STAND_INS[p["look"]], no_tag=True))


def _door_of(key, to):
    return next((d["x"], d["y"]) for d in GEO[key]["doors"] if d.get("to") == to)


def _ball(m, x, y, flag, gift, name):
    """An item ball where the file has one (its contents: Bulbapedia's walkthrough, matched to the spot it describes)."""
    _add(m, x, y, {"text": "Item ball", "action": "EVENT", "no_tag": True, "_look": BALL, "flag_condition": "not " + flag,
                   "event": {"lines": ["You found %s!" % name], "gift_item": gift, "flag": flag}})


def _trainers(m, spots, sight=3):
    """Trainers standing where the route has them: [(x, y, name in the area's trainer_pool, facing)]."""
    rows = m["art"]
    moves = dict(m.get("moves") or {})
    placed = []
    for x, y, name, face in spots:
        if rows[y][x] not in OPEN:
            x, y = min(_open(m), key=lambda t: abs(t[0] - x) + abs(t[1] - y))
        rows[y][x] = "X"
        placed.append((y, x, name))
        moves["%d,%d" % (x, y)] = {"m": "face", "d": face, "s": sight}
    m["trainer_spots"] = [n for _y, _x, n in sorted(placed)]
    m["moves"] = moves


def _cast(sheet, at, lines, **kw):
    out = {"sheet": sheet, "from": list(at), "to": "player", "lines": list(lines)}
    out.update(kw)
    return out


# ============================================================================================================== Postwick
PW = _base("POSTWICK")
_letters = iter(LETTERS)
HOME_DOOR, HOP_DOOR = _door_of("POSTWICK", "PLAYER_HOUSE"), _door_of("POSTWICK", "HOP_HOUSE")
_door(PW, *HOME_DOOR, "home", "home", _letters)
_door(PW, *HOP_DOOR, "house", "hop_house", _letters)
PW["rooms"] = {
    "home": _room("PLAYER_HOUSE", HOME_DOOR),
    "hop_house": _room("HOP_HOUSE", HOP_DOOR, {"HOP_HOUSE_2F": "hop_2f"}),
    "hop_2f": _room("HOP_HOUSE_2F", HOP_DOOR, {"HOP_HOUSE": "hop_house"}),
}
# (the 2F's stairs back down: the file's warp names HOP_HOUSE)
_r = PW["rooms"]
_add(_r["home"], 17, 8, [
    _say("Mum", "Mum: Morning, love! Hop's been by already - he's waiting for you outside.",
         "Mum: His brother Leon's coming home today. The Champion himself! Off you go and meet him with Hop.",
         _look=MUM, condition=["not:gl_hop_met"]),
    _say("Mum", "Mum: Leon's train gets into Wedgehurst soon. Route 1 is just north of the village!", _look=MUM,
         condition=["gl_hop_met", "not:" + STARTED]),
    _say("Mum", "Mum: You gave me such a fright! Leon carried the pair of you home from the Weald last night.",
         "Mum: He's waiting for you at the research lab in Wedgehurst. Go on - and stay out of that forest!", _look=MUM,
         condition=["gl_weald_done", "not:gl_pokedex"]),
    {"text": "Mum", "action": "HEAL", "_look": MUM, "condition": [STARTED]},
])
_add(_r["hop_house"], 3, 4, [
    _say("Hop's mum", "Hop's mum: Leon's home at last! Hop's been bouncing off the walls all week.", _look=HOPS_MUM,
         condition=["not:" + STARTED]),
    _say("Hop's mum", "Hop's mum: Both of you with your own Pokemon now! Look after each other out there.", _look=HOPS_MUM,
         condition=[STARTED]),
])
_add(_r["hop_house"], 20, 4, _say("Hop's grandad", "Grandad: Leon's trophies take up half the house. Mind you don't knock any over!",
                                 _look=STAND_INS["tr0153_00_oldM"]))
_add(_r["hop_2f"], 12, 4, _say("Hop's gran", "Gran: Hop dreams of beating his brother one day. He's got a long way to go!",
                              _look=STAND_INS["tr0154_00_oldF"]))
_r["home"]["scenes"] = [
    {"trigger": "enter", "condition": ["not:gl_woke"], "flag": "gl_woke", "cast": [],
     "call": ["(Morning in Postwick. On the telly downstairs, Champion Leon lifts another trophy to a roaring crowd.)"]},
]

# Hop: waiting outside your house, then gone ahead to Wedgehurst; back in his garden for the starters, then by his gate.
PW["scenes"] = [
    {"trigger": {"zone": [HOME_DOOR[0] - 2, HOME_DOOR[1], HOME_DOOR[0] + 5, HOME_DOOR[1] + 5]},
     "condition": ["not:gl_hop_met"], "flag": "gl_hop_met",
     "cast": [{"sheet": "gl_hop.png", "from": [8, 21], "to": "player", "stay": True,
               "lines": ["Hop: There you are! Took your time, mate!",
                         "Hop: Lee's train gets into Wedgehurst any minute. The Champion, coming home - let's go and meet him!",
                         "Hop: Route 1's up the top of the village. Race you there!"],
               "leave": [24, 0]}]},
    {"trigger": "enter", "condition": ["gl_leon_arrived", "not:gl_garden"], "flag": "gl_garden", "cast": [],
     "call": ["(Back in Postwick. Leon heads for Hop's garden, a big grin on his face.)"]},
    {"trigger": {"zone": [26, 8, 33, 13]}, "condition": ["gl_leon_arrived", "not:" + STARTED], "flag": "gl_gift_shown",
     "cast": [{"sheet": "gl_leon.png", "from": [29, 10], "to": "player", "stay": True,
               "lines": ["Leon: Right then! I've brought something back for the two of you.",
                         "Leon: Three Pokemon, all from Galar: Grookey, Scorbunny and Sobble. One each - and you choose first!"],
               "then": "event:galar_starter"}]},
    {"trigger": "enter", "condition": [STARTED, "not:gl_hop_battled", "not:gl_hop_battle_on"], "flag": "gl_hop_battle_on",
     "cast": [{"sheet": "gl_hop.png", "from": [24, 12], "to": "player", "stay": True,
               "lines": ["Hop: Then I'll take this one! It's weak to yours - but I'll still beat you, just watch!",
                         "Hop: Come on, our first ever battle! Lee, watch this!"],
               "then": "event:galar_hop_battle"}]},
    # (batch 1: the crash - the Wooloo that kept butting the Weald's gate has broken through; Bulbapedia, part 1)
    {"trigger": "enter", "condition": ["gl_hop_battled", "not:gl_weald_open"], "flag": "gl_weald_open",
     "cast": [_cast("gl_hop.png", (24, 12), ["(CRASH! Something smashes at the far end of the village.)",
                                              "Hop: That came from by your house - the gate to the Slumbering Weald!",
                                              "Hop: It's wide open, and the Wooloo that kept butting it is gone. It's run in!",
                                              "Hop: We can't leave it in there. Come on!"], leave=[3, 25])]},
]
_add(PW, 29, 10, [
    _ev("Leon", LEON, {"starter": "GALAR"}, ["gl_leon_arrived", "not:" + STARTED]),
    _say("Leon", "Leon: Let's see what you two can do with your new partners!", _look=LEON,
         condition=[STARTED, "not:gl_weald_open"]),
])
_add(PW, 31, 10, [
    _say("Mum", "Mum: Leon's home! Go on, love - he's got a surprise for you both.", _look=MUM,
         condition=["gl_leon_arrived", "not:" + STARTED]),
    _say("Mum", "Mum: Your very own Pokemon! I'm so proud. Come home whenever you need a rest.", _look=MUM,
         condition=[STARTED]),
])
_add(PW, 31, 11, _say("Hop's mum", "Hop's mum: Two Trainers from Postwick! Galar had better watch out.", _look=HOPS_MUM,
                      condition=["gl_leon_arrived"]))
_add(PW, 24, 12, [
    _say("Hop", "Hop: Took your time! Lee's train's due - Wedgehurst, up Route 1!", _look=HOP,
         condition=["gl_hop_met", "not:gl_leon_arrived"]),
    _say("Hop", "Hop: Lee's got something for us in the garden - go on, you first!", _look=HOP,
         condition=["gl_leon_arrived", "not:" + STARTED]),
    _ev("Hop", HOP, HOP_BATTLE, [STARTED, "not:gl_hop_battled"]),

])
_add(PW, 25, 9, _say("Boy", "My dad says Leon used to train his Charmander right here in the fields!",
                     _look=STAND_INS["tr0145_00_infantM"], no_tag=True))
_add(PW, 19, 17, _say("Farmer", "Mind the Wooloo! They wander all over the village roads.",
                      _look=STAND_INS["tr0151_00_middleM"], no_tag=True))
# The Slumbering Weald's gate (the file's z_t0101_GATE): shut till the crash after Hop's first battle. Its warp (2, 26).
for _x, _y in ((7, 23), (5, 24), (4, 25)):   # (the trail to the gate runs corner to corner in the file's grid: a step
    PW["art"][_y][_x] = "."                   #  between each, so it can be walked four ways)
_wx, _wy = _door_of("POSTWICK", "SLUMBERING_WEALD")
PW["art"][_wy][_wx] = "g"
PW["exits"]["g"] = "SLUMBERING_WEALD"
_wg = [(x, y) for x, y in _open(PW) if x <= 4 and y >= 24] + [(_wx, _wy)]
PW["barred"] = [{"tiles": [list(t) for t in _wg], "look": "unseen", "until": {"condition": ["gl_weald_open"]},
                 "lines": ["(A sign on the gate: SLUMBERING WEALD - KEEP OUT. The mist beyond is thick and still.)"]}]

# ============================================================================================================= Route 1
R1 = _base("ROUTE_1")

# =========================================================================================================== Wedgehurst
WH = _base("WEDGEHURST")
_letters = iter(LETTERS)
_wdoors = {}
for d in GEO["WEDGEHURST"]["doors"]:
    _wdoors.setdefault(d["to"], (d["x"], d["y"]))
_KIND = {"WEDGEHURST_CENTER": ("center", "center"), "WEDGEHURST_LAB": ("lab", "lab"),
         "WEDGEHURST_STATION": ("gate", "station"), "WEDGEHURST_BOUTIQUE": ("mart", "boutique"),
         "WEDGEHURST_HOUSE_1": ("house", "house_1"), "WEDGEHURST_HOUSE_2": ("house", "house_2")}
WH["rooms"] = {}
for _to, (_kind, _room_name) in _KIND.items():
    _door(WH, *_wdoors[_to], _kind, _room_name, _letters)
    WH["rooms"][_room_name] = _room(_to, _wdoors[_to])
_w = WH["rooms"]
_add(_w["center"], 9, 5, {"text": "Nurse", "action": "HEAL", "_look": STAND_INS["tr0138_00_pc"]})
_add(_w["center"], 13, 6, {"text": "Shop", "action": "SHOP", "_look": STAND_INS["tr0142_00_clerkM"]})
_add(_w["center"], 4, 7, _say("Cafe waiter", "Waiter: Every Pokemon Center in Galar has a little cafe. Do stop for a cuppa!",
                              _look=STAND_INS["tr0035_00_waiter"]))
_add(_w["center"], 6, 8, _say("Young man", "That big screen shows the Champion Cup matches. The whole town crowds in!",
                              _look=STAND_INS["tr0149_00_youngM"]))
_add(_w["center"], 13, 8, _say("Girl", "The shop counter sells Poke Balls and Potions. And you can heal for free!",
                               _look=STAND_INS["tr0148_00_childrenF"]))
_add(_w["station"], 10, 2, [
    _say("Station staff", "Staff: Trains to Motostoke run from here - Gym Challengers with an endorsement only, mind!",
         _look=STAND_INS["tr0142_00_clerkM"], condition=["not:gl_dynamax_band"]),
    _ev("Station staff", STAND_INS["tr0142_00_clerkM"], "galar_train", ["gl_dynamax_band", "not:gl_moto_in"]),
    _ev("Station staff", STAND_INS["tr0142_00_clerkM"],
        {"lines": ["Staff: The line's clear again - all aboard for Motostoke!"], "travel": "MOTOSTOKE",
         "land": ["station", 11, 12]}, ["gl_moto_in"]),
])
_add(_w["station"], 4, 5, _say("Traveller", "I came all the way from Hammerlocke to see the Champion step off the train!",
                               _look=STAND_INS["tr0149_00_youngM"]))
_add(_w["boutique"], 7, 5, _say("Boutique clerk", "Clerk: Welcome! New clothes come in once you've been on a journey or"
                                " two. Do come back!", _look=STAND_INS["tr0051_00_women"]))
_add(_w["boutique"], 5, 8, _say("Girl", "I'm getting a cap just like Leon's. Except not as big.",
                                _look=STAND_INS["tr0148_00_childrenF"]))
_add(_w["lab"], 22, 5, [
    _say("Lab notice", "(Pokemon Research Lab, Wedgehurst. Closed today - the assistant is out.)", _look="unseen",
         condition=["not:gl_weald_done"]),
    _say("Sonia", "Sonia: Gran's house is up Route 2, by the lake. Tell her I said hi - and that I AM working!",
         "Sonia: The Weald's mist... and a Pokemon your moves went straight through. I'll be reading up on that one.",
         _look=SONIA, condition=["gl_pokedex"]),
])
_add(_w["house_1"], 2, 5, _say("Woman", "My Yamper sleeps under the table all day. Then barks all night!",
                               _look=STAND_INS["tr0152_00_middleF"]))
_add(_w["house_2"], 10, 5, _say("Old woman", "Leon used to come past here every day as a boy, Charmander at his heels.",
                                _look=STAND_INS["tr0154_00_oldF"]))
_add(_w["house_2"], 6, 5, _say("Old man", "The Wild Area's beyond the station, past Route 2's lake. Wild weather, wild"
                               " Pokemon!", _look=STAND_INS["tr0153_00_oldM"]))
_folk(WH, "WEDGEHURST")
# Leon's arrival at the station (the file's MAIN_EV0060, where Route 1 comes in).
WH["scenes"] = [
    {"trigger": "enter", "condition": ["gl_hop_met", "not:gl_leon_arrived"], "flag": "gl_leon_arrived",
     "cast": [{"sheet": "gl_hop.png", "from": [9, 29], "to": "player", "stay": True,
               "lines": ["Hop: You made it! Look at the crowd - the whole town's turned out for Lee!",
                         "(The train pulls in. The station doors open, and out steps a man in a bright cape.)"]},
              {"sheet": "gl_leon.png", "from": [8, 25], "to": "player",
               "lines": ["Leon: Hop! Look at you, you've grown! And you must be the friend he never stops talking about.",
                         "Leon: Everyone, thanks for the welcome! But I've a little surprise waiting back in Postwick.",
                         "Leon: Come on, you two - to Hop's garden! I'll see you there."],
               "leave": [8, 37]},
              {"sheet": "gl_hop.png", "from": [9, 29], "to": "player",
               "lines": ["Hop: A surprise! Back to Postwick - come on!"], "leave": [8, 37]}]},
]

# Wedgehurst's items (Bulbapedia, part 2: a Rare Candy right of the lab, a Poke Doll by the boutique; Shield's hidden
# Revives - one by the rock as you leave, one at the top of Route 2's steps, inside Wedgehurst's box).
_ball(WH, 28, 24, "gl_wh_candy", {"RARE_CANDY": 1}, "a Rare Candy")
_ball(WH, 0, 13, "gl_wh_doll", {"POKE_DOLL": 1}, "a Poke Doll")
WH["hidden"] = {"24,2": "REVIVE", "31,1": "REVIVE"}
# Batch 1 in Wedgehurst: Leon at the lab with Sonia (the Pokedex); Hop's TM by the station; Mum's goodbye, the train.
_lab_in = min(_open(_w["lab"]), key=lambda t: abs(t[0] - 20) + abs(t[1] - 6))
_w["lab"]["scenes"] = [
    {"trigger": "enter", "condition": ["gl_weald_done", "not:gl_pokedex"], "flag": "gl_lab_met",
     "cast": [_cast("gl_leon.png", _lab_in, ["Leon: There you are! Feeling better? Let me introduce an old friend of mine.",
                                            "Leon: This is Sonia - Professor Magnolia's granddaughter, and her assistant."],
                    stay=True),
              _cast("gl_sonia.png", (_lab_in[0] + 2, _lab_in[1]),
                    ["Sonia: Hiya! So you're the two who wandered into the Weald. Leon's told me everything.",
                     "Sonia: Pass me your phones a sec... There! Your Rotom Phones have the Pokedex now.",
                     "Sonia: Fill it in as you meet Pokemon. And go and see my gran on Route 2 - she'll want to meet you."],
                    then="event:galar_pokedex")]},
]
WH["scenes"] += [
    {"trigger": "enter", "condition": ["gl_weald_done", "not:gl_wh_lab"], "flag": "gl_wh_lab",
     "cast": [_cast("gl_hop.png", (9, 29), ["Hop: Morning, mate! Lee's waiting at the research lab - the big building on the"
                                           " east side. Let's go!"], leave=[24, 25])]},
    {"trigger": {"zone": [3, 26, 12, 31]}, "condition": ["gl_dynamax_band", "not:gl_swift"], "flag": "gl_swift_scene",
     "cast": [_cast("gl_hop.png", (10, 27), ["Hop: There you are! Here - a present to start the Gym Challenge with.",
                                            "Hop: It's a TM. Swift never misses! See you on the train, mate!"],
                    then="event:galar_swift", leave=[7, 26])]},
]
_add(_w["station"], 6, 4, _say("Mum", "Mum: There's my Gym Challenger! I couldn't let you go without saying goodbye.",
                              "Mum: Eat properly, look after your Pokemon, and ring me from Motostoke!", _look=MUM,
                              condition=["gl_dynamax_band"]))

# ============================================================================================================= Route 2
# From Wedgehurst's east steps up to Professor Magnolia's house by the lake (Shield's z_r0201 + z_r0202): Leon's Poke Balls
# where the route starts (MAIN_EV0250), three trainers, the house (MAIN_EV0270): Hop's second battle in front of it.
R2 = _base("ROUTE_2")
_letters = iter(LETTERS)
MAG_DOOR = _door_of("ROUTE_2", "MAGNOLIA_HOUSE")
_door(R2, *MAG_DOOR, "house", "magnolia", _letters)
R2["rooms"] = {"magnolia": _room("MAGNOLIA_HOUSE", MAG_DOOR, {"MAGNOLIA_HOUSE_2": "magnolia_2"}),
               "magnolia_2": _room("MAGNOLIA_HOUSE_2", MAG_DOOR, {"MAGNOLIA_HOUSE": "magnolia"})}
_m = R2["rooms"]
_add(_m["magnolia"], 17, 3, [
    _say("Professor Magnolia", "Professor Magnolia: So you're the young Trainers who met something in the Slumbering Weald.",
         "Professor Magnolia: I study Dynamax - how Pokemon grow giant where Galar particles gather. Do stay a while.",
         _look=MAGNOLIA, condition=["not:gl_dynamax_band"]),
    _say("Professor Magnolia", "Professor Magnolia: Wishing Stars falling from the sky, right on cue. Galar is full of"
         " surprises. Good luck in the Gym Challenge!", _look=MAGNOLIA, condition=["gl_dynamax_band"]),
])
_add(_m["magnolia"], 7, 8, _say("Butler", "Butler: The Professor works late every night. Mind the books on the stairs.",
                               _look=STAND_INS["tr0153_00_oldM"]))
_add(_m["magnolia"], 18, 5, _say("Leon", "Leon: You've both earned it. Make the Gym Challenge one to remember!", _look=LEON,
                                condition=["gl_hop_battle_2", "not:gl_dynamax_band"]))
_ball(R2, 39, 62, "gl_r2_balls_3", {"balls": 3}, "3 Poke Balls")
_ball(R2, 33, 64, "gl_r2_potions", {"POTION": 2}, "2 Potions")
_ball(R2, 45, 33, "gl_r2_great", {"GREAT_BALL": 1}, "a Great Ball")
_ball(R2, 43, 30, "gl_r2_tm57", {"TM247": 1}, "TM57 (Payback)")
R2["hidden"] = {"48,39": "FRESH_WATER", "54,42": "REPEL"}
_trainers(R2, [(20, 75, "Youngster Jake", "d"), (34, 58, "Lass Lauren", "r"), (44, 46, "Youngster Benjamin", "l")])
_add(R2, 51, 41, _say("Hop", "Hop: Endorsed by Lee himself! Meet you at Wedgehurst station, mate!", _look=HOP,
                      condition=["gl_dynamax_band", "not:gl_swift"]))
R2["scenes"] = [
    {"trigger": {"zone": [1, 84, 13, 93]}, "condition": ["gl_pokedex", "not:gl_r2_balls"], "flag": "gl_r2_meet",
     "cast": [_cast("gl_hop.png", (10, 88), ["Hop: Route 2! Gran's - I mean, the Professor's - house is up by the lake."],
                    stay=True),
              _cast("gl_leon.png", (7, 89), ["Leon: Before you go - you'll want a few of these for the wild Pokemon.",
                                            "Leon: Weaken one, then throw a ball. That's all there is to it!"],
                    then="event:galar_r2_balls", leave=[50, 36]),
              _cast("gl_hop.png", (10, 88), ["Hop: Race you to the Professor's!"], leave=[50, 38])]},
    {"trigger": {"zone": [44, 35, 56, 43]}, "condition": ["gl_r2_balls", "not:gl_hop_battle_2"], "flag": "gl_r2_magnolia",
     "cast": [_cast("gl_leon.png", (50, 35), ["Leon: Professor, these two want endorsements for the Gym Challenge. I'm not"
                                             " sure they're ready.", "Leon: The Weald shook them up, after all."], stay=True),
              _cast(MAGNOLIA[6:], (51, 35), ["Professor Magnolia: Oh, Leon. Every great Trainer starts somewhere. Why not"
                                             " let them show you?"], stay=True),
              _cast("gl_hop.png", (50, 40), ["Hop: Right! A battle, here and now. Lee, watch us both!"],
                    then="event:galar_hop_battle_2")]},
    # (a zone, not "enter": back from a battle a walked route carries on as it was - its arrival scenes don't play again)
    {"trigger": {"zone": [44, 35, 56, 43]}, "condition": ["gl_hop_battle_2", "not:gl_dynamax_band"], "flag": "gl_endorsed",
     "cast": [_cast("gl_leon.png", (46, 41), ["Leon: That settles it. You both have my endorsement for the Gym Challenge!",
                                             "(Two Wishing Stars fall out of the evening sky and land at your feet.)",
                                             "Leon: Wishing Stars! The Professor can make Dynamax Bands from those.",
                                             "Leon: It's late - stay the night here. The bands will be ready by morning."],
                    then="event:galar_band")]},
]

# Route 2's lakeside: the strip along the lake's west shore, joined at its north end.
LK = _base("ROUTE_2_LAKESIDE")

# =================================================================================================== Slumbering Weald
# Through the gate at Postwick's south-west corner (Shield's a_d0101): Hop runs ahead into the thickening mist; three wild
# Pokemon on the way (MAIN_EV0140's ENCOUNT_1ST..3RD); the deepest clearing (MAIN_EV0160): the Pokemon in the fog
# (galar_weald_mist). The Weald's own mist (fog3d, Systems 12-06): it also hides the east trail end, which runs into
# nothing in the file - Shield fogs it too. The way on to a_d0102 (the deeper Weald, later in the story) is left shut.
WD = _base("SLUMBERING_WEALD")
WD["fog3d"] = {"color": [190, 202, 210], "near": 5, "far": 20}
_ex, _ey = _door_of("SLUMBERING_WEALD", "POSTWICK")
WD["art"][_ey][_ex] = "g"
WD["exits"]["g"] = "POSTWICK"
WD["scenes"] = [
    {"trigger": "enter", "condition": ["gl_weald_open", "not:gl_weald_in"], "flag": "gl_weald_in",
     "cast": [_cast("gl_hop.png", (63, 108), ["Hop: Wooloo! Wooloo, where are you?",
                                             "Hop: This fog's getting thicker... We'd better find it fast. Stick close!"],
                    leave=[56, 113])]},
    {"trigger": {"zone": [52, 110, 60, 116]}, "condition": ["gl_weald_in", "not:gl_weald_w1"], "flag": "gl_weald_s1",
     "cast": [_cast("gl_hop.png", (54, 113), ["Hop: Look out - something in the grass!"],
                    then="event:galar_weald_wild_1", leave=[41, 124])]},
    {"trigger": {"zone": [37, 120, 45, 128]}, "condition": ["gl_weald_w1", "not:gl_weald_w2"], "flag": "gl_weald_s2",
     "cast": [_cast("gl_hop.png", (40, 124), ["(A cry echoes through the trees...)", "Hop: Did you hear that? Another one!"],
                    then="event:galar_weald_wild_2", leave=[31, 127])]},
    {"trigger": {"zone": [27, 123, 35, 130]}, "condition": ["gl_weald_w2", "not:gl_weald_w3"], "flag": "gl_weald_s3",
     "cast": [_cast("gl_hop.png", (30, 127), ["(The cry again - louder now.)", "Hop: The Wooloo must be further in. Quick!"],
                    then="event:galar_weald_wild_3", leave=[24, 96])]},
    {"trigger": {"zone": [20, 90, 28, 99]}, "condition": ["gl_weald_w3", "not:gl_weald_mist"], "flag": "gl_weald_s4",
     "cast": [_cast("gl_hop.png", (24, 96), ["Hop: I can't see a thing in this fog...",
                                            "(A shape steps out of the mist. Its eyes shine - and it howls.)",
                                            "Hop: Wh-what is that?!"], then="event:galar_weald_mist", leave=[24, 94])]},
    {"trigger": {"zone": [20, 90, 28, 99]}, "condition": ["gl_weald_mist", "not:gl_weald_done"], "flag": "gl_weald_leon",
     "cast": [_cast("gl_leon.png", (24, 90), ["Leon: There you are! When you didn't come back, I came looking.",
                                             "Leon: The Wooloo's safe - Charizard found it. You're both all right?",
                                             "Leon: A Pokemon your moves couldn't touch, in the fog... Maybe the old stories"
                                             " are true.", "Leon: Come on. Let's get you two home."],
                    then="event:galar_weald_home")]},
]

# ======================================================================================================== Wild Area south
# Batch 2 (Bulbapedia's walkthrough, part 3): the train from Wedgehurst stops at the Wild Area Station - Wooloo on the
# tracks - so you walk to Motostoke across the southern Wild Area (one map, Shield's a_wr0101: Meetup Spot, Rolling
# Fields, Dappled Grove, Watchtower Ruins, East / West Lake Axewell, Axew's Eye, South / North Lake Miloch, Giant's Seat,
# Motostoke Riverbank). Sonia and Hop wait where the fields begin (MAIN_EV370: the Box Link); Hop waits again at the
# steps up to Motostoke. Each part has its own wild Pokemon, by the day's weather (galar_wild.py, dungeon._part_tables).
# The lakes need the Rotom Bike (later): Axew's Eye's TM stays out on its island till then.
WA = _base("WILD_AREA_SOUTH")
_letters = iter(LETTERS)
WA_STATION_DOOR = _door_of("WILD_AREA_SOUTH", "WILD_AREA_STATION")
_door(WA, *WA_STATION_DOOR, "gate", "station", _letters)
WA["rooms"] = {"station": _room("WILD_AREA_STATION", WA_STATION_DOOR)}
_ws = WA["rooms"]["station"]
_add(_ws, 10, 2, {"text": "Shop", "action": "SHOP", "_look": STAND_INS["tr0142_00_clerkM"]})
_add(_ws, 7, 2, _say("Railway staff", "Staff: The line to Motostoke's blocked by Wooloo, I'm afraid. It's a lovely walk"
                     " across the Wild Area, mind - head north and you can't miss it!", _look=RAILMAN))
_add(_ws, 9, 5, [   # (the backpacker by the door: 5 Poke Dolls, Bulbapedia part 3)
    {"text": "Backpacker", "action": "EVENT", "_look": STAND_INS["tr0050_00_backpacker"], "condition": ["not:gl_wa_dolls"],
     "event": {"lines": ["Backpacker: Some Wild Area Pokemon are far too strong to catch yet. Throw one of these and"
                         " you'll always get away!"], "gift_item": {"POKE_DOLL": 5}, "flag": "gl_wa_dolls"}},
    _say("Backpacker", "Backpacker: Dolls first, questions later. That's my motto!",
         _look=STAND_INS["tr0050_00_backpacker"], condition=["gl_wa_dolls"]),
])
_add(_ws, 3, 5, _say("Man", "The Wild Area's weather changes the Pokemon you meet. Rain brings out the water types!",
                     _look=STAND_INS["tr0155_00_muscle"]))
_add(_ws, 1, 2, _say("Girl", "Grown-ups say some Pokemon here are level 50! I'm staying by the station.",
                     _look=STAND_INS["tr0148_00_childrenF"]))
_ws["scenes"] = [
    {"trigger": {"zone": [1, 1, 12, 6]}, "condition": ["gl_train", "not:gl_wa_station"], "flag": "gl_wa_station",
     "cast": [_cast("gl_hop.png", (4, 2), ["Hop: Hang on - this isn't Motostoke! Why's the train stopped out here?"],
                    stay=True),
              _cast(RAILMAN[6:], (7, 2), ["Staff: Sorry, Challengers! A flock of Wooloo's wandered onto the tracks.",
                                         "Staff: No trains to Motostoke till they've moved on. You could always walk -"
                                         " it's just across the Wild Area!"], stay=True),
              _cast("gl_hop.png", (4, 2), ["Hop: The Wild Area! Lee's told me loads about it. Come on, mate - I'll meet"
                                          " you outside!"], leave=[10, 6])]},
]
_add(WA, 156, 246, {"text": "Pokemon Breeder", "action": "HEAL", "_look": STAND_INS["tr0043_00_breederF"],
                    "lines": ["Breeder: Your Pokemon look worn out! Let me help."]})
WA["scenes"] = [
    {"trigger": {"zone": [148, 234, 162, 248]}, "condition": ["gl_wa_station", "not:gl_wa_met"], "flag": "gl_wa_met",
     "cast": [_cast("gl_sonia.png", (156, 241), ["Sonia: There you are! I heard the trains had stopped, so I came out to"
                                                " meet you both.", "Sonia: Here - a little upgrade for your Rotom Phone."],
                    then="event:galar_box_link", stay=True),
              _cast("gl_hop.png", (155, 240), ["Hop: Motostoke's north, past the lakes. Wild Pokemon everywhere, mate -"
                                              " the strong ones roam right out in the open!", "Hop: Race you there!"],
                    leave=[154, 200]),
              _cast("gl_sonia.png", (156, 241), ["Sonia: See you in Motostoke! I'll be at the Pokemon Center."],
                    leave=[156, 249])]},
]
_add(WA, 154, 91, _say("Hop", "Hop: Motostoke's right up these steps! The stadium, the Gym Challenge - let's go!",
                       _look=HOP, condition=["gl_wa_met", "not:gl_moto_in"]))
_WA_CHAT = {"tr0048_00_angler": ["The lakes here hold all sorts. Wishiwashi, Magikarp... once I hooked a Gyarados!",
                                 "Fishing's best when it rains. The Pokemon come up for a look."],
            "tr0049_00_wondervogel": ["I've hiked every bit of the Wild Area. The Giant's Seat is the best view in Galar!",
                                      "Mind the big ones roaming outside the grass. They're far stronger than they look."],
            "tr0043_00_breederF": ["The Pokemon Dens glow when there's a Dynamax Pokemon inside. Exciting, isn't it?",
                                   "Watchtower Ruins! Nobody knows who built that old tower."],
            "tr0024_00_leagueStaffM": ["League staff, here to keep Challengers safe. Don't wander too far from the paths!",
                                       "The north half of the Wild Area opens to Challengers with a Fire Badge."]}
_used = {}
for _p in GEO["WILD_AREA_SOUTH"]["people"]:
    if _p.get("who") or _p["look"] not in _WA_CHAT or _p["name"].endswith(("REVIVE_NPC", "CAMP_KING", "BADRIVAL")):
        continue
    _n = _used.get(_p["look"], 0)
    _used[_p["look"]] = _n + 1
    _add(WA, _p["x"], _p["y"], _say(_WA_LOOK_NAME[_p["look"]], _WA_CHAT[_p["look"]][_n % 2],
                                    _look=STAND_INS[_p["look"]], no_tag=True))
# The item balls (contents from Serebii's Pokearth pages, matched to the spot each describes; the Dappled Grove's file
# ball at 19,145 has none listed there - left out).
for _x, _y, _f, _g, _nm in ((98, 255, "gl_wa_tm84", {"TM259": 1}, "TM84 (Tail Slap)"),
                            (52, 106, "gl_wa_maxrevive", {"MAX_REVIVE": 1}, "a Max Revive"),
                            (133, 151, "gl_wa_tm95", {"TM065": 1}, "TM95 (Air Slash)"),
                            (297, 192, "gl_wa_tm81", {"TM028": 1}, "TM81 (Bulldoze)"),
                            (296, 130, "gl_wa_leftovers", {"LEFTOVERS": 1}, "Leftovers"),
                            (282, 126, "gl_wa_thunder", {"THUNDER_STONE": 1}, "a Thunder Stone"),
                            (183, 43, "gl_wa_tm39", {"TM025": 1}, "TM39 (Facade)"),
                            (188, 51, "gl_wa_fire", {"FIRE_STONE": 1}, "a Fire Stone")):
    _ball(WA, _x, _y, _f, _g, _nm)
_trainers(WA, [(209, 212, "Pokemon Breeder Chloe", "l")])
WA_HIDDEN = {
    "145,186": "TINY_MUSHROOM", "145,187": "TINY_MUSHROOM", "140,235": "HONEY", "106,203": "TINY_MUSHROOM", "181,199":
    "POKE_BALLS", "226,223": "HONEY", "207,191": "POKE_BALLS", "188,167": "TINY_MUSHROOM", "193,218": "TINY_MUSHROOM",
    "107,190": "TINY_MUSHROOM", "85,222": "TINY_MUSHROOM", "152,234": "HONEY", "150,233": "POKE_BALLS", "149,234":
    "HONEY", "54,205": "TINY_MUSHROOM", "45,212": "FANCY_APPLE", "46,211": "FANCY_APPLE", "46,214": "TINY_MUSHROOM",
    "8,200": "TINY_MUSHROOM", "24,184": "FANCY_APPLE", "23,184": "FANCY_APPLE", "23,185": "FANCY_APPLE", "42,163":
    "HONEY", "22,151": "FANCY_APPLE", "23,152": "FANCY_APPLE", "23,144": "TINY_MUSHROOM", "9,185": "TINY_MUSHROOM",
    "8,185": "TINY_MUSHROOM", "40,211": "TINY_MUSHROOM", "36,215": "TINY_MUSHROOM", "37,215": "FANCY_APPLE", "27,219":
    "FANCY_APPLE", "25,202": "TINY_MUSHROOM", "40,151": "HONEY", "9,162": "PRETTY_FEATHER", "16,212": "FANCY_APPLE",
    "16,213": "FANCY_APPLE", "17,211": "FANCY_APPLE", "27,162": "FANCY_APPLE", "26,161": "FANCY_APPLE", "54,105":
    "REVIVE", "54,106": "POKE_BALLS", "22,128": "TINY_MUSHROOM", "96,98": "STARDUST", "183,135": "POKE_BALLS",
    "154,113": "REVIVE", "143,105": "PUNGENT_ROOT", "142,105": "PUNGENT_ROOT", "158,81": "REVIVE", "137,81":
    "PRETTY_FEATHER", "122,88": "TINY_MUSHROOM", "176,172": "PEARL", "169,176": "PEARL", "134,163": "PEARL", "114,137":
    "PEARL", "107,150": "PEARL", "82,151": "PUNGENT_ROOT", "81,152": "PUNGENT_ROOT", "98,132": "PUNGENT_ROOT", "99,131":
    "PUNGENT_ROOT", "69,120": "PEARL", "53,144": "PEARL", "40,190": "PEARL", "37,188": "PEARL", "38,183": "PEARL",
    "52,184": "PEARL", "71,180": "PEARL", "82,166": "TINY_MUSHROOM", "134,144": "FANCY_APPLE", "134,145": "FANCY_APPLE",
    "159,143": "PEARL", "160,145": "PEARL", "159,151": "RARE_CANDY", "135,145": "SWEET_APPLE", "244,125": "POKE_BALLS",
    "247,138": "HONEY", "196,151": "POKE_BALLS", "209,151": "PEARL", "221,172": "PEARL", "218,203": "PRISM_SCALE",
    "242,210": "PEARL", "235,193": "PEARL", "233,175": "TINY_MUSHROOM", "246,167": "PEARL", "261,144": "PEARL",
    "282,194": "REVIVE", "269,182": "PRETTY_FEATHER", "277,176": "PRETTY_FEATHER", "265,209": "PEARL", "251,187":
    "PEARL", "285,212": "PRETTY_FEATHER", "281,214": "PRETTY_FEATHER", "292,166": "POKE_BALLS", "265,154":
    "TINY_MUSHROOM", "298,155": "PRETTY_FEATHER", "285,81": "TINY_MUSHROOM", "285,82": "TINY_MUSHROOM", "271,108":
    "HONEY", "225,91": "TINY_MUSHROOM", "224,88": "REVIVE", "291,100": "POKE_BALLS", "213,79": "TINY_MUSHROOM",
    "184,106": "PEARL", "201,114": "PEARL", "241,111": "PEARL", "218,107": "PEARL", "192,56": "TINY_MUSHROOM", "205,21":
    "POKE_BALLS", "198,25": "PUNGENT_ROOT", "198,27": "PUNGENT_ROOT", "240,25": "PRETTY_FEATHER", "183,37": "REVIVE",
    "239,43": "POKE_BALLS", "216,29": "PRETTY_FEATHER"}
WA["hidden"] = WA_HIDDEN

# ============================================================================================================ Motostoke
# Batch 2 (Bulbapedia, part 4): up the steps from the Wild Area. Sonia meets you and takes you to the Pokemon Center
# (MAIN_EV0400 / 0411); Leon by the lift gives your partner's held item (0412); sign up at the stadium, where a boy in a
# hurry bumps into you (Bede); Team Yell blocks the Budew Drop Inn - two grunts, then a tag battle with Hop - till Marnie
# sends them off; a night at the inn; the opening ceremony on the pitch (Rose, Leon, the Gym Leaders); Hop's battle by
# the way to Route 3 (0525). Kabu's Gym (the file's g0101) and Route 3 are later batches.
MO = _base("MOTOSTOKE")
_letters = iter(LETTERS)
_mdoors = {}
for d in GEO["MOTOSTOKE"]["doors"]:
    if d.get("to"):
        _mdoors.setdefault(d["to"], (d["x"], d["y"]))
_MKIND = {"MOTOSTOKE_CENTER": ("center", "center"), "MOTOSTOKE_CENTER_2": ("center", "center_2"),
          "MOTOSTOKE_STADIUM": ("stadium", "stadium"), "MOTOSTOKE_INN": ("inn", "inn"),
          "MOTOSTOKE_STATION": ("gate", "station"), "MOTOSTOKE_BOUTIQUE": ("mart", "boutique"),
          "MOTOSTOKE_SALON": ("house", "salon"), "MOTOSTOKE_RESTAURANT": ("house", "restaurant")}
MO["rooms"] = {}
for _to, (_kind, _rn) in _MKIND.items():
    _door(MO, *_mdoors[_to], _kind, _rn, _letters)
    MO["rooms"][_rn] = _room(_to, _mdoors[_to], {"MOTOSTOKE_INN_HALL": "inn_hall"} if _to == "MOTOSTOKE_INN" else ())
_STADIUM = _mdoors["MOTOSTOKE_STADIUM"]
MO["rooms"]["inn_hall"] = _room("MOTOSTOKE_INN_HALL", _mdoors["MOTOSTOKE_INN"],
                                {"MOTOSTOKE_INN_ROOM_%d" % i: "inn_%d" % i for i in range(1, 5)})
for _i in range(1, 5):
    MO["rooms"]["inn_%d" % _i] = _room("MOTOSTOKE_INN_ROOM_%d" % _i, _mdoors["MOTOSTOKE_INN"],
                                       {"MOTOSTOKE_INN_HALL": "inn_hall"})
MO["rooms"]["pitch"] = _room("MOTOSTOKE_PITCH", _STADIUM)   # (no door in the file: the ceremony takes you there;
_px = next(y for y in range(len(MO["rooms"]["pitch"]["art"]) - 1, 0, -1) if MO["rooms"]["pitch"]["art"][y][103] in OPEN)
MO["rooms"]["pitch"]["art"][_px][103] = "v"   # the players' tunnel at its south end - the file's MAIN_EV0790_RETIRE - out)
MO["rooms"]["pitch"]["exits"]["v"] = "OUT:%d,%d" % _STADIUM
_mr = MO["rooms"]
# The inn's lobby and its hall: the file has no warp between them - stairs at the lobby's north-east corner and the hall's nook.
_mr["inn"]["art"][15][17] = "q"
_mr["inn"]["exits"]["q"] = "ROOM:inn_hall"
_mr["inn_hall"]["art"][1][22] = "q"
_mr["inn_hall"]["exits"]["q"] = "ROOM:inn"
for _rn in ("center", "center_2"):
    _add(_mr[_rn], 9, 5, {"text": "Nurse", "action": "HEAL", "_look": STAND_INS["tr0138_00_pc"]})
    _add(_mr[_rn], 13, 6, {"text": "Shop", "action": "SHOP", "_look": STAND_INS["tr0142_00_clerkM"]})
    _add(_mr[_rn], 4, 7, _say("Cafe waiter", "Waiter: Challengers from all over Galar stop here for a cuppa before the"
                              " ceremony!", _look=STAND_INS["tr0035_00_waiter"]))
_add(_mr["center"], 14, 9, _say("Girl", "Motostoke's built on steam! The gears turn the lifts and the whole city hums.",
                               _look=STAND_INS["tr0150_00_youngF"]))
_add(_mr["center"], 11, 9, _say("Sonia", "Sonia: Sign up at the stadium on the upper level - the lift's north of here."
                               " Good luck, you two!", _look=SONIA, condition=["gl_moto_center", "not:gl_registered"]))
_mr["center"]["scenes"] = [
    {"trigger": {"zone": [3, 7, 15, 12]}, "condition": ["gl_moto_in", "not:gl_moto_center"], "flag": "gl_moto_center_s",
     "cast": [_cast("gl_sonia.png", (11, 9), ["Sonia: Welcome to Motostoke's Pokemon Center! Every Challenger's first"
                                             " stop.", "Sonia: That Rotomi in the corner keeps your boxes, League Cards,"
                                             " Poke Jobs - all sorts."], then="event:galar_moto_center")]},
]
_add(_mr["station"], 10, 5, [
    _say("Station staff", "Staff: Trains to Wedgehurst run every hour, now the Wooloo are off the tracks!",
         _look=STAND_INS["tr0142_00_clerkM"], condition=["not:gl_ceremony"]),
    _ev("Station staff", STAND_INS["tr0142_00_clerkM"], {"lines": ["Staff: All aboard for Wedgehurst!"],
                                                        "travel": "WEDGEHURST", "land": ["station", 10, 5]},
        ["gl_ceremony"]),
])
_add(_mr["boutique"], 7, 5, _say("Boutique clerk", "Clerk: Welcome! Motostoke's latest styles, straight from the"
                                 " catwalk.", _look=STAND_INS["tr0051_00_women"]))
_add(_mr["salon"], 8, 6, _say("Stylist", "Stylist: A new look for the Gym Challenge? Come back when you've a badge or two"
                              " and we'll talk!", _look=STAND_INS["tr0051_00_women"]))
_add(_mr["restaurant"], 8, 2, _say("Waiter", "Waiter: Welcome to the restaurant. The Chairman himself dines here"
                                   " sometimes, you know.", _look=STAND_INS["tr0035_00_waiter"]))
_add(_mr["restaurant"], 5, 6, _say("Gentleman", "Chairman Rose built half of Galar's power plants. Motostoke owes him a lot.",
                                   _look=STAND_INS["tr0153_00_oldM"]))
# The stadium's front hall: sign-up (the receptionist), Bede on his way out; the morning after, the way to the pitch.
_add(_mr["stadium"], 23, 6, [
    _say("Receptionist", "Receptionist: Gym Challengers sign up here! Bring your endorsement.", _look=STAFF,
         condition=["not:gl_leon_item"]),
    _ev("Receptionist", STAFF, "galar_registered", ["gl_leon_item", "not:gl_registered"]),
    _say("Receptionist", "Receptionist: The opening ceremony's tomorrow morning! Rest up at the Budew Drop Inn.",
         _look=STAFF, condition=["gl_registered", "not:gl_inn_night"]),
    _say("Receptionist", "Receptionist: Good luck in the Gym Challenge! Turffield's Gym is the first.", _look=STAFF,
         condition=["gl_ceremony"]),
])
_mr["stadium"]["scenes"] = [
    {"trigger": {"zone": [19, 20, 27, 26]}, "condition": ["gl_leon_item", "not:gl_bede_met"], "flag": "gl_bede_met",
     "cast": [_cast(BEDE[6:], (23, 8), ["(A boy with curly hair strides past and almost walks into you.)",
                                       "???: Watch where you're going. Some of us have a Gym Challenge to win.",
                                       "???: Chairman Rose endorsed ME personally. Remember that."], leave=[23, 26])]},
    {"trigger": {"zone": [12, 2, 34, 22]}, "condition": ["gl_inn_night", "not:gl_ceremony"], "flag": "gl_pitch_go",
     "cast": [_cast(STAFF[6:], (25, 10), ["League staff: Challenger! The ceremony's about to start - this way, quick!"],
                    then="event:galar_to_pitch")]},
]
# The opening ceremony (the file's pitch, g0210; Bulbapedia, part 4): Chairman Rose, the Champion, the Gym Leaders - at the
# centre circle, where Shield's file stands them (CHAMPION 102,69; RIVAL 100,73; LEADER_HONO 104,73).
_mr["pitch"]["scenes"] = [
    {"trigger": "enter", "condition": ["gl_inn_night", "not:gl_ceremony"], "flag": "gl_ceremony_seen",
     "cast": [_cast(ROSE[6:], (104, 73), ["(The stands roar as the Challengers walk out onto the pitch.)",
                                          "Chairman Rose: Welcome, everyone, to the opening ceremony of the Gym"
                                          " Challenge!", "Chairman Rose: Let me introduce our Gym Leaders - and the"
                                          " unbeatable Champion, Leon!"], stay=True),
              _cast("gl_leon.png", (102, 69), ["Leon: Challengers! Beat the Gym Leaders, win the Champion Cup, and"
                                               " face me in the final. I'll be waiting!",
                                               "Leon: Now - let's all have a champion time!"], stay=True),
              _cast("gl_hop.png", (100, 73), ["Hop: Did you hear that crowd?! This is it, mate - the Gym Challenge"
                                              " starts now!"], then="event:galar_ceremony_done")]},
]
_add(_mr["inn"], 2, 8, [
    _say("Receptionist", "Receptionist: Please - these, er, fans won't let anyone near the desk!", _look=STAND_INS[
        "tr0153_00_oldM"], condition=["not:gl_yell_done"]),
    _ev("Receptionist", STAND_INS["tr0153_00_oldM"], "galar_inn_night", ["gl_yell_done", "not:gl_inn_night"]),
    _say("Receptionist", "Receptionist: Off to the stadium, Challenger! The ceremony won't wait.",
         _look=STAND_INS["tr0153_00_oldM"], condition=["gl_inn_night", "not:gl_ceremony"]),
    {"text": "Receptionist", "action": "HEAL", "_look": STAND_INS["tr0153_00_oldM"], "condition": ["gl_ceremony"]},
])
for _x, _y, _c in ((5, 18, ["gl_registered", "not:gl_yell_1"]), (6, 18, ["gl_registered", "not:gl_yell_2"]),
                   (7, 18, ["gl_registered", "not:gl_yell_3"])):
    _add(_mr["inn"], _x, _y, _say("Team Yell Grunt", "Grunt: Oi! No Challengers past this point!", _look=YELL,
                                  condition=_c))
_mr["inn"]["scenes"] = [
    {"trigger": {"zone": [2, 19, 17, 24]}, "condition": ["gl_registered", "not:gl_yell_1"], "flag": "gl_yell_s1",
     "cast": [_cast(YELL[6:], (5, 18), ["Grunt: Hold it! Team Yell's got the desk. No Challengers checking in tonight!",
                                       "Grunt: Fewer Challengers means more chance for our Marnie. Get lost!"],
                    then="event:galar_yell_1")]},
    {"trigger": {"zone": [2, 15, 17, 24]}, "condition": ["gl_yell_1", "not:gl_yell_2"], "flag": "gl_yell_s2",
     "cast": [_cast(YELL[6:], (6, 18), ["Grunt: You beat him? Lucky! Let's see you try me!"],
                    then="event:galar_yell_2")]},
    {"trigger": {"zone": [2, 15, 17, 24]}, "condition": ["gl_yell_2", "not:gl_yell_3"], "flag": "gl_yell_s3",
     "cast": [_cast("gl_hop.png", (9, 23), ["Hop: Two against one? Not on my watch! I'm with you, mate!"], stay=True),
              _cast(YELL[6:], (7, 18), ["Grunts: Two of us, two of you. Bring it!"], then="event:galar_yell_3")]},
    {"trigger": {"zone": [2, 15, 17, 24]}, "condition": ["gl_yell_3", "not:gl_yell_done"], "flag": "gl_yell_done",
     "cast": [_cast("gl_marnie.png", (13, 19), ["???: That's enough. You lot are embarrassin' me.",
                                               "???: Sorry about them. They're my fans - they get carried away.",
                                               "Marnie: I'm Marnie. Another Challenger. See you at the ceremony."],
                    leave=[9, 24]),
              _cast("gl_hop.png", (9, 23), ["Hop: Marnie... she seems all right. Shame about her fans!",
                                           "Hop: Let's check in - big day tomorrow!"], leave=[9, 24])]},
]
_add(_mr["inn_4"], 5, 4, [   # (the man in the inn's leftmost room: a Star Piece, Bulbapedia part 4)
    {"text": "Man", "action": "EVENT", "_look": STAND_INS["tr0151_00_middleM"], "condition": ["not:gl_inn_star"],
     "event": {"lines": ["Man: Gym Challengers! I love the energy. Here - take this, for luck."],
               "gift_item": {"STAR_PIECE": 1}, "flag": "gl_inn_star"}},
    _say("Man", "Man: Go get 'em, Challenger!", _look=STAND_INS["tr0151_00_middleM"], condition=["gl_inn_star"]),
])
_add(_mr["inn_1"], 5, 2, _say("Madam", "My son's a Gym Challenger! I've come to cheer him on at every stadium.",
                              _look=STAND_INS["tr0154_00_oldF"]))
_add(_mr["inn_hall"], 18, 6, _say("Young man", "The ceremony's broadcast on every telly in Galar. My nan's watching!",
                                  _look=STAND_INS["tr0149_00_youngM"]))
_folk(MO, "MOTOSTOKE")
MO["scenes"] = [
    {"trigger": {"zone": [52, 96, 60, 106]}, "condition": ["gl_wa_met", "not:gl_moto_in"], "flag": "gl_moto_in",
     "cast": [_cast("gl_sonia.png", (51, 88), ["Sonia: You made it! Welcome to Motostoke - the city of steam!",
                                              "Sonia: Come on, the Pokemon Center's just here. There's something I want"
                                              " to show you."], leave=list(_mdoors["MOTOSTOKE_CENTER"]))]},
    {"trigger": {"zone": [52, 48, 62, 53]}, "condition": ["gl_moto_center", "not:gl_leon_item"], "flag": "gl_leon_lift",
     "cast": [_cast("gl_leon.png", (57, 50), ["Leon: There you are! Off to sign up for the Gym Challenge?",
                                             "Leon: The stadium's at the top of the lift. Before you go -"],
                    then="event:galar_leon_item", leave=[56, 45])]},
    {"trigger": {"zone": [2, 39, 12, 44]}, "condition": ["gl_ceremony", "not:gl_hop_battle_3"], "flag": "gl_hop_r3",
     "cast": [_cast("gl_hop.png", (7, 42), ["Hop: There you are! Route 3's just ahead, then Turffield - the first Gym!",
                                           "Hop: But first, a battle. Let's see who's the better Challenger!"],
                    then="event:galar_hop_battle_3")]},
]
_add(MO, 56, 36, {"text": "Ball Guy", "action": "EVENT", "_look": BALL_GUY, "condition": ["not:gl_ball_guy"],
                  "event": {"lines": ["Ball Guy: Welcome, Challenger! Ball Guy's here to cheer you on! Have a ball!",
                                      "You received a Poke Ball!"], "gift_item": {"balls": 1}, "flag": "gl_ball_guy"}})
_add(MO, 8, 42, _say("Hop", "Hop: Route 3 leads to the Galar Mine, then Turffield. See you at the first Gym, mate!",
                     _look=HOP, condition=["gl_hop_battle_3"]))
for _x, _y, _f, _g, _nm in ((42, 30, "gl_mo_burnheal", {"BURN_HEAL": 3}, "3 Burn Heals"),
                            (20, 45, "gl_mo_silk", {"SILK_SCARF": 1}, "a Silk Scarf"),
                            (22, 53, "gl_mo_tm02", {"TM233": 1}, "TM02 (Pay Day)"),
                            (27, 70, "gl_mo_glasses", {"BLACK_GLASSES": 1}, "Black Glasses"),
                            (12, 73, "gl_mo_great", {"GREAT_BALL": 3}, "3 Great Balls")):
    _ball(MO, _x, _y, _f, _g, _nm)
MO["hidden"] = {"72,87": "POKE_BALLS", "52,65": "SUPER_POTION", "42,80": "NUGGET", "62,49": "PARALYZE_HEAL",
                "36,73": "REVIVAL_HERB", "69,36": "REPEL", "33,53": "X_ACCURACY", "17,50": "POKE_DOLL"}
# The Wild Area's steps and Motostoke's south gate (a warp both ways in the file).
_wx, _wy = _door_of("WILD_AREA_SOUTH", "MOTOSTOKE")
WA["art"][_wy][_wx] = "m"
WA["exits"]["m"] = "MOTOSTOKE"
_mx, _my = _mdoors["WILD_AREA_SOUTH"]
MO["art"][_my][_mx] = "m"
MO["exits"]["m"] = "WILD_AREA"

# ================================================================================================================ joins
_link("POSTWICK", PW, "ROUTE_1", R1)
_link("ROUTE_1", R1, "WEDGEHURST", WH)
_link("WEDGEHURST", WH, "ROUTE_2", R2)
_link("ROUTE_2_LAKESIDE", LK, "ROUTE_2", R2, chars=("h", "j"))
# Route 2 opens once Sonia's given you the Pokedex (Bulbapedia, part 2).
WH["barred"] = [{"tiles": [[x, y] for y, r in enumerate(WH["art"]) for x, c in enumerate(r) if c == ">"],
                 "look": "unseen", "until": {"condition": ["gl_pokedex"]},
                 "lines": ["(Route 2 lies ahead. Leon said to meet him at the research lab first.)"]}]

MAPS = {"POSTWICK": PW, "GALAR_ROUTE_1": R1, "WEDGEHURST": WH, "GALAR_ROUTE_2": R2, "GALAR_ROUTE_2_LAKESIDE": LK,
        "SLUMBERING_WEALD": WD, "WILD_AREA": WA, "MOTOSTOKE": MO}
for _m in MAPS.values():
    _m["art"] = ["".join(r) for r in _m["art"]]
    for _rm in (_m.get("rooms") or {}).values():
        _rm["art"] = ["".join(r) for r in _rm["art"]]
