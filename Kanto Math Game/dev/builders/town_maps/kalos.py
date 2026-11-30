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
    if g.get("patches"):   # (X's flower patches: each colour its own wild table, xwild.py)
        m["wild_patches"] = g["patches"]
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

# ====================================================================================================== batch 1 (11-29)
# Santalune Forest to Viola's Gym, Route 3, Santalune City, Route 22's open part, Route 4 to Lumiose's gate. X's own
# grids, people, doors and scenes; what people say is X's, in our own words. Item balls: Serebii's PokeEarth lists
# (X keeps no ball contents in its data), matched to X's balls by where Serebii says they lie.
LOOK.update({40: "kx_preschooler_f.png", 42: "kx_preschooler_m.png", 71: "kx_lass.png", 68: "kx_pokefan_m.png",
             44: "kx_school_girl_t.png", 48: "kx_school_boy_t.png", 69: "kx_pokefan_f.png", 75: "kx_roller_f.png",
             76: "kx_roller_m.png", 78: "kx_rising_star_f.png", 89: "kx_rising_star_m.png", 79: "kx_ace_f.png",
             90: "kx_ace_m.png", 103: "kx_gardener.png", 15: "kx_viola.png", 59: "kx_nurse.png", 61: "kx_gym_guide.png",
             139: "kx_sina.png", 140: "kx_dexio.png", 154: "kx_alexa.png", 52: "kx_man_2.png", 55: "kx_woman_1.png",
             63: "kx_stylist_1.png", 64: "kx_man_1.png", 70: "kx_schoolgirl.png", 124: "kx_stylist.png",
             125: "kx_beauty.png", 8192: "b2_item_ball.png"})
# (11-29: X's trainers name these models' classes - Lass is 71, Preschoolers 40 / 42, Poke Fan 68 / 69 - so the pilot's
# guesses for 40, 42, 68 and 71 were put right here)


def _ball(label, item, flag, count=1, name=None, **kw):
    out = {"text": label, "action": "EVENT", "no_tag": True, "flag_condition": "not " + flag,
           "event": {"lines": ["You found %s!" % (name or item.replace("_", " ").title())], "gift_item": {item: count},
                     "flag": flag}}
    out.update(kw)
    return out


def _gift(text, lines, item, flag, done, count=1, **kw):
    out = {"text": text, "action": "EVENT", "event": {"lines": list(lines), "gift_item": {item: count}, "flag": flag,
                                                      "done": list(done)}}
    out.update(kw)
    return out


def _gym_trainer(n, name, cls, sprite, team, levels, intro, won, moves=None):
    b = {"name": name, "class": cls, "sprite": sprite, "team": team, "levels": levels, "rewards": {"balls": 2},
         "dialogue": {"player_won": [won]}}
    if moves:
        b["movesets"] = moves
    return {"text": name, "action": "EVENT", "event": {"lines": [intro], "battle": b,
                                                       "flag": "gym_trainer_SANTALUNE_CITY_%d" % n, "done": [won]}}


def _wall_from(m, y0):
    """Shut a map off from row y0 down (the part past the water: a later batch, Surf)."""
    m["art"] = [r if y < y0 else "c" * len(r) for y, r in enumerate(m["art"])]
    return m


def _stairstep(m, y0=0):
    """Viola's web: X's strands run on the slant, tile corner to tile corner, and X walks them in eight directions. Ours
    walks in four, so each slanted step gets the one tile beside it opened (the side that touches no other strand),
    keeping X's way through the web - Jordan's rule: follow the game where we can, decide from the game where we can't."""
    rows = [list(r) for r in m["art"]]
    h, w = len(rows), len(rows[0])
    op = lambda x, y: 0 <= x < w and 0 <= y < h and rows[y][x] != "c"   # noqa: E731
    for y in range(max(0, y0), h - 1):
        for x in range(w):
            if not op(x, y):
                continue
            for dx in (-1, 1):
                X, Y = x + dx, y + 1
                if not op(X, Y) or op(X, y) or op(x, Y):
                    continue
                def crowd(cx, cy):
                    return sum(op(cx + a, cy + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                cx, cy = min(((x, Y), (X, y)), key=lambda c: crowd(*c))
                rows[cy][cx] = "."
    m["art"] = ["".join(r) for r in rows]
    return m


# --------------------------------------------------------------------------------------------------- Santalune Forest
# Zone 286: in from Route 2 (south, X's warp 0), out to Route 3 (north-west, warp 1). Your friends spread out through
# the trees; Shauna catches you up at the way in, your rival waits by the way out with Tierno and Trevor.
FOREST_FRIENDS = ["xy_forest_entered", "not:xy_forest_done"]
FOREST_PEOPLE = {
    0: _say("Schoolboy by the path", "If your Pokemon are getting weak, give them a Potion. That's what they're for!"),
    1: _say("Youngster in the grass", "The Pokemon around here keep jumping out at me! A forest is great for training."),
    3: _say("Tierno", "Tierno: The way Pokemon move is incredible! I want to put that spirit into my dancing!",
            condition=FOREST_FRIENDS),
    4: _say("Trevor", "Trevor: First I'll observe. Then... into the tall grass!", condition=FOREST_FRIENDS),
    5: _rival("Rival", "Do you have enough Poke Balls? Here, take one. No need to be shy.",
              condition=FOREST_FRIENDS + ["not:xy_forest_ball"]) +
       _rival("Rival ", "Santalune Forest... a good place to test my skills.", condition=FOREST_FRIENDS + ["xy_forest_ball"]),
    6: _ball("Poke Ball deep in the trees", "POTION", "xy_ball_forest_1", name="a Potion"),
    7: _ball("Poke Ball beside the lass", "balls", "xy_ball_forest_2", name="a Poke Ball"),
    8: [_ball("Poke Ball near the way in", "PINSIRITE", "xy_ball_forest_mega", name="the Pinsirite",
              condition=["world:kalos_story:version_x"]),
        _ball("Poke Ball near the way in ", "HERACRONITE", "xy_ball_forest_mega", name="the Heracronite",
              condition=["world:kalos_story:version_y"])],
    9: _ball("Poke Ball by the grass", "POTION", "xy_ball_forest_4", name="a Potion"),
    10: _ball("Poke Ball in the corner", "ANTIDOTE", "xy_ball_forest_5", name="an Antidote"),
}
# (the rival's Poke Ball: X's gift, given as the one ball it is)
for _o in FOREST_PEOPLE[5][:2]:
    _o["event"].update({"gift_item": {"balls": 1}, "flag": "xy_forest_ball"})
FOREST_SCENES = [
    {"trigger": {"zone": [32, 64, 37, 67]}, "condition": ["not:xy_forest_entered"], "flag": "xy_forest_entered",
     "cast": [{"sheet": "kx_shauna.png", "from": [34, 69], "to": "player",
               "lines": ["Shauna: Wait up! Let's walk through together. I bet something exciting happens if I stick with you!",
                         "Shauna: Oh, and look what I found! Here, it's for you. A Paralyze Heal!",
                         "Shauna: If your Pokemon get hurt, come and find me. I'll be around!"],
               "then": "event:xy_forest_paralyze_heal", "leave": [20, 40]}]},
    {"trigger": {"zone": [1, 8, 6, 12]}, "condition": ["xy_forest_entered", "not:xy_forest_done", BOY],
     "flag": "xy_forest_done",
     "cast": [{"sheet": "kx_serena.png", "from": [3, 4], "to": "player", "stay": True,
               "lines": ["Serena: So you got here first. Seems my new neighbour has a lot of potential."]},
              {"sheet": "kx_tierno.png", "from": [2, 4], "to": "player", "stay": True,
               "lines": ["Tierno: Pokemon move so well! I want to dance like that!",
                         "Trevor: Tierno... could you think about something besides how Pokemon move, for once?",
                         "Shauna: We're all here! Let's go to Santalune City!"], "leave": [3, 0]},
              {"as": 0, "leave": [3, 0]}]},
    {"trigger": {"zone": [1, 8, 6, 12]}, "condition": ["xy_forest_entered", "not:xy_forest_done", GIRL],
     "flag": "xy_forest_done",
     "cast": [{"sheet": "kx_calem.png", "from": [3, 4], "to": "player", "stay": True,
               "lines": ["Calem: So you're the first to arrive. My new neighbour has a lot of potential."]},
              {"sheet": "kx_tierno.png", "from": [2, 4], "to": "player", "stay": True,
               "lines": ["Tierno: Pokemon move so well! I want to dance like that!",
                         "Trevor: Tierno... could you think about something besides how Pokemon move, for once?",
                         "Shauna: We're all here! Let's go to Santalune City!"], "leave": [3, 0]},
              {"as": 0, "leave": [3, 0]}]},
]
SANTALUNE_FOREST = route(
    286, FOREST_PEOPLE, {15: ["SANTALUNE FOREST", "Keep an eye out for dropped items!"]},
    exits={"v": ("KALOS_ROUTE_2", [(x, 70) for x in range(32, 37)]), "^": ("KALOS_ROUTE_3", [(x, 2) for x in range(1, 6)])},
    trainers={12: ("Lass Anna", 3), 13: ("Lass Lise", 3), 14: ("Youngster Joey", 3)}, scenes=FOREST_SCENES)

# ----------------------------------------------------------------------------------------------------------- Route 3
# Zone 260 (Ouvert Way): out of the forest (south-east, warp 0) to Santalune City (north). Your friends talk plans just
# outside the forest; your rival hands out the Adventure Rules, then everyone goes their own way.
ROUTE_3_SCENES = [
    {"trigger": "enter", "condition": ["xy_forest_done", "not:xy_route3_rules", BOY], "flag": "xy_route3_rules",
     "cast": [{"sheet": "kx_serena.png", "from": [23, 29], "to": "player", "stay": True,
               "lines": ["Shauna: What are you all going to do now?",
                         "Trevor: Look for Pokemon, of course! The professor asked us to fill the Pokedex, and different Pokemon live in different places.",
                         "Serena: I'm going to Santalune City's Gym to battle the Gym Leader. That's how Trainers find out how good they really are.",
                         "Shauna: Wow! You sure know a lot!",
                         "Serena: My mom and dad taught me a lot. Here: I wrote down ten tips every Trainer should know. The Adventure Rules!",
                         "Serena: If something puzzles you, look in those."],
               "then": "event:xy_adventure_rules", "leave": [4, 0]}]},
    {"trigger": "enter", "condition": ["xy_forest_done", "not:xy_route3_rules", GIRL], "flag": "xy_route3_rules",
     "cast": [{"sheet": "kx_calem.png", "from": [23, 29], "to": "player", "stay": True,
               "lines": ["Shauna: What are you all going to do now?",
                         "Trevor: Look for Pokemon, of course! The professor asked us to fill the Pokedex, and different Pokemon live in different places.",
                         "Calem: I'm going to Santalune City's Gym to take on the Gym Leader. That's how Trainers test their strength.",
                         "Shauna: Wow! You sure know a lot!",
                         "Calem: I learned a lot from others. Here: ten tips every Trainer should know. The Adventure Rules.",
                         "Calem: Look in those if you're ever confused."],
               "then": "event:xy_adventure_rules", "leave": [4, 0]}]},
]
ROUTE_3 = route(
    260, {0: _say("Girl by the path", "They say having Pokemon at your side broadens your horizons. What could that mean?"),
          6: _ball("Poke Ball below the ledge", "SUPER_POTION", "xy_ball_route3_1", name="a Super Potion"),
          7: _ball("Poke Ball by the north exit", "REVIVE", "xy_ball_route3_2", name="a Revive"),
          8: _ball("Poke Ball across the pond", "DAWN_STONE", "xy_ball_route3_3", name="a Dawn Stone")},
    {6: ["ROUTE 3", "Ouvert Way"]},
    edges={53: "SANTALUNE_CITY"}, exits={"v": ("SANTALUNE_FOREST", [(x, 35) for x in range(22, 27)])},
    trainers={10: ("Schoolboy Brighton", 3), 11: ("Preschooler Oliver", 3), 12: ("Preschooler Ella", 3),
              13: ("Schoolgirl Bridget", 3)}, scenes=ROUTE_3_SCENES)

# ---------------------------------------------------------------------------------------------------- Santalune City
# Zones (X): 53 the city; 54 the Pokemon Center; 55 the Gym's front hall, 56 Viola's Gym (up the pole); 57 the
# boutique (walk in, no clothes yet: Jordan 11-29); 58-61 houses; 62 the Trainers' School.
OUTSIDE.update({54: 53, 55: 53, 57: 53, 58: 53, 59: 53, 60: 53, 61: 53, 62: 53})
RINKA = {"text": "Roller Skater Rinka", "action": "EVENT", "_look": "sheet:kx_roller_f.png", "event": {
    "lines": ["Rinka: Hey, stranger! Isn't zooming round town on Roller Skates the best?",
              "Rinka: ...Wait, you don't even own a pair? Then beat me in a battle and they're yours!"],
    "battle": {"name": "Roller Skater Rinka", "class": "ROLLER_SKATER", "sprite": "orre_roller_boy_kaib.png",
               "team": [263], "levels": [7], "rewards": {"balls": 2, "ROLLER_SKATES": 1},
               "dialogue": {"player_won": ["Rinka: W-wow! You might be stronger than a Gym Leader! Here: one spiffy pair of Roller Skates, as promised!",
                                           "Rinka: They snap right onto your shoes. Off you go: glide!"]}},
    "flag": "xy_rinka_skates", "done": ["Rinka: Pokemon or Roller Skates, speed is everything!"]}}
ALEXA_SCENE = {"trigger": {"zone": [16, 4, 22, 7]}, "condition": ["has_bug_badge", "not:xy_alexa"], "flag": "xy_alexa",
               "cast": [{"sheet": "kx_alexa.png", "from": [21, 8], "to": "player",
                         "lines": ["???: Oh, you're one of the kids Professor Sycamore gave a Pokemon to, aren't you?",
                                   "???: And you've a Bug Badge! To beat Viola at your age... you really are something.",
                                   "Alexa: I'm Alexa, a journalist. The Gym Leader you just beat, Viola, is my younger sister.",
                                   "Alexa: Here's something to celebrate your first Badge. An Exp. Share!",
                                   "Alexa: Switch it on (it's in your Options) and your whole team earns Exp. Points, even those who never battle.",
                                   "Alexa: I work at the big publishing house in Lumiose City. Drop by if you have a scoop for me!"],
                         "leave": [20, 0]}]}
SANTALUNE_PEOPLE = {
    0: _say("Little girl in the square", "Walking through tall grass is so much fun! All kinds of Pokemon jump out at you!"),
    1: _say("Schoolgirl by the cafe", "Pokemon sure are mysterious! I learned all kinds of things at the Trainers' School."),
    2: _say("Schoolgirl on the corner", "Master the type matchups, and even strong opponents will be a breeze!"),
    3: _say("Poke Fan by the gate", "Pokemon love yummy treats just as much as you or me!"),
    6: _say("Man by the Pokemon Center", "Have you peeked into the boutique beside the Pokemon Center? They have lovely hats!"),
    7: _say("Lass by the school", "What can Trainers do to reward their Pokemon for working hard?"),
}
SANTALUNE_SIGNS = {11: ["SANTALUNE CITY", "A traditional city."],
                   12: ["SANTALUNE CITY POKEMON GYM", "Leader: Viola",
                        "The camerawoman who never lets a single smile escape her focus."],
                   13: ["TRAINERS' SCHOOL", "Brush up on Pokemon basics!"],
                   10: ["TRAINER TIPS", "The Pokemon at the top of your list is the first one out in battle!"],
                   14: ["DRINKS", "Cafe au lait - Chocolat chaud - Limonade"]}

GYM_LOBBY = room(55, {0: [_say("Gym guide", "Welcome to Santalune City's Gym, future Champ! Your first Gym, huh? Thrilled? Pumped?",
                                "Hop on that pole there and it'll take you up to the Gym Leader.",
                                "Oh, and everyone in this Gym uses Bug-type Pokemon. Got it?", condition=["not:has_bug_badge"]),
                           _say("Gym guide ", "Whoa-ho-ho! Look at that Bug Badge! Nice, future Champ!",
                                "Heal up at the Pokemon Center, then head to the Pokemon Lab in Lumiose City and show the professor!",
                                condition=["has_bug_badge"])]},
                 {5: ["SANTALUNE CITY POKEMON GYM", "Gym Leader: Viola"],
                  9: ["Viola's photographs are on show in the gallery."],
                  10: ["\"Nectar's Siren Song\"", "Photographer: Viola"], 11: ["\"To Be Evolved\"", "Photographer: Viola"]},
                 box=(14, 19, 27, 33), stairs={(6, 6): ("^", "ROOM:gym")})
GYM = room(56, {0: [{"text": "Gym", "action": "GYM", "_look": "sheet:kx_viola.png", "condition": ["not:has_bug_badge"]},
                    _say("Viola", "Viola: The world you see through a lens, and the world you see with a Pokemon by your side...",
                         "Viola: The same world can look completely different, depending on your view.",
                         condition=["has_bug_badge"])],
                6: _gym_trainer(1, "Lass Charlotte", "LASS", "lass.png", [14, 415], [7, 9],
                                "Lass Charlotte: Caught in the web? Then you're my prey!",
                                "Lass Charlotte: My Bug Pokemon got squashed...", {"14": ["HARDEN", "POISON-STING"], "415": ["GUST"]}),
                7: _gym_trainer(2, "Youngster David", "YOUNGSTER", "youngster.png", [165], [10],
                                "Youngster David: Bug Pokemon are the coolest! Let me show you!",
                                "Youngster David: Aww... I'll catch a stronger Bug next time."),
                8: _gym_trainer(3, "Youngster Zachary", "YOUNGSTER", "youngster.png", [665], [10],
                                "Youngster Zachary: Viola's web is tough to get across, and so am I!",
                                "Youngster Zachary: You got through me... Viola's waiting at the top.",
                                {"665": ["HARDEN", "TACKLE"]})},
           {1: ["Viola's latest photograph: a Vivillon on the wing."]},
           stairs={(16, 3): ("^", "ROOM:gym_lobby"), (16, 60): ("v", "ROOM:gym_lobby")})
_stairstep(GYM, 30)

SANTALUNE = town(
    53, SANTALUNE_PEOPLE, SANTALUNE_SIGNS,
    {54: ("center", "center"), 55: ("gym", "gym_lobby"), 57: ("house", "boutique"), 58: ("house", "house_cafe"),
     59: ("house", "house_badges"), 60: ("house", "house_trade"), 61: ("house", "house_east"), 62: ("house", "school")},
    rooms={
        "center": room(54, {3: {"text": "Nurse", "action": "HEAL"}, 1: {"text": "Shop", "action": "SHOP"},
                            6: {"text": "Shop ", "action": "SHOP"},
                            0: _say("Gardener at the PC", "Pokemon Centers are great! The lady at the counter heals your Pokemon, and that PC keeps the ones you catch."),
                            2: _say("Tierno", "Tierno: Oh, hey! I'm going to teach my Pokemon some sweet new dance moves!",
                                    condition=["not:has_bug_badge"]),
                            7: _say("Girl by the window", "Did you see any Pikachu in Santalune Forest? I really want to be friends with one!"),
                            8: _say("Girl by the window ", "I found my Pikachu in Santalune Forest! Pika, pika!"),
                            9: _say("Woman by the sofa", "Pokemon are easier to catch if you put them to sleep or paralyze them first!")},
                       {}),
        "gym_lobby": GYM_LOBBY,
        "gym": GYM,
        "boutique": room(57, {0: _say("Girl by the hats", "This shop does hats and accessories. Should I get one with a little something on it? I can't decide..."),
                              1: _say("Woman by the mirror", "Every boutique in Kalos stocks something different, you know."),
                              2: _say("Shop assistant", "Welcome! Our new season's collection is still on its way, I'm afraid.",
                                      "Do look around in the meantime!")},
                         {}),
        "house_cafe": room(58, {0: _say("Woman in the kitchen", "When a Pokemon starts evolving and you don't want it to, press B! It gets a surprise and stops."),
                                1: _say("Poke Fan by the table", "If you love your Pokemon, you'll stay close even when it changes its look.",
                                        "You and your partner? Just getting to know each other, I'd say. You'll understand each other much better soon!")},
                           {}),
        "house_badges": room(59, {0: _say("Boy who knows Badges", "So many great Gym Badges to earn in Kalos!",
                                          "With a Bug Badge, Pokemon up to Lv. 30 will obey you without question."),
                                  1: _say("Girl by the shelf", "Santalune's Gym Leader is the fantastic photographer Viola!",
                                          "I'll have to find some Bug Pokemon if I want my pictures shown in the Gym!")},
                             {}),
        "house_trade": room(60, {0: {"text": "Trader", "action": "EVENT", "event": {
                                      "lines": ["Trading Pokemon makes us acquaintances! How about it? Your Bunnelby for my Farfetch'd?",
                                                "Pokemon trade! Off they go, and back they come!"],
                                      "trade": {"want": 659, "give": 83}, "flag": "xy_trade_farfetchd",
                                      "fail": ["What I'm really looking for is a Bunnelby. If you ever find one, come see me!"],
                                      "done": ["Pokemon and their Trainers are like two hearts beating as one. I'll take great care of your Bunnelby!"]}},
                                 1: _say("Boy by the door", "Traded Pokemon grow fast! But without enough Gym Badges, they might not listen to you."),
                                 2: _say("Poke Fan by the window", "Nothing to buy at the shops? Get more Gym Badges! The more you have, the more you can buy!")},
                            {}),
        "house_east": room(61, {0: _say("Man by the stairs", "I still remember my first adventure: all the way to the next town with my Pokemon. My heart's still racing!"),
                                1: _gift("Grown-up by the window",
                                         ["I'm a real grown-up, you see, so I've picked up lots of Great Balls. Here, I'll share one!"],
                                         "GREAT_BALL", "xy_great_ball_santalune",
                                         ["A Great Ball is just a really great Poke Ball! It makes Pokemon even easier to catch!"])},
                           {}),
        "school": room(62, {3: {"text": "Teacher", "action": "EVENT", "event": {
                                 "lines": ["Teacher: Oho! A new face! Take these with you on your way: an X Attack, and an X Defense!",
                                           "Teacher: They're for battles. Use the right item at the right moment and you can save your partner in a pinch!"],
                                 "gift_item": {"X_ATTACK": 1, "X_DEFENSE": 1}, "flag": "xy_school_gift",
                                 "done": ["Teacher: Knowing your items is half of every battle!"]}},
                            0: _say("Student at the back", "Even when you catch a wild Pokemon, the Pokemon in your team still grow!"),
                            1: _say("Schoolboy by the desk", "Type matchups... Water beats Fire, Fire beats Grass, and Grass beats Water. Right!"),
                            2: _say("Schoolgirl at the board", "Your Pokemon are holding items, right? You know what you're doing!"),
                            4: _say("Girl by the shelf", "Moves have types too! When a Pokemon uses a move of its own type, the move gets stronger!")},
                       {1: ["The whiteboard explains status problems.",
                            "POISON: loses HP as it battles, even after. Cure it with an Antidote.",
                            "PARALYSIS: slower, and sometimes can't move. Paralyze Heal.",
                            "SLEEP: can't attack until it wakes. Awakening.",
                            "BURN: weaker attacks, loses HP. Burn Heal.  FROZEN: can't move at all. Ice Heal."]}),
    },
    edges={261: "KALOS_ROUTE_4", 285: "KALOS_ROUTE_22", 260: "KALOS_ROUTE_3"},
    extra_people=[(54, 4, RINKA)],
    scenes=[ALEXA_SCENE],
)

# ----------------------------------------------------------------------------------------------------------- Route 4
# Zone 261 (Parterre Way): the garden road north from Santalune to Lumiose's gate (X's warp to zone 70; Lumiose is
# batch 2). Sina and Dexio wait by the gate to take you to the professor's lab.
ROUTE_4_SCENES = [
    {"trigger": {"zone": [13, 11, 22, 12]}, "condition": ["not:xy_sina_dexio"], "flag": "xy_sina_dexio",
     "cast": [{"sheet": "kx_sina.png", "from": [16, 6], "to": "player", "stay": True,
               "lines": ["???: Hello there! Have you ever heard of a Pokemon called Flabebe?",
                         "???: It's a Fairy-type Pokemon! Fairy is a new type, only just classified, and it turned the whole type-matchup chart on its head!",
                         "Sina: I'm Sina! It's a beautiful name for a beautiful lady!"]},
              {"sheet": "kx_dexio.png", "from": [18, 6], "to": "player", "stay": True,
               "lines": ["Dexio: I'm Dexio. Two years ago, Professor Sycamore gave me a Pokedex. You could call me a veteran.",
                         "Dexio: We're battling Fairy-type Pokemon against the other types, at the professor's request.",
                         "Dexio: The lab is in Lumiose City, just through this gate. We'll show you the way. Come along!"]}]},
]
ROUTE_4 = route(
    261, {8: _say("Sina", "Sina: Lumiose City is just through that gate! Come on!", condition=["xy_sina_dexio"]),
          9: _say("Dexio", "Dexio: The professor is expecting you.", condition=["xy_sina_dexio"]),
          1: _ball("Poke Ball in the east maze", "SUPER_POTION", "xy_ball_route4_1", name="a Super Potion"),
          2: _ball("Poke Ball in the west maze", "REPEL", "xy_ball_route4_2", name="a Repel"),
          3: _ball("Poke Ball in the east maze ", "GREAT_BALL", "xy_ball_route4_3", name="a Great Ball"),
          4: _ball("Poke Ball in the west maze ", "ANTIDOTE", "xy_ball_route4_4", name="an Antidote"),
          5: _ball("Poke Ball in the flowerbed", "POISON_BARB", "xy_ball_route4_5", name="a Poison Barb"),
          6: _ball("Poke Ball in the north-west", "NET_BALL", "xy_ball_route4_6", name="a Net Ball"),
          7: _ball("Poke Ball in the north-east", "ETHER", "xy_ball_route4_7", name="an Ether")},
    {3: ["PERLE FOUNTAIN", "Acceptance creates harmony."]},
    edges={53: "SANTALUNE_CITY"}, exits={"^": ("LUMIOSE_GATE_SOUTH", [(x, 1) for x in range(16, 19)])},
    trainers={10: ("Roller Skater Roland", 3), 11: ("Roller Skater Calida", 3), 12: ("Poke Fan Gabe", 3),
              13: ("Poke Fan Agnes", 3), 14: ("Gardener Wheaton", 3), 15: ("Gardener Fabian", 3),
              16: ("Gardener Grover", 3), 17: ("Preschooler Adrian", 3), 18: ("Preschooler Mia", 3)},
    scenes=ROUTE_4_SCENES)

# ---------------------------------------------------------------------------------------------------------- Route 22
# Zone 285 (Detourner Way): east from Santalune to the gate for Lumiose (X's warp to zone 321). Only its open part for
# now: south of the river (the Ace Trainers, the Chamber of Emptiness's side) needs Surf - shut off till that batch.
ROUTE_22 = _wall_from(route(
    285, {2: _say("Rising Star by the trees", "Want to raise a weak Pokemon fast? Put it at the top of your team, then switch it out for a strong one as soon as the battle starts!"),
          3: _say("Rising Star by the bank", "I was Grace's biggest fan, the famous Rhyhorn racer! I followed her races all over the world!"),
          4: _say("Rising Star by the ledge", "See this little ledge? Jump it for a shortcut!",
                  "But it's one way! Hop over by accident and you'll have to go the long way back."),
          5: _ball("Poke Ball between the ledges", "SUPER_POTION", "xy_ball_route22_1", name="a Super Potion"),
          6: _ball("Poke Ball by the west exit", "ELIXIR", "xy_ball_route22_2", name="an Elixir")},
    {1: ["ROUTE 22", "Detourner Way"], 4: ["TRAINER TIPS", "In battle, check your moves' power and accuracy before you choose!"]},
    edges={53: "SANTALUNE_CITY"}, exits={">": ("LUMIOSE_CITY", [(66, y) for y in range(25, 30)])},
    trainers={13: ("Lass Elin", 3), 14: ("Lass Elsa", 3), 16: ("Rising Star Loic", 3), 17: ("Rising Star Louise", 3),
              18: ("Schoolboy Rabbie", 3), 19: ("Schoolgirl Mackenzie", 3)}), 35)

# ====================================================================================================== batch 2 (11-29)
# Lumiose City, first visit (X's south side: a blackout keeps the north and the avenues shut). As X splits it (Jordan
# 11-29): South Boulevard's two zones from X's rails (63: from Route 4's gate round to the Lab and the Center; 64: the west
# side, Cafe Soleil, round to Route 5's gate), each a walked town; the gates are places of their own. The avenues' and
# North Boulevard's mouths are left shut (the blackout), as X has them on a first visit; Vernal Avenue and the rest of the
# plaza grid come with batch 7, with the north.
LOOK.update({6: "kx_sycamore.png", 10: "kx_diantha.png", 23: "kx_lysandre.png", 53: "kx_backpacker.png",
             62: "kx_clerk.png", 95: "kx_scientist_f.png", 96: "kx_scientist_m.png", 119: "kx_mr_bonding.png",
             49: "kx_waitress.png", 114: "kx_gentleman.png", 58: "kx_punk_f.png", 65: "kx_stylist_1.png",
             85: "kx_tourist_m.png", 101: "kx_man_1.png", 102: "kx_beauty.png", 166: "kx_woman.png", 88: "kx_man.png",
             92: "kx_beauty_t.png"})
OUTSIDE.update({75: 63, 83: 63, 86: 63, 88: 63, 107: 63, 141: 63, 124: 64, 125: 64, 142: 64, 91: 64, 144: 64})
LAB_DONE = ["xy_lab_done"]


def gate(z, people, exits, scenes=None):
    """A gate building as its own place (X's gates hold story: Dexio's TM, Mr. Bonding): the room's tiles, its two ways
    out ({char: (area, [(x, y)...])}) straight onto the places either side."""
    g = _geo(z)
    rows, ppl, sg = _place(g, people, {})
    out = {}
    for ch, (target, tiles) in exits.items():
        for x, y in tiles:
            rows[y][x] = ch
        out[ch] = target
    m = {"theme": "room", "art": ["".join(r) for r in rows], "exits": out, "buildings": {}, "roofs": _picture(g),
         "people": ppl, "signs": sg, "rooms": {}, "inside": {}, "edge_to": {}}
    if scenes:
        m["scenes"] = scenes
    return m


# ------------------------------------------------------------------------------------------- the gate from Route 4 (70)
GATE_SOUTH = gate(
    70, {0: _say("Backpacker", "Lumiose is the biggest city in Kalos... and there's still so much of it I haven't seen."),
         1: _say("Gate guard", "Welcome to Lumiose City, the City of Light!"),
         2: _say("Sina", "Sina: Right through this gate and you're in Lumiose! Go on!", condition=["xy_dexio_tm"]),
         3: _say("Dexio", "Dexio: The lab is on South Boulevard. Sina will show you.", condition=["xy_dexio_tm"])},
    {"^": ("LUMIOSE_CITY", [(x, 0) for x in range(4, 7)]), "v": ("KALOS_ROUTE_4", [(x, 15) for x in range(4, 7)])},
    scenes=[{"trigger": "enter", "condition": ["xy_sina_dexio", "not:xy_dexio_tm"], "flag": "xy_dexio_tm",
             "cast": [{"sheet": "kx_dexio.png", "from": [6, 5], "to": "player", "stay": True,
                       "lines": ["Dexio: So, how are you and your partner getting along? ...I can tell. You're close already.",
                                 "Dexio: Then this is for you: TM27, Return. The stronger your bond, the stronger the move."],
                       "then": "event:xy_dexio_tm"}]}])

# ----------------------------------------------------------------------------------- South Boulevard, east half (63)
LAB = room(83, {6: _say("Receptionist", "Welcome to the Sycamore Pokemon Laboratory. The professor researches Pokemon Evolution."),
                0: _say("Assistant by the shelves", "The professor has taught so many people about Pokemon!"),
                7: _say("Dexio", "Dexio: The professor is on the third floor. Hop in the lift!", condition=["not:xy_lab_done"])},
           {}, stairs={(9, 1): ("g", "ROOM:lab_3f"), (13, 1): ("h", "ROOM:lab_2f")},
           scenes=[{"trigger": "enter", "condition": LAB_DONE + ["not:xy_met_lysandre", cond], "flag": "xy_met_lysandre",
                    "cast": [{"sheet": "kx_lysandre.png", "from": [4, 9], "to": "player",
                              "lines": ["???: Ah, and here is one of them now... You have a Pokedex from the professor.",
                                        "???: How wonderful. You are one of the chosen ones.",
                                        "Lysandre: I am Lysandre. I've learned all I can about Pokemon, to help build a brighter future.",
                                        "Lysandre: Professor Sycamore has taught me so much. This world must become a better place...",
                                        "Lysandre: ...and those chosen to make it so must work tirelessly. My wish? A more beautiful world.",
                                        "Lysandre: I'll be off. Give the professor my best."], "leave": [11, 12]},
                             {"sheet": "kx_sina.png", "from": [5, 10], "leave": [10, 12],
                              "lines": ["Sina: ...I wonder what kind of beautiful world Lysandre wants."]},
                             {"sheet": sheet, "from": [10, 4], "to": "player", "leave": [12, 12],
                              "lines": ["%s: There's something I want to talk to you about. I'll wait for you at Cafe Soleil, neighbour!" % who]}]}
                   for cond, sheet, who in ((BOY, "kx_serena.png", "Serena"), (GIRL, "kx_calem.png", "Calem"))])
LAB_2F = room(84, {1: _gift("Scientist by the plants", ["Being with Pokemon all the time is how you become good friends. Please use these!"],
                            "LUXURY_BALL", "xy_lab_luxury",
                            ["A Pokemon caught in a Luxury Ball becomes friendly more quickly."], count=5),
                   0: _say("Researcher", "The professor studies Evolution and change. They say he learned a lot from Professor Rowan in Sinnoh."),
                   2: _say("Inventor", "I'm developing a tool for my research. It's hard work! Please be patient."),
                   3: _say("Researcher by the desk", "Some Pokemon look different depending on whether they're male or female."),
                   4: _say("Boy by the machine", "Every Pokemon has an Ability. Some work in battle, some out in the field."),
                   5: _say("Girl by the window", "Battling in perfect step with my favourite Pokemon gives me chills!")},
              {}, stairs={(9, 1): ("g", "ROOM:lab_3f"), (13, 1): ("h", "ROOM:lab")})
SYCAMORE_HELLO = [
    "Sycamore: Fantastic! You're here! Thank you for coming all the way from Vaniville Town.",
    "Sycamore: I'm Professor Sycamore! How is your journey going? Met lots of Pokemon? Let me see your Pokedex...",
    "Sycamore: Well now, you DO have a certain je ne sais quoi! I have a good feeling about you.",
    "Sycamore: When I heard the Rhyhorn racer Grace and her family were moving to Vaniville, I thought: you should have a Pokemon and travel Kalos too!",
    "Shauna: Hi, Professor! Sorry to keep you waiting!",
]
LAB_3F_SCENES = [
    {"trigger": "enter", "condition": ["not:xy_sycamore_battled", BOY], "flag": "xy_sycamore_hello",
     "cast": [{"person": "Sycamore", "lines": SYCAMORE_HELLO},
              {"sheet": "kx_serena.png", "from": [19, 12], "to": "player", "stay": True,
               "lines": ["Serena: Sorry to have kept you waiting.",
                         "Sycamore: Fantastic! Now, let's all have a Pokemon battle! And your opponent... shall be me!",
                         "Shauna: A battle in the lab?! Why do YOU get to battle the professor?",
                         "Sycamore: Just so you know, I'm not that tough!"],
               "then": "event:xy_sycamore_battle"}]},
    {"trigger": "enter", "condition": ["not:xy_sycamore_battled", GIRL], "flag": "xy_sycamore_hello",
     "cast": [{"person": "Sycamore", "lines": SYCAMORE_HELLO},
              {"sheet": "kx_calem.png", "from": [19, 12], "to": "player", "stay": True,
               "lines": ["Calem: Sorry to have kept you waiting.",
                         "Sycamore: Fantastic! Now, let's all have a Pokemon battle! And your opponent... shall be me!",
                         "Shauna: A battle in the lab?! Why do YOU get to battle the professor?",
                         "Sycamore: Just so you know, I'm not that tough!"],
               "then": "event:xy_sycamore_battle"}]},
    {"trigger": "enter", "condition": ["xy_sycamore_battled", "not:xy_kanto_starter"], "who": "Sycamore",
     "lines": ["Sycamore: I think I've about figured you out! It'd be fantastic if you took another Pokemon along.",
               "Sycamore: Bulbasaur, Charmander and Squirtle, from the Kanto region. Pick one! One that complements your team, perhaps."],
     "then": "event:xy_kanto_starter"},
    {"trigger": {"zone": [0, 0, 23, 14]}, "condition": ["xy_kanto_starter", "not:xy_lab_done"], "flag": "xy_lab_done",
     "cast": [{"sheet": "kx_tierno.png", "from": [10, 3], "to": "player", "stay": True,
               "lines": ["Tierno: Hi, Professor Sycamore! Huh, everyone's already here.",
                         "Sycamore: Wonderful! Now that we're all here, a few words.",
                         "Sycamore: Be the best Trainer you can be - and have fun travelling with your Pokemon!",
                         "Sycamore: And help me solve the Kalos region's greatest mystery: Mega Evolution, a new kind of Evolution that happens in battle.",
                         "Trevor: Mega Evolution? And the Pokedex?",
                         "Sycamore: Trevor, my lad, if that's what being the best means to you, go out there and complete it!",
                         "Sycamore: If you're looking into Mega Evolution, try Camphrier Town. A town with a lot of history - you might find a hint there.",
                         "Sycamore: Out there you'll meet Pokemon and people with all sorts of ways of living. Accept them, and think about what really matters."],
               "leave": [10, 1]},
              {"sheet": "kx_trevor.png", "from": [11, 3], "to": "player", "leave": [12, 1],
               "lines": ["Trevor: Oh! Uh... I'll complete the Pokedex, then!"]}]},
]
LAB_3F = room(85, {4: [_say("Sycamore", "Sycamore: Fantastic! Make yourself at home.", condition=["not:xy_lab_done"]),
                       _say("Sycamore ", "Sycamore: Mega Evolution is waiting to be understood. Camphrier Town might hold a hint!",
                            condition=LAB_DONE)],
                   0: _gift("Scientist by the desk", ["The professor asked me to give you this: TM54, False Swipe!",
                                                      "It leaves a Pokemon with 1 HP instead of knocking it out. Great for catching!"],
                            "TM057", "xy_false_swipe", ["False Swipe never knocks a Pokemon out. Handy, isn't it?"],
                            condition=LAB_DONE)},
              {}, stairs={(9, 1): ("g", "ROOM:lab_2f"), (13, 1): ("h", "ROOM:lab")}, scenes=LAB_3F_SCENES)
LUMIOSE_SCENES = [
    {"trigger": "enter", "condition": ["xy_dexio_tm", "not:xy_lumiose_arrived"], "flag": "xy_lumiose_arrived",
     "cast": [{"sheet": "kx_sina.png", "from": [130, 62], "to": "player",
               "lines": ["Sina: Welcome to Lumiose, the City of Light! The professor's lab is along South Boulevard. Follow me that way!",
                         "Sina: I'll wait in front of the lab for you!"], "leave": [47, 72]}]},
]
LUMIOSE_SOUTH = town(
    63, {11: _say("Tourist", "Pokemon Centers look the same everywhere... but Lumiose's somehow looks so fashionable!"),
         10: _say("Man by the restaurant", "Over here! You can enjoy battles and food at this restaurant!")},
    {},
    {75: ("center", "center"), 83: ("lab", "lab"), 86: ("house", "transport"), 88: ("house", "cafe_introversion"),
     107: ("house", "pr_studio"), 141: ("house", "le_nah"), 70: ("gate", None, "LUMIOSE_GATE_SOUTH")},
    rooms={
        "center": room(75, {4: {"text": "Nurse", "action": "HEAL"}, 10: {"text": "Shop", "action": "SHOP"},
                            11: {"text": "Shop ", "action": "SHOP"},
                            0: _say("Backpacker by the window", "So many moves! Pokemon learn new ones as they level up - I always try them straight away!"),
                            2: _say("Lass by the sofa", "With the Exp. Share on, your whole team gets Exp. Points, even those that never battle!")},
                       {}),
        "lab": LAB, "lab_2f": LAB_2F, "lab_3f": LAB_3F,
        "transport": room(86, {4: _say("Clerk", "Welcome to the Lumiose Transportation Office!",
                                       "The Gogoat Shuttle, the Lumi Cabs and the TMV are all stopped by the blackout, I'm afraid."),
                               3: _say("Woman by the map", "Lumiose is so big... the cabs make it easy to get around. When they're running!")},
                          {}),
        "cafe_introversion": room(88, {1: _say("Quiet man", "This is a cafe for shy people who still love to talk to others."),
                                       0: _say("Man by the wall", "Trading Pokemon with someone you've never met... it's wonderful..."),
                                       5: _say("Woman at the table", "A Pokemon from someone I passed by came and played with mine once!")},
                                  {}),
        "pr_studio": room(107, {0: _say("Studio clerk", "Welcome to the PR Video Studio! We make promotional videos for Trainers.",
                                        "Our cameras are being serviced right now - come back another time!"),
                                1: _say("Gardener by the set", "I hope my video gets seen by lots of people!"),
                                2: _say("Man on the set", "Ten seconds of pure me. That's what a PR video is!"),
                                6: _say("Stylist", "You'd look great on camera, you know!"),
                                7: _say("Woman by the door", "Making my own video! It's a dream come true!")},
                           {}),
        "le_nah": room(141, {2: _say("Gentleman at the table", "We're enjoying the flavours and the atmosphere. And looking good doing it."),
                             8: _say("Waiter", "So what if we've only one star? We'll be the best one-star restaurant there is!"),
                             9: _say("Diner", "The heart of a Double Battle is the bond between two Pokemon.")},
                        {}),
    },
    edges={64: "LUMIOSE_SOUTH_WEST"},
    scenes=LUMIOSE_SCENES,
    extra_people=[(45, 72, _say("Sina", "Sina: This is the Sycamore Pokemon Lab! In you go!", condition=["xy_lumiose_arrived", "not:xy_lab_done"], _look="sheet:kx_sina.png")),
                  (47, 72, _say("Dexio", "Dexio: The professor can't wait to meet you.", condition=["xy_lumiose_arrived", "not:xy_lab_done"], _look="sheet:kx_dexio.png")),
                  (57, 54, _say("Guard", "I'm sorry. There's a blackout - you can't go any farther until it's fixed.", _look="sheet:kx_man.png"))],
)

# ----------------------------------------------------------------------------------- South Boulevard, west half (64)
CAFE_SOLEIL_CAST = lambda rival, sheet: [   # noqa: E731
    {"sheet": "kx_lysandre.png", "from": [8, 2], "stay": True,
     "lines": ["%s: Oh, it's Lysandre... and is that Diantha? Lysandre heads Lysandre Labs - they made the Holo Caster." % rival,
               "%s: And Diantha's one of the most famous movie stars in the world!" % rival,
               "Lysandre: You were wonderful as a young girl in your first film. Wouldn't you rather stay young and beautiful forever?"]},
    {"sheet": "kx_diantha.png", "from": [6, 3], "stay": True,
     "lines": ["Diantha: What a strange question. Why would I want to play the same roles forever?",
               "Diantha: Everything changes. I want to change too - I look forward to new roles as I grow older.",
               "Lysandre: Everything beautiful should stay that way forever. I can't bear to watch the world grow uglier.",
               "Lysandre: ...Oh. Hello. This is Diantha: she gives her life to making others happy. If only everyone were like her.",
               "Lysandre: If you'll excuse me."]},
    {"as": 0, "leave": [6, 12]},
    {"as": 1, "lines": ["Diantha: And who are you two? ...A Trainer myself, in my free time. I look forward to battling you someday!"],
     "leave": [6, 13]},
    {"sheet": sheet, "from": [7, 9], "to": "player",
     "lines": ["%s: Oh, right! I wanted to ask you something, neighbour." % rival,
               "%s: How about a competition - you and me - to see who ends up stronger? Just so you know, I won't lose." % rival],
     "leave": [6, 13]},
]
CAFE_SOLEIL = room(125, {6: _say("Woman by the window", "This cafe is Diantha's favourite! I come every day hoping to see her..."),
                         2: _say("Man with the espresso", "The only thing that matters about espresso is whether it's delicious."),
                         5: _say("Waitress", "Lysandre's gathering young people to help society, I hear.")},
                   {},
                   scenes=[{"trigger": "enter", "condition": ["xy_met_lysandre", "not:xy_cafe_soleil", BOY], "flag": "xy_cafe_soleil",
                            "cast": CAFE_SOLEIL_CAST("Serena", "kx_serena.png")},
                           {"trigger": "enter", "condition": ["xy_met_lysandre", "not:xy_cafe_soleil", GIRL], "flag": "xy_cafe_soleil",
                            "cast": CAFE_SOLEIL_CAST("Calem", "kx_calem.png")}])
LUMIOSE_SOUTH_W = town(
    64, {5: _say("Boy on the corner", "Huh? Have you been to the cafe already?")},
    {},
    {125: ("house", "cafe_soleil"), 124: ("house", "salon"), 142: ("house", "shutterbug"), 91: ("house", "office_west"),
     144: ("house", "office_south"), 71: ("gate", None, "LUMIOSE_GATE_WEST")},
    rooms={
        "cafe_soleil": CAFE_SOLEIL,
        "salon": room(124, {0: _say("Stylist", "Welcome to Coiffure Clips! We're fully booked today, I'm afraid - do come back!"),
                            1: _say("Customer", "They do the perfect cut here. I come every month.")},
                      {}),
        "shutterbug": room(142, {0: _say("Photographer", "Our customers love taking photos - and having theirs taken!"),
                                 1: _say("Boy with a camera", "Long lens or short? Long, of course! You can zoom right in on far-off things."),
                                 2: _say("Gentleman", "Focal length decides what's in focus. Photography is a science!"),
                                 7: _say("Girl by the window", "I'm hopeless at photography... but I love getting my picture taken!")},
                            {}),
        "office_west": room(91, {0: _say("Receptionist", "The lift takes you up to the floor where they study how to catch Pokemon."),
                                 1: _say("Gardener in the lobby", "Give a Pokemon a Miracle Seed to hold, and its Grass-type moves get stronger.")},
                            {}),
        "office_south": room(144, {0: _gift("Receptionist", ["Hello. How are you and your Pokemon? Here, take this. A Quick Claw!"],
                                            "QUICK_CLAW", "xy_quick_claw", ["Even Pokemon of one species each have their own strengths."]),
                                   2: _say("Roller Skater", "There are other cool skaters around Lumiose. Talk to them - you'll love skating even more!"),
                                   5: _say("Woman by the PC", "Pokemon raised by people grow stronger than wild ones.")},
                              {}),
    },
    edges={63: "LUMIOSE_CITY"},
    extra_people=[(42, 94, _rival("Rival", "This way - Cafe Soleil! Come on in.", condition=["xy_met_lysandre", "not:xy_cafe_soleil"])),
                  (10, 4, _say("Guard", "I'm sorry. There's a blackout - you can't go any farther until it's fixed.", _look="sheet:kx_man.png"))],
)

# ------------------------------------------------------------------------------------------- the gate to Route 5 (71)
GATE_WEST = gate(
    71, {0: _say("Gate guard", "Through here is Route 5, Versant Road. It leads to Parfum Palace and Camphrier Town."),
         2: _say("Man by the door", "Sometimes it's nice to take the long way round. You never know what you'll find."),
         3: _say("Woman by the window", "Lost in Lumiose? Pop into a shop and get your bearings!")},
    {">": ("LUMIOSE_SOUTH_WEST", [(15, y) for y in range(4, 7)]), "<": ("KALOS_ROUTE_5", [(0, y) for y in range(4, 7)])},
    scenes=[{"trigger": "enter", "condition": ["not:xy_mr_bonding"], "flag": "xy_mr_bonding",
             "cast": [{"sheet": "kx_mr_bonding.png", "from": [7, 4], "to": "player",
                       "lines": ["???: Hey! Nice to meet you, friend! They call me Mr. Bonding.",
                                 "Mr. Bonding: Pokemon and people grow strong together. Bonds are a power all their own!",
                                 "Mr. Bonding: Well then, I do believe I'll take my leave. Hope to see you around!"],
                       "leave": [15, 5]}]}])

MAPS = {"VANIVILLE_TOWN": VANIVILLE, "KALOS_ROUTE_1": ROUTE_1, "AQUACORDE_TOWN": AQUACORDE, "KALOS_ROUTE_2": ROUTE_2}
MAPS.update({"SANTALUNE_FOREST": SANTALUNE_FOREST, "KALOS_ROUTE_3": ROUTE_3, "SANTALUNE_CITY": SANTALUNE,
             "KALOS_ROUTE_4": ROUTE_4, "KALOS_ROUTE_22": ROUTE_22})
MAPS.update({"LUMIOSE_GATE_SOUTH": GATE_SOUTH, "LUMIOSE_CITY": LUMIOSE_SOUTH, "LUMIOSE_SOUTH_WEST": LUMIOSE_SOUTH_W,
             "LUMIOSE_GATE_WEST": GATE_WEST})
