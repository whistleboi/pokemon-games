"""Alola's walkable maps (11-30, the pilot): Ultra Moon's own walk area, drawn by its own 3D models (live 3D only).

The layout comes from alola_geo.json, which kanto_handoff/alola_rom_tools/alola_import.py writes from Jordan's Ultra Moon
file: the walk grid (the game's floor and walls at 105 units a tile, smgrid.py), doors (its warps), people by its own
numbers, and the live 3D scene each map stands in (assets/3d/alola, smexport3d.py: "sm_ground/<scene>.png" is its key).
This file adds what the file can't say in our words: who each person is and what they say, what each door opens, and the
story's scenes. People are fan-made 2D sprites (dev/builders/alola_people.py, al_*.png). A person left out of the tables
below is not placed. Decisions: kanto_handoff/questions/ALOLA.md; plan: ROADMAP_ALOLA.md."""
import json
import os

GEO = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "alola_geo.json"), encoding="utf-8"))
# (12-17: dry beach the file's grid calls water - undrawn_tiles.json's "sand" lists - is sand before anyone is placed, so
#  swimmers, splashes and Totems asked for "in the water" stand in what is)
for _n, _t in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "undrawn_tiles.json"), encoding="utf-8")).items():
    if _n.startswith("sand "):
        _gr = GEO[_n[5:].replace(":", "_").upper()]
        _rs = [list(r) for r in _gr["rows"]]
        for _x, _y in (map(int, q.split(",")) for q in _t.split()):
            if _rs[_y][_x] == "o":
                _rs[_y][_x] = "."
        _gr["rows"] = ["".join(r) for r in _rs]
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
    """The map's live 3D scene: Ultra Moon's own models (assets/3d/alola/<scene>.npz)."""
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


def route(key, people, exits=None, doors=None, rooms=None, trainers=None, extra_trainers=(), **more):
    """A route, walked on the route maps (dungeon.py): exits / doors as town() (routes take rooms too: dungeon.py
    with_rooms); trainers {person n: (name in the area's trainer_pool, sight)}: they stand where the file has them;
    extra_trainers [(x, y, name, facing "u"/"d"/"l"/"r", sight)]: one the file stands elsewhere (its own zone's state)."""
    g = _geo(key)
    rows, ppl = _place(g, people)
    out, buildings, inside = _doors(g, rows, doors, exits)
    spots, moves = [], {}
    for p_ in g["people"]:
        t = (trainers or {}).get(p_["n"])
        if t:
            spots.append((p_["y"], p_["x"], t[0]))
            moves["%d,%d" % (p_["x"], p_["y"])] = {"m": "face", "d": FACE.get(p_["dir"], "d"), "s": max(1, int(t[1]))}
    for x, y, name, face, sight in extra_trainers:
        spots.append((y, x, name))
        moves["%d,%d" % (x, y)] = {"m": "face", "d": face, "s": max(1, int(sight))}
    for y, x, _n in spots:
        rows[y][x] = "X"
    m = {"art": ["".join(r) for r in rows], "exits": out, "roofs": _picture(g), "signs": [], "people": ppl, "edge_to": {}}
    if spots:
        m["trainer_spots"] = [n for _y, _x, n in sorted(spots)]
        m["moves"] = moves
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
MOM, KUKUI, HAU, HALA, LILLIE = "b2_mom.png", "al_kukui.png", "al_hau.png", "al_hala.png", "al_lillie.png"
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
LAB_SCENES = [   # (day 3: USUM's Pokemon Research Lab)
    {"trigger": "enter", "condition": ["sm_cosmog_secret", "not:sm_rotom_dex"], "flag": "sm_lab_visit",
     "cast": [{"sheet": KUKUI, "from": [10, 13], "to": "player",
               "lines": ["Kukui: Alola! Welcome to my lab, cousin. Mind lending me your Pokedex? I've got new parts for it.",
                         "(Kukui fits the parts - and the Pokedex buzzes to life. A Rotom has moved in!)",
                         "Rotom Dex: Bzzt! Hello! I'm the Rotom Dex, at your service, zzt!"],
               "then": "event:sm_rotom_dex", "stay": True},
              {"sheet": HAU, "from": [10, 18], "to": "player",
               "lines": ["Hau: Alola! Ooh, what's up in the loft?",
                         "Lillie: That's... where I'm staying. Please don't go up there!",
                         "Kukui: Head over to the Trainers' School, cousins - it's the place to learn the basics.",
                         "(Outside, the sky goes dark for a moment. Lillie: An eclipse? Kukui: There wasn't one forecast today...)"],
               "leave": [10, 18]}]},
]
BEDROOM_SCENES = [   # (zone 35, your own room off the main room: USUM wakes you here)
    {"trigger": "enter", "condition": ["not:sm_home_morning"], "flag": "sm_home_morning", "cast": [],
     "call": ["Mrrowr! (Meowth pads in and nudges you awake.)",
              "Mom: Alola, sleepyhead! Our first day in Alola - come and see!"]},
]
HOME_SCENES = [   # (in order: each plays once, the next day's on the next visit home)
    {"trigger": "enter", "condition": ["sm_hala_met", "not:sm_day1_done"], "flag": "sm_day1_done", "cast": [],
     "call": ["Mom: Welcome home! So this is your partner... Meowth, be nice!",
              "Mom: You both look worn out. Off to bed - the festival's tomorrow!"]},
    {"trigger": "enter", "condition": ["sm_day1_done", "not:sm_day2_start"], "flag": "sm_day2_start", "cast": [],
     "call": ["(The next day. The doorbell rings - and Professor Kukui lets himself in.)",
              "Kukui: Alola! Ready for the festival, cousin? Before we head to Iki Town, there's something I want to show you.",
              "Kukui: I'll wait for you outside!"]},
    {"trigger": "enter", "condition": ["sm_z_ring", "not:sm_day2_done"], "flag": "sm_day2_done", "cast": [],
     "call": ["Mom: A Z-Ring from the kahuna himself? And an island challenge! Oh, sweetie, I'm so proud of you.",
              "Mom: Get some sleep. Something tells me tomorrow's going to be a big day too."]},
    {"trigger": "enter", "condition": ["sm_day2_done", "not:sm_lillie_guide"], "flag": "sm_lillie_guide", "cast": [],
     "call": ["(The next day. The doorbell rings again - this time it's Lillie.)",
              "Lillie: Good morning! The professor asked me to show you the way to his Pokemon Research Lab.",
              "Mom: Oh, so you're Lillie! Thank you for looking after my child. Have fun, you two!"],
     "then": "event:sm_mom_money"},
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
    {"trigger": "enter", "condition": ["sm_day2_start", "not:sm_catch_lesson"], "flag": "sm_catch_lesson",
     "cast": [{"sheet": KUKUI, "from": [107, 9], "to": "player",
               "lines": ["Kukui: Now that you've got a partner, you can catch wild Pokemon too! Watch me and Rockruff.",
                         "(Rockruff weakens a wild Pokemon, and Kukui's Poke Ball catches it.)",
                         "Kukui: Woo! Weaken it first, then throw. Here - these'll get you started."],
               "then": "event:sm_catch_gift", "leave": [113, 0]}]},
    {"trigger": "enter", "condition": ["sm_lillie_guide", "not:sm_cosmog_secret"], "flag": "sm_cosmog_secret",
     "cast": [{"sheet": LILLIE, "from": [107, 9], "to": "player",
               "lines": ["Lillie: About Nebby... it's a Pokemon called Cosmog. It's very rare, from somewhere very far away.",
                         "Lillie: Nebby saved me from people who wanted its power. Please - keep it a secret, and what happened on the bridge.",
                         "Lillie: The lab is down on the beach, to the south. I'll go on ahead!"],
               "leave": [120, 40]}]},
]
ROUTE_1_SCENES = [
    {"trigger": {"zone": [13, 0, 19, 6]}, "condition": ["sm_catch_lesson", "not:sm_strangers"], "flag": "sm_strangers",
     "cast": [], "call": ["(Two strangers in strange suits stand at the top of the stairs.)",
                          "Stranger: ...So this is Alola. The light here is so very bright.",
                          "Stranger: We must find it - the Blinding One. ...Oh! Alola to you. Excuse us."]},
    {"trigger": {"zone": [13, 0, 19, 6]}, "condition": [STARTED, "not:sm_hau_battled"], "flag": "sm_hau_meet",
     "cast": [{"sheet": HAU, "from": [16, 1], "to": "player",
               "lines": ["Boy: Alola! Hey, you've got a Pokemon! I'm Hau - Tutu's the kahuna here!",
                         "Hau: Kukui let you pick first? No worries - I'll take this one. It's weak to yours, so it's fair!",
                         "Hau: Hey, wanna battle? It'll be my first ever!"],
               "heal": True, "then": "event:sm_hau_battle", "stay": True}]},
]
IKI_SCENES = [
    {"trigger": "enter", "condition": ["sm_catch_lesson", "not:sm_festival"], "flag": "sm_festival",
     "cast": [{"sheet": HALA, "from": [23, 24], "to": "player",
               "lines": ["Hala: Alola! Welcome to the festival. Alola is four islands, each with a guardian deity.",
                         "Hala: Tonight we give thanks to Melemele's guardian, Tapu Koko, with a battle in its honour!"],
               "stay": True},
              {"sheet": HAU, "from": [44, 46], "to": "player", "heal": True,
               "lines": ["Hau: There you are! We're the ones battling on the stage tonight!",
                         "Kukui: Battle with everything you've got, cousins - Tapu Koko's watching!",
                         "Hau: Me and my partner have been training all day. Let's go!"],
               "then": "event:sm_hau_battle2", "stay": True}]},
    {"trigger": {"zone": [0, 0, 79, 50]}, "condition": ["sm_hau_battled2", "not:sm_z_ring"], "flag": "sm_z_ring_scene", "cast": [],
     "call": ["(From somewhere far off, Tapu Koko cries out over the crowd.)",
              "Hala: Hear that? The guardian approves! And that stone you found... I made it into something for you.",
              "Hala: A Z-Ring. With a Z-Crystal it draws out a Pokemon's deepest power - its Z-Power.",
              "Hala: Tapu Koko must have a mission for you. Take on the island challenge!",
              "Kukui: I'll explain everything soon. For now, let's get you home."], "then": "event:sm_z_ring"},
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
# Trainers (Ultra Moon's 25 Jimmy, 459 Audrey, 28 Oliver; their teams in alola_area_data's trainer_pool): Jimmy and
# Audrey stand where the file's Youngster (model 942) and Lass (900, up on the cliffs over the bay) people are; Oliver,
# whom these zones don't hold, by the grass near the Iki Town path (Bulbapedia's part 2 lists him on Route 1).
ALOLA_ROUTE_1 = route("ALOLA_ROUTE_1", {}, scenes=ROUTE_1_SCENES, trainers={15: ("Youngster Jimmy", 3), 20: ("Lass Audrey", 3)},
                      extra_trainers=[(38, 9, "Preschooler Oliver", "l", 3)])
OUTSKIRTS_ROOMS = {
    "home": room("ALOLA_R1_ROOM_36", {}, (302, _out("HAUOLI_OUTSKIRTS", 301)),
                 links={305: ("1", "ROOM:home_37"), 304: ("3", "ROOM:home_38"), 303: ("4", "ROOM:bedroom")},
                 extra_people=[(11, 8, HOME_MOM)],
                 scenes=HOME_SCENES),
    "bedroom": room("ALOLA_R1_ROOM_35", {}, (0, ""), links={301: ("v", "ROOM:home")}, scenes=BEDROOM_SCENES),
    "home_37": room("ALOLA_R1_ROOM_37", {}, (0, ""), links={307: ("v", "ROOM:home")}),
    "home_38": room("ALOLA_R1_ROOM_38", {}, (0, ""), links={308: ("v", "ROOM:home")}),
    "lab": room("ALOLA_R1_ROOM_46", {}, (301, _out("HAUOLI_OUTSKIRTS", 302)), links={302: ("3", "ROOM:lab_b1")},
                scenes=LAB_SCENES),
    "lab_b1": room("ALOLA_R1_ROOM_47", {}, (0, ""), links={301: ("3", "ROOM:lab")}),
}
def _town_trainer(name, cls, sprite, sheet, team, levels, flag, won, after, cond=()):
    """A trainer on a town map (the town walker has no trainer spots): talk to them for their battle, once."""
    return [{"text": name, "action": "EVENT", "_look": "sheet:" + sheet, "condition": list(cond) + ["not:" + flag],
             "event": {"flag": flag, "lines": ["%s: Hey! You're a Trainer too? Let's battle!" % name.split()[-1]],
                       "battle": {"name": name, "class": cls, "sprite": sprite, "team": list(team), "levels": list(levels),
                                  "rewards": {"balls": 1}, "dialogue": {"player_won": [won]}}}},
            _say(name, after, _look="sheet:" + sheet, condition=list(cond) + [flag])]


# The outskirts' trainers (Ultra Moon's 26 Kevin, 1 Madison, 512 Natasha; Bulbapedia part 2: by the grass north of the
# beach and on the sand), standing where the file's Youngster (943), Lass (896) and swimmer (929) people are.
OUTSKIRTS_PEOPLE = {
    13: _town_trainer("Youngster Kevin", "YOUNGSTER", "sm_youngster_gen7.png", "kx_youngster.png", [686], [6], "sm_tr_kevin",
                      "Kevin: Whoa, you're good!", "Kevin: Inkay's Topsy-Turvy... I'll get it working next time!", [STARTED]),
    11: _town_trainer("Lass Madison", "LASS", "sm_lass_gen7.png", "kx_lass.png", [734], [6], "sm_tr_madison",
                      "Madison: My Yungoos! You win this time.", "Madison: Yungoos just loves to eat. Like me!", [STARTED]),
    12: _town_trainer("Swimmer Natasha", "SWIMMER", "sm_swimmerf_gen7.png", "kx_swimmer_f.png", [278], [7], "sm_tr_natasha",
                      "Natasha: Splash! You swept me away!", "Natasha: The sea here is so warm. I could swim all day!", [STARTED]),
}
HAUOLI_OUTSKIRTS = town("HAUOLI_OUTSKIRTS", OUTSKIRTS_PEOPLE, {301: ("house", "home"), 302: ("house", "lab")}, OUTSKIRTS_ROOMS,
                        scenes=OUTSKIRTS_SCENES,
                        split=True)   # (split: its parts are reached through Route 1 and Hau'oli, as in the game)
_link("IKI_TOWN", IKI_TOWN, "ALOLA_ROUTE_1", ALOLA_ROUTE_1)
_link("ALOLA_ROUTE_1", ALOLA_ROUTE_1, "HAUOLI_OUTSKIRTS", HAUOLI_OUTSKIRTS)   # (Hau'oli City joins the outskirts below: _link_near)

# --------------------------------------------------------------------------------------------------------- Mahalo Trail
# Field set 13 (zone 19): the winding path from Iki Town's north stairs (warp 301) up to Plank Bridge (302 -> zone 20,
# field set 14: MAHALO_BRIDGE; its 302 north leads on to the Ruins of Conflict, later).
MAHALO_TRAIL = town("MAHALO_TRAIL", {}, {}, {}, exits={301: ("v", "IKI_TOWN"), 302: ("^", "MAHALO_BRIDGE")},
                    scenes=MAHALO_SCENES)
MAHALO_BRIDGE = town("MAHALO_BRIDGE", {}, {}, {}, exits={301: ("v", "MAHALO_TRAIL")}, scenes=BRIDGE_SCENES)

MAPS = {"MAHALO_TRAIL": MAHALO_TRAIL, "MAHALO_BRIDGE": MAHALO_BRIDGE, "IKI_TOWN": IKI_TOWN, "ALOLA_ROUTE_1": ALOLA_ROUTE_1, "HAUOLI_OUTSKIRTS": HAUOLI_OUTSKIRTS}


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
# (11-30 main: these doors are on the Hau'oli Outskirts since Route 1 was split as USUM names it - a town map's rooms)
HAUOLI_OUTSKIRTS["rooms"].update({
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
})
_rooms_out(HAUOLI_OUTSKIRTS, {"school": _route_door(HAUOLI_OUTSKIRTS, "HAUOLI_OUTSKIRTS", 305, "school"),
                              "center": _route_door(HAUOLI_OUTSKIRTS, "HAUOLI_OUTSKIRTS", 303, "center")})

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


_link_near("HAUOLI_CITY", HAUOLI_CITY, "HAUOLI_OUTSKIRTS", HAUOLI_OUTSKIRTS)


# ------------------------------------------------------------------------------------------------ batch 1: the story
# USUM part 2 (Bulbapedia's walkthrough): Kukui brings you to the Trainers' School; Teacher Emily's challenge - beat
# four students (Hiromi by the incinerator, Joey in the west grass, Mia in the west classroom, then Rising Star Joseph on
# the courts, who gives TM01 Work Up = our TM230), then Emily herself on 2F (her starter beats yours). In Hau'oli: Team
# Skull at the malasada shop (you and Hau one grunt each), then Ilima's battle (his Smeargle's move beats your starter:
# trainers 52 / 215 / 216, one person option each, shown by world:alola_starter). Teams, levels and moves: Ultra Moon's
# trainers (smcontent: 21 Hiromi, 22 Joey, 24 Mia, 436 Joseph, 485-487 Emily, 47 / 19 the grunts, 52 / 215 / 216 Ilima).
# B0_DONE: the stand-in for the pilot's end (Hau's festival battle, Tapu Koko) - main's real flag goes here.
B0_DONE = "sm_rotom_dex"   # (11-30 main: the pilot's last flag - the Rotom Dex at Kukui's lab, day 3)
_SCHOOL_KIDS = ("al_school_hiromi", "al_school_joey", "al_school_mia")


def _fight(name, cls, sprite, team, levels, moves, won, balls=1, **kw):
    b = {"name": name, "class": cls, "sprite": sprite, "team": team, "levels": levels, "rewards": {"balls": balls},
         "dialogue": {"player_won": [won]}}
    if moves:
        b["movesets"] = {str(s): m for s, m in moves.items()}
    b.update(kw)
    return b


def _student(text, look, flag, cond, lines, battle, after):
    """A trainer who battles once (a person option: the battle, then what they say after)."""
    return [{"text": text, "action": "EVENT", "_look": look, "condition": [B0_DONE, "not:" + flag] + list(cond),
             "event": {"lines": lines, "flag": flag, "battle": battle}},
            _say(text, after, _look=look, condition=[flag])]


def _people(m, key, people):
    """The file's people (by their number in key's geo) onto a map already built (its exits kept)."""
    rows, ppl = _place(GEO[key], people)
    art = [list(r) for r in m["art"]]
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c == "N":
                art[y][x] = "N"
    m["art"], m["people"] = ["".join(r) for r in art], ppl


_KUKUI, _LILLIE = "sheet:al_kukui.png", "sheet:al_lillie.png"
_school = HAUOLI_OUTSKIRTS["rooms"]["school"]
_people(_school, "ALOLA_SCHOOL_62", {
    1: [_say("Professor Kukui", "Kukui: Welcome to the Trainers' School! You'll learn plenty here, cousin.",
             "Kukui: Your Pokemon share what they learn - Exp. Share is in your Options, yeah?",
             _look=_KUKUI, condition=[B0_DONE, "not:al_school_done"]),
        _say("Professor Kukui", "Kukui: Woo! Beating Emily on your first day! Hau'oli City's just west - go see it!",
             _look=_KUKUI, condition=["al_school_done"])],
    2: {"text": "Lillie", "action": "HEAL", "_look": _LILLIE, "condition": [B0_DONE]},
    12: _say("Teacher Emily", "Emily: Battle four of my students: by the incinerator, in the west grass, in the west "
             "classroom, and the Rising Star on the courts. Then come and find me!",
             _look="sheet:hg_middlewoman1.png", condition=[B0_DONE, "not:al_school_joseph"]),
    10: _student("Youth Athlete Hiromi", "sheet:kx_rising_star_f.png", "al_school_hiromi", (),
                 ["Hiromi: Teacher said to battle you! I'm fast, you know."],
                 _fight("Youth Athlete Hiromi", "ATHLETE", "triathlete_f.png", [438], [7],
                        {438: ["FAKE-TEARS", "FLAIL"]}, "Hiromi: Aww... I'll run off my frustration!"),
                 "Hiromi: The incinerator's hot - I train by it to get used to tough spots!"),
    9: _student("Youngster Joey", "sheet:kx_youngster.png", "al_school_joey", (),
                ["Joey: You're the new kid! Let's see what you've got!"],
                _fight("Youngster Joey", "YOUNGSTER", "sm_youngster_gen7.png", [2015], [7],
                       {2015: ["POUND", "POISON-GAS"]}, "Joey: My Grimer... it's still the best!"),
                "Joey: Alolan Grimer have crystals in their mouths, from the toxins they eat."),
    11: [{"text": "Rising Star Joseph", "action": "EVENT", "_look": "sheet:kx_rising_star_m.png",
          "condition": [B0_DONE, "not:al_school_joseph"] + ["not:" + f for f in _SCHOOL_KIDS],
          "event": {"lines": ["Joseph: Beat Hiromi, Joey and Mia first. Then I'll take you on!"]}},
         {"text": "Rising Star Joseph", "action": "EVENT", "_look": "sheet:kx_rising_star_m.png",
          "condition": [B0_DONE, "not:al_school_joseph"] + list(_SCHOOL_KIDS),
          "event": {"lines": ["Joseph: You beat the others? Then you face the top student!"], "flag": "al_school_joseph",
                    "battle": _fight("Rising Star Joseph", "ACE_TRAINER", "sm_acetrainer_gen7.png", [23], [8],
                                     {23: ["WRAP", "BITE"]}, "Joseph: You're the real deal. Take this!", balls=2)}},
         {"text": "Rising Star Joseph", "action": "EVENT", "_look": "sheet:kx_rising_star_m.png",
          "condition": ["al_school_joseph", "not:al_school_tm"],
          "event": {"lines": ["Joseph: It's TM230 - Work Up. It raises Attack and Sp. Atk!",
                              "{player_name} received TM230 (Work Up)!",
                              "(Over the PA:) Will the new student please come to the second floor?"],
                    "gift_item": {"TM230": 1}, "flag": "al_school_tm"}},
         _say("Rising Star Joseph", "Joseph: Emily's on the second floor. Good luck!", _look="sheet:kx_rising_star_m.png",
              condition=["al_school_tm"])],
})
_c58 = HAUOLI_OUTSKIRTS["rooms"]["school_58"]
_people(_c58, "ALOLA_SCHOOL_58", {
    1: _student("Preschooler Mia", "sheet:kx_preschooler_f.png", "al_school_mia", (),
                ["Mia: I'm the class helper! Battle me!"],
                _fight("Preschooler Mia", "PRESCHOOLER", "sm_preschoolerf.png", [11], [7], {11: ["HARDEN", "TACKLE"]},
                       "Mia: My Metapod tried its best..."),
                "Mia: Metapod just hardens. But one day it'll be a Butterfree!")})
_EMILY = {"725": [728], "728": [722], "722": [725]}   # (yours -> hers: Ultra Moon 485-487, the starter that beats yours)
_2f = HAUOLI_OUTSKIRTS["rooms"]["school_2f"]
_people(_2f, "ALOLA_SCHOOL_56", {
    1: [{"text": "Teacher Emily", "action": "EVENT", "_look": "sheet:hg_middlewoman1.png",
         "condition": ["al_school_tm", "not:al_school_done"],
         "event": {"lines": ["Emily: You beat all four of my students! Now a test from the teacher herself!"],
                   "flag": "al_school_done",
                   "battle": _fight("Teacher Emily", "TEACHER", "sm_teacher_gen7.png", [728], [10],
                                    {722: ["TACKLE", "LEAFAGE"], 725: ["SCRATCH", "EMBER"], 728: ["POUND", "WATER-GUN"]},
                                    "Emily: Top marks! You're ready for the island challenge.", balls=3,
                                    team_choice=_EMILY)}},
        _say("Teacher Emily", "Emily: Captain Ilima came by - he's looking forward to your trial in Verdant Cavern!",
             _look="sheet:hg_middlewoman1.png", condition=["al_school_done"])],
    3: _say("Professor Kukui", "Kukui: Lillie wants to show you Hau'oli City. It's just west along the road!",
            _look=_KUKUI, condition=["al_school_done"]),
})

# Hau'oli: the Skull grunts outside the malasada shop, then Ilima (his house is the city's south-west corner).
_ILIMA = "sheet:al_ilima.png"
_ILIMA_TEAM = ([734, 235], [10, 11])
_HAU_SKULL = [
    {"text": "Team Skull Grunt", "action": "EVENT", "_look": "sheet:al_skull_m.png",
     "condition": ["al_school_done", "not:al_hauoli_skull"],
     "event": {"lines": ["Hau: Those are the malasadas I told you about - huh?",
                         "Team Skull Grunt: Yo yo! Hand over those island challenge amulets!",
                         "Hau: Two of them? I'll take this one - you get the other!"],
               "flag": "al_hauoli_skull",
               "battle": _fight("Team Skull Grunt", "SKULL", "sm_skullgrunt.png", [41], [9], None,
                                "Grunt: Ugh... We're outta here! Skull out!", balls=2)}},
] + [
    {"text": "Captain Ilima", "action": "EVENT", "_look": _ILIMA,
     "condition": ["al_hauoli_skull", "not:al_ilima_battled", "world:alola_starter:%d" % yours],
     "event": {"lines": ["Ilima: Bravo! Team Skull is no match for you. I'll heal your Pokemon - then show me what "
                         "you can do before my trial!"], "heal": True, "flag": "al_ilima_battled",
               "battle": _fight("Captain Ilima", "TRIAL_CAPTAIN", "sm_ilima.png", *_ILIMA_TEAM,
                                {734: ["TACKLE", "PURSUIT", "LEER"], 235: [move, "TACKLE"]},
                                "Ilima: Superb! I'll be waiting in Verdant Cavern, past Route 2.", balls=3,
                                is_boss_battle=True)}}
    for yours, move in ((722, "EMBER"), (725, "WATER-GUN"), (728, "LEAFAGE"))
] + [_say("Captain Ilima", "Ilima: My trial waits in Verdant Cavern - north up Route 2. Good luck!",
          _look=_ILIMA, condition=["al_ilima_battled"])]


def _add_person(m, x, y, opt):
    """Someone more on a built map: an "N" at (x, y), its option slotted in the reading order the walker pairs them by."""
    ns = sorted((b, a) for b, r in enumerate(m["art"]) for a, c in enumerate(r) if c == "N")
    i = sum(1 for t in ns if t < (y, x))
    m["art"][y] = m["art"][y][:x] + "N" + m["art"][y][x + 1:]
    m["people"].insert(i, opt)


_add_person(HAUOLI_CITY, 64, 52, _HAU_SKULL)   # (the street in front of the malasada shop, door 312 at 63,49)
_add_person(HAUOLI_CITY, 62, 52, _say("Hau", "Hau: Malasadas! After all that battling we've earned some, right?",
                                      _look="sheet:al_hau.png", condition=["al_hauoli_skull"]))
MAPS["HAUOLI_CITY"] = HAUOLI_CITY


# ------------------------------------------------------------------------------------------------ batch 1: items
# Ultra Moon's own: the ED pack's EI records (alola_import "items": the item id, hidden or a ball). A ball on a shut
# tile is left for its batch (Hau'oli's yards behind the "wet paint" gates: TM49, Tiny Mushroom, Revive; the outskirts'
# Nest Ball behind the Tauros rocks). The Plates hidden in Hau'oli and the school are found after Nanu's grand trial
# (Bulbapedia's Hau'oli page): NANU_DONE is the stand-in till batch 9 sets it.
NANU_DONE = "al_nanu_grand_trial"
_ITEM_KEYS = {"Poké Ball": "balls", "TM49": "TM277",   # (Gen 7's TMs by their move in our numbers: 49 Echoed Voice,
              "TM05": "TM172", "TM31": "TM058", "TM46": "TM018", "TM79": "TM284", "TM83": "TM285", "TM100": "TM288",
              "TM23": "TM179", "TM24": "TM126", "TM28": "TM095", "TM29": "TM120", "TM39": "TM036", "TM41": "TM276", "TM57": "TM023", "TM59": "TM261", "TM61": "TM107", "TM64": "TM281", "TM88": "TM070",
              "TM36": "TM148", "TM62": "TM014", "TM80": "TM086", "TM81": "TM105", "TM03": "TM054",
              "TM53": "TM119", "TM86": "TM081", "TM72": "TM048", "TM74": "TM180", "TM85": "TM270",
              "TM84": "TM083", "TM13": "TM135", "TM55": "TM188", "TM93": "TM147", "TM99": "TM079", "TM50": "TM157"}   # (12-02,
#  items_pp: 84 Poison Jab, 13 Ice Beam, 55 Scald, 93 Wild Charge, 99 Dazzling Gleam, 50 Overheat - Lanakila, Poni)   # (12-01: Energy Ball,
#  Grass Knot, Volt Switch, Gyro Ball, Dream Eater - the encyclopedia's Alola card)   # (batch 9: 36 Sludge Bomb,
#  62 Acrobatics, 80 Rock Slide, 81 X-Scissor, 03 Psyshock)   # (11-30 main: 23 Smack Down, 24 Thunderbolt, 28 Leech Life,
#  29 Psychic, 39 Rock Tomb, 41 Torment, 57 Charge Beam, 59 Brutal Swing, 61 Will-O-Wisp, 64 Explosion, 88 Sleep Talk)
#  05 Roar, 31 Brick Break, 46 Thief, 79 Frost Breath, 83 Infestation, 100 Confide)


def _item_key(name):
    name = name.replace("�", "é")
    if name in _ITEM_KEYS:
        return _ITEM_KEYS[name]
    key = "".join(c if c.isalnum() else "_" for c in name.upper().replace("É", "E").replace("'", "")).strip("_")
    while "__" in key:   # (12-02: "X Sp. Atk" came out X_SP__ATK, an item with no name - our X_SP_ATK)
        key = key.replace("__", "_")
    return key


def _items(m, key, prefix, water=False):
    """key's geo items onto map m (a town or a room): balls as people, hidden ones in "hidden"."""
    rows = m["art"]
    for it in GEO[key].get("items") or []:
        x, y, name = it["x"], it["y"], it["name"]
        if not (0 <= y < len(rows) and 0 <= x < len(rows[0])) or not name:
            continue
        k = _item_key(name)
        if it["hidden"]:
            if rows[y][x] == "c":
                continue
            m.setdefault("hidden", {})["%d,%d" % (x, y)] = "POKE_BALLS" if k == "balls" else k   # (walk_town's word)
            if name.endswith(" Plate"):
                m.setdefault("hidden_when", {})["%d,%d" % (x, y)] = [NANU_DONE]
            continue
        if (water and rows[y][x] == "c") or rows[y][x] == "X":   # (a ball just off the walk grid - a rock in the lake - or under a
            #  trainer's spot (alola_canon, 12-01): the nearest open tile within 2)
            near = [(abs(a_ - x) + abs(b_ - y), a_, b_) for b_ in range(max(0, y - 2), min(len(rows), y + 3))
                    for a_ in range(max(0, x - 2), min(len(rows[0]), x + 3)) if rows[b_][a_] in ('."so' if water else '."s')]
            if near:
                _d, x, y = min(near)
        if rows[y][x] not in ('."so' if water else '."s'):   # (water: a ball out on a lake, reached with Lapras - Brooklet Hill)
            continue
        flag = "al_item_%s_%d" % (prefix, it["flag"])
        _add_person(m, x, y, {"text": "Poke Ball", "action": "EVENT", "no_tag": True, "flag_condition": "not " + flag,
                              "event": {"lines": ["You found %s!" % ("a Poke Ball" if k == "balls" else k if k.startswith("TM") and k != name
                                                       else name.replace("�", "é"))],   # (a TM by our own number: 12-01)
                                        "gift_item": {k: 1}, "flag": flag}})


_items(HAUOLI_CITY, "HAUOLI_CITY", "hauoli")
_items(HAUOLI_OUTSKIRTS["rooms"]["school"], "ALOLA_SCHOOL_62", "school")
_items(HAUOLI_OUTSKIRTS, "HAUOLI_OUTSKIRTS", "outskirts")

# (main, the pilot's day 3: after the lab Lillie shows you round Route 1's Pokemon Center - USUM part 2)
HAUOLI_OUTSKIRTS["rooms"]["center"].setdefault("scenes", []).append(
    {"trigger": "enter", "condition": ["sm_rotom_dex", "not:sm_center_tour"], "flag": "sm_center_tour", "cast": [],
     "call": ["Lillie: This is a Pokemon Center. The nurse at the counter will heal your Pokemon for free, any time.",
              "Lillie: The PC on the counter keeps the Pokemon you catch, and the Poke Mart sells Potions and Poke Balls.",
              "Lillie: There's even a cafe! ...The Trainers' School is just up the road. Good luck!"]})

# ===================================================================================================== batch 2 (alola-ahead)
# Route 2 (field set 5) from Hau'oli's north exit to Route 3; Route 3 (field set 4) the cliff loop above Iki Town (whose
# map holds the path down); Kala'e Bay east of it (the shore only: the bay is for a Poke Ride); places of their own:
# Hau'oli Cemetery, the Berry Fields (+ the farmhouse), Melemele Meadow, Seaward Cave, Verdant Cavern (+ the Totem's den).
# Ways by the file's warps ("dest"): Route 2 301 Berry Fields, 302 Verdant Cavern, 304 the motel (+ upstairs), 305 / 306
# houses, 307 the Pokemon Center, 309 the cemetery; Route 3 302 the Meadow; the Meadow 301 Seaward Cave; Seaward Cave 302
# Kala'e Bay. Big Wave Beach (west of Route 2, x < 60) is batch 3: a menu edge till then.


def _center_people(key):
    """A Pokemon Center's nurse and Mart clerks by their scripts (66 the nurse, 64 the clerks: every USUM Center)."""
    out, shop = {}, 0
    for p in GEO[key]["people"]:
        if p["script"] == 66:
            out[p["n"]] = dict(_CENTER[1])
        elif p["script"] == 64:
            out[p["n"]] = {"text": "Shop" + " " * shop, "action": "SHOP"}
            shop += 1
    return out


ALOLA_ROUTE_2 = route("ALOLA_ROUTE_2", {}, exits={302: ("e", "VERDANT_CAVERN"), 309: ("f", "HAUOLI_CEMETERY")},
                      doors={301: ("house", "berry_fields"), 304: ("house", "motel"), 305: ("house", "house_72"),
                             306: ("house", "house_73"), 307: ("center", "center")},
                      rooms={"berry_fields": _room("BERRY_FIELDS", {}, 7, {302: "berry_house"}),
                             "berry_house": _room("BERRY_FIELDS_HOUSE", {}, None, {301: "berry_fields"}),
                             "motel": _room("ALOLA_R2_ROOM_49", {}, 7, {302: "motel_2f"}),
                             "motel_2f": _room("ALOLA_R2_ROOM_50", {}, None, {303: "motel"}),
                             "house_72": _room("ALOLA_R2_ROOM_72", {}, 7),
                             "house_73": _room("ALOLA_R2_ROOM_73", {}, 7),
                             "center": _room("ALOLA_R2_ROOM_79", _center_people("ALOLA_R2_ROOM_79"), 7)})
_rooms_out(ALOLA_ROUTE_2, {r: tuple(int(v) for v in xy.split(",")) for xy, r in ALOLA_ROUTE_2["inside"].items()})
_edge(ALOLA_ROUTE_2, "s", "HAUOLI_CITY")      # (Hau'oli's north exit, warp 302, leads here: its crop ends at z 145)
_edge(ALOLA_ROUTE_2, "w", "BIG_WAVE_BEACH")   # (batch 3)

ALOLA_ROUTE_3 = route("ALOLA_ROUTE_3", {}, exits={302: ("e", "MELEMELE_MEADOW")})
KALAE_BAY = route("KALAE_BAY", {}, exits={304: ("e", "SEAWARD_CAVE")})
HAUOLI_CEMETERY = route("HAUOLI_CEMETERY", {}, exits={301: ("e", "ALOLA_ROUTE_2")})
MELEMELE_MEADOW = route("MELEMELE_MEADOW", {}, exits={302: ("e", "ALOLA_ROUTE_3"), 301: ("f", "SEAWARD_CAVE")})
MELEMELE_MEADOW["art"][25] = MELEMELE_MEADOW["art"][25][:11] + '"' + MELEMELE_MEADOW["art"][25][12:]   # (the hidden
#  tunnel: the gap in the rock wall at the meadow's south-west corner, 10,25 - its walls close it in the file)
SEAWARD_CAVE = route("SEAWARD_CAVE", {}, exits={301: ("e", "MELEMELE_MEADOW"), 302: ("f", "KALAE_BAY")})
VERDANT_CAVERN = route("VERDANT_CAVERN", {}, exits={301: ("e", "ALOLA_ROUTE_2")}, doors={302: ("house", "den")},
                       rooms={"den": _room("VERDANT_CAVERN_DEN", {}, 33)})
_rooms_out(VERDANT_CAVERN, {r: tuple(int(v) for v in xy.split(",")) for xy, r in VERDANT_CAVERN["inside"].items()})

_link_near("ALOLA_ROUTE_2", ALOLA_ROUTE_2, "ALOLA_ROUTE_3", ALOLA_ROUTE_3)
_link_near("ALOLA_ROUTE_3", ALOLA_ROUTE_3, "KALAE_BAY", KALAE_BAY)


def _link_down(a_key, a, b_key, b, ca, cb):
    """_link for a above b with exit characters of its own (ca on a's bottom edge, cb on b's top edge): Iki Town's top
    edge already has "^" to Mahalo Trail."""
    ga, gb = GEO[a_key], GEO[b_key]
    assert ga["origin"][1] + ga["h"] == gb["origin"][1]
    ra, rb = [list(r) for r in a["art"]], [list(r) for r in b["art"]]
    off = ga["origin"][0] - gb["origin"][0]
    n = 0
    for x in range(ga["w"]):
        x2 = x + off
        if 0 <= x2 < gb["w"] and ra[ga["h"] - 1][x] in '.",s' and rb[0][x2] in '.",s':
            ra[ga["h"] - 1][x], rb[0][x2] = ca, cb
            a["edge_to"]["%d,%d" % (x, ga["h"] - 1)] = [x2, 0]
            b["edge_to"]["%d,%d" % (x2, 0)] = [x, ga["h"] - 1]
            n += 1
    if n:
        a["exits"][ca], b["exits"][cb] = b_key, a_key
    a["art"], b["art"] = ["".join(r) for r in ra], ["".join(r) for r in rb]
    return n


_link_down("ALOLA_ROUTE_3", ALOLA_ROUTE_3, "IKI_TOWN", IKI_TOWN, "v", "u")   # (Route 3's cliff path down to Iki's east trail)
MAPS.update({"ALOLA_ROUTE_2": ALOLA_ROUTE_2, "ALOLA_ROUTE_3": ALOLA_ROUTE_3, "KALAE_BAY": KALAE_BAY,
             "HAUOLI_CEMETERY": HAUOLI_CEMETERY, "MELEMELE_MEADOW": MELEMELE_MEADOW, "SEAWARD_CAVE": SEAWARD_CAVE,
             "VERDANT_CAVERN": VERDANT_CAVERN})

# batch 2's story (USUM parts 3-4, in our words). Ilima's trial (Verdant Cavern's dens + the Totem) waits on Jordan's
# answers (questions via main); TRIAL_DONE is its flag - till then the barricade at Route 2's north end stays shut.
# Order after the trial: Kukui on Route 3 looking for Lillie -> the Meadow (Lillie: Nebby went into the tunnel) ->
# Seaward Cave (Nebby found; the Ultra Recon Squad's Furfrou: Dulse on the Sun side, Soliera on the Moon side, Ultra
# Moon trainers 649 / 648, Lv. 13) -> Route 3: Hau's battle (12-14: his starter, weak to yours, Lv. 13 + Noibat + Pikachu)
# -> Kukui sends you to Hala's grand trial. The people are the file's own (by their scripts: 20 Ilima, 2 Kukui, 5 / 177
# Lillie, 219 Hau, 346-349 the Ultra Recon Squad's group).
TRIAL_DONE = "al_ilima_trial"
SIDE_SUN = "world:alola_story:version_sun"   # (src/world/alola_story.py)
_HAU = "sheet:al_hau.png"
_people(ALOLA_ROUTE_2, "ALOLA_ROUTE_2", {
    1: [_say("Captain Ilima", "Ilima: My trial waits inside Verdant Cavern. The Pokemon in there are fierce - stock up "
             "on Potions first!", _look=_ILIMA, condition=["not:" + TRIAL_DONE]),
        _say("Captain Ilima", "Ilima: The barricade is open. Route 3 is just ahead - Kukui was asking after you.",
             _look=_ILIMA, condition=[TRIAL_DONE])]})
ALOLA_ROUTE_2["barred"] = [{"tiles": [[x, y] for y, r in enumerate(ALOLA_ROUTE_2["art"]) for x, c in enumerate(r) if c == ">"],
                            "until": {"condition": [TRIAL_DONE]}, "look": "unseen",
                            "lines": ["A barricade blocks the way to Route 3. Ilima's trial in Verdant Cavern comes first."]}]
_people(ALOLA_ROUTE_3, "ALOLA_ROUTE_3", {
    5: [_say("Professor Kukui", "Kukui: Have you seen Lillie? She ran off after Nebby. Try the side path past the "
             "bridge - it leads into Melemele Meadow.", _look=_KUKUI, condition=["not:al_nebby_found"]),
        _say("Professor Kukui", "Kukui: You found Nebby! Now it's time for the kahuna himself - head back to Iki Town "
             "for Hala's grand trial!", _look=_KUKUI, condition=["al_nebby_found"])],
    2: [{"text": "Hau", "action": "EVENT", "_look": _HAU, "condition": ["al_nebby_found", "not:al_r3_hau"],
         "event": {"lines": ["Hau: There you are! You found Nebby? Awesome! Now let's see how strong you've gotten!"],
                   "flag": "al_r3_hau",
                   "battle": _fight("Pokemon Trainer Hau", "PKMN_TRAINER", "sm_hau.png", [728, 714, 25], [13, 11, 12], None,
                                    "Hau: Whoa! You're getting really tough!", balls=3,
                                    team_choice={"722": [728, 714, 25], "725": [722, 714, 25], "728": [725, 714, 25]})}},
        _say("Hau", "Hau: Grandpa's grand trial is next! I can't wait to see you take it on!", _look=_HAU,
             condition=["al_r3_hau"])]})
_add_person(MELEMELE_MEADOW, 13, 24, _say("Lillie", "Lillie: Nebby flew into that gap in the rocks... It's a tunnel! "
                                           "Could you go after it, please?", _look=_LILLIE,
                                           condition=["not:al_nebby_found"]))   # (by the tunnel; the file's own spot,
#  7,9 on the raised walkway, is out of reach of the walk grid)
_RECON = [
    {"text": "Ultra Recon Squad", "action": "EVENT", "condition": ["not:al_nebby_found", cond],
     "event": {"lines": ["Lillie: Nebby! There you are!",
                         "A strange pair stands by the water - the Ultra Recon Squad. They are searching for someone "
                         "strong enough to protect what they call the Blinding One.",
                         "%s: Show us how strong your Poke Ball's partner is." % who],
               "flag": "al_nebby_found",
               "battle": _fight("Ultra Recon Squad %s" % who, "PKMN_TRAINER", sprite, [676], [13], None,
                                "%s: So this is how Alola's Trainers battle. Keep the little one safe." % who, balls=3)}}
    for cond, who, sprite in ((SIDE_SUN, "Dulse", "sm_dulse.png"), ("not:" + SIDE_SUN, "Soliera", "sm_soliera.png"))]
_people(SEAWARD_CAVE, "SEAWARD_CAVE", {
    1: _say("Lillie", "Lillie: Thank you for finding Nebby! Let's head back to Route 3.", _look=_LILLIE,
            condition=["al_nebby_found"]),
    2: _RECON})

# Ilima's trial (Jordan 11-30, questions/ALOLA.md 13-14: the dens walked as in USUM; the full Totem battle - engine card
# clean-main-alola-totem-battles reads "totem": {"aura", "ally"}; till then it plays as a boss battle). Bulbapedia's USUM
# part 3: the first two dens (the file's EB records 905 / 904) each hold a Pokemon that attacks when inspected (Yungoos
# on the Sun side, Alolan Rattata on the Moon side, Lv. 11); the third pops out of a den on the upper level (902), runs
# into one to the west (901), then back toward the first; the Skull grunts meet you crossing back (trainer 43: Drowzee
# Lv. 11), block the other dens, and corner it in the first den (Gumshoos / Alolan Raticate Lv. 11). Then the Totem's den
# (zone 34): Totem Gumshoos / Raticate Lv. 12, aura +1 Defense, its ally Yungoos / Rattata Lv. 10 on turn 1; Ilima gives
# the Normalium Z and ten Great Balls; outside, Kukui shows you Z-Moves. The dens are holes in the rock: each is "seen"
# from the open tile in front of it (an unseen person).
_SUN = SIDE_SUN
_MOON = "not:" + SIDE_SUN
_DEN_MON = ((_SUN, 734, ["SAND-ATTACK", "TACKLE", "HYPER-FANG"]), (_MOON, 2001, None))
_DEN_MON3 = ((_SUN, 735, ["SAND-ATTACK", "BITE", "SUPER-FANG", "LEER"]), (_MOON, 2002, None))


def _den_battle(flag, mons, level, lines, cond):
    out = []
    for side, sid, moves in mons:
        out.append({"text": "Den", "action": "EVENT", "_look": "unseen", "no_tag": True,
                    "condition": list(cond) + ["not:" + flag, side],
                    "event": {"lines": lines, "flag": flag,
                              "battle": {"name": "Wild Pokemon", "class": "POKEMON", "sprite": "sm_hau.png", "team": [sid],
                                         "levels": [level], "rewards": {"balls": 0}, "is_boss_battle": True,
                                         "no_catch": True, **({"movesets": {str(sid): moves}} if moves else {}),
                                         "dialogue": {"player_won": ["(The Pokemon flees deeper into the cave.)"]}}}})
    return out


def _den_note(flag_cond, lines, flag=None):
    o = {"text": "Den", "action": "EVENT", "_look": "unseen", "no_tag": True, "condition": list(flag_cond),
         "event": {"lines": lines}}
    if flag:
        o["event"]["flag"] = flag
    return o


_people(VERDANT_CAVERN, "VERDANT_CAVERN", {
    5: [_say("Captain Ilima", "Ilima: Defeat the three Pokemon hiding in this cave's dens, then claim the Z-Crystal on "
             "the pedestal beyond. And beware - a Totem Pokemon waits at the end!", _look=_ILIMA,
             condition=["not:" + TRIAL_DONE]),
        _say("Captain Ilima", "Ilima: Splendid work. Your trial is complete!", _look=_ILIMA, condition=[TRIAL_DONE])]})
_add_person(VERDANT_CAVERN, 20, 43, _den_battle("al_den1", _DEN_MON, 11, ["(Something stirs in the den...)"], []) + [
    _den_note(["al_den1", "not:al_trial_grunt"], ["(The den is empty now.)"])] + _den_battle(
    "al_den3", _DEN_MON3, 11, ["(The last Pokemon is cornered in the first den - it attacks!)"], ["al_trial_grunt"]))
_add_person(VERDANT_CAVERN, 24, 28, [_den_note(["not:al_den1"], ["(A dark den. Better check the first one first.)"])]
            + _den_battle("al_den2", _DEN_MON, 11, ["(A Pokemon bursts out of the den!)"], ["al_den1"]))
# (the hopper, seen: Jordan 13 - it pops out of the upper den (902, 25,4) and flies into the west one (901, 2,13); out
#  again there and back toward the first den (905, 19,43). Two scenes over the map, the den Pokemon by side.)
VERDANT_CAVERN["scenes"] = [
    {"trigger": {"zone": [20, 3, 28, 8]}, "condition": ["al_den2", "not:al_den_hop", side], "flag": "al_den_hop",
     "cast": [{"sheet": "mon:%d" % sid, "from": [25, 5], "path": [[25, 5], [18, 5], [10, 6], [6, 10], [3, 12]], "fly": True,
               "lines": ["(A Pokemon pops out of the den... and dashes off into a den to the west!)"]}]}
    for side, sid in ((_SUN, 735), (_MOON, 2002))] + [
    {"trigger": {"zone": [4, 8, 9, 12]}, "condition": ["al_den_hop", "not:al_den_hop2", side], "flag": "al_den_hop2",
     "cast": [{"sheet": "mon:%d" % sid, "from": [3, 12], "path": [[3, 12], [7, 20], [12, 28], [17, 36], [20, 42]], "fly": True,
               "lines": ["(It darts out again - and races back toward the first den!)"]}]}
    for side, sid in ((_SUN, 735), (_MOON, 2002))]
_add_person(VERDANT_CAVERN, 19, 16, [
    {"text": "Team Skull Grunt", "action": "EVENT", "_look": "sheet:al_skull_m.png",
     "condition": ["al_den_hop2", "not:al_trial_grunt"],
     "event": {"lines": ["Team Skull Grunt: Yo! Team Skull's here to wreck your trial!"],
               "flag": "al_trial_grunt",
               "battle": _fight("Team Skull Grunt", "SKULL", "sm_skullgrunt.png", [96], [11], {96: ["POUND"]},
                                "Grunt: Tch... Fine! Then we'll block these dens - see how you like that!", balls=2)}},
    _say("Team Skull Grunt", "Grunt: We're blocking the dens! ...Wait, it ran into the first one? Aw, man.",
         _look="sheet:al_skull_m.png", condition=["al_trial_grunt", "not:" + TRIAL_DONE])])
_TOTEM = [
    {"text": "Pedestal", "action": "EVENT", "_look": "unseen", "no_tag": True, "condition": ["al_den3", "not:" + TRIAL_DONE, side],
     "event": {"lines": ["(A Z-Crystal glitters on the pedestal. As you reach for it, a piercing gaze stops you cold...)",
                         "The Totem %s attacks! Its aura flares up!" % name],
               "flag": TRIAL_DONE,
               "battle": {"name": "Totem %s" % name, "class": "POKEMON", "sprite": "sm_hau.png", "team": [sid], "levels": [12],
                          "movesets": {str(sid): moves}, "rewards": {"balls": 0}, "is_boss_battle": True, "no_catch": True,
                          "held": ["PECHA_BERRY"],   # (USUM's Totem holds one)
                          "totem": {"aura": {"DEF": 1}, "ally": {"id": ally, "level": 10}},
                          "dialogue": {"player_won": ["(The Totem %s backs down. The Z-Crystal is yours to take!)" % name]}}}}
    for side, name, sid, ally, moves in ((_SUN, "Gumshoos", 735, 734, ["SUPER-FANG", "BITE", "TACKLE", "SCARY-FACE"]),
                                        (_MOON, "Raticate", 2002, 2001, ["SUPER-FANG", "BITE", "FURY-SWIPES", "SCARY-FACE"]))]
_den = VERDANT_CAVERN["rooms"]["den"]
_add_person(_den, 17, 8, _TOTEM)
_people_den = {1: [_say("Captain Ilima", "Ilima: The Totem Pokemon waits beyond. Show me your strength!", _look=_ILIMA,
                        condition=["not:" + TRIAL_DONE]),
                   {"text": "Captain Ilima", "action": "EVENT", "_look": _ILIMA, "condition": [TRIAL_DONE, "not:al_normalium"],
                    "event": {"lines": ["Ilima: Bravo! You've cleared my trial! The Normalium Z is yours - and these "
                                        "Great Balls too.", "{player_name} received the Normalium Z!",
                                        "{player_name} received 10 Great Balls!"],
                              "gift_item": {"NORMALIUM_Z": 1, "GREAT_BALL": 10}, "flag": "al_normalium", "heal": True}},
                   _say("Captain Ilima", "Ilima: The barricade on Route 2 is open. Onward to Route 3!", _look=_ILIMA,
                        condition=["al_normalium"])]}
for _p in GEO["VERDANT_CAVERN_DEN"]["people"]:
    if _p["n"] in _people_den:
        _add_person(_den, _p["x"], _p["y"], _people_den[_p["n"]])
ALOLA_ROUTE_2.setdefault("scenes", []).append(   # (USUM part 3: an Ekans lunges out of the first tall grass, Lv. 10)
    {"trigger": {"zone": [3, 108, 9, 113]}, "condition": ["not:al_r2_ekans"], "flag": "al_r2_ekans_seen",
     "cast": [{"sheet": "mon:23", "from": [6, 108], "to": "player", "lines": ["(An Ekans lunges out of the tall grass!)"],
               "then": "event:al_r2_ekans"}]})
_add_person(ALOLA_ROUTE_2, 80, 48, _say("Professor Kukui", "Kukui: Woo! A Normalium Z! Let your Z-Ring and your Pokemon "
                                        "share the same feeling, then strike a pose - that's a Z-Move! Now, I've lost "
                                        "track of Lillie on Route 3...", _look=_KUKUI, condition=["al_normalium"]))

# batch 2's trainers: Ultra Moon's teams (kanto_handoff/alola_rom_tools/smpools.py 2 -> each area's trainer_pool), stood
# on the file's own people where the walkthrough's places match (the person -> trainer link is in the scripts, not read
# yet; feedback: a spot decided from the walkthrough is fine), else on an open tile near where Bulbapedia puts them.
# Route 2's Gentleman Stanley appears after Big Wave Beach's grunts: batch 3.


def _route_trainers(m, key, by_n, extra=(), sight=3):
    """Trainers on a route map: {file person n: pool name}, extra [(x, y, pool name)]; "X" spots in reading order."""
    rows = [list(r) for r in m["art"]]
    spots, moves = [], dict(m.get("moves") or {})
    for p in GEO[key]["people"]:
        if p["n"] in by_n:
            spots.append((p["x"], p["y"], by_n[p["n"]], FACE.get(p["dir"], "d")))
    for x, y, name in extra:
        spots.append((x, y, name, "d"))
    for x, y, name, face in spots:
        rows[y][x] = "X"
        moves["%d,%d" % (x, y)] = {"m": "face", "d": face, "s": sight}
    m["art"] = ["".join(r) for r in rows]
    m["trainer_spots"] = [n for _y, _x, n in sorted((y, x, n) for x, y, n, _f in spots)]
    m["moves"] = moves


_route_trainers(ALOLA_ROUTE_2, "ALOLA_ROUTE_2", {22: "Preschooler Dylan", 23: "Beauty Krystal",
                                                 2: "Pokemon Breeder Jay", 3: "Lass Isabella",
                                                 9: "Gentleman Stanley"})   # (batch 3: by the beach path, west)
_route_trainers(HAUOLI_CEMETERY, "HAUOLI_CEMETERY", {1: "Office Worker Jeremy", 2: "Pokemon Breeder Ikue",
                                                     3: "Preschooler Malia"})
_route_trainers(ALOLA_ROUTE_3, "ALOLA_ROUTE_3", {1: "Rising Star Ian"},
                [(14, 30, "Rising Star Tatiana"), (28, 40, "Rising Star Joshua"), (38, 58, "Ace Trainer Makana")])

# batch 2's items (Ultra Moon's EI records, as batch 1's)
for _k, _m in (("ALOLA_ROUTE_2", ALOLA_ROUTE_2), ("ALOLA_ROUTE_3", ALOLA_ROUTE_3), ("KALAE_BAY", KALAE_BAY),
               ("HAUOLI_CEMETERY", HAUOLI_CEMETERY), ("MELEMELE_MEADOW", MELEMELE_MEADOW), ("SEAWARD_CAVE", SEAWARD_CAVE),
               ("VERDANT_CAVERN", VERDANT_CAVERN), ("BERRY_FIELDS", ALOLA_ROUTE_2["rooms"]["berry_fields"]),
               ("VERDANT_CAVERN_DEN", VERDANT_CAVERN["rooms"]["den"])):
    _items(_m, _k, _k.lower())

# ===================================================================================================== batch 3 (alola-ahead)
# Big Wave Beach (field set 6, a town in the area data: its warp 301 back to Route 2, whose west edge leads here; 302 Sandy
# Cave), Sandy Cave (mostly a sea pool: a Poke Ride later), Ten Carat Hill (zone 26: the ledge path along the north wall,
# its own pair of warps 304 <-> 305, 301 to the outskirts, 302 / 303 into the Farthest Hollow, 306 Melemele Sea - a Poke
# Ride), the Farthest Hollow (zone 27). Story (USUM parts 3 and 5): the Skull grunts at the beach harass the Mantine
# Surf attendant (Ultra Moon trainer 19, Drowzee Lv. 9) - till they're beaten a Crabrawler blocks Route 2 north (row 62,
# the one cut between Hau'oli and the Pokemon Center), then the attendant's Fresh Water; Hala's grand trial on Iki Town's
# stage once Hau's Route 3 battle is done (story events al_hala_trial / al_hala_gifts: the Fightinium Z, the stamp, Tauros
# on the Ride Pager, Kukui's TM54). Mantine Surf (Jordan 11-30, A): the attendant, once the grand trial is cleared - course 1 to
# Heahea Beach (src/minigames/mantine_surf.py).
BIG_WAVE_BEACH = town("BIG_WAVE_BEACH", {}, {}, {}, exits={301: ("g", "ALOLA_ROUTE_2"), 302: ("h", "SANDY_CAVE")})   # (town exit letters: walk_town MORE_EXIT_CHARS)
_people(BIG_WAVE_BEACH, "BIG_WAVE_BEACH", {
    4: [{"text": "Team Skull Grunt", "action": "EVENT", "_look": "sheet:al_skull_m.png", "condition": ["not:al_bwb_grunts"],
         "event": {"lines": ["Team Skull Grunt: Yo! We're borrowing this Mantine. Got a problem with that?"],
                   "flag": "al_bwb_grunts",
                   "battle": _fight("Team Skull Grunt", "SKULL", "sm_skullgrunt.png", [96], [9], {96: ["POUND"]},
                                    "Grunt: Ugh! Fine, keep your dumb fish! Come on, we're leaving!", balls=2)}}],
    5: _say("Team Skull Grunt", "Grunt: Hey, don't look at me! Talk to my bro over there.", _look="sheet:al_skull_f.png",
            condition=["not:al_bwb_grunts"]),
    10: [{"text": "Mantine Surf attendant", "action": "EVENT", "condition": ["al_bwb_grunts", "not:al_bwb_water"],
          "event": {"lines": ["Attendant: Thank you for chasing them off! Please, take this.", "{player_name} received a Fresh Water!"],
                    "gift_item": {"FRESH_WATER": 1}, "flag": "al_bwb_water"}},
         {"text": "Mantine Surf attendant", "action": "EVENT", "condition": ["al_bwb_water", "al_grand_trial"],
          "event": {"lines": ["Attendant: Welcome to Mantine Surf! Ride a Mantine across the sea to Heahea Beach on Akala Island.",
                              "Attendant: Jump off the crest of the wave and answer quick to land a trick. Tricks earn BP!"],
                    "minigame": "mantine_surf", "course": 1, "travel": "HEAHEA_BEACH"}},
         _say("Mantine Surf attendant", "Attendant: Mantine Surf opens once you've cleared Melemele's grand trial. Come back then!",
              condition=["al_bwb_water", "not:al_grand_trial"])]})
# (Jordan 11-30: the beach's sand by the path is walked, as in USUM - the file walls it off with the shore's kind-6 sea:
#  open the shut run between the water and the path, rows 40-70 - the south beach; the north cliffs stay shut)
_bw = [list(r) for r in BIG_WAVE_BEACH["art"]]
for _y in range(40, min(71, len(_bw))):
    for _x in range(1, len(_bw[_y])):
        if _bw[_y][_x] in '."':
            _k, _run = _x - 1, []
            while _k >= 0 and _bw[_y][_k] == "c" and len(_run) < 5:
                _run.append(_k)
                _k -= 1
            if _run and _k >= 0 and _bw[_y][_k] in "os" and len(_run) <= 4:
                for _t in _run:
                    _bw[_y][_t] = "s"
                if _bw[_y][_k] == "o":   # (and the one tile of sand the picture shows west of it, marked sea in the file)
                    _bw[_y][_k] = "s"
BIG_WAVE_BEACH["art"] = ["".join(r) for r in _bw]
SANDY_CAVE = route("SANDY_CAVE", {}, exits={301: ("e", "BIG_WAVE_BEACH")})
TEN_CARAT_HILL = route("TEN_CARAT_HILL", {}, exits={301: ("e", "HAUOLI_OUTSKIRTS"), 302: ("f", "FARTHEST_HOLLOW")})
# (left for later, each out of reach of the walk grid till its ride: 303 the Hollow's second entrance and the 304 <-> 305
#  pair - past the gaps you squeeze through off Tauros; 306 Melemele Sea - over the water, a Poke Ride)
FARTHEST_HOLLOW = route("FARTHEST_HOLLOW", {}, exits={301: ("e", "TEN_CARAT_HILL")})   # (302, the second entrance's
#  ledge, waits with Ten Carat Hill's 303)
# the outskirts' warp 306 into Ten Carat Hill (main's map: one tile and its exit)
_d306 = next(d for d in GEO["HAUOLI_OUTSKIRTS"]["doors"] if d["id"] == 306)
_r = list(HAUOLI_OUTSKIRTS["art"][_d306["y"]])
_r[_d306["x"]] = "k"
HAUOLI_OUTSKIRTS["art"][_d306["y"]] = "".join(_r)
HAUOLI_OUTSKIRTS["exits"]["k"] = "TEN_CARAT_HILL"
# Route 2's Crabrawler, till the beach's grunts are beaten (USUM part 3: it blocks the way north, pushing you west)
_cut = [[x, 62] for x, c in enumerate(ALOLA_ROUTE_2["art"][62]) if c not in "cDX"]
ALOLA_ROUTE_2.setdefault("barred", []).extend([
    {"tiles": [_cut[len(_cut) // 2]], "until": {"condition": ["al_bwb_grunts"]}, "look": "mon:739",
     "lines": ["A Crabrawler blocks the way, claws up! It won't budge... Something must be going on at Big Wave Beach, west."]},
    {"tiles": [t for i, t in enumerate(_cut) if i != len(_cut) // 2], "until": {"condition": ["al_bwb_grunts"]}, "look": "unseen",
     "lines": ["A Crabrawler blocks the way, claws up! It won't budge... Something must be going on at Big Wave Beach, west."]}])
# Hala's grand trial (Iki Town is main's map: two scenes of its own)
IKI_TOWN.setdefault("scenes", []).extend([
    {"trigger": "enter", "condition": ["al_r3_hau", "not:al_grand_trial"], "flag": "al_grand_trial_met",
     "cast": [{"sheet": HALA, "from": [23, 24], "to": "player",
               "lines": ["Hala: Alola! You cleared Ilima's trial - well done. Are you ready for my grand trial?",
                         "Hala: Then up on the stage with you. Show me what you and your Pokemon have become!"],
               "then": "event:al_hala_trial", "stay": True}]},
    {"trigger": {"zone": [0, 0, 79, 50]}, "condition": ["al_grand_trial", "not:al_ride_tauros"], "flag": "al_hala_gifts_seen",
     "cast": [], "then": "event:al_hala_gifts"}])
MAPS.update({"BIG_WAVE_BEACH": BIG_WAVE_BEACH, "SANDY_CAVE": SANDY_CAVE, "TEN_CARAT_HILL": TEN_CARAT_HILL,
             "FARTHEST_HOLLOW": FARTHEST_HOLLOW})
for _k, _m in (("BIG_WAVE_BEACH", BIG_WAVE_BEACH), ("TEN_CARAT_HILL", TEN_CARAT_HILL), ("FARTHEST_HOLLOW", FARTHEST_HOLLOW),
               ("SANDY_CAVE", SANDY_CAVE)):
    _items(_m, _k, _k.lower(), water=_k in ("BIG_WAVE_BEACH",))   # (its White Herb on the water: alola_canon)
# ===================================================================================================== batch 4 (main)
# Akala (USUM parts 7-8, Bulbapedia; 11-30 main): Heahea City (the ferry from Hau'oli, Lillie, Dexio / Sina, the Tide
# Song Hotel), Route 4, Paniola Town (Hau's fourth battle, the Skull grunt, Kiawe's house), Paniola Ranch (Moomoo
# Paddock: Mallow and Stoutland, the Tauros breeder; the Nursery's Egg), Route 5 (Gladion), Brooklet Hill (Lana's trial,
# Totem Araquanid). Ultra Moon's world 58 holds Akala's towns and routes, one field set per zone (alola_import PLACES);
# where a crop holds the next zone's ground (no walls on the seams) it's shut (_shut) and the seam warp is the way across.
# Heahea's east side (the Game Freak building, the Dimensional Research Lab, the Surf Association) opens after Brooklet
# Hill (USUM part 8); Route 6, Hano and Diglett's Tunnel are batches 5-6. Mantine Surf (batch 3) lands on Heahea Beach,
# still a menu place: Heahea's beach seams lead there.
GRAND_DONE = "al_grand_trial"   # (batch 3: Hala's grand trial)
LANA_DONE = "al_lana_trial"
_OPEN = '."s'
_SAILOR = "sheet:orre_trainer_sailor.png"


def _open_near(key, x, y, ok=_OPEN):
    """The nearest open tile of key's geo to (x, y) (a spot read off the map, kept off walls)."""
    rows = GEO[key]["rows"]
    return min(((a, b) for b, r in enumerate(rows) for a, c in enumerate(r) if c in ok),
               key=lambda t: (abs(t[0] - x) + abs(t[1] - y), t[1], t[0]))


def _shut(m, cells):
    """Tiles of the next zone's ground (the crop holds it) closed off: only open floor, never a way out or a door."""
    rows = [list(r) for r in m["art"]]
    for x, y in cells:
        if 0 <= y < len(rows) and 0 <= x < len(rows[0]) and rows[y][x] in '."so':
            rows[y][x] = "c"
    m["art"] = ["".join(r) for r in rows]


def _geo_cells(of_key, in_key):
    """of_key's open tiles, in in_key's tiles (both crops of one world)."""
    a, b = GEO[of_key], GEO[in_key]
    dx, dz = a["origin"][0] - b["origin"][0], a["origin"][1] - b["origin"][1]
    return [(x + dx, y + dz) for y, r in enumerate(a["rows"]) for x, c in enumerate(r) if c in '."so']


def _rect(x0, y0, x1, y1):
    return [(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)]


def _tiles(m, ch):
    return [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == ch]


def _bar(m, tiles, cond, lines, look="unseen"):
    m.setdefault("barred", []).append({"tiles": [list(t) for t in tiles], "until": {"condition": list(cond)}, "look": look,
                                       "lines": list(lines)})


def _spots(m, key, wanted, sight=3, ok=_OPEN):
    """Route trainers at chosen spots, each moved to the nearest open tile (the file's people don't say who's a trainer):
    [(x, y, pool name, facing)]; ok '."so' lets a swimmer stand out on the sea (Route 15, batch 9)."""
    rows = [list(r) for r in m["art"]]
    moves = dict(m.get("moves") or {})
    have = []
    for x, y, name, face in wanted:
        x, y = _open_near(key, x, y, ok)
        rows[y][x] = "X"
        moves["%d,%d" % (x, y)] = {"m": "face", "d": face, "s": sight}
        have.append((y, x, name))
    m["art"] = ["".join(r) for r in rows]
    m["trainer_spots"] = [n for _y, _x, n in sorted(have)]
    m["moves"] = moves


def _land(key):
    """The tile just inside a room's way out (its first door): where a ferry sets you down."""
    d = GEO[key]["doors"][0]
    return _open_near(key, d["x"], d["y"] - 1, '."')


_LANA, _MALLOW, _GLADION = "sheet:al_lana.png", "sheet:al_mallow.png", "sheet:al_gladion.png"
_SIDE_MOON = "not:" + SIDE_SUN

# ------------------------------------------------------------------------------------------------------------ Heahea City
# Doors (Ultra Moon zone 90's warps): 312 -> 123 the ferry terminal, 311 -> 124 the Tide Song Hotel (its lift to 125, the
# 3F hall: guest rooms 126-129), 313 -> 130 the Akala Tourist Bureau, 314 -> 152 the apparel shop, 310 -> 158 the
# Pokemon Center, 307 -> 156 the Surf Association, 303 -> 131 the Game Freak building (132 / 133 up the stairs, 134 the
# Game Freak office, 135 the Aether office), 304 -> 136 the Dimensional Research Lab. Seams: 301 Route 4, 305 / 306
# Heahea Beach, 302 Route 6, 308 Hano Grand Resort; 309 Diglett's Tunnel.
HEAHEA_CITY = town("HEAHEA_CITY", {}, {
    312: ("house", "ferry"), 311: ("house", "hotel"), 313: ("house", "tourist_bureau"), 314: ("house", "boutique"),
    310: ("center", "center"), 307: ("house", "surf_association"), 303: ("house", "gamefreak"), 304: ("house", "lab"),
}, {
    "ferry": _room("HEAHEA_ROOM_123", {6: {"text": "Ferry", "action": "EVENT", "_look": _SAILOR,
                                           "event": {"lines": ["Sailor: The ferry to Hau'oli City? All aboard!"],
                                                     "travel": "HAUOLI_CITY",
                                                     "land": ["marina"] + list(_land("HAUOLI_ROOM_68"))}}}, 90),
    "hotel": _room("HEAHEA_ROOM_124", {}, 90),
    "hotel_3f": _room("HEAHEA_ROOM_125", {}, None, {301: "hotel_126", 302: "hotel_127", 303: "hotel_128", 304: "hotel_129"}),
    "hotel_126": _room("HEAHEA_ROOM_126", {}, None, {301: "hotel_3f"}),
    "hotel_127": _room("HEAHEA_ROOM_127", {}, None, {301: "hotel_3f"}),
    "hotel_128": _room("HEAHEA_ROOM_128", {}, None, {301: "hotel_3f"}),
    "hotel_129": _room("HEAHEA_ROOM_129", {}, None, {301: "hotel_3f"}),
    "tourist_bureau": _room("HEAHEA_ROOM_130", {}, 90),
    "boutique": _room("HEAHEA_ROOM_152", {}, 90),
    "center": _room("HEAHEA_ROOM_158", _center_people("HEAHEA_ROOM_158"), 90),
    "surf_association": _room("HEAHEA_ROOM_156", {}, 90),
    "gamefreak": _room("HEAHEA_ROOM_131", {}, 90, {302: "gamefreak_2f"}),
    "gamefreak_2f": _room("HEAHEA_ROOM_132", {}, None, {303: "gamefreak", 304: "gamefreak_3f", 305: "gamefreak_office"}),
    "gamefreak_3f": _room("HEAHEA_ROOM_133", {}, None, {306: "gamefreak_2f", 307: "aether_office"}),
    "gamefreak_office": _room("HEAHEA_ROOM_134", {}, None, {301: "gamefreak_2f"}),
    "aether_office": _room("HEAHEA_ROOM_135", {}, None, {301: "gamefreak_3f"}),
    "lab": _room("HEAHEA_ROOM_136", {}, 90),
}, exits={301: ("g", "ALOLA_ROUTE_4"), 305: ("h", "HEAHEA_BEACH"), 302: (">", "ALOLA_ROUTE_6")})   # (306, the beach's stairs: Pyukumuku)
_rooms_out(HEAHEA_CITY, {r: tuple(int(v) for v in xy.split(",")) for xy, r in HEAHEA_CITY["inside"].items()})
_shut(HEAHEA_CITY, _rect(0, 0, 38, 36) + _geo_cells("ALOLA_ROUTE_4", "HEAHEA_CITY") + _rect(118, 0, 145, 25)
      + _rect(139, 34, 145, 66))   # (the beach, Route 4, Route 6, the road to Hano)
# The hotel's lift (no warp in the file: a lift scene in USUM) - the lobby's lift alcove and the 3F hall's landing.
for _rk, _gk, _xy, _to in (("hotel", "HEAHEA_ROOM_124", (25, 6), "hotel_3f"), ("hotel_3f", "HEAHEA_ROOM_125", (23, 7), "hotel")):
    _r = HEAHEA_CITY["rooms"][_rk]
    _x, _y = _open_near(_gk, *_xy)
    _r["art"][_y] = _r["art"][_y][:_x] + "k" + _r["art"][_y][_x + 1:]
    _r["exits"]["k"] = "ROOM:" + _to
_bar(HEAHEA_CITY, [(93, y) for y in range(45, 52)], [LANA_DONE],
     ["Workers are fixing the road east. (It opens after Lana's trial at Brooklet Hill.)"])
_bar(HEAHEA_CITY, _tiles(HEAHEA_CITY, ">"), [LANA_DONE], ["Route 6 is closed for now - Lillie said Paniola Town is the way to go."])
_bar(HEAHEA_CITY, _tiles(HEAHEA_CITY, "g"), ["al_hotel_lillie"],
     ["Lillie went on to the Tide Song Hotel, up the road north. Better meet her there first."])
# Arriving (the ferry, or the beach from Mantine Surf): Lillie by the terminal; Dexio (Sun side) / Sina (Moon side) on the
# way to the hotel - win: a Full Restore; Lillie in the hotel lobby sends you up Route 4 toward Paniola Town.
HEAHEA_CITY["scenes"] = [
    {"trigger": {"zone": [8, 42, 60, 56]}, "condition": [GRAND_DONE, "not:al_heahea_lillie"], "flag": "al_heahea_lillie",
     "cast": [{"sheet": LILLIE, "from": list(_open_near("HEAHEA_CITY", 24, 47)), "to": "player",
               "lines": ["Lillie: Oh! You made it to Akala Island!",
                         "Lillie: Professor Kukui booked rooms at the Tide Song Hotel. I'm heading there now - it's just up "
                         "the road, north of the shops. Please come by!"]}]}] + [
    {"trigger": {"zone": [60, 30, 75, 44]}, "condition": ["al_heahea_lillie", "not:al_heahea_tourist", side],
     "flag": "al_heahea_tourist_seen",
     "cast": [{"sheet": sheet, "from": list(_open_near("HEAHEA_CITY", 68, 33)), "to": "player",
               "lines": ["%s: You're doing the island challenge? We're visiting from Kalos - show us an Alolan battle!" % who],
               "then": "event:" + ev}]}
    for side, sheet, who, ev in ((SIDE_SUN, "kx_dexio.png", "Dexio", "al_dexio"), (_SIDE_MOON, "kx_sina.png", "Sina", "al_sina"))]
_add_person(HEAHEA_CITY["rooms"]["hotel"], *_open_near("HEAHEA_ROOM_124", 24, 19), [
    {"text": "Lillie", "action": "EVENT", "_look": _LILLIE, "condition": ["al_heahea_lillie", "not:al_hotel_lillie"],
     "event": {"lines": ["Lillie: You came! Nebby's resting in the room - it's been so quiet today.",
                         "Lillie: Hau went on ahead up Route 4, to Paniola Town. The captains' trials on Akala start "
                         "from there. Good luck!"], "flag": "al_hotel_lillie"}},
    _say("Lillie", "Lillie: Route 4 starts just east of here, past the hotel's loop. Paniola Town is up the road.",
         _look=_LILLIE, condition=["al_hotel_lillie"])])
_items(HEAHEA_CITY, "HEAHEA_CITY", "heahea")
for _rk, _gk in (("hotel", "HEAHEA_ROOM_124"), ("hotel_3f", "HEAHEA_ROOM_125"), ("hotel_126", "HEAHEA_ROOM_126"),
                 ("hotel_127", "HEAHEA_ROOM_127"), ("hotel_128", "HEAHEA_ROOM_128"), ("hotel_129", "HEAHEA_ROOM_129"),
                 ("lab", "HEAHEA_ROOM_136")):
    _items(HEAHEA_CITY["rooms"][_rk], _gk, _gk.lower())
# (Hau'oli's marina: the ferry to Heahea once Melemele's grand trial is done - SM's way across; USUM's is Mantine Surf)
_add_person(HAUOLI_CITY["rooms"]["marina"], *_open_near("HAUOLI_ROOM_68", 13, 9), [
    _say("Sailor", "Sailor: The ferry to Akala Island runs for trial-goers - clear Melemele's grand trial first!",
         _look=_SAILOR, condition=["not:" + GRAND_DONE]),
    {"text": "Ferry", "action": "EVENT", "_look": _SAILOR, "condition": [GRAND_DONE],
     "event": {"lines": ["Sailor: Off to Akala Island? Heahea City, here we come!"], "travel": "HEAHEA_CITY",
               "land": ["ferry"] + list(_land("HEAHEA_ROOM_123"))}}])

# ------------------------------------------------------------------------------------------------------------ Route 4
ALOLA_ROUTE_4 = route("ALOLA_ROUTE_4", {}, exits={301: ("e", "HEAHEA_CITY")})
_spots(ALOLA_ROUTE_4, "ALOLA_ROUTE_4", [(18, 20, "Bellhop Jody", "l"), (26, 26, "Collector Bryan", "l"),
                                        (36, 6, "Sightseer Scotty", "d"), (42, 6, "Sightseer Perdita", "l"),
                                        (8, 6, "Cook Ernie", "r")])
_items(ALOLA_ROUTE_4, "ALOLA_ROUTE_4", "route4")

# ------------------------------------------------------------------------------------------------------------ Paniola Town
# Doors: 304 -> 110 Kiawe's house (111 the 2F hall, 112 / 113 rooms), 305 -> 162 the Pokemon Center; 301 north -> Paniola
# Ranch; its south edge meets Route 4 (world row 238).
_MAGMAR = [{"text": "Magmar", "action": "EVENT", "_look": "mon:126", "no_tag": True, "condition": ["not:al_kiawe_quickball"],
            "event": {"lines": ["Magmar: Maag! (It holds out a Quick Ball.)", "{player_name} received a Quick Ball!"],
                      "gift_item": {"QUICK_BALL": 1}, "flag": "al_kiawe_quickball"}},
           _say("Magmar", "Magmar: Mag mag! (It looks pleased with itself.)", _look="mon:126", no_tag=True,
                condition=["al_kiawe_quickball"])]
PANIOLA_TOWN = town("PANIOLA_TOWN", {}, {304: ("house", "kiawe"), 305: ("center", "center")}, {
    "kiawe": _room("PANIOLA_ROOM_110", {}, 89, {302: "kiawe_2f"}),
    "kiawe_2f": _room("PANIOLA_ROOM_111", {8: _MAGMAR}, None, {303: "kiawe", 304: "kiawe_112", 305: "kiawe_113"}),
    "kiawe_112": _room("PANIOLA_ROOM_112", {}, None, {306: "kiawe_2f", 307: "kiawe_113"}),
    "kiawe_113": _room("PANIOLA_ROOM_113", {}, None, {308: "kiawe_2f", 309: "kiawe_112"}),
    "center": _room("PANIOLA_ROOM_162", _center_people("PANIOLA_ROOM_162"), 89),
}, exits={301: ("g", "PANIOLA_RANCH")})
_rooms_out(PANIOLA_TOWN, {r: tuple(int(v) for v in xy.split(",")) for xy, r in PANIOLA_TOWN["inside"].items()})
_link("PANIOLA_TOWN", PANIOLA_TOWN, "ALOLA_ROUTE_4", ALOLA_ROUTE_4)
_shut(PANIOLA_TOWN, _rect(28, 22, 39, 31))   # (the corner east of the hay: Route 6's side - USUM reaches it from
#  Route 6 (its warp 303, TM88): batch 5)
# Hau meets you as you come in from Route 4 (USUM part 7: his Z-Ring from Hala, his starter's Z-Move - Ultra Moon's 76-78:
# the starter weak against yours, as USUM, holding the Normalium Z) - a Dire Hit after; then the Skull grunt in the town's
# north-west (trainer 646, Alolan Rattata Lv. 14).
PANIOLA_TOWN["scenes"] = [
    {"trigger": {"zone": [16, 28, 28, 39]}, "condition": ["al_hotel_lillie", "not:al_paniola_hau"], "flag": "al_paniola_hau_seen",
     "cast": [{"sheet": HAU, "from": list(_open_near("PANIOLA_TOWN", 22, 30)), "to": "player",
               "lines": ["Hau: There you are! Guess what - Tutu gave me a Z-Ring too, after his grand trial!",
                         "Hau: I've been dying to see my partner's Z-Move. Battle me!"],
               "then": "event:al_paniola_hau"}]}]
_people(PANIOLA_TOWN, "PANIOLA_TOWN", {
    7: _town_trainer("Team Skull Grunt", "SKULL", "sm_skullgrunt.png", "al_skull_m.png", [2001], [14], "al_paniola_grunt",
                     "Grunt: Aw, man! Skull's gettin' beat all over Akala!", "Grunt: Tch. We were just messin' around...",
                     ["al_paniola_hau"]),
    8: _say("Team Skull Grunt", "Grunt: Yo, this town's got nothin' but Tauros and hay. Borin'!", _look="sheet:al_skull_m.png",
            condition=["not:al_paniola_grunt"]),
})
_items(PANIOLA_TOWN, "PANIOLA_TOWN", "paniola")
_items(PANIOLA_TOWN["rooms"]["kiawe"], "PANIOLA_ROOM_110", "kiawe")

# ------------------------------------------------------------------------------------------------------------ Paniola Ranch
# Its own world (zone 150): 303 -> Paniola Town, 302 -> Route 5, 301 -> Route 6 (blocked: USUM's south road till later),
# 305 -> 149 the Pokemon Nursery, 304 -> 151 Moomoo Paddock. Nursery: an Egg on your first visit (USUM's Eevee).
# Paddock: Mallow registers Stoutland (Stoutland Search: a flag till the Ride Pager card - questions/ALOLA.md 9), the
# Tauros spoiling for a fight and its breeder Wesley (trainer 390, Lv. 15): a Scope Lens.
_NURSERY = {3: [{"text": "Nursery Lady", "action": "EVENT", "_look": "sheet:kx_breeder_f.png", "condition": ["not:al_nursery_egg"],
                 "event": {"lines": ["Nursery Lady: Welcome to the Pokemon Nursery! Oh, a Trainer on the island challenge? "
                                     "This Egg turned up on the ranch this morning - would you look after it?"],
                           "gift_egg": 133, "flag": "al_nursery_egg"}},
                _say("Nursery Lady", "Nursery Lady: Keep that Egg with you as you walk - it'll hatch in no time!",
                     _look="sheet:kx_breeder_f.png", condition=["al_nursery_egg"])]}
_PADDOCK = {
    8: [{"text": "Mallow", "action": "EVENT", "_look": _MALLOW, "condition": ["not:al_ride_stoutland"],
         "event": {"lines": ["Mallow: Oh, hi! I'm Mallow - a trial captain! I'm getting Moomoo Milk for my recipes.",
                             "Mallow: Here, let me register Stoutland to your Ride Pager. It sniffs out hidden items!",
                             "(Stoutland was registered to the Ride Pager!)",
                             "Mallow: My friend Lana's trial is at Brooklet Hill, past Route 5. Mine's after that, in Lush Jungle!"],
                   "flag": "al_ride_stoutland"}},
        _say("Mallow", "Mallow: Lana's waiting at Brooklet Hill - north up Route 5, then west!", _look=_MALLOW,
             condition=["al_ride_stoutland"])],
    1: [{"text": "Pokemon Breeder Wesley", "action": "EVENT", "_look": "sheet:kx_breeder_m.png", "condition": ["not:al_paddock_tauros"],
         "event": {"lines": ["Wesley: My Tauros wants a fight - and so do I! Let's go!"], "flag": "al_paddock_tauros",
                   "battle": dict(_fight("Pokemon Breeder Wesley", "POKEMON_BREEDER", "b2_breeder.png", [128], [15], None,
                                         "Wesley: Whoa! You tamed that charge! Take this Scope Lens."),
                                  rewards={"balls": 2, "SCOPE_LENS": 1})}},
        _say("Pokemon Breeder Wesley", "Wesley: Keep that Scope Lens - it helps a Pokemon land critical hits.",
             _look="sheet:kx_breeder_m.png", condition=["al_paddock_tauros"])],
    10: _say("Tauros", "Tauros: Brrrooh! (It paws at the ground.)", _look="mon:128", no_tag=True),
}
PANIOLA_RANCH = route("PANIOLA_RANCH", {}, exits={303: ("e", "PANIOLA_TOWN"), 302: ("f", "ALOLA_ROUTE_5"),
                                                  301: (">", "ALOLA_ROUTE_6")},
                      doors={305: ("house", "nursery"), 304: ("house", "paddock")},
                      rooms={"nursery": _room("PANIOLA_NURSERY", _NURSERY, 150), "paddock": _room("MOOMOO_PADDOCK", _PADDOCK, 150)})
_rooms_out(PANIOLA_RANCH, {r: tuple(int(v) for v in xy.split(",")) for xy, r in PANIOLA_RANCH["inside"].items()})
_bar(PANIOLA_RANCH, _tiles(PANIOLA_RANCH, ">"), [LANA_DONE], ["Hay bales block the road south to Route 6 for now."])
_spots(PANIOLA_RANCH, "PANIOLA_RANCH", [(12, 27, "Madame Elizabeth", "d"), (20, 25, "Pokemon Breeder Glenn", "l"),
                                        (45, 36, "Gentleman Gerald", "u"), (38, 27, "Rising Star Micah", "d")])
_items(PANIOLA_RANCH, "PANIOLA_RANCH", "ranch")
_items(PANIOLA_RANCH["rooms"]["paddock"], "MOOMOO_PADDOCK", "paddock")

# ------------------------------------------------------------------------------------------------------------ Route 5
# The south half (zone 81): 301 -> Paniola Ranch, 302 -> Brooklet Hill, 305 -> 163 the Pokemon Center. Gladion (the file's
# person 1, by Hau - person 2) has just beaten Hau: his battle (Ultra Moon 79: Zorua 17, Type: Null 18, Zubat 17), then
# Hau's three Revives. (USUM's Trial Guide Bronson waits for the others to be beaten: here he simply stands.)
ALOLA_ROUTE_5 = route("ALOLA_ROUTE_5", {}, exits={301: ("e", "PANIOLA_RANCH"), 302: ("f", "BROOKLET_HILL")},
                      doors={305: ("center", "center")},
                      rooms={"center": _room("ALOLA_R5_ROOM_163", _center_people("ALOLA_R5_ROOM_163"), 81)})
_rooms_out(ALOLA_ROUTE_5, {r: tuple(int(v) for v in xy.split(",")) for xy, r in ALOLA_ROUTE_5["inside"].items()})
_people(ALOLA_ROUTE_5, "ALOLA_ROUTE_5", {
    1: [{"text": "Gladion", "action": "EVENT", "_look": _GLADION, "condition": ["not:al_r5_gladion"],
         "event": {"lines": ["Hau: Aww... he beat me flat.",
                             "???: ...You're the one who's been clearing trials. I'm Gladion. I do jobs for Team Skull.",
                             "Gladion: Type: Null and I need to get stronger. You'll do. Battle me."],
                   "flag": "al_r5_gladion",
                   "battle": _fight("Team Skull Gladion", "SKULL", "sm_gladion.png", [570, 772, 41], [17, 18, 17],
                                    {570: ["FEINT-ATTACK", "SCRATCH"], 772: ["TACKLE", "PURSUIT"], 41: ["BITE", "WING-ATTACK"]},
                                    "Gladion: ...Not strong enough. Not yet.", balls=3, is_boss_battle=True)}}],
    2: [_say("Hau", "Hau: That guy's Pokemon was something else...", _look=_HAU, condition=["not:al_r5_gladion"]),
        {"text": "Hau", "action": "EVENT", "_look": _HAU, "condition": ["al_r5_gladion", "not:al_r5_revives"],
         "event": {"lines": ["Hau: Did you see those Skull grunts come and drag Gladion off? Saying he'll never be one of them...",
                             "Hau: Anyway - you beat him! Take these, for your trial at Brooklet Hill.",
                             "{player_name} received 3 Revives!"], "gift_item": {"REVIVE": 3}, "flag": "al_r5_revives"}},
        _say("Hau", "Hau: I'm gonna train some more. Lana's trial is at Brooklet Hill - just west of here!", _look=_HAU,
             condition=["al_r5_revives"])]})
_bar(ALOLA_ROUTE_5, _tiles(ALOLA_ROUTE_5, "f"), ["al_r5_gladion"],
     ["(Voices and the sounds of a battle carry from up the path... Better see what's going on first.)"])
_spots(ALOLA_ROUTE_5, "ALOLA_ROUTE_5", [(12, 15, "Preschooler Isa", "r"), (12, 16, "Preschooler Nico", "r"),
                                        (55, 20, "Pokemon Breeder Yuka", "d"), (64, 16, "Rising Star Lauren", "l"),
                                        (64, 17, "Rising Star Justin", "l"), (72, 20, "Pokemon Breeder Cory", "l"),
                                        (75, 30, "Trial Guide Bronson", "u")])
_items(ALOLA_ROUTE_5, "ALOLA_ROUTE_5", "route5")

# ------------------------------------------------------------------------------------------------------------ Brooklet Hill
# Lana's trial (USUM part 8; Jordan 11-30, questions/ALOLA.md 9, 13-14: walked as in USUM, the full Totem battle): Lana at
# the entrance; at the second lake she registers Lapras (LAPRAS_PADDLE: swims the water - hms.RIDE_ITEMS); a splash each
# of Dewpider and Wishiwashi in the second and third lakes; only the Wishiwashi must be beaten. With both beaten it rains
# over the hill (the area's story_weather) till the trial's done, and the Captain's Gate (the den's door) opens. The den:
# Totem Araquanid Lv. 20 (aura +1 Speed, a Wacan Berry; allies Dewpider, then Masquerain, Lv. 18), then the Waterium Z,
# the Fishing Rod (SUPER_ROD: USUM has one rod) and ten Dive Balls.
BROOKLET_HILL = route("BROOKLET_HILL", {}, exits={301: ("e", "ALOLA_ROUTE_5")}, doors={302: ("house", "den")},
                      rooms={"den": _room("BROOKLET_HILL_DEN", {}, 103)})
_rooms_out(BROOKLET_HILL, {r: tuple(int(v) for v in xy.split(",")) for xy, r in BROOKLET_HILL["inside"].items()})
_add_person(BROOKLET_HILL, *_open_near("BROOKLET_HILL", 84, 11), [
    {"text": "Captain Lana", "action": "EVENT", "_look": _LANA, "condition": ["not:al_lana_start"],
     "event": {"lines": ["Lana: ...Oh. You're the challenger? I'm Lana, captain of the water trial.",
                         "Lana: Something's making splashes in the lakes up ahead. Find out what - and deal with it. "
                         "Meet me at the second lake."], "flag": "al_lana_start"}},
    _say("Captain Lana", "Lana: The second lake is past the first one, down the path south.", _look=_LANA,
         condition=["al_lana_start"])])
_add_person(BROOKLET_HILL, *_open_near("BROOKLET_HILL", 44, 41), [
    _say("Captain Lana", "Lana: Talk to me at the entrance first.", _look=_LANA, condition=["not:al_lana_start"]),
    {"text": "Captain Lana", "action": "EVENT", "_look": _LANA, "condition": ["al_lana_start", "not:al_lapras_paddle"],
     "event": {"lines": ["Lana: Here's the second lake. You'll need to swim it - let me register Lapras to your Ride Pager.",
                         "(Lapras Paddle was registered to the Ride Pager! You can swim across water now.)",
                         "Lana: Check the splashes. Something's in there... and it's not alone."],
               "gift_item": {"LAPRAS_PADDLE": 1}, "flag": "al_lapras_paddle"}},
    _say("Captain Lana", "Lana: Clear the splashes in this lake and the next. Then the Captain's Gate opens.", _look=_LANA,
         condition=["al_lapras_paddle", "not:" + LANA_DONE]),
    _say("Captain Lana", "Lana: Nicely done. ...I'm going to go fishing now.", _look=_LANA, condition=[LANA_DONE])])


def _splash(flag, sid, level, moves, cond):
    return [{"text": "Splash", "action": "EVENT", "_look": "mon:%d" % sid, "no_tag": True, "condition": list(cond) + ["not:" + flag],
             "event": {"lines": ["(The water churns... A Pokemon leaps out of the splash!)"], "flag": flag,
                       "battle": {"name": "Wild Pokemon", "class": "POKEMON", "sprite": "sm_lana.png", "team": [sid],
                                  "levels": [level], "movesets": {str(sid): moves}, "rewards": {"balls": 0},
                                  "is_boss_battle": True, "no_catch": True,
                                  "dialogue": {"player_won": ["(The splash dies down.)"]}}}}]


_WISHI = ["HELPING-HAND", "FEINT-ATTACK", "BRINE", "AQUA-RING"]
_DEW = ["INFESTATION", "SPIDER-WEB", "BUG-BITE", "BUBBLE-BEAM"]
for _xy, _f, _sid, _lv, _mv, _c in (((30, 46), "al_bh_dew1", 751, 17, _DEW, ["not:" + LANA_DONE]),
                                    ((32, 60), "al_bh_wishi1", 746, 17, _WISHI, ["not:" + LANA_DONE]),
                                    ((45, 86), "al_bh_wishi2", 746, 18, _WISHI, ["not:" + LANA_DONE]),
                                    ((44, 96), "al_bh_dew2", 751, 18, _DEW, ["not:" + LANA_DONE])):
    _add_person(BROOKLET_HILL, *_open_near("BROOKLET_HILL", *_xy, ok="o"), _splash(_f, _sid, _lv, _mv, _c))
_bar(BROOKLET_HILL, _tiles(BROOKLET_HILL, "D"), ["al_bh_wishi1", "al_bh_wishi2"],
     ["(The Captain's Gate is shut.) Lana: Deal with the splashes in both lakes first - the Wishiwashi."])
_spots(BROOKLET_HILL, "BROOKLET_HILL", [(48, 21, "Fisherman Ernest", "r"), (52, 28, "Backpacker Mikiko", "l"),
                                        (40, 39, "Fisherman Herbert", "d"), (20, 41, "Fisherman Hal", "r"),
                                        (37, 99, "Fisherman Carl", "u")])
_den = BROOKLET_HILL["rooms"]["den"]
_add_person(_den, *_open_near("BROOKLET_HILL_DEN", 38, 28, ok="o"), [
    {"text": "Totem", "action": "EVENT", "_look": "unseen", "no_tag": True, "condition": ["not:" + LANA_DONE],
     "event": {"lines": ["(A small splash ripples in the middle of the den... The Wishiwashi scatter - something huge rises "
                         "from the water!)", "Totem Araquanid appears! Its aura flares up!"],
               "flag": LANA_DONE, "also_flags": ["BROOKLET_HILL_boss_defeated"],
               "battle": {"name": "Totem Araquanid", "class": "POKEMON", "sprite": "sm_lana.png", "team": [752], "levels": [20],
                          "movesets": {"752": ["LEECH-LIFE", "BUBBLE", "BITE", "AURORA-BEAM"]}, "held": ["WACAN_BERRY"],
                          "rewards": {"balls": 0}, "is_boss_battle": True, "no_catch": True,
                          "totem": {"aura": {"SPE": 1},
                                    "ally": {"id": 751, "level": 18, "moves": ["STICKY-WEB", "RAIN-DANCE", "BUG-BITE", "BUBBLE"]},
                                    "ally2": {"id": 284, "level": 18,
                                              "moves": ["SCARY-FACE", "STUN-SPORE", "TAILWIND", "BUG-BITE"]}},
                          "dialogue": {"player_won": ["(Totem Araquanid sinks back beneath the water.)"]}}}}])
_add_person(_den, *_open_near("BROOKLET_HILL_DEN", 35, 26), [
    _say("Captain Lana", "Lana: The Totem waits out there. It rains in every battle here - Water moves hit harder.",
         _look=_LANA, condition=["not:" + LANA_DONE]),
    {"text": "Captain Lana", "action": "EVENT", "_look": _LANA, "condition": [LANA_DONE, "not:al_waterium"],
     "event": {"lines": ["Lana: You did it. My trial is complete. Take the Waterium Z - and this pose: Hydro Vortex.",
                         "{player_name} received the Waterium Z!",
                         "Lana: And a Fishing Rod I made, with ten Dive Balls. Cast it at the rock piles under the water.",
                         "{player_name} received the Fishing Rod and 10 Dive Balls!",
                         "Lana: Kiawe's trial is next - at Wela Volcano Park."],
               "gift_item": {"WATERIUM_Z": 1, "SUPER_ROD": 1, "DIVE_BALL": 10}, "flag": "al_waterium", "heal": True}},
    _say("Captain Lana", "Lana: Kiawe's waiting at Wela Volcano Park. Route 6 is open now - the road south from Paniola.",
         _look=_LANA, condition=["al_waterium"])])
_items(BROOKLET_HILL, "BROOKLET_HILL", "brooklet", water=True)
_items(_den, "BROOKLET_HILL_DEN", "brooklet_den", water=True)

MAPS.update({"HEAHEA_CITY": HEAHEA_CITY, "ALOLA_ROUTE_4": ALOLA_ROUTE_4, "PANIOLA_TOWN": PANIOLA_TOWN,
             "PANIOLA_RANCH": PANIOLA_RANCH, "ALOLA_ROUTE_5": ALOLA_ROUTE_5, "BROOKLET_HILL": BROOKLET_HILL})


# Hau'oli after the grand trial (USUM part 5): the Shopping Mall's shutters open (door 309 -> 63; its escalators up to 64
# the Battle Buffet, and 65 Gracidea, the apparel shop): Gracidea's clerk gives you a Gracidea; Antiquities (63's upper
# level, right) sells the Sinnoh orbs (left clerk; the Red / Blue Orbs are Hoenn's story items here) and, after Nanu's grand trial, the
# Plates (right clerk); the Move Tutors' booth (the Pledge moves, the ultimate moves: sold as TMs, as every tutor); the
# Battle Buffet, once a day for $1,200. City Hall: Gentleman Reginald (Ultra Moon's trainer 563, Dunsparce Lv. 14) and
# his granddaughter (a Nugget), and the front desk's Delibird (a Shell Bell).
GT_DONE = "al_grand_trial"
MALL_TUTOR_PLEDGE, MALL_TUTOR_ULT, ANTIQ_ORBS, ANTIQ_PLATES = (28, 8), (25, 8), (30, 8), (32, 8)   # (room 63's upper
#  level, by the picture: the file's people 2 / 1 / 14 / 15 stand behind the counters on row 7, out of reach of the walk
#  grid - one row nearer, at the counter's edge)
MALL_BUFFET, MALL_CASHIER, MALL_GRACIDEA = 1, 2, 1   # (64 the Battle Buffet's desk; 65 Gracidea's counter)
HALL_REGINALD, HALL_WOMAN, HALL_DELIBIRD = 9, 8, 2   # (71: the pair east of the sofas; by the front desk)


def _open_door(m, key, warp, kind, name):
    """A town door left shut when the town was built (warp in key's geo) opened onto room name: "D", its building."""
    d = next(d for d in GEO[key]["doors"] if d["id"] == warp)
    rows = [list(r) for r in m["art"]]
    rows[d["y"]][d["x"]] = "D"
    L = next(c for c in LETTERS if c not in m["buildings"])
    for xx in (d["x"] - 1, d["x"] + 1):
        if 0 <= xx < len(rows[0]) and rows[d["y"]][xx] == "c":
            rows[d["y"]][xx] = L
    m["buildings"][L] = kind
    m["art"] = ["".join(r) for r in rows]
    m["inside"]["%d,%d" % (d["x"], d["y"])] = name
    return d["x"], d["y"]


HAUOLI_CITY["rooms"].update({
    "mall": _room("HAUOLI_ROOM_63", {}, 13, {302: "mall_buffet", 303: "mall_gracidea"}),
    "mall_buffet": _room("HAUOLI_ROOM_64", {}, None, {301: "mall"}),
    "mall_gracidea": _room("HAUOLI_ROOM_65", {}, None, {301: "mall"}),
})
_mx, _my = _open_door(HAUOLI_CITY, "HAUOLI_CITY", 309, "house", "mall")
_rooms_out(HAUOLI_CITY, {"mall": (_mx, _my)})
HAUOLI_CITY.setdefault("barred", []).append(
    {"tiles": [[_mx, _my]], "look": "unseen", "until": {"condition": [GT_DONE]},
     "on_bump": {"lines": ["The shutters are down. The Shopping Mall isn't open yet."]}})
_mall_people = {
    MALL_TUTOR_PLEDGE: {"text": "Pledge tutor", "action": "EVENT",
                        "event": {"lines": ["Tutor: Pledge moves! Grass, Fire and Water - each stronger together. A first partner that",
                                            "Tutor: loves you with all its heart can learn one."],
                                  "tutor": {"choices": ["GRASS-PLEDGE", "FIRE-PLEDGE", "WATER-PLEDGE"], "min_friend": 255,
                                            "price": "tm"}}},
    MALL_TUTOR_ULT: {"text": "Ultimate move tutor", "action": "EVENT",
                     "event": {"lines": ["Tutor: The ultimate moves! Only a fully evolved first partner that adores you can learn one."],
                               "tutor": {"choices": ["FRENZY-PLANT", "BLAST-BURN", "HYDRO-CANNON"], "min_friend": 255,
                                         "price": "tm"}}},
    ANTIQ_ORBS: {"text": "Antiques", "action": "EVENT",
                 "event": {"lines": ["Clerk: Antiquities of the Ages. Artifacts of the legends, one of a kind!"],
                           "stock": ["ADAMANT_ORB", "LUSTROUS_ORB", "GRISEOUS_ORB"]}},
    ANTIQ_PLATES: [{"text": "Plates", "action": "EVENT", "condition": [NANU_DONE],
                    "event": {"lines": ["Clerk: Plates, carved long ago. Each holds the power of a type."],
                              "stock": ["SKY_PLATE", "ZAP_PLATE", "STONE_PLATE", "IRON_PLATE", "FIST_PLATE", "DREAD_PLATE",
                                        "SPLASH_PLATE", "PIXIE_PLATE"]}},
                   _say("Plates", "Clerk: Our Plates are still being catalogued. Come back later!", condition=["not:" + NANU_DONE])],
}
for _at, _opt in _mall_people.items():
    _add_person(HAUOLI_CITY["rooms"]["mall"], _at[0], _at[1], _opt)
_people(HAUOLI_CITY["rooms"]["mall_gracidea"], "HAUOLI_ROOM_65", {
    MALL_CASHIER: _say("Clerk", "Clerk: Welcome to Gracidea. Our fashions are... a little out of most budgets."),
    MALL_GRACIDEA: [{"text": "Clerk", "action": "EVENT",
                     "event": {"lines": ["Clerk: Our prices are a bit much, aren't they? Here - take a flower at least.",
                                         "{player_name} received a Gracidea!"],
                               "gift_item": {"GRACIDEA": 1}, "flag": "al_got_gracidea",
                               "done": ["Clerk: The Gracidea is a flower of thanks. Give it to someone special!"]}}],
})
_people(HAUOLI_CITY["rooms"]["mall_buffet"], "HAUOLI_ROOM_64", {
    MALL_BUFFET: {"text": "Battle Buffet", "action": "EVENT",   # (USUM's 10-turn dish game: src/world/battle_buffet.py, 12-01)
                  "event": {"lines": ["Waitress: Welcome to the Battle Buffet! $1,200 a meal, once a day - battle for every dish!"],
                            "daily": True, "flag": "al_battle_buffet", "pay": 1200, "world": "battle_buffet",
                            "done": ["Waitress: That's all for today! Come back hungry tomorrow."]}},
})
_people(HAUOLI_CITY["rooms"]["city_hall"], "HAUOLI_ROOM_71", {
    HALL_REGINALD: [{"text": "Gentleman Reginald", "action": "EVENT", "condition": [GT_DONE, "not:al_reginald"],
                     "event": {"lines": ["Reginald: Marry that young fellow? Not while I have breath in me!",
                                         "Woman: Grandpa! You there - battle him and knock some sense into him!"],
                               "flag": "al_reginald",
                               "battle": _fight("Gentleman Reginald", "GENTLEMAN", "sm_gentleman_gen7.png", [206], [14], None,
                                                "Reginald: Hmph... Perhaps the young are stronger than I give them credit for.",
                                                balls=2, rewards={"balls": 2, "NUGGET": 1})}},
                    _say("Gentleman Reginald", "Reginald: Very well. If he's half as strong as you, I'll allow it.",
                         condition=["al_reginald"]),
                    _say("Gentleman", "Gentleman: Good day. City Hall serves the city's every need, you know.",
                         condition=["not:" + GT_DONE])],
    HALL_WOMAN: [_say("Woman", "Woman: Thank you! Grandpa finally listened. Now we can get married!",
                      condition=["al_reginald"]),
                 _say("Woman", "Woman: My grandpa is so stubborn!", condition=["not:al_reginald"])],
    HALL_DELIBIRD: [{"text": "Delibird", "action": "EVENT", "_look": "mon:225", "condition": [GT_DONE],
                     "event": {"lines": ["Delibird: Deli! Deli!", "Delibird delivered a Shell Bell!"],
                               "gift_item": {"SHELL_BELL": 1}, "flag": "al_got_shell_bell",
                               "done": ["Delibird: Deli! (It's hard at work delivering the mail.)"]}}],
})

# ================================================================================== batch 5 (alola-ahead, 11-30)
# USUM parts 8-10. Ultra Moon's world 58 again (alola_import PLACES): Route 6 (set 69), Royal Avenue (75), Route 7 (70)
# - their crops meet on world column 211 / row 187, so no ground is shared; Route 6's crop holds Paniola Town's fenced
# corner (world 184-195 x 220-229, Paniola's warp 303 at its gate), walked from Route 6 (Paniola shuts it on its own map).
KIAWE_DONE = "al_kiawe_trial"
B5_ROYAL = "al_battle_royal"

# ------------------------------------------------------------------------------------------------------------ Route 6
# 301 north: Paniola Ranch's south gate; 302 south: Heahea City's seam; 304 east: Royal Avenue (both towns bar their side
# till Lana's trial). Two Skull grunts harass Hapu by Royal Avenue's gate (the file's people 4 / 5, script 18; Hapu and
# her Mudsdale 1-3): beat one (Ultra Moon trainer 80, Drowzee Lv. 17) and they run, and the way east opens.
ALOLA_ROUTE_6 = route("ALOLA_ROUTE_6", {
    4: [{"text": "Team Skull Grunt", "action": "EVENT", "_look": "sheet:al_skull_m.png", "condition": ["not:al_r6_grunt"],
         "event": {"lines": ["Grunt: Yo, this girl's Mudsdale is lookin' real nice. Hand it over - or else!",
                             "Grunt: Huh? Who're you? You wanna get schooled too?"],
                   "flag": "al_r6_grunt",
                   "battle": _fight("Team Skull Grunt", "SKULL", "sm_skullgrunt.png", [96], [17], None,
                                    "Grunt: Not again! This island's full of tough kids! We're outta here!", balls=2)}}],
    5: _say("Team Skull Grunt", "Grunt: Talk to my bro, yo. He's the one doin' the talkin'.", _look="sheet:al_skull_f.png",
            condition=["not:al_r6_grunt"]),
    1: [_say("Girl", "Girl: ...These two won't leave me be. Mudsdale and I don't want any trouble.", condition=["not:al_r6_grunt"]),
        _say("Hapu", "Hapu: Thank you kindly. I'm Hapu. Mudsdale and I were just passing through - Royal Avenue's that way.",
             condition=["al_r6_grunt"])],
    2: _say("Mudsdale", "Mudsdale: Hrrrrm. (It stands firm.)", _look="mon:750", no_tag=True),
}, exits={301: ("^", "PANIOLA_RANCH"), 302: ("v", "HEAHEA_CITY"), 304: (">", "ROYAL_AVENUE")})
_bar(ALOLA_ROUTE_6, _tiles(ALOLA_ROUTE_6, ">"), ["al_r6_grunt"],
     ["Team Skull grunts are crowding the way to Royal Avenue."])
_spots(ALOLA_ROUTE_6, "ALOLA_ROUTE_6", [(17, 10, "Office Worker Jen", "r"), (24, 12, "Preschooler Fumiko", "l"),
                                        (20, 46, "Pokemon Breeder William", "d"), (18, 58, "Beauty Brittney", "u"),
                                        (12, 66, "Dancer Maika", "r")])
_items(ALOLA_ROUTE_6, "ALOLA_ROUTE_6", "route6")

# ------------------------------------------------------------------------------------------------------------ Royal Avenue
# Doors (zone 92): 303 -> 159 the Pokemon Center, 305 -> 147 the Battle Royal Dome, 306 / 307 -> 140 the Thrifty
# Megamart, 304 / 308 -> houses 155 / 143; 301 west: Route 6, 302 north-east: Route 7. The Dome (USUM part 9): Gladion
# goes in ahead of you; inside the Masked Royal (Kukui in a mask: his sheet) holds a demonstration round (story event
# al_battle_royal), then Kiawe in the lobby sends you on to his trial at Wela Volcano Park - the way to Route 7 opens.
_DOME = {
    2: _say("Gladion", "Gladion: ...Battle Royal. Four Trainers, no allies. Suits me.", _look=_GLADION),
    12: _say("Hau", "Hau: A Battle Royal! Everybody against everybody - that sounds awesome!", _look="sheet:al_hau.png"),
    4: [_say("Kiawe", "Kiawe: You fought well in there! My trial is at the top of Wela Volcano Park - up Route 7. "
                      "Bring that same fire!", _look="sheet:al_kiawe.png", condition=[B5_ROYAL]),
        _say("Kiawe", "Kiawe: Watch the Battle Royal first. You'll learn a lot about reading a battle.",
             _look="sheet:al_kiawe.png", condition=["not:" + B5_ROYAL])],
}
_MEGAMART = {p_["n"]: {"text": "Shop" + " " * i, "action": "SHOP"}
             for i, p_ in enumerate(q for q in GEO["ROYAL_MEGAMART"]["people"] if q["script"] == 64)}
_MEGAMART[12] = [{"text": "Hypno?", "action": "EVENT", "condition": ["not:al_megamart_rest"],
                  "event": {"lines": ["Hypno?: Hyp... I mean, er, HYPNO! A donation of $1,000 for the sleepy Hypno?",
                                      "Hypno?: Hyp-nooo... Take this! It's TM085, Rest!"],
                            "pay": 1000, "gift_item": {"TM085": 1}, "flag": "al_megamart_rest",
                            "fail": ["Hypno?: ...Hyp. (It seems you need $1,000.)"]}},
                 _say("Hypno?", "Hypno?: Hyp... noooo. (Someone in a Hypno costume sways side to side.)",
                      condition=["al_megamart_rest"])]
ROYAL_AVENUE = town("ROYAL_AVENUE", {}, {
    303: ("center", "center"), 305: ("house", "dome"), 306: ("house", "megamart"), 307: ("house", "megamart"),
    304: ("house", "house_155"), 308: ("house", "house_143"),
}, {
    "center": _room("ROYAL_CENTER", _center_people("ROYAL_CENTER"), 92),
    "dome": _room("BATTLE_ROYAL_DOME", _DOME, 92, scenes=[
        {"trigger": {"zone": [8, 8, 30, 26]}, "condition": [LANA_DONE, "not:" + B5_ROYAL], "flag": "al_battle_royal_seen",
         "cast": [{"sheet": KUKUI, "from": list(_open_near("BATTLE_ROYAL_DOME", 18, 17)), "to": "player",
                   "lines": ["???: WOOOO! Welcome to the Battle Royal Dome! I am... the Masked Royal!",
                             "The Royal: Four Trainers, all in at once - that's a Battle Royal! Let's have a practice round, "
                             "one Pokemon each, you and me!"],
                   "then": "event:al_battle_royal"}]}]),
    "megamart": _room("ROYAL_MEGAMART", _MEGAMART, 92),
    "house_155": _room("ROYAL_ROOM_155", {}, 92),
    "house_143": _room("ROYAL_ROOM_143", {}, 92),
}, exits={301: ("<", "ALOLA_ROUTE_6"), 302: ("^", "ALOLA_ROUTE_7")})
_rooms_out(ROYAL_AVENUE, {r: tuple(int(v) for v in xy.split(",")) for xy, r in ROYAL_AVENUE["inside"].items()})
_shut(ROYAL_AVENUE["rooms"]["dome"], [(2, 21), (33, 21)])   # (two tiles over gaps at the lobby's ends: the live scene's holes)
_bar(ROYAL_AVENUE, _tiles(ROYAL_AVENUE, "^"), [B5_ROYAL],
     ["A crowd's heading into the Battle Royal Dome. Better see what all the fuss is about first!"])
_add_person(ROYAL_AVENUE, *_open_near("ROYAL_AVENUE", 29, 16), [
    _say("Gladion", "Gladion: ...The Battle Royal Dome. Strong Trainers gather here. That's all I need.", _look=_GLADION,
         condition=["not:" + B5_ROYAL])])
_items(ROYAL_AVENUE, "ROYAL_AVENUE", "royal")
MAPS["ROYAL_AVENUE"] = ROYAL_AVENUE

# ------------------------------------------------------------------------------------------------------------ Route 7
# Its beach (zone 83): 301 south: Royal Avenue; 302 west: Wela Volcano Park; 303 north: the Dividing Peak Tunnel - shut
# till Kiawe's trial (USUM: on to Route 8 after Wela). The sea east waits for the Lapras Paddle (its swimmers, items).
ALOLA_ROUTE_7 = route("ALOLA_ROUTE_7", {}, exits={301: ("v", "ROYAL_AVENUE"), 302: ("e", "WELA_VOLCANO_PARK"),
                                                  303: ("f", "DIVIDING_PEAK_TUNNEL")})
_bar(ALOLA_ROUTE_7, _tiles(ALOLA_ROUTE_7, "f"), [KIAWE_DONE],
     ["The tunnel north leads on to Route 8. Kiawe's trial at Wela Volcano Park comes first!"])
_items(ALOLA_ROUTE_7, "ALOLA_ROUTE_7", "route7")
MAPS.update({"ALOLA_ROUTE_6": ALOLA_ROUTE_6, "ALOLA_ROUTE_7": ALOLA_ROUTE_7})

# ------------------------------------------------------------------------------------------------------- Wela Volcano Park
# Its own world (zone 100, set 83). The file's floor comes in four pieces: the switchbacks up from Route 7 (301), the
# Captain's Gate ledge (302 up to the summit, zone 101), the "prettiest" Seismic Sister's west ledge and the "most
# charming" one's east side. USUM joins them by two tunnels (warp pairs 303 <-> 304, 305 <-> 306: here same-map lifts,
# dungeon.py "warps") and by slopes the walk grid has no floor on: the path down the west side from the gate, the
# ledges down the east side back to the switchbacks (one-way drops, as USUM's ledges). The "cutest" Seismic Sister by
# the first tunnel heals your team. Trainers: Sightseer Mariah, Ace Trainer Jim, Hiker Calhoun (Ultra Moon's teams).
# Kiawe's trial (USUM part 9) on the summit: three dances - watch, then spot what changed (12-14, gap G5: as USUM, no
# maths; src/world/alola_trials.py) -
# then Kiawe's Marowak, Hiker David (trainer 186), and Totem Alolan Marowak (Lv. 22, Thick Club, +2 Speed aura; ally
# Salazzle Lv. 20). After: the Firium Z, ten Quick Balls, Charizard on the Ride Pager (a flag, al_ride_charizard: the
# RIDE_PAGER item itself waits for Olivia's grand trial - main 11-30).


def _lift(at, to, kind="lift", lines=None):
    w = {"at": list(at), "to": list(to), "kind": kind}
    if lines:
        w["lines"] = list(lines)
    return w


def _wela_door(wid):
    d = next(d for d in GEO["WELA_VOLCANO_PARK"]["doors"] if d["id"] == wid)
    return d["x"], d["y"]


WELA_VOLCANO_PARK = route("WELA_VOLCANO_PARK", {
    4: [{"text": "Seismic Sister", "action": "EVENT",
         "event": {"lines": ["Seismic Sister: I'm the cutest of the three Seismic Sisters! This tunnel goes straight up to "
                             "the trial site. Let me get your team ready!", "(Your Pokemon were fully healed!)"],
                   "heal": True}}],
    3: _say("Seismic Sister", "Seismic Sister: I'm the prettiest Seismic Sister. The tunnel behind me comes out on the far "
                              "side of the mountain."),
    5: _say("Seismic Sister", "Seismic Sister: Most charming Seismic Sister, at your service! Mind the ledges going down."),
    1: [_say("Trial Guide", "Trial Guide: The Captain's Gate! Captain Kiawe waits at the summit.", condition=[B5_ROYAL]),
        _say("Trial Guide", "Trial Guide: The trial site is closed for now.", condition=["not:" + B5_ROYAL])],
}, exits={301: ("e", "ALOLA_ROUTE_7")}, doors={302: ("house", "summit")},
    rooms={"summit": _room("WELA_SUMMIT", {}, 100)})
_rooms_out(WELA_VOLCANO_PARK, {r: tuple(int(v) for v in xy.split(",")) for xy, r in WELA_VOLCANO_PARK["inside"].items()})
_w303, _w304, _w305, _w306 = (_wela_door(i) for i in (303, 304, 305, 306))
WELA_VOLCANO_PARK["warps"] = [
    _lift(_w303, _open_near("WELA_VOLCANO_PARK", _w304[0], _w304[1] + 1), lines=["(Through the tunnel, up the mountain.)"]),
    _lift(_w304, _open_near("WELA_VOLCANO_PARK", _w303[0], _w303[1] + 1), lines=["(Through the tunnel, back down.)"]),
    _lift(_w305, _open_near("WELA_VOLCANO_PARK", _w306[0], _w306[1] + 1), lines=["(Through the tunnel to the west side.)"]),
    _lift(_w306, _open_near("WELA_VOLCANO_PARK", _w305[0], _w305[1] + 1), lines=["(Through the tunnel to the east side.)"]),
    # (the slopes: west from the gate's ledge down to the prettiest sister; down the east side's ledges to the switchbacks)
    _lift(_open_near("WELA_VOLCANO_PARK", 28, 33), _open_near("WELA_VOLCANO_PARK", 5, 17), "drop",
          ["(You slide down the slope to the west.)"]),
    _lift(_open_near("WELA_VOLCANO_PARK", 66, 34), _open_near("WELA_VOLCANO_PARK", 49, 63), "drop",
          ["(You hop down the ledges.)"]),
]
_bar(WELA_VOLCANO_PARK, [_wela_door(302)], [B5_ROYAL], ["(The Captain's Gate is shut.)"])
_spots(WELA_VOLCANO_PARK, "WELA_VOLCANO_PARK", [(40, 63, "Sightseer Mariah", "l"), (72, 18, "Ace Trainer Jim", "d"),
                                                (70, 30, "Hiker Calhoun", "u")])
_items(WELA_VOLCANO_PARK, "WELA_VOLCANO_PARK", "wela")
_KIAWE = "sheet:al_kiawe.png"


def _dance(n, flag, ask, after, need):
    return {"requires": list(need) + ["not:" + flag], "world": "alola_trials", "dance": n, "flag": flag,
            "lines": list(ask) + ["(Kiawe and the Marowak dance by the firelight...)"],
            "wrong": ["Kiawe: Not quite! Watch the dance again - talk to me when you're ready."], "after": after}


_TOTEM_MAROWAK = {"name": "Totem Marowak", "class": "POKEMON", "sprite": "sm_kiawe.png", "team": [2018], "levels": [22],
                  "movesets": {"2018": ["HEX", "FLAME-WHEEL", "BRICK-BREAK", "DETECT"]}, "held": ["THICK_CLUB"],
                  "rewards": {"balls": 0}, "is_boss_battle": True, "no_catch": True,
                  "totem": {"aura": {"SPE": 2}, "ally": {"id": 758, "level": 20,
                                                          "moves": ["POISON-GAS", "VENOSHOCK", "EMBER", "SMOG"]}},
                  "dialogue": {"player_won": ["(Totem Marowak drops its flaming bone and backs away into the smoke.)"]}}
_KIAWE_TRIAL = {"text": "Captain Kiawe", "action": "EVENT", "_look": _KIAWE, "event": {"stages": [
    _dance(1, "al_wela_d1", ["Kiawe: My trial is a test of the eyes! Watch our dance, then we dance it again.",
                             "Kiawe: Tell me what changed the second time!"],
           ["Kiawe: Right! ...Hm? Marowak, what are you doing?!"], [B5_ROYAL]),
    {"requires": ["al_wela_d1"], "flag": "al_wela_m1", "lines": ["(Kiawe's Marowak leaps at you!)"],
     "battle": {"name": "Wild Pokemon", "class": "POKEMON", "sprite": "sm_kiawe.png", "team": [2018], "levels": [18],
                "movesets": {"2018": ["FLAME-WHEEL", "BONE-CLUB", "TAIL-WHIP", "GROWL"]}, "rewards": {"balls": 0},
                "is_boss_battle": True, "no_catch": True, "dialogue": {"player_won": ["(Marowak hops back into line.)"]}}},
    _dance(2, "al_wela_d2", ["Kiawe: The second dance! Keep your eyes on every dancer."],
           ["Kiawe: Right again! ...Who's that dancing with us?"], ["al_wela_m1"]),
    {"requires": ["al_wela_d2"], "flag": "al_wela_david", "lines": ["Hiker David: Heh, you caught me! Battle me instead!"],
     "battle": {"name": "Hiker David", "class": "HIKER", "sprite": "sm_hiker_gen7.png", "team": [126], "levels": [19],
                "movesets": {"126": ["SMOKESCREEN", "FEINT-ATTACK", "FIRE-SPIN", "CLEAR-SMOG"]}, "rewards": {"balls": 2},
                "dialogue": {"player_won": ["Hiker David: My dancing's better than my battling!"]}}},
    _dance(3, "al_wela_d3", ["Kiawe: The last dance - five of us now! Watch closely."],
           ["Kiawe: That's it! ...The ground shakes - the Totem Pokemon is here!"], ["al_wela_david"]),
    {"requires": ["al_wela_d3"], "flag": KIAWE_DONE, "also_flags": ["WELA_VOLCANO_PARK_boss_defeated"],
     "lines": ["Totem Marowak appears! Its aura flares up!"], "battle": _TOTEM_MAROWAK},
    {"requires": [KIAWE_DONE], "flag": "al_firium",
     "lines": ["Kiawe: Your fire burns hot! My trial is complete. Take the Firium Z - and the pose for Inferno Overdrive!",
               "{player_name} received the Firium Z!", "Kiawe: And ten Quick Balls. Catch them fast!",
               "Kiawe: Charizard will carry you to any place you've been - it's on your Ride Pager now.",
               "(Charizard was registered to the Ride Pager!)",
               "Kiawe: The tunnel north of Route 7 leads on to Route 8 - Mallow's trial is in Lush Jungle."],
     "gift_item": {"FIRIUM_Z": 1, "QUICK_BALL": 10}, "also_flags": ["al_ride_charizard"], "heal": True},
], "done": ["Kiawe: Mallow's trial is next, in Lush Jungle. Head north from Route 7, through the tunnel to Route 8."]}}
_summit = WELA_VOLCANO_PARK["rooms"]["summit"]
_people(_summit, "WELA_SUMMIT", {
    1: _KIAWE_TRIAL,
    2: _say("Marowak", "Marowak: Rawk! (It twirls its flaming bone.)", _look="mon:2018", no_tag=True),
    4: _say("Marowak", "Marowak: Rawk rawk! (It keeps the beat.)", _look="mon:2018", no_tag=True),
})
MAPS["WELA_VOLCANO_PARK"] = WELA_VOLCANO_PARK
# ===================================================================================================== batch 6 (main)
# Akala's south (USUM parts 11-13, Bulbapedia; 11-30 main): the Dimensional Research Lab meeting (after Mallow's trial),
# Diglett's Tunnel (the Skull grunts, Hau; Olivia), Route 9 (Looker's Thunder Stone, the police station), Konikoni City
# (Olivia's letter in her shop), Memorial Hill (Faba and the grunt), Akala Outskirts (Plumeria), the Ruins of Life's
# approach (Burnet and Lillie; Olivia's grand trial: the Rockium Z, the Akala stamp), the Hano Grand Resort (Faba invites
# you to Aether Paradise - batch 7). Konikoni's and Route 9's crops hold each other's ground: shut on each side of the
# seam (Konikoni: world rows <= 371 west of column 113). Heahea Beach / Hano Beach (their sand rings round the sea) and
# the ruins' inner maze (Machamp Shove, after the League) are later (ROADMAP_ALOLA batch 6).
MALLOW_DONE = "al_mallow_trial"   # (batch 5: Mallow's trial at Lush Jungle - alola-2 sets it)
AKALA_DONE = "al_olivia_trial"
_OLIVIA, _FABA, _PLUMERIA, _BURNET = "sheet:al_olivia.png", "sheet:al_skull_m.png", "sheet:al_plumeria.png", "sheet:al_lillie.png"
_FABA = "sheet:al_faba.png"   # (bigboykrow's sheet: alola_fan_sheets.py, 12-01)


def _rows_set(m, cells, ch):
    rows = [list(r) for r in m["art"]]
    for x, y in cells:
        rows[y][x] = ch
    m["art"] = ["".join(r) for r in rows]


# ------------------------------------------------------------------------------- Heahea City: the lab, the tunnel, Hano
_hx = {d["id"]: (d["x"], d["y"]) for d in GEO["HEAHEA_CITY"]["doors"]}
_rows_set(HEAHEA_CITY, [_hx[309]], "i")
_rows_set(HEAHEA_CITY, [_hx[308]], "j")
HEAHEA_CITY["exits"].update({"i": "DIGLETTS_TUNNEL", "j": "HANO_GRAND_RESORT"})
_bar(HEAHEA_CITY, [_hx[309]], ["al_burnet_lab"],
     ["Professor Kukui asked you to meet him at the Dimensional Research Lab first - it's by the bridge east."])
_bar(HEAHEA_CITY, [_hx[308]], [AKALA_DONE], ["The Hano Grand Resort is for guests. (Olivia's grand trial comes first.)"])
HEAHEA_CITY["rooms"]["lab"].setdefault("scenes", []).append(
    {"trigger": "enter", "condition": [MALLOW_DONE, "not:al_burnet_lab"], "flag": "al_burnet_lab", "cast": [],
     "call": ["Kukui: Woo! Here's my cousin, back from three trials! Burnet - come meet everyone!",
              "Burnet: Hi there! I'm Professor Burnet. This lab studies other dimensions - the Ultra Wormholes that open "
              "over Alola sometimes, and the Ultra Beasts that come through them.",
              "Hau: Whoa, other worlds? Like where Nebby came from?",
              "Kukui: Could be! Now - the last trial on Akala is Kahuna Olivia's grand trial. Head south through "
              "Diglett's Tunnel to Konikoni City."]})

# ------------------------------------------------------------------------------------------------------- Diglett's Tunnel
# Zone 99 (its own world): 302 north -> Heahea, 301 south -> Route 9, 303 west -> Konikoni's Lighthouse Point. The Skull
# grunts (Ultra Moon 443 Ekans / 444 Salandit, Lv. 23: USUM's multi battle with Hau at your side, here one after the
# other) block the way to Route 9; Hau's Max Ether after; Olivia (the file's person 1) says she'll wait in Konikoni.
DIGLETTS_TUNNEL = route("DIGLETTS_TUNNEL", {}, exits={302: ("e", "HEAHEA_CITY"), 301: ("f", "ALOLA_ROUTE_9"),
                                                      303: ("^", "KONIKONI_CITY")})
_people(DIGLETTS_TUNNEL, "DIGLETTS_TUNNEL", {
    4: [{"text": "Team Skull Grunt", "action": "EVENT", "_look": "sheet:al_skull_m.png", "condition": ["not:al_tunnel_grunt1"],
         "event": {"lines": ["Grunt: Yo! This tunnel's Team Skull turf now!", "Hau: Not if we've got anything to say about it!"],
                   "flag": "al_tunnel_grunt1",
                   "battle": _fight("Team Skull Grunt", "SKULL", "sm_skullgrunt.png", [23], [23], None,
                                    "Grunt: Tch! My partner'll get you!", balls=2)}}],
    5: [{"text": "Team Skull Grunt", "action": "EVENT", "_look": "sheet:al_skull_f.png",
         "condition": ["al_tunnel_grunt1", "not:al_tunnel_grunts"],
         "event": {"lines": ["Grunt: You think you can just walk past us?!"], "flag": "al_tunnel_grunts",
                   "battle": _fight("Team Skull Grunt", "SKULL", "sm_skullgrunt.png", [757], [23], None,
                                    "Grunt: Ugh, whatever! Skull out!", balls=2)}}],
    6: [_say("Hau", "Hau: Team Skull, blocking the tunnel? Let's show 'em!", _look=_HAU, condition=["not:al_tunnel_grunts"]),
        {"text": "Hau", "action": "EVENT", "_look": _HAU, "condition": ["al_tunnel_grunts", "not:al_tunnel_ether"],
         "event": {"lines": ["Hau: Nice team-up! Here - this'll help your Pokemon's moves.", "{player_name} received a Max Ether!"],
                   "gift_item": {"MAX_ETHER": 1}, "flag": "al_tunnel_ether"}},
        _say("Hau", "Hau: Konikoni City's past Route 9. Kahuna Olivia's there!", _look=_HAU, condition=["al_tunnel_ether"])],
    1: _say("Kahuna Olivia", "Olivia: Oh! You're the challenger Kukui told me about? I'll be at my jewelry shop in "
            "Konikoni City - come and find me there.", _look=_OLIVIA, condition=["al_burnet_lab"]),
})
_bar(DIGLETTS_TUNNEL, _tiles(DIGLETTS_TUNNEL, "f"), ["al_tunnel_grunts"],
     ["Two Team Skull grunts are blocking the way out!"])
_spots(DIGLETTS_TUNNEL, "DIGLETTS_TUNNEL", [(95, 25, "Worker Frank", "l"), (55, 45, "Worker Jeff", "r"),
                                            (30, 25, "Worker Vaclav", "d")])
_items(DIGLETTS_TUNNEL, "DIGLETTS_TUNNEL", "digletts")

# ------------------------------------------------------------------------------------------------ Route 9 / Konikoni City
ALOLA_ROUTE_9 = route("ALOLA_ROUTE_9", {}, exits={301: ("e", "DIGLETTS_TUNNEL"), 302: ("f", "KONIKONI_CITY"),
                                                  303: ("^", "MEMORIAL_HILL")},
                      doors={304: ("house", "police")}, rooms={"police": _room("ALOLA_R9_ROOM_146", {}, 85)})
_rooms_out(ALOLA_ROUTE_9, {r: tuple(int(v) for v in xy.split(",")) for xy, r in ALOLA_ROUTE_9["inside"].items()})
_shut(ALOLA_ROUTE_9, _rect(0, 0, 32, 41))   # (Konikoni's streets: world rows <= 371 west of column 113)
ALOLA_ROUTE_9["scenes"] = [
    {"trigger": {"zone": [30, 26, 54, 40]}, "condition": ["not:al_r9_looker"], "flag": "al_r9_looker_seen",
     "cast": [{"sheet": "kx_tourist_m.png", "from": list(_open_near("ALOLA_ROUTE_9", 42, 36)), "to": "player",
               "lines": ["???: Ah, a Trainer on the island challenge. The name is Looker - I am... between jobs.",
                         "Looker: Take this. A Thunder Stone - I have no use for it, and you may."],
               "then": "event:al_r9_looker"}]}]
_spots(ALOLA_ROUTE_9, "ALOLA_ROUTE_9", [(36, 36, "Police Officer Haruki", "d"), (25, 52, "Fisherman Mike", "r")])
_items(ALOLA_ROUTE_9, "ALOLA_ROUTE_9", "route9")

# Konikoni (zone 91): 302 -> 161 the Pokemon Center, 304 -> 144 the apparel shop, 305 -> 145 the salon, 306 -> 114
# Olivia's jewelry shop (115 upstairs), 307 -> 120 (121 / 122), 308 -> 116 Mallow's family's restaurant (117 / 118),
# 309 -> 153 (154; Ultra's own music); 301 south-east -> Route 9, 303 Lighthouse Point -> Diglett's Tunnel.
KONIKONI_CITY = town("KONIKONI_CITY", {}, {
    302: ("center", "center"), 304: ("house", "boutique"), 305: ("house", "salon"), 306: ("house", "olivia"),
    307: ("house", "house_120"), 308: ("house", "restaurant"), 309: ("house", "house_153"),
}, {
    "center": _room("KONIKONI_ROOM_161", _center_people("KONIKONI_ROOM_161"), 91),
    "boutique": _room("KONIKONI_ROOM_144", {}, 91),
    "salon": _room("KONIKONI_ROOM_145", {}, 91),
    "olivia": _room("KONIKONI_ROOM_114", {4: [
        {"text": "Probopass", "action": "EVENT", "_look": "mon:476", "no_tag": True, "condition": ["not:al_olivia_letter"],
         "event": {"lines": ["(Olivia's Probopass holds out a letter.)",
                             "\"Change of plans! Meet me at the Ruins of Life, east past Memorial Hill. - Olivia\"",
                             "(Probopass trundles upstairs... and comes back with a Max Potion.)",
                             "{player_name} received a Max Potion!"],
                   "gift_item": {"MAX_POTION": 1}, "flag": "al_olivia_letter"}},
        _say("Probopass", "Probopass: Prooo... (It points east, toward Memorial Hill.)", _look="mon:476", no_tag=True,
             condition=["al_olivia_letter"])]}, 91, {302: "olivia_2f"}),
    "olivia_2f": _room("KONIKONI_ROOM_115", {}, None, {303: "olivia"}),
    "house_120": _room("KONIKONI_ROOM_120", {}, 91, {302: "house_121"}),
    "house_121": _room("KONIKONI_ROOM_121", {}, None, {303: "house_120", 304: "house_122"}),
    "house_122": _room("KONIKONI_ROOM_122", {}, None, {305: "house_121"}),
    "restaurant": _room("KONIKONI_ROOM_116", {}, 91, {302: "restaurant_2"}),
    "restaurant_2": _room("KONIKONI_ROOM_117", {}, None, {303: "restaurant", 304: "restaurant_3"}),
    "restaurant_3": _room("KONIKONI_ROOM_118", {}, None, {305: "restaurant_2"}),
    "house_153": _room("KONIKONI_ROOM_153", {}, 91, {302: "house_154"}),
    "house_154": _room("KONIKONI_ROOM_154", {}, None, {301: "house_153"}),
}, exits={301: ("g", "ALOLA_ROUTE_9"), 303: ("h", "DIGLETTS_TUNNEL")})
_rooms_out(KONIKONI_CITY, {r: tuple(int(v) for v in xy.split(",")) for xy, r in KONIKONI_CITY["inside"].items()})
_shut(KONIKONI_CITY, _rect(0, 72, 65, 91) + _rect(58, 0, 65, 71))   # (Route 9's ground: south of the seam, east of 113)
KONIKONI_CITY["split"] = True   # (Lighthouse Point, behind a ledge line: reached from Diglett's Tunnel's west branch)
_add_person(KONIKONI_CITY, *_open_near("KONIKONI_CITY", 28, 36), _town_trainer(
    "Office Worker Dugal", "OFFICE_WORKER", "b2_clerk_m.png", "kx_tourist_m.png", [366], [23], "al_tr_dugal",
    "Dugal: My Clamperl! I should get back to the office...", "Dugal: Konikoni's market is the best on Akala, I swear."))
_items(KONIKONI_CITY, "KONIKONI_CITY", "konikoni")

# ------------------------------------------------------------------------------------ Memorial Hill / Akala Outskirts
# One field set (81), split at world column 44. Memorial Hill: Faba (the file's person 1) and an Aether employee facing a
# Skull grunt (person 4, Ultra Moon 88: Alolan Raticate Lv. 24) who has cornered a Slowpoke - after Olivia's letter.
# Akala Outskirts: Plumeria (person 8, Ultra Moon 89: Golbat 26, Salandit 27) blocks the way north to the ruins.
MEMORIAL_HILL = route("MEMORIAL_HILL", {}, exits={301: ("e", "ALOLA_ROUTE_9")})
AKALA_OUTSKIRTS = route("AKALA_OUTSKIRTS", {}, exits={302: ("e", "RUINS_OF_LIFE")})
_link_near("MEMORIAL_HILL", MEMORIAL_HILL, "AKALA_OUTSKIRTS", AKALA_OUTSKIRTS)
_people(MEMORIAL_HILL, "MEMORIAL_HILL", {
    4: [{"text": "Team Skull Grunt", "action": "EVENT", "_look": "sheet:al_skull_m.png",
         "condition": ["al_olivia_letter", "not:al_faba_grunt"],
         "event": {"lines": ["???: You there! A Trainer? I am Faba, branch chief of the Aether Foundation. This ruffian "
                             "is tormenting a poor Slowpoke - deal with him!",
                             "Grunt: Huh? Some kid's gonna stop me? Bring it!"], "flag": "al_faba_grunt",
                   "battle": _fight("Team Skull Grunt", "SKULL", "sm_skullgrunt.png", [2002], [24], None,
                                    "Grunt: Aw, man! Everybody scatter!", balls=2)}}],
    1: [_say("Aether Branch Chief Faba", "Faba: Hmm? A child on the island challenge, wandering among the graves?",
             _look=_FABA, condition=["not:al_faba_grunt"]),
        _say("Aether Branch Chief Faba", "Faba: Splendid work! Once your grand trial is done, come to the Hano Grand "
             "Resort - I'll show you and your friend Aether Paradise.", _look=_FABA, condition=["al_faba_grunt"])],
})
_people(AKALA_OUTSKIRTS, "AKALA_OUTSKIRTS", {
    8: [{"text": "Team Skull Admin Plumeria", "action": "EVENT", "_look": _PLUMERIA, "condition": ["not:al_plumeria"],
         "event": {"lines": ["???: So you're the kid who keeps messing with my grunts. I'm Plumeria - their big sister.",
                             "Plumeria: Leave Team Skull alone. Or I'll make you."], "flag": "al_plumeria",
                   "battle": _fight("Team Skull Admin Plumeria", "SKULL", "sm_plumeria.png", [42, 757], [26, 27],
                                    {42: ["POISON-FANG", "WING-ATTACK", "CONFUSE-RAY"],
                                     757: ["FLAME-BURST", "DRAGON-RAGE", "POISON-GAS"]},
                                    "Plumeria: ...Fine. But next time, I won't go easy.", balls=3, is_boss_battle=True)}}],
})
_bar(AKALA_OUTSKIRTS, _tiles(AKALA_OUTSKIRTS, "e"), ["al_plumeria"], ["A Punk Girl with pink and yellow hair blocks the path."])
_spots(MEMORIAL_HILL, "MEMORIAL_HILL", [(10, 18, "Preschooler Liam", "r"), (20, 10, "Gentleman Smith", "d"),
                                        (30, 15, "Madame Sayuri", "l"), (25, 25, "Punk Girl Melissa", "u")])
_spots(AKALA_OUTSKIRTS, "AKALA_OUTSKIRTS", [(15, 30, "Fisherman Vernon", "l"), (20, 20, "Black Belt Kenji", "d")])
_items(MEMORIAL_HILL, "MEMORIAL_HILL", "memorial")
_items(AKALA_OUTSKIRTS, "AKALA_OUTSKIRTS", "outskirts_akala")

# ------------------------------------------------------------------------------------------------ the Ruins of Life
# Zone 94: Burnet (person 1) has brought Lillie (person 3: she heals your team), Olivia (person 4) at the ruins' mouth:
# her grand trial (Ultra Moon 90: Anorith 27, Lileep 27, Lycanroc 28 holding the Rockium Z), then the Rockium Z and the
# Akala stamp (the badge; story.py hands out the Ride Pager with it). The inner maze (zones 95 / 96, Machamp Shove) waits
# for the post-game.
RUINS_OF_LIFE = route("RUINS_OF_LIFE", {}, exits={301: ("e", "AKALA_OUTSKIRTS")})
_people(RUINS_OF_LIFE, "RUINS_OF_LIFE", {
    1: _say("Professor Burnet", "Burnet: Lillie got a little lost looking for these ruins - I brought her along. Good luck "
            "with the grand trial!", _look="sheet:g5_burnet.png"),
    3: [{"text": "Lillie", "action": "HEAL", "_look": _LILLIE}],
    4: [{"text": "Kahuna Olivia", "action": "EVENT", "_look": _OLIVIA, "condition": ["al_plumeria", "not:" + AKALA_DONE],
         "event": {"lines": ["Olivia: Sorry about the change of plans - Tapu Lele called me here to tidy up the ruins.",
                             "Olivia: Now then. I'm Olivia, kahuna of Akala Island. Let's see your grand trial!"],
                   "flag": AKALA_DONE, "heal": True,
                   "battle": _fight("Island Kahuna Olivia", "KAHUNA", "sm_olivia.png", [347, 345, 745],
                                    [27, 27, 28], {347: ["BUG-BITE", "SMACK-DOWN", "METAL-CLAW"],
                                                   345: ["GIGA-DRAIN", "ANCIENT-POWER", "BRINE"],
                                                   745: ["BITE", "ROCK-TOMB"]},
                                    "Olivia: Rock-solid! You've cleared Akala's grand trial.", balls=5,
                                    held=[None, None, "ROCKIUM_Z"], is_boss_battle=True)}},
        {"text": "Kahuna Olivia", "action": "EVENT", "_look": _OLIVIA, "condition": [AKALA_DONE, "not:al_rockium"],
         "event": {"lines": ["Olivia: The Rockium Z is yours - and this pose: Continental Crush!",
                             "{player_name} received the Rockium Z!",
                             "Olivia stamped your Trainer Passport: the Akala Trial Completion stamp!",
                             "Hau: You did it! Hey - that Faba guy invited us to Aether Paradise. Let's go!",
                             "Olivia: The Hano Grand Resort is east of Heahea, across the bridge. Go see what Aether wants."],
                   "gift_item": {"ROCKIUM_Z": 1}, "give_badge": "AKALA_STAMP", "flag": "al_rockium"}},
        _say("Kahuna Olivia", "Olivia: Faba's waiting at the Hano Grand Resort, east of Heahea City.", _look=_OLIVIA,
             condition=["al_rockium"])],
})
_items(RUINS_OF_LIFE, "RUINS_OF_LIFE", "ruins_life")

# ------------------------------------------------------------------------------------------------ the Hano Grand Resort
# Zone 86 (set 73) to the hotel's door (302 -> 139 the lobby); Hano Beach east of it (zone 87) is a menu place for now.
# In the lobby Faba (the file's person 23) invites you to Aether Paradise (batch 7).
HANO_GRAND_RESORT = town("HANO_GRAND_RESORT", {}, {302: ("house", "lobby")}, {
    "lobby": _room("HANO_ROOM_139", {23: [
        _say("Aether Branch Chief Faba", "Faba: Ah, the challenger. Finish Olivia's grand trial, then we'll talk.",
             _look=_FABA, condition=["not:" + AKALA_DONE]),
        {"text": "Aether Branch Chief Faba", "action": "EVENT", "_look": _FABA, "condition": [AKALA_DONE],
         "event": {"lines": ["Faba: Welcome! Aether Paradise awaits - our boat leaves from here. Shall we?"],
                   "flag": "al_hano_faba", "travel": "AETHER_PARADISE"}}]}, 86),
}, exits={301: ("g", "HEAHEA_CITY")})
_rooms_out(HANO_GRAND_RESORT, {r: tuple(int(v) for v in xy.split(",")) for xy, r in HANO_GRAND_RESORT["inside"].items()})
_edge(HANO_GRAND_RESORT, "e", "HANO_BEACH")
_items(HANO_GRAND_RESORT, "HANO_GRAND_RESORT", "hano")

MAPS.update({"DIGLETTS_TUNNEL": DIGLETTS_TUNNEL, "ALOLA_ROUTE_9": ALOLA_ROUTE_9, "KONIKONI_CITY": KONIKONI_CITY,
             "MEMORIAL_HILL": MEMORIAL_HILL, "AKALA_OUTSKIRTS": AKALA_OUTSKIRTS, "RUINS_OF_LIFE": RUINS_OF_LIFE,
             "HANO_GRAND_RESORT": HANO_GRAND_RESORT})


# ------------------------------------------------------------------------------------------------ the beaches (batch 6)
# Heahea Beach (zone 88, set 76) and Hano Beach (87, set 73): floor kind 6 is their sand (alola_import KIND6_SAND).
# Heahea Beach: in from the city's road (warp 301); its stairs up to the hotel loop (302) are blocked by a line of
# Pyukumuku (USUM part 7: the file's people 1, 2, 10, 12). Mantine Surf from here (alola-2's src/minigames/mantine_surf.py):
# course 1 back to Big Wave Beach, course 2 on to Ula'ula Beach after Akala's grand trial. Samson Oak (person 7): his
# Totem Sticker swaps are side batch 16.
_SURF = "sheet:kx_swimmer_f.png"
_PYUK = _say("Pyukumuku", "Pyukumuku: Pyuuu... (It's lying across the stairs and won't budge.)", _look="mon:771", no_tag=True)
HEAHEA_BEACH = route("HEAHEA_BEACH", {
    1: _PYUK, 2: _PYUK, 10: _PYUK, 12: _PYUK,
    7: _say("Samson Oak", "Samson Oak: Alola! I'm Samson Oak. Find the Totem Stickers hidden round the islands, and "
            "I'll trade you something special!", _look="sheet:al_kukui.png"),
}, exits={301: ("e", "HEAHEA_CITY")})
_shut(HEAHEA_BEACH, _rect(0, 45, 45, 57))   # (the road on down: Heahea City's own, past the seam)
# (the attendants: the file stands them out on the Mantine pier, off the walk grid - on the sand by it)
_add_person(HEAHEA_BEACH, *_open_near("HEAHEA_BEACH", 22, 20), [
    _say("Mantine Surf attendant", "Attendant: The course to Ula'ula Island opens after Akala's grand trial!", _look=_SURF,
         condition=["not:" + AKALA_DONE]),
    {"text": "Mantine Surf attendant", "action": "EVENT", "_look": _SURF, "condition": [AKALA_DONE],
     "event": {"lines": ["Attendant: Off to Ula'ula Beach? The waves are big on this course - good luck!"],
               "minigame": "mantine_surf", "course": 2, "travel": "ULAULA_BEACH"}}])
_add_person(HEAHEA_BEACH, *_open_near("HEAHEA_BEACH", 22, 22), [
    {"text": "Mantine Surf attendant", "action": "EVENT", "_look": _SURF, "condition": [GRAND_DONE],
     "event": {"lines": ["Attendant: Mantine Surf back to Big Wave Beach on Melemele? Hop on!"],
               "minigame": "mantine_surf", "course": 1, "travel": "BIG_WAVE_BEACH"}}])
_items(HEAHEA_BEACH, "HEAHEA_BEACH", "heahea_beach")

# Hano Beach: east of the resort - their crops share world columns 246-250 (the resort's: shut here); the beach's west
# column is the way back. Its trainers (smpools 6: the swimmers stand by the water till the sea is walked).
HANO_BEACH = route("HANO_BEACH", {})
_shut(HANO_BEACH, _rect(0, 0, 4, 56))
_rows_set(HANO_BEACH, [(5, y) for y, r in enumerate(HANO_BEACH["art"]) if r[5] in '."s'], "<")
HANO_BEACH["exits"]["<"] = "HANO_GRAND_RESORT"
_spots(HANO_BEACH, "HANO_BEACH", [(12, 44, "Swimmer Chelsea", "u"), (30, 47, "Swimmer Roddy", "u"),
                                  (55, 12, "Swimmer Laura", "l"), (58, 30, "Swimmer Lawrence", "l"),
                                  (45, 40, "Black Belt Ross", "l"), (40, 46, "Swimmer Alicia", "u")])
_items(HANO_BEACH, "HANO_BEACH", "hano_beach")
MAPS.update({"HEAHEA_BEACH": HEAHEA_BEACH, "HANO_BEACH": HANO_BEACH})


# ===================================================================================================== batch 7 (main)
# Aether Paradise, first visit (USUM part 14, Bulbapedia; 11-30 main). Faba's ferry from the Hano Grand Resort lands at
# the B1F docks (zone 305: the walked map - its south edge is the boat back to Hano); the lift up to the 1F entrance
# (zone 304: the heal counter) and on to the 2F conservation area (zone 307: no warp in the file - the lift, linked here).
# Story: Faba's tour, Wicke takes over; Lusamine in the garden's north-west clearing; an Ultra Wormhole and the Ultra Beast
# (Nihilego, Lv. 27, aura +2 Defense; no Poke Balls work here); the Ultra Recon Squad unmask (Dulse and Zossie on the Sun
# side, Phyco and Soliera on the Moon side); Wicke's TM29 Psychic (our TM120) and the ferry on to Ula'ula (Malie City -
# batch 8). Zones 306 / 308 (the later visit's states) and 315-317 are batch 10's.
AETHER_DONE = "al_aether_ub"
_WICKE, _LUSAMINE = "sheet:al_wicke.png", "sheet:al_lusamine.png"
AETHER_PARADISE = route("AETHER_DOCKS", {}, doors={302: ("house", "entrance"), 301: ("house", "entrance")},
                        rooms={"entrance": _room("AETHER_PARADISE", {}, 305),
                               "conservation": _room("AETHER_CONSERVATION", {}, None)})
_rooms_out(AETHER_PARADISE, {"entrance": next((x, y) for xy, r in AETHER_PARADISE["inside"].items()
                                              for x, y in [tuple(int(v) for v in xy.split(","))] if r == "entrance")})
_shut(AETHER_PARADISE, _rect(0, 57, 79, 79))   # (the sea under the dock: its floor in the file is one flat plane)
_rows_set(AETHER_PARADISE, [(x, 56) for x in range(44, 80) if AETHER_PARADISE["art"][56][x] in '."s'], "v")
AETHER_PARADISE["exits"]["v"] = "HANO_GRAND_RESORT"   # (the dock's edge: the ferry back to Hano)
# the lift: the entrance's lift alcove by its B1F warp (302) <-> the conservation area's landing (the zone's start)
_ent, _con = AETHER_PARADISE["rooms"]["entrance"], AETHER_PARADISE["rooms"]["conservation"]
_lx, _ly = _open_near("AETHER_PARADISE", 64, 60)
_ent["art"][_ly] = _ent["art"][_ly][:_lx] + "k" + _ent["art"][_ly][_lx + 1:]
_ent["exits"]["k"] = "ROOM:conservation"
_cx, _cy = _open_near("AETHER_CONSERVATION", 39, 45)
_con["art"][_cy] = _con["art"][_cy][:_cx] + "k" + _con["art"][_cy][_cx + 1:]
_con["exits"]["k"] = "ROOM:entrance"
AETHER_PARADISE["scenes"] = [
    {"trigger": "enter", "condition": ["al_hano_faba", "not:al_aether_tour"], "flag": "al_aether_tour", "cast": [],
     "call": ["Faba: Welcome to Aether Paradise! Here we heal injured Pokemon - and study the Ultra Beasts that slip into "
              "Alola through Ultra Wormholes.",
              "Wicke: Branch Chief? There's a call for you upstairs.",
              "Faba: Hmph. Wicke, show our guests the rest. The president is waiting on the second floor.",
              "Wicke: Hello, you two! I'm Wicke. Let's take the lift up!"]}]
_people(AETHER_PARADISE, "AETHER_DOCKS", {
    1: _say("Wicke", "Wicke: The lift's just there - up to the entrance, then on to the conservation area.", _look=_WICKE,
            condition=["al_aether_tour", "not:" + AETHER_DONE])})
_add_person(_ent, *_open_near("AETHER_PARADISE", 46, 108), {"text": "Aether Employee", "action": "HEAL",
                                                             "_look": "sheet:al_aether_f.png"})
_UB_LINES = ["Lusamine: Welcome, welcome! I'm Lusamine, president of the Aether Foundation. I love all Pokemon - every "
             "last one of them!",
             "(The whole facility shudders... The air tears open, and something drifts out of a hole in the sky!)",
             "Wicke: An Ultra Wormhole?! Poke Balls won't work here - you'll have to drive it back!"]
AETHER_PARADISE["rooms"]["conservation"]["scenes"] = [
    {"trigger": {"zone": [28, 14, 50, 32]}, "condition": ["al_aether_tour", "not:" + AETHER_DONE], "flag": "al_aether_ub_seen",
     "cast": [{"sheet": "al_lusamine.png", "from": list(_open_near("AETHER_CONSERVATION", 38, 20)), "to": "player",
               "lines": _UB_LINES, "then": "event:al_aether_ub", "stay": True}]}]
_SQUAD = {SIDE_SUN: ("Dulse", "Zossie"), _SIDE_MOON: ("Phyco", "Soliera")}
_people(AETHER_PARADISE["rooms"]["conservation"], "AETHER_CONSERVATION", {
    12: [_say("Lusamine", "Lusamine: That poor creature was an Ultra Beast - lost, and in pain. I will save it and love it, "
              "just like all the rest.", _look=_LUSAMINE, condition=[AETHER_DONE])] + [
        _say("Ultra Recon Squad", "%s: We are the Ultra Recon Squad. Our world's light was stolen by Necrozma - the Blinding "
             "One." % a, "%s: The Ultra Beasts come from our side of the wormholes. We share all we know with Aether." % b,
             condition=[AETHER_DONE, side]) for side, (a, b) in _SQUAD.items()],
    2: [_say("Wicke", "Wicke: Our president's just through here, in the garden.", _look=_WICKE,
             condition=["not:" + AETHER_DONE]),
        {"text": "Wicke", "action": "EVENT", "_look": _WICKE, "condition": [AETHER_DONE, "not:al_aether_tm"],
         "event": {"lines": ["Wicke: Thank you for protecting the president! Please, take this.",
                             "{player_name} received TM120 (Psychic)!",
                             "Wicke: The ferry will take you on to Ula'ula Island - Malie City. Good luck, you two!"],
                   "gift_item": {"TM120": 1}, "flag": "al_aether_tm", "travel": "MALIE_CITY"}},
        _say("Wicke", "Wicke: The ferry to Ula'ula leaves from the docks!", _look=_WICKE, condition=["al_aether_tm"])],
    1: _say("Hau", "Hau: Whoa... Aether Paradise is huge! And that Ultra Beast - so weird!", _look=_HAU),
})
_items(AETHER_PARADISE, "AETHER_DOCKS", "aether_docks")
MAPS["AETHER_PARADISE"] = AETHER_PARADISE
_hano_lobby = HANO_GRAND_RESORT["rooms"]["lobby"]   # (Faba's boat lands you on the docks' pier)
for _p in _hano_lobby["people"]:
    for _o in (_p if isinstance(_p, list) else [_p]):
        if isinstance(_o, dict) and (_o.get("event") or {}).get("travel") == "AETHER_PARADISE":
            _o["event"]["lines"] = ["Faba: Welcome! Aether Paradise awaits - our boat leaves from here. Come along, you two."]
            _o["event"]["land_floor"] = [0] + list(_open_near("AETHER_DOCKS", 40, 30))   # (the docks' hall)


# ------------------------------------------------------------------------------------------------- Dividing Peak Tunnel
# Its own world (zone 93, set 77): 301 south to Route 7, 302 north to Route 8. Two of the Ultra Recon Squad investigate
# it (USUM part 10: Dulse and Zossie in Ultra Sun, Phyco and Soliera in Ultra Moon - the file's people 1-4).
MALLOW_DONE = "al_mallow_trial"
_URS = [_say("Ultra Recon Squad", "Dulse: ...This tunnel's aura readings are strange. We are the Ultra Recon Squad - "
             "we come from far away. Please, do not mind us.", condition=[SIDE_SUN]),
        _say("Ultra Recon Squad", "Soliera: We are the Ultra Recon Squad, here to study this world's light. "
             "The readings in this tunnel... are unusual.", condition=[_SIDE_MOON])]
DIVIDING_PEAK_TUNNEL = route("DIVIDING_PEAK_TUNNEL", {1: _URS},
                             exits={301: ("v", "ALOLA_ROUTE_7"), 302: ("^", "ALOLA_ROUTE_8")})
MAPS["DIVIDING_PEAK_TUNNEL"] = DIVIDING_PEAK_TUNNEL

# ------------------------------------------------------------------------------------------------------------ Route 8
# Zone 84 (set 71) with Route 5's north end joined in (set 68: the stretch between Route 8's seam 305 and Lush Jungle's
# entrance - Route 5's warp 303, here the way "g" into the jungle). 301 east: the Dividing Peak Tunnel; 302: the jungle's
# cave mouth; doors 303 -> 138 the Aether Foundation building, 306 / 307 -> 141 / 142 the Roadside Motel (Gladion in
# 141), 304 -> 148 the Fossil Restoration Center's yard, 308 -> 160 the Pokemon Center. Colress by the Aether building:
# TM43 Flame Charge (our TM038); Hau outside the Center. Trainers: Ultra Moon's teams, Ace Trainer Eileen last.
_LUSH_GATE = (48, 50)
ALOLA_ROUTE_8 = route("ALOLA_ROUTE_8", {
    12: [{"text": "Colress", "action": "EVENT", "condition": ["not:al_r8_colress"],
          "event": {"lines": ["Scientist: Ah, a Trainer! I study the bonds between people and Pokemon. I'm Colress.",
                              "Colress: Strength draws out a Pokemon's potential... take this, and show me yours.",
                              "{player_name} received TM038 (Flame Charge)!"],
                    "gift_item": {"TM038": 1}, "flag": "al_r8_colress"}},
         _say("Colress", "Colress: Lush Jungle lies just past Route 5's north end. Fascinating place.",
              condition=["al_r8_colress"])],
    9: _say("Hau", "Hau: Mallow's trial is in Lush Jungle - it's said to be full of tasty stuff! Let's go!",
            _look="sheet:al_hau.png", condition=["not:" + MALLOW_DONE]),
}, exits={301: ("e", "DIVIDING_PEAK_TUNNEL"), 302: ("g", "LUSH_JUNGLE")},   # (two ways to the jungle: see exit_order below)
    doors={303: ("house", "aether"), 306: ("house", "motel_141"), 307: ("house", "motel_142"), 304: ("house", "fossil"),
           308: ("center", "center")},
    rooms={"aether": _room("ROUTE8_AETHER", {1: _say("Aether Employee", "Aether Employee: The Aether Foundation cares for "
                                                     "Pokemon hurt in the wild - and by people. Welcome!",
                                                     _look="sheet:al_aether_f.png")}, 84),
           "motel_141": _room("ROUTE8_ROOM_141", {}, 84),
           "motel_142": _room("ROUTE8_ROOM_142", {}, 84),
           "fossil": _room("FOSSIL_CENTER", {1: _say("Pokemon Breeder", "Breeder: Fossils! One day I'll bring ancient "
                                                    "Pokemon back to life right here.")}, 84),
           "center": _room("ROUTE8_CENTER", _center_people("ROUTE8_CENTER"), 84)})
_rooms_out(ALOLA_ROUTE_8, {r: tuple(int(v) for v in xy.split(",")) for xy, r in ALOLA_ROUTE_8["inside"].items()})
_r8 = [list(r) for r in ALOLA_ROUTE_8["art"]]
_r8[_LUSH_GATE[1]][_LUSH_GATE[0]] = "f"
ALOLA_ROUTE_8["art"] = ["".join(r) for r in _r8]
ALOLA_ROUTE_8["exits"]["f"] = "LUSH_JUNGLE"
# (Jordan 11-30: the jungle cave's way out opened. Two ways between one pair of maps pair up by order - the jungle's main
#  floor before its cave, so Route 8's south way "f" first and its cave mouth (302) after it: exit_order)
_cm8 = next(d for d in GEO["ALOLA_ROUTE_8"]["doors"] if d["id"] == 302)
ALOLA_ROUTE_8["exit_order"] = [[_cm8["x"], _cm8["y"]]]
ALOLA_ROUTE_8["split"] = True   # (in parts: the cave mouth's pocket, its TM, is reached from the jungle's cave)
_add_person(ALOLA_ROUTE_8["rooms"]["motel_141"], *_open_near("ROUTE8_ROOM_141", 6, 6),
            _say("Gladion", "Gladion: ...What? Get out.", _look=_GLADION))
_spots(ALOLA_ROUTE_8, "ALOLA_ROUTE_8", [(70, 12, "Backpacker Kiana", "l"), (52, 14, "Rising Star Mikey", "d"),
                                        (40, 10, "Rising Star Nicki", "r"), (100, 16, "Scientist Tyrone", "l"),
                                        (24, 30, "Preschooler Kaleb", "r"), (10, 50, "Golfer Maile", "r"),
                                        (36, 62, "Golfer Alan", "l"), (108, 24, "Ace Trainer Eileen", "u")])
_items(ALOLA_ROUTE_8, "ALOLA_ROUTE_8", "route8")
_items(ALOLA_ROUTE_8["rooms"]["fossil"], "FOSSIL_CENTER", "fossil_center")
MAPS["ALOLA_ROUTE_8"] = ALOLA_ROUTE_8

# ------------------------------------------------------------------------------------------------------------ Lush Jungle
# Zone 105 (set 87) and its parts as rooms: 302 -> the Mago Berry trees (106, set 88), 303 -> the Honey bushes (107,
# set 89; 106 <-> 107 by their own way), 304 / 305 -> the Sudowoodo trees (108, set 90), whose 303 leads into the cave
# (109, set 91) out to Route 8. 301 south: Route 5's north end (on Route 8's map). Mallow's trial (USUM part 10): she
# sends you for the Mallow Special's three ingredients, one area at a time - a Mago Berry (a Fomantis, Lv. 17), Honey (a
# Comfey, Lv. 21), a Big Root (a Sudowoodo, Lv. 24) - then the dish draws Totem Lurantis (Lv. 24, Power Herb, +2 Speed;
# allies Kecleon and Comfey; the side areas' wild Pokemon from their own field sets). After: the Grassium Z and ten Nest Balls; Kukui's TM67 Smart Strike (our TM053).


def _ingredient(text, flag, need, sid, lv, moves, said, got):
    return [{"text": text, "action": "EVENT", "no_tag": True, "condition": [need, "not:" + flag],
             "event": {"lines": said, "flag": flag,
                       "battle": {"name": "Wild Pokemon", "class": "POKEMON", "sprite": "sm_mallow.png", "team": [sid],
                                  "levels": [lv], "movesets": {str(sid): moves}, "rewards": {"balls": 0},
                                  "is_boss_battle": True, "no_catch": True, "dialogue": {"player_won": got}}}},
            _say(text, "(Nothing more to gather here.)", no_tag=True, condition=[flag])]


_LUSH_ROOMS = {
    "nw": _room("LUSH_JUNGLE_NW", {2: _ingredient(
        "Mago Berry tree", "al_lush_mago", "al_lush_start", 753, 17, ["RAZOR-LEAF", "LEAFAGE", "FURY-CUTTER", "GROWTH"],
        ["(You reach for a Mago Berry... it was a Fomantis's stash!)"],
        ["(The Fomantis backs off. You picked the Mago Berry!)"])}, 105, {302: "n"}),
    "n": _room("LUSH_JUNGLE_N", {3: _ingredient(
        "Honey bush", "al_lush_honey", "al_lush_mago", 764, 21, ["VINE-WHIP", "DRAINING-KISS", "SWEET-KISS", "LEECH-SEED"],
        ["(You reach into the bush for the Honey... a Comfey bursts out!)"],
        ["(The Comfey flutters away. You gathered the Honey!)"])}, 105, {302: "nw"}),
    "e": _room("LUSH_JUNGLE_E", {2: _ingredient(
        "Odd tree", "al_lush_root", "al_lush_honey", 185, 24, ["ROCK-THROW", "ROCK-TOMB", "WOOD-HAMMER", "FLAIL"],
        ["(You tug at a Big Root among the trees... the tree moves! It's a Sudowoodo!)"],
        ["(The Sudowoodo stomps off. You pulled up the Big Root!)"])}, 105, {303: "cave"}),
    "cave": _room("LUSH_JUNGLE_CAVE", {}, None, {301: "e"}),
}
for _x, _y in ((16, 13), (16, 14), (15, 14)):   # (the Mago trees' way up north: a gap in the file's floor, two rows)
    _r = _LUSH_ROOMS["nw"]["art"]
    _r[_y] = _r[_y][:_x] + "." + _r[_y][_x + 1:]
_RW = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "alola_room_wild.json"), encoding="utf-8"))
for _rk, _gk in (("nw", "LUSH_JUNGLE_NW"), ("n", "LUSH_JUNGLE_N"), ("e", "LUSH_JUNGLE_E"), ("cave", "LUSH_JUNGLE_CAVE")):
    _LUSH_ROOMS[_rk]["wild_tables"] = _RW[_gk]   # (Jordan 11-30: each side area's own table - dev/builders/alola_wild.py ROOMS)
_cv = _LUSH_ROOMS["cave"]
_cd = next(d for d in GEO["LUSH_JUNGLE_CAVE"]["doors"] if d["id"] == 302)
_cv["art"][_cd["y"]] = _cv["art"][_cd["y"]][:_cd["x"]] + "f" + _cv["art"][_cd["y"]][_cd["x"] + 1:]
_cv["exits"]["f"] = "ALOLA_ROUTE_8"
_TOTEM_LURANTIS = {"name": "Totem Lurantis", "class": "POKEMON", "sprite": "sm_mallow.png", "team": [754], "levels": [24],
                   "movesets": {"754": ["LOW-SWEEP", "X-SCISSOR", "SOLAR-BLADE", "SYNTHESIS"]}, "held": ["POWER_HERB"],
                   "rewards": {"balls": 0}, "is_boss_battle": True, "no_catch": True,
                   "totem": {"aura": {"SPE": 2},
                             "ally": {"id": 352, "level": 22, "moves": ["SUNNY-DAY", "ANCIENT-POWER", "DIZZY-PUNCH", "SCREECH"]},
                             "ally2": {"id": 764, "level": 22,
                                       "moves": ["SUNNY-DAY", "FLORAL-HEALING", "FLOWER-SHIELD", "MAGICAL-LEAF"]}},
                   "dialogue": {"player_won": ["(Totem Lurantis folds its petals and slips back into the jungle.)"]}}
_MALLOW_TRIAL = {"text": "Captain Mallow", "action": "EVENT", "_look": _MALLOW, "event": {"stages": [
    {"requires": [KIAWE_DONE], "flag": "al_lush_start",
     "lines": ["Mallow: Welcome to Lush Jungle! My trial: help me cook the Mallow Special!",
               "Mallow: I need three ingredients - a Mago Berry from the north-west, Honey from the north, and a Big Root "
               "from the east. One at a time, please!"]},
    {"requires": ["al_lush_start", "al_lush_mago", "al_lush_honey", "al_lush_root"], "flag": MALLOW_DONE,
     "also_flags": ["LUSH_JUNGLE_boss_defeated"],
     "lines": ["Mallow: Mago Berry, Honey, Big Root - perfect! Into the pot... The Super Mallow Special is done!",
               "Mallow: Here it comes - the aroma's drawn in the Totem Pokemon!", "Totem Lurantis appears! Its aura flares up!"],
     "battle": _TOTEM_LURANTIS},
    {"requires": [MALLOW_DONE], "flag": "al_grassium",
     "lines": ["Mallow: You did it! My trial is complete. Take the Grassium Z - and the pose for Bloom Doom!",
               "{player_name} received the Grassium Z!", "Mallow: And ten Nest Balls!",
               "Kukui: Woo! Every trial on Akala, cleared! Here's a TM from me, cousin.",
               "{player_name} received TM053 (Smart Strike)!",
               "Kukui: Meet me at the Dimensional Research Lab in Heahea City. Then it's Olivia's grand trial!"],
     "gift_item": {"GRASSIUM_Z": 1, "NEST_BALL": 10, "TM053": 1}, "heal": True},
], "done": ["Mallow: Olivia's grand trial is next! Professor Kukui's waiting at the lab in Heahea City."]}}
LUSH_JUNGLE = route("LUSH_JUNGLE", {}, exits={301: ("e", "ALOLA_ROUTE_8")},
                    doors={302: ("house", "nw"), 303: ("house", "n"), 304: ("house", "e"), 305: ("house", "e")},
                    rooms=_LUSH_ROOMS)
_rooms_out(LUSH_JUNGLE, {r: tuple(int(v) for v in xy.split(",")) for xy, r in LUSH_JUNGLE["inside"].items()})
_add_person(LUSH_JUNGLE, *_open_near("LUSH_JUNGLE", 23, 41), _MALLOW_TRIAL)
_ld = {d["id"]: (d["x"], d["y"]) for d in GEO["LUSH_JUNGLE"]["doors"]}
_bar(LUSH_JUNGLE, [_ld[302]], ["al_lush_start"], ["Mallow: Talk to me first! The trial starts here at the entrance."])
_bar(LUSH_JUNGLE, [_ld[303]], ["al_lush_mago"], ["Mallow: The Mago Berry first - the trees to the north-west!"])
_bar(LUSH_JUNGLE, [_ld[304], _ld[305]], ["al_lush_honey"], ["Mallow: Honey next - the bushes up north!"])
for _k, _gk in (("", "LUSH_JUNGLE"), ("nw", "LUSH_JUNGLE_NW"), ("n", "LUSH_JUNGLE_N"), ("e", "LUSH_JUNGLE_E"),
                ("cave", "LUSH_JUNGLE_CAVE")):
    _items(LUSH_JUNGLE["rooms"][_k] if _k else LUSH_JUNGLE, _gk, _gk.lower())
MAPS["LUSH_JUNGLE"] = LUSH_JUNGLE
# ==================================================================================================== batch 8a (main)
# Ula'ula's west (USUM parts 15-16, Bulbapedia; 11-30 main): Malie City (the ferry from Aether; Hau's battle; the library,
# Lillie and the legend book; the Outer Cape), Malie Garden (Kukui at the tea shop - Guzma's battle there is 8b's),
# Route 10 (the bus stop's Skull grunts, the bus up the mountain), Mount Hokulani (Molayne's Steelium Z) and Hokulani
# Observatory: Sophocles' trial - USUM's: Pokemon on the big screen, the lights go out, what did you see? (12-14, gap G5:
# no maths; src/world/alola_trials.py),
# each drawing a Pokemon to the Pinger: Elekid, Electabuzz, then Totem Togedemaru (aura +2 Defense, allies Skarmory /
# Dedenne), the Electrium Z. Malie City and Route 10 share world 117's ground on the diagonal between their seam warps
# (Malie's 301, Route 10's 301): each map shuts the other's part. The Charjabug hunt and the Stufful roundup are left out.
SOPHOCLES_DONE = "al_sophocles_trial"
_SOPHOCLES, _MOLAYNE = "sheet:al_sophocles.png", "sheet:al_molayne.png"

# ------------------------------------------------------------------------------------------------------------ Malie City
# Doors (zone 174): 303 -> 223 the ferry terminal, 309 -> 224 the library (225 2F), 310 -> 229 the community center
# (230 / 231), 311 -> 226 the apparel shop, 312 -> 227 the sushi restaurant, 313 -> 233 the malasada shop, 304 -> 232 the
# salon, 308 -> 258 the Pokemon Center, 307 -> Malie Garden; 306 the Kantonian Gym (side batch 16: shut). Seams: 301
# Route 10, 302 Route 11 (8b), 305 / 314 the Outer Cape (zone 175, on this map).
MALIE_CITY = town("MALIE_CITY", {}, {
    303: ("house", "ferry"), 309: ("house", "library"), 310: ("house", "community"), 311: ("house", "boutique"),
    312: ("house", "sushi"), 313: ("house", "malasada"), 304: ("house", "salon"), 308: ("center", "center"),
}, {
    "ferry": _room("MALIE_ROOM_223", {}, 174),
    "library": _room("MALIE_ROOM_224", {}, 174, {302: "library_2f"}),
    "library_2f": _room("MALIE_ROOM_225", {}, None, {301: "library"}),
    "community": _room("MALIE_ROOM_229", {}, 174, {302: "community_class", 303: "community_market"}),
    "community_class": _room("MALIE_ROOM_230", {}, None, {301: "community"}),
    "community_market": _room("MALIE_ROOM_231", {}, None, {301: "community"}),
    "boutique": _room("MALIE_ROOM_226", {}, 174),
    "sushi": _room("MALIE_ROOM_227", {}, 174),
    "malasada": _room("MALIE_ROOM_233", {}, 174),
    "salon": _room("MALIE_ROOM_232", {}, 174),
    "center": _room("MALIE_ROOM_258", _center_people("MALIE_ROOM_258"), 174),
}, exits={301: ("g", "ALOLA_ROUTE_10"), 302: ("h", "ALOLA_ROUTE_11"), 307: ("i", "MALIE_GARDEN")})
_rooms_out(MALIE_CITY, {r: tuple(int(v) for v in xy.split(",")) for xy, r in MALIE_CITY["inside"].items()})
_shut(MALIE_CITY, _rect(0, 106, 30, 110) + _rect(31, 107, 66, 110))   # (Route 10's diagonal and Route 11's road south)
_bar(MALIE_CITY, _tiles(MALIE_CITY, "h"), [SOPHOCLES_DONE],
     ["A Trial Guide: Route 11's gate opens for challengers who've cleared Sophocles' trial at Hokulani Observatory."])
MALIE_CITY["scenes"] = [
    {"trigger": {"zone": [108, 94, 136, 110]}, "condition": ["al_aether_tm", "not:al_malie_hau"], "flag": "al_malie_hau_seen",
     "cast": [{"sheet": HAU, "from": list(_open_near("MALIE_CITY", 122, 104)), "to": "player",
               "lines": ["Hau: Welcome to Ula'ula! Malie City's got Johto-style everything - and I've got a new Z-Move to show you!"],
               "then": "event:al_malie_hau"}]}]
_people(MALIE_CITY, "MALIE_CITY", {
    2: _town_trainer("Team Skull Grunt", "SKULL", "sm_skullgrunt.png", "al_skull_f.png", [747], [28], "al_malie_grunt",
                     "Grunt: Ugh, a Mareanie can't do everything!", "Grunt: Skull's got bigger fish to fry, yo.",
                     ["al_malie_hau"]),
})
for _xy, _args in (((26, 30), ("Janitor Shawn", "JANITOR", "sm_janitor_gen7.png", "kx_worker_1.png", [2016], [28], "al_tr_shawn",
                               "Shawn: My son's tougher than me - go see him!", "Shawn: The Grimer here eat Alola's garbage.")),
                   ((28, 30), ("Ace Trainer Chase", "ACE_TRAINER", "sm_acetrainer_gen7.png", "kx_ace_m.png", [2015], [30], "al_tr_chase",
                               "Chase: Dad, I'll run the plant - I promise!", "Chase: Thanks for the battle. Dad's proud of this plant - and so am I.")),
                   ((22, 22), ("Rising Star Nainoa", "ACE_TRAINER", "sm_acetrainer_gen7.png", "kx_rising_star_m.png", [225, 749], [29, 28],
                               "al_tr_nainoa", "Nainoa: You're the real deal!", "Nainoa: The cape's breeze is the best in Malie."))):
    _add_person(MALIE_CITY, *_open_near("MALIE_CITY", *_xy), _town_trainer(*_args))
_lib = MALIE_CITY["rooms"]["library"]
_lib.setdefault("scenes", []).append(
    {"trigger": "enter", "condition": ["al_garden_kukui", "not:al_malie_library"], "flag": "al_malie_library", "cast": [],
     "call": ["Lillie: You came! I found it - The Light of Alola. An old legend about the Sunne and the Moone...",
              "Lillie: It says a beast that devours light came down from the sky, and the light of Alola was lost - until "
              "the island's people and their legendary Pokemon brought it back.",
              "Lillie: Necrozma... the Blinding One the Ultra Recon Squad spoke of. Nebby and I will keep reading. Go on to "
              "Route 10 - the bus to Hokulani leaves from its far end!"]})
_items(MALIE_CITY, "MALIE_CITY", "malie")

# --------------------------------------------------------------------------------------------------------- Malie Garden
MALIE_GARDEN = route("MALIE_GARDEN", {}, exits={301: ("e", "MALIE_CITY")})
MALIE_GARDEN["scenes"] = [
    {"trigger": "enter", "condition": ["al_malie_hau", "not:al_garden_kukui"], "flag": "al_garden_kukui", "cast": [],
     "call": ["Kukui: Alola, cousin! Pretty garden, yeah? Ula'ula's first trial is up at Hokulani Observatory.",
              "Kukui: Lillie's at the library, though - she wanted to show you something first. It's just west of here."]}]
_spots(MALIE_GARDEN, "MALIE_GARDEN", [(30, 50, "Sightseer Mitch", "r"), (24, 40, "Preschooler Nancy", "d"),
                                      (16, 30, "Sightseer Akali", "r"), (50, 50, "Bellhop Landon", "l"),
                                      (52, 50, "Sightseer Yuriko", "l")])
_items(MALIE_GARDEN, "MALIE_GARDEN", "malie_garden")

# --------------------------------------------------------------------------------------------------------------- Route 10
# Zone 164: 301 -> Malie City; its far (north-west) end is the bus stop, the Exeggutor Express up to Mount Hokulani - a
# way out once the two Skull grunts trying to steal the sign (Ultra Moon 223 Houndour, 224 Golbat, Lv. 29) are beaten.
ALOLA_ROUTE_10 = route("ALOLA_ROUTE_10", {}, exits={301: ("e", "MALIE_CITY")})
_shut(ALOLA_ROUTE_10, _rect(66, 0, 74, 47))   # (Malie's south-west corner, past the seam)
_bus = _open_near("ALOLA_ROUTE_10", 15, 4)
_rows_set(ALOLA_ROUTE_10, [_bus], "f")
ALOLA_ROUTE_10["exits"]["f"] = "MOUNT_HOKULANI"
_people(ALOLA_ROUTE_10, "ALOLA_ROUTE_10", {
    1: [{"text": "Team Skull Grunt", "action": "EVENT", "_look": "sheet:al_skull_m.png",
         "condition": ["al_malie_library", "not:al_bus_grunt1"],
         "event": {"lines": ["Grunt: Yo, this bus stop sign's comin' with us! Skull's takin' it!"], "flag": "al_bus_grunt1",
                   "battle": _fight("Team Skull Grunt", "SKULL", "sm_skullgrunt.png", [228], [29], None,
                                    "Grunt: Aw, man! My partner'll show you!", balls=2)}}],
    10: [{"text": "Team Skull Grunt", "action": "EVENT", "_look": "sheet:al_skull_m.png",
          "condition": ["al_bus_grunt1", "not:al_bus_grunts"],
          "event": {"lines": ["Grunt: Fine! You want the sign? Get through me!"], "flag": "al_bus_grunts",
                    "battle": _fight("Team Skull Grunt", "SKULL", "sm_skullgrunt.png", [42], [29], None,
                                     "Grunt: Forget the sign! Skull out!", balls=2)}}],
    2: _say("Professor Kukui", "Kukui: Nice work, cousin! If only Team Skull would challenge a real League instead... "
            "The Exeggutor Express runs up to Hokulani - I'll ride along.", _look=_KUKUI, condition=["al_bus_grunts"]),
})
_bar(ALOLA_ROUTE_10, [_bus], ["al_bus_grunts"], ["Two Team Skull grunts are crowding the bus stop sign."])
_spots(ALOLA_ROUTE_10, "ALOLA_ROUTE_10", [(40, 52, "Firefighter Alex", "l"), (25, 40, "Beauty Andrea", "d"),
                                          (55, 55, "Police Officer Mitchell", "l")])
_items(ALOLA_ROUTE_10, "ALOLA_ROUTE_10", "route10")

# ------------------------------------------------------------------------------------------------- Mount Hokulani + the trial
# Zone 187: the bus stop (way back down), 301 -> 242 the observatory (243 its hall; 245 the trial room, 244 a lab),
# 302 -> 263 the Pokemon Center. Molayne (person 2) gives the Steelium Z; Sophocles waits in the trial room.
_sl = (lambda n, flag, q, after, need: {
    "requires": list(need) + ["not:" + flag], "world": "alola_trials", "lights": n, "flag": flag,
    "lines": [q, "(The lights dim... the big screen flickers on.)"],
    "wrong": ["Sophocles: Nope! Memory's a muscle - talk to me and we'll run it again."], "after": after})


def _pinger(flag, need, sid, level, moves, line):
    return {"requires": list(need), "flag": flag, "lines": [line],
            "battle": {"name": "Wild Pokemon", "class": "POKEMON", "sprite": "sm_sophocles.png", "team": [sid], "levels": [level],
                       "movesets": {str(sid): moves}, "rewards": {"balls": 0}, "is_boss_battle": True, "no_catch": True,
                       "dialogue": {"player_won": ["(The Pokemon zaps off into the night sky.)"]}}}


_TOTEM_TOGEDEMARU = {"name": "Totem Togedemaru", "class": "POKEMON", "sprite": "sm_sophocles.png", "team": [777], "levels": [33],
                     "movesets": {"777": ["ZING-ZAP", "SPIKY-SHIELD", "IRON-HEAD", "BOUNCE"]}, "held": ["SITRUS_BERRY"],
                     "rewards": {"balls": 0}, "is_boss_battle": True, "no_catch": True,
                     "totem": {"aura": {"DEF": 2},
                               "ally": {"id": 227, "level": 32, "moves": ["STEALTH-ROCK", "STEEL-WING", "TAILWIND", "TORMENT"]},
                               "ally2": {"id": 702, "level": 31, "moves": ["SUPER-FANG", "EERIE-IMPULSE", "CHARM", "DISCHARGE"]}},
                     "dialogue": {"player_won": ["(Totem Togedemaru rolls up in a huff - its aura fades.)"]}}
_SOPHOCLES_TRIAL = {"text": "Captain Sophocles", "action": "EVENT", "_look": _SOPHOCLES, "event": {"stages": [
    _sl(1, "al_hoku_l1", "Sophocles: My trial tests your memory! Watch the Pokemon on the screen - then the lights go out.",
        ["Sophocles: Right! And the Pinger's picking something up!"], ["al_steelium"]),
    _pinger("al_hoku_p1", ["al_hoku_l1"], 239, 29, ["QUICK-ATTACK", "THUNDER-PUNCH", "LOW-KICK", "LEER"],
            "(An Elekid comes zapping in after the signal!)"),
    _sl(2, "al_hoku_l2", "Sophocles: Round two - more Pokemon this time. Remember every one!",
        ["Sophocles: Right again! Signal's even stronger this time!"], ["al_hoku_p1"]),
    _pinger("al_hoku_p2", ["al_hoku_l2"], 125, 30, ["ELECTRO-BALL", "LIGHT-SCREEN", "SWIFT", "THUNDER-WAVE"],
            "(An Electabuzz answers the Pinger's call!)"),
    _sl(3, "al_hoku_l3", "Sophocles: Last round - full power! Keep track of the order they come in.",
        ["Sophocles: Too much power! The Pinger's cables are tearing loose - Togedemaru, no!",
         "(A huge Togedemaru bursts in and soaks up the blast with its Lightning Rod... then turns on you!)"], ["al_hoku_p2"]),
    {"requires": ["al_hoku_l3"], "flag": SOPHOCLES_DONE, "lines": ["Totem Togedemaru's aura flares up!"],
     "battle": _TOTEM_TOGEDEMARU},
    {"requires": [SOPHOCLES_DONE, "not:al_electrium"], "flag": "al_electrium",
     "lines": ["Sophocles: You did it! My trial's complete. The Electrium Z is yours - and here's the pose for Gigavolt Havoc!",
               "{player_name} received the Electrium Z!"],
     "gift_item": {"ELECTRIUM_Z": 1}},
    {"requires": ["al_electrium"], "lines": ["Sophocles: Route 11's gate is open for you now - Acerola's trial is south "
                                             "of Malie!"]},
]}}
MOUNT_HOKULANI = route("MOUNT_HOKULANI", {}, doors={301: ("house", "observatory"), 302: ("center", "center")},
                       rooms={"observatory": _room("HOKULANI_ROOM_242", {}, 187, {302: "observatory_hall"}),
                              "observatory_hall": _room("HOKULANI_ROOM_243", {}, None, {301: "observatory", 302: "trial_room",
                                                                                         303: "observatory_lab"}),
                              "trial_room": _room("HOKULANI_ROOM_245", {}, None, {301: "observatory_hall"}),
                              "observatory_lab": _room("HOKULANI_ROOM_244", {}, None, {301: "observatory_hall"}),
                              "center": _room("HOKULANI_ROOM_263", _center_people("HOKULANI_ROOM_263"), 187)})
_rooms_out(MOUNT_HOKULANI, {r: tuple(int(v) for v in xy.split(",")) for xy, r in MOUNT_HOKULANI["inside"].items()})
_hbus = _open_near("MOUNT_HOKULANI", 29, 33)
_rows_set(MOUNT_HOKULANI, [_hbus], "e")
MOUNT_HOKULANI["exits"]["e"] = "ALOLA_ROUTE_10"   # (the Exeggutor Express back down)
_people(MOUNT_HOKULANI, "MOUNT_HOKULANI", {
    2: [{"text": "Molayne", "action": "EVENT", "_look": _MOLAYNE, "condition": ["not:al_steelium"],
         "event": {"lines": ["Kukui: See that peak through the haze? Mount Lanakila - where I'll build Alola's own Pokemon "
                             "League!", "Kukui: And this is Molayne, an old friend from my own island challenge.",
                             "Molayne: Hello! I'm not the captain anymore - I run the PC Storage System now. Here, take this "
                             "Steelium Z. My cousin Sophocles runs the trial inside.", "{player_name} received the Steelium Z!"],
                   "gift_item": {"STEELIUM_Z": 1}, "flag": "al_steelium"}},
        _say("Molayne", "Molayne: Sophocles is inside, through the Captain's Gate behind reception.", _look=_MOLAYNE,
             condition=["al_steelium"])]})
_trial = MOUNT_HOKULANI["rooms"]["trial_room"]
_people(_trial, "HOKULANI_ROOM_245", {3: [_SOPHOCLES_TRIAL]})
_spots(MOUNT_HOKULANI, "MOUNT_HOKULANI", [(40, 60, "Office Worker Jessica", "l"), (35, 80, "Hiker Thomas", "u"),
                                          (45, 95, "Golfer Sky", "l"), (55, 105, "Collector Todd", "l"),
                                          (60, 50, "Veteran Akira", "d")])
_items(MOUNT_HOKULANI, "MOUNT_HOKULANI", "hokulani")

MAPS.update({"MALIE_CITY": MALIE_CITY, "MALIE_GARDEN": MALIE_GARDEN, "ALOLA_ROUTE_10": ALOLA_ROUTE_10,
             "MOUNT_HOKULANI": MOUNT_HOKULANI})
for _p in AETHER_PARADISE["rooms"]["conservation"]["people"]:   # (Wicke's ferry lands you in Malie's terminal)
    for _o in (_p if isinstance(_p, list) else [_p]):
        if isinstance(_o, dict) and (_o.get("event") or {}).get("travel") == "MALIE_CITY":
            _o["event"]["land"] = ["ferry"] + list(_land("MALIE_ROOM_223"))


# ==================================================================================================== batch 8b (main)
# Ula'ula's south (USUM parts 17-18; 11-30 main): Guzma in Malie Garden (Kukui's Z-Crystal by your starter), Route 11,
# Route 12 (Hapu registers Mudsdale: its rough ground - floor kinds 20 / 22 - is opened on the map, alola_import
# OPEN_KINDS), Blush Mountain (+ the Geothermal Power Plant), Ula'ula Beach, Route 13 (Gladion asks you to protect Nebby;
# the motel, the trailer; Haina Desert's gate opens after Acerola's trial - batch 9), Tapu Village (Hau, the Ultra Recon
# Squad; Mount Lanakila's stairs - batch 13), Route 15's start + the Aether House (Acerola; the grunt at Lillie), Route
# 14 and the Thrifty Megamart: Acerola's trial - the Poke Finder's three photos (Gastly at the conveyor, Haunter in a
# cart, Gengar among the dolls), the false Acerola at the back door, then Totem Mimikyu in the back room (aura +1 to
# every stat, allies Banette / Jellicent), the Ghostium Z and ten Dusk Balls. Each pair of maps sharing world 117's
# ground is cut at its seam (Route 11 / 12, Route 12 / 13, Tapu / Route 15 / Route 14).
ACEROLA_DONE = "al_acerola_trial"
_ACEROLA, _GUZMA, _HAPU = "sheet:al_acerola.png", "sheet:al_guzma.png", "sheet:al_olivia.png"
_HAPU = "sheet:al_hapu.png"   # (ShiningStar5022's sheet: alola_fan_sheets.py)

# ------------------------------------------------------------------------------------------------ Malie Garden: Guzma
MALIE_GARDEN.setdefault("scenes", []).append(
    {"trigger": "enter", "condition": [SOPHOCLES_DONE, "not:al_guzma_garden"], "flag": "al_guzma_garden_seen",
     "cast": [{"sheet": "al_guzma.png", "from": list(_open_near("MALIE_GARDEN", 40, 64)), "to": "player",
               "lines": ["Guzma: Well, well. Kukui's little pet project, with a Z-Ring and everything.",
                         "Guzma: The island challenge? A League? Neither of 'em ever did a thing for me. I'm the strongest "
                         "there is - big bad Guzma, the one destruction in human form!",
                         "Kukui: Then show us, Guzma. Battle my cousin here."],
               "then": "event:al_guzma_garden"}]})
_add_person(MALIE_GARDEN, *_open_near("MALIE_GARDEN", 42, 62), [
    {"text": "Professor Kukui", "action": "EVENT", "_look": _KUKUI,
     "condition": ["al_guzma_garden", "not:al_kukui_z", "world:alola_starter:%d" % yours],
     "event": {"lines": ["Kukui: Woo! You showed him! Here - a Z-Crystal made for your partner's evolved form.",
                         "{player_name} received the %s!" % name.replace("_", " ").title(),
                         "Lillie: There you are! And this is Acerola - she says the next trial is past Route 11!"],
               "gift_item": {name: 1}, "flag": "al_kukui_z"}}
    for yours, name in ((722, "DECIDIUM_Z"), (725, "INCINIUM_Z"), (728, "PRIMARIUM_Z"))] + [
    _say("Professor Kukui", "Kukui: Route 11 runs south out of Malie. Acerola's trial waits beyond!", _look=_KUKUI,
         condition=["al_kukui_z"])])

# ------------------------------------------------------------------------------------------------ Routes 11 / 12 / 13
ALOLA_ROUTE_11 = route("ALOLA_ROUTE_11", {}, exits={301: ("e", "MALIE_CITY"), 302: ("f", "ALOLA_ROUTE_12")})
_shut(ALOLA_ROUTE_11, _rect(47, 0, 80, 1))   # (Malie's ferry road, past the seam)
_spots(ALOLA_ROUTE_11, "ALOLA_ROUTE_11", [(30, 15, "Preschooler Hayden", "r"), (50, 20, "Black Belt Alvaro", "l"),
                                          (65, 12, "Black Belt Clayton", "d")])
_items(ALOLA_ROUTE_11, "ALOLA_ROUTE_11", "route11")
MALIE_CITY["exits"]["h"] = "ALOLA_ROUTE_11"

ALOLA_ROUTE_12 = route("ALOLA_ROUTE_12", {}, exits={301: ("e", "ALOLA_ROUTE_11"), 302: ("f", "ALOLA_ROUTE_13"),
                                                    304: ("^", "ULAULA_BEACH"), 303: (">", "BLUSH_MOUNTAIN")})
_shut(ALOLA_ROUTE_12, _rect(0, 0, 13, 30) + _rect(0, 95, 40, 105))   # (Route 11's end; Route 13's road)
_add_person(ALOLA_ROUTE_12, *_open_near("ALOLA_ROUTE_12", 18, 9), [
    {"text": "Hapu", "action": "EVENT", "_look": _HAPU, "condition": ["not:al_ride_mudsdale"],
     "event": {"lines": ["???: You're the challenger? I've been looking for you since Akala. I'm Hapu.",
                         "Hapu: Ula'ula's rough ground is no place to walk on foot. Take my Mudsdale - it'll gallop over the "
                         "rocks for you.", "(Mudsdale Gallop was registered to the Ride Pager!)"], "flag": "al_ride_mudsdale"}},
    _say("Hapu", "Hapu: Mudsdale doesn't mind the rocks. Neither should you.", _look=_HAPU, condition=["al_ride_mudsdale"])])
_spots(ALOLA_ROUTE_12, "ALOLA_ROUTE_12", [(30, 20, "Rising Star Leilani", "l"), (62, 40, "Rising Star Matthew", "d"),
                                          (70, 60, "Scientist Jayson", "l"), (80, 70, "Surfer Robert", "l"),
                                          (75, 85, "Swimmer Sara", "u"), (50, 90, "Collector Andrew", "r")])
_items(ALOLA_ROUTE_12, "ALOLA_ROUTE_12", "route12")

ALOLA_ROUTE_13 = route("ALOLA_ROUTE_13", {}, exits={301: ("e", "ALOLA_ROUTE_12"), 303: ("^", "HAINA_DESERT")},
                       doors={306: ("house", "motel"), 307: ("house", "trailer"), 304: ("house", "motel_249"),
                              305: ("house", "motel_250")},
                       rooms={"motel": _room("ALOLA_R13_ROOM_237", {}, 167), "trailer": _room("ALOLA_R13_ROOM_238", {}, 167),
                              "motel_249": _room("ALOLA_R13_ROOM_249", {}, 167), "motel_250": _room("ALOLA_R13_ROOM_250", {}, 167)})
_rooms_out(ALOLA_ROUTE_13, {r: tuple(int(v) for v in xy.split(",")) for xy, r in ALOLA_ROUTE_13["inside"].items()})
_shut(ALOLA_ROUTE_13, _rect(64, 0, 115, 56))   # (the road on to Route 12, past the seam)
_tx = next((d["x"], d["y"]) for d in GEO["ALOLA_ROUTE_13"]["doors"] if d["id"] == 303)
_tv = _open_near("ALOLA_ROUTE_13", 0, 34)   # (the road west to Tapu Village: its seam warp lies just past the crop)
_rows_set(ALOLA_ROUTE_13, [_tv], "<")
ALOLA_ROUTE_13["exits"]["<"] = "TAPU_VILLAGE"
_bar(ALOLA_ROUTE_13, [_tx], [ACEROLA_DONE], ["A barricade blocks the way into Haina Desert. (It opens after Acerola's trial.)"])
_people(ALOLA_ROUTE_13, "ALOLA_ROUTE_13", {
    2: [_say("Gladion", "Gladion: ...Cosmog - Nebby. Lillie's Pokemon. Team Skull wants it, and so does someone worse. "
             "Protect them.", _look=_GLADION, condition=["not:" + ACEROLA_DONE]),
        _say("Gladion", "Gladion: Keep an eye on Lillie.", _look=_GLADION, condition=[ACEROLA_DONE])],
    1: _say("Hau", "Hau: Gladion's kinda scary... but I think he's worried about Lillie!", _look=_HAU)})
_items(ALOLA_ROUTE_13, "ALOLA_ROUTE_13", "route13")

# --------------------------------------------------------------------------------------- Ula'ula Beach / Blush Mountain
ULAULA_BEACH = route("ULAULA_BEACH", {}, exits={301: ("e", "ALOLA_ROUTE_12")})
_items(ULAULA_BEACH, "ULAULA_BEACH", "ulaula_beach")
BLUSH_MOUNTAIN = route("BLUSH_MOUNTAIN", {}, exits={301: ("e", "ALOLA_ROUTE_12")}, doors={302: ("house", "plant")},
                       rooms={"plant": _room("BLUSH_ROOM_246", {}, 188)})
_rooms_out(BLUSH_MOUNTAIN, {r: tuple(int(v) for v in xy.split(",")) for xy, r in BLUSH_MOUNTAIN["inside"].items()})
_spots(BLUSH_MOUNTAIN, "BLUSH_MOUNTAIN", [(35, 40, "Office Worker Shane", "d")])
_items(BLUSH_MOUNTAIN, "BLUSH_MOUNTAIN", "blush")

# ------------------------------------------------------------------------------------------- Tapu Village / Route 15
TAPU_VILLAGE = town("TAPU_VILLAGE", {}, {304: ("center", "center")},
                    {"center": _room("TAPU_ROOM_259", _center_people("TAPU_ROOM_259"), 168)},
                    exits={301: ("g", "ALOLA_ROUTE_13"), 302: ("h", "ALOLA_ROUTE_15"), 305: ("i", "ALOLA_ROUTE_14"),
                           303: ("j", "MOUNT_LANAKILA")})
_rooms_out(TAPU_VILLAGE, {r: tuple(int(v) for v in xy.split(",")) for xy, r in TAPU_VILLAGE["inside"].items()})
_shut(TAPU_VILLAGE, _rect(0, 0, 58, 33) + _rect(92, 0, 105, 44))   # (Route 15's ground; the road on to Route 13)
_bar(TAPU_VILLAGE, _tiles(TAPU_VILLAGE, "j"), ["al_lanakila_open"],
     ["Workers: The Pokemon League up on Mount Lanakila isn't finished yet. Come back later!"])
_people(TAPU_VILLAGE, "TAPU_VILLAGE", {
    1: _say("Hau", "Hau: That's Mount Lanakila up there - Kukui's building the League on top!", _look=_HAU),
    4: [_say("Ultra Recon Squad", "%s: The Blinding One, Necrozma, stole our world's light. We fear it may come to Alola."
             % a, condition=[side]) for side, (a, b) in _SQUAD.items()],
})
_add_person(TAPU_VILLAGE, *_open_near("TAPU_VILLAGE", 82, 37), _town_trainer(
    "Veteran Angus", "VETERAN", "sm_veteran_gen7.png", "kx_veteran_m.png", [372, 705, 444], [36, 36, 36], "al_tr_angus",
    "Angus: Hah! Tapu Bulu itself would tip its hat.", "Angus: This village was flattened by the guardian's anger."))
_items(TAPU_VILLAGE, "TAPU_VILLAGE", "tapu")

ALOLA_ROUTE_15 = route("ALOLA_ROUTE_15", {}, exits={301: ("e", "TAPU_VILLAGE")}, doors={302: ("house", "aether_house")},
                       rooms={"aether_house": _room("AETHER_HOUSE", {}, 170, {303: "aether_house_236"}),
                              "aether_house_236": _room("AETHER_HOUSE_236", {}, None, {305: "aether_house"})})
_rooms_out(ALOLA_ROUTE_15, {r: tuple(int(v) for v in xy.split(",")) for xy, r in ALOLA_ROUTE_15["inside"].items()})
_shut(ALOLA_ROUTE_15, _rect(95, 88, 139, 88))   # (Tapu's ground, past the seam; batch 9 widened the crop to the sea)
_people(ALOLA_ROUTE_15["rooms"]["aether_house"], "AETHER_HOUSE", {
    2: [{"text": "Acerola", "action": "EVENT", "_look": _ACEROLA, "condition": ["not:al_acerola_met"],
         "event": {"lines": ["???: Hiya! Looking for the captain? Surprise - it's me, Acerola!",
                             "Acerola: My trial isn't here, though. Head south to the old Thrifty Megamart on Route 14. "
                             "Spooky stuff happens there!"], "flag": "al_acerola_met"}},
        _say("Acerola", "Acerola: The Thrifty Megamart - Route 14, south of Tapu Village. I'll be at the door!", _look=_ACEROLA,
             condition=["al_acerola_met"])]})
_people(ALOLA_ROUTE_15, "ALOLA_ROUTE_15", {
    2: [{"text": "Team Skull Grunt", "action": "EVENT", "_look": "sheet:al_skull_m.png",
         "condition": ["al_acerola_met", "not:al_r15_grunt"],
         "event": {"lines": ["Lillie: Please, leave Nebby alone!", "Grunt: Hand over that weird Pokemon, girlie! ...Huh? "
                             "You wanna fight instead?"], "flag": "al_r15_grunt",
                   "battle": _fight("Team Skull Grunt", "SKULL", "sm_skullgrunt.png", [568], [35], None,
                                    "Grunt: Tch! You'll regret this - the boss'll hear about you!", balls=2)}}],
    12: _say("Lillie", "Lillie: Thank you... Nebby and I are all right. Go on - Acerola's trial is waiting!", _look=_LILLIE,
             condition=["al_r15_grunt"]),
})
_items(ALOLA_ROUTE_15, "ALOLA_ROUTE_15", "route15")

# ------------------------------------------------------------------------------------- Route 14 / the Thrifty Megamart
ALOLA_ROUTE_14 = route("ALOLA_ROUTE_14", {}, exits={308: ("e", "TAPU_VILLAGE"), 306: ("f", "THRIFTY_MEGAMART")})
_mart_door = next((x, y) for y, r in enumerate(ALOLA_ROUTE_14["art"]) for x, c in enumerate(r) if c == "f")
_bar(ALOLA_ROUTE_14, [_mart_door], ["al_acerola_met"], ["The Thrifty Megamart's doors are chained shut."])
_add_person(ALOLA_ROUTE_14, *_open_near("ALOLA_ROUTE_14", _mart_door[0] - 2, _mart_door[1] + 1), [
    _say("Acerola", "Acerola: Ready? The ghosts in there are pranksters. Find the one in charge and snap its picture with the "
         "Poke Finder!", _look=_ACEROLA, condition=["al_acerola_met", "not:" + ACEROLA_DONE]),
    {"text": "Acerola", "action": "EVENT", "_look": _ACEROLA, "condition": [ACEROLA_DONE, "not:al_ghostium"],
     "event": {"lines": ["Acerola: Let's see your photo... eek! A back room? This place never had a back room...",
                         "Acerola: W-well, you cleared my trial! The Ghostium Z is yours - and ten Dusk Balls!",
                         "{player_name} received the Ghostium Z and 10 Dusk Balls!"],
               "gift_item": {"GHOSTIUM_Z": 1, "DUSK_BALL": 10}, "flag": "al_ghostium"}},
    _say("Acerola", "Acerola: Kahuna Nanu's grand trial is next... wherever he's wandered off to!", _look=_ACEROLA,
         condition=["al_ghostium"])])
_spots(ALOLA_ROUTE_14, "ALOLA_ROUTE_14", [(70, 20, "Fisherman Hisato", "r"), (80, 18, "Collector Kawika", "d"),
                                          (88, 26, "Veteran Brone", "l"), (68, 28, "Swimmer Keoni", "u")])
_items(ALOLA_ROUTE_14, "ALOLA_ROUTE_14", "route14", water=True)


def _ghost(flag, need, sid, level, moves, lines):
    return [{"text": "Something", "action": "EVENT", "_look": "unseen", "no_tag": True,
             "condition": list(need) + ["not:" + flag],
             "event": {"lines": lines, "flag": flag,
                       "battle": {"name": "Wild Pokemon", "class": "POKEMON", "sprite": "sm_acerola.png", "team": [sid],
                                  "levels": [level], "movesets": {str(sid): moves}, "rewards": {"balls": 0},
                                  "is_boss_battle": True, "no_catch": True,
                                  "dialogue": {"player_won": ["(The ghost vanishes with a giggle.)"]}}}}]


THRIFTY_MEGAMART = route("MEGAMART", {}, exits={301: ("e", "ALOLA_ROUTE_14")}, doors={302: ("house", "back_room")},
                         rooms={"back_room": _room("MEGAMART_BACK", {}, 220)})
_rooms_out(THRIFTY_MEGAMART, {r: tuple(int(v) for v in xy.split(",")) for xy, r in THRIFTY_MEGAMART["inside"].items()})
for _xy, _args in (((18, 20), ("al_mega_gastly", [], 92, 30, ["CURSE", "CONFUSE-RAY", "MEAN-LOOK", "HYPNOSIS"],
                               ["(The conveyor belt starts moving by itself... You raise the Poke Finder - snap!)",
                                "(A Gastly was hiding there!)"])),
                   ((6, 14), ("al_mega_haunter", ["al_mega_gastly"], 93, 30, ["LICK", "NIGHT-SHADE", "SUCKER-PUNCH", "HYPNOSIS"],
                              ["(A shopping cart rattles to life... snap!)", "(A Haunter!)"])),
                   ((16, 8), ("al_mega_gengar", ["al_mega_haunter"], 94, 30, ["NIGHT-SHADE", "SHADOW-PUNCH", "SHADOW-BALL",
                                                                              "HYPNOSIS"],
                              ["(A heap of dolls floats into the air... snap!)", "(A Gengar was pulling the strings!)"]))):
    _add_person(THRIFTY_MEGAMART, *_open_near("MEGAMART", *_xy), _ghost(*_args))
_back = next((x, y) for y, r in enumerate(THRIFTY_MEGAMART["art"]) for x, c in enumerate(r) if c == "D")
_bar(THRIFTY_MEGAMART, [_back], ["al_mega_fake"], ["(The back door is locked.)"])
_add_person(THRIFTY_MEGAMART, *_open_near("MEGAMART", _back[0], _back[1] + 2), [
    {"text": "Acerola?", "action": "EVENT", "_look": _ACEROLA, "condition": ["al_mega_gengar", "not:al_mega_fake"],
     "event": {"lines": ["Acerola?: Leave. Leave. Leave...", "(Something's wrong with her face... You raise the Poke Finder - "
                         "snap!)", "(The false Acerola vanishes. The back door clicks open.)"], "flag": "al_mega_fake"}}])
_back_room = THRIFTY_MEGAMART["rooms"]["back_room"]
_add_person(_back_room, *_open_near("MEGAMART_BACK", 4, 4), [
    {"text": "Something", "action": "EVENT", "_look": "mon:778", "no_tag": True, "condition": ["not:" + ACEROLA_DONE],
     "event": {"lines": ["(The Poke Finder switches itself on... You turn around. A Mimikyu stands right behind you.)",
                         "(Snap! Totem Mimikyu's aura flares up!)"], "flag": ACEROLA_DONE,
               "battle": {"name": "Totem Mimikyu", "class": "POKEMON", "sprite": "sm_acerola.png", "team": [778], "levels": [35],
                          "movesets": {"778": ["SHADOW-CLAW", "PLAY-ROUGH", "LEECH-LIFE", "SLASH"]}, "held": ["LUM_BERRY"],
                          "rewards": {"balls": 0}, "is_boss_battle": True, "no_catch": True,
                          "totem": {"aura": {"ATK": 1, "DEF": 1, "SPA": 1, "SPD": 1, "SPE": 1},
                                    "ally": {"id": 354, "level": 32, "moves": ["SCREECH", "WILL-O-WISP", "FEINT-ATTACK", "CURSE"]},
                                    "ally2": {"id": 593, "level": 33, "moves": ["WATER-PULSE", "SNORE", "SPITE", "NIGHT-SHADE"]}},
                          "dialogue": {"player_won": ["(The Mimikyu slips away into the dark... and you find yourself outside.)"]}}}}])
_items(THRIFTY_MEGAMART, "MEGAMART", "megamart")

MAPS.update({"ALOLA_ROUTE_11": ALOLA_ROUTE_11, "ALOLA_ROUTE_12": ALOLA_ROUTE_12, "ALOLA_ROUTE_13": ALOLA_ROUTE_13,
             "ULAULA_BEACH": ULAULA_BEACH, "BLUSH_MOUNTAIN": BLUSH_MOUNTAIN, "TAPU_VILLAGE": TAPU_VILLAGE,
             "ALOLA_ROUTE_15": ALOLA_ROUTE_15, "ALOLA_ROUTE_14": ALOLA_ROUTE_14, "THRIFTY_MEGAMART": THRIFTY_MEGAMART})


# ===================================================================================================== batch 9 (main)
# Ula'ula's north, USUM parts 19-20 (Bulbapedia, in our words): with Acerola's trial done, Plumeria waits at the Aether House
# on Route 15 and battles you; Grimsley on the beach registers Sharpedo Jet; Route 15's sea and islands, Route 16 (the
# Center's cafe grunt, the Aether Base trailer), Ula'ula Meadow's walkways (Faba's warning), Route 17's rain and its
# police station (Nanu), the two gate grunts, then Po Town (Team Skull's town: walls from its own placed models,
# topwalls.py; the hedge holes are the file's same-map warps) and the Shady House: three passwords for the grunt at the
# balcony door, round the roof to Guzma's throne room (Ultra Moon 235: Golisopod, Masquerain, Pinsir Lv. 41), the
# Buginium Z. Nanu waits outside; at the Aether House Hau tells you Plumeria took Lillie and Nebby, Gladion battles you
# (UM 239), and Nanu calls you to his grand trial in Malie City (UM 154; the Darkinium Z, the Ula'ula stamp). Then
# Aether Paradise again: batch 10. Left for later: Route 15's island house (zone 248, the Mantine Surf building), the
# Lakes of the Sunne / Moone (post-game), Dexio / Sina in the Aether Base (Zygarde, post-game), the Ultra Moon Sandygast boy.
PLUMERIA_DONE, GUZMA_DONE, GLADION_DONE = "al_plumeria_r15", "al_guzma_shady", "al_gladion_house"
PO_NANU, SHADY_PASS, GATE_A, GATE_B = "al_po_nanu", "al_shady_pass", "al_r17_gate_a", "al_r17_gate_b"
_GUZMA, _SKULL = "sheet:al_guzma.png", "sheet:al_skull_m.png"
_NANU, _GRIMSLEY = "sheet:al_nanu.png", "sheet:al_grimsley.png"   # (Nanu: PurpleZaffre's sheet; Grimsley: the sheet Jordan sent - alola_fan_sheets.py)


def _sea_seam(a_key, a, b_key, b):
    """a's crop sits right above b's (one world): each open tile of a's bottom row and of b's top row a way across, onto
    the other map's nearest open tile off its own edge (land "v" / "^", sea "w" / "u" - surfed onto). Route 16 / Route 15:
    the two crops' sea doesn't line up tile for tile at the seam, so each side lands on the other's nearest."""
    ga, gb = GEO[a_key], GEO[b_key]
    dx = ga["origin"][0] - gb["origin"][0]
    for m, g, row, ch_land, ch_sea, other, og, odx, edge in (
            (a, ga, ga["h"] - 1, "v", "w", b, gb, dx, 0), (b, gb, 0, "^", "u", a, ga, -dx, ga["h"] - 1)):
        rows = [list(r) for r in m["art"]]
        orows = other["art"]
        cand = [(x, y) for y, r in enumerate(orows) for x, c in enumerate(r) if c in '."so' and abs(y - edge) in (1, 2, 3)]
        n = 0
        for x, c in enumerate(rows[row]):
            if c not in '."so' or not cand:
                continue
            tx, ty = min(cand, key=lambda t: (abs(t[0] - (x + odx)) + abs(t[1] - edge), t[1], t[0]))
            rows[row][x] = ch_sea if c == "o" else ch_land
            m["edge_to"]["%d,%d" % (x, row)] = [tx, ty]
            n += 1
        if n:
            m["exits"][ch_sea] = m["exits"][ch_land] = b_key if m is a else a_key
        m["art"] = ["".join(r) for r in rows]


def _pad(room_a, key_a, warp_a, name_b, key_b, warp_b):
    """One of two doors between the same two rooms (the Shady House's): warp_a's tile a pad onto the tile beside warp_b."""
    da = next(d for d in GEO[key_a]["doors"] if d["id"] == warp_a)
    db = next(d for d in GEO[key_b]["doors"] if d["id"] == warp_b)
    rows = [list(r) for r in room_a["art"]]
    rows[da["y"]][da["x"]] = "."
    room_a["art"] = ["".join(r) for r in rows]
    tx, ty = min(((x, y) for y, r in enumerate(GEO[key_b]["rows"]) for x, c in enumerate(r)
                  if c in '."' and (x, y) != (db["x"], db["y"])),
                 key=lambda t: (abs(t[0] - db["x"]) + abs(t[1] - db["y"]), t[1], t[0]))
    room_a.setdefault("links", {})["%d,%d" % (da["x"], da["y"])] = [name_b, tx, ty]


_pad_rooms = _pad   # (batch 11b uses it by this name: a later _pad of alola-2's takes the short one)


# ---------------------------------------------------------------------------------- Route 15: Plumeria, Grimsley, the sea
_add_person(ALOLA_ROUTE_15, *_open_near("ALOLA_ROUTE_15", 115, 66), [
    {"text": "Plumeria", "action": "EVENT", "_look": _PLUMERIA, "condition": ["al_ghostium", "not:" + PLUMERIA_DONE],
     "event": {"lines": ["Plumeria: So you're the kid my grunts keep crying about. Hau and the little captain can deal with "
                         "my escort - you're mine.", "Plumeria: Let's see how tough you really are!"], "flag": PLUMERIA_DONE,
               "battle": _fight("Team Skull Admin Plumeria", "SKULL", "sm_plumeria.png", [42, 758], [37, 38],
                                {42: ["WING-ATTACK", "POISON-FANG"], 758: ["DRAGON-PULSE", "FLAMETHROWER", "SLUDGE-BOMB"]},
                                "Plumeria: Tch... Want that Yungoos back? Come and get it in Po Town. If you dare.",
                                balls=4, is_boss_battle=True)}},
    _say("Acerola", "Acerola: They stole a little girl's Yungoos! Po Town's past Route 17 - and someone on the beach wants "
         "to see you first.", _look=_ACEROLA, condition=[PLUMERIA_DONE, "not:" + GUZMA_DONE])])
_add_person(ALOLA_ROUTE_15, *_open_near("ALOLA_ROUTE_15", 82, 64), [
    {"text": "Man in a kimono", "action": "EVENT", "_look": _GRIMSLEY, "condition": [PLUMERIA_DONE, "not:al_ride_sharpedo"],
     "event": {"lines": ["Man in a kimono: ...Heads, I help you. Tails, I don't. (He flips a coin.) ...Tails.",
                         "Man in a kimono: Hmph. Take it anyway - luck isn't everything. My Sharpedo will carry you across "
                         "the sea, and smash any rock in its way.", "Sharpedo Jet was registered to the Ride Pager!"],
               "flag": "al_ride_sharpedo"}},
    _say("Man in a kimono", "Man in a kimono: Life is a gamble. Win or lose, you keep going.", _look=_GRIMSLEY,
         condition=["al_ride_sharpedo"])])
_spots(ALOLA_ROUTE_15, "ALOLA_ROUTE_15", [(40, 30, "Surfer Jennis", "l"), (62, 22, "Swimmer Jared", "d"),
                                          (30, 60, "Swimmer Alexandria", "r"), (101, 74, "Ace Trainer Karla", "l"),
                                          (95, 66, "Ace Trainer Yuki", "d"), (75, 30, "Swimmer Kyra", "u")], ok='."so')
_items(ALOLA_ROUTE_15, "ALOLA_ROUTE_15", "route15", water=True)

# ---------------------------------------------------------------------------- Route 16: the Center's grunt, the Aether Base
ALOLA_ROUTE_16 = route("ALOLA_ROUTE_16", {}, exits={304: ("e", "ULAULA_MEADOW")},
                       doors={305: ("center", "center"), 306: ("house", "aether_base")},
                       rooms={"center": _room("ALOLA_R16_ROOM_261", {k: v for k, v in _center_people("ALOLA_R16_ROOM_261").items()
                                                                     if k != 5}, 171),   # (its Mart clerk is walled in behind
                                                                                          #  the counter: in front of it instead)
                              "aether_base": _room("ALOLA_R16_ROOM_240", {
                                  1: _say("Aether Scientist", "Scientist: This is the Aether Base. Our Reassembly Unit "
                                          "works with a certain Cube... Not that we have one yet.")}, 171)})
_rooms_out(ALOLA_ROUTE_16, {r: tuple(int(v) for v in xy.split(",")) for xy, r in ALOLA_ROUTE_16["inside"].items()})
_add_person(ALOLA_ROUTE_16["rooms"]["center"], *_open_near("ALOLA_R16_ROOM_261", 11, 15), [
    {"text": "Team Skull Grunt", "action": "EVENT", "_look": _SKULL, "condition": ["not:al_r16_cafe"],
     "event": {"lines": ["Grunt: Yo, barkeep! Where's my free drink?! ...What're YOU lookin' at?"], "flag": "al_r16_cafe",
               "battle": _fight("Team Skull Grunt", "SKULL", "sm_skullgrunt.png", [568], [35], None,
                                "Grunt: Fine, fine! I'm goin'!", rewards={"balls": 2, "MOOMOO_MILK": 1})}},
    _say("Barista", "Barista: Thank you for chasing that grunt off. Enjoy the Moomoo Milk - it's on the house.",
         condition=["al_r16_cafe"])])
_add_person(ALOLA_ROUTE_16["rooms"]["center"], 21, 14, {"text": "Shop", "action": "SHOP"})
_w307, _w308 = (next((d["x"], d["y"]) for d in GEO["ALOLA_ROUTE_16"]["doors"] if d["id"] == i) for i in (307, 308))
ALOLA_ROUTE_16["warps"] = [
    _lift(_w307, _open_near("ALOLA_ROUTE_16", _w308[0], _w308[1] - 1), "crawl", ["(You crawl under the trailer...)"]),
    _lift(_w308, _open_near("ALOLA_ROUTE_16", _w307[0], _w307[1] + 1), "crawl", ["(You crawl back out.)"])]
_spots(ALOLA_ROUTE_16, "ALOLA_ROUTE_16", [(26, 26, "Preschooler Kindra", "r"), (52, 30, "Scientist Reid", "l")])
_items(ALOLA_ROUTE_16, "ALOLA_ROUTE_16", "route16", water=True)
_sea_seam("ALOLA_ROUTE_16", ALOLA_ROUTE_16, "ALOLA_ROUTE_15", ALOLA_ROUTE_15)

# ------------------------------------------------------------------------------------------------- Ula'ula Meadow: Faba
ULAULA_MEADOW = route("ULAULA_MEADOW", {
    3: [{"text": "Faba", "action": "EVENT", "_look": _FABA, "condition": ["not:al_meadow_faba"],
         "event": {"lines": ["Faba: Well, if it isn't the trial-goer. Off to Po Town, are we? Team Skull's den - how reckless.",
                             "Faba: Should you see a girl with a strange Pokemon... no matter. The Aether Foundation will "
                             "handle everything. As always."], "flag": "al_meadow_faba"}},
        _say("Faba", "Faba: Run along. Po Town is north, past Route 17.", _look=_FABA, condition=["al_meadow_faba"])],
}, exits={301: ("e", "ALOLA_ROUTE_16"), 302: ("f", "ALOLA_ROUTE_17")})
_spots(ULAULA_MEADOW, "ULAULA_MEADOW", [(22, 26, "Dancer Mireille", "d"), (40, 33, "Office Worker Michelle", "l"),
                                        (36, 15, "Lass Rylee", "d"), (30, 44, "Golfer Dean", "u")])
_items(ULAULA_MEADOW, "ULAULA_MEADOW", "meadow")

# ------------------------------------------------------------------------------- Route 17: the police station, the gate
_R17_NANU = [_say("Scruffy man", "Man: ...Grunts in the way? Not my problem, kid.", _look=_NANU,
             condition=["not:" + GATE_A]),
        _say("Scruffy man", "Man: One down. Still one more in the way, kid.", _look=_NANU,
             condition=[GATE_A, "not:" + GATE_B]),
        _say("Scruffy man", "Man: Huh. You actually beat 'em. ...Fine, go on in. Don't say I didn't warn you.", _look=_NANU,
             condition=[GATE_A, GATE_B])]   # (the file stands him on the gate's own tile: beside it here)
ALOLA_ROUTE_17 = route("ALOLA_ROUTE_17", {}, exits={301: ("e", "ULAULA_MEADOW"), 302: ("f", "PO_TOWN")}, doors={303: ("house", "police")},
    trainers={4: ("Team Skull Grunt 1", 3), 1: ("Team Skull Grunt 4", 2), 2: ("Team Skull Grunt 5", 2)},
    extra_trainers=[_open_near("ALOLA_ROUTE_17", 28, 55) + ("Team Skull Grunt 2", "u", 3),
                    _open_near("ALOLA_ROUTE_17", 40, 33) + ("Team Skull Grunt 3", "l", 3)],
    rooms={"police": _room("ALOLA_R17_ROOM_239", {
        10: _say("Officer", "Officer: ...Po Town police station. Yeah, it's just me. And the Meowth. Don't touch the Meowth.",
                 _look=_NANU)}, 172, title="Police Station")})
_rooms_out(ALOLA_ROUTE_17, {r: tuple(int(v) for v in xy.split(",")) for xy, r in ALOLA_ROUTE_17["inside"].items()})
_add_person(ALOLA_ROUTE_17, *_open_near("ALOLA_ROUTE_17", 45, 18), _R17_NANU)
_bar(ALOLA_ROUTE_17, _tiles(ALOLA_ROUTE_17, "f"), [GATE_A, GATE_B],
     ["Grunt: Po Town's off limits, yo! Get past us first!"])
_items(ALOLA_ROUTE_17, "ALOLA_ROUTE_17", "route17")

# ------------------------------------------------------------------------------------------- Po Town and the Shady House
# Po Town: a route map (its hedge holes are warps). The Shady House (zones 208-219): 1F hall 208 (front door 301, the
# southwest door 308 out to the pool yard at Po Town's 305), its rooms 211 (two doors), 212, 213, 214, the stairs (302)
# to 2F 210: rooms 215 / 216 / 217, the balcony door (306) out onto the roof 219, round it and in by 307 to the east
# end of 2F, and Guzma's room 218 off it (305).
_SHADY_WORDS = ("SKULL", "POSSE", "BOSS")
_pw = lambda n, word: _say("Team Skull Grunt", "Grunt: ...zzz... password number %d... %s... zzz" % (n, word), _look=_SKULL)  # noqa: E731
_shady_rooms = {
    "shady": _room("SHADY_208", {}, 176, {302: "shady_2f", 303: "shady_n", 305: "shady_e", 306: "shady_w", 307: "shady_nw"},
                   title="Shady House"),
    "shady_n": _room("SHADY_211", {
        1: _say("Team Skull Grunt", "Grunt: The second password? Ha! As if... it's %s. Oops." % _SHADY_WORDS[1], _look=_SKULL)},
        None, {301: "shady"}, title="Shady House"),
    "shady_e": _room("SHADY_212", {}, None, {301: "shady"}, title="Shady House"),
    "shady_w": _room("SHADY_213", {1: _pw(1, _SHADY_WORDS[0])}, None, {301: "shady"}, title="Shady House"),
    "shady_nw": _room("SHADY_214", {}, None, {301: "shady"}, title="Shady House"),
    "shady_2f": _room("SHADY_210", {
        1: [{"text": "Team Skull Grunt", "action": "EVENT", "_look": _SKULL, "condition": ["not:" + SHADY_PASS],
             "event": {"lines": ["Grunt: Nobody goes out on the balcony without the passwords, yo. Three of 'em!"],
                       "quiz": [{"q": "Password one?", "options": ["SKULL", "GRUNT", "PO TOWN"], "right": 0},
                                {"q": "Password two?", "options": ["CREW", "POSSE", "GANG"], "right": 1},
                                {"q": "Password three?", "options": ["BOSS", "KING", "CHIEF"], "right": 0}],
                       "quiz_flag": SHADY_PASS, "must_be_right": True,
                       "wrong": ["Grunt: Wrong! Go ask around the house, yo."],
                       "after": ["Grunt: ...All three. Ugh. Fine, the balcony's open."]}},
            _say("Team Skull Grunt", "Grunt: Big Bro Guzma's room is round the roof, on the far side.", _look=_SKULL,
                 condition=[SHADY_PASS])]},
        None, {301: "shady", 302: "shady_nw2", 303: "shady_w2", 304: "shady_sw2", 305: "shady_boss"}, title="Shady House 2F"),
    "shady_nw2": _room("SHADY_215", {}, None, {301: "shady_2f"}, title="Shady House 2F"),
    "shady_w2": _room("SHADY_216", {
        1: [{"text": "Team Skull Grunt", "action": "EVENT", "_look": _SKULL, "condition": ["not:al_shady_216a"],
             "event": {"lines": ["Grunt: Intruder! Get 'em!"], "flag": "al_shady_216a",
                       "battle": _fight("Team Skull Grunt", "SKULL", "sm_skullgrunt.png", [2001], [38], None,
                                        "Grunt: Aw man... the last password's %s. Don't tell Guzma!" % _SHADY_WORDS[2])}},
            _say("Team Skull Grunt", "Grunt: Password three's %s, yo. Shh." % _SHADY_WORDS[2], _look=_SKULL,
                 condition=["al_shady_216a"])],
        2: _town_trainer("Team Skull Grunt", "SKULL", "sm_skullgrunt.png", "al_skull_f.png", [2002], [38], "al_shady_216b",
                         "Grunt: My Raticate... noooo!", "Grunt: The roof's the only way to the boss's room.")},
        None, {301: "shady_2f"}, title="Shady House 2F"),
    "shady_sw2": _room("SHADY_217", {}, None, {301: "shady_2f"}, title="Shady House 2F"),
    "shady_boss": _room("SHADY_218", {
        1: [{"text": "Guzma", "action": "EVENT", "_look": _GUZMA, "condition": ["not:" + GUZMA_DONE],
             "event": {"lines": ["Guzma: Well, well. You came all the way into my house, huh? That Yungoos? It's ours now.",
                                 "Guzma: You know what's scarier than me? NOTHING. Guzma is the hardest-hitting dude around!"],
                       "flag": GUZMA_DONE,
                       "battle": _fight("Team Skull Boss Guzma", "SKULL", "sm_guzma.png", [768, 284, 127], [41, 41, 41],
                                        {768: ["SUCKER-PUNCH", "RAZOR-SHELL", "FIRST-IMPRESSION"],
                                         284: ["AIR-SLASH", "BUG-BUZZ", "ICY-WIND"],
                                         127: ["THROAT-CHOP", "STORM-THROW", "X-SCISSOR"]},
                                        "Guzma: ...Give the kid the Yungoos. Whatever. I'll beat you someday.",
                                        balls=6, is_boss_battle=True)}},
            _say("Guzma", "Guzma: Get outta my room.", _look=_GUZMA, condition=[GUZMA_DONE, "not:al_buginium"])],
        3: [_say("Yungoos", "(The Yungoos squeaks happily and scampers out the door.)", _look="mon:734",
                 condition=[GUZMA_DONE])]},
        None, {301: "shady_2f"}, title="Guzma's Room"),
    "roof": _room("SHADY_219", {}, None, {}, title="Shady House Roof"),
}
_add_person(_shady_rooms["shady_boss"], *_open_near("SHADY_218", 7, 7), [
    {"text": "Chest", "action": "EVENT", "no_tag": True, "_look": "unseen", "condition": [GUZMA_DONE, "not:al_buginium"],
     "event": {"lines": ["(Guzma left something in the chest by his chair...)", "{player_name} found the Buginium Z!"],
               "gift_item": {"BUGINIUM_Z": 1}, "flag": "al_buginium"}}])
# the 1F hall's two doors into 211, 2F's balcony door and the roof's two ends: each its own pad
_pad(_shady_rooms["shady"], "SHADY_208", 304, "shady_n", "SHADY_211", 302)
_pad(_shady_rooms["shady_n"], "SHADY_211", 302, "shady", "SHADY_208", 304)
_pad(_shady_rooms["shady_2f"], "SHADY_210", 306, "roof", "SHADY_219", 301)
_pad(_shady_rooms["shady_2f"], "SHADY_210", 307, "roof", "SHADY_219", 302)
_pad(_shady_rooms["roof"], "SHADY_219", 301, "shady_2f", "SHADY_210", 306)
_pad(_shady_rooms["roof"], "SHADY_219", 302, "shady_2f", "SHADY_210", 307)
_rows_set(_shady_rooms["roof"], [(14, 7), (15, 7), (15, 6), (16, 6), (17, 6), (17, 5)], ".")   # (the roof's steps: the
#  walk grid reads them as a gap between the balcony's two halves)
_d306 = next((d["x"], d["y"]) for d in GEO["SHADY_210"]["doors"] if d["id"] == 306)
_bar(_shady_rooms["shady_2f"], [_d306], [SHADY_PASS], ["Grunt: Hey! Passwords first, yo!"])
_spots(_shady_rooms["shady"], "SHADY_208", [(16, 15, "Team Skull Grunt 3", "d"), (8, 14, "Team Skull Grunt 0", "r")])
_spots(_shady_rooms["shady_n"], "SHADY_211", [(7, 9, "Team Skull Grunt 1", "r")])
_spots(_shady_rooms["shady_2f"], "SHADY_210", [(23, 14, "Team Skull Grunt 4", "l")])
_spots(_shady_rooms["shady_sw2"], "SHADY_217", [(6, 6, "Team Skull Grunt 5", "d")])
_spots(_shady_rooms["roof"], "SHADY_219", [(21, 5, "Team Skull Grunt 2", "l")])
for _rk, _gk, _pf in (("shady_e", "SHADY_212", "shady212"), ("shady_w", "SHADY_213", "shady213"),
                      ("shady_nw2", "SHADY_215", "shady215"), ("shady_sw2", "SHADY_217", "shady217"),
                      ("roof", "SHADY_219", "shady219")):
    _items(_shady_rooms[_rk], _gk, _pf)

PO_TOWN = route("PO_TOWN", {
    1: [_say("Scruffy man", "Man: ...", _look=_NANU, condition=["not:" + GUZMA_DONE]),
        {"text": "Nanu", "action": "EVENT", "_look": _NANU, "condition": [GUZMA_DONE, "not:" + PO_NANU],
         "event": {"lines": ["Man: So you got the Yungoos back. Not bad, kid. The name's Nanu - I'm a cop, believe it or not.",
                             "Nanu: Here, let me patch your team up.", "(Your Pokemon were fully healed!)",
                             "Acerola: Uncle Nanu! And you got the Yungoos back! I'll take it home - meet me at the Aether "
                             "House!"], "heal": True, "flag": PO_NANU}},
        _say("Nanu", "Nanu: Acerola's waiting at the Aether House on Route 15.", _look=_NANU, condition=[PO_NANU])],
    10: _say("Team Skull Grunt", "Grunt: Nobody gets through the front gate, yo! Ain't movin'!", _look=_SKULL),
    11: _say("Team Skull Grunt", "Grunt: Hah! Try the hedges if you're so desperate.", _look=_SKULL),
}, exits={301: ("e", "ALOLA_ROUTE_17")}, doors={302: ("house", "shady"), 305: ("house", "shady"), 306: ("center", "center")},
    trainers={12: ("Team Skull Grunt 6", 3), 13: ("Team Skull Grunt 7", 3), 14: ("Team Skull Grunt 9", 2),
              15: ("Team Skull Grunt 10", 2), 4: ("Team Skull Grunt 11", 2)},
    extra_trainers=[_open_near("PO_TOWN", 8, 6) + ("Team Skull Grunt 12", "r", 2),
                    _open_near("PO_TOWN", 24, 30) + ("Office Worker Royce", "l", 1)],
    rooms=dict(_shady_rooms, center=_room("PO_ROOM_260", {
        3: {"text": "Grunt at the counter", "action": "HEAL", "_look": _SKULL},
        2: _say("Team Skull Grunt", "Grunt: This Center's ours now. The Mart? Closed. Forever. Heh."),
    }, 176, title="Po Town Pokemon Center")))
_rooms_out(PO_TOWN, {"shady": (20, 13), "center": next((d["x"], d["y"]) for d in GEO["PO_TOWN"]["doors"] if d["id"] == 306)})
_shady_out = PO_TOWN["rooms"]["shady"]
_shady_out["split"] = True   # (its northeast corner is reached through room 211's second door, as in the game)
PO_TOWN["rooms"]["shady_2f"]["split"] = True   # (its east end, Guzma's door, only round the roof)
_roof = PO_TOWN["rooms"]["roof"]
_roof["landings"] = [list(map(int, k.split(","))) for k in _roof["links"]]   # (no way out but its two doors back in:
#  the build's reach check starts from them)
_d308 = next((d["x"], d["y"]) for d in GEO["SHADY_208"]["doors"] if d["id"] == 308)
_rows_set(_shady_out, [_d308], "z")   # (its southwest door: out to the pool yard, in at Po Town's door 305)
_shady_out["exits"]["z"] = "OUT:11,8"
_yx, _yy = _open_near("PO_TOWN", 9, 8)
_shady_out["land"] = {"11,8": [_yx, _yy - 1]}   # (with_rooms sets you down one below "land")
_rows_set(PO_TOWN, [(20, 14)], ".")   # (the Shady House's front step: a low model the wall finder took for a wall)
PO_TOWN["back_doors"] = [[11, 8]]   # (the pool yard: only through the Shady House's southwest door)
_po_d = {d["id"]: (d["x"], d["y"]) for d in GEO["PO_TOWN"]["doors"]}
PO_TOWN["warps"] = [
    _lift(_po_d[a], _open_near("PO_TOWN", _po_d[b][0], _po_d[b][1] + dy), "hedge", ["(You squeeze through a hole in the hedge.)"])
    for a, b, dy in ((307, 308, -1), (308, 307, 1), (309, 310, -1), (310, 309, 1), (311, 312, -1), (312, 311, 1),
                     (303, 304, -1), (304, 303, 1))]
_bar(PO_TOWN, [(x, 77) for x in range(17, 24) if PO_TOWN["art"][77][x] in '."'], [GUZMA_DONE],   # (the front gate's
     ["Grunts: Ain't nobody comin' through this gate! Find another way, yo!"])   #  barricade, till Guzma's beaten)
_items(PO_TOWN, "PO_TOWN", "potown")

# -------------------------------------------------------------------- the Aether House: Lillie taken; Gladion; Nanu's call
_ah = ALOLA_ROUTE_15["rooms"]["aether_house"]
_add_person(_ah, *_open_near("AETHER_HOUSE", 9, 5), [
    {"text": "Gladion", "action": "EVENT", "_look": _GLADION, "condition": [PO_NANU, "not:" + GLADION_DONE],
     "event": {"lines": ["Hau: You're back! It's bad - Plumeria took Lillie and Nebby! Stealing the Yungoos was just to get "
                         "you away from here!", "Gladion: ...Lillie. She hid that Pokemon from everyone - even me.",
                         "Gladion: You're coming with me. But first, show me you're strong enough!"], "flag": GLADION_DONE,
               "battle": _fight("Team Skull Gladion", "SKULL", "sm_gladion.png", [42, 571, 772], [42, 42, 43],
                                {42: ["ACROBATICS", "POISON-FANG", "VENOSHOCK"], 571: ["SNARL", "HYPER-VOICE"],
                                 772: ["PURSUIT", "CRUSH-CLAW", "X-SCISSOR"]},
                                "Gladion: ...Fine. You'll do.", balls=5, is_boss_battle=True)}},
    _say("Gladion", "Gladion: Lillie's at Aether Paradise. We go as soon as you've seen the kahuna.", _look=_GLADION,
         condition=[GLADION_DONE])])
_add_person(_ah, *_open_near("AETHER_HOUSE", 8, 7), [
    {"text": "Nanu", "action": "EVENT", "_look": _NANU, "condition": [GLADION_DONE, "not:al_nanu_call"],
     "event": {"lines": ["Nanu: Hold it. Before you go running off... I'm Ula'ula's kahuna. Yeah, me.",
                         "Nanu: You want to finish your island challenge, come see me in Malie City. I'll be by the Pokemon "
                         "Center. Grand trial."], "flag": "al_nanu_call"}}])

# -------------------------------------------------------------------------------- Malie City: Nanu's grand trial (UM 154)
_mc = next((d["x"], d["y"]) for d in GEO["MALIE_CITY"]["doors"] if d["id"] == 308)
_add_person(MALIE_CITY, *_open_near("MALIE_CITY", _mc[0] + 3, _mc[1] + 2), [
    {"text": "Kahuna Nanu", "action": "EVENT", "_look": _NANU, "condition": ["al_nanu_call", "not:" + NANU_DONE],
     "event": {"lines": ["Nanu: ...You came. Figures. Grand trial of Ula'ula Island. Let's get this over with."],
               "flag": NANU_DONE, "heal": True,
               "battle": _fight("Island Kahuna Nanu", "KAHUNA", "sm_nanu.png", [302, 552, 2011],
                                [43, 43, 44], {302: ["POWER-GEM", "SHADOW-BALL", "FAKE-OUT"],
                                               552: ["CRUNCH", "ASSURANCE", "SWAGGER", "EARTHQUAKE"],
                                               2011: ["POWER-GEM", "FAKE-OUT", "DARK-PULSE"]},
                                "Nanu: ...Yeah. You passed.", balls=8, held=[None, None, "DARKINIUM_Z"],
                                is_boss_battle=True)}},
    {"text": "Kahuna Nanu", "action": "EVENT", "_look": _NANU, "condition": [NANU_DONE, "not:al_darkinium"],
     "event": {"lines": ["Nanu: The Darkinium Z. Black Hole Eclipse - try not to hurt yourself.",
                         "{player_name} received the Darkinium Z!",
                         "Nanu stamped your Trainer Passport: the Ula'ula Trial Completion stamp!",
                         "Gladion: ...We go to Aether Paradise. Now. The ferry leaves from Malie's terminal."],
               "gift_item": {"DARKINIUM_Z": 1}, "give_badge": "ULAULA_STAMP", "flag": "al_darkinium"}},
    _say("Kahuna Nanu", "Nanu: Go get the girl back, kid.", _look=_NANU, condition=["al_darkinium"])])

MAPS.update({"ALOLA_ROUTE_16": ALOLA_ROUTE_16, "ULAULA_MEADOW": ULAULA_MEADOW, "ALOLA_ROUTE_17": ALOLA_ROUTE_17,
             "PO_TOWN": PO_TOWN})


# ================================================================================= batch 10 (alola-ahead, 12-01)
# Aether Paradise again (USUM part 21, Bulbapedia). After Nanu's grand trial (al_darkinium), Gladion's ship from Malie's
# ferry terminal lands at the docks. The Employees who welcomed you are hostile: six on the docks (Ultra Moon's 258 / 348
# / 259 / 346 / 347 / 517) hold the lift; Faba (132: Hypno Lv. 43) on 1F, beaten, sends you down to B2F - the lift hall
# (zone 311), the hallway (312: Employees 137 / 242 / 243), Secret Lab A (313: Gladion's) and B (314: two Employees as a
# double battle, 134 + 136). Back on 1F Wicke heals you; two multi battles beside Hau (his team by your starter, 450-452)
# against Employee pairs (453 + 454, 455 + 456); Faba and an Employee (241 + 442) beside Gladion (441); Faba hands over the
# key. The courtyard north of the entrance (the entrance map's own): Skull grunts 228 / 229, Guzma (236) at the mansion's
# door; the mansion's hall (zone 315): Dulse (Sun side, 500) / Soliera (Moon side, 498), Poipole Lv. 47; Lusamine's room
# (zone 317): Lusamine (131), then she opens an Ultra Wormhole and goes through with Guzma; Nebby evolves into Cosmoem;
# the Ultra Recon Squad; Gladion's Master Ball. The ship on to Poni (batch 11) leaves from the docks: al_aether2_done.
AETHER2 = "al_aether2"
AETHER2_DONE = "al_aether2_done"
_EMPLOYEE_M, _EMPLOYEE_F = "sheet:al_aether_m.png", "sheet:al_aether_f.png"


def _ab(name, cls, sprite, team, levels, moves=None, **kw):
    b = {"name": name, "class": cls, "sprite": sprite, "team": list(team), "levels": list(levels), "rewards": {"balls": 2}}
    if moves:
        b["movesets"] = {str(k): v for k, v in moves.items()}
    b.update(kw)
    return b


def _aether_trainer(flag, look, lines, battle, after, cond=(AETHER2,)):
    return [{"text": battle["name"], "action": "EVENT", "_look": look, "condition": list(cond) + ["not:" + flag],
             "event": {"lines": lines, "flag": flag, "battle": battle}},
            _say(battle["name"], after, _look=look, condition=list(cond) + [flag])]


_HAU_PARTNER = {"name": "Hau", "class": "PKMN_TRAINER", "sprite": "sm_hau.png", "team": [2003, 136, 715, 128, 730],
                "levels": [43, 42, 42, 42, 44],
                "team_choice": {"722": [2003, 136, 715, 128, 730], "725": [2003, 134, 715, 128, 724],
                                "728": [2003, 470, 715, 128, 727]},
                "movesets": {"2003": ["THUNDERBOLT", "QUICK-ATTACK", "PSYCHIC"], "136": ["FIRE-FANG", "QUICK-ATTACK"],
                             "134": ["WATER-PULSE", "QUICK-ATTACK"], "470": ["GIGA-DRAIN", "QUICK-ATTACK"],
                             "715": ["DRAGON-PULSE", "AIR-CUTTER"], "128": ["PURSUIT", "HORN-ATTACK"],
                             "730": ["WATER-PULSE", "DISARMING-VOICE"], "724": ["RAZOR-LEAF", "SPIRIT-SHACKLE"],
                             "727": ["FIRE-FANG", "DARKEST-LARIAT"]}}
_GLADION_PARTNER = {"name": "Gladion", "class": "SKULL", "sprite": "sm_gladion.png", "team": [772, 42, 571], "levels": [44, 43, 43],
                    "movesets": {"772": ["PURSUIT", "CRUSH-CLAW", "X-SCISSOR", "IRON-HEAD"],
                                 "42": ["ACROBATICS", "POISON-FANG", "VENOSHOCK", "STEEL-WING"],
                                 "571": ["SNARL", "HYPER-VOICE", "GRASS-KNOT"]}}

# ---- the docks: the six Employees (where the file's later-state docks stand them, zone 306)
_DOCK_FOES = [(6, "al_a2_dock1", [2009, 733], [40, 40], (40, 13)), (7, "al_a2_dock2", [352, 508], [40, 40], (44, 32)),
              (8, "al_a2_dock3", [24, 754], [40, 40], (37, 32)), (9, "al_a2_dock4", [47, 426, 185], [40, 40, 40], (36, 33)),
              (10, "al_a2_dock5", [57], [40], (42, 14)), (11, "al_a2_dock6", [59], [41], (39, 14))]   # (zone 306's spots)
for _n, _f, _t, _l, _at in _DOCK_FOES:
    _x, _y = _open_near("AETHER_DOCKS", *_at)
    _add_person(AETHER_PARADISE, _x, _y, _aether_trainer(
        _f, _EMPLOYEE_M if _n % 2 else _EMPLOYEE_F, ["Employee: Intruders! The president's orders - nobody gets through!"],
        _ab("Aether Employee", "AETHER_EMPLOYEE", "sm_aetheremployee.png" if _n % 2 else "sm_aetheremployeef.png", _t, _l),
        "Employee: ...Go on, then. You won't get past the Branch Chief."))
_DOCKS_CLEAR = [f for _n, f, _t, _l, _at in _DOCK_FOES]
_bar(AETHER_PARADISE, _tiles(AETHER_PARADISE, "D"), _DOCKS_CLEAR, ["Employee: The lift's locked down! Not one step further!"])
AETHER_PARADISE["barred"][-1]["when"] = {"condition": [AETHER2]}
AETHER_PARADISE["scenes"].append(
    {"trigger": "enter", "condition": [AETHER2, "not:al_a2_arrived"], "flag": "al_a2_arrived", "cast": [],
     "call": ["Gladion: Aether Paradise... The Employees are blocking every way in. We go through them.",
              "Hau: We'll get Lillie's Nebby back - and find out what Lusamine's up to!"]})

# ---- 1F: Faba by the lift; B2F's lift (zone 311, the "j" lift beside the conservation area's)
_ent = AETHER_PARADISE["rooms"]["entrance"]
_add_person(_ent, *_open_near("AETHER_PARADISE", 66, 57), _aether_trainer(
    "al_faba1", "sheet:al_aether_m.png", ["Faba: You again! Turn back at once - Aether Paradise is closed to children!"],
    _ab("Aether Branch Chief Faba", "AETHER_BRANCH_CHIEF", "faba.png", [97], [43],
        {97: ["PSYCHIC", "HYPNOSIS", "DISABLE", "NIGHTMARE"]}, is_boss_battle=True),
    "Faba: Whatever you're looking for... it's down in the labs. Take the lift to B2F and leave me be."))
_jx, _jy = _open_near("AETHER_PARADISE", 61, 60)
_ent["art"][_jy] = _ent["art"][_jy][:_jx] + "j" + _ent["art"][_jy][_jx + 1:]
_ent["exits"]["j"] = "ROOM:b2_lift"
_bar(_ent, [(_jx, _jy)], ["al_faba1"], ["(The lift to B2F won't move. Faba has the key.)"])
_ent["barred"][-1]["when"] = {"condition": [AETHER2]}

AETHER_PARADISE["rooms"].update({
    "b2_lift": _room("AETHER_B2F_LIFT", {
        3: _say("Aether Employee", "Employee: These labs are off-limits! ...Not that I can stop you.", _look=_EMPLOYEE_M),}, None, {301: "b2_hall"}),
    "b2_hall": _room("AETHER_B2F_HALL", {}, None, {301: "b2_lift", 302: "lab_a", 303: "lab_b"}),
    "lab_a": _room("AETHER_LAB_A", {1: _say("Gladion", "Gladion: ...Type: Null. They made it here, to fight Ultra Beasts. "
                                            "And my mother called it a failure.", _look=_GLADION)}, None, {301: "b2_hall"}),
    "lab_b": _room("AETHER_LAB_B", {}, None, {301: "b2_hall"}),
})
for _rk, _title in (("b2_lift", "B2F Lift Hall"), ("b2_hall", "B2F Hallway"), ("lab_a", "Secret Lab A"),
                    ("lab_b", "Secret Lab B")):
    AETHER_PARADISE["rooms"][_rk]["title"] = _title
_b2l = AETHER_PARADISE["rooms"]["b2_lift"]
_shut(_b2l, [(2, 22), (25, 22), (2, 23), (3, 23), (24, 23), (25, 23), (25, 24)])   # (corner tiles over the scene's gaps)
_add_person(_b2l, *_open_near("AETHER_B2F_LIFT", 13, 16), _say("Hau", "Hau: The labs are this way! Let's look around!",
                                                                _look=_HAU))
_kx, _ky = _open_near("AETHER_B2F_LIFT", 13, 4)
_b2l["art"][_ky] = _b2l["art"][_ky][:_kx] + "k" + _b2l["art"][_ky][_kx + 1:]
_b2l["exits"]["k"] = "ROOM:entrance"
_hall = AETHER_PARADISE["rooms"]["b2_hall"]
for _n, _f, _t, _l in ((2, "al_a2_hall1", [2016], [41]), (3, "al_a2_hall2", [82], [41]), (4, "al_a2_hall3", [233], [41])):
    _gp = next(p for p in GEO["AETHER_B2F_HALL"]["people"] if p["n"] == _n)
    _add_person(_hall, *_open_near("AETHER_B2F_HALL", _gp["x"], _gp["y"]), _aether_trainer(
        _f, _EMPLOYEE_F if _n % 2 else _EMPLOYEE_M, ["Employee: The labs are classified! Halt!"],
        _ab("Aether Employee", "AETHER_EMPLOYEE", "sm_aetheremployeef.png" if _n % 2 else "sm_aetheremployee.png", _t, _l), "Employee: The files... they're in Lab B."))
_add_person(AETHER_PARADISE["rooms"]["lab_b"], *_open_near("AETHER_LAB_B", 7, 12), _aether_trainer(
    "al_a2_labb", _EMPLOYEE_M, ["Employees: The Cosmog files are ours! Both of us - get them!"],
    _ab("Aether Employee", "AETHER_EMPLOYEE", "sm_aetheremployee.png", [367], [41],
        battle_options={"double": True, "second_trainer": _ab("Aether Employee", "AETHER_EMPLOYEE", "sm_aetheremployeef.png",
                                                               [368], [41])}),
    "Employee: The files say it all: Cosmog, the Ultra Beasts... the president wants them all."))
_add_person(AETHER_PARADISE["rooms"]["lab_b"], *_open_near("AETHER_LAB_B", 4, 14), [
    _say("Hau", "Hau: These files... Cosmog can open Ultra Wormholes! That's why Lusamine wants Nebby!", _look=_HAU,
         condition=["al_a2_labb"]),
    _say("Hau", "Hau: Those two are guarding something!", _look=_HAU, condition=["not:al_a2_labb"])])
_bar(_hall, [tuple(d) for d in [(next(d["x"] for d in GEO["AETHER_B2F_HALL"]["doors"] if d["id"] == 303),
                                  next(d["y"] for d in GEO["AETHER_B2F_HALL"]["doors"] if d["id"] == 303))]],
     ["al_a2_hall1", "al_a2_hall2", "al_a2_hall3"], ["Employee: Lab B is classified! You'll have to get past us first!"])
_items(AETHER_PARADISE["rooms"]["lab_a"], "AETHER_LAB_A", "aether_lab_a")
_items(AETHER_PARADISE["rooms"]["entrance"], "AETHER_PARADISE", "aether_1f")   # (1F's own balls: alola_canon, 12-01)

# ---- back on 1F: Wicke heals you; two multi battles beside Hau; Faba and an Employee beside Gladion; the key
_add_person(_ent, *_open_near("AETHER_PARADISE", 60, 52), [
    {"text": "Wicke", "action": "EVENT", "_look": _WICKE, "condition": ["al_a2_labb", "not:al_a2_wicke"],
     "event": {"lines": ["Wicke: Oh, you're all right! Here, let me see to your Pokemon.", "(Your team was fully healed!)",
                         "Wicke: The president's mansion is past the north doors. Please - stop her."],
               "heal": True, "flag": "al_a2_wicke"}},
    _say("Wicke", "Wicke: The north doors lead to the president's mansion. Be careful!", _look=_WICKE,
         condition=["al_a2_wicke"])])
for _xy, _f, (_t1, _l1), (_t2, _l2) in (((58, 44), "al_a2_multi1", ([345], [41]), ([347], [41])),
                                        ((68, 44), "al_a2_multi2", ([126, 229], [42, 42]), ([125, 310], [42, 42]))):
    _add_person(_ent, *_open_near("AETHER_PARADISE", *_xy), _aether_trainer(
        _f, _EMPLOYEE_M, ["Employees: Two of us, two of you? Fine - Hau, is it? You're going down too!"],
        _ab("Aether Employee", "AETHER_EMPLOYEE", "sm_aetheremployee.png", _t1, _l1,
            battle_options={"double": True, "partner": _HAU_PARTNER,
                            "second_trainer": _ab("Aether Employee", "AETHER_EMPLOYEE", "sm_aetheremployeef.png", _t2, _l2)}),
        "Employee: ...The Branch Chief still holds the north doors.", cond=(AETHER2, "al_a2_wicke")))
_add_person(_ent, *_open_near("AETHER_PARADISE", 63, 40), _aether_trainer(
    "al_faba2", "sheet:al_aether_m.png",
    ["Faba: Not one step further! I have a new partner - and you'll face us both!",
     "Gladion: Then you'll face us both too. Go!"],
    _ab("Aether Branch Chief Faba", "AETHER_BRANCH_CHIEF", "faba.png", [344, 779, 97], [44, 44, 45],
        {344: ["EARTH-POWER", "EXTRASENSORY", "ANCIENT-POWER", "GRASS-KNOT"],
         779: ["AQUA-JET", "CRUNCH", "PSYCHIC-FANGS", "WATERFALL"], 97: ["PSYCHIC", "HYPNOSIS", "FOCUS-BLAST", "NIGHTMARE"]},
        is_boss_battle=True, rewards={"balls": 4},
        battle_options={"double": True, "partner": _GLADION_PARTNER,
                        "second_trainer": _ab("Aether Employee", "AETHER_EMPLOYEE", "sm_aetheremployee.png", [166, 247], [42, 42],
                                              {166: ["LIGHT-SCREEN", "REFLECT", "BUG-BUZZ", "AIR-SLASH"], 247: ["SNARL"]})}),
    "Faba: Fine! Take the key - the president's mansion is yours to fall in. Hmph!",
    cond=(AETHER2, "al_a2_multi1", "al_a2_multi2")))
_bar(_ent, [(x, 27) for x in range(58, 70) if _ent["art"][27][x] in '."s'], ["al_faba2"],
     ["(The doors north are locked. Faba has the key.)"])
_ent["barred"][-1]["when"] = {"condition": [AETHER2]}

# ---- the courtyard: Skull grunts, Guzma at the mansion door; the mansion
_add_person(_ent, *_open_near("AETHER_PARADISE", 55, 18), _aether_trainer(
    "al_a2_grunt1", "sheet:al_skull_m.png", ["Grunt: Yo, Team Skull's workin' with Aether now! Get lost!"],
    _ab("Team Skull Grunt", "SKULL", "sm_skullgrunt.png", [42], [42]), "Grunt: The Boss is up by the mansion. Good luck, heh."))
_add_person(_ent, *_open_near("AETHER_PARADISE", 72, 18), _aether_trainer(
    "al_a2_grunt2", "sheet:al_skull_f.png", ["Grunt: Big Boss Guzma said nobody gets near the mansion!"],
    _ab("Team Skull Grunt", "SKULL", "sm_skullgrunt.png", [2002], [42]), "Grunt: Ugh... whatever."))
_add_person(_ent, *_open_near("AETHER_PARADISE", 63, 15), _aether_trainer(
    "al_a2_guzma", "sheet:al_guzma.png",
    ["Guzma: Gladion went down like the rest. You think you're any different? Guzma is the name destruction wears!"],
    _ab("Team Skull Boss Guzma", "SKULL_BOSS", "sm_guzma.png", [768, 284, 127, 738], [45, 45, 45, 45],
        {768: ["SUCKER-PUNCH", "RAZOR-SHELL", "FIRST-IMPRESSION"], 284: ["AIR-SLASH", "BUG-BUZZ", "ICY-WIND"],
         127: ["THROAT-CHOP", "STORM-THROW", "X-SCISSOR", "STONE-EDGE"],
         738: ["FLASH-CANNON", "THUNDERBOLT", "BUG-BUZZ", "ENERGY-BALL"]}, is_boss_battle=True, rewards={"balls": 4}),
    "Guzma: ...Go on, then. The president's waiting inside.", cond=(AETHER2, "al_faba2")))
_md = next(d for d in GEO["AETHER_PARADISE"]["doors"] if d["id"] == 303)
_ent["art"][_md["y"]] = _ent["art"][_md["y"]][:_md["x"]] + "h" + _ent["art"][_md["y"]][_md["x"] + 1:]
_ent["exits"]["h"] = "ROOM:mansion_hall"
_bar(_ent, [(_md["x"], _md["y"])], ["al_a2_guzma"], ["(The mansion's doors are shut.)"])
AETHER_PARADISE["rooms"].update({
    "mansion_hall": _room("AETHER_MANSION_HALL", {1: [
        {"text": who, "action": "EVENT", "_look": "sheet:al_aether_m.png", "condition": [side, "not:al_a2_squad"],
         "event": {"lines": ["%s: Please leave Necrozma to the Ultra Recon Squad. We cannot let you go further." % who],
                   "flag": "al_a2_squad",
                   "battle": _ab("Ultra Recon Squad %s" % who, "ULTRA_RECON_SQUAD", spr, [803], [47],
                                 {803: ["NASTY-PLOT", "POISON-JAB", "TOXIC", "FELL-STINGER"]}, is_boss_battle=True,
                                 rewards={"balls": 3})}}
        for side, who, spr in ((SIDE_SUN, "Dulse", "sm_dulse.png"), (_SIDE_MOON, "Soliera", "sm_soliera.png"))] + [
        _say("Ultra Recon Squad", "(The Ultra Recon Squad steps aside.)", condition=["al_a2_squad"])]},
        None, {302: "mansion_room"}),
    "mansion_room": _room("AETHER_MANSION_ROOM", {}, None),
})
_mh = AETHER_PARADISE["rooms"]["mansion_hall"]
_mh["title"] = "Lusamine's Mansion"
AETHER_PARADISE["rooms"]["mansion_room"]["title"] = "Lusamine's Room"
_mh1 = next(d for d in GEO["AETHER_MANSION_HALL"]["doors"] if d["id"] == 301)
_mh["art"][_mh1["y"]] = _mh["art"][_mh1["y"]][:_mh1["x"]] + "v" + _mh["art"][_mh1["y"]][_mh1["x"] + 1:]
_mh["exits"]["v"] = "ROOM:entrance"
_mh2 = next(d for d in GEO["AETHER_MANSION_HALL"]["doors"] if d["id"] == 302)
_bar(_mh, [(_mh2["x"], _mh2["y"])], ["al_a2_squad"], ["(The Ultra Recon Squad is blocking the way.)"])
_mr = AETHER_PARADISE["rooms"]["mansion_room"]
_vx, _vy = _open_near("AETHER_MANSION_ROOM", 16, 37)
_mr["art"][_vy] = _mr["art"][_vy][:_vx] + "v" + _mr["art"][_vy][_vx + 1:]
_mr["exits"]["v"] = "ROOM:mansion_hall"
_add_person(_mr, *_open_near("AETHER_MANSION_ROOM", 15, 15), [
    {"text": "Lusamine", "action": "EVENT", "_look": _LUSAMINE, "condition": [AETHER2, "not:al_lusamine1"],
     "event": {"lines": ["Lusamine: You came all this way for that Cosmog? It's mine - its power opens the way to my "
                         "beautiful Ultra Beasts!", "Lusamine: Show me your strength, then. I'll show you mine!"],
               "flag": "al_lusamine1",
               "battle": _ab("Aether President Lusamine", "AETHER_PRESIDENT", "sm_lusamine.png", [36, 549, 428, 350, 760],
                             [47, 47, 47, 47, 47],
                             {36: ["MOONBLAST", "CHARM", "PSYCHIC", "HYPER-VOICE"], 549: ["PETAL-DANCE", "TEETER-DANCE", "STUN-SPORE"],
                              428: ["DIZZY-PUNCH", "THUNDER-PUNCH", "ICE-PUNCH", "FIRE-PUNCH"],
                              350: ["HYDRO-PUMP", "ICY-WIND", "FLAIL", "DRAGON-PULSE"],
                              760: ["ZEN-HEADBUTT", "DRAIN-PUNCH", "TAKE-DOWN", "DUAL-CHOP"]},
                             is_boss_battle=True, rewards={"balls": 5},
                             dialogue={"player_won": ["Lusamine: ...How dull. Then I'll go to them myself."]})}}])
_mr["scenes"] = [
    {"trigger": "enter", "condition": ["al_lusamine1", "not:al_a2_wormhole"], "flag": "al_a2_wormhole", "cast": [],
     "call": ["(Lusamine holds up the cube holding Nebby. The air tears open - an Ultra Wormhole!)",
              "Lusamine: My precious Ultra Beasts are waiting. Guzma - come!",
              "(Lusamine and Guzma step through the wormhole. It seals shut behind them... The cube drops open.)",
              "Hau: Nebby! It's... different. It's not a Cosmog anymore!",
              "(Nebby evolved into Cosmoem!)",
              "Ultra Recon Squad: She went through for her own reasons... To reach Ultra Megalopolis and Necrozma, you will need "
              "the power of Alola's legendary Pokemon of the sun and the moon."]}]
_add_person(_mr, *_open_near("AETHER_MANSION_ROOM", 18, 21), [
    {"text": "Gladion", "action": "EVENT", "_look": _GLADION, "condition": ["al_a2_wormhole", "not:" + AETHER2_DONE],
     "event": {"lines": ["Gladion: ...You fought for Lillie, and for Nebby. Take this - it was meant for my mother.",
                         "{player_name} received a Master Ball!",
                         "Gladion: Rest here tonight. Tomorrow the ship leaves the docks for Poni Island."],
               "gift_item": {"MASTER_BALL": 1}, "flag": AETHER2_DONE, "heal": True}},
    _say("Gladion", "Gladion: The ship to Poni leaves from the docks.", _look=_GLADION, condition=[AETHER2_DONE])])
_add_person(_mr, *_open_near("AETHER_MANSION_ROOM", 15, 20), _say(
    "Hau", "Hau: Lillie's safe, and Nebby too! Now we just have to go after them - right, Nebby?", _look=_HAU,
    condition=["al_a2_wormhole"]))
# (Lillie, brought here by Guzma, is free once the wormhole closes - USUM part 21: you meet her the next day, and she
#  sets out for Poni with you; the encyclopedia's Alola card 6: she was never seen at Aether)
_add_person(_mr, *_open_near("AETHER_MANSION_ROOM", 13, 18), [
    _say("Lillie", "Lillie: Thank you for coming for me - and for Nebby. Mother went through to the Ultra Beasts... "
         "I'll go to Poni Island. The legends there might help us reach her.", _look=_LILLIE, condition=["al_a2_wormhole"])])

# ---- Malie's ferry terminal: Gladion's ship (USUM: he sails you there himself)
_add_person(MALIE_CITY["rooms"]["ferry"], *_open_near("MALIE_ROOM_223", 12, 8), [
    {"text": "Gladion", "action": "EVENT", "_look": _GLADION, "condition": ["al_darkinium", "not:" + AETHER2],
     "event": {"lines": ["Gladion: You're ready? Then we sail for Aether Paradise. Hau's coming too."],
               "flag": AETHER2, "travel": "AETHER_PARADISE",
               "land_floor": [0] + list(_open_near("AETHER_DOCKS", 40, 50))}}])

# ================================================================================= batch 13 (alola-ahead, 12-01)
# Mount Lanakila and the Pokemon League (USUM parts 27-28, Bulbapedia). Opens with al_necrozma_done (batch 12: Ultra
# Necrozma beaten; main 12-01) - Tapu Village's stairway north. The mountain from Ultra Moon's own zones (alola_import
# PLACES, batch 13): the Crater (zone 207) is the walked map - Necrozma waits there, weakened (the area's boss: catch it,
# Lv. 65), and Colress after - with the rest as its rooms, joined by the file's warps: the base (200: Gladion's battle,
# his team by your starter - Ultra Moon 240 / 415 / 416), the lift up to the Upper Reaches (201: its lower field, and its
# upper one past the caves), cave 206, 204, the Crater, 205 (and the middle field 202 off it), the upper field, the lift up
# to the Peak (203: Kukui at the League's gate, Veteran Aristo after the title, the Pokemon Center 262). Trainers stand as
# people (Ultra Moon's teams). The League (zones 251-256): the main chamber's four pads to the Elite Four - Molayne,
# Olivia, Acerola, Kahili (USUM's: 489 / 153 / 149 / 156) - then the Champion's chamber: Hau's battle for the title
# (494-496 by your starter, Lv. 58-60) -> beat_alola_champion, the Hall of Fame, the festival in Iki Town. (USUM has no
# Champion Kukui battle here: the old menu League's Hala / Kukui is Sun and Moon's.)
NECROZMA_DONE = "al_necrozma_done"
ALOLA_CHAMP = "beat_alola_champion"
_RW13 = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "alola_room_wild.json"), encoding="utf-8"))


def _t13(flag, look, lines, battle, after, cond=()):
    return [{"text": battle["name"], "action": "EVENT", "_look": look, "condition": list(cond) + ["not:" + flag],
             "event": {"lines": lines, "flag": flag, "battle": battle}},
            _say(battle["name"], after, _look=look, condition=list(cond) + [flag])]


def _open_cells(key, rows=None):
    g = GEO[key]["rows"]
    return [(x, y) for y, r in enumerate(g) for x, c in enumerate(r) if c in '."s' and (rows is None or rows[0] <= y <= rows[1])]


def _spread(key, n, rows=None):
    """n open tiles of key's geo spread along it (reading order), for people the file doesn't stand there."""
    cells = sorted(_open_cells(key, rows), key=lambda t: (t[1], t[0]))
    return [cells[int((i + 0.5) * len(cells) / n)] for i in range(n)] if cells else []


def _set_ch(m, x, y, ch, target):
    m["art"][y] = m["art"][y][:x] + ch + m["art"][y][x + 1:]
    m["exits"][ch] = target


# ---- the mountain's rooms
_GLADION_FINAL = {"name": "Pokemon Trainer Gladion", "class": "PKMN_TRAINER", "sprite": "sm_gladion.png",
                  "team": [169, 571, 773, 448], "levels": [53, 53, 55, 53], "is_boss_battle": True,
                  "held": [None, "DARKINIUM_Z", "FIRE_MEMORY", None],
                  "movesets": {"169": ["ACROBATICS", "CROSS-POISON"], "571": ["NIGHT-DAZE", "HYPER-VOICE", "GRASS-KNOT"],
                               "773": ["CRUNCH", "CRUSH-CLAW", "X-SCISSOR", "MULTI-ATTACK"],
                               "448": ["AURA-SPHERE", "METAL-CLAW", "QUICK-ATTACK"]},
                  "rewards": {"balls": 5, "PP_MAX": 1},
                  "dialogue": {"player_won": ["Gladion: ...You're strong. Lillie's looking after our mother. She asked me to "
                                              "give you this. Go - win it all."]}}
_LK_ROOMS = {
    "base": _room("LANAKILA_BASE", {}, None),
    "reaches": _room("LANAKILA_REACHES", {}, None, {301: "r205", 302: "cave206", 303: "cave206"}),
    "cave206": _room("LANAKILA_CAVE_206", {}, None, {301: "reaches", 302: "r204", 303: "reaches"}),
    "r204": _room("LANAKILA_ICY_RIGHT", {}, 207, {301: "cave206"}),
    "r205": _room("LANAKILA_ICY_LEFT", {}, 207, {301: "reaches", 302: "middle"}),
    "middle": _room("LANAKILA_MIDDLE", {}, None, {301: "r205"}),
    "peak": _room("LANAKILA_PEAK", {}, None, {302: "center"}),
    "center": _room("LANAKILA_CENTER", _center_people("LANAKILA_CENTER"), None, {301: "peak"}),
}
for _rk, _gk, _title in (("base", "LANAKILA_BASE", "Mount Lanakila Base"), ("reaches", "LANAKILA_REACHES", "Upper Reaches"),
                         ("cave206", "LANAKILA_CAVE_206", "Icy Cave"), ("r204", "LANAKILA_ICY_RIGHT", "Icy Cave"),
                         ("r205", "LANAKILA_ICY_LEFT", "Icy Cave"), ("middle", "LANAKILA_MIDDLE", "Upper Reaches"),
                         ("peak", "LANAKILA_PEAK", "Mount Lanakila Peak"), ("center", "LANAKILA_CENTER", "Pokemon Center")):
    _LK_ROOMS[_rk]["title"] = _title
    _LK_ROOMS[_rk]["parts"] = True   # (the Upper Reaches' lower and upper fields: each from its own side)
    if _gk in _RW13:
        _LK_ROOMS[_rk]["wild_tables"] = _RW13[_gk]   # (each part's own field set: alola_wild.py ROOMS)
# the base: Tapu Village down the steps; the lift up (to the Upper Reaches' lower field) once Gladion's battle is done
_b = _LK_ROOMS["base"]
_bd = GEO["LANAKILA_BASE"]["doors"][0]
_set_ch(_b, _bd["x"], _bd["y"], "e", "TAPU_VILLAGE")
_blx, _bly = _open_near("LANAKILA_BASE", 19, 13)
_set_ch(_b, _blx, _bly, "k", "ROOM:reaches")
_bar(_b, [(_blx, _bly)], ["al_lanakila_gladion"], ["(Gladion is waiting by the lift.)"])
_add_person(_b, *_open_near("LANAKILA_BASE", 20, 19), _t13(
    "al_lanakila_gladion", _GLADION,
    ["Gladion: ...You saved Lillie, and our mother. I owe you. All I've got is a battle - full power, Z-Ring and all."],
    dict(_GLADION_FINAL, team_choice={"722": [169, 571, 773, 448], "725": [169, 571, 773, 448], "728": [169, 571, 773, 448]}),
    "Gladion: The League's at the top. Don't lose."))
# the Upper Reaches: the lift back down (the lower field's foot) and up to the Peak (the upper field's top)
_r = _LK_ROOMS["reaches"]
_lo = max((t for t in _open_cells("LANAKILA_REACHES") if t[0] < 40), key=lambda t: (t[1], -abs(t[0] - 25)))
_set_ch(_r, _lo[0], _lo[1], "k", "ROOM:base")
_hi = min((t for t in _open_cells("LANAKILA_REACHES") if t[0] > 60), key=lambda t: (t[1], abs(t[0] - 74)))
_set_ch(_r, _hi[0], _hi[1], "j", "ROOM:peak")
# the Peak: the lift down; the League's gate north (the file's seam warp 301)
_p = _LK_ROOMS["peak"]
_pl = max((t for t in _open_cells("LANAKILA_PEAK") if t[0] > 30), key=lambda t: (t[1], t[0]))
_set_ch(_p, _pl[0], _pl[1], "j", "ROOM:reaches")
_pg = next(d for d in GEO["LANAKILA_PEAK"]["doors"] if d["id"] == 301)
_set_ch(_p, _pg["x"], _pg["y"], "f", "ALOLA_POKEMON_LEAGUE")
_add_person(_p, *_open_near("LANAKILA_PEAK", 8, 21), [
    _say("Professor Kukui", "Kukui: Woo! You made it, cousin! This is the Pokemon League I built - Alola's very first. "
         "The Elite Four are waiting, in whatever order you like. Give it everything!", _look=_KUKUI,
         condition=["not:" + ALOLA_CHAMP]),
    _say("Professor Kukui", "Kukui: Our first Champion! The whole of Alola's going to want a shot at you now.", _look=_KUKUI,
         condition=[ALOLA_CHAMP])])
_add_person(_p, *_open_near("LANAKILA_PEAK", 13, 24), _t13(
    "al_aristo", "sheet:kx_veteran_m.png", ["Aristo: So, the new Champion. My weather team has waited for a worthy Trainer."],
    {"name": "Veteran Aristo", "class": "VETERAN", "sprite": "sm_veteran_gen7.png", "team": [703, 324, 279, 2007, 526],
     "levels": [65, 65, 65, 65, 65], "held": ["LIGHT_CLAY", "HEAT_ROCK", "DAMP_ROCK", "ICY_ROCK", "SMOOTH_ROCK"],
     "movesets": {"703": ["STEALTH-ROCK", "LIGHT-SCREEN", "REFLECT"], "324": ["FIRE-BLAST", "SOLAR-BEAM"],
                  "279": ["HYDRO-PUMP", "HURRICANE"], "2007": ["BLIZZARD", "DAZZLING-GLEAM"], "526": ["STONE-EDGE", "EARTHQUAKE"]},
     "rewards": {"balls": 5, "LIFE_ORB": 1}, "dialogue": {"player_won": ["Aristo: Splendid. Take this Life Orb, Champion."]}},
    "Aristo: Whatever the weather, you came through.", cond=[ALOLA_CHAMP]))
# the trainers, as people (USUM part 27; Ultra Moon's teams) - each room's open floor, spread along it
_LK_TRAINERS = {
    "reaches": [("Hiker Anuhea", "HIKER", "sm_hiker_gen7.png", "sheet:kx_hiker.png", [526], [51], {})],
    "cave206": [("Ace Trainer Seth", "ACE_TRAINER", "sm_acetrainer_gen7.png", "sheet:kx_rising_star_m.png", [123, 687], [51, 52], {}),
                ("Ace Trainer Kailee", "ACE_TRAINER", "sm_acetrainerf_gen7.png", "sheet:kx_rising_star_f.png", [756, 36], [51, 52], {}),
                ("Veteran Alonsa", "VETERAN", "sm_veteran_gen7.png", "sheet:kx_veteran_m.png", [108, 706], [52, 52],
                 {"108": ["POWER-WHIP", "ROLLOUT", "CHIP-AWAY"], "706": ["AQUA-TAIL", "POWER-WHIP", "OUTRAGE"]}),
                ("Worker Ovid", "WORKER", "b2_worker.png", "sheet:kx_worker_1.png", [369], [50], {})],
    "r204": [("Black Belt Allon", "BLACK_BELT", "sm_blackbelt_gen7.png", "sheet:kx_blackbelt.png", [619, 68], [51, 51], {}),
             ("Black Belt Eimar", "BLACK_BELT", "sm_blackbelt_gen7.png", "sheet:kx_blackbelt.png", [760], [51], {}),
             ("Black Belt Craig", "BLACK_BELT", "sm_blackbelt_gen7.png", "sheet:kx_blackbelt.png", [740], [51], {}),
             ("Black Belt Jason", "BLACK_BELT", "sm_blackbelt_gen7.png", "sheet:kx_blackbelt.png", [701, 675], [51, 51], {})],
    "r205": [("Backpacker Peren", "BACKPACKER", "sm_backpackerf.png", "sheet:kx_backpacker.png", [587], [51], {}),
             ("Veteran Ella", "VETERAN", "sm_veteran_gen7.png", "sheet:kx_veteran_m.png", [668, 344, 350], [53, 53, 53],
              {"668": ["HYPER-VOICE", "FLAMETHROWER"], "344": ["EXTRASENSORY", "EARTH-POWER"], "350": ["HYDRO-PUMP", "BLIZZARD"]}),
             ("Collector Minty", "COLLECTOR", "sm_collector_gen7.png", "sheet:kx_pokefan_m.png", [671], [51], {}),
             ("Ace Trainer Jada", "ACE_TRAINER", "sm_acetrainerf_gen7.png", "sheet:kx_rising_star_f.png", [584, 429], [52, 53], {}),
             ("Veteran Breon", "VETERAN", "sm_veteran_gen7.png", "sheet:kx_veteran_m.png", [362, 625, 248], [53, 53, 53],
              {"362": ["BLIZZARD", "FREEZE-DRY", "ICE-SHARD", "DARK-PULSE"], "625": ["IRON-HEAD", "NIGHT-SLASH", "X-SCISSOR", "AERIAL-ACE"],
               "248": ["EARTHQUAKE", "CRUNCH", "STONE-EDGE"]}),
             ("Ace Trainer Kaimana", "ACE_TRAINER", "sm_acetrainer_gen7.png", "sheet:kx_rising_star_m.png", [738, 205], [52, 53], {})],
}
for _rk, _list in _LK_TRAINERS.items():
    _gk = {"reaches": "LANAKILA_REACHES", "cave206": "LANAKILA_CAVE_206", "r204": "LANAKILA_ICY_RIGHT", "r205": "LANAKILA_ICY_LEFT"}[_rk]
    for (_x, _y), (_nm, _cls, _spr, _look, _team, _lv, _mv) in zip(_spread(_gk, len(_list)), _list):
        _b13 = {"name": _nm, "class": _cls, "sprite": _spr, "team": _team, "levels": _lv, "rewards": {"balls": 2}}
        if _mv:
            _b13["movesets"] = _mv
        _add_person(_LK_ROOMS[_rk], _x, _y, _t13("al_lk_" + _nm.split()[-1].lower(), _look,
                                                 ["%s: The League's at the top - you'll have to get past me first!" % _nm.split()[-1]],
                                                 _b13, "%s: Go on. The peak's not far now." % _nm.split()[-1]))
# the Crater: the walked map; Necrozma (the area's boss) and Colress
MOUNT_LANAKILA = route("LANAKILA_CRATER", {}, doors={301: ("house", "r204"), 302: ("house", "r205")}, rooms=_LK_ROOMS, style="snow")
_rooms_out(MOUNT_LANAKILA, {r: tuple(int(v) for v in xy.split(",")) for xy, r in MOUNT_LANAKILA["inside"].items()})
_nz = next(p for p in GEO["LANAKILA_CRATER"]["people"] if p["n"] == 1)
MOUNT_LANAKILA["boss_spot"] = list(_open_near("LANAKILA_CRATER", _nz["x"], _nz["y"]))
_add_person(MOUNT_LANAKILA, *_open_near("LANAKILA_CRATER", 31, 29), [
    {"text": "Colress", "action": "EVENT", "condition": ["MOUNT_LANAKILA_boss_defeated", "not:al_colress_crater"],
     "event": {"lines": ["Colress: Remarkable! You reached out to Necrozma - and it answered.",
                         "Colress: Take these. The Ultranecrozium Z, and my own devices: with them, Necrozma can merge with the "
                         "legendary Pokemon of the sun or the moon.",
                         "{player_name} received the Ultranecrozium Z!"],
               "gift_item": {"ULTRANECROZIUM_Z": 1}, "flag": "al_colress_crater"}},
    _say("Colress", "Colress: Necrozma, weakened... It lost its light. Perhaps a Trainer can give some back.",
         condition=["beat_alola_champion", "not:MOUNT_LANAKILA_boss_defeated"]),   # (Necrozma comes after the title)
    _say("Colress", "Colress: The bond between people and Pokemon... a fascinating force.", condition=["al_colress_crater"])])
_items(MOUNT_LANAKILA, "LANAKILA_CRATER", "lanakila_crater")
for _rk, _gk in (("base", "LANAKILA_BASE"), ("reaches", "LANAKILA_REACHES"), ("cave206", "LANAKILA_CAVE_206"),
                 ("r204", "LANAKILA_ICY_RIGHT"), ("r205", "LANAKILA_ICY_LEFT"), ("middle", "LANAKILA_MIDDLE"),
                 ("peak", "LANAKILA_PEAK")):
    _items(MOUNT_LANAKILA["rooms"][_rk], _gk, _gk.lower())
MOUNT_LANAKILA["landings"] = [[int(v) for v in xy.split(",")] for xy in sorted(MOUNT_LANAKILA["inside"])]   # (the reach
#  check's start: the Crater is walked into from its caves - no way out of its own)
_shut(MOUNT_LANAKILA["rooms"]["r205"], [(8, 0)])   # (a tile over the scene's gap at the crop's edge)
MOUNT_LANAKILA["split"] = True   # (the Crater's two caves, each reached from its own side of the mountain)
MAPS["MOUNT_LANAKILA"] = MOUNT_LANAKILA
for _bb in TAPU_VILLAGE.get("barred", []):   # (Tapu Village's stairway: open once Ultra Necrozma is beaten - batch 12's flag)
    if (_bb.get("until") or {}).get("condition") == ["al_lanakila_open"]:
        _bb["until"]["condition"] = [NECROZMA_DONE]

# ---- the League: the main chamber, the Elite Four's chambers, the Champion's
_E4_13 = [
    ("Molayne", "ALOLA_LEAGUE_E4_1", "sm_molayne.png", [707, 625, 462, 376, 2009], [56, 56, 56, 56, 57],
     {"707": ["SPIKES", "THUNDER-WAVE", "FLASH-CANNON", "REFLECT"], "625": ["NIGHT-SLASH", "IRON-HEAD", "X-SCISSOR", "METAL-SOUND"],
      "462": ["FLASH-CANNON", "THUNDERBOLT", "TRI-ATTACK", "SCREECH"], "376": ["HAMMER-ARM", "METEOR-MASH", "BULLET-PUNCH", "ZEN-HEADBUTT"],
      "2009": ["EARTHQUAKE", "IRON-HEAD", "SUCKER-PUNCH", "FISSURE"]}, "STEELIUM_Z",
     "Molayne: I'm Molayne of the Elite Four. My Steel-types and I will test you properly!"),
    ("Olivia", "ALOLA_LEAGUE_E4_2", "sm_olivia.png", [348, 346, 526, 476, 745], [56, 56, 56, 56, 57],
     {"348": ["CRUSH-CLAW", "X-SCISSOR", "ROCK-BLAST"], "346": ["ROCK-TOMB", "ENERGY-BALL", "STEALTH-ROCK"],
      "526": ["STONE-EDGE", "BULLDOZE", "IRON-HEAD"], "476": ["EARTH-POWER", "POWER-GEM", "THUNDER-WAVE", "SANDSTORM"],
      "745": ["CRUNCH", "STONE-EDGE", "COUNTER", "ROCK-CLIMB"]}, "ROCKIUM_Z",
     "Olivia: No small talk. You came to battle - so battle!"),
    ("Acerola", "ALOLA_LEAGUE_E4_3", "sm_acerola.png", [354, 426, 781, 478, 770], [56, 56, 56, 56, 57],
     {"354": ["SHADOW-CLAW", "FEINT-ATTACK", "INFESTATION", "SCREECH"], "426": ["OMINOUS-WIND", "FOCUS-ENERGY", "AMNESIA", "BATON-PASS"],
      "781": ["SLAM", "SHADOW-BALL", "ENERGY-BALL", "WHIRLPOOL"], "478": ["BLIZZARD", "SHADOW-BALL", "CONFUSE-RAY", "ICE-SHARD"],
      "770": ["SHADOW-BALL", "EARTH-POWER", "GIGA-DRAIN", "IRON-DEFENSE"]}, "GHOSTIUM_Z",
     "Acerola: Ehehe! Uncle Nanu turned down the seat, so here I am. Let's battle!"),
    ("Kahili", "ALOLA_LEAGUE_E4_4", "sm_kahili.png", [628, 701, 741, 630, 733], [56, 56, 56, 56, 57],
     {"628": ["CRUSH-CLAW", "BRAVE-BIRD", "AIR-SLASH", "SCARY-FACE"], "701": ["FLYING-PRESS", "THROAT-CHOP", "DUAL-CHOP", "POISON-JAB"],
      "741": ["REVELATION-DANCE", "TEETER-DANCE", "AIR-SLASH", "FEATHER-DANCE"], "630": ["BONE-RUSH", "BRAVE-BIRD", "PUNISHMENT", "FLATTER"],
      "733": ["BULLET-SEED", "ROCK-BLAST", "BEAK-BLAST", "SCREECH"]}, "FLYINIUM_Z",
     "Kahili: Oh, a challenger. I'm Kahili of the Elite Four. Shall we tee off?")]
E4_FLAGS_13 = ["al_e4_" + e[0].lower() for e in _E4_13]
_HAU_FINAL = {"name": "Pokemon Trainer Hau", "class": "PKMN_TRAINER", "sprite": "sm_hau.png",
              "team": [2003, 136, 128, 715, 740, 730], "levels": [59, 58, 58, 58, 59, 60], "is_boss_battle": True,
              "team_choice": {"722": [2003, 136, 128, 715, 740, 730], "725": [2003, 134, 128, 715, 740, 724],
                              "728": [2003, 470, 128, 715, 740, 727]},
              "movesets": {"2003": ["THUNDERBOLT", "QUICK-ATTACK", "PSYCHIC", "FOCUS-BLAST"],
                           "136": ["FLARE-BLITZ", "QUICK-ATTACK", "CHARM", "BABY-DOLL-EYES"],
                           "134": ["HYDRO-PUMP", "QUICK-ATTACK", "CHARM", "BABY-DOLL-EYES"],
                           "470": ["LEAF-BLADE", "QUICK-ATTACK", "CHARM", "BABY-DOLL-EYES"],
                           "128": ["ZEN-HEADBUTT", "IRON-HEAD", "EARTHQUAKE", "DOUBLE-EDGE"],
                           "715": ["DRAGON-PULSE", "AIR-SLASH", "DARK-PULSE", "SUPER-FANG"],
                           "740": ["POWER-UP-PUNCH", "ICE-HAMMER", "STONE-EDGE", "DIZZY-PUNCH"],
                           "730": ["SPARKLING-ARIA", "MOONBLAST", "HYPER-VOICE"], "724": ["SPIRIT-SHACKLE", "LEAF-BLADE", "SMACK-DOWN"],
                           "727": ["DARKEST-LARIAT", "FLARE-BLITZ", "EARTHQUAKE"]},
              "rewards": {"balls": 10},
              "dialogue": {"player_won": ["Hau: ...Ha. Hahaha! You're the Champion! The very first in Alola - and it's you!",
                                          "Hau: I'm not done, though. I'll keep getting stronger. Count on it!"]}}


def _pad(m, x, y, room):
    """A platform in the main chamber (a door with no building): onto room."""
    L = next(c for c in LETTERS if c not in m["buildings"])
    m["art"][y] = m["art"][y][:x] + "D" + m["art"][y][x + 1:]
    m["buildings"][L] = "house"
    m["inside"]["%d,%d" % (x, y)] = room


def _back_pad(r, key, to):
    """The room's own platform back: its lowest open tile, middle of the row."""
    cells = _open_cells(key)
    by = max(t[1] for t in cells)
    row = sorted(x for x, y in cells if y == by)
    x = row[len(row) // 2]
    _set_ch(r, x, by, "v", "OUT:%d,%d" % to)


_LG_ROOMS = {}
_E4_LOOK = {"molayne": "sheet:al_molayne.png", "olivia": "sheet:al_olivia.png", "acerola": "sheet:al_acerola.png",
            "kahili": "sheet:al_kahili.png"}   # (Molayne / Kahili: ShiningStar5022's sheets, alola_fan_sheets.py)
for _nm, _gk, _spr, _team, _lv, _mv, _z, _intro in _E4_13:
    _flag = "al_e4_" + _nm.lower()
    _held = [None] * (len(_team) - 1) + [_z]
    _LG_ROOMS[_nm.lower()] = _room(_gk, {}, None)
    _LG_ROOMS[_nm.lower()]["title"] = "%s's Chamber" % _nm
    _add_person(_LG_ROOMS[_nm.lower()], *_open_near(_gk, 10, 4), [
        {"text": "Elite Four " + _nm, "action": "EVENT", "_look": _E4_LOOK[_nm.lower()], "condition": ["not:" + _flag],
         "event": {"lines": [_intro], "flag": _flag,
                   "battle": {"name": "Elite Four " + _nm, "class": "ELITE_FOUR", "sprite": _spr, "team": _team, "levels": _lv,
                              "movesets": _mv, "held": _held, "is_boss_battle": True, "rewards": {"balls": 6},
                              "dialogue": {"player_won": ["%s: Well done. The platform behind you will take you back." % _nm]}}}},
        _say("Elite Four " + _nm, "%s: The others - and the Champion's throne - are waiting." % _nm,
             _look=_E4_LOOK[_nm.lower()], condition=[_flag])])
_LG_ROOMS["champion"] = _room("ALOLA_LEAGUE_CHAMPION", {}, None)
_LG_ROOMS["champion"]["title"] = "Champion's Chamber"
_cr = _LG_ROOMS["champion"]
_add_person(_cr, *_open_near("ALOLA_LEAGUE_CHAMPION", 10, 8), [
    {"text": "Hau", "action": "EVENT", "_look": _HAU, "condition": ["not:" + ALOLA_CHAMP],
     "event": {"lines": ["Kukui: There's one more battle before the title's yours, cousin...",
                         "Hau: Wait up! I trained with Tutu every day since Aether Paradise. One real battle - give it everything you've got!"],
               "flag": ALOLA_CHAMP, "battle": _HAU_FINAL}},
    _say("Hau", "Hau: The first Champion of Alola... and it's my best friend!", _look=_HAU, condition=[ALOLA_CHAMP])])
HOF_DUE_13 = "hall_of_fame_due_ALOLA_POKEMON_LEAGUE"
_cr["scenes"] = [
    {"trigger": "enter", "condition": ["not:" + ALOLA_CHAMP, "not:" + HOF_DUE_13], "flag": HOF_DUE_13, "cast": [],
     "call": ["(Stairs climb to an empty throne at the top of the chamber.)"]},
    {"trigger": "enter", "condition": [ALOLA_CHAMP, "not:al_hall_of_fame"], "flag": "al_hall_of_fame", "cast": [],
     "call": ["Kukui: Woo! Alola's very first Champion! Every Pokemon on your team gets the Alola Champion Ribbon!",
              "Molayne: Congratulations, Champion. Everyone in Alola will be aiming for your title now."],
     "event": {"scene": "hall_of_fame", "travel": "IKI_TOWN",
               "lines": ["Back in Iki Town, a festival is held in your honour.",
                         "(Team Skull disbands. Gladion sets out to train abroad - and his mother is there at the marina to see him off.)"]}}]
ALOLA_POKEMON_LEAGUE = town("ALOLA_LEAGUE_HALL", {}, {}, _LG_ROOMS, exits={301: ("v", "MOUNT_LANAKILA")})
ALOLA_POKEMON_LEAGUE.setdefault("inside", {})
for (_px, _py), _rk in zip([(13, 19), (18, 12), (26, 13), (31, 19)], ["molayne", "olivia", "acerola", "kahili"]):
    _x, _y = _open_near("ALOLA_LEAGUE_HALL", _px, _py)
    _pad(ALOLA_POKEMON_LEAGUE, _x, _y, _rk)
    _back_pad(_LG_ROOMS[_rk], "ALOLA_LEAGUE_E4_%d" % (["molayne", "olivia", "acerola", "kahili"].index(_rk) + 1), (_x, _y))
_cx, _cy = _open_near("ALOLA_LEAGUE_HALL", 22, 16)
_pad(ALOLA_POKEMON_LEAGUE, _cx, _cy, "champion")
_back_pad(_cr, "ALOLA_LEAGUE_CHAMPION", (_cx, _cy))
_bar(ALOLA_POKEMON_LEAGUE, [(_cx, _cy)], E4_FLAGS_13,
     ["(The platform to the Champion's chamber is dark. Beat all four of the Elite Four first.)"])
_people(ALOLA_POKEMON_LEAGUE, "ALOLA_LEAGUE_HALL", {1: [
    _say("Professor Kukui", "Kukui: Four doors, four Elite Four - take them in any order. The middle platform lights up once "
         "they've all fallen.", _look=_KUKUI, condition=["not:" + ALOLA_CHAMP]),
    _say("Professor Kukui", "Kukui: Champion! Woo!", _look=_KUKUI, condition=[ALOLA_CHAMP])]})
MAPS["ALOLA_POKEMON_LEAGUE"] = ALOLA_POKEMON_LEAGUE

# ================================================================================ batch 14a (alola-ahead, 12-01)
# Post-game 1, part a (USUM part 29, part 32's lakes): the four guardians at their ruins once you're Champion - each
# ruin from Ultra Moon's own zones: the front, the hall (Life's and Abundance's blocks, Machamp Shove in the game, stand
# aside here), the shrine with its altar; the Tapu waits on the altar's step (the area's boss, Lv. 60, to catch), and the
# first one fought leaves the Tapunium Z on its altar. The Ruins of Conflict past Mahalo Trail's Plank Bridge (fixed for
# the post-game), Life's hall + shrine behind batch 4's front, Abundance across Haina Desert - the sandstorm maze of eight
# rooms (zones 177-184, two field sets) joined by the file's own warps, landing where the game lands you (the wrong ways
# loop you back, as in the game). The Ruins of Hope's Tapu Fini goes with main's batch 11 (its maps). The Lakes off Ula'ula
# Meadow's east path: Ultra Sun's Lake of the Sunne for the Sun side, Ultra Moon's Lake of the Moone for the Moon side
# (two places, one layout); at the far end Solgaleo and Lunala meet - a Cosmog and the other side's Z-Crystal.
_TAPUNIUM = "al_tapunium"


def _ruin(front_key, hall_key, shrine_key, front_zone, exits, tapu, boss_flag, front_people=None):
    """A ruin: the front (walked), its hall and shrine as rooms; the hall's way on to the shrine opens for the Champion;
    the Tapu on the altar's step (boss_spot), the altar itself an "N" (the Tapunium Z the first time)."""
    hall = _room(hall_key, {}, front_zone, {302: "shrine"}, title="Ruins Hall")
    shrine = _room(shrine_key, {}, None, {301: "hall"}, title="Shrine", parts=True)
    _hl = next(d for d in GEO[hall_key]["doors"] if d["id"] == 302)
    _bar(hall, [(_hl["x"], _hl["y"])], [ALOLA_CHAMP], ["(A presence beyond the doorway holds you back. %s only receives "
                                                         "the Champion of Alola.)" % tapu])
    _al = next((p for p in GEO[shrine_key]["people"] if p["n"] == 1), None)
    ax, ay = (_al["x"], _al["y"]) if _al else (11, 19)
    shrine["boss_spot"] = list(_open_near(shrine_key, ax, ay + 1))
    _add_person(shrine, ax, ay, [
        _say("Altar", "(An old stone altar. The air around it hums.)", _look="unseen",
             condition=["not:" + boss_flag]),
        {"text": "Altar", "action": "EVENT", "_look": "unseen", "condition": [boss_flag, "not:" + _TAPUNIUM],
         "event": {"lines": ["Something glints on the altar where %s stood..." % tapu, "{player_name} found the Tapunium Z!"],
                   "gift_item": {"TAPUNIUM_Z": 1}, "flag": _TAPUNIUM}},
        _say("Altar", "(The altar is quiet. %s has returned to the skies.)" % tapu, _look="unseen",
             condition=[boss_flag, _TAPUNIUM])])
    m = route(front_key, front_people or {}, exits=exits, rooms={"hall": hall, "shrine": shrine})
    _dx, _dy = _route_door(m, front_key, 302, "hall")
    _rooms_out(m, {"hall": (_dx, _dy)})
    return m


RUINS_OF_CONFLICT = _ruin("CONFLICT_FRONT", "CONFLICT_HALL", "CONFLICT_SHRINE", 22, {301: ("e", "MAHALO_BRIDGE")},
                          "Tapu Koko", "RUINS_OF_CONFLICT_boss_defeated")
RUINS_OF_ABUNDANCE = _ruin("ABUNDANCE_FRONT", "ABUNDANCE_HALL", "ABUNDANCE_SHRINE", 189, {301: ("e", "HAINA_DESERT")},
                           "Tapu Bulu", "RUINS_OF_ABUNDANCE_boss_defeated")
for _rm in (RUINS_OF_CONFLICT, RUINS_OF_ABUNDANCE):
    _items(_rm, "CONFLICT_FRONT" if _rm is RUINS_OF_CONFLICT else "ABUNDANCE_FRONT",
           "conflict" if _rm is RUINS_OF_CONFLICT else "abundance")
# the Ruins of Life (batch 4's front): its hall and shrine behind the front's north door
_lf = _ruin("RUINS_OF_LIFE", "RUINS_OF_LIFE_95", "RUINS_OF_LIFE_96", 94, {}, "Tapu Lele", "RUINS_OF_LIFE_boss_defeated")
RUINS_OF_LIFE.setdefault("rooms", {}).update(_lf["rooms"])
_lx, _ly = _route_door(RUINS_OF_LIFE, "RUINS_OF_LIFE", 302, "hall")
_rooms_out(RUINS_OF_LIFE, {"hall": (_lx, _ly)})
# Mahalo Trail's Plank Bridge: north to the Ruins of Conflict (the bridge mended once you're Champion)
_mb = next(d for d in GEO["MAHALO_BRIDGE"]["doors"] if d["id"] == 302)
_set_ch(MAHALO_BRIDGE, _mb["x"], _mb["y"], "^", "RUINS_OF_CONFLICT")
_bar(MAHALO_BRIDGE, [(_mb["x"], _mb["y"])], [ALOLA_CHAMP],
     ["(The trail on to the Ruins of Conflict is still being mended after the Plank Bridge broke.)"])

# ---- Haina Desert: the maze (Ultra Moon's warps: (zone, id) -> (zone, id); you land at the far warp's "arrive" point)
_HZ = {z: "HAINA_%d" % z for z in range(177, 185)}
_HW = {(177, 302): (177, 304), (177, 303): (178, 305), (177, 304): (177, 302),
       (178, 305): (177, 303), (178, 306): (180, 311), (178, 307): (179, 309), (178, 308): (178, 306),
       (179, 309): (178, 307), (179, 310): (182, 305),
       (180, 311): (178, 306), (180, 312): (181, 301),
       (181, 301): (180, 312), (181, 302): (184, 310), (181, 303): (179, 309), (181, 304): (181, 302),
       (182, 305): (179, 310), (182, 306): (184, 310), (182, 308): (183, 309),
       (183, 309): (181, 304), (184, 310): (182, 306)}
_HARRIVE = {(177, 302): (33.8, 17.9), (177, 303): (19.6, 6.2), (177, 304): (6.1, 21.4),
            (178, 305): (100.3, 33.7), (178, 306): (113.8, 17.2), (178, 307): (99.9, 6.3), (178, 308): (86.2, 23.3),
            (179, 309): (180.7, 30.0), (179, 310): (180.7, 10.0), (180, 311): (250.0, 21.5), (180, 312): (261.3, 10.0),
            (181, 301): (20.2, 34.1), (181, 302): (33.8, 19.0), (181, 303): (19.9, 6.3), (181, 304): (6.2, 21.0),
            (182, 305): (100.2, 33.8), (182, 306): (113.8, 19.0), (182, 307): (99.9, 6.2), (182, 308): (86.2, 21.0),
            (183, 309): (190.9, 20.8), (184, 310): (249.1, 19.3)}


def _haina_land(zone, wid):
    g = GEO[_HZ[zone]]
    ax, az = _HARRIVE[(zone, wid)]
    return _open_near(_HZ[zone], int(ax) - g["origin"][0], int(az) - g["origin"][1])


_HAINA_ROOMS = {}
for _z in range(178, 185):
    _HAINA_ROOMS[str(_z)] = _room(_HZ[_z], {}, None, title="Haina Desert", parts=True)
    if _HZ[_z] in _RW13:
        _HAINA_ROOMS[str(_z)]["wild_tables"] = _RW13[_HZ[_z]]
HAINA_DESERT = route("HAINA_177", {}, exits={301: ("e", "ALOLA_ROUTE_13")}, rooms=_HAINA_ROOMS, parts=True, style="desert")
for (_z, _wid), (_tz, _twid) in _HW.items():
    _m = HAINA_DESERT if _z == 177 else _HAINA_ROOMS[str(_z)]
    _d = next(d for d in GEO[_HZ[_z]]["doors"] if d["id"] == _wid)
    _tx, _ty = _haina_land(_tz, _twid)
    _m["art"][_d["y"]] = _m["art"][_d["y"]][:_d["x"]] + "1" + _m["art"][_d["y"]][_d["x"] + 1:]
    _m.setdefault("links", {})["%d,%d" % (_d["x"], _d["y"])] = [0 if _tz == 177 else str(_tz), _tx, _ty]
_d = next(d for d in GEO["HAINA_182"]["doors"] if d["id"] == 307)   # (the maze's end: north to the Ruins of Abundance)
_set_ch(_HAINA_ROOMS["182"], _d["x"], _d["y"], "f", "RUINS_OF_ABUNDANCE")
for _z in range(177, 185):
    _items(HAINA_DESERT if _z == 177 else _HAINA_ROOMS[str(_z)], _HZ[_z], "haina%d" % _z)

# ---- the Lakes of the Sunne / Moone: Ula'ula Meadow's east path (its warps 303-306, one tile; two tiles here, one a side)
def _lake(prefix, z1, mine, theirs, z_item):
    rooms = {"lake2": _room(prefix + "_2", {}, z1, {302: "lake3"}, title="Tunnel"),
             "lake3": _room(prefix + "_3", {}, None, {301: "lake2", 302: "lake4"}, title="Lakeside"),
             "lake4": _room(prefix + "_4", {}, None, {301: "lake3"}, title="The Lake's Altar", parts=True)}
    m = route(prefix + "_1", {}, exits={301: ("e", "ULAULA_MEADOW")}, rooms=rooms)
    _dx, _dy = _route_door(m, prefix + "_1", 302, "lake2")
    _rooms_out(m, {"lake2": (_dx, _dy)})
    _sh = next(p for p in GEO[prefix + "_4"]["people"] if p["n"] == 1)
    _add_person(rooms["lake4"], *_open_near(prefix + "_4", _sh["x"], _sh["y"] + 2), [
        _say("The lake", "(Still water, and an altar beyond it. Nothing stirs - not yet.)", _look="unseen",
             condition=["not:" + ALOLA_CHAMP]),
        {"text": "The lake", "action": "EVENT", "_look": "unseen", "condition": [ALOLA_CHAMP, "not:got_lake_cosmog"],
         "event": {"lines": ["Your %s's cry echoes over the lake - and from the far shore, %s answers!" % (mine, theirs),
                             "Solgaleo and Lunala meet above the altar. Light gathers between them...",
                             "A tiny Pokemon floats down, like a wisp of cloud. Cosmog joined you!",
                             "Something else shines on the altar. {player_name} found the %s!" % z_item.replace("_", " ").title()],
                   "gift_pokemon": 789, "gift_item": {z_item: 1}, "flag": "got_lake_cosmog"}},
        _say("The lake", "(The lake is still. The altar's light has faded.)", _look="unseen",
             condition=["got_lake_cosmog"])])
    return m


LAKE_OF_THE_SUNNE_MOONE = _lake("LAKE_SUNNE", 192, "Solgaleo", "Lunala", "LUNALIUM_Z")
LAKE_OF_THE_MOONE = _lake("LAKE_MOONE", 196, "Lunala", "Solgaleo", "SOLGANIUM_Z")
_SUN = "world:alola_story:version_sun"
_mw = [t for t in _open_cells("ULAULA_MEADOW") if t[1] == 10 and 70 <= t[0] <= 76]
_set_ch(ULAULA_MEADOW, _mw[0][0], _mw[0][1], "g", "LAKE_OF_THE_SUNNE_MOONE")
_set_ch(ULAULA_MEADOW, _mw[-1][0], _mw[-1][1], "h", "LAKE_OF_THE_MOONE")
_bar(ULAULA_MEADOW, [_mw[0]], [ALOLA_CHAMP, _SUN], ["(A tunnel leads east. Something tells you to come back once you're Champion.)"])
_bar(ULAULA_MEADOW, [_mw[-1]], [ALOLA_CHAMP, "not:" + _SUN],
     ["(A tunnel leads east. Something tells you to come back once you're Champion.)"])

MAPS.update({"RUINS_OF_CONFLICT": RUINS_OF_CONFLICT, "RUINS_OF_ABUNDANCE": RUINS_OF_ABUNDANCE, "HAINA_DESERT": HAINA_DESERT,
             "LAKE_OF_THE_SUNNE_MOONE": LAKE_OF_THE_SUNNE_MOONE, "LAKE_OF_THE_MOONE": LAKE_OF_THE_MOONE})

# ==================================================================================================== batch 11a (main)
# Poni's west, USUM parts 22-24 (Bulbapedia, in our words): Gladion's ship from Aether's docks lands you at Seafolk
# Village (a town of ships); Mina on the Wailord ship's roof points you to Hapu's farm; Poni Wilds (its beach is part of
# the map: Poni Beach's own zone lies in the crop) and Ancient Poni Path, where Hapu and Mudsdale ride off and her
# grandmother registers Machamp Shove; Poni Breaker Coast to the Ruins of Hope, where Tapu Fini names Hapu kahuna and she
# tells you of the second flute on Exeggutor Island; the Seafolk chief's boat across, two Pinsir chasing the Exeggutor,
# the flute on its pedestal; back on the path, Team Skull's grunts block the way north until Plumeria calls them off
# (the Poisonium Z). Then Vast Poni Canyon: batch 11b. Left for later: the Ruins of Hope's Machamp Shove block puzzle (the
# hall's way to the shrine is the Champion's, as the other ruins), Mina's houseboat (her trial, batch 12), Poni Grove
# past the coast's gate (post-game), Mantine Surf at Poni Beach, the Seafolk trades and Z-Noodles (side batch 16).
HAPU_MET, HOPE_DONE, PONI_FLUTE, PATH_CLEAR = "al_hapu_met", "al_hope_hapu", "al_poni_flute", "al_path_plumeria"
_HAPU, _MINA = "sheet:al_hapu.png", "sheet:al_mina.png"   # (Hapu: ShiningStar5022's sheet, alola_fan_sheets.py)


def _outs(room, room_key, out_key, chars="vzyt"):
    """Each of a room's ways back outside its own way out: out at the outdoor door it pairs with (the file's warp "to"),
    not all at the first (Hapu's house: three doors onto the farm)."""
    od = {d["id"]: (d["x"], d["y"]) for d in GEO[out_key]["doors"]}
    rows = [list(r) for r in room["art"]]
    ex = {c: t for c, t in room["exits"].items() if not str(t).startswith("OUT:")}
    it = iter(chars)
    for d in GEO[room_key]["doors"]:
        if d.get("to") in od and str(room["exits"].get(rows[d["y"]][d["x"]], "")).startswith("OUT:"):
            ch = next(it)
            rows[d["y"]][d["x"]] = ch
            ex[ch] = "OUT:%d,%d" % od[d["to"]]
    room["exits"], room["art"] = ex, ["".join(r) for r in rows]


# ---------------------------------------------------------------------------------------- the ship from Aether to Poni
_ap = _open_near("AETHER_DOCKS", 44, 54)
_add_person(AETHER_PARADISE, _ap[0], _ap[1], [
    {"text": "Gladion", "action": "EVENT", "_look": _GLADION, "condition": [AETHER2_DONE],
     "event": {"lines": ["Gladion: Lillie's set on going to Poni Island. ...Look after her. The ship's ready - get on."],
               "travel": "SEAFOLK_VILLAGE", "land": [None, 40, 59]}}])

# ------------------------------------------------------------------------------------------------------ Seafolk Village
SEAFOLK_VILLAGE = town("SEAFOLK_VILLAGE", {
    20: [{"text": "Mina", "action": "EVENT", "_look": _MINA, "condition": ["not:al_seafolk_mina"],
          "event": {"lines": ["???: Heeey! Up here! On the roof!", "Mina: I'm Mina, a trial captain. You're looking for Poni's "
                              "kahuna? Hmm... go see Hapu. Her house is up the path past Poni Wilds - the only one still "
                              "standing."], "flag": "al_seafolk_mina"}},
         _say("Mina", "Mina: My trial? Not yet - I'm still painting. Hapu's farm is past the wilds!", _look=_MINA,
              condition=["al_seafolk_mina"])],
    13: _say("Lillie", "Lillie: A village built from ships... Let's find the kahuna. Nebby and I are counting on you!",
             _look=_LILLIE, condition=["not:" + HOPE_DONE]),
    1: [_say("Seafolk Chief", "Chief: Welcome to Seafolk. We live on our boats, same as our ancestors.",
             condition=["not:" + HOPE_DONE]),
        {"text": "Seafolk Chief", "action": "EVENT", "condition": [HOPE_DONE],
         "event": {"lines": ["Chief: Exeggutor Island? The S.S. Magikarp can take you. Hop aboard!"],
                   "travel": "EXEGGUTOR_ISLAND", "land_floor": [0, 21, 72]}}],
}, {302: ("center", "center"), 303: ("house", "restaurant"), 306: ("house", "huntail"), 307: ("house", "steelix")}, {
    "center": _room("SEAFOLK_ROOM_299", _center_people("SEAFOLK_ROOM_299"), 272),
    "restaurant": _room("SEAFOLK_ROOM_293", {}, 272),
    "huntail": _room("SEAFOLK_ROOM_292", {}, 272),
    "steelix": _room("SEAFOLK_ROOM_295", {}, 272),
}, exits={301: ("g", "PONI_WILDS")})
_rooms_out(SEAFOLK_VILLAGE, {r: tuple(int(v) for v in xy.split(",")) for xy, r in SEAFOLK_VILLAGE["inside"].items()})
_items(SEAFOLK_VILLAGE, "SEAFOLK_VILLAGE", "seafolk")

# ------------------------------------------------------------------------------------------------- Poni Wilds (+ beach)
PONI_WILDS = route("PONI_WILDS", {}, exits={301: ("e", "SEAFOLK_VILLAGE")})
_shut(PONI_WILDS, _rect(0, 61, 50, 87))   # (Seafolk Village's north walkways, past the gate: the crop reaches south to the path's seam)
_spots(PONI_WILDS, "PONI_WILDS", [(30, 30, "Ace Trainer Elwood", "d"), (40, 45, "Black Belt Douglas", "l"),
                                  (42, 45, "Dancer Cara", "l"), (55, 40, "Ace Trainer Lindsey", "d"),
                                  (60, 50, "Ace Trainer Kekoa", "l"), (35, 54, "Cook Fil", "u"),
                                  (24, 14, "Dancer Julia", "d")])
_items(PONI_WILDS, "PONI_WILDS", "poni_wilds", water=True)

# ------------------------------------------------------------------------------------- Ancient Poni Path: Hapu's farm
_GRUNT_LINE = [(x, 55) for x in range(28, 41)]
ANCIENT_PONI_PATH = route("ANCIENT_PONI_PATH", {
    2: [{"text": "Hapu", "action": "EVENT", "_look": _HAPU, "condition": ["al_seafolk_mina", "not:" + HAPU_MET],
         "event": {"lines": ["Hapu: Who might you be? ...Poni's kahuna? There isn't one. Not since my grandfather.",
                             "Hapu: Mudsdale and I have somewhere to be. The Ruins of Hope - south, past the Breaker Coast.",
                             "(Hapu and Mudsdale gallop off.)",
                             "Hapu's grandmother: Oh my, guests! Take this along - Machamp will shove any boulder aside for "
                             "you.", "Machamp Shove was registered to the Ride Pager!"],
                   "flag": HAPU_MET, "also_flags": ["al_ride_machamp"]}}],
    14: _say("Grandmother", "Grandmother: The Ruins of Hope are past the Breaker Coast, to the south. Mind the geysers!",
             condition=[HAPU_MET]),
    9: _say("Lillie", "Lillie: Once I've met the kahuna, I'll know how to help Nebby. Let's keep going!", _look=_LILLIE,
            condition=["not:" + PATH_CLEAR]),
    5: [{"text": "Team Skull Grunt", "action": "EVENT", "_look": _SKULL, "condition": [PONI_FLUTE, "not:al_path_grunt1"],
         "event": {"lines": ["Grunts: Where's Big Bro Guzma?! You know somethin', don't ya?"], "flag": "al_path_grunt1",
                   "battle": _fight("Team Skull Grunt", "SKULL", "sm_skullgrunt.png", [23], [45], None,
                                    "Grunt: Ugh! Tell us where the boss is!", balls=2)}}],
    6: [{"text": "Team Skull Grunt", "action": "EVENT", "_look": "sheet:al_skull_f.png",
         "condition": ["al_path_grunt1", "not:al_path_grunt2"],
         "event": {"lines": ["Grunt: My turn! The whole posse's behind me, yo!"], "flag": "al_path_grunt2",
                   "battle": _fight("Team Skull Grunt", "SKULL", "sm_skullgrunt.png", [753, 747, 228, 42, 2002],
                                    [45, 45, 45, 45, 45], None, "Grunt: Five of 'em... and you still won!", balls=3)}}],
    11: [{"text": "Plumeria", "action": "EVENT", "_look": _PLUMERIA, "condition": ["al_path_grunt2", "not:" + PATH_CLEAR],
          "event": {"lines": ["Plumeria: That's enough! Back off, all of you.",
                              "Plumeria: ...Guzma went off with Lusamine, and nobody's seen him since. I'm asking you - save "
                              "him, if you can. You're the one who stood up to all of us.",
                              "Plumeria: Take this. The Poisonium Z. Don't make me regret it.",
                              "{player_name} received the Poisonium Z!",
                              "Lillie: Let me heal your Pokemon... There! Vast Poni Canyon is just ahead.",
                              "(Your Pokemon were fully healed!)"],
                    "gift_item": {"POISONIUM_Z": 1}, "heal": True, "flag": PATH_CLEAR}}],
}, exits={303: ("e", "VAST_PONI_CANYON")}, doors={304: ("house", "hapu"), 305: ("house", "hapu"), 306: ("house", "hapu")},
    rooms={"hapu": _room("HAPU_HOUSE", {
        1: _say("Hapu's grandmother", "Grandmother: Hapu's grandfather was the kahuna, you know. She's carried that alone."),
    }, 265, {304: "hapu_back"}, title="Hapu's House"),
        "hapu_back": _room("HAPU_HOUSE_298", {}, None, {305: "hapu"}, title="Hapu's House")})
_rooms_out(ANCIENT_PONI_PATH, {"hapu": next((d["x"], d["y"]) for d in GEO["ANCIENT_PONI_PATH"]["doors"] if d["id"] == 304)})
_outs(ANCIENT_PONI_PATH["rooms"]["hapu"], "HAPU_HOUSE", "ANCIENT_PONI_PATH")
_bar(ANCIENT_PONI_PATH, [t for t in _GRUNT_LINE if ANCIENT_PONI_PATH["art"][t[1]][t[0]] in '."'], [PATH_CLEAR],
     ["Grunts: Nobody gets past us, yo!"])
_spots(ANCIENT_PONI_PATH, "ANCIENT_PONI_PATH", [(20, 74, "Collector Raymond", "r")])
_items(ANCIENT_PONI_PATH, "ANCIENT_PONI_PATH", "poni_path")

# ----------------------------------------------------------------------------------------------- Poni Breaker Coast
PONI_BREAKER_COAST = route("PONI_BREAKER_COAST", {}, exits={307: ("e", "RUINS_OF_HOPE")})
_shut(PONI_BREAKER_COAST, _rect(0, 0, 25, 8))   # (Poni Grove past its gate: post-game)
_spots(PONI_BREAKER_COAST, "PONI_BREAKER_COAST", [(20, 25, "Sightseer Jamie", "l"), (10, 15, "Swimmer Derek", "r")], ok='."so')
_items(PONI_BREAKER_COAST, "PONI_BREAKER_COAST", "breaker", water=True)
_link("PONI_WILDS", PONI_WILDS, "ANCIENT_PONI_PATH", ANCIENT_PONI_PATH)
_link("ANCIENT_PONI_PATH", ANCIENT_PONI_PATH, "PONI_BREAKER_COAST", PONI_BREAKER_COAST)

# ----------------------------------------------------------------------------- the Ruins of Hope: Hapu becomes kahuna
RUINS_OF_HOPE = _ruin("HOPE_FRONT", "HOPE_HALL", "HOPE_SHRINE", 284, {301: ("e", "PONI_BREAKER_COAST")}, "Tapu Fini",
                      "RUINS_OF_HOPE_boss_defeated")
_add_person(RUINS_OF_HOPE["rooms"]["hall"], *_open_near("HOPE_HALL", 13, 6), [
    {"text": "Hapu", "action": "EVENT", "_look": _HAPU, "condition": [HAPU_MET, "not:" + HOPE_DONE],
     "event": {"lines": ["(A great light pours from the inner chamber. Hapu stands before it.)",
                         "Hapu: Tapu Fini... it gave me this. A Sparkling Stone. It's chosen me as Poni's kahuna.",
                         "Lillie: The Altar of the Sunne and Moone - do you know how to reach it?",
                         "Hapu: There's a ceremony. It needs two flutes. You carry one, Lillie... the other waits on "
                         "Exeggutor Island. Ask the chief at Seafolk Village for a boat."], "flag": HOPE_DONE}},
    _say("Hapu", "Hapu: Exeggutor Island, off Seafolk's shore. The second flute is there.", _look=_HAPU,
         condition=[HOPE_DONE])])
_items(RUINS_OF_HOPE, "HOPE_FRONT", "hope")

# ---------------------------------------------------------------------------- Exeggutor Island: Pinsir, the second flute
EXEGGUTOR_ISLAND = route("EXEGGUTOR_ISLAND", {
    2: [{"text": "Boatman", "action": "EVENT",
         "event": {"lines": ["Boatman: Back to Seafolk? All aboard the S.S. Magikarp!"],
                   "travel": "SEAFOLK_VILLAGE", "land": [None, 40, 59]}}],
})
for _n, (_xy, _flag, _need, _lv, _mv) in enumerate((
        ((21, 58), "al_pinsir_1", [], 42, ["X-SCISSOR", "SUBMISSION", "STORM-THROW", "SWORDS-DANCE"]),
        ((21, 40), "al_pinsir_2", ["al_pinsir_1"], 43, ["SUBMISSION", "STORM-THROW", "SWORDS-DANCE", "THRASH"]))):
    _add_person(EXEGGUTOR_ISLAND, *_open_near("EXEGGUTOR_ISLAND", *_xy), [
        {"text": "Exeggutor", "action": "EVENT", "_look": "mon:2017", "condition": list(_need) + ["not:" + _flag],
         "event": {"lines": ["(The Exeggutor shakes in fright - a Pinsir is clamping its trunk!)"], "flag": _flag,
                   "battle": {"name": "Wild Pokemon", "class": "POKEMON", "sprite": "mon:127", "team": [127],
                              "levels": [_lv], "movesets": {"127": _mv}, "rewards": {"balls": 0}, "is_boss_battle": True,
                              "no_catch": True, "dialogue": {"player_won": ["(The Pinsir scuttles off into the brush.)"]}}}},
        _say("Exeggutor", "(The Exeggutor sways happily. It lifts you up the hill path with its long neck.)", _look="mon:2017",
             condition=[_flag])])
_add_person(EXEGGUTOR_ISLAND, *_open_near("EXEGGUTOR_ISLAND", 24, 18), [
    {"text": "Pedestal", "action": "EVENT", "_look": "unseen", "condition": ["al_pinsir_2", "not:" + PONI_FLUTE, _s],
     "event": {"lines": ["(An old stone pedestal. A flute rests on top.)", "{player_name} took the %s!" % _f.replace("_", " ").title(),
                         "Lillie: The other flute! Now we can play them together at the altar."],
               "gift_item": {_f: 1}, "flag": PONI_FLUTE}}
    for _s, _f in ((SIDE_SUN, "SUN_FLUTE"), (_SIDE_MOON, "MOON_FLUTE"))])
_items(EXEGGUTOR_ISLAND, "EXEGGUTOR_ISLAND", "exeggutor")
EXEGGUTOR_ISLAND["landings"] = [[21, 72]]   # (reached only by the Seafolk boat: the build's reach check starts there)

MAPS.update({"SEAFOLK_VILLAGE": SEAFOLK_VILLAGE, "PONI_WILDS": PONI_WILDS, "ANCIENT_PONI_PATH": ANCIENT_PONI_PATH,
             "PONI_BREAKER_COAST": PONI_BREAKER_COAST, "RUINS_OF_HOPE": RUINS_OF_HOPE, "EXEGGUTOR_ISLAND": EXEGGUTOR_ISLAND})


# ================================================================================ batch 14b (alola-ahead, 12-01)
# Post-game 1, part b (USUM part 33): Resolution Cave and the Battle Tree, from Ultra Moon's own zones; their ways in are
# main's batch 11 places (Poni Meadow's north end, Poni Gauntlet's end) - the exits here name them, the far sides join
# when batch 11 lands. Resolution Cave (287): down to its inner chamber (288), Zygarde on its platform (the area's boss,
# Lv. 60, to catch). The Battle Tree (300): Red and Blue meet you the first time (pick one to battle - Ultra Moon's
# 159 / 160), then stay on as the Battle Legends: the Single Battle counter (Red at the end of the streak) and the Double
# Battle counter (Blue's) - src/world/frontier.py "tree" / "tree_double". Batch 18c: the Multi Battle counter (the file's
# person 1, by the stairs up) - a partner from the Trainers you scouted, Red and Blue from the start (src/world/battle_tree.py).
RESOLUTION_CAVE = route("RESOLUTION_CAVE", {}, exits={301: ("e", "PONI_MEADOW")}, doors={302: ("house", "inner")},
                        rooms={"inner": _room("RESOLUTION_INNER", {}, 287, title="Resolution Cave", parts=True)})
_rooms_out(RESOLUTION_CAVE, {r: tuple(int(v) for v in xy.split(",")) for xy, r in RESOLUTION_CAVE["inside"].items()})
# (The entrance's ledge meets the cave floor through a chamber west of it (x 36-51, rows 13-24): its floor is there in the
#  file's own floor data, but the walk grid walls it all - the collision of the rocks the game's Tauros Charge breaks. Opened
#  wherever the scene has floor.)
import numpy as _np
_bd = _np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "assets", "3d", "alola",
                            "A_RESOLUTION_CAVE.npz"))["bdhc"][..., 0]
_rc = [list(r) for r in RESOLUTION_CAVE["art"]]
for _y in range(13, 25):
    for _x in range(36, 52):
        if _rc[_y][_x] == "c" and _np.isfinite(_bd[_y][_x]):
            _rc[_y][_x] = "."
RESOLUTION_CAVE["art"] = ["".join(r) for r in _rc]
_zg = next(p for p in GEO["RESOLUTION_INNER"]["people"] if p["n"] == 1)
RESOLUTION_CAVE["rooms"]["inner"]["boss_spot"] = list(_open_near("RESOLUTION_INNER", _zg["x"], _zg["y"]))
RESOLUTION_CAVE["rooms"]["inner"]["wild_tables"] = _RW13["RESOLUTION_INNER"]   # (its own field set's table)
_items(RESOLUTION_CAVE, "RESOLUTION_CAVE", "resolution")
_items(RESOLUTION_CAVE["rooms"]["inner"], "RESOLUTION_INNER", "resolution_in")

_RED = "sheet:hg_red.png"
_BLUE = "sheet:hg_leader8.png"


def _legend(flag, other, name, team, levels, moves, held, look, hello):
    return [{"text": name, "action": "EVENT", "_look": look, "condition": [ALOLA_CHAMP, "not:al_tree_met"],
             "event": {"lines": hello, "flag": flag, "heal": True, "also_flags": ["al_tree_met"],
                       "battle": {"name": "Pokemon Trainer " + name, "class": "PKMN_TRAINER", "sprite": name.lower() + ".png",
                                  "team": team, "levels": levels, "movesets": moves, "held": held, "is_boss_battle": True,
                                  "rewards": {"balls": 10},
                                  "dialogue": {"player_won": ["%s: ...Not bad at all. The Battle Tree's all yours - we'll be "
                                                              "waiting at the top." % name]}}},
             },
            _say(name, "%s: Climb the Tree - win your streak and I'll be waiting." % name, _look=look,
                 condition=["al_tree_met"])]


BATTLE_TREE = town("BATTLE_TREE", {
    4: _legend("al_tree_red", "al_tree_blue", "Red", [25, 131, 143, 3, 6, 9], [74, 69, 69, 70, 70, 70],
               {"25": ["VOLT-TACKLE", "QUICK-ATTACK", "LIGHT-SCREEN", "NUZZLE"], "131": ["SURF", "BLIZZARD", "ICE-SHARD", "PSYCHIC"],
                "143": ["BODY-SLAM", "HEAVY-SLAM", "CRUNCH", "HIGH-HORSEPOWER"],
                "3": ["LEAF-STORM", "LEECH-SEED", "SLUDGE-BOMB", "EARTHQUAKE"],
                "6": ["FIRE-BLAST", "AIR-SLASH", "FOCUS-BLAST", "WILL-O-WISP"],
                "9": ["HYDRO-PUMP", "FLASH-CANNON", "DARK-PULSE", "ICE-BEAM"]},
               ["LIGHT_BALL", None, None, None, None, None], _RED,
               ["Blue: So you're Alola's new Champion. Red and I came to run this place - the Battle Tree.",
                "Blue: Pick one of us. Red's the quiet one - you'll see why he's a legend.", "Red: ...!"]),
    5: _legend("al_tree_blue", "al_tree_red", "Blue", [65, 68, 142, 103, 59, 130], [69] * 6,
               {"65": ["PSYCHIC", "FUTURE-SIGHT", "SHADOW-BALL", "REFLECT"], "68": ["CROSS-CHOP", "BULK-UP", "KNOCK-OFF", "POISON-JAB"],
                "142": ["ROCK-SLIDE", "CRUNCH", "IRON-HEAD", "SKY-DROP"], "103": ["LEAF-STORM", "PSYCHIC", "SLUDGE-BOMB", "HYPNOSIS"],
                "59": ["EXTREME-SPEED", "FLARE-BLITZ", "THUNDER-FANG", "BULLDOZE"],
                "130": ["AQUA-TAIL", "CRUNCH", "ICE-FANG", "DRAGON-DANCE"]},
               [None] * 6, _BLUE,
               ["Blue: So you're Alola's new Champion. Red and I came to run this place - the Battle Tree.",
                "Blue: Pick one of us - me, the greatest Trainer you'll ever meet. Smell ya later if you lose!"]),
    3: [{"text": "Single Battles", "action": "FRONTIER", "facility": "tree", "_look": "sheet:al_nurse.png",
         "condition": ["al_tree_met"]},
        _say("Single Battles", "Welcome to the Battle Tree! Red and Blue would like a word with you first.",
             _look="sheet:al_nurse.png", condition=["not:al_tree_met"])],
    6: [{"text": "Double Battles", "action": "FRONTIER", "facility": "tree_double", "_look": "sheet:al_nurse.png",
         "condition": ["al_tree_met"]},
        _say("Double Battles", "Double Battles, four Pokemon each. Talk to Red and Blue first!", _look="sheet:al_nurse.png",
             condition=["not:al_tree_met"])],
    1: [{"text": "Multi Battles", "action": "EVENT", "_look": "sheet:al_nurse.png", "condition": ["al_tree_met"],
         "event": {"world": "battle_tree", "multi": True}},
        _say("Multi Battles", "Multi Battles: you and a partner against two Trainers. Talk to Red and Blue first!",
             _look="sheet:al_nurse.png", condition=["not:al_tree_met"])],
}, {}, {}, exits={301: ("v", "PONI_GAUNTLET")})

MAPS.update({"RESOLUTION_CAVE": RESOLUTION_CAVE, "BATTLE_TREE": BATTLE_TREE})

# ================================================================================ batch 14c (alola-ahead, 12-01)
# Post-game 1, part c: Looker and Anabel's UB Task Force (Sun and Moon parts 28-30 - questions 11-30: every Ultra Beast at
# its Sun / Moon spot, then the Warp Ride). Their motel rooms - Route 8's, Route 2's, Route 13's - one mission at a time,
# ten Beast Balls each; the mission's Ultra Beast turns up among the wild Pokemon of its places (src/world/beast_hunt.py,
# the area's "beast_hunt") till you own one. Moon's own teams for the battles on the way (Anabel 164, Mina 467, Nanu 403).
# 1 Nihilego (Wela Volcano Park, Diglett's Tunnel); 2 Buzzwole (Sun side: Melemele Meadow) / Pheromosa (Moon: Verdant
# Cavern); 3 Xurkitree (Lush Jungle, Memorial Hill); 4 Kartana (Sun: Malie Garden, Route 17) / Celesteela (Moon: Malie
# Garden, Haina Desert); 5 Guzzlord (Resolution Cave). (Nanu's last briefing is at Seafolk Village's restaurant in the
# game: here in the Route 13 motel, as Seafolk is main's batch 11.) After: Wicke's thanks in Aether's Lab B.
_LOOKER, _ANABEL = "sheet:al_looker.png", "sheet:al_anabel.png"   # (maicerochico's Looker, ShiningStar5022's Anabel: alola_fan_sheets.py)
_OWN = lambda pid: "world:beast_hunt:own_%d" % pid   # noqa: E731
_BB = {"BEAST_BALL": 10}


def _brief(flag, cond, lines, battle=None, look=_LOOKER, who="Looker"):
    ev = {"lines": lines, "flag": flag, "gift_item": dict(_BB)}
    if battle:
        ev["battle"] = battle
    return {"text": who, "action": "EVENT", "_look": look, "condition": [ALOLA_CHAMP] + list(cond) + ["not:" + flag], "event": ev}


_ANABEL_FIGHT = {"name": "Pokemon Trainer Anabel", "class": "PKMN_TRAINER", "sprite": "sm_acetrainerf_gen7.png",
                 "team": [65, 461, 429, 373, 143], "levels": [61] * 5, "is_boss_battle": True, "rewards": {"balls": 5},
                 "movesets": {"65": ["PSYCHIC", "FOCUS-BLAST", "PSYSHOCK", "DISABLE"], "461": ["NIGHT-SLASH", "QUICK-ATTACK", "X-SCISSOR", "BRICK-BREAK"],
                              "429": ["SHADOW-BALL", "DAZZLING-GLEAM", "ENERGY-BALL", "THUNDERBOLT"],
                              "373": ["DRAGON-CLAW", "ZEN-HEADBUTT", "FIRE-FANG", "THUNDER-FANG"], "143": ["BODY-SLAM", "CRUNCH", "HEAVY-SLAM", "YAWN"]},
                 "dialogue": {"player_won": ["Anabel: You're as strong as they say. Welcome to the UB Task Force."]}}
_MINA_FIGHT = {"name": "Captain Mina", "class": "CAPTAIN", "sprite": "sm_mina.png", "team": [707, 210, 756, 40, 743], "levels": [61] * 5,
               "held": [None, None, None, None, "FAIRIUM_Z"], "is_boss_battle": True, "rewards": {"balls": 5},
               "movesets": {"707": ["DAZZLING-GLEAM", "FLASH-CANNON", "LIGHT-SCREEN", "REFLECT"], "210": ["CRUNCH", "PLAY-ROUGH", "EARTHQUAKE", "STONE-EDGE"],
                            "756": ["SPORE", "MOONBLAST", "DREAM-EATER", "GIGA-DRAIN"], "40": ["DAZZLING-GLEAM", "HYPER-VOICE", "FLAMETHROWER", "ICE-BEAM"],
                            "743": ["POLLEN-PUFF", "DAZZLING-GLEAM", "PSYCHIC", "ENERGY-BALL"]},
               "dialogue": {"player_won": ["Mina: Fun! Whoever sent me said you'd be worth a real battle. They were right."]}}
_NANU_FIGHT = {"name": "Island Kahuna Nanu", "class": "KAHUNA", "sprite": "sm_nanu.png",
               "team": [302, 359, 430, 553, 2011], "levels": [63] * 5, "held": [None, None, None, None, "DARKINIUM_Z"],
               "is_boss_battle": True, "rewards": {"balls": 5},
               "movesets": {"302": ["POWER-GEM", "DARK-PULSE", "SHADOW-BALL", "TOXIC"], "359": ["NIGHT-SLASH", "PSYCHO-CUT", "SUCKER-PUNCH", "AERIAL-ACE"],
                            "430": ["AERIAL-ACE", "SUCKER-PUNCH", "SNARL", "PSYCHIC"], "553": ["CRUNCH", "DRAGON-CLAW", "AERIAL-ACE", "EARTHQUAKE"],
                            "2011": ["POWER-GEM", "FAKE-OUT", "DARK-PULSE", "THUNDERBOLT"]},
               "dialogue": {"player_won": ["Nanu: ...Yeah. You'll do. The last one's the worst of 'em."]}}
_UB_SUN = "world:alola_story:version_sun"

# mission 1 + 3: Route 8's motel (room 142)
_m8 = ALOLA_ROUTE_8["rooms"]["motel_142"]
_add_person(_m8, *_open_near("ROUTE8_ROOM_142", 5, 5), [
    _brief("al_ub1", [], ["Looker: Ah! The Champion! I am Looker, of the International Police. This is my boss, Anabel.",
                          "Anabel: Ultra Beasts came through Lusamine's wormhole - more than one. We'd rather catch them than "
                          "harm them, and we need help. First, a battle.",
                          "Looker: Take these Beast Balls. A Symbiont - UB-01, Nihilego - was seen in Wela Volcano Park and "
                          "Diglett's Tunnel!"], _ANABEL_FIGHT, look=_ANABEL, who="Anabel"),
    _say("Looker", "Looker: UB-01 is in Wela Volcano Park or Diglett's Tunnel. Walk the wild places till it shows itself!",
         _look=_LOOKER, condition=["al_ub1", "not:" + _OWN(793)]),
    _brief("al_ub3", ["al_ub2", _OWN(794), _UB_SUN],
           ["Mina: Hi! I'm an informant - and whoever sent me said to have a serious battle with you.",
            "Looker: UB-03, Lighting - Xurkitree - in Lush Jungle and at Memorial Hill! More Beast Balls for you."],
           _MINA_FIGHT, look="sheet:al_mina.png", who="Captain Mina"),
    _brief("al_ub3", ["al_ub2", _OWN(795), "not:" + _UB_SUN],
           ["Mina: Hi! I'm an informant - and whoever sent me said to have a serious battle with you.",
            "Looker: UB-03, Lighting - Xurkitree - in Lush Jungle and at Memorial Hill! More Beast Balls for you."],
           _MINA_FIGHT, look="sheet:al_mina.png", who="Captain Mina"),
    _say("Looker", "Looker: Xurkitree - Lush Jungle, or Memorial Hill. Bring it back in one of those Beast Balls!",
         _look=_LOOKER, condition=["al_ub3", "not:" + _OWN(796)]),
    _say("Looker", "Looker: The Task Force has moved on to the Route 13 motel, on Ula'ula!", _look=_LOOKER,
         condition=["al_ub3", _OWN(796)])])
# mission 2: Route 2's motel (upstairs)
_m2 = ALOLA_ROUTE_2["rooms"]["motel_2f"]
_add_person(_m2, *_open_near("ALOLA_R2_ROOM_50", 5, 5), [
    _say("Anabel", "Anabel: Our new base. Catch UB-01 first - Wela Volcano Park, Diglett's Tunnel.", _look=_ANABEL,
         condition=[ALOLA_CHAMP, "al_ub1", "not:" + _OWN(793)]),
    _brief("al_ub2", ["al_ub1", _OWN(793), _UB_SUN],
           ["Anabel: Well done. Nanu says the next sighting is more than one - UB-02, Absorption: Buzzwole.",
            "Looker: Two of them, in Melemele Meadow! Ten more Beast Balls, from Wicke."], look=_ANABEL, who="Anabel"),
    _brief("al_ub2", ["al_ub1", _OWN(793), "not:" + _UB_SUN],
           ["Anabel: Well done. Nanu says the next sighting is more than one - UB-02, Beauty: Pheromosa.",
            "Looker: Four of them, in Verdant Cavern! Ten more Beast Balls, from Wicke."], look=_ANABEL, who="Anabel"),
    _say("Anabel", "Anabel: Report to Looker at the Route 8 motel - another sighting came in on Akala.", _look=_ANABEL,
         condition=["al_ub2"])])
# missions 4 + 5: Route 13's motel (room 249)
_m13 = ALOLA_ROUTE_13["rooms"]["motel_249"]
_add_person(_m13, *_open_near("ALOLA_R13_ROOM_249", 5, 5), [
    _brief("al_ub4", ["al_ub3", _OWN(796), _UB_SUN],
           ["Looker: UB-04, Blade - Kartana! In Malie Garden and on Route 17. Beast Balls, as always!"]),
    _brief("al_ub4", ["al_ub3", _OWN(796), "not:" + _UB_SUN],
           ["Looker: UB-04, Blaster - Celesteela! In Malie Garden and Haina Desert. Beast Balls, as always!"]),
    _brief("al_ub5", ["al_ub4", _OWN(798), _UB_SUN],
           ["Nanu: The last one's the toughest. Let's see if you can handle it.",
            "Looker: UB-05, Glutton - Guzzlord. Nanu is leading it into Resolution Cave, past Poni Meadow!"],
           _NANU_FIGHT, look=_NANU, who="Nanu"),
    _brief("al_ub5", ["al_ub4", _OWN(797), "not:" + _UB_SUN],
           ["Nanu: The last one's the toughest. Let's see if you can handle it.",
            "Looker: UB-05, Glutton - Guzzlord. Nanu is leading it into Resolution Cave, past Poni Meadow!"],
           _NANU_FIGHT, look=_NANU, who="Nanu"),
    _say("Looker", "Looker: Guzzlord waits in Resolution Cave's inner chamber. The last mission, Champion!", _look=_LOOKER,
         condition=["al_ub5", "not:" + _OWN(799)]),
    _say("Looker", "Looker: Every Ultra Beast caught! Wicke wants to thank you herself - Aether Paradise, Secret Lab B.",
         _look=_LOOKER, condition=["al_ub5", _OWN(799)])])
# the end: Wicke's thanks, Lab B
_add_person(AETHER_PARADISE["rooms"]["lab_b"], *_open_near("AETHER_LAB_B", 6, 4), [
    {"text": "Wicke", "action": "EVENT", "_look": "sheet:al_wicke.png", "condition": ["al_ub5", _OWN(799), "not:al_ub_done"],
     "event": {"lines": ["Wicke: Every Ultra Beast safe and sound - on behalf of the Aether Foundation, thank you!",
                         "Anabel: Looker and I are off on our paid leave. HQ asked me to pass this on.",
                         "{player_name} received a Big Nugget and ten Beast Balls!"],
               "flag": "al_ub_done", "gift_item": {"BIG_NUGGET": 1, "BEAST_BALL": 10}}}])

# ---- the Ultra Warp Ride's worlds (14c): from the Altar of the Sunne / Moone's Ultra Wormhole (its "Ultra Warp Ride"
# button: src/minigames/ultra_warp_ride.py) into the hole you dive through - the four Ultra Space Wilds (Ultra Moon's
# zones 333-336) or an Ultra Beast's world (321, 326-330, 332). Each walked from Ultra Moon's own zone; you come out of the
# wormhole at the zone's start, which is also the way back (to the Altar), and the ride on (the area's "Ultra Warp Ride").
# The one Pokemon waiting there is the ride's (src/world/beast_hunt.py visitor). Ultra Desert and Ultra Forest: their walk
# grids come out walled almost everywhere (dunes and the paper trees' collision) - their floor opened wherever the file
# has floor (as Resolution Cave's chamber). The Ultra Ruin's shelter (zone 331) is left for later.
_WR_WORLDS = {"ULTRA_SPACE_CLIFF": ("ULTRA_WILDS_1", (14, 35)), "ULTRA_SPACE_ROCKY": ("ULTRA_WILDS_2", (15, 35)),
              "ULTRA_SPACE_CAVE": ("ULTRA_WILDS_3", (15, 36)), "ULTRA_SPACE_WATER": ("ULTRA_WILDS_4", (14, 35)),
              # (which is which, from their pictures: 333 the windswept clifftop, 334 the dirt path between rock heaps,
              #  335 the dark cave, 336 the flooded one with its falls)
              "ULTRA_DEEP_SEA": ("ULTRA_DEEP_SEA", (19, 24)), "ULTRA_PLANT": ("ULTRA_PLANT", (17, 70)),
              "ULTRA_CRATER": ("ULTRA_CRATER", (58, 56)), "ULTRA_DESERT": ("ULTRA_DESERT", (27, 108)),
              "ULTRA_FOREST": ("ULTRA_FOREST", (23, 70)), "ULTRA_JUNGLE": ("ULTRA_JUNGLE", (41, 89)),
              "ULTRA_RUIN": ("ULTRA_RUIN", (24, 84))}
for _wk, (_gk, (_sx, _sy)) in _WR_WORLDS.items():
    _wm = route(_gk, {})
    if _gk in ("ULTRA_DESERT", "ULTRA_FOREST"):
        _fb = _np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "assets", "3d", "alola",
                                    "A_%s.npz" % _gk))["bdhc"][..., 0]
        _wr = [list(r) for r in _wm["art"]]
        for _y, _r in enumerate(_wr):
            for _x, _c in enumerate(_r):
                if _c == "c" and _np.isfinite(_fb[_y][_x]):
                    _r[_x] = "."
        _wm["art"] = ["".join(r) for r in _wr]
    _open = [(x, y) for y, r in enumerate(_wm["art"]) for x, c in enumerate(r) if c in '."s']
    _ex = min(_open, key=lambda t: (abs(t[0] - _sx) + abs(t[1] - _sy), t[1], t[0]))
    _set_ch(_wm, _ex[0], _ex[1], "e", "ALTAR_SUNNE_MOONE")
    _wm["split"] = True   # (a world in parts the game joins by its own ways: you walk what the wormhole opens onto)
    MAPS[_wk] = _wm

# ================================================================================ batch 14d (alola-ahead, 12-01)
# Post-game 1, part d: the title defenses (src/world/alola_title.py). Once you're Champion the League runs again - each
# Elite Four member's rematch (Ultra Moon's Lv. 66 teams: al_e4r_<name>), the Champion's platform lit again by all four,
# and in the Champion's chamber a challenger for your title (USUM's list in turn). A win: the count goes up, the Elite
# Four reset, the Tapus you beat but didn't catch return. (Poni Gauntlet is main's batch 11: on its Poni world.)
from src.world import alola_title_data as _atd   # noqa: E402
_E4R = ["al_e4r_" + e for e in ("molayne", "olivia", "acerola", "kahili")]
for _rk in ("molayne", "olivia", "acerola", "kahili"):
    _ppl = _LG_ROOMS[_rk]["people"]
    _i = next(i for i, o in enumerate(_ppl) for c in (o if isinstance(o, list) else [o])
              if isinstance(c, dict) and (c.get("event") or {}).get("flag") == "al_e4_" + _rk)
    _opts = _ppl[_i] if isinstance(_ppl[_i], list) else [_ppl[_i]]
    _first = next(c for c in _opts if (c.get("event") or {}).get("flag") == "al_e4_" + _rk)
    _b = dict(_first["event"]["battle"], **_atd.ELITE_FOUR[_rk])
    _b.pop("team_choice", None)
    _ppl[_i] = [{"text": _first["text"], "action": "EVENT", "_look": _first.get("_look"), "condition": [ALOLA_CHAMP, "not:al_e4r_" + _rk],
                 "event": {"lines": ["%s: The Champion returns! Show me you still deserve that title." % _rk.title()],
                           "flag": "al_e4r_" + _rk, "battle": _b}}] + list(_opts)
ALOLA_POKEMON_LEAGUE.setdefault("barred", []).append(
    {"tiles": [[_cx, _cy]], "until": {"condition": list(_E4R)}, "when": {"condition": [ALOLA_CHAMP]}, "look": "unseen",
     "lines": ["(The platform is dark. To defend your title, beat all four of the Elite Four again.)"]})
_hau_i = next(i for i, o in enumerate(_cr["people"]) for c in (o if isinstance(o, list) else [o])
              if isinstance(c, dict) and (c.get("event") or {}).get("flag") == ALOLA_CHAMP)
_hau_opts = _cr["people"][_hau_i] if isinstance(_cr["people"][_hau_i], list) else [_cr["people"][_hau_i]]
_hau_opts = [o for o in _hau_opts if o.get("condition") != [ALOLA_CHAMP]]   # (Hau's word after the title: the throne's the
#  challengers' now - Hau among them)
_cr["people"][_hau_i] = [{"text": "Challenger", "action": "EVENT", "_look": "sheet:kx_ace_m.png",
                          "condition": [ALOLA_CHAMP] + _E4R + ["not:world:alola_title:pending"],
                          "event": {"lines": ["A challenger has come for your title!"], "world": "alola_title"}}] + list(_hau_opts)
_cr.setdefault("scenes", []).append(
    {"trigger": "enter", "condition": ["world:alola_title:pending"], "cast": [], "call": [],
     "event": {"world": "alola_title", "after": True, "lines": ["Kukui: Woo! The Champion holds on to the title!"]}})

# ==================================================================================================== batch 11b (main)
# Vast Poni Canyon, USUM part 24: past the path's grunts, Dulse (Ultra Sun) / Soliera (Ultra Moon) test you with Poipole,
# Lillie's Max Revive; three caves (the first, the second with its east end, the third) joined to the canyon by the
# file's own warps, the canyon's trainers cave by cave; the captainless trial at the top: a Jangmo-o, a Hakamo-o, then
# Totem Kommo-o (Lv. 49, +1 to every stat, Noivern then Scizor) and the Dragonium Z. The stairs up to the altar: batch 12.
# Left: the third cave's Machamp Shove puzzle and the Mudsdale Gallop / Tauros Charge spots (walked open here), the dirt
# clouds' Dugtrio.
KOMMOO_DONE = "al_kommoo_trial"


def _canyon_room(key, outside, links, title):
    r = _room(key, {}, outside, links, title=title)
    if outside is not None:
        _outs(r, key, "VAST_PONI_CANYON")
    return r


def _same_map(m, key, pairs, kind="ledge", lines=None):
    """A place's own same-map warps (the file's type 7 / 3 / 4: a hole you squeeze through, a slide) as warps."""
    dd = {d["id"]: (d["x"], d["y"]) for d in GEO[key]["doors"]}
    m.setdefault("warps", [])
    for a, b in pairs:
        ax, ay = dd[a]
        bx, by = dd[b]
        _rows_set(m, [(ax, ay)], ".")
        m["warps"].append(_lift((ax, ay), _open_near(key, bx, by + 1), kind, lines))


_cv = {
    "cave1": _canyon_room("PONI_CAVE_276", 274, {303: "cave2"}, "Vast Poni Canyon - First Cave"),
    "cave2": _canyon_room("PONI_CAVE_275", None, {301: "cave1", 304: "cave3"}, "Vast Poni Canyon - Second Cave"),
    "cave2b": _canyon_room("PONI_CAVE_277", 274, {}, "Vast Poni Canyon - Second Cave"),
    "cave3": _canyon_room("PONI_CAVE_278", 274, {302: "cave2"}, "Vast Poni Canyon - Third Cave"),
    "trial": _canyon_room("PONI_TRIAL", 274, {}, "The Trial Site"),
}
_pad_rooms(_cv["cave2"], "PONI_CAVE_275", 302, "cave2b", "PONI_CAVE_277", 301)
_pad_rooms(_cv["cave2"], "PONI_CAVE_275", 303, "cave2b", "PONI_CAVE_277", 303)
_pad_rooms(_cv["cave2b"], "PONI_CAVE_277", 301, "cave2", "PONI_CAVE_275", 302)
_pad_rooms(_cv["cave2b"], "PONI_CAVE_277", 303, "cave2", "PONI_CAVE_275", 303)
for _c in _cv.values():   # (each cave in parts, its ledges and the canyon's doors joining them as in the game)
    _c["split"] = True
_RW11 = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "alola_room_wild.json"), encoding="utf-8"))
for _rk, _gk in (("cave1", "PONI_CAVE_276"), ("cave2", "PONI_CAVE_275"), ("cave2b", "PONI_CAVE_277"), ("cave3", "PONI_CAVE_278")):
    _cv[_rk]["wild_tables"] = _RW11[_gk]   # (each cave its own table: alola_wild.py ROOMS)
for _nm, _c in _cv.items():   # (and where the pads from the other caves set you down: the build's reach check starts
    _c["landings"] = [[l[1], l[2]] for _o in _cv.values() for l in (_o.get("links") or {}).values() if l[0] == _nm]   # there too)
_same_map(_cv["cave1"], "PONI_CAVE_276", ((304, 305), (305, 304)), "hole", ["(You squeeze through the gap.)"])
_same_map(_cv["cave3"], "PONI_CAVE_278", ((305, 306), (306, 305)), "slide", ["(Down the slide!)"])

_TOTEM_KOMMOO = {"name": "Totem Kommo-o", "class": "POKEMON", "sprite": "mon:784", "team": [784], "levels": [49],
                 "movesets": {"784": ["DRAIN-PUNCH", "DRAGON-CLAW", "THUNDER-PUNCH", "POISON-JAB"]}, "held": ["ROSELI_BERRY"],
                 "rewards": {"balls": 0}, "is_boss_battle": True, "no_catch": True,
                 "totem": {"aura": {"ATK": 1, "DEF": 1, "SPA": 1, "SPD": 1, "SPE": 1},
                           "ally": {"id": 715, "level": 48, "moves": ["BOOMBURST", "SCREECH", "DRAGON-PULSE", "AIR-SLASH"]},
                           "ally2": {"id": 212, "level": 46, "moves": ["LIGHT-SCREEN", "PURSUIT", "BULLET-PUNCH", "X-SCISSOR"]}},
                 "dialogue": {"player_won": ["(Totem Kommo-o lowers its head and climbs away up the cliffs.)"]}}


def _dragon(flag, need, sid, level, moves, lines):
    return [{"text": "Something", "action": "EVENT", "_look": "unseen", "no_tag": True, "condition": list(need) + ["not:" + flag],
             "event": {"lines": lines, "flag": flag,
                       "battle": {"name": "Wild Pokemon", "class": "POKEMON", "sprite": "mon:%d" % sid, "team": [sid],
                                  "levels": [level], "movesets": {str(sid): moves}, "rewards": {"balls": 0},
                                  "is_boss_battle": True, "no_catch": True,
                                  "dialogue": {"player_won": ["(It bounds off up the rocks.)"]}}}}]


_tr = _cv["trial"]
_add_person(_tr, *_open_near("PONI_TRIAL", 25, 66), [
    _say("Stone tablet", "(This trial has no captain. It is said to be the first trial of all, from long ago. Go forward.)",
         _look="unseen")])
_add_person(_tr, *_open_near("PONI_TRIAL", 22, 52), _dragon("al_trial_jangmoo", [], 782, 42, ["BIDE", "TACKLE", "LEER", "HEADBUTT"],
                                                          ["(A Jangmo-o drops down from the rocks above!)"]))
_add_person(_tr, *_open_near("PONI_TRIAL", 22, 40), _dragon("al_trial_hakamoo", ["al_trial_jangmoo"], 783, 44,
                                                          ["HEADBUTT", "AUTOTOMIZE", "WORK-UP", "SKY-UPPERCUT"],
                                                          ["(A Hakamo-o blocks the path!)"]))
_add_person(_tr, *_open_near("PONI_TRIAL", 22, 22), [
    {"text": "Pedestal", "action": "EVENT", "_look": "unseen", "condition": ["al_trial_hakamoo", "not:" + KOMMOO_DONE],
     "event": {"lines": ["(A Z-Crystal glints on the pedestal. As you reach for it, the ground shakes...)",
                         "(Totem Kommo-o crashes down in front of you, its aura blazing!)"], "flag": KOMMOO_DONE,
               "battle": _TOTEM_KOMMOO}},
    {"text": "Pedestal", "action": "EVENT", "_look": "unseen", "condition": [KOMMOO_DONE, "not:al_dragonium"],
     "event": {"lines": ["{player_name} took the Dragonium Z from the pedestal!",
                         "Lillie: You did it! The altar is just up these stairs..."],
               "gift_item": {"DRAGONIUM_Z": 1}, "flag": "al_dragonium"}}])
_items(_tr, "PONI_TRIAL", "poni_trial")

VAST_PONI_CANYON = route("VAST_PONI_CANYON", {
    2: [{"text": a, "action": "EVENT", "condition": [side, "not:al_canyon_urs"],
         "event": {"lines": ["%s: You've come. Lusamine went into Ultra Space, and the Blinding One is close. You may be the "
                             "only one who can stop it." % a, "%s: Show us. One more battle!" % a], "flag": "al_canyon_urs",
                   "battle": _fight("Ultra Recon Squad %s" % a, "PKMN_TRAINER", sp, [803], [49],
                                    {803: ["NASTY-PLOT", "POISON-JAB", "TOXIC", "FELL-STINGER"]},
                                    "%s: ...Yes. When the time comes, we leave it to you." % a, balls=3)}}
        for side, a, sp in ((SIDE_SUN, "Dulse", "sm_dulse.png"), (_SIDE_MOON, "Soliera", "sm_soliera.png"))],
    1: [{"text": "Lillie", "action": "EVENT", "_look": _LILLIE, "condition": ["al_canyon_urs", "not:al_canyon_lillie"],
         "event": {"lines": ["Lillie: Please, take this. A Max Revive - for whatever's waiting up there."],
                   "gift_item": {"MAX_REVIVE": 1}, "flag": "al_canyon_lillie"}},
        _say("Lillie", "Lillie: The trial site is at the top of the canyon. Then the altar...", _look=_LILLIE,
             condition=["al_canyon_lillie"])],
}, exits={312: ("e", "ANCIENT_PONI_PATH")},
    doors={301: ("house", "cave1"), 302: ("house", "cave1"), 306: ("house", "cave2b"), 307: ("house", "cave2b"),
           308: ("house", "cave3"), 309: ("house", "cave3"), 310: ("house", "cave3"), 311: ("house", "trial")},
    rooms=_cv)
_same_map(VAST_PONI_CANYON, "VAST_PONI_CANYON", ((313, 303), (303, 313), (304, 305), (305, 304)), "ledge")
_vp = VAST_PONI_CANYON
_vp["split"] = True   # (the canyon's ledges: its upper parts are reached through the caves, as in the game)
_spots(_vp, "VAST_PONI_CANYON", [(70, 40, "Punk Girl Anna", "l"), (60, 34, "Punk Guy Adam", "r"), (88, 20, "Black Belt Curtis", "d"),
                                 (96, 22, "Team Skull Grunt", "l"), (30, 33, "Ace Trainer Hiroshi", "d"),
                                 (89, 12, "Veteran Heather", "d"), (70, 20, "Veteran Eric", "r")])
_spots(_cv["cave1"], "PONI_CAVE_276", [(20, 20, "Veteran Harry", "d"), (35, 28, "Backpacker Perdy", "l"),
                                       (45, 25, "Ace Trainer Kent", "d")])
_spots(_cv["cave2"], "PONI_CAVE_275", [(55, 60, "Hiker Zachary", "u"), (60, 82, "Veteran Lynn", "l"),
                                       (45, 40, "Ace Trainer Junko", "d")])
_spots(_cv["cave3"], "PONI_CAVE_278", [(30, 20, "Scientist Ikaika", "d"), (25, 45, "Black Belt Terry", "r"),
                                       (15, 46, "Surfer Joshah", "r")])
for _rk, _gk in (("cave1", "PONI_CAVE_276"), ("cave2", "PONI_CAVE_275"), ("cave2b", "PONI_CAVE_277"), ("cave3", "PONI_CAVE_278")):
    _items(_cv[_rk], _gk, _gk.lower(), water=_rk != "cave2")   # (cave2's shelf ball sits past the walk grid)
_items(_vp, "VAST_PONI_CANYON", "canyon")
MAPS["VAST_PONI_CANYON"] = VAST_PONI_CANYON

# ================================================================================ batch 14e (alola-ahead, 12-01)
# Post-game 1, part e (USUM part 33): Poni's north, past Breaker Coast's gate - Poni Grove, Poni Plains (+ Plains Grotto),
# Poni Coast, Poni Gauntlet to the Battle Tree, and Poni Meadow up to Resolution Cave. Ultra Moon's world 197 (Meadow:
# 198), each place its own field set (alola_import PLACES, batch 14e) - but the sets share their ground: the Grove lies
# inside the Plains' crop, the Coast overlaps the Plains and the Gauntlet. Each map keeps its own zone's part, split on the
# lines the file's own seam warps sit on: the Grove's maze (west of world x 283 from z 141) and the channel south of
# its seam (z 159-167), the Coast from z 58 to 98
# east of x 278, the Gauntlet north of that, the Plains the rest; none keeps ground main's Breaker Coast / Ancient Poni
# Path walk (their built maps). Ways across are the seam warps themselves. Trainers: the areas' pools, stood along each
# map. Dexio on the Plains (Ultra Moon 412), Looker and Anabel there too (the Red Card); the Grove's Ultra Beast hunt
# (Blacephalon / Stakataka) is 14c's.
def _wcells(m, key):
    x0, z0 = GEO[key]["origin"]
    return {(x + x0, y + z0) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c in '."so'}


def _keep_world(m, key, ok):
    """Shut every open tile of m (key's geo) whose world tile fails ok(wx, wz)."""
    x0, z0 = GEO[key]["origin"]
    _shut(m, [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c in '."so' and not ok(x + x0, y + z0)])


def _stand(m, key, names, sight=3):
    """The area's trainers stood along the map's open ground (the file doesn't say who's a trainer)."""
    cells = sorted(((x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c in '."s'), key=lambda t: (t[1], t[0]))
    if not cells or not names:
        return
    x0, z0 = GEO[key]["origin"]
    _spots(m, key, [(cells[int((i + 0.5) * len(cells) / len(names))][0], cells[int((i + 0.5) * len(cells) / len(names))][1],
                     n, "d") for i, n in enumerate(names)], sight)


_POOL14 = lambda k: [t["name"] for t in (json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..",  # noqa: E731
                                                                   "assets", "data", "alola_area_data.json"), encoding="utf-8"))
                                          ["STORY_PROGRESSION"][k].get("trainer_pool") or []) if t["name"] != "Pokemon Trainer Dexio"]
_PATHS = _wcells(PONI_BREAKER_COAST, "PONI_BREAKER_COAST") | _wcells(ANCIENT_PONI_PATH, "ANCIENT_PONI_PATH")
_in_grove = lambda wx, wz: wz < 168 and (wz >= 159 or (wx < 283 and wz >= 141))   # noqa: E731
#  (the Grove: its tree maze south-west, and the channel south of the seam warps (z 158 / 160); Breaker Coast below z 168)
_in_coast = lambda wx, wz: wx >= 278 and 58 <= wz <= 98     # noqa: E731

PONI_GROVE = route("PONI_GROVE", {}, exits={301: ("e", "PONI_BREAKER_COAST"), 302: ("f", "PONI_PLAINS")})
_keep_world(PONI_GROVE, "PONI_GROVE", lambda wx, wz: _in_grove(wx, wz) and (wx, wz) not in _PATHS)
PONI_PLAINS = route("PONI_PLAINS", {}, exits={301: ("e", "PONI_GROVE"), 302: ("f", "PONI_COAST"), 303: ("g", "PONI_MEADOW")},
                    doors={304: ("house", "grotto")},
                    rooms={"grotto": _room("PLAINS_GROTTO", {}, 268, title="Plains Grotto", parts=True)})
_rooms_out(PONI_PLAINS, {r: tuple(int(v) for v in xy.split(",")) for xy, r in PONI_PLAINS["inside"].items()})
_keep_world(PONI_PLAINS, "PONI_PLAINS", lambda wx, wz: wz < 159 and not _in_grove(wx, wz) and not _in_coast(wx, wz)
            and (wx, wz) not in _PATHS)
PONI_COAST = route("PONI_COAST", {}, exits={301: ("e", "PONI_PLAINS"), 302: ("f", "PONI_GAUNTLET")})
_keep_world(PONI_COAST, "PONI_COAST", _in_coast)
PONI_GAUNTLET = route("PONI_GAUNTLET", {}, exits={301: ("e", "PONI_COAST"), 302: ("f", "BATTLE_TREE")})
_keep_world(PONI_GAUNTLET, "PONI_GAUNTLET", lambda wx, wz: not _in_coast(wx, wz))
PONI_MEADOW = route("PONI_MEADOW", {}, exits={301: ("e", "PONI_PLAINS"), 302: ("f", "RESOLUTION_CAVE")})
for _pm, _pk in ((PONI_GROVE, "PONI_GROVE"), (PONI_PLAINS, "PONI_PLAINS"), (PONI_COAST, "PONI_COAST"),
                 (PONI_GAUNTLET, "PONI_GAUNTLET"), (PONI_MEADOW, "PONI_MEADOW")):
    _pm["split"] = True   # (each its zone's part of shared ground: reached from its own ways in)
    _stand(_pm, _pk, _POOL14(_pk))
    _items(_pm, _pk, _pk.lower())
# Breaker Coast's gate north (main's map: the path's warp 302, its local 9,9) -> the Grove
_bc = next(d for d in GEO["PONI_BREAKER_COAST"]["doors"] if d["id"] == 302) if any(
    d["id"] == 302 for d in GEO["PONI_BREAKER_COAST"]["doors"]) else {"x": 9, "y": 9}
_set_ch(PONI_BREAKER_COAST, _bc["x"], _bc["y"], "q", "PONI_GROVE")
_bar(PONI_BREAKER_COAST, [(_bc["x"], _bc["y"])], [ALOLA_CHAMP], ["(The gate to Poni Grove is closed. Come back once you're Champion.)"])
# the Plains: Dexio (and Sina), Looker and Anabel
_dx = next(p for p in GEO["PONI_PLAINS"]["people"] if p["n"] == 2)
_add_person(PONI_PLAINS, *_open_near("PONI_PLAINS", _dx["x"], _dx["y"] + 2), _t13(
    "al_dexio", "sheet:kx_dexio.png",
    ["Dexio: The Champion! Sina and I studied the Z-Ring and Mega Evolution - easier to show you. A battle!"],
    {"name": "Pokemon Trainer Dexio", "class": "PKMN_TRAINER", "sprite": "sm_dexio.png", "team": [196, 2003, 199, 376, 65],   # (Ultra Moon 412)
     "levels": [60] * 5, "held": [None, None, None, None, "ALAKAZITE"], "is_boss_battle": True, "rewards": {"balls": 5, "ALAKAZITE": 1},
     "movesets": {"196": ["PSYCHIC", "SHADOW-BALL", "DAZZLING-GLEAM", "POWER-SWAP"], "2003": ["PSYCHIC", "THUNDERBOLT", "LIGHT-SCREEN", "REFLECT"],
                  "199": ["PSYCHIC", "POWER-GEM", "ICE-BEAM", "FLAMETHROWER"], "376": ["METEOR-MASH", "ZEN-HEADBUTT", "BULLET-PUNCH", "BRICK-BREAK"],
                  "65": ["PSYCHIC", "PSYSHOCK", "FOCUS-BLAST", "ENERGY-BALL"]},
     "dialogue": {"player_won": ["Dexio: Magnificent. Keep that Alakazite - Mega Evolution suits you."]}},
    "Dexio: Sina will be sorry she missed this one. Good luck, Champion!", cond=[ALOLA_CHAMP]))
_lk = next(p for p in GEO["PONI_PLAINS"]["people"] if p["n"] == 4)
_add_person(PONI_PLAINS, *_open_near("PONI_PLAINS", _lk["x"], _lk["y"] + 2), [
    {"text": "Looker", "action": "EVENT", "_look": _LOOKER, "condition": [ALOLA_CHAMP, "not:al_red_card"],
     "event": {"lines": ["Looker: Anabel is training at the Battle Tree - I am her bodyguard! For the Champion, a gift.",
                         "{player_name} received a Red Card!"], "flag": "al_red_card", "gift_item": {"RED_CARD": 1}}},
    _say("Looker", "Looker: The Battle Tree is past Poni Coast and the Gauntlet. Anabel awaits!", _look=_LOOKER,
         condition=["al_red_card"])])
_add_person(BATTLE_TREE, *_open_near("BATTLE_TREE", 23, 20), [   # (where
    _say("Anabel", "Anabel: Looker told you I'd be here? Good. The Battle Tree keeps me sharp between Ultra Beast "   # Looker says:
         "sightings. Red and Blue are tough - don't hold back.", _look=_ANABEL, condition=[ALOLA_CHAMP])])   # card 11)
MAPS.update({"PONI_GROVE": PONI_GROVE, "PONI_PLAINS": PONI_PLAINS, "PONI_COAST": PONI_COAST, "PONI_GAUNTLET": PONI_GAUNTLET,
             "PONI_MEADOW": PONI_MEADOW})

# ==================================================================================================== batch 12a (main)
# The altar and Necrozma, USUM part 25 (Bulbapedia, in our words): up the stairs from the trial site to the Altar of the
# Sunne / Moone (Ultra Moon's own altar, both sides); you and Lillie play the two flutes, Nebby evolves into Solgaleo
# (Sun) / Lunala (Moon) - and Necrozma tears out of a wormhole with Lusamine and Guzma behind it, fuses with Nebby and
# battles you (Dusk Mane / Dawn Wings Necrozma Lv. 50). It flees; the Ultra Recon Squad lend you their legend and the
# Ultra Warp Ride to Ultra Megalopolis; at the top of Megalo Tower Necrozma bursts into Ultra Necrozma (Lv. 60, +1 to
# every stat). Light returns; Zossie / Phyco give you a Poipole; back at the altar Lusamine gives three Beast Balls.
# Left: walking Ultra Megalopolis's plaza and the tower's lift (the file moves you by cut-scene: the ride lands you at the
# top), the Sunne altar's own look on the Sun side (Ultra Moon's altar for both).
ALTAR_RITE, NECRO_FUSED, ULTRA_DONE = "al_altar_rite", "al_necrozma_fused", "al_ultra_necrozma"

# the trial site's stairs up to the altar, once the Dragonium Z is yours
_trial = VAST_PONI_CANYON["rooms"]["trial"]
_ad = next(d for d in GEO["PONI_TRIAL"]["doors"] if d["id"] == 304)
_rows_set(_trial, [(_ad["x"], _ad["y"])], "k")
_trial["exits"]["k"] = "ALTAR_SUNNE_MOONE"
_bar(_trial, [(_ad["x"], _ad["y"])], ["al_dragonium"], ["(The way up to the altar... the trial isn't done yet.)"])

_FUSED = {s: {"name": "Necrozma", "class": "POKEMON", "sprite": "mon:%d" % sid, "team": [sid], "levels": [50],
              "movesets": {str(sid): mv}, "rewards": {"balls": 0}, "is_boss_battle": True, "no_catch": True,
              "dialogue": {"player_won": ["(Necrozma tears itself free of Nebby and flees back into the wormhole.)"]}}
          for s, sid, mv in ((SIDE_SUN, 7001, ["SUNSTEEL-STRIKE", "MORNING-SUN", "PSYCHO-CUT", "NIGHT-SLASH"]),
                             (_SIDE_MOON, 7002, ["MOONGEIST-BEAM", "MOONLIGHT", "PSYCHIC", "POWER-GEM"]))}
_top = _room("ALTAR_TOP", {}, 282, title="The Altar")
_add_person(_top, *_open_near("ALTAR_TOP", 23, 44), [
    {"text": "Lillie", "action": "EVENT", "_look": _LILLIE, "condition": ["al_dragonium", "not:" + ALTAR_RITE, s],
     "event": {"lines": ["Lillie: This is it... Let's play them together.", "(You and Lillie play the Sun Flute and the Moon Flute.)",
                         "(A beam of light falls on the altar - Nebby rises into it... and evolves into %s!)" % legend,
                         "(The sky tears open. Lusamine and Guzma tumble out of an Ultra Wormhole - and behind them, Necrozma!)",
                         "(Necrozma strikes Nebby down and forces itself onto it!)"],
               "flag": ALTAR_RITE, "also_flags": [NECRO_FUSED], "battle": _FUSED[s]}}
    for s, legend in ((SIDE_SUN, "Solgaleo"), (_SIDE_MOON, "Lunala"))] + [
    {"text": "Ultra Recon Squad", "action": "EVENT", "condition": [ALTAR_RITE, "not:" + ULTRA_DONE],
     "event": {"lines": ["Ultra Recon Squad: Necrozma has stolen Nebby's light and fled to our world, Ultra Megalopolis.",
                         "Ultra Recon Squad: Take our legend - ride the Ultra Warp Ride through Ultra Space. Megalo Tower is "
                         "where it will be. Please... save our light.", "(You fly through Ultra Space...)"],
               "travel": "MEGALO_TOWER", "land_floor": [0, 31, 13]}},
    {"text": "Lusamine", "action": "EVENT", "_look": _LUSAMINE, "condition": [ULTRA_DONE, "not:al_beast_balls"],
     "event": {"lines": ["Lusamine: ...You brought the light back. Take these Beast Balls - they're made for Ultra Beasts.",
                         "{player_name} received three Beast Balls!",
                         "Lillie: Mother and I will take Nebby to Aether Paradise to rest. Thank you... for everything."],
               "gift_item": {"BEAST_BALL": 3}, "flag": "al_beast_balls"}},
    _say("Lillie", "Lillie: Hapu and Mina are waiting for you at Seafolk Village. Your last trials!", _look=_LILLIE,
         condition=["al_beast_balls"])])
ALTAR_SUNNE_MOONE = route("ALTAR_STAIRS", {}, exits={302: ("e", "VAST_PONI_CANYON")}, doors={301: ("house", "top")},
                          rooms={"top": _top})
_rooms_out(ALTAR_SUNNE_MOONE, {"top": next((d["x"], d["y"]) for d in GEO["ALTAR_STAIRS"]["doors"] if d["id"] == 301)})

# Megalo Tower: its top (zone 325) walked, the lift hall (324) a room behind it
MEGALO_TOWER = route("MEGALO_TOP", {}, doors={301: ("house", "lift")},
                     rooms={"lift": _room("MEGALO_324", {}, 325, title="Megalo Tower")})
_rooms_out(MEGALO_TOWER, {"lift": next((d["x"], d["y"]) for d in GEO["MEGALO_TOP"]["doors"] if d["id"] == 301)})
MEGALO_TOWER["landings"] = [[31, 13]]
_add_person(MEGALO_TOWER, *_open_near("MEGALO_TOP", 19, 19), [
    {"text": "Necrozma", "action": "EVENT", "_look": "mon:800", "condition": ["not:" + ULTRA_DONE],
     "event": {"lines": ["(Necrozma floats above the tower, drinking in the last of the light...)",
                         "(It blazes up - Ultra Burst! Ultra Necrozma, the dragon of light!)"], "flag": ULTRA_DONE,
               "battle": {"name": "Ultra Necrozma", "class": "POKEMON", "sprite": "mon:7003", "team": [7003], "levels": [60],
                          "movesets": {"7003": ["PHOTON-GEYSER", "SMART-STRIKE", "POWER-GEM", "DRAGON-PULSE"]},
                          "rewards": {"balls": 0}, "is_boss_battle": True, "no_catch": True,
                          "totem": {"aura": {"ATK": 1, "DEF": 1, "SPA": 1, "SPD": 1, "SPE": 1}},
                          "dialogue": {"player_won": ["(Ultra Necrozma vanishes. Light pours back into the tower and across "
                                                      "the city!)"]}}}}])
_add_person(MEGALO_TOWER, *_open_near("MEGALO_TOP", 20, 15), [
    {"text": "Ultra Recon Squad", "action": "EVENT", "condition": [ULTRA_DONE, "not:al_poipole"],
     "event": {"lines": ["Ultra Recon Squad: The light... it's back! Thank you, from all of Ultra Megalopolis.",
                         "Ultra Recon Squad: Take this Poipole. It wants to see your world.", "{player_name} received a Poipole!"],
               "gift_pokemon": 803, "gift_level": 40, "flag": "al_poipole"}},
    {"text": "Ultra Recon Squad", "action": "EVENT", "condition": ["al_poipole"],
     "event": {"lines": ["Ultra Recon Squad: We'll take you home to the altar."],
               "travel": "ALTAR_SUNNE_MOONE", "land_floor": [1, 23, 58]}}])
MAPS.update({"ALTAR_SUNNE_MOONE": ALTAR_SUNNE_MOONE, "MEGALO_TOWER": MEGALO_TOWER})


# ==================================================================================================== batch 12b (main)
# Mina's trial and Hapu's grand trial, USUM part 26: Mina's houseboat (the Whiscash ship) opens; she battles you and gives
# the Pink Petal, then sends you round Alola's captains for the other six - Ilima at Hau'oli Cemetery, Mallow (Sun) /
# Lana (Moon) at Lush Jungle for two, Kiawe at Wela Volcano Park, Sophocles at Hokulani (a battle on the Sun side), Nanu
# at the Aether House (a battle on the Moon side; Guzma's Grip Claw at the door). Back at the houseboat the Rainbow Flower
# draws out Totem Ribombee (Lv. 55, +2 to every stat; Pelipper, then Blissey): the Fairium Z. Hapu's grand trial on
# Exeggutor Island: the Groundium Z, the Poni stamp - the island challenge done, the League open (al_necrozma_done:
# alola-2's batch 13 starts from it).
MINA_MET, MINA_DONE, HAPU_DONE = "al_mina_battle", "al_mina_trial", "al_hapu_grand"
PETALS = ("al_petal_orange", "al_petal_green", "al_petal_red", "al_petal_yellow", "al_petal_purple")
_KIAWE_S, _ILIMA_S = "sheet:al_kiawe.png", "sheet:al_ilima.png"


def _captain(flag, need, who, look, cls, sprite, team, levels, moves, held, petal_lines, also=()):
    """A captain who battles you for a petal (USUM part 26): the battle, then the petal."""
    return [{"text": who, "action": "EVENT", "_look": look, "condition": list(need) + ["not:" + flag],
             "event": {"lines": ["%s: Mina's trial, huh? A petal's yours - if you can beat me!" % who.split()[-1]],
                       "flag": flag, "also_flags": list(also),
                       "battle": _fight(who, cls, sprite, team, levels, moves, petal_lines[0], balls=4, held=held,
                                        is_boss_battle=True)}},
            _say(who, petal_lines[1], _look=look, condition=[flag])]


# ---- the houseboat: Seafolk's doors 304 / 305 (the Whiscash ship) into Mina's room
_hb = _room("SEAFOLK_ROOM_296", {}, 272, title="Mina's Houseboat")
SEAFOLK_VILLAGE["rooms"]["houseboat"] = _hb
_sd = {d["id"]: (d["x"], d["y"]) for d in GEO["SEAFOLK_VILLAGE"]["doors"]}
for _w in (304, 305):
    _rows_set(SEAFOLK_VILLAGE, [_sd[_w]], "D")
    SEAFOLK_VILLAGE["inside"]["%d,%d" % _sd[_w]] = "houseboat"
_rooms_out(SEAFOLK_VILLAGE, {"houseboat": _sd[304]})
_outs(_hb, "SEAFOLK_ROOM_296", "SEAFOLK_VILLAGE")
_bar(SEAFOLK_VILLAGE, [_sd[304], _sd[305]], ["al_beast_balls"], ["(The houseboat's door is shut. Mina's still painting.)"])
_add_person(_hb, *_open_near("SEAFOLK_ROOM_296", 13, 8), [
    {"text": "Mina", "action": "EVENT", "_look": _MINA, "condition": ["not:" + MINA_MET],
     "event": {"lines": ["Mina: There you are! My trial starts now - with me!"], "flag": MINA_MET,
               "battle": _fight("Captain Mina", "CAPTAIN", "sm_mina.png", [303, 210, 743], [51, 51, 51],
                                {303: ["IRON-HEAD", "PLAY-ROUGH", "SUCKER-PUNCH"], 210: ["STONE-EDGE", "PLAY-ROUGH", "EARTHQUAKE"],
                                 743: ["POLLEN-PUFF", "DAZZLING-GLEAM", "PSYCHIC"]},
                                "Mina: Lovely! Here's the Pink Petal. Now bring me the other captains' petals - all six!",
                                balls=5, held=[None, None, "FAIRIUM_Z"], is_boss_battle=True)}},
    {"text": "Mina", "action": "EVENT", "_look": _MINA, "condition": [MINA_MET] + list(PETALS) + ["not:" + MINA_DONE],
     "event": {"lines": ["Mina: All seven! I'll weave them into a Rainbow Flower... smell that?",
                         "(The flower's scent fills the room - and something huge buzzes in through the window!)"],
               "flag": MINA_DONE,
               "battle": {"name": "Totem Ribombee", "class": "POKEMON", "sprite": "sm_mina.png", "team": [743], "levels": [55],
                          "movesets": {"743": ["BUG-BUZZ", "DRAINING-KISS", "QUIVER-DANCE", "DAZZLING-GLEAM"]},
                          "held": ["OCCA_BERRY"], "rewards": {"balls": 0}, "is_boss_battle": True, "no_catch": True,
                          "totem": {"aura": {"ATK": 2, "DEF": 2, "SPA": 2, "SPD": 2, "SPE": 2},
                                    "ally": {"id": 279, "level": 52, "moves": ["STOCKPILE", "SCALD", "SPIT-UP", "SEED-BOMB"]},
                                    "ally2": {"id": 242, "level": 53, "moves": ["HEAL-PULSE", "LIGHT-SCREEN", "HELPING-HAND",
                                                                                "DAZZLING-GLEAM"]}},
                          "dialogue": {"player_won": ["(Totem Ribombee buzzes away, dusted in pollen.)"]}}}},
    {"text": "Mina", "action": "EVENT", "_look": _MINA, "condition": [MINA_DONE, "not:al_fairium"],
     "event": {"lines": ["Mina: That was the very last trial. Here - the Fairium Z!", "{player_name} received the Fairium Z!",
                         "Mina: Hapu's waiting for you on Exeggutor Island. Her grand trial, at last!"],
               "gift_item": {"FAIRIUM_Z": 1}, "flag": "al_fairium"}},
    _say("Mina", "Mina: Petals, please! Ilima at Hau'oli Cemetery, Mallow at Lush Jungle (Lana's with her), Kiawe at Wela, "
         "Sophocles at Hokulani, and Nanu at the Aether House.", _look=_MINA, condition=[MINA_MET, "not:" + MINA_DONE, SIDE_SUN]),
    _say("Mina", "Mina: Petals, please! Ilima at Hau'oli Cemetery, Lana at Lush Jungle (Mallow's with her), Kiawe at Wela, "
         "Sophocles at Hokulani, and Nanu at the Aether House.", _look=_MINA, condition=[MINA_MET, "not:" + MINA_DONE, _SIDE_MOON]),
    _say("Mina", "Mina: Exeggutor Island - the chief's boat will take you.", _look=_MINA, condition=["al_fairium"])])

# ---- the captains' petals
_add_person(HAUOLI_CEMETERY, *_open_near("HAUOLI_CEMETERY", 20, 20), _captain(
    "al_petal_orange", [MINA_MET], "Captain Ilima", _ILIMA_S, "CAPTAIN", "sm_ilima.png", [735, 235, 775], [51, 51, 51],
    {735: ["CRUNCH", "HYPER-FANG", "SUPER-FANG"], 235: ["EXTREME-SPEED", "FLAMETHROWER", "SURF", "ENERGY-BALL"],
     775: ["SUCKER-PUNCH", "WOOD-HAMMER", "SLAM"]}, [None, None, "NORMALIUM_Z"],
    ["Ilima: Splendid! The Orange Petal is yours.", "Ilima: Give my best to Mina!"]))
for _s, _who, _look, _team, _mv, _z in (
        (SIDE_SUN, "Captain Mallow", _MALLOW, [709, 756, 763], {709: ["HORN-LEECH", "SHADOW-CLAW", "LEECH-SEED"],
                                                                756: ["MOONBLAST", "GIGA-DRAIN", "SPORE"],
                                                                763: ["TROP-KICK", "LOW-SWEEP", "U-TURN"]}, "GRASSIUM_Z"),
        (_SIDE_MOON, "Captain Lana", _LANA, [171, 91, 752], {171: ["DISCHARGE", "HYDRO-PUMP", "THUNDER-WAVE"],
                                                            91: ["SPIKE-CANNON", "ICICLE-CRASH", "SPIKES"],
                                                            752: ["LIQUIDATION", "LEECH-LIFE", "CRUNCH"]}, "WATERIUM_Z")):
    _add_person(LUSH_JUNGLE, *_open_near("LUSH_JUNGLE", 30 if _s == SIDE_SUN else 32, 30), [
        dict(o, condition=list(o["condition"]) + [_s]) for o in _captain(
            "al_petal_green", [MINA_MET], _who, _look, "CAPTAIN", "sm_mallow.png" if _s == SIDE_SUN else "sm_lana.png", _team, [51, 51, 51],
            _mv, [None, None, _z], ["%s: You win! The Green Petal - and the Blue one too." % _who.split()[-1],
                                    "%s: Mina's trial is the prettiest one!" % _who.split()[-1]])])
_add_person(WELA_VOLCANO_PARK, *_open_near("WELA_VOLCANO_PARK", 20, 20), _captain(
    "al_petal_red", [MINA_MET], "Captain Kiawe", _KIAWE_S, "CAPTAIN", "sm_kiawe.png", [59, 663, 2018], [51, 51, 51],
    {59: ["CRUNCH", "FLARE-BLITZ", "EXTREME-SPEED"], 663: ["QUICK-ATTACK", "FLAME-CHARGE", "BRAVE-BIRD"],
     2018: ["FLAME-WHEEL", "SHADOW-BONE", "BONEMERANG"]}, [None, None, "FIRIUM_Z"],
    ["Kiawe: Burning bright! The Red Petal is yours.", "Kiawe: Dance on to the next captain!"]))
_add_person(MOUNT_HOKULANI, *_open_near("MOUNT_HOKULANI", 30, 30), [
    dict(o, condition=list(o["condition"]) + [SIDE_SUN]) for o in _captain(
        "al_petal_yellow", [MINA_MET], "Captain Sophocles", "sheet:al_sophocles.png", "CAPTAIN", "sm_sophocles.png", [777, 462, 2014],
        [51, 51, 51], {777: ["SPIKY-SHIELD", "ZING-ZAP", "FELL-STINGER"], 462: ["FLASH-CANNON", "DISCHARGE", "TRI-ATTACK"],
                       2014: ["STONE-EDGE", "THUNDER-PUNCH", "STEAMROLLER"]}, [None, None, "ELECTRIUM_Z"],
        ["Sophocles: Power down... You win. The Yellow Petal!", "Sophocles: Molayne says hi!"])] + [
    {"text": "Captain Sophocles", "action": "EVENT", "_look": "sheet:al_sophocles.png",
     "condition": [MINA_MET, _SIDE_MOON, "not:al_petal_yellow"],
     "event": {"lines": ["Sophocles: Mina's petal? Here, take the Yellow Petal. No battle - I'm still tuning my Togedemaru."],
               "flag": "al_petal_yellow"}}])
_ahs = ALOLA_ROUTE_15["rooms"]["aether_house"]
_add_person(_ahs, *_open_near("AETHER_HOUSE", 10, 7), [
    dict(o, condition=list(o["condition"]) + [_SIDE_MOON]) for o in _captain(
        "al_petal_purple", [MINA_MET], "Kahuna Nanu", _NANU, "KAHUNA", "sm_nanu.png", [302, 359, 2011],
        [52, 52, 53], {302: ["POWER-GEM", "SHADOW-BALL", "DARK-PULSE"], 359: ["NIGHT-SLASH", "PSYCHO-CUT", "SUCKER-PUNCH"],
                       2011: ["POWER-GEM", "FAKE-OUT", "DARK-PULSE"]}, [None, None, "DARKINIUM_Z"],
        ["Nanu: ...Fine. The Purple Petal. Acerola left it with me.", "Nanu: Go on, kid."])] + [
    {"text": "Kahuna Nanu", "action": "EVENT", "_look": _NANU, "condition": [MINA_MET, SIDE_SUN, "not:al_petal_purple"],
     "event": {"lines": ["Nanu: The petal Acerola's supposed to give? Here. The Purple Petal. Don't make me battle."],
               "flag": "al_petal_purple"}},
    _say("Kahuna Nanu", "Nanu: Go on, kid. Mina's waiting.", _look=_NANU, condition=[SIDE_SUN, "al_petal_purple"])])
_add_person(ALOLA_ROUTE_15, *_open_near("ALOLA_ROUTE_15", 118, 66), [
    {"text": "Guzma", "action": "EVENT", "_look": _GUZMA, "condition": [MINA_MET, "not:al_grip_claw"],
     "event": {"lines": ["Guzma: ...Hey. You saved Lusamine. Saved me too, I guess. Take this - don't make it weird.",
                         "{player_name} received a Grip Claw!"], "gift_item": {"GRIP_CLAW": 1}, "flag": "al_grip_claw"}}])

# ---- Hapu's grand trial on Exeggutor Island
_add_person(EXEGGUTOR_ISLAND, *_open_near("EXEGGUTOR_ISLAND", 24, 68), [
    {"text": "Kahuna Hapu", "action": "EVENT", "_look": _HAPU, "condition": ["al_fairium", "not:" + HAPU_DONE],
     "event": {"lines": ["Hapu: You've come. Poni's grand trial - the last of your island challenge. Show me everything!"],
               "flag": HAPU_DONE, "heal": True,
               "battle": _fight("Island Kahuna Hapu", "KAHUNA", "sm_hapu.png", [623, 423, 330, 750],
                                [53, 53, 53, 54], {623: ["HAMMER-ARM", "EARTHQUAKE", "SHADOW-PUNCH", "STEALTH-ROCK"],
                                                   423: ["MUDDY-WATER", "MUD-BOMB", "RECOVER"], 330: ["EARTH-POWER", "DRAGON-BREATH"],
                                                   750: ["HEAVY-SLAM", "EARTHQUAKE", "DOUBLE-KICK", "PAYBACK"]},
                                "Hapu: ...You are the real thing. Well done.", balls=8, held=[None, None, None, "GROUNDIUM_Z"],
                                is_boss_battle=True)}},
    {"text": "Kahuna Hapu", "action": "EVENT", "_look": _HAPU, "condition": [HAPU_DONE, "not:al_groundium"],
     "event": {"lines": ["Hapu: The Groundium Z. And this - the Poni Trial Completion stamp.",
                         "{player_name} received the Groundium Z!",
                         "Hapu stamped your Trainer Passport: the island challenge is complete!",
                         "Hapu: The Pokemon League waits on Mount Lanakila. Tapu Village's stairway is open to you now."],
               "gift_item": {"GROUNDIUM_Z": 1}, "give_badge": "PONI_STAMP", "flag": "al_groundium",
               "also_flags": ["al_necrozma_done"]}},
    _say("Kahuna Hapu", "Hapu: Mount Lanakila. Go and become Alola's first Champion.", _look=_HAPU,
         condition=["al_groundium"])])


# ================================================================================ batch 15 (alola-ahead, 12-01)
# Post-game 2: Episode RR (USUM part 31). After the title: the news on your TV, Lillie at your door - Team Rainbow Rocket
# has taken Aether Paradise. The courtyard (Ultra Moon's zone 337: the castle where the mansion stood) - its grunts, Faba
# beside an Employee (Lillie with you, a multi battle) and then alone; Team Rocket's Castle (zones 338-379): the entrance
# hall (Guzma beside you against two grunts opens the southern wings), the bedroom (Lillie heals you), four wings each a
# chain of its file rooms to a leader from another world - Archie (Kyogre), Maxie (Groudon); then the northern wings,
# Cyrus (Dialga / Palkia by side; the Galactic Key) and Lysandre (Mega Gyarados, Xerneas / Yveltal); Ghetsis through the
# bedroom's mirror (Zekrom / Reshiram); Giovanni at the heart (Mega Mewtwo X / Y). Every team Ultra Moon's own
# (alola_rr_teams.json, from content/um.json: 584-609 / 634-643 grunts, 541 / 580 / 542-543 / 572-573 / 559-560 / 562 /
# 645 leaders, 561 + 544 / 410 Faba, 558 Guzma, 582 Lillie). The wings' puzzles (the warp-panel maze and its side
# rooms, the memory panels, the spin tiles, the Meowth statues) are not built: each wing walks room to room by pads.
_RR = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "alola_rr_teams.json"), encoding="utf-8"))
RR_START, RR_DONE = "al_rr_start", "al_rr_done"
_SUN15 = "world:alola_story:version_sun"
_ROCKET_M, _ROCKET_F = "sheet:g5_rr_grunt_m.png", "sheet:g5_rr_grunt_f.png"   # (Jordan's Gemini sheets, 12-09: dev/builders/gemini_gen5.py)


def _rr(tid, name, cls, sprite, **kw):
    t = _RR[str(tid)]
    b = {"name": name, "class": cls, "sprite": sprite, "team": t["team"], "levels": t["levels"], "movesets": t["movesets"],
         "rewards": {"balls": 3}}
    if t.get("held"):
        b["held"] = t["held"]
    b.update(kw)
    return b


def _rr_fight(flag, look, lines, battle, after, cond=()):
    return [{"text": battle["name"], "action": "EVENT", "_look": look, "condition": [RR_START] + list(cond) + ["not:" + flag],
             "event": {"lines": lines, "flag": flag, "battle": battle}},
            _say(battle["name"], after, _look=look, condition=[RR_START] + list(cond) + [flag])]


def _rr_sided(flag, look, lines, sun, moon, after, cond=()):
    """A leader whose legend is the side's: Ultra Sun's team on the Sun side, Ultra Moon's on the Moon side."""
    a, b = _rr_fight(flag, look, lines, sun, after, list(cond) + [_SUN15])
    c, _d = _rr_fight(flag, look, lines, moon, after, list(cond) + ["not:" + _SUN15])
    return [a, c, _say(sun["name"], after, _look=look, condition=[RR_START] + list(cond) + [flag])]


_GRUNT = lambda tid, f=False: _rr(tid, "Team Rainbow Rocket Grunt", "ROCKET", "rocket_grunt_f.png" if f else "rocket_grunt_m.png")  # noqa: E731
_LILLIE_PARTNER = dict(_rr(582, "Pokemon Trainer Lillie", "PKMN_TRAINER", "sm_lillie.png"), rewards={})
_GUZMA_PARTNER = dict(_rr(558, "Pokemon Trainer Guzma", "PKMN_TRAINER", "sm_guzma.png"), rewards={})

# ---- the start: your TV, Lillie at home
_hh = HAUOLI_OUTSKIRTS["rooms"]["home"]
_add_person(_hh, *_open_near("ALOLA_R1_ROOM_36", 12, 12), [
    {"text": "Lillie", "action": "EVENT", "_look": _LILLIE, "condition": [ALOLA_CHAMP, "not:" + RR_START],
     "event": {"lines": ["(The TV news: a team called Team Rainbow Rocket has taken over Aether Paradise!)",
                         "Lillie: {player_name}! They've got Mother - and they've turned our home into a castle.",
                         "Lillie: I'm a Trainer now too. Please - come with me, and I'll heal your Pokemon whenever you need."],
               "flag": RR_START, "travel": "ROCKET_CASTLE"}}])

# ---- the castle's rooms
_CHAINS = {"a": [340, 342, 343, 344, 345, 341, 346], "b": [347, 349, 350, 351, 348, 356],
           "c": [367, 369, 370, 371, 368, 372], "d": [373, 375, 376, 377, 374, 378]}
_LEADER_ROOM = {"a": "a6", "b": "b5", "c": "c5", "d": "d5"}
_RRR = {"hall": _room("CASTLE_338", {}, 337, {302: "bedroom", 303: "a0", 304: "b0", 305: "d0", 306: "c0"},
                      title="Entrance Hall"),
        "bedroom": _room("CASTLE_339", {}, None, {301: "hall"}, title="Bedroom", parts=True),
        "giovanni": _room("CASTLE_379", {}, None, title="Castle Heart", parts=True)}
for _w, _zs in _CHAINS.items():
    for _i, _z in enumerate(_zs):
        _lk = {}
        for d in GEO["CASTLE_%d" % _z]["doors"]:
            if d.get("dest") == 338:
                _lk[d["id"]] = "hall"
            elif d.get("dest") in _zs:
                _lk[d["id"]] = "%s%d" % (_w, _zs.index(d["dest"]))
        _RRR["%s%d" % (_w, _i)] = _room("CASTLE_%d" % _z, {}, None, _lk, parts=True,
                                       title={"a": "East Wing", "b": "West Wing", "c": "Northwest Wing", "d": "Northeast Wing"}[_w])


def _ends(key):
    """A room's two ends: the lowest open tile (the way you came in) and the highest (on)."""
    cells = [(x, y) for y, r in enumerate(GEO[key]["rows"]) for x, c in enumerate(r) if c in '."s']
    lo = max(cells, key=lambda t: (t[1], -abs(t[0] - 9)))
    hi = min(cells, key=lambda t: (t[1], abs(t[0] - 9)))
    return lo, hi


def _pad15(r, at, to_room, to_xy):
    r["art"][at[1]] = r["art"][at[1]][:at[0]] + "1" + r["art"][at[1]][at[0] + 1:]
    r.setdefault("links", {})["%d,%d" % at] = [to_room, to_xy[0], to_xy[1]]


for _w, _zs in _CHAINS.items():   # (the pads between rooms the file joins by script: the far end on, the near end back)
    for _i in range(len(_zs) - 1):
        a, b = "%s%d" % (_w, _i), "%s%d" % (_w, _i + 1)
        ka, kb = "CASTLE_%d" % _zs[_i], "CASTLE_%d" % _zs[_i + 1]
        if any(v == "ROOM:" + b for v in _RRR[a]["exits"].values()):   # (joined by the file's own door: the antechamber's)
            continue
        (alo, ahi), (blo, bhi) = _ends(ka), _ends(kb)
        _blo_in = _open_near(kb, blo[0], blo[1] - 1)
        _ahi_in = _open_near(ka, ahi[0], ahi[1] + 1)
        _pad15(_RRR[a], ahi, b, _blo_in)
        if _i + 1 < len(_zs) - 1 or True:
            _pad15(_RRR[b], blo, a, _ahi_in)

# ---- the grunts in the wings: two a room, Ultra Moon's own (in order)
_GR = [t for t in list(range(588, 610)) + list(range(634, 644))]
_gi = 0
for _w, _zs in _CHAINS.items():
    for _i, _z in enumerate(_zs[1:-2], 1):
        for _k in range(2):
            if _gi >= len(_GR):
                break
            cells = sorted((x, y) for y, r in enumerate(_RRR["%s%d" % (_w, _i)]["art"]) for x, c in enumerate(r) if c in '."s')
            _x, _y = cells[(_k + 1) * len(cells) // 3]
            _add_person(_RRR["%s%d" % (_w, _i)], _x, _y, _rr_fight(
                "al_rr_g%d" % _GR[_gi], _ROCKET_F if _gi % 2 else _ROCKET_M, ["Grunt: Intruder! For the boss - and for Team Rainbow Rocket!"],
                _GRUNT(_GR[_gi], _gi % 2), "Grunt: ...The boss's guests from other worlds will finish you."))
            _gi += 1

# ---- the leaders
_LEAD = {
    "a": ("al_rr_archie", "sheet:g5_rr_archie.png",
          ["Archie: In my world I flooded everything with Kyogre's power - the perfect world for Pokemon of the sea! Shall I show you?"],
          _rr(541, "Team Aqua Archie", "AQUA_LEADER", "archie.png", is_boss_battle=True), None, "Archie: Bwahaha... another world, another loss."),
    "b": ("al_rr_maxie", "sheet:g5_rr_maxie.png",
          ["Maxie: With Groudon I expanded the land of my world. An ideal world... and still, here I am. Come."],
          _rr(580, "Team Magma Maxie", "MAGMA_LEADER", "maxie.png", is_boss_battle=True), None, "Maxie: Fuhahaha... remarkable."),
    "c": ("al_rr_cyrus", "sheet:g5_rr_cyrus.png",
          ["Cyrus: I erased spirit from my world with the power of time and space. You will be erased the same way."],
          _rr(542, "Team Galactic Cyrus", "GALACTIC_BOSS", "cyrus.png", is_boss_battle=True),
          _rr(543, "Team Galactic Cyrus", "GALACTIC_BOSS", "cyrus.png", is_boss_battle=True), "Cyrus: ...Take the Galactic Key. It means nothing to me now."),
    "d": ("al_rr_lysandre", "sheet:g5_rr_lysandre.png",
          ["Lysandre: Two buttons. One fires the ultimate weapon. Choose - it changes nothing. The weapon wakes either way!"],
          _rr(572, "Team Flare Lysandre", "FLARE_BOSS", "lysandre.png", is_boss_battle=True),
          _rr(573, "Team Flare Lysandre", "FLARE_BOSS", "lysandre.png", is_boss_battle=True), "Lysandre: ...Press the other button. Stop it."),
}
for _w, (_f, _look, _lines, _sun, _moon, _after) in _LEAD.items():
    _r = _RRR[_LEADER_ROOM[_w]]
    _gk = "CASTLE_%d" % _CHAINS[_w][-1]
    _lp = next((p for p in GEO[_gk]["people"] if p["n"] == 1), {"x": 9, "y": 7})
    _opt = _rr_sided(_f, _look, _lines, _sun, _moon, _after) if _moon else _rr_fight(_f, _look, _lines, _sun, _after)
    if _w == "c":
        for o in _opt:
            if "event" in o:
                o["event"]["gift_item"] = {"GALACTIC_KEY": 1}
    _add_person(_r, *_open_near(_gk, _lp["x"], _lp["y"]), _opt)
    _back = _open_near(_gk, _lp["x"], _lp["y"] + 3)   # (the warp panel home, lit once the leader's beaten)
    _hx, _hy = _open_near("CASTLE_338", 10, 9)
    _pad15(_r, _back, "hall", (_hx, _hy))
    _bar(_r, [_back], [_f], ["(A warp panel, dark for now.)"])

# ---- the hall: Guzma's multi battle, the wings' gates; the bedroom: Lillie, Ghetsis, the way to the heart
_hall = _RRR["hall"]
_hall_d = {d["id"]: (d["x"], d["y"]) for d in GEO["CASTLE_338"]["doors"]}
_add_person(_hall, *_open_near("CASTLE_338", 12, 7), _rr_fight(
    "al_rr_guzma", _ROCKET_M, ["Grunts: Two on two - and the girl can't help you in here!",
                               "Guzma: Heh. Then I'll even it up. Big bad Guzma's on your side this time!"],
    dict(_GRUNT(595), battle_options={"double": True, "partner": _GUZMA_PARTNER, "second_trainer": _GRUNT(586, True)}),
    "Guzma: Go on. I'll keep anyone else off your back."))
_bar(_hall, [_hall_d[303], _hall_d[304]], ["al_rr_guzma"], ["(Grunts block the gate.)"])
_bar(_hall, [_hall_d[305], _hall_d[306]], ["al_rr_archie", "al_rr_maxie"],
     ["(The northern gate is sealed. Two switches somewhere in the southern wings must open it.)"])
_bed = _RRR["bedroom"]
_add_person(_bed, *_open_near("CASTLE_339", 7, 9), [{"text": "Lillie", "action": "HEAL", "_look": _LILLIE}])
_add_person(_bed, *_open_near("CASTLE_339", 9, 6), _rr_sided(
    "al_rr_ghetsis", "sheet:g5_rr_ghetsis.png",   # (Jordan's Gemini sheet in Ultra Moon's robe, 12-09; Unova keeps Black 2's own)
    ["Ghetsis: I came through this mirror to crown your Team Rainbow Rocket's boss king of everything. You will not stop me!"],
    _rr(559, "Team Plasma Ghetsis", "PLASMA_BOSS", "b2_ghetsis.png", is_boss_battle=True),
    _rr(560, "Team Plasma Ghetsis", "PLASMA_BOSS", "b2_ghetsis.png", is_boss_battle=True),
    "Colress: I despise every version of him I've met. Off home he goes - my machine will see to it. The way on is open.",
    cond=["al_rr_cyrus", "al_rr_lysandre"]))
_mir = _open_near("CASTLE_339", 9, 3)
_gx, _gy = _open_near("CASTLE_379", 23, 26)
_pad15(_bed, _mir, "giovanni", (_gx, _gy))
_bar(_bed, [_mir], ["al_rr_ghetsis"], ["(The mirror's warp panel won't light.)"])
_pad15(_RRR["giovanni"], _open_near("CASTLE_379", 23, 28), "bedroom", _open_near("CASTLE_339", 9, 5))
_gv = _rr_sided(RR_DONE, "sheet:g5_rr_giovanni.png",
                ["Giovanni: Team Rainbow Rocket will take Aether's science and command an army of Ultra Beasts across every world.",
                 "Giovanni: The woman will serve me - once I'm done with you."],
                _rr(562, "Team Rainbow Rocket Giovanni", "ROCKET_BOSS", "leader_giovanni.png", is_boss_battle=True, rewards={"balls": 10}),
                _rr(645, "Team Rainbow Rocket Giovanni", "ROCKET_BOSS", "leader_giovanni.png", is_boss_battle=True, rewards={"balls": 10}),
                "Wicke: Thank you - Lusamine's safe. Team Rainbow Rocket left these behind.")
for o in _gv:
    if "event" in o:
        o["event"]["gift_item"] = {"BIG_NUGGET": 55}
        o["event"]["lines"] = o["event"]["lines"]
_add_person(_RRR["giovanni"], *_open_near("CASTLE_379", 21, 17), _gv)
_RRR["giovanni"]["scenes"] = [{"trigger": "enter", "condition": [RR_DONE, "not:al_rr_end"], "flag": "al_rr_end", "cast": [], "call": [
    "Giovanni: ...Team Rainbow Rocket carries on without me. Until another world, Champion.",
    "(The Colress Machine hums. The castle melts back into Lusamine's mansion; everyone pulled from other worlds goes home.)",
    "Lusamine: Faba... you are demoted. To intern.",
    "Wicke: 55 Big Nuggets, for all your trouble!"], "event": {"travel": "AETHER_PARADISE"}}]

# ---- the courtyard (zone 337): grunts, Faba twice, the castle's door
ROCKET_CASTLE = route("CASTLE_COURT", {}, exits={302: ("e", "AETHER_PARADISE"), 303: ("f", "AETHER_PARADISE")},
                      doors={301: ("house", "hall")}, rooms=_RRR, parts=True)
_rooms_out(ROCKET_CASTLE, {r: tuple(int(v) for v in xy.split(",")) for xy, r in ROCKET_CASTLE["inside"].items()})
for _i, (_tid, _xy) in enumerate(zip((584, 585, 586, 587), ((55, 95), (71, 90), (56, 75), (70, 70)))):
    _add_person(ROCKET_CASTLE, *_open_near("CASTLE_COURT", *_xy), _rr_fight(
        "al_rr_court%d" % _i, _ROCKET_F if _i % 2 else _ROCKET_M, ["Grunt: Team Rainbow Rocket runs Aether now! Scram!"],
        _GRUNT(_tid, _i % 2), "Grunt: The castle's the boss's - you'll never get in."))
_add_person(ROCKET_CASTLE, *_open_near("CASTLE_COURT", 61, 55), [{"text": "Lillie", "action": "HEAL", "_look": _LILLIE,
                                                                  "condition": [RR_START]}])
_COURT4 = ["al_rr_court%d" % i for i in range(4)]
_add_person(ROCKET_CASTLE, *_open_near("CASTLE_COURT", 63, 30), _rr_fight(
    "al_rr_faba1", _FABA, ["Faba: The Foundation abandoned me - Team Rainbow Rocket did not! You and the girl? Then my partner and I!"],
    dict(_rr(561, "Aether Branch Chief Faba", "AETHER_BRANCH_CHIEF", "faba.png", is_boss_battle=True),
         battle_options={"double": True, "partner": _LILLIE_PARTNER,
                         "second_trainer": _rr(544, "Aether Foundation Employee", "AETHER_EMPLOYEE", "sm_aetheremployee.png")}),
    "Faba: Not over! Not over yet!", cond=_COURT4))
_add_person(ROCKET_CASTLE, *_open_near("CASTLE_COURT", 66, 28), _rr_fight(
    "al_rr_faba2", _FABA, ["Faba: Again! Just you and me - the great Faba!"],
    _rr(410, "Aether Foundation Faba", "AETHER", "faba.png", is_boss_battle=True),
    "Faba: Fine... go in. The boss brought people from other worlds. You'll see.", cond=_COURT4 + ["al_rr_faba1"]))
_cd = next(d for d in GEO["CASTLE_COURT"]["doors"] if d["id"] == 301)
_bar(ROCKET_CASTLE, [(_cd["x"], _cd["y"])], ["al_rr_faba2"], ["(Faba stands in the way of the castle's door.)"])
MAPS["ROCKET_CASTLE"] = ROCKET_CASTLE
# The way back in (12-15): the courtyard's ways out lead to Aether Paradise, whose halls stay the Foundation's own, so
# Lillie waits on the docks (the ferry lands there) and takes you back up till Giovanni is beaten.
_add_person(AETHER_PARADISE, 41, 52, [
    {"text": "Lillie", "action": "EVENT", "_look": _LILLIE, "condition": [RR_START, "not:" + RR_DONE],
     "event": {"lines": ["Lillie: Team Rainbow Rocket is still up there. Let's go back to the castle!"], "travel": "ROCKET_CASTLE"}}])

# ================================================================================ batch 16a (alola-ahead, 12-01)
# Side content, part a (questions/ALOLA.md 6; USUM parts 7, 13, 19, 22, 34): Pikachu Valley off Route 4; the Kantonian
# Gym behind Malie City's door 306 (Ultra Moon's own trainers, alola_side_teams.json: 547-550 + the Leader 555 then
# Ryuki 630; after the title their rematch teams 551-554 / 556 / 583); Mantine Surf's last two courses (Ula'ula Beach ->
# Poni Beach, Poni Beach -> Big Wave Beach) and the Surf Spot's Comet Shard; Ula'ula Beach's BP tent; Seafolk Village's
# Aerodactyl, the Shellos trade, the Z-Noodles and the Center's two tutors; Route 15's Sandygast boy (Moon side) and
# Route 14's sand girl. (The Battle Agency: Royal Avenue's counter, src/world/frontier.py "agency".)
_KG_TEAMS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "alola_side_teams.json"), encoding="utf-8"))
_SUN16 = "world:alola_story:version_sun"


def _k16(tid, name, cls, sprite, **kw):
    t = _KG_TEAMS[str(tid)]
    b = {"name": name, "class": cls, "sprite": sprite, "team": t["team"], "levels": t["levels"], "rewards": {"balls": 2},
         "movesets": t["movesets"]}
    if t.get("held"):
        b["held"] = t["held"]
    b.update(kw)
    return b


def _art_near(m, x, y):
    """The nearest open tile of a built map (or room) to (x, y), not someone's."""
    return min(((a, b) for b, r in enumerate(m["art"]) for a, c in enumerate(r) if c in '."s'),
               key=lambda t: (abs(t[0] - x) + abs(t[1] - y), t[1], t[0]))


# ---- Pikachu Valley (zone 157): in from Route 4's top edge
PIKACHU_VALLEY = route("PIKACHU_VALLEY", {}, exits={301: ("e", "ALOLA_ROUTE_4")})
_add_person(PIKACHU_VALLEY, *_art_near(PIKACHU_VALLEY, 24, 33), [
    {"text": "Trial Guide", "action": "EVENT", "_look": "sheet:kx_ace_f.png", "condition": ["not:al_pikachu_quiz"],
     "event": {"lines": ["Guide: A Pikachu quiz! Answer them all and the Pikachu Cap is yours."],
               "quiz": [{"q": "Which type is Pikachu?", "options": ["Electric", "Fairy", "Normal"], "right": 0},
                        {"q": "What does Pikachu evolve from?", "options": ["Pichu", "Plusle", "Togedemaru"], "right": 0},
                        {"q": "Which stone evolves Pikachu?", "options": ["Thunder Stone", "Moon Stone", "Fire Stone"],
                         "right": 0}],   # (answers by their place in the list, as _run_quiz reads them: the words never matched - card 19)
               "must_be_right": True, "quiz_flag": "al_pikachu_quiz", "after": ["Guide: All right! Talk to me again for your prize."]}},
    {"text": "Trial Guide", "action": "EVENT", "_look": "sheet:kx_ace_f.png", "condition": ["al_pikachu_quiz", "not:al_pikachu_cap"],
     "event": {"lines": ["Guide: The Pikachu Cap - and a capped Pikachu wants to travel with you!",
                         "Guide: Seven of them came, each in a different cap. Which one will you take?"],
               "choose": {"flag": "al_pikachu_cap_form", "ask": "WHICH CAP?", "pokemon": True, "level": 21, "held": "PRETTY_WING",
                          "no_shiny": True, "items": {"PIKACHU_CAP": 1},
                          "choices": [{"text": n + " Cap", "value": 7045 + i} for i, n in enumerate(
                              ("Original", "Hoenn", "Sinnoh", "Unova", "Kalos", "Alola", "Partner"))],
                          "cancel": ["Guide: Take your time - they're not going anywhere."],
                          "done": ["{player_name} received the Pikachu Cap too!"]},
               "flag": "al_pikachu_cap"}},   # (12-09: USUM's seven cap Pikachu, forms 7045-7051; one to pick, never shiny)
    _say("Trial Guide", "Guide: Show the Pikachu over there your capped Pikachu - she has something for you.",
         _look="sheet:kx_ace_f.png", condition=["al_pikachu_cap"])])
_add_person(PIKACHU_VALLEY, *_art_near(PIKACHU_VALLEY, 22, 34), [
    {"text": "Pikachu", "action": "EVENT", "_look": "mon:25", "condition": ["al_pikachu_cap", "not:al_pikashunium"],
     "event": {"lines": ["Pika pika! (It sees your capped Pikachu and brings you something shiny.)",
                         "{player_name} received the Pikashunium Z!"], "gift_item": {"PIKASHUNIUM_Z": 1}, "flag": "al_pikashunium"}},
    _say("Pikachu", "Pika! (It's playing happily.)", _look="mon:25")])
_add_person(PIKACHU_VALLEY, *_art_near(PIKACHU_VALLEY, 35, 31), _say(
    "Trial Guide", "Guide: Every time someone opens the trailer, Pikachu pour out! I've counted over 900 of them.",
    _look="sheet:kx_ace_m.png"))
_items(PIKACHU_VALLEY, "PIKACHU_VALLEY", "pikachu_valley")
_r4x = min((x for x, c in enumerate(ALOLA_ROUTE_4["art"][0]) if c in '."s'), key=lambda x: abs(x - 7))
ALOLA_ROUTE_4["art"][0] = ALOLA_ROUTE_4["art"][0][:_r4x] + "g" + ALOLA_ROUTE_4["art"][0][_r4x + 1:]
ALOLA_ROUTE_4["exits"]["g"] = "PIKACHU_VALLEY"   # (Route 4's warp 303 sits a row past its crop: the top edge's nearest tile)

# ---- the Kantonian Gym (zone 247): Malie City's door 306
_KG = _room("KANTONIAN_GYM", {}, 174, title="Kantonian Gym")
_kgp = {p["n"]: (p["x"], p["y"]) for p in GEO["KANTONIAN_GYM"]["people"]}
_KG4, _KG4b = [], []
for _n, (_nm, _t1, _t2) in zip((1, 2, 5, 6), (("Adrian", 547, 551), ("Blair", 548, 552), ("Lee", 549, 553), ("Dallas", 550, 554))):
    _f1, _f2 = "al_kg_" + _nm.lower(), "al_kg2_" + _nm.lower()
    _KG4.append(_f1)
    _KG4b.append(_f2)
    _add_person(_KG, *_art_near(_KG, *_kgp[_n]), [
        {"text": "Kantonian Gym " + _nm, "action": "EVENT", "_look": "sheet:kx_ace_f.png", "condition": ["not:" + _f1],
         "event": {"lines": ["%s: Welcome to the Kantonian Gym! A Kanto-style Gym battle - ready?" % _nm], "flag": _f1,
                   "battle": _k16(_t1, "Kantonian Gym " + _nm, "KANTONIAN_GYM", "sm_acetrainerf_gen7.png")}},
        {"text": "Kantonian Gym " + _nm, "action": "EVENT", "_look": "sheet:kx_ace_f.png", "condition": [ALOLA_CHAMP, _f1, "not:" + _f2],
         "event": {"lines": ["%s: We've trained hard since then. Again!" % _nm], "flag": _f2,
                   "battle": _k16(_t2, "Kantonian Gym " + _nm, "KANTONIAN_GYM", "sm_acetrainerf_gen7.png")}},
        _say("Kantonian Gym " + _nm, "%s: The Leader's at the back. Good luck!" % _nm, _look="sheet:kx_ace_f.png", condition=[_f1])])
_add_person(_KG, *_art_near(_KG, *_kgp[7]), [
    {"text": "Kantonian Gym Leader", "action": "EVENT", "_look": "sheet:kx_blackbelt.png", "condition": _KG4 + ["not:al_kg_leader"],
     "event": {"lines": ["Leader: You beat all four? Then face the Kantonian Gym's Leader!"], "flag": "al_kg_leader",
               "battle": _k16(555, "Kantonian Gym Leader", "KANTONIAN_GYM", "sm_blackbelt_gen7.png", is_boss_battle=True)}},
    {"text": "Kantonian Gym Leader", "action": "EVENT", "_look": "sheet:kx_blackbelt.png",
     "condition": [ALOLA_CHAMP, "al_kg_leader"] + _KG4b + ["not:al_kg2_leader"],
     "event": {"lines": ["Leader: The Champion! My Machamp's been waiting."], "flag": "al_kg2_leader",
               "battle": _k16(556, "Kantonian Gym Leader", "KANTONIAN_GYM", "sm_blackbelt_gen7.png", is_boss_battle=True)}},
    _say("Kantonian Gym Leader", "Leader: Beat my four Trainers first!", _look="sheet:kx_blackbelt.png")])
_add_person(_KG, *_art_near(_KG, *_kgp[4]), [
    {"text": "Ryuki", "action": "EVENT", "_look": "sheet:g5_ryuki.png", "condition": ["al_kg_leader", "not:al_ryuki1"],
     "event": {"lines": ["Ryuki: The dragon rocker Ryuki's in the house! You beat the Leader? Rock with me!"], "flag": "al_ryuki1",
               "battle": _k16(630, "Pokemon Trainer Ryuki", "PKMN_TRAINER", "ryuki.png", is_boss_battle=True)}},
    {"text": "Ryuki", "action": "EVENT", "_look": "sheet:g5_ryuki.png", "condition": [ALOLA_CHAMP, "al_kg2_leader", "not:al_ryuki2"],
     "event": {"lines": ["Ryuki: The Champion at my Gym? This'll be the loudest battle ever!"], "flag": "al_ryuki2",
               "battle": _k16(583, "Pokemon Trainer Ryuki", "PKMN_TRAINER", "ryuki.png", is_boss_battle=True)}},
    _say("Ryuki", "Ryuki: Kanto's Gyms rock! Beat the Leader and I'm next.", _look="sheet:g5_ryuki.png")])
MALIE_CITY["rooms"]["kantonian_gym"] = _KG
_kgd = next(d for d in GEO["MALIE_CITY"]["doors"] if d["id"] == 306)
MALIE_CITY["art"][_kgd["y"]] = MALIE_CITY["art"][_kgd["y"]][:_kgd["x"]] + "D" + MALIE_CITY["art"][_kgd["y"]][_kgd["x"] + 1:]
MALIE_CITY["inside"]["%d,%d" % (_kgd["x"], _kgd["y"])] = "kantonian_gym"
_rooms_out(MALIE_CITY, {"kantonian_gym": (_kgd["x"], _kgd["y"])})

# ---- Mantine Surf: Ula'ula Beach -> Poni Beach (course 3), Poni Beach -> Big Wave Beach (course 4); the Surf Spot
_ub = next(((p["x"], p["y"]) for p in GEO["ULAULA_BEACH"]["people"] if p["n"] == 3), (19, 29))
_add_person(ULAULA_BEACH, *_art_near(ULAULA_BEACH, _ub[0], _ub[1] + 1), [
    {"text": "Mantine Surf attendant", "action": "EVENT", "_look": _SURF, "condition": ["al_darkinium"],
     "event": {"lines": ["Attendant: The course to Poni Island! Ride the waves and land those tricks!"],
               "minigame": "mantine_surf", "course": 3, "travel": "PONI_WILDS"}},
    _say("Mantine Surf attendant", "Attendant: The course to Poni opens after Ula'ula's grand trial!", _look=_SURF)])
_add_person(ULAULA_BEACH, *_art_near(ULAULA_BEACH, 31, 23), [
    {"text": "Surf Spot", "action": "EVENT", "_look": "sheet:kx_swimmer_m.png",
     "condition": ["world:alola_side:surf_top", "not:al_surf_comet"],
     "event": {"lines": ["Surf Spot: Top of the scoreboard! Here's your prize.", "{player_name} received a Comet Shard!"],
               "gift_item": {"COMET_SHARD": 1}, "flag": "al_surf_comet"}},
    _say("Surf Spot", "Surf Spot: Score 3,000 on any course to top the board - the prize is a Comet Shard!",
         _look="sheet:kx_swimmer_m.png")])
_add_person(PONI_WILDS, *_art_near(PONI_WILDS, 30, 51), {
    "text": "Mantine Surf attendant", "action": "EVENT", "_look": _SURF,
    "event": {"lines": ["Attendant: The course back to Big Wave Beach on Melemele - the longest one!"],
              "minigame": "mantine_surf", "course": 4, "travel": "BIG_WAVE_BEACH"}})
# ---- Ula'ula Beach's BP tent (USUM: moves for Battle Points; our tutors sell their TMs - for BP here)
_add_person(ULAULA_BEACH, *_art_near(ULAULA_BEACH, 39, 12), {
    "text": "BP tent", "action": "EVENT", "_look": "sheet:kx_clerk.png",
    "event": {"lines": ["Tent: Moves for Battle Points! Pick one."],
              "tutor": {"choices": ["SUPERPOWER", "IRON-HEAD", "ZEN-HEADBUTT", "DRILL-RUN", "HYPER-VOICE", "STEALTH-ROCK"],
                        "bp": 16, "price": "tm"}}})

# ---- Seafolk Village: the Huntail ship's Aerodactyl, the Veteran's Shellos, the Z-Noodles, the Center's tutors
_sv = SEAFOLK_VILLAGE["rooms"]
_add_person(_sv["huntail"], *_art_near(_sv["huntail"], 6, 6), [
    {"text": "Ace Trainer", "action": "EVENT", "_look": "sheet:kx_ace_m.png", "condition": ["not:al_seafolk_aero"],
     "event": {"lines": ["Ace Trainer: This Aerodactyl was revived from Old Amber. Would you take it travelling?",
                         "{player_name} received an Aerodactyl!"], "gift_pokemon": 142, "gift_level": 40, "flag": "al_seafolk_aero"}},
    _say("Ace Trainer", "Ace Trainer: Aerodactyl loves the sky over Poni.", _look="sheet:kx_ace_m.png")])
_add_person(SEAFOLK_VILLAGE, *_art_near(SEAFOLK_VILLAGE, 60, 20), [
    {"text": "Veteran", "action": "EVENT", "_look": "sheet:kx_veteran_f.png", "condition": ["not:al_seafolk_shellos"],
     "event": {"requires": ["party_has:422"], "fail": ["Veteran: My Shellos is from the West Sea. Bring me a Shellos and we'll swap!"],
               "lines": ["Veteran: A Shellos! Shall we swap? Mine's from the West Sea."],
               "trade": {"want": 422, "give": 422, "nickname": "Westy"}, "flag": "al_seafolk_shellos"}},
    _say("Veteran", "Veteran: Look after my West Sea Shellos!", _look="sheet:kx_veteran_f.png", condition=["al_seafolk_shellos"])])
_add_person(_sv["restaurant"], *_art_near(_sv["restaurant"], 8, 6), {
    "text": "Z-Noodles", "action": "EVENT", "_look": "sheet:kx_clerk.png",
    "event": {"lines": ["Chef: A bowl of Z-Noodles! Every bowl comes with a Heart Scale.", "{player_name} received a Heart Scale!"],
              "pay": 500, "gift_item": {"HEART_SCALE": 1}}})
_add_person(_sv["center"], *_art_near(_sv["center"], 4, 6), [
    {"text": "Draco Meteor tutor", "action": "EVENT", "_look": "sheet:kx_veteran_m.png",
     "event": {"lines": ["Tutor: Draco Meteor - the ultimate Dragon move, for a Dragon-type that loves you."],
               "tutor": {"choices": ["DRACO-METEOR"], "min_friend": 255, "price": "tm"}}}])
_add_person(_sv["center"], *_art_near(_sv["center"], 12, 6), [
    {"text": "Dragon Ascent tutor", "action": "EVENT", "_look": "sheet:kx_veteran_f.png",
     "event": {"lines": ["Tutor: Dragon Ascent... only Rayquaza can learn it. Have you one with you?"],
               "tutor": {"choices": ["DRAGON-ASCENT"], "price": "tm"}}}])

# ---- Route 15's Sandygast boy (Ultra Moon: the Moon side) and Route 14's sand girl
_add_person(ALOLA_ROUTE_15, *_art_near(ALOLA_ROUTE_15, 40, 8), [
    {"text": "Boy", "action": "EVENT", "_look": "sheet:kx_youngster.png", "condition": ["not:" + _SUN16, "not:al_r15_sandygast"],
     "event": {"lines": ["Boy: Help me build my sandcastle? ...H-hey! The sand's moving!", "The sandcastle was a Sandygast!"],
               "flag": "al_r15_sandygast", "battle": {"name": "Sandygast", "class": "WILD", "sprite": "sm_youngster_gen7.png",
                                                      "team": [769], "levels": [30], "rewards": {"balls": 2}}}},
    _say("Boy", "Boy: Building sandcastles is fun!", _look="sheet:kx_youngster.png")])
_add_person(ALOLA_ROUTE_14, *_art_near(ALOLA_ROUTE_14, 20, 20), [
    {"text": "Girl", "action": "EVENT", "_look": "sheet:kx_lass.png", "condition": ["not:al_r14_sand"],
     "event": {"requires": ["party_has:769"], "fail": ["Girl: My Sandygast wants good sand. Bring a Sandygast and help me find some!"],
               "lines": ["Girl: Your Sandygast found the perfect sand! Thank you!", "{player_name} received Stardust!"],
               "gift_item": {"STARDUST": 1}, "flag": "al_r14_sand"}},
    _say("Girl", "Girl: This sand's just right.", _look="sheet:kx_lass.png")])

# ---- the Battle Agency (Festival Plaza's, left out: questions 6 - it stands as Royal Avenue's counter)
_add_person(ROYAL_AVENUE, *_art_near(ROYAL_AVENUE, 40, 30), {
    "text": "Battle Agency", "action": "FRONTIER", "facility": "agency", "_look": "sheet:kx_clerk.png"})
MAPS["PIKACHU_VALLEY"] = PIKACHU_VALLEY

# ================================================================================ batch 16b (alola-ahead, 12-01)
# Side content, part b. (1) Sun and Moon's seven Totems as rematches in their dens after the title (questions/ALOLA.md 5;
# Bulbapedia's SM walkthrough: their own levels, auras and allies - SM's Gumshoos / Raticate by side, Wishiwashi, Salazzle,
# Lurantis, Vikavolt, Mimikyu, Kommo-o). (2) Totem Stickers: Ultra Moon's own 98 (placed model 39, alola_stickers.json),
# each picked up where the file puts it on the walked map that holds it; Samson Oak on Heahea Beach trades them for
# Totem-sized Pokemon (USUM part 7: 20 / 40 / 50 / 70 / 80 / 100). (3) Zygarde Cells: the place-by-place list from Jordan's
# saved Bulbapedia pages (Sun and Moon's 81 Cells + 5 Cores - USUM's own list isn't in them), so many on each walked map,
# spread over its ground (the pages say where in words); Dexio and Sina at Route 16's Aether Base after you catch
# Zygarde in Resolution Cave (Ultra Moon 623: Dexio's battle; Zygarde 10% Forme, the Zygarde Cube, 40 Cells), and the
# Cube's Zygarde for 50 / 100 Cells.
_SUN16b = "world:alola_story:version_sun"


def _totem(name, sp, lv, aura, ally, ally_lv, sprite="trialguide.png"):
    return {"name": "Totem " + name, "class": "POKEMON", "sprite": sprite, "team": [sp], "levels": [lv], "is_boss_battle": True,
            "rewards": {"balls": 3}, "totem": {"aura": aura, "ally": {"id": ally, "level": ally_lv}}}


_ALL1 = {"ATK": 1, "DEF": 1, "SPA": 1, "SPD": 1, "SPE": 1}
_SM_TOTEMS = [   # (map, room, flag, battle(s) - by side where SM had two)
    ("VERDANT_CAVERN", "den", "al_smt_gumshoos", [(_SUN16b, _totem("Gumshoos", 735, 12, {"DEF": 1}, 734, 10)),
                                                  ("not:" + _SUN16b, _totem("Raticate", 2002, 12, {"DEF": 1}, 2001, 10))]),
    ("BROOKLET_HILL", "den", "al_smt_wishiwashi", [(None, _totem("Wishiwashi", 746, 20, {"DEF": 1}, 746, 18))]),
    ("WELA_VOLCANO_PARK", "summit", "al_smt_salazzle", [(None, _totem("Salazzle", 758, 22, {"SPD": 1}, 757, 20))]),
    ("LUSH_JUNGLE", None, "al_smt_lurantis", [(None, _totem("Lurantis", 754, 24, {"SPE": 2}, 732, 22))]),
    ("MOUNT_HOKULANI", "trial_room", "al_smt_vikavolt", [(None, _totem("Vikavolt", 738, 29, dict(_ALL1), 737, 28))]),
    ("THRIFTY_MEGAMART", "back_room", "al_smt_mimikyu", [(None, _totem("Mimikyu", 778, 33, dict(_ALL1), 93, 27))]),
    ("VAST_PONI_CANYON", "trial", "al_smt_kommoo", [(None, _totem("Kommo-o", 784, 45, dict(_ALL1), 783, 32))]),
]
for _mk, _rk, _f, _bs in _SM_TOTEMS:
    _m = MAPS[_mk]["rooms"][_rk] if _rk else MAPS[_mk]
    _h, _w = len(_m["art"]), len(_m["art"][0])
    _opts = []
    for _cond, _b in _bs:
        _opts.append({"text": "Totem's den", "action": "EVENT", "_look": "mon:%d" % _b["team"][0],
                      "condition": [ALOLA_CHAMP] + ([_cond] if _cond else []) + ["not:" + _f],
                      "event": {"lines": ["(A Totem from another time stirs in its den - Sun and Moon's own. It wants a rematch!)"],
                                "flag": _f, "battle": _b}})
    _opts.append(_say("Totem's den", "(The den is quiet now.)", _look="unseen", condition=[_f]))
    _add_person(_m, *_art_near(_m, _w // 2, _h // 3), _opts)

# ---- Totem Stickers: where Ultra Moon puts them, on whichever walked map holds the spot
_STK = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "alola_stickers.json"), encoding="utf-8"))["stickers"]
_SCENE_GEO = {g.get("scene"): k for k, g in GEO.items()}


def _walked_parts():
    """(map key, room or None, the map dict, its geo) for every walked map and room."""
    for mk, m in MAPS.items():
        for rk, r in [(None, m)] + list((m.get("rooms") or {}).items()):
            f = ((r.get("roofs") or {}).get("_picture") or {}).get("f", "")
            gk = _SCENE_GEO.get(f.split("/")[-1].rsplit(".", 1)[0])
            if gk:
                yield mk, rk, r, GEO[gk]


_PARTS = list(_walked_parts())
_stk_placed = 0
for _k, _z, _x, _y in _STK:
    for _mk, _rk, _r, _g in _PARTS:
        _lx, _ly = int(_x) - _g["origin"][0], int(_y) - _g["origin"][1]
        if _g.get("world") != _k or not (0 <= _lx < _g["w"] and 0 <= _ly < _g["h"]):
            continue
        _near = [(a, b) for b in range(max(0, _ly - 2), min(len(_r["art"]), _ly + 3)) for a in range(max(0, _lx - 2), min(len(_r["art"][0]), _lx + 3))
                 if _r["art"][b][a] in '."s' and "%d,%d" % (a, b) not in (_r.get("hidden") or {})]
        if not _near:
            continue
        _a, _b2 = min(_near, key=lambda t: abs(t[0] - _lx) + abs(t[1] - _ly))
        _r.setdefault("hidden", {})["%d,%d" % (_a, _b2)] = "TOTEM_STICKER"
        _stk_placed += 1
        break
_SAMSON = [(20, "al_samson20", [(_SUN16b, 735), ("not:" + _SUN16b, 2002)]), (40, "al_samson40", [(None, 2018), (None, 752)]),
           (50, "al_samson50", [(None, 754), (None, 758)]), (70, "al_samson70", [(None, 738), (None, 777)]),
           (80, "al_samson80", [(None, 778)]), (min(100, _stk_placed), "al_samson100", [(None, 743), (None, 784)])]
# (the last: every sticker on the walked maps, at most 100 - Ultra Moon's outside our walked places can't be found;
#  the encyclopedia's Alola card 10)
_so = []
for _n, _f, _gifts in _SAMSON:
    for _i, (_cond, _sp) in enumerate(_gifts):
        _ff = _f + ("" if len(_gifts) == 1 or _cond else "_%d" % _i)
        _so.append({"text": "Samson Oak", "action": "EVENT", "_look": "sheet:al_kukui.png",
                    "condition": ["world:alola_side:stickers_%d" % _n] + ([_cond] if _cond else []) + ["not:" + _ff],
                    "event": {"lines": ["Samson Oak: %d Totem Stickers! Alola-la! This Totem-sized Pokemon is yours!" % _n],
                              "gift_pokemon": _sp, "gift_level": 30, "flag": _ff}})
_so.append(_say("Samson Oak", "Samson Oak: Totem Stickers, scattered all over Alola! Bring me 20, 40, 50, 70, 80 and every last one - "
                "Totem-sized Pokemon for each! Alola-la!", _look="sheet:al_kukui.png"))
_hb = next(i for i, p in enumerate(HEAHEA_BEACH["people"]) if isinstance(p, dict) and p.get("text") == "Samson Oak")
HEAHEA_BEACH["people"][_hb] = _so   # (the file's own Samson Oak trades them - not a second one beside him: card 10)

# ---- Zygarde Cells and Cores (Sun and Moon's places, from the saved Bulbapedia pages) and the Cube
_ZC = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "alola_zygarde_cells.json"), encoding="utf-8"))["cells"]
_AREAS16 = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "assets", "data", "alola_area_data.json"),
                          encoding="utf-8"))["STORY_PROGRESSION"]
_BY_NAME = {}
for _ak, _av in _AREAS16.items():
    if _ak in MAPS:
        _BY_NAME.setdefault(str(_av.get("route_name", "")).replace("’", "'").lower(), _ak)
_zc_placed, _zc_missed = 0, []
_per = {}
# (12-02, Jordan: Ultra Sun / Ultra Moon only - no Cells or Cores on the maps; Dexio's Cube starts with 40, the Aether
#  Base's Reassembly Unit splits Zygarde into more: alola_open.py. _ZC kept for the record, none placed.)
_ZC = []
for _c in _ZC:
    _nm = _c["place"].replace("Alola Route", "Route").replace(" (Alola)", "").replace("’", "'").lower()
    _per.setdefault(_BY_NAME.get(_nm), []).append(_c)
_ZC_ALIAS = {"mount lanakila": ("MOUNT_LANAKILA", None), "aether house": ("ALOLA_ROUTE_15", "aether_house"),
             "tide song hotel": ("HEAHEA_CITY", "hotel"), "trainers' school": ("HAUOLI_OUTSKIRTS", "school")}
for _c in _per.pop(None, []):   # (the pages' names our areas don't use: a room of a walked map)
    _per.setdefault(_ZC_ALIAS.get(_c["place"].replace(" (Alola)", "").replace("’", "'").lower()), []).append(_c)
for _ak, _cs in _per.items():
    if _ak is None:
        _zc_missed += [c["place"] for c in _cs]
        continue
    _m = MAPS[_ak[0]]["rooms"][_ak[1]] if isinstance(_ak, tuple) and _ak[1] else MAPS[_ak[0] if isinstance(_ak, tuple) else _ak]
    _cells = sorted(((x, y) for y, r in enumerate(_m["art"]) for x, c in enumerate(r) if c in '."s'
                     and "%d,%d" % (x, y) not in (_m.get("hidden") or {})), key=lambda t: (t[1], t[0]))
    for _i, _c in enumerate(_cs):
        _x, _y = _cells[int((_i + 0.5) * len(_cells) / len(_cs))]
        _m.setdefault("hidden", {})["%d,%d" % (_x, _y)] = "ZYGARDE_CORE" if _c["kind"] == "Core" else "ZYGARDE_CELL"
        _zc_placed += 1
_ab = ALOLA_ROUTE_16["rooms"]["aether_base"]
_add_person(_ab, *_art_near(_ab, 6, 6), [
    {"text": "Dexio", "action": "EVENT", "_look": "sheet:kx_dexio.png", "condition": ["RESOLUTION_CAVE_boss_defeated", "not:al_dexio_cube"],
     "event": {"lines": ["Dexio: You caught Zygarde! We've a Zygarde of our own for you - if you can beat me. Sina, the Cube!"],
               "flag": "al_dexio_cube",
               "battle": {"name": "Pokemon Trainer Dexio", "class": "PKMN_TRAINER", "sprite": "sm_dexio.png",
                          "team": [196, 2003, 199, 376, 65, 6001], "levels": [63] * 6, "is_boss_battle": True, "rewards": {"balls": 5},
                          "movesets": {"196": ["PSYCHIC", "SHADOW-BALL", "DAZZLING-GLEAM", "POWER-SWAP"],
                                       "2003": ["PSYCHIC", "THUNDERBOLT", "LIGHT-SCREEN", "REFLECT"],
                                       "199": ["PSYCHIC", "POWER-GEM", "ICE-BEAM", "FLAMETHROWER"],
                                       "376": ["METEOR-MASH", "ZEN-HEADBUTT", "BULLET-PUNCH", "BRICK-BREAK"],
                                       "65": ["PSYCHIC", "PSYSHOCK", "FOCUS-BLAST", "ENERGY-BALL"],
                                       "6001": ["CRUNCH", "EARTHQUAKE", "CAMOUFLAGE", "DRAGON-PULSE"]}}}},
    _say("Dexio", "Dexio: Zygarde from Resolution Cave make good Cells - the Reassembly Unit will split them for you.", _look="sheet:kx_dexio.png",
         condition=["al_dexio_cube"])])
_add_person(_ab, *_art_near(_ab, 9, 6), [
    {"text": "Sina", "action": "EVENT", "_look": "sheet:kx_sina.png", "condition": ["al_dexio_cube", "not:al_sina_cube"],
     "event": {"lines": ["Sina: The Zygarde Cube - with 40 Cells already inside! And our Zygarde, the 10% Forme.",
                         "{player_name} received the Zygarde Cube, 40 Zygarde Cells and Zygarde!"],
               "gift_pokemon": 6001, "gift_level": 50, "gift_item": {"ZYGARDE_CUBE": 1, "ZYGARDE_CELL": 40}, "flag": "al_sina_cube"}},
    {"text": "Sina", "action": "EVENT", "_look": "sheet:kx_sina.png", "condition": ["al_sina_cube", "world:alola_side:cells_50", "not:al_cube50"],
     "event": {"lines": ["Sina: 50 Cells! The Cube made a new Zygarde - its 50% Forme!"], "gift_pokemon": 718, "gift_level": 60,
               "flag": "al_cube50"}},
    {"text": "Sina", "action": "EVENT", "_look": "sheet:kx_sina.png", "condition": ["al_sina_cube", "world:alola_side:cells_100", "not:al_cube100"],
     "event": {"lines": ["Sina: All 100! A Zygarde that knows Power Construct - its Complete Forme waits inside!"],
               "gift_pokemon": 6002, "gift_level": 70, "flag": "al_cube100"}},
    _say("Sina", "Sina: More Cells? Bring a Zygarde to the Reassembly Unit over there - it splits them back into Cells.", _look="sheet:kx_sina.png")])

print("  (batch 16b: %d Totem Stickers, %d Zygarde Cells / Cores placed; cells' places not walked: %s)" % (_stk_placed, _zc_placed, sorted(set(_zc_missed))))

# ================================================================================ batch 16c (alola-ahead, 12-01)
# Side content, part c. Island Scan (questions/ALOLA.md 10): a scanner in every Pokemon Center after Melemele's grand
# trial - once a real day, the island's Pokemon for today's weekday (src/world/alola_scan.py; the list from Jordan's saved
# Bulbapedia pages, alola_scan_data.py), waiting in its own place for an hour. Battle Bond Greninja (questions 8): after
# the title, a traveller from Kalos in Hau'oli City - his Greninja has gone wild by the shore since losing him in a storm;
# calm it (a Totem-sized battle: the aura, a Froakie at its side), and he trusts it to you: Greninja with Battle Bond.
import sys as _sys16
_sys16.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
from src.world.alola_scan_data import ISLAND_OF as _ISLAND_OF   # noqa: E402
_scan_n = 0
for _mk, _m in MAPS.items():
    for _rk, _r in (_m.get("rooms") or {}).items():
        if _rk != "center" or _mk not in _ISLAND_OF:
            continue
        _add_person(_r, *_art_near(_r, len(_r["art"][0]) - 4, 4), [
            {"text": "Island Scan", "action": "EVENT", "_look": "unseen", "condition": ["al_ride_tauros"],   # (the grand trial's gifts: nothing sets al_hala_gifts itself)
             "event": {"lines": ["(The Pokemon Center's scanner hums. Scan the island?)"], "world": "alola_scan"}},
            _say("Island Scan", "(The scanner wakes once Melemele's grand trial is done.)", _look="unseen")])
        _scan_n += 1
_hc = HAUOLI_CITY
_hh2, _hw2 = len(_hc["art"]), len(_hc["art"][0])
_GREN_TOTEM = {"name": "Totem-sized Greninja", "class": "POKEMON", "sprite": "trialguide.png", "team": [658], "levels": [50],
               "is_boss_battle": True, "rewards": {"balls": 5},
               "movesets": {"658": ["WATER-SHURIKEN", "NIGHT-SLASH", "AERIAL-ACE", "DOUBLE-TEAM"]},
               "totem": {"aura": {"ATK": 1, "DEF": 1, "SPA": 1, "SPD": 1, "SPE": 1}, "ally": {"id": 656, "level": 30}}}
_add_person(_hc, *_art_near(_hc, _hw2 // 2, _hh2 // 2), [
    {"text": "Traveller", "action": "EVENT", "_look": "sheet:kx_backpacker.png", "condition": [ALOLA_CHAMP, "not:al_gren_start"],
     "event": {"lines": ["Traveller: You're Alola's Champion? Please - my Greninja and I were split up in a storm on the way here.",
                         "Traveller: It's been scaring people by the shore, and it won't come back to me. Could you calm it down?"],
               "flag": "al_gren_start"}},
    {"text": "Traveller", "action": "EVENT", "_look": "sheet:kx_backpacker.png", "condition": ["al_gren_calm", "not:al_gren_done"],
     "event": {"lines": ["Traveller: You calmed it! It trusts you now - more than me, I think. Take it with you; it'll grow even stronger.",
                         "{player_name} received Greninja! Its bond with you is something special: Battle Bond."],
               "gift_pokemon": 658, "gift_level": 36, "gift_ability": "BATTLEBOND", "flag": "al_gren_done",
               "also_flags": ["al_gren_bond"]}},
    _say("Traveller", "Traveller: The shore's that way. Be careful - it's strong!", _look="sheet:kx_backpacker.png",
         condition=["al_gren_start", "not:al_gren_calm"]),
    {"text": "Traveller", "action": "EVENT", "_look": "sheet:kx_backpacker.png", "condition": ["al_gren_done", "not:al_gren_bond"],
     "event": {"world": "alola_side", "bond": {"flag": "al_gren_bond"}}},   # (a Greninja from before 12-12: its Battle Bond)
    _say("Traveller", "Traveller: Look after Greninja for me!", _look="sheet:kx_backpacker.png", condition=["al_gren_done"])])
_add_person(_hc, *_art_near(_hc, _hw2 // 2, _hh2 - 4), [
    {"text": "Greninja", "action": "EVENT", "_look": "mon:658", "condition": ["al_gren_start", "not:al_gren_calm"],
     "event": {"lines": ["(A huge Greninja blocks the shore - water swirls into a giant shuriken on its back!)"],
               "flag": "al_gren_calm", "battle": _GREN_TOTEM}}])

print("  (batch 16c: Island Scan in %d Centers)" % _scan_n)

# ================================================================== the Alola playthrough's map fixes (alola-ahead, 12-01)
# Found by dev/checks/alola_playthrough (kanto_handoff/alola_check/make_aplaythrough.py), fixed here on the maps.
# - Kukui's lab (Hau'oli Outskirts' door 302, the shack on the beach): the walk grid read the beach in front of it as sea
#   (floor kind 6 is both, as Big Wave Beach's), so the shack stood on an island - its sand east to the beach opened.
_ho = [list(r) for r in HAUOLI_OUTSKIRTS["art"]]
for _x in range(121, 126):
    if _ho[45][_x] == "o":
        _ho[45][_x] = "s"
HAUOLI_OUTSKIRTS["art"] = ["".join(r) for r in _ho]
# - The Trainers' School 2F: the file's person 2 (Lillie) stands on the stairs down (door 301, 26,7), so 2F had no way
#   down - her spot moved one tile off.
_add_person(HAUOLI_OUTSKIRTS["rooms"]["school_2f"], 24, 8, {"text": "Lillie", "action": "HEAL", "_look": _LILLIE, "condition": [B0_DONE]})
# - Big Wave Beach: the bay's west sand band was cut off from the south beach by three of the file's shore tiles at
#   (30-31, 43-44), so the north beach - the Skull grunts (35, 20) whose battle moves Route 2's Crabrawler - couldn't be
#   reached at all. The sand runs on round the bay, as in USUM.
_bw = [list(r) for r in BIG_WAVE_BEACH["art"]]
for _x, _y in ((30, 43), (30, 44), (31, 44)):
    _bw[_y][_x] = "s"
BIG_WAVE_BEACH["art"] = ["".join(r) for r in _bw]
# - Brooklet Hill: the sand by the first lake (between the grass path down to Lana's lake, x 49-52, and the strip by the
#   water) is the file's shore sea (kind 6), as Big Wave Beach's was - the picture shows sand. Shut, the entrance didn't
#   reach Lana at the lake (44, 41), who gives the Lapras Paddle. Open sand from x 53 to the strip, rows 10-23.
_bh = [list(r) for r in BROOKLET_HILL["art"]]
for _y in range(10, 24):
    for _x in range(53, 59):
        if _bh[_y][_x] == "o":
            _bh[_y][_x] = "s"
BROOKLET_HILL["art"] = ["".join(r) for r in _bh]
# - Lush Jungle's east room has two doors to the jungle floor, (37, 29) and (43, 39), but both its mats led out by
#   (43, 39) - a pocket of the floor with no way on but back in. The mat you come in on from (37, 29) (row 16) goes back
#   out there.
_le = LUSH_JUNGLE["rooms"]["e"]
assert "u" not in "".join(_le["art"]) and _le["art"][16].count("v") == 1
_le["art"][16] = _le["art"][16].replace("v", "u")
_le["exits"]["u"] = "OUT:37,29"
# - Konikoni City: the lighthouse path from Diglett's Tunnel runs down past the end of the ridge into town (the picture),
#   but two of the file's tiles there, (19, 22) and (20, 23), shut it - the town below, Olivia's house, unreachable.
_kk = [list(r) for r in KONIKONI_CITY["art"]]
for _x, _y in ((19, 22), (20, 23)):
    if _kk[_y][_x] == "c":
        _kk[_y][_x] = "."
KONIKONI_CITY["art"] = ["".join(r) for r in _kk]
# - Mount Hokulani: Molayne (the file's spot) stood on the one tile below the observatory's door (39, 10) - after his
#   Steelium Z there was no way in to Sophocles. Two tiles east, same row (so the people keep their order).
_mh = [list(r) for r in MOUNT_HOKULANI["art"]]
assert _mh[11][39] == "N" and _mh[11][41] == "." and "N" not in _mh[11][40:42]
_mh[11][39], _mh[11][41] = ".", "N"
MOUNT_HOKULANI["art"] = ["".join(r) for r in _mh]
# - (alola_canon, 12-01) balls and hidden items the file has on open tiles but no map placed: every part built from these
#   zones (found by its picture's scene) gets each of the zone's items it lacks - Ultra Plant's six hidden Thunder Stones,
#   the Rainbow Rocket castle's rooms, the Lakes' TM (Psyshock), Poni Gauntlet's Full Restore.
def _items_missing(zones):
    scene_of = {g.get("scene"): k for k, g in GEO.items() if isinstance(g, dict) and g.get("scene")}
    parts = []
    for _mk, _mm in MAPS.items():
        for _pm in [_mm] + list((_mm.get("rooms") or {}).values()):
            _f = str(((_pm.get("roofs") or {}).get("_picture") or {}).get("f") or "")
            _gk = scene_of.get(os.path.splitext(os.path.basename(_f))[0])
            if _gk in zones:
                parts.append((_mk, _pm, _gk))
    placed = 0
    for _mk, _pm, _gk in parts:
        rows = _pm["art"]
        have = json.dumps(_pm.get("people") or []) + json.dumps(_pm.get("hidden") or {})
        water = any(c == "o" for r in rows for c in r)
        for it in GEO[_gk].get("items") or []:
            x, y, name = it["x"], it["y"], it["name"]
            k = _item_key(name)
            if not name or not (0 <= y < len(rows) and 0 <= x < len(rows[0])):
                continue
            if it["hidden"]:
                if "%d,%d" % (x, y) in (_pm.get("hidden") or {}) or rows[y][x] == "c":
                    continue
                _pm.setdefault("hidden", {})["%d,%d" % (x, y)] = "POKE_BALLS" if k == "balls" else k
                placed += 1
                continue
            if ("_%d\"" % it["flag"]) in have:
                continue
            ok = '."so' if water else '."s'
            if rows[y][x] not in ok:
                near = [(abs(a_ - x) + abs(b_ - y), a_, b_) for b_ in range(max(0, y - 2), min(len(rows), y + 3))
                        for a_ in range(max(0, x - 2), min(len(rows[0]), x + 3)) if rows[b_][a_] in ok]
                if not near:
                    continue
                _d, x, y = min(near)
            flag = "al_item_%s_%d" % (_gk.lower(), it["flag"])
            _add_person(_pm, x, y, {"text": "Poke Ball", "action": "EVENT", "no_tag": True, "flag_condition": "not " + flag,
                                    "event": {"lines": ["You found %s!" % (k if k.startswith("TM") and k != name else name)],
                                              "gift_item": {k: 1}, "flag": flag}})
            rows = _pm["art"]
            placed += 1
    return placed


# - (Alola batch 17, 12-01) Oricorio's nectars: a patch of sparkling flowers in each style's place gives its nectar - as
#   often as you like, as USUM's flowers do - Yellow in Melemele Meadow (Pom-Pom), Pink on Royal Avenue (Pa'u), Red in
#   Ula'ula Meadow (Baile), Purple in Poni Meadow (Sensu). The Bag's nectar changes an Oricorio's style (bag.py).
for _fm, _nec, _col in ((MELEMELE_MEADOW, "YELLOW_NECTAR", "yellow"), (ROYAL_AVENUE, "PINK_NECTAR", "pink"),
                        (ULAULA_MEADOW, "RED_NECTAR", "red"), (PONI_MEADOW, "PURPLE_NECTAR", "purple")):
    _add_person(_fm, *_art_near(_fm, len(_fm["art"][0]) // 2, len(_fm["art"]) // 2), {
        "text": "Sparkling flowers", "action": "EVENT", "_look": "unseen",
        "event": {"lines": ["(The %s flowers sparkle... A little nectar has gathered in them.)" % _col,
                            "{player_name} found %s!" % _nec.replace("_", " ").title()],
                  "gift_item": {_nec: 1}}})
# - (12-01) the Ultra Recon Squad's own sheets (mid117's, alola_fan_sheets.py): the one who speaks first by name, else
#   the side's spokesman - Dulse on the Sun side, Phyco on the Moon side - and Dulse where the side doesn't matter.
_URS_LOOK = {"Dulse": "sheet:al_dulse.png", "Zossie": "sheet:al_zossie.png", "Phyco": "sheet:al_phyco.png", "Soliera": "sheet:al_soliera.png"}


def _urs_looks(o):
    if isinstance(o, list):
        for v in o:
            _urs_looks(v)
    elif isinstance(o, dict):
        t = str(o.get("text", ""))
        if t in _URS_LOOK or t.startswith("Ultra Recon Squad"):
            ev = o.get("event") if isinstance(o.get("event"), dict) else {}
            first = str((ev.get("lines") or [""])[0])
            who = t if t in _URS_LOOK else next((n for n in _URS_LOOK if first.startswith(n + ":")), None)
            cond = [str(c) for c in (o.get("condition") or [])]
            who = who or ("Phyco" if "not:world:alola_story:version_sun" in cond else "Dulse")
            o["_look"] = _URS_LOOK[who]
        for v in o.values():
            if isinstance(v, (list, dict)):
                _urs_looks(v)


for _um in MAPS.values():
    _urs_looks(_um)
_ITEMS_FIXED = _items_missing({"ULTRA_PLANT", "LAKE_SUNNE_2", "LAKE_MOONE_2", "PONI_GAUNTLET"} |
                              {k for k in GEO if str(k).startswith("CASTLE_3")})
# - The Shady House's password grunts: the first two only talked, so the Journal had no way-point for them (the balcony
#   grunt's three passwords). Each sets a flag once heard: al_shady_pw1 (shady_w), al_shady_pw2 (shady_n); the third is
#   the shady_w2 grunt's battle, al_shady_216a.
# - Mount Lanakila's left Icy Cave (Ultra Moon zone 205) is cropped 30 rows down (its origin (0, 30)): the crater's side
#   (the mat at (7, 14)) and the Upper Reaches' side (42, 70) each run up to the room's top edge, where the cut-off part
#   joined them - so the crater led nowhere and the League couldn't be reached. The two top openings join.
_r205 = MOUNT_LANAKILA["rooms"]["r205"]
assert _r205["art"][0][6] == "." and _r205["art"][0][36] == "." and _r205["art"][1][6] == "." and _r205["art"][1][36] == "."
_r205.setdefault("links", {}).update({"6,0": ["r205", 36, 1], "36,0": ["r205", 6, 1]})
# (and the Upper Reaches' middle field - its Max Revive - was off that cut-off part too, door 302: in by the top's east
#  end, out by its own mat back there; the encyclopedia's Alola card 8)
_mid = MOUNT_LANAKILA["rooms"]["middle"]
assert _r205["art"][0][39] == "." and _mid["art"][43][12] == "^" and _mid["art"][42][12] == "."
assert "m" not in "".join(_r205["art"])
_r205["art"][0] = _r205["art"][0][:39] + "m" + _r205["art"][0][40:]   # (a mat pair: in at the top's east end, out by middle's own)
_r205["exits"]["m"] = "ROOM:middle"
for _rn, _fl in (("shady_w", "al_shady_pw1"), ("shady_n", "al_shady_pw2")):
    _pp = PO_TOWN["rooms"][_rn]["people"][0]
    assert "password" in _pp["event"]["lines"][0]
    _pp["event"]["flag"] = _fl

# ======================================================================================= closing Alola (12-01, main)
# Every place walked (the hub's closing list): Melemele Sea - the open water south of the Hau'oli Outskirts (zones 9 / 10,
# field set 0; surfed, its swimmers out on it), joined to the outskirts along their shared edge. Wicke's Type: Null on
# Ancient Poni Path once you're Champion (USUM part 22: in place of the old menu's "Gladion's request" at Aether).
MELEMELE_SEA = route("MELEMELE_SEA", {})
_sea_seam("HAUOLI_OUTSKIRTS", HAUOLI_OUTSKIRTS, "MELEMELE_SEA", MELEMELE_SEA)
_spots(MELEMELE_SEA, "MELEMELE_SEA", [(60, 6, "Swimmer Kelsie", "l"), (80, 14, "Swimmer Shelby", "r"), (110, 10, "Swimmer Yasu", "d"),
                                      (130, 30, "Swimmer Kalani", "l"), (70, 40, "Black Belt Francis", "u"),
                                      (120, 42, "Swimmer Jade", "l")], ok='."so')
_items(MELEMELE_SEA, "MELEMELE_SEA", "melemele_sea", water=True)
MAPS["MELEMELE_SEA"] = MELEMELE_SEA
_add_person(ANCIENT_PONI_PATH, *_open_near("ANCIENT_PONI_PATH", 12, 72), [
    {"text": "Wicke", "action": "EVENT", "_look": _WICKE, "condition": ["beat_alola_champion", "not:got_type_null"],
     "event": {"lines": ["Wicke: Congratulations, Champion! Gladion asked me to bring you this Pokemon.",
                         "Wicke: Type: Null was made at Aether to fight the Ultra Beasts. It deserves a Trainer who'll treat it "
                         "kindly.", "{player_name} received Type: Null!"],
               "gift_pokemon": 772, "gift_level": 60, "flag": "got_type_null"}}])
# Meltan and Melmetal (Jordan 12-01, questions/ALOLA.md 17, changed: "Add both of them"): not in USUM - Let's Go's Mystery
# Box, here in Kukui's lab once you're Champion; Meltan evolves into Melmetal (the evolution file), so both are in reach.
_add_person(HAUOLI_OUTSKIRTS["rooms"]["lab"], *_open_near("ALOLA_R1_ROOM_46", 8, 8), [
    {"text": "Mystery Box", "action": "EVENT", "_look": "unseen", "condition": ["beat_alola_champion", "not:got_meltan"],
     "event": {"lines": ["(A strange metal box sits on Kukui's desk, humming softly...)",
                         "Kukui: Found that washed up on the beach, cousin! Something inside keeps rattling. Go on, open it!",
                         "(The box clicks open - a little Pokemon made of liquid metal hops out!)",
                         "{player_name} received a Meltan!"],
               "gift_pokemon": 808, "gift_level": 60, "flag": "got_meltan"}}])


# ---- the menu era's mythical Pokemon, stood on their walked maps once you're Champion (the encyclopedia's Alola card
# 12-01: their area bosses had no spot): Magearna on Route 10, Zeraora on Route 14, Marshadow on Memorial Hill - each on
# an open tile in the middle of open ground (all eight neighbours open), so no path runs through it.
def _open_spot(m, key):
    rows = m["art"]
    H, W = len(rows), len(rows[0])
    ok = lambda x, y: 0 <= y < H and 0 <= x < W and rows[y][x] in '."'   # noqa: E731
    cand = [(x, y) for y in range(1, H - 1) for x in range(1, W - 1)
            if ok(x, y) and all(ok(x + a, y + b) for a in (-1, 0, 1) for b in (-1, 0, 1))]
    return min(cand, key=lambda t: abs(t[0] - W // 2) + abs(t[1] - H // 2)) if cand else None


for _mm, _key in ((ALOLA_ROUTE_10, "ALOLA_ROUTE_10"), (ALOLA_ROUTE_14, "ALOLA_ROUTE_14"), (MEMORIAL_HILL, "MEMORIAL_HILL")):
    _bs = _open_spot(_mm, _key)
    if _bs:
        _mm["boss_spot"] = list(_bs)


# ==================================================================================================== batch 18a (main)
# The Ride Pager's obstacles (12-01, Jordan via the hub: "make the open spots real obstacles"), from Ultra Moon's own
# placed models (kanto_handoff/alola_rom_tools/ride_obstacles.py -> alola_ride_spots.json): the ride rocks (model 0x0c) are
# cracked rocks ("0") that Tauros Charge smashes, the boulders (0x0b) are boulders ("b") that Machamp Shove moves
# (hms.RIDE_FLAGS: al_ride_tauros from Hala after the grand trial, al_ride_machamp from Hapu's grandmother); Route 12's
# rough ground (floor kinds 20 / 22, smgrid) is barred till Hapu registers Mudsdale Gallop (al_ride_mudsdale). The Ruins
# of Life's and Abundance's halls: the file has no placed blocks there (their blocks are scripted), so three boulders across
# the hall's entrance corridor stand in for them - shoved aside to reach the hall and its shrine.
_RIDE = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "alola_ride_spots.json"), encoding="utf-8"))


def _by_picture(geo_key):
    """The map or room whose picture is this field crop's (sm_ground/A_<key>.png)."""
    want = "A_%s.png" % geo_key
    for _mk, _mv in MAPS.items():
        if str((_mv.get("roofs") or {}).get("_picture", {}).get("f", "")).endswith(want):
            return _mv
        for _rv in (_mv.get("rooms") or {}).values():
            if str((_rv.get("roofs") or {}).get("_picture", {}).get("f", "")).endswith(want):
                return _rv
    return None


RIDE_PLACED = {"rocks": 0, "boulders": 0}
for _kind, _ch in (("rocks", "0"), ("boulders", "b")):
    for _gk, _tiles in _RIDE[_kind].items():
        _m = _by_picture(_gk)
        if _m is None:
            continue
        _ok = [(x, y) for x, y in _tiles if 0 <= y < len(_m["art"]) and 0 <= x < len(_m["art"][0]) and _m["art"][y][x] in '."']
        _rows_set(_m, _ok, _ch)
        RIDE_PLACED[_kind] += len(_ok)
for _hk in ("RUINS_OF_LIFE", "RUINS_OF_ABUNDANCE"):
    _rows_set(MAPS[_hk]["rooms"]["hall"], [(12, 28), (13, 28), (14, 28)], "b")   # (across the entrance corridor: the only way in)
_r12 = [(x, y) for x, y in _RIDE["rough"]["ALOLA_ROUTE_12"] if ALOLA_ROUTE_12["art"][y][x] in '."']
_bar(ALOLA_ROUTE_12, _r12, ["al_ride_mudsdale"], ["(Rough, rocky ground. Mudsdale Gallop could cross it.)"])
ALOLA_ROUTE_12["ride_ground"] = {"mudsdale": [list(t) for t in _r12]}   # (12-09: on it you ride Mudsdale - rides.active)


# ==================================================================================================== batch 18b (main)
# Side people and gifts (12-01, Jordan via the hub; USUM parts 4, 11 and 13 on Bulbapedia, in our words).
# Route 3: the Pokemon Breeder by the eastern grass north of the bridge gives a Soothe Bell; the pile of Berries by the
# Berry tree (a Berry a day, a Crabrawler guarding it: alola_side.py); the flying shadows circling the rocky outcrop
# swoop down - Spearow, or Rufflet (Ultra Sun's side) / Vullaby (Ultra Moon's), Lv. 10-13, again each time.
_add_person(ALOLA_ROUTE_3, *_open_near("ALOLA_ROUTE_3", 47, 44), [
    {"text": "Pokemon Breeder", "action": "EVENT", "_look": "sheet:kx_breeder_m.png", "condition": ["not:al_r3_soothe"],
     "event": {"lines": ["Breeder: Pokemon that feel loved grow stronger. Here - a bell whose sound soothes them.",
                         "{player_name} received a Soothe Bell!"], "gift_item": {"SOOTHE_BELL": 1}, "flag": "al_r3_soothe"}},
    _say("Pokemon Breeder", "Breeder: Let your Pokemon hold the Soothe Bell. It'll warm to you all the faster.",
         _look="sheet:kx_breeder_m.png")])
_add_person(ALOLA_ROUTE_3, *_open_near("ALOLA_ROUTE_3", 30, 46), {
    "text": "Berry pile", "action": "EVENT", "_look": "unseen", "no_tag": True,
    "event": {"world": "alola_side", "berry_pile": {"key": "al_r3_pile", "crab": [739, 10, 13]},
              "lines": ["(A pile of Berries lies under the Berry tree.)"]}})
for _sx, _sy in ((22, 30), (26, 33)):
    _add_person(ALOLA_ROUTE_3, *_open_near("ALOLA_ROUTE_3", _sx, _sy), [
        {"text": "Shadow", "action": "EVENT", "_look": "mon:21", "no_tag": True, "condition": [_side],
         "event": {"world": "kalos_story", "wild": [[21, 70, 10, 13], [_bird, 30, 10, 13]],
                   "lines": ["(A shadow circling overhead swoops down at you!)"]}}
        for _side, _bird in ((SIDE_SUN, 627), (_SIDE_MOON, 629))])

# The Hano Grand Resort. Outside: Reporter Rita interviews Chuuster, a celebrity Pikachu about to wed - beat her and
# Chuuster gives you a Pikanium Z (its Z-Move isn't built yet: ROADMAP_ALOLA 19), the Gentleman beside it teaches a
# Pikachu Volt Tackle, and the boy watching the wedding gives a Rose Incense. Inside: Golf Buddies Tara and Tina (a
# double battle; the man in the Machamp costume gives TM Attract), Veteran Kiara (a Metronome), the Pokemon Breeder who
# admires a well-grown Pokemon, and Dancer Ronda's Z-Move showdown (once a day, five Full Heals).
_HN, _HL = HANO_GRAND_RESORT, HANO_GRAND_RESORT["rooms"]["lobby"]
_add_person(_HN, *_open_near("HANO_GRAND_RESORT", 24, 26), [
    {"text": "Reporter Rita", "action": "EVENT", "_look": "sheet:g5_rita.png", "condition": ["not:al_hano_rita"],
     "event": {"lines": ["Rita: A Trainer at Chuuster's wedding? Then give our viewers a battle to remember!"],
               "flag": "al_hano_rita",
               "battle": _fight("Reporter Rita", "REPORTER", "pt_reporter.png", [241], [26], None,
                                "Rita: What a scoop! Chuuster, I think you've found a new fan.", balls=2)}},
    _say("Reporter Rita", "Rita: Chuuster's wedding is the story of the year!", _look="sheet:g5_rita.png")])
_add_person(_HN, *_open_near("HANO_GRAND_RESORT", 26, 24), [
    {"text": "Chuuster", "action": "EVENT", "_look": "mon:25", "no_tag": True, "condition": ["al_hano_rita", "not:al_pikanium"],
     "event": {"lines": ["Chuuster: Pika pika! (It hands you a sparkling crystal.)", "{player_name} received a Pikanium Z!"],
               "gift_item": {"PIKANIUM_Z": 1}, "flag": "al_pikanium"}},
    _say("Chuuster", "Chuuster: Pikachu! (It looks very happy.)", _look="mon:25", no_tag=True)])
_add_person(_HN, *_open_near("HANO_GRAND_RESORT", 29, 26), [
    {"text": "Gentleman", "action": "EVENT", "_look": "sheet:kx_gentleman.png", "condition": ["al_pikanium"],
     "event": {"lines": ["Gentleman: Chuuster's crystal needs Volt Tackle to shine. Shall I teach it to your Pikachu?"],
               "tutor": {"move": "VOLT-TACKLE"},
               "fail": ["Gentleman: Ah, only a Pikachu can learn Chuuster's move. Bring one by!"]}},
    _say("Gentleman", "Gentleman: A Pikachu wedding! What a fine day.", _look="sheet:kx_gentleman.png")])
_add_person(_HN, *_open_near("HANO_GRAND_RESORT", 27, 30), [
    {"text": "Boy", "action": "EVENT", "_look": "sheet:kx_youngster.png", "condition": ["not:al_hano_incense"],
     "event": {"lines": ["Boy: Wasn't the wedding lovely? They gave out these to the guests. You have one!",
                         "{player_name} received a Rose Incense!"], "gift_item": {"ROSE_INCENSE": 1}, "flag": "al_hano_incense"}},
    _say("Boy", "Boy: I want a Pikachu wedding when I grow up!", _look="sheet:kx_youngster.png")])
_add_person(_HL, *_open_near("HANO_ROOM_139", 20, 29), [
    {"text": "Golf Buddies Tara & Tina", "action": "EVENT", "_look": "sheet:hg_dancer.png", "condition": ["not:al_hano_golf"],
     "event": {"lines": ["Tara: Fore! Tina: Fore! Two dancers, two styles - take us both on!"], "flag": "al_hano_golf",
               "battle": _fight("Golf Buddies Tara & Tina", "GOLF_BUDDIES", "sm_dancer_gen7.png", [7041, 7042], [26, 26], None,
                                "Tina: A hole in one... for you.", balls=3, double=True)}},
    _say("Golf Buddies Tara & Tina", "Tara: Golf by day, dancing by night!", _look="sheet:hg_dancer.png")])
_add_person(_HL, *_open_near("HANO_ROOM_139", 15, 36), [
    {"text": "Machamp costume", "action": "EVENT", "_look": "mon:68", "no_tag": True, "condition": ["al_hano_golf", "not:al_hano_attract"],
     "event": {"lines": ["Man in a Machamp costume: Four arms, all clapping for that battle! Take this.",
                         "{player_name} received TM Attract!"], "gift_item": {"TM240": 1}, "flag": "al_hano_attract"}},
    _say("Machamp costume", "Man in a Machamp costume: It's hot in here... but the kids love it!", _look="mon:68", no_tag=True)])
_add_person(_HL, *_open_near("HANO_ROOM_139", 21, 11), [
    {"text": "Veteran Kiara", "action": "EVENT", "_look": "sheet:kx_veteran_f.png", "condition": ["not:al_hano_kiara"],
     "event": {"lines": ["Kiara: I've battled across the world. Show me what Alola's Trainers are made of!"], "flag": "al_hano_kiara",
               "battle": _fight("Veteran Kiara", "VETERAN", "sm_veteranf_gen7.png", [732], [27], None,
                                "Kiara: Splendid. Keep this - a Metronome, for steady rhythm in battle.", balls=2,
                                rewards={"balls": 2, "METRONOME": 1})}},
    _say("Veteran Kiara", "Kiara: The resort is lovely, but I miss the road.", _look="sheet:kx_veteran_f.png")])
_add_person(_HL, *_open_near("HANO_ROOM_139", 30, 42), _say(
    "Pokemon Breeder", "Breeder: Show me a Pokemon that's grown thirty levels since you met it - now that's a bond! "
    "(Ribbons aren't kept in this game.)", _look="sheet:kx_breeder_m.png"))
_add_person(_HL, *_open_near("HANO_ROOM_139", 34, 42), {
    "text": "Dancer Ronda", "action": "EVENT", "_look": "sheet:hg_dancer.png",
    "event": {"lines": ["Ronda: A Z-Move showdown! Dance with me - once a day!"], "daily": True, "flag": "al_hano_ronda",
              "done": ["Ronda: That's my dancing done for today. Again tomorrow!"],
              "battle": _fight("Dancer Ronda", "DANCER", "sm_dancer_gen7.png", [739], [26], None,
                               "Ronda: What moves! Here - five Full Heals, for your encore.", balls=1,
                               rewards={"balls": 1, "FULL_HEAL": 5})}})

# Konikoni City's market street: the incense stall (the nine baby-Pokemon incenses), the Hiker's herbal medicine, and
# the Dancer's daily massage for your lead Pokemon. (The TM stall's stock isn't in our sources: ROADMAP_ALOLA 19.)
_add_person(KONIKONI_CITY, *_open_near("KONIKONI_CITY", 30, 54), {
    "text": "Incense stall", "action": "EVENT", "_look": "sheet:kx_woman.png",
    "event": {"lines": ["Seller: Incense! Hold one while your Pokemon find Eggs, and something rare may hatch."],
              "stock": ["SEA_INCENSE", "LAX_INCENSE", "ROSE_INCENSE", "PURE_INCENSE", "ROCK_INCENSE", "ODD_INCENSE",
                        "LUCK_INCENSE", "FULL_INCENSE", "WAVE_INCENSE"]}})
_add_person(KONIKONI_CITY, *_open_near("KONIKONI_CITY", 34, 52), {
    "text": "Hiker", "action": "EVENT", "_look": "sheet:kx_hiker.png",
    "event": {"lines": ["Hiker: Herbal medicine! Bitter, but it works. Your Pokemon might not thank you, though."],
              "stock": ["HEAL_POWDER", "ENERGY_POWDER", "ENERGY_ROOT", "REVIVAL_HERB"]}})
_add_person(KONIKONI_CITY, *_open_near("KONIKONI_CITY", 28, 51), {
    "text": "Dancer", "action": "EVENT", "_look": "sheet:hg_dancer.png",
    "event": {"lines": ["Dancer: A massage for your partner? It's free - once a day!"],
              "salon": {"key": "al_konikoni_massage", "gain": 10,
                        "said": "(Rub, rub...) {mon} looks completely relaxed!",
                        "again": ["Dancer: My hands need a rest. Come back tomorrow!"]}}})


# ==================================================================================================== batch 19 (12-01)
# Jordan via the hub: build batch 19 before closing. Each part lives in its own file beside this one (so the sessions
# building them don't edit the same lines), run here in this file's namespace once every map is in MAPS.
for _b19 in ("alola_b19_world.py", "alola_b19_scripts.py", "alola_b19_battle.py", "alola_open.py", "alola_b20_tree.py", "alola_gaps.py"):
    _b19p = os.path.join(os.path.dirname(os.path.abspath(__file__)), _b19)
    if os.path.exists(_b19p):
        exec(compile(open(_b19p, encoding="utf-8").read(), _b19p, "exec"))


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
