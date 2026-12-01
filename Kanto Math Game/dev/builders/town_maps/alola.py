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
    13: _town_trainer("Youngster Kevin", "YOUNGSTER", "youngster.png", "kx_youngster.png", [686], [6], "sm_tr_kevin",
                      "Kevin: Whoa, you're good!", "Kevin: Inkay's Topsy-Turvy... I'll get it working next time!", [STARTED]),
    11: _town_trainer("Lass Madison", "LASS", "lass.png", "kx_lass.png", [734], [6], "sm_tr_madison",
                      "Madison: My Yungoos! You win this time.", "Madison: Yungoos just loves to eat. Like me!", [STARTED]),
    12: _town_trainer("Swimmer Natasha", "SWIMMER", "swimmer_f.png", "kx_swimmer_f.png", [278], [7], "sm_tr_natasha",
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
                _fight("Youngster Joey", "YOUNGSTER", "youngster.png", [2015], [7],
                       {2015: ["POUND", "POISON-GAS"]}, "Joey: My Grimer... it's still the best!"),
                "Joey: Alolan Grimer have crystals in their mouths, from the toxins they eat."),
    11: [{"text": "Rising Star Joseph", "action": "EVENT", "_look": "sheet:kx_rising_star_m.png",
          "condition": [B0_DONE, "not:al_school_joseph"] + ["not:" + f for f in _SCHOOL_KIDS],
          "event": {"lines": ["Joseph: Beat Hiromi, Joey and Mia first. Then I'll take you on!"]}},
         {"text": "Rising Star Joseph", "action": "EVENT", "_look": "sheet:kx_rising_star_m.png",
          "condition": [B0_DONE, "not:al_school_joseph"] + list(_SCHOOL_KIDS),
          "event": {"lines": ["Joseph: You beat the others? Then you face the top student!"], "flag": "al_school_joseph",
                    "battle": _fight("Rising Star Joseph", "ACE_TRAINER", "acetrainer_m.png", [23], [8],
                                     {23: ["WRAP", "BITE"]}, "Joseph: You're the real deal. Take this!", balls=2)}},
         {"text": "Rising Star Joseph", "action": "EVENT", "_look": "sheet:kx_rising_star_m.png",
          "condition": ["al_school_joseph", "not:al_school_tm"],
          "event": {"lines": ["Joseph: It's TM01 - Work Up. It raises Attack and Sp. Atk!",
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
                _fight("Preschooler Mia", "PRESCHOOLER", "preschooler_f.png", [11], [7], {11: ["HARDEN", "TACKLE"]},
                       "Mia: My Metapod tried its best..."),
                "Mia: Metapod just hardens. But one day it'll be a Butterfree!")})
_EMILY = {"725": [728], "728": [722], "722": [725]}   # (yours -> hers: Ultra Moon 485-487, the starter that beats yours)
_2f = HAUOLI_OUTSKIRTS["rooms"]["school_2f"]
_people(_2f, "ALOLA_SCHOOL_56", {
    1: [{"text": "Teacher Emily", "action": "EVENT", "_look": "sheet:hg_middlewoman1.png",
         "condition": ["al_school_tm", "not:al_school_done"],
         "event": {"lines": ["Emily: You beat all four of my students! Now a test from the teacher herself!"],
                   "flag": "al_school_done",
                   "battle": _fight("Teacher Emily", "TEACHER", "ss_teacher.png", [728], [10],
                                    {722: ["TACKLE", "LEAFAGE"], 725: ["SCRATCH", "EMBER"], 728: ["POUND", "WATER-GUN"]},
                                    "Emily: Top marks! You're ready for the island challenge.", balls=3,
                                    team_choice=_EMILY)}},
        _say("Teacher Emily", "Emily: Captain Ilima came by - he's looking forward to your trial in Verdant Cavern!",
             _look="sheet:hg_middlewoman1.png", condition=["al_school_done"])],
    2: {"text": "Lillie", "action": "HEAL", "_look": _LILLIE, "condition": [B0_DONE]},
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
               "battle": _fight("Team Skull Grunt", "SKULL", "skull_grunt.png", [41], [9], None,
                                "Grunt: Ugh... We're outta here! Skull out!", balls=2)}},
] + [
    {"text": "Captain Ilima", "action": "EVENT", "_look": _ILIMA,
     "condition": ["al_hauoli_skull", "not:al_ilima_battled", "world:alola_starter:%d" % yours],
     "event": {"lines": ["Ilima: Bravo! Team Skull is no match for you. I'll heal your Pokemon - then show me what "
                         "you can do before my trial!"], "heal": True, "flag": "al_ilima_battled",
               "battle": _fight("Captain Ilima", "TRIAL_CAPTAIN", "ilima_trial_captain.png", *_ILIMA_TEAM,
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
              "TM05": "TM172", "TM31": "TM058", "TM46": "TM018", "TM79": "TM284", "TM83": "TM285", "TM100": "TM288"}
#  05 Roar, 31 Brick Break, 46 Thief, 79 Frost Breath, 83 Infestation, 100 Confide)


def _item_key(name):
    name = name.replace("�", "é")
    if name in _ITEM_KEYS:
        return _ITEM_KEYS[name]
    return "".join(c if c.isalnum() else "_" for c in name.upper().replace("É", "E").replace("'", "")).strip("_")


def _items(m, key, prefix):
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
        if rows[y][x] not in '."s':
            continue
        flag = "al_item_%s_%d" % (prefix, it["flag"])
        _add_person(m, x, y, {"text": "Poke Ball", "action": "EVENT", "no_tag": True, "flag_condition": "not " + flag,
                              "event": {"lines": ["You found %s!" % ("a Poke Ball" if k == "balls" else name.replace("�", "é"))],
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
                   "battle": _fight("Pokemon Trainer Hau", "PKMN_TRAINER", "hau.png", [728, 714, 25], [13, 11, 12], None,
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
    for cond, who, sprite in ((SIDE_SUN, "Dulse", "acetrainer_m.png"), ("not:" + SIDE_SUN, "Soliera", "acetrainer_f.png"))]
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
                              "battle": {"name": "Wild Pokemon", "class": "POKEMON", "sprite": "hau.png", "team": [sid],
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
     "event": {"lines": ["Team Skull Grunt: Yo! Remember us from the beach? We're here to wreck your trial!"],
               "flag": "al_trial_grunt",
               "battle": _fight("Team Skull Grunt", "SKULL", "skull_grunt.png", [96], [11], {96: ["POUND"]},
                                "Grunt: Tch... Fine! Then we'll block these dens - see how you like that!", balls=2)}},
    _say("Team Skull Grunt", "Grunt: We're blocking the dens! ...Wait, it ran into the first one? Aw, man.",
         _look="sheet:al_skull_m.png", condition=["al_trial_grunt", "not:" + TRIAL_DONE])])
_TOTEM = [
    {"text": "Pedestal", "action": "EVENT", "_look": "unseen", "no_tag": True, "condition": ["al_den3", "not:" + TRIAL_DONE, side],
     "event": {"lines": ["(A Z-Crystal glitters on the pedestal. As you reach for it, a piercing gaze stops you cold...)",
                         "The Totem %s attacks! Its aura flares up!" % name],
               "flag": TRIAL_DONE,
               "battle": {"name": "Totem %s" % name, "class": "POKEMON", "sprite": "hau.png", "team": [sid], "levels": [12],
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
BIG_WAVE_BEACH = town("BIG_WAVE_BEACH", {}, {}, {}, exits={301: ("e", "ALOLA_ROUTE_2"), 302: ("f", "SANDY_CAVE")})
_people(BIG_WAVE_BEACH, "BIG_WAVE_BEACH", {
    4: [{"text": "Team Skull Grunt", "action": "EVENT", "_look": "sheet:al_skull_m.png", "condition": ["not:al_bwb_grunts"],
         "event": {"lines": ["Team Skull Grunt: Yo! We're borrowing this Mantine. Got a problem with that?"],
                   "flag": "al_bwb_grunts",
                   "battle": _fight("Team Skull Grunt", "SKULL", "skull_grunt.png", [96], [9], {96: ["POUND"]},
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
    _items(_m, _k, _k.lower())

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
    MALL_BUFFET: {"text": "Battle Buffet", "action": "EVENT",
                  "event": {"lines": ["Waitress: Welcome to the Battle Buffet! Battle for your dishes - $1,200, once a day."],
                            "daily": True, "flag": "al_battle_buffet", "pay": 1200,
                            "done": ["Waitress: That's all for today! Come back hungry tomorrow."],
                            "battle": _fight("Battle Buffet", "WAITRESS", "b2_waitress.png", [764, 739, 734], [15, 15, 15], None,
                                             "Waitress: What an appetite! Here's a little something for dessert.", balls=5)}},
})
_people(HAUOLI_CITY["rooms"]["city_hall"], "HAUOLI_ROOM_71", {
    HALL_REGINALD: [{"text": "Gentleman Reginald", "action": "EVENT", "condition": [GT_DONE, "not:al_reginald"],
                     "event": {"lines": ["Reginald: Marry that young fellow? Not while I have breath in me!",
                                         "Woman: Grandpa! You there - battle him and knock some sense into him!"],
                               "flag": "al_reginald",
                               "battle": _fight("Gentleman Reginald", "GENTLEMAN", "gentleman.png", [206], [14], None,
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
