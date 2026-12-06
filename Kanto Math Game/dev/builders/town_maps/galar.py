"""Galar's walkable maps (12-06, the pilot): Pokemon Shield's own ground and models at 2 m a tile (rooms 1 m), live 3D.

The layout comes from galar_geo.json, which kanto_handoff/galar_rom_tools/galar_import.py writes from Jordan's own Shield
file (the walk grid from the game's own floor / wall collision; doors from its warps, paired both ways; people with their
spot at every story stage; signs, triggers, items) and each map's live 3D scene (assets/sw_3d, "sw_ground/<scene>.png").
This file adds what the file can't say in our words: who each person is and what they say, what each door opens, the
story. People are fan-made 2D sheets (dev/builders/galar_people.py, gl_*.png); stand-ins (kx_ townsfolk) are listed in
STAND_INS until Jordan's sheets come (questions/GALAR.md 11). Plan: kanto_handoff/ROADMAP_GALAR.md.

Map keys: Galar's menu-era area keys (POSTWICK, GALAR_ROUTE_1, WEDGEHURST), so the walked maps take their place.

The pilot (Sword / Shield's opening, in our words): you wake in Postwick; Mum sends you out - Hop is waiting, his brother
Leon (the Champion) comes home today; along Route 1 to Wedgehurst station, where Leon steps off the train to a crowd;
back to Postwick, where in Hop's garden Leon lets you pick your first partner (Grookey, Scorbunny or Sobble); Hop picks
the one strong against yours and battles you. Then on to Wedgehurst - the rest of Galar is still its menu (Route 2 and
on) till the batches walk it. Flags gl_*; events src/world/story_events.py (galar_*).
"""
import json
import os

GEO = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "galar_geo.json"), encoding="utf-8"))
LETTERS = "ABCEFGHIJKLMOPQRSTUVWYZ"          # (building letters: not D, N or X)
OPEN = '.",s'
STARTED = "received_starter_galar"
KEYS = {"ROUTE_1": "GALAR_ROUTE_1"}   # (geo key -> map key where the plain name is taken)

# The cast's sheets (gl_*.png: dev/builders/galar_people.py).
HOP, LEON, SONIA = "sheet:gl_hop.png", "sheet:gl_leon.png", "sheet:gl_sonia.png"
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
}
# Hop's first battle (Shield's trainer file: Hop takes the starter strong against yours, Lv. 5; story_events galar_hop_battle).
HOP_BATTLE = {"flag": "gl_hop_battled", "heal": True, "battle": {
    "name": "{rival_name}", "class": "PKMN_TRAINER", "sprite": "{rival_character}", "team": [813], "levels": [5],
    "team_choice": {"810": [813], "813": [816], "816": [810]}, "rewards": {"balls": 5},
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


def _link(a_key, a, b_key, b):
    """Join two maps that meet in the file's world on one line: every tile open on both sides."""
    ga, gb = GEO[a_key], GEO[b_key]
    (ax, az), (bx, bz) = ga["origin"], gb["origin"]
    if az + ga["h"] == bz:
        pairs = [((x, ga["h"] - 1), (x + ax - bx, 0), "v", "^") for x in range(ga["w"])]
    elif bz + gb["h"] == az:
        pairs = [((x, 0), (x + ax - bx, gb["h"] - 1), "^", "v") for x in range(ga["w"])]
    else:
        raise ValueError("%s and %s don't meet" % (a_key, b_key))
    n = 0
    for (x1, y1), (x2, y2), ca, cb in pairs:
        if 0 <= x2 < gb["w"] and a["art"][y1][x1] in OPEN and b["art"][y2][x2] in OPEN:
            a["art"][y1][x1], b["art"][y2][x2] = ca, cb
            a["edge_to"]["%d,%d" % (x1, y1)] = [x2, y2]
            b["edge_to"]["%d,%d" % (x2, y2)] = [x1, y1]
            n += 1
    assert n, "%s / %s: no open tile on the shared line" % (a_key, b_key)
    a["exits"][ca], b["exits"][cb] = KEYS.get(b_key, b_key), KEYS.get(a_key, a_key)


def _room(key, out_xy, links=()):
    """A room: its door back outside ("v" -> OUT at the town's door) and its stairs to other rooms (ROOM:name)."""
    m = _base(key, room=True)
    chars = iter("^<>ghijkqr")
    seen = set()
    for d in GEO[key]["doors"]:
        if (d["x"], d["y"]) in seen:
            continue
        seen.add((d["x"], d["y"]))
        if d.get("to") in ("POSTWICK", "WEDGEHURST"):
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
               "lines": ["Hop: Then I'll take this one - it's got the edge on yours!",
                         "Hop: Come on, our first ever battle! Lee, watch this!"],
               "then": "event:galar_hop_battle"}]},
    {"trigger": "enter", "condition": ["gl_hop_battled", "not:gl_pilot_end"], "flag": "gl_pilot_end",
     "cast": [{"sheet": "gl_leon.png", "from": [29, 10], "to": "player", "heal": True,
               "lines": ["Leon: What a battle! You two are going to keep each other on your toes.",
                         "Leon: Here - your Pokemon could do with a rest. Good as new!",
                         "Leon: The Gym Challenge needs an endorsement, and that's not something I hand out lightly.",
                         "Leon: Prove yourselves first. Wedgehurst's the place to start - the Pokemon Center, the lab, and"
                         " Route 2 beyond, where Professor Magnolia lives."]}]},
]
_add(PW, 29, 10, [
    _ev("Leon", LEON, {"starter": "GALAR"}, ["gl_leon_arrived", "not:" + STARTED]),
    _say("Leon", "Leon: Have a champion time out there! Wedgehurst first - then Route 2 and the Professor.", _look=LEON,
         condition=[STARTED]),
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
    _say("Hop", "Hop: Next time I'll win for sure! See you in Wedgehurst!", _look=HOP, condition=["gl_hop_battled"]),
])
_add(PW, 25, 9, _say("Boy", "My dad says Leon used to train his Charmander right here in the fields!",
                     _look=STAND_INS["tr0145_00_infantM"], no_tag=True))
_add(PW, 19, 17, _say("Farmer", "Mind the Wooloo! They wander all over the village roads.",
                      _look=STAND_INS["tr0151_00_middleM"], no_tag=True))
# The Slumbering Weald's gate (the file's z_t0101_GATE, shut): batch 1 opens it.
_wg = [(x, y) for x, y in _open(PW) if x <= 4 and y >= 24]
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
_add(_w["station"], 10, 2, _say("Station staff", "Staff: Trains to Motostoke run from here - but the line's for Gym"
                                " Challengers and ticket holders today.", _look=STAND_INS["tr0142_00_clerkM"]))
_add(_w["station"], 4, 5, _say("Traveller", "I came all the way from Hammerlocke to see the Champion step off the train!",
                               _look=STAND_INS["tr0149_00_youngM"]))
_add(_w["boutique"], 7, 5, _say("Boutique clerk", "Clerk: Welcome! New clothes come in once you've been on a journey or"
                                " two. Do come back!", _look=STAND_INS["tr0051_00_women"]))
_add(_w["boutique"], 5, 8, _say("Girl", "I'm getting a cap just like Leon's. Except not as big.",
                                _look=STAND_INS["tr0148_00_childrenF"]))
_add(_w["lab"], 22, 5, _say("Lab notice", "(Pokemon Research Lab, Wedgehurst. The professor's assistant is out on"
                            " Route 2 today.)", _look="unseen"))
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

# ================================================================================================================ joins
_link("POSTWICK", PW, "ROUTE_1", R1)
_link("ROUTE_1", R1, "WEDGEHURST", WH)
# Wedgehurst's north and east roads lead on to Route 2 (still its menu till batch 1 walks it).
_r2 = [(x, y) for x, y in _open(WH) if y == 0 or x == len(WH["art"][0]) - 1]
for x, y in _r2:
    WH["art"][y][x] = ">"
WH["exits"][">"] = "GALAR_ROUTE_2"
WH["barred"] = [{"tiles": [[x, y] for x, y in _r2],
                 "look": "unseen", "until": {"condition": ["gl_hop_battled"]},
                 "lines": ["(Route 2 lies ahead. Better meet Leon first - and get a Pokemon of your own!)"]}]

MAPS = {"POSTWICK": PW, "GALAR_ROUTE_1": R1, "WEDGEHURST": WH}
for _m in MAPS.values():
    _m["art"] = ["".join(r) for r in _m["art"]]
    for _rm in (_m.get("rooms") or {}).values():
        _rm["art"] = ["".join(r) for r in _rm["art"]]
