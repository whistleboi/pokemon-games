"""Kalos's walkable maps (11-29, the pilot): Pokemon X's own walk grids, drawn by X's own 3D models (live 3D only).

The layout comes from kalos_geo.json, which kanto_handoff/kalos_map_tools/kalos_import.py writes from Jordan's X file:
the walk grid (X's tile codes as our map characters), doors (X's warps), people, signs and step triggers by X's own
numbers, and the live 3D scene each map stands in (assets/xy_3d, xexport3d.py: "xy_ground/<scene>.png" is its key).
This file adds what the file can't say in our words: who each person is and what they say, what each door opens, and
the story's scenes (X's, in our own words). People are X's models drawn with fan-made 2D sprites (Jordan 11-29:
dev/builders/kalos_people.py, kx_*.png). A person or sign left out of the tables below is not placed.

Version (Jordan 11-29): X or Y picked at the start; the story's two versions differ only in a few lines (XY_DIFFS.md)."""
import json
import os

GEO = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kalos_geo.json"), encoding="utf-8"))

LETTERS = "ABCEFGHIJKLMOPQRSTUVWYZ"          # (building letters: not D, N or X)
FACE = {0: "u", 1: "d", 2: "l", 3: "r"}

# X's people models -> their walking sheets (kalos_people.py). 122 and 123 are X's stand-ins it swaps while playing:
# your rival (Serena for a boy, Calem for a girl) and Mom's Rhyhorn. Mom (7) is pm_mom.png, the player's Mom in every
# region (Jordan 11-29).
LOOK = {3: "kx_shauna.png", 4: "kx_tierno.png", 5: "kx_trevor.png", 7: "pm_mom.png", 39: "kx_schoolgirl.png",
        40: "kx_lass.png", 41: "kx_schoolboy.png", 42: "kx_teenager.png", 43: "kx_stylist.png", 47: "kx_woman.png",
        56: "kx_pokefan_f.png", 60: "kx_clerk.png", 66: "kx_backpacker.png", 67: "kx_youngster.png", 68: "kx_man.png",
        71: "kx_preschooler.png", 83: "kx_man_1.png", 112: "kx_gardener.png", 123: "mon:111", 4107: "mon:661"}
BOY, GIRL = "world:kalos_story:male_player", "world:kalos_story:female_player"


def _say(text, *lines, **kw):
    out = {"text": text, "action": "EVENT", "event": {"lines": list(lines)}}
    out.update(kw)
    return out


def _rival(text, *lines, **kw):
    """Your rival, by your character: Serena for a boy, Calem for a girl (X / Y's own rule)."""
    out = []
    for cond, sheet in ((BOY, "kx_serena.png"), (GIRL, "kx_calem.png")):
        o = _say(text, *lines, **kw)
        o["condition"] = [cond] + list(kw.get("condition") or [])
        o["_look"] = "sheet:" + sheet
        out.append(o)
    return out


def _geo(z, box=None):
    """A zone's geo; box (x0, y0, x1, y1) cuts one room out of a zone that holds two (your house: both floors)."""
    g = GEO[str(z)]
    if not box:
        return dict(g, cut=(0, 0))
    x0, y0, x1, y1 = box
    inb = lambda p: x0 <= p["x"] < x1 and y0 <= p["y"] < y1   # noqa: E731
    mv = lambda p: dict(p, x=p["x"] - x0, y=p["y"] - y0)        # noqa: E731
    return dict(g, w=x1 - x0, h=y1 - y0, rows=[r[x0:x1] for r in g["rows"][y0:y1]], cut=(x0, y0),
                doors=[mv(d) for d in g["doors"] if inb(d)], people=[mv(p) for p in g["people"] if inb(p)],
                items=[mv(p) for p in g["items"] if inb(p)], signs=[mv(s) for s in g["signs"] if inb(s)],
                triggers=[mv(t) for t in g["triggers"] if inb(t)])


def _place(g, people, signs, extra_people=()):
    rows = [list(r) for r in g["rows"]]
    w, h = g["w"], g["h"]
    spots = []
    for p in g["people"] + g["items"]:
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
    sg, seen = [], set()
    for s in g["signs"]:
        lines = signs.get((s["x"], s["y"])) or signs.get(s["script"])
        if lines and 0 <= s["x"] < w and 0 <= s["y"] < h and (s["x"], s["y"]) not in seen:
            seen.add((s["x"], s["y"]))
            rows[s["y"]][s["x"]] = "!"
            sg.append((s["y"], s["x"], lines))
    return rows, [o for _y, _x, o in sorted(spots, key=lambda t: (t[0], t[1]))], [l for _y, _x, l in sorted(sg)]


def _picture(g):
    """The map's live 3D scene: X's own models (assets/xy_3d/<scene>.npz), the map's crop of it at "at"."""
    at = [g["scene_at"][0] + g["cut"][0], g["scene_at"][1] + g["cut"][1]]
    return {"_picture": {"f": "xy_ground/%s.png" % g["scene"], "at": at, "px": 32}, "_buildings_in_picture": True,
            "_signs_in_picture": True, "_shadows": True}


def _edges(z, g, rows, targets):
    """The map's ways out at its edges into a neighbouring zone (X's zone grid): an exit letter on each such tile, and
    edge_to: the partner tile on the next map. targets: {zone: area key}."""
    exits, edge_to = {}, {}
    for zone, tiles in g["edges"].items():
        target = targets.get(int(zone))
        if not target:
            continue
        og = GEO[zone]
        for x, y in tiles:
            X, Y = g["origin"][0] + g["cut"][0] + x, g["origin"][1] + g["cut"][1] + y
            for (dx, dy), ch in (((0, -1), "^"), ((0, 1), "v"), ((-1, 0), "<"), ((1, 0), ">")):
                ox, oy = X + dx - og["origin"][0], Y + dy - og["origin"][1]
                if 0 <= ox < og["w"] and 0 <= oy < og["h"] and og["rows"][oy][ox] != "c":
                    rows[y][x] = ch
                    exits[ch] = target
                    edge_to["%d,%d" % (x, y)] = [ox, oy]
                    break
    return exits, edge_to


def _out_door(z):
    """Where a room's way out leaves you in its town: the tile below the town's door warp into it (X's warps)."""
    town_z = OUTSIDE[z]
    while town_z in OUTSIDE:            # (an upstairs: its way out is downstairs' door in the town)
        z, town_z = town_z, OUTSIDE[town_z]
    d = next(d for d in GEO[str(town_z)]["doors"] if d["to"] == z)
    return d["x"], d["y"] + 1


def room(z, people, signs, box=None, stairs=None, links=None, scenes=None, extra_people=()):
    """A building's room: its way out ("v", across X's door warp to the town) leads back below the town's door into it;
    links {zone: (char, "ROOM:name")}: X's warps to another room (a house's upstairs); stairs {(x, y) in the room:
    (char, "ROOM:name")}: X's stairs that are step triggers inside one zone (your house)."""
    g = _geo(z, box)
    rows, ppl, sg = _place(g, people, signs, extra_people)
    exits = {}
    for d in g["doors"]:
        if d["to"] == OUTSIDE.get(z) and OUTSIDE.get(z) not in OUTSIDE:
            ch, tgt = "v", "OUT:%d,%d" % _out_door(z)
        elif links and d["to"] in links:
            ch, tgt = links[d["to"]]
        else:
            continue
        for k in range(max(1, d["w"])):
            if 0 <= d["x"] + k < g["w"] and 0 <= d["y"] < g["h"]:
                rows[d["y"]][d["x"] + k] = ch
        exits[ch] = tgt
    for (x, y), (ch, tgt) in (stairs or {}).items():
        rows[y][x] = ch
        exits[ch] = tgt
    m = {"theme": "room", "art": ["".join(r) for r in rows], "exits": exits, "buildings": {}, "roofs": _picture(g),
         "people": ppl}
    if sg:
        m["signs"] = sg
    if scenes:
        m["scenes"] = scenes
    return m


def town(z, people, signs, doors, rooms, edges=None, extra_people=(), **more):
    """A town: each of X's door warps named in doors {zone: (kind, room)} becomes a one-row building round its door;
    edges {zone: area}: the ways out into the neighbouring zones."""
    g = _geo(z)
    rows, ppl, sg = _place(g, people, signs, extra_people)
    exits, edge_to = _edges(z, g, rows, edges or {})
    buildings, inside = {}, {}
    letters = iter(LETTERS)
    for d in g["doors"]:
        if d["to"] not in doors:
            continue
        kind, rname = doors[d["to"]][:2]
        L = next(letters)
        x, y = d["x"], d["y"]
        rows[y][x] = "D"
        for xx in (x - 1, x + 1):
            if 0 <= xx < g["w"] and rows[y][xx] == "c":
                rows[y][xx] = L
        buildings[L] = kind
        if len(doors[d["to"]]) > 2:
            exits[L] = doors[d["to"]][2]
        if rname:
            inside["%d,%d" % (x, y)] = rname
    m = {"art": ["".join(r) for r in rows], "exits": exits, "buildings": buildings, "roofs": _picture(g), "signs": sg,
         "people": ppl, "rooms": rooms, "inside": inside, "edge_to": edge_to}
    m.update(more)
    return m


def route(z, people, signs, edges=None, exits=None, trainers=None, scenes=None, **more):
    """A route, walked on the route maps (dungeon.py). edges {zone: area}; exits {letter: (area, [(x, y), ...])} (a gate
    door); trainers {person n: (name in the area's trainer_pool, sight)}: they stand where X has them."""
    g = _geo(z)
    rows, ppl, sg = _place(g, people, signs)
    out, edge_to = _edges(z, g, rows, edges or {})
    for ch, (target, tiles) in (exits or {}).items():
        for x, y in tiles:
            rows[y][x] = ch
        out[ch] = target
    spots, moves = [], {}
    for p in g["people"]:
        t = (trainers or {}).get(p["n"])
        if t:
            name, sight = t
            rows[p["y"]][p["x"]] = "X"
            spots.append((p["y"], p["x"], name))
            moves["%d,%d" % (p["x"], p["y"])] = {"m": "face", "d": FACE.get(p["dir"], "d"), "s": max(1, int(sight))}
    m = {"art": ["".join(r) for r in rows], "exits": out, "roofs": _picture(g), "signs": sg, "people": ppl,
         "edge_to": edge_to}
    if spots:
        m["trainer_spots"] = [n for _y, _x, n in sorted(spots)]
        m["moves"] = moves
    if scenes:
        m["scenes"] = scenes
    m.update(more)
    return m


OUTSIDE = {}   # (room zone -> the zone its way out leads to)

# ------------------------------------------------------------------------------------------------------- Vaniville Town
# Zones (X): 0 the town; 2 your house (both floors in one zone: the bedroom top-left, downstairs bottom-right, X's stairs
# are step triggers); 4 / 5 the neighbours' house (Serena's or Calem's) and its upstairs; 6 / 7 the house by the road.
OUTSIDE.update({2: 0, 4: 0, 5: 4, 6: 0, 7: 6})
HOME_BOX, BEDROOM_BOX = (21, 17, 38, 30), (0, 0, 18, 9)

HOME_SCENES = [
    {"who": "Mom", "trigger": {"zone": [8, 8, 12, 10]}, "condition": "not:xy_mom_morning", "flag": "xy_mom_morning",
     "approach": True,
     "lines": ["Mom: Morning, sleepyhead! That Fletchling of ours got you up, did it?",
               "Mom: Go on and say hello to the neighbours. New town, new friends!",
               "Mom: And whatever you do, don't wake Rhyhorn."]},
    {"who": "Mom", "trigger": "enter", "condition": ["xy_letter", "not:xy_letter_given"], "flag": "xy_letter_given",
     "approach": True,
     "lines": ["Mom: You're back! What's that you've got? A letter for me, from a... Professor Sycamore?",
               "Mom: My, what lovely handwriting. Let's see... Oh! He'd like you to travel around Kalos with your Pokemon.",
               "Mom: Well, I think that's wonderful. Here, take these for the road. A Town Map, and a Potion.",
               "Mom: Go for broke, that's my motto! Have a wonderful journey."],
     "then": "event:xy_mom_gifts"},
]

BEDROOM_SCENES = [
    {"trigger": "enter", "condition": "not:xy_woke", "flag": "xy_woke", "cast": [],
     "call": ["(Cheerp! A Fletchling swoops in and dives at your pillow. You're wide awake now!)"]},
]

VANIVILLE_PEOPLE = {
    0: _say("Old man by the path", "Kalos has so many towns to see. Vaniville's a fine one to start from, mind."),
    1: _say("Boy by the hedge", "I reeeally want a Pokemon! Then I could go anywhere I like!"),
    2: _say("Girl by the fountain", "Vaniville's pretty nice, right? When I'm older I'm going to visit every town in Kalos!"),
    6: _say("Rhyhorn", "Rhyhorn: Grr... Groo...", condition=["xy_met_neighbors"]),
}
VANIVILLE_SIGNS = {9: ["Serena's House"], 10: ["Calem's House"], 11: ["VANIVILLE TOWN", "A town whose flower is about to bloom."]}

TOWN_SCENES = [
    {"trigger": {"zone": [24, 9, 29, 10]}, "condition": ["xy_mom_morning", "not:xy_met_neighbors", BOY],
     "flag": "xy_met_neighbors",
     "cast": [{"sheet": "kx_serena.png", "from": [25, 6], "to": "player", "stay": True,
               "lines": ["Serena: Welcome to Vaniville Town! I'm Serena, your neighbour."]},
              {"sheet": "kx_shauna.png", "from": [24, 10], "to": "player", "stay": True,
               "lines": ["Shauna: And I'm Shauna! Great to meet you! Guess what? We came to get you!",
                         "Serena: Professor Sycamore, the famous one, asked for five kids. Us included... and you.",
                         "Serena: Funny that he's heard of you, when you've only just moved here.",
                         "Shauna: We'll wait for you in Aquacorde, the next town north. We're getting Pokemon! Hurry!"],
               "leave": [20, 0]},
              {"as": 0, "lines": ["(Roaaaah! Rhyhorn's awake...)",
                                  "Mom: Ha ha! Rhyhorn just wanted to see you off. It has known you since you were born!"],
               "leave": [20, 0]}]},
    {"trigger": {"zone": [24, 9, 29, 10]}, "condition": ["xy_mom_morning", "not:xy_met_neighbors", GIRL],
     "flag": "xy_met_neighbors",
     "cast": [{"sheet": "kx_calem.png", "from": [25, 6], "to": "player", "stay": True,
               "lines": ["Calem: Welcome to Vaniville Town! The name's Calem. I live next door."]},
              {"sheet": "kx_shauna.png", "from": [24, 10], "to": "player", "stay": True,
               "lines": ["Shauna: And I'm Shauna! Great to meet you! Guess what? We came to get you!",
                         "Calem: Professor Sycamore, the famous one, asked for five kids. Us included... and you.",
                         "Calem: Funny that he's heard of you, when you've only just moved here.",
                         "Shauna: We'll wait for you in Aquacorde, the next town north. We're getting Pokemon! Hurry!"],
               "leave": [20, 0]},
              {"as": 0, "lines": ["(Roaaaah! Rhyhorn's awake...)",
                                  "Mom: Ha ha! Rhyhorn just wanted to see you off. It has known you since you were born!"],
               "leave": [20, 0]}]},
]

VANIVILLE = town(
    0, VANIVILLE_PEOPLE, VANIVILLE_SIGNS, {2: ("home", "home"), 4: ("house", "neighbors"), 6: ("house", "house_road")},
    rooms={
        "home": room(2, {6: [_say("Mom", "Mom: Say hello to the neighbours! They're right outside, I bet.",
                                  condition=["not:xy_letter"]),
                             _say("Mom ", "Mom: Our Rhyhorn and I used to race, you know. I want you to feel that close to your Pokemon.",
                                  condition=["xy_letter"])],
                         5: _say("Fletchling", "Fletchling: Cheerp cheerp!")},
                     {}, box=HOME_BOX, stairs={(10, 9): ("^", "ROOM:bedroom"), (11, 9): ("^", "ROOM:bedroom")},
                     scenes=HOME_SCENES),
        "bedroom": room(2, {}, {}, box=BEDROOM_BOX,
                        stairs={(9, 6): ("v", "ROOM:home"), (9, 7): ("v", "ROOM:home")}, scenes=BEDROOM_SCENES),
        "neighbors": room(4, {0: [_say("Neighbour", "Welcome to Vaniville! We have a daughter about your age, Serena. I hope you'll be friends.",
                                       condition=[BOY]),
                                  _say("Neighbour ", "Welcome to Vaniville! We have a son about your age, Calem. I hope you'll be friends.",
                                       condition=[GIRL])]},
                          {}, links={5: ("^", "ROOM:neighbors_2f")}),
        "neighbors_2f": room(5, {}, {}, links={4: ("v", "ROOM:neighbors")}),
        "house_road": room(6, {0: _say("Old man", "Running Shoes! When I see a pair I can't help humming that old jingle: dash, dash, dash!"),
                               1: _say("Dad", "When the time comes, I hope my son gets a Pokemon too. A journey helps you grow up.")},
                           {}, links={7: ("^", "ROOM:house_road_2f")}),
        "house_road_2f": room(7, {0: _say("Mother upstairs", "My boy adores that Rhyhorn your mother brought along. That's how children come to admire Trainers, isn't it?"),
                                  1: _say("Boy upstairs", "That Rhyhorn's super-duper big! I wonder how it does in battle!")},
                              {}, links={6: ("v", "ROOM:house_road")}),
    },
    edges={258: "KALOS_ROUTE_1"},
    scenes=TOWN_SCENES,
)

# ----------------------------------------------------------------------------------------------------------- Route 1
ROUTE_1 = route(258, {}, {}, edges={0: "VANIVILLE_TOWN", 8: "AQUACORDE_TOWN"})

# ---------------------------------------------------------------------------------------------------- Aquacorde Town
# Zones (X): 8 the town; 9 the house with the healer, 10 the Potion shop (east), 11 the Poke Ball shop (west).
OUTSIDE.update({9: 8, 10: 8, 11: 8})
TABLE = ["not:xy_aquacorde_done"]
AQUACORDE_PEOPLE = {
    1: _say("Boy by the river", "Hey, Trainer! Step into tall grass and wild Pokemon jump out. Your partner will battle for you!"),
    2: _say("Girl on the bridge", "Do you love Pokemon? Me too! Aren't they great?"),
    7: _say("Shop helper", "Want to look fashionable? The boutique in Santalune City has all the newest things!"),
    8: _say("Old man by the fountain", "If you see a sign, read it! The photo spot ones are my favourite."),
    9: _say("Woman on the square", "My Pokemon and I are going to train really hard!"),
    10: _say("Woman by the cafe", "I play with my Pokemon and pet it every day!"),
}
AQUACORDE_SIGNS = {17: ["AQUACORDE TOWN", "Water and civilization in harmony."],
                   16: ["TRAINER TIPS", "Pokemon gain Experience Points and grow stronger by battling."]}
AQUACORDE_SCENES = [
    {"trigger": {"zone": [18, 57, 23, 66]}, "condition": ["xy_met_neighbors", "not:received_starter_kalos"],
     "flag": "xy_meeting_place",
     "cast": [{"sheet": "kx_shauna.png", "from": [9, 57], "to": "player", "stay": True,
               "lines": ["Shauna: Hey, over here! We were just talking about you! Come and sit down.",
                         "Shauna: Everyone, this is our new neighbour! And this is Tierno, he's a dancer.",
                         "Shauna: And Trevor. He gets perfect scores on every test, but he's a little shy.",
                         "Tierno: Nice to meet ya! Hey, can we see the Pokemon now?",
                         "Tierno: The professor sent three. You get to pick first!"],
               "then": "event:xy_starter"}]},
    {"trigger": "enter", "condition": ["received_starter_kalos", "not:xy_pokedex_given"], "flag": "xy_pokedex_given",
     "cast": [{"sheet": "kx_trevor.png", "from": [11, 58], "to": "player", "stay": True,
               "lines": ["Shauna: I'll take the one that's weak to yours. And the last one's for our friend!",
                         "Trevor: Um, pardon me... the professor asked me to give you this. A Pokedex!",
                         "Trevor: It records every Pokemon you meet. He hopes we'll all travel Kalos and fill ours in."],
               "then": "event:xy_pokedex"},
              {"sheet": "kx_tierno.png", "from": [10, 58], "to": "player",
               "lines": ["Tierno: Lighten up, Trevs! Oh, and take this too. A letter from the professor, for your mom.",
                         "Tierno: OK! Errand done. Trevs and I are off to find some Pokemon!"],
               "then": "event:xy_letter", "leave": [20, 0]},
              {"as": 0, "lines": ["Trevor: In Kalos, the kids the professor chooses carry a Pokedex. But give that letter to your mom first!"],
               "leave": [20, 0]}]},
    {"trigger": {"zone": [18, 63, 23, 66]}, "condition": ["xy_pokedex_given", "not:xy_shauna_battle", "not:xy_shauna_battled"],
     "flag": "xy_shauna_battle",
     "cast": [{"sheet": "kx_shauna.png", "from": [9, 57], "to": "player",
               "lines": ["Shauna: Wait up! You're going to be my first ever opponent!",
                         "Shauna: OK, partner, it's our first battle. Let's win it with style!"],
               "then": "event:xy_shauna_battle", "stay": True}]},
    {"trigger": "enter", "condition": ["xy_shauna_battled", "not:xy_aquacorde_done"], "flag": "xy_aquacorde_done",
     "cast": [{"sheet": "kx_shauna.png", "from": [9, 57], "to": "player", "heal": True,
               "lines": ["Shauna: You're amazing! Here, let me fix up your Pokemon.",
                         "Shauna: Say hi to your mom for me! I'm off to battle some wild Pokemon."],
               "leave": [20, 0]}]},
]

AQUACORDE = town(
    8, AQUACORDE_PEOPLE, AQUACORDE_SIGNS,
    {9: ("house", "healer"), 10: ("mart", "potion_shop"), 11: ("mart", "ball_shop")},
    rooms={
        "healer": room(9, {0: {"text": "Healer", "action": "HEAL"},
                           1: _say("Boy by the table", "A person whose Pokemon battle is called a Pokemon Trainer!"),
                           2: _say("Traveller", "Greetings, young traveller! Have you enough Potions?")},
                       {}),
        "potion_shop": room(10, {2: {"text": "Shop", "action": "SHOP"},
                                 0: _say("Woman by the shelves", "Give Potions to weakened Pokemon!"),
                                 1: _say("Girl by the door", "The Pokemon Center past Santalune Forest heals Pokemon for free!")},
                            {3: ["The shelves are packed with Potions!"]}),
        "ball_shop": room(11, {2: {"text": "Shop", "action": "SHOP"},
                               0: _say("Girl by the counter", "Bags are great! They sort everything you put in them by kind."),
                               1: _say("Boy by the door", "Pokemon you catch in a Poke Ball become your friends!")},
                          {}),
    },
    edges={258: "KALOS_ROUTE_1", 259: "KALOS_ROUTE_2"},
    scenes=AQUACORDE_SCENES,
)

# ----------------------------------------------------------------------------------------------------------- Route 2
ROUTE_2_SCENES = [
    {"trigger": {"zone": [3, 37, 15, 38]}, "condition": ["received_starter_kalos", "not:xy_route2_lesson", BOY],
     "flag": "xy_route2_lesson",
     "cast": [{"sheet": "kx_serena.png", "from": [6, 30], "to": "player", "stay": True,
               "lines": ["Serena: Oh, hi! Come and learn how to catch Pokemon with me.",
                         "Shauna: Serena's mom and dad are amazing Trainers! That's why she knows so much.",
                         "Serena: My parents have nothing to do with it. Now watch carefully, you two.",
                         "(Serena throws a Poke Ball at a wild Pokemon... and catches it!)",
                         "Serena: Here, I'll share some Poke Balls with you both. Throw one near the Pokemon around here and you'll likely catch it."],
               "then": "event:xy_route2_balls", "leave": [8, 0]}]},
    {"trigger": {"zone": [3, 37, 15, 38]}, "condition": ["received_starter_kalos", "not:xy_route2_lesson", GIRL],
     "flag": "xy_route2_lesson",
     "cast": [{"sheet": "kx_calem.png", "from": [6, 30], "to": "player", "stay": True,
               "lines": ["Calem: Hi. Come and learn how to catch Pokemon with me.",
                         "Shauna: Calem's mom and dad are amazing Trainers! That's why he knows so much.",
                         "Calem: My parents have nothing to do with it. Now watch carefully, you two.",
                         "(Calem throws a Poke Ball at a wild Pokemon... and catches it!)",
                         "Calem: Here, I'll share some Poke Balls with you both. Throw one near the Pokemon around here and you'll likely catch it."],
               "then": "event:xy_route2_balls", "leave": [8, 0]}]},
]
ROUTE_2 = route(259, {1: _say("Shauna", "Shauna: If I find a cute Pokemon, I'll throw lots of Poke Balls at it! Then we'll be friends!",
                               condition=["xy_route2_lesson"])},
                {5: ["ROUTE 2", "Avance Trail"], 4: ["SANTALUNE FOREST AHEAD"]},
                edges={8: "AQUACORDE_TOWN"},
                exits={"^": ("SANTALUNE_FOREST", [(x, 2) for x in range(6, 11)])},
                trainers={0: ("Youngster Austin", 3)}, scenes=ROUTE_2_SCENES)

MAPS = {"VANIVILLE_TOWN": VANIVILLE, "KALOS_ROUTE_1": ROUTE_1, "AQUACORDE_TOWN": AQUACORDE, "KALOS_ROUTE_2": ROUTE_2}
