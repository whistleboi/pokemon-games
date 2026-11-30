"""Unova's walkable maps (11-19): Black 2 / White 2's own layouts, by way of RPG Maker XP.

The layout comes from unova_geo.json, which kanto_handoff/unova_map_tools/rmxp_import.py writes from the RMXP project
Jordan adjusts (kanto_handoff/unova_rmxp, itself written from Black 2's file by export_rmxp.py): walls, water, doors,
where each person, sign and building stands, the ground pictures (assets/tiles/b2_ground) and the buildings as the
game's camera sees them (assets/tiles/b2). This file adds what the layout can't say: who each person is and what they
say (in our own words), what each door opens, and the story's scenes. Re-running the importer never loses any of it.

People and signs are keyed by the game file's own numbers (a zone's person n, a sign's script), so a person Jordan
moves in RMXP keeps their lines. A person or sign left out of the tables below is not placed."""
import json
import os

GEO = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "unova_geo.json"), encoding="utf-8"))

LETTERS = "ABCEFGHIJKLMOPQRSTUVWYZ"          # (building letters: not D, N or X, which mean door, person, trainer spot)


def _sheet(z, n):
    p = next((p for p in GEO[str(z)]["people"] + GEO[str(z)]["items"] if p["n"] == n), None)
    return p and p["sheet"]


def _say(text, *lines, **kw):
    """A person: their label (unique in the town: it names their walking sheet too) and lines."""
    out = {"text": text, "action": "EVENT", "event": {"lines": list(lines)}}
    out.update(kw)
    return out


def _place(z, people, signs, extra_people=(), counters=None):
    """(art rows, people options in reading order, signs in reading order, the zone's doors) for one zone."""
    g = GEO[str(z)]
    rows = [list(r) for r in g["rows"]]
    w, h = g["w"], g["h"]
    spots = []
    for p in g["people"] + g["items"]:
        opt = people.get(p["n"])
        if opt is None or not (0 <= p["x"] < w and 0 <= p["y"] < h):
            continue
        opts = [dict(o) for o in opt] if isinstance(opt, list) else [dict(opt)]
        for o in opts:
            if p["sheet"] and "_look" not in o:
                o["_look"] = "sheet:" + p["sheet"]
        opt = opts if isinstance(opt, list) else opts[0]
        spots.append((p["y"], p["x"], opt))
    for x, y, opt in extra_people:
        spots.append((y, x, opt))
    for y, x, _o in spots:
        rows[y][x] = "N"
    if (not g["outdoor"]) if counters is None else counters:   # (someone behind a counter: the counter between them and the floor is "m", talked across)
        for y, x, _o in spots:
            for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                a, b = (x + dx, y + dy), (x + 2 * dx, y + 2 * dy)
                if 0 <= b[0] < w and 0 <= b[1] < h and rows[a[1]][a[0]] == "c" and rows[b[1]][b[0]] == ".":
                    rows[a[1]][a[0]] = "m"
    sg, _sign_at = [], set()
    for s in g["signs"]:
        lines = signs.get((s["x"], s["y"])) or signs.get(s["script"])
        if lines and 0 <= s["x"] < w and 0 <= s["y"] < h and (s["x"], s["y"]) not in _sign_at:   # (one sign a tile: a rail zone's copies meet)
            _sign_at.add((s["x"], s["y"]))
            rows[s["y"]][s["x"]] = "!"
            sg.append((s["y"], s["x"], lines))
    return rows, [o for _y, _x, o in sorted(spots, key=lambda t: (t[0], t[1]))], [l for _y, _x, l in sorted(sg)], g["doors"]


# Each place's camera (11-20): read from the game file (camview.camera: a/0/5/9 by the zone header's camera number), its
# angle drawn into the pictures and its zoom set here automatically. CAMERAS {camera number: {"camera_zoom", "cameras":
# [{"rect", "zoom"}]}} is only for places that need more (a moving camera zone, Castelia's near-level street view).
CAMERAS = {}


def _camera(z):
    """The place's zoom from its own camera in the game file (unova_geo.json "cam" "zoom": camera 0 is 1), then CAMERAS'."""
    out = {}
    zoom = (GEO[str(z)].get("cam") or {}).get("zoom")
    if zoom and abs(zoom - 1.0) > 0.01:
        out["camera_zoom"] = zoom
    out.update(CAMERAS.get((GEO[str(z)].get("cam") or {}).get("camera"), {}))
    areas = (GEO[str(z)].get("cam") or {}).get("areas")
    if areas:   # (11-20: the strips where the game's camera moves as you cross them, Black 2's a/1/5/6: the Outlook...)
        out["cameras"] = list(out.get("cameras") or []) + [{k: a[k] for k in ("rect", "axis", "zoom", "pan")} for a in areas]
    return out


def _picture(z, outdoor):
    g = GEO[str(z)]
    roofs = {"_picture": {"f": g["picture"], "at": [0, 0], "px": 32}, "_signs_in_picture": True}
    if g["buildings"] and (outdoor or g.get("cam")):   # (a room's furniture too, when it's seen through the camera, 11-20)
        roofs["_objects"] = [dict(b) for b in g["buildings"]]
        roofs["_models"] = True
    else:
        roofs["_buildings_in_picture"] = True
    if g.get("cam"):   # (walked as the DS camera sees it: the ground lifted by height, buildings leaning, shadows)
        roofs["_cam"] = dict(g["cam"], lift=g["lift"])
    roofs["_shadows"] = True
    return roofs


B2_CENTERS = {41, 435, 443, 454}   # (Castelia, Aspertia, Floccesy, Virbank: one model, its counter ring 3 tiles below)


def _no_drops(z, rows, exit_chars):
    """A room's walkable patches you could only reach by a drop (11-21, the live 3D audit): Black 2 joins two tiles only
    at about the same height (its own heights, GEO lift), while our walk map joined every walkable tile, so every Center
    let you step off its upper floor down behind the counter, 3 tiles below. Tiles are joined where the height changes
    by 1.5 tiles at most (stairs climb a step a tile); a patch that can't reach a way out that way is closed (people
    standing there stay: they're talked to across the counter)."""
    g = GEO[str(z)]
    lift, k = g.get("lift"), float((g.get("cam") or {}).get("lift_k") or 0)
    if z not in B2_CENTERS or not lift or not k or not exit_chars:   # (Centers only: elsewhere the heights often don't line
        return   # up with the walk rows, and the 3D model showed no drop at what they'd cut off: offices, the cafe, labs, 11-21)
    h, w = len(rows), len(rows[0])
    hgt = lambda x, y: lift[y][x] / k
    walk = lambda x, y: rows[y][x] == "." or rows[y][x] in exit_chars
    seen = set()
    todo = [(x, y) for y in range(h) for x in range(w) if rows[y][x] in exit_chars]
    seen.update(todo)
    while todo:
        x, y = todo.pop()
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= q[0] < w and 0 <= q[1] < h and q not in seen and walk(*q) and abs(hgt(*q) - hgt(x, y)) <= 1.5:
                seen.add(q)
                todo.append(q)
    # each cut-off patch closed only when small (the counter ring: 13 tiles): a big one means the heights don't line up
    # with this room's walk rows (Virbank's north gate: three columns read 5 tiles up), so it stays open
    total = sum(1 for y in range(h) for x in range(w) if walk(x, y))
    left = {(x, y) for y in range(h) for x in range(w) if rows[y][x] == "." and (x, y) not in seen}
    while left:
        part, todo = set(), [left.pop()]
        while todo:
            x, y = todo.pop()
            part.add((x, y))
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if q in left:
                    left.discard(q)
                    todo.append(q)
        if len(part) <= 20 and len(part) <= 0.15 * total:
            for x, y in part:
                rows[y][x] = "c"


MEDAL_PAINTER = {"text": "Medal Box painter", "action": "EVENT", "event": {"world": "unova_story", "medal_paint": True}}
MR_MEDAL = {"text": "Mr. Medal  ", "action": "EVENT", "condition": ["b2_gym_open"], "event": {"medal_rally": True},
            "_look": "sheet:b2_c360.png"}


def room(z, people, signs, out_door, stairs=None, exits_extra=None, scenes=None, extra_people=()):
    """A building's room: its way out ("v", across its door mat) leads back below out_door; stairs: {zone: "ROOM:name"}.
    extra_people: [(x, y, option)] someone the file doesn't stand there (Hugh in Virbank's terminal, off the counter's spot)."""
    for _p in GEO[str(z)]["people"]:   # (every Pokemon Center's Medal Box painter, Black 2's script 2109: one place for all, 11-24)
        if _p.get("script") == 2109 and _p["n"] not in people:
            people = {**people, _p["n"]: MEDAL_PAINTER}
        if _p.get("script") == 10638 and _p["n"] not in people:   # (and Mr. Medal, Black 2's script 10638, in every Center: the
            people = {**people, _p["n"]: MR_MEDAL}                 #  Medal Rally's 92 Medals, main 488e9dbf0; 11-25)
    rows, ppl, sg, doors = _place(z, people, signs, extra_people)
    exits = {}
    for d in doors:
        if d["to"] == OUTSIDE[z]:
            ch, tgt = "v", "OUT:%d,%d" % tuple(out_door)
        elif stairs and d["to"] in stairs:
            ch, tgt = stairs[d["to"]]
        elif exits_extra and d["to"] in exits_extra:
            ch, tgt = exits_extra[d["to"]]
        else:
            continue
        for k in range(max(1, d["w"])):
            for j in range(max(1, d.get("h", 1))):   # (a doorway three tiles tall: the gates' side doors, Virbank's 447)
                if 0 <= d["x"] + k < len(rows[0]) and 0 <= d["y"] + j < len(rows):
                    rows[d["y"] + j][d["x"] + k] = ch
        exits[ch] = tgt
    _no_drops(z, rows, set(exits))
    m = {"theme": "room", "art": ["".join(r) for r in rows], "exits": exits, "buildings": {}, "roofs": _picture(z, False), "people": ppl}
    if sg:
        m["signs"] = sg
    if scenes:
        m["scenes"] = scenes
    m.update(_camera(z))
    return m


def town(z, people, signs, doors, rooms, extra_people=(), edges=None, **more):
    """A town: each door the game has becomes a one-row building around it (kind from `doors`: {zone: (kind, room)}).
    edges: {letter: (target, [(x, y), ...])}: the town's ways out at its map edges (Floccesy's roads, batch 1)."""
    rows, ppl, sg, gdoors = _place(z, people, signs, extra_people)
    buildings, exits, inside = {}, {}, {}
    for ch, (target, tiles) in (edges or {}).items():
        for x, y in tiles:
            rows[y][x] = ch
        exits[ch] = target
    letters = iter(LETTERS)
    for d in gdoors:
        if d["to"] not in doors:
            continue
        kind, rname = doors[d["to"]][:2]
        L = next(letters)
        x, y = d["x"], d["y"]
        rows[y][x] = "D"
        for xx in (x - 1, x + 1):          # (the building: the door and the wall either side of it, one row)
            if 0 <= xx < len(rows[0]) and rows[y][xx] == "c":
                rows[y][xx] = L
        buildings[L] = kind
        if len(doors[d["to"]]) > 2:          # (a gate: its building is also the town's way out there; its room plays first)
            exits[L] = doors[d["to"]][2]
        if rname:
            inside["%d,%d" % (x, y)] = rname
    m = {"art": ["".join(r) for r in rows], "exits": exits, "buildings": buildings, "roofs": _picture(z, True), "signs": sg,
         "people": ppl, "rooms": rooms, "inside": inside}
    m.update(_camera(z))
    m.update(more)
    return m


# ---------------------------------------------------------------------------------------------------------- Aspertia City
# Zones (Black 2): 427 the city, 428 your house, 429/430 Hugh's house, 431/432 and 433/434 houses, 435 the Pokemon Center,
# 436 the Trainers' School, 438 the gate to Route 19 (489, the school's yard Gym, comes with the Gym's batch).
OUTSIDE = {428: 427, 429: 427, 430: 429, 431: 427, 432: 431, 433: 427, 434: 433, 435: 427, 436: 427, 438: 427}

ASPERTIA_DOORS = {428: ("home", "home"), 429: ("house", "hugh"), 431: ("house", "house_sw"), 433: ("house", "house_ne"),
                  435: ("center", "center"), 436: ("house", "school"), 438: ("gate", "gate")}

NOT_YET = "not:received_starter_unova"

ASPERTIA_PEOPLE = {
    # (Hugh 0, Mom 1, Hugh's sister 3 and Mom 13 are the opening's cast, walked in by its scenes; Bianca 2 waits at the Outlook)
    2: _say("Bianca", "Bianca: Isn't the view amazing?", flag_condition="not received_starter_unova"),
    4: _say("Girl by the house", "I can't wait for the Trainers' School to open! There's so much I want to learn."),
    5: _say("Girl by the hedges", "The view of Route 19 from the Outlook is Aspertia's pride and joy."),
    6: _say("Boy at the school door", "The Trainers' School just got built, but nobody's allowed in yet.",
            "Not until a teacher starts. Or a Gym Leader, I heard!", condition=["not:b2_gym_open"]),
    8: {"text": "Poke Ball by the pond", "action": "EVENT", "flag_condition": "not b2_aspertia_tm119",
        "event": {"lines": ["You found TM119 Energy Ball!"], "gift_item": {"TM119": 1}, "flag": "b2_aspertia_tm119"}},
    9: _say("Boy on the east side", "Trainers battle side by side with their Pokemon. Gym Leaders are the strongest of them, they say!"),
    10: _say("Boy by the Outlook road", "People grow up when they go on a journey. Maybe I should leave town someday too..."),
    11: _say("Woman by the west road", "Your mom's wonderful with Pokemon, you know. Tired ones perk right up around her."),
    12: _say("Girl on the east side", "Wild Pokemon can be scary. But the ones you befriend stay right by your side!"),
}
# Cheren outside the school (Jordan 11-20): only when he's your second rival (the BW rival pick), a rival's first meeting;
# no battle here (BW has none at this point). Picked Bianca: she makes her promise after the catching lesson on Route 19.
ASPERTIA_CHEREN = (8, 36, _say("Cheren", "Cheren: So you're {player_name}. I'm Cheren.",
                                "Cheren: Two years ago I set out on a journey from Nuvema Town, with my friends. Now I'm going to teach here.",
                                "Cheren: As the Gym Leader, if you can believe it. The Gym isn't open yet.",
                                "Cheren: You remind me of myself back then. So let's make it a promise: when we meet out on the road, we battle.",
                                "Cheren: Leader or not, I won't hold back. Get strong, {player_name}!",
                                condition=["friend:cheren", "not:b2_gym_open"]))

ASPERTIA_SIGNS = {14: ["ASPERTIA CITY", "Where the sky feels close."], 15: ["Your house."],
                  16: ["ASPERTIA OUTLOOK", "All of Unova, laid out before you."],
                  (5, 35): ["TRAINERS' SCHOOL", "Still being built."], (9, 35): ["ASPERTIA GYM", "Leader: Cheren", "A Trainer seeking the right path."]}

# --- the opening (B2W2's, Jordan 11-19): your house, Hugh, Bianca at the Outlook, the starter, Hugh's battle, the Center,
#     Mom and Hugh's sister at its door. Each step sets a flag the next one waits on.
# After the title (Jordan 11-24, card clean-unova-main-unpicked-starters): Juniper visits your home, as Black 2's does after the
# Hall of Fame, with the two starters you didn't pick (Tepig's family has no other way in), one after the other.
_OTHER = {"495": [498, 501], "498": [495, 501], "501": [495, 498], "default": [498, 501]}
JUNIPER_STARTERS = [
    {"text": "Professor Juniper", "action": "EVENT", "_look": "sheet:b2_juniper.png",
     "condition": ["beat_unova_champion", "not:b2_juniper_starters"],
     "event": {"lines": ["Professor Juniper: Congratulations, Champion! I came all the way to Aspertia to see you.",
                         "Professor Juniper: You and your partner have come so far. The other two who were waiting with it "
                         "have been waiting for a Trainer, too. Raise them both well!"],
               "gift_pokemon": _OTHER, "gift_level": 5, "flag": "b2_juniper_starters"}},   # (both at once: the per-starter list, main 11-24)
    _say("Professor Juniper ", "Professor Juniper: All three Unova partners, with one Trainer! I can't wait to see what you do next.",
         condition=["b2_juniper_starters"], _look="sheet:b2_juniper.png")]
HOME_SCENES = [
    {"who": "Mom", "trigger": {"zone": [1, 7, 9, 9]}, "condition": "not:b2_mom_talk", "flag": "b2_mom_talk", "approach": True,
     "lines": ["Mom: Off out, {player_name}? Wait, you'll want to hear this first!",
               "Mom: Professor Juniper called. We go way back, she and I. She asked if you'd like a Pokemon of your own.",
               "Mom: And a Pokedex, to help with her research. That means a journey! I said yes for you. You don't mind, right?",
               "Mom: Her assistant Bianca came all the way to Aspertia to find you. Look for a big green hat!",
               "Mom: It's her first time here, so she's probably lost. Go find her!"],
     "after": "home"},
]

TOWN_SCENES = [
    {"trigger": "enter", "condition": ["b2_mom_talk", "not:b2_hugh_met"], "flag": "b2_hugh_met",
     "cast": [{"sheet": "b2_hugh.png", "from": [11, 48], "to": "player",
               "lines": ["{rival_name}: Hey, {player_name}! Got a Pokemon yet? Nobody around here battles. I'm bored out of my mind!",
                         "{rival_name}: ...Wait. Someone named Bianca is giving you one? Seriously?!"], "stay": True},
              {"sheet": "b2_c9.png", "from": [12, 48], "to": "player", "leave": [11, 47],
               "lines": ["{rival_name}'s sister: {player_name}... when you get your Pokemon, take really good care of it, okay?"]},
              {"as": 0, "lines": ["{rival_name}: Then it's settled! I've got something I need to do out there.",
                                  "{rival_name}: And I want someone I can count on with me. That's you!",
                                  "{rival_name}: The Outlook up north is the best spot in town. I bet Bianca's up there!"],
               "leave": [5, 21]}]},
    {"who": "Bianca", "trigger": {"zone": [1, 7, 6, 10]}, "condition": ["b2_hugh_met", NOT_YET], "flag": "b2_bianca_met", "approach": True,
     "lines": ["???: Wow... it's sooo pretty up here!",
               "Bianca: Oh, hello! I'm Bianca. I help Professor Juniper with her research.",
               "Bianca: I'm looking for a Trainer called {player_name}. Wait... is that you? You're just how she described!",
               "Bianca: I have a really big favour to ask. Will you help us fill in the Pokedex?",
               "Bianca: Yay! Thank you! Okay, then... ta-daa! Inside here is the Pokemon who'll be your partner!"],
     "then": "event:b2_bianca_starter", "after": "stay"},
    {"trigger": "enter", "condition": ["received_starter_unova", "not:b2_hugh_battle", "not:b2_hugh_battled"], "flag": "b2_hugh_battle",   # (the battle ends the scene: its flag, won or lost)
     "cast": [{"sheet": "b2_bianca.png", "from": [4, 5], "to": "player", "stay": True,
               "lines": ["Bianca: You two are a perfect match! And here's the Pokedex. It records every Pokemon you meet."],
               "then": "event:b2_pokedex"},
              {"sheet": "b2_hugh.png", "from": [5, 21], "to": "player",
               "lines": ["{rival_name}: There you are! So that's your partner? Nice!",
                         "{rival_name}: Hey, is that a Pokedex? Can I have one too? I need to get stronger!",
                         "Bianca: Um... who are you? Well, okay! I just happen to have a spare.",
                         "Bianca: Ooh, I've got an idea! You both have Pokemon now. Why not have a battle?",
                         "{rival_name}: You're on! My partner hatched from an Egg I raised myself. Let's go!"],
               "then": "event:b2_hugh_battle", "stay": True}]},
    {"trigger": "enter", "condition": ["b2_hugh_battled", "not:b2_led_to_center"], "flag": "b2_led_to_center",
     "cast": [{"sheet": "b2_hugh.png", "from": [5, 21], "to": "player", "leave": [20, 7],
               "lines": ["{rival_name}: Not bad for a first battle! I'm heading out ahead. Get stronger, okay?"]},
              {"sheet": "b2_bianca.png", "from": [4, 5], "to": "player",
               "lines": ["Bianca: Both your Pokemon did great! Let's rest yours at the Pokemon Center. Follow me!"],
               "lead": [[16, 36, []]], "leave": [16, 35]}],
     "room": ["center", 7, 17]},
    {"trigger": "enter", "condition": ["b2_center_tour", "not:b2_send_off"], "flag": "b2_send_off",
     "cast": [{"sheet": "b2_mom.png", "from": [12, 40], "to": "player",
               "lines": ["Mom: Oh! You must be Bianca. And {player_name} picked a partner! Looking good, you two.",
                         "Mom: Before I forget, these are for you: Running Shoes! Hold the run button and off you go."],
               "then": "event:b2_running_shoes", "stay": True},
              {"sheet": "b2_c9.png", "from": [12, 40], "to": "player",
               "lines": ["{rival_name}'s sister: Um... this is from me. A Town Map!",
                         "Bianca: Two Town Maps?",
                         "{rival_name}'s sister: The other one's for my big brother. Could you take it to him?"],
               "then": "event:b2_town_map", "leave": [11, 47]},
              {"as": 0, "lines": ["Mom: Have a wonderful trip, {player_name}! See lots of Pokemon, and lots of people!"], "leave": [15, 58]},
              {"sheet": "b2_bianca.png", "from": [16, 36], "to": "player",
               "lines": ["Bianca: Aww, that was so sweet! Okay! Next stop, Route 19. I'll show you how to catch a Pokemon!",
                         "Bianca: It's through the gate at the north end of town. See you there!"],
               "leave": [20, 7]}]},
]

TOWN_SCENES.append(
    {"trigger": "enter", "condition": ["b2_basic_badge", "not:b2_bianca_return"], "flag": "b2_bianca_return",
     "cast": [{"sheet": "b2_bianca.png", "from": [12, 40], "to": "player",
               "lines": ["Bianca: {player_name}! You got the Basic Badge? Congratulations!",
                         "Bianca: Here's a present! It's a move that gets stronger the more your Pokemon likes you.",
                         "{player_name} received TM274 Return!",
                         "Bianca: The next Gym's in Virbank City. Through Floccesy, then east along Route 20!"],
               "then": "event:b2_bianca_return", "leave": [20, 7]}]})

CENTER_SCENES = [
    {"trigger": "enter", "condition": ["b2_led_to_center", "not:b2_center_tour"], "flag": "b2_center_tour",
     "cast": [{"sheet": "b2_bianca.png", "from": [7, 18], "to": "player",
               "lines": ["Bianca: Here we are! I'll show you around."],
               "lead": [[7, 12, ["Bianca: This counter's where they heal your Pokemon. It's free, any time!"]],
                        [4, 12, ["Bianca: And that's a PC. Any Trainer can use it to keep their Pokemon."]],
                        [8, 6, ["Bianca: Over here is the Poke Mart. You can buy and sell all kinds of things.",
                                "Bianca: Here, {player_name}. Some Poke Balls to start you off!"]]],
               "then": "event:b2_bianca_balls", "heal": True, "leave": [7, 19]}]},
]

GATE_SCENES = [
    {"trigger": {"zone": [1, 2, 9, 3]}, "condition": "not:b2_send_off", "every": True,
     "cast": [], "call": ["(Bianca said to meet her outside the Pokemon Center first.)"], "push": [0, 1]},   # (nobody speaks: a thought)
]

ASPERTIA = town(
    427, ASPERTIA_PEOPLE, ASPERTIA_SIGNS, ASPERTIA_DOORS, rooms={
        "home": room(428, {0: [_say("Mom", "Mom: Look for a big green hat! Bianca can't be far.", flag_condition="not received_starter_unova"),
                               _say("Mom ", "Mom: Your partner looks happy. Go on, the world's waiting!", flag_condition="received_starter_unova")],
                          1: JUNIPER_STARTERS},
                     {}, (15, 57), scenes=HOME_SCENES),
        "hugh": room(429, {0: _say("{rival_name}'s mom", "{rival_name}'s mom: Honestly, I'd rather my son stayed home.",
                                   "{rival_name}'s mom: But what parent doesn't want to see their child grow?"),
                           1: _say("Man in {rival_name}'s house", "Too bad you don't have a Pokemon yet. You could see who's the better Trainer!")},
                     {}, (11, 46), stairs={430: ("^", "ROOM:hugh_2f")}),
        "hugh_2f": room(430, {0: [_say("{rival_name}'s sister", "{rival_name}'s sister: I hope you find that Bianca lady soon!",
                                       condition=["not:b2_hall_of_fame"]),
                                  {"text": "{rival_name}'s sister ", "action": "EVENT", "condition": ["b2_hall_of_fame"], "event": {
                                      "lines": ["{rival_name}'s sister: I had a strange dream... A Zoroark on Victory Road, by a "
                                                "cave below the two Veterans. It was waiting for someone.",
                                                "{rival_name}'s sister: And behind it there was a ruined castle... Could you go "
                                                "and see? I'd feel better."],
                                      "flag": "b2_sister_dream", "done": ["{rival_name}'s sister: Did you find the Zoroark from my dream?"]}}],   # (11c)
                              1: _say("Purrloin", "Purrloin: Mew?", _look="sheet:b2_c308.png")},
                        {}, (11, 46), stairs={429: ("v", "ROOM:hugh")}),
        "house_sw": room(431, {0: _say("Old man", "Got a Pokemon with you? Then you can head out of town!"),
                               1: _say("Old woman", "Look after your Pokemon. That little one will show you a whole new world.")},
                         {}, (6, 57), stairs={432: ("^", "ROOM:house_sw_2f")}),
        "house_sw_2f": room(432, {0: _say("Woman upstairs", "Ever since Poke Balls, anyone can live with Pokemon. Amazing, when you think about it."),
                                  1: _say("Boy upstairs", "I want to have a Pokemon battle soon!")},
                            {}, (6, 57), stairs={431: ("v", "ROOM:house_sw")}),
        "house_ne": room(433, {0: _say("Woman by the window", "Aspertia's way out in the corner of Unova. The big battles happen in the middle."),
                               1: [_say("Girl with a Lillipup", "My Pokemon hasn't battled yet. I'm scared it'll get hurt...",
                                        condition=["not:b2_basic_badge"]),
                                   {"text": "Girl with a Lillipup ", "action": "EVENT", "condition": ["b2_basic_badge"], "event": {
                                       "lines": ["You beat Cheren? Wow... Maybe my Pokemon and I can be brave too. Take this!"],
                                       "gift_item": {"ULTRA_BALL": 1}, "flag": "b2_aspertia_ultra_ball",
                                       "done": ["My Lillipup and I are going to try our first battle!"]}}],
                               2: _say("Lillipup", "Lillipup: Yap! Yap yap!")},
                         {}, (27, 19), stairs={434: ("^", "ROOM:house_ne_2f")}),
        "house_ne_2f": room(434, {0: _say("Girl upstairs", "My fortune-telling says you'll meet a Pokemon soon!"),
                                  1: _say("Boy by the bed", "A good Poke Ball makes all the difference when you find the Pokemon you want.")},
                            {}, (27, 19), stairs={433: ("v", "ROOM:house_ne")}),
        "center": room(435, {6: {"text": "Pokémon Center", "action": "HEAL"},
                             2: {"text": "Shop", "action": "SHOP"},
                             3: _say("Clerk", "Welcome! The counter on the left has everything you need."),
                             1: _say("Woman at the PC counter", "The PCs here are free for every Trainer."),
                             10: _say("Man by the counter", "Advice from someone who practically lives in Pokemon Centers: heal up whenever HP gets low!"),
                             9: _say("Woman by the PC", "This is where every journey in Aspertia begins."),
                             4: _say("Trainer by the door", "Gym Leader Cheren? He travelled all over Unova a few years back."),
                             0: {"text": "Mr. Medal  ", "action": "EVENT", "condition": ["b2_gym_open"], "event": {"medal_rally": True}}},
                     {}, (16, 35), scenes=CENTER_SCENES),
        "school": room(436, {1: {"text": "Student", "action": "EVENT", "event": {
                                 "lines": ["Do you use items in battle? A good Trainer knows when to. Here, try this!"],
                                 "gift_item": {"X_DEFENSE": 1}, "flag": "b2_school_x_defend",
                                 "done": ["X items only last while that Pokemon stays in battle."]}},
                             2: _say("Student by the desks", "Normal-types are weak to Fighting-types. Remember that!"),
                             0: _say("Teacher", "We asked Alder of Floccesy Town to teach here. He says it's the young people's turn now."),
                             3: _say("Student at the back", "The blackboard explains status problems. Poison, sleep, burns..."),
                             4: _say("Girl by the window", "Did you know? Press B while a Pokemon is evolving and it stops!",
                                     "Some Trainers like their Pokemon just the way they are.")},
                       {}, (7, 34), exits_extra={489: ("^", "ROOM:gym")},
                       scenes=[{"trigger": {"zone": [8, 2, 10, 3]}, "condition": ["not:b2_gym_open"], "every": True,
                                "cast": [], "call": ["(The back door to the Gym is locked. It isn't open yet.)"], "push": [0, 1]}]),
        "gate": room(438, {0: {"text": "Gate guard", "action": "EVENT", "event": {
                                  "lines": ["Hey, {player_name}! Off on your journey? Here's a little something for the road."],
                                  "gift_item": {"POTION": 1}, "flag": "b2_gate_potion",
                                  "done": ["When your Pokemon get hurt, take it easy and visit a Pokemon Center."]}},
                           1: _say("Girl in the gate", "I love reading the news on the big board by the wall.")},
                     {}, (20, 6), exits_extra={437: ("^", "UNOVA_ROUTE_19")}, scenes=GATE_SCENES),
    },
    extra_people=[ASPERTIA_CHEREN],
    scenes=TOWN_SCENES,
)

FACE = {0: "u", 1: "d", 2: "l", 3: "r"}          # (a person's facing in the game file)


def route(z, people, signs, exits, hidden=None, scenes=None, trainers=None, extra_people=(), season_people=None, season_hidden=None,
          season_exits=None, **more):
    """A route (11-20): walked on the route maps (dungeon.py), its grass, ledges and water from the game's walk data.
    exits: {letter: (target, [(x, y), ...] the tiles that lead there)}: the map's edges and its gate doors.
    trainers: {person n: name in the area's trainer_pool}: they stand where the game has them ("X"), facing its way,
    seeing as far as its sight (11-20, batch 1)."""
    rows, ppl, sg, _doors = _place(z, people, signs, extra_people, counters=False)   # (a route has no shop counters: the Complex is "indoors" in the file)
    out = {}
    for ch, (target, tiles) in exits.items():
        for x, y in tiles:
            rows[y][x] = ch
        out[ch] = target
    spots, moves = [], {}
    for p in GEO[str(z)]["people"]:
        name = (trainers or {}).get(p["n"])
        if name:
            name, sight = name if isinstance(name, tuple) else (name, 3)   # ((name, sight): the game file's sight, tiles)
            rows[p["y"]][p["x"]] = "X"
            spots.append((p["y"], p["x"], name))
            moves["%d,%d" % (p["x"], p["y"])] = {"m": "face", "d": FACE.get(p.get("dir"), "d"), "s": max(1, int(sight))}
    m = {"art": ["".join(r) for r in rows], "exits": out, "roofs": _picture(z, True), "signs": sg, "people": ppl}
    if spots:
        m["trainer_spots"] = [n for _y, _x, n in sorted(spots)]
        m["moves"] = moves
    if hidden:
        m["hidden"] = hidden
    if scenes:
        m["scenes"] = scenes
    if GEO[str(z)].get("dark"):   # (dark grass: tall grass with its own, stronger Pokemon; 11-20)
        m["dark_grass"] = GEO[str(z)]["dark"]
    m.update(_camera(z))
    m.update(more)
    seasons = GEO[str(z)].get("seasons") or {}
    if seasons:   # (a season with its own map, from the game's own blocks for it: Route 20 in autumn, its leaf piles; 11-20)
        keep = GEO[str(z)]
        m["story_maps"] = []
        for season, sv in seasons.items():
            GEO[str(z)] = dict(keep, rows=sv["rows"], cam=sv["cam"], lift=sv["lift"], dark=sv.get("dark"), seasons=None)
            try:   # (that season's own people, hidden items and ways out: Route 20's autumn Rangers, the leaves' items)
                alt = route(z, {**people, **(season_people or {}).get(season, {})}, signs,
                            {**exits, **(season_exits or {}).get(season, {})},
                            hidden={**(hidden or {}), **(season_hidden or {}).get(season, {})} or None, scenes=scenes,
                            trainers=trainers, extra_people=extra_people, **more)
            finally:
                GEO[str(z)] = keep
            m["story_maps"].append({"when": ["season:" + season], "map": alt})
    return m


def _ball(label, item, flag, count=1, name=None):
    """An item ball (the game's own, read by kanto_handoff/unova_map_tools/uitems.py)."""
    gift = {"balls": count} if item == "balls" else {item: count}
    return {"text": label, "action": "EVENT", "flag_condition": "not " + flag,
            "event": {"lines": ["You found %s!" % (name or item.replace("_", " ").title())], "gift_item": gift, "flag": flag}}


# ---------------------------------------------------------------------------------------------------------------- Route 19
# Zone 437 (Black 2): from Aspertia's gate (south-west) east to Floccesy Town. Bianca's catching lesson just outside the
# gate; a Youngster shows off the ledge; Alder calls down from the hill by Floccesy and leads you on. The north side is
# reached with Surf (Water Stone, Nest Ball; Alder's spot hides an Expert Belt), a boy at the stairs till Alder has met you.
ROUTE_19_PEOPLE = {
    5: _say("Bianca", "Bianca: The Pokedex fills itself in as you meet Pokemon. Catching them adds even more!",
            flag_condition="not b2_route19_lesson"),
    0: _say("Youngster by the ledge", "Youngster: Ledges make great shortcuts. Hop off and you're down in no time!"),
    4: _say("Boy in the grass", "Boy: I'm looking for Pokemon in the tall grass!",
            "Boy: If you'd rather not meet any, stay out of the grass."),
    1: _say("Alder", "Alder: Off to Floccesy! I'll be waiting.", flag_condition="not b2_alder_met"),
    7: _say("Boy at the stairs", "Boy: You can Surf? Cool! Let's be Surf buddies!", flag_condition="not b2_alder_met"),
    6: {"text": "Poke Ball in the grass", "action": "EVENT", "flag_condition": "not b2_r19_potion",
        "event": {"lines": ["You found a Potion!"], "gift_item": {"POTION": 1}, "flag": "b2_r19_potion"}},
    2: {"text": "Poke Ball by the pond", "action": "EVENT", "flag_condition": "not b2_r19_water_stone",
        "event": {"lines": ["You found a Water Stone!"], "gift_item": {"WATER_STONE": 1}, "flag": "b2_r19_water_stone"}},
    3: {"text": "Poke Ball on the north path", "action": "EVENT", "flag_condition": "not b2_r19_nest_ball",
        "event": {"lines": ["You found a Nest Ball!"], "gift_item": {"NEST_BALL": 1}, "flag": "b2_r19_nest_ball"}},
}
ROUTE_19_SIGNS = {
    6: ["ROUTE 19", "Aspertia City - Floccesy Town"],
    4: ["TRAINER TIPS", "Talk to everyone you meet! Most of them have something useful to say."],
    5: ["ROUTE 19", "Floccesy Town is straight ahead."],
}
ROUTE_19_SCENES = [
    # Bianca's catching lesson, just outside the gate (the game's own step trigger: 19-23, 27)
    {"trigger": {"zone": [19, 26, 23, 27]}, "condition": ["b2_send_off", "not:b2_route19_lesson"], "flag": "b2_route19_lesson",
     "cast": [{"person": "Bianca", "path": [[21, 25]], "face": "d",
               "lines": ["Bianca: Heeey! Over here!",
                         "Bianca: Okay, here's how it works. Your Pokedex fills in whenever you meet a Pokemon.",
                         "Bianca: Catch one, and you learn even more about it! Watch me!"], "stay": True},
              {"person": "Bianca", "path": [[22, 25], [24, 25], [26, 25]], "face": "r", "lines": [], "stay": True},
              {"sheet": "mon:509", "from": [30, 25], "path": [[27, 25]], "face": "l", "wait": 10,
               "lines": ["A wild Purrloin jumped out of the grass!",
                         "Bianca's Pokemon wore it down... and Bianca threw a Poke Ball!",
                         "Gotcha! Purrloin was caught!"]},
              {"person": "Bianca", "path": [[25, 25], [22, 25], [21, 26]], "face": "d",
               "lines": ["Bianca: Phew, it worked! Here's the important part:",
                         "Bianca: Weaken a Pokemon first, then throw your Poke Ball. A sleeping or paralysed one is even easier!",
                         "Bianca: Floccesy Town is straight east. Go meet lots of Pokemon, and catch lots of them!"],
               "leave_path": [[21, 27], [21, 30], [21, 31]], "gone": True}]},
    # Bianca as your second rival (the BW rival pick, Jordan 11-20): her promise, straight after the lesson
    {"trigger": {"zone": [19, 26, 23, 27]}, "condition": ["b2_route19_lesson", "friend:bianca", "not:b2_bianca_rival"],
     "flag": "b2_bianca_rival",
     "cast": [{"sheet": "b2_bianca.png", "from": [21, 30], "to": "player",
               "lines": ["Bianca: Oh! Wait, wait! One more thing!",
                         "Bianca: Two years ago I went on a journey too, with my best friends. We battled each other all the time!",
                         "Bianca: So... let's be rivals! Whenever we meet on the road, let's have a battle. I'm going to get stronger too!"],
               "leave": [21, 31]}]},
    # the Youngster shows how a ledge works: he hops off it in front of you
    {"trigger": {"zone": [44, 16, 47, 19]}, "condition": ["not:b2_ledge_demo"], "flag": "b2_ledge_demo",
     "cast": [{"person": "Youngster by the ledge", "face": "l",
               "lines": ["Youngster: Hey! Do you know about ledge jumping?",
                         "Youngster: ...Oh, you do? Well, watch me anyway!",
                         "Youngster: From the top of the ledge... Boing!"]},
              {"person": "Youngster by the ledge", "path": [[48, 18], [47, 18]], "face": "r",
               "lines": ["Youngster: See? A shortcut! You can only hop down, though, never back up."]}]},
    # Alder, from the hill by Floccesy (the game's own triggers: 58-59, 21-26)
    {"trigger": {"zone": [57, 20, 59, 25]}, "condition": ["not:b2_alder_met"], "flag": "b2_alder_met", "call": ["???: You there, Trainer!"],
     "cast": [{"person": "Alder", "face": "d", "lines": ["???: My name is Alder! I'm a Trainer who loves seeing the world.",
                                                       "Alder: My goal? To show people how wonderful it is to walk toward the future with Pokemon."],
               "stay": True},
              {"person": "Alder", "path": [[61, 20], [61, 21]], "zoom": 1.25, "look": [60, 21],
               "lines": ["Alder: ...And you are? {player_name}, from Aspertia City! Your partner looks fine indeed.",
                         "Alder: But you're not a seasoned Trainer yet. I'll train you a little! Follow me to Floccesy!"],
               "leave_path": [[62, 21], [63, 21]], "gone": True}]},
    # Alder again, on your way back to Aspertia for the Gym (the game's own trigger: 58, 21-26, once the Gym is open)
    {"trigger": {"zone": [57, 21, 58, 26]}, "condition": ["b2_gym_open", "not:b2_alder_oran"], "flag": "b2_alder_oran",
     "cast": [{"sheet": "b2_c97.png", "from": [63, 22], "to": "player",
               "lines": ["Alder: {player_name}! Excuse me! I forgot to tell you something important. First, take these!",
                         "{player_name} received 5 Oran Berries!",
                         "Alder: Oran Berries! Give one to a Pokemon and its HP comes back.",
                         "Alder: Better still, let a Pokemon hold one. When it's hurt in battle, it eats the Berry by itself!",
                         "Alder: Aspertia's Gym Leader is strong. But think about what your Pokemon can do, and you'll be fine!",
                         "Alder: Then take on stronger Trainers, and every city's Gym Leader. That's how you grow, together!"],
               "then": "event:b2_alder_oran", "leave": [63, 22]}]},
]
ROUTE_19 = route(
    437, ROUTE_19_PEOPLE, ROUTE_19_SIGNS,
    exits={"v": ("ASPERTIA_CITY", [(20, 31), (21, 31), (22, 31)]),
           ">": ("FLOCCESY_TOWN", [(63, y) for y in range(19, 26)])},
    hidden={"61,19": "EXPERT_BELT"},
    scenes=ROUTE_19_SCENES,
)


# ====================================================================================================== batch 1 (11-20)
# Black 2's story from Route 19 to the first badge: Floccesy Town (Alder), Route 20, Floccesy Ranch (Hugh, the lost
# Herdier, the first Plasma Grunt), Alder's students, Pledge Grove, and Cheren's Gym behind Aspertia's Trainers' School.
# Story flags in order: b2_alder_met (Route 19) -> b2_floccesy_met -> b2_alder_maps -> b2_hugh_ranch -> b2_ranch_owners
# -> b2_ranch_north -> b2_ranch_cry -> b2_herdier_found -> b2_alder_seymour -> b2_alder_cassie -> b2_alder_training
# -> b2_gym_open -> b2_basic_badge (Cheren's win) -> b2_jerome -> b2_cheren_route20, b2_habitat_list.
# Items, hidden items and who stands where: the game file (uitems.py); lines: the game's, in our own words.

# ----------------------------------------------------------------------------------------------------------- Floccesy Town
# Zones: 439 the town, 440 Alder's house, 441 and 442 houses, 443 the Pokemon Center (600: a post-game memory, not built).
OUTSIDE.update({440: 439, 441: 439, 442: 439, 443: 439, 489: 0})
FLOCCESY_DOORS = {440: ("house", "alder"), 441: ("house", "house_w"), 442: ("house", "house_e"), 443: ("center", "center"),
                  614: ("gate", None, "PLEDGE_GROVE")}
FLOCCESY_PEOPLE = {
    0: _say("Alder", "Alder: My house is just past the clock tower. Stop by the Pokemon Center first if you like!",
            condition=["b2_alder_met", "not:b2_floccesy_met"]),
    # (1, Mr. Medal: he gives the Medal Box in the scene below and leaves; after that he's in the Pokemon Centers)
    2: _say("Man by the clock", "My Pokemon wake me up when they're hungry, and hog the whole bed at night. I love it!"),
    3: _say("Woman by the tower", "People always dream about the past or the future. But the best time with Pokemon is right now!"),
    4: _say("Boy by Alder's house", "I save a record of my journey all the time, so I never forget what I've done. Good habit!"),
    5: _say("Woman by the Center", "Wild Pokemon at Floccesy Ranch can take you by surprise! Your own Pokemon are your best help."),
    6: _say("Girl by the steps", "Want to know what Alder taught me? The Pokemon at the top of your party goes out first.",
            "So put the one you're raising there!"),
    7: _ball("Poke Ball west of Alder's house", "X_SPEED", "b2_floccesy_x_speed", name="an X Speed"),
    8: _say("Boy on the path", "Are you happy you get to train Pokemon? Me too!"),
}
FLOCCESY_ALDER = (16, 25, [_say("Alder ", "Alder: Just follow the road east to Route 20! I'll wait here till you've delivered that Town Map.",
                                condition=["b2_floccesy_met", "not:b2_herdier_found"]),
                           _say("Alder  ", "Alder: Back already? Come on in, my house is right there!",
                                condition=["b2_herdier_found", "not:b2_alder_training"])])
FLOCCESY_SIGNS = {13: ["FLOCCESY TOWN", "Where a prophecy flocks."], 15: ["An old clock tower..."]}
FLOCCESY_SCENES = [
    # Alder waits at the way in from Route 19 (the game's own trigger: x 12, rows 54-57)
    {"trigger": {"zone": [0, 53, 13, 57]}, "condition": ["b2_alder_met", "not:b2_floccesy_met"], "flag": "b2_floccesy_met",
     "cast": [{"person": "Alder", "face": "l",
               "lines": ["Alder: Ah, {player_name}! Are your Pokemon well?",
                         "Alder: Your Pokemon always give their all for you, so you must always be kind to them!",
                         "Alder: My house is just a little farther. Stop by the Pokemon Center first if you'd like!"],
               "leave_path": [[14, 48], [16, 41], [17, 31], [16, 26]], "gone": True}]},
    # by the clock tower: the two Town Maps (the game's triggers 4-7 around 15-19, 27-30)
    {"who": "Alder ", "trigger": {"zone": [15, 26, 19, 30]}, "condition": ["b2_floccesy_met", "not:b2_alder_maps"], "flag": "b2_alder_maps",
     "approach": True,
     "lines": ["Alder: Hey, this way! Shall we start training?",
               "Alder: By the way... why are you holding two Town Maps?",
               "Alder: Oh ho! It's your friend's, is it? The one who raised his partner from an Egg?",
               "Alder: He was training his Pokemon on Route 20 just now. Give him his Town Map first!",
               "Alder: Follow this road east. It goes right to Route 20. I'll be waiting here!"],
     "after": "home"},
    # back from the ranch: Alder's students are ready (Mr. Medal and the Gym news when you come back out)
    {"trigger": "enter", "condition": ["b2_alder_training", "not:b2_gym_open"], "flag": "b2_gym_open",
     "cast": [{"sheet": "b2_c360.png", "from": [11, 26], "to": "player", "leave": [11, 30],
               "lines": ["???: Bravo! What a battle! I'm Mr. Medal!",
                         "Mr. Medal: I give Medals to Trainers who do great things on their travels: catching, battling, exploring...",
                         "Mr. Medal: Here's a Medal Box to keep them in!",
                         "{player_name} received the Medal Box!",
                         "Mr. Medal: Come and see me at any Pokemon Center, and I'll hand over the Medals you've earned!"],
               "then": "event:b2_medal_box"},
              {"sheet": "b2_c97.png", "from": [11, 22], "to": "player",
               "lines": ["Alder: {player_name}! You know the Trainers' School and Gym they just built in Aspertia?",
                         "Alder: Word is, the Gym Leader has arrived! If you want to get stronger, go and challenge the Gym.",
                         "Alder: Behind my house is Pledge Grove. A quiet place... though they say something special visits it."],
               "leave": [11, 22]}]},
    # after the badge: Bianca adds the Habitat List to your Pokedex (the game's trigger by the road east, 26, 21-23)
    {"trigger": {"zone": [24, 21, 30, 23]}, "condition": ["b2_basic_badge", "not:b2_habitat_list"], "flag": "b2_habitat_list",
     "cast": [{"sheet": "b2_bianca.png", "from": [30, 22], "to": "player",
               "lines": ["Bianca: Heeey! Sorry, I forgot to upgrade the Pokedex I gave you!",
                         "Bianca: I'm adding the Habitat List. Just borrowing it for a second...",
                         "{player_name}'s Pokedex was upgraded!",
                         "Bianca: Now you can see which Pokemon live in each area. Open the Pokedex and pick a place!",
                         "Bianca: One more tip: sometimes you'll see grass rustling. Go there and... I'll let it be a surprise!",
                         "Bianca: Meet lots of Pokemon in lots of places, okay? See you!"],
               "leave": [30, 22]}]},
]
ALDER_SCENES = [
    {"trigger": "enter", "condition": ["b2_herdier_found", "not:b2_alder_seymour"], "flag": "b2_alder_seymour",
     "cast": [{"sheet": "b2_c97.png", "from": [6, 3], "to": "player", "stay": True,
               "lines": ["Alder: Oh! You've delivered the Town Map! And you were only gone a moment...",
                         "Alder: Yet you and your Pokemon have grown. Now then, training! These two are my students."]},
              {"sheet": "b2_c16.png", "from": [5, 8], "to": "player", "stay": True,
               "lines": ["Girl: Are we going to help train that Trainer, sir?"]},
              {"sheet": "b2_c12.png", "from": [7, 8], "to": "player",
               "lines": ["Boy: Really? But they look really tough!",
                         "Alder: That's right! But you can learn from losing, too. And remember: just enjoy the battle!",
                         "Alder: So, {player_name}! Be their opponent!",
                         "Boy: I'll show you what's cool about my Pokemon!"],
               "then": "event:b2_seymour"}]},
    # (the next two straight after each battle, wherever you stand in the room: "enter" plays only as you come in)
    {"trigger": {"zone": [0, 0, 13, 15]}, "condition": ["b2_alder_seymour", "not:b2_alder_cassie"], "flag": "b2_alder_cassie", "heal": True,
     "cast": [{"sheet": "b2_c97.png", "from": [6, 3], "to": "player", "stay": True,
               "lines": ["Alder: A fine battle, both of you! First, let's heal your Pokemon, {player_name}.", "Alder: Next!"]},
              {"sheet": "b2_c16.png", "from": [5, 8], "to": "player",
               "lines": ["Girl: Ready! Some battles are decided by type matchups!"], "then": "event:b2_cassie"}]},
    {"trigger": {"zone": [0, 0, 13, 15]}, "condition": ["b2_alder_cassie", "not:b2_alder_training"], "flag": "b2_alder_training", "heal": True,
     "cast": [{"sheet": "b2_c97.png", "from": [6, 3], "to": "player",
               "lines": ["Alder: What a rousing battle! The Pokemon were enjoying themselves too!",
                         "Alder: Types matter, don't they? Water beats Fire, Fire beats Grass, Grass beats Water...",
                         "Alder: And a move that matches its user's type hits harder still!",
                         "Alder: Let's heal those hard workers. {player_name}, your partner did a great job for you!"]}]},
]
FLOCCESY = town(
    439, FLOCCESY_PEOPLE, FLOCCESY_SIGNS, FLOCCESY_DOORS, rooms={
        "alder": room(440, {2: _say("Alder   ", "Alder: Meeting Pokemon and people you'd never have met otherwise... that's the best of travelling!",
                                    condition=["b2_alder_training"]),
                            0: _say("Cassie", "Girl: Some battles are decided by type matchups! Remember that!", condition=["b2_alder_training"]),
                            1: _say("Seymour", "Boy: That Trainer really was tough...", condition=["b2_alder_training"])},
                      {}, (11, 22), scenes=ALDER_SCENES),
        "house_w": room(441, {0: {"text": "Old man", "action": "EVENT", "event": {
                                  "lines": ["Items never weigh you down, no matter how many you carry! Here, take this."],
                                  "gift_item": {"POTION": 1}, "flag": "b2_floccesy_potion",
                                  "done": ["Bags are wonderful. Everything sorted by type, all by itself!"]}},
                              1: _say("Woman by the table", "Castelia's the biggest city in Unova! I want to take the boat from Virbank and go."),
                              3: _say("Patrat's owner", "On sunny days my Patrat's fur gets all fluffy. I can't stop petting it!"),
                              2: _say("Patrat", "Patrat: Skuwaaa!")},
                        {}, (21, 54)),
        "house_e": room(442, {1: _say("Man by the window", "People made homes wherever they went looking for Pokemon.",
                                      "The ranch was just a grassy meadow once. Now people and Pokemon both live there."),
                              2: _say("Boy by the bed", "I just raise one Pokemon and charge ahead! It's the hard way, though..."),
                              0: _say("Lillipup", "Lillipup: Yip!")},
                        {}, (26, 54)),
        "center": room(443, {4: {"text": "Pokémon Center", "action": "HEAL"},
                             5: {"text": "Shop", "action": "SHOP"},
                             6: _say("Clerk ", "Welcome! Potions and Poke Balls are a Trainer's best friends."),
                             2: _say("Woman by the counter", "A bit of advice: carry lots of Potions! And lots of Poke Balls, too!"),
                             3: _say("Boy by the PCs", "Boys and girls, Pokemon too... I wonder what makes them different?"),
                             9: _say("Girl at the PC", "I read the Help on the PC. I feel smarter already!"),
                             8: _say("Man by the door", "Floccesy's a quiet town. Alder could live anywhere, but he likes it here."),
                             0: {"text": "Mr. Medal ", "action": "EVENT", "condition": ["b2_gym_open"], "event": {"medal_rally": True}}},
                       {}, (9, 54)),
    },
    extra_people=[FLOCCESY_ALDER],
    edges={"<": ("UNOVA_ROUTE_19", [(0, y) for y in range(53, 58)]),
           ">": ("UNOVA_ROUTE_20", [(31, y) for y in (0, 1, 21, 22, 23)])},   # (rows 0-1: the dead end Route 20's autumn leaves open)
    edge_to={"31,%d" % y: [0, y] for y in (0, 1, 21, 22, 23)},
    hidden={"31,15": "POTION"},   # (the dead end's hidden Potion: reached from Route 20 in autumn)
    split=True,   # (two parts: the town, and the dead end on its east edge, each from its own edge)
    scenes=FLOCCESY_SCENES,
)

# -------------------------------------------------------------------------------------------------------------- Route 20
# Zone 446, 64 x 64: Floccesy's east road (x 0, rows 21-23) to the Virbank gate (x 57, rows 10-12). Hiker Jerome keeps the
# steps to the east side (x 31, rows 4-6) till you have a badge. North (x 12-18, row 0): the path up to Floccesy Ranch.
# The south loop (Surf; Pokemon Rangers, a Rare Candy, a Max Revive, a Sticky Barb) and the Poke Ball boxed in west of the
# steps (15, 10) are autumn's (the leaves open them): ROUTE_20_AUTUMN, on the autumn map (11-20).
ROUTE_20_PEOPLE = {
    0: [_say("Hiker Jerome", "Hiker Jerome: Come on! A kid without a single Gym Badge going on past here?",
             "Hiker Jerome: Battle the Trainers and Pokemon around here, then battle some more!", condition=["not:b2_basic_badge"]),
        {"text": "Hiker Jerome ", "action": "EVENT", "condition": ["b2_basic_badge"], "event": {
            "lines": ["Hiker Jerome: Hey! That shiny thing's the Basic Badge! Don't let it go to your head. I'll show you!"],
            "flag": "b2_jerome", "done": ["Hiker Jerome: With Pokemon like yours, even a kid can hold their own against a grown-up!"],
            "battle": {"name": "Hiker Jerome", "class": "HIKER", "sprite": "hiker.png", "team": [447], "levels": [11],
                       "rewards": {"balls": 3},
                       "dialogue": {"player_won": ["Hiker Jerome: All right... I'm beat! Go on through."]}}}}],
    24: _say("Man by the sign", "Battles start when eyes meet! That's the rule for Trainers."),
    3: _say("Twin Lily", "Lily: My sister and I battle together!"),
    13: _ball("Poke Ball north of the lass", "PARALYZE_HEAL", "b2_r20_parlyz", name="a Paralyze Heal"),
    15: _ball("Poke Ball by the preschoolers", "ANTIDOTE", "b2_r20_antidote", name="an Antidote"),
    16: _ball("Poke Ball by the nursery aide", "DIRE_HIT", "b2_r20_dire_hit", name="a Dire Hit"),
    19: _ball("Poke Ball in the dark grass", "GREAT_BALL", "b2_r20_great_ball", name="a Great Ball"),
}
ROUTE_20_SIGNS = {5: ["ROUTE 20", "Floccesy Town - Virbank City"]}


def _ranger(label, name, sex, team, levels, berry, line, won, condition=()):
    """An autumn-only Pokemon Ranger of Route 20 (B2W2: they come with the fallen leaves; a Berry for beating them)."""
    return {"text": label, "action": "EVENT", "condition": ["season:AUTUMN"] + list(condition), "event": {
        "lines": [line], "flag": "b2_r20_" + name.lower(),
        "done": [won],
        "battle": {"name": "Pokemon Ranger " + name, "class": "POKEMON_RANGER", "sprite": "b2_ranger_%s.png" % sex,
                   "team": team, "levels": levels, "rewards": {"balls": 3, berry: 1},
                   "dialogue": {"player_won": [won, "Take this Berry. The forest gave it to me!"]}}}}


# Route 20 in autumn (its own map from the game's autumn blocks: the leaf piles open the south loop and the boxed-in spot west
# of the steps): four Pokemon Rangers (Leaf only after Team Plasma is beaten at Virbank's docks: batch 2's flag) and the
# leaves' items. Their spots are the game file's (people 8-11, 14, 17, 18, 20).
ROUTE_20_AUTUMN = {
    8: _ranger("Ranger Naoko", "Naoko", "f", [590, 542], [32, 32], "SITRUS_BERRY",
               "Pokemon Ranger Naoko: The leaves pile up so high in autumn, you'd never know I was here!",
               "Pokemon Ranger Naoko: You found me AND beat me!"),
    9: _ranger("Ranger Bret", "Bret", "m", [508], [33], "LEPPA_BERRY",
               "Pokemon Ranger Bret: Autumn's the best season for a Ranger. Let's battle!",
               "Pokemon Ranger Bret: Great battle! The forest agrees."),
    10: _ranger("Ranger Malory", "Malory", "f", [59], [33], "LEPPA_BERRY",
                "Pokemon Ranger Malory: Rangers protect Pokemon and nature. Show me how strong your bond is!",
                "Pokemon Ranger Malory: Your bond is the real thing."),
    11: _ranger("Ranger Leaf", "Leaf", "m", [585, 545], [32, 32], "SITRUS_BERRY",
                "Pokemon Ranger Leaf: You chased Team Plasma off at Virbank? Then show me what you've got!",
                "Pokemon Ranger Leaf: I can see why Team Plasma ran!", condition=["b2_virbank_dock"]),
    14: _ball("Poke Ball in the leaves", "balls", "b2_r20_ball", name="a Poke Ball"),
    17: _ball("Poke Ball by the south water", "RARE_CANDY", "b2_r20_rare_candy", name="a Rare Candy"),
    18: _ball("Poke Ball by the south bank", "MAX_REVIVE", "b2_r20_max_revive", name="a Max Revive"),
    20: _ball("Poke Ball below the bridge", "STICKY_BARB", "b2_r20_sticky_barb", name="a Sticky Barb"),
}
ROUTE_20_SCENES = [
    # no badge, no way past Jerome (the game's trigger: x 31, rows 4-6)
    {"who": "Hiker Jerome", "trigger": {"zone": [31, 4, 31, 6]}, "condition": ["not:b2_basic_badge"], "every": True,
     "lines": ["Hiker Jerome: A kid without a single Gym Badge? Battle some more first!"], "push": [-1, 0]},
    # past Jerome with the badge: Cheren and Hugh by the dark grass (the game's trigger: x 32-37, row 20)
    {"trigger": {"zone": [32, 19, 37, 21]}, "condition": ["b2_basic_badge", "not:b2_cheren_route20"], "flag": "b2_cheren_route20",
     "cast": [{"sheet": "b2_hugh.png", "from": [45, 9], "to": "player", "stay": True, "lines": ["{rival_name}: {player_name}! Wait up!"]},
              {"sheet": "b2_cheren.png", "from": [45, 9], "to": "player", "stay": True,
               "lines": ["Cheren: Come with me, you two. See the dark tall grass here?",
                         "Cheren: Now and then two Pokemon jump out of it at once. And the ones hiding in it are a little stronger.",
                         "Cheren: If you're heading for the next Gym, it's in Virbank City. These might help!",
                         "{player_name} received 3 Pecha Berries!",
                         "Cheren: Do your best, both of you!"],
               "then": "event:b2_pecha", "leave": [45, 9]},
              {"as": 0, "lines": ["{rival_name}: Cheren really knows his stuff... I've decided. I'm going to get stronger than him!",
                                  "{rival_name}: You fill up that Pokedex and watch my back. Got it?"],
               "leave": [57, 11]}]},
]
# Route 20 (batch 2): the Grunt who ran from the docks, in the clearing south of the steps (the game's person 22), then Hugh.
ROUTE_20_PEOPLE[22] = {"text": "Plasma Grunt", "action": "EVENT", "condition": ["b2_virbank_dock", "not:b2_r20_grunt_battled"],
                       "event": {"lines": ["Plasma Grunt: Huh?! You followed me all the way out here?"],
                                 "flag": "b2_r20_grunt_battled", "battle": {
                                     "name": "Plasma Grunt", "class": "GRUNT", "sprite": "b2_plasma_grunt_f.png", "team": [509],
                                     "levels": [14], "rewards": {"balls": 3},
                                     "dialogue": {"player_won": ["Plasma Grunt: Ugh! Why did I run inland? I'm supposed to get to the coast!"]}}}}
ROUTE_20_SCENES.append(
    {"trigger": {"zone": [24, 25, 29, 30]}, "condition": ["b2_r20_grunt_battled", "not:b2_r20_hugh"], "flag": "b2_r20_hugh",
     "cast": [{"sheet": "b2_hugh.png", "from": [27, 22], "to": "player",
               "lines": ["{rival_name}: {player_name}! Did you find one? ...She got away? Tch.",
                         "{rival_name}: Listen! People in town saw Team Plasma heading out to sea on some kind of ship!",
                         "{rival_name}: Let's get back to Virbank. If they're on a ship, we need one too!"],
               "leave": [57, 11]}]})

ROUTE_20 = route(
    446, ROUTE_20_PEOPLE, ROUTE_20_SIGNS,
    exits={"<": ("FLOCCESY_TOWN", [(0, y) for y in range(21, 24)]),
           "^": ("FLOCCESY_RANCH_OUTSIDE", [(x, 0) for x in range(12, 19)]),
           ">": ("VIRBANK_CITY", [(57, y) for y in range(10, 13)])},
    trainers={1: ("Youngster Petey", 4), 7: ("Youngster Terrell", 3), 12: ("Lass Isabel", 3), 4: ("Preschooler Albert", 1),
              5: ("Preschooler Lin", 3), 6: ("Nursery Aide Kimya", 3), 2: ("Twins Lia & Lily", 5)},
    hidden={"53,36": "HEART_SCALE", "22,27": "BIG_MUSHROOM"},
    scenes=ROUTE_20_SCENES,
    season_people={"AUTUMN": ROUTE_20_AUTUMN},
    season_exits={"AUTUMN": {"<": ("FLOCCESY_TOWN", [(0, y) for y in (0, 1, 21, 22, 23)])}},   # (the leaves: the top corner too)
    edge_to={"0,%d" % y: [31, y] for y in (0, 1, 21, 22, 23)},
)

# ------------------------------------------------------------------------------------------------------- Floccesy Ranch
# 444: the path up from Route 20 to the ranch's arch (13-15, 21); 445: the ranch (in by its arch at 45-47, 54).
RANCH_OUTSIDE = route(
    444, {}, {1: ["FLOCCESY RANCH", "Meet lots of Pokemon! Just off Floccesy Town."]},
    exits={"v": ("UNOVA_ROUTE_20", [(x, 31) for x in range(12, 17)]), "^": ("FLOCCESY_RANCH", [(13, 21), (14, 21), (15, 21)])},
    hidden={"28,31": "balls"},
)
RANCH_PEOPLE = {
    0: _say("{rival_name}", "{rival_name}: Let's find that Herdier!", condition=["b2_hugh_ranch", "not:b2_herdier_found"],
            _look="sheet:b2_hugh.png"),
    3: _say("Herdier", "Herdier: Yaarrrp...", condition=["not:b2_herdier_found"]),
    10: _say("Herdier ", "Herdier: Bawoof! Ba woof!"),
    11: _say("Mareep", "Mareep: Baa!"), 12: _say("Mareep ", "Mareep: Baa baa!"), 13: _say("Mareep  ", "Mareep: Baawn!"),
    14: _say("Mareep   ", "Mareep: Baa haa!"), 15: _say("Mareep    ", "Mareep: Ba baaa!"),
    7: _ball("Poke Ball between the pastures", "balls", "b2_ranch_ball", name="a Poke Ball"),
    8: _ball("Poke Ball south of the youngster", "X_ATTACK", "b2_ranch_x_attack", name="an X Attack"),
    9: _ball("Poke Ball in the forest", "POTION", "b2_ranch_potion_ball", name="a Potion"),
}
RANCH_OWNERS = [(46, 51, _say("Ranch owner", "Owner: Thanks to you and your Pokemon! Say, did Alder train you?",
                               "Owner: The ranch started when a fence was put up to keep Pokemon safe.",
                               condition=["b2_ranch_owners"], _look="sheet:b2_c34.png")),
                (45, 52, _say("Owner's wife", "Wife: If your Pokemon get hurt out here, rest a while. Nobody gets far tired out!",
                               condition=["b2_ranch_owners"], _look="sheet:b2_c35.png"))]
RANCH_SCENES = [
    # Hugh, as you head for the pastures (the game's trigger: 41, 45-46)
    {"trigger": {"zone": [40, 44, 42, 47]}, "condition": ["b2_alder_maps", "not:b2_hugh_ranch"], "flag": "b2_hugh_ranch",
     "cast": [{"sheet": "b2_hugh.png", "from": [25, 44], "to": "player",
               "lines": ["{rival_name}: Oh! Nice! You came here to toughen up too?",
                         "{rival_name}: All right! Let's see how much stronger you've got. Come at me!"],
               "then": "event:b2_hugh_ranch"}]},
    # (right after the battle, where it was fought: a route's "enter" plays only as you arrive)
    {"trigger": {"zone": [40, 44, 42, 47]}, "condition": ["b2_hugh_ranch", "not:b2_ranch_owners"], "flag": "b2_ranch_owners",
     "cast": [{"sheet": "b2_hugh.png", "from": [41, 44], "to": "player", "stay": True,
               "lines": ["{rival_name}: Not bad... You think about how to bring out your Pokemon's strength. I can count on you!",
                         "{rival_name}: What are you doing here, anyway? ...A Town Map? From my sister?",
                         "{player_name} handed over the Town Map!",
                         "{rival_name}: Tch... She didn't have to. Thanks, though. We only just left, and you're already helping me out."]},
              {"sheet": "b2_c34.png", "from": [46, 52], "to": "player", "stay": True,
               "lines": ["???: I thought I heard a battle! Isn't it nice to be young!",
                         "{rival_name}: Who are you?",
                         "???: I own this ranch! And this is my wife."]},
              {"sheet": "b2_c35.png", "from": [46, 53], "to": "player", "stay": True,
               "lines": ["Wife: After a battle you should heal your Pokemon. Here, one for each of you!",
                         "{player_name} received a Potion!"], "then": "event:b2_ranch_potion"},
              {"as": 1, "lines": ["Owner: By the way, you didn't see a Herdier around, did you? One of ours wandered off.",
                                  "Owner: Our two are always together. I'm a little worried..."]},
              {"as": 0, "lines": ["{rival_name}: A LITTLE worried? Are you kidding me?! Your Pokemon could be lost forever!",
                                  "{rival_name}: Forget it! I'll look myself. {player_name}, help out!"],
               "leave": [22, 30]},
              {"as": 1, "lines": ["Owner: Why'd he get so mad? It's probably just playing somewhere in the ranch..."], "leave": [46, 51]},
              {"as": 2, "lines": ["Wife: I wonder... Dear, if your Pokemon get hurt, let me know!"], "leave": [45, 52]}]},
    # the path north (the game's trigger: 21-23, 33)
    {"trigger": {"zone": [21, 32, 23, 34]}, "condition": ["b2_ranch_owners", "not:b2_ranch_north"], "flag": "b2_ranch_north",
     "cast": [{"sheet": "b2_hugh.png", "from": [22, 26], "to": "player",
               "lines": ["{rival_name}: Did Herdier wander back here? Let's have a look!"], "leave": [22, 24]}]},
    # by the janitor (the game's trigger: 23, 11-13): a Paralyze Heal
    {"trigger": {"zone": [22, 10, 24, 13]}, "condition": ["b2_ranch_north", "not:b2_ranch_parlyz"], "flag": "b2_ranch_parlyz",
     "cast": [{"sheet": "b2_hugh.png", "from": [21, 14], "to": "player",
               "lines": ["{rival_name}: Wow, this ranch is huge... Oh! Here, I'll share something good with you!",
                         "{player_name} received a Paralyze Heal!",
                         "{rival_name}: Use it if your Pokemon gets paralyzed. Still... Pokemon don't just wander off on their own.",
                         "{rival_name}: Worst case, it's mixed up in some kind of trouble!"],
               "then": "event:b2_hugh_parlyz", "leave": [21, 14]}]},
    # a cry in the woods (the game's triggers: 43, 12-13 and 41-42, 14)
    {"trigger": {"zone": [41, 12, 43, 14]}, "condition": ["b2_ranch_parlyz", "not:b2_ranch_cry"], "flag": "b2_ranch_cry",
     "cast": [{"sheet": "b2_hugh.png", "from": [41, 16], "to": "player",
               "lines": ["Yawrp!", "{rival_name}: Did you hear that just now?",
                         "{rival_name}: I'll check around here! You go deeper into the woods and look!"], "leave": [41, 16]}]},
    # Herdier, and the Plasma Grunt who had it cornered (the game's trigger: 50-52, 24)
    {"trigger": {"zone": [49, 23, 53, 25]}, "condition": ["b2_ranch_cry", "not:b2_herdier_found"], "flag": "b2_herdier_found",
     "cast": [{"person": "Herdier", "face": "d", "lines": ["Herdier: Yaarrrp..."], "stay": True},
              {"sheet": "b2_hugh.png", "from": [50, 29], "to": "player", "stay": True,
               "lines": ["{rival_name}: That cry! You found it! What a relief!",
                         "{rival_name}: I'll go get its Trainer. You stay here with it!"], "leave": [50, 29]},
              {"sheet": "b2_c293.png", "from": [52, 19], "to": "player", "stay": True,
               "lines": ["???: Tch... You little pest! I'm with a group that strikes fear into all who face it: Team Plasma!",
                         "Plasma Grunt: The righteous ones who tried to take Unova two years ago, to free Pokemon!",
                         "Plasma Grunt: First I get lost chasing that Herdier, and now some nosy kid finds me! Take this!",
                         "The Plasma Grunt threw something at {player_name}! It was TM273 Frustration!",
                         "Plasma Grunt: I'll use this chance to retreat!"],
               "then": "event:b2_grunt_tm", "leave": [52, 12]},
              {"sheet": "b2_c34.png", "from": [50, 29], "to": "player", "stay": True,
               "lines": ["Herdier: Yap! Bwoof!",
                         "Owner: Herdier! What brought you all the way back here? Thank you, both of you!"]},
              {"sheet": "b2_hugh.png", "from": [50, 29], "to": "player",
               "lines": ["{rival_name}: You're awfully calm about this! Your Pokemon could have been gone for good! Take better care of it!"],
               "leave": [50, 33]},
              {"as": 3, "lines": ["Owner: Hmm... It's as if he's afraid of losing Pokemon...",
                                  "Owner: Come on, Herdier! Everyone's waiting. Let's go home!"], "leave": [50, 33]},
              {"person": "Herdier", "path": [[51, 22], [50, 22], [50, 33]], "gone": True, "lines": []}]},
]
# ------------------------------------------------------------------------------------------------------ Hidden Grottoes
# (11-23, Jordan: "Build them, backfill"; src/world/grottoes.py.) Black 2's zone 518 is every grotto's map: a path north
# (way out at 15, 27: the game's trigger 5) to a clearing whose middle (15, 12: trigger 2000) holds the grotto's one thing.
# Its entrance on the place's map is a person with sprite 293 (Floccesy Ranch's 16 at 52, 20), here a door into the room.
# What it holds is one option per thing, each shown only while the grotto holds it ("world:grottoes:<n>:<kind>[:<id>]").
_GROTTOES = {g["grotto"]: g for g in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..",
                                                                   "assets", "unova_area_data.json"), encoding="utf-8"))["HIDDEN_GROTTOES"]}
OUTSIDE[518] = -1   # (one map for every grotto: its way out is placed by grotto_room, not by a warp)


def grotto_room(gid, door):
    g = _GROTTOES[gid]
    ev = {"world": "grottoes", "grotto": gid, "at": [15, 12]}
    opts, seen = [], set()
    for v in ("BLACK_2", "WHITE_2"):
        for s in g["pokemon"][v]:
            if s["id"] in seen:
                continue
            seen.add(s["id"])
            opts.append({"text": s["name"] + " in the grotto", "action": "EVENT", "no_tag": True, "_look": "pokemon:%d" % s["id"],
                         "condition": ["world:grottoes:%d:pokemon:%d" % (gid, s["id"])],
                         "event": dict(ev, lines=["%s! It's watching you from the middle of the clearing." % s["name"]])})
    opts.append({"text": "Poke Ball in the clearing", "action": "EVENT", "no_tag": True, "_look": "sheet:b2_item_ball.png",
                 "condition": ["world:grottoes:%d:item" % gid], "event": dict(ev)})
    opts.append({"text": "Something in the grass", "action": "EVENT", "no_tag": True, "_look": "sheet:b2_none.png",
                 "condition": ["world:grottoes:%d:hidden" % gid], "event": dict(ev)})
    m = room(518, {}, {}, None, extra_people=[(15, 12, opts)])
    rows = [list(r) for r in m["art"]]
    rows[27][15] = "v"
    m["art"] = ["".join(r) for r in rows]
    m["exits"] = {"v": "OUT:%d,%d" % tuple(door)}
    m["title"] = "Hidden Grotto"
    return m


RANCH = route(
    445, RANCH_PEOPLE, {},
    exits={"v": ("FLOCCESY_RANCH_OUTSIDE", [(45, 54), (46, 54), (47, 54)])},
    trainers={6: ("Youngster Kenny", 2), 4: ("Lass Molly", 3), 5: ("Janitor Orville", 2)},
    extra_people=RANCH_OWNERS,
    scenes=RANCH_SCENES,
    rooms={"grotto": grotto_room(0, (52, 20))},
    inside={"52,20": "grotto"},   # (the gap in the trees, north-east, by Surf: Black 2's person 16)
)
RANCH["art"][20] = RANCH["art"][20][:52] + "D" + RANCH["art"][20][53:]   # (the grotto's way in is a door)

# --------------------------------------------------------------------------------------------------------- Pledge Grove
# Zone 614, behind Alder's house: a clearing in the trees, and the rock with three deep cuts (Keldeo: post-game, its BOSS).
PLEDGE_GROVE = route(
    614, {}, {1: ["Three sharp marks are cut deep into the rock."]},
    exits={"v": ("FLOCCESY_TOWN", [(15, 55), (16, 55)])},
    boss_spot=[15, 14],
)

# ------------------------------------------------------------------------------------------------- Aspertia Gym (489)
# Cheren's Gym: the yard behind the Trainers' School (in by its back door, 9, 1). Two trainers first, then Cheren.
GYM_ASPERTIA = room(
    489, {0: [{"text": "Gym", "action": "GYM", "_look": "sheet:b2_cheren.png", "condition": ["not:b2_basic_badge"]},
              _say("Cheren", "Cheren: Decide what you want to do from here on. Don't worry about losing your way: you have Pokemon by your side!",
                   condition=["b2_basic_badge"])],
          1: {"text": "Youngster Pedro", "action": "EVENT", "event": {
              "lines": ["Youngster Pedro: Cheren saw potential in me and made me a Trainer at this Gym! Here I come!"],
              "battle": {"name": "Youngster Pedro", "class": "YOUNGSTER", "sprite": "youngster.png", "team": [504, 506], "levels": [9, 9],
                         "rewards": {"balls": 2}, "dialogue": {"player_won": ["Youngster Pedro: Okay, you're good! But can you beat the girl too?"]}},
              "flag": "gym_trainer_ASPERTIA_CITY_1", "done": ["Youngster Pedro: Beat the girl too, and you can challenge Cheren!"]}},
          2: {"text": "Lass Serena", "action": "EVENT", "event": {
              "lines": ["Lass Serena: Now I'll show you everything I learned from Cheren!"],
              "battle": {"name": "Lass Serena", "class": "LASS", "sprite": "lass.png", "team": [506, 504], "levels": [9, 9],
                         "rewards": {"balls": 2}, "dialogue": {"player_won": ["Lass Serena: I have to learn even more about my Pokemon!"]}},
              "flag": "gym_trainer_ASPERTIA_CITY_2", "done": ["Lass Serena: Wow! You can challenge the Gym Leader now!"]}},
          3: {"text": "Clyde", "action": "EVENT", "event": {
              "lines": ["Hello! I'm Clyde, guide to every Trainer who takes on a Gym. Thanks for challenging!",
                        "Here's something to celebrate your debut!"],
              "gift_item": {"FRESH_WATER": 1}, "flag": "b2_clyde_aspertia",
              "done": ["If you run out of Pokemon that can fight, you lose! Having a few with you helps."]}}},
    {}, (0, 0), stairs={436: ("v", "ROOM:school")},
    scenes=[{"trigger": "enter", "condition": ["not:b2_cheren_hello"], "flag": "b2_cheren_hello",
             "cast": [{"person": "Gym", "face": "d",
                       "lines": ["???: You must be a challenger! Welcome to Aspertia's Gym. I'm Cheren, the Gym Leader!",
                                 "Cheren: ...Well, I just became the Gym Leader. We have a challenger! You two, take your places!",
                                 "Cheren: Beat these two, and then I'll be your opponent!"]}]}],
)

ASPERTIA["rooms"]["gym"] = GYM_ASPERTIA

# ====================================================================================================== batch 2 (11-20)
# Black 2's story from Route 20's east gate to the boat for Castelia: Virbank City (Mom's first Xtransceiver call, Roxie and
# Pop Roxie's argument), Roxie's Gym (the Toxic Badge), Pokestar Studios (the scout's tour, Pop Roxie's film, your first
# film: src/states/pokestar.py), Team Plasma at the docks (HM Cut), the Grunt on Route 20, and Pop Roxie back as captain.
# Story flags in order: b2_virbank_arrived (Mom's call) -> b2_roxie_argument -> b2_toxic_badge -> b2_scout_met ->
# b2_pokestar_tour -> b2_pop_roxie_movie -> b2_first_film -> b2_dock_scene -> b2_dock_grunt_battled -> b2_virbank_dock
# (Cut) -> b2_r20_grunt_battled -> b2_r20_hugh -> b2_pop_roxie_back -> b2_hugh_terminal -> (the ship) visited_CASTELIA_CITY.
# Zones: 447 the gate from Route 20, 448 the city, 449-452 houses and the ship terminal, 453 the gate to Pokestar Studios,
# 454 the Pokemon Center, 455 the Gym's lobby, 502 its stage; 456 the Complex outside, 457 the Complex; 566 Pokestar
# Studios, 568 its soundstage, 567 the effects room, 574 the theater (586, the stars' dressing room: post-game, not built).

# ----------------------------------------------------------------------------------------------------------- Virbank City
OUTSIDE.update({447: 448, 449: 448, 450: 448, 451: 448, 452: 448, 453: 448, 454: 448, 455: 448, 502: 0,
                568: 566, 574: 566, 567: 0})
VIRBANK_DOORS = {447: ("gate", "gate_w"), 454: ("center", "center"), 449: ("house", "house_ne"), 450: ("house", "nursery"),
                 451: ("house", "house_s"), 452: ("house", "terminal"), 455: ("gym", "gym"), 453: ("gate", "gate_n")}
DOCK = ["b2_first_film", "not:b2_dock_grunt_battled"]   # (Team Plasma at the docks: after your first film, till the battle)
VIRBANK_PEOPLE = {
    6: _say("Pokestar guard", "Past here is Pokestar Studios! Auditions are on right now, so no one gets in without a pass.",
            condition=["not:b2_toxic_badge"]),
    13: _say("Woman with a Watchog", "My Watchog's been with me since I was little. Its Keen Eye has saved us more times than I can count!"),
    14: _say("Watchog", "Watchog: Hoooog!"),
    5: _say("Guitarist by the steps", "Roxie's band is the best! Tickets sell out so fast now. Maybe they'll go on a world tour!"),
    18: _say("Boy on the bridge", "One, two, three, four, five, six! That's how many Poke Balls fit on your belt. Six Pokemon, no more!"),
    16: _say("Woman by the railing", "Mr. Medal hands out Medals for all sorts of things. Mine's so shiny! Collect lots of them!"),
    3: _say("Worker on the walkway", "Work at the complex would wear me out if I didn't have my Pokemon with me!"),
    4: _say("Old man by the stairs", "Kid! Before a big battle, think about which six you take. A good team is half the battle!"),
    2: {"text": "Roughneck by the Gym", "action": "EVENT", "event": {
        "lines": ["Roxie's poison stings, stings, and stiiings! But I caught a Magnemite in the complex, and it was fine!",
                  "Steel-types don't get poisoned, see? Here, go catch a Magnemite or something!"],
        "gift_item": {"balls": 5}, "flag": "b2_virbank_balls",
        "done": ["A Magnemite from the complex shrugs off Roxie's poison!"]}},
    17: _say("Sailor on the pier", "The sea air's the best! Watch the big ships come in from Castelia."),
    15: _say("Man at the pier's end", "On a clear day you can see Castelia City from here. Not that it's ever clear!"),
    # Team Plasma at the docks (the game's people 7-11): Roxie, Hugh and three Grunts; talk to the one in the middle
    7: _say("Roxie", "Roxie: Help us out, {player_name}! These creeps are after people's Pokemon!", condition=DOCK),
    8: _say("{rival_name} ", "{rival_name}: Pokemon thieves... I'll never forgive them!", condition=DOCK),
    9: {"text": "Plasma Grunt", "action": "EVENT", "condition": DOCK, "event": {
        "lines": ["Plasma Grunt: Well, it's fine, isn't it? If we take their Pokemon too... Okay, kiddo. Give it your best shot!"],
        "flag": "b2_dock_grunt_battled", "battle": {
            "name": "Plasma Grunt", "class": "GRUNT", "sprite": "b2_plasma_grunt_m.png", "team": [504], "levels": [14],
            "rewards": {"balls": 3},
            "dialogue": {"player_won": ["Plasma Grunt: Kids like you caught us off guard?! Tch... everybody, run!"]}}}},
    10: _say("Plasma Grunt ", "Plasma Grunt: We got chased all over that ranch by a Lillipup. This day stinks.", condition=DOCK),
    11: _say("Plasma Grunt  ", "Plasma Grunt: Two years ago our king betrayed us. But we'll never give up!", condition=DOCK),
}
VIRBANK_SIGNS = {15: ["VIRBANK CITY", "City of falling fog and rising stars!"], 16: ["POKESTAR STUDIOS AHEAD",
                 "Bringing a new golden age of cinema!"], 17: ["VIRBANK CITY POKEMON GYM", "Leader: Roxie",
                 "Poison days, poison on the stage!"]}
VIRBANK_SCENES = [
    # just in from Route 20's gate: Mom's first Xtransceiver call (the game's trigger: x 3, rows 9-12)
    {"trigger": {"zone": [3, 9, 3, 12]}, "condition": ["not:b2_virbank_arrived"], "flag": "b2_virbank_arrived",
     "cast": [], "call": ["Bzzzt... bzzzt... The Xtransceiver is ringing!"], "then": "event:b2_mom_call"},
    # by the Pokemon Center: Roxie and her father, the captain (the game's trigger: x 13, rows 10-12)
    {"trigger": {"zone": [13, 10, 13, 12]}, "condition": ["b2_virbank_arrived", "not:b2_roxie_argument"], "flag": "b2_roxie_argument",
     "cast": [{"sheet": "b2_c359.png", "from": [19, 11], "path": [[19, 11]], "face": "l", "stay": True,
               "lines": ["???: Roxie, don't try to stop me! I'm off to Pokestar Studios to live up to my true potential!",
                         "???: I'll be a ship's captain AND a movie star!"]},
              {"sheet": "b2_c224.png", "from": [17, 11], "path": [[17, 11]], "face": "r", "stay": True,
               "lines": ["Roxie: Get real, Pop! You're a captain already! If your ship doesn't sail, people can't get anywhere!"]},
              {"as": 0, "lines": ["Captain: Oh, my dear daughter. You're a Gym Leader and you lead a band, don't you?",
                                  "Captain: If you can do two jobs, so can I! Off to my audition!"],
               "leave": [24, 1]},
              {"as": 1, "lines": ["Roxie: AAAAAH! You dim, dense, dumb, daft, dorky... DOOFUS!",
                                  "Roxie: Two jobs aren't the problem! Leaving people stuck is the problem!",
                                  "Roxie: ...Oh! A Trainer? Sorry you saw that. If you want a battle, come to my Gym!"],
               "leave": [36, 28]}]},
    # the road north to Pokestar Studios: shut till the Gym is done (the game's trigger: 23-27, row 2)
    {"who": "Pokestar guard", "trigger": {"zone": [23, 2, 27, 2]}, "condition": ["not:b2_toxic_badge"], "every": True,
     "lines": ["Sorry! Auditions are in progress. No one without a pass gets through!"], "push": [0, 1]},
    # Team Plasma at the docks (on the way onto the pier)
    {"trigger": {"zone": [43, 29, 45, 31]}, "condition": DOCK + ["not:b2_dock_scene"], "flag": "b2_dock_scene",
     "cast": [{"person": "Roxie", "face": "r", "stay": True,
               "lines": ["Roxie: So you lot are Team Plasma, huh?"]},
              {"person": "Plasma Grunt  ", "face": "l", "stay": True,
               "lines": ["Plasma Grunt: That's right! Two years ago the one we called our king betrayed us, and our plan to rule Unova failed!",
                         "Plasma Grunt: But we'll never give up! We'll free every Pokemon from their Trainers!"]},
              {"person": "{rival_name} ", "face": "r", "stay": True,
               "lines": ["{rival_name}: Shut it! You talk about saving Pokemon, but you're nothing but thieves!",
                         "{rival_name}: I'll crush you and your new plans!"]},
              {"person": "Roxie", "face": "l", "lines": ["Roxie: {player_name}! Help out! Take the one in the middle!"]}]},
    # after the battle (where it was fought): the Grunts run, Roxie's thanks: HM Cut
    {"trigger": {"zone": [40, 28, 52, 31]}, "condition": ["b2_dock_grunt_battled", "not:b2_virbank_dock"], "flag": "b2_virbank_dock",
     "cast": [{"sheet": "b2_c293.png", "from": [50, 29], "path": [[55, 29], [63, 29]],
               "lines": ["Plasma Grunts: Run for it!"], "leave_path": [[63, 29]], "gone": True},
              {"sheet": "b2_hugh.png", "from": [46, 31], "to": "player", "stay": True,
               "lines": ["{rival_name}: Tsk! What a bunch of creeps!"]},
              {"sheet": "b2_c224.png", "from": [47, 29], "to": "player",
               "lines": ["Roxie: If I'd lost, my Pokemon would've been taken! Thanks, you two. Here, use this!",
                         "{player_name} received HM01 Cut!",
                         "{rival_name}: A Hidden Machine! Cut. A Pokemon that knows it can cut down small trees, even outside battle.",
                         "Roxie: They split up! You two, go check Route 20! I'll look around town."],
               "then": "event:b2_cut", "leave": [36, 28]},
              {"as": 1, "lines": ["{rival_name}: Come on, {player_name}! Back west, through the gate!"], "leave": [2, 10]}]},
    # back from Route 20: Pop Roxie, home from the studios (the game's trigger: x 47, rows 29-31)
    {"trigger": {"zone": [43, 29, 47, 31]}, "condition": ["b2_r20_hugh", "not:b2_pop_roxie_back"], "flag": "b2_pop_roxie_back",
     "cast": [{"sheet": "b2_c224.png", "from": [48, 29], "path": [[48, 29]], "face": "d", "stay": True,
               "lines": ["Roxie: I thought your movie was pretty good, Pop."]},
              {"sheet": "b2_c359.png", "from": [48, 31], "path": [[48, 31]], "face": "u", "stay": True,
               "lines": ["Pop Roxie: So you saw it... No, it wasn't the movie. It was me. I never really became Riolu-Man.",
                         "Pop Roxie: Acting like that won't thrill anyone..."]},
              {"as": 0, "lines": ["Roxie: C'mon, don't get down! You can keep trying while you captain the ship.",
                                  "Roxie: Just don't leave people stuck, and I won't get mad."]},
              {"as": 1, "lines": ["Pop Roxie: ...Oh! Did you hear us? Team Plasma got away, it seems. At least they're gone.",
                                  "Pop Roxie: Right! I'll do my best as a captain, and thrill everyone by barreling through rough waves!",
                                  "Pop Roxie: The ship sails for Castelia City whenever you're ready. Come to the terminal!"],
               "leave": [50, 28]},
              {"as": 0, "lines": ["Roxie: Thanks for everything, {player_name}. Go see the world!"], "leave": [36, 28]}]},
]
VIRBANK = town(
    448, VIRBANK_PEOPLE, VIRBANK_SIGNS, VIRBANK_DOORS, rooms={
        "gate_w": room(447, {0: {"text": "Gate attendant", "action": "EVENT", "event": {
                                 "lines": ["Hello! Oh, you're travelling with Pokemon! The more you have, the more fun your journey gets.",
                                           "Here! Take these, and catch some more!"],
                                 "gift_item": {"GREAT_BALL": 2}, "flag": "b2_virbank_gate_balls",
                                 "done": ["Cheerful company shortens the miles, they say!"]}},
                             1: _say("Man in the gate", "You know what they say: cheerful company shortens the miles!"),
                             2: _say("Girl in the gate", "When you walk, the grass rustles... It's Pokemon hide-and-seek!",
                                     "Audino hide in rustling grass. They give lots of Exp. Points, too!")},
                         {1: ["ROUTE 20  -  VIRBANK CITY"]}, (1, 10), exits_extra={446: ("<", "UNOVA_ROUTE_20")},
                         scenes=[{"who": "Gate attendant", "trigger": {"zone": [13, 4, 13, 8]}, "condition": ["not:b2_virbank_gate_balls"],
                                  "approach": True, "then": "talk"}]),
        "center": room(454, {2: {"text": "Pokémon Center", "action": "HEAL"},
                             3: {"text": "Shop", "action": "SHOP"},
                             4: _say("Clerk ", "Welcome! The counter on the left sells everyday items."),
                             5: _say("Clerk  ", "Specialty Poke Balls are over here! Each one's good at something different."),
                             9: {"text": "Mr. Medal", "action": "EVENT", "event": {"medal_rally": True}},
                             0: _say("Boy by the door", "Roxie told me: fight Poison-types with Poison-types! She's a Gym Leader AND she plays in a band!"),
                             1: _say("Boy by the door ", "The more Gym Badges you have, the more things the shop will sell you. I didn't know that!"),
                             6: _say("Girl with questions", "Hi! Question! Do you like playing outside, or at home?",
                                     "...I see, I see! I'd say you're a curious one!"),
                             7: _say("Worker by the counter", "Healing here is free! That's a relief after a day at the complex."),
                             8: _say("Woman by the sofa", "Virbank's always foggy. I like it, though. It's cosy."),
                             10: _say("Man by the door", "Lots of people come through here for the ship to Castelia."),
                             11: _say("Man at the PC", "I keep my best Pokemon in a Box, ready for any big battle.")},
                       {}, (18, 8)),
        "house_ne": room(449, {0: _say("Woman with an Audino", "I can't wait for Pokestar Studios! My dear Audino is going to be in a movie!"),
                               1: _say("Woman by the table", "When a Pokemon evolves, it changes shape and gets stronger.",
                                       "If you stop it evolving, though, it learns some moves sooner!"),
                               2: _say("Audino", "Audino: Brrrm... brrrm."),
                               3: _ball("Poke Ball in the house", "POKE_TOY", "b2_virbank_poke_toy", name="a Poke Toy")},
                         {}, (32, 8)),
        "nursery": room(450, {1: {"text": "Nursery Aide", "action": "EVENT", "event": {
                                  "lines": ["Trainer! In case one of your Pokemon gets burned, please use this!"],
                                  "gift_item": {"BURN_HEAL": 1}, "flag": "b2_virbank_burn_heal",
                                  "done": ["A burn lowers a Pokemon's HP and its Attack. It's a real mess!"]}},
                              0: _say("Worker by the window", "My Pokemon used to be wimpy. Then they trained at the complex. Now look at them!"),
                              5: _say("Nursery Aide ", "The children teach me so much. Your Pokemon can be your teachers, too!"),
                              2: _say("Little boy", "Shop clerks sell different things! Did you know?"),
                              3: _say("Little girl", "If you use a Repel, wild Pokemon won't come out as much!"),
                              4: _say("Little girl ", "The Pokemon at the top of your list goes out first! I know great things!")},
                        {}, (9, 28)),
        "house_s": room(451, {0: _say("Woman by the table", "Two years ago a group called Team Plasma tried to take over Unova,",
                                      "led by a hero who was with the legendary Pokemon {legend}."),
                              1: _say("Boy in the house", "I'm going to be a hero, and make friends with {legend}! It's a legendary Pokemon! I don't know much about it, though..."),
                              2: _say("Old woman", "Oh, a Pokemon Trainer? My grandson goes round the Gyms with his Pokemon too, collecting Badges.")},
                        {}, (33, 28)),
        "terminal": room(452, {2: [_say("Sailor at the counter", "If you want the captain, he's at Pokestar Studios! Says he'll be a captain AND an actor.",
                                        condition=["not:b2_pop_roxie_back"]),
                                   {"text": "Pop Roxie", "action": "EVENT", "condition": ["b2_pop_roxie_back", "not:b2_sailed_castelia"],
                                    "_look": "sheet:b2_c359.png",
                                    "event": {"lines": ["Pop Roxie: Ahoy! Shall we set sail for Castelia City? Please, step this way!"],
                                              "flag": "b2_sailed_castelia", "travel": "CASTELIA_CITY", "land": ["prime_pier", 14, 11]}},
                                   {"text": "Pop Roxie ", "action": "EVENT", "condition": ["b2_sailed_castelia"], "_look": "sheet:b2_c359.png",
                                    "event": {"lines": ["Pop Roxie: Off to Castelia City again? All aboard!"], "travel": "CASTELIA_CITY",
                                              "land": ["prime_pier", 14, 11]}}],
                               0: _say("Sailor by the door", "The ship to Castelia City leaves from here! It crosses seas too rough for Pokemon to swim."),
                               1: _say("Old woman on the bench", "Your life is your own. Work hard at one thing, or try lots of different things!"),
                               },
                         {}, (50, 28), extra_people=[(7, 6, _say("{rival_name}", "{rival_name}: You're heading to Castelia City too, right? I'm going after Team Plasma!",
                                                                 condition=["b2_pop_roxie_back", "not:b2_sailed_castelia"], _look="sheet:b2_hugh.png"))],
                         scenes=[{"who": "{rival_name}", "trigger": "enter", "condition": ["b2_pop_roxie_back", "not:b2_hugh_terminal"],
                                  "flag": "b2_hugh_terminal", "approach": True,
                                  "lines": ["{rival_name}: {player_name}! You're going to Castelia City, right?",
                                            "{rival_name}: Team Plasma's travelling by ship. I'm going to find them. I can't forgive those guys!"]}]),
        "gate_n": room(453, {0: _say("Gate attendant", "Welcome! Through this gate is Pokestar Studios!"),
                             1: _say("Woman in the gate", "Pokestar Studios! It's where you get to live all kinds of different lives!")},
                       {}, (24, 0), exits_extra={566: ("^", "POKESTAR_STUDIOS")}),
    },
    edges={"v": ("VIRBANK_COMPLEX_OUTSIDE", [(2, 31), (17, 31), (18, 31), (19, 31)])},
    edge_to={"%d,31" % x: [x, 0] for x in (2, 17, 18, 19)},
    hidden={"4,24": "ANTIDOTE"},
    scenes=VIRBANK_SCENES,
)

# ---------------------------------------------------------------------------------------------- Roxie's Gym (455, 502)
# The lobby (Clyde), then up to the stage: a rock club. The band's too loud for Roxie to hear you till her two bandmates
# (Roughneck Nicky, Guitarist Billy Jo) are beaten. After her: a scout from Pokestar Studios; Roxie runs off after her father.
GYM_VIRBANK_STAGE = room(
    502, {0: [{"text": "Gym", "action": "GYM", "_look": "sheet:b2_c295.png", "condition": ["not:b2_toxic_badge"]},
              _say("Roxie ", "Roxie: Using the Pokemon I like, and reaching people with the music I like: that's who I am!",
                   "Roxie: Do what you enjoy, your own way. Just don't cause anyone trouble!",
                   condition=["b2_virbank_dock"], _look="sheet:b2_c295.png")],
          1: {"text": "Roughneck Nicky", "action": "EVENT", "event": {
              "lines": ["Roughneck Nicky: Can't hear ya over the music! Let's battle instead!"],
              "battle": {"name": "Roughneck Nicky", "class": "ROUGHNECK", "sprite": "b2_roughneck.png", "team": [88, 109], "levels": [14, 14],
                         "rewards": {"balls": 2}, "dialogue": {"player_won": ["Roughneck Nicky: The music stopped... that means I lost!"]}},
              "flag": "gym_trainer_VIRBANK_CITY_1", "done": ["Roughneck Nicky: Roxie can hear you now. Go on!"]}},
          2: {"text": "Guitarist Billy Jo", "action": "EVENT", "event": {
              "lines": ["Guitarist Billy Jo: This next song is a poisonous one! Here we go!"],
              "battle": {"name": "Guitarist Billy Jo", "class": "GUITARIST", "sprite": "b2_guitarist.png", "team": [543, 109], "levels": [14, 14],
                         "rewards": {"balls": 2}, "dialogue": {"player_won": ["Guitarist Billy Jo: My strings! You've cut the show short!"]}},
              "flag": "gym_trainer_VIRBANK_CITY_2", "done": ["Guitarist Billy Jo: The stage is all yours. Roxie's waiting!"]}},
          5: _say("Sound engineer", "I run the sound! I balance it so everyone can hear. You balance your team's types, right?")},
    {}, (0, 0), stairs={455: ("v", "ROOM:gym")},
    scenes=[{"trigger": {"zone": [3, 6, 4, 6]}, "condition": ["not:gym_trainer_VIRBANK_CITY_2"], "every": True,
             "cast": [], "call": ["The band is way too loud! Roxie can't hear a thing. Stop the music first: beat her bandmates!"]},
            {"trigger": {"zone": [0, 0, 17, 16]}, "condition": ["b2_toxic_badge", "not:b2_scout_met"], "flag": "b2_scout_met",
             "cast": [{"sheet": "b2_c358.png", "from": [8, 15], "to": "player", "stay": True,
                       "lines": ["???: Hey, you! I could tell you were something special during that battle with Roxie!",
                                 "Scout: I'm a scout for Pokestar Studios, north of town. Please, come with me to the studios!"]},
                      {"sheet": "b2_c224.png", "from": [8, 3], "to": "player",
                       "lines": ["Roxie: You're going to Pokestar Studios?! OH! I forgot! The old man!",
                                 "Roxie: I have to drag him back to work as captain!"], "leave": [8, 15]},
                      {"as": 0, "lines": ["Scout: I'll be waiting for you at the studios. Just go north through the gate!"],
                       "leave": [8, 15]}]}],
)
GYM_VIRBANK = room(
    455, {0: {"text": "Clyde", "action": "EVENT", "event": {
              "lines": ["This is a Pokemon Gym, and a rock club too! The Leader and her band are practising inside.",
                        "You'll need to stay hydrated. Here you go!"],
              "gift_item": {"FRESH_WATER": 1}, "flag": "b2_clyde_virbank",
              "done": ["Everyone here uses Poison-types! Grass and Bug moves don't work well on them.",
                       "And a poisoned Pokemon keeps losing HP. Bring Antidotes!"]}}},
    {5: ["VIRBANK CITY POKEMON GYM", "Leader: Roxie"], 6: ["I can sing! Wanted: the rest of a band!"]},
    (36, 27), stairs={502: ("^", "ROOM:gym_stage")},
    scenes=[{"who": "Clyde", "trigger": {"zone": [8, 3, 10, 3]}, "condition": ["not:b2_clyde_virbank"], "approach": True, "then": "talk"}],
)
VIRBANK["rooms"]["gym"] = GYM_VIRBANK
VIRBANK["rooms"]["gym_stage"] = GYM_VIRBANK_STAGE

# -------------------------------------------------------------------------------------------------- Virbank Complex
# 456 the outside (south of the city, by its edge): the Roughneck's daily ball swap, a Silk Scarf, an X Accuracy, a hidden
# Pearl. 457 the Complex (its gate at the top): three trainers, the foreman's three new Workers (TM94 Rock Smash), the
# Scientist who talks to himself (an Ether, the third time), a small tree for Cut, the Habitat List girl.
COMPLEX_OUTSIDE = route(
    456, {2: {"text": "Roughneck by the crane", "action": "EVENT", "event": {
              "lines": ["Yo! Good deal here. Your Poke Ball for my Great Ball?"],
              "ball_swap": "GREAT_BALL", "daily": True, "flag": "b2_complex_swap",
              "fail": ["You don't even have a Poke Ball?! Come back with one!"],
              "done": ["See? Good deal, right? We can trade again tomorrow!"]}},
          0: _ball("Poke Ball behind the Roughneck", "SILK_SCARF", "b2_complex_silk_scarf", name="a Silk Scarf"),
          1: _ball("Poke Ball in the grass", "X_ACCURACY", "b2_complex_x_accuracy", name="an X Accuracy")},
    {1: ["VIRBANK COMPLEX", "Where fire meets steel."]},
    exits={"^": ("VIRBANK_CITY", [(2, 0), (17, 0), (18, 0), (19, 0)]),
           "v": ("VIRBANK_COMPLEX", [(x, 21) for x in range(16, 21)])},
    edge_to={"%d,0" % x: [x, 31] for x in (2, 17, 18, 19)},
    hidden={"30,1": "PEARL"},
    split=True,   # (the west lane to the Silk Scarf: in from Virbank's own west lane, by its edge)
)
WORKERS = {   # (the foreman's three new Workers: B2W2's teams, Normal mode)
    6: ("Worker Nathan", [447, 506], "Every day's the same... I get bored, so sure, let's battle!",
        "It's fine if every day's the same here. It means there's no trouble!"),
    5: ("Worker Mitchell", [504, 239], "I came here so my Pokemon could do great things. The foreman says battle? Okay!",
        "I forgot! If I don't work hard, my Pokemon never get to shine. Time to get to work!"),
    4: ("Worker Isaac", [240, 109], "I'm happy just being with my Pokemon... A battle? I'll play a bit.",
        "Huh! Battling sure fires you up!"),
}
COMPLEX_PEOPLE = {
    3: [{"text": "Foreman", "action": "EVENT", "condition": ["not:b2_foreman_ask"], "event": {
            "lines": ["Hey there, Trainer! Your Pokemon look full of energy! Can I ask a favour?",
                      "I've got three new Workers who need firing up. Battle them for me!",
                      "They're in different parts of the complex. Thanks!"], "flag": "b2_foreman_ask"}},
        {"text": "Foreman ", "action": "EVENT", "condition": ["b2_worker_6", "b2_worker_5", "b2_worker_4"], "event": {
            "lines": ["Hey! You did it, didn't you! Here's a token of my thanks!"],
            "gift_item": {"TM294": 1}, "flag": "b2_foreman_tm294",
            "done": ["The complex is lively now. Everyone's fired up and ready to go!"]}},
        _say("Foreman  ", "The three new Workers are in different parts of the complex. Go get 'em fired up!",
             condition=["b2_foreman_ask", {"any": ["not:b2_worker_4", "not:b2_worker_5", "not:b2_worker_6"]}])],
    7: {"text": "Scientist by the tower", "action": "EVENT", "condition": ["not:b2_sci_1"], "event": {
        "lines": ["Heating crude oil splits it into its parts... That's what this distillation tower is for!",
                  "...Oh! My knowledge overflowed, and somebody heard! Excuse me!"], "flag": "b2_sci_1"}},
    11: [{"text": "Girl in the south", "action": "EVENT", "condition": ["habitat:VIRBANK_COMPLEX"], "event": {
             "lines": ["Amazing! Your Habitat List for the complex is full! So many Pokemon live here!", "Here, take these as thanks!"],
             "gift_item": {"GREAT_BALL": 5}, "flag": "b2_complex_habitat",
             "done": ["Fill in the Habitat Lists and you'll finish the Pokedex before you know it!"]}},
         _say("Girl in the south ", "Oh! You have a Pokedex! The newest ones have a Habitat List, I hear.",
              "Show me when the complex's list is full!", condition=["not:habitat:VIRBANK_COMPLEX"])],
    8: _ball("Poke Ball past the small tree", "SUPER_POTION", "b2_complex_super_potion", name="a Super Potion"),
    9: _ball("Poke Ball by the south-east tanks", "TM018", "b2_complex_tm018", name="TM018 Thief"),
}
for _n, (_name, _team, _hi, _won) in WORKERS.items():
    COMPLEX_PEOPLE[_n] = [
        {"text": _name + " ", "action": "EVENT", "condition": ["b2_foreman_ask"], "event": {
            "lines": [_name + ": " + _hi], "flag": "b2_worker_%d" % _n, "done": [_name + ": " + _won],
            "battle": {"name": _name, "class": "WORKER", "sprite": "b2_worker.png", "team": _team, "levels": [12, 12],
                       "rewards": {"balls": 3}, "dialogue": {"player_won": [_name + ": " + _won]}}}},
        _say(_name, "Working at this complex was my dream... and now that it's come true, I don't know what's next.",
             condition=["not:b2_foreman_ask"])]
COMPLEX_SCIENTIST = [   # (the Scientist runs off as you listen: to the south-west smokestack, then the south clearing; an Ether)
    (10, 44, {"text": "Scientist by the smokestack", "action": "EVENT", "condition": ["b2_sci_1", "not:b2_sci_2"], "event": {
        "lines": ["The smokestacks rise right up into the sky. They burn off waste gas, you know.",
                  "...Oh! You overheard more of my vast knowledge! Excuse me!"], "flag": "b2_sci_2"}}),
    (14, 55, {"text": "Scientist in the clearing", "action": "EVENT", "condition": ["b2_sci_2"], "event": {
        "lines": ["The gas holders are round because a sphere stands up best to the pressure inside!",
                  "...You're actually interested? Then you're my complex buddy! Here, take this!"],
        "gift_item": {"ETHER": 1}, "flag": "b2_sci_ether",
        "done": ["The foreman even offered me a job. But I'm happy just looking at the complex!"]}}),
]
COMPLEX = route(
    457, COMPLEX_PEOPLE, {},
    exits={"^": ("VIRBANK_COMPLEX_OUTSIDE", [(x, 17) for x in range(16, 21)])},
    trainers={0: ("Youngster Masahiro", 3), 1: ("Lass Daya", 1), 2: ("Youngster Waylon", 1)},
    extra_people=COMPLEX_SCIENTIST,
    hidden={"23,47": "GREAT_BALL", "26,29": "TINY_MUSHROOM"},
)
COMPLEX["art"][24] = COMPLEX["art"][24][:4] + "2" + COMPLEX["art"][24][5:]   # (the small tree on the west path: Cut, the game's person 10)

# ------------------------------------------------------------------------------------------------- Pokestar Studios
# 566: the plaza (in from Virbank's north gate at the bottom), the soundstage (568, its effects room 567) and the theater
# (574). After Roxie's badge the scout and the boss, Stu Deeoh, meet you and show you round; Pop Roxie's film plays in the
# theater; then your own first film, with Brycen (the movie game: src/states/pokestar.py; more scripts after happy endings).
POKESTAR_DOORS = {574: ("house", "theater"), 568: ("house", "studio"), 453: ("gate", None, "VIRBANK_CITY")}
POKESTAR_PEOPLE = {
    3: _say("Lillipup on set", "Lillipup: Bwoo! Bowoof!"),
    4: _say("Director on set", "Hey, AD! This Lillipup's fur isn't what I pictured! Bring me another Lillipup, now!"),
    2: _say("Rookie AD", "I'm a rookie assistant director. I love movies, but I'm not good at making them yet...",
            "The director is so strict. He's always mad at me!"),
    5: _say("Director by the set", "Hey, AD! That set is in the way of my shot! Move it, right now!"),
    6: _say("Director looking up", "Hey, AD! Those clouds don't suit my film at all! Get them out of the sky, right now!"),
    7: _say("Director by the bridge", "You did it, AD! A perfect scene! Now we reshoot all the others from scratch!"),
    8: _say("Actor rehearsing", "I'm rehearsing. To make a good film, the work before the shoot matters most!"),
    9: _say("Portrait seller", "How about a portrait of one of Pokestar Studios' famous stars?",
            "Brycen's is the hot ticket right now!"),
    10: _say("Man by the portraits", "Man... that director's off again. There's a fine line between genius and madness..."),
    11: _say("Boy by the posters", "Pokestar Studios makes horror films too. Who even watches kids' stuff like that?!"),
    12: _say("Woman by the trailer", "There's a dressing room inside this trailer. Costumes, makeup, script checks!"),
    13: _say("Boy dreaming big", "Someday I'll be in pictures, become a famous actor, and buy a mansion! A HUGE one!"),
    14: _say("Child actress", "Todos me consideran una nina prodigio! Soy una autentica estrella!"),
    15: _say("Her manager", "I'm her manager. She says: everyone knows her as a brilliant child actress. And a top star!"),
    16: _say("Girl by the posters", "Just looking at the posters is exciting! Which movie should I watch today?"),
    17: _say("Woman waiting", "I've been waiting three hours... How long does makeup take, anyway?"),
    19: _say("Actress by the props", "Props and special sets are stored in here. Before computer effects, we built everything!"),
}
POKESTAR_SIGNS = {38: ["A detailed model of the Royal Unova. A set for a movie."],
                  37: ["A movie set: the Skyarrow Bridge at 1/144 scale."],
                  36: ["Movie props for shooting films."], 35: ["This fake building is so detailed, it looks real."],
                  34: ["POKESTAR STUDIOS SOUND STAGE", "No public access!"]}
POKESTAR_SCENES = [
    {"trigger": "enter", "condition": ["b2_scout_met", "not:b2_pokestar_tour"], "flag": "b2_pokestar_tour",
     "call": ["???: Hm... I see... That kid sounds promising...", "???: Indeed. And that kid should be here any moment!"],
     "cast": [{"sheet": "b2_c358.png", "from": [30, 50], "to": "player", "stay": True,
               "lines": ["Scout: Welcome... to Pokestar Studios! {player_name}, we've been waiting for you!",
                         "Scout: This is our boss, Mr. Stu Deeoh!"]},
              {"sheet": "b2_c345.png", "from": [32, 50], "to": "player",
               "lines": ["Stu Deeoh: Bonsoir! Hello! I'm Stu Deeoh! Charmed, I'm sure!",
                         "Stu Deeoh: Movies! They're amazing! They move people all over the world!",
                         "Stu Deeoh: I need a little time to prepare. In the meantime, let us show you around!"],
               "leave": [20, 21]},
              {"as": 0, "lines": ["Scout: That's my boss! What graceful footwork! Well then, come with me!",
                                  "Scout: Pokestar Studios was built for making films. It's a movie metropolis!"],
               "lead": [[45, 19, ["Scout: This is the theater! Films are shown here, and movie fans come from all over.",
                                  "Scout: Our captain from Virbank just shot his first film. Let's have a look inside!"]]],
               "leave": [45, 18]}],
     "room": ["theater", 15, 29]},
]
THEATER_SCENES = [
    {"trigger": "enter", "condition": ["b2_pokestar_tour", "not:b2_pop_roxie_movie"], "flag": "b2_pop_roxie_movie",
     "cast": [{"sheet": "b2_c358.png", "from": [14, 30], "to": "player", "stay": True,
               "lines": ["Scout: Here we are. Watching a film is the best way to learn how it all works!"]},
              {"sheet": "b2_c359.png", "from": [9, 10], "path": [[13, 12], [15, 12]], "face": "d", "stay": True,
               "lines": ["On the screen: 'RIOLU-MAN!' starring the captain from Virbank...",
                         "Riolu-Man: Have no fear! Riolu-Man is... um... what's my line?",
                         "The audience yawns. Someone's snoring in the back row..."]},
              {"as": 1, "lines": ["Pop Roxie: ...That's not how I pictured it. I'll head back to Virbank."], "leave": [14, 31]},
              {"as": 0, "lines": ["Scout: Hmm. Not every film's a hit. Now it's your turn, {player_name}!",
                                  "Scout: The soundstage is west across the plaza. Mr. Deeoh's waiting with a script!"],
               "leave": [14, 31]}]},
]
STUDIO_SCENES = [
    {"trigger": {"zone": [12, 18, 16, 20]}, "condition": ["b2_pop_roxie_movie", "not:b2_first_film"],
     "cast": [{"sheet": "b2_c345.png", "from": [14, 15], "to": "player", "stay": True,
               "lines": ["Stu Deeoh: Ah, there you are! Today's film: 'Brycen-Man Strikes Back'!",
                         "Stu Deeoh: Your co-star is the great Brycen himself, as the villain! Your partner: a rental Pokemon.",
                         "Stu Deeoh: Pick your lines as the scene goes. Choose the ones that feel just right! Places, everyone!"]}],
     "then": "event:b2_first_film"},
]
POKESTAR = town(
    566, POKESTAR_PEOPLE, POKESTAR_SIGNS, POKESTAR_DOORS, rooms={
        "studio": room(568, {0: {"text": "Assistant director", "action": "EVENT", "condition": ["b2_first_film"],
                                 "event": {"lines": ["Ready to shoot? Pick a script!"], "scene": "pokestar"}},
                             3: _say("Receptionist", "Welcome to the soundstage of Pokestar Studios!"),
                             4: _say("Dressing room guard", "Only special stars approved by the boss may use this dressing room. Scram!"),
                             5: _say("Girl with a Lillipup", "Movies here use rental Pokemon. Does that mean my Lillipup can't be in one?"),
                             6: _say("Boy with a Stunfisk", "Shoot a film with a rental Pokemon and get a happy ending,",
                                     "and then you can act with your own! Me and my Stunfisk are working on it!"),
                             7: _say("Stunfisk", "Stunfisk: ..."),
                             8: _say("Actress", "Hi! New here? If you're an actor, check the script! Work hard and be a star like Brycen!"),
                             9: _say("Effects specialist", "See the green screens? What's shot in front of them becomes amazing scenes!"),
                             10: _say("Studio guide", "Films here follow a script. Choose the line that makes you think: this is great!",
                                      "The lines you choose change how your co-stars act, and how the story ends."),
                             11: _say("Guard by the back", "The back of the soundstage is staff only.")},
                       {}, (19, 20), stairs={567: ("^", "ROOM:studio_vfx")}, scenes=STUDIO_SCENES),
        "studio_vfx": room(567, {0: _say("Suit actor", "This jumpsuit is cutting-edge effects tech. It's still embarrassing to wear!"),
                                 1: _say("Suit actor ", "VFX means visual effects: computers that change the pictures we shoot!"),
                                 4: _say("Screenwriter", "I write the scripts! My head's packed with nothing but stories."),
                                 7: _say("Prop maker", "I'm a big guy, but I make small props. Even furniture for the sets!"),
                                 8: _say("Cameraman", "Hello! I'm the cinematographer. Put simply, the cameraman."),
                                 3: _say("Sound engineer ", "Most lines are recorded again later, in the booth. That's my job!"),
                                 6: _say("Rookie AD ", "Where's that megaphone?! I'm in trouble again if I can't find it!"),
                                 9: _say("Woman by the screens", "Every film here needs a whole team behind the camera.")},
                           {}, (0, 0), stairs={568: ("v", "ROOM:studio")}),
        "theater": room(574, {0: _say("Theater attendant", "Movies are wonderful! Two thumbs up!"),
                              1: _say("Fan in the lobby", "Hey, {player_name}! I'm a huge fan of your work!", condition=["b2_first_film"]),
                              2: _say("Woman in the lobby", "That film just now couldn't have been made without you, {player_name}!",
                                      condition=["b2_first_film"]),
                              23: _say("Old woman", "Oh my stars, a star! Your last film gave me quite a turn, dear."),
                              24: _say("Girl by the screens", "Which film should I watch? There are eight showing at once!"),
                              14: _say("Policeman", "Your film slapped the cuffs on this Policeman's heart!", condition=["b2_first_film"])},
                        {10866: ["POKESTAR STUDIOS RECORDS", "The best films' records are posted here."]},
                        (44, 18), scenes=THEATER_SCENES),
    },
    scenes=POKESTAR_SCENES,
)




# ====================================================================================================== batch 3a (11-20)
# Castelia City, Black 2's way: the waterfront avenue (zone 28, walked on the game's rails: rails.py) is the town; every
# street, pier and building is a room through its own camera (Jordan 11-20: "each street its own camera"). Doors pair
# exactly by the game's own warp numbers (castelia_room). Part 1: the city, the ship's arrival, the Harlequin Hunt, Burgh
# away and Iris to Thumb Pier. Part 2 (to come): the Sewers with Hugh, Burgh's Gym, Colress.
# Story flags: b2_sailed_castelia (Virbank's ship) -> b2_castelia_arrived (the pier: Hugh's Xtransceiver) ->
# b2_burgh_away (Gym Street: Clyde and Iris) -> b2_iris_thumb (the avenue) -> b2_thumb_scene (Thumb Pier: Hugh runs in).

CASTELIA_ROOMS = {30: "plaza", 31: "gym_street", 32: "route4_street", 33: "mode_street", 34: "castelia_street",
                  35: "narrow_street", 36: "liberty_pier", 37: "unity_pier", 38: "prime_pier", 39: "cruise_dock",
                  40: "thumb_pier", 41: "center", 42: "passerby", 43: "studio", 44: "battle_co", 45: "battle_co_47",
                  46: "battle_co_55", 47: "gf_lobby", 48: "game_freak", 49: "r4_west", 50: "r4_west_47", 53: "cafe",
                  54: "cs_west", 55: "cs_west_11", 56: "gs_west", 57: "medal_office", 58: "r4_north", 59: "r4_north_47",
                  60: "r4_south", 61: "r4_south_47", 494: "fennel", 51: "gate_route4", 252: "bridge_gate",
                  29: "gym", 488: "gym_burgh"}
CASTELIA_AREAS = {495: "CASTELIA_SEWERS", 326: "UNOVA_ROUTE_4", 551: "UNOVA_ROUTE_4", 249: "SKYARROW_BRIDGE"}   # (249: batch 12a)
_EXIT_CHARS = "v^<>ghijklqtyz"


def _thin(rows, chars):
    """A doorway box several tiles deep (the game's warp strips): only its tiles touching open ground stay a way out; the
    rest become wall (a way out is walked into from the ground beside it)."""
    h, w = len(rows), len(rows[0])
    keep = set()
    for y in range(h):
        for x in range(w):
            if rows[y][x] in chars and any(0 <= y + dy < h and 0 <= x + dx < w and rows[y + dy][x + dx] in ".N\"\""
                                           for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                keep.add((x, y))
    for y in range(h):
        for x in range(w):
            if rows[y][x] in chars and (x, y) not in keep:
                rows[y][x] = "c"


def _castelia_target(d):
    to = d["to"]
    if to == 28:
        return "ROOM:MAIN"
    if to in CASTELIA_ROOMS:
        return "ROOM:" + CASTELIA_ROOMS[to]
    return CASTELIA_AREAS.get(to)


def castelia_room(z, people, signs, extra_people=(), scenes=None, lift=None, title=None, **more):
    """A Castelia street, pier or building: each of its doors leads where the game's own warp does (the avenue, another
    room, the Sewers...). lift: [[label, room, x, y], ...]: the lift doors (the zone's two lift signs at the top wall)."""
    g = GEO[str(z)]
    sg_lines = dict(signs)
    lift_tiles = [s for s in g["signs"] if 10405 <= s["script"] <= 10418] if lift else []
    for s in lift_tiles:
        sg_lines[(s["x"], s["y"])] = ["The lift."]
    rows, ppl, sg, doors = _place(z, people, sg_lines, extra_people, counters=not g["outdoor"])
    exits, chars = {}, {}
    for d in doors:
        tgt = _castelia_target(d)
        if not tgt:
            continue
        ch = chars.get(tgt) or _EXIT_CHARS[len(chars)]
        chars[tgt] = ch
        for k in range(max(1, d["w"])):
            for j in range(max(1, d.get("h", 1))):
                if 0 <= d["x"] + k < len(rows[0]) and 0 <= d["y"] + j < len(rows):
                    rows[d["y"] + j][d["x"] + k] = ch
        exits[ch] = tgt
    _thin(rows, set(exits))
    if not 28 <= z <= 40:   # (rooms only: not the streets and piers, marked indoor in the file, nor Burgh's Gym (29), its floors reached by the threads)
        _no_drops(z, rows, set(exits))
    m = {"theme": "room", "art": ["".join(r) for r in rows], "exits": exits, "buildings": {}, "roofs": _picture(z, g["outdoor"]),
         "people": ppl}
    if sg:
        m["signs"] = sg
    if scenes:
        m["scenes"] = scenes
    if lift and not exits:   # (a floor reached only by the lift: it's where you step out)
        m["landings"] = [[f[2], f[3]] for f in lift if f[1] == CASTELIA_ROOMS.get(z)]
    if lift:
        m["sign_events"] = {"%d,%d" % (s["x"], s["y"]): {"text": "Lift", "action": "EVENT", "event": {"lift": lift}} for s in lift_tiles}
    if title:
        m["title"] = title
    m.update(_camera(z))
    m.update(more)
    return m


def _gift(label, lines, item, flag, done, count=1, **kw):
    gift = {"balls": count} if item == "balls" else {item: count}
    out = {"text": label, "action": "EVENT", "event": {"lines": list(lines), "gift_item": gift, "flag": flag, "done": list(done)}}
    out.update(kw)
    return out


def _clerk_battle(label, name, cls, sprite, team, levels, hi, won, flag, gift=None):
    ev = {"lines": [hi], "flag": flag, "done": [won],
          "battle": {"name": name, "class": cls, "sprite": sprite, "team": team, "levels": levels, "rewards": dict({"balls": 2}, **(gift or {})),
                     "dialogue": {"player_won": [won]}}}
    return {"text": label, "action": "EVENT", "event": ev}


HUNT = ["b2_hunt_medal", "b2_hunt_passerby", "b2_hunt_battleco"]


def _hunted(label, place, flag):
    """One of the Castelia Harlequin Hunt's three hidden Harlequins (B2W2)."""
    return [{"text": label, "action": "EVENT", "condition": ["b2_hunt_start", "not:" + flag], "_look": "sheet:b2_c54.png", "event": {
                "lines": ["I'm from the Castelia Harlequin Hunt! You found the %s Harlequin! All riiight!" % place], "flag": flag}},
            _say(label + " ", "Enjoy Castelia City! Every corner has something to see.", _look="sheet:b2_c54.png",
                 condition=[{"any": ["not:b2_hunt_start", flag]}])]


BATTLE_CO_LIFT = [["1F", "battle_co", 6, 2], ["47F", "battle_co_47", 6, 1], ["55F", "battle_co_55", 6, 2]]
GF_LIFT = [["1F", "gf_lobby", 6, 2], ["22F", "game_freak", 6, 2]]
R4W_LIFT = [["1F", "r4_west", 6, 2], ["47F", "r4_west_47", 6, 2]]
CSW_LIFT = [["1F", "cs_west", 6, 2], ["11F", "cs_west_11", 6, 2]]
GSW_LIFT = [["1F", "gs_west", 6, 2], ["2F", "medal_office", 6, 2], ["3F", "fennel", 6, 2]]
R4N_LIFT = [["1F", "r4_north", 6, 2], ["47F", "r4_north_47", 6, 1]]
R4S_LIFT = [["1F", "r4_south", 6, 2], ["47F", "r4_south_47", 6, 1]]

CASTELIA_PEOPLE = {   # (the avenue: Oceanfront Road)
    12: _say("Iris", "Iris: Thumb Pier's just past here! Come on, come on!", condition=["b2_burgh_away", "not:b2_thumb_scene"],
             _look="sheet:b2_c355.png"),
    1: _say("Clerk by the railing", "When I fall asleep in my bed... when my Pokemon lands a critical hit... So many things make me happy!"),
    5: _say("Clerk on her break", "I'm a battling Clerk! If I don't give up, I'll win someday!"),
    6: _say("Tired clerk", "Everyone's faces blend together... Is that because I'm tired?"),
    7: _say("Clerk with a coffee", "When you're tired, rest! Don't force yourself to be cheerful."),
    9: _say("Clerk thinking", "Should I change my Pokemon's moves, or its held item?"),
    10: _say("Clerk looking out to sea", "Living among so many people... do you have to like everyone, or just yourself?"),
    3: _say("Man by the steps", "I wonder what Castelia was like before it got this big."),
    2: _say("Clerk on the corner", "The Pokemon and the people here are so full of life!"),
    8: _say("Battle Company clerk", "The Battle Company needs people for focus testing. Confident Trainers, come and try it!"),
    4: _say("Clerk by the bay", "Seasons and trends always pass..."),
    11: [{"text": "Harlequin", "action": "EVENT", "condition": ["not:b2_hunt_start"], "event": {
             "lines": ["Welcome to Castelia City! It's the Castelia Harlequin Hunt!",
                       "First time here? Here, have this! Get around the city in style!",
                       "{player_name} received a Bicycle!",
                       "The rules are simple: find the three Harlequins hiding in the city. The Medal Office, Passerby Analytics HQ, and the Battle Company!"],
             "gift_item": {"BICYCLE": 1}, "flag": "b2_hunt_start"}},
         {"text": "Harlequin ", "action": "EVENT", "condition": HUNT, "event": {
             "lines": ["You found all three! You've completed the Castelia Harlequin Hunt! Here's your prize!"],
             "gift_item": {"RARE_CANDY": 1}, "flag": "b2_hunt_done",
             "done": ["The Hunt's a way to make more people love Castelia City! Come back any time!"]}},
         _say("Harlequin  ", "Still hunting? The Medal Office, Passerby Analytics HQ and the Battle Company!",
              condition=["b2_hunt_start", {"any": ["not:" + f for f in HUNT]}])],
}
CASTELIA_SIGNS = {(70, 37): ["CASTELIA CITY", "A city of grandeur."], 3: ["AHEAD: CASTELIA STREET", "Ocean side: Cruise Dock"],
                  4: ["AHEAD: MODE STREET", "Ocean side: Prime Pier"], 5: ["AHEAD: NARROW STREET", "Ocean side: Unity Pier"],
                  6: ["AHEAD: POKEMON GYM", "Ocean side: Liberty Pier"], 7: ["PASSERBY ANALYTICS HQ", "...people pass by as they walk along."],
                  8: ["BATTLE COMPANY", "Talented Trainers welcome!"]}
CASTELIA_SCENES = [
    # Iris waits by the way to Thumb Pier (the game's trigger: 77, 39-44)
    {"trigger": {"zone": [76, 38, 79, 45]}, "condition": ["b2_burgh_away", "not:b2_iris_thumb"], "flag": "b2_iris_thumb",
     "cast": [{"person": "Iris", "face": "d", "lines": ["Iris: Hey, c'mon! Thumb Pier's past here!",
                                                     "Iris: Suspicious places in Castelia? There's really only one that comes to mind!",
                                                     "Iris: This way! This way! Come and look!"], "leave_path": [[76, 31]], "gone": True}]},
]

# --- the avenue's ways into its streets and piers: the game's own warp boxes (the doors to 41, 42, 44 are buildings)
_ave_edges, _ave_to = {}, {}
for _d in GEO["28"]["doors"]:
    _t = _castelia_target(_d)
    if not _t or _d["to"] in (41, 42, 44):
        continue
    _ch = _ave_to.get(_t) or "ghijklqtyz<>"[len(_ave_to)]
    _ave_to[_t] = _ch
    _box = [(_d["x"] + k, _d["y"] + j) for k in range(_d["w"]) for j in range(_d["h"])]
    _open_at = lambda x, y: 0 <= y < len(GEO["28"]["rows"]) and 0 <= x < len(GEO["28"]["rows"][y]) and GEO["28"]["rows"][y][x] == "."
    _touch = lambda b: any(_open_at(x + dx, y + dy) for x, y in b for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    if not _touch(_box):   # (the rails' road stops short of a warp box: Narrow Street's, x 30-32 with the road ending at 28:
        for _n in range(1, 4):   #  slid onto the road's edge, or it is thinned away and the street can't be entered; 11-21)
            _moved = next((m_ for m_ in ([(x - _n, y) for x, y in _box], [(x + _n, y) for x, y in _box], [(x, y - _n) for x, y in _box],
                                         [(x, y + _n) for x, y in _box]) if _touch(m_)), None)
            if _moved:
                _box = _moved
                break
    _ave_edges.setdefault(_ch, (_t, []))[1].extend(_box)

PRIME_PIER_SCENES = [
    {"trigger": "enter", "condition": ["b2_sailed_castelia", "not:b2_castelia_arrived"], "flag": "b2_castelia_arrived",
     "cast": [{"person": "Pop Roxie", "face": "r", "lines": ["Pop Roxie: Everyone, we've arrived at Castelia City!"]},
              {"sheet": "b2_hugh.png", "from": [12, 9], "to": "player",
               "lines": ["{rival_name}: So this is Castelia City... It's way bigger than I'd heard!",
                         "{rival_name}: Doesn't matter. I'll find Team Plasma wherever they run!",
                         "{rival_name}: Oh yeah, {player_name}! Let's register each other's Xtransceiver numbers.",
                         "{rival_name}: Back in Aspertia we never needed to. We could just see each other!",
                         "{player_name} registered {rival_name} in the Xtransceiver!"],
               "leave": [13, 1]}]},
]
GYM_STREET_SCENES = [
    # Burgh's away: Clyde at the Gym, then Iris (the game's script 2 at the Gym door)
    {"trigger": {"zone": [19, 44, 25, 52]}, "condition": ["b2_castelia_arrived", "not:b2_burgh_away"], "flag": "b2_burgh_away",
     "cast": [{"person": "Clyde", "face": "l",
               "lines": ["Clyde: If you're looking for Gym Leader Burgh, he said there might be trouble, and off he went!",
                         "Clyde: Feel free to go and look for him!"], "stay": True},
              {"sheet": "b2_c355.png", "from": [16, 62], "to": "player", "stay": True,
               "lines": ["???: Huh? Burgh vanished again?"]},
              {"person": "Clyde", "face": "l", "lines": ["Clyde: Oh! Hello, Iris. Something came up, and Burgh isn't here right now."]},
              {"as": 1, "lines": ["Iris: Hmm... Isn't Burgh always vanishing? He says he's got artist's block and wanders off.",
                                  "Iris: Hi! Who are you? ...Looking for Team Plasma? But they broke up two years ago!",
                                  "Iris: Doesn't matter! You've got a problem, so I'll help!",
                                  "Iris: Hmm... where would suspicious people go to hide?",
                                  "Iris: ...That's it! That might be where they are!"], "leave": [16, 62]},
              {"person": "Clyde", "face": "l",
               "lines": ["Clyde: Good grief... Burgh and Iris are so alike.",
                         "Clyde: Looks like she went round the corner, toward the Pokemon Center. Follow the street down to the sea, then east!"]}]},
    # the Gym's shut till Burgh's back (after the Sewers)
    {"trigger": {"zone": [24, 48, 24, 48]}, "condition": ["not:b2_sewers_done"], "every": True,
     "cast": [], "call": ["Clyde: Sorry! Burgh isn't here right now."], "push": [-1, 0]},
]
THUMB_PIER_SCENES = [
    # Iris shows you the way into the Sewers; Hugh runs in (the game's triggers: 4, 9-18 and 9-11, 19)
    {"trigger": {"zone": [2, 8, 8, 19]}, "condition": ["b2_iris_thumb", "not:b2_thumb_scene"], "flag": "b2_thumb_scene",
     "cast": [{"person": "Iris ", "face": "l",
               "lines": ["Iris: You can get into the sewers from here! Seems pretty suspicious, right?"], "stay": True},
              {"sheet": "b2_hugh.png", "from": [1, 14], "to": "player",
               "lines": ["{rival_name}: {player_name}! Did you find Team Plasma?!",
                         "{rival_name}: ...Not yet? Then the only place I haven't checked is...",
                         "{rival_name}: {player_name}! Help me out!"], "leave": [19, 17]},
              {"as": 0, "lines": ["Iris: Yep! The sewers are a perfect hiding place. Go on, after him!"]}]},
]

CASTELIA = town(
    28, CASTELIA_PEOPLE, CASTELIA_SIGNS,
    {41: ("center", "center"), 44: ("house", "battle_co"), 42: ("house", "passerby")}, rooms={
        "prime_pier": castelia_room(38, {
            0: [_say("Pop Roxie", "Pop Roxie: Ahoy! Back to Virbank City? Step this way!", condition=["not:b2_castelia_arrived"]),
                {"text": "Pop Roxie ", "action": "EVENT", "condition": ["b2_castelia_arrived"], "event": {
                    "lines": ["Pop Roxie: Ahoy! Shall we sail for Virbank City? Please, step this way!"],
                    "travel": "VIRBANK_CITY", "land": ["terminal", 6, 7]}}],
            2: _ball("Poke Ball at the pier's end", "HEART_SCALE", "b2_castelia_heart_scale", name="a Heart Scale"),
            3: _say("Woman by the water", "That's a strange ship out there. A sailing ship, these days?"),
            4: _say("Man by the rail", "When you just can't take it any more, scream at the ocean!")},
            {}, scenes=PRIME_PIER_SCENES, title="Prime Pier"),
        "thumb_pier": castelia_room(40, {
            1: _say("Iris ", "Iris: The sewers are right there! Go on!", condition=["b2_iris_thumb", "not:b2_sewers_done"],
                    _look="sheet:b2_c355.png"),
            0: _say("Sewer worker", "Because of the tide, the Castelia Sewers can't always be entered the same way. It depends on the season."),
            3: _say("Man on the pier", "Thumbs up! Stick out your thumb and curl your fingers. It means OK... or well done!")},
            {}, scenes=THUMB_PIER_SCENES, title="Thumb Pier"),
        "unity_pier": castelia_room(37, {
            1: _say("Ship attendant", "This is the ship for Unity Tower, where Trainers from around the world gather.",
                    "It only sails for Trainers who've traded with someone far away. Not today, sorry!"),
            0: _gift("Girl on the pier", ["We're all tied together by destiny. But we each choose our own red thread.", "That's why I want you to have this!"],
                     "DESTINY_KNOT", "b2_castelia_destiny_knot", ["If a Pokemon holding it falls in love, the other one does too!"])},
            {}, title="Unity Pier"),
        "liberty_pier": castelia_room(36, {
            0: _say("Boy on the pier", "Liberty Garden, huh? Long ago a rich man hid an amazing Pokemon there: Victini!"),
            2: _say("Old man on the pier", "Ho ho! Team Plasma fell apart because they wanted to misuse power like Victini's."),
            1: {"text": "Liberty Garden sailor", "action": "EVENT", "event": {
                "lines": ["Would you like to sail to Liberty Garden? Your timing's perfect. All aboard!"], "travel": "LIBERTY_GARDEN", "land_floor": [0, 7, 12]}}},
            {}, title="Liberty Pier"),
        "cruise_dock": castelia_room(39, {
            0: {"text": "Royal Unova attendant", "action": "EVENT", "event": {"lines": ["..."], "cruise": "board"}}},   # (src/world/royal_unova.py)
            {}, title="Cruise Dock"),
        "plaza": castelia_room(30, {1: _say("Old man by the fountain", "If you want to be strong, battle lots of Trainers, and get to know your Pokemon well!"),
                                    0: _say("Colress", "Colress: I'll be waiting on Route 4. It's just beyond here!",
                                            condition=["b2_colress_plaza", "not:b2_colress_r4"])},
                               {1: ["CENTRAL PLAZA", "Ahead: Route 4"]}, title="Central Plaza", scenes=[
            # (after Burgh's badge: the man in the white coat looks at your team, and names himself; Route 4 next, batch 3b)
            {"trigger": "enter", "condition": ["b2_insect_badge", "not:b2_colress_plaza"], "flag": "b2_colress_plaza",
             "cast": [{"sheet": "b2_c250.png", "from": [15, 4], "to": "player", "stay": True,
                       "lines": ["???: Oh, it's you again! If it's no trouble, may I take a look at your Pokemon?",
                                 "???: ...Oh! How interesting! Your Pokemon shows more confidence than others of its kind.",
                                 "???: And you're a Trainer with only three Badges... Somehow, you bring out your Pokemon's power!",
                                 "Colress: Oh, excuse me! I'm a scientist. My name is Colress.",
                                 "Colress: My research: bringing out the power of Pokemon. Is it the bond with their Trainer? Or some other way?",
                                 "Colress: I'd like to test my theory by battling you. I'll be waiting on Route 4. It's just beyond here!"],
                       "leave": [15, 1]}]}]),
        "gym_street": castelia_room(31, {
            1: _say("Clerk on Gym Street", "Wanting to get stronger as a Trainer is good! Play with your Pokemon, or work with them!"),
            2: _say("Woman with a Palpitoad", "My little Palpitoad is utterly charming! When I come home tired, it cheers me right up."),
            3: _say("Trainer by the Gym", "When it comes to loving my Pokemon, I won't lose to anybody!"),
            4: _say("Girl with Potions", "I've got plenty of Potions! With them, I bet I can beat the Gym Leader!"),
            5: _say("Clerk going home", "If I only had five Badges, I could buy Ultra Balls...")},
            {1: ["CASTELIA CITY POKEMON GYM", "Leader: Burgh", "Premier Insect Artist"]}, scenes=GYM_STREET_SCENES, title="Gym Street",
            extra_people=[(22, 47, _say("Clyde", "Clyde: Burgh isn't here right now, I'm afraid.", condition=["not:b2_sewers_done"],
                                        _look="sheet:b2_c187.png"))]),   # (beside the Gym's door, not in it: the scene below turns you back)
        "route4_street": castelia_room(32, {
            0: _say("Woman by the gate", "Nimbasa City has the Pokemon Musical. It never goes well for me, but I'll keep trying!"),
            1: [_say("Man on the street", "Trainers and Pokemon make an amazing team! They dug out the ruins on Route 4!",
                     condition=["not:unova_version:WHITE_2"]),
                _say("Man on the street ", "Trainers and Pokemon make an amazing team! They built that row of new buildings on Route 4!",
                     condition=["unova_version:WHITE_2"])]},
            {1: ["ROUTE 4 AHEAD"]}, title="Street to Route 4"),
        "mode_street": castelia_room(33, {
            0: {"text": "Casteliacone seller", "action": "EVENT", "condition": ["not:season:WINTER"], "event": {
                "lines": ["Castelia's famous Casteliacone! The perfect souvenir! Just $100."],
                "pay": 100, "gift_item": {"CASTELIACONE": 1}, "daily": True, "flag": "b2_casteliacone",
                "done": ["You bought today's last one! Please come again tomorrow!"]}},
            3: _say("Boy in the line", "Boy oh boy! If the Champion buys them, they've got to be cool!", condition=["not:season:WINTER"]),
            4: _say("Girl in the line", "I can't wait to eat one!", condition=["not:season:WINTER"]),
            5: _say("Hiker in the line", "My daughter asked me to get them for her... but look at this line!", condition=["not:season:WINTER"]),
            6: _say("Clerk in the line", "The line gets really long. But it's worth the wait!", condition=["not:season:WINTER"])},
            {2: ["CASTELIA'S FAMOUS CASTELIACONE"], 1: ["STUDIO CASTELIA"]}, title="Mode Street",
            extra_people=[(13, 36, _say("Woman in the line", "I came all the way from Anville Town on the train just to get one!",
                                        condition=["not:season:WINTER"]))]),
        "castelia_street": castelia_room(34, {}, {1: ["GAME FREAK"]}, title="Castelia Street"),
        "narrow_street": castelia_room(35, {
            0: {"text": "Man by the dumpsters", "action": "EVENT", "event": {
                "lines": ["Where did I put those sunglasses...? Ah, found them!",
                          "And you really ought to have more light to see by. Take this. It'll help in dark places."],
                "gift_item": {"TM291": 1}, "flag": "b2_castelia_tm291",
                "done": ["Flash lowers your opponent's accuracy. Use it twice and they'll hardly ever hit!"]}},
            1: _say("Dancer", "Grin! Ehehehe..."), 2: _say("Dancer ", "Hey, yo! Yeah!")},
            {1: ["CAFE SONATA"]}, title="Narrow Street"),
        "center": castelia_room(41, {
            3: {"text": "Pokémon Center", "action": "HEAL"}, 0: {"text": "Shop", "action": "SHOP"},
            2: _say("Clerk ", "Welcome! Everyday items on this side."), 1: _say("Clerk  ", "Specialty Poke Balls are over here!"),
            7: {"text": "Mr. Medal", "action": "EVENT", "event": {"medal_rally": True}},
            4: _say("Boy with questions", "I want to know everyone's favourite kind of Pokemon!"),
            5: _say("Woman by the door", "Fennel's moved to Castelia City! She's a professor researching Pokemon Trainers."),
            8: _say("Nurse by the PC", "Want to heal your Pokemon? The counter's right there!"),
            9: _say("Audino", "Audino: Au-di-no?"),
            10: _say("Man by the stairs", "Upstairs there's a big globe. People mark where they're from on it."),
            11: _say("Clerk by the window", "Castelia's so busy, I come in here just for the quiet.")},
            {}, title="Pokemon Center"),
        "battle_co": castelia_room(44, {
            0: _say("Receptionist", "People here have Pokemon battles, not arguments! Upstairs, be ready for a challenge."),
            1: _say("Clerk by the lift", "Welcome! For the lift, use the buttons on or beside its door."),
            3: _say("Janitor", "I'm the janitor. I keep everything spick and span!",
                    "Have your Pokemon share Exp. Points? You can switch Exp. Share on in the Options. Handy, isn't it?"),
            2: [_gift("Ace Trainer by the window", ["A Pokedex! Coooool! Your first partner was Snivy? Then this is for you!"], "MIRACLE_SEED", "b2_bc_starter_item",
                      ["Lots of items work when a Pokemon holds them. Keep an eye out!"], condition=["party_has:495"]),
                _gift("Ace Trainer by the window ", ["A Pokedex! Coooool! Your first partner was Tepig? Then this is for you!"], "CHARCOAL", "b2_bc_starter_item",
                      ["Lots of items work when a Pokemon holds them. Keep an eye out!"], condition=["party_has:498", "not:party_has:495"]),
                _gift("Ace Trainer by the window  ", ["A Pokedex! Coooool! Your first partner was Oshawott? Then this is for you!"], "MYSTIC_WATER",
                      "b2_bc_starter_item", ["Lots of items work when a Pokemon holds them. Keep an eye out!"],
                      condition=["party_has:501", "not:party_has:495", "not:party_has:498"]),
                _say("Ace Trainer by the window   ", "Which Pokemon did you start with? Bring it along and show me!",
                     condition=["not:party_has:495", "not:party_has:498", "not:party_has:501"])],
            4: _hunted("Harlequin in the lobby", "Battle Company", "b2_hunt_battleco")},
            {1: ["Burgh's signature is scrawled in the corner of the painting."]}, lift=BATTLE_CO_LIFT, title="Battle Company"),
        "battle_co_47": castelia_room(45, {
            0: _gift("Developer", ["I'm in charge of development! Since you came for a company tour, have this!"], "SCOPE_LENS", "b2_bc_scope_lens",
                     ["A Pokemon holding a Scope Lens lands critical hits more often!"]),
            1: _clerk_battle("Clerk Clemens", "Clerk Clemens", "CLERK", "b2_worker.png", [58], [16], "A company tour? Anyway, let's battle!",
                             "What power! Take this present: Quick Balls work best at the very start of a battle.", "b2_bc_clemens", {"QUICK_BALL": 2}),
            3: _clerk_battle("Clerk Warren", "Clerk Warren", "CLERK", "b2_worker.png", [183], [16], "Here for Pokemon practice? Happy to help!",
                             "With skills like that, you'll get the most out of these Timer Balls!", "b2_bc_warren", {"TIMER_BALL": 5}),
            4: _clerk_battle("Clerk Gilligan", "Clerk Gilligan", "CLERK", "b2_worker.png", [519], [17], "Work hard, battle harder!",
                             "I lost... back to my desk.", "b2_bc_gilligan"),
            5: _clerk_battle("Clerk Britney", "Clerk Britney", "CLERK", "b2_worker.png", [406], [16], "A visitor! Let's see what you've got!",
                             "Wow, you're good!", "b2_bc_britney"),
            2: _ball("Poke Ball by the desks", "GUARD_SPEC", "b2_bc_guard_spec", name="a Guard Spec.")},
            {}, lift=BATTLE_CO_LIFT, title="Battle Company 47F"),
        "battle_co_55": castelia_room(46, {
            0: _ball("Poke Ball in the corner", "ETHER", "b2_bc_ether", name="an Ether"),
            1: _say("Boy by the window", "Think 'when I win it's my Pokemon, when I lose it's me'. That might make you stronger."),
            2: _clerk_battle("President", "Battle Company President", "GENTLEMAN", "gentleman.png", [133, 507], [17, 17],
                             "Oh! You're the Trainer I met at the entrance! I'll show you how much this company has researched Pokemon and Trainers!",
                             "I lost... You were strong. My dream as president? A device that lets people talk to Pokemon!", "b2_bc_president")},
            {}, lift=BATTLE_CO_LIFT, title="Battle Company 55F"),
        "passerby": castelia_room(42, {
            0: _say("Passerby Analytics leader", "Welcome to Passerby Analytics HQ! We survey the people you pass by.",
                    "Our surveys need lots of passers-by from far and wide, so there's no work for you just yet."),
            12: _hunted("Harlequin at the desks", "Passerby Analytics HQ", "b2_hunt_passerby"),
            10: _say("Statistician", "What do people like? What's popular? Surveys tell us!"),
            11: _say("Statistician ", "Hello! A cheerful greeting is important, isn't it?"),
            1: _say("Statistician  ", "Do you know the ranks of statisticians? Finish requests and you move up!"),
            2: _say("Statistician   ", "People pass by as they walk along... and we count them!")},
            {}, title="Passerby Analytics HQ"),
        "studio": castelia_room(43, {
            0: _say("Curator", "We're showing works by up-and-coming young artists!"),
            1: _say("Visitor", "In Castelia City, the Pokemon Gym itself is Burgh's artwork!"),
            2: {"text": "Painter", "action": "EVENT", "event": {
                "lines": ["I'm not the artist Burgh is, but I love painting. Show me a Pokemon to paint today!",
                          "Inspiring! Thank you! Take a Berry as thanks."],
                "gift_cycle": ["CHERI_BERRY", "CHESTO_BERRY", "PECHA_BERRY", "RAWST_BERRY", "ASPEAR_BERRY"], "daily": True, "flag": "b2_studio_berry",
                "done": ["As long as the artist enjoys making it, good or bad doesn't matter. Come back tomorrow!"]}}},
            {1: ["Title: 'White and Black Dragons'"], 2: ["Title: 'Sin and Money Stack Up'"], 3: ["Title: 'Ugly Truth'"],
             4: ["Title: 'Vanished Hero'"], 5: ["Title: 'Eternal Ideals'"], 6: ["Title: 'Two Beings - A Meeting That Must Occur'"],
             10: ["Title: 'The Recipient'"], 11: ["Title: 'The Moving Pokemon'"], 12: ["Title: 'A Gift'"]}, title="Studio Castelia"),
        "gf_lobby": castelia_room(47, {
            0: _say("Medal Rally boy", "You're in the Medal Rally too? Let's see who collects more!"),
            1: _say("Boy with a Roggenrola", "My Roggenrola's Ability is Sturdy! One hit at full HP can't knock it out!"),
            2: _say("Roggenrola", "Roggenrola: Sturrr!"),
            3: _say("Woman in the lobby", "Item maniacs are odd! They'll pay far more than normal for ordinary items!")},
            {}, lift=GF_LIFT, title="Castelia Street building"),
        "game_freak": castelia_room(48, {
            0: _ball("Poke Ball by the server", "REVIVE", "b2_gf_revive", name="a Revive"),
            1: _say("Game Director", "Hello! I'm the Game Director. You're filling your Pokedex! When it's full, come and show me!"),
            9: _say("Programmer", "A game is something you think up, program, and at the end, hope for! Work! Work!"),
            2: _say("Graphic Designer", "To draw something I've never seen, I have to look at lots of things. Lots!"),
            8: {"text": "Morimoto", "action": "EVENT", "event": {
                "lines": ["Morimoto: A tip for getting strong? Lots of battles! Well, let's begin!"], "daily": True, "flag": "b2_gf_morimoto",
                "done": ["Morimoto: You think about battles really carefully. Come back tomorrow!"],
                "battle": {"name": "GAME FREAK Morimoto", "class": "PKMN_TRAINER", "sprite": "gentleman.png", "team": [511, 513, 515],
                           "levels": [14, 14, 14], "rewards": {"balls": 3},
                           "dialogue": {"player_won": ["Morimoto: I lost, but I learned a lot from you. That was fun!"]}}}},
            5: {"text": "Nishino", "action": "EVENT", "event": {
                "lines": ["Nishino: I like to win with my favourite Pokemon!"], "daily": True, "flag": "b2_gf_nishino",
                "done": ["Nishino: Your Pokemon really trust you. Let's battle again tomorrow!"],
                "battle": {"name": "GAME FREAK Nishino", "class": "PKMN_TRAINER", "sprite": "lass.png", "team": [35], "levels": [16],
                           "rewards": {"balls": 3}, "dialogue": {"player_won": ["Nishino: Aww! What great Pokemon!"]}}}},
            7: _say("Planner", "I'm Snorlax. No, no, I'm the Planner! Leftovers are important, aren't they?"),
            4: _say("Sound Designer", "I just woke up. I wonder what kind of music people like."),
            6: _say("Staff", "It's cold in here because the server has to stay cool."),
            3: _say("Staff ", "I'm thinking up, er... a new plan for, er... a game.")},
            {}, lift=GF_LIFT, title="Game Freak 22F"),
        "cs_west": castelia_room(54, {
            1: _say("Laughing man", "My Pokemon and I love to laugh! When one of us starts, we both do! Gwa ha ha!"),
            2: _say("His Pokemon", "Gahoohoo!"), 0: _say("Receptionist ", "What do you like on TV? I like the lady and Watchy Watchog!"),
            3: _say("Boy", "Once my Poke Ball only shook once before it caught the Pokemon!"),
            4: _say("Girl", "That happens sometimes! I call it a critical capture. Catch lots of Pokemon and it happens more!")},
            {}, lift=CSW_LIFT, title="Castelia Street west building"),
        "cs_west_11": castelia_room(55, {
            1: _gift("Guitarist", ["Are you getting enough sleep? You won't feel better without rest! Here, take this!"], "TM085", "b2_castelia_tm085",
                     ["My Pokemon hold Chesto Berries. They rest, feel better, and wake right up!"]),
            0: _say("Curious man", "I'm a 'curiosee'! I'm curious about everything, and check every place I go!"),
            2: _say("Pokemon", "Whooon!")},
            {}, lift=CSW_LIFT, title="Castelia Street west building 11F"),
        "gs_west": castelia_room(56, {
            0: _say("Receptionist  ", "Floor two is the Medal Office. Floor three is Professor Fennel's lab."),
            1: _say("Feeling Reader", "I'm the Feeling Reader. People take Feeling Checks on their C-Gear together. I'll read yours one day!"),
            2: {"text": "Name Rater", "action": "EVENT", "event": {"lines": ["I'm the Name Rater! Shall I look at one of your Pokemon's names?"],
                                                                   "name_rater": True}},
            3: {"text": "Pokemon groomer", "action": "EVENT", "event": {
                "lines": ["Hello! If you'd like, I'll give your Pokemon a massage."],
                "salon": {"key": "b2_castelia_massage", "gain": 10, "said": "There, all done! The massage has made {mon} friendlier with you!",
                          "again": ["Sorry! I'm worn out from the last massage. Please come back tomorrow!"]}}},
            4: _say("Pokemon ", "Faafoon!"),
            5: _say("Woman by the desk", "You can't rename a Pokemon you got from someone else. Its name holds their wishes!")},
            {}, lift=GSW_LIFT, title="Gym Street west building"),
        "medal_office": castelia_room(57, {
            3: _hunted("Harlequin in the Medal Office", "Medal Office", "b2_hunt_medal"),
            1: _say("Medal fan", "Medals for everything you do! I want them all!"),
            0: _say("Medal fan ", "Mr. Medal remembers every Medal you've earned."),
            2: _say("Medal fan  ", "Collect lots of Medals and something good happens. I heard!")},
            {}, lift=GSW_LIFT, title="Medal Office",
            extra_people=[(9, 3, {"text": "Mr. Medal ", "action": "EVENT", "_look": "sheet:b2_c360.png", "event": {"medal_rally": True}})]),
        "fennel": castelia_room(494, {
            0: _say("Fennel", "Hi there, Trainer! I'm Fennel. I'm researching Pokemon Trainers, and the dreams of sleeping Pokemon!",
                    "My Game Sync research needs Trainers from all over the world, so it'll have to wait for now."),
            1: [{"text": "Amanita", "action": "EVENT", "event": {
                    "lines": ["I'm Amanita. I look after the PC Boxes! How are they working for you?",
                              "Oh! I have a bunch of Eevee. Would you take one for me? It came from a friend in Kanto!"],
                    "gift_pokemon": 133, "gift_level": 10, "flag": "b2_castelia_eevee",
                    "done": ["Eevee can evolve in so many ways! Catch lots of Pokemon and use the Boxes!"]}}],
            2: _say("Fennel's assistant", "I'm Fennel's assistant. Pokemon dreams... someday we'll be able to visit them!")},
            {}, lift=GSW_LIFT, title="Fennel's Lab"),
        "cafe": castelia_room(53, {
            1: _gift("Cafe manager", ["Your first visit to our cafe, isn't it? Please... give this to your dear Pokemon."], "MOOMOO_MILK",
                     "b2_cafe_moomoo", ["You came all this way. Enjoy..."]),
            0: _say("Guitarist in the cafe", "A beautiful melody makes people happy. A sad one makes them sorrowful. That's the power of melodies..."),
            2: _say("Regular", "I've been letting my tired mind relax in this cafe all day..."),
            3: _say("Clerk in the cafe", "Listen to him play... It reminds me of home."),
            4: _say("Woman in the cafe", "You can't change your family, but you can change how you get along.")},
            {}, title="Cafe Sonata"),
        "r4_west": castelia_room(49, {
            3: _gift("Old man", ["Travelling Trainer! Here's an amulet to keep you smiling!"], "AMULET_COIN", "b2_castelia_amulet",
                     ["A Pokemon holding it in battle earns you more prize money!"]),
            0: _say("Hiker by the window", "My friend worries about everyone's health on journeys, so he nicknames every Pokemon he trades 'Gesundheit'!"),
            2: _say("Gesundheit", "Gesundheit: ...Pan?"),
            1: _say("Receptionist   ", "Mr. Lock... He was a mysterious man...")},
            {}, lift=R4W_LIFT, title="Street to Route 4 west building"),
        "r4_west_47": castelia_room(50, {
            0: _say("Clerk 47F", "I want Pokemon in the new office... but I can't say so in front of my girlfriend."),
            1: _say("Woman by the window ", "My Pokemon... where did it go...?"),
            2: _say("Guard", "Even before Poke Balls, people and Pokemon were good friends. I hope that lasts."),
            3: _say("Clerk 47F ", "Missing Pokemon... even if it's Team Plasma, we don't know where they are.")},
            {}, lift=R4W_LIFT, title="Street to Route 4 west building 47F"),
        "r4_north": castelia_room(58, {
            0: {"text": "Pokemon fanatic", "action": "EVENT", "condition": ["seen_at_least:40"], "event": {
                "lines": ["I'm a Pokemon fanatic. Famous in Castelia, too! Oh, a Pokedex! You've seen 40 kinds or more? Wonderful! Take this!"],
                "gift_item": {"EVIOLITE": 1}, "flag": "b2_castelia_eviolite",
                "done": ["Eviolite raises Defense and Sp. Def, but only for a Pokemon that can still evolve!"]}},
            1: _say("Man by the door", "I've been thinking about starting a new business... but it's such a chore."),
            2: _say("Patrat", "Squeak!"), 3: _say("Girl by the Patrat", "My Patrat's Ability is Run Away! It can always escape wild Pokemon!"),
            4: _say("Clerk by the desk", "What kinds of Abilities do your Pokemon have?"),
            5: _say("Clerk by the desk ", "A service that teaches Pokemon moves? There are people who already do that?"),
            6: _say("Art lover", "Magnificent! Burgh's paintings are magnificent!")},
            {}, lift=R4N_LIFT, title="Street to Route 4 north building"),
        "r4_north_47": castelia_room(59, {
            0: _ball("Poke Ball by the window", "CHARCOAL", "b2_castelia_charcoal", name="a Charcoal"),
            1: _say("Man scared of heights", "When I look down on the city from up here, I tremble. I-I'm scared of heights..."),
            2: _say("Badge expert", "Without a Badge, Pokemon up to Lv. 20 obey you. Each Badge raises it by ten!"),
            3: _say("Pokemon  ", "Hwoof hwoof!")},
            {}, lift=R4N_LIFT, title="Street to Route 4 north building 47F"),
        "r4_south": castelia_room(60, {
            0: _say("Lift guard", "Going up? I need to check you first. Frisk, frisk... Nothing suspicious. OK, you can go!"),
            2: _say("Man by the lift", "I'm invited to a party, but the guard by the lift wants to pat me down. Or is that my imagination?"),
            3: _say("Clerk by the lift", "Where are you from? Aspertia City? It's lovely! That Outlook is fantastic!"),
            1: _say("Girl by the lift", "I talked with lots of people upstairs. It was fun!")},
            {}, lift=R4S_LIFT, title="Street to Route 4 south building"),
        "r4_south_47": castelia_room(61, {
            4: _gift("Girl at the party", ["Ohh, your Pokemon are so charming! I want cute ones too... Here, use this!"], "TM240", "b2_castelia_tm240",
                     ["Attract makes Pokemon of the opposite gender fall in love!"]),
            0: _say("Party host", "Welcome! Welcome to my party! Enjoy talking with everyone!"),
            1: _say("Guest", "Ich habe mir ein Auto gekauft! I bought a car! Now the next town is close, even without Badges!"),
            2: _say("Guest ", "Hello. Have you tried a Casteliacone yet?"),
            3: _say("Dancer at the party", "Check out my moves! I learned these at the Musical Theater in the next city!"),
            5: _say("Woman at the party", "Did you see what Elesa, the supermodel, was wearing?"),
            6: _say("Woman at the party ", "Whatever Elesa wears is stunning!"),
            7: _say("Guest  ", "My boyfriend's so slow getting up, I asked his Pokemon to wake him!"),
            8: _say("Guest   ", "Ciao! Having a good time? Don't be shy. Talk to anyone!"),
            9: _say("Guest    ", "It's hard to get up the morning after a fun day like this."),
            10: _say("Guest     ", "My Pokemon sings instead of an alarm clock... and I never wake up!"),
            11: _say("Guest      ", "First time here! But this view makes me feel right at home!")},
            {}, lift=R4S_LIFT, title="Street to Route 4 south building 47F"),
        "gate_route4": castelia_room(51, {
            0: _say("Gate guard", "Nimbasa City is at the end of Route 4."),
            1: _say("Woman in the gate", "The Pokemon Breeder on Route 4 challenges every Trainer she sees. That's Route 4 for you!"),
            3: _say("Harlequin in the gate", "It's the Castelia Harlequin Hunt! Have you found them all?", _look="sheet:b2_c54.png")},
            {}, title="Castelia Gate",
            scenes=[{"trigger": "enter", "condition": ["b2_colress_plaza", "not:b2_got_dowsing"], "flag": "b2_bianca_gate",   # (3b: Bianca catches up)
                     "cast": [{"sheet": "b2_bianca.png", "from": [5, 14], "to": "player", "gone": True, "leave_path": [[5, 14]],
                               "lines": ["Bianca: Heeey! I saw you in the city and just had to catch up!",
                                         "Bianca: Here, take this! It's a Dowsing MCHN!",
                                         "Bianca: It finds places where items are hidden. Finding an item while you're looking for Pokemon is so exciting!",
                                         "Bianca: Ooh, good luck!"],
                               "then": "event:b2_dowsing"}]}]),
        "bridge_gate": castelia_room(252, {   # (Skyarrow Bridge, south: still being inspected; its batch opens it)
            0: _say("Gate receptionist", "Hello! Cross the Skyarrow Bridge from this side and you'll reach Pinwheel Forest and Nacrene City.",
                    "The Skyarrow Bridge has been here a very long time."),
            2: _say("Tired traveller", "I walked so far! My legs are sore! ...Um, you don't have to look."),
            1: _say("Worker by the bridge", "Please wait to cross. We're inspecting the Skyarrow Bridge to make sure it's strong enough.",
                    "It's the first inspection in a few years, so it may take a while. Thanks for your patience!",
                    condition=["not:beat_unova_champion"]),
            3: _gift("Woman in the gate", ["Quick! Take this!"], "QUICK_CLAW", "b2_bridge_quick_claw",
                     ["Let a Pokemon hold that Quick Claw, and sometimes it gets to move first in battle!"]),
            4: _say("Harlequin in the gate ", "Free-for-all! It's the Castelia Harlequin Hunt! Explore the city and find us all!",
                    _look="sheet:b2_c54.png")},
            {}, title="Bridge Gate"),
    },
    edges=_ave_edges,
    scenes=CASTELIA_SCENES,
    split=True,   # (the rails' grid leaves pockets by the mouths: each way out checked from itself)
)
_art = [list(r) for r in CASTELIA["art"]]
_thin(_art, set(_ave_to.values()))
for _y, _r in enumerate(_art):   # (a building's door the rails stop short of: the tile in front of it opened onto the road)
    for _x, _c in enumerate(_r):
        if _c == "D" and not any(_art[_y + dy][_x + dx] in ".N" for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0))
                                 if 0 <= _y + dy < len(_art) and 0 <= _x + dx < len(_r)):
            if _y + 1 < len(_art) and _art[_y + 1][_x] == "c":
                _art[_y + 1][_x] = "."
CASTELIA["art"] = ["".join(r) for r in _art]


# ------------------------------------------------------------------------------------------------- Burgh's Gym (29, 488)
# Black 2's own gimmick (kanto_handoff/unova_map_tools/castelia_gym.py -> castelia_gym.json: overlay 91 "gym_insect.c"):
# three floors over one footprint (ground, silk at 10, silk at 20 tiles up: the room's own floor model), cocoons joined by
# threads: walk into a cocoon facing the thread's way and it carries you to the other end (walk_town "cocoons"). Burgh's
# room (488) is reached by the lower-left top cocoon entered from its left; its two holes drop you back (left: the ground
# by the north-west pillar; bottom: the cocoon you came by). The ground's north-west pillar (8, 4) also goes up to Burgh:
# the game checks a flag first; here, once you hold the Insect Badge (our reading of it). Route (B2W2's walkthrough):
# centre cocoon -> the web -> right tower -> the top right -> lower-right cocoon (Jack pops out) -> down by the east pillar
# (Gary) -> the east pillar from its right -> the top middle -> left -> the lower left (Anders) -> from its left: Burgh.
GYM_DATA = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "castelia_gym.json"), encoding="utf-8"))
GYM_ROOM = {0: "gym", 10: "gym_10", 20: "gym_20"}
_D = {"u": (0, -1), "d": (0, 1), "l": (-1, 0), "r": (1, 0)}
_GYM_BOX = {(11, 3): (10, 1, 3, 4), (20, 5): (19, 3, 3, 4), (4, 14): (3, 13, 3, 3), (25, 15): (24, 13, 3, 4),   # (the game's boxes)
            (3, 3): (2, 2, 3, 3), (28, 3): (27, 2, 3, 3), (16, 11): (15, 10, 3, 2)}   # (the rings on the towers, and the web's)


def _gym_blocked(level):
    """The cocoon tiles on a floor (walked into, not onto)."""
    out = set()
    for t in GYM_DATA["threads"]:
        x, lv, z = t["from"]
        if t["zone"] == 29 and lv == level and (x, z) in _GYM_BOX and level:
            bx, by, bw, bh = _GYM_BOX[(x, z)]
            out |= {(bx + i, by + j) for i in range(bw) for j in range(bh)}
    return out


def _gym_stand(t):
    """Where you stand to walk into a thread's start: back from it along the way in, off the cocoon."""
    x, lv, z = t["from"]
    dx, dy = _D[t["face"]]
    rows, blocked = GYM_DATA["floors"][str(lv)], _gym_blocked(lv)
    for k in (1, 2, 3, 4):
        s = (x - dx * k, z - dy * k)
        if rows[s[1]][s[0]] == "." and s not in blocked:
            return s
    return None


def _gym_landing(q):
    """Where a thread sets you down at q = (x, level, z): where you'd stand to ride it back, else the nearest open tile."""
    for t in GYM_DATA["threads"]:
        if t["zone"] == 29 and t["from"] == list(q) and t["face"] in _D:
            s = _gym_stand(t)
            if s:
                return s, t["face"]
    rows, blocked = GYM_DATA["floors"][str(q[1])], _gym_blocked(q[1])
    best = min(((x, y) for y in range(len(rows)) for x in range(len(rows[0])) if rows[y][x] == "." and (x, y) not in blocked),
               key=lambda p: abs(p[0] - q[0]) + abs(p[1] - q[2]))
    return best, "d"


def _gym_cocoons(level):
    """{"x,y,face": [room, x, y, face, condition]} for one floor: the tiles you walk into (the cocoon's and the one before it)."""
    out = {}
    for t in GYM_DATA["threads"]:
        x, lv, z = t["from"]
        if t["zone"] != 29 or lv != level or t["face"] not in _D:
            continue
        dx, dy = _D[t["face"]]
        if t["leaves"]:   # (into Burgh's room: the lower-left top cocoon from its left, the ground's north-west pillar)
            land, face, cond = ((15, 19), "u", None) if (x, z) == (4, 14) else ((9, 14), "d", ["b2_insect_badge"])
            ride = ["gym_burgh", land[0], land[1], face] + ([cond] if cond else [])
        else:
            (lx, ly), face = _gym_landing(tuple(t["to"]))
            ride = [GYM_ROOM[t["to"][1]], lx, ly, face]
        stand = _gym_stand(t)
        for k in range(1, 4):
            tile = (stand[0] + dx * k, stand[1] + dy * k)
            out["%d,%d,%s" % (tile[0], tile[1], t["face"])] = ride
            if tile == (x, z):
                break
    return out


def _gym_floor(level, people, signs=None, scenes=None, extra_people=(), title=None):
    m = castelia_room(29, people, signs or {}, extra_people=extra_people, scenes=scenes, title=title or "Castelia Gym")
    rows, blocked = GYM_DATA["floors"][str(level)], _gym_blocked(level)
    art = [list(r) for r in m["art"]]
    for y, r in enumerate(art):
        for x, c in enumerate(r):
            if c in "N!X" or c in m["exits"]:
                continue
            art[y][x] = "." if rows[y][x] == "." and (x, y) not in blocked else "c"
    m["art"] = ["".join(r) for r in art]
    if level:   # (no door up here: you arrive by the threads)
        m["art"] = ["".join("c" if c in m["exits"] else c for c in r) for r in m["art"]]
        m["exits"] = {}
    m["cocoons"] = _gym_cocoons(level)
    cam = m["roofs"].get("_cam")
    if cam:   # (you're drawn standing on this floor's silk)
        k = float(GYM_GEO_K) * level
        m["roofs"]["_cam"] = dict(cam, lift=[[k] * len(r) for r in cam["lift"]])
    return m


GYM_GEO_K = GEO["29"]["cam"]["lift_k"]


def _harlequin(label, name, team, levels, hi, won, n, **kw):
    out = {"text": label, "action": "EVENT", "event": {
        "lines": [name + ": " + hi], "flag": "gym_trainer_CASTELIA_CITY_%d" % n, "done": [name + ": " + won],
        "battle": {"name": name, "class": "HARLEQUIN", "sprite": "b2_harlequin.png", "team": team, "levels": levels,
                   "rewards": {"balls": 2}, "dialogue": {"player_won": [name + ": " + won]}}}}
    out.update(kw)
    return out


GYM_CASTELIA = _gym_floor(0, {
    4: {"text": "Clyde", "action": "EVENT", "event": {
        "lines": ["Clyde: Hello! You must be tired, wandering Castelia's crowded streets after Team Plasma and the Gym Leader.",
                  "Clyde: So here, take this!"],
        "gift_item": {"FRESH_WATER": 1}, "flag": "b2_clyde_castelia",
        "done": ["Clyde: This Gym's theme is cocoons! Go inside one and ride its thread up.",
                 "Clyde: The threads all lead to Burgh... eventually!"]}},
    1: _harlequin("Harlequin Gary", "Harlequin Gary", [540, 415, 557], [19, 19, 19],
                  "Which side did you come in by? The cocoons care, you know!", "Ooh, you found the right thread!", 3)},
    {(14, 17): ["CASTELIA POKEMON GYM", "Leader: Burgh"], (18, 17): ["CASTELIA POKEMON GYM", "Leader: Burgh"]})
GYM_CASTELIA_10 = _gym_floor(10, {
    2: _harlequin("Harlequin Clarence", "Harlequin Clarence", [540, 540], [20, 20],
                  "Welcome to the cocoons! Hope you don't get tangled up!", "All wrapped up... in defeat!", 1)})
GYM_CASTELIA_20 = _gym_floor(20, {
    3: _harlequin("Harlequin Anders", "Harlequin Anders", [557, 541], [20, 20],
                  "Hiding makes your battle instincts dull, you know!", "Hiding makes battle instincts dull... I'll remember that.", 4)},
    scenes=[   # (Jack hides in the lower-right cocoon and pops out as you come by: the game's trigger 24, 17)
        {"trigger": {"zone": [23, 17, 26, 17]}, "condition": ["not:gym_trainer_CASTELIA_CITY_2"], "flag": "gym_jack_popped",
         "cast": [{"sheet": "b2_c54.png", "from": [25, 16], "to": "player", "stay": True,
                   "lines": ["Harlequin Jack: When the cocoon breaks open, the one that pops out is... me!",
                             "Harlequin Jack: And on that note, battle me!"],
                   "event": {"flag": "gym_trainer_CASTELIA_CITY_2", "battle": {
                       "name": "Harlequin Jack", "class": "HARLEQUIN", "sprite": "b2_harlequin.png", "team": [415, 541], "levels": [20, 20],
                       "rewards": {"balls": 2}, "dialogue": {"player_won": ["Harlequin Jack: Back into my cocoon I go..."]}}}}]}])
GYM_BURGH = castelia_room(488, {
    0: [{"text": "Gym", "action": "GYM", "_look": "sheet:b2_c225.png", "condition": ["not:b2_insect_badge"]},
        _say("Burgh", "Burgh: How many discoveries have you made since you set out?",
             "Burgh: I fell for Bug Pokemon as a kid. I drew them, battled with them... and I still find new things.",
             "Burgh: A world shared with Pokemon is a world swarming with mysteries.", condition=["b2_insect_badge"])]},
    {}, title="Burgh's Studio")
GYM_BURGH["cocoons"] = {"%d,%d,%s" % (x, y, f): ride for (x, y), ride in (((9, 13), ["gym", 8, 6, "d"]), ((15, 20), ["gym_20", 4, 16, "d"]))
                        for f in "udlr"}   # (its holes: any way in, you drop)
GYM_BURGH["scenes"] = [{"trigger": "enter", "condition": ["not:b2_burgh_hello"], "flag": "b2_burgh_hello",
                        "cast": [{"person": "Gym", "face": "d",
                                  "lines": ["Burgh: Good work back there in the sewers! My Bug Pokemon are scurrying with excitement.",
                                            "Burgh: Dwebble's round little eyes are cute! And my ace, Leavanny, sews leaf clothes for other Pokemon.",
                                            "Burgh: Well now... let's get right to it!"]}]}]

_lands = {}   # (where the threads set you down: each floor's landings, for the reach check)
for _r in (GYM_CASTELIA, GYM_CASTELIA_10, GYM_CASTELIA_20, GYM_BURGH):
    for _ride in _r["cocoons"].values():
        _lands.setdefault(_ride[0], set()).add((_ride[1], _ride[2]))
for _name, _r in (("gym", GYM_CASTELIA), ("gym_10", GYM_CASTELIA_10), ("gym_20", GYM_CASTELIA_20), ("gym_burgh", GYM_BURGH)):
    _r["landings"] = [list(t) for t in sorted(_lands.get(_name, ()))]
CASTELIA["rooms"].update({"gym": GYM_CASTELIA, "gym_10": GYM_CASTELIA_10, "gym_20": GYM_CASTELIA_20, "gym_burgh": GYM_BURGH})


# ------------------------------------------------------------------------------------------------- the Castelia Sewers
# 495, in from Thumb Pier's door (89, 20). Black 2's story: Hugh waits inside and walks with you (walk_partners "hugh":
# wild Pokemon two at a time, beside you; he heals your team after every battle); up the north stairs two Plasma Grunts:
# you and Hugh against them; Burgh turns up, Hugh gives you HM04 Strength and goes; Colress watches from the tunnel; Burgh
# heads back to his Gym (b2_sewers_done: Clyde lets you in). The water: high in spring and summer, low in autumn and winter
# (the game swaps the zone's whole map: camview.SEASONAL 495; rmxp_import builds both). Side rooms: two empty manhole
# rooms (496, 497), the medicine scientists (498, 499: a gift a day), Back Street (501: the boss trio); the Empty Lot (500)
# is an area of its own (its grass). The tunnel north (51, 0) is the Relic Passage: a later batch.
# Story flags: b2_thumb_scene -> walk_hugh (he joins) -> b2_sewer_plasma_battled -> b2_sewers_done.
OUTSIDE.update({496: 495, 497: 495, 498: 495, 499: 495, 501: 495})
SEWER_TRAINERS = {13: ("Janitor Felix", 3), 18: ("Janitor Brady", 3), 14: ("Worker Zack", 3), 16: ("Worker Scott", 3),
                  12: ("Doctor Heath", 3), 17: ("Scientist Clarke", 3), 15: ("Scientist Caroline", 3)}
SEWER_PEOPLE = {
    0: {"text": "{rival_name}", "action": "EVENT", "condition": ["b2_thumb_scene", "not:b2_sewer_plasma_battled"],
        "event": {"walk_partner": "hugh"}},
    1: _say("Plasma Grunt", "Team Plasma: What do you want?", condition=["not:b2_sewers_done"]),
    2: _say("Plasma Grunt ", "Team Plasma: Get lost, kid!", condition=["not:b2_sewers_done"]),
    21: [_say("Worker by the channel", "Waitasecond! I dropped something down here! Just wait till I find it!",
              condition=["not:b2_sewers_done"]),
         _say("Worker by the channel ", "Phew... I finally made it back here.",
              "Going further in? There's nothing back there but Trainers.", condition=["b2_sewers_done"])],
    22: _say("Man in the tunnel", "The sewers carry Castelia's rain out to sea. When the water's high, it fills the channels."),
    3: _ball("Poke Ball by the Doctor", "LEFTOVERS", "b2_sewer_leftovers", name="the Leftovers"),
    4: _ball("Poke Ball by the Grunts", "TWISTED_SPOON", "b2_sewer_twisted_spoon", name="a TwistedSpoon"),
    5: _ball("Poke Ball in the west channel", "RARE_BONE", "b2_sewer_rare_bone", name="a Rare Bone"),
    6: _ball("Poke Ball in the south", "X_SP_ATK", "b2_sewer_x_special", name="an X Sp. Atk"),
    7: _ball("Poke Ball on the island", "X_SP_DEF", "b2_sewer_x_sp_def", name="an X Sp. Def"),
    8: _ball("Poke Ball by the south-west stairs", "PEARL", "b2_sewer_pearl", name="a Pearl"),
    9: _ball("Poke Ball by the north stairs", "HEART_SCALE", "b2_sewer_heart_scale", name="a Heart Scale"),
    10: _ball("Poke Ball in the far south", "BLACK_SLUDGE", "b2_sewer_black_sludge", name="Black Sludge"),
    11: _ball("Poke Ball past the Scientist", "TM276", "b2_sewer_tm276", name="TM276 Torment"),
}
SEWER_SCENES = [
    # Hugh's waiting just inside (the game's trigger: 83, 20-21): he walks with you from here
    {"who": "{rival_name}", "trigger": {"zone": [82, 19, 84, 21]}, "condition": ["b2_thumb_scene", "not:walk_hugh_met"],
     "flag": "b2_sewer_hugh_met", "approach": True,
     "lines": ["{rival_name}: So this is the sewer... It's not as stinky as I expected.",
               "{rival_name}: Still... Pokemon live everywhere, don't they?"], "then": "talk"},
    # the north walkway: two Plasma Grunts (the game's trigger: 49-52, 9)
    {"trigger": {"zone": [49, 8, 52, 10]}, "condition": ["walk_hugh", "not:b2_sewer_plasma_battled"], "flag": "b2_sewer_plasma_met",
     "cast": [{"person": "Plasma Grunt", "face": "d", "lines": ["{player_name}: Hey!", "Team Plasma: What do you want?"], "stay": True},
              {"person": "Plasma Grunt ", "face": "d",
               "lines": ["{rival_name}: Team Plasma! You villains!",
                         "Team Plasma: Villains? Don't get in the way of our plan to liberate Pokemon!",
                         "{rival_name}: Liberate? You're just thieves! And you use stolen Pokemon like tools!",
                         "Team Plasma: Shaddap! Hand over your Pokemon!",
                         "{rival_name}: Let's do this, {player_name}!"],
               "then": "event:b2_sewer_plasma", "stay": True}]},
    # after the battle: the Grunts run; Burgh; Hugh's thanks (Strength) and he's off; Colress; Burgh heads home
    {"trigger": {"zone": [44, 2, 56, 12]}, "condition": ["b2_sewer_plasma_battled", "not:b2_sewers_done"], "flag": "b2_sewers_done",
     "cast": [{"person": "Plasma Grunt", "face": "d", "lines": ["Team Plasma: They're really tough! Whatever. We've got the Pokemon we need!",
                                                                 "Team Plasma: Now, we flee!"], "leave_path": [[50, 3], [51, 1]], "gone": True},
              {"person": "Plasma Grunt ", "leave_path": [[52, 3], [51, 1]], "gone": True},
              {"sheet": "b2_hugh.png", "from": [52, 11], "to": "player", "stay": True,
               "lines": ["{rival_name}: Tch! They run off like Patrat!", "{rival_name}: Let's go further in! There might be more of them!"]},
              {"sheet": "b2_c225.png", "from": [41, 7], "to": "player", "stay": True,
               "lines": ["???: I don't think that's necessary, you two."]},
              {"as": 2, "lines": ["{rival_name}: Could you be... Gym Leader Burgh?"]},
              {"as": 3, "lines": ["Burgh: Yessir! The very same. And I've looked: nobody suspicious back there!",
                                  "Burgh: I'm worried about Team Plasma too. But shall we get out of here? This sewer's bugging me."]},
              {"as": 2, "lines": ["{rival_name}: Huh... Didn't you and the other Gym Leaders fight Team Plasma two years ago?",
                                  "{rival_name}: {player_name}, thanks for your help. Here, use this!"],
               "event": {"gift_item": {"HM_STRENGTH": 1}, "flag": "b2_got_strength", "lines": ["{player_name} received HM04 Strength!"]}},
              {"as": 2, "lines": ["{rival_name}: I'll find the rest of those Plasma punks. I'll never forgive Pokemon thieves!"],
               "leave": [88, 20]},
              {"as": 3, "lines": ["Burgh: He's gone..."]},
              {"sheet": "b2_c250.png", "from": [51, 1], "to": "player", "stay": True,
               "lines": ["???: You there! That was an excellent demonstration of battling.",
                         "???: The way you drew out your Pokemon's power against Team Plasma... Astounding. Interesting, too. I see..."],
               "leave": [51, 1]},
              {"as": 3, "lines": ["Burgh: Who... was that?",
                                  "Burgh: Well, no matter. You can stay and train down here. Or come challenge me, the Gym Leader!",
                                  "Burgh: Be seeing you!"], "leave": [41, 7]}]},
]


def _lab(label, items, key, hi):
    """The sewer scientists' medicine (B2W2): one a day, the day's experiment deciding which."""
    return {"text": label, "action": "EVENT", "event": {"lines": list(hi), "daily_gift": {
        "key": key, "items": items, "wait": ["I run my experiments every day. Come back tomorrow and see how it went!"]}}}


SEWERS = route(
    495, SEWER_PEOPLE, {},
    exits={">": ("CASTELIA_CITY", [(89, 20), (89, 21)]), "<": ("CASTELIA_EMPTY_LOT", [(45, 19), (45, 20)]),
           "^": ("RELIC_PASSAGE", [(51, 0)])},
    trainers=SEWER_TRAINERS, scenes=SEWER_SCENES,
    hidden={"1,48": "ULTRA_BALL", "28,73": "POISON_GEM", "50,44": "NUGGET", "52,69": "MAX_REPEL", "19,84": "HP_UP"},
    rooms={
        "manhole_w": room(496, {}, {}, (11, 31)),
        "manhole_e": room(497, {}, {}, (49, 31)),
        "lab_m": room(498, {0: _lab("Scientist", ["ANTIDOTE", "ANTIDOTE", "ANTIDOTE", "FULL_HEAL", "FULL_HEAL", "FULL_RESTORE"],
                                    "b2_sewer_lab_m", ["I'm making medicine from the toxins down here in the sewers.",
                                                       "Here's what today's experiment made. Take it!"])}, {}, (18, 18)),
        "lab_f": room(499, {0: _lab("Scientist ", ["POTION", "POTION", "POTION", "SUPER_POTION", "SUPER_POTION", "REVIVE"],
                                    "b2_sewer_lab_f", ["Lots of toxins build up in the sewers. I think I can make medicine from them!",
                                                       "Here's what today's experiment made. You can have it!"])}, {}, (30, 31)),
        "back_street": room(501, {
            0: _ball("Poke Ball by the trucks", "BLACK_GLASSES", "b2_back_street_glasses", name="BlackGlasses"),
            1: _ball("Poke Ball by the gate", "REPEL", "b2_back_street_repel", name="a Repel"),
            4: _clerk_battle("Roughneck Ricky", "Roughneck Ricky", "ROUGHNECK", "b2_roughneck.png", [559], [32],
                             "Hey! This is our secret spot! You can't come waltzing in like you own the place!",
                             "You aren't one of us... But I don't mind tough Trainers. Beat all three of us, and maybe you're in.",
                             "b2_back_ricky"),
            3: _clerk_battle("Dancer Jean-Paul", "Dancer Jean-Paul", "DANCER", "b2_dancer.png", [554], [32],
                             "This worn-out lot is our paradise! No stranger's trashing it!",
                             "Your battling's got a tight rhythm... I was grooving along before I knew it!", "b2_back_jean_paul"),
            2: [_say("Guitarist Tina", "Tina: If you want to battle me, you'll have to beat Jean-Paul first!", condition=["not:b2_back_jean_paul"]),
                dict(_clerk_battle("Guitarist Tina ", "Guitarist Tina", "GUITARIST", "b2_guitarist.png", [552, 510], [33, 33],
                                   "You made my crew cry! I'm paying you back in spades!",
                                   "People like you deserve a Medal... OK. You're the new boss of this lot!", "b2_back_tina"),
                     condition=["b2_back_jean_paul"])]},
            {}, (25, 1)),
    },
    inside={"11,31": "manhole_w", "49,31": "manhole_e", "18,18": "lab_m", "30,31": "lab_f", "25,1": "back_street", "26,1": "back_street"},
)


def _doors(m, inside):
    for _xy in inside:
        _x, _y = (int(v) for v in _xy.split(","))
        m["art"][_y] = m["art"][_y][:_x] + "D" + m["art"][_y][_x + 1:]


_doors(SEWERS, SEWERS["inside"])
# the east manhole (49, 31) and Scientist Caroline's pocket: walled off by the high water in spring and summer
SEWERS["art"][31] = SEWERS["art"][31][:49] + "c" + SEWERS["art"][31][50:]
SEWERS["inside"] = {k: v for k, v in SEWERS["inside"].items() if k != "49,31"}
# Janitor Brady (38, 20) is there in autumn and winter only (B2W2): off the spring-and-summer map
_bx, _by = 38, 20
SEWERS["art"][_by] = SEWERS["art"][_by][:_bx] + "." + SEWERS["art"][_by][_bx + 1:]
SEWERS["trainer_spots"] = [t for t in SEWERS["trainer_spots"] if t != "Janitor Brady"]
SEWERS["moves"].pop("38,20", None)
# (autumn and winter, the low-water map: you walk the channel floors; the west walkways stay up out of reach (B2W2: Back
# Street and that side are spring-and-summer places), so their doors are left off; the east manhole opens instead)
_LOW_OFF = ("25,1", "26,1", "18,18", "11,31")
for _sm in SEWERS.get("story_maps") or []:
    _sm["map"]["inside"] = {k: v for k, v in dict(SEWERS["inside"], **{"49,31": "manhole_e"}).items() if k not in _LOW_OFF}
    _doors(_sm["map"], _sm["map"]["inside"])

# ------------------------------------------------------------------------------------------------- the Empty Lot
# 500: up the stairs from the Sewers (its door 10, 14-16): a little park, tall and dark grass, a Miracle Seed.
EMPTY_LOT = route(
    500, {0: _ball("Poke Ball in the park", "MIRACLE_SEED", "b2_empty_lot_seed", name="a Miracle Seed"),
          1: _say("Man in the lot", "Apparently, this is where it all began for Castelia City.")},
    {}, exits={">": ("CASTELIA_SEWERS", [(10, 14), (10, 15), (10, 16)])},
)


# ------------------------------------------------------------------------------------------------- Liberty Garden
# 235 the island (the boat from Liberty Pier ties up at Dock 1, west), 236 the lighthouse, 237 up its stairs the room
# where the rich man kept Victini. B2W2 has no Team Plasma here: the islanders remember. Professor Juniper comes over if
# you bring Victini, and Victini dances in its old room (zone 237's trigger, script 4). Jordan 11-21: Victini itself
# waits in that room after the Champion (Black and White's spot, Lv 15).
OUTSIDE.update({236: 235, 237: -1})
VICTINI = {"text": "Victini", "action": "BOSS", "color": "RED", "_look": "sheet:b2_victini.png",
           "boss": {"id": 494, "name": "Victini", "level": 15, "victory_flag": "LIBERTY_GARDEN_boss_defeated"},
           "condition": ["beat_unova_champion", "not:LIBERTY_GARDEN_boss_defeated"]}
LIBERTY_SCENES = [
    # Juniper, out to see the island, spots Victini with you (text 300, 14-18)
    {"trigger": "enter", "condition": ["party_has:494", "not:b2_liberty_juniper"], "flag": "b2_liberty_juniper",
     "cast": [{"sheet": "b2_juniper.png", "from": [11, 11], "to": "player", "gone": True, "leave_path": [[11, 11], [11, 7]],
               "lines": ["Professor Juniper: Oh? Is that... Victini?!",
                         "Professor Juniper: In the Unova Pokedex, Victini was given a special number: zero.",
                         "Professor Juniper: They say that number was chosen in the hope that Victini's knack for victory "
                         "would be shared with whoever carries the Pokedex.",
                         "Professor Juniper: How do you get along with your Pokemon? As your Pokedex fills, you'll find "
                         "your own answer. That's what I'm hoping for. See you!"]}]},
]
VICTINI_ROOM_SCENES = [
    # Victini, home again, wants out of its ball for a moment (text 302)
    {"trigger": {"zone": [2, 8, 7, 9]}, "condition": ["party_has:494", "not:b2_liberty_dance"], "flag": "b2_liberty_dance",
     "cast": [{"sheet": "b2_victini.png", "from": [4, 7], "to": "player", "gone": True,
               "leave_path": [[5, 7], [5, 6], [4, 6], [4, 7]],
               "lines": ["Victini is wriggling inside its Poke Ball... You let it out.",
                         "Victini: Ta-ta-ta-tah!",
                         "Victini went back into its Poke Ball, looking pleased with itself."]}]},
]
LIBERTY_GARDEN = route(
    235, {0: {"text": "Liberty Garden sailor", "action": "EVENT", "event": {
              "lines": ["Back to Castelia City? We cast off any minute now. Climb aboard!"],
              "travel": "CASTELIA_CITY", "land": ["liberty_pier", 21, 12]}},
          1: _say("Girl by the dock", "There's something about this island. Being here makes me feel stronger!"),
          2: _say("Man on the path", "Have you heard? A rich man once hid a Pokemon on this island to keep it safe from bad people!"),
          4: _say("Woman by the lighthouse", "I wonder how that Pokemon felt, shut away in a room for so long...",
                  "It must have been very lonely."),
          3: [_say("Man on the south walk ", "Wait... that Pokemon with you... Is that Victini, the Victory Pokemon?!",
                   "Have you been winning and winning with its help? I wish I had your luck...", condition=["party_has:494"]),
              _say("Man on the south walk", "Victini, the Victory Pokemon... They say it lends its Trainer amazing strength.",
                   "I wonder who has that power now...", condition=["not:party_has:494"])],
          5: _say("Woman on the east walk", "Pokemon do what their Trainers ask, without a second thought.",
                  "And still some people try to use them for bad things!"),
          6: _say("Boy in the trees", "Hardly any tourists come here these days. It's so boring...",
                  "But if the other choice is people like Team Plasma, I'll take boring!")},
    {8: ["LIBERTY GARDEN", "Two hundred years ago a very rich family bought this island and named it Liberty Garden:",
         "a place where people and Pokemon can live freely."],
     9: ["DOCK 2", "The tour boat leaves from Dock 1."],
     10: ["The lighthouse shines with the light of freedom.", "Authorized personnel only."]},
    exits={}, scenes=LIBERTY_SCENES,
    rooms={
        "lighthouse": room(236, {}, {}, (16, 19), stairs={237: ("^", "ROOM:victini_room")}),
        "victini_room": room(237, {}, {}, None, stairs={236: ("v", "ROOM:lighthouse")}, extra_people=[(5, 6, VICTINI)],
                             scenes=VICTINI_ROOM_SCENES),
    },
    inside={"16,19": "lighthouse"},
    landings=[[7, 12]],   # (off the boat at Dock 1: the island's only way in and out is the sailor's boat)
)
LIBERTY_GARDEN["rooms"]["lighthouse"]["title"] = "Lighthouse"
LIBERTY_GARDEN["rooms"]["victini_room"]["title"] = "Lighthouse Room"
_doors(LIBERTY_GARDEN, LIBERTY_GARDEN["inside"])


# ------------------------------------------------------------------------------------------------- the Royal Unova
# 52: the evening cruise from the Cruise Dock (src/world/royal_unova.py: the clock, whistles, crew, prize). One map: the
# corridors to the west (you board facing the bow, so port is the west half: 8 cabin doors, 4 blue; starboard the east:
# 7, 2 blue), the cabins themselves to the east, each door paired with its cabin by the game's own warp numbers. Each
# cabin's person is the day's Trainer (B2W2's teams, before and after the Hall of Fame), else a passenger or a long
# talker (the next whistle blows when they finish). Which Trainers sail which day is our reading; the counts are the
# game's: Mon 4, Tue 3, Wed 4, Thu 5, Fri 4, Sat 6, Sun 7.
RU_DOORS = {g["warp"]: g for g in GEO["52"]["doors"]}


def _ru_links():
    rows = GEO["52"]["rows"]
    out = {}
    for d in GEO["52"]["doors"]:
        t = RU_DOORS[d["to_warp"]]
        land = next(((t["x"] + a, t["y"] + b) for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0))
                     if 0 <= t["y"] + b < len(rows) and 0 <= t["x"] + a < len(rows[0]) and rows[t["y"] + b][t["x"] + a] == "."), None)
        if land:
            out["%d,%d" % (d["x"], d["y"])] = [0, land[0], land[1]]
    return out


# (cabin person n: side, door colour) from the cabins' pictures and their doors' places
RU_CABINS = {23: ("port", "blue"), 24: ("port", "blue"), 21: ("port", "blue"), 22: ("port", "blue"),
             17: ("port", "red"), 20: ("port", "red"), 16: ("port", "red"), 14: ("port", "red"),
             19: ("starboard", "blue"), 18: ("starboard", "blue"),
             13: ("starboard", "red"), 12: ("starboard", "red"), 11: ("starboard", "red"), 15: ("starboard", "red"), 10: ("starboard", "red")}
# Trainer: (cabin n, class, look, picture, days, B2W2 team before the Hall of Fame, after it, hello, beaten, off-day lines, talker?)
RU_TRAINERS = {
    "Mariana": (23, "ACE_TRAINER", "b2_c31.png", "b2_ace_trainer_f.png", "mon,wed,sun", ([81, 550], [18, 18]), ([479, 12, 594], [62, 62, 62]),
                "A cruise and a battle: the perfect evening!", "Beaten on my night off... You're good.",
                ["I'm just enjoying the river breeze tonight."], False),
    "Henry": (19, "ACE_TRAINER", "b2_c30.png", "b2_ace_trainer_m.png", "tue,thu,sat,sun", ([507, 183], [18, 18]), ([128, 321], [63, 63]),
              "I booked this cabin to train in peace. You'll do as a sparring partner!", "That settles it. I need more training.",
              ["I'm resting up tonight. Even Ace Trainers need a day off."], False),
    "Sibyl": (24, "LASS", "b2_c15.png", "b2_lass.png", "wed,fri,sat,sun", ([406, 540], [16, 16]), ([433, 413], [61, 61]),
              "You found my cabin! Let's battle!", "Aww... I thought I'd win this time!",
              ["Oh, hi! Want to hear about my trip? So first we went to Nimbasa, and the Musical was so cute, and then my friend said",
               "we should ride the Ferris wheel, but I was scared, so we got ice cream instead, and the ice cream was the Casteliacone,",
               "and it melted all over my hat, and then we saw the Battle Subway, and my friend said it's for really strong Trainers,",
               "and I said I'm really strong, and she laughed, and then... wait, where was I? Oh! The cruise! It's lovely, isn't it?"], True),
    "Brad": (12, "RICH_BOY", "b2_c58.png", "b2_rich_boy.png", "mon,thu,sat", ([504, 41], [16, 16]), ([190, 198], [61, 61]),
             "Daddy bought me this cabin. Now I want a battle!", "Hmph! I'll just buy stronger Pokemon!",
             ["Daddy says the Royal Unova is the finest ship in Unova. He should know: he bought the best cabin!"], False),
    "Elizandra": (18, "LADY", "b2_c22.png", "b2_lady.png", "tue,fri,sun", ([509, 133], [16, 16]), ([52, 37, 133], [60, 60, 60]),
                  "A battle aboard ship? How delightful!", "Oh my. That was rather exciting.",
                  ["Such a lovely evening on the water, isn't it?"], False),
    "Cassandra": (13, "SOCIALITE", "b2_c96.png", "b2_socialite.png", "wed,fri,sat,sun", ([509], [17]), ([510, 24], [61, 61]),
                  "Darling! You've come to battle me? How charming!", "Oh, how dreadful... and in front of the other guests!",
                  ["Darling, have you heard? The Lady down the hall bought a new hat in Castelia, and she wore it to dinner,",
                   "and the Gentleman next door said it looked like a Swanna's nest, and she said his moustache looked like a Patrat's tail,",
                   "and then the Rich Boy laughed so hard he spilled his juice on the captain, and the captain was ever so gracious,",
                   "but I could tell he was furious, simply furious! Isn't a cruise wonderful? There's always something going on!"], True),
    "Robert": (17, "GENTLEMAN", "b2_c44.png", "b2_gentleman.png", "wed,fri,sun", ([506], [17]), ([228, 164, 229], [60, 60, 60]),
               "A Trainer aboard? Let us have a civilized battle.", "Splendid! A battle worthy of this fine ship.",
               ["When I was young, I sailed on this very ship with my late wife. We danced on the deck until the sun came up.",
                "She loved the lights of Castelia from the river. Every year since, I take this cruise on our anniversary.",
                "The ship has changed, the city has grown, but the river is the same. I can almost hear the band playing...",
                "Ah, forgive an old man's ramblings. Thank you for listening so patiently."], True),
    "Tanya": (20, "MAID", "b2_c65.png", "b2_maid.png", "mon,thu,sat", ([239], [17]), ([587, 26], [61, 61]),
              "Welcome! May I offer you... a battle?", "Thank you for the lovely battle. Please enjoy your cruise.", None, False),
    "Chaz": (14, "CLERK", "b2_c52.png", "b2_clerk_m.png", "tue,thu,sun", ([543, 54], [16, 16]), ([168, 419], [61, 61]),
             "A clerk needs a break too! Let's battle!", "Back to work tomorrow... after that, I need the rest.",
             ["Ahh, an evening off. No meetings, no emails, just the river."], False),
    "Abe": (21, "YOUNGSTER", "b2_c11.png", "b2_youngster.png", "mon,thu,sat", ([519, 504], [16, 16]), ([21, 264, 22], [60, 60, 60]),
            "I snuck aboard to battle! Don't tell the captain!", "Aw, man! I'm getting off at the next stop!",
            ["This ship is huge! I've been exploring all evening."], False),
}
RU_PASSENGERS = {   # (cabins with no Trainer: a passenger, or a long talker)
    22: ("Backer", "b2_c59.png", ["Hey! I'm cheering for every Trainer aboard tonight! Go, go, go!",
                                 "You know what I love most about cruises? The whistle! Every time it blows, I cheer!",
                                 "And between whistles I cheer for the river, and the bridges, and the stars, and the captain,",
                                 "and the cook, and the band, and the Pokemon, and YOU! Go, go, go! Woo! ...I'm a little hoarse now."], True),
    16: ("Rich Boy", "b2_c58.png", ["My cabin is the biggest. Well, it's the same size as the others. But it feels bigger."], False),
    11: ("Gentleman", "b2_c44.png", ["A fine evening for a cruise. The lights of the city are splendid from the water."], False),
    15: ("Lady", "b2_c22.png", ["Did you know? The cook aboard used to work at a restaurant in Castelia. Or was it Nimbasa?",
                               "No, I'm sure it was Castelia, because I remember the Casteliacone stand outside. Or was that Nacrene?",
                               "Well, wherever it was, the soup is lovely. You simply must try the soup. Or the fish. Or both!",
                               "Oh dear, have I been talking long? Mother always says I could talk a Chatot into silence."], True),
    10: ("Socialite", "b2_c96.png", ["Darling, isn't the river divine at this hour?"], False),
}


def _ru_cabin(n):
    out = []
    for name, (cab, cls, look, pic, days, early, late, hi, won, off, talks) in RU_TRAINERS.items():
        if cab != n:
            continue
        label = cls.replace("_", " ").title() + " " + name
        flag = "b2_ru_" + name.lower()
        for when, (team, lv), pad in (("not:beat_unova_champion", early, ""), ("beat_unova_champion", late, " ")):
            o = dict(_clerk_battle(label + pad, label, cls, pic, team, lv, hi, won, flag), _look="sheet:" + look)
            o["condition"] = ["weekday:" + days, when]
            out.append(o)
        if off:
            o = _say("Passenger in %s's cabin" % name, *off, _look="sheet:" + look, condition=["not:weekday:" + days])
            if talks:
                o["event"]["cruise"] = "talker"
            out.append(o)
    if n in RU_PASSENGERS:
        cls, look, lines, talks = RU_PASSENGERS[n]
        o = _say("%s in cabin %d" % (cls, n), *lines, _look="sheet:" + look)
        if talks:
            o["event"]["cruise"] = "talker"
        out.append(o)
    return out


RU_PEOPLE = {n: _ru_cabin(n) for n in RU_CABINS}
RU_PEOPLE.update({
    0: {"text": "Sailor by the stairs", "action": "EVENT", "event": {"lines": ["..."], "cruise": "crew"}},
    1: {"text": "Sailor to port", "action": "EVENT", "event": {"lines": ["..."], "cruise": "port_hint"}},
    4: {"text": "Sailor to starboard", "action": "EVENT", "event": {"lines": ["..."], "cruise": "blue_hint"}},
    2: _say("Sailor in the west hall", "Sailor: Mind your step! We're passing under the Skyarrow Bridge soon."),
    3: _say("Sailor at the deck stairs", "Sailor: We sail up the river as far as the Marvelous Bridge, then turn for home."),
    5: _say("Boy in the corridor", "I keep getting lost! All these doors look the same!"),
    7: _say("Girl in the corridor", "Some cabins have red doors and some have blue. I wonder who's behind them?"),
    8: _say("Girl by the port cabins", "The whistle blows every so often. When it's blown five times, we're back in Castelia!"),
    9: _say("Sailor's boy", "My dad's a sailor on this ship! He says the Trainers move cabins every day."),
    6: _say("Man in the hall", "I come every evening. A different crowd every night!"),
})
ROYAL_UNOVA = route(52, RU_PEOPLE, {}, exits={}, landings=[[29, 17]], scenes=[
    # (the top of the stairs: the game's own trigger, script 28 (28-30, 10); Black 2 has no deck map, its stairs end here)
    {"who": "Sailor at the deck stairs", "trigger": {"zone": [28, 10, 30, 10]}, "flag": "b2_ru_deck_note",
     "lines": ["Sailor: The Royal Unova's famous observation deck is just up ahead!"]}])
ROYAL_UNOVA["links"] = _ru_links()
ROYAL_UNOVA["arrive"] = {"CASTELIA_CITY": [29, 17]}   # (aboard at the bow end of the hall, however you came)
ROYAL_UNOVA["cruise"] = {
    "days": {d: [t for t, v in RU_TRAINERS.items() if d in v[4].split(",")] for d in ("mon", "tue", "wed", "thu", "fri", "sat", "sun")},
    "cabins": {t: {"side": RU_CABINS[v[0]][0], "door": RU_CABINS[v[0]][1], "flag": "b2_ru_" + t.lower()} for t, v in RU_TRAINERS.items()},
    "prizes": {"mon": "LAVA_COOKIE", "tue": "BERRY_JUICE", "wed": "LAVA_COOKIE", "thu": "OLD_GATEAU", "fri": "LAVA_COOKIE",
               "sat": "RAGECANDYBAR", "sun": "RARE_CANDY"},
}
assert [len(ROYAL_UNOVA["cruise"]["days"][d]) for d in ("mon", "tue", "wed", "thu", "fri", "sat", "sun")] == [4, 3, 4, 5, 4, 6, 7]
for _xy in ROYAL_UNOVA["links"]:   # (each cabin door a doorway you step through)
    _x, _y = (int(v) for v in _xy.split(","))
    ROYAL_UNOVA["art"][_y] = ROYAL_UNOVA["art"][_y][:_x] + "1" + ROYAL_UNOVA["art"][_y][_x + 1:]   # ("1": a passage, the map's "links")


# ------------------------------------------------------------------------------------------------- Route 4 (batch 3b)
# Black 2: 326, a new settlement (rooms 327/519, 520/521, 522/523, 524/525, rest house 328). White 2: 551, the same
# cells with its own blocks (g5map.VERSION_ZONES): building stopped when ruins were found (rooms 526-530). The version
# picked at the start decides which you walk (Jordan 11-21: both, by version). Both: Colress and the Crustle across the
# road (his device wakes them; Magnemite, Klink; a Protein), Pokemon Breeder Irene by the gate, the weekly birds with
# their Hidden Abilities (Jordan: both for everyone, each on its day - Mandibuzz Thursdays, Braviary Mondays).
def _join(*ds):
    out = {}
    for d in ds:
        out.update(d)
    return out


OUTSIDE.update({327: 326, 520: 326, 522: 326, 524: 326, 328: 326, 519: -1, 521: -1, 523: -1, 525: -1,
                526: 551, 527: 551, 528: 551, 529: 551, 530: 551})
R4_COLRESS_LINES = ["Colress: I've been waiting for you! Curious about what's behind me?",
                    "Colress: Those aren't rocks. They're Crustle. Watch: this device of mine gives Pokemon energy..."]
R4_COLRESS_AFTER = ["Colress: Were those Crustle just lying here, worn out, with their boulders on their backs?",
                    "Colress: Team Plasma said Pokemon should be freed from people. I disagree: people should bring out the "
                    "hidden power in Pokemon!",
                    "Colress: I never asked your name... {player_name}. I'll remember it. Now, let me test whether you're a "
                    "Trainer who can bring out that power!"]
R4_COLRESS_WON = ["Colress: I see! Like the Gym Leaders and the Champion, you bring out a Pokemon's power by being kind to it.",
                  "Colress: Thank you for your help. A token of my gratitude!"]
R4_COLRESS_BYE = ["Colress: If only we could talk with Pokemon to bring out their power... No one could ever do that, could they?",
                  "Colress: Well then, {player_name}, until we meet again."]


def _r4_birds(here, other):
    """The weekly Hidden Ability birds: this version's at its own spot, the other's beside it (both for everyone)."""
    m = {"text": "Mandibuzz", "action": "BOSS", "color": "RED", "_look": "sheet:b2_c348.png", "condition": ["weekday:thu", {"any": ["not:b2_r4_mandibuzz", "legend_back:b2_r4_mandibuzz"]}],
         "boss": {"id": 630, "name": "Mandibuzz", "level": 25, "ability": "WEAK-ARMOR", "victory_flag": "b2_r4_mandibuzz",
                  "lines": ["Kreeeee!"]}}
    b = {"text": "Braviary", "action": "BOSS", "color": "RED", "_look": "sheet:b2_c4712.png", "condition": ["weekday:mon", {"any": ["not:b2_r4_braviary", "legend_back:b2_r4_braviary"]}],
         "boss": {"id": 628, "name": "Braviary", "level": 25, "ability": "DEFIANT", "victory_flag": "b2_r4_braviary",
                  "lines": ["Ra ra ra ra!"]}}
    return (m, b) if here == "mandibuzz" else (b, m)


def _r4_colress(at, crustle, trigger, worker):
    """Colress's scene and the Crustle across the road (the game's own trigger strip in front of him)."""
    people = {n: {"text": "Crustle %d" % i, "action": "EVENT", "_look": "sheet:b2_c326.png", "condition": ["not:b2_colress_r4"],
                  "event": {"lines": ["It's a huge boulder... It doesn't look like a Pokemon could move it."]}}
              for i, n in enumerate(crustle)}
    people[at] = {"text": "Colress", "action": "EVENT", "_look": "sheet:b2_c250.png", "condition": ["not:b2_colress_r4_done"],
                  "event": {"lines": R4_COLRESS_LINES}}
    people[worker] = [_say("Worker by the boulders", "Hey, Trainer! These boulders lined up across the road out of nowhere.",
                           "And Strength won't budge them!", condition=["not:b2_colress_r4"]),
                      _say("Worker by the boulders ", "Who knew they were Crustle? If you like Crustle, the Desert Resort is "
                           "just past here!", condition=["b2_colress_r4"])]
    scenes = [
        {"who": "Colress", "trigger": {"zone": trigger}, "condition": ["not:b2_colress_r4"], "flag": "b2_colress_r4_met",
         "approach": True, "lines": R4_COLRESS_LINES + R4_COLRESS_AFTER, "then": "event:b2_colress_route4"},
        {"who": "Colress", "trigger": {"zone": trigger}, "condition": ["b2_colress_r4", "not:b2_colress_r4_done"],
         "flag": "b2_colress_r4_done", "lines": R4_COLRESS_WON + R4_COLRESS_BYE, "then": "event:b2_colress_protein"}]
    return people, scenes


def _stat_room(z, who, look, stat, item, key, others=None):
    p = {who: {"text": "Ace Trainer in the house", "action": "EVENT", "_look": "sheet:" + look,
               "event": {"lines": ["..."], "stat_check": {"stat": stat, "item": item, "key": key}}}}
    p.update(others or {})
    return p


def _cry_room(n, key):
    return {n: {"text": "Maid who imitates cries", "action": "EVENT", "event": {"lines": ["..."], "cry_quiz": {"item": "POKE_TOY", "flag": key}}}}


def _trade(n, label, want, give, flag, said_want):
    return {n: {"text": label, "action": "EVENT", "event": {
        "lines": [said_want, "Pokemon trade! Pokemon trade! Off they go, and back they come!"],
        "trade": {"want": want, "give": give}, "flag": flag,
        "fail": ["The Pokemon I want is %s. Come back with one!" % {546: "Cottonee", 548: "Petilil"}[want]],
        "done": ["They were your %s and my %s. Now they're your %s and my %s!" % (
            {546: "Cottonee", 548: "Petilil"}[want], {546: "Cottonee", 548: "Petilil"}[give],
            {546: "Cottonee", 548: "Petilil"}[give], {546: "Cottonee", 548: "Petilil"}[want])]}}}


def _healer(n, label):
    return {n: {"text": label, "action": "EVENT", "event": {
        "lines": ["You look worn out! Rest here a minute.", "Your Pokemon were fully healed!"], "heal": True}}}


R4_VENDING = {"text": "Vending machine", "action": "EVENT", "no_tag": True, "_look": "sheet:b2_none.png",   # (model 155, by the rest house)
              "event": {"lines": ["A vending machine! Cold drinks, ready to go."], "stock": ["FRESH_WATER", "SODA_POP", "LEMONADE"]}}
R4_SIGNS = {1: ["ROUTE 4"], 2: ["TRAINER TIPS", "Each move has PP, its Power Points. A move with none left can't be used:",
                                "that's a good time to head for a Pokemon Center!"],
            3: ["ROUTE 4", "Planned route-expansion area"],
            8: ["ROUTE 4"], 9: ["DESERT RESORT AHEAD", "Right: Nimbasa City"],
            6: ["TRAINER TIPS", "Each move has PP, its Power Points. A move with none left can't be used:",
                "that's a good time to head for a Pokemon Center!"]}

_B2_COLRESS, _B2_COLRESS_SCENES = _r4_colress(15, [12, 13, 14, 17, 18, 19, 20, 21, 22, 23, 24], [43, 104, 48, 104], 16)
_B2_BIRD, _B2_OTHER = _r4_birds("mandibuzz", None)
R4_B2_PEOPLE = _join(_B2_COLRESS, {
    25: _B2_BIRD,
    26: _ball("Poke Ball in the sand", "STARDUST", "b2_r4_stardust", name="a Stardust"),
    27: _ball("Poke Ball by the road", "TM055", "b2_r4_tm055", name="TM055 Dig"),
    28: _ball("Poke Ball in the expansion area", "GRIP_CLAW", "b2_r4_grip_claw", name="a Grip Claw"),
    29: _ball("Poke Ball by the water", "MYSTIC_WATER", "b2_r4_mystic_water", name="a Mystic Water"),
    30: _say("Woman by the road", "Places with ruins keep getting built over. Bits of our history get lost..."),
    31: _say("Man by the gate", "The Relic Castle is being buried by the sand. Someday even the memory of it may be buried too."),
    32: _say("Girl in the sand", "Look at the sand, Trainer! See how some of it is darker? Pokemon hide in the darker sand!"),
})
ROUTE_4 = route(
    326, R4_B2_PEOPLE, R4_SIGNS,
    exits={"^": ("JOIN_AVENUE", [(x, 10) for x in range(45, 48)]), "v": ("CASTELIA_CITY", [(x, 119) for x in range(45, 48)]),
           "<": ("DESERT_RESORT_ENTRANCE", [(x, 32) for x in range(15, 20)])},
    trainers={11: "Pokemon Breeder Irene", 1: "Fisherman Hubert", 0: "Fisherman Andrew", 2: "Policeman Braven",
              9: "Policeman Dell", 10: "Policeman Neagle", 8: "Roughneck Silvester", 7: "Roughneck Joey",
              6: "Youngster Sinclair", 5: "Biker Stanley", 3: "Hooligans Rob & Sal"},
    hidden={"22,64": "RED_SHARD", "25,80": "HYPER_POTION", "30,85": "STARDUST", "26,89": "YELLOW_SHARD", "11,95": "GREEN_SHARD"},
    scenes=_B2_COLRESS_SCENES, extra_people=[(31, 89, _B2_OTHER), (14, 52, R4_VENDING)],
    rooms={
        "speed_house": room(327, {   # (Black 2: the sister checks Speed for Health Wings; White 2: Attack for Swift Wings)
                                0: [dict(_stat_room(327, 0, "b2_c31.png", "SPEED", "HEALTH_WING", "b2_r4_speed")[0],
                                         condition=["unova_version:BLACK_2"]),
                                    dict(_stat_room(327, 0, "b2_c31.png", "ATTACK", "SWIFT_WING", "b2_r4_attack")[0],
                                         condition=["unova_version:WHITE_2"])],
                                1: [_say("Ace Trainer's brother", "My sister's crazy about Speed. Me? I like Attack.",
                                         condition=["unova_version:BLACK_2"]),
                                    _say("Ace Trainer's brother ", "My sister's crazy about Attack. Me? I like Speed.",
                                         condition=["unova_version:WHITE_2"])]},
                            {}, (50, 87), stairs={519: ("^", "ROOM:speed_house_2")}),
        "speed_house_2": room(519, {0: _say("Woman upstairs", "We moved here because they said this place would grow..."),
                                    1: _say("Man upstairs", "With the building stopped, guys like those hooligans hang around."),
                                    2: _say("Girl upstairs", "I love it here! It's close to Castelia and Nimbasa both!")},
                              {}, None, stairs={327: ("v", "ROOM:speed_house")}),
        "trade_house": room(520, _join(_trade(2, "Lass who wants Cottonee", 546, 548, "b2_r4_trade",
                                             "I'd love to trade my Petilil for a Cottonee!"),
                                      {0: _say("Man by the TV", "Sandstorms are awful! But Rock-, Ground- and Steel-types "
                                                 "come through them unhurt."),
                                         1: _say("Herdier", "Grrrrr!")}),
                            {}, (50, 78), stairs={521: ("^", "ROOM:trade_house_2")}),
        "trade_house_2": room(521, {0: _say("Woman upstairs ", "When I'm sad, my Pokemon's round little eyes make it melt away."),
                                    1: _say("Lillipup", "Yip! Yip!"),
                                    2: _ball("Poke Ball by the TV", "WIDE_LENS", "b2_r4_wide_lens", name="a Wide Lens")},
                              {}, None, stairs={520: ("v", "ROOM:trade_house")}),
        "empty_house": room(522, {0: _say("Man in the empty house", "Hi! Welcome! Well... there's nothing here."),
                                  2: _say("Boy in the empty house", "On Thursdays, some Pokemon fly in here."),
                                  1: _say("Woman in the empty house", "Next to a big Pokemon, even I look slim!")},
                            {}, (42, 68), stairs={523: ("^", "ROOM:empty_house_2")}),
        "empty_house_2": room(523, {0: {"text": "Black Belt upstairs", "action": "EVENT", "flag_condition": "not b2_r4_sitrus",
                                        "event": {"lines": ["Hmm? You've got sharp eyes, Trainer! Take these!",
                                                            "Talk to lots of people, and good things happen!"],
                                                  "gift_item": {"SITRUS_BERRY": 3}, "flag": "b2_r4_sitrus"}}},
                              {}, None, stairs={522: ("v", "ROOM:empty_house")}),
        "cry_house": room(524, _cry_room(0, "b2_r4_cry_quiz"), {}, (50, 57), stairs={525: ("^", "ROOM:cry_house_2")}),
        "cry_house_2": room(525, {0: _say("Biker upstairs", "People call those hooligans brats, but they're just hanging out. "
                                          "Never judge a book by its cover.")},
                            {}, None, stairs={524: ("v", "ROOM:cry_house")}),
        "rest_house": room(328, _join(_healer(1, "Woman in the rest house"), {0: _say("Mareep in the rest house", "Glugluglug!")}),
                           {}, (10, 56)),
    },
    inside={"50,87": "speed_house", "50,78": "trade_house", "42,68": "empty_house", "50,57": "cry_house", "10,56": "rest_house"},
)
for _r, _t in (("speed_house_2", "Upstairs"), ("trade_house_2", "Upstairs"), ("empty_house_2", "Upstairs"), ("cry_house_2", "Upstairs")):
    ROUTE_4["rooms"][_r]["title"] = _t
_doors(ROUTE_4, ROUTE_4["inside"])

_W2_COLRESS, _W2_COLRESS_SCENES = _r4_colress(14, [15, 16, 17, 18, 19, 20, 21, 22], [19, 98, 23, 98], 13)
_W2_BIRD, _W2_OTHER = _r4_birds("braviary", None)
R4_W2_PEOPLE = _join(_W2_COLRESS, {
    12: _W2_BIRD,
    23: _ball("Poke Ball by the water", "MYSTIC_WATER", "b2_r4_mystic_water", name="a Mystic Water"),
    24: _ball("Poke Ball in the ruins", "STARDUST", "b2_r4_stardust", name="a Stardust"),
    25: _ball("Poke Ball by the road", "TM055", "b2_r4_tm055", name="TM055 Dig"),
    26: _ball("Poke Ball in the north-west ruins", "LIGHT_CLAY", "b2_r4_light_clay", name="a Light Clay"),
    29: _say("Man by the freeway", "All I do is watch the cars go by on the freeway."),
    28: _say("Man by the gate", "When the ruins turned up, the building stopped. You can't argue with that much history."),
    27: _say("Girl in the sand", "Look at the sand, Trainer! See how some of it is darker? Pokemon hide in the darker sand!"),
})
ROUTE_4_W2 = route(
    551, R4_W2_PEOPLE, R4_SIGNS,
    exits={"^": ("JOIN_AVENUE", [(x, 10) for x in range(45, 48)]), "v": ("CASTELIA_CITY", [(x, 119) for x in range(45, 48)]),
           "<": ("DESERT_RESORT_ENTRANCE", [(x, 32) for x in range(15, 20)])},
    trainers={2: "Pokemon Breeder Irene", 0: "Fisherman Hubert", 1: "Fisherman Andrew", 3: "Backpacker Clifford",
              5: "Twins Tara & Val", 4: "Rich Boy Keenan", 10: "Lady Lina", 7: "Backpacker Rachel", 9: "Pokefan Sachiko",
              8: "Pokefan Norbert", 11: "Backpacker Roland"},
    hidden={"14,84": "RED_SHARD", "16,70": "HYPER_POTION", "52,69": "STARDUST", "47,89": "YELLOW_SHARD", "44,63": "GREEN_SHARD"},
    scenes=_W2_COLRESS_SCENES, extra_people=[(48, 65, _W2_OTHER)],
    rooms={
        "heal_house": room(527, _join(_healer(0, "Woman in the house"), {1: _say("Gothita in the house", "Gelloooo.")}),
                           {}, (56, 68)),
        "attack_house": room(529, _stat_room(529, 1, "b2_c30.png", "ATTACK", "SWIFT_WING", "b2_r4_attack",
                                             {0: _say("Ace Trainer's sister", "My brother's crazy about Attack. Me? I like Speed.")}),
                             {}, (34, 71)),
        "trade_house": room(528, _join(_trade(2, "Youngster who wants Petilil", 548, 546, "b2_r4_trade",
                                             "I'd love to trade my Cottonee for a Petilil!"),
                                      {0: _say("Man by the TV", "Sandstorms are awful! But Rock-, Ground- and Steel-types "
                                                 "come through them unhurt."),
                                         1: _say("Herdier", "Grrrrr!"),
                                         3: _ball("Poke Ball by the window", "BRIGHT_POWDER", "b2_r4_bright_powder", name="a BrightPowder")}),
                           {}, (40, 71)),
        "cry_house": room(530, _cry_room(0, "b2_r4_cry_quiz"), {}, (11, 80)),
        "black_belt_house": room(526, {2: {"text": "Black Belt in the house", "action": "EVENT", "flag_condition": "not b2_r4_sitrus",
                                           "event": {"lines": ["Hmm? You've got sharp eyes, Trainer! Take these!",
                                                               "Go places, talk to people, and good things happen!"],
                                                     "gift_item": {"SITRUS_BERRY": 3}, "flag": "b2_r4_sitrus"}},
                                       0: _say("Boy in the house", "Every Monday, Pokemon fly in from somewhere."),
                                       1: _say("Man in the house", "If Pokemon were freed and showed their true power... "
                                               "would we end up battling for them someday?")},
                                 {}, (48, 95)),
    },
    inside={"56,68": "heal_house", "34,71": "attack_house", "40,71": "trade_house", "11,80": "cry_house", "48,95": "black_belt_house"},
)
_doors(ROUTE_4_W2, ROUTE_4_W2["inside"])
ROUTE_4["story_maps"] = [{"when": ["unova_version:WHITE_2"], "map": ROUTE_4_W2}]
for _m in (ROUTE_4, ROUTE_4_W2):   # (the top-left corner is the desert entrance's own ground, zone 157: walled off here)
    for _y in range(32):
        _m["art"][_y] = "c" * 32 + _m["art"][_y][32:]

# ------------------------------------------------------------------------------------------------- the Desert Resort (3b)
# 157: the desert's entrance on the world map, off Route 4's north-west; its Route Gate (159) opens onto the desert
# itself (158, a sandstorm, Nurse Mariah heals after her battle; the Ranger's Funfest Mission is dropped: he just talks).
# Relic Castle (160, 161): only its top two floors open from the desert in Black 2 (Jordan 11-21: the deep floors come
# with the Relic Passage, condensed).
OUTSIDE.update({159: 157, 161: 160})
DESERT_ENTRANCE = route(
    157, {1: _say("Backpacker by the gate", "The Desert Resort is huge, and its Pokemon are strong. A perfect place to test yourself!"),
          0: _say("Hiker by the gate", "Go through the gate and keep straight on. That's the way to the Relic Castle.")},
    {(22, 11): ["DESERT RESORT AHEAD", "Nicer than the average desert!"]},
    exits={"v": ("UNOVA_ROUTE_4", [(x, 31) for x in range(47, 52)])},
    rooms={"gate": room(159, {1: _say("School Kid in the gate", "Wild Pokemon turn up almost anywhere in the desert, like in a cave.",
                                      "But they don't hide in the pale sand. Walk there and you won't be bothered!"),
                              0: _say("Gate guard", "The Relic Castle, out in the Desert Resort... You can tell time's been cruel to it.")},
                        {}, (18, 8), exits_extra={158: ("^", "DESERT_RESORT")})},
    inside={"18,8": "gate"},
)
DESERT_ENTRANCE["rooms"]["gate"]["title"] = "Route Gate"
_doors(DESERT_ENTRANCE, DESERT_ENTRANCE["inside"])

DESERT_PEOPLE = {
    19: {"text": "Backpacker who wants water", "action": "EVENT", "flag_condition": "not b2_desert_soft_sand",
         "event": {"lines": ["I came all the way out here to train... It'd be so much easier with a Water-type.",
                             "You're only the second person to come out here and talk to me! I'm so touched. Take this!",
                             "If a Pokemon holds Soft Sand, its Ground-type moves get stronger!"],
                   "gift_item": {"SOFT_SAND": 1}, "flag": "b2_desert_soft_sand",
                   "done": ["If a Pokemon holds Soft Sand, its Ground-type moves get stronger!"]}},
    0: _say("Pokemon Ranger in the sand", "This desert keeps us Rangers busy! Watch out for the sandstorm out here."),
    18: _say("Hiker in the dunes", "They say the Relic Castle was a city built by a hero of old and the dragon that went with them."),
    20: _say("Treasure hunter", "A sea of sand and a castle buried in it! There must be treasure here!",
             "It's been a year since my treasure sense went off... Living my dream every day. Is THAT the treasure?!"),
    10: _ball("Poke Ball in the sand", "RED_SHARD", "b2_desert_red_shard", name="a Red Shard"),
    11: _ball("Poke Ball by the rocks", "BLUE_SHARD", "b2_desert_blue_shard", name="a Blue Shard"),
    12: _ball("Poke Ball in the east", "YELLOW_SHARD", "b2_desert_yellow_shard", name="a Yellow Shard"),
    13: _ball("Poke Ball in the south-west", "MAX_ETHER", "b2_desert_max_ether", name="a Max Ether"),
    14: _ball("Poke Ball in the south", "GREEN_SHARD", "b2_desert_green_shard", name="a Green Shard"),
    15: _ball("Poke Ball near the nurse", "STARDUST", "b2_desert_stardust", name="a Stardust"),
    16: _ball("Poke Ball by the castle", "HEART_SCALE", "b2_desert_heart_scale", name="a Heart Scale"),
    17: _ball("Poke Ball in the north-west", "NUGGET", "b2_desert_nugget", name="a Nugget"),
    5: [{"text": "Nurse Mariah ", "action": "EVENT", "condition": ["not:b2_desert_mariah"], "_look": "sheet:b2_c51.png",
                            "event": {"lines": ["Nurse Mariah: Battling in a sandstorm? Then let's see how your team holds up!"],
                                      "flag": "b2_desert_mariah",
                                      "battle": {"name": "Nurse Mariah", "class": "NURSE", "sprite": "nurse.png", "team": [173],
                                                 "levels": [22], "rewards": {"balls": 2},
                                                 "dialogue": {"player_won": ["Nurse Mariah: Well done! Come back any time and "
                                                                             "I'll heal your team."]}},
                                      "done": ["Nurse Mariah: Come back any time and I'll heal your team."]}},
        {"text": "Nurse Mariah", "action": "EVENT", "condition": ["b2_desert_mariah"],
         "event": {"lines": ["Nurse Mariah: Let me take care of your Pokemon!", "Your Pokemon were fully healed!"], "heal": True}}],
}
DESERT_RESORT = route(
    158, DESERT_PEOPLE, {},
    exits={"v": ("DESERT_RESORT_ENTRANCE", [(x, 83) for x in range(82, 85)]), "^": ("RELIC_CASTLE", [(61, 29)])},
    trainers={1: "Psychic Tommy", 2: "Backpacker Tami", 3: "Pokemon Ranger Anja", 4: "Pokemon Ranger Jaden",
              6: "Psychic Future", 7: "Backpacker Walt", 8: "Backpacker Sam", 9: "Backpacker Clara"},
    hidden={"56,35": "GROUND_GEM", "44,38": "RED_SHARD", "55,56": "BLUE_SHARD", "65,65": "STAR_PIECE", "24,82": "FIRE_STONE",
            "76,24": "SUPER_REPEL"},
)

RELIC_CASTLE = route(
    160, {1: _say("Hiker in the ruins", "Two things I've learned about quicksand: walk through the middle and you fall in.",
                  "Run through it, and you fall in too!")},
    {},
    exits={"v": ("DESERT_RESORT", [(21, 21)])},
    trainers={0: "Psychic Perry"},
    rooms={"b1f": room(161, {0: _clerk_battle("Psychic Dua", "Psychic Dua", "PSYCHIC", "psychic_f.png", [574], [23],
                                              "The castle's old power still lingers here. Can you feel it?",
                                              "My mind's eye saw that coming... too late.", "b2_relic_dua"),
                             1: _clerk_battle("Psychic Low", "Psychic Low", "PSYCHIC", "psychic_m.png", [577], [23],
                                              "Down here, the sand whispers. It told me you were coming!",
                                              "The sand didn't whisper that part.", "b2_relic_low"),
                             2: _ball("Poke Ball in the sand", "TM036", "b2_relic_tm036", name="TM036 Rock Tomb")},
                       {}, (20, 3))},
    inside={"20,3": "b1f", "4,17": "b1f"},
)
RELIC_CASTLE["rooms"]["b1f"]["title"] = "B1F"
RELIC_CASTLE["rooms"]["b1f"]["hidden"] = {"4,9": "HEART_SCALE"}
# (the floors as the file pairs them: 1F (20,3) <-> B1F (20,3), 1F (4,17) <-> B1F (12,18). Row 7 by the top-right stairs
#  is flowing sand at the hall's own height (lift -2.2 both sides): walkable. The two quicksand pits (the game's triggers
#  2,9 and 11,10, 5x5) drop you to B1F's upper half, as Black 2's quicksand does)
_rc = RELIC_CASTLE["art"]
_rc[7] = _rc[7][:18] + "......" + _rc[7][24:]
for _x, _y in ((4, 11), (13, 12)):
    _rc[_y] = _rc[_y][:_x] + "1" + _rc[_y][_x + 1:]
RELIC_CASTLE["links"] = {"4,11": [1, 8, 8], "13,12": [1, 8, 8]}
_b1 = RELIC_CASTLE["rooms"]["b1f"]
_b1["art"][18] = _b1["art"][18][:12] + "w" + _b1["art"][18][13:]
_b1["exits"]["w"] = "OUT:4,17"
_b1["land"] = {"4,17": [3, 16]}
_b1["parts"] = True   # (two halves: the upper reached by the quicksand and its stairs, the lower by its own stairs)
_doors(RELIC_CASTLE, RELIC_CASTLE["inside"])

# ------------------------------------------------------------------------------------------------- Join Avenue (3b)
# 490: the avenue, north of Route 4, south of Nimbasa; 491: the manager's office. The owner meets you as you walk in (the
# game's trigger, row 69) and makes you manager (src/world/join_avenue.py: Black 2's offline rules, Jordan 11-21). Three
# visitor spots and a shopkeeper at each of the 8 lots (the lot signs down the avenue).
OUTSIDE.update({491: 490})
JA_LOT_SIGNS = [(9, 9), (17, 16), (9, 23), (17, 30), (9, 37), (17, 44), (9, 51), (17, 58)]
JA_KEEPER_LOOKS = ["b2_c24.png", "b2_c22.png", "b2_c33.png", "b2_c26.png", "b2_c44.png", "b2_c96.png", "b2_c58.png", "b2_c65.png"]


def _ja_keepers():
    out = []
    for n, (sx, sy) in enumerate(JA_LOT_SIGNS):
        kx = sx + 1 if sx < 13 else sx - 1
        out.append((kx, sy + 1, {"text": "Shopkeeper on lot %d" % (n + 1), "action": "EVENT", "condition": ["ja_lot_%d" % n],
                                 "_look": "sheet:" + JA_KEEPER_LOOKS[n], "event": {"lines": ["..."], "join_avenue": "shop", "lot": n}}))
    return out


JA_LOOKS = {"market": "b2_c52.png", "florist": "b2_c22.png", "cafe": "b2_c65.png", "dojo": "b2_c46.png", "antique": "b2_c44.png",
            "raffle": "b2_c58.png", "salon": "b2_c96.png", "nursery": "b2_c33.png"}   # (= join_avenue.LOOKS: their look follows their dream)
JA_VISITOR = lambda i, _look=None: [{"text": "Visitor %d %s" % (i + 1, k), "action": "EVENT", "condition": ["b2_join_manager", "ja_visitor:%d:%s" % (i, k)],
                                     "_look": "sheet:" + look, "event": {"lines": ["..."], "join_avenue": "visitor", "slot": i}}
                                    for k, look in JA_LOOKS.items()]
JA_OWNER = {"text": "Join Avenue owner", "action": "EVENT", "condition": ["not:b2_join_manager"], "_look": "sheet:b2_c52.png",
            "event": {"lines": ["..."], "join_avenue": "owner"}}
JOIN_AVENUE = town(
    490, {0: JA_OWNER,
          3: _say("Assistant Jacci", "Jacci: Welcome! The owner's just over here.", condition=["not:b2_join_manager"]),
          4: _say("Assistant Future", "Future: A brand-new avenue! Exciting, isn't it?", condition=["not:b2_join_manager"]),
          1: JA_VISITOR(0, "b2_c31.png"), 2: JA_VISITOR(1, "b2_c30.png")},
    {(9, 65): ["JOIN AVENUE", "Meet, discover, and have fun!"],
     **{(x, y): ["JOIN AVENUE: LOT %d" % (n + 1), "A shop opens here when a visitor's dream comes true."]
        for n, (x, y) in enumerate(JA_LOT_SIGNS)}},
    {491: ("house", "office")},
    {"office": room(491, {3: {"text": "Assistant Jacci ", "action": "EVENT", "event": {"lines": ["..."], "join_avenue": "assistant"}},
                          2: _say("Assistant Future ", "Future: Invite visitors whose dreams you like, and recommend the shops they'll love!"),
                          1: _say("Owner in the office", "Owner: Just stopping by to see how my avenue's doing! Keep it up, manager.",
                                  condition=["b2_join_manager"]),
                          0: _say("Receptionist", "Welcome to the manager's office. The manager's assistants are always here to help.")},
                    {}, (8, 66))},
    extra_people=[(15, 40, JA_VISITOR(2, "b2_c27.png"))] + _ja_keepers(),
    edges={"^": ("NIMBASA_CITY", [(x, 5) for x in range(10, 17)]), "v": ("UNOVA_ROUTE_4", [(x, 74) for x in range(9, 18)])},
    scenes=[{"who": "Join Avenue owner", "trigger": {"zone": [9, 69, 18, 69]}, "condition": ["not:b2_join_manager"],
             "flag": "b2_join_owner_met", "approach": True, "lines": ["Owner: Hello there! Welcome to Join Avenue! Please, come and talk to me!"]}],
)
JOIN_AVENUE["rooms"]["office"]["title"] = "Manager's Office"


# ====================================================================================================== batch 4a (11-23)
# Nimbasa City (its Center, houses, gates, Big Stadium's and Small Court's lobbies, the amusement park, the Gym and the
# Shining Roller Coaster), Route 16 (its Bridge Gate), Lostlorn Forest, Route 5 (Bianca's Fly, its Hidden Grotto, the
# crowd at the drawbridge). Black 2's teams from its own trainer table (dev/builders/unova_trainers.py: the routes' pools,
# and town_maps/unova_teams.json for the story and Gym battles, _b2). Jordan's calls: unova_check/DECISIONS.md "Batch 4".
# Story flags in order: b2_nimbasa_gym_out (the guide at the Gym) -> b2_elesa_coaster (the roller coaster's lady) ->
# gym_trainer_NIMBASA_CITY_1-3 -> b2_bolt_badge -> b2_nimbasa_plasma_battled -> b2_nimbasa_plasma (Hugh) -> b2_got_fly
# (Route 5, Bianca) -> b2_charles (the drawbridge). Side: b2_subway_bosses (you and Rosa / Nate against Ingo and Emmet),
# b2_nimbasa_rival (your picked BW rival's meeting). Batch 4b: Gear Station, the Battle Subway, Anville; 4c: the Musical,
# Big Stadium / Small Court's daily athletes, the roller coaster's switches, the Dropped Item.
# Zones: 62 the city, 63 the Gym, 64 the park, 65 the Center, 79/80 Big Stadium's lobby and stands, 84/85 Small Court's,
# 88/89 and 94/95 houses, 91 / 92 the gates west (Route 5) and east (Route 16), 93 the Battle Institute, 585 the roller
# coaster; 329 Route 5, 330 its trailer; 383 Route 16, 384 the Bridge Gate; 385 Lostlorn Forest, 386 its trailer.
_TEAMS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "unova_teams.json"), encoding="utf-8"))


def _b2(tid, **over):
    """A battle from Black 2's own trainer table (dev/builders/unova_trainers.py writes unova_teams.json)."""
    t = {k: v for k, v in _TEAMS[str(tid)].items() if k != "b2_id"}
    t.update(over)
    return t


def _b2_battle(label, tid, flag, lines, won, done, name=None, **kw):
    """A trainer standing in a room or park who battles when talked to (a Gym's catwalk, the roller coaster)."""
    b = _b2(tid)
    b["name"] = name or b["name"]
    b["dialogue"] = {"player_won": list(won)}
    out = {"text": label, "action": "EVENT", "event": {"lines": list(lines), "battle": b, "flag": flag, "done": list(done)}}
    out.update(kw)
    return out


NIMBASA_ROOMS = {62: "MAIN", 65: "center", 79: "stadium", 80: "stadium_stands", 84: "court", 85: "court_stands",
                 88: "house_w", 89: "house_w_2f", 94: "house_e", 95: "house_e_2f", 93: "institute", 91: "gate_w", 92: "gate_e",
                 64: "park", 63: "gym", 585: "coaster",
                 # batch 4c: the Musical Theater, the five playing fields (reached by the lobbies' warp panels)
                 77: "musical", 81: "field_football", 82: "field_baseball", 83: "field_soccer", 86: "court_tennis",
                 87: "court_basketball",
                 # batch 4b: Gear Station (66), its eight platforms (67-74: the lines in the file's own order, text 76 lines 18-25),
                 # the Subway car (75) and the lines' end station (76)
                 66: "gear", 67: "plat_single", 68: "plat_double", 69: "plat_multi", 70: "plat_wifi", 71: "plat_super_single",
                 72: "plat_super_double", 73: "plat_super_multi", 74: "plat_anville", 75: "car", 76: "subway_stop"}
NIMBASA_AREAS = {329: "UNOVA_ROUTE_5", 383: "UNOVA_ROUTE_16", 490: "JOIN_AVENUE"}
OUTSIDE.update({z: -1 for z in NIMBASA_ROOMS if z != 62})
OUTSIDE.update({384: 383, 330: 329})   # (Route 16's Bridge Gate, Route 5's trailer)


def nimbasa_room(z, people, signs, extra_people=(), scenes=None, title=None, **more):
    """A Nimbasa room or the park: each door leads where the game's own warp does (as Castelia's streets: castelia_room)."""
    g = GEO[str(z)]
    rows, ppl, sg, doors = _place(z, people, signs, extra_people, counters=not g["outdoor"])
    exits, chars = {}, {}
    for d in doors:
        tgt = ("ROOM:" + NIMBASA_ROOMS[d["to"]]) if d["to"] in NIMBASA_ROOMS else NIMBASA_AREAS.get(d["to"])
        if not tgt:
            continue
        ch = chars.get(tgt) or _EXIT_CHARS[len(chars)]
        chars[tgt] = ch
        for k in range(max(1, d["w"])):
            for j in range(max(1, d.get("h", 1))):
                if 0 <= d["x"] + k < len(rows[0]) and 0 <= d["y"] + j < len(rows):
                    rows[d["y"] + j][d["x"] + k] = ch
        exits[ch] = tgt
    _thin(rows, set(exits))
    if not g["outdoor"] and z != 63:
        _no_drops(z, rows, set(exits))
    m = {"theme": "room", "art": ["".join(r) for r in rows], "exits": exits, "buildings": {}, "roofs": _picture(z, g["outdoor"]),
         "people": ppl}
    if sg:
        m["signs"] = sg
    if scenes:
        m["scenes"] = scenes
    if title:
        m["title"] = title
    m.update(_camera(z))
    m.update(more)
    return m


# ---------------------------------------------------------------------------------------------------------- Nimbasa City
def _subway_bosses(who, pic, ids):
    """You and Rosa / Nate (their team by your starter: Snivy, Tepig, Oshawott) against Ingo and Emmet."""
    p = _b2(ids[0])
    partner = {"name": who, "class": "PKMN_TRAINER", "sprite": pic, "team": p["team"], "levels": p["levels"],
               "team_choice": {s: _TEAMS[str(t)]["team"] for s, t in zip(("495", "498", "501"), ids)}}
    return _b2(732, name="Subway Boss Ingo", sprite="b2_ingo.png", rewards={"balls": 4},
               battle_options={"double": True, "partner": partner, "second_trainer": _b2(733, rewards={"balls": 4})},
               dialogue={"player_won": ["Ingo: Bravo! You and your Pokemon make a fine combination!",
                                        "Emmet: I lost, but I had fun! Ride the subway and battle us there next time!"],
                         "player_lost": ["Emmet: Follow the rules and drive safely! All aboard!"]})


PLASMA_HERE = ["b2_bolt_badge", "not:b2_nimbasa_plasma"]            # (Team Plasma outside Big Stadium: after Elesa's badge)
BOSSES_HERE = ["not:b2_subway_bosses"]                              # (Ingo and Emmet outside Gear Station, till you've battled)
NIMBASA_PEOPLE = {
    0: _say("Plasma Grunt", "Plasma Grunt: What are you looking at?", condition=PLASMA_HERE),
    1: _say("Plasma Grunt ", "Plasma Grunt: Move along, kid.", condition=PLASMA_HERE),
    2: _say("Plasma Grunt  ", "Plasma Grunt: We're just standing here. Is that a crime?", condition=PLASMA_HERE),
    4: _say("Plasma Grunt   ", "Plasma Grunt: Trainers sure are unruly these days.", condition=PLASMA_HERE),
    3: _say("{rival_name}", "{rival_name}: These are the creeps! Pokemon thieves, every one of them!", condition=PLASMA_HERE),
    # the Subway Bosses and the Trainer who wants to take them on with you (a girl player: Nate; a boy: Rosa)
    5: [{"text": "Rosa", "action": "EVENT", "_look": "sheet:b2_rosa.png", "condition": BOSSES_HERE + ["world:unova_story:male_player"],
         "event": {"lines": ["Rosa: I came to test my skills on the Battle Subway, and the Subway Bosses are right here!",
                             "Rosa: They'll battle, but only two on two. Will you team up with me? Please?",
                             "Rosa: Thanks! I'm Rosa! Let's be the best partners ever!"],
                   "flag": "b2_subway_bosses", "battle": _subway_bosses("Rosa", "b2_rosa.png", (363, 364, 365))}},
        {"text": "Nate", "action": "EVENT", "_look": "sheet:b2_nate.png", "condition": BOSSES_HERE + ["world:unova_story:female_player"],
         "event": {"lines": ["Nate: I came to test my skills on the Battle Subway, and the Subway Bosses are right here!",
                             "Nate: They'll battle, but only two on two. Will you team up with me?",
                             "Nate: Thanks! The name's Nate! Pokemon-fan teamwork is better than perfect!"],
                   "flag": "b2_subway_bosses", "battle": _subway_bosses("Nate", "b2_nate.png", (360, 361, 362))}}],
    6: _say("Subway Boss Ingo", "Ingo: I am Ingo, a Subway Boss. I usually battle aboard the trains that leave Gear Station.",
            condition=BOSSES_HERE),
    7: _say("Subway Boss Emmet", "Emmet: I'm Emmet. Subway Boss. I love Double Battles! Two Pokemon together!", condition=BOSSES_HERE),
    10: _say("Athlete in the plaza", "Athletes and their Pokemon make a super team! See them play at Big Stadium and Small Court!"),
    11: _say("Singer in the plaza", "Nimbasa City is full of plaaaces for toughening uuup your Pokemon!"),
    12: _say("Nurse in the plaza", "I'd love to go to Anville Town some day. They say the trains go there from Gear Station."),
    13: _say("Man by the avenue", "Every time I walk past Join Avenue, I wonder which new shop has opened."),
    14: _say("Backpacker in the plaza", "Triple Battles and Rotation Battles need three Pokemon. I only have two partners so far!"),
    15: _say("Little girl", "I was good, so I got to come to the amusement park! Pansear came too!"),
    16: _say("Pansear", "Pansear: Raesnap!"),
    17: _say("Boy in the plaza", "I rode the roller coaster and it went zoom, zoom! Just like Quick Attack!"),
    18: _say("Woman in the plaza", "Nimbasa's Gym Leader, Elesa, is a fashion model! I'd love to see her walk the catwalk."),
    19: _say("Woman by the Institute", "A Trainer! The woman of mystery at the Battle Institute tests Trainers' skills...",
             "...over the wireless network, though. Come back when you've beaten the Champion!"),
}
NIMBASA_SIGNS = {1: ["NIMBASA CITY", "Lit by the flash of lightning!"], 2: ["BIG STADIUM", "Baseball, football and soccer"],
                 3: ["SMALL COURT", "Tennis and basketball"], 4: ["BATTLE SUBWAY", "Battle and ride!"],
                 5: ["MUSICAL THEATER", "Props, music, dance, excitement!"],
                 6: ["TRAINER TIPS", "Games are played at set times in Big Stadium and Small Court.",
                     "You might battle your favourite athlete!"],
                 10: ["TRAINER TIPS", "The Musical Theater is always looking for performers!",
                      "Take part again and again for more wonderful Props."],
                 11: ["BATTLE INSTITUTE", "Test your Trainer skills!"]}
NIMBASA_SCENES = [
    # just in from Join Avenue: your picked BW rival (Cheren or Bianca) has come to see the city too (Jordan 11-23: a meeting,
    # no battle; BW's rival met you here)
    {"trigger": {"zone": [44, 58, 48, 62]}, "condition": ["friend:cheren", "not:b2_nimbasa_rival"], "flag": "b2_nimbasa_rival",
     "cast": [{"sheet": "b2_cheren.png", "from": [46, 54], "to": "player",
               "lines": ["Cheren: {player_name}! You made it to Nimbasa too.",
                         "Cheren: Two years ago I passed through here on my own journey. I wanted to be strong, and I didn't know why.",
                         "Cheren: Now I teach at Aspertia. ...Elesa's Gym is in the amusement park. Show her what you've learned."],
               "leave": [46, 40]}]},
    {"trigger": {"zone": [44, 58, 48, 62]}, "condition": ["friend:bianca", "not:b2_nimbasa_rival"], "flag": "b2_nimbasa_rival",
     "cast": [{"sheet": "b2_bianca.png", "from": [46, 54], "to": "player",
               "lines": ["Bianca: {player_name}! Hi hi! Isn't Nimbasa amazing? All the lights!",
                         "Bianca: Two years ago my dad came all the way here to take me home. I'd never seen him so worried!",
                         "Bianca: We talked it over, and he let me keep going. ...Elesa helped, actually. Go say hi at her Gym!"],
               "leave": [46, 40]}]},
    # Hugh and Team Plasma outside Big Stadium (the game's trigger: x 25, rows 21-24), after Elesa's badge
    {"trigger": {"zone": [25, 21, 25, 24]}, "condition": PLASMA_HERE + ["not:b2_nimbasa_plasma_battled"], "flag": "b2_nimbasa_plasma_met",
     "cast": [{"person": "{rival_name}", "face": "l", "stay": True,
               "lines": ["{rival_name}: Hold it! What are you lot up to here?"]},
              {"person": "Plasma Grunt", "face": "r", "stay": True,
               "lines": ["Team Plasma: Nothing. We're just standing here. Why bother us?"]},
              {"person": "{rival_name}", "face": "l", "stay": True,
               "lines": ["{rival_name}: You didn't do anything to me. But I'll never forgive Pokemon thieves like you!"]},
              {"person": "Plasma Grunt", "face": "r", "stay": True,
               "lines": ["Team Plasma: Trainers these days... You think your Pokemon's strength is your own?"]},
              {"person": "{rival_name}", "face": "d", "lines": ["{rival_name}: {player_name}! Cover me!"]}],
     "then": "event:b2_nimbasa_plasma"},
    {"trigger": {"zone": [20, 18, 30, 26]}, "condition": ["b2_nimbasa_plasma_battled", "not:b2_nimbasa_plasma"], "flag": "b2_nimbasa_plasma",
     "cast": [{"person": "Plasma Grunt", "face": "r",
               "lines": ["Team Plasma: We give up! Two kids...",
                         "Team Plasma: Just so you know, Team Plasma is searching for something. When we find it, our secret weapon "
                         "will show its true power!", "Team Plasma: Farewell!"],
               "leave": [0, 22], "gone": True},
              {"person": "{rival_name}", "to": "player",
               "lines": ["{rival_name}: Five years ago, Team Plasma stole my little sister's Purrloin. It was a present for her.",
                         "{rival_name}: I was just a kid. I couldn't do anything... That's why I have to get stronger!",
                         "{rival_name}: Good work, by the way. Here, let me patch your team up.",
                         "{rival_name} fully healed {player_name}'s Pokemon!",
                         "{rival_name}: Keep filling that Pokedex and getting stronger. I'm counting on you!"],
               "heal": True, "leave": [0, 22]}]},
]
NIMBASA_GYM = nimbasa_room(63, {
    4: {"text": "Gym", "action": "GYM", "_look": "sheet:b2_c226.png"},
    1: _gift("Gym guide", ["Welcome to the Nimbasa Gym! A stylish battle and fashion show of Pokemon and Trainers starts now!",
                           "Proceed by beating the Trainers waiting on the catwalk.",
                           "Electric-types don't like Ground-type moves... but watch out: Emolga floats above them!",
                           "Here, take this for now!"], "FRESH_WATER", "b2_clyde_nimbasa",
             ["Elesa uses bright Electric-type attacks. Shine even brighter than her!"]),
    2: _b2_battle("Beauty Nikola", 207, "gym_trainer_NIMBASA_CITY_1",
                  ["Beauty Nikola: Are you beautiful as a Trainer? Surprise me!"], ["Beauty Nikola: You and your Pokemon sparkle!"],
                  ["Ms. Elesa is strong and beautiful. Don't think she's the same as us."]),
    3: _b2_battle("Beauty Fleming", 208, "gym_trainer_NIMBASA_CITY_2",
                  ["Beauty Fleming: Beauty isn't just about looks. Strength is part of it too!"],
                  ["Beauty Fleming: You shine as brightly as Elesa!"], ["Strength is part of beauty, for you and for Elesa."]),
    0: _b2_battle("Beauty Ampere", 209, "gym_trainer_NIMBASA_CITY_3",
                  ["Beauty Ampere: The show's finale! Let's see if you're worthy of Elesa's stage!"],
                  ["Beauty Ampere: A match between you and Elesa this close... I can't wait!"],
                  ["That's a battle I want to see!"], name="Beauty Ampere"),
}, {(18, 57): ["NIMBASA CITY POKEMON GYM", "Leader: Elesa", "The Shining Beauty"],
    (12, 57): ["NIMBASA CITY POKEMON GYM", "Leader: Elesa", "The Shining Beauty"]}, title="Nimbasa Gym")
# The catwalk's lights (11-23, closing 4a: Jordan "Build the lighting"). Black 2's gimmick 1 -> overlay 92 (gym_elec.c):
# the runway is dark; the zone's triggers across it at file rows 54, 39 and 24 (var 0x409b = 0/1/2) each light the next
# stretch, up to its model, "a new section is lit up as you approach each Gym Trainer, until you reach Elesa singing on
# the stage". The entrance and Elesa's stage are lit from the start. "lit": rectangles lit once their flag is set (None:
# always); "flags"/"radius" are the plain dark room's light round you (wider with each section) where "lit" isn't drawn.
_GYM_LIT = [[7, 55, 13, 61, None], [9, 39, 11, 54, "b2_elesa_lit1"], [9, 24, 11, 38, "b2_elesa_lit2"],
            [9, 8, 11, 23, "b2_elesa_lit3"], [1, 0, 20, 7, None]]
NIMBASA_GYM["dark"] = {"flags": ["b2_elesa_lit1", "b2_elesa_lit2", "b2_elesa_lit3"], "radius": [2.5, 3.5, 4.5], "lit": _GYM_LIT}
NIMBASA_GYM["scenes"] = (NIMBASA_GYM.get("scenes") or []) + [
    {"trigger": {"zone": [9, row, 11, row]}, "flag": "b2_elesa_lit%d" % k, "cast": [], "call": ["(Click! A spotlight comes on further down the catwalk.)"]}
    for k, row in ((1, 54), (2, 39), (3, 24))]
_COASTER_WOMAN = _gift("Woman at the back", ["Oh my! Did you come here looking for the Gym Leader?",
                                             "I'm sorry, you just missed her. She's gone back to her Gym!",
                                             "Take this for coming all this way!"], "PARALYZE_HEAL", "b2_elesa_coaster",
                       ["The Gym Leader loves the thrill of this roller coaster."])
_COASTER_ROLAN = _b2_battle("Rich Boy Rolan", 621, "b2_coaster_rolan", ["Rich Boy Rolan: Are you cool on a roller coaster? I'll "
                                                                        "overwhelm you with the speed I learned riding it!"],
                            ["Rich Boy Rolan: Your way of battling... It's elegant!"], ["Faster! Faster! Speed feels great!"])
_COASTER_COLETTE = _b2_battle("Lady Colette", 148, "b2_coaster_colette",
                              ["Lady Colette: Ms. Elesa toughened me up too. I won't give up easily!"],
                              ["Lady Colette: An honour to face a Trainer like you."], ["The ride's nearly at its finale."])
# The cars (11-23, closing 4a: Jordan "Now, before 4b"). Black 2's gimmick 47 -> overlay 102: nine car stops at the platforms'
# edges (0x21f0228: entrance 14,39 and 5,39; middle 22,39; left 16,27 and 16,15; back 41,40 and 49,40; top 34,8 and 22,8)
# and the four switches' routes (0x21f01f8, two settings each; 255 = no car): middle switch (29,33): middle <-> entrance /
# middle <-> left's foot; left switch (13,16): - / left's top <-> back; back switch (46,41): - / back's east <-> top's east;
# top switch (25,9): - / entrance's west <-> top's west. Each switch flips as you step on it (the room's triggers, scripts
# 2-5); each car carries you to its partner stop and you step off onto that platform (an animated scene). The cars' and
# switches' own model positions are the table at 0x21f0268 (the switches at exactly the trigger tiles).
_STOPS = [(14, 39), (22, 39), (16, 27), (16, 15), (41, 40), (49, 40), (34, 8), (22, 8), (5, 39)]
_OFF = {(14, 39): (14, 40), (22, 39): (22, 40), (16, 27): (16, 28), (16, 15): (16, 16), (41, 40): (41, 41), (49, 40): (49, 41),
        (34, 8): (34, 9), (22, 8): (22, 9), (5, 39): (5, 40)}   # (the platform tile you step off onto)
_SWITCHES = [((29, 33), [(1, 0), (1, 2)]), ((13, 16), [None, (4, 3)]), ((46, 41), [None, (6, 5)]), ((25, 9), [None, (8, 7)])]


def _coaster_scenes():
    out = []
    for k, ((sx, sy), states) in enumerate(_SWITCHES):
        out.append({"trigger": {"zone": [sx, sy, sx, sy]}, "every": True, "cast": [],
                    "call": ["{player_name} pressed the switch. The roller coaster's path changed!"],
                    "then": "event:b2_coaster_switch_%d" % k})
        for on, route in enumerate(states):
            if route is None:
                continue
            a, b = _STOPS[route[0]], _STOPS[route[1]]
            cond = ["b2_coaster_sw%d" % k] if on else ["not:b2_coaster_sw%d" % k]
            for frm, to in ((a, b), (b, a)):
                out.append({"trigger": {"zone": [frm[0], frm[1], frm[0], frm[1]]}, "every": True, "condition": cond,
                            "cast": [{"you": [list(to), list(_OFF[to])], "zoom": 0.8}]})
    return out


NIMBASA_COASTER = nimbasa_room(585, {
    2: _COASTER_WOMAN,
    3: _say("Guide at the entrance", "To ride the roller coaster, step into a car. The switches on the platforms change "
                                    "where the cars go!", "Beat a Trainer and you can ride on in their car. Aim for the back!"),
    4: _say("Girl by the cars", "Elesa's amazing! Most Leaders remodel their Gym, but she built a whole new one!"),
    5: _say("Boy by the cars", "In other places, roller coasters are called jet coasters!"),
}, {}, extra_people=[(50, 41, _COASTER_COLETTE), (17, 15, _COASTER_ROLAN)], title="Shining Roller Coaster",
    scenes=_coaster_scenes())
# (Colette and Rolan stand by their cars at 49,38 and 16,13 in Black 2, out on the track: here a step onto their platforms.)
NIMBASA_COASTER["landings"] = [list(_OFF[s]) for s in _STOPS]   # (the platforms reached by the cars, for the map check)
# ---------------------------------------------------------------------------------------------- the park's Ferris wheel
# (11-23, closing 4a's "not done yet") Black 2's Rondez-View Ferris wheel: one trainer a season, by your character (a boy
# meets Persephone / June / Trisha / December, a girl Dirk / Augustin / Andy / January: text 673, their teams a/0/9/1).
# Walk up and they call out; the battle, then you ride together and they talk. A second visit: again, and a second ride.
# The park's person 1 (54, 15) is their spot (its code 162: Black 2's script picks the look). Our words throughout.
FERRIS = [   # (season, player, label, team id, sheet, [intro 1, ride 1, intro 2, ride 2])
    ("SPRING", "male", "Lass Persephone", 47, "b2_c15.png", [
        ["Lass Persephone: Ah... achoo! Spring! ...Hey! You were looking at me! When eyes meet, it's a battle!"],
        ["Persephone: Whaa! I lost?! Fine. Let's ride this rickety old Ferris wheel. First one scared loses!",
         "(The car creaks up into the sky...)", "Persephone: ...Stop looking at me! OK, OK, I'll let you go this time. Next time you're going down!"],
        ["Persephone: Achoo! You again?! Got a crush on me or something? You owe me a rematch!"],
        ["Persephone: Not again... Fine, you win. You're the Feral Liepard of Nimbasa now.",
         "(Round and round the Ferris wheel goes...)", "Persephone: Don't you dare tell anyone I lost! Someday I'll make you cry!"]]),
    ("SUMMER", "male", "Nursery Aide June", 803, "b2_c23.png", [
        ["Nursery Aide June: Phew, it's hot... Oh, are you lost? No? A battle, then? I'm better at caring for Pokemon than battling..."],
        ["June: Your Pokemon are so strong. I can tell you raise them with love.", "June: Let's spend a little longer together. Come on, ride with me!",
         "(The car rises over the park...)", "June: Some Trainers blame us when their Pokemon get a scratch. You're different. Thank you."],
        ["June: Hi again! Do you have time? Let's play a little first. My Pokemon's in great shape today!"],
        ["June: That was fun! I'd love to just play like this and quit my job...", "(The Ferris wheel turns slowly...)",
         "June: Summer's not the best time for this ride, is it? Working with kids is messy, but I love it."]]),
    ("AUTUMN", "male", "Clerk Trisha", 10, "b2_c53.png", [
        ["Clerk Trisha: The wind's turned cold... Oh! Do you want to battle, perhaps?"],
        ["Trisha: That was over in an instant. I'm not very good. Have you ridden this Ferris wheel? Come ride with me!",
         "(The car climbs into the autumn sky...)", "Trisha: I'll be a mum soon. The doctor says to rest, but today I relaxed enough for two. Thanks!"],
        ["Trisha: Why hello again! Shall we battle? Gently, please!"],
        ["Trisha: I can't keep up! Stay a little longer with me.", "(Round goes the wheel...)",
         "Trisha: I hope my child grows up kind, like you. See you again!"]]),
    ("WINTER", "male", "Beauty December", 804, "b2_c303.png", [
        ["Beauty December: Who are you? Did they send a kid to take me back to the manor? Fine! Battle me!"],
        ["December: You just wanted to battle? Then let's ride the Ferris wheel. Hurry!", "(The car sways in the winter wind...)",
         "December: I'm being chased by a certain organization... You don't have to believe me. Let's hope we meet again."],
        ["December: You again? Help me out: they're getting tougher. Battle me!"],
        ["December: You're as good as ever. Come, let's ride. Even they can't reach us up there.", "(The wheel turns...)",
         "December: World peace is kept by something very simple. It's best you don't know more than that."]]),
    ("SPRING", "female", "Dancer Dirk", 138, "b2_c55.png", [
        ["Dancer Dirk: Yawn... A fan of mine? It's my first day off in ages... Well, I guess one battle!"],
        ["Dirk: You rocked the house! Dirk and the Darumaka still have work to do. Let's ride the Ferris wheel!",
         "(The car rises over Nimbasa...)", "Dirk: This just reminds me of a good memory. Thanks for my day off!"],
        ["Dirk: Hey! I have a show later, but I thought you might come by. Battle me first?"],
        ["Dirk: You're tough! Are you aiming to be Champion? ...Let's ride! The view's so mellow.", "(The wheel turns slowly...)",
         "Dirk: Two years ago I had a friend here I could never beat. That's why I started my dance team."]]),
    ("SUMMER", "female", "Clerk Augustin", 805, "b2_c52.png", [
        ["Clerk Augustin: It's sooo hot! A battle or a ride? I don't mind either, but I'm not very tough."],
        ["Augustin: See? Not very good. Work keeps me busy. As thanks, let me treat you to a ride.",
         "(The car creaks upward...)", "Augustin: My company runs this old wheel. It's worn out, and they plan to tear it down someday."],
        ["Augustin: Hey! I was waiting for you. Battle me again, then ride with me? You need two people to ride."],
        ["Augustin: I thought I might lose. That's OK. Shall we ride?", "(The wheel turns...)",
         "Augustin: My parents had their first date on this wheel. If not for it, I wouldn't exist..."]]),
    ("AUTUMN", "female", "Hiker Andy", 136, "b2_c64.png", [
        ["Hiker Andy: My heart falls with every leaf... What, a battle? I accept. Let's get this over with."],
        ["Andy: Every battle reminds me of that summer... Will you listen? Come here with me.",
         "(The car rises into the autumn air...)", "Andy: Sniff... Excuse me. I want to be alone for a moment."],
        ["Andy: Oh... it's you. My heart's still waiting for rescue. Could you spare a moment? A battle first..."],
        ["Andy: I can't concentrate! Why can't I forget that summer? Stay with me a little longer...", "(The wheel turns...)",
         "Andy: Love and breakups are hard. But tell people how you feel. Don't let fear win."]]),
    ("WINTER", "female", "Guitarist January", 806, "b2_c295.png", [
        ["Guitarist January: You! Cold-looking clothes in the middle of winter? That's rock 'n' roll! Let's prove who rocks hardest!"],
        ["January: Way to rock! For that funky battle I'll sing you a song, but not here. Roll on over this way!",
         "(The car sways as she strums...)", "January: A country tune about a lost love. That's it for today. I'll be playing streets all over!"],
        ["January: Hey! It's... no. Excuse me. Would you battle me?"],
        ["January: I knew you rocked. Please listen to my song again!", "(The wheel turns to the music...)",
         "January: I got scouted, but they want me to sing sweet pop and speak politely. Maybe I'll change... Thanks for listening."]]),
]


def _ferris(season, who, label, tid, sheet, words):
    """One trainer's two visits: stages (a battle each), their scenes (they call out, then the ride)."""
    k = "b2_ferris_" + label.split()[-1].lower()
    cond = ["season:" + season, "world:unova_story:%s_player" % who]
    opt = {"text": label, "action": "EVENT", "_look": "sheet:" + sheet, "condition": cond, "event": {
        "stages": [{"flag": k + "_1", "lines": words[0], "battle": _b2(tid, dialogue={"player_won": [words[1][0]]})},
                   {"flag": k + "_2", "requires": [k + "_1", "world:unova_story:not_today:" + k + "_1"], "lines": words[2],
                    "battle": _b2(tid, dialogue={"player_won": [words[3][0]]})}],
        "done": ["Thanks for riding with me!"]}}
    scenes = [{"who": label, "trigger": {"zone": [52, 16, 56, 17]}, "condition": cond + ["not:" + k + "_1"], "flag": k + "_seen1",
               "approach": True, "then": "talk", "after_lines": words[1][1:]},
              {"who": label, "trigger": {"zone": [52, 16, 56, 17]},
               "condition": cond + [k + "_1", "world:unova_story:not_today:" + k + "_1", "not:" + k + "_2"],
               "flag": k + "_seen2", "approach": True, "then": "talk", "after_lines": words[3][1:]}]
    return opt, scenes


FERRIS_PEOPLE, FERRIS_SCENES = [], []
for _f in FERRIS:
    _o, _s = _ferris(*_f)
    FERRIS_PEOPLE.append(_o)
    FERRIS_SCENES += _s
# the Dropped Item (park person 11, 23, 23): a lost Xtransceiver; it rings, and "???" asks you to keep it till they can come.
# The owner (Yancy for a boy, Curtis for a girl) meets you at the Ferris wheel after the Champion: post-game batch.
DROPPED_ITEM = {"text": "Something dropped", "action": "EVENT", "flag_condition": "not b2_dropped_item", "_look": "sheet:b2_item_ball.png",
                "no_tag": True, "event": {"scene": "xtransceiver", "caller": "???", "flag": "b2_dropped_item", "call": [
                    "(Someone's dropped an Xtransceiver here... and it's ringing! You pick it up.)",
                    "???: Hello? Oh! You found my Xtransceiver? Thank goodness!",
                    "???: I'm so sorry, I'm swamped at work and can't come for it. Could you hold on to it for me?",
                    "???: I'll call you on it now and then. ...Thank you! Talk soon!"]}}

NIMBASA_PARK = nimbasa_room(64, {
    0: _ball("Poke Ball by the rides", "PARALYZE_HEAL", "b2_park_parlyz", name="a Paralyze Heal"),
    1: FERRIS_PEOPLE,
    11: DROPPED_ITEM,
    12: [_say("Gym guide outside", "Oh, are you a challenger? I'm sorry, the Gym Leader is out right now...",
              "She should be in the roller coaster building by the park's entrance.", condition=["not:b2_elesa_coaster"])],
    2: _say("Woman by the Gym", "It's a shining, sparkling, bright fashion show!"),
    3: _say("Boy by the rides", "I hear a Clown's make-up has a teardrop mark."),
    4: _say("Girl by the rides", "A roller coaster and a Ferris wheel! Which should I ride first?!"),
    5: _say("Boy on a date", "Ah ah ah! Wh-what do I talk about on my first date..."),
    6: _say("Girl on a date", "Even at the amusement park, he just plays guitar... He loves music from the bottom of his heart!"),
    7: _say("Boy by the bench", "What's that? Uh, I dunno. Audino?"),
    8: _say("Woman by the bench", "A famous TV star filmed here! Between takes the star was on the Xtransceiver the whole time!"),
    9: _say("Audino", "Audino: Chuuu!"),
    10: _say("Clown", "Uuugh!"),
    13: _say("Girl by the coaster", "The best part of a roller coaster is screaming your heart out!"),
}, {1: ["NIMBASA CITY POKEMON GYM", "Leader: Elesa", "The Shining Beauty"],
    2: ["THE SHINING ROLLER COASTER", "Former Nimbasa City Pokemon Gym"]},
    hidden={"44,11": "REVIVE"}, title="Amusement Park",
    scenes=FERRIS_SCENES + [{"who": "Gym guide outside", "trigger": {"zone": [70, 11, 72, 13]}, "condition": ["not:b2_nimbasa_gym_out"],
             "flag": "b2_nimbasa_gym_out", "approach": True,
             "lines": ["Oh, are you a challenger? I'm sorry, the Gym Leader is out right now...",
                       "She should be in the roller coaster building by the park's entrance."]},
            {"who": "Gym guide outside", "trigger": {"zone": [70, 11, 72, 11]}, "condition": ["not:b2_elesa_coaster"], "every": True,   # (row 11
             #  only: the door (71, 10) is reached only past the guide at (71, 11) - Kanto's push-trap scan, 11-29)
             "lines": ["The Gym Leader is out right now. Try the roller coaster building!"], "push": [0, 1]}])
NIMBASA_PARK["rooms_note"] = "the park is a separate map (zone 64), as Castelia's streets"

# ------------------------------------------------------------------------------------------ Gear Station, the Battle Subway
# (batch 4b, 11-23; Jordan: "all lines", "Lv 50, as Black 2", "walk into the car"). Zone 66 is the round hall: eight stairways
# down to the lines' platforms (67-74, in the file's own order of text 76: Single, Double, Multi, Wi-Fi, Super Single, Super
# Double, Super Multi, Anville), its way out up the stairs (16, 37) to Nimbasa. On each platform the Depot Agent (n0, script
# 10333) boards you; the train is the car room (75): the next Trainer walks in from the next car (a scene for each walking
# look: Black 2's own class -> overworld table, overlay 12), and the battle follows. After seven, the line's end station (76).
# All of it runs in src/world/battle_subway.py from assets/b2_subway.json (dev/builders/unova_subway.py). The Wi-Fi Train is
# a link feature: its platform says so. The Brown Line (74) runs to Anville Town.
_SUBWAY_JSON = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "assets", "b2_subway.json")
SUBWAY = json.load(open(_SUBWAY_JSON, encoding="utf-8"))
SUBWAY_LINES = {67: "single", 68: "double", 69: "multi", 71: "super_single", 72: "super_double", 73: "super_multi"}
_LINE_NAME = {"single": "Single Train", "double": "Double Train", "multi": "Multi Train", "super_single": "Super Single Train",
              "super_double": "Super Double Train", "super_multi": "Super Multi Train"}


# The Brown Line's ride (11-23, closing 4b): the train cut from Black 2's own Anville picture (dev/builders/unova_trains.py),
# pulling out of Gear Station's platform and into Anville's station, and back. Tiles of 16 pixels on half-size pictures.
_R = "tiles/unova_rides/"
BROWN_LINE_OUT = {"legs": [
    {"picture": _R + "platform.png", "sprite": _R + "train_h.png", "from": [21, 11], "to": [42, 11], "camera": [24, 9], "frames": 150},
    {"picture": _R + "anville.png", "sprite": _R + "train_v.png", "from": [24.5, 82], "to": [24.5, 63], "frames": 170}]}
BROWN_LINE_BACK = {"legs": [
    {"picture": _R + "anville.png", "sprite": _R + "train_v.png", "from": [24.5, 63], "to": [24.5, 82], "frames": 150},
    {"picture": _R + "platform.png", "sprite": _R + "train_h.png", "from": [42, 11], "to": [21, 11], "camera": [24, 9], "frames": 170}]}


def _platform(z):
    line = SUBWAY_LINES.get(z)
    if line:
        agent = {"text": "Depot Agent", "action": "EVENT", "event": {"world": "battle_subway", "board": line}}
        title = "Platform: " + _LINE_NAME[line]
    elif z == 70:
        agent = _say("Depot Agent", "This is the platform for Wi-Fi Trains. They run on link play with Trainers far away.",
                     "That train isn't running here. The other lines are all open!")
        title = "Platform: Wi-Fi Train"
    else:   # (the Brown Line: no battles, the local train out to Anville Town)
        agent = {"text": "Depot Agent", "action": "EVENT", "event": {
            "lines": ["Depot Agent: This is the platform for the train to Anville Town. It's a local train: no battles aboard!",
                      "All aboard! ...The train rattles out of Nimbasa and across the countryside, all the way to Anville Town."],
            "travel": "ANVILLE_TOWN", "land": [None, 21, 52], "ride": BROWN_LINE_OUT}}
        title = "Platform: Anville Town"
    ppl = {0: agent, 1: _say("Rail fan", "I come to watch the trains leave. Each line's car is different!"),
           2: _say("Rail fan's friend", "Seven Trainers ride each train. Beat them all and the line goes on and on!")}
    if z == 74:
        ppl = {0: agent, 1: _say("Rail fan", "The Brown Line doesn't battle. It's a quiet local train out to Anville Town.")}
    m = nimbasa_room(z, ppl, {(6, 15): ["It's a subway map of the Unova region.", "Eight lines run from Gear Station."]},
                     title=title)
    m["barred"] = PLATFORM_TRAIN
    return m


# (the train waiting on a platform's track: Black 2's own car, cut into tiles by dev/builders/unova_trains.py)
_TRAIN_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "assets", "dungeon", "characters", "b2_train")
PLATFORM_TRAIN = [{"tiles": [[13 + int(f.split("_c")[1][:-4]), 8 + int(f[1:f.index("_")])]], "look": "img:b2_train/" + f,
                   "lines": ["The train waits at the platform, its doors open."]}
                  for f in sorted(os.listdir(_TRAIN_DIR)) if f.endswith(".png")]


def _car_scenes():
    """The car: whoever's next walks in from the next car's door and challenges you (one scene per walking look)."""
    looks = sorted({t["walk"] for t in SUBWAY["trainers"].values() if t.get("walk")} | {"b2_c207.png", "b2_c107.png"})
    return [{"trigger": "enter", "every": True, "condition": ["world:battle_subway:foe:" + w],
             "cast": [{"sheet": w, "from": [15, 4], "to": "player", "lines": ["(The door to the next car slides open...)"],
                       "then": "event:b2_subway_fight", "stay": True}]} for w in looks]


GEAR = nimbasa_room(66, {
    0: _say("Man by the map", "You can take the Battle Subway from Gear Station!"),
    1: _say("Depot Agent", "The Battle Subway is where Trainers come to see who's strongest!"),
    2: {"text": "Depot Agent by the stairs", "action": "EVENT",
        "event": {"lines": ["The Battle Subway has seven lines in all! At first you can ride the Single, Double and Multi Trains.",
                            "Beat a Subway Boss and that line's Super train opens. Those Trainers are really tough!"]}},
    3: _say("Interviewer", "Hi, hi! I'm asking Trainers what they say before a battle, and how they feel when they win!",
            "...You'd rather keep it a secret? That's fine! Good luck on the Subway!"),
    4: _say("Ace Trainer", "I lost on the 20th Trainer again... One more and I'd have met the Subway Boss!"),
}, {}, extra_people=[(12, 28, {"text": "Exchange: items", "action": "BP_SHOP", "shop": "b2w2_items", "color": "GOLD"}),
                     (21, 28, {"text": "Exchange: TMs", "action": "BP_SHOP", "shop": "b2w2_tms", "color": "GOLD"})],
    title="Gear Station")
for _x in range(14, 18):   # (the stairs up to Nimbasa: the file's warp 8 goes "back where you came from")
    GEAR["art"][37] = GEAR["art"][37][:_x] + "z" + GEAR["art"][37][_x + 1:]
GEAR["exits"]["z"] = "ROOM:MAIN"   # (a letter of its own: nimbasa_room gives "v", "^"... to the platforms' stairways)
CAR = nimbasa_room(75, {}, {}, scenes=_car_scenes(), title="Battle Subway train")   # (empty, as Black 2: each Trainer walks in)
SUBWAY_STOP = nimbasa_room(76, {
    0: {"text": "Depot Agent", "action": "EVENT", "event": {"world": "battle_subway", "stop": True}},
    1: {"text": "Depot Agent ", "action": "EVENT", "event": {"world": "battle_subway", "stop": True}},
    2: _say("Trainer resting", "I'm taking a little rest here. These Trainers are tough!",
            "I wonder how far I'll get with my skills."),
}, {}, title="Battle Subway station")
CAR["landings"] = [[8, 4]]              # (no door: the train's own ride puts you aboard and takes you off: battle_subway.py CAR)
SUBWAY_STOP["landings"] = [[20, 12]]    # (the lines' end: off the train here, battle_subway.py STOP_AT)
SUBWAY_ROOMS = {"gear": GEAR, "car": CAR, "subway_stop": SUBWAY_STOP}
SUBWAY_ROOMS.update({NIMBASA_ROOMS[z]: _platform(z) for z in range(67, 75)})

# -------------------------------------------------------------------------------------------------------------- Anville Town
# (batch 4b, 11-23) Zone 418 (a map of its own, matrix 128), its houses 419-421. Reached only by the Brown Line from Gear
# Station (the platform's Depot Agent; here the station's agent, n2, takes you back). Black 2's people by their own n:
# the girl who lost her Pansage (it rode the wrong train: the Depot Agent outside Nimbasa's Musical Theater has it), the
# Worker on the bridge (the turntable's car of the day: src/world/anville.py), the weekend crowd and its three traders
# (Saturday / Sunday, not on the Hyperspeed Train's days), the flautist, and the lost-and-found Depot Agent's house (421).
OUTSIDE.update({419: 418, 420: 418, 421: 418})
NIMBASA_PANSAGE = {"text": "Depot Agent by the theater", "action": "EVENT", "condition": ["not:b2_pansage_back"], "event": {
    "stages": [{"flag": "b2_pansage_back", "requires": ["b2_pansage_asked"],
                "lines": ["Depot Agent: This Pansage got off a train all on its own. It keeps looking towards the Brown Line...",
                          "A girl in Anville Town lost her Pansage? Then this must be it! Please take it home to her!",
                          "(You take the Pansage with you, to bring it back to Anville Town.)"]}],
    "then": {"lines": ["Depot Agent: A Pansage got off a train here all by itself. I wonder who it belongs to..."]}}}
_WEEKEND = ["world:anville:weekend"]
ANVILLE_PEOPLE = {
    0: {"text": "Girl on the platform", "action": "EVENT", "event": {"stages": [
        {"flag": "b2_pansage_asked", "lines": ["Oh, Pansage... where could you be?",
                                                "We went to the amusement park in Nimbasa and saw a musical. But on the way home, "
                                                "Pansage got on a different train!", "I wonder where it is now..."]},
        {"flag": "b2_pansage_reward", "requires": ["b2_pansage_back"],
         "lines": ["Oh! Pansage! You found it! Thank you so, so much. This isn't much, but please take it."],
         "gift_item": {"BRIGHT_POWDER": 1}}],
        "then": {"lines": ["My silly Pansage... A man with green hair told me Pansage's dream is to be a railroad conductor!",
                           "But... can he really talk with Pokemon?"]}}},
    15: _say("Pansage", "Pansage: Ook!", condition=["b2_pansage_reward"]),
    1: {"text": "Worker on the bridge", "action": "EVENT", "event": {"world": "anville", "turntable": True,
                                                                     "lines": ["Oh, are you curious about that train too?"]}},
    2: {"text": "Depot Agent", "action": "EVENT", "event": {
        "lines": ["Depot Agent: A train to Nimbasa City is leaving shortly. All aboard!",
                  "...The train rolls back across the plains and into Gear Station."],
        "travel": "NIMBASA_CITY", "land": ["plat_anville", 11, 14], "ride": BROWN_LINE_BACK}},
    3: _say("Rich Boy", "This is a quiet town! Relax and stay for a while."),
    4: {"text": "Traveller with a pack", "action": "EVENT", "condition": _WEEKEND, "event": {
        "world": "anville", "trade": "REVIVE", "lines": ["Ah... I'm in trouble. I got so caught up in my trip, I ran out of Escape Ropes."]}},
    5: {"text": "Collector", "action": "EVENT", "condition": _WEEKEND + ["world:anville:item:PP_UP"], "event": {
        "world": "anville", "trade": "PP_UP", "lines": ["I collect Star Pieces! You, over there! Let's do business."]}},
    6: {"text": "Lady by the tracks", "action": "EVENT", "condition": _WEEKEND, "event": {
        "world": "anville", "trade": "FULL_RESTORE", "lines": ["With that face, I bet you have something I want. Poke Balls!"]}},
    7: _say("Depot Agent on the bridge", "A lot of train cars come to rest here.", "If there are lots of people, I feel like the trains are happy!"),
    8: _say("Hiker", "It's so lively on weekends! Me? I came to watch the trains.", condition=_WEEKEND),
    9: _say("Woman", "You can trade all sorts of items here. It was surprisingly fun when I tried!", condition=_WEEKEND),
    10: _say("Man with a camera", "I wanted a picture from exactly this angle!", condition=_WEEKEND),
    11: _say("Boy by the fence", "The thing that turns the trains round is called a turntable!"),
    12: _say("Little boy", "Trains are so cooool! My mom brought me, but now she's off taking pictures somewhere.", condition=_WEEKEND),
    13: _say("Man", "On weekends, loads of people come to watch the trains. Do you trade items too?", condition=_WEEKEND),
    14: _say("Girl", "If there are lots of people, I think the trains are happy!", condition=_WEEKEND),
    16: _say("Flautist", "(A beautiful tune is spreading throughout the town...)"),
}
ANVILLE_SIGNS = {(20, 47): ["ANVILLE TOWN", "Rolling Out the Steel Rails"], (33, 37): ["It's a subway map of the Unova region."]}
ANVILLE = town(
    418, ANVILLE_PEOPLE, ANVILLE_SIGNS, {419: ("house", "house_n"), 420: ("house", "house_w"), 421: ("house", "lost_found")},
    rooms={
        "house_n": room(419, {0: _say("Woman by the window", "Maybe it's the design... trains run so fast and still feel so comfortable.",
                                      "Every part working together. Simple, but so beautiful!"),
                              1: _say("Man at the table", "Isn't it amazing? Just riding a train, you can see so many kinds of scenery."),
                              2: _say("Nursery Aide", "Everyone in this town loves trains!")},
                        {}, (40, 37)),
        "house_w": room(420, {0: _say("Man by the shelf", "On weekends, item collectors gather here. They'll trade you for different items."),
                              1: _say("Boy", "Everyone sure loves trains!"),
                              2: _say("Old man", "One day I'll take the Subway Bosses Ingo and Emmet down!")},
                        {}, (35, 47)),
        "lost_found": room(421, {0: {"text": "Depot Agent", "action": "EVENT", "event": {"world": "anville", "lost_found": True}}},
                           {}, (44, 47)),
    },
    title="Anville Town")
ANVILLE["landings"] = [[21, 52]]   # (the station: in and out by the Brown Line only)


# ---------------------------------------------------------------------------- batch 4c: Big Stadium and Small Court
# (11-24, Jordan's batch 4 call "as Black 2") Each lobby's warp panel (9, 8) leads onto the day's field (src/world/
# nimbasa_sports.py: the sport by weekday, the game hours by the real clock); each field's panel leads back. Both are
# step-on scenes, as Black 2 picks the field by the day: the fields have no fixed door to a lobby. During a game the
# ushers stand before the panel and the stands fill with cheering fans; in practice the athletes battle once a day,
# their teams by your badges, and after the League three visitors a day stand on one arena's field (b2_sports.json,
# dev/builders/unova_sports.py). Black 2's people flags: 655 = shown during a game, 666 = shown in practice.
_SPORTS = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))), "assets", "b2_sports.json"), encoding="utf-8"))


def _sp(arena, sport):
    return "world:nimbasa_sports:sport:%s:%s" % (arena, sport)


def _game(arena):
    return "world:nimbasa_sports:game:" + arena


def _practice(arena):
    return "world:nimbasa_sports:open:" + arena


def _pad_scene(xy, ev_key):
    return {"trigger": {"zone": [xy[0], xy[1], xy[0], xy[1]]}, "every": True, "cast": [],
            "call": ["(The warp panel hums...)"], "then": "event:" + ev_key}


_BIG = ("football", "baseball", "soccer")
_SMALL = ("tennis", "basketball")
_STADIUM_ATHLETE_LOOK = {"football": "b2_c59.png", "baseball": "b2_c57.png", "soccer": "b2_c58.png"}
_COURT_ATHLETE_LOOK = {"tennis": "b2_c60.png", "basketball": "b2_c133.png"}
_PLAYER = {"football": "Football player", "baseball": "Infielder", "soccer": "Striker", "tennis": "Smasher",
           "basketball": "Hoopster"}
_COPY = {"football": "a quarterback's throw", "baseball": "a pitcher's throw", "soccer": "a goalkeeper's throw"}
STADIUM = nimbasa_room(79, {
    0: [_say("Receptionist", "There's a %s game on in Big Stadium right now!" % s, condition=[_sp("stadium", s), _game("stadium")])
        for s in _BIG] + [_say("Receptionist", "The %s players are practising in Big Stadium now. You can go and watch!" % s,
                               "Step on the warp panel to go out onto the field.", condition=[_sp("stadium", s), _practice("stadium")])
                          for s in _BIG],
    1: _say("Boy in the lobby", "Kids really look up to athletes, you know."),
    3: _say("Man in the lobby", "I raise the same Pokemon as my favourite athlete!"),
    4: [_say("Kid by the panel", "When I throw a Poke Ball, I copy %s!" % _COPY[s], condition=[_sp("stadium", s), _practice("stadium")])
        for s in _BIG],
    2: [_say("%s with a sore hand" % _PLAYER[s], "Ha ha! I'm a %s! I hurt my hand, so no autographs today. Sorry!"
             % _PLAYER[s].lower().replace("football player", "football player"),
             "What does the signature on your Trainer Card look like?", _look="sheet:" + _STADIUM_ATHLETE_LOOK[s],
             condition=[_sp("stadium", s), _practice("stadium")]) for s in _BIG],
    5: _say("Usher", "I'm sorry. You can't go onto the field while a game is on.", condition=[_game("stadium")]),
    6: _say("Usher ", "I'm sorry. You can't go onto the field while a game is on.", condition=[_game("stadium")]),
    7: _say("Usher  ", "I'm sorry. You can't go onto the field while a game is on.", condition=[_game("stadium")]),
}, {}, title="Big Stadium", scenes=[dict(_pad_scene((9, 8), "b2_field_stadium"), condition=[_practice("stadium")])])
STADIUM_STANDS = nimbasa_room(80, {
    0: _say("Woman in the stands", "Athletes look so cool in the middle of a game!"),
    2: _say("Man in the stands", "You can tell how good these players are just from watching them practise."),
    3: _say("Girl in the stands", "On the field they play for real!"),
    7: _say("Boy in the stands", "I want to be good at sports AND Pokemon battles!", condition=[_game("stadium")]),
    1: _say("Fan in the stands", "One ball can make people and Pokemon smile. Sports are wonderful!", condition=[_game("stadium")]),
    5: _say("Cheering fan", "Eeee! Look this waaay!", condition=[_game("stadium")]),
    4: _say("Cheering fan ", "There! Turn like that!", condition=[_game("stadium")]),
    6: _say("Dizzy fan", "Watching the ball go left and right makes me woozy...", condition=[_game("stadium")]),
}, {}, title="Big Stadium Stands")
COURT = nimbasa_room(84, {
    7: [_say("Receptionist ", "There's a %s match on in Small Court right now!" % s, condition=[_sp("court", s), _game("court")])
        for s in _SMALL] + [_say("Receptionist ", "The %s players are practising in Small Court now. Come and watch!" % s,
                                 "Step on the warp panel to go out onto the court.", condition=[_sp("court", s), _practice("court")])
                            for s in _SMALL],
    0: _say("Fan by the court", "We love sports. Games are great, but we enjoy watching practices too!", condition=[_practice("court")]),
    1: _say("Fan  by the court", "New kinds of basketball and tennis, made by people and Pokemon together!", condition=[_practice("court")]),
    2: _say("Man by the wall", "Talk to the athletes during a practice, and they might challenge you to a battle!"),
    3: [_say("%s by the panel" % _PLAYER[s], "The top %ss are waiting on the court with their Pokemon!" % _PLAYER[s].lower(),
             _look="sheet:" + _COURT_ATHLETE_LOOK[s], condition=[_sp("court", s), _practice("court")]) for s in _SMALL],
    4: _say("Usher   ", "I'm sorry. You can't go onto the court while a game is on.", condition=[_game("court")]),
    5: _say("Usher    ", "I'm sorry. You can't go onto the court while a game is on.", condition=[_game("court")]),
    6: _say("Usher     ", "I'm sorry. You can't go onto the court while a game is on.", condition=[_game("court")]),
}, {}, title="Small Court", scenes=[dict(_pad_scene((9, 8), "b2_field_court"), condition=[_practice("court")])])
COURT_STANDS = nimbasa_room(85, {
    2: _say("Man at the back", "I watch them practise quietly. I trust the athletes!"),
    7: _say("Kid in the stands", "Wooow! Someday I want to play on that court!"),
    0: _say("Fan  in the stands", "We love watching games, and practices too!", condition=[_game("court")]),
    1: _say("Fan   in the stands", "New styles of sport, made by people and Pokemon... Maybe they're the future!", condition=[_game("court")]),
    3: _say("Coach in the stands", "Hey! There! No! No, no! Yes, yes! That's it! Why don't they listen to me?!", condition=[_game("court")]),
    4: _say("Player in the stands", "Hmm-hmm! I'll copy that play in my next game.", condition=[_game("court")]),
    5: _say("Muscle fan", "Did you see that? What a muscle move! Good hustle!", condition=[_game("court")]),
    6: _say("Excited fan", "This could be the game of a lifetime! I might see history made!", condition=[_game("court")]),
}, {}, title="Small Court Stands")

# The fields: the athletes (Black 2's own, by tier), the spare spots for the post-game visitors, the other players and
# their Pokemon (lines in our words, after the zones' text 91-97). Each field's warp panel leads back to its lobby.
_FIELD_TALK = {
    81: {15: ("Coach on the field", "Players who score and players who help them... Picking the roles is the key to a team!"),
         16: ("Football player", "Football's a fun sport. It's split into offence and defence."),
         14: ("Football player ", "Those eyes... It's like he's charging straight at me!"),
         13: ("Football player  ", "The helmet and pads weigh about 15 pounds!"),
         12: ("Football player   ", "I built these muscles tackling Pokemon! Nothing can move me!"),
         11: ("Football player    ", "OK! I'll defend to the end with moves like Protect and Detect!"),
         17: ("Football player     ", "My favourite moves? Hmm... Tackle and Take Down!"),
         18: ("Football player      ", "Reading the other side's attack and picking your next move... Battles and football share that thrill!"),
         19: ("Football player       ", "Why is football fun? First, just watch a game without worrying about the rules!"),
         20: ("Football player        ", "I'll guard my team with my whole body!"),
         22: ("Quarterback", "In football the quarterback picks the plan and carries it out. Kind of like a Pokemon Trainer!"),
         21: ("Football player         ", "You have to learn every single formation by heart!"),
         9: ("Football player at the end", "The ball's oval and hard to throw. But once you get the hang of it, it flies!"),
         8: ("Secret weapon", "I'm the team's secret weapon! So secret I've never played in a game..."),
         10: ("Football player running", "Yoo-hoo! Pass me the ball!"),
         28: ("Owner on the field", "Bodies crashing into bodies! Go, go, go! I'm the team's owner. That's what I like to see!"),
         29: ("Pansage", "Pansage: Ook!"), 30: ("Pansear", "Pansear: Ookiii!"), 31: ("Panpour", "Panpour: Ook! Ook!")},
    82: {13: ("Infielder", "To get good at something, you do it again, day after day after day."),
         12: ("Infielder ", "When I was a kid, I played catch with my Pokemon!"),
         7: ("Infielder  ", "Growing up isn't bad. Forgetting how it felt to be a kid is."),
         8: ("Infielder   ", "I've got baseball and I've got Pokemon. How lucky am I!"),
         9: ("Infielder    ", "If you never swing, you never hit. You won't fail... but you won't win either."),
         10: ("Infielder     ", "I give it everything, every time. That's all I know how to do!"),
         16: ("Infielder      ", "What I'm proudest of? My bat!"),
         17: ("Herdier", "Herdier: Bwoof!")},
    83: {0: None},
    86: {8: ("Smasher", "Pokemon tennis is wonderful! You're never alone out there: your Pokemon is always with you!"),
         9: ("Smasher ", "Tennis is rackets and balls. Nothing deep about it."),
         10: ("Ball boy", "I'm a ball boy who collects tennis balls. You're a Trainer who collects Pokemon!"),
         11: ("Ball boy ", "To be ball boys, we have to practise!"),
         14: ("Lillipup", "Lillipup: Woowoof!"), 15: ("Lillipup ", "Lillipup: Yap!")},
    87: {8: ("Hoopster", "A game can end in the blink of an eye. What matters is how hard you prepare!"),
         9: ("Hoopster ", "I'm not playing basketball because I'm tall. Maybe I grew tall because I wanted to play so much!"),
         12: ("Scraggy", "Scraggy: Aaagy!")},
}
_FIELD_TALK[83] = {
    0: ("Goalkeeper", "Everyone makes mistakes. But a keeper can't, because a keeper can't score to make up for it.",
        "With Pokemon, the others on your team and their Trainer can cover for you!"),
    1: ("Striker", "A Striker and a teammate understand each other with one look. Same as a Pokemon and its Trainer!"),
    2: ("Striker ", "Really strong Trainers do everything they can, every time!"),
    3: ("Striker  ", "Soccer is beautiful and fun! So are Pokemon!"),
    4: ("Striker   ", "Pokemon soccer... Poccer? No? Hmm, I'll keep thinking."),
    5: ("Striker    ", "Pass the ball to a teammate, then move fast to get it back!"),
    21: ("Striker running", "Run! Run! Just think about running!"),
    24: ("Patrat", "Patrat: Squeeskwaa!"), 25: ("Patrat ", "Patrat: Meep!")}


def _field_room(z):
    f = _SPORTS["fields"][str(z)]
    arena = f["arena"]
    people = {}
    for a in f["athletes"]:
        key = a["key"]
        people[a["n"]] = {"text": key + ("" if not a["second"] else " "), "action": "EVENT",
                          "condition": ["world:nimbasa_sports:athlete:" + key],
                          "event": {"world": "nimbasa_sports", "athlete": key}}
    pad = None
    geo = GEO[str(z)]
    for p in geo["people"]:
        if p["code"] in (163, 164, 165):   # (Black 2's spare spots: the script dresses them as the day's visitors)
            slot = p["code"] - 163
            people[p["n"]] = [{"text": v["battle"]["name"] + " " * (1 + list(FIELD_NAMES).index(z)), "action": "EVENT",
                               "_look": "sheet:" + v["walk"],
                               "condition": ["world:nimbasa_sports:visitor:%s:%d:%d" % (arena, slot, v["id"])],
                               "event": {"world": "nimbasa_sports", "visitor": v["id"]}}
                              for v in _SPORTS["visitors"] if v["slot"] == slot]
    for n, said in _FIELD_TALK.get(z, {}).items():
        if said:
            people[n] = _say(said[0], *said[1:])
    m = nimbasa_room(z, people, {}, title=FIELD_NAMES[z])
    for d in geo["doors"]:   # (its warp panel: a step-on scene back to the lobby, not a door)
        pad = (d["x"], d["y"])
    ch = m["art"][pad[1]][pad[0]]
    m["art"][pad[1]] = m["art"][pad[1]][:pad[0]] + "." + m["art"][pad[1]][pad[0] + 1:]
    m["exits"].pop(ch, None)
    m["scenes"] = [_pad_scene(pad, "b2_field_leave_" + arena)]
    m["landings"] = [[pad[0], pad[1] - 1]]   # (reached by the lobby's panel: nimbasa_sports puts you here)
    return m


FIELD_NAMES = {81: "Big Stadium: Football", 82: "Big Stadium: Baseball", 83: "Big Stadium: Soccer",
               86: "Small Court: Tennis", 87: "Small Court: Basketball"}
FIELD_ROOMS = {"field_football": _field_room(81), "field_baseball": _field_room(82), "field_soccer": _field_room(83),
               "court_tennis": _field_room(86), "court_basketball": _field_room(87)}

# ------------------------------------------------------------------------------------- batch 4c: the Musical Theater
# (11-24, Jordan: "a simple show game"; Dress Up snaps each Prop to its spot, the show asks math for the spotlight, the
# fans come about 20 shows sooner than Black 2's 120, the Toy Cake after the first show: unova_check/DECISIONS.md)
# Zone 77: the owner greets you on your first visit and hands over the Prop Case a superstar left behind two years ago
# (zone 606's lines: its props are the Top Hat, Blue Barrettes, Square Glasses, Maraca, Umber Belt and Tie). The middle
# receptionist starts a Musical (src/states/musical.py); after a show your fans wait in the lobby, each with a Prop
# (Black 2's ten fan spots, flags 622-626 / 661-665). src/world/musical.py keeps the Prop Case and the counts.
_FANS = [1, 4, 5, 2, 3, 18, 17, 19, 20, 21]   # (the file's fan spots in the order they fill)
MUSICAL = nimbasa_room(77, dict({
    0: {"text": "Musical receptionist", "action": "EVENT", "event": {"world": "musical", "join": True}},
    15: _say("Receptionist at the photos", "You can hang the photo from a Musical on the wall behind me!",
             "The photo up there now is from the last show."),
    16: _say("Receptionist for link shows", "This counter is for Musicals with friends far away.",
             "It runs on link play, so it isn't open here. The middle counter's shows are always open!"),
    11: {"text": "Theater owner", "action": "EVENT", "event": {"world": "musical", "owner": True}},
    7: {"text": "Rival stylist", "action": "EVENT", "event": {"world": "musical", "rival": True}},
    8: _say("Maid in the lobby", "In Dress Up, matching the show is everything!",
            "Match it well and the audience falls for you. If you're going on stage, you have to stand out!"),
    6: _say("Socialite in the lobby", "Every Prop has its own image: cool, cute, elegant or quirky.",
            "Think about the look you want before you play Dress Up."),
    14: _say("Gentleman by the stairs", "I'm not bragging, but we're rather rich. And rich people love the Musical!",
             "Even for a man like me, the Pokemon Musical is the best entertainment there is!"),
    12: _say("Little girl in the theater", "When there are cute Pokemon on stage, I can't look away!"),
    13: _say("Pokefan in the lobby", "Your Pokemon are wonderful! I always watch them. Keep entertaining us!"),
    10: _say("Man by the posters", "Long ago, people performed in this theater. One day a Pokemon wandered on stage and copied the actors.",
             "Everyone loved it! And so the Pokemon Musical was born."),
    9: {"text": "Woman by the posters", "action": "EVENT", "event": {
        "lines": ["Do well in the Musical and people become your fans. They give you Props!",
                  "I don't have any Props, so here's this instead!"],
        "gift_item": {"TM277": 1}, "flag": "b2_musical_tm49",
        "done": ["Echoed Voice gets stronger every turn it's used in a row. Keep at the Musical, and keep using Echoed Voice!"]}},
    22: _say("Lady in the lobby", "It's such a treat when Trainers dress up their Pokemon this charmingly."),
    23: _say("Usher by the seats", "The seats are through here... but I think you belong on the stage!"),
    24: _say("Man by the posters ", "Props plus music plus dance! It's a moving spectacle!"),
}, **{}) | {n: {"text": "Fan %d" % (k + 1), "action": "EVENT", "condition": ["world:musical:fan:%d" % k],
                "event": {"world": "musical", "fan": k}} for k, n in enumerate(_FANS)},
    {12: ["MUSICAL PHOTOS", "Photos of the Pokemon Musical hang here."], 14: ["MUSICAL THEATER", "Props + music + dance = a moving spectacle!"]},
    title="Musical Theater",
    scenes=[{"trigger": "enter", "condition": ["not:b2_prop_case"], "flag": "b2_prop_case",
             "cast": [{"sheet": "b2_c44.png", "from": [16, 15], "to": "player", "leave": [16, 15], "lines": [
                 "Owner: Hello! How do you do? I'm the owner of this theater!",
                 "Ooh! You have quite an aura. Like a superstar who drew crowds here two years ago...",
                 "That superstar left this Prop Case behind. If they come back, we'll return it in a trice.",
                 "Until then, I see a worthy successor in you! Here, take it. Props to you!",
                 "{player_name} received the Prop Case! The Top Hat, Blue Barrettes, Square Glasses, a Maraca, the Umber Belt "
                 "and a Tie are inside.",
                 "In the Musical we dress Pokemon up in Props and they dance on stage. Talk to the receptionist to join!"],
                 "then": "event:b2_prop_case"}]}])
MUSICAL["title"] = "Musical Theater"


NIMBASA = town(
    62, NIMBASA_PEOPLE, NIMBASA_SIGNS,
    {65: ("center", "center"), 79: ("house", "stadium"), 84: ("house", "court"), 88: ("house", "house_w"),
     94: ("house", "house_e"), 93: ("house", "institute"), 91: ("gate", "gate_w"), 92: ("gate", "gate_e"), 66: ("house", "gear"),
     77: ("house", "musical")},
    rooms={
        "center": nimbasa_room(65, {
            0: {"text": "Pokémon Center", "action": "HEAL"}, 3: {"text": "Shop", "action": "SHOP"},
            5: _say("Clerk ", "Welcome! The counter on the left sells everyday items."),
            4: _say("Clerk  ", "Specialty Poke Balls are over here!"),
            7: {"text": "Mr. Medal", "action": "EVENT", "event": {"medal_rally": True}},
            10: _gift("Gentleman by the counter", ["Ha ha! Check the dust clouds in caves: they're chock-full of Shards!",
                                                    "I've a pile of them. I'll share!"], "RED_SHARD", "b2_nimbasa_shards",
                      ["Somewhere in Driftveil City an artisan teaches moves in exchange for Shards!"], count=10),
            8: _say("Girl with Minccino", "My beauteous Minccino! I met it on Route 5. It'll be a hit in the Musical!"),
            9: _say("Minccino", "Minccino: Chulululucha!"),
            1: _say("Man by the door", "Nimbasa never sleeps! The lights stay on all night."),
            2: _say("Woman by the door", "My Pokemon and I came for the Musical. We practise every day!"),
            6: _say("Boy by the sofa", "The Battle Subway's trains run from Gear Station. Seven Trainers in a row!"),
            11: _say("Trainer at the PC", "I keep my best Pokemon in a Box, ready for the Subway."),
        }, {}),
        "stadium": STADIUM, "stadium_stands": STADIUM_STANDS, "court": COURT, "court_stands": COURT_STANDS,
        "musical": MUSICAL, **FIELD_ROOMS,
        "house_w": nimbasa_room(88, {
            0: _say("Man in the house", "With a friend, wireless battles can use the Wonder Launcher rule: items in battle!"),
            1: _say("Woman in the house", "Wonder Launcher points build up as you battle. Spend them on items!"),
            2: _say("Old man in the house", "Nimbasa's glitz was nice a few years ago. Now it's too much. Maybe I'll move to the country."),
            3: _say("Woman by the window", "Some people whose Pokemon Team Plasma stole still haven't got them back."),
            4: _say("Man by the window", "I hear former Team Plasma members returned the Pokemon they took from one man. Is that enough?"),
        }, {}, title="House"),
        "house_w_2f": nimbasa_room(89, {
            0: _say("Woman upstairs", "A game starts at the same time every day in Big Stadium!"),
            1: _say("Girl upstairs", "Small Court has basketball and tennis!"),
            2: {"text": "Socialite upstairs", "action": "EVENT", "flag_condition": "not b2_soothe_bell",
                "event": {"lines": ["Oh my! Your Pokemon seems to like you very much! That makes me want to give you this!"],
                          "gift_item": {"SOOTHE_BELL": 1}, "flag": "b2_soothe_bell",
                          "requires": ["lead_friend:200"],
                          "fail": ["Oh? Your Pokemon's feelings toward you seem... neutral.",
                                   "Win its friendship, and I'll give you something nice!"]}},
        }, {}, title="Upstairs"),
        "house_e": nimbasa_room(94, {
            0: _say("Man in the house", "A Shiny Krokorok! Those colours blew my mind!"),
            1: _say("Girl in the house", "Pokemon that glitter when they come out of the grass are called Shiny Pokemon!"),
            2: _say("Psychic in the house", "Nuha nuha nuhaha!"),
        }, {}, title="House"),
        "house_e_2f": nimbasa_room(95, {
            0: _gift("Ace Trainer upstairs", ["If I compared Nimbasa's glow to something, it'd be the sun! It inspires me. Take this!"],
                     "SUN_STONE", "b2_nimbasa_sun_stone", ["A Sun Stone makes some Pokemon evolve. Petilil, for one!"]),
            1: _say("Girl upstairs", "I gave my Cottonee a Sun Stone as a present!"),
            2: _say("Man upstairs", "Pokemon evolve in all sorts of ways. Love them and you'll stay close, whatever they look like."),
        }, {}, title="Upstairs"),
        "institute": nimbasa_room(93, {
            0: _say("Woman of mystery", "Welcome to the Battle Institute. Our Battle Tests are taken over the wireless network.",
                    "...Our network doesn't reach this far. Perhaps another time."),
            1: _say("Girl in the Institute", "The Battle Test... The woman of mystery shows you the ropes. Keep your Pokemon from fainting!"),
        }, {}, title="Battle Institute"),
        "gate_w": nimbasa_room(91, {
            0: _say("Man at the board", "There are performers gathering on Route 5!"),
            1: _say("Ranger in the gate", "I wonder if the news on the board is just someone's mutterings..."),
        }, {1: ["ROUTE 5  -  NIMBASA CITY"]}, title="Nimbasa Gate"),
        "gate_e": nimbasa_room(92, {
            0: _gift("Infielder in the gate", ["Let's get to training! Give your Pokemon this and get them into shape!"],
                     "MACHO_BRACE", "b2_macho_brace",
                     ["A Macho Brace slows its holder down, but it grows stronger! A bit tricky, but that's how it goes!"]),
            1: _say("Woman in the gate", "Two years ago, a Zoroark hid its lair in Lostlorn Forest on Route 16."),
            2: _say("Man at the board", "This way leads to Route 16 and Marvelous Bridge!"),
        }, {1: ["ROUTE 16  -  NIMBASA CITY"]}, title="Nimbasa Gate"),
        "park": NIMBASA_PARK, "gym": NIMBASA_GYM, "coaster": NIMBASA_COASTER, **SUBWAY_ROOMS,
    },
    hidden={"18,49": "THUNDER_STONE"},
    extra_people=[(50, 19, NIMBASA_PANSAGE)],
    edges={"v": ("JOIN_AVENUE", [(x, 63) for x in range(45, 48)]), "q": ("ROOM:park", [(52, y) for y in range(44, 49)])},
    scenes=NIMBASA_SCENES,
)
NIMBASA["edge_to"] = {"45,63": [12, 5], "46,63": [13, 5], "47,63": [14, 5]}   # (Join Avenue's north end: its own 7-tile road)
JOIN_AVENUE["edge_to"] = {"%d,5" % x: [45 if x < 13 else 46 if x == 13 else 47, 63] for x in range(10, 17)}
for _r in ("stadium_stands", "court_stands"):
    NIMBASA["rooms"][_r]["title"] = NIMBASA["rooms"][_r].get("title") or "Stands"

# --------------------------------------------------------------------------------------------------------------- Route 16
# Zone 383: Nimbasa's east gate to the Bridge Gate (Marvelous Bridge: shut till the Hall of Fame, a broken lift: Rotom's
# prank) and north into Lostlorn Forest. A small tree (Cut) by the Heal Ball, a boulder (Strength) by Blossom and TM66.
ROUTE_16 = route(
    383, {9: _ball("Poke Ball past the boulder", "TM247", "b2_r16_tm66", name="TM247 Payback"),
          10: _ball("Poke Ball in the grove", "HEAL_BALL", "b2_r16_heal_ball", name="a Heal Ball")},
    {1: ["ROUTE 16"], 2: ["MARVELOUS BRIDGE", "Truly marvelous! And also a bridge!"]},
    exits={"<": ("NIMBASA_CITY", [(6, y) for y in range(21, 24)]), "^": ("LOSTLORN_FOREST", [(35, 0), (36, 0)])},
    trainers={2: "Backers Stu & Art", 4: "Cyclist Krissa", 5: "Cyclist Hector", 6: "Backpacker Blossom",
              7: "Backpacker Ivan", 8: "Depot Agent Hank"},
    hidden={"44,4": "TINY_MUSHROOM"},
    rooms={"bridge_gate": room(384, {0: _say("Woman in the gate", "What? The lift's broken? Oh no!"),
                                     1: {"text": "Roughneck by the machine", "action": "EVENT", "flag_condition": "not b2_bridge_gate_water",
                                         "event": {"lines": ["Awesome! This vending machine gave me an extra drink, for free!",
                                                             "I'll share my spoils with you, or I'll burst with joy!"],
                                                   "gift_item": {"FRESH_WATER": 1}, "flag": "b2_bridge_gate_water",
                                                   "done": ["If I keep getting extra drinks, I'll be rich!"]}},
                                     2: _say("Man with an umbrella", "That lift wasn't broken. A Rotom was playing a prank!",
                                             "Rotom can get inside electrical appliances!")},
                           {}, (55, 15), exits_extra={263: ("^", "MARVELOUS_BRIDGE")},
                           scenes=[{"who": "Woman in the gate", "trigger": {"zone": [19, 4, 21, 4]}, "condition": ["not:beat_unova_champion"],
                                    "every": True, "lines": ["The lift up to Marvelous Bridge isn't working..."], "push": [0, 1]}])},
    inside={"55,15": "bridge_gate"},
)
# (Black 2's people 0 and 1: the small tree at 26, 9; the boulder, its model 2 x 2 over the walls at 34-35, 20-21, the way into
#  the fenced middle: Blossom, TM66. Its person stands at 34, 23, below it.)
for _y, _x, _c in ((9, 26, "2"), (21, 34, "b"), (21, 35, "b"), (20, 34, "."), (20, 35, ".")):
    ROUTE_16["art"][_y] = ROUTE_16["art"][_y][:_x] + _c + ROUTE_16["art"][_y][_x + 1:]
ROUTE_16["rooms"]["bridge_gate"]["title"] = "Bridge Gate"
ROUTE_16["gated_exits"] = {"MARVELOUS_BRIDGE": ["beat_unova_champion"]}   # (the lift's scene turns you back till the Hall of Fame:
#  for the reach checks, which read a map's ways out but not its scenes; Main's inbox clean-main-unova-reach-gated-exits)
ROUTE_16["art"][15] = ROUTE_16["art"][15][:55] + "D" + ROUTE_16["art"][15][56:]   # (the Bridge Gate's door)

# -------------------------------------------------------------------------------------------------------- Lostlorn Forest
# Zone 385: the forest Zoroark hid with illusions two years ago. Breeder Galen battles again each visit; the Rangers give
# Berries; the odd Backpacker gives TM030 Snarl and runs off as a Zoroark. Its Hidden Grotto (record 2) at the north-east.
# Veteran Murphy, the Rare Candy and the Grass Gem are past the waterfall (Surf, Waterfall: the river's walk codes 0x3F / 0x40,
# read since 11-23). The Grass Gem (hidden at 19, 33): on main since 7eab28af (cleanup clean-main-unova-gen5-gems), placed 11-23.
LOSTLORN = route(
    385, {4: _ball("Poke Ball in the stump", "ULTRA_BALL", "b2_lostlorn_ultra", name="an Ultra Ball"),
          5: _ball("Poke Ball in the dark grass", "RARE_CANDY", "b2_lostlorn_candy", name="a Rare Candy"),   # (above the falls: Surf, Waterfall)
          6: _ball("Poke Ball by the north stump", "NET_BALL", "b2_lostlorn_net", name="a Net Ball"),
          7: {"text": "Odd Backpacker", "action": "EVENT", "flag_condition": "not b2_lostlorn_snarl",
              "event": {"lines": ["Hi, Trainer! I'm a traveller. Do you know a Pokemon called Zoroark?",
                                  "They say one settled here two years ago, and changed how the forest looked with its illusions.",
                                  "Every rumour has a kernel of truth. Here, a small present.",
                                  "{player_name} received TM030 Snarl!", "...Growwwf!", "The Backpacker turned into a Zoroark and ran off!"],
                        "gift_item": {"TM030": 1}, "flag": "b2_lostlorn_snarl"}}},
    {},
    exits={"v": ("UNOVA_ROUTE_16", [(12, 52), (13, 52)])},
    trainers={0: "Pokemon Breeder Galen", 1: "Pokemon Ranger Serenity", 2: "Pokemon Ranger Forrest", 3: "Veteran Murphy"},
    hidden={"6,24": "LEAF_STONE", "19,33": "GRASS_GEM"},
    rooms={"grotto": grotto_room(2, (22, 9))},
    inside={"22,9": "grotto"},
)
LOSTLORN["art"][9] = LOSTLORN["art"][9][:22] + "D" + LOSTLORN["art"][9][23:]

# ---------------------------------------------------------------------------------------------------------------- Route 5
# Zone 329: from Nimbasa's west gate to the Driftveil Drawbridge. Bianca catches up with HM02 Fly and shows you the route's
# Hidden Grotto (record 1: its first visit always a Minccino with Skill Link, as Black 2's script sets it). Performers
# crowd the west end: Motorcyclist Charles blocks the drawbridge (Rotation in Black 2, Triple in White 2: a double battle
# here, Jordan 11-19). Your picked BW rival battles you before the bridge (BW's Route 5 battle: area on_enter_event).
ROUTE5_CROWD = ["not:b2_charles"]
ROUTE_5 = route(
    329, {18: _ball("Poke Ball on the ledge", "SUPER_REPEL", "b2_r5_super_repel", name="a Super Repel"),
          19: _ball("Poke Ball behind the fence", "HYPER_POTION", "b2_r5_hyper_potion", name="a Hyper Potion"),
          0: _say("Ranger by the gate", "Pokemon Rangers patrol here. Route 5 is always lively: performers love it!"),
          2: {"text": "Musician Preston", "action": "EVENT", "event": {"stages": [   # (fixed 11-24: Black 2's person 2, missed in 4a)
              {"ready": ["not:b2_prop_case"], "lines": ["Musician Preston: Hum fiercely! My battle song!... Huh? You don't have a "
                                                        "Prop Case? Then I won't battle you!"]},
              {"ready": ["b2_prop_case"], "flag": "b2_preston",
               "lines": ["Musician Preston: Hum fiercely! My battle song! Battle fiercely, my Pokemon!"],
               "battle": _b2(256, dialogue={"player_won": ["Preston: In battling you, I came to understand... You're the best!"]})},
              {"ready": ["b2_preston"], "world": "musical", "give_prop": 84, "flag": "b2_preston_guitar",
               "lines": ["Preston: You've got a Prop Case! Then this Electric Guitar is yours. Take it to the Musical Theater!",
                         "Cooler than cool!"]}],
              "then": {"lines": ["Preston: Cooler than cool! Rock the Musical with that guitar!"]}}},
          20: _say("Girl watching", "Look at all the performers! I want to be in a show too!"),
          21: {"text": "Berry seller", "action": "EVENT", "event": {"world": "b2_errands", "berry_bunch": {"key": "b2_r5_berry_bunch"}}},
          22: _say("Clown by the trailer", "Smile! A sad face makes a bad show!"),
          23: _say("Girl by the trailer", "The Maid in the trailer is always hungry for new ingredients."),
          8: [{"text": "Motorcyclist Charles", "action": "EVENT", "condition": ROUTE5_CROWD + ["unova_version:" + _v], "event": {
              "lines": ["I'm a heartbreaker... My name... Charles.",
                        "I mastered a new style of battling to win a girl's heart. Hey, Trainer! Battle me!"],
              "flag": "b2_charles", "battle": _b2(_tid, dialogue={"player_won": ["Charles: You've got a good attitude! I'm always "
                                                                                   "at full throttle... Fine. The bridge is yours."]})}}
              for _v, _tid in (("BLACK_2", 339), ("WHITE_2", 340))],
          9: _say("Ace Trainer in the crowd", "That Motorcyclist won't let anyone across the drawbridge! Can you help?",
                  condition=ROUTE5_CROWD),
          **{n: _say(f"Performer {n}", "What a crowd! Nobody can get past to the drawbridge.", condition=ROUTE5_CROWD)
             for n in range(10, 18)}},
    {1: ["ROUTE 5", "Nimbasa City - Driftveil Drawbridge"], 3: ["TRAINER TIPS", "Hidden Grottoes look like a big shadow under "
                                                                   "the trees. Step in and see what's inside!"],
     2: ["DRIFTVEIL DRAWBRIDGE", "Ahead: Driftveil City"]},
    exits={">": ("NIMBASA_CITY", [(57, y) for y in range(21, 24)]), "<": ("DRIFTVEIL_DRAWBRIDGE", [(9, y) for y in range(15, 18)])},
    trainers={1: "Baker Jenn", 3: "Dancer Brian", 4: "Backers Ava & Aya", 6: "Artist Horton", 7: "Pokemon Ranger Lois"},
    hidden={"36,19": "HYPER_POTION"},
    rooms={"trailer": room(330, {0: {"text": "Maid in the trailer", "action": "EVENT", "event": {
               "world": "b2_errands", "maid_food": True}}},
                           {}, (45, 18)),
           "grotto": grotto_room(1, (53, 8))},
    inside={"45,18": "trailer", "53,8": "grotto"},
    scenes=[{"trigger": {"zone": [52, 21, 52, 25]}, "condition": ["not:b2_got_fly"], "flag": "b2_r5_bianca",
             "cast": [{"sheet": "b2_bianca.png", "from": [57, 22], "to": "player",
                       "lines": ["Bianca: {player_name}! Wait! Congratulations on the Bolt Badge!",
                                 "Bianca: Professor Juniper asked me to give you this. It's HM02 Fly!",
                                 "{player_name} received HM02 Fly!",
                                 "Bianca: With Fly you can zip back to any town you've been to. Use it with Pidove or Sigilyph!",
                                 "Bianca: ...Huh? Do you hear that? Rustling, over by the trees... Come on!"],
                       "then": "event:b2_fly", "path": [[53, 10]], "stay": True},
                      {"as": 0, "lines": ["Bianca: See that big shadow under the trees? It's a Hidden Grotto!",
                                          "Bianca: Sometimes there's a Pokemon inside with a rare Ability, or an item. They come back after a while!",
                                          "Bianca: This one has a Minccino in it, I think! I'll leave it to you. Bye-bye!"],
                       "leave": [57, 22]}],
             "then": "event:b2_r5_grotto_minccino"}],
)
ROUTE_5["art"][8] = ROUTE_5["art"][8][:53] + "D" + ROUTE_5["art"][8][54:]
ROUTE_5["rooms"]["trailer"]["title"] = "Trailer"
ROUTE_5["art"][18] = ROUTE_5["art"][18][:45] + "D" + ROUTE_5["art"][18][46:]   # (the trailer's door)

# ======================================================================================================== batch 5a (11-24)
# The Driftveil Drawbridge (253), Driftveil City (96) and its rooms: the Gym's entrance (98) and cavern (97), the Center
# (99), the Chateau (100: the Red Shard tutor; floors 543 / 544), Grand Hotel (101: 545 / 546), Luxury Suites (102:
# 547 / 548), Continental Hotel (103: 549 / 550), the former Plasma base (104: Rood, Zorua), the Market (105), the gate
# south to the PWT (106: batch 5b). Jordan's calls: unova_check/DECISIONS.md "Batch 5 calls". Story flags in order:
# b2_drift_arrival (the Grunt and the ex-Plasma, Hugh) -> b2_rood_battled -> b2_rood_talk (Hugh in the base; Zorua) ->
# gym_trainer_DRIFTVEIL_CITY_* -> b2_quake_badge -> b2_drift_clay_out (Clay and Hugh: the PWT).
DRIFT_TOWN_DOORS = {d["warp"]: (d["x"], d["y"]) for d in GEO["96"]["doors"]}


def drift_room(z, people, signs, extra_people=(), scenes=None, title=None, lift=None, stairs=None, **more):
    """A Driftveil room: each way back to the city comes out at the city's own door it pairs with (the Market's four);
    lift: [[label, room, x, y], ...] read from the lobby's two lift signs (scripts 10419-10426); stairs: {zone: "ROOM:x"}."""
    g = GEO[str(z)]
    sg_lines = dict(signs)
    lift_tiles = [s for s in g["signs"] if 10419 <= s["script"] <= 10426] if lift else []
    for s in lift_tiles:
        sg_lines[(s["x"], s["y"])] = ["The lift."]
    rows, ppl, sg, doors = _place(z, people, sg_lines, extra_people, counters=not g["outdoor"])
    exits, chars = {}, {}
    for d in doors:
        if d["to"] == 96:
            tgt = "OUT:%d,%d" % DRIFT_TOWN_DOORS[d["to_warp"]]
        else:
            tgt = (stairs or {}).get(d["to"])
        if not tgt:
            continue
        ch = chars.get(tgt) or _EXIT_CHARS[len(chars)]
        chars[tgt] = ch
        for k in range(max(1, d["w"])):
            for j in range(max(1, d.get("h", 1))):
                if 0 <= d["x"] + k < len(rows[0]) and 0 <= d["y"] + j < len(rows):
                    rows[d["y"] + j][d["x"] + k] = ch
        exits[ch] = tgt
    _thin(rows, set(exits))
    _no_drops(z, rows, set(exits))
    m = {"theme": "room", "art": ["".join(r) for r in rows], "exits": exits, "buildings": {}, "roofs": _picture(z, False),
         "people": ppl}
    if sg:
        m["signs"] = sg
    if scenes:
        m["scenes"] = scenes
    if lift:
        m["sign_events"] = {"%d,%d" % (s["x"], s["y"]): {"text": "Lift", "action": "EVENT", "event": {"lift": lift}} for s in lift_tiles}
        if not exits:   # (an upper floor: you step out of the lift)
            m["landings"] = [[f[2], f[3]] for f in lift if f[1] == title_room(z)]
    if title:
        m["title"] = title
    m.update(_camera(z))
    m.update(more)
    return m


_DRIFT_ROOM = {98: "gym_lobby", 97: "gym", 99: "center", 100: "chateau", 543: "chateau_2", 544: "chateau_25",
               101: "grand", 545: "grand_2", 546: "grand_19", 102: "luxury", 547: "luxury_2", 548: "luxury_23",
               103: "continental", 549: "continental_2", 550: "continental_25", 104: "rood", 105: "market", 106: "pwt_gate"}


def title_room(z):
    return _DRIFT_ROOM.get(z)


CHATEAU_LIFT = [["1F", "chateau", 7, 3], ["2F", "chateau_2", 3, 3], ["25F", "chateau_25", 3, 3]]
GRAND_LIFT = [["1F", "grand", 7, 3], ["2F", "grand_2", 3, 3], ["19F", "grand_19", 3, 3]]
LUXURY_LIFT = [["1F", "luxury", 7, 3], ["2F", "luxury_2", 3, 3], ["23F", "luxury_23", 3, 3]]
CONTINENTAL_LIFT = [["1F", "continental", 7, 3], ["2F", "continental_2", 3, 3], ["25F", "continental_25", 3, 3]]
_RECEPTION = "Welcome to the %s! We're fully booked, I'm afraid, but please make yourself at home in the lobby."
# Driftveil's shard tutor (Black 2: 15 moves for Red Shards; Jordan's rule: a tutor's move, once paid, stays yours)
DRIFT_TUTOR = {"text": "Move Tutor", "action": "EVENT", "event": {
    "lines": ["I'm a Move Tutor, and I love Red Shards! Bring me some and I'll teach your Pokemon a move."],
    "tutor": {"choices": ["COVET", "BUG-BITE", "DRILL-RUN", "BOUNCE", "SIGNAL-BEAM", "IRON-HEAD", "SUPER-FANG", "UPROAR",
                          "SEED-BOMB", "DUAL-CHOP", "LOW-KICK", "GUNK-SHOT", "FIRE-PUNCH", "THUNDER-PUNCH", "ICE-PUNCH"],
              "costs": {m: {"RED_SHARD": n} for m, n in (
                  ("COVET", 2), ("BUG-BITE", 2), ("DRILL-RUN", 4), ("BOUNCE", 4), ("SIGNAL-BEAM", 4), ("IRON-HEAD", 4),
                  ("SUPER-FANG", 6), ("UPROAR", 6), ("SEED-BOMB", 6), ("DUAL-CHOP", 6), ("LOW-KICK", 8), ("GUNK-SHOT", 8),
                  ("FIRE-PUNCH", 10), ("THUNDER-PUNCH", 10), ("ICE-PUNCH", 10))}},
    "cancel": ["Come back with more Red Shards!"]}}
_RECOMMEND = ["Hey, Trainer! The move I recommend today is Bug Bite: it eats the target's Berry and uses it for itself!",
              "Hey, Trainer! Today's pick is Covet: hit the target and take its held item!",
              "Hey, Trainer! Today it's Super Fang: it halves the target's HP, however tough it is!",
              "Hey, Trainer! Today, Low Kick: the heavier the target, the harder it hits!",
              "Hey, Trainer! Today, Uproar: three turns of damage, and nobody can fall asleep!"]
DRIFT_ROOMS = {
    "center": drift_room(99, {
        0: {"text": "Pokémon Center", "action": "HEAL"}, 2: {"text": "Shop", "action": "SHOP"},
        4: _say("Clerk ", "The counter on the left sells everyday items."), 3: _say("Clerk  ", "Specialty Poke Balls are over here!"),
        7: {"text": "Mr. Medal", "action": "EVENT", "event": {"medal_rally": True}},
        1: _say("Man by the counter", "Hotels line Driftveil now. I guess Charles the heartbreaker isn't the big attraction any more..."),
        5: _gift("Girl upstairs", ["Have you tried this kind of Poke Ball? My Pokemon love me because I caught them in these!"],
                 "LUXURY_BALL", "b2_drift_luxury", ["Pokemon caught in a Luxury Ball warm up to you faster!"], count=3),
        8: _say("Trainer by the PC", "I store the Pokemon I'm not using in a Box. Keeps my team fresh!"),
        9: _say("Woman by the window", "Driftveil's market sells things you can't buy anywhere else in Unova."),
        6: _say("Boy by the sofa", "The drawbridge goes up and down for the ships. When it's up, it looks like a Charizard!"),
        10: _say("Man by the stairs", "I came all the way here for the World Tournament. Strong Trainers from everywhere!"),
    }, {}, title="Pokémon Center"),
    "chateau": drift_room(100, {
        0: _say("Receptionist", _RECEPTION % "Driftveil Chateau Hotel"),
        1: DRIFT_TUTOR,
        2: [_say("Man with a tip", line, condition=["weekday:" + day]) for day, line in
            zip(("mon", "tue", "wed", "thu", "fri", "sat", "sun"), _RECOMMEND + _RECOMMEND[:2])],
    }, {}, lift=CHATEAU_LIFT, title="Chateau Hotel"),
    "chateau_2": drift_room(543, {
        2: _say("Boy watching TV", "Sometimes you learn about moves and items from TV shows!"),
        0: _say("Girl on the sofa", "Some Pokemon evolve when you trade them! Why, though?!"),
        1: _say("Patrat", "Patrat: Queak, queak!"),
        3: _say("Man by the window", "Watch stronger people battle and you might learn something."),
    }, {}, lift=CHATEAU_LIFT, title="Chateau Hotel 2F"),
    "chateau_25": drift_room(544, {
        0: _gift("Gentleman on 25F", ["I'll give this to you! An Air Balloon!"], "AIR_BALLOON", "b2_drift_air_balloon",
                 ["A Pokemon holding an Air Balloon floats! Ground-type moves miss it until it's hit. I'm a balloon man!"]),
        1: _say("Boy on 25F", "Balloon! Balloon! My hobby is the minigames on my Xtransceiver!"),
    }, {}, lift=CHATEAU_LIFT, title="Chateau Hotel 25F"),
    "grand": drift_room(101, {
        1: _say("Receptionist ", _RECEPTION % "Grand Hotel Driftveil"),
        0: {"text": "Old man in the lobby", "action": "EVENT", "event": {
            "lines": ["Ho ha! You have a Pokedex! How many Pokemon have you seen? Seventy or more, and I've something for you!"],
            "requires": ["seen_at_least:70"], "fail": ["Not seventy yet? Come back when you've seen more!"],
            "gift_item": {"SHELL_BELL": 1}, "flag": "b2_drift_shell_bell",
            "done": ["A Pokemon holding a Shell Bell gets back a little HP whenever it deals damage."]}},
        3: _say("Scientist in the lobby", "Battling Pokemon stronger than yours earns more Exp. Points!"),
        2: _say("Girl in the lobby", "I read it in Pokemon Pal: you can check a move's details while you pick it in battle!"),
    }, {}, lift=GRAND_LIFT, title="Grand Hotel Driftveil"),
    "grand_2": drift_room(545, {
        0: _say("Lady on 2F", "I gave my Pokemon a nickname and an item to hold. Take good care of it, all right?"),
        1: _say("Boy on 2F", "We can trade Pokemon over the wireless, even far apart!"),
        2: _say("Kid on 2F", "He's trading the moment he arrives somewhere new... Children make friends so easily."),
    }, {}, lift=GRAND_LIFT, title="Grand Hotel 2F"),
    "grand_19": drift_room(546, {
        0: _say("Lady on 19F", "We stay the same by always changing. Pokemon evolve, but their Natures don't change."),
        1: _say("Man on 19F", "I remember Driftveil as a shabby old port. Look at it now!"),
        2: _gift("Axew", ["Axew: Roooar!", "Oh! The Axew has something in its mouth..."], "HABAN_BERRY", "b2_drift_haban",
                 ["Axew: Roooar!"]),
    }, {}, lift=GRAND_LIFT, title="Grand Hotel 19F"),
    "luxury": drift_room(102, {
        1: _say("Receptionist  ", _RECEPTION % "Driftveil Luxury Suites"),
        0: {"text": "Lady who loves moves", "action": "EVENT", "event": {"world": "unova_story", "move_lady": True}},
        2: _say("Gentleman in the lobby", "Different Pokemon can learn different moves. That's what makes it fun!"),
    }, {}, lift=LUXURY_LIFT, title="Driftveil Luxury Suites"),
    "luxury_2": drift_room(547, {
        1: _say("Woman on 2F", "Getting to know someone brings joy and sorrow. Jokes get old when you hear them every day."),
        2: _say("Man on 2F", "Elesa is so busy, being Nimbasa's Gym Leader and a model!"),
        0: _say("Old man on 2F", "Three years ago Team Plasma talked me into setting my Pokemon free. Now I stay in hotels... I'm lonely."),
    }, {}, lift=LUXURY_LIFT, title="Luxury Suites 2F"),
    "luxury_23": drift_room(548, {
        0: _say("Guest on 23F", "Stunfisk! Panpour! My precious Pokemon! Relax today!"),
        2: _say("Panpour", "Panpour: Papur-pur!"), 1: _say("Stunfisk", "Stunfisk: Stun!"),
        3: _gift("Waiter on 23F", ["An unexpected guest! This is a gift for such a person."], "EVERSTONE", "b2_drift_everstone",
                 ["Whatever my guests order, I serve them the same way. My father taught me that. He was a Trainer."]),
    }, {}, lift=LUXURY_LIFT, title="Luxury Suites 23F"),
    "continental": drift_room(103, {
        0: _say("Receptionist   ", _RECEPTION % "Driftveil Continental Hotel"),
        1: _say("Woman in the lobby", "My guilty pleasure? The newest films from Pokestar Studios!"),
        2: _say("Old man in the lobby", "Driftveil's changed so much, I thought I'd been tricked!"),
        3: _say("Worker in the lobby", "I'm going to watch the Pokemon World Tournament! It's at the south end of town."),
        4: _say("Pokefan in the lobby", "Even if your Pokemon's item is taken in a Trainer battle, you get it back after. Don't worry!"),
    }, {}, lift=CONTINENTAL_LIFT, title="Driftveil Continental Hotel"),
    "continental_2": drift_room(549, {
        0: _say("Lady on 2F", "Did your mother work at a Pokemon Center? You look just like a receptionist I know."),
        1: _say("Garchomp... no, Gible", "Gible: Garcs! Garcs!"),
        3: _say("Boy on 2F", "When things change I miss how they were, and when they don't I get bored. I'm complicated."),
        2: _say("Girl on 2F", "The Pokemon in the next room... I feel like it's glaring at me."),
    }, {}, lift=CONTINENTAL_LIFT, title="Continental Hotel 2F"),
    "continental_25": drift_room(550, {
        0: _gift("Veteran on 25F", ["Trainer... If my Pokemon were with me, I'd challenge you. Take this instead."], "BIG_ROOT",
                 "b2_drift_big_root", ["A Big Root! A Pokemon holding it drains more HP. Perfect for my Pokemon's favourite move..."]),
    }, {}, lift=CONTINENTAL_LIFT, title="Continental Hotel 25F"),
    "market": drift_room(105, {
        3: {"text": "Herb seller", "action": "EVENT", "event": {
            "lines": ["Medicinal herbs, imported from another region! They work wonders, though Pokemon find them a bit bitter."],
            "stock": ["HEAL_POWDER", "ENERGY_POWDER", "ENERGY_ROOT", "REVIVAL_HERB"]}},
        1: {"text": "Milk seller", "action": "EVENT", "event": {
            "lines": ["Welcome! This is straight from the farm! Moomoo Milk, $500 a bottle."], "stock": ["MOOMOO_MILK"]}},
        9: {"text": "Incense seller", "action": "EVENT", "event": {
            "lines": ["I used to be in Team Plasma. Now I sell incense. Many kinds!"],
            "stock": ["ODD_INCENSE", "SEA_INCENSE", "ROSE_INCENSE", "WAVE_INCENSE", "ROCK_INCENSE", "PURE_INCENSE", "LUCK_INCENSE",
                      "LAX_INCENSE", "FULL_INCENSE"]}},
        4: {"text": "Man in sunglasses", "action": "EVENT", "event": {
            "lines": ["You! Glad you came! You want something good? Show me a Pokemon at Lv. 30 or more!"],
            "requires": ["world:unova_story:party_level:30"], "fail": ["Oh! You, not so strong yet! Train your Pokemon and come back!"],
            "gift_item": {"EXPERT_BELT": 1}, "flag": "b2_drift_expert_belt",
            "done": ["You! An Expert Belt boosts super-effective moves a little. Good, yes?"]}},
        5: _say("Man by the stall", "Somewhere there's a town where everything's imported and you can get anything."),
        6: _say("Woman by the vegetables", "I hear the market brings in goods from a sleepy town that loves its seasons."),
        0: _say("Girl by the vegetables", "Seasonal vegetables are fun. When the season changes, so do the vegetables!"),
        7: _say("Boy in the market", "At the market you can get vegetables from every season at once. Amazing!"),
        8: _say("Sailor in the market", "Goods leave Driftveil and arrive in some other town... The world's all connected."),
        2: _ball("Poke Ball in the corner", "TM280", "b2_drift_tm63", name="TM280 Embargo"),
    }, {}, title="Driftveil Market"),
    "rood": drift_room(104, {
        0: [{"text": "Rood", "action": "EVENT", "condition": ["not:b2_drift_zorua"], "event": {
                "lines": ["Rood: My lord N's friend, Zorua... Would you look after it for us?"],
                "gift_pokemon": 570, "gift_level": 25, "flag": "b2_drift_zorua",
                "done": ["Rood: That Zorua travelled with my lord N. Please take good care of it."]}},
            _say("Rood", "Rood: My lord N understands the hearts of Pokemon. People's hearts... he's still learning.",
                 "Rood: I hope he finds what he wants to do, out there with the legendary Pokemon.", condition=["b2_drift_zorua"])],
        2: _say("Ex-Plasma by the window", "Team Plasma was built by a man named Ghetsis to take over Unova. N was the boy he raised to do it."),
        12: {"text": "{rival_name}", "action": "EVENT", "condition": ["b2_undella_hugh"],   # (after the title, once a day: 11a)
             "event": {"lines": ["{rival_name}: You came! Let's battle, Champion: I've been training!"], "daily": True,
                       "flag": "b2_hugh_today", "done": ["{rival_name}: Same time tomorrow, OK?"],
                       "battle": dict(_b2(696), name="{rival_name}", sprite="hugh.png", **{"class": "PKMN_TRAINER"},
                                      team_choice={s: _TEAMS[str(t)]["team"] for s, t in zip(("495", "498", "501"), (696, 697, 698))},
                                      dialogue={"player_won": ["{rival_name}: Not yet... Same time tomorrow!"]})}},
        3: _say("Ex-Plasma by the window ", "Trainers battle to understand their Pokemon, not to hurt them. I hope N knows that now."),
        5: _say("Ex-Plasma at the table", "N was an orphan. He lived in the woods with Darmanitan and Zorua before Ghetsis took him in."),
        8: _say("Ex-Plasma by the shelves", "We look after the Pokemon whose Trainers we can't find. It's a small way to make up for what we did."),
        6: _say("Ex-Plasma by the plants", "You can't change the past, but you can change the future! That's why I changed my outfit."),
        7: _say("Ex-Plasma by the door", "This Pokemon has grown fond of me. I treat it as a friend, not a tool."),
        1: _say("Ex-Plasma by Rood", "I'm waiting for my lord N to come back. He can talk to Pokemon, so we'd know what these ones want.",
                condition=["b2_rood_talk"]),
        9: _say("Herdier", "Herdier: Bwoaf bowoaf!"), 10: _say("Swoobat", "Swoobat: Swwaaa!"), 11: _say("Scraggy", "Scraggy: Scrarara!"),
        4: _say("Patrat", "Patrat: Skreeree..."),
        13: _say("Zorua", "Zorua: Kwip yip!", condition=["not:b2_drift_zorua"]),
    }, {}, title="Former Plasma base"),
    "pwt_gate": drift_room(106, {
        0: [_say("Guard at the gate", "I'm very sorry. The Pokemon World Tournament isn't open yet. Have you challenged the Gym?",
                 condition=["not:b2_quake_badge"]),
            _say("Guard at the gate", "I'm very sorry. We're still getting the tournament ready. Please come back soon!",
                 condition=["b2_quake_badge", "not:b2_drift_clay_out"]),
            _say("Guard at the gate", "The Pokemon World Tournament is just through here. Trainers from all over the world are "
                                      "waiting!", condition=["b2_drift_clay_out"])],
        1: _say("Guide by the wall", "Keep winning at the PWT and you earn BP! Save them up and trade them for great items!"),
        2: _say("Man by the door", "The Pokemon World Tournament is just ahead!"),
    }, {}, title="Pokémon World Tournament gate", stairs={191: "PWT"}),
}
DRIFT_ROOMS["market"]["split"] = True   # (its south-west corner, with TM63, is entered by the west door only: Black 2's)
DRIFT_ROOMS["pwt_gate"]["barred"] = [   # (the PWT side: shut till Clay's invitation, batch 5b)
    {"tiles": [[x, 14] for x in range(3, 8)], "until": {"condition": ["b2_drift_clay_out"]},
     "lines": ["Guard: I'm very sorry. The Pokemon World Tournament isn't open yet."]}]

# --- the Gym (Clay's: 97 the cavern, 98 its entrance). Black 2's conveyor belts carry you between the 36 platforms (a 6 x 6
# grid); every platform you land on lights up in the dark (Bulbapedia's Driftveil Gym: "each time the player lands on a
# new platform, it lights up"). Which sides have a belt: read 11-24 from Bulbapedia's map of Black 2's Gym (each belt's
# end shows at both platforms it joins; checked against StrategyWiki's fastest path to Clay, step by step). "M" a belt to
# the next platform that way, "P" a pink belt that runs under the next one to the one beyond, "." none. A belt runs both
# ways. The data itself isn't in any file read (not the walk codes, rails, props or the Gym's overlay 97).
# Rows top (j 0) to bottom (j 5); each platform: up, down, left, right.
_BELT_SIDES = [   # (U D L R)
    [".M.M", ".MMP", ".M..", ".MPM", "..MM", "..M."],
    ["MM.M", "MMMM", "MMMM", "MPM.", ".P..", ".M.."],
    ["MM..", "M..M", "MMMM", "..MM", "..MM", "MMM."],
    ["M...", ".M..", "MP..", "P..M", "P.M.", "MM.."],
    [".M.M", "MMM.", "...M", ".MMM", ".MMM", "MMM."],
    ["M...", "M..M", "P.MM", "M.MM", "M.MM", "M.M."],
]
_PX, _PY = [3, 13, 23, 33, 43, 53], [5, 16, 27, 38, 49, 60]


def _plat_flag(i, j):
    return "b2_dgym_lit_%d_%d" % (i, j)


BELT_TILES = []   # (filled by _gym_belts: the belts drawn on the map, from Black 2's own belt texture, in27_belt01)


def _gym_belts():
    scenes, open_tiles = [], []
    for j in range(6):
        for i in range(6):
            x0, y0 = _PX[i], _PY[j]
            for side, (di, dj) in zip(_BELT_SIDES[j][i], ((0, -1), (0, 1), (-1, 0), (1, 0))):
                if side == ".":
                    continue
                step = 2 if side == "P" else 1
                ni, nj = i + di * step, j + dj * step
                if not (0 <= ni < 6 and 0 <= nj < 6):
                    continue
                back = _BELT_SIDES[nj][ni][{(0, -1): 1, (0, 1): 0, (-1, 0): 3, (1, 0): 2}[(di, dj)]]
                assert back == side, ("a belt without its other end", (i, j), (ni, nj))   # (both ends show on the map)
                nx0, ny0 = _PX[ni], _PY[nj]
                if di:   # (sideways: off the middle row of the platform's side)
                    stub = (x0 + 5 if di > 0 else x0 - 1, y0 + 1)
                    land = ((nx0 - 1 if di > 0 else nx0 + 5), y0 + 1)
                    off = (nx0 if di > 0 else nx0 + 4, y0 + 1)
                else:    # (up and down: off the middle of its top or bottom)
                    stub = (x0 + 2, y0 + 3 if dj > 0 else y0 - 1)
                    land = (x0 + 2, (ny0 - 1 if dj > 0 else ny0 + 3))
                    off = (x0 + 2, ny0 if dj > 0 else ny0 + 2)
                open_tiles.append(stub)
                scenes.append({"trigger": {"zone": [stub[0], stub[1], stub[0], stub[1]]}, "every": True,
                               "mark": _plat_flag(ni, nj), "cast": [{"you": [list(land), list(off)], "zoom": 0.9}]})
                if (di, dj) in ((1, 0), (0, 1)):   # (the belt itself, drawn once: on the gap between the two step-off tiles,
                    path = [(x, stub[1]) for x in range(stub[0] + 1, land[0])] if di else                            [(stub[0], y) for y in range(stub[1] + 1, land[1])]   # not over the platform a pink one runs under)
                    path = [t for t in path if not any(_PX[a] <= t[0] <= _PX[a] + 4 and _PY[b] <= t[1] <= _PY[b] + 2
                                                       for a in range(6) for b in range(6))]
                    look = "img:b2_belt/%s%s.png" % ("h" if di else "v", "_pink" if side == "P" else "")
                    BELT_TILES.append({"tiles": [list(t) for t in path], "look": look,
                                       "lines": ["A conveyor belt. Step onto it from a platform's edge."]})
    return scenes, open_tiles


_BELT_SCENES, _BELT_TILES = _gym_belts()
_WORKER_SPOTS = {6: (319, "Worker Maynard"), 1: (320, "Worker Pasqual"), 2: (321, "Worker Tibor"), 3: (322, "Worker Niel"),
                 4: (323, "Worker Tavarius"), 5: (324, "Worker Noel"), 8: (325, "Worker Friedrich")}
_WORKER_LINES = {6: (["Worker Maynard: Ride a conveyor and the first one you meet is me!"], ["Worker Maynard: Have you tried the lifts? From up there you can see where you haven't been."]),
                 1: (["Worker Pasqual: Hard work doesn't always get you what you want. But without it, you can't do much! Let me show you!"],
                     ["Worker Pasqual: This Gym is soaked in the sweat and tears of the Pokemon who dug it out. It smells a bit funny!"]),
                 2: (["Worker Tibor: My Pokemon and I are professional tunnellers! Nobody outdigs us!"],
                     ["Worker Tibor: Drilbur and Excadrill know Drill Run! When I call it, I get all wound up!"]),
                 3: (["Worker Niel: Riddle time! What's far away but close?"],
                     ["Worker Niel: It's Clay! He's right nearby but keeps to himself. ...Not much of a riddle, sorry."]),
                 4: (["Worker Tavarius: In this darkness I've felt my Pokemon's every breath. See the bond we built!"],
                     ["Worker Tavarius: Isn't the dark great? It's a world of dreams: you never know what's out there!"]),
                 5: (["Worker Noel: When I say dig, you say how low?"], ["Worker Noel: Life is full of pitfalls! If you fall in, climb back out!"]),
                 8: (["Worker Friedrich: My Pokemon dig because they believe they'll find something, and battle because they believe they'll win!"],
                     ["Worker Friedrich: Clay can just tell where the ore is. Wherever there's lots of it, that's where you'll find him!"])}
DRIFT_GYM = drift_room(97, dict({
    7: {"text": "Gym", "action": "GYM", "_look": "sheet:b2_c227.png"},
    0: _gift("Gym guide", ["Welcome to the Driftveil Gym! This is for you!"], "FRESH_WATER", "b2_clyde_driftveil",
             ["Clay uses Ground-type Pokemon. They don't like Water-, Grass- or Ice-type attacks!",
              "And here, the conveyor belts carry you between the platforms. Each one you land on lights up!"]),
}) | {n: _b2_battle(name, tid, "gym_trainer_DRIFTVEIL_CITY_%d" % (k + 1), _WORKER_LINES[n][0], ["%s: You're tough!" % name],
                     _WORKER_LINES[n][1])
       for k, (n, (tid, name)) in enumerate(sorted(_WORKER_SPOTS.items()))},
    {(11, 85): ["The lift up to the Gym's entrance."]}, title="Driftveil Gym", scenes=_BELT_SCENES + [   # (a sign tile: 11-24)
        {"trigger": "enter", "condition": ["not:b2_drift_gym_down"], "flag": "b2_drift_gym_down", "cast": [],
         "call": ["Conveyor belts run from platform to platform, down in the dark."]}])
for _x, _y in _BELT_TILES:   # (the belt ends: a step off the platform's edge)
    DRIFT_GYM["art"][_y] = DRIFT_GYM["art"][_y][:_x] + "." + DRIFT_GYM["art"][_y][_x + 1:]
DRIFT_GYM["dark"] = {"flags": [], "radius": [2.0],   # (each platform's spotlight reaches a little past its edges: its belt ends)
                     "lit": [[0, 63, 14, 88, None], [_PX[0] - 2, _PY[5] - 2, _PX[0] + 6, _PY[5] + 4, None]]
                     + [[_PX[i] - 2, _PY[j] - 2, _PX[i] + 6, _PY[j] + 4, _plat_flag(i, j)] for j in range(6) for i in range(6)]}
DRIFT_GYM["barred"] = BELT_TILES
DRIFT_GYM["landings"] = [[10, 86]] + [[_PX[i] + 2, _PY[j] + 1] for j in range(6) for i in range(6)]   # (the lift's spot, and
#  every platform: reached by the belts' rides, as the roller coaster's platforms by its cars)
DRIFT_GYM["sign_events"] = {"11,85": {"text": "Lift", "action": "EVENT", "event": {"lift": [
    ["Gym entrance", "gym_lobby", 7, 4], ["Down in the Gym", "gym", 10, 86]]}}}
DRIFT_ROOMS["gym"] = DRIFT_GYM
DRIFT_ROOMS["gym_lobby"] = drift_room(98, {
    0: _say("Guide in the lobby", "Welcome to the Driftveil Gym! Take the lift down to the Gym floor."),
}, {(4, 8): ["DRIFTVEIL GYM", "Leader: Clay", "Certified Trainers: {player_name}"],
    (10, 8): ["DRIFTVEIL GYM", "Leader: Clay", "Certified Trainers: {player_name}"],
    (8, 3): ["The lift down to the Gym floor."]}, title="Driftveil Gym")   # (a sign tile, so the lift's panel reads: 11-24)
DRIFT_ROOMS["gym_lobby"]["scenes"] = list(DRIFT_ROOMS["gym_lobby"].get("scenes") or []) + [   # (the Journal's way-points:
    {"trigger": "enter", "condition": ["not:b2_drift_gym_in"], "flag": "b2_drift_gym_in", "cast": [],   #  in, then down; 11-24)
     "call": ["The Gym is a mine. A lift at the back goes down into it."]}]
DRIFT_ROOMS["gym_lobby"]["sign_events"] = {"8,3": {"text": "Lift", "action": "EVENT", "event": {"lift": [
    ["Gym entrance", "gym_lobby", 7, 4], ["Down in the Gym", "gym", 10, 86]]}}}

DRIFT_PEOPLE = {
    4: {"text": "Rood", "action": "EVENT", "condition": ["not:b2_rood_talk"], "event": {
        "lines": ["Rood: Let us begin!"], "flag": "b2_rood_battled",
        "battle": _b2(346, dialogue={"player_won": ["Rood: I see. You care for your Pokemon. Thank you."]}),
        "done": ["Rood: Please, come inside."]}},
    20: _say("Worker by the tunnel", "We've started digging a shortcut to Twist Mountain. It'll take a while: the rock's hard going."),
    1: _say("Worker by the Gym", "Clay, the Gym Leader, is in the middle of something. Please come back later.",
            condition=["not:b2_rood_talk"]),
    0: [{"text": "Motorcyclist Charles", "action": "EVENT", "condition": ["b2_charles", "unova_version:" + _v], "event": {
        "lines": ["I'm a heartbreaker... My name... Charles. Hey! If you're a Trainer, how about a %s?" % kind],
        "flag": "b2_drift_charles", "daily": True,
        "battle": _b2(_tid, dialogue={"player_won": ["Charles: Schooled when I meant to teach! Still, you've got potential. "
                                                     "For more %ss, try the Pokemon World Tournament." % kind]}),
        "done": ["Charles: Riding my bike, becoming the wind... That suits a bad boy like me."]}}
        for _v, _tid, kind in (("BLACK_2", 366, "Triple Battle"), ("WHITE_2", 367, "Rotation Battle"))],
    9: _say("Man by the bridge", "Isn't our drawbridge something? Raised up, it looks like a Charizard. We call it the Charizard Bridge!"),
    17: _say("Woman by the hotel", "The Elite Four are so tough! You can't even challenge them without eight Badges."),
    18: _say("Old man by the water", "Want to swap an item in your Bag? Press SELECT... Doesn't that jingle take you back?"),
    10: _say("Man on the bridge", "Team Plasma stole my Pokemon once. Well, they gave it back later!"),
    12: _say("Hiker's Pokemon", "Roggenrola: Rokorroook!"),
    16: _say("Trainer in the square", "I'll train my Pokemon so they never have to feel the sting of losing!"),
    11: _say("Surfer by the shore", "Whoa, dude! A Pokemon with Surf can catch a wave!"),
    14: _say("Boy by the Center", "I used to see the Cold Storage every day... and I've already forgotten what it looked like."),
    13: _say("Girl by the hotel", "A Pokemon of thunder and one of wind ran wild, till a Pokemon of the earth punished them. I love that story!"),
    15: _say("Man in the square", "Across the ocean, all over the world, there are so many different Pokemon!"),
    8: _say("Sailor on the pier", "There are ex-Team Plasma people up on the hill... I hope they're not up to anything."),
    19: _say("Man by the river", "Bridges connect lands. Trading and battling connect people. So Pokemon are bridges too!"),
    7: _ball("Poke Ball by the stone bridge", "CALCIUM", "b2_drift_calcium", name="a Calcium"),
}
DRIFT_SIGNS = {1: ["DRIFTVEIL DRAWBRIDGE"], 2: ["Welcome to Driftveil City!"], 3: ["DRIFTVEIL CITY", "A City of Billowing Sails"],
               4: ["DRIFTVEIL MARKET"], 5: ["DRIFTVEIL CITY POKEMON GYM", "Leader: Clay", "The Underground Boss"],
               26: ["CLAY TUNNEL AHEAD"]}
DRIFT_SCENES = [
    # arriving off the drawbridge (the game's trigger: x 61, rows 46-50): a Grunt pressing an ex-member to rejoin; Hugh
    {"trigger": {"zone": [61, 46, 61, 50]}, "condition": ["not:b2_drift_arrival"], "flag": "b2_drift_arrival",
     "cast": [{"sheet": "b2_c293.png", "from": [58, 47], "face": "down",
               "lines": ["Team Plasma: C'mon! Let's go steal Pokemon together, like old times!"], "stay": True},
              {"sheet": "b2_c98.png", "from": [58, 49], "face": "up",
               "lines": ["???: I can't. I learned the hard way that stealing is wrong.",
                         "Ex-Team Plasma: ...And my lord N would be sad."], "stay": True},
              {"as": 0, "lines": ["Team Plasma: N? Team Plasma's king? He's a traitor! He disappeared and left us when we needed him!"]},
              {"sheet": "b2_hugh.png", "from": [64, 48], "to": "player",
               "lines": ["{rival_name}: Hey! Start talking, you Team Plasma trash!"], "stay": True},
              {"as": 0, "lines": ["Team Plasma: Oww... You'll pay for that! ...Oh, right. I'm not supposed to make trouble. Next time!"],
               "leave": [44, 46]},
              {"as": 3, "lines": ["{rival_name}: You're not getting away!"], "leave": [44, 48]},
              {"as": 1, "lines": ["Ex-Team Plasma: I'm all right! Two years ago Team Plasma split: those who followed Lord N, who "
                                  "only wanted to save Pokemon, and those who followed Ghetsis, who wanted to rule the world.",
                                  "Ex-Team Plasma: If you want to understand us, come to our house on the hill, north of the Gym."],
               "leave": [37, 14]}]},
    # Rood outside the base (the game's trigger: x 34, rows 13-15): a test battle, then in with Hugh
    {"trigger": {"zone": [34, 13, 34, 15]}, "condition": ["b2_drift_arrival", "not:b2_rood_battled"], "flag": "b2_rood_battled",
     "who": "Rood", "lines": ["Rood: Oh? So you want to know about Team Plasma? If you'd come inside, I'd like to see what kind of "
                              "person you are first. In a Pokemon battle, if you'll allow it."],
     "then": "talk"},
    {"trigger": {"zone": [34, 13, 34, 15]}, "condition": ["b2_rood_battled", "not:b2_rood_talk"], "flag": "b2_rood_talk",
     "cast": [{"sheet": "b2_c191.png", "from": [36, 13],
               "lines": ["Rood: Forgive me for testing you. Being former members of Team Plasma, we have to be careful."],
               "stay": True},
              {"sheet": "b2_hugh.png", "from": [30, 14], "to": "player",
               "lines": ["{rival_name}: The guy got away! ...You lot are Team Plasma too, right? What makes you any different?!"],
               "stay": True},
              {"as": 0, "lines": ["Rood: Former members. Since what happened two years ago we've cared for Pokemon who lost their "
                                  "Trainers, to make up for what we did."]},
              {"as": 1, "lines": ["{rival_name}: Five years ago Team Plasma stole my little sister's Purrloin. Where is it?!"]},
              {"as": 0, "lines": ["Rood: It isn't here. I expect Team Plasma is still using it. My deepest apologies..."]},
              {"as": 1, "lines": ["{rival_name}: Apologising won't bring her Pokemon back! I'm going to the Gym. I'll get stronger and "
                                  "crush every last one of them!"], "leave": [52, 17]},
              {"as": 0, "lines": ["Rood: Team Plasma made Trainers like him suffer... How foolish we were.",
                                  "Rood: {player_name}, I have a favour to ask. Inside, there's a Pokemon I'd like you to look after: "
                                  "Zorua, who travelled with my lord N."], "leave": [37, 12]}]},
    # Clay and Hugh outside the Gym after the Quake Badge: the World Tournament
    {"trigger": "enter", "condition": ["b2_quake_badge", "not:b2_drift_clay_out"], "flag": "b2_drift_clay_out",
     "cast": [{"sheet": "b2_c227.png", "from": [52, 18], "face": "down", "stay": True,
               "lines": ["Clay: Oh, so you two squirts know each other? Ya both ain't bad, so I wanna show ya somethin'."]},
              {"sheet": "b2_hugh.png", "from": [50, 19], "to": "player", "stay": True,
               "lines": ["{rival_name}: Wait. Clay... why have you forgiven Team Plasma?"]},
              {"as": 0, "lines": ["Clay: There's always room for folks to grow and change. And if ya only chase what ya think is right, "
                                  "ya end up throwin' out every other thought. That's mighty dangerous."]},
              {"as": 1, "lines": ["{rival_name}: Hmph. One of those grown-up compromises? Whatever! I'm fighting Team Plasma!"]},
              {"as": 0, "lines": ["Clay: Ever heard of the Pokemon World Tournament? Trainers from all over the world come to see who's "
                                  "toughest! I'll be waitin' for ya at the south end of town!"], "leave": [17, 58]},
              {"as": 1, "lines": ["{rival_name}: A tournament to find the strongest? Right on! Time for some special training!"],
               "leave": [17, 58]}]},
]
DRIFTVEIL = town(
    96, DRIFT_PEOPLE, DRIFT_SIGNS,
    {98: ("gym", "gym_lobby"), 99: ("center", "center"), 100: ("house", "chateau"), 101: ("house", "grand"),
     102: ("house", "luxury"), 103: ("house", "continental"), 104: ("house", "rood"), 105: ("house", "market"),
     106: ("gate", "pwt_gate")},
    rooms=DRIFT_ROOMS,
    hidden={"73,52": "ULTRA_BALL", "8,15": "RARE_BONE"},
    edges={"<": ("UNOVA_ROUTE_6", [(0, y) for y in range(20, 24)]), ">": ("DRIFTVEIL_DRAWBRIDGE", [(86, y) for y in range(47, 50)])},
    scenes=DRIFT_SCENES, title="Driftveil City")
for _y in range(0, 32):   # (the block north-east of the city isn't part of it: the file's picture leaves it empty)
    DRIFTVEIL["art"][_y] = DRIFTVEIL["art"][_y][:63] + "c" * (len(DRIFTVEIL["art"][_y]) - 63)
DRIFTVEIL["edge_to"] = dict({"86,%d" % y: [44, 44 + (y - 47) * 3] for y in range(47, 50)},
                           **{"0,%d" % y: [62, y + 32] for y in range(20, 24)})   # (Route 6, batch 6a: its east end, rows 52-55)

# --- the Driftveil Drawbridge (253): Ducklett and feathers under the bird shadows (the file's "rustle" slots, read as the
# bridge's flying shadows: src/world/phenomena.py); the Youngster who'd love to see a Charizard; the runner from Skyarrow.
DRAWBRIDGE = route(
    253, {0: _say("Man at the east end", "Bird Pokemon fly over the bridge. Their feathers drift down here, and sometimes when "
                                         "you go to pick one up, you meet a Pokemon!"),
          1: _say("Woman on the bridge", "Driftveil's famous for its drawbridge, the PWT... and Charles the heartbreaker."),
          2: {"text": "Youngster on the bridge", "action": "EVENT", "event": {
              "lines": ["They call this the Charizard Bridge, because raised up it looks like a Charizard. ...But I've never seen one."],
              "requires": ["party_has:6"], "fail": ["If only I could see a real Charizard..."],
              "gift_item": {"HEAL_POWDER": 1}, "flag": "b2_drawbridge_charizard",
              "done": ["I wonder if the people who built this bridge had Charizard with them."]}},
          3: {"text": "Runner on the bridge", "action": "EVENT", "event": {"world": "unova_story", "runner": "b2_drawbridge_runner"}}},
    {}, exits={"<": ("DRIFTVEIL_CITY", [(43, y) for y in range(44, 51)]), ">": ("UNOVA_ROUTE_5", [(212, y) for y in range(44, 51)])},
    title="Driftveil Drawbridge")
DRAWBRIDGE["edge_to"] = dict({"43,%d" % y: [85, 47 + min(2, (y - 44) // 3)] for y in range(44, 51)},
                             **{"212,%d" % y: [10, 15 + min(2, (y - 44) // 3)] for y in range(44, 51)})
ROUTE_5["edge_to"] = dict(ROUTE_5.get("edge_to") or {}, **{"9,%d" % y: [211, 45 + (y - 15) * 2] for y in range(15, 18)})


# ================================================================================================ batch 5b (11-24)
# The Pokemon World Tournament, the Plasma Frigate's first visit, the Relic Passage, Relic Castle's lowest floor.
# Story flags in order: b2_drift_clay_out (Clay's invitation, 5a) -> b2_pwt_arrived (Clay and Hugh at the door, the game's
# trigger x 31) -> b2_pwt_lobby (Cheren in the hall) -> b2_pwt_driftveil_won (Hugh, Cheren, Colress: src/world/pwt.py) ->
# b2_pwt_after (Roxie, Clay's thanks) -> b2_pwt_plasma_seen (Grunts run for the pier, Colress, Hugh after them) ->
# b2_frigate_1..4 (the deck: two Grunts alone, then with Cheren, then with Hugh) -> b2_frigate_done (Zinzolin, the Shadow
# Triad: back on the pier) -> b2_frigate_after (Cheren heads for Route 6). Walkthrough Part 8 (sources/unova).

# --- the PWT grounds (191): the move tutors' booths (Bulbapedia's walkthrough: Hidden Power in the north-west booth, the
# Reminder, the Deleter, the ultimate-move tutor and the Pledge tutor along the south), the Worker's Rocky Helmet, the pier
# (PP Up; the Frigate moors at its east side), the Relic Passage's north door (south-west).
OUTSIDE.update({192: 191, 193: -1})
PWT_HERE = ["b2_pwt_arrived", "not:b2_pwt_driftveil_won"]
PWT_PEOPLE = {
    1: _say("Hidden Power guy", "I can see the hidden power of a Pokemon! ...Hmm. Every Pokemon's is different, you know.",
            "Teach it Hidden Power and you'll find out its type for yourself!"),
    11: _say("Move Reminder", "I'm the Move Reminder! I remember every move your Pokemon ever forgot.",
             "...That's the problem. I can't stop remembering them. All day long! Hydro Pump, Tackle, Splash..."),
    3: _say("Move Deleter", "I'm the Move Deleter. I can make a Pokemon forget a move.",
            "Er... what was I saying? Oh dear, it seems I've deleted it."),
    2: {"text": "Ultimate move tutor", "action": "EVENT", "event": {
        "lines": ["I teach the ultimate moves of the Pokemon you start your journey with.",
                  "Only a fully evolved one that shares a strong bond with its Trainer can learn them!"],
        "tutor": {"choices": ["FRENZY-PLANT", "BLAST-BURN", "HYDRO-CANNON"], "min_friend": 255},
        "cancel": ["Come back when your bond is strong!"]}},
    4: {"text": "Pledge tutor", "action": "EVENT", "event": {
        "lines": ["I teach the Pledge moves to the Pokemon you start your journey with: Grass, Fire and Water.",
                  "Use two on the same turn in a Double Battle and they combine into something amazing!"],
        "tutor": {"choices": ["GRASS-PLEDGE", "FIRE-PLEDGE", "WATER-PLEDGE"]},
        "cancel": ["Come back any time!"]}},
    5: _gift("Worker by the fountain", ["We knocked down the old Cold Storage to build this place. Take this, from the old site!"],
             "ROCKY_HELMET", "b2_pwt_rocky_helmet", ["A Rocky Helmet hurts any Pokemon that touches its holder."]),
    18: _say("Worker by the west wall", "This whole place used to be the Cold Storage. Now look at it!",
             "There's a cave behind here too. The Relic Passage, they call it. Nobody knew it was there till we dug!"),
    15: _say("Man by the north wall", "Gym Leaders from every region come to the PWT. I've seen Brock and Misty here!"),
    16: _say("Woman on the plaza", "The PWT is built where the Cold Storage used to be. Clay put it up, you know."),
    13: _say("Girl on the plaza", "I came to watch the Champions Tournament. Maybe someday I'll enter!"),
    14: _say("Girl by the hall", "Win tournaments and earn BP! Trade them in for great items."),
    12: _say("Old woman on the plaza", "I come every day to cheer. Battles are better than any TV show!"),
    0: _say("Lady on the plaza", "Oh, the Trainers here are so stylish. Especially the Gym Leaders!"),
    17: _say("Backpacker on the pier", "Boats from all over come in at this pier. A big ship was moored here earlier... a strange one.",
             condition=["not:b2_frigate_done"]),
    10: _ball("Poke Ball on the pier", "PP_UP", "b2_pwt_pp_up", name="a PP Up"),
}
PWT_SIGNS = {18: ["POKEMON WORLD TOURNAMENT", "Where the world's best Trainers meet!"]}
PWT_LOBBY = room(192, {
    6: {"text": "Left desk", "action": "EVENT", "event": {"world": "pwt", "desk": "left"}},
    7: {"text": "Right desk", "action": "EVENT", "event": {"world": "pwt", "desk": "right"}},
    0: _say("Stadium attendant", "The stadium is through here. Please register at a desk first!"),
    8: _say("Stadium attendant ", "Good luck in the tournament!"),
    15: _say("Backpacker in the hall", "I've come all the way from Kanto to see the Leaders Tournament!"),
    3: _say("Man by the west desk", "The left desk runs the Driftveil, Rental and Mix Tournaments. The right one, the special ones."),
    4: _say("Girl by the west desk", "You can't use items during a tournament. Give your Pokemon something to hold first!"),
    18: _say("Boy in the hall", "Three wins in a row and you take the tournament!"),
    19: _say("Boy by the east desk", "The Leaders Tournaments open once you've beaten the Pokemon League. Then the World Leaders!"),
    20: _say("Scientist in the hall", "Every battle here is at the tournament's own level. Fair for everyone!"),
    2: _say("Woman in the hall", "The screens show who's battling. Look, it's about to start!"),
    12: _say("Man in sunglasses", "I'm a scout. I watch for Trainers with real talent."),
    1: _say("Man by the doors", "The stadium crowd goes wild for a close battle!"),
    14: _say("Cheren", "Cheren: I was looking into something in Driftveil, and Clay talked me into entering. We'll see how it goes.",
             condition=PWT_HERE),
    13: _say("Clay", "Clay: The Driftveil Tournament's about to start! Go on, register at the left desk!", condition=PWT_HERE),
    17: _say("Colress", "Colress: I'm curious how far Pokemon can draw out their strength. A tournament is a fine place to find out.",
             condition=PWT_HERE),
}, {10656: ["The tournament board.", "Today's brackets: Driftveil Tournament, Rental Tournament, Mix Tournament..."]}, (37, 17),
    stairs={193: ("^", "ROOM:stadium")},
    # (Hugh: the file stands him on the door mat, a scene's spot; here a step inside)
    extra_people=[(14, 24, _say("{rival_name}", "{rival_name}: I'm going to win this whole thing! Then I'm going after Team Plasma!",
                                condition=PWT_HERE))],
    scenes=[
        {"trigger": "enter", "condition": ["b2_pwt_arrived", "not:b2_pwt_lobby"], "flag": "b2_pwt_lobby",
         "cast": [{"person": "Clay", "face": "d", "stay": True,
                   "lines": ["Clay: Here she is: the Pokemon World Tournament! Ain't she somethin'?",
                             "Clay: And look who I roped in. Cheren here's enterin' too!"]},
                  {"person": "Cheren", "face": "d", "stay": True,
                   "lines": ["Cheren: I was in Driftveil looking into something when Clay... insisted.",
                             "Cheren: Well, it's a good chance to see how strong you've become, {player_name}."]},
                  {"person": "Colress", "face": "r", "stay": True,
                   "lines": ["Colress: A tournament of strong Trainers. I'm entering as well, to observe how Pokemon bring out their power."]},
                  {"person": "{rival_name}", "face": "u",
                   "lines": ["{rival_name}: Let's register, {player_name}! The Driftveil Tournament's at the left desk!"]}]},
        {"trigger": "enter", "condition": ["b2_pwt_driftveil_won", "not:b2_pwt_after"], "flag": "b2_pwt_after",
         "cast": [{"sheet": "b2_c224.png", "from": [17, 15], "to": "player", "stay": True,
                   "lines": ["Roxie: Hey! That was awesome! You've got me all fired up! I'm entering the next one, for sure!"]},
                  {"sheet": "b2_c227.png", "from": [15, 12], "to": "player",
                   "lines": ["Clay: Hah! Ya won the whole thing! With battles like that, folks'll come from all over to Driftveil.",
                             "Clay: The PWT's open to anyone now. Come back and enter any time ya like!"], "leave": [15, 25]},
                  {"as": 0, "lines": ["Roxie: Next time, it's you and me!"], "leave": [17, 15]}]},
    ])
PWT_LOBBY["title"] = "PWT Hall"
PWT_STADIUM = room(193, {}, {}, (0, 0), stairs={192: ("v", "ROOM:lobby")})
PWT_STADIUM["title"] = "PWT Stadium"
PWT_STADIUM["barred"] = [{"tiles": [[42, y] for y in range(14, 17)], "when": {"condition": ["b2_pwt_run"]},
                          "lines": ["The match is on! You can't leave now."]}]
# (the referee: talk to start the round's battle, should you stand here mid-tournament after a load; src/world/pwt.py
#  starts each battle itself as you walk out)
PWT_STADIUM["people"] = PWT_STADIUM["people"] + [{"text": "Referee", "action": "EVENT", "condition": ["b2_pwt_run"],
                                                  "_look": "sheet:b2_c72.png", "event": {"world": "pwt", "fight": True}}]
PWT_STADIUM["art"][13] = PWT_STADIUM["art"][13][:22] + "N" + PWT_STADIUM["art"][13][23:]
PWT_GROUNDS = town(
    191, PWT_PEOPLE, PWT_SIGNS, {192: ("house", "lobby")},
    rooms={"lobby": PWT_LOBBY, "stadium": PWT_STADIUM},
    edges={"^": ("DRIFTVEIL_CITY", [(x, 8) for x in range(16, 19)]), "<": ("RELIC_PASSAGE_NORTH", [(7, 25)]),
           ">": ("PLASMA_FRIGATE", [(39, 46)])},
    hidden={"48,5": "ZINC", "16,25": "ETHER"},
    title="Pokémon World Tournament",
    scenes=[
        # Clay and Hugh at the hall's door (the game's trigger: x 31, rows 18-27)
        {"trigger": {"zone": [31, 18, 31, 27]}, "condition": ["b2_drift_clay_out", "not:b2_pwt_arrived"], "flag": "b2_pwt_arrived",
         "cast": [{"sheet": "b2_c227.png", "from": [38, 20], "to": "player", "stay": True,
                   "lines": ["Clay: There ya are! Welcome to the Pokemon World Tournament, the PWT!",
                             "Clay: This here used to be the Cold Storage. Now Trainers from all over the world battle here!"]},
                  {"sheet": "b2_hugh.png", "from": [37, 18], "to": "player", "stay": True,
                   "lines": ["{rival_name}: The strongest Trainers in the world, huh? I'm in!"]},
                  {"as": 0, "lines": ["Clay: Then come on in! Follow me!"], "leave": [37, 17]},
                  {"as": 1, "lines": ["{rival_name}: Come on, {player_name}!"], "leave": [37, 17]}]},
        # out of the hall after the win: Team Plasma runs past for the pier; Colress; Hugh gives chase
        {"trigger": "enter", "condition": ["b2_pwt_after", "not:b2_pwt_plasma_seen"], "flag": "b2_pwt_plasma_seen",
         "cast": [{"sheet": "b2_c293.png", "from": [30, 21], "face": "r",
                   "lines": ["Plasma Grunt: Hurry! Back to the ship!"], "leave": [37, 45]},
                  {"sheet": "b2_hugh.png", "from": [36, 19], "face": "d", "stay": True,
                   "lines": ["{rival_name}: Team Plasma! I'm not letting them get away!"]},
                  {"sheet": "b2_c250.png", "from": [38, 19], "to": "player", "stay": True,
                   "lines": ["Colress: Wait. Rushing in alone isn't wise... though I suppose you won't listen."]},
                  {"as": 1, "lines": ["{rival_name}: {player_name}! They went south, to the pier! Come on!"], "leave": [37, 45]},
                  {"as": 2, "lines": ["Colress: Strength drawn out by anger... how interesting. Well, I'll be watching."],
                   "leave": [37, 17]}]},
        # thrown off the Frigate: back on the pier
        {"trigger": "enter", "condition": ["b2_frigate_done", "not:b2_frigate_after"], "flag": "b2_frigate_after",
         "cast": [{"sheet": "b2_hugh.png", "from": [37, 44], "to": "player", "stay": True,
                   "lines": ["{rival_name}: They threw us off... and sailed away! Team Plasma... I'll find that ship again!"],
                   "leave": [37, 30]},
                  {"sheet": "b2_cheren.png", "from": [36, 47], "to": "player",
                   "lines": ["Cheren: Team Plasma's back, and with a ship like that. This is serious.",
                             "Cheren: I'm heading to Route 6. {player_name}, Mistralton's Gym is past Chargestone Cave. Let's meet there."],
                   "leave": [37, 30]}]},
    ])
for _x, _y in ((25, 17), (21, 24), (28, 24), (46, 24), (53, 24)):   # (the booths' counters: talked across from the plaza)
    PWT_GROUNDS["art"][_y] = PWT_GROUNDS["art"][_y][:_x] + "m" + PWT_GROUNDS["art"][_y][_x + 1:]
PWT_GROUNDS["barred"] = [
    {"tiles": [[39, 46]], "until": {"condition": ["b2_pwt_plasma_seen"]}, "lines": ["The sea laps at the pier."]},
    {"tiles": [[39, 46]], "when": {"condition": ["b2_frigate_done"]}, "lines": ["The ship has sailed away."]}]

# --- the Plasma Frigate's deck (552), first visit: the Grunts surround you, two alone, then two with Cheren, two with
# Hugh; Zinzolin, the Shadow Triad: thrown back onto the pier. Its cabins come with the Frigate's later visits.
_FRIGATE_ON = ["b2_pwt_plasma_seen", "not:b2_frigate_done"]
_CHEREN = _b2(371)
_HUGH = _b2(368)
FRIGATE_CHEREN = {"name": "Cheren", "class": "PKMN_TRAINER", "sprite": "cheren.png", "team": _CHEREN["team"],
                  "levels": _CHEREN["levels"], "movesets": _CHEREN.get("movesets")}
FRIGATE_HUGH = {"name": "{rival_name}", "class": "PKMN_TRAINER", "sprite": "hugh.png", "team": _HUGH["team"], "levels": _HUGH["levels"],
                "team_choice": {s: _TEAMS[str(t)]["team"] for s, t in zip(("495", "498", "501"), (368, 369, 370))}}
_GRUNT_WON = {"player_won": ["Plasma Grunt: Argh! Beaten by kids!"], "player_lost": ["Plasma Grunt: Off the ship with you!"]}
FRIGATE_ZONE = [9, 26, 16, 34]


def _frigate_scene(before, flag, cast, battle):
    """One of the deck's battles: once the one before is won, standing near the gangway (the zone), its Grunts step up."""
    return {"trigger": {"zone": list(FRIGATE_ZONE)}, "condition": (_FRIGATE_ON if before is None else [before]) + ["not:" + flag],
            "flag": flag + "_met", "cast": cast, "event": {"flag": flag, "battle": battle}}


FRIGATE_PEOPLE = {
    1: _say("Cheren", "Cheren: Stay sharp. We're surrounded.", condition=_FRIGATE_ON),
    0: _say("{rival_name}", "{rival_name}: Where's my sister's Purrloin?!", condition=_FRIGATE_ON),
    15: _say("Plasma Grunt A", "Plasma Grunt: Intruders!", condition=_FRIGATE_ON),
    14: _say("Plasma Grunt B", "Plasma Grunt: You won't leave this ship!", condition=_FRIGATE_ON),
    12: _say("Plasma Grunt C", "Plasma Grunt: For Team Plasma!", condition=_FRIGATE_ON),
    13: _say("Plasma Grunt D", "Plasma Grunt: Get them!", condition=_FRIGATE_ON),
    8: _say("Plasma Grunt E", "Plasma Grunt: Nobody boards this ship!", condition=_FRIGATE_ON),
    7: _say("Plasma Grunt F", "Plasma Grunt: Surround them!", condition=_FRIGATE_ON),
    **{n: _say("Plasma Grunt " + "GHIJKLMN"[i], "Plasma Grunt: Hmph.", condition=_FRIGATE_ON)
       for i, n in enumerate((2, 5, 6, 11, 3, 4, 9, 10))},
    26: _ball("Poke Ball on the deck", "REVIVE", "b2_frigate_revive", name="a Revive"),
    27: _ball("Poke Ball at the stern", "TM257", "b2_frigate_tm67", name="TM257 Retaliate"),
}
FRIGATE = route(
    552, FRIGATE_PEOPLE, {},
    exits={"<": ("PWT", [(8, y) for y in range(29, 33)])},
    title="Plasma Frigate",
    scenes=[
        _frigate_scene(None, "b2_frigate_1",
                       [{"person": "{rival_name}", "face": "r", "stay": True,
                         "lines": ["{rival_name}: This ship... it's Team Plasma's! Give back my sister's Purrloin!"]},
                        {"person": "Cheren", "face": "r", "stay": True,
                         "lines": ["Cheren: {player_name}, careful. They're coming from both ends of the deck."]},
                        {"person": "Plasma Grunt A", "face": "d",
                         "lines": ["Plasma Grunt: Brats! You'll regret coming aboard!"]}],
                       _b2(372, dialogue=_GRUNT_WON)),
        _frigate_scene("b2_frigate_1", "b2_frigate_2",
                       [{"person": "Plasma Grunt B", "face": "l", "lines": ["Plasma Grunt: My turn! Team Plasma won't be stopped!"]}],
                       _b2(373, dialogue=_GRUNT_WON)),
        _frigate_scene("b2_frigate_2", "b2_frigate_3",
                       [{"person": "Plasma Grunt C", "face": "d", "stay": True, "lines": ["Plasma Grunt: Two of us this time!"]},
                        {"person": "Cheren", "face": "r", "lines": ["Cheren: Then there'll be two of us as well. {player_name}, with me!"]}],
                       _b2(374, battle_options={"double": True, "partner": FRIGATE_CHEREN, "second_trainer": _b2(375)},
                           dialogue=_GRUNT_WON)),
        _frigate_scene("b2_frigate_3", "b2_frigate_4",
                       [{"person": "Plasma Grunt E", "face": "u", "stay": True, "lines": ["Plasma Grunt: Don't think you've won!"]},
                        {"person": "{rival_name}", "face": "r", "lines": ["{rival_name}: {player_name}! Let's crush them together!"]}],
                       _b2(376, battle_options={"double": True, "partner": FRIGATE_HUGH, "second_trainer": _b2(377)},
                           dialogue=_GRUNT_WON)),
        {"trigger": {"zone": list(FRIGATE_ZONE)}, "condition": ["b2_frigate_4", "not:b2_frigate_done"], "flag": "b2_frigate_zinzolin",
         "cast": [{"sheet": "b2_c302.png", "from": [13, 23], "to": [13, 27], "stay": True,
                   "lines": ["Zinzolin: Ohhh, how vexing. Children, meddling aboard our Plasma Frigate.",
                             "Zinzolin: I am Zinzolin, one of the Seven Sages. Soon Team Plasma will rule Unova, and freeze it solid!"]},
                  {"person": "{rival_name}", "face": "r", "stay": True,
                   "lines": ["{rival_name}: Rule Unova? Not while I'm around! Where's the Purrloin you stole?!"]},
                  {"as": 0, "lines": ["Zinzolin: Shadow Triad! Remove these pests."]},
                  {"sheet": "b2_c182.png", "from": [13, 33], "face": "u", "stay": True,
                   "lines": ["Shadow Triad: ...As you wish."]}],
         "event": {"flag": "b2_frigate_done", "lines": ["The Shadow Triad seized you!", "...You were thrown back onto the pier!"],
                   "travel": "PWT"}},
    ])

# --- the Relic Passage: three chambers, as Black 2 has them (each its own wild Pokemon and dust clouds). The north chamber
# (505) from the PWT; the middle (504: the lake, Surf; the boulder on the way to Relic Castle; the Strength room on the
# east side, reached from the south chamber's long tunnel); the south (503: from the Castelia Sewers; its boulder opens the
# tunnel). Boulders: Black 2's people 8197 (the boulder model, script 10000). The pictures leave the zones' spare corners
# empty: walled.


def _wall(m, x0, y0, x1, y1):
    for y in range(y0, y1 + 1):
        m["art"][y] = m["art"][y][:x0] + "c" * (x1 - x0 + 1) + m["art"][y][x1 + 1:]


def _put_char(m, x, y, ch):
    m["art"][y] = m["art"][y][:x] + ch + m["art"][y][x + 1:]


RP_NORTH = route(
    505, {5: _say("Worker in the passage", "We found this passage digging under the old Cold Storage. It goes all the way to Castelia!",
                  "Watch out for the dust clouds. Something's always hiding in them!"),
          0: _ball("Poke Ball by the north wall", "PROTEIN", "b2_rp_protein", name="a Protein")},
    {}, exits={"^": ("PWT", [(17, 2)]), "v": ("RELIC_PASSAGE_MIDDLE", [(57, 28)])},
    trainers={2: "Backpacker Randall", 1: "Backpacker Eileen", 3: "Hiker Keith"}, title="Relic Passage")
_put_char(RP_NORTH, 43, 24, "b")
RP_MIDDLE = route(
    504, {3: _ball("Poke Ball by the lake", "BIG_PEARL", "b2_rp_big_pearl", name="a Big Pearl"),
          0: _ball("Poke Ball in the east room", "ROCKY_HELMET", "b2_rp_rocky_helmet", name="a Rocky Helmet"),
          1: _ball("Poke Ball in the east room ", "RARE_CANDY", "b2_rp_rare_candy", name="a Rare Candy"),
          2: _ball("Poke Ball by the east door", "ULTRA_BALL", "b2_rp_ultra", name="an Ultra Ball")},
    {}, exits={"^": ("RELIC_PASSAGE_NORTH", [(25, 2)]), "<": ("RELIC_CASTLE_DEPTHS", [(89, 4)]),
               "v": ("RELIC_PASSAGE", [(93, 42), (91, 53)])},
    trainers={5: "Psychic Ena", 7: "Hiker Tobias", 6: "Psychic Tully", 4: "Backpacker Annie"},
    hidden={"39,25": "MAX_REPEL", "23,25": "BLUE_SHARD", "58,24": "GREEN_SHARD", "82,12": "RED_SHARD", "70,47": "YELLOW_SHARD",
            "90,40": "ROCK_GEM"},
    title="Relic Passage")
_wall(RP_MIDDLE, 0, 32, 63, 62)
for _x, _y in ((88, 9), (66, 15)):
    _put_char(RP_MIDDLE, _x, _y, "b")
_put_char(RP_MIDDLE, 90, 8, ".")   # (past the boulder to Relic Castle's door: the walk data meets it only corner to corner)
RP_MIDDLE["split"] = True   # (the east room, the Strength room, is reached only by the south chamber's long tunnel)
RP_SOUTH = route(
    503, {0: _ball("Poke Ball by Lumina", "HARD_STONE", "b2_rp_hard_stone", name="a Hard Stone"),
          1: _ball("Poke Ball between the ledges", "MAX_REPEL", "b2_rp_max_repel", name="a Max Repel"),
          6: _ball("Poke Ball by Terrance", "ESCAPE_ROPE", "b2_rp_escape_rope", name="an Escape Rope")},
    {}, exits={"^": ("RELIC_PASSAGE_MIDDLE", [(4, 10), (2, 21)]), "v": ("CASTELIA_SEWERS", [(51, 61)])},
    trainers={4: "Scientist Lumina", 2: "Scientist Terrance", 3: "Backpacker Kendall"},
    hidden={"58,51": "ESCAPE_ROPE"}, title="Relic Passage")
_wall(RP_SOUTH, 32, 0, 63, 31)
_put_char(RP_SOUTH, 25, 46, "b")   # (Black 2: push the boulder (20, 47) into the hole at the long tunnel's foot; here it waits
#                                     at the hole, and Strength's push opens the tunnel north to the middle chamber's east room)
# (the two ways between the middle and south chambers, paired as the file pairs them: 504's (93, 42) <-> 503's (4, 10),
#  the Strength room's tunnel; 504's (91, 53) <-> 503's (2, 21), the stairway)
RP_MIDDLE["edge_to"] = {"93,42": [5, 10], "91,53": [3, 21]}
RP_SOUTH["edge_to"] = {"4,10": [92, 42], "2,21": [91, 52]}

# --- Relic Castle's lowest floor: five rooms in a row (180 from the Relic Passage, 175, 181 the middle, 176, 178) and 182
# north of the middle room: Volcarona's (Lv 35, back after each Hall of Fame). Sun Stone hidden in the middle room,
# Ultra Ball on the sand in the east room. (Black 2's Volcarona room and the middle room have only Baltoy: their own
# tables, below.)
OUTSIDE.update({175: 180, 181: -1, 176: -1, 178: -1, 182: -1})
VOLCARONA = {"text": "Volcarona", "action": "BOSS", "color": "RED", "_look": "sheet:b2_c124.png",
             "condition": [{"any": ["not:b2_volcarona", "legend_back:b2_volcarona"]}],
             "boss": {"id": 637, "name": "Volcarona", "level": 35, "victory_flag": "b2_volcarona", "lines": ["Vuoooo!"]}}
DEPTHS = route(
    180, {}, {}, exits={"v": ("RELIC_PASSAGE_MIDDLE", [(x, 15) for x in range(5, 8)])},
    rooms={"hall_w": room(175, {}, {}, (12, 7), stairs={181: (">", "ROOM:middle")}),
           "middle": room(181, {}, {}, (0, 0), stairs={182: ("^", "ROOM:volcarona"), 175: ("<", "ROOM:hall_w"),
                                                      176: (">", "ROOM:hall_e")}),
           "hall_e": room(176, {}, {}, (0, 0), stairs={181: ("<", "ROOM:middle"), 178: (">", "ROOM:east")}),
           "east": room(178, {0: _ball("Poke Ball on the sand", "ULTRA_BALL", "b2_rcd_ultra", name="an Ultra Ball")}, {}, (0, 0),
                        stairs={176: ("<", "ROOM:hall_e")}),
           "volcarona": room(182, {0: VOLCARONA}, {}, (0, 0), stairs={181: ("v", "ROOM:middle")})},
    inside={"12,7": "hall_w"}, title="Relic Castle")
_doors(DEPTHS, DEPTHS["inside"])
DEPTHS["rooms"]["middle"]["hidden"] = {"6,7": "SUN_STONE"}
for _k in ("hall_w", "middle", "hall_e", "east", "volcarona"):
    DEPTHS["rooms"][_k]["title"] = "Relic Castle"
# each room's own wild Pokemon (main a91de160: a room's "wild_tables"), from Black 2's zones (uwild.tables; White 2's the same):
# 175 / 176 / 178 as the floor's own (Sandile, Yamask, Sandshrew, Krokorok, Cofagrigus), 181 / 182 only Baltoy
_RC_CHANCE = (20, 20, 10, 10, 10, 10, 5, 5, 4, 4, 1, 1)
_RC_HALL = {"ALL": {"grass": [[s, 0, c, lv, lv] for s, c, lv in zip(
    (562, 551, 562, 551, 28, 28, 562, 552, 562, 552, 562, 552), _RC_CHANCE, (27, 27, 28, 28, 28, 29, 29, 29, 30, 30, 30, 30))]}}
_RC_BALTOY = {"ALL": {"grass": [[343, 0, c, lv, lv] for c, lv in zip(
    _RC_CHANCE, (27, 27, 28, 28, 28, 28, 29, 29, 30, 30, 30, 30))]}}
for _k, _t in (("hall_w", _RC_HALL), ("hall_e", _RC_HALL), ("east", _RC_HALL), ("middle", _RC_BALTOY), ("volcarona", _RC_BALTOY)):
    DEPTHS["rooms"][_k]["wild_tables"] = _t


# ======================================================================================================== batch 6a (11-24)
# Route 6 (331: the Season Research Lab 332, the rest house 336, two Hidden Grottoes), Mistralton Cave (333 1F, 334 2F,
# 335 the Guidance Chamber: Cobalion after the Champion), Chargestone Cave (194 its mouth on the world map, 195 1F,
# 196 B1F, 197 B2F: the floating stones you push). Each cave floor is its own place (its own trainers and wild table), as
# the Relic Passage's chambers. Mistralton Cave is dark till Flash. Story flags: b2_frigate_done -> b2_r6_cheren (Cheren
# outside the lab) -> b2_r6_surf (HM03 Surf, in the lab) ; b2_r6_cobalion (Cobalion on the west bridge, Rood) ;
# b2_charge_bianca (Bianca at Chargestone's mouth: push the stones) ; b2_charge_voice (N's voice by the bridge) ->
# visited_MISTRALTON_CITY (batch 6b).


_OBJ_TAG = "b2"   # (the models' key prefix in the geo: "w1" while _past builds a place from Pokemon White)


def _stones(m, z):
    """Chargestone's floating stones (Black 2's model 110 on each floor, the middle of a 3 x 3 block of rock in the file's
    walk grid): out of the map's own models and onto the map as stones you push (Jordan 11-24: as Black 2, each slides till
    it stops, where it ends kept; main 30e27d4a "stones")."""
    objs = m["roofs"].get("_objects") or []
    m["stones"] = [[int(o["at"][0]), int(o["at"][1])] for o in objs if o["k"] == (_OBJ_TAG + ":%d_110_0") % z]
    m["stone_model"] = (_OBJ_TAG + ":%d_110_0") % z
    m["roofs"]["_objects"] = [o for o in objs if o["k"] != (_OBJ_TAG + ":%d_110_0") % z]


# ---------------------------------------------------------------------------------------------------------------- Route 6
R6_COBALION = {
    "trigger": {"zone": [6, 13, 8, 13]}, "condition": ["not:b2_r6_cobalion"], "flag": "b2_r6_cobalion",
    "cast": [{"sheet": "mon:638", "from": [7, 9], "to": [7, 12], "lines": ["Kawbraa!"], "stay": True},
             {"sheet": "b2_c191.png", "from": [10, 13], "to": "player", "lines": ["Rood: That Pokemon...?"], "stay": True},
             {"sheet": "b2_c28.png", "from": [12, 11], "to": "player", "stay": True, "lines": [
                 "Elderly Man: It's the legendary Pokemon, Cobalion! I told you the story the other day, didn't I?",
                 "Elderly Man: They say Cobalion, Virizion and Terrakion fought people to protect Pokemon from a war those "
                 "people started.",
                 "Elderly Man: But why show itself to people now? Is it watching over Unova after Team Plasma's trouble two "
                 "years ago? Or does it sense something new...?"]},
             {"as": 0, "lines": ["Cobalion leapt back up the cliff and was gone!"], "leave": [7, 3]},
             {"as": 1, "lines": ["Rood: Unforgivable... Ghetsis's reach grows ever wider.",
                                 "Rood: Did Cobalion appear to you by chance, or to ask you for help? I can't hear the hearts of "
                                 "Pokemon the way Lord N can.",
                                 "Rood: But if you can befriend Cobalion, it will be a great ally on your journey."],
              "leave": [12, 20]},
             {"as": 2, "lines": ["Elderly Man: People, Pokemon, every living thing... It's best when we all trust one another."],
              "leave": [23, 11]}]}
R6_CHEREN = {
    "trigger": {"zone": [42, 19, 42, 23]}, "condition": ["b2_frigate_done", "not:b2_r6_cheren"], "flag": "b2_r6_cheren",
    "cast": [{"sheet": "b2_cheren.png", "from": [39, 21], "to": "player", "lines": [
        "Cheren: Oh, {player_name}. Can you come with me for a moment? It's about the weather. Inside the lab."],
        "leave": [39, 18]}]}
OUTSIDE.update({332: 331, 336: 331})
R6_LAB = room(332, {
    0: {"text": "Cheren", "action": "EVENT", "condition": ["b2_frigate_done", "not:b2_r6_surf"], "_look": "sheet:b2_cheren.png",
        "event": {"lines": ["Cheren: Nobody's talking about it, but the records show a sudden drop in temperature near "
                            "Lacunosa Town. Only for a moment... but down to minus 58 degrees!",
                            "Cheren: The same thing happened around Castelia City and Driftveil City.",
                            "Cheren: And then that business with Team Plasma! This needs looking into before it gets worse. "
                            "...I hate cold weather, though.",
                            "Cheren: Take this. It's a Hidden Machine with Surf. Please look around different places and see "
                            "what's going on.",
                            "{player_name} received HM03 Surf!",
                            "Cheren: Teach it to a Pokemon and you can travel across water. Sorry to slow you down. Be careful!"],
                  "gift_item": {"HM_SURF": 1}, "flag": "b2_r6_surf"}},
    1: _say("Scientist by the door", "This is the Season Research Lab. Twist Mountain, past Mistralton, gets snow in some "
                                    "seasons."),
    3: _say("Scientist by the cases", "Some Pokemon change how they look with the seasons. Could that count as a kind of "
                                     "evolution?"),
    4: {"text": "Scientist with the Deerling", "action": "EVENT", "event": {
        "lines": ["You can see Deerling from all four seasons here. We're sort of the Deerling experts.",
                  "We found a rather rare Deerling. Will you raise it for us?",
                  "Here you are! Take good care of it! Its Ability is Serene Grace: it doubles the chance of a move's extra effect."],
        "gift_pokemon": 585, "gift_level": 30, "gift_ability": "hidden", "gift_no_shiny": True, "flag": "b2_r6_deerling",
        "done": ["How's the Deerling doing? Its coat changes with the seasons, you know."]}},
    8: _say("Scientist at the glass", "A machine keeps the temperature and humidity just right in the case beside me.",
            "The plants inside change with the season, the same as outside."),
    9: _say("Parasol Lady", "Here's a Pokemon weather forecast! Rain Dance or Drizzle makes it rain: Water-type moves get "
                            "50 percent stronger, and Thunder and Hurricane never miss.",
            "Sunny Day or Drought brings out the sun: Fire-type moves get stronger, and SolarBeam needs no charging!"),
    2: _say("Deerling", "Deerling: Dreee!"), 5: _say("Deerling ", "Deerling: Dreee! Dree dree!"),
    6: _say("Deerling  ", "Deerling: Dreen! Droooon!"), 7: _say("Deerling   ", "Deerling: Droon..."),
}, {}, (39, 17))
R6_LAB["title"] = "Season Research Lab"
R6_HOUSE = room(336, {
    0: {"text": "Woman by the table", "action": "EVENT", "event": {"heal": True, "lines": [
        "Oh, dear! Your Pokemon look tired. Rest here a little while.", "...", "Good! Your Pokemon look full of energy!"]}},
    1: _gift("Girl in the rest house", ["Here, have this!", "{player_name} received a Shiny Stone!"], "SHINY_STONE",
             "b2_r6_shiny_stone", ["Know what? When I gave my Minccino a Shiny Stone, it evolved into a different Pokemon!"]),
    2: [_say("Old man in the rest house", "Maybe I should go to Celestial Tower on Route 7.",
             "I have to ring the bell for my Cottonee...", condition=["unova_version:BLACK_2"]),
        _say("Old man in the rest house ", "Maybe I should go to Celestial Tower on Route 7.",
             "I have to ring the bell for my Petilil...", condition=["unova_version:WHITE_2"])],
}, {}, (20, 9))
R6_HOUSE["title"] = "Rest House"
ROUTE_6 = route(
    331, {11: _ball("Poke Ball by the lab's fence", "MOON_STONE", "b2_r6_moon_stone", name="a Moon Stone"),
          12: _ball("Poke Ball by the east river", "ELIXIR", "b2_r6_elixir", name="an Elixir"),
          13: _ball("Poke Ball on the west bank", "ULTRA_BALL", "b2_r6_ultra", name="an Ultra Ball"),
          14: _ball("Poke Ball north of the lab", "TM043", "b2_r6_tm56", name="TM043 Fling"),
          15: _ball("Poke Ball by the south bridge", "HEART_SCALE", "b2_r6_heart_scale", name="a Heart Scale"),
          16: _ball("Poke Ball across the river", "PP_UP", "b2_r6_pp_up", name="a PP Up"),
          20: _say("Girl on the path", "Water Absorb and Dry Skin: Pokemon with those Abilities love Water-type moves and rain!",
                   "Aspertia's Gym Leader knows all about Abilities. Ask him on the Xtransceiver!"),
          21: _say("Hiker by the house", "Chargestone Cave is great! The Ferroseed I met in there were adorable!")},
    {1: ["ROUTE 6", "Driftveil City - Chargestone Cave"], 2: ["TRAINER TIPS", "Register a Key Item and use it with one button!"],
     3: ["SEASON RESEARCH LAB", "Researching the year's seasons."]},
    exits={"^": ("CHARGESTONE_CAVE_ENTRANCE", [(x, 0) for x in list(range(4, 12)) + list(range(16, 22))]),
           ">": ("DRIFTVEIL_CITY", [(63, y) for y in range(50, 56)]),
           "n": ("MISTRALTON_CAVE", [(60, 9), (60, 10)])},
    trainers={0: ("Pokemon Breeder April", 2), 1: ("Parasol Lady Nicole", 3), 2: ("School Kid Mara", 3),
              3: ("Scientist Jacques", 4), 4: ("Scientist Marissa", 3), 5: ("Parasol Lady Tihana", 1),
              6: ("School Kid Alvin", 4), 7: ("Pokemon Ranger Richard", 6)},
    hidden={"40,26": "TINY_MUSHROOM", "57,21": "BIG_MUSHROOM", "5,7": "PROTEIN"},
    scenes=[R6_COBALION, R6_CHEREN],
    rooms={"lab": R6_LAB, "house": R6_HOUSE, "grotto": grotto_room(3, (37, 39)), "grotto2": grotto_room(4, (57, 7))},
    inside={"39,17": "lab", "20,9": "house", "37,39": "grotto", "57,7": "grotto2"},
    title="Route 6")
_doors(ROUTE_6, ROUTE_6["inside"])
_wall(ROUTE_6, 0, 32, 31, 63)   # (the block south-west of the route isn't part of it: the file's picture leaves it empty)
ROUTE_6["edge_to"] = dict({"%d,0" % x: [min(max(x, 6), 8), 31] for x in range(4, 12)},
                          **{"%d,0" % x: [min(max(x, 16), 18), 31] for x in range(16, 22)},
                          **{"63,%d" % y: [0, min(max(y - 32, 20), 23)] for y in range(50, 56)})

# ------------------------------------------------------------------------------------------------- Chargestone Cave
CHARGE_ENTRANCE = route(194, {}, {1: ["CHARGESTONE CAVE", "Route 6 - Mistralton City"]},
                        exits={"v": ("UNOVA_ROUTE_6", [(x, 31) for x in (6, 7, 8, 16, 17, 18)]),
                               "^": ("CHARGESTONE_CAVE", [(11, 19)])},
                        title="Chargestone Cave")
CHARGE_ENTRANCE["edge_to"] = {"%d,31" % x: [x, 1] for x in (6, 7, 8, 16, 17, 18)}
CHARGE_1F = route(
    195, {0: _ball("Poke Ball in the north room", "HYPER_POTION", "b2_cc_hyper_potion", name="a Hyper Potion"),
          1: _ball("Poke Ball south of Ronald", "MAX_REPEL", "b2_cc_max_repel", name="a Max Repel"),
          2: _ball("Poke Ball by the first stone", "FULL_HEAL", "b2_cc_full_heal", name="a Full Heal"),
          8: _ball("Poke Ball by Hiker Otto", "CARBOS", "b2_cc_carbos", name="a Carbos"),
          9: _ball("Poke Ball past Corky", "MAGNET", "b2_cc_magnet", name="a Magnet"),
          15: _say("Lady admiring the stones", "What beautiful stones! Wouldn't they look lovely on the walls of my room?")},
    {},
    exits={"v": ("CHARGESTONE_CAVE_ENTRANCE", [(5, 60)]), "^": ("MISTRALTON_CITY", [(73, 5)]),
           "<": ("CHARGESTONE_CAVE_B1F", [(53, 5), (20, 42), (64, 50)])},
    trainers={3: ("Scientist Ronald", 1), 4: ("Guitarist Anna", 4), 5: ("Ace Trainer Corky", 4), 6: ("Ace Trainer Mary", 1),
              7: ("Pokemon Ranger Louis", 4), 10: ("Hiker Otto", 4)},
    hidden={"10,11": "YELLOW_SHARD", "41,21": "HYPER_POTION", "23,54": "CARBOS"},
    scenes=[{"trigger": {"zone": [6, 50, 9, 50]}, "condition": ["not:b2_charge_bianca"], "flag": "b2_charge_bianca",
             "cast": [{"sheet": "b2_bianca.png", "from": [7, 45], "to": "player", "leave": [7, 44], "lines": [
                 "Bianca: Heeey! Hi there! Did you know? If you push the floating stones, they move!",
                 "Bianca: This place is full of electricity Pokemon love. The charge jumps from stone to stone, and that's "
                 "why they float! You can't push all of them, though.",
                 "Bianca: Oh, that's right! I came here to research something! Be seeing you!"]}]},
            {"trigger": {"zone": [45, 41, 45, 42]}, "condition": ["not:b2_charge_voice"], "flag": "b2_charge_voice",
             "cast": [], "call": ["(A voice echoes from across the bridge...)",
                                  "...Chargestone Cave. I really like it here. Formulas express the forces behind "
                                  "electricity, and the bond between people and Pokemon. This is my ideal place.",
                                  "...I have to go. I have to go to save Pokemon, and to protect the very friend I have "
                                  "to stop!",
                                  "(Whoever it was, they'd already gone.)"]}],
    title="Chargestone Cave")
CHARGE_B1F = route(
    196, {3: _ball("Poke Ball west of the blue rocks", "REVIVE", "b2_cc_revive", name="a Revive"),
          4: _ball("Poke Ball on the east ledge", "IRON", "b2_cc_iron", name="an Iron"),
          0: _say("Bianca", "Bianca: I'm here at Professor Juniper's request, researching a Pokemon called Tynamo!",
                  "Bianca: But there aren't many of them, and they don't look very strong..."),
          1: _gift("Nugget Boy", ["Nugget Man: Hi! I'm the Nugget Man!", "Nugget Boy: And I'm the Nugget Boy!",
                                  "Nugget Boy: Glad you showed up! Here, take this!", "{player_name} received a Big Nugget!"],
                   "BIG_NUGGET", "b2_cc_big_nugget", ["Nugget Boy: Nuggetaboutit!"]),
          2: _gift("Nugget Man", ["Nugget Man: I want to give you this, too!", "{player_name} received a Nugget!",
                                  "Nugget Man: That's a Nugget! How'd it get so golden without deep-frying? Trade secret!"],
                   "NUGGET", "b2_cc_nugget", ["Nugget Man: Nuggetaboutit!"])},
    {},
    exits={"^": ("CHARGESTONE_CAVE", [(39, 5), (9, 42), (47, 50)]), "v": ("CHARGESTONE_CAVE_B2F", [(27, 8)])},
    trainers={5: ("Pokemon Ranger Briana", 1), 6: ("Scientist Lumi", 1), 7: ("Doctor Kit", 1)},
    hidden={"28,40": "ULTRA_BALL"}, title="Chargestone Cave")
CHARGE_B2F = route(
    197, {0: _ball("Poke Ball north of Shaye", "THUNDER_STONE", "b2_cc_thunder_stone", name="a Thunder Stone"),
          1: _ball("Poke Ball south of Beverly", "ESCAPE_ROPE", "b2_cc_escape_rope", name="an Escape Rope"),
          2: _ball("Poke Ball on the lower level", "METAL_COAT", "b2_cc_metal_coat", name="a Metal Coat")},
    {}, exits={"^": ("CHARGESTONE_CAVE_B1F", [(9, 7)])},
    trainers={3: ("Hiker Jeremy", 5), 4: ("Ace Trainer Vicki", 5), 5: ("Guitarist Beverly", 5), 6: ("Ace Trainer Shaye", 1)},
    hidden={"20,34": "ELECTRIC_GEM"}, title="Chargestone Cave")
for _m, _z in ((CHARGE_1F, 195), (CHARGE_B1F, 196), (CHARGE_B2F, 197)):
    _stones(_m, _z)
# (the floors' stairs pair up by reading order on both sides, as the file pairs them: 1F (53, 5) / (20, 42) / (64, 50)
#  <-> B1F (39, 5) / (9, 42) / (47, 50); the walker sets you down beside the matching door)

# ------------------------------------------------------------------------------------------------- Mistralton Cave
COBALION = {"text": "Cobalion", "action": "BOSS", "color": "RED", "_look": "mon:638",
            "condition": ["beat_unova_champion", "not:MISTRALTON_CAVE_boss_defeated"],
            "boss": {"id": 638, "name": "Cobalion", "level": 45, "victory_flag": "MISTRALTON_CAVE_boss_defeated",
                     "lines": ["Cobalion stands its ground, watching you closely...", "Kawbraa!"]}}
MISTRAL_1F = route(
    333, {5: _ball("Poke Ball north of the entrance", "YELLOW_SHARD", "b2_mc_yellow_shard", name="a Yellow Shard"),
          6: _ball("Poke Ball in the north-east corner", "DUSK_BALL", "b2_mc_dusk_ball", name="a Dusk Ball"),
          7: _say("Worker by the tunnel", "This is Clay Tunnel. We're still digging it, so you can't go through yet!",
                  "I heard there was a legendary Pokemon in Mistralton Cave...", condition=["not:beat_unova_champion"])},
    {}, exits={"<": ("UNOVA_ROUTE_6", [(1, 6)]), "^": ("MISTRALTON_CAVE_2F", [(13, 16)])},
    trainers={3: ("Hiker Jebediah", 4), 4: ("Hiker Shelby", 5)},
    hidden={"5,9": "SUPER_REPEL"}, title="Mistralton Cave")
MISTRAL_2F = route(
    334, {5: _ball("Poke Ball by the south wall", "HYPER_POTION", "b2_mc_hyper_potion", name="a Hyper Potion"),
          6: _ball("Poke Ball on the north ledge", "BLUE_SHARD", "b2_mc_blue_shard", name="a Blue Shard")},
    {}, exits={"v": ("MISTRALTON_CAVE", [(4, 20)]), "^": ("GUIDANCE_CHAMBER", [(17, 12), (18, 12), (19, 12)])},
    trainers={3: ("Ace Trainer Geoff", 4), 4: ("Ace Trainer Belle", 4)},
    hidden={"19,27": "GREEN_SHARD", "5,9": "ULTRA_BALL"}, title="Mistralton Cave")
GUIDANCE = route(
    335, {3: _ball("Poke Ball in the north-east corner", "TM086", "b2_gc_tm80", name="TM086 Rock Slide"),
          4: _ball("Poke Ball on the rock platform", "ESCAPE_ROPE", "b2_gc_escape_rope", name="an Escape Rope"),
          2: [_say("Old man in the chamber", "I've been searching for the legendary Pokemon Cobalion for decades...",
                   "Long ago, Cobalion, Terrakion and Virizion saved Pokemon from a fire started by a war between people.",
                   "Ever since, they've kept away from humans. I wonder if it still hates us...",
                   condition=["not:MISTRALTON_CAVE_boss_defeated"]),
              _say("Old man in the chamber ", "You met Cobalion! Now I understand. You showed it that people and Pokemon can "
                                              "understand one another.",
                   "Every living thing must accept and trust each other. That's the best way to see the world.",
                   condition=["MISTRALTON_CAVE_boss_defeated"])]},
    {}, exits={"v": ("MISTRALTON_CAVE_2F", [(16, 27)])},
    hidden={"3,26": "FULL_HEAL", "6,11": "DRAGON_GEM"}, extra_people=[(14, 9, COBALION)], title="Guidance Chamber")
# Black 2's boulders: push one into its hole and walk across. Our walk grid has the holes as rock, so each boulder waits
# on its hole (as the Relic Passage's, 5b), and Strength's push (the slide puzzle) opens the way. The holes: the rock
# tiles that join two parts of the floor, beside the boulder the walkthrough pushes there (checked on the camera
# picture's black holes). 1F: (3, 15) -> (5, 17), the
# way south; (15, 26) -> (18, 25), past Hiker Shelby; (9, 8) stays where it stands (Black 2's shortcut: not needed).
# 2F: (14, 17) -> (14, 18); (25, 15) -> (22, 17), the way to the Guidance Chamber; (9, 24) stays. Chamber: (15, 15) ->
# (15, 16); (12, 20) -> (15, 21).
for _m, _bs in ((MISTRAL_1F, ((5, 17), (9, 8), (18, 25))), (MISTRAL_2F, ((9, 24), (14, 18), (22, 17))),
                (GUIDANCE, ((15, 21), (15, 16)))):
    for _x, _y in _bs:
        _put_char(_m, _x, _y, "b")
    _m["dark"] = {"radius": [3]}   # (dark till Flash: the route walker's fog; a light round you in the town walker)
_put_char(MISTRAL_1F, 26, 25, ">")   # (Clay Tunnel's door: still being dug till the Champion, its Worker in front; the tunnel itself
MISTRAL_1F["exits"][">"] = "CLAY_TUNNEL"   #  is batch 11/13, the menu-era place till then)
MISTRAL_1F["gated_exits"] = {"CLAY_TUNNEL": ["beat_unova_champion"]}
MISTRAL_1F["barred"] = [{"tiles": [[26, 25]], "until": {"flag_condition": "beat_unova_champion"}, "look": "unseen",
                         "lines": ["Worker: This is Clay Tunnel. We're still digging it, so you can't go through yet!"]}]


# ======================================================================================================== batch 6b (11-24)
# Mistralton City (107: Skyla's Gym 108, the Pokemon Center 109, the runway kids' house 110, the Cargo Service 111, the TM
# fan's house 112), Route 7 (337: the trade house 343, the rest house 344, Hidden Grotto 5), Celestial Tower (338 1F, 339
# 2F, 340 3F, 341 4F, 342 the roof: each its own place, the spiral ramps' ends its stairs), Twist Mountain's mouth (198:
# Marshal; the inside after the Champion). Story flags: visited_MISTRALTON_CITY -> b2_mist_juniper (Juniper's Master
# Ball; Skyla) -> b2_jet_badge -> b2_lucky_egg (Juniper in Celestial Tower) -> b2_lentimas_flight (the Cargo Service:
# Skyla flies you, Juniper and Bianca to Lentimas Town). Side: b2_runway_secret (the kids' treasure, TM027 Aerial Ace),
# b2_celestial_bell, b2_r7_mom_call, b2_twist_marshal.
MIST_SCENES = [
    {"trigger": {"zone": [36, 45, 40, 45]}, "condition": ["not:b2_mist_juniper"], "flag": "b2_mist_juniper",
     "cast": [{"sheet": "b2_juniper.png", "from": [26, 41], "to": "player", "stay": True, "lines": [
         "Professor Juniper: Hi there, {player_name}! It's nice to finally talk to you in person! I'm Professor Juniper!",
         "Professor Juniper: You took the Pokedex and came all this way with your partners... Let me see how you're doing!",
         "Professor Juniper: Wonderful! Thank you! This is a token of my gratitude.",
         "{player_name} received a Master Ball!",
         "Professor Juniper: The Master Ball can catch any Pokemon without fail. Journeys are about meeting Pokemon. "
         "Don't let a chance get away!"]},
              {"sheet": "b2_c228.png", "from": [25, 41], "to": "player", "stay": True, "lines": [
                  "???: Professor Juniperrrrr!", "Professor Juniper: Why, if it isn't Skyla! She's Mistralton's Gym Leader.",
                  "Skyla: Why so surprised, Professor? You asked for a lift in my plane over Twist Mountain, since you can't "
                  "reach Opelucid City on foot."]},
              {"as": 0, "lines": ["Professor Juniper: Aha ha! You're right. But first, I'd like a look at Celestial Tower. "
                                  "Do you mind waiting till I'm through? See you, {player_name}!"], "leave": [44, 34]},
              {"as": 1, "lines": ["Skyla: Honestly! Is she laid back, or just not paying attention? The apple sure doesn't "
                                  "fall far from the tree.",
                                  "Skyla: So, what's next? Coming to my Gym? Or following the professor to Celestial Tower to "
                                  "train? As long as I get to battle a strong Trainer, I'm fine either way!"],
               "leave": [14, 13]}],
     "event": {"gift_item": {"MASTER_BALL": 1}}},
]
OUTSIDE.update({108: 107, 109: 107, 110: 107, 111: 107, 112: 107})
MIST_GYM = room(108, {
    3: {"text": "Gym", "action": "GYM", "_look": "sheet:b2_c228.png"},
    5: _gift("Gym guide", ["Ow... Oh, I'm sorry! Let me apologize with this Fresh Water. Take it, please!"], "FRESH_WATER",
             "b2_clyde_mistralton", ["This Gym is a wind tunnel! When the propellers at the back spin up fast, you'll be "
                                     "blown right back to the door. Hide behind a wall and wait for the wind to stop.",
                                     "Flying-types have more weaknesses than you'd think: Rock-, Electric- and Ice-type moves!"]),
    **{n: _b2_battle(name, tid, "gym_trainer_MISTRALTON_CITY_%d" % (k + 1), lines, ["%s: You're a high flyer!" % name], done)
       for k, (n, tid, name, lines, done) in enumerate((
           (6, 332, "Pilot Elron", ["Pilot Elron: The wind in here is nothing! Let's battle!"], ["Pilot Elron: Skyla flies higher than anyone."]),
           (4, 152, "Pilot Chase", ["Pilot Chase: Clear for takeoff!"], ["Pilot Chase: You got through the gusts. Nice!"]),
           (2, 151, "Pilot Ewing", ["Pilot Ewing: Flying-types rule the skies!"], ["Pilot Ewing: You'll need more than tailwind to beat Skyla."]),
           (0, 149, "Pilot Flynn", ["Pilot Flynn: Turbulence ahead!"], ["Pilot Flynn: Smooth landing. Skyla's waiting."]),
           (1, 150, "Pilot Winslow", ["Pilot Winslow: You made it this far against the wind? Let's see!"], ["Pilot Winslow: Ready for the Leader!"])))},
}, {(13, 45): ["MISTRALTON GYM", "Leader: Skyla", "The Highflying Girl"], (9, 45): ["MISTRALTON GYM", "Leader: Skyla"]}, (14, 12))
MIST_GYM["title"] = "Mistralton Gym"
MIST_GYM["gusts"] = {"from": "n", "lanes": [[1, 5, 21, 41]], "to": [11, 47],   # (the wind tunnel: the turbines at the back blow
                     "lines": {"warn": "The turbines at the back are spinning up!",   #  toward the door; a wall upwind shelters
                               "blown": "Whoosh! The wind blew you back to the entrance!"}}   #  you: src/world/gusts.py, main 11-24)
MIST_CENTER = room(109, {
    0: {"text": "Pokémon Center", "action": "HEAL"}, 2: {"text": "Shop", "action": "SHOP"},
    3: _say("Clerk ", "Specialty Poke Balls are over here!"), 4: _say("Clerk  ", "The counter on the left sells everyday items."),
    6: {"text": "Mr. Medal", "action": "EVENT", "event": {"medal_rally": True}},
    8: _say("Pilot by the counter", "The Entralink... Some say it's the source of Unova's special powers. Still a mystery!"),
    9: _say("Ducklett", "Ducklett: Kwack!"),
    10: _say("Woman with a Litwick", "After a battle I feel a bit burned out. But as long as my Litwick's with me, I'm OK!"),
}, {}, (44, 48))
MIST_CENTER["title"] = "Pokémon Center"
MIST_KIDS = room(110, {
    0: _say("Girl by the window", "Why are there gardens all around the runway? So the vegetables fly off fresh!"),
    1: _say("Ducklett ", "Ducklett: Kwa!"),
    2: _say("Boy by the table", "Woooosh! The wind blows really hard in Skyla's Gym!"),
    3: [_say("Runway kid", "If you have a Badge from Mistralton, I'll tell you something cool!", condition=["not:b2_jet_badge"]),
        {"text": "Runway kid ", "action": "EVENT", "condition": ["b2_jet_badge"], "event": {
            "lines": ["Wow! A Jet Badge! OK, here's something cool: we left our treasure at the edge of the runway!"],
            "flag": "b2_runway_secret", "done": ["Our treasure's at the south end of the runway!"]}}],
}, {}, (40, 39))
MIST_KIDS["title"] = "House"
MIST_CARGO = room(111, {
    1: [_say("Receptionist", "This is Mistralton Cargo Service: 'Deliver a lot of cargo quickly!'",
             "We carry passengers now too, but that's up to the Gym Leader.", condition=["not:b2_lentimas_flight"]),
        {"text": "Receptionist ", "action": "EVENT", "condition": ["b2_lentimas_flight"], "event": {
            "lines": ["Mistralton Cargo Service! Would you like to fly to Lentimas Town? Please board, and Skyla will take you."],
            "travel": "LENTIMAS_TOWN"}}],
    4: [_say("Skyla", "Skyla: Professor Juniper is at Celestial Tower, at the end of Route 7. Could you go and get her? "
                      "I've got to finish the flight preparations!",
             condition=["b2_jet_badge", "not:b2_lucky_egg", "not:b2_lentimas_flight"]),
        {"text": "Skyla ", "action": "EVENT", "_look": "sheet:b2_c228.png",
         "condition": ["b2_jet_badge", "b2_lucky_egg", "not:b2_lentimas_flight"], "event": {
             "lines": ["Skyla: Looks like the professor's done with her research. Ready to hop aboard my plane?",
                       "Professor Juniper: Hi there! Sorry to keep you waiting. Let's give Skyla a chance to show off her "
                       "piloting! Please take us to Lentimas Town!",
                       "Bianca: Waaaaait! You guys! Wait, wait, wait! Hff... I want to fly too! I want to do some research "
                       "on Reversal Mountain!",
                       "Professor Juniper: Bianca! You're turning into a real researcher! OK, everyone, off to Lentimas Town!",
                       "Skyla: Hee-hee! Everyone's here! Time to fly the Unova skies!"],
             "flag": "b2_lentimas_flight", "travel": "LENTIMAS_TOWN"}}],
    2: _say("Professor Juniper", "Professor Juniper: Celestial Tower was fascinating! Shall we fly?",
            condition=["b2_jet_badge", "b2_lucky_egg", "not:b2_lentimas_flight"]),
    6: _say("Maid", "Bring me Sweet Hearts and I'll trade you a Heart Scale! ...Do you have any? Oh well!"),
    7: {"text": "Worker loading cargo", "action": "EVENT", "event": {"world": "unova_story", "party_type": {
        "types": ["FLYING", "PSYCHIC"], "flag": "b2_cargo_net_balls", "gift": {"NET_BALL": 5},
        "fail": ["These boxes are so heavy... If only I had a Flying- or Psychic-type Pokemon to help me lift them!"],
        "done": ["Thanks to you, the cargo's all loaded!"]},
        "lines": ["Hey! Is that a Flying-type? ...Or a Psychic-type? Could it help me lift these boxes?",
                  "Up they go! Thanks a lot! Here, take these!", "You received 5 Net Balls!"]}},
    8: [_say("Worker by the crates", "Mistralton's vegetables fly all over the world from here!", condition=["not:beat_unova_champion"]),
        {"text": "Pilot by the crates", "action": "EVENT", "condition": ["beat_unova_champion"], "event": {   # (9a: Black 2's Nature
            "lines": ["The Champion! For you, a flight to the Nature Preserve. Hop aboard!"],                  #  Preserve, by plane)
            "travel": "NATURE_PRESERVE"}}],
    10: _say("Worker at the back", "Skyla's grandfather was a legendary pilot. She's even better than he was!"),
}, {}, (28, 39))
MIST_CARGO["title"] = "Mistralton Cargo Service"
MIST_TM_HOUSE = room(112, {
    0: {"text": "TM fan", "action": "EVENT", "event": {"world": "unova_story", "tm_lady": True}},
    1: _say("Girl in the TM house", "You can trade Sweet Hearts for Heart Scales. Or show off your Pokemon to a lady in "
                                    "Driftveil for one!"),
}, {}, (54, 51))
MIST_TM_HOUSE["title"] = "House"
MIST_TM_HOUSE["hidden"] = {"1,8": "IRON"}
def _mistralton(z):
    """(11-24, batch 8a: White 2's Mistralton, zone 616, is the same city with its own fields: g5map.VIRTUAL_TWINS)"""
    return town(
            z, {5: _ball("Poke Ball by the greenhouse", "TM278", "b2_mist_tm58", name="TM278 Sky Drop"),
              6: _ball("Poke Ball by the south gardens", "MAX_REPEL", "b2_mist_max_repel", name="a Max Repel"),
              0: {"text": "The runway kids' treasure", "action": "EVENT", "condition": ["b2_runway_secret", "not:b2_runway_tm40"],
                  "_look": "sheet:b2_item_ball.png", "event": {
                      "lines": ["Oh! You found our treasure!", "Just kidding! Our Ducklett already knows Aerial Ace. So you can have "
                                "this TM!", "{player_name} received TM027 Aerial Ace!",
                                "Aerial Ace always hits its target! We hope it comes in handy!"],
                      "gift_item": {"TM027": 1}, "flag": "b2_runway_tm40"}},
              7: _say("Pokemon Breeder by the runway", "Mulch makes Berries grow! I'd pay well for it... if you ever have some to spare."),
              12: _say("Pilot on the runway", "Mistralton's planes take passengers now. Not everyone's Pokemon can use Fly!"),
              9: _say("Pokemon Ranger", "Fly is an amazing move! Even a teeny Pokemon can carry a person!"),
              13: _say("Girl by the hangar", "That Skyla... She's even better than her grandpa, and he was a legendary pilot!"),
              15: _say("Worker in the gardens", "Mistralton was a desolate patch of land. People and Pokemon built it together."),
              14: _say("Worker by the runway", "Planes need a runway to fly, but Pokemon don't need a thing! Planes carry more, though."),
              10: _say("Woman by the Center", "Team Plasma stole Pokemon like Purrloin from people. That's unforgivable!"),
              16: _say("Gardener", "Vegetables grown in the wild are the best. Sometimes the Pokemon eat them first..."),
              17: _say("Woman by the greenhouse", "Vegetables grown in a greenhouse are the best! All the goodness goes into them."),
              11: _say("Boy by the Cargo Service", "Hey! Since you're here, I'll tell you a secret. ...Please keep it from Elesa, OK?", "Skyla says Elesa's Gym is way too bright for her! Shhh!")},
        {1: ["MISTRALTON CITY", "Strewn with Windblown Leaves"], 2: ["MISTRALTON CARGO SERVICE", "Our slogan is 'Quick and Safe!'"],
         3: ["MISTRALTON CITY POKEMON GYM", "Leader: Skyla", "The Highflying Girl"]},
        {108: ("gym", "gym"), 109: ("center", "center"), 110: ("house", "house_kids"), 111: ("house", "cargo"), 112: ("house", "house_tm")},
        {"gym": MIST_GYM, "center": MIST_CENTER, "house_kids": MIST_KIDS, "cargo": MIST_CARGO, "house_tm": MIST_TM_HOUSE},
        edges={"^": ("UNOVA_ROUTE_7", [(x, 32) for x in range(51, 56)]), "v": ("CHARGESTONE_CAVE", [(39, 55)])},
        hidden={"14,29": "FLYING_GEM"},
        scenes=MIST_SCENES, title="Mistralton City")


MISTRALTON = _mistralton(107)
_wall(MISTRALTON, 32, 0, 63, 31)    # (the block north-east of the city is Route 7's: the file's picture leaves it empty)
_wall(MISTRALTON, 32, 64, 63, 95)   # (and the block south-east)
MISTRALTON["edge_to"] = {"%d,32" % x: [x - 32, 62] for x in range(51, 56)}
MIST_W2 = _mistralton(616)
_wall(MIST_W2, 32, 0, 63, 31)
_wall(MIST_W2, 32, 64, 63, 95)
MIST_W2["edge_to"] = MISTRALTON["edge_to"]
MISTRALTON["story_maps"] = [{"when": ["unova_version:WHITE_2"], "map": MIST_W2}]

# ---------------------------------------------------------------------------------------------------------------- Route 7
OUTSIDE.update({343: 337, 344: 337})
R7_HOUSE_W = room(343, {
    0: {"text": "Hiker who wants Emolga", "action": "EVENT", "event": {
        "lines": ["Kid! Have you caught an Emolga? Would you trade it for my Gigalith?",
                  "OK! Let's start our Pokemon trade!"],
        "trade": {"want": 587, "give": 526, "item": "LEPPA_BERRY"}, "flag": "b2_r7_trade",
        "fail": ["Hey! Come on now! I want to trade for an Emolga... Come back with one!"],
        "done": ["Oh! What a cute Pokemon! Please cherish Gigalith, too."]}},
    1: _say("Ace Trainer in the house", "Trading Pokemon lets you get to know other Trainers!"),
    2: _say("Petilil", "Petilil: Peti peti!"), 3: _say("Cottonee", "Cottonee: Cotttooon!"),
}, {}, (6, 36))
R7_HOUSE_W["title"] = "House"
R7_HOUSE_E = room(344, {
    0: {"text": "Girl by the TV", "action": "EVENT", "event": {"heal": True, "lines": [
        "Oh, dear. Your team seems a bit sluggish. Rest for just a moment!", "...", "Your Pokemon were fully healed!"]}},
    1: {"text": "Old farmer", "action": "EVENT", "event": {"world": "unova_story", "dex_register": [641, 642, 645],
        "lines": ["In Unova there's Thundurus, who brings thunder, and Tornadus, who brings wind and rain. They ruin the crops I "
                  "work so hard to raise.",
                  "Long ago, right around here, a certain Pokemon taught those two a lesson. For about 30 years they kept quiet.",
                  "I'll show you. This is Tornadus. And this is Thundurus!",
                  "And the one who quieted them is Landorus. Feast your eyes! There's a shrine to it somewhere on Route 14.",
                  "Tornadus, Thundurus and Landorus were registered in the Pokedex!"]}},
    2: _say("Old woman", "Walking on the raised walkways is more tiring than you think, isn't it?"),
    3: _say("Woman by the window", "I saw them! They looked different from the old stories, but it must have been them!"),
}, {}, (34, 18))
R7_HOUSE_E["title"] = "Rest House"
TORNADUS = {"text": "Tornadus", "action": "BOSS", "color": "RED", "_look": "mon:641",
            "condition": ["beat_unova_champion", "not:UNOVA_ROUTE_7_boss_defeated"],
            "boss": {"id": 641, "name": "Tornadus", "level": 40, "victory_flag": "UNOVA_ROUTE_7_boss_defeated",
                     "lines": ["A fierce wind tears across the route!", "Tornadus swoops down out of the storm!"]}}
ROUTE_7 = route(
    337, {9: _ball("Poke Ball by the south walkway", "ZINC", "b2_r7_zinc", name="a Zinc"),
          10: _ball("Poke Ball on the east walkway", "TM105", "b2_r7_tm81", name="TM105 X-Scissor"),
          11: _ball("Poke Ball in the west grass", "LEAF_STONE", "b2_r7_leaf_stone", name="a Leaf Stone"),
          12: _ball("Poke Ball by the walkway", "ELIXIR", "b2_r7_elixir", name="an Elixir"),
          16: _say("Hiker on the walkway", "If you stand still on the raised walkway, you'll fall off! ...Just kidding.")},
    {1: ["ROUTE 7"], 2: ["CELESTIAL TOWER", "A place of rest for innocent spirits"],
     3: ["TRAINER TIPS", "When your Pokemon is weaker than its opponent, it gets more Exp. Points from the battle."]},
    exits={"v": ("MISTRALTON_CITY", [(x, 63) for x in range(17, 26)]), "^": ("TWIST_MOUNTAIN_ENTRANCE", [(x, 0) for x in range(40, 56)]),
           "n": ("CELESTIAL_TOWER", [(11, 8)])},
    trainers={0: ("Lass Flo", 5), 1: ("Pokemon Breeder Marcus", 2), 2: ("Preschooler Greg", 2), 3: ("Preschooler Chrissy", 3),
              4: ("Twins Sola & Ana", 4), 6: ("Harlequin Pat", 1), 7: ("Harlequin Ian", 1), 8: ("Nursery Aide Hollie", 3),
              13: ("Youngster Cody", 1)},
    hidden={"14,2": "TINY_MUSHROOM", "32,19": "REVIVE"},
    scenes=[{"trigger": {"zone": [40, 19, 40, 21]}, "condition": ["not:b2_r7_mom_call"], "flag": "b2_r7_mom_call",
             "cast": [], "call": ["The Xtransceiver is ringing! {player_name} picked it up.",
                                  "Mom: Hi, sweetie! Did you know I used to work at the reception of Pokemon Centers?",
                                  "Mom: That's why I know: if your Pokemon are hurt, take them to a Center right away! "
                                  "Take care!"]}],
    rooms={"house_w": R7_HOUSE_W, "house_e": R7_HOUSE_E, "grotto": grotto_room(5, (9, 33))},
    inside={"6,36": "house_w", "34,18": "house_e", "9,33": "grotto"},
    extra_people=[(30, 22, TORNADUS)], title="Route 7")
_doors(ROUTE_7, ROUTE_7["inside"])
_wall(ROUTE_7, 32, 32, 63, 63)   # (Mistralton's block: the file's picture leaves it empty here)
ROUTE_7["edge_to"] = dict({"%d,63" % x: [min(max(x + 32, 51), 55), 33] for x in range(17, 26)},
                          **{"%d,0" % x: [min(max(x - 32, 12), 19), 30] for x in range(40, 56)})

# ------------------------------------------------------------------------------------------------------- Twist Mountain
TWIST_MOUTH = route(
    198, {0: _say("Marshal", "Marshal: I'm Marshal, one of the Elite Four! I can't let you into Twist Mountain. The inside "
                             "collapsed, and you can't get through!", condition=["not:beat_unova_champion"])},
    {1: ["TWIST MOUNTAIN", "Watch out for wild Pokemon."]},
    exits={"v": ("UNOVA_ROUTE_7", [(x, 31) for x in range(12, 20)]), "^": ("TWIST_MOUNTAIN", [(12, 10)])},
    scenes=[{"who": "Marshal", "trigger": {"zone": [10, 11, 23, 12]}, "condition": ["not:beat_unova_champion", "not:b2_twist_marshal"],
             "flag": "b2_twist_marshal", "approach": True, "lines": [
                 "Marshal: I'm Marshal, one of the Elite Four! You look like a Trainer with potential, but I can't let you "
                 "into Twist Mountain. The inside collapsed!",
                 "Marshal: You can't get through to Icirrus City, or across to Opelucid. Go and challenge Mistralton's Gym!"]}],
    title="Twist Mountain")
TWIST_MOUTH["edge_to"] = {"%d,31" % x: [x + 32, 1] for x in range(12, 20)}
TWIST_MOUTH["barred"] = [{"tiles": [[12, 10]], "until": {"flag_condition": "beat_unova_champion"}, "look": "unseen",
                          "lines": ["Marshal: The inside collapsed! It's not safe to go in right now."]}]
TWIST_MOUTH["gated_exits"] = {"TWIST_MOUNTAIN": ["beat_unova_champion"]}

# ------------------------------------------------------------------------------------------------------ Celestial Tower
# Five places: 1F (338) to 4F (341) and the roof (342). The file's stair warps sit off the walk grid (the floors are spiral
# ramps), so each floor's way up and way down are the ends of its two ramps as the floor's picture shows them.
CT_1F = route(
    338, {0: [{"text": "Professor Juniper", "action": "EVENT", "condition": ["not:b2_jet_badge", "not:b2_lucky_egg"],
               "_look": "sheet:b2_juniper.png", "event": {
                   "lines": ["Professor Juniper: Hi there! How were things with Skyla? You haven't got the Badge yet? Then I'll "
                             "keep up my field work till the plane's ready. Oh! Why don't you try this?",
                             "{player_name} received a Lucky Egg!",
                             "Professor Juniper: A Pokemon holding a Lucky Egg gets more Exp. Points in battle. Strong "
                             "Pokemon make it easier to fill your Pokedex!"],
                   "gift_item": {"LUCKY_EGG": 1}, "flag": "b2_lucky_egg"}},
              {"text": "Professor Juniper ", "action": "EVENT", "condition": ["b2_jet_badge", "not:b2_lucky_egg"],
               "_look": "sheet:b2_juniper.png", "event": {
                   "lines": ["Professor Juniper: Oh, right! How were things with Skyla? You won the Jet Badge! Then the plane "
                             "must be ready! Thanks for coming to get me. Take this as thanks!",
                             "{player_name} received a Lucky Egg!",
                             "Professor Juniper: OK! I'll be waiting for you at the Cargo Service in Mistralton!"],
                   "gift_item": {"LUCKY_EGG": 1}, "flag": "b2_lucky_egg"}},
              _say("Professor Juniper  ", "Professor Juniper: Celestial Tower is a giant memorial. Did the Ghost- and "
                                          "Psychic-types gather because it was built, or was it built where they lived?",
                   condition=["b2_lucky_egg", "not:b2_jet_badge"])],
          1: _say("Woman by the door", "This is Celestial Tower, where Pokemon are laid to rest..."),
          2: _say("Man by the stairs", "There's a big bell at the very top. They say ringing it pleases the spirits."),
          3: _say("Psychic by the graves", "...")},
    {}, exits={"v": ("UNOVA_ROUTE_7", [(10, 23), (11, 23), (12, 23)]), "^": ("CELESTIAL_TOWER_2F", [(8, 1), (9, 1), (10, 1)])},
    title="Celestial Tower")
CT_2F = route(
    339, {0: _ball("Poke Ball by the west graves", "HYPER_POTION", "b2_ct_hyper_potion", name="a Hyper Potion"),
          1: _ball("Poke Ball by the east graves", "TM107", "b2_ct_tm61", name="TM107 Will-O-Wisp"),
          2: _say("Woman by the graves", "Thanks to my Litwick's light, I can find my way!"),
          3: _say("Boy by the graves", "All I wanted was to raise the same Pokemon he did, and battle together...")},
    {}, exits={"v": ("CELESTIAL_TOWER", [(9, 19), (10, 19), (11, 19), (12, 19)]),
               "^": ("CELESTIAL_TOWER_3F", [(12, 1), (13, 1), (14, 1)])},
    trainers={4: ("Psychic Joyce", 3), 5: ("Pokéfan Jude", 4)}, title="Celestial Tower")
CT_3F = route(
    340, {0: _ball("Poke Ball by the graves", "REVIVE", "b2_ct_revive", name="a Revive"),
          1: _say("Woman by the ramp", "Not hearing the bell means no happily ever after for that couple...")},
    {}, exits={"v": ("CELESTIAL_TOWER_2F", [(5, 16), (6, 16), (7, 16)]), "^": ("CELESTIAL_TOWER_4F", [(9, 1), (10, 1), (11, 1), (12, 1)])},
    trainers={2: ("Psychic Micki", 1), 3: ("Psychic Bryce", 3), 4: ("Pokéfan Georgia", 2), 5: ("Nurse Dixie", 1)},
    title="Celestial Tower")
CT_4F = route(
    341, {0: _ball("Poke Ball by the west graves", "PP_UP", "b2_ct_pp_up", name="a PP Up"),
          1: _ball("Poke Ball by the east graves", "TM061", "b2_ct_tm65", name="TM061 Shadow Claw"),
          2: _say("Man by the ramp", "We were only thinking of ourselves, weren't we? Not of the Pokemon at our sides.")},
    {}, exits={"v": ("CELESTIAL_TOWER_3F", [(7, 15), (8, 15), (9, 15), (10, 15)]), "^": ("CELESTIAL_TOWER_ROOF", [(9, 1), (10, 1), (11, 1), (12, 1)])},
    trainers={3: ("Socialite Grace", 2), 4: ("Gentleman Daniel", 2), 5: ("Psychic Sarah", 2)}, title="Celestial Tower")
CT_ROOF = route(
    342, {}, {}, exits={"v": ("CELESTIAL_TOWER_4F", [(22, 14), (23, 14)])},
    hidden={"10,13": "GHOST_GEM"}, title="Celestial Tower")   # (the Black Fog: CELESTIAL_TOWER's route_menu, as every haunt's, 11-24)
# (Celestial Tower's floors: Black 2's camera 33 looks along the inside walls, and from it or our live camera the spiral floor
#  is lost. Jordan 11-24, "3D now": live 3D anyway, the floor fix on ROADMAP_UNOVA; they were drawn top-down before.)
def _bell_roof(m):
    """Celestial Tower's roof (11-26, the Journal's PT_FULL): the bell is a sign tile read from below it (walk_town reads a
    sign_event only on a "!"), and the pocket north of the stairs up from 4F (x 20-23, y 9-13: walled off from the roof) is
    walled in, so you come up beside the stairs on the roof side."""
    _put_char(m, 16, 10, "!")
    m["signs"] = [["It's Celestial Tower's bell."]]
    _wall(m, 20, 9, 23, 13)
    return m


_bell_roof(CT_ROOF)
CT_ROOF["sign_events"] = {"16,10": {"text": "The bell", "action": "EVENT", "event": {
    "lines": ["It's Celestial Tower's bell.", "{player_name} rang the bell...", "The sound of the bell reverberates through the area..."],
    "flag": "b2_celestial_bell"}}}


# ======================================================================================================== batch 7a (11-24)
# Lentimas Town (458: the Blue Shard tutor's house 459, the Center 460, the TM house 608), Reversal Mountain: the mountainside
# (461), the entrance chamber (531 / White 2 537: REVERSAL_MOUNTAIN_ENTRY), the main chamber (533 / 539: _INSIDE, with the lake
# room 532 / 538, Heatran's chamber 534 / 540 and the Undella room 536 / 542), the south passage (535 / 541: _SOUTH, out to the
# cliffs), each version's own layout as a story map; the Strange House (462 and its rooms: the house as the ghost moves the
# furniture). Story flags: b2_lentimas_flight -> b2_lentimas_juniper (Juniper's errand: Drayden) -> walk_bianca (she joins in
# the main chamber) -> b2_reversal_bianca_bye (the Undella room) -> visited_UNDELLA_TOWN. Strange House: b2_sh_ghost_1,
# b2_sh_ghost_2, b2_sh_lunar_wing.
LENTIMAS_SCENES = [
    {"trigger": "enter", "condition": ["b2_lentimas_flight", "not:b2_lentimas_juniper"], "flag": "b2_lentimas_juniper",
     "cast": [{"sheet": "b2_juniper.png", "from": [7, 17], "to": "player", "stay": True, "lines": [
         "Professor Juniper: Well, I suppose I should tell you why I brought you out here.",
         "Professor Juniper: Cheren told me a group calling itself Team Plasma plans to use legendary Pokemon to take over Unova.",
         "Professor Juniper: Unova has two legendary Dragon-type Pokemon, {legend} and {other_legend}. Two years ago each "
         "recognised a Trainer as a hero, and follows them. So Team Plasma shouldn't be able to use them..."]},
              {"sheet": "b2_bianca.png", "from": [9, 18], "to": "player", "stay": True, "lines": ["Bianca: That's true... What could they be planning?"]},
              {"as": 0, "lines": ["Professor Juniper: There's so much we don't know about them. Opelucid City's Gym Leader, "
                                  "Drayden, uses Dragon-types. He might know something.",
                                  "Professor Juniper: So that's why I brought you here: please go to Opelucid and hear what "
                                  "Drayden has to say. He's a Gym Leader, so he probably won't talk until you beat him!"],
               "leave": [6, 4]},
              {"as": 1, "lines": ["Bianca: I'll be in the volcano just beyond here! I'm investigating rumours of a rare "
                                  "Fire-type Pokemon in Reversal Mountain."], "leave": [30, 18]}]},
]
LENTIMAS_TUTOR = {"text": "Move Tutor", "action": "EVENT", "event": {
    "lines": ["I'm a Move Tutor, and Blue Shards are my passion! Bring me some and I'll teach your Pokemon a move."],
    "tutor": {"choices": ["LAST-RESORT", "IRON-DEFENSE", "MAGNET-RISE", "MAGIC-COAT", "BLOCK", "HYPER-VOICE", "ELECTROWEB",
                          "ICY-WIND", "IRON-TAIL", "ZEN-HEADBUTT", "AQUA-TAIL", "EARTH-POWER", "FOUL-PLAY", "SUPERPOWER",
                          "GRAVITY", "DRAGON-PULSE", "DARK-PULSE"],
              "costs": {m: {"BLUE_SHARD": n} for m, n in (
                  ("LAST-RESORT", 2), ("IRON-DEFENSE", 2), ("MAGNET-RISE", 4), ("MAGIC-COAT", 4), ("BLOCK", 6),
                  ("HYPER-VOICE", 6), ("ELECTROWEB", 6), ("ICY-WIND", 6), ("IRON-TAIL", 6), ("ZEN-HEADBUTT", 6),
                  ("AQUA-TAIL", 8), ("EARTH-POWER", 8), ("FOUL-PLAY", 8), ("SUPERPOWER", 10), ("GRAVITY", 10),
                  ("DRAGON-PULSE", 10), ("DARK-PULSE", 10))}},   # (Black 2's Lentimas tutor: Bulbapedia's walkthrough, Part 11)
    "cancel": ["Come back with more Blue Shards!"]}}
OUTSIDE.update({459: 458, 460: 458, 608: 458})
LENTIMAS = town(
    458, {6: _ball("Poke Ball by the runway", "FIRE_STONE", "b2_lentimas_fire_stone", name="a Fire Stone"),
          0: {"text": "Pilot by the runway", "action": "EVENT", "event": {
              "lines": ["Skyla's plane runs back to Mistralton whenever you need it. All aboard!"],
              "travel": "MISTRALTON_CITY", "land": ["cargo", 24, 21]}},
          1: _say("Man by the kilns", "Lentimas pottery is made from the volcano's clay. It's famous all over Unova!"),
          3: _say("Backpacker in town", "If the season changes, the view from the plane changes too!"),
          4: _say("Woman by the houses", "We only get what Skyla flies in. Still, there's nothing but beauty here."),
          7: _say("Maid by the runway", "Reversal Mountain's just east. People say a rare Pokemon lives deep inside...")},
    {7: ["LENTIMAS TOWN", "A town of pottery, at the foot of a volcano"]},
    {459: ("house", "tutor_house"), 460: ("center", "center"), 608: ("house", "tm_house")},
    {"tutor_house": room(459, {0: LENTIMAS_TUTOR,
                               1: _say("Woman by the tutor", "Hey, Trainer! Today's move is Magic Coat: it bounces back status "
                                                             "moves and stat drops!"),
                               2: _say("Boy in the house", "He'll teach anything for Blue Shards. Find them in the dust clouds!")},
                         {}, (18, 16)),
     "center": room(460, {6: {"text": "Pokémon Center", "action": "HEAL"}, 3: {"text": "Shop", "action": "SHOP"},
                          4: _say("Clerk ", "The counter on the left sells everyday items."),
                          5: _say("Clerk  ", "Specialty Poke Balls are over here!"),
                          10: {"text": "Mr. Medal", "action": "EVENT", "event": {"medal_rally": True}},
                          0: _say("Hiker in the Center", "Going to check the volcano too? It's the same kind as Stark Mountain in Sinnoh."),
                          2: _say("Battle Girl", "A cool mind feels no heat!")}, {}, (26, 16)),
     "tm_house": room(608, {2: _gift("Old man by the table", ["Hmm! You spoke to me... You're quite a Trainer. I like you! Take this TM!",
                                                              "{player_name} received TM023 Charge Beam!"],
                                     "TM023", "b2_lentimas_charge_beam",
                                     ["Charge Beam sometimes raises the user's Sp. Atk. Then its power goes up and up!"]),
                            0: _say("Woman in the house", "I was born here and I'll grow old here. I don't mind: I don't know anywhere else."),
                            1: _say("Man by the window", "There's nothing but beauty here, but Skyla brings what we don't have.")},
                       {}, (18, 26))},
    edges={">": ("REVERSAL_MOUNTAIN", [(31, y) for y in range(16, 21)])},
    scenes=LENTIMAS_SCENES, title="Lentimas Town")
LENTIMAS["edge_to"] = {"31,%d" % y: [1, y] for y in range(16, 21)}
for _r, _t in (("tutor_house", "House"), ("center", "Pokémon Center"), ("tm_house", "House")):
    LENTIMAS["rooms"][_r]["title"] = _t

# --- Reversal Mountain: the mountainside (461)
REVERSAL = route(
    461, {0: _ball("Poke Ball by the cave mouth", "FULL_HEAL", "b2_rm_full_heal", name="a Full Heal"),
          1: _ball("Poke Ball on the east cliff", "TM114", "b2_rm_tm30", name="TM114 Shadow Ball"),
          2: _ball("Poke Ball on the south cliff", "SMOKE_BALL", "b2_rm_smoke_ball", name="a Smoke Ball"),
          6: _ball("Poke Ball on the south cliff ", "ESCAPE_ROPE", "b2_rm_escape_rope", name="an Escape Rope")},
    {3: ["REVERSAL MOUNTAIN", "Ahead"]},
    exits={"<": ("LENTIMAS_TOWN", [(0, y) for y in range(15, 21)]), "^": ("REVERSAL_MOUNTAIN_ENTRY", [(14, 6), (15, 6)]),
           "s": ("REVERSAL_MOUNTAIN_SOUTH", [(33, 11), (33, 12), (27, 18), (28, 18)]), "n": ("STRANGE_HOUSE", [(43, 16)])},
    trainers={3: ("Cyclist Jeremiah", 1), 4: ("Cyclist Adelaide", 1)}, title="Reversal Mountain")
REVERSAL["split"] = True   # (the cliffs and the Strange House's side: reached from the south passage, as Black 2)
REVERSAL["edge_to"] = dict({"0,%d" % y: [30, min(max(y, 16), 20)] for y in range(15, 21)},
                           **{"33,11": [9, 7], "33,12": [9, 7], "27,18": [4, 15], "28,18": [4, 15]})


def _rm_entry(z, ball, out, up):
    m = route(z, {0: ball}, {}, exits={"v": ("REVERSAL_MOUNTAIN", [out]), "^": ("REVERSAL_MOUNTAIN_INSIDE", [up])},
              title="Reversal Mountain")
    m["edge_to"] = {"%d,%d" % out: [14, 6]}
    return m


RM_ENTRY = _rm_entry(531, _ball("Poke Ball in the entrance chamber", "MAX_REPEL", "b2_rm_max_repel", name="a Max Repel"), (17, 27), (21, 4))
RM_ENTRY["story_maps"] = [{"when": ["unova_version:WHITE_2"], "map": _rm_entry(
    537, _ball("Poke Ball in the entrance chamber", "MAX_REPEL", "b2_rm_max_repel", name="a Max Repel"), (16, 27), (20, 4))}]


def _rm_south(z, up, east, south):
    m = route(z, {}, {}, exits={"^": ("REVERSAL_MOUNTAIN_INSIDE", [up]), "v": ("REVERSAL_MOUNTAIN", [east, south])},
              title="Reversal Mountain")
    m["edge_to"] = {"%d,%d" % east: [33, 11], "%d,%d" % south: [27, 18]}
    return m


RM_SOUTH = _rm_south(535, (4, 2), (9, 7), (4, 15))
RM_SOUTH["story_maps"] = [{"when": ["unova_version:WHITE_2"], "map": _rm_south(541, (6, 2), (11, 7), (6, 15))}]

RM_BIANCA_JOIN = {"trigger": {"zone": [5, 8, 10, 11]}, "condition": ["b2_lentimas_juniper", "not:walk_bianca_met"],
                  "flag": "b2_reversal_bianca_met", "cast": [{"sheet": "b2_bianca.png", "from": [8, 9], "to": "player", "lines": [
                      "Bianca: {player_name}! You came! This mountain's full of wild Pokemon. Let's go through together!"],
                      "leave": [8, 9]}], "event": {"walk_partner": "bianca"}}
HEATRAN = {"text": "Heatran", "action": "BOSS", "color": "RED", "_look": "mon:485",
           "condition": ["beat_unova_champion", "not:reversal_heatran"],
           "boss": {"id": 485, "name": "Heatran", "level": 68, "victory_flag": "reversal_heatran",   # (the menu era's boss, kept)
                    "lines": ["The chamber's heat rises... Heatran crawls up out of the magma!", "Gwogobo gwobobobo!"]}}


def _rm_inside(z, rooms, ppl, hidden, trainers):
    lake_z, lake = rooms["lake"]
    heat_z, east_z = rooms["heatran"], rooms["east"]
    m = route(z, ppl, {}, exits={"<": ("REVERSAL_MOUNTAIN_ENTRY", [(4, 9)]), "v": ("REVERSAL_MOUNTAIN_SOUTH", [(8, 57)])},
              trainers=trainers, hidden=hidden, scenes=[RM_BIANCA_JOIN],
              rooms={"lake": room(lake_z, lake["people"], {}, lake["door"]),
                     "heatran": room(heat_z, {0: HEATRAN}, {}, (40, 49)),
                     "east": room(east_z, {}, {}, (91, 9), exits_extra={412: (">", "UNDELLA_TOWN")},
                                  scenes=[{"trigger": "enter", "condition": ["walk_bianca", "not:b2_reversal_bianca_bye"],
                                           "flag": "b2_reversal_bianca_bye",
                                           "cast": [{"sheet": "b2_bianca.png", "from": [6, 14], "to": "player", "lines": [
                                               "Bianca: Oh! Undella Town is right through here! I want to look around a bit more.",
                                               "Bianca: I'll do a little more research about Heatran! Thank you for coming with me. "
                                               "Be careful on the rest of your journey!"], "leave": [2, 4]}]}])},
              inside={"%d,%d" % lake["door"]: "lake", "40,49": "heatran", "91,9": "east"}, title="Reversal Mountain")
    _doors(m, m["inside"])
    for k in ("lake", "heatran", "east"):
        m["rooms"][k]["title"] = "Reversal Mountain"
    return m


OUTSIDE.update({531: -1, 537: -1, 535: -1, 541: -1, 532: 533, 534: 533, 536: 533, 538: 539, 540: 539, 542: 539})
_RM_SCIENTIST = {"text": "Scientist in the mountain", "action": "EVENT", "condition": ["habitat:REVERSAL_MOUNTAIN_INSIDE"], "event": {
    "lines": ["You've seen every Pokemon in Reversal Mountain? Amazing! Take this!", "{player_name} received TM057 False Swipe!"],
    "gift_item": {"TM057": 1}, "flag": "b2_rm_false_swipe", "done": ["False Swipe always leaves the target with at least 1 HP!"]}}
_RM_SCIENTIST_ASK = _say("Scientist in the mountain ", "Show me a completed Habitat List for Reversal Mountain and I'll reward you!",
                         condition=["not:habitat:REVERSAL_MOUNTAIN_INSIDE"])
RM_INSIDE = _rm_inside(
    533, {"lake": (532, {"door": (78, 46), "people": {
        0: _b2_battle("Pokemon Ranger Lewis", 515, "b2_rm_lewis", ["Pokemon Ranger Lewis: The volcano's a ranger's beat too! Battle!"],
                      ["Lewis: You're the real deal!"], ["Lewis: Look after the mountain's Pokemon!"]),
        1: _ball("Poke Ball by the lake", "TOXIC_ORB", "b2_rm_toxic_orb", name="a Toxic Orb")}}),
          "heatran": 534, "east": 536},
    {9: _ball("Poke Ball in the north tunnel", "PP_UP", "b2_rm_pp_up", name="a PP Up"),
     11: _ball("Poke Ball in the west tunnel", "NUGGET", "b2_rm_nugget", name="a Nugget"),
     8: _ball("Poke Ball in the east tunnel", "REVIVE", "b2_rm_revive", name="a Revive"),
     12: _ball("Poke Ball by Kiyo", "HYPER_POTION", "b2_rm_hyper_potion", name="a Hyper Potion"),
     10: _ball("Poke Ball in the dead end", "TM282", "b2_rm_tm69", name="TM282 Rock Polish"),
     16: [_RM_SCIENTIST, _RM_SCIENTIST_ASK]},
    {"8,38": "GREEN_SHARD", "84,36": "ELIXIR", "89,57": "STAR_PIECE", "51,19": "CALCIUM", "30,49": "BLUE_SHARD"},
    {0: ("Pokemon Ranger Eliza", 2), 1: ("Hiker Jared", 5), 2: ("Black Belt Corey", 1), 3: ("Ace Trainer Cora", 5),
     4: ("Backpacker Kumiko", 4), 5: ("Battle Girl Chan", 3), 6: ("Ace Trainer Ray", 5), 7: ("Doctor Derek", 1),
     14: ("Backpacker Kiyo", 6), 15: ("Hiker Markus", 6)})
RM_INSIDE["story_maps"] = [{"when": ["unova_version:WHITE_2"], "map": _rm_inside(
    539, {"lake": (538, {"door": (62, 29), "people": {
        0: _b2_battle("Pokemon Ranger Eliza", 518, "b2_rm_eliza", ["Pokemon Ranger Eliza: Magma or not, I patrol here! Battle!"],
                      ["Eliza: You're the real deal!"], ["Eliza: Look after the mountain's Pokemon!"]),
        1: _ball("Poke Ball by the magma", "FLAME_ORB", "b2_rm_flame_orb", name="a Flame Orb")}}),
          "heatran": 540, "east": 542},
    {10: _ball("Poke Ball in the north tunnel", "PP_UP", "b2_rm_pp_up", name="a PP Up"),
     11: _ball("Poke Ball in the east tunnel", "NUGGET", "b2_rm_nugget", name="a Nugget"),
     8: _ball("Poke Ball in the east chamber", "REVIVE", "b2_rm_revive", name="a Revive"),
     12: _ball("Poke Ball in the west tunnel", "HYPER_POTION", "b2_rm_hyper_potion", name="a Hyper Potion"),
     9: _ball("Poke Ball in the dead end", "TM282", "b2_rm_tm69", name="TM282 Rock Polish"),
     16: [_RM_SCIENTIST, _RM_SCIENTIST_ASK]},
    {"27,18": "ELIXIR", "39,16": "YELLOW_SHARD", "39,6": "CALCIUM", "57,32": "STAR_PIECE", "87,57": "RED_SHARD"},
    {0: ("Battle Girl Chan", 2), 1: ("Backpacker Kiyo", 5), 2: ("Black Belt Corey", 2), 3: ("Hiker Markus", 5),
     4: ("Pokemon Ranger Lewis", 2), 5: ("Ace Trainer Cora", 4), 6: ("Ace Trainer Ray", 5), 7: ("Doctor Derek", 1),
     14: ("Backpacker Kumiko", 4), 15: ("Hiker Jared", 5)})}]
RM_INSIDE["rooms"]["lake"]["hidden"] = {"26,12": "WATER_GEM"}
RM_INSIDE["story_maps"][0]["map"]["rooms"]["lake"]["hidden"] = {"6,6": "FIRE_GEM"}

# --- the Strange House: the ground floor as you find it (462), then as the furniture moves (511, 514), the library below (510,
# 512), the side rooms (569-572) and the room with the Lunar Wing (513). One place; each state a room on its own stairs.
OUTSIDE.update({510: 462, 511: -1, 512: -1, 513: -1, 514: -1, 569: -1, 570: -1, 571: -1, 572: -1})
_SH_SIGNS = {1: ["It's impossible to tell when this portrait was painted...", "Look closely: it's covered in scratches."],
             2: ["The portrait has fallen..."], 3: ["No one saw it change, but the picture now hangs upside down..."]}
_SH_BOOKS = {7: ["Rows and rows of old books about sleep and dreams."],
             1: ["There is a Pokemon called Cresselia in faraway Sinnoh. Its wings shine like the crescent moon and keep nightmares away."],
             2: ["There is a Pokemon called Darkrai in faraway Sinnoh. It drives people away with terrible nightmares."],
             3: ["Drowzee put others to sleep and eat their dreams. Eating nightmares can upset their stomachs."],
             4: ["Each Hypno carries a pendulum it swings to make people drowsy. They say one once took a child away..."],
             5: ["Dream Eater: the attacker eats a sleeping target's dream, and heals by half the damage."],
             6: ["Pokemon with the Forewarn Ability sense one of their opponent's moves."]}
_SH_GHOST = [{"trigger": "enter", "condition": ["not:b2_sh_ghost_1"], "flag": "b2_sh_ghost_1",
              "cast": [{"sheet": "b2_c15.png", "from": [21, 15], "to": [21, 15], "lines": [
                  "An everlasting dark dream... An endless dream of darkness...", "Dad, Mom, Abra... Where are you...?"],
                  "leave": [21, 15]}], "call": ["(The girl faded away...)"]}]
_SH_GHOST_2 = [{"trigger": "enter", "condition": ["not:b2_sh_ghost_2"], "flag": "b2_sh_ghost_2",
                "cast": [{"sheet": "b2_c15.png", "from": [18, 15], "to": [18, 15], "lines": [
                    "In the dark dream... I heard my dad's voice...", "Forget about the Lunar Wing... Please stay here with me..."],
                    "leave": [18, 15]}], "call": ["(The girl faded away...)"]}]
STRANGE_HOUSE = route(
    462, {}, _SH_SIGNS, exits={"v": ("REVERSAL_MOUNTAIN", [(17, 30), (18, 30), (19, 30)])},
    rooms={"library": room(510, {0: _ball("Poke Ball between the shelves", "SPELL_TAG", "b2_sh_spell_tag", name="a Spell Tag")},
                           _SH_BOOKS, (6, 19), stairs={511: (">", "ROOM:hall_2")}),
           "hall_2": room(511, {}, {1: ["The portrait has fallen..."], 2: _SH_SIGNS[2], 3: _SH_SIGNS[3]}, None,
                          stairs={512: ("<", "ROOM:library_2"), 510: (">", "ROOM:library"), 569: ("w", "ROOM:room_w"),
                                  570: ("e", "ROOM:room_e")},
                          exits_extra={461: ("v", "REVERSAL_MOUNTAIN")}, scenes=_SH_GHOST),
           "library_2": room(512, {0: _ball("Poke Ball by the east shelves", "DUSK_STONE", "b2_sh_dusk_stone", name="a Dusk Stone")},
                             _SH_BOOKS, None, stairs={511: ("<", "ROOM:hall_2"), 514: (">", "ROOM:hall_3")}),
           "hall_3": room(514, {}, {2: ["There are markings on the wall where the portrait hung..."],
                                    3: ["Could there be another painting behind the scratches?"]}, None,
                          stairs={512: (">", "ROOM:library_2"), 513: ("^", "ROOM:attic"), 571: ("w", "ROOM:room_w2"),
                                  572: ("e", "ROOM:room_e2")},
                          exits_extra={461: ("v", "REVERSAL_MOUNTAIN")}, scenes=_SH_GHOST_2),
           "attic": room(513, {0: {"text": "Lunar Wing", "action": "EVENT", "condition": ["not:b2_sh_lunar_wing"],
                                   "_look": "sheet:b2_item_ball.png", "event": {
                                       "lines": ["{player_name} found the Lunar Wing!",
                                                 "...Oh... The Lunar Wing... I can't take it now... But it'll be OK...",
                                                 "Please return the wing to the Pokemon it belongs to... I was waiting on the "
                                                 "bridge so I could return it myself..."],
                                       "gift_item": {"LUNAR_WING": 1}, "flag": "b2_sh_lunar_wing"}}},
                         {}, None, stairs={514: ("v", "ROOM:hall_3")}),
           "room_w": room(569, {0: _ball("Poke Ball in the west room", "FULL_HEAL", "b2_sh_full_heal", name="a Full Heal")}, {}, None,
                          stairs={511: ("v", "ROOM:hall_2")}),
           "room_e": room(570, {0: _b2_battle("Backpacker Boone", 390, "b2_sh_boone",
                                              ["Backpacker Boone: A haunted house? Perfect for a battle!"],
                                              ["Boone: Spooky! You win!"], ["Boone: Did you see something move just now?"])},
                          {}, None, stairs={511: ("v", "ROOM:hall_2")}),
           "room_w2": room(571, {0: _b2_battle("Psychic Lynette", 391, "b2_sh_lynette",
                                               ["Psychic Lynette: I sense a presence in this house... Let's battle!"],
                                               ["Lynette: I didn't sense that coming!"], ["Lynette: The girl... she's still waiting."])},
                           {}, None, stairs={514: ("v", "ROOM:hall_3")}),
           "room_e2": room(572, {0: _ball("Poke Ball in the east room", "RARE_CANDY", "b2_sh_rare_candy", name="a Rare Candy")}, {}, None,
                           stairs={514: ("v", "ROOM:hall_3")})},
    inside={"6,19": "library"}, title="Strange House")
_doors(STRANGE_HOUSE, STRANGE_HOUSE["inside"])
STRANGE_HOUSE["rooms"]["library"]["split"] = True   # (the shelves bar the east side the first time: the Dusk Stone waits for the second visit)
for _rn, _cut in (("library", ((6, 6), (22, 12), (23, 12))), ("library_2", ((12, 6), (19, 6)))):   # (shelves the furniture
    _lib = STRANGE_HOUSE["rooms"][_rn]                                                              #  keeps you from: no sign)
    _marks = [(x, y) for y, row in enumerate(_lib["art"]) for x, ch in enumerate(row) if ch == "!"]
    _lib["signs"] = [s for (x, y), s in zip(_marks, _lib.get("signs") or []) if (x, y) not in _cut]
    for _x, _y in _cut:
        _put_char(_lib, _x, _y, "c")
for _k in STRANGE_HOUSE["rooms"]:
    STRANGE_HOUSE["rooms"][_k]["title"] = "Strange House"


def _room_wild(m, area):   # (rooms on a route have no wild Pokemon unless given their own: the place's table, 11-24)
    tbl = (_AREA_DATA.get(area) or {}).get("wild_tables")
    if not tbl:
        return
    for _m in [m] + [sm["map"] for sm in m.get("story_maps") or []]:
        for r in (_m.get("rooms") or {}).values():
            r.setdefault("wild_tables", tbl)


_AREA_DATA = json.load(open(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "unova_area_data.json"),
                            encoding="utf-8"))["STORY_PROGRESSION"]
_room_wild(RM_INSIDE, "REVERSAL_MOUNTAIN_INSIDE")
_room_wild(STRANGE_HOUSE, "STRANGE_HOUSE")


# ======================================================================================================== batch 7b (11-24)
# Undella Town (412: the Center 413, the house 415, Caitlin's villa 416; the Undella Gate 372 north to Route 13), Undella Bay
# (240, by Surf), Route 13 (370, 128 x 128: Lacunosa's corner and its empty quarters walled; the houses 371 and 373; Hidden
# Grottoes 6 and 7), Lacunosa Town (406: the Center 407, houses 408, 409 the old woman's, 410, 411). Story flags:
# visited_UNDELLA_TOWN -> b2_lacunosa_juniper (Juniper and Bianca meet you) -> b2_lacunosa_tale (the old woman's tale) ->
# b2_lacunosa_zinzolin (with Hugh, against Zinzolin and a Grunt) -> visited_OPELUCID_CITY (batch 8).
OUTSIDE.update({413: 412, 415: 412, 416: 412, 372: 412, 414: 412})   # (414: the Marine Tube's building, batch 8b)
UNDELLA_TUBE = room(414, {
    2: [_say("Worker", "The Marine Tube is just ahead... but please wait a little longer. I'll be finished cleaning soon!",
             condition=["not:b2_opelucid_cheren"]),
        _say("Worker ", "The Marine Tube is ahead! Please enjoy the stunning scenery!", condition=["b2_opelucid_cheren"])],
    0: _say("Man who moved here", "I moved here just to be the first person through the Marine Tube."),
    3: _say("Woman by the sign", "The Marine Tube is an undersea tunnel. They built it on land, then sank it into the sea! Without "
                                 "Pokemon, it would've been impossible.")},
    {3: ["MARINE TUBE", "An undersea tunnel: Undella Town - Humilau City"]}, (32, 10), exits_extra={464: ("^", "MARINE_TUBE")})
UNDELLA_TUBE["title"] = "Marine Tube Gate"
UNDELLA_TUBE["barred"] = [{"tiles": [[x, 0] for x in range(25, 28)], "until": {"flag_condition": "b2_opelucid_cheren"},
                           "look": "unseen", "lines": ["Worker: Sorry, I'll be finished with the cleaning soon. Please wait!"]}]

UNDELLA_GATE = room(372, {0: _say("Maid in the gate", "The longest road in Unova... I heard it's Route 13."),
                          1: _say("Hiker in the gate", "I love clearing my path with Hidden Moves!")},
                    {1: ["UNDELLA GATE", "North: Route 13"]}, (48, 7), exits_extra={370: ("^", "UNOVA_ROUTE_13")})
UNDELLA_GATE["title"] = "Undella Gate"
UNDELLA = town(
    412, {5: _ball("Poke Ball by the west villa", "BERRY_JUICE", "b2_undella_berry_juice", name="a Berry Juice"),
          8: _say("Worker by the Marine Tube", "The Marine Tube runs under the bay to Humilau. We're still cleaning it: it's not open yet!",
                  condition=["not:b2_opelucid_cheren"]),
          9: _say("Ace Trainer on the beach", "Undellaaaaa!"),
          4: _say("Girl on the beach", "The Pokemon World Tournament... I wonder if Cynthia will enter too.")},
    {14: ["UNDELLA TOWN", "A town of villas by the bay"], 2: ["MARINE TUBE", "The undersea tunnel to Humilau City"], 1: ["UNDELLA TOWN"]},
    {413: ("center", "center"), 415: ("house", "house"), 416: ("house", "villa"), 372: ("gate", "gate", "UNOVA_ROUTE_13"),
     414: ("gate", "tube", "MARINE_TUBE")},
    {"center": room(413, {4: {"text": "Pokémon Center", "action": "HEAL"}, 2: {"text": "Shop", "action": "SHOP"},
                          1: _say("Clerk ", "The counter on the left sells everyday items."),
                          3: _say("Clerk  ", "Specialty Poke Balls are over here!"),
                          0: {"text": "Mr. Medal", "action": "EVENT", "event": {"medal_rally": True}},
                          8: _say("Woman by the PC", "Undella Bay's Abyssal Ruins have messages carved into their walls..."),
                          9: _say("Lady in the Center", "Somebody, somewhere, makes all these Poke Balls. Thank you, whoever you are!"),
                          10: _say("Man in sunglasses", "Heh heh... Would you pay $1,000 for a plain old Sitrus Berry? "
                                                        "If you agree with the price, that's what shopping's all about!")},
                    {}, (56, 11)),
     "house": room(415, {1: _say("Woman in the house", "I wonder why only the father of The Riches stayed here..."),
                         2: _say("Boy in the house", "The shops on Join Avenue are run by amazing Trainers. I'm getting excited!")},
                   {}, (24, 9)),
     "villa": room(416, {1: [   # (Cynthia: before the title her research; after it a battle, then once a day in spring - 11a)
         _say("Cynthia", "Cynthia: I'm staying at my friend's villa to research the Abyssal Ruins. Let's battle someday, Trainer.",
              condition=["not:beat_unova_champion"]),
         {"text": "Cynthia ", "action": "EVENT", "condition": ["beat_unova_champion", "not:b2_cynthia_beaten"],
          "event": {"lines": ["Cynthia: So you're Unova's new Champion. I'm Cynthia, Champion of Sinnoh.",
                              "Cynthia: I'd like to see your strength for myself. Shall we?"],
                    "battle": _b2(456, dialogue={"player_won": ["Cynthia: Wonderful! You and your Pokemon are truly in tune.",
                                                                "Cynthia: In spring I'm here every day. Come and battle again!"]}),
                    "flag": "b2_cynthia_beaten"}},
         {"text": "Cynthia  ", "action": "EVENT", "condition": ["b2_cynthia_beaten", "season:spring"],
          "event": {"lines": ["Cynthia: Spring by the sea... Shall we battle today too?"], "daily": True, "flag": "b2_cynthia_today",
                    "battle": _b2(456, dialogue={"player_won": ["Cynthia: Thank you. Let's battle again tomorrow."]}),
                    "done": ["Cynthia: That was a wonderful battle. Let's do it again tomorrow."]}},
         _say("Cynthia   ", "Cynthia: In spring I'll be here every day. The rest of the year the ruins keep me busy.",
              condition=["b2_cynthia_beaten", "not:season:spring"])]}, {}, (41, 9)),
     "gate": UNDELLA_GATE, "tube": UNDELLA_TUBE},
    edges={">": ("UNDELLA_BAY", [(63, y) for y in range(16, 25)]), "<": ("REVERSAL_MOUNTAIN_INSIDE", [(5, 11)]),
           "v": ("UNOVA_ROUTE_14", [(x, 31) for x in range(11, 53)])},
    hidden={"5,2": "SHINY_STONE", "29,19": "HEART_SCALE", "49,17": "PEARL", "15,29": "PEARL"},
    title="Undella Town")
UNDELLA["edge_to"] = {"63,%d" % y: [1, min(48 + y - 16, 55)] for y in range(16, 25)}
UNDELLA["gated_exits"] = {"UNOVA_ROUTE_14": ["beat_unova_champion"], "MARINE_TUBE": ["b2_opelucid_cheren"]}
UNDELLA["barred"] = [{"tiles": [[x, 31] for x in range(11, 53)], "until": {"flag_condition": "beat_unova_champion"},
                      "look": "unseen", "lines": ["The beach road south is closed off till the summer crowds go home."]}]
for _r, _t in (("center", "Pokémon Center"), ("house", "House"), ("villa", "Villa")):
    UNDELLA["rooms"][_r]["title"] = _t

JELLICENT = [{"text": "Jellicent", "action": "BOSS", "color": "RED", "_look": "mon:593",
              "condition": ["weekday:" + _d, "unova_version:" + _v],
              "boss": {"id": 593, "name": "Jellicent", "level": 40, "victory_flag": "b2_bay_jellicent",
                       "lines": ["Jelliiii! A Jellicent drifts up out of the bay!"]}}
             for _d, _v in (("mon", "BLACK_2"), ("thu", "WHITE_2"))]   # (Black 2: a male on Mondays; White 2: a female on Thursdays)
UNDELLA_BAY_MAP = route(
    240, {7: _ball("Poke Ball on the rocks", "DRACO_PLATE", "b2_bay_draco_plate", name="a Draco Plate"),
          6: _ball("Poke Ball on the sandbar", "SPLASH_PLATE", "b2_bay_splash_plate", name="a Splash Plate"),
          8: JELLICENT},
    {}, exits={"<": ("UNDELLA_TOWN", [(0, y) for y in range(48, 56)]), "w": ("UNOVA_ROUTE_13", [(0, y) for y in range(15, 32)]),
               "q": ("SEASIDE_CAVE", [(14, 6), (15, 6)])},   # (the file's door to 515, Seaside Cave)
    trainers={0: ("Ace Trainer Summer", 4), 1: ("Swimmer F Arissa", 6), 2: ("Swimmer M Matt", 3), 3: ("Swimmer M Bart", 3),
              4: ("Swimmer F Mitzi", 3), 5: ("Swimmer M Tim", 5)},
    hidden={"4,40": "HEART_SCALE"}, title="Undella Bay")
UNDELLA_BAY_MAP["gated_exits"] = {"SEASIDE_CAVE": ["b2_seaside_rocky"]}   # (Black Belt Rocky guards it from inside: batch 9a)
UNDELLA_BAY_MAP["barred"] = [{"tiles": [[14, 6], [15, 6]], "until": {"flag_condition": "b2_seaside_rocky"}, "look": "unseen",
                              "lines": ["Someone big is blocking the cave mouth from inside... with a lot of Roggenrola."]}]
UNDELLA_BAY_MAP["split"] = True   # (the bay: crossed by Surf, each shore its own way in)
UNDELLA_BAY_MAP["edge_to"] = dict({"0,%d" % y: [62, min(16 + y - 48, 24)] for y in range(48, 56)},
                                  **{"0,%d" % y: [126, 111 + y - 15] for y in range(15, 32)})

OUTSIDE.update({371: 370, 373: 370})
ROUTE_13 = route(
    370, {19: _ball("Poke Ball on the cliff top", "HYPER_POTION", "b2_r13_hyper_potion", name="a Hyper Potion"),
          18: _ball("Poke Ball by the stairs", "MAX_ETHER", "b2_r13_max_ether", name="a Max Ether"),
          26: _ball("Poke Ball past the small trees", "BLUE_SHARD", "b2_r13_blue_shard", name="a Blue Shard"),
          17: _ball("Poke Ball on the beach", "STAR_PIECE", "b2_r13_star_piece", name="a Star Piece"),
          20: _ball("Poke Ball by the dunes", "TM120", "b2_r13_tm29", name="TM120 Psychic"),
          16: _ball("Poke Ball in the sand", "RED_SHARD", "b2_r13_red_shard", name="a Red Shard"),
          23: _ball("Poke Ball by the water", "LUXURY_BALL", "b2_r13_luxury_ball", name="a Luxury Ball"),
          22: _ball("Poke Ball on the shore", "ULTRA_BALL", "b2_r13_ultra_ball", name="an Ultra Ball"),
          15: _ball("Poke Ball by the gate", "MAX_REPEL", "b2_r13_max_repel", name="a Max Repel"),
          13: {"text": "Treasure hunter", "action": "EVENT", "event": {"world": "unova_story", "daily_gift": {
              "key": "b2_r13_treasure", "items": ["BLUE_FLUTE", "RED_FLUTE", "YELLOW_FLUTE", "BLACK_FLUTE", "WHITE_FLUTE"],
              "done": ["I'll be hunting for treasure here tomorrow, too. Stop by if you have time!"]},
              "lines": ["What am I doing? Hunting for TREASURE! Things get buried in the sand dunes.",
                        "I just found something, but it's the same one as before. You have it!"]}}},
    {1: ["ROUTE 13", "Lacunosa Town - Undella Town"], 2: ["ROUTE 13"],
     3: ["TRAINER TIPS", "Change your Trainer Card's type to change how other players see you!"]},
    exits={"<": ("LACUNOSA_TOWN", [(32, y) for y in range(14, 20)]), "n": ("LACUNOSA_TOWN", [(x, 32) for x in range(20, 24)]),
           "^": ("GIANT_CHASM", [(x, 0) for x in range(46, 50)]), ">": ("UNDELLA_BAY", [(127, y) for y in range(111, 128)]),
           "v": ("UNDELLA_TOWN", [(112, 127)])},
    trainers={5: ("Ace Trainer Angi", 4), 6: ("Fisherman Jones", 1), 7: ("Fisherman Damon", 1), 8: ("Pokemon Ranger Daryl", 4),
              9: ("Fisherman Vince", 1), 10: ("Ace Trainer Miguel", 3), 11: ("Fisherman Leroy", 1), 12: ("Parasol Lady Laura", 5),
              14: ("Pokemon Ranger Dianne", 1), 24: ("Battle Girl Alize", 6), 25: ("Black Belt Wesley", 2)},
    hidden={"58,74": "BIG_PEARL", "40,106": "ZINC", "58,48": "PEARL", "92,105": "HEART_SCALE", "57,24": "HEART_SCALE"},
    rooms={"house_w": room(371, {0: {"text": "Woman with a Pokemon", "action": "EVENT", "event": {
               "lines": ["This Pokemon used to deliver Mail to everyone! I know: I'll give you what it brought me!"],
               "stages": [{"ready": ["unova_version:BLACK_2"], "gift_item": {"POWER_LENS": 1}, "flag": "b2_r13_power_item",
                           "lines": ["You received a Power Lens!"]},
                          {"ready": ["unova_version:WHITE_2"], "gift_item": {"POWER_BAND": 1}, "flag": "b2_r13_power_item",
                           "lines": ["You received a Power Band!"]}],
               "then": {"lines": ["It doesn't matter to this Pokemon if it isn't good at battles!"]}}},
                                 2: _say("Boy in the house", "I hope a new winner has emerged in the PWT!"),
                                 3: _say("Woman by the window", "I'd like to go to Pokestar Studios. I'm a fan of Mr. Stu Deeoh!")},
                           {}, (4, 47)),
           "house_e": room(373, {0: _say("Man with a Panpour", "Team Plasma's old words got to me, so I keep my Pokemon out of their "
                                                              "Poke Balls. But Panpour doesn't listen to me at all..."),
                                 1: _say("Chatot", "Chatot: Chatttteeeer!!"),
                                 2: _say("Woman in the house", "Poke Balls made it possible for everyone to be with Pokemon. Everyone...")},
                           {}, (37, 74)),
           "grotto": grotto_room(7, (37, 41)), "grotto2": grotto_room(6, (59, 13))},
    inside={"4,47": "house_w", "37,74": "house_e", "37,41": "grotto", "59,13": "grotto2"},
    title="Route 13")
_doors(ROUTE_13, ROUTE_13["inside"])
for _x, _y in ((42, 35), (43, 36), (59, 110)):   # (Black 2's small trees: Cut)
    _put_char(ROUTE_13, _x, _y, "2")
for _x, _y in ((48, 15), (48, 94)):              # (Black 2's rocks: Rock Smash)
    _put_char(ROUTE_13, _x, _y, "0")
for _box in ((0, 0, 31, 31), (64, 0, 127, 63), (0, 64, 31, 127), (96, 64, 127, 95)):   # (Lacunosa's corner and the empty quarters)
    _wall(ROUTE_13, *_box)
_put_char(ROUTE_13, 50, 90, ".")   # (the Red Shard's pocket: our walk grid shuts it off by one tile; opened to the path below. Check)
ROUTE_13["split"] = True
ROUTE_13["gated_exits"] = {"GIANT_CHASM": ["beat_unova_champion"]}
ROUTE_13["edge_to"] = dict({"32,%d" % y: [30, y] for y in range(14, 20)}, **{"%d,32" % x: [min(x, 22), 30] for x in range(20, 24)},
                           **{"127,%d" % y: [1, 15 + y - 111] for y in range(111, 128)})
for _r in ("house_w", "house_e"):
    ROUTE_13["rooms"][_r]["title"] = "House"

LACUNOSA_HUGH = {"name": "{rival_name}", "class": "PKMN_TRAINER", "sprite": "hugh.png", "team": _b2(701)["team"],
                 "levels": _b2(701)["levels"],
                 "team_choice": {s: _TEAMS[str(t)]["team"] for s, t in zip(("495", "498", "501"), (701, 702, 703))}}
LACUNOSA_SCENES = [
    {"trigger": "enter", "condition": ["visited_UNDELLA_TOWN", "not:b2_lacunosa_juniper"], "flag": "b2_lacunosa_juniper",
     "cast": [{"sheet": "b2_juniper.png", "from": [18, 11], "to": "player", "stay": True, "lines": [
         "Professor Juniper: Hi there, {player_name}! Straight past Lacunosa is the road to Opelucid. But first, there's "
         "something I want you two to hear."]},
              {"sheet": "b2_bianca.png", "from": [18, 10], "to": "player", "lines": [
                  "Bianca: Hee hee! I used Fly, so I beat you here. Thanks for your help in Reversal Mountain!"],
               "leave": [12, 10]},
              {"as": 0, "lines": ["Professor Juniper: You'll see soon enough. The house up north. Hurry now!"], "leave": [12, 10]}]},
    {"trigger": {"zone": [6, 24, 12, 27]}, "condition": ["b2_lacunosa_tale", "not:b2_lacunosa_zinzolin"], "flag": "b2_lacunosa_hugh",
     "cast": [{"sheet": "b2_hugh.png", "from": [9, 25], "to": "player", "stay": True, "lines": [
         "{rival_name}: {player_name}! I heard Team Plasma was around here..."]},
              {"sheet": "b2_c302.png", "from": [0, 25], "to": [4, 25], "stay": True, "lines": [
                  "Zinzolin: Ohhh, so the children from the frigate are here as well. How vexing.",
                  "Zinzolin: The creature of the Giant Chasm will freeze Unova solid, and Team Plasma will rule it!"]},
              {"sheet": "b2_plasma_grunt_m.png", "from": [0, 26], "to": [4, 26], "stay": True, "lines": ["Grunt: Lord Zinzolin, leave them to us!"]},
              {"as": 0, "lines": ["{rival_name}: Not a chance! {player_name}, help me take them down!"]}],
     "event": {"flag": "b2_lacunosa_zinzolin",
               "battle": _b2(704, battle_options={"double": True, "partner": LACUNOSA_HUGH, "second_trainer": _b2(705)},
                             dialogue={"player_won": ["Zinzolin: Ugh... Fine. We have what we came to learn. Away!",
                                                      "{rival_name}: Hey! Get back here! ...{player_name}, I'm going after them!"],
                                       "player_lost": ["Zinzolin: Children should be in bed before dark."]})}},
]
OUTSIDE.update({407: 406, 408: 406, 409: 406, 410: 406, 411: 406})
LACUNOSA = town(
    406, {13: _ball("Poke Ball by the west wall", "FULL_HEAL", "b2_lacunosa_full_heal", name="a Full Heal"),
          0: _say("Old man by the gate", "Lacunosa's walls keep out what comes at night. Nobody goes outside after dark here."),
          1: _say("Girl in town", "The scary monster from the big hole is really a Pokemon, isn't it?"),
          4: _say("Parasol Lady", "Everyone here lives by the rules, from waking up to going to sleep."),
          5: _say("Woman by the Center", "Be home before dark! That's the rule in Lacunosa.")},
    {7: ["LACUNOSA TOWN", "A town that keeps its rules"]},
    {407: ("center", "center"), 408: ("house", "house_sw"), 409: ("house", "elder"), 410: ("house", "house_n"),
     411: ("house", "house_ne")},
    {"center": room(407, {4: {"text": "Pokémon Center", "action": "HEAL"}, 1: {"text": "Shop", "action": "SHOP"},
                          2: _say("Clerk ", "The counter on the left sells everyday items."),
                          3: _say("Clerk  ", "Specialty Poke Balls are over here!"),
                          0: {"text": "Mr. Medal", "action": "EVENT", "event": {"medal_rally": True}},
                          10: _say("Psychic by the PC", "Every Gym Badge tells the story of a hard-won battle. Treasure them!")},
                    {}, (20, 24)),
     "house_sw": room(408, {0: _say("Ace Trainer", "My Pokemon is much stronger than me... Poke Balls are amazing."),
                            3: _say("Girl in the house", "Mom says if I stay out after dark, the monster from the big hole will come for me...")}, {}, (8, 24)),
     "elder": room(409, {0: _say("Old woman", "That old tale? Come in, dearies.")}, {}, (12, 9),
                   scenes=[{"trigger": "enter", "condition": ["b2_lacunosa_juniper", "not:b2_lacunosa_tale"], "flag": "b2_lacunosa_tale",
                            "cast": [], "call": [
                                "Old woman: Behind Lacunosa there's a mighty big hole: the Giant Chasm.",
                                "Bianca: Cheren says the temperature around it dropped to minus 58 degrees!",
                                "Old woman: Long ago a meteorite fell and made it. A terrible Pokemon was hidden inside.",
                                "Old woman: When darkness falls it comes, with a freezing wind. It freezes everything, and eats "
                                "people and Pokemon...",
                                "Old woman: So our ancestors built walls round the town, and made a rule: nobody goes out after dark.",
                                "Professor Juniper: A power to freeze everything... It could rival the legendary dragons.",
                                "Professor Juniper: And the same minerals were found in Dragonspiral Tower and the Giant Chasm..."]}]),
     "house_n": room(410, {0: _say("Woman in the house", "Going out at night is dangerous. Maybe stay inside in the afternoon too!")},
                     {}, (17, 9)),
     "house_ne": room(411, {0: _say("Parasol Lady", "There are so many people in the world, and so many ideas. I'd love to meet them all!"),
                            2: _say("Businessman", "My work keeps me busy, but I'm home at night. I'm a super businessman!"),
                            1: _ball("Poke Ball by the table", "METRONOME", "b2_lacunosa_metronome", name="a Metronome")},
                      {}, (27, 5))},
    edges={">": ("UNOVA_ROUTE_13", [(31, y) for y in range(14, 20)]), "v": ("UNOVA_ROUTE_13", [(x, 31) for x in range(20, 23)]),
           "<": ("UNOVA_ROUTE_12", [(0, y) for y in range(25, 32)])},
    scenes=LACUNOSA_SCENES, title="Lacunosa Town")
LACUNOSA["edge_to"] = dict({"31,%d" % y: [33, y] for y in range(14, 20)}, **{"%d,31" % x: [x, 33] for x in range(20, 23)})
for _r, _t in (("center", "Pokémon Center"), ("house_sw", "House"), ("elder", "House"), ("house_n", "House"), ("house_ne", "House")):
    LACUNOSA["rooms"][_r]["title"] = _t


# ======================================================================================================== batch 8a (11-24)
# Route 12 (368), the Bridge Gates (369 east, 366 west), Village Bridge (255: its houses 256-261, the singer's room under the
# bridge 605), Route 11 (365: the trailer 367; Virizion), Opelucid City (120; White 2's look 615; frozen 617 / White 2 618:
# rooms 121 Gym, 122 Center, 123 / 124 Drayden's house, 125 / 126, 127 / 128, 129 / 130, 134 / 135, the gates 131 west and
# 133 east). Story flags: visited_OPELUCID_CITY -> b2_opelucid_iris (Iris at the east gate) -> b2_legend_badge -> b2_drayden_lead
# (Drayden outside the Gym) -> b2_drayden_tale (his house: the dragons, Kyurem, the DNA Splicers; the Plasma Frigate's ice:
# b2_opelucid_frozen) -> b2_opelucid_ice (Zinzolin's demand) -> b2_ope_grunt_1..3 -> b2_opelucid_zinzolin -> b2_splicers_stolen
# -> b2_opelucid_shadow -> b2_opelucid_cheren (Cheren's call: Humilau). The ice melts with b2_opelucid_thawed (batch 9).
# Side: Stonewall's 1,000th battle (b2_vb_stonewall), the singer (b2_vb_singer -> b2_vb_sitrus), the Hip Waders' daily catch,
# the rest house, Virizion (Route 11, Lv 45: Jordan 11-24, as Black 2), the Musical fan's four Props, the Draco Meteor tutor.
OUTSIDE.update({256: 255, 257: 255, 258: 255, 259: 255, 260: 255, 261: 255, 605: 255, 369: 255, 366: 255, 367: 365})
R12_GATE = room(369, {3: _say("Girl in the gate", "My Minccino! Grandpa caught it for me. Tail Slap is its specialty!"),
                      2: _say("Minccino", "Minccino: Chichino!"),
                      1: _say("Boy in the gate", "I did my best to pick a Pokemon that's cute AND strong!"),
                      0: _say("Worker in the gate", "...Sorry. I ended up losing my uniform.")},
                 {1: ["BRIDGE GATE", "East: Route 12  West: Village Bridge"]}, (93, 31), exits_extra={368: (">", "UNOVA_ROUTE_12")})
R12_GATE["title"] = "Bridge Gate"
R11_GATE = room(366, {0: _say("Guard", "Village Bridge is a bridge with a whole village on it! That's what I think, anyway!"),
                      1: _say("Woman in the gate", "Village Bridge's Dark musicians aren't half bad...")},
                {1: ["BRIDGE GATE", "West: Route 11  East: Village Bridge"]}, (2, 31), exits_extra={365: ("<", "UNOVA_ROUTE_11")})
R11_GATE["title"] = "Bridge Gate"

ROUTE_12 = route(
    368, {4: _ball("Poke Ball by the trees", "TIMER_BALL", "b2_r12_timer_ball", name="a Timer Ball"),
          5: _ball("Poke Ball on the hill", "PP_UP", "b2_r12_pp_up", name="a PP Up"),
          6: _ball("Poke Ball by the gate", "MAX_POTION", "b2_r12_max_potion", name="a Max Potion"),
          7: _ball("Poke Ball in the grass", "GREEN_SHARD", "b2_r12_green_shard", name="a Green Shard"),
          8: _ball("Poke Ball up the slope", "YELLOW_SHARD", "b2_r12_yellow_shard", name="a Yellow Shard")},
    {1: ["ROUTE 12", "Lacunosa Town - Village Bridge"], 2: ["ROUTE 12"],
     3: ["TRAINER TIPS", "Press SELECT while sorting your PC Boxes to move Pokemon around more easily!"]},
    exits={">": ("LACUNOSA_TOWN", [(63, y) for y in range(25, 32)]), "<": ("VILLAGE_BRIDGE", [(7, y) for y in range(14, 17)])},
    trainers={0: ("Backers Cleo & Rio", 6), 1: ("Backers Cleo & Rio", 6), 2: ("Black Belt Jeriel", 5), 3: ("Battle Girl Azra", 2)},
    hidden={"47,14": "RARE_CANDY", "27,5": "MAX_REPEL", "54,3": "ULTRA_BALL"}, title="Route 12")
ROUTE_12["edge_to"] = {"63,%d" % y: [1, y] for y in range(25, 32)}
LACUNOSA["edge_to"].update({"0,%d" % y: [62, y] for y in range(25, 32)})

VB_STONEWALL = {"text": "Gentleman Stonewall", "action": "EVENT", "condition": ["not:b2_vb_stonewall"], "event": {
    "lines": ["Wait! Waaait! You're my 1,000th opponent! I've won 999 in a row. Battle me!",
              "Gwa ha ha! Fledgling or not, you'll be my 1,000th win in a row!"],
    "battle": _b2(177, dialogue={"player_won": ["Two years of winning... and now it's over...",
                                                "But I declare it now: I'll start again, and win 1,000 in a row!"]}),
    "flag": "b2_vb_stonewall", "done": ["I won't battle you next time, though. You'd only break my streak."]}}
VB_HOUSES = {
    "house_1": room(256, {0: _say("Old man", "My great-great-great-grandfather and his Gurdurr built this bridge together."),
                          1: _say("Boy", "I'll be a stonecutter like Grandpa! Strong Pokemon will help me!"),
                          2: _say("Woman", "If everyone had let their Pokemon go, nobody could have built a bridge like this.",
                                  "People and Pokemon belong together. That's all there is to it.")}, {}, (14, 27)),
    "bakery": room(257, {0: {"text": "Baker Chris", "action": "EVENT", "event": {"stages": [
                             {"ready": ["not:b2_vb_baker"], "flag": "b2_vb_baker",
                              "lines": ["Oh! You're new here, aren't you? Then let's battle without a word! Ready?"],
                              "battle": _b2(335, dialogue={"player_won": ["Wow! You trust your Pokemon, and it shows!"]})},
                             {"ready": ["b2_vb_baker", "beat_unova_champion", "world:unova_story:party_ability:HONEY-GATHER"],
                              "flag": "b2_vb_baker_honey", "gift_item": {"MAGOST_BERRY": 1, "RABUTA_BERRY": 1, "NOMEL_BERRY": 1},
                              "lines": ["That Pokemon gathers Honey! Thank you! This is a token of my thanks."]}],
                             "then": {"lines": ["I want to bake bread with tons of Honey! Show me a Pokemon with Honey Gather!"]}}},
                         1: _say("Woman at the table", "I'm hooked on Village Sandwiches! I come here every day!"),
                         2: _say("Girl with a sandwich", "Pokemon make the cutest faces when they bite a sandwich!"),
                         3: _say("Boy eating", "I'm so happy I can eat with my Pokemon."),
                         4: _say("Emolga", "Emolga: Myu myuweee."), 5: _say("Swadloon", "Swadloon: Skwee weep..."),
                         6: _say("Croagunk", "Croagunk: Kroooko!")},
                   {}, (21, 27)),
    "waders": room(258, {0: {"text": "Hip Waders fisherman", "action": "EVENT", "event": {"world": "unova_story", "daily_catch": {
                             "key": "b2_hip_waders", "species": [550, 318, 183, 418, 118, 129, 339, 592],
                             "gift": {"NET_BALL": 3, "DIVE_BALL": 2},
                             "ask": ["Yo, Trainer! I'm in the Hip Waders, a fishing club. You're our Member No. 2 now!",
                                     "Today's Official Catch of the Day is {species}! Catch one today and show it to me!"],
                             "won": ["Oh! A great {species}! That's our Member No. 2! Take these!"],
                             "done": ["Tomorrow's a new day, with a new Catch of the Day!"]}}}},
                   {}, (68, 27)),
    "house_4": room(259, {0: _say("Pokemon Breeder", "I wonder if veteran Pokemon raise the young ones."),
                          1: _say("Man by the table", "I wish someone would raise me like this. Three meals and a nap every day."),
                          2: _say("Boy with a Ducklett", "Follow me, Ducklett!"), 3: _say("Ducklett", "Ducklett: Quak!"),
                          4: _say("Snorlax doll", "Buuuurp!")}, {}, (28, 27)),
    "house_5": room(260, {0: _say("Woman", "A woman lived here with a group of Patrat. I wonder where they went."),
                          1: _say("Man", "Shall we move in here? The musicians are always nearby. We've been indecisive for two years!")},
                    {}, (76, 27)),
    "rest": room(261, {0: {"text": "Woman in the rest house", "action": "EVENT", "event": {"heal": True, "lines": [
                           "Oh, your Pokemon look tired. Don't be shy. Take a nice long rest!", "...",
                           "Both you and your Pokemon look full of energy!"]}},
                       1: _say("Gothita", "Gothita: Gothoo.")}, {}, (83, 27)),
    "singer": room(605, {0: {"text": "Girl practising", "action": "EVENT", "event": {
                             "lines": ["Behbehbeh... Bwooo! Eeek!", "I'm practising! Get out!!"], "flag": "b2_vb_singer",
                             "done": ["I'm practising! Get out!!"]}}},
                     {}, (30, 39)),
}
for _r, _t in (("house_1", "House"), ("bakery", "Village Bridge Restaurant"), ("waders", "House"), ("house_4", "House"),
               ("house_5", "House"), ("rest", "Rest House"), ("singer", "Under the Bridge")):
    VB_HOUSES[_r]["title"] = _t
VB_MUSIC = ["vb_music_flute", "vb_music_guitar", "vb_music_beatbox", "vb_music_enka"]


def _vb_musician(name, flag, on, off):
    """Village Bridge's musicians, as Black 2 (11-25: Systems' layered h_04, main 74b202a90): talk once and their part joins
    the town's music (0xA3 n), again and it stops (0xA4 n); the flags last only while you're here (VB_ENTER clears them)."""
    return [{"text": name, "action": "EVENT", "condition": ["not:" + flag], "event": {"world": "unova_story", "toggle": flag,
                                                                                     "lines": on + ["%s's part joins the music!" % name]}},
            {"text": name + " ", "action": "EVENT", "condition": [flag], "event": {"world": "unova_story", "toggle": flag,
                                                                                   "lines": off}}]


VB_ENTER = {"trigger": "enter", "every": True, "cast": [], "event": {"world": "unova_story", "clear": VB_MUSIC}}


VILLAGE_BRIDGE_MAP = route(
    255, {12: _ball("Poke Ball by the river", "ULTRA_BALL", "b2_vb_ultra_ball", name="an Ultra Ball"),
          13: _ball("Poke Ball on the bank", "HEART_SCALE", "b2_vb_heart_scale", name="a Heart Scale"),
          14: _ball("Poke Ball by the court", "BIG_PEARL", "b2_vb_big_pearl", name="a Big Pearl"),
          15: _ball("Poke Ball on the island", "CARBOS", "b2_vb_carbos", name="a Carbos"),
          16: _ball("Poke Ball by the tennis court", "RARE_CANDY", "b2_vb_rare_candy", name="a Rare Candy"),
          17: _ball("Poke Ball by the trees", "BLUE_SHARD", "b2_vb_blue_shard", name="a Blue Shard"),
          8: VB_STONEWALL,
          3: {"text": "Runner on the bridge", "action": "EVENT", "event": {"world": "unova_story", "runner": "b2_vb_runner"}},
          1: _vb_musician("Derleth", "vb_music_flute", ["Derleth: Fweet fweet... Fweeeeet...",
                          "Derleth: Whistle tunes and complaints about life. That's all that comes out of me. This bridge is where "
                          "we complainers meet."], ["Derleth: ...Fweet. That's enough complaining for now."]),
          2: _vb_musician("Aickman", "vb_music_guitar", ["Aickman: This sound! Doesn't it get to your heart?",
                          "Aickman: I know my sound doesn't fit this town. But I can't change my style."],
                          ["Aickman: Taking a break. Even my guitar needs to breathe."]),
          0: _vb_musician("Russo", "vb_music_beatbox", ["Russo: La la la... Ahem! This microphone's all screwy. I can sing real "
                          "good, promise!"], ["Russo: ...Ahem. Saving my voice."]),
          11: _vb_musician("Koontz", "vb_music_enka", ["Koontz: Singing gives life to my spirit. Will you listen to the voice of "
                           "my spirit?"], ["Koontz: My spirit rests a while."]),
          10: _say("Boy by the court", "My favourite thing these days is the PWT!"),
          9: _say("Hoopster fan", "Practise as if it were a real game! Play the real game as if it were practice!"),
          23: _say("Traveller", "I'll cross every bridge in Unova! Even the Marine Tube from Undella Town!"),
          22: [{"text": "Girl on the bridge", "action": "EVENT", "condition": ["b2_vb_singer"], "event": {
                    "lines": ["I hear a sound from somewhere... Sometimes sad, sometimes a little goofy. A ghost?",
                              "What? A girl practising music in that room below? I see! Thank you! Take these!"],
                    "gift_item": {"SITRUS_BERRY": 5}, "flag": "b2_vb_sitrus",
                    "done": ["A girl practising music... So that was the voice!"]}},
               _say("Girl on the bridge ", "I hear a sound from somewhere. Sometimes sad, sometimes goofy... Could it be a ghost?",
                    condition=["not:b2_vb_singer"])],
          18: _say("Woman by the stairs", "Keep somebody's secret. Otherwise, your secret will be out.")},
    {1: ["VILLAGE BRIDGE", "A village on a bridge"], 2: ["VILLAGE BRIDGE RESTAURANT", "Village Sandwiches are our specialty!"],
     3: ["VILLAGE BRIDGE"]},
    exits={},
    trainers={4: ("Smasher Lizzy", 1), 5: ("Youngster Karl", 1), 6: ("Fisherman Dean", 1), 7: ("Artist Gough", 4),
              19: ("Hoopster Derrick", 1), 20: ("Hoopster Nicolas", 1), 21: ("Smasher Amy", 1)},
    hidden={"4,11": "PP_UP", "6,47": "MAX_ETHER", "72,8": "BIG_MUSHROOM"},
    rooms=dict(VB_HOUSES, gate_e=R12_GATE, gate_w=R11_GATE),
    inside={"14,27": "house_1", "21,27": "bakery", "28,27": "house_4", "68,27": "waders", "76,27": "house_5", "83,27": "rest",
            "30,39": "singer", **{"93,%d" % y: "gate_e" for y in range(31, 34)}, **{"2,%d" % y: "gate_w" for y in range(31, 34)}},
    scenes=[VB_ENTER, {"trigger": {"zone": [56, 29, 64, 29]}, "condition": ["not:b2_vb_stonewall"], "who": "Gentleman Stonewall",
             "every": True, "lines": ["Wait! You can't go any further unless you battle me! And no using Surf to get round me!"],
             "push": [0, 1]}],
    title="Village Bridge")
_doors(VILLAGE_BRIDGE_MAP, VILLAGE_BRIDGE_MAP["inside"])

VIRIZION = {"text": "Virizion", "action": "BOSS", "color": "RED", "_look": "mon:640", "condition": ["not:b2_r11_virizion"],
            "boss": {"id": 640, "name": "Virizion", "level": 45, "victory_flag": "b2_r11_virizion",
                     "lines": ["Kikwaaaa! Virizion leaps down from the cliff, as if it had been waiting for you!"]}}
def _route11(z):
    return route(
        z, {1: _ball("Poke Ball on the cliff", "RAZOR_FANG", "b2_r11_razor_fang", name="a Razor Fang"),
              2: _ball("Poke Ball by the gate", "ZINC", "b2_r11_zinc", name="a Zinc"),
              3: _ball("Poke Ball by the river", "FULL_HEAL", "b2_r11_full_heal", name="a Full Heal")},
        {1: ["ROUTE 11", "Opelucid City - Village Bridge"], 2: ["VILLAGE BRIDGE AHEAD"]},
        exits={"<": ("OPELUCID_CITY", [(6, y) for y in range(14, 17)]), ">": ("VILLAGE_BRIDGE", [(55, y) for y in range(14, 17)])},
        trainers={4: ("Pokemon Breeder Magnolia", 3), 5: ("Pokemon Ranger Crofton", 4), 6: ("Pokemon Ranger Thalia", 4)},
        hidden={"36,6": "HP_UP", "8,8": "MAX_POTION"},
        rooms={"trailer": room(367, {0: _say("Ranger by the trailer", "Yahoo! There's an awful lot of nothing round here, isn't there?",
                                             "I like that there's nothing! But it's hard to share...")}, {}, (39, 12))},
        inside={"39,12": "trailer"},
        scenes=[{"trigger": {"zone": [22, 13, 22, 17]}, "condition": ["not:b2_r11_virizion_seen"], "flag": "b2_r11_virizion_seen",
                 "cast": [{"sheet": "mon:640", "from": [20, 10], "to": [20, 14], "stay": True,
                           "lines": ["Kikwaaaa! A Pokemon leaps down from the cliff, as if it had been waiting for you!"]}]}],
        extra_people=[(20, 14, dict(VIRIZION, condition=["b2_r11_virizion_seen", "not:b2_r11_virizion"]))],
        title="Route 11")


ROUTE_11 = _route11(365)
ROUTE_11["rooms"]["trailer"]["title"] = "Trailer"
_doors(ROUTE_11, ROUTE_11["inside"])
ROUTE_11_FROZEN = _route11(619)   # (frozen with Opelucid, kind 768; batch 8b)
_doors(ROUTE_11_FROZEN, ROUTE_11_FROZEN["inside"])
ROUTE_11["barred"] = [{"tiles": [[x, 12] for x in range(44, 49)], "until": {"item_condition": "WATERFALL"}, "look": "unseen",   # (the
                       "lines": ["The bank's too steep to climb. In Black 2 this cliff is reached up the falls: Waterfall!"]}]   #  plateau: Ranger Thalia, the Razor Fang)
ROUTE_11_FROZEN["barred"] = ROUTE_11["barred"]
ROUTE_11_FROZEN["rooms"]["trailer"]["title"] = "Trailer"
ROUTE_11["story_maps"] = [{"when": ["b2_opelucid_frozen", "not:b2_opelucid_thawed"], "map": ROUTE_11_FROZEN}]

# ------------------------------------------------------------------------------------------------- Opelucid City
OUTSIDE.update({121: 120, 122: 120, 123: 120, 124: 120, 125: 120, 126: 120, 127: 120, 128: 120, 129: 120, 130: 120, 131: 120,
                133: 120, 134: 120, 135: 120})
# Drayden's Gym (121): Black 2's two dragon statues are moving models the file loads for the puzzle (not in the map: Jordan
# 11-24, "puzzle now, statues later"). The levels are laid out on the Gym's own floor: the entrance hall and the first dragon's
# neck as the file has them, the head (Lucius), then the head's lift (a glowing pad, open once that level's Veteran is beaten)
# to the second level (Rhona, defence, left; Jerry, attack, right), the third (Denae's Rotation Battle left, Ron's Triple
# Battle right: both doubles here, Jordan 11-19), and the far dragon's head where Drayden waits. Each pad down takes you back.
_G121 = GEO["121"]
_GYM_ROWS = [list(r) for r in _G121["rows"]]
for _y in range(0, 31):
    _GYM_ROWS[_y] = list("c" * 32)
for _x0, _y0, _x1, _y1 in ((13, 26, 17, 30),            # the first dragon's head (Lucius)
                           (8, 19, 22, 21), (14, 18, 16, 22),   # level 2: the head between two ledges
                           (2, 12, 20, 14), (10, 11, 12, 15),   # level 3: the ledges either side of the head
                           (12, 3, 18, 7)):              # the far dragon's head: Drayden
    for _y in range(_y0, _y1 + 1):
        for _x in range(_x0, _x1 + 1):
            _GYM_ROWS[_y][_x] = "."
_GYM_PEOPLE = {0: (25, 51), 1: (16, 27), 5: (9, 20), 4: (21, 20), 2: (3, 13), 3: (19, 13), 6: (15, 4)}
GEO["121"] = dict(_G121, rows=["".join(r) for r in _GYM_ROWS],
                  people=[dict(p, x=_GYM_PEOPLE[p["n"]][0], y=_GYM_PEOPLE[p["n"]][1]) for p in _G121["people"]])
OPE_GYM = room(121, {
    6: {"text": "Gym", "action": "GYM", "_look": "sheet:b2_c229.png"},
    0: _gift("Gym guide", ["Welcome to the Opelucid Gym! Here's some Fresh Water. Stay hydrated!"], "FRESH_WATER",
             "b2_clyde_opelucid", ["How do you like these dragon statues? Climb the dragon's head and aim for the top of the "
                                   "other dragon. Drayden is waiting there!",
                                   "Just between us: Dragon types are weak to Ice-type moves, and to Dragon-type moves too!"]),
    1: _b2_battle("Veteran Lucius", 381, "gym_trainer_OPELUCID_CITY_1", ["Veteran Lucius: Always aim for the top, like a "
                                                                          "dragon taking flight!"],
                  ["Veteran Lucius: Trainers far stronger than me wait above!"],
                  ["Veteran Lucius: The ones on the right fight on the attack. The ones on the left, on the defence.",
                   "Step on the glowing triangle on the dragon's head, then choose right or left!"]),
    4: _b2_battle("Veteran Jerry", 382, "gym_trainer_OPELUCID_CITY_2", ["Veteran Jerry: Offence is everything!"],
                  ["Veteran Jerry: Your attack beat mine!"],
                  ["Veteran Jerry: The one above on the right fights only Triple Battles. The left, only Rotation Battles."]),
    5: _b2_battle("Veteran Rhona", 383, "gym_trainer_OPELUCID_CITY_3", ["Veteran Rhona: Defence is everything!"],
                  ["Veteran Rhona: You broke through my guard!"],
                  ["Veteran Rhona: The one above on the right fights only Triple Battles. The left, only Rotation Battles."]),
    3: _b2_battle("Veteran Ron", 384, "gym_trainer_OPELUCID_CITY_4", ["Veteran Ron: Triple Battles! Three Pokemon's power, "
                                                                       "all at once!"],
                  ["Veteran Ron: You're strong enough to challenge Mayor Drayden!"],
                  ["Veteran Ron: Show Mayor Drayden your desire to win!"]),
    2: _b2_battle("Veteran Denae", 385, "gym_trainer_OPELUCID_CITY_5", ["Veteran Denae: In a Rotation Battle, the order your "
                                                                         "Pokemon turn is everything!"],
                  ["Veteran Denae: A battle between you and Mayor Drayden will be something to see!"],
                  ["Veteran Denae: Go on. The mayor is waiting!"]),
}, {}, (21, 16))
GEO["121"] = _G121
OPE_GYM["title"] = "Opelucid Gym"
# (Jordan 11-24, "3D now": the Gym in live 3D (its own scene, 121.npz, found by the zone's picture), the statues missing till
#  their models are found (ROADMAP_UNOVA). The painted top-down stand-in, gym_platforms.py -> 121_gym.png, is no longer used.)
_PADS = {(15, 26): ((15, 21), ["gym_trainer_OPELUCID_CITY_1"]), (15, 22): ((15, 28), []),
         (11, 11): ((15, 6), ["gym_trainer_OPELUCID_CITY_4", "gym_trainer_OPELUCID_CITY_5"]), (11, 15): ((15, 19), []),
         (15, 18): ((11, 13), ["gym_trainer_OPELUCID_CITY_2", "gym_trainer_OPELUCID_CITY_3"]), (14, 7): ((22, 50), [])}
OPE_GYM["links"] = {}
OPE_GYM["barred"] = []
for (_x, _y), ((_tx, _ty), _need) in _PADS.items():
    OPE_GYM["art"][_y] = OPE_GYM["art"][_y][:_x] + "1" + OPE_GYM["art"][_y][_x + 1:]
    OPE_GYM["links"]["%d,%d" % (_x, _y)] = [0, _tx, _ty]
    if _need:
        OPE_GYM["barred"].append({"tiles": [[_x, _y]], "until_any": [{"flag_condition": f} for f in _need], "look": "unseen",
                                  "lines": ["The triangle on the dragon's head is dark. Beat a Trainer on this level first!"]})

OPE_CENTER = room(122, {
    3: {"text": "Pokémon Center", "action": "HEAL"}, 0: {"text": "Shop", "action": "SHOP"},
    2: _say("Clerk ", "Specialty Poke Balls are over here!"), 1: _say("Clerk  ", "The counter on the left sells everyday items."),
    6: {"text": "Mr. Medal", "action": "EVENT", "event": {"medal_rally": True}},
    10: _say("Old woman", "The slow passage of time in Opelucid... It suits an old woman like me.",
             condition=["not:b2_opelucid_frozen"]),
    9: [_say("Woman by the PC", "Sometimes I think there's another world, where someone just like me lives a different life.",
             condition=["not:b2_opelucid_frozen"]),
        _say("Woman by the PC ", "Oh... I thought it was chilly...", condition=["b2_opelucid_frozen"])],
    8: [_say("Man by the window", "No matter what the world is like, I want to live in it as myself. That's the truth!",
             condition=["unova_version:BLACK_2"]),
        _say("Man by the window ", "No matter what the world is like, I want to live in it as myself. That's my ideal!",
             condition=["unova_version:WHITE_2"])],
    11: [_say("Girl at the table", "I want to see the new Gym, but I'm not a Trainer yet...", condition=["not:b2_opelucid_frozen"]),
         _say("Girl at the table ", "Know what I saw? A huuuge icicle fall from the sky!", condition=["b2_opelucid_frozen"])],
}, {}, (41, 44))
OPE_CENTER["title"] = "Pokémon Center"
DRAYDEN_HOUSE_TALE = [
    "Drayden: Let me tell you the story. It's a long one, so listen closely.",
    "Drayden: Two years ago, the two dragons awoke. {legend} chose a hero, and {other_legend} chose another.",
    "Drayden: They were once a single dragon. It helped twin heroes build a new region... until the brothers fought over "
    "truth and ideals, and the dragon split in two.",
    "Drayden: They say a third dragon came into being then too: Kyurem. And there may be proof of it in a treasure my family "
    "has handed down: the DNA Splicers.",
    "Drayden: I keep them very safe. But here's what bothers me... could Kyurem be the empty shell of that first dragon?",
    "Boom!", "Drayden: Hm? What was that sound?", "Axew: Ax! Axew!"]
OPE_ROOMS = {
    "gym": OPE_GYM, "center": OPE_CENTER,
    "drayden": room(123, {0: _say("Drayden", "Drayden: Come, sit. Professor Juniper asked me to tell you about the dragons.",
                                  condition=["b2_legend_badge", "not:b2_drayden_tale"]),
                          1: _say("Axew", "Axew: Ax! Axew!")}, {}, (34, 31), stairs={124: ("^", "ROOM:drayden_2f")},
                    scenes=[{"trigger": "enter", "condition": ["b2_drayden_lead", "not:b2_drayden_tale"], "flag": "b2_drayden_tale",
                             "cast": [], "call": DRAYDEN_HOUSE_TALE,
                             "event": {"flag": "b2_opelucid_frozen"}}]),
    "drayden_2f": room(124, {0: _say("Iris's old coach", "I was Iris's coach! From the day she came here she was stronger than me!",
                                     condition=["not:b2_opelucid_frozen"]),
                             2: {"text": "Woman with a stone", "action": "EVENT", "event": {
                                 "lines": ["Worried about your Pokemon's weight? No diet needed. Just let it hold this!"],
                                 "gift_item": {"FLOAT_STONE": 1}, "flag": "b2_ope_float_stone",
                                 "done": ["A Pokemon holding a Float Stone weighs half as much. Low Kick and Grass Knot hurt less!"]}},
                             3: {"text": "Draco Meteor tutor", "action": "EVENT", "condition": ["b2_legend_badge"], "event": {
                                 "lines": ["Drayden teaches the move Draco Meteor: the strongest Dragon-type move.",
                                           "Only a Dragon-type that loves its Trainer very much can learn it."],
                                 "tutor": {"choices": ["DRACO-METEOR"], "min_friend": 255},
                                 "cancel": ["Come back when your Dragon-type's bond is strong!"]}},
                             1: {"text": "Man with an odd item", "action": "EVENT", "event": {
                                 "lines": ["I have an item I don't know how to use. Would you see if you can make it work?"],
                                 "gift_item": {"RING_TARGET": 1}, "flag": "b2_ope_ring_target",
                                 "done": ["A Pokemon holding a Ring Target can be hit by moves it's normally immune to."]}}},
                       {}, (34, 31), stairs={123: ("v", "ROOM:drayden")}),
    "house_ne": room(125, {0: [_say("Old man", "Welcome to the Rotation Battle House! ...is what we'd have said a few years ago. "
                                               "Now it's all at the PWT in Driftveil.", condition=["unova_version:BLACK_2"]),
                               _say("Old man ", "Welcome to the Triple Battle House! ...is what we'd have said a few years ago. "
                                                "Now it's all at the PWT in Driftveil.", condition=["unova_version:WHITE_2"])]},
                     {}, (40, 16), stairs={126: ("^", "ROOM:house_ne_2f")}),
    "house_ne_2f": room(126, {4: {"text": "Mimic girl", "action": "EVENT", "event": {"world": "unova_story", "mimic": "girl"}},
                              5: _say("Galvantula", "Galvantula: Bzzz... Zzz..."),
                              **{n: {"text": label, "action": "EVENT", "event": {"world": "unova_story", "mimic": i}}
                                 for i, (n, label) in enumerate(((0, "Boy by the stairs"), (3, "Girl at the west"),
                                                                 (2, "Boy at the south"), (1, "Girl at the east")))}},
                        {}, (40, 16), stairs={125: ("v", "ROOM:house_ne")}),
    "house_w": room(127, {1: {"text": "Musical fan", "action": "EVENT", "event": {"world": "unova_story", "daily_prop": {
                              "key": "b2_ope_prop", "props": [96, 98, 99, 95],
                              "no_case": ["I'm a huge Musical fan! What's this? No Prop Case? Go and see the Musical in Nimbasa!"],
                              "lines": ["I'm a huge Musical fan! Oh, you have a Prop Case! Would you like a new Prop?"],
                              "come_back": ["Come and see me again tomorrow! I'll give you a different Prop!"],
                              "all": ["I want people all over the world to enjoy Musicals!"]}}},
                          0: _say("Woman", "With lots of Props you want to dress your Pokemon up. Then you want a Musical!"),
                          2: _say("Boy", "I hear there's a Prop you can get on your birthday!")},
                    {}, (14, 36), stairs={128: ("^", "ROOM:house_w_2f")}),
    "house_w_2f": room(128, {0: [_say("Man upstairs", "Between you and me? I used to be in Team Plasma. Doing what you're told "
                                                       "without thinking... it didn't have to be me. So I left.",
                                      condition=["unova_version:BLACK_2"]),
                                 _say("Man upstairs ", "Between you and me? I'm not a good Trainer. Maybe Team Plasma were "
                                                       "right to take Pokemon from weak Trainers... I feel for the people "
                                                       "they robbed, though.", condition=["unova_version:WHITE_2"])],
                             1: _say("Woman upstairs", "Shh. Don't tell anyone his story, OK?")},
                       {}, (14, 36), stairs={127: ("v", "ROOM:house_w")}),
    "house_n": room(129, {0: _say("Girl", "We got to know each other by trading Pokemon! Different styles make it more fun!"),
                          1: _say("Boy", "Some Pokemon evolve by trading. Maybe people evolve by trading ideas!")},
                    {}, (41, 26), stairs={130: ("^", "ROOM:house_n_2f")}),
    "house_n_2f": room(130, {0: {"text": "Tympole fan", "action": "EVENT", "event": {"stages": [
                                 {"ready": ["not:party_has:535", "not:party_has:536", "not:party_has:537"],
                                  "lines": ["I love Tympole more than anyone! If I just had one more, they'd sing together!",
                                            "If you catch a Tympole, show it to me! I'll let you hear a great song!"]},
                                 {"ready": ["party_has:535"], "flag": "b2_ope_tympole_song",
                                  "lines": ["A Tympole! Finally, six Tympole in one place! OK, Tympole! Let's hear that harmony!",
                                            "Riiiibbbit. Croooak!! ...What a wonderful choir! Thank you, seriously!"]}],
                                 "then": {"lines": ["Aren't Tympole the cutest? No matter how often I hear that song..."]}}},
                             1: _say("Tympole", "Tympole: Pi pi kiii!"), 2: _say("Tympole ", "Tympole: Pun purin?"),
                             3: _say("Tympole  ", "Tympole: Waah weeeen!"), 4: _say("Tympole   ", "Tympole: Riiiibbbit."),
                             5: _say("Tympole    ", "Tympole: Croooak!!")},
                       {}, (41, 26), stairs={129: ("v", "ROOM:house_n")}),
    "house_c": room(134, {0: [_say("Man", "Pursuing ideals... What does it mean? There was this guy N, who Zekrom chose as its hero...",
                                   condition=["unova_version:BLACK_2"]),
                              _say("Man ", "Pursuing truth... What does it mean? There was this guy N, who Reshiram chose as its hero...",
                                   condition=["unova_version:WHITE_2"])],
                          1: {"text": "Boy with Smoke Balls", "action": "EVENT", "event": {
                              "lines": ["Instead of a Pokemon with Run Away, I got these! I have tons, so have one!"],
                              "gift_item": {"SMOKE_BALL": 1}, "flag": "b2_ope_smoke_ball",
                              "done": ["A Pokemon holding a Smoke Ball can always get away from wild Pokemon!"]}}},
                    {}, (31, 16), stairs={135: ("^", "ROOM:house_c_2f")}),
    "house_c_2f": room(135, {2: _say("Ace Trainer", "Do the Elite Four love Pokemon more than anyone? You can't battle well "
                                                     "without loving them, right?"),
                             0: _say("Boy", "You need eight Gym Badges to take on the Pokemon League!"),
                             1: _say("Druddigon", "Druddigon: Raaah!")},
                       {}, (31, 16), stairs={134: ("v", "ROOM:house_c")}),
    "gate_w": room(131, {0: [_say("Guard", "Welcome to Opelucid City, where people like change! ...Heard that one before?",
                                  condition=["unova_version:BLACK_2"]),
                             _say("Guard ", "Welcome to Opelucid City, where people value history! ...Heard that one before?",
                                  condition=["unova_version:WHITE_2"])],
                         1: _say("Man eating", "Munch, munch... I'm happy when I'm eating. Hungry and angry... similar words, no?")},
                   {1: ["OPELUCID GATE", "East: Opelucid City  West: Route 9"]}, (0, 46), exits_extra={348: ("<", "UNOVA_ROUTE_9")}),
    "gate_e": room(133, {0: _say("Guard", "Trainer who came to Opelucid, hello! Trainer heading to Route 11, come again!")},
                   {1: ["OPELUCID GATE", "West: Opelucid City  East: Route 11"]}, (63, 46), exits_extra={365: (">", "UNOVA_ROUTE_11")}),
}
for _r, _t in (("drayden", "Drayden's House"), ("drayden_2f", "Drayden's House 2F"), ("house_ne", "Former Battle House"),
               ("house_ne_2f", "House 2F"), ("house_w", "House"), ("house_w_2f", "House 2F"), ("house_n", "House"),
               ("house_n_2f", "House 2F"), ("house_c", "House"), ("house_c_2f", "House 2F"), ("gate_w", "Opelucid Gate"),
               ("gate_e", "Opelucid Gate")):
    OPE_ROOMS[_r]["title"] = _t

OPE_IRIS = {"trigger": {"zone": [56, 45, 56, 49]}, "condition": ["not:b2_opelucid_iris"], "flag": "b2_opelucid_iris",
            "cast": [{"sheet": "b2_c355.png", "from": [52, 47], "to": "player", "leave": [40, 44], "lines": [
                "Iris: Yahoo! I haven't seen you since Castelia City!",
                "Iris: Are you here to battle Grandpa? Yep! Opelucid's Gym Leader Drayden is my grandpa. Not really related, though!",
                "Iris: The Gym's that way! But before you challenge it, you might want to train on Route 9!",
                "Iris: Your Pokemon really respect you. I can feel how much fun they're having, even inside their Poke Balls!"]}]}
OPE_LEAD = {"trigger": "enter", "condition": ["b2_legend_badge", "not:b2_drayden_lead"], "flag": "b2_drayden_lead",
            "cast": [{"sheet": "b2_c229.png", "from": [21, 17], "to": "player", "lines": [
                "Drayden: Professor Juniper asked me to tell you about the legendary dragon that made Unova.",
                "Drayden: I'll show you the way. Follow me."], "lead": [[34, 32, ["Drayden: We're here. Come inside."]]],
                      "leave": [34, 31]}],
            "room": ["drayden", 5, 11]}
OPE_FROZEN_SCENES = [
    {"trigger": {"zone": [31, 30, 37, 36]}, "condition": ["b2_drayden_tale", "not:b2_opelucid_ice"], "flag": "b2_opelucid_ice",
     "cast": [{"sheet": "b2_c229.png", "from": [33, 32], "to": "player", "stay": True, "lines": [
         "Drayden: What was that?! ...A world of ice...",
         "Drayden: Haxorus! Use Dragon Tail!", "Haxorus: Rarh raaaah!",
         "Drayden: Not a scratch on it! What's going on?"]},
              {"sheet": "b2_c302.png", "from": [34, 40], "to": [34, 35], "stay": True, "lines": [
                  "???: I don't think that's going to work.",
                  "Drayden: I remember you from N's Castle.",
                  "Zinzolin: It's bitter cold. I'm shivering... but that's proof I'm alive!",
                  "Zinzolin: This ice is Team Plasma's technology. While we have our secret weapon, you'll never melt it or break it!",
                  "Zinzolin: Drayden, hand over the DNA Splicers! Where better for the splicers than a city where past and "
                  "future are entwined?",
                  "Drayden: You think someone who knows what you did two years ago will just hand them over?",
                  "Zinzolin: Humph. Then we'll search for them, cold or not."], "leave": [34, 40]},
              {"as": 0, "lines": ["Drayden: Those villains! {player_name}, help me drive Team Plasma out of Opelucid!"],
               "leave": [22, 17]}]},
    {"trigger": {"zone": [17, 16, 25, 21]}, "condition": ["b2_opelucid_zinzolin", "not:b2_splicers_stolen"], "flag": "b2_splicers_stolen",
     "heal": True,
     "cast": [{"sheet": "b2_c229.png", "from": [21, 17], "to": "player", "stay": True, "lines": [
         "Drayden: You're even better than I'd hoped. Thanks to you, we drove them off. Let me heal your Pokemon.",
         "Drayden: Wait here a moment. ...Harrumph. A new record there and back!",
         "Drayden: Look, {player_name}. These are the DNA Splicers! This is what they were after."]},
              {"sheet": "b2_c182.png", "from": [12, 11], "to": [20, 17], "stay": True, "lines": [
                  "Shadow Triad: As we suspected... they were hidden in the Gym.",
                  "Shadow Triad: If Drayden isn't there, nobody gets in. If he is, he's the strongest guard there is.",
                  "Shadow Triad: Whatever. The DNA Splicers are in our hands now."], "leave": [62, 47]},
              {"as": 0, "lines": ["Drayden: You used one of the Seven Sages to find where they were hidden!",
                                  "Drayden: If they've been stolen, we'll take them back! They can hide well. Be on guard!"]}]},
    {"trigger": {"zone": [54, 44, 62, 50]}, "condition": ["b2_opelucid_shadow", "not:b2_opelucid_cheren"], "flag": "b2_opelucid_cheren",
     "cast": [{"sheet": "b2_c229.png", "from": [40, 46], "to": "player", "stay": True, "lines": [
         "Drayden: Oh no! ...No, it's not your fault, {player_name}. You were impressive. I'm the one who let everyone down."]},
              {"as": 0, "lines": ["The Xtransceiver is ringing.",
                                  "Cheren: {player_name}. Drayden, glad you're safe too.",
                                  "Drayden: Hello, Cheren. You've grown. I hear you're Aspertia's Gym Leader now.",
                                  "Cheren: Let's catch up later. The coldest place in Unova right now is near Humilau City. "
                                  "That's where Team Plasma must be.",
                                  "Cheren: Drayden, please protect Opelucid. {player_name}, I could use your help!",
                                  "Drayden: Humilau, huh... North of Undella Town. {player_name}, protect Pokemon from Team Plasma!"]}]},
]
_GRUNTS = ((2, 585, "b2_ope_grunt_1", ["Team Plasma: Pokemon are pawns! That's what I was taught!"],
            ["Team Plasma: How can this be? Is that the power of Pokemon that aren't treated like objects?"],
            ["Team Plasma: The only place we haven't searched is the Gym!"]),
           (3, 586, "b2_ope_grunt_2", ["Team Plasma: This time, we'll take over Unova! Trembling? From fear or cold, either's good!"],
            ["Team Plasma: It's not over! The others will find the DNA Splicers!"],
            ["Team Plasma: I think I was supposed to search the Gym..."]),
           (5, 587, "b2_ope_grunt_3", ["Team Plasma: Don't get in our way! Bother, bother, bother!"],
            ["Team Plasma: How humiliating... bothered by a bother..."],
            ["Team Plasma: Zinzolin said to stick to Drayden. That's where anything important would be!"]))
OPE_FROZEN_PEOPLE = {n: _b2_battle("Plasma Grunt", tid, flag, lines, won, done, condition=["b2_opelucid_ice"],
                                   _look="sheet:b2_plasma_grunt_m.png")
                     for n, tid, flag, lines, won, done in _GRUNTS}
OPE_FROZEN_PEOPLE[4] = _say("Plasma Grunt ", "Team Plasma: Oh, that Drayden! Where did he hide the DNA Splicers? Somewhere familiar?",
                            condition=["b2_opelucid_ice", "not:b2_opelucid_zinzolin"])
OPE_FROZEN_PEOPLE[1] = {"text": "Zinzolin", "action": "EVENT", "_look": "sheet:b2_c302.png",
                        "condition": ["b2_ope_grunt_1", "b2_ope_grunt_2", "b2_ope_grunt_3", "not:b2_opelucid_zinzolin"], "event": {
                            "lines": ["Zinzolin: For crying out loud... I didn't expect to fight in this cold. No matter! "
                                      "Shivering means I'm truly alive!"],
                            "battle": _b2(584, dialogue={"player_won": [
                                "Zinzolin: You're a strong Trainer... I'll take my leave, simply because I can't stand this cold.",
                                "Zinzolin: But imagine it... all of Unova... covered in ice. For that, we'll do whatever it "
                                "takes to get the DNA Splicers."]}),
                            "flag": "b2_opelucid_zinzolin"}}
OPE_FROZEN_PEOPLE[0] = [_say("Drayden", "Drayden: They're getting tougher! {player_name}, take care of the others!",
                             condition=["b2_opelucid_ice", "not:b2_opelucid_zinzolin"]),
                        _say("Drayden ", "Drayden: Little by little, the ice is starting to melt. As a fellow Trainer, thank you!",
                             condition=["b2_opelucid_cheren"])]
OPE_SHADOW = {"text": "Shadow Triad", "action": "EVENT", "_look": "sheet:b2_c182.png",
              "condition": ["b2_splicers_stolen", "not:b2_opelucid_shadow"], "event": {
                  "lines": ["Shadow Triad: Heh heh... You don't really think you can take the DNA Splicers back, do you?"],
                  "battle": _b2(583, dialogue={"player_won": [
                      "Shadow Triad: Awww. How unlucky. I'm not the one holding the splicers.",
                      "Shadow Triad: I was only buying time for the others to escape. Cheerio."]}),
                  "flag": "b2_opelucid_shadow"}}
OPE_PEOPLE = {
    11: _say("Iris", "Iris: Good luck at the Gym! Grandpa's really strong!", condition=["b2_opelucid_iris", "not:b2_legend_badge"]),
    16: [_say("Man by the Gym", "Gym Leader Drayden leads Opelucid as its mayor! He trains by wrestling his Pokemon.",
              condition=["not:b2_opelucid_frozen"])],
    15: _say("Boy", "My Pokemon show me affection, so I'm never lonely!", condition=["not:b2_opelucid_frozen"]),
    17: [_say("Woman by the houses", "This city changes endlessly, and every change stays in people's memories.",
              condition=["unova_version:BLACK_2", "not:b2_opelucid_frozen"]),
         _say("Woman by the houses ", "The memories of everyone who's lived here have built up without changing much.",
              condition=["unova_version:WHITE_2", "not:b2_opelucid_frozen"])],
    14: [_say("Old man", "I think some things must change, no matter how much you love them!",
              condition=["unova_version:BLACK_2", "not:b2_opelucid_frozen"]),
         _say("Old man ", "I think some things shouldn't change, even if it's inconvenient.",
              condition=["unova_version:WHITE_2", "not:b2_opelucid_frozen"])],
    18: _say("Musician", "Our hopes are put into this melody... I'll send them to the future.", condition=["not:b2_opelucid_frozen"]),
    12: _say("Black Belt", "I reached heights I never could have alone, with Pokemon by my side!", condition=["not:b2_opelucid_frozen"]),
    13: _say("Artist", "Unova's symbols are Zekrom and Reshiram. Where are they now, I wonder?", condition=["not:b2_opelucid_frozen"]),
}
OPE_SIGNS = {9: ["OPELUCID CITY", "Time's Dividing Line"], 5: ["DRAYDEN'S HOUSE"], 3: ["FORMERLY THE BATTLE HOUSE"],
             4: ["TRAINER TIPS", "Mayor Drayden teaches the strongest Dragon-type move to Trainers he respects. Visit his home!"],
             2: ["OPELUCID CITY POKEMON GYM", "Leader: Drayden", "The Spartan Mayor"],
             1: ["OPELUCID CITY", "Time's Dividing Line"]}
OPE_DOORS = {121: ("gym", "gym"), 122: ("center", "center"), 123: ("house", "drayden"), 125: ("house", "house_ne"),
             127: ("house", "house_w"), 129: ("house", "house_n"), 134: ("house", "house_c"),
             131: ("gate", "gate_w", "UNOVA_ROUTE_9"), 133: ("gate", "gate_e", "UNOVA_ROUTE_11")}


def _opelucid(z, frozen=False):
    def _thawed_only(v):   # (someone who never shows while the city's frozen)
        return all("not:b2_opelucid_frozen" in (o.get("condition") or []) for o in (v if isinstance(v, list) else [v]))
    # (11-25, the Journal's PT_FULL: the frozen city's woman and a Plasma Grunt share a tile (20,32) in the file, one person a
    #  tile: the frozen map leaves out who's hidden there anyway.)
    people = {**{k: v for k, v in OPE_PEOPLE.items() if not _thawed_only(v)}, **OPE_FROZEN_PEOPLE} if frozen else dict(OPE_PEOPLE)
    # (and Drayden: the file stands him in the Gym's doorway (21,16), which the door then took, so everyone after him in reading
    #  order wore the next one's options. He stands just outside it, beside the door.)
    _dray = [dict(o, _look="sheet:b2_c229.png") for o in OPE_FROZEN_PEOPLE[0]]
    if frozen:
        people.pop(0)
    m = town(z, people, OPE_SIGNS, OPE_DOORS, OPE_ROOMS,
             extra_people=[(60, 47, OPE_SHADOW), (22, 17, _dray)] if frozen else [],
             scenes=OPE_FROZEN_SCENES if frozen else [OPE_IRIS, OPE_LEAD], title="Opelucid City")
    return m


OPELUCID = _opelucid(120)
OPELUCID["story_maps"] = [{"when": ["unova_version:WHITE_2", "b2_opelucid_frozen", "not:b2_opelucid_thawed"], "map": _opelucid(618, True)},
                          {"when": ["b2_opelucid_frozen", "not:b2_opelucid_thawed"], "map": _opelucid(617, True)},
                          {"when": ["unova_version:WHITE_2"], "map": _opelucid(615)}]
for _r, _t in (("gym", "Opelucid Gym"), ("center", "Pokémon Center")):
    OPE_ROOMS[_r]["title"] = _t


# ======================================================================================================== batch 8b (11-24)
# Route 9 (348; frozen 620 while Opelucid is: g5map VIRTUAL_TWINS), its Bridge Gate west to Tubeline Bridge (349: barred till
# the Champion, Black 2's "load test"), Shopping Mall Nine (350: five counters, Black 2's stock; the Waitress and the Waiter;
# the Lady's Hyper Potion errand; the stockroom 351: the appliance boxes change Rotom's form, forms.rotom_change, main 11-24),
# the Marine Tube (464: from Undella's tube building 414, open once Cheren has called (b2_opelucid_cheren), to Humilau:
# HUMILAU_CITY is batch 9; its building 471 rides along as the tube's north room till then). Route 11's frozen look (619).
OUTSIDE.update({349: 348, 350: 348, 351: 348, 471: 465})
R9_GATE = room(349, {0: [_say("Guard", "Halt! Tubeline Bridge is under a test of how many people it can hold. I can't let anyone "
                                       "else on right now!", condition=["not:beat_unova_champion"]),
                         _say("Guard ", "The test showed 4,934 people can stand on Tubeline Bridge at once.",
                              condition=["beat_unova_champion"])],
                     1: _say("Man in the gate", "Some Trainers take a Rotom into the Shopping Mall's stockroom. I wonder why..."),
                     2: _say("Boy in the gate", "When you've crossed every bridge in Unova, something cool appears! ...If I spread that "
                                                "rumour, maybe it'll become an urban legend.")},
               {}, (15, 15), exits_extra={254: ("<", "TUBELINE_BRIDGE")})
R9_GATE["title"] = "Bridge Gate"
R9_GATE["gated_exits"] = {"TUBELINE_BRIDGE": ["beat_unova_champion"]}
R9_GATE["barred"] = [{"tiles": [[0, 7], [0, 8], [0, 9]], "until": {"flag_condition": "beat_unova_champion"}, "look": "unseen",
                      "lines": ["Guard: Halt! The bridge test is still going. Please come back later!"]}]

_MALL_SHOP = lambda label, line, stock: {"text": label, "action": "EVENT", "event": {"lines": [line], "stock": stock}}
MALL = room(350, {
    12: _MALL_SHOP("Cashier", "Welcome to Shopping Mall Nine! Medicine and travel goods here.",
                   ["POTION", "SUPER_POTION", "HYPER_POTION", "MAX_POTION", "REVIVE", "ANTIDOTE", "PARALYZE_HEAL", "BURN_HEAL",
                    "ICE_HEAL", "AWAKENING", "FULL_HEAL", "ESCAPE_ROPE", "POKE_TOY", "REPEL", "SUPER_REPEL", "MAX_REPEL"]),
    14: _MALL_SHOP("Poke Ball counter", "Poke Balls of every kind!",
                   ["POKE_BALLS", "GREAT_BALL", "ULTRA_BALL", "HEAL_BALL", "NET_BALL", "NEST_BALL", "DUSK_BALL", "QUICK_BALL",
                    "TIMER_BALL"]),
    13: _MALL_SHOP("TM counter", "TMs you won't find in any Poke Mart!", ["TM163", "TM152"]),
    15: _MALL_SHOP("Vitamin counter", "Raise your Pokemon's stats!", ["PROTEIN", "IRON", "CALCIUM", "ZINC", "CARBOS", "HP_UP"]),
    16: _MALL_SHOP("Battle item counter", "Items to swing a battle your way!",
                   ["X_SPEED", "X_ATTACK", "X_DEFENSE", "GUARD_SPEC", "DIRE_HIT", "X_ACCURACY", "X_SP_ATK", "X_SP_DEF"]),
    3: {"text": "Waitress with the evening deal", "action": "EVENT", "condition": ["time:night"], "event": {
        "lines": ["It's tonight's special evening deal! Poke Balls and Potions!"], "stock": ["POKE_BALLS", "POTION"]}},
    10: _b2_battle("Waitress Olwen", 12, "b2_mall_olwen", ["Waitress Olwen: Welcome! Your order... a battle?"],
                   ["Waitress Olwen: My, you're strong!"], ["Waitress Olwen: Evening's the best time to shop here!"]),
    11: _b2_battle("Waiter Lou", 11, "b2_mall_lou", ["Waiter Lou: A battle, served right away!"],
                   ["Waiter Lou: That was my treat!"], ["Waiter Lou: Only the strong survive in this Mall!"]),
    1: {"text": "Lady", "action": "EVENT", "event": {"world": "unova_story", "potion_errand": True}},
    9: _say("Shopper", "If you want every TM, the Mall's a must! Brag about it to the TM fan in Mistralton!"),
    2: _say("Man by the escalator", "Medicine here, Balls over there, TMs, vitamins and battle items upstairs. I admire the "
                                     "people who planned it!"),
    4: _say("Trainer by the shops", "I got challenged to a battle in the Mall! Only the strong survive here."),
    5: _say("Woman by the vitamins", "What I buy most is HP Up. Lots of other things catch my eye, though."),
    6: _say("Boy", "The better a Trainer you are, the more you think, so you can help your Pokemon win!"),
    7: _say("Girl", "If I played hide-and-seek with my Pokemon, they'd find me right away! Handy if I got lost."),
    0: _say("Guard at the door", "Welcome to Shopping Mall Nine! It's on Route 9, so: Nine. 'Done shopping? Nein!'"),
    8: _say("Woman with a Lampent", "My Lampent's not good at battles, but it's great at making toast!"),
}, {1: ["SHOPPING MALL NINE", "Colourful and wonderful!"]}, (37, 7), stairs={351: ("^", "ROOM:stockroom")})
MALL["title"] = "Shopping Mall Nine"
STOCKROOM = room(351, {0: _say("Worker in the stockroom", "This mountain of boxes is full of appliances we can't sell. They're "
                                                            "going to waste. Could someone put them to good use?"),
                       1: _ball("Poke Ball in the stockroom", "POKE_DOLL", "b2_mall_poke_doll", name="a Poke Doll")},
                 {}, (19, 13), stairs={350: ("v", "ROOM:mall")})
STOCKROOM["title"] = "Stockroom"
STOCKROOM["sign_events"] = {
    "%d,%d" % xy: {"text": label, "action": "EVENT", "event": {"world": "unova_story", "rotom_form": form,
                                                                "lines": ["A box with a %s in it." % label.lower()]}}
    for xy, label, form in (((2, 4), "Microwave", "heat"), ((8, 2), "Washing machine", "wash"), ((12, 2), "Fridge", "frost"),
                            ((13, 4), "Electric fan", "fan"), ((9, 2), "Lawn mower", "mow"), ((10, 2), "Light bulb", "normal"))}


def _route9(z):
    return route(
        z, {7: _ball("Poke Ball by the trees", "HP_UP", "b2_r9_hp_up", name="an HP Up"),
            8: _ball("Poke Ball in the grass", "QUICK_BALL", "b2_r9_quick_ball", name="a Quick Ball"),
            9: _ball("Poke Ball by the fence", "NUGGET", "b2_r9_nugget", name="a Nugget"),
            10: _ball("Poke Ball near the gate", "ELIXIR", "b2_r9_elixir", name="an Elixir"),
            6: _ball("Poke Ball in the south", "IRON", "b2_r9_iron", name="an Iron")},
        {1: ["ROUTE 9"], 2: ["SHOPPING MALL NINE", "Colourful and wonderful!"],
         3: ["TRAINER TIPS", "One kind of Pokemon can have different Abilities. Try catching ones you've caught before!"],
         4: ["TUBELINE BRIDGE", "Unova's famous railway bridge"]},
        exits={">": ("OPELUCID_CITY", [(57, y) for y in range(14, 17)])},
        trainers={0: ("Roughneck Chance", 5), 1: ("Biker Zeke", 2), 2: ("Biker Phillip", 1), 3: ("Roughneck Reese", 4),
                  4: ("Hooligans Jim & Cas", 3), 5: ("Hooligans Jim & Cas", 3)},
        hidden={"37,28": "DARK_GEM"},
        rooms={"mall": MALL, "stockroom": STOCKROOM, "gate_w": R9_GATE},
        inside={"37,7": "mall", "38,7": "mall", "15,15": "gate_w"}, title="Route 9")


ROUTE_9 = _route9(348)
_doors(ROUTE_9, ROUTE_9["inside"])
ROUTE_9_FROZEN = _route9(620)
_doors(ROUTE_9_FROZEN, ROUTE_9_FROZEN["inside"])
ROUTE_9["story_maps"] = [{"when": ["b2_opelucid_frozen", "not:b2_opelucid_thawed"], "map": ROUTE_9_FROZEN}]
ROUTE_9["edge_to"] = ROUTE_9_FROZEN["edge_to"] = {"57,%d" % y: [1, 46 + y - 15] for y in range(14, 17)}

# ------------------------------------------------------------------------------------------------- the Marine Tube
TUBE_N = room(471, {0: _say("Guard", "How was it? That's how the world looks to Pokemon under the sea."),
                    1: _say("Man by the window", "The path is for looking, more than for walking."),
                    2: {"text": "Parasol Lady with TMs", "action": "EVENT", "event": {
                        "lines": ["My parasol is full of TMs. Would you like one?", "{player_name} received TM025 Facade!",
                                  "Facade! When the user's poisoned, paralysed or burned, its power doubles!"],
                        "gift_item": {"TM025": 1}, "flag": "b2_tube_facade",
                        "done": ["Facade! When the user's poisoned, paralysed or burned, its power doubles!"]}}},
              {(9, 1): ["MARINE TUBE", "An undersea tunnel: Humilau City - Undella Town"]}, (23, 51),
              exits_extra={464: ("^", "MARINE_TUBE")})
TUBE_N["title"] = "Marine Tube Gate"
MARINE_TUBE_MAP = route(
    464, {4: {"text": "Runner in the tube", "action": "EVENT", "event": {"world": "unova_story", "runner": "b2_tube_runner"}},
          0: _say("Black Belt at the glass", "This is the undersea world! I can't swim, so I'd given up on seeing it. I'm so moved!"),
          5: _say("Man at the glass", "It's like a walk-through aquarium... or is it a place for Pokemon to look at us?"),
          6: _say("Woman by the trench", "Wow! An ocean trench! Maybe six miles deep?"),
          2: _say("Man by the trench", "That's right... It's deep... Love is infinitely deep..."),
          1: _say("TV presenter", "Rain Dance is a move to use with a feeling of yearning... Sigh. I can't think of a gripping way to "
                                  "explain it on TV."),
          3: [{"text": "Roxie fan", "action": "EVENT", "condition": ["world:unova_story:holding:POISON_BARB"], "event": {
                  "lines": ["Does your Pokemon have a Poison Barb? Wow! Good going. I think you can use this well, too!",
                            "{player_name} received a Black Sludge!", "Few Pokemon like to hold it, though. FYI, I'm Roxie's first fan!"],
                  "gift_item": {"BLACK_SLUDGE": 1}, "flag": "b2_tube_black_sludge",
                  "done": ["FYI, I'm Roxie's first fan!"]}},
              _say("Roxie fan ", "Does your Pokemon have a Poison Barb?", condition=["not:world:unova_story:holding:POISON_BARB"])]},
    {},
    exits={"v": ("UNDELLA_TOWN", [(x, 190) for x in range(9, 22)]), "^": ("HUMILAU_CITY", [(x, 7) for x in range(11, 20)])},
    scenes=[{"trigger": {"zone": [9, 90, 22, 110]}, "condition": ["world:unova_story:hour:15", "not:b2_tube_wailord"], "flag": "b2_tube_wailord",
             "cast": [], "call": ["A huge shadow passes over the tunnel...", "A Wailord is swimming right over the Marine Tube!"]}],
    title="Marine Tube")
MARINE_TUBE_MAP["edge_to"] = {"%d,190" % x: [32, 11] for x in range(9, 22)}


# ======================================================================================================== batch 9a (11-24)
# Humilau City (465: 466 the Yellow Shard tutor, 467 the Tangrowth trade, 468 the honeymooners, 469 the Luvdisc nurse, 470
# Mienfoo's walk, 472 the Center, 473 Marlon's Gym: the lily pads, src/world/humilau_gym.py), Route 22 (474: Colress, the
# Colress Machine, Terrakion; the Giant Chasm's door: batch 9b), Route 21 (463, by sea from Humilau; split: the cove past
# Seaside Cave's east exit holds the Plasma Frigate, batch 9b), Seaside Cave (515; B1F 516: Strength boulders; Black Belt
# Rocky guards the south exit to Undella Bay; the Crustle at the east exit wakes with the Colress Machine).
# Story flags: visited_HUMILAU_CITY -> b2_humilau_hugh (by the Marine Tube) -> b2_humilau_marlon (he leaps onto the pier) ->
# b2_wave_badge -> b2_humilau_after (Hugh and Marlon outside the Gym: Route 22) -> b2_colress_mchn -> b2_seaside_crustle.
from src.world import humilau_gym as _HG   # noqa: E402

OUTSIDE.update({466: 465, 467: 465, 468: 465, 469: 465, 470: 465, 472: 465, 473: 465, 516: -1})
HUM_GYM = room(473, {
    0: {"text": "Gym", "action": "GYM", "_look": "sheet:b2_c230.png", "condition": ["b2_humilau_marlon"]},
    7: [_say("Gym guide", "If you're looking for the Gym Leader, he went swimming off into the ocean yelling about the sea! "
                          "Please look for him!", condition=["not:b2_humilau_marlon"]),
        _gift("Gym guide ", ["This Gym may feel like a resort, but the Gym Leader's no picnic! A present from me. Focus and prepare!"],
              "FRESH_WATER", "b2_clyde_humilau",
              ["You hop on the lily pads and float across the water. And Water types really don't like Electric or Grass moves!"],
              condition=["b2_humilau_marlon"])],
    **{n: _b2_battle(name, tid, "gym_trainer_HUMILAU_CITY_%d" % k, [line], ["%s: Washed away!" % name], [after])
       for k, (n, tid, name, line, after) in enumerate((
           (1, 350, "Ace Trainer Doyle", "Ace Trainer Doyle: The lily pads only stop when they bump something!",
            "Ace Trainer Doyle: Read the water before you ride."),
           (2, 351, "Ace Trainer Melina", "Ace Trainer Melina: Floating here is like being on holiday! A battle, though...",
            "Ace Trainer Melina: Marlon's on the far side of the water."),
           (3, 354, "Ace Trainer Santino", "Ace Trainer Santino: You found my little island!",
            "Ace Trainer Santino: Ride round the east wall next."),
           (4, 352, "Ace Trainer Enzio", "Ace Trainer Enzio: Splash!", "Ace Trainer Enzio: Marlon battles like the tide."),
           (5, 355, "Ace Trainer Sable", "Ace Trainer Sable: Last stop before Marlon!", "Ace Trainer Sable: Go on, he's waiting!"),
           (6, 353, "Ace Trainer Jeanne", "Ace Trainer Jeanne: The sea's calm today. My Pokemon aren't!",
            "Ace Trainer Jeanne: Cross the water to the north-west.")), 1)},
}, {}, (15, 44), scenes=_HG.scenes())
HUM_GYM["title"] = "Humilau Gym"
HUM_GYM["landings"] = [list(t) for t in sorted({tuple(t) for pad in _HG.PADS for t in pad})]   # (every pad end: reached by riding the lily pads)
HUM_ROOMS = {
    "gym": HUM_GYM, "tube": TUBE_N,
    "center": room(472, {5: {"text": "Pokémon Center", "action": "HEAL"}, 0: {"text": "Shop", "action": "SHOP"},
                         1: _say("Clerk ", "Specialty Poke Balls are over here!"),
                         2: _say("Clerk  ", "The counter on the left sells everyday items."),
                         9: {"text": "Mr. Medal", "action": "EVENT", "event": {"medal_rally": True}},
                         6: _say("Man by the counter", "Humilau was a resort only a few people knew. More fun if lots of people come!"),
                         7: _say("Surfer", "Can your Pokemon use Surf? You ride, it's ridden... that vibe's insanely awesome! Me? I "
                                           "sink like a rock.")},
                   {}, (7, 48)),
    "tutor": room(466, {0: {"text": "Move Tutor", "action": "EVENT", "event": {
                            "lines": ["Yellow Shards! Bring me Yellow Shards and I'll teach your Pokemon a move."],
                            "tutor": {"choices": ["BIND", "SNORE", "HEAL-BELL", "KNOCK-OFF", "SYNTHESIS", "ROOST", "SKY-ATTACK",
                                                  "ROLE-PLAY", "HEAT-WAVE", "GIGA-DRAIN", "DRAIN-PUNCH", "PAIN-SPLIT", "TAILWIND"],
                                      "costs": {m: {"YELLOW_SHARD": n} for m, n in (
                                          ("BIND", 2), ("SNORE", 2), ("HEAL-BELL", 4), ("KNOCK-OFF", 4), ("SYNTHESIS", 6),
                                          ("ROOST", 6), ("SKY-ATTACK", 8), ("ROLE-PLAY", 8), ("HEAT-WAVE", 10), ("GIGA-DRAIN", 10),
                                          ("DRAIN-PUNCH", 10), ("PAIN-SPLIT", 10), ("TAILWIND", 10))}},
                            "cancel": ["Come back with Yellow Shards!"]}},
                        1: _say("Man with a tip", "Hey, Trainer! The move I recommend is Tailwind: your team's Speed doubles for "
                                                  "four turns!")}, {}, (27, 27)),
    "trade": room(467, {0: {"text": "Roughneck who wants Mantine", "action": "EVENT", "event": {
                            "lines": ["Hey, hey, hey! Know Mantine? Trade me one for my Tangrowth, OK?", "Pretty good! Let's trade!"],
                            "trade": {"want": 226, "give": 465}, "flag": "b2_humilau_trade",
                            "fail": ["No, no, no. What I want is a Mantine."],
                            "done": ["The Tangrowth I gave you is awesome, isn't it? I feel awesome too!"]}},
                        1: _say("Waitress", "I've come to give my boyfriend fashion tips...")}, {}, (9, 25)),
    "honeymoon": room(468, {0: _say("Innkeeper", "Customers don't come... You're a Trainer? Become the Champion, then I can "
                                                 "advertise this as a room the Champion visited!"),
                            1: _say("Bride", "Choosing this place for our honeymoon... that's the man I chose!"),
                            2: [_say("Groom", "If the bell of Celestial Tower on Route 7 reaches this room, we'll be happy, they "
                                              "say. Would you ring it for my wife?", condition=["not:b2_celestial_bell"]),
                                _say("Groom ", "Did you ring the bell? I'm sure we heard it! Thank you!",
                                     condition=["b2_celestial_bell"])]}, {}, (11, 11)),
    "luvdisc": room(469, {1: {"text": "Nurse with a Stunfisk", "action": "EVENT", "event": {"stages": [
                              {"ready": ["not:party_has:370"],
                               "lines": ["The flat part of Stunfisk is so charming! Know any slender Water-type Pokemon? It starts "
                                         "with 'L' and looks like a heart, I think!"]},
                              {"ready": ["party_has:370"], "flag": "b2_humilau_luvdisc", "gift_item": {"HEART_SCALE": 5},
                               "lines": ["Oh! The heart-shaped Pokemon! It's Luvdisc! So slender!", "You received 5 Heart Scales!"]}],
                              "then": {"lines": ["Stunfisk and Luvdisc are both slender... vertically or horizontally!"]}}},
                          0: _say("Woman", "If you sleep on Stunfisk, its electricity relaxes the body!"),
                          2: _say("Stunfisk", "Stunfisk: Stuun!")}, {}, (29, 5)),
    "mienfoo": room(470, {1: {"text": "Socialite with a Mienfoo", "action": "EVENT", "event": {"world": "unova_story", "daily_gift": {
                              "key": "b2_humilau_mienfoo", "items": ["PEARL"],
                              "done": ["Please walk my cute Mienfoo again tomorrow!"]},
                              "lines": ["Hey, you! Would you walk with my dear Mienfoo? Not outside: it's dangerous out there!",
                                        "...", "Oh my! My cute Mienfoo looks very tough now. Thank you for walking it!"]}},
                          0: _say("Mienfoo", "Mienfoo: Yeep!")}, {}, (4, 5)),
}
for _r, _t in (("center", "Pokémon Center"), ("tutor", "House"), ("trade", "House"), ("honeymoon", "Inn"), ("luvdisc", "House"),
               ("mienfoo", "House")):
    HUM_ROOMS[_r]["title"] = _t
HUM_SCENES = [
    {"trigger": {"zone": [21, 46, 21, 47]}, "condition": ["not:b2_humilau_hugh"], "flag": "b2_humilau_hugh",
     "cast": [{"sheet": "b2_hugh.png", "from": [21, 45], "to": "player", "lines": [
         "{rival_name}: We'll get the DNA Splicers back for sure! So focus on beating the Gym Leader first!",
         "{rival_name}: After you get the Badge, we'll look for Team Plasma. I'm not letting Unova become an ice sculpture!"],
               "leave": [21, 40]}]},
    {"trigger": {"zone": [26, 27, 28, 29]}, "condition": ["not:b2_humilau_marlon"], "flag": "b2_humilau_marlon",
     "cast": [{"sheet": "b2_c230.png", "from": [30, 28], "to": "player", "lines": [
         "Uihaa!",
         "Marlon: Sup, you must be here to challenge the Gym! I'm the Gym Leader, Marlon. Sorry to make you look for me, yo.",
         "Marlon: I was swimmin' with the Pokemon and it felt real good, so I kept goin'. I'll be at the Gym!"],
               "leave": [15, 44]}]},
    {"trigger": {"zone": [13, 45, 17, 47]}, "condition": ["b2_wave_badge", "not:b2_humilau_after"], "flag": "b2_humilau_after",
     "cast": [{"sheet": "b2_hugh.png", "from": [19, 46], "to": "player", "stay": True, "lines": [
         "{rival_name}: You got all the Badges! Usually you'd go to the League now, but Team Plasma comes first!"]},
              {"sheet": "b2_c230.png", "from": [12, 46], "to": [14, 46], "stay": True, "lines": [
                  "Marlon: Sup yo! What's this Team Plasma do?",
                  "{rival_name}: They steal people's Pokemon! They want to freeze Unova solid! Haven't you heard of them?",
                  "Marlon: Nope! When the ocean's your home, you don't worry about that. The ocean accepts all rivers!",
                  "Marlon: They're bad, so you fight 'em. But first, say that in your own words. Then you'll know what you're "
                  "hopin' for.", "Marlon: Well then..."], "leave": [12, 60]},
              {"as": 0, "lines": ["{rival_name}: Is that guy laid back or just irresponsible? Anyway! We need to find Team "
                                  "Plasma. Let's check Route 22, west of here!"], "leave": [0, 13]}]},
]
HUMILAU = town(
    465, {4: _ball("Poke Ball on the pier", "SHELL_BELL", "b2_humilau_shell_bell", name="a Shell Bell"),
          7: _ball("Poke Ball by the north house", "PROTEIN", "b2_humilau_protein", name="a Protein"),
          8: _ball("Poke Ball by the east house", "HEART_SCALE", "b2_humilau_heart_scale", name="a Heart Scale"),
          12: _say("Swimmer by the north pier", "When I float on the waves like this, I'm a mermaid! There was a mermaid Gym Leader "
                                                "in Kanto, too."),
          11: _say("Girl playing tag", "Eek! Hee-hee-hee! Just try and catch me!"),
          10: _say("Boy playing tag", "A ha ha! Hey, wait up! I'm gonna catch you!"),
          13: _say("Black Belt", "Controlling the ocean, nature... It's not possible. People and Pokemon have to live with it!"),
          14: _say("Artist", "Treasure every meeting with Pokemon and people. There may not be another."),
          9: _say("Man on holiday", "Ahhh... The weather's great again. I've lost count of the days since my holiday started."),
          15: _say("Woman at the face board", "I'm a superfan of face boards! Some people call them photo boards!")},
    {16: ["HUMILAU CITY", "Calm and Sparkling Seas"], 17: ["MARINE TUBE AHEAD", "The Walk-Through Aquarium"],
     18: ["HUMILAU CITY POKEMON GYM", "Leader: Marlon", "More Splash than the Sea"]},
    {466: ("house", "tutor"), 467: ("house", "trade"), 468: ("house", "honeymoon"), 469: ("house", "luvdisc"),
     470: ("house", "mienfoo"), 472: ("center", "center"), 473: ("gym", "gym"), 471: ("gate", "tube", "MARINE_TUBE")},
    HUM_ROOMS,
    edges={"<": ("UNOVA_ROUTE_22", [(0, y) for y in range(12, 15)]), "v": ("UNOVA_ROUTE_21", [(x, 63) for x in range(9, 18)])},
    hidden={"15,14": "HEART_SCALE"}, scenes=HUM_SCENES, title="Humilau City")
HUMILAU["edge_to"] = dict({"0,%d" % y: [62, y] for y in range(12, 15)}, **{"%d,63" % x: [x, 1] for x in range(9, 18)})

# ---------------------------------------------------------------------------------------------------------------- Route 22
TERRAKION = {"text": "Terrakion", "action": "BOSS", "color": "RED", "_look": "mon:639",
             "condition": ["b2_colress_mchn", "not:b2_r22_terrakion"],
             "boss": {"id": 639, "name": "Terrakion", "level": 45, "victory_flag": "b2_r22_terrakion",
                      "lines": ["Gurooooohhh! Terrakion radiates a tremendous presence!"]}}
ROUTE_22 = route(
    474, {8: _ball("Poke Ball by the cliff", "MAX_POTION", "b2_r22_max_potion", name="a Max Potion"),
          9: _ball("Poke Ball in the south", "CALCIUM", "b2_r22_calcium", name="a Calcium"),
          10: _ball("Poke Ball on the walkway", "RARE_CANDY", "b2_r22_rare_candy", name="a Rare Candy"),
          11: _ball("Poke Ball by the grass", "POISON_BARB", "b2_r22_poison_barb", name="a Poison Barb"),
          13: _ball("Poke Ball up north", "PP_UP", "b2_r22_pp_up", name="a PP Up"),
          14: _ball("Poke Ball by the west cliff", "RED_SHARD", "b2_r22_red_shard", name="a Red Shard"),
          6: TERRAKION},
    {3: ["ROUTE 22"]},
    exits={">": ("HUMILAU_CITY", [(63, y) for y in range(12, 15)]), "<": ("GIANT_CHASM", [(5, 8)])},
    trainers={0: ("Ace Trainer Shel", 4), 1: ("Backpacker Myra", 3), 2: ("Pokemon Breeder Addison", 4),
              3: ("Ace Trainer Lucca", 4), 4: ("Backpacker Lowell", 2), 5: ("Hiker Justin", 2)},
    hidden={"48,6": "CARBOS", "34,18": "GREEN_SHARD"},
    scenes=[{"trigger": {"zone": [19, 9, 23, 12]}, "condition": ["b2_wave_badge", "not:b2_colress_mchn"], "flag": "b2_colress_mchn",
             "cast": [{"sheet": "mon:639", "from": [21, 10], "to": [21, 10], "stay": True, "lines": [
                 "Gurooooohhh!", "The one radiating such a tremendous presence is none other than Terrakion!"]},
                      {"sheet": "b2_c250.png", "from": [34, 10], "to": "player", "stay": True, "lines": [
                          "Colress: It's been a long time. Terrakion is one of the three who protected Pokemon from the flames "
                          "of a human war!",
                          "Colress: It must have caught the scent of danger from Team Plasma, and come seeking a Trainer strong "
                          "enough to stand up to them.",
                          "Colress: Being protected by Pokemon alone doesn't make you a Trainer. Care for them, to bring out "
                          "their power to its fullest! Here. This is from me!",
                          "{player_name} received the Colress Machine!",
                          "Colress: A prototype that energises Pokemon. It doesn't work in battle, but you may find a use for it.",
                          "Colress: Now that I think of it... in Seaside Cave on Route 21, I saw something that reminded me of "
                          "when we met on Route 4."], "leave": [63, 13]}]}],
    title="Route 22")
_put_char(ROUTE_22, 43, 23, "b")   # (Black 2's boulder, person 12: Strength)
ROUTE_22["edge_to"] = {"63,%d" % y: [1, y] for y in range(12, 15)}
ROUTE_22["gated_exits"] = {"GIANT_CHASM": ["beat_unova_champion"]}   # (batch 9b walks the Chasm; till then its menu place)

# ---------------------------------------------------------------------------------------------------------------- Route 21
ROUTE_21 = route(
    463, {7: _ball("Poke Ball on the rock", "BIG_PEARL", "b2_r21_big_pearl", name="a Big Pearl"),
          8: _ball("Poke Ball in the cove", "PP_UP", "b2_r21_pp_up", name="a PP Up")},
    {},
    exits={"^": ("HUMILAU_CITY", [(x, 0) for x in range(8, 19)]), "s": ("SEASIDE_CAVE", [(23, 49), (23, 50), (14, 50), (15, 50)]),
           "f": ("PLASMA_FRIGATE", [(32, 49)])},
    trainers={0: ("Swimmer F Kaoru", 2), 1: ("Swimmer M Kyle", 2), 2: ("Swimmer M Harold", 6), 3: ("Swimmer F Desiree", 7),
              4: ("Fisherman Kenzo", 1), 5: ("Doctor Braid", 1), 6: ("Black Belt Kenneth", 3)},
    title="Route 21")
ROUTE_21["split"] = True   # (the cove past Seaside Cave's east exit: only through the cave)
ROUTE_21["edge_to"] = {"%d,0" % x: [min(max(x, 9), 17), 62] for x in range(8, 19)}


# ---------------------------------------------------------------------------------------------------------------- Seaside Cave
SEA_CRUSTLE = [_say("Big boulder", "It's a big boulder, but it doesn't look like a Pokemon can move it...",
                    condition=["not:b2_colress_mchn"], _look="sheet:b2_c326.png"),
               {"text": "Big boulder ", "action": "BOSS", "color": "RED", "_look": "sheet:b2_c326.png",
                "condition": ["b2_colress_mchn", "not:b2_seaside_crustle"],
                "boss": {"id": 558, "name": "Crustle", "level": 45, "victory_flag": "b2_seaside_crustle",
                         "lines": ["You used the Colress Machine on the big boulder...", "Crus chul! It was a Crustle!"],
                         "won": ["The Colress Machine broke..."]}}]
SEA_ROCKY = {"text": "Black Belt Rocky", "action": "EVENT", "condition": ["not:b2_seaside_rocky"], "event": {
    "lines": ["Mmm! My Roggenrola and I have been waiting for a strong Trainer like you! If you want to pass, you must beat us!",
              "Can you defeat our rock-hard will?"],
    "battle": _b2(580, dialogue={"player_won": ["Mmm! Your strength is the real thing! We must become even sturdier. Farewell!"]}),
    "flag": "b2_seaside_rocky"}}
SEASIDE = route(
    515, {0: _ball("Poke Ball between the Rangers", "DIVE_BALL", "b2_sc_dive_ball", name="a Dive Ball"),
          1: _ball("Poke Ball by Battle Girl Tia", "FULL_RESTORE", "b2_sc_full_restore", name="a Full Restore"),
          2: _ball("Poke Ball on the dry land", "HEART_SCALE", "b2_sc_heart_scale", name="a Heart Scale"),
          3: _ball("Poke Ball on the cliff", "TM175", "b2_sc_tm06", name="TM175 Toxic"),
          9: SEA_CRUSTLE, 12: SEA_ROCKY,
          **{n: _say("Roggenrola" + " " * k, "Roggenrola: Rorooog!", condition=["not:b2_seaside_rocky"]) for k, n in enumerate((8, 10, 11))}},
    {},
    exits={"<": ("UNOVA_ROUTE_21", [(30, 10), (6, 14)]), "v": ("SEASIDE_CAVE_B1F", [(23, 7), (16, 15)]),
           "w": ("UNDELLA_BAY", [(6, 56)])},
    trainers={4: ("Pokemon Ranger Johan", 3), 5: ("Battle Girl Tia", 3), 6: ("Pokemon Ranger Mikiko", 3), 7: ("Black Belt Drago", 2)},
    hidden={"29,3": "CALCIUM", "6,30": "BLUE_SHARD"}, title="Seaside Cave")
SEASIDE["barred"] = [{"tiles": [[30, 10]], "until": {"flag_condition": "b2_seaside_crustle"}, "look": "unseen",
                      "lines": ["A big boulder blocks the way out."]}]
SEASIDE["gated_exits"] = {"UNDELLA_BAY": ["b2_seaside_rocky"]}
SEASIDE_B1F = route(
    516, {0: _ball("Poke Ball on the platform", "MAX_REPEL", "b2_sc_max_repel", name="a Max Repel"),
          1: _ball("Poke Ball by the boulders", "RARE_CANDY", "b2_sc_rare_candy", name="a Rare Candy")},
    {}, exits={"^": ("SEASIDE_CAVE", [(18, 4), (9, 14)])},
    trainers={3: ("Black Belt Rich", 3), 2: ("Battle Girl Maki", 3)}, title="Seaside Cave")
# (Black 2's boulders drop into the floor's holes, walk code 0x8081, to make the way across. Our walk grid has the holes as
#  rock, so, as Mistralton Cave's (6a), a boulder waits on each hole and Strength's push opens it; the seven loose boulders
#  of the file's floor are where the walkthrough's pushes end.)
for _x, _y in ((26, 3), (24, 9), (27, 9), (16, 10), (24, 10), (14, 20), (10, 21), (15, 21), (7, 22), (11, 22), (28, 22),
               (10, 25), (10, 26), (16, 26)):
    _put_char(SEASIDE_B1F, _x, _y, "b")
SEASIDE_B1F["split"] = True   # (each stairway its own way in: the boulders join them)
_put_char(SEASIDE_B1F, 24, 16, ".")   # (the Rare Candy's raised platform: our grid shuts it in; opened from below, as Route 13's Red Shard)


# ======================================================================================================== batch 9b-1 (11-24)
# The Plasma Frigate's second visit, moored off Route 21 (zone 552 again: PLASMA_FRIGATE's story map while b2_frigate2_open
# and not b2_frigate2_done): the North Entrance (Black 2's 553: four switches; White 2's 563: the password, five clues and the
# Plasma Card), the hall below (558) and its rooms (559, 560, 575-583) joined by warp panels (the file's own warps), the
# Command Center (556: Zinzolin shows off Kyurem; you and Hugh against Zinzolin and a Grunt; the Shadow Triad throws you out).
# Flags: b2_seaside_crustle -> b2_frigate2_open (Route 21's cove: Hugh, Marlon's gangplank) -> b2_frigate2_deck (the deck's
# Grunt) -> b2_frigate2_north (the North Entrance's double battle) -> the switches b2_fs_1..4 / the password b2_fp_password ->
# b2_frigate2_cc (the Command Center) -> b2_frigate2_done (back on Route 21's beach) -> b2_r21_cheren (Cheren: the Giant Chasm).
_F2 = ["b2_frigate2_open", "not:b2_frigate2_done"]
_HUGH_50 = {"name": "{rival_name}", "class": "PKMN_TRAINER", "sprite": "hugh.png", "team": _b2(794)["team"],
            "levels": _b2(794)["levels"],
            "team_choice": {s: _TEAMS[str(t)]["team"] for s, t in zip(("495", "498", "501"), (794, 795, 796))}}
_F2_ROOMS = {553: "north", 563: "north", 556: "command", 558: "hall", 559: "room_nw", 560: "room_w", 575: "room_sw",
             576: "room_ne", 577: "room_e", 578: "room_se", 579: "cabin_1", 580: "cabin_2", 581: "cabin_3", 582: "cabin_4",
             583: "dining"}
OUTSIDE.update({553: 552, 563: 552, 558: 552, 556: -1, 559: -1, 560: -1, 575: -1, 576: -1, 577: -1, 578: -1, 579: -1, 580: -1,
                581: -1, 582: -1, 583: -1})


def _f2_room(z, people, w2=False, **kw):
    """A frigate room: its doors to the other rooms are the file's warp panels (stairs by zone)."""
    stairs, letters = {}, iter("pqrsuyzkjghtwn")
    for d in GEO[str(z)]["doors"]:
        to = d["to"]
        if to in _F2_ROOMS and to != z and to not in stairs and OUTSIDE.get(z) != to and (to != 563 or w2) and (to != 553 or not w2):
            stairs[to] = (next(letters), "ROOM:" + _F2_ROOMS[to])   # (a letter each: one per room it leads to)
    out_door = kw.pop("out_door", (0, 0))
    r = room(z, people, {}, out_door, stairs=stairs, scenes=kw.pop("scenes", None))
    r["title"] = "Plasma Frigate"
    r.update(kw)
    return r


_GRUNT = lambda n, tid, flag, line, after: (n, _b2_battle("Plasma Grunt" + " " * (n % 7), tid, flag, [line],
                                                          ["Team Plasma: Tch...!"], [after]))
_CLUES = [("b2_fp_clue_%d" % k, line) for k, line in enumerate((
    "Team Plasma: The password? Its first part is... no, I won't tell you! ...Fine. It's the first thing Ghetsis taught us.",
    "Team Plasma: The second part? It's the name of the ship. Shhh!",
    "Team Plasma: You'll never guess the third part... It's how many Sages there are. Oops.",
    "Team Plasma: The fourth part is what Lord N wanted for Pokemon, two years ago. ...Don't tell anyone I said that.",
    "Team Plasma: The last part? It's the colour of our new uniforms. Everyone knows that!"), 1)]


def _f2_rooms(w2):
    rooms = {
        "north": _f2_room(553 if not w2 else 563, {
            0: _say("{rival_name}", "{rival_name}: They didn't have Purrloin with them!", condition=["b2_frigate2_north"])},
            w2=w2, out_door=(18, 14), scenes=[
                {"trigger": "enter", "condition": ["not:b2_frigate2_north"], "flag": "b2_frigate2_north_met",
                 "cast": [{"sheet": "b2_plasma_grunt_f.png", "from": [11, 10], "to": [11, 11], "stay": True,
                           "lines": ["Team Plasma: Who are you?"]},
                          {"sheet": "b2_hugh.png", "from": [11, 15], "to": "player", "stay": True,
                           "lines": ["{rival_name}: Just to let you know... you're about to feel my rage!"]}],
                 "event": {"flag": "b2_frigate2_north",
                           "battle": _b2(798, battle_options={"double": True, "partner": _HUGH_50, "second_trainer": _b2(799)},
                                         dialogue={"player_won": [
                                             "Team Plasma: Ugh! We have to tell the others. We have to protect the "
                                             + ("password!" if w2 else "switches!"),
                                             "{rival_name}: Barriers, huh... " + (
                                                 "And a device for a password. We have to get it out of Team Plasma! Let's "
                                                 "split up and find it!" if w2 else
                                                 "We should press the switches to switch them off! Let's split up and look "
                                                 "for them!")]})}}])}
    if not w2:   # (Black 2: a switch beside each warp panel's landing; all four and the barrier goes)
        sw = [(6, 7), (6, 12), (16, 7), (16, 12)]
        rooms["north"]["scenes"] = list(rooms["north"].get("scenes") or []) + [
            {"trigger": {"zone": [x, y, x, y]}, "condition": ["b2_frigate2_north", "not:b2_fs_%d" % k], "flag": "b2_fs_%d" % k,
             "cast": [], "call": ["Click! You pressed the switch.", "From behind the wall, you heard a barrier switch off!"]}
            for k, (x, y) in enumerate(sw, 1)]
        need = ["b2_fs_%d" % k for k in range(1, 5)]
    else:        # (White 2: five clues from the Grunts and the Plasma Card, then the device takes the password)
        need = ["b2_fp_password"]
        rooms["north"]["scenes"] = list(rooms["north"].get("scenes") or []) + [
            {"trigger": {"zone": [9, 9, 13, 9]}, "condition": ["b2_frigate2_north", "not:b2_fp_card"], "every": True,
             "cast": [], "call": ["There is a device... It seems that a card key is needed to enter a password."], "push": [0, 1]},
            {"trigger": {"zone": [9, 9, 13, 9]}, "condition": ["b2_fp_card", {"any": ["not:" + c for c, _l in _CLUES]}],
             "every": True, "cast": [], "call": ["There is a device for entering a password... but you don't know it all yet.",
                                                 "(The Grunts below know the parts: five of them.)"], "push": [0, 1]},
            {"trigger": {"zone": [9, 9, 13, 9]}, "condition": ["b2_fp_card"] + [c for c, _l in _CLUES] + ["not:b2_fp_password"],
             "flag": "b2_fp_password", "cast": [], "call": ["You entered the password with the Plasma Card...",
                                                           "You succeeded in entering the password!",
                                                           "All the barriers were deactivated, and now you can proceed!"]}]
    rooms["north"]["barred"] = [{"tiles": [[x, 8] for x in range(9, 14)], "until": {"condition": need}, "look": "unseen",
                                 "lines": ["Be careful! The barriers are electrified!"]}]
    rooms["command"] = _f2_room(556, {}, w2=w2, scenes=[
        {"trigger": {"zone": [11, 18, 13, 18]}, "condition": ["not:b2_frigate2_cc"], "flag": "b2_frigate2_cc_met",
         "cast": [{"sheet": "b2_c302.png", "from": [12, 16], "to": [12, 17], "stay": True, "lines": [
             "Zinzolin: You're an impressive Trainer to have made it this far. Since you went to such trouble, I'll show you "
             "something. This is...",
             "Zinzolin: The legendary Pokemon of ice! Its name is Kyurem!",
             "Zinzolin: The ice we fired into Opelucid was made with Kyurem's power and Team Plasma's technology!",
             "Zinzolin: You could become a threat to Team Plasma, so we will eliminate you here!"]},
                  {"sheet": "b2_hugh.png", "from": [12, 20], "to": "player", "stay": True, "lines": [
                      "{rival_name}: Not with me around, you won't! Thanks for removing the barrier!",
                      "Zinzolin: Hmph! We'll simply eliminate both of you!"]}],
         "event": {"flag": "b2_frigate2_cc",
                   "battle": _b2(347, battle_options={"double": True, "partner": _HUGH_50, "second_trainer": _b2(724)},
                                 dialogue={"player_won": [
                                     "Zinzolin: It looks like Kyurem has fully recovered. We'll put the DNA Splicers to good use.",
                                     "Zinzolin: I'll let you take care of them, Shadow Triad!"]})}},
        {"trigger": {"zone": [8, 14, 16, 20]}, "condition": ["b2_frigate2_cc", "not:b2_frigate2_done"], "flag": "b2_frigate2_done",
         "cast": [{"sheet": "b2_c182.png", "from": [10, 18], "to": "player", "stay": True,
                   "lines": ["Shadow Triad: Move.", "The Shadow Triad seized you!",
                             "...You were thrown off the ship, onto Route 21's beach!"]}],
         "event": {"flag": "b2_frigate2_done", "travel": "UNOVA_ROUTE_21"}}])   # (11-25: set before the ride - the travel leaves first)
    rooms["hall"] = _f2_room(558, dict([
        _GRUNT(4, 801, "b2_f2_g801", "Team Plasma: Intruders!", "Team Plasma: For now, let them through!"),
        _GRUNT(3, 800, "b2_f2_g800", "Team Plasma: Don't get in our way!", "Team Plasma: The others will stop you!"),
        _GRUNT(5, 812, "b2_f2_g812", "Team Plasma: Look sharp! You're on the Plasma Frigate!",
               "Team Plasma: I don't know anything about your Purrloin or whatever!"),
        _GRUNT(6, 802, "b2_f2_g802", "Team Plasma: The heart of this ship is no place for kids!", "Team Plasma: The sky sure is vast."),
        (0, _say("Spy in a uniform", "This uniform's a disguise. I'm ex-Team Plasma, a spy for Rood. On this ship you move by "
                                     "warp panels. Look sharp!",
                 "You need the Plasma Card to enter the password! A woman in the dining hall has one." if w2 else
                 "Step on four switches to remove the barrier!")),
        (7, _say("{rival_name}", "{rival_name}: Again?! These warp panels are everywhere..."))]),
        w2=w2, out_door=(17, 18))
    rooms["room_nw"] = _f2_room(559, dict([_GRUNT(0, 426, "b2_f2_g426", "Team Plasma: Plasmaaaa!", "Team Plasma: Oooh..."),
                                           _GRUNT(1, 427, "b2_f2_g427", "Team Plasma: Trubbish time!", "Team Plasma: You're intense!")]), w2=w2)
    rooms["room_w"] = _f2_room(560, {0: _say("Grunt resting", "Team Plasma: Zzz... Zzz... Looks like she's asleep.")}, w2=w2)
    rooms["room_sw"] = _f2_room(575, dict([_GRUNT(0, 343, "b2_f2_g343", "Team Plasma: Look how many of us there are!",
                                                  "Team Plasma: Strong for such a little brat!"),
                                           _GRUNT(1, 436, "b2_f2_g436", "Team Plasma: Pawniard, go!", "Team Plasma: Tch!")]), w2=w2)
    rooms["room_ne"] = _f2_room(576, {0: _ball("Poke Ball in the cabin", "MAGMARIZER", "b2_f2_magmarizer", name="a Magmarizer"),
                                      1: _say("Grunt by the bunks", "Team Plasma: I knew Ghetsis was using me... but I had friends here."),
                                      2: _say("Grunt at the desk", "Team Plasma: And did you find the swimsuit guy who lowered the "
                                                                   "gangplank?")}, w2=w2)
    rooms["room_e"] = _f2_room(577, dict([_GRUNT(0, 429, "b2_f2_g429", "Team Plasma: You won't reach the heart of the ship!",
                                                 "Team Plasma: I didn't stand a chance..."),
                                          _GRUNT(1, 428, "b2_f2_g428", "Team Plasma: Weezing, Explosion!", "Team Plasma: Sniff...")]), w2=w2)
    rooms["room_se"] = _f2_room(578, dict([_GRUNT(0, 437, "b2_f2_g437", "Team Plasma: Deino, Sneasel, get them!",
                                                  "Team Plasma: Our plans might fail again...")]), w2=w2)
    clue_people = {579: [0], 580: [0], 581: [0], 582: [0, 1], 583: [0, 1]}
    k = 0
    for z, ns in clue_people.items():
        ppl = {}
        for n in ns:
            if k < len(_CLUES) and w2:
                flag, line = _CLUES[k]
                ppl[n] = {"text": "Plasma Grunt" + " " * k, "action": "EVENT", "condition": ["b2_frigate2_north"],
                          "event": {"lines": [line], "flag": flag, "done": [line]}}
            else:
                ppl[n] = _say("Plasma Grunt" + " " * (k + 3), "Team Plasma: What's with this Trainer?! It reminds me of the one "
                                                              "who messed with us two years ago...")
            k += 1
        if z == 583:
            ppl[2] = _ball("Poke Ball in the dining hall", "ELECTIRIZER", "b2_f2_electirizer", name="an Electirizer")
            ppl[3] = _say("Cook", "Cook: Even Team Plasma needs feeding!")
            ppl[4] = ({"text": "Grunt with the Plasma Card", "action": "EVENT", "condition": ["b2_frigate2_north"], "event": {
                "lines": ["Team Plasma: You want my Plasma Card? ...I'm off duty. Take it, just leave me alone!",
                          "{player_name} received the Plasma Card!"], "flag": "b2_fp_card",
                "done": ["Team Plasma: I'm off duty, I said!"]}} if w2 else
                _say("Grunt at the table", "Team Plasma: The food here is terrible."))
        rooms[_F2_ROOMS[z]] = _f2_room(z, ppl, w2=w2)
    for r in rooms.values():
        r.setdefault("title", "Plasma Frigate")
    return rooms


def _frigate2(w2):
    m = route(
        552, {20: _say("Plasma Grunt by the gangway", "Team Plasma: You must be friends of Smiley Swimsuit, who lowered the "
                                                      "gangplank!", condition=["not:b2_frigate2_deck"]),
              0: _say("{rival_name}", "{rival_name}: Let's find a way inside!", condition=["b2_frigate2_deck"])},
        {}, exits={"<": ("UNOVA_ROUTE_21", [(8, y) for y in range(29, 33)])},
        rooms=_f2_rooms(w2),
        inside={"18,14": "north", **{"%d,18" % x: "hall" for x in range(17, 20)}, **{"%d,43" % x: "hall" for x in range(17, 20)}},
        scenes=[{"trigger": {"zone": list(FRIGATE_ZONE)}, "condition": ["not:b2_frigate2_deck"], "flag": "b2_frigate2_deck_met",
                 "cast": [{"sheet": "b2_plasma_grunt_m.png", "from": [23, 25], "to": "player", "stay": True, "lines": [
                     "Team Plasma: You! You even got the roadblock Crustle out of the way! Here I come! Plasmaaaa!"]}],
                 "event": {"flag": "b2_frigate2_deck",
                           "battle": _b2(500, dialogue={"player_won": ["Team Plasma: Oh no! The hatch is still open!"]})}}],
        title="Plasma Frigate")
    _doors(m, m["inside"])
    m["barred"] = [{"tiles": [[x, 18] for x in range(17, 20)] + [[18, 14]], "until": {"flag_condition": "b2_frigate2_deck"},
                    "look": "unseen", "lines": ["A Grunt by the gangway is watching the hatches..."]}]
    return m


FRIGATE["story_maps"] = list(FRIGATE.get("story_maps") or []) + [
    {"when": ["unova_version:WHITE_2"] + _F2, "map": _frigate2(True)},
    {"when": _F2, "map": _frigate2(False)}]
ROUTE_21["scenes"] = list(ROUTE_21.get("scenes") or []) + [
    {"trigger": {"zone": [28, 47, 28, 50]}, "condition": ["b2_seaside_crustle", "not:b2_frigate2_open"], "flag": "b2_frigate2_open",
     "cast": [{"sheet": "b2_hugh.png", "from": [23, 50], "to": "player", "stay": True, "lines": [
         "{rival_name}: You found them! I knew you could do it! But... how do we get in?"]},
              {"sheet": "b2_c230.png", "from": [34, 49], "to": [31, 49], "stay": True, "lines": [
                  "???: Hold up!", "A heavy gangplank fell with a solid thud...", "Marlon: Eh, this should do it!",
                  "{rival_name}: I thought you weren't going to fight Team Plasma?",
                  "Marlon: Team Plasma's not botherin' me. But you're havin' trouble, so I've got to help out! That's what I want to do!",
                  "Marlon: Believe in somethin'! The strength of your beliefs is what gives you and your Pokemon power!",
                  "Marlon: I made some noise, so some people came out! Hey, be careful, 'K!"], "leave": [34, 60]},
              {"as": 0, "lines": ["{rival_name}: He sure doesn't follow through! ...Well, he was being kind in his own way. "
                                  "All right, I'm going in!"], "leave": [32, 49]}]},
    {"trigger": "enter", "condition": ["b2_frigate2_done", "not:b2_r21_cheren"], "flag": "b2_r21_cheren",
     "cast": [{"sheet": "b2_hugh.png", "from": [26, 49], "to": "player", "stay": True, "lines": [
         "The Plasma Frigate rose into the air and flew off!",
         "{rival_name}: Team Plasma! No matter where you fly, I won't let you get away!"]},
              {"sheet": "b2_cheren.png", "from": [20, 49], "to": "player", "stay": True, "lines": [
                  "Cheren: Sorry I'm late... I suspect they're flying toward the Giant Chasm.",
                  "{rival_name}: The Giant Chasm! That's deep in Route 22, right? OK, I'm going! {player_name}! You come too!",
                  "Cheren: Kyurem! Team Plasma is using its power for evil? If Kyurem is a legendary Dragon-type, only {legend} or "
                  "{other_legend} could stand up to it... but neither of them is here.",
                  "Cheren: You can get to the Giant Chasm from Route 22."], "leave": [14, 50]},
              {"as": 0, "lines": [], "leave": [14, 50]}]}]
ROUTE_21["barred"] = [{"tiles": [[32, 49]], "until": {"flag_condition": "b2_frigate2_open"}, "look": "unseen",
                       "lines": ["The Plasma Frigate's hatch is shut tight."]},
                      {"tiles": [[32, 49]], "when": {"condition": ["b2_frigate2_done"]}, "look": "unseen",
                       "lines": ["The ship has flown away."]}]
ROUTE_21["gated_exits"] = {"PLASMA_FRIGATE": ["b2_frigate2_open"]}


# ======================================================================================================== batch 9b-2 (11-24)
# The Giant Chasm: the outer cave (231: GIANT_CHASM; Rood's spy sends the Grunts off; the Route 23 mouth held by two Grunts
# till the story's done), the crater forest (GIANT_CHASM_FOREST: 232, and 233 while the frigate's docked there: Rood's former
# Plasma against the new, a double battle with Hugh), the inner cave (GIANT_CHASM_CAVE: 234; its deepest room 604: Ghetsis,
# N on {legend}, the fused {kyurem}, Ghetsis's battle). The frigate docked in the crater (PLASMA_FRIGATE's story map while
# b2_frigate2_done and not b2_chasm_done): the deck 562 (Hugh holds the Grunts off), the stern 554, Kyurem's room 561 (Black 2:
# four red switches) / 564 (White 2: the Plasma Card and the password), the Control Room 555 (Colress), Ghetsis's room 557
# (the Shadow Triad; Hugh's sister's Liepard), whose hatch lets out into the forest.
# Flags: b2_frigate2_done -> b2_chasm_spy -> b2_chasm_rood -> b2_fk_1..4 / b2_fk_password -> b2_f3_zinzolin ->
# b2_colress_beaten -> b2_f3_ghetsis -> b2_shadow_1..3 -> b2_liepard_back -> b2_chasm_ghetsis -> b2_kyurem_fused ->
# b2_ghetsis_beaten -> b2_chasm_done (+ b2_opelucid_thawed: Opelucid, Routes 9 and 11 thaw; Route 23 opens).
_F3 = ["b2_frigate2_done", "not:b2_chasm_done"]
OUTSIDE.update({554: 562, 557: -1, 561: -1, 564: -1, 555: -1, 604: 234})
# (11-25, the Journal's PT_FULL + Bulbapedia: Black 2's lower deck is the PASSWORD puzzle, White 2's the WARP PANEL one -
#  the opposite of the upper deck. 561 (Black 2) has the scripted Grunts n0-n7: the card holder is 439 (Trubbish, Zangoose);
#  its switch crosses are sealed leftovers. 564 (White 2): the four switches sit in side pockets only its panels reach.)
_KYUREM_ROOM_B2 = {7: 434, 6: 435, 19: 808, 20: 810, 21: 811}
_KYUREM_ROOM_W2 = {0: 445, 1: 446, 2: 447, 3: 448, 7: 449, 4: 452, 5: 453, 6: 454, 19: 811}
_B2_CLUES = [(1, 438), (2, 430), (3, 431), (4, 432), (5, 433)]
_W2_SWITCHES = [((9, 16), 18), ((9, 21), 17), ((21, 16), 16), ((21, 21), 15)]   # (each lowers one row of the barrier)
_W2_PANELS = {(7, 16): (11, 48), (23, 16): (25, 41), (23, 21): (19, 48), (7, 21): (5, 41), (5, 41): (7, 21),
              (11, 41): (5, 54), (11, 48): (7, 16), (11, 54): (25, 54), (5, 54): (11, 41), (19, 54): (19, 41),
              (25, 54): (11, 54), (19, 41): (19, 54), (19, 48): (23, 21), (25, 41): (23, 16)}   # (564's scripts 27-40)


def _prize(tid, **items):
    """A battle's own rewards plus a gift after it (an event's battle ends the event: Rood's Max Revives, Colress's Master Ball)."""
    return {**(_b2(tid).get("rewards") or {}), **items}


def _f3_rooms(w2):
    kz = 564 if w2 else 561
    stern = room(554, {0: _b2_battle("Plasma Grunt", 807, "b2_f3_g807", ["Team Plasma: Intruders at the stern!"],
                                     ["Team Plasma: Tch!"], ["Team Plasma: The warp panel leads to the heart of the ship."]),
                       1: _b2_battle("Plasma Grunt ", 809, "b2_f3_g809", ["Team Plasma: You won't reach Kyurem!"],
                                     ["Team Plasma: Too strong..."], ["Team Plasma: Go on, then..."])}, {}, (32, 49))
    stern["title"] = "Plasma Frigate"
    stern["links"] = {"10,5": ["kyurem", 15, 22]}
    cage = [9, 16, 18, 17] if not w2 else [11, 16, 18, 17]
    kpeople = {8: _say("Kyurem in its cage", "Haahra...", _look="mon:646"),
               (11 if not w2 else 9): _say("Spy", "Former Team Plasma: Remember me? I'm Rood's spy! " + (
                   "Ride the warp panels to the four switches to drop the barriers!" if w2 else
                   "You need the Plasma Card and the whole password to drop the barrier. Five Grunts each know a part."))}
    for k, n in enumerate(cage):
        kpeople[n] = _say("Grunt by the cage" + " " * k, ("Team Plasma: Kyurem's power will freeze all of Unova!",
                                                          "Team Plasma: Don't come any closer to Kyurem!",
                                                          "Team Plasma: The DNA Splicers are ready...",
                                                          "Team Plasma: Lord Ghetsis will be pleased.")[k])
    for k, (n, tid) in enumerate(sorted((_KYUREM_ROOM_W2 if w2 else _KYUREM_ROOM_B2).items())):
        who = "Doctor" if tid == 811 else "Plasma Grunt"
        kpeople[n] = _b2_battle(who + " " * (k + 2), tid, "b2_fk_t%d" % tid,
                                ["Doctor: I treat Team Plasma's Pokemon. ...But first, a battle!"] if tid == 811 else
                                ["Team Plasma: You won't get past the pipes!"],
                                ["Doctor: Hm. Your Pokemon are healthy."] if tid == 811 else ["Team Plasma: Plasmaaa..."],
                                ["Doctor: Kyurem is weakened... It isn't right."] if tid == 811 else
                                ["Team Plasma: Kyurem is at the top of the ship."])
    if not w2:
        kpeople[0] = {"text": "Grunt with the Plasma Card", "action": "EVENT", "event": {
            "lines": ["Team Plasma: I have the Plasma Card! You want it, don't you? Battle me!"],
            "battle": _b2(439), "flag": "b2_fk_card",
            "done": ["Team Plasma: Fine, keep the card. You still need the password, and I'm not telling!"]}}
        for k, (n, tid) in enumerate(_B2_CLUES, 1):
            kpeople[n] = {"text": "Plasma Grunt" + " " * (k + 20), "action": "EVENT", "event": {
                "lines": ["Team Plasma: The password? You'll have to beat it out of me!"], "battle": _b2(tid),
                "flag": "b2_fk_clue_%d" % k,
                "done": ["Team Plasma: Fine... part %d of the password is... (You noted it down.)" % k]}}
    items = ({12: ("ZINC", "a Zinc"), 15: ("POWER_BELT", "a Power Belt"), 13: ("MAX_ELIXIR", "a Max Elixir"),
              14: ("MAX_REVIVE", "a Max Revive")} if w2 else
             {12: ("ZINC", "a Zinc"), 15: ("POWER_BAND", "a Power Band"), 13: ("MAX_ELIXIR", "a Max Elixir"),
              14: ("MAX_REVIVE", "a Max Revive")})
    for n, (item, name) in items.items():
        kpeople[n] = _ball("Poke Ball in the pipes" + " " * n, item, "b2_fk_" + item.lower(), name=name)
    k3 = room(kz, kpeople, {}, (0, 0))
    k3["title"] = "Plasma Frigate"
    k3["links"] = {"26,10": ["control", 7, 13], "4,10": ["ghetsis", 9, 9], "15,21": ["stern", 10, 6]}
    need = ["b2_fk_%d" % i for i in range(1, 5)] if w2 else ["b2_fk_password"]
    if w2:
        k3["links"].update({"%d,%d" % a: ["kyurem", b[0], b[1]] for a, b in _W2_PANELS.items()})
    k3["barred"] = [{"tiles": [[x, 14] for x in range(13, 18)], "until": {"condition": need}, "look": "unseen",
                     "lines": ["Be careful! The barriers are electrified!"]},
                    {"tiles": [[4, 10]], "until": {"flag_condition": "b2_colress_beaten"}, "look": "unseen",
                     "lines": ["The warp panel won't work yet. Something in the Control Room is keeping it off."]}]
    sc = []
    if w2:
        sc += [{"trigger": {"zone": [x, y, x, y]}, "condition": ["not:b2_fk_%d" % i], "flag": "b2_fk_%d" % i, "cast": [],
                "call": ["You stepped on a switch!", "One of the electrified barriers switched off."]}
               for i, ((x, y), _row) in enumerate(_W2_SWITCHES, 1)]
        k3["barred"] += [{"tiles": [[x, row] for x in range(13, 18)], "until": {"flag_condition": "b2_fk_%d" % i}, "look": "unseen",
                          "lines": ["Be careful! The barriers are electrified!"]} for i, (_xy, row) in enumerate(_W2_SWITCHES, 1)]
    else:
        clues = ["b2_fk_clue_%d" % i for i in range(1, 6)]
        sc += [{"trigger": {"zone": [13, 15, 17, 15]}, "condition": ["not:b2_fk_card"], "every": True, "cast": [],
                "call": ["There is a device... It seems that a card key is necessary to enter a password."], "push": [0, 1]},
               {"trigger": {"zone": [13, 15, 17, 15]}, "condition": ["b2_fk_card", {"any": ["not:" + c for c in clues]}],
                "every": True, "cast": [], "call": ["You don't know the whole password yet. (Five Grunts on this floor each "
                                                    "know a part.)"], "push": [0, 1]},
               {"trigger": {"zone": [13, 15, 17, 15]}, "condition": ["b2_fk_card"] + clues + ["not:b2_fk_password"],
                "flag": "b2_fk_password", "cast": [], "call": ["You entered the password with the Plasma Card...",
                                                              "You succeeded in entering the password!",
                                                              "All barriers were deactivated, and you can proceed now."]}]
    sc.append({"trigger": {"zone": [13, 18, 17, 18]}, "condition": ["not:b2_f3_zinzolin"], "flag": "b2_f3_zinzolin_met",
               "cast": [{"sheet": "b2_c302.png", "from": [15, 16], "to": [15, 17], "stay": True, "lines": [
                   "Zinzolin: How did you get in here? You won't take Kyurem from us!",
                   "Zinzolin: You don't have the sense to know when to quit. It's an act of mercy to end this now!"]}],
               "event": {"flag": "b2_f3_zinzolin", "battle": _b2(497, dialogue={"player_won": [
                   "Zinzolin: Beaten again?! No matter! Team Plasma will get the last laugh!",
                   "Zinzolin: Kyurem's cage can't be opened from here. Only the Control Room can do that..."]})}})
    k3["scenes"] = sc
    control = room(555, {0: {"text": "Colress", "action": "EVENT", "condition": ["not:b2_colress_beaten"], "event": {
        "lines": ["Colress: Welcome! I was asked by an acquaintance to help with his research: to bring out the entirety of "
                  "Pokemon's potential! I don't care what it takes!",
                  "Colress: Bonds between Pokemon and Trainers, or Team Plasma's merciless approach... Battle me, and show me "
                  "which is right!"],
        "battle": _b2(344, dialogue={"player_won": [
            "Colress: So strong! You bring out your Pokemon's power with respect and love!",
            "Colress: Whether Team Plasma wins or you win will decide how people and Pokemon should be. Here: I've switched "
            "on the warp panel on the west side of Kyurem's prison.",
            "Colress: And take this. I no longer need it."]}, rewards=_prize(344, MASTER_BALL=1)),
        "flag": "b2_colress_beaten"}}}, {}, (0, 0))
    control["title"] = "Control Room"
    control["links"] = {"7,14": ["kyurem", 25, 12]}
    shadows = {n: {"text": "Shadow Triad" + " " * k, "action": "EVENT", "condition": ["b2_f3_ghetsis", "not:b2_liepard_back"],
                   "event": {"lines": [line], "battle": _b2(tid, dialogue={"player_won": [
                       "Shadow Triad: Even if I lose, Lord Ghetsis simply has to win..."]}),
                       "flag": "b2_shadow_%d" % k, "done": ["Shadow Triad: We swore loyalty to Lord Ghetsis, since he saved us."]}}
               for k, (n, tid, line) in enumerate(((1, 348, "Shadow Triad: If you want to go any further, you'll have to get "
                                                                "past us."),
                                                   (3, 498, "Shadow Triad: I have no problem with you, but this is for Lord "
                                                            "Ghetsis!"),
                                                   (5, 499, "Shadow Triad: Can you defeat all three of us?")), 1)}
    ghetsis = room(557, {**shadows, 2: _say("Liepard", "Liepard: Grrrrrr...", condition=["not:b2_liepard_back"])}, {}, (0, 0),
                   exits_extra={233: ("w", "GIANT_CHASM_FOREST")}, scenes=[
        {"trigger": "enter", "condition": ["not:b2_f3_ghetsis"], "flag": "b2_f3_ghetsis",
         "cast": [{"sheet": "b2_c301.png", "from": [11, 2], "to": [11, 4], "stay": True, "lines": [
             "???: That blasted Colress! This is how he repays me for making him the boss of Team Plasma's science?",
             "Ghetsis: ...How fortunate for you. Few hear one of my speeches alone.",
             "Ghetsis: Team Plasma will take Kyurem's true power to its limit and freeze Unova. The terrified people and "
             "Pokemon will bow... to me!",
             "Ghetsis: Kyurem is an empty being, the remnant left when the dragon split in two. It will be the vessel into "
             "which my desires are poured!",
             "Shadow Triad: Lord Ghetsis. Kyurem has been transferred!",
             "Ghetsis: The era in which I rule Unova has arrived! I'll let you take care of this!"], "leave": [11, 0]},
                  {"sheet": "b2_hugh.png", "from": [11, 15], "to": [10, 10], "stay": True, "lines": [
                      "{rival_name}: Wait... You're one of the Shadow Triad. Tell me about the Purrloin stolen in Aspertia!",
                      "Shadow Triad: I stole that Pokemon five years ago in Aspertia. Now it only listens to me. Such is the "
                      "fate of Pokemon.",
                      "Shadow Triad: You there! I won't let you interfere with Lord Ghetsis's plans!"]}]},
        {"trigger": {"zone": [7, 8, 15, 15]}, "condition": ["b2_shadow_1", "b2_shadow_2", "b2_shadow_3", "not:b2_liepard_back"],
         "flag": "b2_liepard_back",
         "cast": [{"sheet": "b2_c182.png", "from": [11, 6], "to": "player", "stay": True, "lines": [
             "Shadow Triad: No matter. All you can do now is watch Lord Ghetsis freeze Unova solid.",
             "Shadow Triad: I'll return this Pokemon to you. I have no further need of it."], "leave": [11, 0]},
                  {"sheet": "b2_hugh.png", "from": [11, 15], "to": "player", "stay": True, "lines": [
                      "{rival_name}: My sister's Pokemon... it evolved into Liepard. But now it's glaring at me... Why?!",
                      "{rival_name}: ...{player_name}. If we let Team Plasma do what they want, there'll be more sad "
                      "Pokemon like Purrloin and Kyurem...",
                      "{rival_name}: Let's go. Ghetsis went to the cave on the far side of the crater!"], "leave": [11, 17]}]}])
    ghetsis["title"] = "Plasma Frigate"
    ghetsis["links"] = {"8,9": ["kyurem", 4, 11]}
    ghetsis["edge_to"] = {"%d,16" % x: [49, 64] for x in range(10, 13)}   # (its hatch: out into the forest below the ship)
    return {"stern": stern, "kyurem": k3, "control": control, "ghetsis": ghetsis}


def _frigate3(w2):
    m = route(562, {4: _say("{rival_name}", "{rival_name}: I'll hold these guys off! Go on, find Kyurem!"),
                    0: _say("Plasma Grunt", "Team Plasma: The ship's been boarded?!"),
                    1: _say("Plasma Grunt ", "Team Plasma: Get them!"), 2: _say("Plasma Grunt  ", "Team Plasma: Plasmaaa!"),
                    3: _say("Plasma Grunt   ", "Team Plasma: Hold the line!")},
              {}, exits={"<": ("GIANT_CHASM_FOREST", [(22, y) for y in range(29, 32)])},
              rooms=_f3_rooms(w2), inside={"32,49": "stern"}, title="Plasma Frigate")
    _doors(m, m["inside"])
    m["edge_to"] = {"22,%d" % y: [41, 48] for y in range(29, 32)}
    return m


FRIGATE["story_maps"] = list(FRIGATE.get("story_maps") or []) + [
    {"when": ["unova_version:WHITE_2"] + _F3, "map": _frigate3(True)}, {"when": _F3, "map": _frigate3(False)}]

# ------------------------------------------------------------------------------------------------- the Giant Chasm
CHASM = route(
    231, {12: _ball("Poke Ball by a boulder", "STAR_PIECE", "b2_gc_star_piece", name="a Star Piece"),
          5: _ball("Poke Ball across the water", "TM135", "b2_gc_tm13", name="TM135 Ice Beam"),
          4: _ball("Poke Ball in the south-west", "MAX_REPEL", "b2_gc_max_repel", name="a Max Repel"),
          7: _say("Plasma Grunt", "Team Plasma: The area past here is important! Nobody gets by!", condition=["not:b2_chasm_done"]),
          8: _say("Plasma Grunt ", "Team Plasma: How long does 'wait till everyone arrives' mean, exactly?",
                  condition=["not:b2_chasm_done"])},
    {},
    exits={">": ("UNOVA_ROUTE_22", [(62, 12)]), "<": ("UNOVA_ROUTE_23", [(1, 22)]), "^": ("GIANT_CHASM_FOREST", [(23, 50)]),
           "v": ("UNOVA_ROUTE_13", [(23, 62)])},
    hidden={"15,58": "STAR_PIECE", "6,6": "ULTRA_BALL", "40,7": "ICE_GEM"},
    scenes=[{"trigger": {"zone": [60, 36, 62, 38]}, "condition": ["b2_frigate2_done", "not:b2_chasm_spy"], "flag": "b2_chasm_spy",
             "cast": [{"sheet": "b2_plasma_grunt_m.png", "from": [60, 39], "to": "player", "stay": True,
                       "lines": ["Team Plasma: Halt! Nobody goes past here!"]},
                      {"sheet": "b2_hugh.png", "from": [61, 26], "to": "player", "stay": True,
                       "lines": ["{rival_name}: Out of the way, or we'll battle our way through!"]},
                      {"sheet": "b2_plasma_grunt_m.png", "from": [60, 46], "to": [60, 41], "stay": True, "lines": [
                          "Team Plasma: Hey, you two! Lord Ghetsis wants everyone back at the ship, right now!",
                          "Team Plasma: Huh? Lord Ghetsis? Then let's go!",
                          "...The last Grunt winks. He's Rood's spy! He sent the others away."], "leave": [60, 63]},
                      {"as": 1, "lines": ["{rival_name}: Team Plasma's ship must be in the crater. Let's go!"],
                       "leave": [23, 50]}]}],
    title="Giant Chasm")
for _x, _y in ((12, 4), (39, 4), (57, 53), (5, 56)):   # (Black 2's boulders, persons 1 3 2 0: Strength)
    _put_char(CHASM, _x, _y, "b")
for _x, _y in ((12, 5), (12, 6), (7, 56), (8, 56)):   # (the holes the boulders at (12, 4) and (5, 56) fill: the items' pockets)
    _put_char(CHASM, _x, _y, ".")
CHASM["gated_exits"] = {"UNOVA_ROUTE_23": ["b2_chasm_done"]}
CHASM["barred"] = [{"tiles": [[1, 22]], "until": {"flag_condition": "b2_chasm_done"}, "look": "unseen",
                    "lines": ["Team Plasma: Nobody gets by!"]}]


def _forest(z, docked):
    if docked:
        people = {2: _say("Rood", "Rood: We'll keep Team Plasma busy! Find Kyurem, while you can!", condition=["b2_chasm_rood"]),
                  0: _say("Former Plasma member", "Former Team Plasma: We're done with Ghetsis!"),
                  1: _say("Former Plasma member ", "Former Team Plasma: Pokemon aren't tools!"),
                  3: _say("Plasma Grunt by the trees", "Team Plasma: Traitors! Every one of you!"),
                  13: _say("Plasma Grunt by the trees ", "Team Plasma: Rood's lot are everywhere!")}
        for k, n in enumerate((7, 8, 12, 4, 5)):
            people[n] = _say("Plasma Grunt" + " " * k, "Team Plasma: Shut up, old man! You betrayed us!",
                             condition=["not:b2_chasm_rood"])
        people.update({11: _ball("Poke Ball by the pond", "MOON_STONE", "b2_gc_moon_stone", name="a Moon Stone"),
                       9: _ball("Poke Ball by the mound", "RAZOR_CLAW", "b2_gc_razor_claw", name="a Razor Claw"),
                       10: _ball("Poke Ball in the far corner", "STAR_PIECE", "b2_gc_star_piece_2", name="a Star Piece")})
    else:
        people = {7: _say("Rood", "Rood: Team Plasma is no more. We'll live with Pokemon in our own way now."),
                  8: _say("Former Plasma member", "Former Team Plasma: We'll look after the Pokemon Team Plasma took."),
                  9: _say("Former Plasma member ", "Former Team Plasma: Thank you, Trainer."),
                  0: _ball("Poke Ball in the forest", "CARBOS", "b2_gc_carbos", name="a Carbos"),
                  1: _ball("Poke Ball by the trees", "SUN_STONE", "b2_gc_sun_stone", name="a Sun Stone"),
                  3: _ball("Poke Ball in the grass", "TM054", "b2_gc_tm03", name="TM054 Psyshock"),
                  2: _ball("Poke Ball in the east", "PP_UP", "b2_gc_pp_up", name="a PP Up"),
                  4: _ball("Poke Ball by the pond", "MOON_STONE", "b2_gc_moon_stone", name="a Moon Stone"),
                  5: _ball("Poke Ball by the mound", "RAZOR_CLAW", "b2_gc_razor_claw", name="a Razor Claw"),
                  6: _ball("Poke Ball in the far corner", "STAR_PIECE", "b2_gc_star_piece_2", name="a Star Piece")}
    exits = {"v": ("GIANT_CHASM", [(26, 78)]), "^": ("GIANT_CHASM_CAVE", [(62, 20)])}
    if docked:
        exits["f"] = ("PLASMA_FRIGATE", [(42, 48)])
    scenes = None
    if docked:
        scenes = [{"trigger": {"zone": [25, 71, 27, 71]}, "condition": ["b2_chasm_spy", "not:b2_chasm_rood"],
                   "flag": "b2_chasm_rood_met",
                   "cast": [{"sheet": "b2_c191.png", "from": [26, 65], "to": [26, 67], "stay": True, "lines": [
                       "Rood: Members of Team Plasma! What you're doing is wrong! Pokemon aren't tools!",
                       "Team Plasma: Shut up, old man! You betrayed us!"]},
                            {"sheet": "b2_hugh.png", "from": [26, 69], "to": "player", "stay": True, "lines": [
                                "{rival_name}: Team Plasma! You're the ones we're after! {player_name}, let's go!"]}],
                   "event": {"flag": "b2_chasm_rood",
                             "battle": _b2(797, battle_options={"double": True, "partner": _HUGH_50,
                                                                "second_trainer": _b2(440)}, rewards=_prize(797, MAX_REVIVE=3),
                                           dialogue={"player_won": [
                                               "Rood: Thank you! Take these Max Revives. We'll keep the others busy: go and "
                                               "stop Ghetsis aboard the ship!",
                                               "{rival_name}: I'll go in first and hold them off on the deck!"]})}}]
    if docked:
        m = route(z, people, {}, exits=exits, title="Giant Chasm", scenes=scenes)
    else:
        m = route(z, people, {}, exits=exits, title="Giant Chasm", rooms={"grotto": grotto_room(9, (28, 57))},
                  inside={"28,57": "grotto"})   # (the Hidden Grotto by the forest: the file's sign 10804)
        _doors(m, m["inside"])
    _put_char(m, 40, 35, ".")   # (the trees meet only at a corner here, on one flat floor: the forest's north side, Carbos, Sun Stone)
    return m


FOREST = _forest(232, False)
FOREST["story_maps"] = [{"when": ["b2_frigate2_done", "not:b2_chasm_done"], "map": _forest(233, True)}]

DEEP_SCENE = [
    {"trigger": {"zone": [11, 21, 15, 22]}, "condition": ["b2_liepard_back", "not:b2_chasm_ghetsis"], "flag": "b2_chasm_ghetsis",
     "cast": [{"sheet": "b2_c301.png", "from": [13, 14], "to": [13, 15], "stay": True, "lines": [
         "Ghetsis: The Giant Chasm! Here Kyurem's power resonates. Here it can cover all of Unova in ice!",
         "Ghetsis: Kyurem, come!", "Haaahraaan!",
         "Ghetsis: That look in your eyes reminds me of something unpleasant. Kyurem! Glaciate!"]},
              {"sheet": "b2_c164.png", "from": [12, 8], "to": [12, 14], "stay": True, "lines": [
                  "{legend}! Stop that ice!", "Ghetsis: So you came... N!",
                  "N: {legend} told me Kyurem is suffering! I can't allow selfish humans to make Pokemon suffer! And I like "
                  "Unova. It's the place that taught me how to live as a human.",
                  "Ghetsis: Excellent! {legend} can break the ice... you've saved me the trouble of searching for it!",
                  "Ghetsis: Behold the DNA Splicers! Kyurem! Absorb {legend}! Use Absofusion!",
                  "N: ...! Pokemon could fuse together... I never would have believed it.",
                  "Ghetsis: Come now, Trainer. Let's see if you can stop THIS Kyurem! Catching it is impossible: my cane "
                  "disrupts every Poke Ball.",
                  "N: I can hear {legend}'s voice! It says they can be separated again! Please save my friend, and all of "
                  "Unova's Pokemon and people!"]}]},
    {"trigger": {"zone": [11, 14, 15, 23]}, "condition": ["b2_ghetsis_beaten", "not:b2_chasm_done"], "flag": "b2_chasm_done",
     "cast": [{"sheet": "b2_c164.png", "from": [12, 14], "to": "player", "stay": True, "lines": [
         "N: Ghetsis... Pokemon aren't tools. They're friends, who care for us as we care for them.",
         "The Shadow Triad took Ghetsis away. Team Plasma is finished.",
         "N: The Pokemon League... I'd like you to go there. Something important is waiting for you. Farewell!"],
               "leave": [12, 8]},
              {"sheet": "b2_hugh.png", "from": [13, 43], "to": "player", "stay": True, "lines": [
                  "{rival_name}: {player_name}! Is it over? ...Team Plasma's really finished!",
                  "{rival_name}: The ice over Opelucid must be melting now. I'll head home with Liepard. Route 23 and the "
                  "League are out the west side of the outer cave. Go get 'em!"], "leave": [13, 43]}],
     "event": {"flag": "b2_opelucid_thawed"}}]
_KYUREM_FUSED = [{"text": "Kyurem" + " " * i, "action": "BOSS", "color": "RED", "_look": "sheet:" + sheet,
                  "condition": ["b2_chasm_ghetsis", "not:b2_kyurem_fused", "unova_version:" + v],
                  "boss": {"id": 646, "name": name, "level": 55, "no_catch": True, "victory_flag": "b2_kyurem_fused", "form": form,
                           "lines": ["%s: Bazzakyurom!" % name], "won": ["Kyurem and {legend} were separated! Kyurem vanished..."]}}
                 for i, (v, name, sheet, form) in enumerate((("BLACK_2", "Black Kyurem", "b2_c353.png", "black"),
                                                       ("WHITE_2", "White Kyurem", "b2_c354.png", "white")))]   # (Main's forms, 03f70187)
_KYUREM_FUSED.append({"text": "Kyurem  ", "action": "BOSS", "color": "RED", "_look": "mon:646",   # (after the League: Black 2's Lv 70)
                      "condition": ["beat_unova_champion", "not:GIANT_CHASM_boss_defeated"],
                      "boss": {"id": 646, "name": "Kyurem", "level": 70, "victory_flag": "GIANT_CHASM_boss_defeated",
                               "lines": ["Haaahraaan! Kyurem is back in the cold of the chasm!"]}})
DEEP = room(604, {8: _KYUREM_FUSED,
                  0: {"text": "Ghetsis", "action": "EVENT", "condition": ["b2_kyurem_fused", "not:b2_ghetsis_beaten"],
                      "event": {"lines": ["Ghetsis: I can't believe it! The {kyurem} I went to all the trouble of preparing! "
                                          "First, I'll take down this disgusting Trainer!"],
                                "battle": _b2(345, dialogue={"player_won": ["Ghetsis: Impossible! Me... the one who will "
                                                                            "rule the world..."]}),
                                "flag": "b2_ghetsis_beaten"}},
                  1: _say("N", "N: Please! Save {legend}!", condition=["b2_chasm_ghetsis", "not:b2_ghetsis_beaten"])},
            {}, (16, 1), scenes=DEEP_SCENE)
DEEP["title"] = "Giant Chasm"
CHASM_CAVE = route(234, {}, {}, exits={"v": ("GIANT_CHASM_FOREST", [(16, 30)])}, rooms={"deep": DEEP},
                   inside={"16,1": "deep"}, title="Giant Chasm")
_doors(CHASM_CAVE, CHASM_CAVE["inside"])
ROUTE_22["gated_exits"] = {}
ROUTE_13["gated_exits"] = {}


# ======================================================================================================== batch 10a (11-24)
# Route 23 (475: the Giant Chasm to Victory Road; the healer's house 476, the old man's 477 with TM35 Flamethrower; the
# boulder puzzle; three fake items: Amoonguss), Victory Road's entrance (573: N and HM05 Waterfall, the eight Badge Check
# gates; the Pokemon Center 602) and its caves, each door paired by Black 2's own warp table: Cave 1F (Black 2 587 /
# White 2 594), the Grove 588, the River Valley (589 / 595), Cave 2F 590, its back 591, the Mountainside 592, Cave 3F 593 and
# the tunnel 228 where Hugh battles you (TM24 Thunderbolt), out to the League (its menu place till 10b walks it and the rail
# stretch 214). Each version's people (Black 2's flag 874 / 1040 groups, White 2's 875 / 1039) on its own story map.
# Post-game, batch 11: the Zoroark's cave 596 (N's Castle), Challenger's Cave.
# Flags: b2_chasm_done -> b2_vr_waterfall (N) -> b2_badge_check -> b2_vr_hugh (the tunnel) -> (10b) the League.
OUTSIDE.update({476: 475, 477: 475, 602: 573})
_W2 = ["unova_version:WHITE_2"]


def _fake_item(n, flag):
    """A Poke Ball that's an Amoonguss (Black 2's three on Route 23, Lv 56)."""
    return {"text": "Poke Ball in the grass" + " " * n, "action": "BOSS", "color": "RED", "_look": "sheet:b2_c210.png",
            "condition": ["not:" + flag],
            "boss": {"id": 591, "name": "Amoonguss", "level": 56, "victory_flag": flag,
                     "lines": ["It's not an item! It's an Amoonguss in disguise!"]}}


ROUTE_23 = route(
    475, {17: _ball("Poke Ball by the north path", "REPEAT_BALL", "b2_r23_repeat_ball", name="a Repeat Ball"),
          20: _ball("Poke Ball in the west", "HP_UP", "b2_r23_hp_up", name="an HP Up"),
          22: _ball("Poke Ball over the bridge", "TM087", "b2_r23_tm12", name="TM087 Taunt"),
          19: _ball("Poke Ball on the platform", "FULL_HEAL", "b2_r23_full_heal", name="a Full Heal"),
          35: _ball("Poke Ball past the fake one", "GREEN_SHARD", "b2_r23_green_shard", name="a Green Shard"),
          21: _ball("Poke Ball up the stairway", "MAX_POTION", "b2_r23_max_potion", name="a Max Potion"),
          18: _ball("Poke Ball in the grove", "CALCIUM", "b2_r23_calcium", name="a Calcium"),
          27: _ball("Poke Ball past the bridge", "TM172", "b2_r23_tm05", name="TM172 Roar"),
          29: _ball("Poke Ball on the ledge", "STAR_PIECE", "b2_r23_star_piece", name="a Star Piece"),
          24: _ball("Poke Ball south of the bridge", "IRON", "b2_r23_iron", name="an Iron"),
          33: _ball("Poke Ball by the house", "HEART_SCALE", "b2_r23_heart_scale", name="a Heart Scale"),
          36: _fake_item(1, "b2_r23_amoonguss_1"), 37: _fake_item(2, "b2_r23_amoonguss_2"), 38: _fake_item(3, "b2_r23_amoonguss_3")},
    {},
    exits={"^": ("VICTORY_ROAD_UNOVA", [(x, 5) for x in range(75, 78)]), "g": ("GIANT_CHASM", [(120, 74), (120, 75)])},
    trainers={0: ("Pokemon Ranger Lena", 5), 1: ("Hiker Doug", 2), 2: ("Ace Trainer Tom", 6), 3: ("Ace Trainer Miki", 6),
              4: ("Black Belt Benjamin", 3), 5: ("Battle Girl Tiffany", 1), 23: ("Ace Trainer Juliet", 3), 25: ("Hiker Don", 1),
              26: ("Black Belt Luke", 1), 28: ("Ace Trainer Grant", 2), 31: ("Battle Girl Brenda", 4),
              34: ("Pokemon Ranger Steve", 1)},
    hidden={"64,4": "ULTRA_BALL", "85,9": "PP_UP", "123,14": "RARE_CANDY", "36,31": "YELLOW_SHARD", "120,52": "STAR_PIECE"},
    rooms={"healer": room(476, {1: {"text": "Ace Trainer in the house", "action": "EVENT", "event": {
                                    "lines": ["Coming back from the Giant Chasm? You look worn out. Let your Pokemon rest a while.",
                                              "Your Pokemon are fully healed! Good luck on Victory Road."], "heal": True}},
                                0: _say("Audino", "Audino: Dabun!"),
                                2: _say("Larvitar", "Larvitar: Gugyu!")}, {}, (118, 67)),
           "old_man": room(477, {0: {"text": "Old man by the waterfall", "action": "EVENT", "event": {
                                     "lines": ["You waded all the way over here? Then you've the spirit of a real Trainer.",
                                               "My Haxorus and I are too old for the League now. Take this.",
                                               "{player_name} received TM125 Flamethrower!"],
                                     "gift_item": {"TM125": 1}, "flag": "b2_r23_tm35",
                                     "done": ["Flamethrower burns hot. Use it well at the League."]}},
                                 1: _say("Haxorus", "Haxorus: Gugyagyaa!")}, {}, (123, 19)),
           "grotto": grotto_room(11, (101, 71))},
    inside={"118,67": "healer", "123,19": "old_man", "101,71": "grotto"},
    title="Route 23")
_doors(ROUTE_23, ROUTE_23["inside"])
_wall(ROUTE_23, 0, 32, 95, 95)   # (Route 23 is an L: the west side's lower three quarters are no map)
for _x, _y in ((49, 10), (10, 12), (32, 12), (61, 12), (101, 59), (113, 80)):   # (Black 2's small trees: Cut)
    _put_char(ROUTE_23, _x, _y, "2")
for _x, _y in ((43, 19), (36, 20), (32, 24), (43, 24), (34, 29), (46, 31)):   # (the six boulders of the puzzle: Strength)
    _put_char(ROUTE_23, _x, _y, "b")


def _decks(m, z, box, rise=2.0):
    """Bridges the walk grid doesn't mark (Route 23's two over the river valley, 11-24): an open tile raised over open ground
    on both sides (Black 2's own heights, geo "lift") is a deck: ";" east-west (lower ground north and south of it), "|"
    north-south (lower ground east and west): along it on top, across it underneath (src/dungeon/art.py BRIDGES)."""
    L, rows = GEO[str(z)]["lift"], m["art"]
    x0, y0, x1, y1 = box
    put = []
    for y in range(max(1, y0), min(len(rows) - 1, y1 + 1)):
        for x in range(max(1, x0), min(len(rows[0]) - 1, x1 + 1)):
            if rows[y][x] != "." or L[y][x] < rise:
                continue
            def low(dx, dy, h=L[y][x]):   # (across the deck, up to 3 tiles wide: lower open ground past its edge)
                for k in range(1, 4):
                    qx, qy = x + dx * k, y + dy * k
                    if not (0 <= qy < len(rows) and 0 <= qx < len(rows[0])) or rows[qy][qx] not in '."':
                        return False
                    if L[qy][qx] < h - rise:
                        return True
                    if abs(L[qy][qx] - h) > 0.6:
                        return False
                return False
            if low(0, -1) and low(0, 1):
                put.append((x, y, ";"))
            elif low(-1, 0) and low(1, 0):
                put.append((x, y, "|"))
    for x, y, ch in put:
        _put_char(m, x, y, ch)
    return len(put)


_decks(ROUTE_23, 475, (64, 0, 95, 31))
ROUTE_23["edge_to"] = {"%d,5" % x: [79 + x - 75, 56] for x in range(75, 78)}
ROUTE_23["split"] = True

# ------------------------------------------------------------------------------------------------- Victory Road, outside
VR_N_SCENE = [
    {"trigger": {"zone": [77, 50, 83, 50]}, "condition": ["not:b2_vr_waterfall"], "flag": "b2_vr_waterfall",
     "cast": [{"sheet": "b2_c103.png", "from": [80, 44], "to": "player", "stay": True, "lines": [
         "N: ...So you came. The Pokemon League is past this road.",
         "N: Your Pokemon are telling me how much they trust you. I'd like to see where that trust takes you.",
         "N: Take this. Victory Road's rivers run fast: Waterfall will carry you up them.",
         "{player_name} received HM05 Waterfall!",
         "N: The League is waiting. And so is something important. Farewell."], "leave": [80, 40]}],
     "event": {"flag": "b2_vr_waterfall", "gift_item": {"HM_WATERFALL": 1}}},
    {"trigger": {"zone": [40, 46, 40, 48]}, "condition": ["not:b2_badge_check"], "flag": "b2_badge_check", "cast": [],
     "call": ["This is the Badge Check Gate. Only Trainers with all eight Badges may pass.",
              "Basic Badge... confirmed. Toxic Badge... confirmed. Insect Badge... confirmed. Bolt Badge... confirmed.",
              "Quake Badge... confirmed. Jet Badge... confirmed. Legend Badge... confirmed. Wave Badge... confirmed.",
              "All eight Badges confirmed! The gates sank into the ground. Go on, to Victory Road!"]}]
VR_CENTER = room(602, {1: {"text": "Pokémon Center", "action": "HEAL"},
                       7: {"text": "Mr. Medal", "action": "EVENT", "event": {"medal_rally": True}},
                       4: _say("Ace Trainer resting", "Victory Road wears you out. I'm resting up before the last stretch."),
                       5: _say("Ranger at the table", "Bring Cut, Surf, Strength and Waterfall. You'll need every one of them in there."),
                       2: _say("Man by the window", "Every Trainer who reaches the League passed through this Center."),
                       3: _say("Woman by the window", "The League's Pokemon Center is past Victory Road. Good luck!")}, {}, (43, 14))
VR_OUTSIDE = route(
    573, {1: _ball("Poke Ball by the ruins", "TM289", "b2_vr_tm01", name="TM289 Hone Claws"),
          2: _ball("Poke Ball in the ruins' north", "STAR_PIECE", "b2_vr_star_piece", name="a Star Piece"),
          3: _ball("Poke Ball in the ruins' south", "PP_UP", "b2_vr_pp_up", name="a PP Up")},
    {},
    exits={"^": ("VICTORY_ROAD_CAVE_1F", [(x, 13) for x in range(28, 35)]), "v": ("UNOVA_ROUTE_23", [(x, 56) for x in range(79, 82)])},
    hidden={"42,28": "DUSK_STONE", "54,30": "IRON"}, scenes=VR_N_SCENE,
    rooms={"center": VR_CENTER}, inside={"43,14": "center"}, title="Victory Road")
_doors(VR_OUTSIDE, VR_OUTSIDE["inside"])
VR_OUTSIDE["edge_to"] = dict({"%d,13" % x: [50 + x - 28, 58] for x in range(28, 35)}, **{"%d,56" % x: [75 + x - 79, 5] for x in range(79, 82)})

# ------------------------------------------------------------------------------------------------- Victory Road, the caves
_VR_EDGES = {   # (each door to its partner, from Black 2's warp table: unova_map_tools g5map events, offsets by zone)
    587: {"%d,58" % x: [28 + x - 50, 13] for x in range(50, 57)} | {"%d,13" % x: [17 + x - 7, 24] for x in range(7, 14)}
         | {"23,2": [65, 27], "34,4": [81, 27], "35,4": [82, 27], "36,4": [83, 27]},
    588: {"%d,24" % x: [7 + x - 17, 13] for x in range(17, 24)} | {"10,3": [7, 28], "11,3": [7, 28]},
    589: {"7,7": [6, 27], "31,7": [30, 27], "57,8": [57, 27], "7,28": [10, 3], "81,27": [34, 4], "82,27": [35, 4], "83,27": [36, 4],
          "65,27": [23, 2]},
    590: {"30,1": [13, 30], "5,6": [16, 47], "56,6": [53, 47], "6,27": [7, 7], "30,27": [31, 7], "57,27": [57, 8]},
    591: {"13,30": [30, 1], "24,7": [29, 21]},
    592: {"16,47": [5, 6], "53,47": [56, 6], "29,21": [24, 7], "44,18": [28, 12], "26,31": [12, 21], "33,1": [22, 13]},
    593: {"28,12": [44, 18], "12,21": [26, 31]},
    228: {"22,13": [33, 1]}}


def _vr(z, people, exits, trainers=None, boulders=(), trees=(), **kw):
    m = route(z, people, {}, exits=exits, trainers=trainers, title="Victory Road", **kw)
    for _x, _y in boulders:
        _put_char(m, _x, _y, "b")
    for _x, _y in trees:
        _put_char(m, _x, _y, "2")
    m["edge_to"] = dict(_VR_EDGES.get(z) or _VR_EDGES.get({594: 587, 595: 589}.get(z)) or {})
    m["split"] = True   # (Victory Road's caves are parts joined through the other places: each part from its own door)
    return m


_1F_EXITS = {"v": ("VICTORY_ROAD_UNOVA", [(x, 58) for x in range(50, 57)]), "<": ("VICTORY_ROAD_GROVE", [(x, 13) for x in range(7, 14)]),
             "^": ("VICTORY_ROAD_RIVER", [(23, 2), (34, 4), (35, 4), (36, 4)])}
VR_1F = _vr(587, {8: _ball("Poke Ball past the Veterans", "TM147", "b2_vr_tm93", name="TM147 Wild Charge")}, dict(_1F_EXITS),
            trainers={2: ("Veteran Claude", 4), 3: ("Veteran Cecile", 4), 4: ("Ace Trainer Billy", 4), 5: ("Ace Trainer Jamie", 6),
                      6: ("Psychic Alia", 6), 7: ("Psychic Al", 5)}, boulders=((53, 19), (13, 33)))
VR_1F["story_maps"] = [{"when": _W2, "map": _vr(
    594, {8: _ball("Poke Ball past the Veterans", "TM147", "b2_vr_tm93", name="TM147 Wild Charge")}, dict(_1F_EXITS),
    trainers={2: ("Veteran Claude", 3), 3: ("Veteran Cecile", 3), 4: ("Ace Trainer Jamie", 4), 5: ("Psychic Al", 5),
              6: ("Psychic Alia", 4), 7: ("Ace Trainer Billy", 3)}, boulders=((50, 12), (19, 37)))}]

_GROVE_EXITS = {"v": ("VICTORY_ROAD_CAVE_1F", [(x, 24) for x in range(17, 24)]), "^": ("VICTORY_ROAD_RIVER", [(10, 3), (11, 3)])}
_GROVE_ITEMS = {5: _ball("Poke Ball in the dark grass", "ULTRA_BALL", "b2_vr_grove_ultra", name="an Ultra Ball"),
                4: _ball("Poke Ball past the tree", "FULL_RESTORE", "b2_vr_grove_full_restore", name="a Full Restore")}
VR_GROVE = _vr(588, dict(_GROVE_ITEMS), dict(_GROVE_EXITS), trainers={6: ("Ace Trainer Chandra", 5)}, trees=((13, 12), (6, 18)))
VR_GROVE["story_maps"] = [{"when": _W2, "map": _vr(588, dict(_GROVE_ITEMS), dict(_GROVE_EXITS),
                                                   trainers={2: ("Ace Trainer Beckett", 6), 3: ("Ace Trainer Shelly", 5)},
                                                   trees=((13, 12), (6, 18)))}]

_RIVER_EXITS = {"^": ("VICTORY_ROAD_CAVE_2F", [(7, 7), (31, 7), (57, 8)]), "<": ("VICTORY_ROAD_GROVE", [(7, 28)]),
                "v": ("VICTORY_ROAD_CAVE_1F", [(65, 27), (81, 27), (82, 27), (83, 27)])}


def _river_items(a, b, c, d, e):
    return {a: _ball("Poke Ball by the bridge", "MAX_REPEL", "b2_vr_river_max_repel", name="a Max Repel"),
            b: _ball("Poke Ball on the bank", "ESCAPE_ROPE", "b2_vr_river_escape_rope", name="an Escape Rope"),
            c: _ball("Poke Ball in the west", "MAX_REPEL", "b2_vr_river_max_repel_2", name="a Max Repel"),
            d: _ball("Poke Ball up the stairway", "ULTRA_BALL", "b2_vr_river_ultra", name="an Ultra Ball"),
            e: _ball("Poke Ball in the far east", "FULL_RESTORE", "b2_vr_river_full_restore", name="a Full Restore")}


VR_RIVER = _vr(589, _river_items(6, 8, 9, 7, 10), dict(_RIVER_EXITS),
               trainers={0: ("Backpacker Mae", 4), 1: ("Doctor Logan", 1), 2: ("Ace Trainer Shelly", 5), 3: ("Ace Trainer Beckett", 5),
                         4: ("Veteran Cathy", 2), 5: ("Ace Trainer Pierce", 5)})
VR_RIVER["story_maps"] = [{"when": _W2, "map": _vr(
    595, _river_items(5, 7, 8, 6, 9), dict(_RIVER_EXITS),
    trainers={0: ("Backpacker Mae", 4), 1: ("Doctor Logan", 1), 2: ("Veteran Cathy", 3), 3: ("Ace Trainer Pierce", 3),
              4: ("Ace Trainer Chandra", 5)})}]

_2F_EXITS = {"^": ("VICTORY_ROAD_2F_BACK", [(30, 1)]), "<": ("VICTORY_ROAD_MOUNTAINSIDE", [(5, 6), (56, 6)]),
             "v": ("VICTORY_ROAD_RIVER", [(6, 27), (30, 27), (57, 27)])}
_2F_HIDDEN = {"58,20": "MAX_REVIVE", "15,26": "FULL_RESTORE"}
VR_2F = _vr(590, {}, dict(_2F_EXITS), hidden=dict(_2F_HIDDEN),
            trainers={4: ("Ace Trainer Webster", 4), 5: ("Ace Trainer Shanta", 4), 6: ("Veteran Abraham", 4),
                      7: ("Pokemon Ranger Elle", 1), 8: ("Pokemon Ranger Eddie", 1)}, boulders=((31, 9), (25, 8)))
VR_2F["story_maps"] = [{"when": _W2, "map": _vr(
    590, {}, dict(_2F_EXITS), hidden=dict(_2F_HIDDEN),
    trainers={6: ("Veteran Abraham", 4), 7: ("Pokemon Ranger Elle", 1), 8: ("Pokemon Ranger Eddie", 1),
              9: ("Ace Trainer Shanta", 4), 10: ("Ace Trainer Webster", 4)}, boulders=((27, 10), (33, 7)))}]

# (11-25, the Journal's PT_FULL: Black 2's carved steps - walk code 0x1D, flagged as wall in the file - join a cave's two levels;
#  the export read them as wall, so 1F's way from the entrance and 2F's stopped short. Open as steps; heights slope across them.)
for _m, _steps in ((VR_1F, ((52, 15), (53, 15), (52, 16), (53, 16), (17, 34), (18, 34), (17, 35), (18, 35))),
                   (VR_2F, ((27, 7), (28, 7), (27, 8), (28, 8), (31, 6), (32, 6), (31, 7), (32, 7)))):
    for _mm in [_m] + [sm["map"] for sm in _m.get("story_maps") or []]:
        for _x, _y in _steps:
            _put_char(_mm, _x, _y, ".")
VR_2F_BACK = _vr(591, {1: _ball("Poke Ball on the platform", "PP_MAX", "b2_vr_pp_max", name="a PP Max"),
                       0: _ball("Poke Ball by the pool", "RARE_CANDY", "b2_vr_rare_candy", name="a Rare Candy")},
                 {"v": ("VICTORY_ROAD_CAVE_2F", [(13, 30)]), "^": ("VICTORY_ROAD_MOUNTAINSIDE", [(24, 7)])},
                 hidden={"29,20": "MAX_ELIXIR", "12,21": "RED_SHARD"})

VR_MOUNTAIN = _vr(592, {6: _ball("Poke Ball below the cliff", "DRAGON_FANG", "b2_vr_dragon_fang", name="a Dragon Fang"),
                        8: _ball("Poke Ball down the mountainside", "MAX_REVIVE", "b2_vr_max_revive", name="a Max Revive"),
                        7: _ball("Poke Ball by Black Belt Martell", "MAX_ELIXIR", "b2_vr_max_elixir", name="a Max Elixir"),
                        9: _say("Zoroark", "The Zoroark glares at you and won't move from the cave mouth.",
                                condition=["not:b2_sister_dream"])},
                  {"v": ("VICTORY_ROAD_CAVE_2F", [(16, 47), (53, 47)]), "b": ("VICTORY_ROAD_2F_BACK", [(29, 21)]),
                   "^": ("VICTORY_ROAD_3F", [(44, 18), (26, 31)]), "t": ("VICTORY_ROAD_TUNNEL", [(33, 1)]),
                   "z": ("N_CASTLE", [(35, 31)])},
                  trainers={0: ("Veteran Sterling", 4), 1: ("Ace Trainer Caroll", 3), 2: ("Black Belt Martell", 1),
                            3: ("Ace Trainer Elmer", 3), 4: ("Battle Girl Chalina", 3), 5: ("Veteran Portia", 5)},
                  hidden={"21,22": "RARE_CANDY", "45,23": "NORMAL_GEM"})
# (the Zoroark's cave, 596 -> N's Castle, is batch 11's; till then its door leads to Black and White's Challenger's Cave, a menu
#  place Black 2 has no warp to, so the post-game keeps a way there; after the League only)
VR_MOUNTAIN["gated_exits"] = {"N_CASTLE": ["beat_unova_champion", "b2_sister_dream"]}   # (11c: Hugh's sister's dream first)
VR_MOUNTAIN["barred"] = [{"tiles": [[35, 31]], "until": {"flag_condition": "b2_sister_dream"}, "look": "unseen",
                          "lines": ["A Zoroark is guarding the way in. It won't budge."]}]

VR_3F = _vr(593, {1: _ball("Poke Ball down the stairway", "DRAGON_SCALE", "b2_vr_dragon_scale", name="a Dragon Scale")},
            {"v": ("VICTORY_ROAD_MOUNTAINSIDE", [(28, 12), (12, 21)])}, trainers={0: ("Veteran Hugo", 5)})

_HUGH_55 = dict(_b2(684), name="{rival_name}", **{"class": "PKMN_TRAINER"}, sprite="hugh.png",
                team_choice={s: _TEAMS[str(t)]["team"] for s, t in zip(("495", "498", "501"), (684, 685, 686))},
                movesets={k: v for t in (684, 685, 686) for k, v in (_TEAMS[str(t)].get("movesets") or {}).items()},
                held_items={k: v for t in (684, 685, 686) for k, v in (_TEAMS[str(t)].get("held_items") or {}).items()},
                rewards=_prize(684, TM126=1),
                dialogue={"player_won": ["{rival_name}: ...I see. You're the strongest Trainer I know.",
                                         "{rival_name}: Thanks to you, my sister's Pokemon came home. This is a thank-you.",
                                         "{rival_name}: The League's past this tunnel. Show them what you showed me!"]})
VR_TUNNEL = _vr(228, {}, {"v": ("VICTORY_ROAD_MOUNTAINSIDE", [(22, 13)]), "^": ("UNOVA_POKEMON_LEAGUE", [(9, 10)])},
                scenes=[{"trigger": {"zone": [12, 6, 12, 8]}, "condition": ["not:b2_vr_hugh"], "flag": "b2_vr_hugh_met",
                         "cast": [{"sheet": "b2_hugh.png", "from": [22, 12], "to": "player", "stay": True, "lines": [
                             "{rival_name}: {player_name}! Wait up!",
                             "{rival_name}: Before you take on the League... battle me. I want to know how far I've come, "
                             "and how far you have!"]}],
                         "event": {"flag": "b2_vr_hugh", "battle": _HUGH_55}}])
VR_TUNNEL["barred"] = [{"tiles": [[9, 10]], "until": {"flag_condition": "b2_vr_hugh"}, "look": "unseen",
                        "lines": ["Footsteps are running up behind you..."]}]


# ======================================================================================================== batch 10b (11-24)
# The Pokemon League (Black 2's zones 136-146): the forecourt 136 (its walk layer is a 64 x 64 block, the only one in the
# file: g5map.block reads each permission section's own size now), Victory Road's last stretch 214 (on rails: its own walk
# origin, 16 rows up) from the tunnel, the League's Center 146, the plaza 137 and the four Elite Four rooms on rails (left to
# right: Shauntal 140, Grimsley 141, Caitlin 143, Marshal 142; any order, as Black 2), the statue that carries you down once
# all four are beaten (its plaque: a lift), the chamber 138, Iris's temple 144 and the Hall of Fame 145.
# Flags: b2_e4_shauntal / _grimsley / _caitlin / _marshal -> beat_unova_champion (Iris) -> b2_hall_of_fame (home to Aspertia).
# After the title: each of the five rematches (Black 2's 143-146, Iris 536) as often as you like, at their own levels.
OUTSIDE.update({137: 65535, 146: 136, 214: 65535, 140: -1, 141: -1, 142: -1, 143: -1, 138: -1, 144: -1, 145: -1})
_E4 = [("Shauntal", 140, 38, 143, "b2_c93.png", [
            "Shauntal: Oh! A challenger! I'm Shauntal of the Elite Four. I write novels about the Trainers I battle.",
            "Shauntal: The way you and your Pokemon look at each other... There's a story there. Let me read it!"],
        ["Shauntal: ...What a wonderful ending! I'll call this chapter 'The Trainer Who Wouldn't Give Up'."]),
       ("Grimsley", 141, 40, 145, "b2_c94.png", [
            "Grimsley: Welcome. I'm Grimsley of the Elite Four. A battle is a gamble: you win or you lose.",
            "Grimsley: Let's see which way the dice fall today."],
        ["Grimsley: Whether you win or lose, it's all down to the moment. ...This moment was yours."]),
       ("Caitlin", 143, 41, 146, "b2_c96.png", [
            "Caitlin: ...You woke me. I'm Caitlin of the Elite Four. I won't hold back, so neither should you.",
            "Caitlin: Show me the power that brought you this far!"],
        ["Caitlin: You and your Pokemon are wonderful. Like a dream..."]),
       ("Marshal", 142, 39, 144, "b2_c95.png", [
            "Marshal: I am Marshal of the Elite Four. My master is Alder, the former Champion.",
            "Marshal: I'll test the strength of your bond with your Pokemon. Come!"],
        ["Marshal: Whew! Your fighting spirit is strong. Go on, the next battle awaits."])]


def _e4_room(name, z, first, again, sheet, intro, won):
    flag = "b2_e4_" + name.lower()
    people = {0: [
        {"text": name, "action": "EVENT", "_look": "sheet:" + sheet, "condition": ["not:beat_unova_champion", "not:" + flag],
         "event": {"lines": intro, "battle": _b2(first, dialogue={"player_won": won}), "flag": flag}},
        _say(name + " ", "%s: You've beaten me. Go on, the other rooms and the Champion await!" % name,
             condition=["not:beat_unova_champion", flag], _look="sheet:" + sheet),
        {"text": name + "  ", "action": "EVENT", "_look": "sheet:" + sheet, "condition": ["beat_unova_champion"],
         "event": {"lines": ["%s: Back again, Champion? Then let's battle at our very best!" % name],
                   "battle": _b2(again, dialogue={"player_won": won})}}]}
    r = room(z, people, {}, (0, 0), stairs={137: ("v", "ROOM:plaza")})
    r["title"] = "%s's room" % name
    return r


_E4_FLAGS = ["b2_e4_" + n.lower() for n, *_r in _E4]
LEAGUE_PLAZA = room(137, {}, {}, (31, 45), stairs={140: ("1", "ROOM:shauntal"), 141: ("g", "ROOM:grimsley"),
                                                   143: ("h", "ROOM:caitlin"), 142: ("i", "ROOM:marshal")})
# (11-25, the Journal's PT_FULL: "2"-"4" aren't way-out letters to the walker - "2" is a Cut tree - so three doors did nothing)
LEAGUE_PLAZA["title"] = "Pokémon League"
_put_char(LEAGUE_PLAZA, 39, 33, ".")   # (Caitlin's door sits a tile past the rail's end: the step up to it)
LEAGUE_PLAZA["sign_events"] = {"31,44": {"text": "Statue", "action": "EVENT", "event": {   # (no "lines" before the lift: with
    "requires": _E4_FLAGS,                                                                  #  them the ride left the game stuck in the talk - Journal PT_FULL, 11-25)
    "fail": ["The plaque reads: 'Overcome the four Elite Four, and the way to the Champion will open.'",
             "(The four lights in the floor show who you've beaten.)"],
    "lift": [["Down to the Champion", "chamber", 30, 84]], "ask": "THE STATUE"}}}
_put_char(LEAGUE_PLAZA, 31, 44, "!")   # (11-25, the Journal's PT_FULL: a sign tile, so the action key reads the statue's plaque -
LEAGUE_PLAZA["signs"] = [["A statue of the Pokemon League."]]   #  it was a wall the walker never read, as Driftveil's lift was)
LEAGUE_CHAMBER = room(138, {}, {}, (0, 0), stairs={144: ("^", "ROOM:temple")})
LEAGUE_CHAMBER["title"] = "Pokémon League"
LEAGUE_CHAMBER["scenes"] = [{"trigger": "enter", "condition": ["not:b2_league_chamber"], "flag": "b2_league_chamber", "cast": [],
                             "call": ["The statue sank into the floor, carrying you down into a great hall.",
                                      "Three flights of stairs climb to the north: the Champion's temple."]}]
_IRIS_FIRST = _b2(341, dialogue={"player_won": [
    "Iris: ...I lost. You're really, really strong! I'm glad it was you!",
    "Iris: From today, you're the Champion! Come on, up the walkway behind me: to the Hall of Fame!"]})
LEAGUE_TEMPLE = room(144, {0: [
    {"text": "Iris", "action": "EVENT", "_look": "sheet:b2_c298.png", "condition": ["not:beat_unova_champion"],
     "event": {"lines": ["Iris: Welcome! I'm Iris, the Champion. You beat all of the Elite Four? That's amazing!",
                         "Iris: I'm going to battle with everything I've got. Ready? Here I come!"],
               "battle": _IRIS_FIRST, "flag": "beat_unova_champion"}},
    {"text": "Iris ", "action": "EVENT", "_look": "sheet:b2_c298.png", "condition": ["beat_unova_champion", "b2_hall_of_fame"],
     "event": {"lines": ["Iris: Champion! You came to battle me again? Then I won't hold back either!"],
               "battle": _b2(536, dialogue={"player_won": ["Iris: Wow... You're still the strongest!"]})}}]},
    {}, (0, 0), stairs={138: ("v", "ROOM:chamber")})
LEAGUE_TEMPLE["title"] = "Champion's temple"
LEAGUE_TEMPLE["links"] = {"16,20": ["hof", 8, 17]}
LEAGUE_TEMPLE["barred"] = [{"tiles": [[16, 33]], "until": {"flag_condition": "beat_unova_champion"}, "look": "unseen",
                            "lines": ["The way behind the Champion is closed."]}]
LEAGUE_HOF = room(145, {}, {}, (0, 0))
LEAGUE_HOF["title"] = "Hall of Fame"
_put_char(LEAGUE_HOF, 8, 19, "v")   # (the way back down to the temple, after the Hall of Fame: rematches)
LEAGUE_HOF["exits"] = {"v": "ROOM:temple"}
LEAGUE_HOF["scenes"] = [{"trigger": "enter", "condition": ["beat_unova_champion", "not:b2_hall_of_fame"], "flag": "b2_hall_of_fame",
                         "cast": [], "call": ["Iris: This is the Hall of Fame. Your team will be recorded here forever!"],
                         "event": {"scene": "hall_of_fame", "travel": "ASPERTIA_CITY",
                                   "lines": ["...The new Champion headed for home."]}}]
LEAGUE_CENTER = room(146, {0: {"text": "Pokémon Center", "action": "HEAL"}, 1: {"text": "Shop", "action": "SHOP"},
                           2: _say("Clerk ", "Stock up! Past here there's no turning back till it's over."),
                           7: {"text": "Mr. Medal", "action": "EVENT", "event": {"medal_rally": True}},
                           4: _say("Ace Trainer resting", "The Elite Four can be challenged in any order. Pick your first!"),
                           5: _say("Veteran by the window", "Iris became Champion after Alder. She's young, but she's tough.")},
                     {}, (18, 47))
LEAGUE_APPROACH = room(214, {}, {}, (28, 58), exits_extra={228: ("^", "VICTORY_ROAD_TUNNEL")})
LEAGUE_APPROACH["title"] = "Victory Road"


def _high_walk(r, y_to):
    """A room whose walkway climbs higher than the live walker's roof cap (8 tiles): Shauntal's, Caitlin's and Marshal's stairs
    rise about 12 (11-24). Its tiles marked as a north-south deck ("|") take the highest surface under them, not a level edge."""
    r["art"] = [row.replace(".", "|") if y <= y_to else row for y, row in enumerate(r["art"])]
    return r


LEAGUE_ROOMS = {"plaza": LEAGUE_PLAZA, "chamber": LEAGUE_CHAMBER, "temple": LEAGUE_TEMPLE, "hof": LEAGUE_HOF,
                "center": LEAGUE_CENTER, "approach": LEAGUE_APPROACH,
                **{n.lower(): _e4_room(n, z, a, b, s, i, w) for n, z, a, b, s, i, w in _E4}}
_high_walk(LEAGUE_ROOMS["shauntal"], 23)
_high_walk(LEAGUE_ROOMS["caitlin"], 24)
_high_walk(LEAGUE_ROOMS["marshal"], 24)
LEAGUE = town(136, {0: _say("Veteran at the door", "Beyond here is the Pokemon League. Only the strongest Trainers make it this far."),
                    1: _say("Veteran by the steps", "The Elite Four wait inside, and after them the Champion. Good luck!")},
              {}, {137: ("house", "plaza"), 146: ("center", "center"), 214: ("gate", "approach", "VICTORY_ROAD_TUNNEL")}, LEAGUE_ROOMS,
              title="Pokémon League")


# ======================================================================================================== batch 11a (11-24)
# The post-game east (Jordan 11-24: 11a / 11b / 11c): Route 14 (374: south of Undella, its Black Gate 375 to Black City /
# White Forest, 11b's), the Abundant Shrine (376, its house 377; Landorus after the League, the Reveal Glass), Route 15 (378:
# its Black Gate 379, the Poke Transfer Lab 381 as a building only (Jordan), the trailer 382 with the Rotom-for-Ditto trade),
# Marvelous Bridge (263: its two Bridge Gates, 380 to Route 15 and Route 16's 384; Cresselia with the Lunar Wing; the
# Magikarp salesman), and Undella after the title: Hugh by the gate (HM06 Dive, a battle; then once a day at the old Plasma
# base in Driftveil), Cynthia in the villa (a battle; then once a day in spring).
OUTSIDE.update({375: 374, 376: -1, 377: 376, 378: -1, 379: 378, 381: 378, 382: 378, 380: 263})
_CITY = lambda white: "WHITE_FOREST" if white else "BLACK_CITY"   # (11b: whichever stands now, src/world/unova_city.py: they swap after each League win)


def _black_gate(z, out_door, city_zone, city, side):
    r = room(z, {0: _say("Gate guard", "Ahead is %s. It's a place that never stays the same for long." % (
                     "White Forest" if city == "WHITE_FOREST" else "Black City")),
                 2: _say("Traveller in the gate", "Black City and White Forest... I hear people only ever find one of them."),
                 1: _say("Backpacker in the gate", "Route 15's cliffs are steep. Mind your step!")},
             {}, out_door, exits_extra={city_zone: (side, city)})
    r["title"] = "Black Gate"
    return r


def _route14(w2):
    m = route(
        374, {8: _ball("Poke Ball on the beach", "BIG_PEARL", "b2_r14_big_pearl", name="a Big Pearl"),
              9: _ball("Poke Ball up the waterfall", "HEART_SCALE", "b2_r14_heart_scale", name="a Heart Scale"),
              11: _ball("Poke Ball by Black Belt Jay", "NUGGET", "b2_r14_nugget", name="a Nugget"),
              10: _ball("Poke Ball past the ledge", "MAX_POTION", "b2_r14_max_potion", name="a Max Potion")},
        {},
        exits={"^": ("UNDELLA_TOWN", [(x, 0) for x in range(43, 85)]), "s": ("ABUNDANT_SHRINE", [(5, 37), (6, 37)])},
        trainers={0: ("Battle Girl Glinda", 4), 1: ("Fisherman Sid", 1), 2: ("Black Belt Jay", 3), 3: ("Gentleman Sheldon", 4),
                  4: ("Socialite Marian", 5), 5: ("Ace Trainer Kipp", 2), 6: ("Ace Trainer Junko", 4), 7: ("Backpacker Reece", 3)},
        hidden={"46,24": "NUGGET", "31,42": "PROTEIN"},
        rooms={"gate": _black_gate(375, (19, 56), 0, _CITY(w2), "s")}, inside={"19,56": "gate"}, title="Route 14")
    _doors(m, m["inside"])
    m["edge_to"] = {"%d,0" % x: [x - 32, 30] for x in range(43, 85)}
    m["split"] = True
    m["gated_exits"] = {_CITY(w2): ["beat_unova_champion"]}   # (the cities: after the Hall of Fame, as Black 2)
    return m


ROUTE_14 = _route14(False)
ROUTE_14["story_maps"] = [{"when": ["world:unova_city:white"], "map": _route14(True)}]   # (11b: the city standing now)
UNDELLA["edge_to"] = dict(UNDELLA.get("edge_to") or {}, **{"%d,31" % x: [x + 32, 1] for x in range(11, 53)})

# --- the Abundant Shrine: Landorus after the title (the menu place's, Lv 70; Black 2 has it only from the Dream Radar, and every
# species is caught in one playthrough: Jordan 11-20), the old man and the Reveal Glass once you have a Landorus
SHRINE = route(
    376, {4: _ball("Poke Ball by the shrine", "HEAL_BALL", "b2_as_heal_ball", name="a Heal Ball"),
          0: _ball("Poke Ball in the grass", "RARE_CANDY", "b2_as_rare_candy", name="a Rare Candy"),
          3: _ball("Poke Ball by the pond", "SHINY_STONE", "b2_as_shiny_stone", name="a Shiny Stone"),
          1: _ball("Poke Ball in the trees", "TM161", "b2_as_tm92", name="TM161 Trick Room"),
          2: _ball("Poke Ball by the ruins", "MAX_REVIVE", "b2_as_max_revive", name="a Max Revive"),
          11: [{"text": "Landorus", "action": "BOSS", "color": "RED", "_look": "mon:645",
                "condition": ["beat_unova_champion", "not:ABUNDANT_SHRINE_boss_defeated"],
                "boss": {"id": 645, "name": "Landorus", "level": 70, "victory_flag": "ABUNDANT_SHRINE_boss_defeated",
                         "lines": ["The shrine shook... and Landorus, the Guardian of the Fields, came down!"]}},
               {"text": "Old man at the shrine", "action": "EVENT", "_look": "sheet:b2_c28.png",
                "condition": ["party_has:645", "not:b2_reveal_glass"],
                "event": {"lines": ["Old man: Landorus... It's been so long. Tornadus and Thundurus ran wild, and Landorus "
                                    "calmed them. That's why the land here was so fertile.",
                                    "Old man: Take this mirror. It shows the truth: the true forms of those three.",
                                    "{player_name} received the Reveal Glass!"],
                          "gift_item": {"REVEAL_GLASS": 1}, "flag": "b2_reveal_glass"}}],
          10: _say("Woman by the shrine", "There used to be a village here. Only the shrine is left now."),
          12: _say("Boy at the ruins", "Grandpa says the shrine is for the god of the harvest!", condition=["not:beat_unova_champion"]),
          13: _say("Girl at the ruins", "The pond here never dries up, even in summer.", condition=["not:beat_unova_champion"]),
          14: _say("Kid at the ruins", "Let's play hide-and-seek in the ruins!", condition=["not:beat_unova_champion"])},
    {},
    exits={"v": ("UNOVA_ROUTE_14", [(50, 54), (51, 54)])},
    trainers={5: ("Youngster Jaye", 1), 6: ("Lass Lurleen", 2), 7: ("Twins Rae & Ula", 2), 9: ("Youngster Wes", 2)},
    hidden={"47,22": "PP_MAX", "14,23": "BIG_MUSHROOM", "50,35": "TINY_MUSHROOM", "25,51": "CALCIUM"},
    rooms={"house": room(377, {0: _say("Woman in the house", "Long ago, a village stood by the shrine. My family is all that's "
                                                         "left of it. We still look after the shrine.")}, {}, (36, 46)),
           "grotto": grotto_room(12, (47, 29)), "grotto2": grotto_room(13, (35, 9))},
    inside={"36,46": "house", "47,29": "grotto", "35,9": "grotto2"}, title="Abundant Shrine")
_doors(SHRINE, SHRINE["inside"])
SHRINE["split"] = True


# --- Route 15 and Marvelous Bridge
def _route15(w2):
    trailer = room(382, {0: {"text": "Woman in the trailer", "action": "EVENT", "event": {
        "lines": ["I'll trade you my Rotom for a Ditto. Ditto's so mysterious, isn't it?"],
        "trade": {"want": 132, "give": 479, "level": 30},
        "done": ["How's Rotom doing? Take it to Shopping Mall Nine: it likes the appliances there."]}}}, {}, (15, 15))
    trailer["title"] = "Trailer"
    lab = room(381, {0: _say("Scientist at the machine", "Welcome to the Poke Transfer Lab! We study how Pokemon move between "
                                                         "regions."),
                     3: _say("Scientist at the desk", "The machine is still being tuned. Professor Park says it will be "
                                                      "marvelous when it works!"),
                     2: _say("Scientist by the shelves", "Pokemon from far away... I'd love to see them here someday."),
                     1: _say("Scientist by the window", "Route 15's cliffs keep visitors away, which is good for our research.")},
               {}, (32, 9))
    lab["title"] = "Poke Transfer Lab"
    m = route(
        378, {3: _ball("Poke Ball up the stairs", "MAX_POTION", "b2_r15_max_potion", name="a Max Potion"),
              2: _ball("Poke Ball behind the boulder", "TM149", "b2_r15_tm26", name="TM149 Earthquake")},
        {},
        exits={"<": ("MARVELOUS_BRIDGE", [(7, 19), (7, 20)])},
        trainers={4: ("Pokéfan Elliot", 2), 5: ("Scientist Marie", 4), 6: ("Pokéfan Lydia", 3), 7: ("Backpacker Talon", 5),
                  8: ("Backpacker Corin", 1)},
        hidden={"43,5": "ULTRA_BALL", "31,25": "HP_UP"},
        rooms={"lab": lab, "trailer": trailer, "gate": _black_gate(379, (57, 11), 0, _CITY(w2), ">")},
        inside={"32,9": "lab", "15,15": "trailer", "57,10": "gate", "57,11": "gate", "57,12": "gate"}, title="Route 15")
    _doors(m, m["inside"])
    for _x, _y in ((44, 21), (52, 24)):   # (Black 2's boulders: Strength)
        _put_char(m, _x, _y, "b")
    _put_char(m, 56, 26, ".")   # (the gap the boulder at the stairs' foot fills: TM149's ledge)
    m["split"] = True
    m["gated_exits"] = {_CITY(w2): ["beat_unova_champion"]}   # (the city between the gates: after the Hall of Fame, as Black 2)
    return m


ROUTE_15 = _route15(False)
ROUTE_15["story_maps"] = [{"when": ["world:unova_city:white"], "map": _route15(True)}]

BRIDGE_GATE_E = room(380, {2: _say("Pokemon in the gate", "Kyuu!"),
                           1: _say("Veteran in the gate", "Marvelous Bridge was built to join Route 15 and Route 16. Truly marvelous!"),
                           0: _say("Scientist in the gate", "Some bird Pokemon drop feathers on the bridge. Collect them!")},
                     {}, (161, 31), exits_extra={378: (">", "UNOVA_ROUTE_15")})
BRIDGE_GATE_E["title"] = "Bridge Gate"
BRIDGE = route(
    263, {0: {"text": "Magikarp salesman", "action": "EVENT", "event": {
              "lines": ["Hey, kid! Wanna buy a Magikarp? It's only $500! It's a steal!"],
              "pay": 500, "gift_pokemon": 129, "gift_level": 20, "flag": "b2_mb_magikarp",
              "done": ["Magikarp's a fine Pokemon, I tell you! Give it time!"]}},
          1: _say("Girl on the bridge", "The sea looks so far down from here!"),
          4: _say("Girl by the archway", "When the moon's out, something shines under the eastern arch...")},
    {},
    exits={"<": ("UNOVA_ROUTE_16", [(14, 31)])},
    scenes=[{"trigger": {"zone": [128, 31, 128, 36]}, "condition": ["has_item:LUNAR_WING", "not:b2_mb_cresselia"],
             "flag": "b2_mb_cresselia_seen", "cast": [],
             "call": ["The Lunar Wing began to shine! You held it up high...",
                      "Something swooped down out of the sky!"],
             "event": {"flag": "b2_mb_cresselia_out"}}],
    extra_people=[(112, 33, {"text": "Cresselia", "action": "BOSS", "color": "RED", "_look": "mon:488",
                             "condition": ["b2_mb_cresselia_out", "not:b2_mb_cresselia"],
                             "boss": {"id": 488, "name": "Cresselia", "level": 68, "victory_flag": "b2_mb_cresselia",
                                      "lines": ["Cresselia shone like the crescent moon!"]}})],
    rooms={"gate_e": BRIDGE_GATE_E}, inside={"161,31": "gate_e"}, title="Marvelous Bridge")
_doors(BRIDGE, BRIDGE["inside"])
BRIDGE["gated_exits"] = {"UNOVA_ROUTE_16": ["beat_unova_champion"]}
for _y in range(31, 37):   # (the three towers' A-frames and cables over the deck: Black 2's heights there are the steel overhead,
    for _x in range(len(BRIDGE["art"][_y])):   #  ~8 over the deck's 11.65, so live 3D read them as drops and cut the middle span
        if BRIDGE["art"][_y][_x] == "." and GEO["263"]["lift"][_y][_x] > 13.5:   #  off; the road runs under them: a deck tile,
            _put_char(BRIDGE, _x, _y, ";")   #  never a drop - 11-24)

# --- Undella after the title: Hugh by the gate (HM06 Dive), Cynthia in the villa; Hugh once a day at the Plasma base after
_HUGH_UNDELLA = dict(_b2(693), name="{rival_name}", **{"class": "PKMN_TRAINER"}, sprite="hugh.png",
                     team_choice={s: _TEAMS[str(t)]["team"] for s, t in zip(("495", "498", "501"), (693, 694, 695))},
                     rewards=_prize(693, HM_DIVE=1),
                     dialogue={"player_won": ["{rival_name}: You really are the Champion. ...I'll get stronger. Count on it!",
                                              "{rival_name}: Here: HM06, Dive. With it you can explore the bottom of the sea.",
                                              "{rival_name}: I'll be training at the old Plasma base in Driftveil. Come battle me "
                                              "any time: once a day!"]})
UNDELLA["scenes"] = list(UNDELLA.get("scenes") or []) + [
    {"trigger": "enter", "condition": ["beat_unova_champion", "b2_hall_of_fame", "not:b2_undella_hugh"], "flag": "b2_undella_hugh_met",
     "cast": [{"sheet": "b2_hugh.png", "from": [48, 8], "to": "player", "stay": True, "lines": [
         "{rival_name}: {player_name}! Champion! My sister and her Liepard say thanks, again.",
         "{rival_name}: There's something I want to give you. But first... battle me, Champion!"]}],
     "event": {"flag": "b2_undella_hugh", "battle": _HUGH_UNDELLA}}]


# ======================================================================================================== batch 11b (11-25)
# Black City (0: its Pokemon Center 1, the house 2, the Market 5, the Black Tower 479) and White Forest (424: its Center 425,
# the house 426, White Treehollow 478), both from Black 2's file. They stand between Route 14's and Route 15's Black Gates;
# which one stands is src/world/unova_city.py (your version's first, then they swap after each League win, Jordan 11-19).
# People's words change as you clear the tower's Areas (Black 2's three stages: before Area 5, from Area 5, all ten).
# The Market's four stores open after Areas 2, 5, 8 and 10, one item a day each (a weekday item and a weekend one).
OUTSIDE.update({1: 0, 2: 0, 5: 0, 479: 0, 425: 424, 426: 424, 478: 424})
WEEKDAY, WEEKEND = "weekday:mon,tue,wed,thu,fri", "weekday:sat,sun"


def _staged(name, tower, *stages):
    """Someone whose words follow the tower: 3 stages (before Area 5, from 5, all 10) or 2 (before all 10, then)."""
    cuts = [(None, 5), (5, 10), (10, None)] if len(stages) == 3 else [(None, 10), (10, None)] if len(stages) == 2 else [(None, None)]
    out = []
    for k, (lines, (lo, hi)) in enumerate(zip(stages, cuts)):
        cond = ([] if lo is None else ["world:unova_city:cleared:%s:%d" % (tower, lo)]) + \
               ([] if hi is None else ["not:world:unova_city:cleared:%s:%d" % (tower, hi)])
        out.append(_say(name + " " * k, *([lines] if isinstance(lines, str) else lines), **({"condition": cond} if cond else {})))
    return out if len(out) > 1 else out[0]


def _store(name, tower, need, key, weekday, weekend):
    """A Market store: open once the tower's Area `need` is cleared; one item a day, the weekday's or the weekend's."""
    out = [_say(name, "This counter isn't open yet. Come back after you've done well in the %s!" % (
                "Black Tower" if tower == "BLACK" else "White Treehollow"),
                condition=["not:world:unova_city:cleared:%s:%d" % (tower, need)])]
    for k, ((item, label, price), when) in enumerate(((weekday, WEEKDAY), (weekend, WEEKEND))):
        out.append({"text": name + " " * (k + 1), "action": "EVENT",
                    "condition": ["world:unova_city:cleared:%s:%d" % (tower, need), when], "event": {
                        "lines": ["Today's special: %s for $%d!" % (label, price)], "pay": price, "gift_item": {item: 1},
                        "daily": True, "flag": key, "fail": ["Oh! You don't have enough money for that."],
                        "done": ["Sorry, that's today's only one! Come back tomorrow!"]}})
    return out


def _lobby(z, tower, desk, *people):
    """A tower's lobby: the receptionist starts a challenge (src/world/black_tower.py), two Trainers who talk of it."""
    r = room(z, {0: {"text": "Receptionist", "action": "EVENT", "event": {"world": "black_tower", "desk": tower}},
                 **dict(people)}, {}, desk)
    r["title"] = "Black Tower" if tower == "BLACK" else "White Treehollow"
    return r


BC_CENTER = room(1, {4: {"text": "Pokémon Center", "action": "HEAL"}, 1: {"text": "Shop", "action": "SHOP"},
                     2: _say("Clerk ", "Specialty Poke Balls are over here!"),
                     3: _say("Clerk  ", "The counter on the left sells everyday items."),
                     7: _say("Woman by the PC", "Have you heard? There are keys that switch things between black and white...")},
                 {}, (42, 37))
BC_HOUSE = room(2, {0: _say("Man", "Making money's fine! Just make it the honest way."),
                    1: _say("Woman", "How far would you go to get what you want?")}, {}, (42, 46))
BC_MARKET = room(5, {
    2: _store("Shopkeeper", "BLACK", 2, "b2_bc_store_1", ("THUNDER_STONE", "a Thunderstone", 10000), ("PROTECTOR", "a Protector", 10000)),
    0: _store("Shopkeeper ", "BLACK", 5, "b2_bc_store_2", ("FIRE_STONE", "a Fire Stone", 20000), ("METAL_COAT", "a Metal Coat", 20000)),
    3: _store("Shopkeeper  ", "BLACK", 8, "b2_bc_store_3", ("DUSK_STONE", "a Dusk Stone", 40000), ("UPGRADE", "an Up-Grade", 40000)),
    1: _store("Shopkeeper   ", "BLACK", 10, "b2_bc_store_4", ("DAWN_STONE", "a Dawn Stone", 60000), ("DUBIOUS_DISC", "a Dubious Disc", 60000)),
    4: _staged("Black City's boss", "BLACK",
               "Welcome to Black City, the city of dreams and greed! And I'm its boss, the greediest of all!",
               "You've climbed right up the Black Tower! I like ambitious people.",
               "Trainers like you make me look small! But my greed has no end. That's why I'm the boss!"),
    5: _say("Shopper", "Expensive doesn't mean good. Shop smart, or you'll get burned!"),
    6: _say("Shopper ", "I want to get strong so I can make more money!"),
    7: _say("Shopper  ", "Money can't buy everything. But it buys almost everything!"),
    8: _say("Shopper   ", "If you're just like everyone else, you're not thinking for yourself!"),
    9: _say("Shopper    ", "Isn't there a job that pays more for the same work?"),
    10: _say("Trainer in the Market", "How strong could this Pokemon get? Strength is a kind of worth, right?"),
    11: _say("Woman in the Market", "Everything I want is right here! If only I had the money!"),
    12: _say("Man in the Market", "Did people build cities just to get what they want?")}, {}, (27, 42))
BC_MARKET["title"] = "Black City Market"
BC_LOBBY = _lobby(479, "BLACK", (28, 17),
                  (1, _staged("Researcher", "BLACK", "The Black Tower, Unova's Challenge... it seems to pierce the sky.",
                              "They say Area 6 is so high you can't see it from the ground. How high can it be?",
                              "You cleared the very top? You really are above the clouds!")),
                  (2, _staged("Psychic", "BLACK", "I feel a power I've never felt before... I can't stop trembling!",
                              "It's getting stronger! What secret does this tower hide?",
                              "Now I know! The power I felt was your potential!")),
                  (3, _say("Trainer in the lobby", "Benga is Alder's grandson? Maybe Alder in Floccesy Town would train me too!",
                           condition=["b2_bt_benga"])))
BLACK_CITY = town(0, {
    0: _staged("Dave", "BLACK", "Dave: People who've got it going on get what they want! Just get it honestly.",
               "Dave: There's a shop here for people who've got it going on. New items just came in!",
               "Dave: Thugs used to hang around here after money. I ran them off! Black City's peace is thanks to me!"),
    1: _staged("Karenna", "BLACK", "Karenna: I heard strong Trainers train around here, so I came too! Let's both do our best!",
               "Karenna: You're {player_name}? I hear you've climbed far up the Black Tower! I won't lose either!",
               "Karenna: You cleared the Black Tower! Everyone's talking about you, and the shops have new items!"),
    2: _staged("Ken", "BLACK", "Ken: Trainers come from all over to take on the Black Tower. Bring your best Pokemon!",
               "Ken: You're climbing the Black Tower? The higher the Area, the odder the Trainers. Aim for the top!",
               "Ken: You beat the Black Tower! I tried again and again, then gave up. You really believe in your Pokemon."),
    3: _staged("Marie", "BLACK", "Marie: I'm writing my thesis on city Pokemon, and how they cheer up tired city folk!",
               "Marie: My research is done! Time with Pokemon is the best cure for stress, even in a big city."),
    4: _staged("Piper", "BLACK", "Piper: I got a job at one of Black City's top companies! I'll work hard and rise to the top!",
               "Piper: I can't take it... Mistakes at work, and I got dumped. I want to run off to White Forest and rest.",
               "Piper: I fixed a big problem at work and everyone praised me! I'm glad I stuck with it."),
    5: _staged("Collin", "BLACK", "Collin: The thing I want is never in stock! They say it's coming soon, but I can't wait!",
               "Collin: The shop got something new! Still not what I want, though...",
               "Collin: They finally have it! ...What is it? That's my business!"),
    6: _say("Eliza", "Eliza: I came here to get rich and famous! I'll clear the Black Tower faster than anyone!"),
    7: _staged("Emi", "BLACK", "Emi: Between part-time shifts I win prize money in the Black Tower. Can't do that in White Forest!",
               "Emi: You've gone far up the Black Tower? I can't get past the first Area! The money's still good.",
               "Emi: I've never stayed anywhere this long. Maybe it's time to move on... to White Forest, maybe.")},
    {5: ["BLACK CITY", "Prosperous and Vibrant"]},
    {1: ("center", "center"), 2: ("house", "house"), 5: ("house", "market"), 479: ("house", "lobby"),
     375: ("gate", None, "UNOVA_ROUTE_14"), 379: ("gate", None, "UNOVA_ROUTE_15")},
    {"center": BC_CENTER, "house": BC_HOUSE, "market": BC_MARKET, "lobby": BC_LOBBY}, title="Black City")

WF_CENTER = room(425, {4: {"text": "Pokémon Center", "action": "HEAL"}, 1: {"text": "Shop", "action": "SHOP"},
                       2: _say("Clerk ", "Specialty Poke Balls are over here!"),
                       3: _say("Clerk  ", "The counter on the left sells everyday items."),
                       7: _say("Man by the PC", "Do you like nature left wild, or nature shaped to please people?")},
                   {}, (45, 36))
WF_HOUSE = room(426, {
    0: _staged("Forest elder", "WHITE", "Ho! Hoo! Welcome to White Forest, where people, Pokemon and nature live as one!",
               "Ho! Hoo! You've heard the White Treehollow's voice. Its true voice waits at the very bottom!",
               "Ho! Hoo! Hoo! You heard the heart of the White Treehollow! No, don't tell me. I'll go and hear it myself!"),
    1: _say("Girl", "Build too many tall buildings and the sky gets small. You can't even see the sun!"),
    2: _say("Boy", "I live out here with Pokemon so I can learn how they feel."),
    3: _say("Woman", "Once you've had a meal of Berries, you won't crave anything else!")}, {}, (18, 46))
WF_LOBBY = _lobby(478, "WHITE", (29, 19),
                  (1, _staged("Trainer by the door", "WHITE", "I was so close, then I lost! I should have found the Nurse first.",
                              "You've cleared Area 5 already? I'll catch up soon!",
                              "You finished every Area? I can't believe it... Congratulations!")),
                  (2, _staged("Explorer", "WHITE", "What's at the bottom of the White Treehollow? I'll be the first to find out!",
                              "I finally reached Area 3! ...You cleared Area 5? There's always someone ahead of me...",
                              "I cleared that dangerous Area 5! ...You reached the bottom? Someday I'll see it too.")),
                  (3, _say("Trainer in the lobby", "Benga is Alder's grandson? Maybe Alder in Floccesy Town would train me too!",
                           condition=["b2_bt_benga"])))
_WF_CRIES = ["Muwaaaan!", "Squee?", "Lill lill...", "Pololo.", "Fooo!", "Lola rolaa."]
WHITE_FOREST = town(424, {
    0: _staged("Silvia", "WHITE", "Silvia: Ommm... Oh! I was sunbathing and my mind went blank. Want to 'om' with me?",
               "Silvia: Did you see? The lazy shop owner finally put out new items!",
               "Silvia: Watching Pokemon play makes me so happy. I hope tomorrow's just as nice."),
    2: _staged("Robbie", "WHITE", "Robbie: My big brother runs a shop, but he can't be bothered to put out new stock. Check back later!",
               "Robbie: My brother finally put new items in his shop! He can do anything when he tries!",
               "Robbie: My brother keeps adding new stock! He says {player_name}, the best in the White Treehollow, inspired him!"),
    10: _staged("Ryder", "WHITE", "Ryder: Someone named {player_name} is beating everyone in the White Treehollow. Is that you?",
                "Ryder: You're {player_name}? The best in the White Treehollow! Give me some tips sometime!"),
    3: _staged("Carlos", "WHITE", "Carlos: In White Forest we share the Berries we gather. I picked extra for the elders.",
               "Carlos: Berries every day make me miss city food. Maybe it's time for a food quest!",
               "Carlos: The shop has much better stock now. The shopkeeper says he won't lose to {player_name}!"),
    4: _staged("Gene", "WHITE", "Gene: A hollow opened in the white tree! We locals will be the first to reach the bottom!",
               "Gene: {player_name}! I hear you went really deep into the hollow! Reach the bottom for me!",
               "Gene: On behalf of the whole forest, congratulations on beating the White Treehollow!"),
    5: _staged("Miho", "WHITE", "Miho: I'm so bored! There's nothing to do here! I miss the city lights!",
               "Miho: My skin's so smooth since I moved here! Must be all the fresh Berries!",
               "Miho: Lying in a meadow watching the sun set... the simple things are the most fun here."),
    6: _say("Grace", "Grace: So you're {player_name}! My grandson talks about you all the time. You're quite a cutie!",
            condition=["world:unova_city:cleared:WHITE:10"]),
    1: _say("Pokemon by the tree", _WF_CRIES[0]), 7: _say("Pokemon in the grass", _WF_CRIES[1]),
    9: _say("Pokemon by the pond", _WF_CRIES[2]), 12: _say("Pokemon by the path", _WF_CRIES[3]),
    11: _say("Pokemon in the trees", _WF_CRIES[4]), 8: _say("Pokemon by the hollow", _WF_CRIES[5]),
    13: _store("Shopkeeper", "WHITE", 2, "b2_wf_store_1", ("LEAF_STONE", "a Leaf Stone", 10000), ("DEEP_SEA_TOOTH", "a DeepSeaTooth", 10000)),
    14: _store("Shopkeeper ", "WHITE", 5, "b2_wf_store_2", ("WATER_STONE", "a Water Stone", 20000), ("DEEP_SEA_SCALE", "a DeepSeaScale", 20000)),
    15: _store("Shopkeeper  ", "WHITE", 8, "b2_wf_store_3", ("SHINY_STONE", "a Shiny Stone", 40000), ("DRAGON_SCALE", "a Dragon Scale", 40000)),
    16: _store("Shopkeeper   ", "WHITE", 10, "b2_wf_store_4", ("OVAL_STONE", "an Oval Stone", 60000), ("KINGS_ROCK", "a King's Rock", 60000))},
    {4: ["WHITE FOREST", "People and Nature in Harmony"]},
    {425: ("center", "center"), 426: ("house", "house"), 478: ("house", "lobby"),
     375: ("gate", None, "UNOVA_ROUTE_14"), 379: ("gate", None, "UNOVA_ROUTE_15")},
    {"center": WF_CENTER, "house": WF_HOUSE, "lobby": WF_LOBBY}, title="White Forest")
for _m in (BLACK_CITY, WHITE_FOREST):
    _m["gated_exits"] = {}


# ---------------------------------------------------------------------------------------------- the towers' Areas (11b part 2)
# Each Area's floors, room by room, from src/world/black_tower.layout() (seeded: the same every visit, so the Journal and the
# checks agree): Black 2's own room types (lift 481 / 480, the Boss's 483 / 482, plain 493 / 492, pillars 486 / 485, Surf
# 484 / 487), joined by their side doors (links to the next room's opposite door), the unused doors walled; trainers on the
# room's spots, the Boss in his room, the gate trainer's room's north door barred till they're beaten; the lift panel.
from src.world import black_tower as _BT   # noqa: E402

_TOWER_LOOKS = (_BT.data().get("looks") or {})


def _tower_rooms(t):
    out = {}
    d = _BT.data().get(t) or {}
    for n in range(1, 11):
        L = _BT.layout(t, n)
        dd = d.get(str(n)) or {}
        g = L["grid"]
        gate = L["gate"]
        for f, fl in enumerate(L["floors"]):
            cells = fl["cells"]
            for (r, c), ty in cells.items():
                z = _BT.ZONES[t][ty]
                extra = []
                for (pf, pr, pc, s, kind, k) in L["people"]:
                    if (pf, pr, pc) != (f, r, c):
                        continue
                    pool = dd.get("healers" if kind == "healer" else "trainers") or [{}]
                    who = pool[k % len(pool)]
                    x, y = _BT.SPOTS[ty][s]
                    extra.append((x, y, {"text": who.get("name", "Trainer"), "action": "EVENT",
                                         "_look": _TOWER_LOOKS.get(who.get("class"), "sheet:b2_c30.png"),
                                         "event": {"world": "black_tower", "fight": [t, n, f, r, c, s]}}))
                if ty == "boss":
                    boss = dd.get("boss") or {}
                    x, y = _BT.SPOTS["boss"][0]
                    extra.append((x, y, {"text": boss.get("name", "Boss Trainer"), "action": "EVENT",
                                         "_look": "sheet:b2_c304.png" if n == 10 else _TOWER_LOOKS.get("ACE_TRAINER", "sheet:b2_c30.png"),
                                         "event": {"world": "black_tower", "boss": [t, n]}}))
                m = room(z, {}, {10741: ["The lift."]} if ty == "lift" else {}, (0, 0), extra_people=extra)
                nb = _BT.doors(cells, r, c, g)
                for side, (dx, dy) in _BT.DOORS.items():
                    if side not in nb and 0 <= dy < len(m["art"]) and 0 <= dx < len(m["art"][0]) and m["art"][dy][dx] not in "c!":
                        _put_char(m, dx, dy, "c")
                m["links"] = {"%d,%d" % _BT.DOORS[side]: [_BT.room_name(t, n, f, rr, cc), *_BT.ARRIVE[side]]
                              for side, (rr, cc) in nb.items()}
                m["landings"] = [list(_BT.ARRIVE[{"N": "S", "S": "N", "W": "E", "E": "W"}[side]]) for side in nb] +                     ([list(_BT.LIFT_AT)] if ty == "lift" else [])   # (where you come in: through a door, or off the lift)
                if (f, r, c) == tuple(gate[:3]) and "N" in nb:
                    m["barred"] = [{"tiles": [list(_BT.DOORS["N"])], "until": {"condition": ["world:black_tower:gate:%s:%d" % (t, n)]},
                                    "look": "unseen", "lines": ["The door to the Boss Trainer's room is locked.",
                                                                "Beat this Area's gate trainer to open it."]}]
                if ty == "lift":
                    m["sign_events"] = {"6,1": {"text": "Lift", "action": "EVENT",
                                                "event": {"world": "black_tower", "tower_lift": [t, n, f]}}}
                m["title"] = "%s Area %d" % ("Black Tower" if t == "BLACK" else "White Treehollow", n) + \
                             (" (%dF)" % (f + 1) if len(L["floors"]) > 1 else "")
                out[_BT.room_name(t, n, f, r, c)] = m
    return out


BLACK_CITY["rooms"].update(_tower_rooms("BLACK"))
WHITE_FOREST["rooms"].update(_tower_rooms("WHITE"))




# ======================================================================================================== batch 11c (11-25)
# The Zoroark's cave (596, off Victory Road's mountainside) and N's Castle in ruins (273 1F, 274 N's room, 277 2F, 278 the
# throne room), Black 2's. After the Hall of Fame, Hugh's sister dreams of a Zoroark on Victory Road (b2_sister_dream); the
# Zoroark leads you into its cave (b2_nc_zoroark) and on to the castle: N waits on 1F (b2_nc_met), tells his story in his old
# room (b2_nc_room), stops you on 2F (b2_nc_2f), and battles you in the throne room with Zekrom (Black 2) / Reshiram (White 2),
# Lv 70, then gives you his dragon as the Dark Stone / Light Stone for Dragonspiral Tower (b2_n_beaten). After Kyurem's caught
# (GIANT_CHASM_boss_defeated) he's back in the throne room once a month, his team by the season (782-785).
# Challenger's Cave (Black and White's) is reached from inside the cave, top-left (Jordan 11-25, questions/UNOVA.md 18).
OUTSIDE.update({273: 596, 274: -1, 277: -1, 278: -1})
_NC_W2 = "unova_version:WHITE_2"
_NC_B2 = "unova_version:BLACK_2"
NC_1F = room(273, {
    0: _say("N", "N: You came...", "N: This is Team Plasma's castle... The ruins of Ghetsis's dreams.",
            "N: Its deepest chamber means a great deal to me. I'll face you there. Lead the way, and I'll follow.",
            condition=["not:b2_nc_met"]),
    1: _ball("Poke Ball on the lower walkway", "PROTEIN", "b2_nc_protein", name="a Protein"),
    2: _ball("Poke Ball by the far stairs", "TM157", "b2_nc_tm157", name="TM157 Overheat")},
    {}, (29, 6), stairs={274: ("^", "ROOM:nroom"), 277: ("<", "ROOM:2f")})
NC_1F["title"] = "N's Castle 1F"
NC_1F["scenes"] = [{"trigger": {"zone": [9, 9, 9, 11]}, "condition": ["not:b2_nc_met"], "flag": "b2_nc_met", "cast": [], "call": [
    "N: You came...", "N: This is Team Plasma's castle. The ruins of Ghetsis's dreams...",
    "N: The deepest chamber of this castle means something special to me. I'll face you there.",
    "N: But rather than lead you, I'd like to follow. I want to see which path you choose. Take me to the deepest chamber!"]}]
NC_ROOM = room(274, {0: _ball("Poke Ball in N's room", "LUXURY_BALL", "b2_nc_luxury_ball", name="a Luxury Ball")},
               {1: ["A slightly dirty basketball. 'Harmonia' is written on it."], 2: ["A home basketball hoop, knocked over."],
                3: ["A toy box. Its toys have spilled out."], 4: ["The rubber on these wheels has rotted away."],
                5: ["A skateboard halfpipe, scratched here and there by Pokemon."], 6: ["An art panel with a geometric pattern."],
                7: ["A panel with a dart stuck in it."], 8: ["A model train set. Nobody's touched it in a long time."],
                9: ["A toy box, tipped over."]},
               (0, 0), stairs={273: ("v", "ROOM:1f")})
NC_ROOM["title"] = "N's Room"


def _reachable_signs(r):
    """Drop the signs nobody can stand beside (the file marks every tile of a big object; some sit behind others)."""
    art = [list(row) for row in r["art"]]
    h, w = len(art), len(art[0])
    start = [(x, y) for y in range(h) for x in range(w) if art[y][x] in r.get("exits", {})]
    seen, todo = set(start), list(start)
    while todo:
        x, y = todo.pop()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            t = (x + dx, y + dy)
            if t not in seen and 0 <= t[1] < h and 0 <= t[0] < w and art[t[1]][t[0]] in ".1":
                seen.add(t); todo.append(t)
    keep, k = [], 0
    for y in range(h):
        for x in range(w):
            if art[y][x] == "!":
                if any((x + dx, y + dy) in seen for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    keep.append(r["signs"][k])
                else:
                    art[y][x] = "c"
                k += 1
    r["art"], r["signs"] = ["".join(row) for row in art], keep


_reachable_signs(NC_ROOM)
NC_ROOM["scenes"] = [{"trigger": "enter", "condition": ["b2_nc_met", "not:b2_nc_room"], "flag": "b2_nc_room", "cast": [], "call": [
    "N: This place... was my whole world.", "N: When I was little, I was left deep in a forest. The Pokemon there raised me.",
    "N: Then one day a man came and said he was my father. That was Ghetsis.",
    "N: He gave me the name 'Harmonia', a king's knowledge, Pokemon whose hearts were shut tight... and this room.",
    "N: I'll be outside..."]}]
NC_2F = room(277, {0: _say("N ", "N: I want to see things no one else can see.", condition=["b2_nc_met", "not:b2_n_beaten"])},
             {}, (0, 0), stairs={273: ("v", "ROOM:1f"), 278: ("^", "ROOM:throne")})
NC_2F["title"] = "N's Castle 2F"
NC_2F["scenes"] = [{"trigger": {"zone": [30, 12, 30, 14]}, "condition": ["b2_nc_met", "not:b2_nc_2f"], "flag": "b2_nc_2f", "cast": [],
                    "call": ["N: This is our destination... Go inside."]}]


def _n_battle(tid, legend):
    b = _b2(tid, name="N")
    b["dialogue"] = {"player_won": [
        "N: %s and I were beaten. Your feelings, your search for %s, carried you past us." % (legend, "truth" if legend == "Zekrom" else "ideals"),
        "N: Battling you reminded me of two years ago. I think I understand you a little better now.",
        "N: And %s... thank you for everything. From now on, use your power to help this Trainer reach their dreams." % legend,
        "N: I'll miss you too... But I've learned so much from you. I can talk to Pokemon. I'll be the bridge between "
        "Pokemon and people!",
        "N: Rest well...",
        "N: {player_name}! I entrust you with this %s! Take it to Dragonspiral Tower." % ("Dark Stone" if legend == "Zekrom" else "Light Stone"),
        "N: As for me, I'll search for the Trainer I battled two years ago... and say thank you."]}
    b["rewards"] = dict(b.get("rewards") or {}, **{"DARK_STONE" if legend == "Zekrom" else "LIGHT_STONE": 1})
    return b


def _n_scene(when, legend, tid, cry):
    return {"trigger": {"zone": [14, 41, 18, 41]}, "condition": [when, "b2_nc_met", "not:b2_n_beaten"], "flag": "b2_n_met_throne",
            "cast": [{"sheet": "b2_c103.png", "from": [16, 55], "to": "player", "stay": True, "lines": [
                "N: That's the place!",
                "N: Two years ago, for the sake of Pokemon, I put my beliefs on the line and battled a certain Trainer.",
                "N: And I lost... But I learned something important: to change the world, you must accept different ideas.",
                "N: I want to see if your heart is strong enough for that.",
                "N: %s, come!" % legend, cry,
                "N: %s wants to know what you seek, and how good a Trainer you are. Show me your determination!" % legend]}],
            "event": {"flag": "b2_n_beaten", "battle": _n_battle(tid, legend)}}


_N_SEASONS = (("SPRING", 782), ("SUMMER", 783), ("AUTUMN", 784), ("WINTER", 785))
NC_THRONE = room(278, {
    1: [_say("Zekrom", "Bazzazzazzash!", _look="mon:644", condition=[_NC_B2, "not:b2_n_beaten"]),
        _say("Reshiram", "Preeeeaah!", _look="mon:643", condition=[_NC_W2, "not:b2_n_beaten"])],
    2: [{"text": "N" + " " * (k + 2), "action": "EVENT", "_look": "sheet:b2_c103.png",
         "condition": ["b2_n_beaten", "GIANT_CHASM_boss_defeated", "season:" + season], "event": {
             "world": "unova_city", "monthly": "b2_n_month", "battle": dict(_b2(tid, name="N")),
             "lines": ["N: How surprising... I didn't expect you here. Well, that's how you come to understand other Trainers.",
                       "N: You're all right with a battle, aren't you?"],
             "done": ["N: There are still many Pokemon in the world I should talk to. Come again another month."]}}
        for k, (season, tid) in enumerate(_N_SEASONS)]},
    {}, (0, 0), stairs={277: ("v", "ROOM:2f")})
NC_THRONE["title"] = "N's Castle"
NC_THRONE["scenes"] = [_n_scene(_NC_B2, "Zekrom", 5, "Zekrom: Shaaaaaak!"), _n_scene(_NC_W2, "Reshiram", 6, "Reshiram: Baaaaaaaahn!")]
N_CAVE = route(596, {0: _say("Zoroark", "Kwaaaaan!", condition=["not:b2_nc_zoroark"])}, {},
               exits={"v": ("VICTORY_ROAD_MOUNTAINSIDE", [(4, 23)]), "<": ("CHALLENGERS_CAVE", [(2, 2)])},
               scenes=[{"trigger": {"zone": [2, 19, 5, 19]}, "condition": ["not:b2_nc_zoroark"], "flag": "b2_nc_zoroark", "cast": [],
                        "call": ["Zoroark: Kwaaaaan!", "The Zoroark ran off deeper into the cave, toward a ruined building..."]}],
               rooms={"1f": NC_1F, "nroom": NC_ROOM, "2f": NC_2F, "throne": NC_THRONE}, inside={"29,6": "1f"},
               title="The Zoroark's Cave")
_doors(N_CAVE, N_CAVE["inside"])
N_CAVE["edge_to"] = {"4,23": [35, 32]}
N_CAVE["split"] = True


# ======================================================================================================== batch 12a (11-25)
# Black 2's west and south today, opened after the Hall of Fame (walkthrough parts 20-21; questions/UNOVA.md 19). Skyarrow
# Bridge (249, on rails: export NO_CROP, its rails run to row 304): from Castelia's Bridge Gate (252, batch 3's room) the
# high walkway runs south, spirals down and comes back west under itself to the Pinwheel side's gate (251; the file's 250 is
# only the gate's step outside: the gate's door leads straight into Pinwheel Forest). The Fresh Water seller, the runner's
# first and last bridge (his thanks: 12 Moomoo Milk once he's had water on every bridge).
OUTSIDE.update({251: 249})
_SKY_RUNNER_CHAIN = ["b2_drawbridge_runner", "b2_vb_runner", "b2_tube_runner"]
SKY_GATE = room(251, {0: _say("Gate receptionist ", "Hello! Cross the Skyarrow Bridge from here and you'll reach Castelia City."),
                      1: _say("Man in the gate", "You could just Fly, but some people like to walk the bridge to Castelia City."),
                      2: _say("Hiker in the gate", "They say this bridge was built by people chasing a safe, sturdy design.",
                              "I wonder which Pokemon helped build it, and how they felt about it.")},
                {}, (91, 273), exits_extra={250: ("<", "PINWHEEL_FOREST")})
SKY_GATE["title"] = "Bridge Gate"
SKYARROW = route(249, {
    0: {"text": "Fresh Water seller", "action": "EVENT", "event": {
        "lines": ["Fresh Water! Only $300 a bottle! Please buy one, or I'll be in trouble!"], "pay": 300,
        "gift_item": {"FRESH_WATER": 1}, "fail": ["You don't have enough money? Oh dear..."]}},
    1: _say("Cyclist on the bridge", "The curve here goes errrrk... then whoooosh, zoooom! You know how they talk in Goldenrod?"),
    2: _say("Backpacker on the bridge", "Good-bye, Castelia City... Good-bye, old me..."),
    3: _say("Ace Trainer on the bridge", "Hmm! That man, standing right in the middle of the bridge... I think he's selling something."),
    4: {"text": "Runner on the bridge", "action": "EVENT", "event": {"world": "unova_story", "runner": "b2_sky_runner",
                                                                    "chain": _SKY_RUNNER_CHAIN, "reward": {"MOOMOO_MILK": 12}}}},
    {}, exits={"^": ("CASTELIA_CITY", [(112, y) for y in range(11, 16)])},
    rooms={"gate": SKY_GATE}, inside={"89,274": "gate"}, title="Skyarrow Bridge")
_doors(SKYARROW, SKYARROW["inside"])
for _y in range(274, 278):   # (the high walkway over the low road at the spiral's foot: two levels on one tile - a deck)
    for _x in range(112, 116):
        if SKYARROW["art"][_y][_x] == ".":
            _put_char(SKYARROW, _x, _y, "|")
SKYARROW["split"] = True


CASTELIA["rooms"]["bridge_gate"]["barred"] = [{"tiles": [[x, 11] for x in range(8, 11)], "until": {"flag_condition": "beat_unova_champion"},
                                               "look": "unseen", "lines": ["The Skyarrow Bridge is closed for its inspection."]}]
CASTELIA["gated_exits"] = dict(CASTELIA.get("gated_exits") or {}, SKYARROW_BRIDGE=["beat_unova_champion"])

# Pinwheel Forest (155, the inner forest: the file calls it "indoors"; Rumination Field 156 off its north-east) and its
# outside (154: the stretch by Nacrene, the Challenge Rock; the canvas holds Nacrene's west quarter, walled off here).
# After the title Cheren walks the forest with you (walk_partners "cheren_pinwheel"): Black 2's two tag pairs battle you both.
# Hidden Grottoes 14 (inside, by Surf) and 15 (by the Challenge Rock). Items, hidden items and trainers are the file's.
OUTSIDE.update({156: 155})
PW_TRAINERS = {7: "Twins Ally & Amy", 8: "Twins Ally & Amy", 9: ("Preschooler Jojo", 2), 10: ("Nursery Aide Ethel", 2),
               11: "Preschooler Samantha", 12: "Preschooler José", 13: "Youngster Keita", 14: "Pokemon Ranger Hillary",
               15: "Pokemon Ranger Dwayne", 16: "Veteran Sinan", 17: "Pokemon Ranger Ralph", 18: "Veteran Rosaline",
               19: "Youngster Nicholas", 20: "Pokemon Ranger Melita", 25: ("Nursery Aide Rosalyn", 2), 26: ("Nursery Aide Rosalyn", 2),
               27: "Lass Helia", 28: "Lass Helia"}
PW_CHEREN = {"text": "Cheren", "action": "EVENT", "condition": ["not:b2_pw_pair_2"], "_look": "sheet:b2_cheren.png",
             "event": {"walk_partner": "cheren_pinwheel"}}
RUMINATION = room(156, {0: _say("Pokemon Ranger in the field",
                                "Right around here, you'd hear a very sad cry. Then a bright-green Pokemon would run around like the wind.",
                                "They say it was called Virizion, a legendary Pokemon that stood up against humans to protect Pokemon "
                                "from a war between people.")}, {}, (107, 27))
RUMINATION["title"] = "Rumination Field"
PINWHEEL = route(155, {
    0: _ball("Poke Ball by the stream", "NET_BALL", "b2_pw_net_ball", name="a Net Ball"),
    1: _ball("Poke Ball in the west woods", "MAX_REVIVE", "b2_pw_max_revive", name="a Max Revive"),
    2: _ball("Poke Ball in the south woods", "ULTRA_BALL", "b2_pw_ultra_ball", name="an Ultra Ball"),
    3: _ball("Poke Ball in the north woods", "TM081", "b2_pw_tm081", name="TM081 Grass Knot"),
    4: _ball("Poke Ball by the east path", "SUN_STONE", "b2_pw_sun_stone", name="a Sun Stone"),
    5: _ball("Poke Ball in the far east", "TM168", "b2_pw_tm168", name="TM168 Solar Beam"),
    6: _ball("Poke Ball by the south path", "MAX_REPEL", "b2_pw_max_repel", name="a Max Repel"),
    22: _ball("Poke Ball in the middle", "PP_MAX", "b2_pw_pp_max", name="a PP Max"),
    23: [{"text": "Researcher in the forest", "action": "EVENT", "condition": ["habitat:PINWHEEL_FOREST"], "event": {
             "lines": ["Perfect! Your Habitat List for Pinwheel Forest is full! This is my thanks!", "You received 5 Nest Balls!"],
             "gift_item": {"NEST_BALL": 5}, "flag": "b2_pw_habitat",
             "done": ["Finding the Pokemon that can only be found in the rustling grass is really amazing!"]}},
         _say("Researcher in the forest ", "Hi, Trainer. If you have a Pokedex, could you show me your Habitat List?",
              "Tell me when you've met every Pokemon in Pinwheel Forest.", condition=["not:habitat:PINWHEEL_FOREST"])],
    24: _say("Boy in the forest", "The legendary Pokemon... Is it true it was really beyond here?"),
    29: _say("Runner in the forest", "I'm going to do a lap around Unova clockwise from Nimbasa City without healing my Pokemon!",
             "It's the Unova Spartan Marathon, and next time, I'm going to race!"),
    30: _say("Worker in the forest", "We're thinning trees to protect the forest. That's why we're having Pokemon cut some down.",
             "When there are too many trees, the whole forest gets weaker. These are cut so the whole forest will thrive."),
    31: _say("Researcher by the trees", "Ah, wouldn't it be nice if the Pokemon living in the forest liked the sunbeams through the "
             "leaves, too!")},
    {}, exits={"^": ("SKYARROW_BRIDGE", [(x, 23) for x in range(72, 76)]),
               ">": ("PINWHEEL_FOREST_OUTSIDE", [(86, y) for y in range(73, 78)])},
    trainers=PW_TRAINERS, extra_people=[(76, 26, PW_CHEREN)],   # (Cheren just inside, by the bridge gate)
    hidden={"119,36": "BUG_GEM", "49,44": "BALM_MUSHROOM", "83,55": "RARE_CANDY", "81,48": "GREEN_SHARD", "19,73": "ULTRA_BALL"},
    rooms={"field": RUMINATION, "grotto": grotto_room(14, (58, 51))},
    inside={"107,27": "field", "108,27": "field", "58,51": "grotto"}, title="Pinwheel Forest")
_doors(PINWHEEL, PINWHEEL["inside"])
PINWHEEL["split"] = True

PINWHEEL_OUT = route(154, {
    0: _ball("Poke Ball by the puddles", "PP_MAX", "b2_pwo_pp_max", name="a PP Max"),
    1: _ball("Poke Ball on the tracks", "PROTEIN", "b2_pwo_protein", name="a Protein"),
    2: _ball("Poke Ball in the south", "HP_UP", "b2_pwo_hp_up", name="an HP Up"),
    3: _ball("Poke Ball by the west fence", "NUGGET", "b2_pwo_nugget", name="a Nugget"),
    4: _ball("Poke Ball by the fence", "FULL_HEAL", "b2_pwo_full_heal", name="a Full Heal"),
    11: {"text": "Battle Girl by the rock", "action": "EVENT", "event": {
        "lines": ["Yo! Traveling Trainer! Bring a strong Pokemon to smash the Challenge Rock!"],
        "stages": [{"ready": ["party_type:FIGHTING"], "daily": True, "flag": "b2_challenge_rock",
                    "lines": ["Your Fighting-type Pokemon chipped away at the Challenge Rock!", "You found a Stardust!"],
                    "gift_item": {"STARDUST": 1}, "done": ["The Challenge Rock has been chipped down. Come back tomorrow, it grows back!"]}],
        "then": {"lines": ["Yo! Traveling Trainer! Bring a strong Fighting-type Pokemon to smash the Challenge Rock!",
                           "Come back tomorrow, the rock grows back!"]}}},
    12: _say("Woman by the path", "Forest paths were made by the Pokemon that often walk there.",
             "If you walk the paths, sometimes you can feel like a Pokemon yourself.")},
    {}, exits={"<": ("PINWHEEL_FOREST", [(8, y) for y in range(12, 16)]),
               ">": ("NACRENE_CITY", [(31, y) for y in (10, 12, 13, 14, 15)])},
    trainers={5: "Black Belt Kentaro", 6: "Battle Girl Lee", 7: "Ace Trainer Kelsey", 8: "Ace Trainer Kathrine",
              9: "School Kid Keston", 10: "School Kid Millie"},
    hidden={"21,59": "MAX_ELIXIR", "27,6": "ULTRA_BALL", "28,39": "FIGHTING_GEM"},
    rooms={"grotto": grotto_room(15, (52, 42))}, inside={"52,42": "grotto"}, title="Pinwheel Forest")
_doors(PINWHEEL_OUT, PINWHEEL_OUT["inside"])
for _box in ((32, 0, 63, 31), (38, 63, 63, 63)):   # (Nacrene's west quarter on the canvas, and a stray row of the empty one)
    _wall(PINWHEEL_OUT, *_box)
PINWHEEL_OUT["split"] = True   # (the strip behind the fence, its hidden Ultra Ball, is reached from Nacrene only)
PINWHEEL_OUT["edge_to"] = {"31,%d" % y: [1, y] for y in (10, 12, 13, 14, 15)}

# Nacrene City (16): the Museum (17; the library 18 and Lenora's office 19 behind it: Lenora gives the Cover or the Plume
# Fossil, the front desk restores any Fossil), the Center (20), Loblolly's house (21), the houses (22, 23, 24), Burgh's old
# studio (25), Cafe Warehouse (26: Wednesday's Soda Pop, Saturday's Lemonade, Sunday's Grubby Hanky -> its owner on Thursday
# -> a Fluffy Tail), the east gate (27: a Pokemon Breeder's Egg - Happiny) to Route 3.
OUTSIDE.update({17: 16, 18: -1, 19: -1, 20: 16, 21: 16, 22: 16, 23: 16, 24: 16, 25: 16, 26: 16, 27: 16})
LENORA_FOSSIL = {"text": "Lenora", "action": "EVENT", "_look": "sheet:" + str(_sheet(17, 9) or "b2_c86.png"), "event": {
    "world": "unova_story", "lines": ["Lenora: Oh! A Trainer! Welcome to the Nacrene Museum. I'm Lenora, the director.",
                                      "Lenora: We've two fine Fossils here, and I'd love one to go with someone who'll restore it.",
                                      "Lenora: Which do you prefer?"],
    "fossil_choice": {"flag": "b2_nacrene_fossil", "choices": ["COVER_FOSSIL", "PLUME_FOSSIL"], "ask": "WHICH FOSSIL?",
                      "after": ["Lenora: The front desk can restore it into a Pokemon. Fossils from Twist Mountain too!"],
                      "done": ["Lenora: Take good care of that Fossil! The front desk will restore it any time."]}}}
NACRENE_ROOMS = {
    "museum": room(17, {0: _say("Museum receptionist", "Welcome to the Nacrene Museum!"),
                        1: {"text": "Fossil restoration desk", "action": "NPC", "target": "nacrene_museum"},
                        2: _say("Hawes", "Hawes: The library is in the next room. Beyond that is the director's room.",
                                "Hawes: By the way, Lenora is a former Gym Leader!"),
                        3: _say("Scientist by the meteorite", "Perhaps there is a Pokemon that came from space along with this meteorite."),
                        4: _say("Girl in the museum", "I heard the director, Lenora, is so busy with her research on Fossils and "
                                "Pokemon bones that she took a break from being a Gym Leader."),
                        7: _say("Ranger by the bones", "The Thick Club held by Marowak... Just as Cubone wears its mother's skull, "
                                "Marowak battles with the bone of someone dear to it..."),
                        8: _say("Man in the museum", "Rarities from around the world... Museums are packed with adventure!"),
                        9: LENORA_FOSSIL},
                   {}, (36, 5), stairs={18: ("^", "ROOM:library")}),
    "library": room(18, {0: _say("Librarian", "Oh, hello! This isn't a Pokemon Gym anymore. It's a library now!"),
                         1: _say("Girl reading", "I'll read to you from my favourite book, \"The Mythology of the Sinnoh Region\":",
                                 "Long ago, when Sinnoh had just been formed, Pokemon and humans led separate lives..."),
                         2: _say("Boy in the library", "This library used to be a Pokemon Gym!")},
                    {}, None, stairs={17: ("v", "ROOM:museum"), 19: ("^", "ROOM:office")}),
    "office": room(19, {0: _say("Lenora ", "Lenora: Some problems you can't solve even if you think about them your whole life.",
                                "Lenora: Some have different answers depending on the person. Still, that's why my curiosity won't "
                                "keep quiet!")},
                   {}, None, stairs={18: ("v", "ROOM:library")}),
    "center": room(20, {0: {"text": "Pokémon Center", "action": "HEAL"}, 1: {"text": "Shop", "action": "SHOP"},
                        2: _say("Clerk ", "Specialty Poke Balls are over here!"),
                        8: _say("Hiker in the Center", "I hear the bones in the museum were found in Twist Mountain. You can find "
                                "lots of other Fossils there, too."),
                        9: _say("Lass in the Center", "The Pokemon with me now are the ones I've taken a particular shine to!"),
                        10: _say("Boy by the PC", "Phew! I just read all the articles in Help on the PC!")},
                   {}, (29, 21)),
    "loblolly": room(21, {0: _say("Loblolly", "Loblolly: Welcome to my workshop! Every piece here is made for people and Pokemon "
                                  "to enjoy together."),
                          1: _say("Lass in the workshop", "I'm thinking about becoming Loblolly's apprentice!"),
                          2: _say("Youngster in the workshop", "Loblolly's furniture is the finest around! It's like furniture "
                                  "out of a dream."),
                          3: _say("Ace Trainer in the workshop", "She said even if I'm clumsy, if I keep at it, I can make furniture!"),
                          4: _say("Gentleman in the workshop", "I'm surrounded by furniture I admire! Now THIS is a dream world!")},
                     {}, (50, 21)),
    "house_ne": room(22, {0: _say("Guitarist", "Practising is like eating every day. Unless you do it without thinking, you'll "
                                  "never be great at guitar, or with Pokemon."),
                          1: _say("School Kid", "Ditto... Everstone... Natures... What's the connection?"),
                          2: _say("Poet", "I am a poet... People dream when sleeping, but if a Pokemon dreams... Just thinking about "
                                  "it fuels my imagination.")},
                     {}, (52, 6)),
    "house_se": room(23, {0: _say("Woman with a Pokemon", "Oh my, what a lovely Trainer! Your Pokemon looks very friendly toward you.",
                                  "You and your Pokemon can become an even more wonderful team!"),
                          1: _say("Pokemon in the house", "Pwoof..."),
                          2: _say("Boy in the house", "Some Pokemon might think it's safer to live with humans than to survive in "
                                  "the harsh wilderness.")},
                     {}, (43, 18)),
    "house_sw": room(24, {3: _say("Boy by the counter", "Dire Hit? In Unova, it's called Dire Hit. Huh? No difference?")},
                     {}, (21, 18)),
    "studio": room(25, {0: _say("Artist in the studio", "Burgh used this warehouse until four years ago. When Burgh gets "
                                "artist's block, he comes back here to Nacrene City!"),
                        1: _say("Boy in the studio", "Burgh's an artist, and the Gym Leader in Castelia City. We want to be like him!")},
                   {}, (13, 21)),
    "cafe": room(26, {
        0: [{"text": "Waitress", "action": "EVENT", "condition": ["weekday:wed"], "event": {
                "lines": ["Welcome to Cafe Warehouse! It's Wednesday's special: please, have a Soda Pop!"],
                "gift_item": {"SODA_POP": 1}, "daily": True, "flag": "b2_cafe_soda",
                "done": ["Enjoy the taste of our specialty!"]}},
            {"text": "Waitress", "action": "EVENT", "condition": ["weekday:sat"], "event": {
                "lines": ["Welcome to Cafe Warehouse! It's Saturday's special: please, have a Lemonade!"],
                "gift_item": {"LEMONADE": 1}, "daily": True, "flag": "b2_cafe_lemonade",
                "done": ["Enjoy the taste of our specialty!"]}},
            _say("Waitress", "Welcome to Cafe Warehouse, a stylish cafe in a rural area!",
                 "This cafe has a special on Wednesdays and Saturdays!", condition=["not:weekday:wed", "not:weekday:sat"])],
        1: {"text": "Waitress downstairs", "action": "EVENT", "event": {
            "stages": [{"ready": ["weekday:sun"], "flag": "b2_cafe_hanky", "gift_item": {"GRUBBY_HANKY": 1},
                        "lines": ["I found a handkerchief. I think one of our regulars dropped it...",
                                  "The customer had a brown Pokemon that can use Super Fang. Could you give it back for me?",
                                  "You received the Grubby Hanky!"]},
                       {"ready": ["weekday:sun", "b2_cafe_hanky_back"], "flag": "b2_cafe_fluffy_tail",
                        "gift_item": {"FLUFFY_TAIL": 1},
                        "lines": ["You gave the handkerchief back? Thank you! Please, take this as thanks.",
                                  "You received a Fluffy Tail!"]}],
            "then": {"lines": ["Every day we get lots of different customers. Thanks again for your help!"]},
            "done": ["I think it was the customer with a brown Pokemon that can use Super Fang... They come in on Thursdays."]}},
        2: _say("Cafe Pokemon", "Yap, yap!"),
        3: _say("Woman at a table", "Some things are famous and good, but some good things aren't famous. What matters is "
                "whether you like them."),
        4: {"text": "Customer with a Watchog", "action": "EVENT", "event": {
            "stages": [{"ready": ["weekday:thu", "b2_cafe_hanky"], "flag": "b2_cafe_hanky_back",
                        "take_item": {"GRUBBY_HANKY": 1},
                        "lines": ["My handkerchief! I've been looking everywhere for it. Thank you!",
                                  "Tell the waitress I got it back, would you?"]}],
            "then": {"lines": ["I've been getting really heavy, but I just can't stop getting seconds here!"]},
            "done": ["I've been getting really heavy, but I just can't stop getting seconds here!"]}},
        5: _say("Girl at a table", "I like Nacrene's Cafe Warehouse and Striaton's restaurant, too. Each has such different flavours!"),
        6: _say("Waitress by the kitchen", "This cafe has a special on Wednesdays and Saturdays!")},
        {}, (16, 8)),
    "gate_e": room(27, {0: _say("Gate guard", "Well, how many gates do you think there are in the Unova region?"),
                        1: _say("Man in the gate", "Are you checking the electric bulletin boards? News about mass outbreaks of "
                                "Pokemon is really hot right now!"),
                        2: _say("Lass in the gate", "My friend's friend says Pokemon Eggs are sometimes found at the Day Care on Route 3!"),
                        3: {"text": "Pokemon Breeder", "action": "EVENT", "event": {
                            "lines": ["Um... Excuse me... Trainer? This Pokemon Egg was found at the Day Care. Would you raise it?",
                                      "Oh! OK! Please take good care of this Egg!"],
                            "gift_egg": 440, "flag": "b2_nacrene_egg",
                            "done": ["Walking with an Egg next to healthy Pokemon is a good thing. The Day Care on Route 3 can "
                                     "tell you more."]}}},
                   {}, (63, 22), exits_extra={321: (">", "UNOVA_ROUTE_3")}),
}
NACRENE = town(
    16, {1: _say("Accordionist", "My accordion's heavy! It weighs over 20 pounds."),
         2: _say("Girl by the cafe", "Hey, Trainer! Step inside for a moment!"),
         3: _say("Woman by the storehouses", "These old textile storehouses are being reused as studios. New ideas create new "
                 "value, don't they!"),
         4: _say("Man by the warehouse", "You see, I believed it would become popular because it was a storehouse!"),
         5: _say("Old man on the tracks", "The rail line was abandoned and the storehouses went unused... then young artists "
                 "started renting them cheaply as studios."),
         6: _say("Girl by the tracks", "What do you call a storehouse you can't find? A where-house!"),
         7: _say("Girl by the tracks ", "How many houses could a warehouse wear if a warehouse could wear houses?"),
         8: _say("Man by the cafe", "I heard there's a cafe in Castelia where Pokemon can eat! I wonder how it compares to Cafe "
                 "Warehouse!"),
         9: _say("Woman on the tracks", "Walking on abandoned railroad tracks... Everyone does it sometimes, right?"),
         10: _say("Boy in town", "I was just collecting the Pokemon I like, and before I knew it, I had six!"),
         11: _say("Artist", "The one trying to draw Smeargle's move Sketch is me!")},
    {4: ["NACRENE CITY", "A city that preserves the past, inspiring the future"]},
    {17: ("house", "museum"), 20: ("center", "center"), 21: ("house", "loblolly"), 22: ("house", "house_ne"),
     23: ("house", "house_se"), 24: ("house", "house_sw"), 25: ("house", "studio"), 26: ("house", "cafe"),
     27: ("gate", "gate_e", "UNOVA_ROUTE_3")},
    NACRENE_ROOMS,
    edges={"<": ("PINWHEEL_FOREST_OUTSIDE", [(0, y) for y in (10, 12, 13, 14, 15)])},
    hidden={"1,25": "PP_UP"}, title="Nacrene City")
NACRENE["edge_to"] = {"0,%d" % y: [30, y] for y in (10, 12, 13, 14, 15)}
for _r, _t in (("museum", "Nacrene Museum"), ("library", "Nacrene Museum Library"), ("office", "Director's Office"),
               ("center", "Pokémon Center"), ("loblolly", "Loblolly's House"), ("house_ne", "House"), ("house_se", "House"),
               ("house_sw", "House"), ("studio", "Warehouse Studio"), ("cafe", "Cafe Warehouse"), ("gate_e", "Nacrene Gate")):
    NACRENE["rooms"][_r]["title"] = _t

# Route 3 (321): from Nacrene's gate east to Striaton (its way down, 77-81 at the canvas's empty quarter: Striaton is a
# later half of 12a); the preschool (322), the Day Care (323), Wellspring Cave (324, B1F 325) up north-west; Hidden
# Grottoes 16 (the dark grass) and 17 (the pond, by Surf).
OUTSIDE.update({322: 321, 323: 321})
ROUTE_3 = route(321, {
    0: {"text": "Day-Care Man", "action": "DAYCARE"},
    9: _ball("Poke Ball by the pond", "BIG_NUGGET", "b2_r3_big_nugget", name="a Big Nugget"),
    10: _ball("Poke Ball in the south", "QUICK_BALL", "b2_r3_quick_ball", name="a Quick Ball"),
    11: _ball("Poke Ball by the cave", "FULL_RESTORE", "b2_r3_full_restore", name="a Full Restore"),
    12: _ball("Poke Ball in the west grass", "CALCIUM", "b2_r3_calcium", name="a Calcium"),
    13: _ball("Poke Ball by the south pond", "ZINC", "b2_r3_zinc", name="a Zinc"),
    14: _ball("Poke Ball by the trees", "ULTRA_BALL", "b2_r3_ultra_ball", name="an Ultra Ball"),
    15: _say("Nursery Aide by the path", "My Pokemon have been with me since I was little! They're always raring to battle!"),
    16: _say("Twin by the path", "You know how many people use Protect or Detect in Double Battles? That's the time to use Feint!"),
    17: _say("Twin by the Day Care", "Pokemon Trainer! Do you have a Pokemon Egg?",
             "The old guy next door said he didn't know when they'd find another Egg... But I really want to see one!"),
    18: _say("Kid watching the cyclists", "Go! Go! People who ride Bicycles are so cool!"),
    19: _say("Kid by the preschool", "Sometimes they let my big brother play together with Pokemon, too!"),
    25: [{"text": "School Kid with a notebook", "action": "EVENT", "condition": ["habitat:UNOVA_ROUTE_3"], "event": {
             "lines": ["I never knew there were this many Pokemon on Route 3! I'm so moved, I'll give you this!",
                       "You received 5 Dive Balls!"], "gift_item": {"DIVE_BALL": 5}, "flag": "b2_r3_habitat",
             "done": ["Pokemon Trainers sure are good at meeting Pokemon."]}},
         _say("School Kid with a notebook ", "Hey! Show me your Habitat List when Route 3's is full!",
              "The ones in the tall grass, the ones you fish for, and the ones on the water!", condition=["not:habitat:UNOVA_ROUTE_3"])]},
    {}, exits={"<": ("NACRENE_CITY", [(6, y) for y in range(54, 57)]), ">": ("STRIATON_CITY", [(x, 31) for x in range(77, 82)]),
               "n": ("WELLSPRING_CAVE", [(7, 10), (7, 11)])},
    trainers={1: "School Kid Marsha", 2: "Fisherman Bruce", 3: ("Fisherman Mack", 6), 4: ("Preschooler Buster", 2),
              5: ("Preschooler Tyrone", 2), 6: ("Preschooler Eva", 2), 7: "Nursery Aide Autumn", 8: "School Kid Edgar",
              22: ("Backers May & Mal", 2), 23: ("Backers May & Mal", 2), 24: ("Lass Shannon", 2)},
    hidden={"53,13": "RARE_CANDY", "9,38": "ULTRA_BALL", "25,14": "NUGGET"},
    rooms={"preschool": room(322, {1: _ball("Poke Ball in the preschool", "RARE_CANDY", "b2_r3_rare_candy", name="a Rare Candy"),
                                   2: _say("Preschooler", "I'm gonna be a Pokemon when I grow up!"),
                                   3: _say("Preschooler ", "Trainers are here because of Pokemon! Pokemon are here because of "
                                           "Trainers! I wonder which came first?"),
                                   4: _say("Preschool teacher", "We don't raise little ones, we help them grow. The Day-Care "
                                           "couple next door feels the same."),
                                   5: _say("Preschooler  ", "Nice guys from Striaton City gave this preschool its Pokemon!"),
                                   9: _say("Nursery Aide", "Are you aware of the Ability Flame Body?",
                                           "When a Pokemon with Flame Body is with you, Eggs hatch faster!")},
                             {}, (68, 11)),
           "daycare": room(323, {0: {"text": "Day-Care Lady", "action": "DAYCARE"},
                                 1: _say("Man in the Day Care", "Pokemon left in the Day Care learn moves as they grow! Leave them "
                                         "too long and they might forget an important move, yo!"),
                                 2: _say("Woman in the Day Care", "Pokemon don't evolve while they're kept at the Day Care!")},
                           {}, (77, 11)),
           "grotto": grotto_room(16, (56, 37)), "grotto2": grotto_room(17, (31, 31))},
    inside={"68,11": "preschool", "77,11": "daycare", "56,37": "grotto", "31,31": "grotto2"}, title="Route 3")
_doors(ROUTE_3, ROUTE_3["inside"])
_wall(ROUTE_3, 64, 32, 95, 63)   # (the canvas's empty quarter)
ROUTE_3["split"] = True
for _r, _t in (("preschool", "Preschool"), ("daycare", "Pokémon Day Care")):
    ROUTE_3["rooms"][_r]["title"] = _t

WELLSPRING = route(324, {0: _ball("Poke Ball in the cave", "ESCAPE_ROPE", "b2_ws_escape_rope", name="an Escape Rope"),
                         1: _ball("Poke Ball by the water", "MAX_REPEL", "b2_ws_max_repel", name="a Max Repel")},
                   {}, exits={"v": ("UNOVA_ROUTE_3", [(30, 5), (31, 5)]), "b": ("WELLSPRING_CAVE_B1F", [(27, 23)])},
                   trainers={2: "Hiker Zaiem", 3: "Battle Girl Maggie"}, title="Wellspring Cave")
WELLSPRING_B1 = route(325, {0: _ball("Poke Ball in the deep", "PROTECTOR", "b2_ws_protector", name="a Protector"),
                            1: _ball("Poke Ball by the spring", "MAX_REVIVE", "b2_ws_max_revive", name="a Max Revive"),
                            2: _ball("Poke Ball on the north ledge", "TM158", "b2_ws_tm158", name="TM158 Focus Blast"),
                            3: _ball("Poke Ball in the south", "TM039", "b2_ws_tm039", name="TM039 Low Sweep")},
                      {}, exits={"^": ("WELLSPRING_CAVE", [(2, 58)])},
                      trainers={4: "Battle Girl Xiao", 5: "Black Belt Edward", 6: "Black Belt Thomas", 7: ("Veteran Shaun", 6)},
                      hidden={"26,42": "CARBOS", "22,5": "MAX_REVIVE", "10,11": "ULTRA_BALL"}, title="Wellspring Cave B1F")

# ---- 12a, second half (11-25): Striaton City (6; rooms 7-15), the Dreamyard (152; its basement 153 is DREAMYARD_B1F), Route 2
# (319; Accumula's gate 320), Accumula Town (397; 398-405), Route 1 (317; the gate 318 to Route 17), Nuvema Town (389; 390-396).
# Black 2 after the title: the restaurant's brothers - one teams up with you against the other two, once a day; Latios
# (Black 2) / Latias (White 2) Lv 68 at the Dreamyard walkway's east end, its Soul Dew left behind; Accumula's fans of tiny
# and huge Pokemon (a gift a day), the piano Lady's Kricketot-then-Whismur Metronome, the first-partner quiz's Gem, the
# Ambipom / Alakazam trades; Route 2's Solid Rock Lady (a Dawn Stone); the hero's house (their mother heals you, the old
# King's Rock), Bianca's and Cheren's parents, Juniper's lab (Cedric's Super Rod). Canvas joins (each map's own grid):
# Route 3 (77-81, 31) -> Striaton (x - 64, 1); Striaton's south (48-53) -> Route 2's north, same x; Accumula's south (20-25)
# -> Route 1's north (x + 32); Route 1's south (50-55) -> Nuvema's north (x - 32).
OUTSIDE.update({7: 6, 8: 6, 9: 6, 10: -1, 11: 6, 12: -1, 13: 6, 14: -1, 15: 6,
                398: 397, 399: 397, 400: -1, 401: 397, 402: -1, 403: 397, 404: -1, 405: 397, 320: 397,
                318: 317, 390: 389, 391: -1, 392: 389, 393: -1, 394: 389, 395: -1, 396: 389})
ROUTE_3["edge_to"] = {"%d,31" % x: [x - 64, 1] for x in range(77, 82)}

_BRO = {"Cilan": 496, "Chili": 494, "Cress": 495}
_BRO_WON = {"Cilan": "Battling together with you helped me find new potential in myself. Team up with me again tomorrow!",
            "Chili": "Eeeooow! You're intense! Battling together with you got me all fired up, man! Come battle again!",
            "Cress": "If I team up with you, our onslaught is like a torrent. Let's battle together again tomorrow!"}


def _brother(label, who):
    """One of the restaurant's brothers: he teams up with you against the other two (Black 2's Multi Battle, once a day)."""
    a, b = [k for k in _BRO if k != who]
    mate = _b2(_BRO[who], sprite="trio_cilan_chili_cress.png")
    mate = {k: mate[k] for k in ("name", "class", "sprite", "team", "levels") if k in mate}
    return {"text": label, "action": "EVENT", "event": {
        "lines": ["%s: Welcome to the Striaton Restaurant! Shall we team up? %s and %s will take us on!" % (who, a, b)],
        "battle": _b2(_BRO[a], sprite="trio_cilan_chili_cress.png",
                      battle_options={"double": True, "partner": mate, "second_trainer": _b2(_BRO[b], sprite="trio_cilan_chili_cress.png")},
                      dialogue={"player_won": ["%s: %s" % (who, _BRO_WON[who])], "player_lost": ["%s: Let's try again tomorrow!" % who]}),
        "daily": True, "flag": "b2_striaton_multi",
        "done": ["%s: That was a great battle! Come back tomorrow and we'll do it again." % who]}}


STRIATON_ROOMS = {
    "restaurant": room(7, {0: _say("Show host", "You want to see the show again? There are lots of preparations to make, so come back "
                                   "tomorrow!"),
                           4: _say("Watchog", "Tch-hooog!"), 5: _say("Watchog ", "Waaatch!"),
                           6: _say("Waitress", "Welcome! This is a lively restaurant where you can enjoy a show!"),
                           7: _say("Woman at a table", "Oh? This show doesn't feature Patrat..."),
                           8: _say("Nursery Aide at a table", "Striaton's triplets make a fantastic combination! Cilan picks the "
                                   "finest leaves, Cress brings the finest water, and Chili cooks it all!"),
                           9: _brother("Cress", "Cress"), 10: _brother("Chili", "Chili"), 11: _brother("Cilan", "Cilan"),
                           12: {"text": "Waiter with water", "action": "EVENT", "event": {
                               "lines": ["Hello! I'm giving out water!", "You received a Fresh Water!"],
                               "gift_item": {"FRESH_WATER": 1}, "daily": True, "flag": "b2_striaton_water",
                               "done": ["Come back tomorrow for more water!"]}}},
                      {}, (52, 10)),
    "center": room(8, {1: {"text": "Pokémon Center", "action": "HEAL"}, 0: {"text": "Shop", "action": "SHOP"},
                       5: {"text": "TM Department", "action": "EVENT", "event": {
                           "lines": ["Welcome to the TM Department! Calm Mind and Bulk Up today."], "stock": ["TM129", "TM064"]}},
                       8: _say("Woman by the desk", "Do you know about Gracidea flowers? Since early times in Sinnoh, people "
                               "gave a bouquet of them to show their appreciation."),
                       9: _say("Man in the Center", "If I were a Gym Leader, I wouldn't have quit... I would've felt like it was a waste."),
                       10: _say("Girl by the PC", "Having a lot of Pokemon makes looking at the Pokedex or the PC Box so much fun!")},
                   {}, (45, 11)),
    "house_e": room(9, {0: _say("Woman in the house", "It must have taken a lot of resolve for Cilan, Chili and Cress to "
                                "resign as Gym Leaders and go retrain themselves."),
                        1: _say("School Kid", "Fennel left for Castelia City. What's so great about the city, anyway?"),
                        2: _say("Man in the house", "I hear some people have felt the presence of a mysterious Pokemon in the "
                                "Dreamyard lately!")},
                    {}, (53, 18), stairs={10: ("^", "ROOM:house_e_2f")}),
    "house_e_2f": room(10, {0: _ball("Poke Ball by the desk", "UP_GRADE", "b2_striaton_up_grade", name="an Up-Grade"),
                            1: _say("Woman upstairs", "Bill, Lanette, Bebe and Amanita. They're all admins of the Pokemon Storage System."),
                            2: _say("Nursery Aide upstairs", "I don't really know what it means, but the current C-Gear is version 3.0."),
                            3: _say("Herdier", "Gwoorf!")},
                       {}, None, stairs={9: ("v", "ROOM:house_e")}),
    "house_se": room(11, {0: _say("Gentleman", "Whatever your age, you can battle if you have Pokemon by your side."),
                          1: _say("Lady", "After many battles, you understand things more deeply. I know exactly what my husband "
                                  "is thinking!")},
                     {}, (53, 23), stairs={12: ("^", "ROOM:house_se_2f")}),
    "house_se_2f": room(12, {0: _say("Nursery Aide upstairs", "Does your family call you often on the Xtransceiver, or wait "
                                     "for you to call?"),
                             1: _say("Gentleman upstairs", "I like to give all my Pokemon nicknames that end with \"-ington\"!"),
                             2: _say("Man upstairs", "I plan on going abroad again for some Pokemon battling. In other regions "
                                     "you discover a lot about things you took for granted.")},
                        {}, None, stairs={11: ("v", "ROOM:house_se")}),
    "house_s": room(13, {0: _say("Youngster", "There's a model I've been a fan of for years: Elesa! You've battled her? You're "
                                 "really something!"),
                         1: _say("Woman in the house", "Eight Gym Badges?! I wonder what separates two Trainers who both have eight..."),
                         2: _say("Man in the house", "The GTS links the world from a Pokemon Center! And Driftveil City has the "
                                 "Pokemon World Tournament!"),
                         3: _say("Girl in the house", "Let's play Pokemon rock-paper-scissors! ...Waaaah! I lost!")},
                    {}, (38, 22), stairs={14: ("^", "ROOM:house_s_2f")}),
    "house_s_2f": room(14, {0: _say("Man upstairs", "I've trained only Fire-type Pokemon, 'cause they're my favourites! Covering "
                                    "their weaknesses is half the fun."),
                            1: _say("Girl upstairs", "Sometimes I pick an interesting Pokemon from my PC Box to raise. There's so "
                                    "much you never know until you raise one."),
                            2: _say("Pokemon upstairs", "Skreee!"), 3: _say("Pokemon by the bed", "Fwee lee lee...")},
                       {}, None, stairs={13: ("v", "ROOM:house_s")}),
    "school": room(15, {1: _say("Teacher", "We opened more Trainers' Schools for everyone who wants to know more about Pokemon!"),
                        2: _say("Girl in class", "Some Abilities work outside battle too. Suction Cups or Sticky Hold up front "
                                "makes fish bite more often!"),
                        3: _say("Boy in class", "The Wide Lens adds 10% accuracy. The Zoom Lens adds 20%, but only if its holder "
                                "moves after the target.")},
                   {}, (38, 10)),
}
STRIATON = town(
    6, {1: _say("Girl by the school", "When I explain to someone what I learned at school, I feel more connected to people!"),
        2: _ball("Poke Ball in the garden", "YELLOW_SHARD", "b2_striaton_yellow_shard", name="a Yellow Shard"),
        3: _ball("Poke Ball by the south path", "TIMER_BALL", "b2_striaton_timer_ball", name="a Timer Ball"),
        **{n: _say("Stunfisk" + " " * (n - 4), "Unn unnn?!", condition=["season:summer", "time:night"]) for n in range(4, 12)},
        12: _say("Gentleman in the garden", "Well, I'll be! Eight Gym Badges! They shine so brightly, it's like you're gleaming too!"),
        13: _say("Hiker by the fountain", "I never beat the Striaton Gym Leaders... But I'll get so strong, they'll want to challenge me!"),
        14: _say("Girl by the gate", "Grass-type Pokemon are weak against Fire-type moves. That's why Cilan has trouble beating Chili!"),
        15: _say("Gentleman by the path", "From the factory's busy days, many dreams still linger in the Dreamyard. A Pokemon led "
                 "there by them may be somewhere about."),
        17: _say("Woman by the trees", "TMs can be used over and over, right? I tried so many different things!"),
        18: _say("Nursery Aide", "Oh my, your Medal Box! Treasure every day, and don't pass a day the same way twice!"),
        19: _say("Woman by the houses", "The Gym is gone, but the Dreamyard still bustles with Trainers looking to improve!"),
        20: _say("Man by the pond", "The hot thing is Striaton's Stunfisk nights! A huge school gathers here on summer nights."),
        21: _say("Boy by the school", "A move of its own type gets stronger, and a Gem of that type makes it stronger still!"),
        22: _ball("Poke Ball by the west pond", "MAX_ELIXIR", "b2_striaton_max_elixir", name="a Max Elixir"),
        23: _say("Waiter outside", "This is a delicious restaurant where you can also enjoy Pokemon battles!")},
    {}, {7: ("house", "restaurant"), 8: ("center", "center"), 9: ("house", "house_e"), 11: ("house", "house_se"),
         13: ("house", "house_s"), 15: ("house", "school")},
    STRIATON_ROOMS,
    edges={"^": ("UNOVA_ROUTE_3", [(x, 0) for x in range(13, 18)]), "v": ("UNOVA_ROUTE_2", [(x, 31) for x in range(48, 54)]),
           "d": ("DREAMYARD", [(69, y) for y in range(4, 8)])},
    hidden={"18,4": "PP_UP", "10,26": "FULL_RESTORE"}, title="Striaton City")
STRIATON["edge_to"] = dict({"%d,0" % x: [x + 64, 30] for x in range(13, 18)}, **{"%d,31" % x: [x, 1] for x in range(48, 54)},
                           **{"69,%d" % y: [9, 26 + y - 4] for y in range(4, 8)})
for _r, _t in (("restaurant", "Striaton Restaurant"), ("center", "Pokémon Center"), ("house_e", "House"), ("house_e_2f", "House 2F"),
               ("house_se", "House"), ("house_se_2f", "House 2F"), ("house_s", "House"), ("house_s_2f", "House 2F"),
               ("school", "Trainers' School")):
    STRIATON["rooms"][_r]["title"] = _t

LATI = [{"text": n, "action": "BOSS", "color": "RED", "_look": "mon:%d" % pid, "condition": ["unova_version:" + v, "not:b2_dy_lati"],
         "boss": {"id": pid, "name": n, "level": 68, "victory_flag": "b2_dy_lati",
                  "lines": ["The Pokemon that kept flying past swoops down onto the walkway! %s attacks!" % n]}}
        for n, pid, v in (("Latios", 381, "BLACK_2"), ("Latias", 380, "WHITE_2"))]
_DY_B1 = {(52, 11): (25, 3), (20, 38): (4, 20), (52, 46): (25, 27)}   # (a door here -> beside its stairway down there)
DREAMYARD_MAP = route(152, {
    2: _ball("Poke Ball by the stairway", "TM270", "b2_dy_tm270", name="TM270 Dream Eater"),
    3: _ball("Poke Ball in the south-west", "ULTRA_BALL", "b2_dy_ultra_ball", name="an Ultra Ball"),
    4: _ball("Poke Ball by the east wall", "MOON_STONE", "b2_dy_moon_stone", name="a Moon Stone"),
    5: _ball("Poke Ball in the west ruins", "RARE_CANDY", "b2_dy_rare_candy", name="a Rare Candy"),
    6: _ball("Poke Ball by the furnace", "REAPER_CLOTH", "b2_dy_reaper_cloth", name="a Reaper Cloth"),
    11: dict(_ball("Something shining on the walkway", "SOUL_DEW", "b2_dy_soul_dew", name="a Soul Dew"), condition=["b2_dy_lati"])},
    {}, exits={"<": ("STRIATON_CITY", [(8, y) for y in range(26, 30)]),
               "b": ("DREAMYARD_B1F", [(x, y + k) for (x, y) in _DY_B1 for k in range(3)])},
    trainers={8: "School Kid William", 9: "School Kid Rita", 10: "Youngster Keita"},
    extra_people=[(56, 10, LATI)],
    hidden={"35,44": "PP_UP"}, title="Dreamyard")
DREAMYARD_MAP["split"] = True   # (three parts, joined through the basement)
DREAMYARD_MAP["edge_to"] = dict({"8,%d" % y: [68, 4 + y - 26] for y in range(26, 30)},
                                **{"%d,%d" % (x, y + k): list(_DY_B1[(x, y)]) for (x, y) in _DY_B1 for k in range(3)})
DREAMYARD_B1 = route(153, {
    0: _ball("Poke Ball in the north", "IRON", "b2_dy_iron", name="an Iron"),
    1: _ball("Poke Ball in the south-west", "DAWN_STONE", "b2_dy_dawn_stone", name="a Dawn Stone"),
    2: _ball("Poke Ball on the east side", "HP_UP", "b2_dy_hp_up", name="an HP Up")},
    {}, exits={"^": ("DREAMYARD", [(26, 3), (3, 20), (26, 27)])},
    trainers={3: "Scientist Athena", 4: "Scientist Franklin", 5: "Psychic Olesia", 6: "Psychic Nandor"},
    hidden={"12,3": "PSYCHIC_GEM"}, title="Dreamyard B1F")
DREAMYARD_B1["split"] = True   # (parts reached each by its own stairway from above)
DREAMYARD_B1["edge_to"] = {"26,3": [53, 12], "3,20": [19, 39], "26,27": [53, 47]}

ROUTE_2 = route(319, {
    6: _say("Youngster on the path", "You know the guy at the ledge on Route 19? He's my rival!"),
    7: _say("Youngster by the grass", "My Pokemon aren't feeling well, so I'm keeping out of the tall grass. ...Oh, you have eight "
            "Badges! I'm so embarrassed!"),
    8: _say("Lass on the path", "Battles between Trainers are serious! You can't run away in front of your beloved Pokemon!"),
    9: {"text": "Lady on the hill", "action": "EVENT", "event": {
        "world": "unova_story", "lines": ["What could be the perfect instrument for me? I want an impact as strong as a Pokemon "
                                          "with Solid Rock!"],
        "show_ability": {"ability": "SOLID_ROCK", "flag": "b2_r2_solid_rock", "gift": {"DAWN_STONE": 1},
                         "ask": ["If you have a Pokemon with Solid Rock, please show it to me!"],
                         "thanks": ["Th-that {mon}... That Ability is Solid Rock! It rocks! Hard rock?! Take this as thanks!"],
                         "done": ["What is this feeling coursing through my veins?"]}}},
    12: _ball("Poke Ball on the hill", "FULL_HEAL", "b2_r2_full_heal", name="a Full Heal"),
    13: _ball("Poke Ball in the grass", "ULTRA_BALL", "b2_r2_ultra_ball", name="an Ultra Ball"),
    14: _ball("Poke Ball behind the boulder", "CALCIUM", "b2_r2_calcium", name="a Calcium"),
    15: _ball("Poke Ball in the clearing", "CARBOS", "b2_r2_carbos", name="a Carbos"),
    16: _ball("Poke Ball on the hilltop", "REPEAT_BALL", "b2_r2_repeat_ball", name="a Repeat Ball"),
    17: _ball("Poke Ball by Veteran Oriana", "MAX_REVIVE", "b2_r2_max_revive", name="a Max Revive")},
    {}, exits={"^": ("STRIATON_CITY", [(x, 0) for x in range(48, 54)]), "v": ("ACCUMULA_TOWN", [(25, y) for y in range(39, 42)])},
    trainers={2: ("Veteran Rayne", 4), 3: ("Youngster Jimmy", 5), 4: ("Lass Henrietta", 5), 5: ("Lass Mali", 5),
              10: ("Youngster Mikey", 5), 11: ("Veteran Oriana", 4)},
    hidden={"39,18": "MAX_REVIVE", "23,11": "PP_MAX"},
    rooms={"grotto": grotto_room(18, (15, 25))}, inside={"15,25": "grotto"}, title="Route 2")
_doors(ROUTE_2, ROUTE_2["inside"])
_wall(ROUTE_2, 32, 32, 63, 63)   # (the canvas's empty quarter)
_put_char(ROUTE_2, 14, 46, "b")   # (the Strength boulder in front of the Calcium's nook; the walk data has it as wall)
ROUTE_2["edge_to"] = {"%d,0" % x: [x, 30] for x in range(48, 54)}

ACC_ROOMS = {
    "gate_w": room(320, {0: _say("Gate guard", "Good afternoon! The electric bulletin board shows mass outbreaks too. Be sure to check it!"),
                         1: _say("Woman in the gate", "I love imagining what letter will show next on the electric bulletin board!")},
                   {}, (0, 7), exits_extra={319: ("<", "UNOVA_ROUTE_2")}),
    "center": room(398, {2: {"text": "Pokémon Center", "action": "HEAL"}, 1: {"text": "Shop", "action": "SHOP"},
                         3: _say("Clerk ", "Specialty Poke Balls are over here!"),
                         8: _say("Woman by the PC", "I'm looking over my PC Boxes and remembering my journey so far..."),
                         9: _say("Lass in the Center", "Oh wow! A Pokedex! How full is your Habitat List?")},
                    {}, (28, 17)),
    "house_w": room(399, {0: _say("Woman in the house", "Which Pokemon should hold what item... There's no right answer, but I like "
                                  "thinking it over."),
                          1: [{"text": "Lass with an Ambipom", "action": "EVENT", "condition": ["not:b2_acc_trade_1"], "event": {
                                  "lines": ["My Ambipom knows Nasty Plot! Would you trade me your Excadrill for it?",
                                            "Pokemon trade! Off they go, and back they come!"],
                                  "trade": {"want": 530, "give": 424}, "flag": "b2_acc_trade_1",
                                  "fail": ["I'd love an Excadrill. Come back with one!"]}},
                              {"text": "Lass with an Alakazam", "action": "EVENT", "condition": ["b2_acc_trade_1"], "event": {
                                  "lines": ["The Excadrill I got from you has become really strong! Would you trade your "
                                            "Hippowdon for my Alakazam now?", "Pokemon trade! Off they go, and back they come!"],
                                  "trade": {"want": 450, "give": 65}, "flag": "b2_acc_trade_2",
                                  "fail": ["I'd love a Hippowdon next. Come back with one!"],
                                  "done": ["Thanks for both trades! They're doing great with me!"]}}],
                          2: _say("Boy in the house", "I'm a Pokemon Trainer now! Just like the Trainer from Nuvema I met two years ago!"),
                          3: _say("Pansage", "Paaan!"),
                          4: _say("Man in the house", "You Trainers should always keep a smile on your face! Your Pokemon can tell.")},
                     {}, (3, 20), stairs={400: ("^", "ROOM:house_w_2f")}),
    "house_w_2f": room(400, {0: _say("Woman upstairs", "When you can't find common ground, it's time for a Pokemon battle! But my "
                                     "husband might be taking it easy on me..."),
                             1: _say("Man upstairs", "Even the same kind of Pokemon each has its own Nature and strengths."),
                             2: _say("Girl upstairs", "Sometimes you fight others because they're different. Sometimes you like "
                                     "them because they're different!")},
                        {}, None, stairs={399: ("v", "ROOM:house_w")}),
    "house_n": room(401, {0: _say("Woman in the house", "Join Avenue... I wonder what it's like now. And what's playing at Pokestar Studios?"),
                          1: _say("Man in the house", "The triplets from Striaton often head over to Route 2. They're really tough!"),
                          2: _say("Kid in the house", "Guess what I know! Pokemon can only know four moves at one time!")},
                     {}, (17, 6), stairs={402: ("^", "ROOM:house_n_2f")}),
    "house_n_2f": room(402, {0: _say("Herdier", "Woo uff!"),
                             1: _say("Woman upstairs", "Your Pokedex is full of weak Pokemon, strong Pokemon, cool and cute Pokemon..."),
                             2: _say("Girl upstairs", "The moment my Lillipup evolved into Herdier, my eyes started watering..."),
                             3: {"text": "Young man upstairs", "action": "EVENT", "event": {
                                 "lines": ["Here, I found this growing out back. Take it!", "You received a BalmMushroom!"],
                                 "gift_item": {"BALM_MUSHROOM": 1}, "flag": "b2_acc_balm",
                                 "done": ["Mushrooms like that fetch a good price, you know."]}}},
                        {}, None, stairs={401: ("v", "ROOM:house_n")}),
    "house_nw": room(403, {0: _say("Man in the house", "Trainers raise Pokemon. Pokemon make Trainers strong. It's always been that way."),
                           1: _say("Woman in the house", "In good times and bad, Pokemon stay by your side. What more do you need?"),
                           2: _say("Boy in the house", "People here look up to the hero and Pokemon that founded Unova. Team Plasma "
                                   "tried to use that!"),
                           3: _say("Roggenrola", "Ro gro!")},
                      {}, (9, 6), stairs={404: ("^", "ROOM:house_nw_2f")}),
    "house_nw_2f": room(404, {0: {"text": "Man by the stairs", "action": "EVENT", "event": {
                                  "lines": ["You're on a journey? Then you'll want plenty of these!", "You received 10 Poke Balls!"],
                                  "gift_item": {"balls": 10}, "flag": "b2_acc_balls",
                                  "done": ["Catch lots of Pokemon with those!"]}},
                              1: {"text": "Girl with a Pokedex", "action": "EVENT", "event": {
                                  "world": "unova_story", "lines": ["Looking at the Pokedex is fun! Pokemon can be a lot bigger or "
                                                                    "smaller than you imagine!"],
                                  "starter_quiz": {"flag": "b2_acc_quiz"}}},
                              3: _say("Pokemon upstairs", "Skree skree!")},
                         {}, None, stairs={403: ("v", "ROOM:house_nw")}),
    "music": room(405, {0: {"text": "Lady at the piano", "action": "EVENT", "event": {
                            "lines": ["Playing the piano isn't much fun lately... Maybe I need to hear a cry with a wonderful melody."],
                            "stages": [{"ready": ["party_has:401"], "flag": "b2_acc_kricketot",
                                        "lines": ["Oh, that Kricketot's cry! My mood is lifting a little... Is there another cry "
                                                  "like an instrument?"]},
                                       {"ready": ["b2_acc_kricketot", "party_has:293"], "flag": "b2_acc_metronome",
                                        "gift_item": {"METRONOME": 1},
                                        "lines": ["Whismur's cry! That's it! I'm out of my slump! Please, take this!",
                                                  "You received a Metronome!"]}],
                            "then": {"lines": ["Shall I play a song I like for you? ...A cry like an instrument would help "
                                               "my imagination: a Kricketot, then a Whismur, perhaps?"]}}},
                        1: _say("Drummer", "My! Heart! As long as my heart beats! I will keep! On! Drumming!!"),
                        2: _say("Pokemon by the drums", "Chip kwip!")},
                   {}, (26, 8)),
}
ACCUMULA = town(
    397, {0: {"text": "Youngster on the lower level", "action": "EVENT", "event": {
              "world": "unova_story", "lines": ["I like little tiny things. Pokemon 8 inches (20 cm) tall or less are the most "
                                                "interesting!"],
              "show_size": {"max": 0.2, "flag": "b2_acc_tiny", "gift": {"POKE_DOLL": 1},
                            "ask": ["Will you show me a tiny Pokemon?"],
                            "thanks": ["Wow! {mon} is so tiny! I wonder what the world looks like to it! Here, thanks!"],
                            "done": ["Thanks for showing me a tiny Pokemon! Show me one again tomorrow!"]}}},
          6: {"text": "Lass at the top of the stairs", "action": "EVENT", "event": {
              "world": "unova_story", "lines": ["I love high places and really big things! Pokemon over 17 feet (5.2 m) tall!"],
              "show_size": {"min": 5.2, "flag": "b2_acc_huge", "gift": {"FLUFFY_TAIL": 1},
                            "ask": ["C'mon! If you have a big Pokemon, show it to me!"],
                            "thanks": ["Wow! {mon} is sooooo big! Riding on top of it would be so much fun! Here, thanks!"],
                            "done": ["Big thanks for showing me a big Pokemon! Show me one tomorrow, too!"]}}},
          1: _say("Woman in town", "You and your Pokemon somehow resemble one another! That comes from all your time together."),
          2: _say("Man on the hill", "Do you like Pokemon? Yes, you have Pokemon with you, so I'm sure you do!"),
          3: _say("Girl with an Audino", "See my Audino? She popped out of the swaying tall grass just to meet me!"),
          4: _say("Audino", "Di chee!"),
          5: _say("Lady on the hill", "Now, I wonder who was the first person in the world to get along with Pokemon..."),
          9: _say("Lady by the steps", "My cute little Foongus looks just like a Poke Ball!")},
    {}, {398: ("center", "center"), 399: ("house", "house_w"), 401: ("house", "house_n"), 403: ("house", "house_nw"),
         405: ("house", "music"), 320: ("gate", "gate_w", "UNOVA_ROUTE_2")},
    ACC_ROOMS, edges={"v": ("UNOVA_ROUTE_1", [(x, 31) for x in range(20, 26)])},
    hidden={"8,20": "MAX_REPEL"}, title="Accumula Town")
ACCUMULA["edge_to"] = {"%d,31" % x: [x + 32, 1] for x in range(20, 26)}
for _r, _t in (("gate_w", "Accumula Gate"), ("center", "Pokémon Center"), ("house_w", "House"), ("house_w_2f", "House 2F"),
               ("house_n", "House"), ("house_n_2f", "House 2F"), ("house_nw", "House"), ("house_nw_2f", "House 2F"),
               ("music", "House")):
    ACCUMULA["rooms"][_r]["title"] = _t

R1_GATE = room(318, {0: _say("Gate guard", "This electric bulletin board has been pitch black for a really long time."),
                     1: _say("Backpacker in the gate", "One thing I learned on my travels: home is a really nice place, too!"),
                     2: _say("Ace Trainer in the gate", "My Pokemon just love to battle! I'm worn out... so I'm resting here.")},
               {}, (6, 75), exits_extra={423: ("<", "UNOVA_ROUTE_17")})
R1_GATE["title"] = "Route Gate"
ROUTE_1 = route(317, {
    6: _ball("Poke Ball on the south side", "PRISM_SCALE", "b2_r1_prism_scale", name="a Prism Scale"),
    7: _ball("Poke Ball across the water", "FULL_RESTORE", "b2_r1_full_restore", name="a Full Restore"),
    8: _say("Man by the grass", "Two years ago, a Trainer from Nuvema saved Unova from Team Plasma! I'm the one who told them wild "
            "Pokemon hide in the tall grass."),
    9: _say("Fisherman", "I'd like to land all of the Pokemon beyond here, too!"),
    10: {"text": "Girl in the grass", "action": "EVENT", "event": {
        "lines": ["Here! A Potion, for your journey!", "You received a Potion!"], "gift_item": {"POTION": 1}, "flag": "b2_r1_potion",
        "done": ["Wild Pokemon hide in the tall grass. Be careful!"]}}},
    {}, exits={"^": ("ACCUMULA_TOWN", [(x, 0) for x in range(52, 58)]), "v": ("NUVEMA_TOWN", [(x, 63) for x in range(50, 56)])},
    trainers={0: ("Backpacker Jill", 4), 1: ("Backpacker Shane", 4), 2: "Pokemon Ranger Audra", 3: "Pokemon Ranger Rick",
              4: "Ace Trainer Sean", 5: "Ace Trainer Cheyenne"},
    hidden={"57,30": "ULTRA_BALL", "18,69": "PROTEIN"},
    rooms={"gate": R1_GATE}, inside={"6,75": "gate", "6,76": "gate", "6,77": "gate"}, title="Route 1")
_doors(ROUTE_1, ROUTE_1["inside"])
for _box in ((0, 0, 31, 31), (32, 64, 63, 95)):   # (an empty quarter; Nuvema's own on the canvas)
    _wall(ROUTE_1, *_box)
ROUTE_1["edge_to"] = dict({"%d,0" % x: [x - 32, 30] for x in range(52, 58)}, **{"%d,63" % x: [x - 32, 1] for x in range(50, 56)})

NUV_ROOMS = {
    "hero": room(390, {0: {"text": "Mother of the hero", "action": "HEAL"}}, {}, (14, 12), stairs={391: ("^", "ROOM:hero_2f")}),
    "hero_2f": room(391, {5: _ball("Old King's Rock by the bed", "KINGS_ROCK", "b2_nuvema_kings_rock", name="an old King's Rock")},
                    {}, None, stairs={390: ("v", "ROOM:hero")}),
    "bianca": room(392, {0: _say("Bianca's Mom", "Bianca's Mom: Oh! So you also have a Pokedex from Professor Juniper! That daughter "
                                 "of mine looks at hers every chance she gets!"),
                         1: _say("Bianca's Dad", "Bianca's Dad: So you're on a Pokemon journey too! I'm sure your parents miss you, "
                                 "but they're proud.")},
                    {}, (8, 21), stairs={393: ("^", "ROOM:bianca_2f")}),
    "bianca_2f": room(393, {}, {}, None, stairs={392: ("v", "ROOM:bianca")}),
    "cheren": room(394, {0: _say("Cheren's Mom", "Cheren's Mom: Oh my... You have a Pokedex too! Everyone grows up like this now, "
                                 "don't they?"),
                         1: {"text": "Cheren's Dad", "action": "EVENT", "event": {
                             "lines": ["Cheren's Dad: You were my son's first Gym challenger? Thank you! Here, a little gift.",
                                       "You received a Berry Juice!"],
                             "gift_item": {"BERRY_JUICE": 1}, "flag": "b2_nuvema_berry_juice",
                             "done": ["Cheren's Dad: That boy of mine, a Gym Leader! Imagine that."]}}},
                    {}, (19, 21), stairs={395: ("^", "ROOM:cheren_2f")}),
    "cheren_2f": room(395, {}, {}, None, stairs={394: ("v", "ROOM:cheren")}),
    "lab": room(396, {0: {"text": "Cedric Juniper", "action": "EVENT", "event": {
                          "lines": ["Cedric: Hey, {player_name}! Oh, that's right! I completely forgot to give this to you in "
                                    "Aspertia! Here, this is the Super Rod!", "You received the Super Rod!"],
                          "gift_item": {"SUPER_ROD": 1}, "flag": "b2_nuvema_super_rod",
                          "done": ["Cedric: I made the Habitat List so people would know how many Pokemon live in each place!"]}},
                      1: {"text": "Professor Juniper", "action": "EVENT", "event": {   # (12c: the Memory Link, Black 2's own hook)
                          "lines": ["Professor Juniper: Why, hello! Thanks for coming clear out to Nuvema!",
                                    "Professor Juniper: Have you heard of the Memory Link? It lets your C-Gear remember Unova as it "
                                    "was two years ago, the year it all began. Shall I connect it for you?",
                                    "Your C-Gear hums... Unova, two years ago, unfolds around you!"],
                          "flag": "unova_past", "travel": "PAST_NUVEMA_TOWN", "land": ["lab", 6, 12]}},
                      2: _say("Pokemon in the lab", "Skreet! Skreet!"), 3: _say("Pokemon by the desk", "Pfoooh!")},
                 {}, (9, 4)),
}
NUVEMA = town(
    389, {0: _say("Woman in town", "Do you think traveling with Pokemon changes people? Thinking about many things makes a difference!"),
          1: _say("Girl in town", "On my next birthday, Professor Juniper is giving me a Pokemon! Maybe I'll be a professor, or a Champion!"),
          2: _say("Man in town", "The power of science is amazing! Trades and battles, all in the blink of an eye!")},
    {}, {390: ("home", "hero"), 392: ("house", "bianca"), 394: ("house", "cheren"), 396: ("house", "lab")},
    NUV_ROOMS, edges={"^": ("UNOVA_ROUTE_1", [(x, 0) for x in range(18, 24)])},
    hidden={"9,14": "ZINC"}, title="Nuvema Town")
NUVEMA["edge_to"] = {"%d,0" % x: [x + 32, 62] for x in range(18, 24)}
for _r, _t in (("hero", "House"), ("hero_2f", "House 2F"), ("bianca", "Bianca's House"), ("bianca_2f", "Bianca's House 2F"),
               ("cheren", "Cheren's House"), ("cheren_2f", "Cheren's House 2F"), ("lab", "Juniper Pokémon Lab")):
    NUVEMA["rooms"][_r]["title"] = _t


# ======================================================================================================== batch 12c (11-25)
# Unova two years ago (questions/UNOVA.md 19, 20): Pokemon White's own maps (unova_geo_w1.json, the tools' --white: same zone
# numbers as Black 2's, so the builder swaps GEO / OUTSIDE while it builds a past place). You visit as yourself, with your own
# team (Jordan 11-25). The Memory Link: today's Juniper connects it; the past's Juniper (and, as the past grows, any Center
# there) brings you back. Areas are "PAST_<area>" (era "past": Fly keeps the two eras apart - fly_map.fly_ok).
# Part 2: Nuvema the day Bianca and Cheren set out (White's 389; 390 the hero's house and 391 its upstairs, 392 / 393
# Bianca's, 394 / 395 Cheren's, 396 the lab).
GEO_W1 = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "unova_geo_w1.json"), encoding="utf-8"))
OUTSIDE_W1 = {390: 389, 391: -1, 392: 389, 393: -1, 394: 389, 395: -1, 396: 389}


_TEAMS_W1 = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "unova_teams_w1.json"), encoding="utf-8"))


def _w1(tid, **over):
    """A battle from Pokemon White's own trainer table (unova_trainers.py --white writes unova_teams_w1.json)."""
    t = {k: v for k, v in _TEAMS_W1[str(tid)].items() if k != "b2_id"}
    t.update(over)
    return t


# ---- 12c, part 24 (11-29): Black and White's story battles two years ago (Jordan: "BW story scenes", the past). Cheren
# and Bianca battle you along the way with White's own teams (unova_teams_w1.json); each picks by your first partner as
# BW does - Cheren the one strong against it, Bianca the one weak to it - and White's ids come in that order: a list
# (Snivy's, Tepig's, Oshawott's player). N's teams are White's too. Sheets: Cheren w1_c7, Bianca w1_c134, N w1_c103.
RIVAL_SHEET = {"Cheren": "sheet:w1_c7.png", "Bianca": "sheet:w1_c134.png", "N": "sheet:w1_c103.png"}


def _story_battle(who, ids, flag, intro, won, cond=(), after=None, label=None, daily=None):
    """A story battle two years ago: [one variant per starter (ids: Snivy's, Tepig's, Oshawott's player; one id = everyone),
    a default, then `after` once it's won]. daily: [lines once today's is won] - a rematch once a day by the real clock
    (the event's "daily" flag: Cheren on Victory Road, Bianca in Nuvema after the Hall of Fame)."""
    ids = list(ids) if isinstance(ids, (list, tuple)) else [ids] * 3
    label = label or who
    look = RIVAL_SHEET.get(who)

    def one(tid, condition):
        ev = {"lines": list(intro), "flag": flag,
              "battle": _w1(tid, name=who, sprite=who.lower() + ".png", dialogue={"player_won": list(won)})}
        if daily:
            ev.update(daily=True, done=list(daily))
        return {"text": label, "action": "EVENT", "_look": look,
                "condition": condition + list(cond) + ([] if daily else ["not:" + flag]), "event": ev}
    starters = (495, 498, 501)
    out = [one(t, ["world:unova_story:starter:%d" % s]) for t, s in zip(ids, starters)]
    out.append(one(ids[0], ["not:world:unova_story:starter:%d" % s for s in starters]))
    if after:
        out.append(_say(label + " ", *after, condition=[flag], _look=look))
    return out


# ---- 12c, part 31 (11-29): BW's post-game Sage hunt. After the Hall of Fame, Looker (in Mom's clothes - "I still wear my
# disguise!") asks you to find the six Sages hiding around Unova and gives a Super Rod (Nuvema, your house: White's 390
# n3, text 429). Each Sage talks (their own zone's text), gives a TM Ghetsis gave them, and goes with Looker: Gorm in the
# Dreamyard (TM75 Swords Dance, our TM088), Zinzolin in Cold Storage's container (TM01 Hone Claws, TM289), Bronius in
# Chargestone B2F (TM69 Rock Polish, TM282), Giallo on Route 14 (TM08 Bulk Up, TM064), Ryoku in Relic Castle (TM04 Calm
# Mind, TM129 - BW's is the deep chamber 181: on B1F till the deeper floors are built), Rood on Route 18 (TM32 Double Team,
# TM275). Once all six are found, Looker has news of N and a dragon.
SAGE_FLAGS = ["w1_sage_gorm", "w1_sage_zinzolin", "w1_sage_bronius", "w1_sage_giallo", "w1_sage_ryoku", "w1_rood_tm"]
LOOKER_OFF = "Looker: Accept my thanks! The rest of the Seven Sages are still at large - their thoughts, their hopes, these I " \
             "must know! Until we meet again!"


def _sage(name, code, lines, ask, answer, tm, flag):
    """A Sage two years ago, after Looker's ask: their lines, a TM, then Looker takes them along."""
    return {"text": name, "action": "EVENT", "_look": "sheet:w1_c%d.png" % code, "condition": ["w1_looker_met", "not:" + flag],
            "event": {"lines": list(lines) + ["Looker: " + ask, "%s: %s" % (name, answer), LOOKER_OFF,
                                              "Looker went off with %s." % name],
                      "gift_item": {tm: 1}, "flag": flag}}


def _past(build):
    """build() with Pokemon White's layout and doors in place of Black 2's (the helpers read the module's GEO / OUTSIDE)."""
    global GEO, OUTSIDE, _OBJ_TAG
    keep = GEO, OUTSIDE, _OBJ_TAG
    GEO, OUTSIDE, _OBJ_TAG = GEO_W1, OUTSIDE_W1, "w1"
    try:
        return build()
    finally:
        GEO, OUTSIDE, _OBJ_TAG = keep


PAST_BACK = {"text": "Professor Juniper", "action": "EVENT", "event": {
    "lines": ["Professor Juniper: Why, hello! Our new Trainers are just setting out today. Two years from now... well, you'd "
              "know better than me!", "Professor Juniper: Whenever you're ready, I'll send you back to your own time.",
              "Your C-Gear hums... You're back in Nuvema, today!"],
    "travel": "NUVEMA_TOWN", "land": ["lab", 6, 12]}}


def _past_nuvema():
    rooms = {
        "hero": room(390, {0: _say("Mother", "Mom: My child's off on a Pokemon journey today too! I wonder where they'll go, "
                                   "and what kind of Pokemon they'll meet."),
                           3: [{"text": "Looker", "action": "EVENT", "_look": "sheet:w1_c147.png",   # (part 31: the Sage hunt)
                                "condition": ["past_hall_of_fame", "not:w1_looker_met"], "event": {"lines": [
                                    "\"Mom\": Oh! I still wear my disguise! Pardon! Let me introduce myself.",
                                    "I am a globe-trotting elite of the International Police. My code name... it is Looker!",
                                    "Looker: Thanks to the Gym Leaders and to you, Team Plasma's castle has fallen, and its members "
                                    "have gone their separate ways.",
                                    "Looker: But the ones known as the Seven Sages - still they hide in the Unova region.",
                                    "Looker: Alder, the Champion of renown, recommended you. Travel Unova and search it up and down "
                                    "for the Seven Sages!",
                                    "Looker: Excellent! I thank you! Permit me to give this into your hands!",
                                    "{player_name} received a Super Rod!",
                                    "Mom: ...What does a Super Rod have to do with looking for those people?",
                                    "Looker: What a magnificent question! I admire it. Absolutely nothing!"],
                                    "gift_item": {"SUPER_ROD": 1}, "flag": "w1_looker_met"}},
                               {"text": "Looker ", "action": "EVENT", "_look": "sheet:w1_c147.png",
                                "condition": ["w1_looker_met", "not:w1_sages_news"] + SAGE_FLAGS, "event": {"lines": [
                                    "Looker: All six Sages found! A thousand thanks!",
                                    "Looker: And on a topic I must speak to you: someone far from here has seen a person like N... "
                                    "and a dragon Pokemon. I go to verify it. We will meet again one day!"],
                                    "flag": "w1_sages_news"}},   # (the Journal's w1_s_sages ends on it, 11-29)
                               # (as BW, Looker leaves once he's asked - he turns up at each Sage - and is back for the
                               #  news once all six are found: one option at a time, or the game offers a menu)
                               ]}, {}, (14, 12), stairs={391: ("^", "ROOM:hero_2f")}),
        "hero_2f": room(391, {   # (BW's first battles, in your room: Bianca, then Cheren - Lv 5)
            0: [_say("Cheren", "Cheren: Would you get a move on and open the gift box already? The Pokemon are just as excited "
                     "to meet us!", condition=["not:w1_nuv_bianca"], _look=RIVAL_SHEET["Cheren"])] +
               _story_battle("Cheren", (53, 54, 55), "w1_nuv_cheren",
                             ["Cheren: ...Fine. Since Bianca insists. I'll show you what a real battle looks like."],
                             ["Cheren: I see... So that's a Pokemon battle. I need to learn more."],
                             cond=["w1_nuv_bianca"], after=["Cheren: Let's go to Professor Juniper's lab and thank her."])},
                        {}, None, stairs={390: ("v", "ROOM:hero")},
                        extra_people=[(8, 3, _story_battle("Bianca", (59, 60, 61), "w1_nuv_bianca",
                             ["Bianca: Hey! Since we have our Pokemon, let's have a battle! ...Cheren won't? Then you and me!"],
                             ["Bianca: Aww... I lost. But our Pokemon did their best!"],
                             after=["Bianca: Our Pokemon battled so hard... Look at your room, though. Ehehe... sorry!"]))]),   # (White's spot for her, 9,2, is wall on its grid)
        "bianca": room(392, {0: _say("Bianca's Dad", "Bianca's Dad: Even if there are many things you want to do, you're only one "
                                     "person. It's frustrating, isn't it?"),
                             1: _say("Bianca's Mom", "Bianca's Mom: Choosing one thing means giving up something else. Of course "
                                     "it's hard to decide.")},
                       {}, (8, 21), stairs={393: ("^", "ROOM:bianca_2f")}),
        "bianca_2f": room(393, {}, {}, None, stairs={392: ("v", "ROOM:bianca")}),
        "cheren": room(394, {0: _say("Cheren's Dad", "Cheren's Dad: Traveling is great! Wherever you go, you learn something new "
                                     "and grow up a little."),
                             1: _say("Cheren's Mom", "Cheren's Mom: That Cheren. I'm sure he's at the laboratory. He's so... "
                                     "conscientious.")},
                       {}, (19, 21), stairs={395: ("^", "ROOM:cheren_2f")}),
        "cheren_2f": room(395, {}, {}, None, stairs={394: ("v", "ROOM:cheren")}),
        "lab": room(396, {0: PAST_BACK,
                          1: _say("Bianca ", "Bianca: For some reason, my heart is pounding! What are we going to do first?"),
                          2: _say("Cheren ", "Cheren: Finally, I can become a Pokemon Trainer. I'll have real battles and get "
                                  "stronger. Wait and see!"),
                          4: _say("Pokemon in the lab", "Skreet! Skreet!")},
                    {}, (9, 4)),
    }
    m = town(389, {3: _story_battle("Bianca", (594, 595, 596), "w1_nuv_bianca_post",   # (part 27: BW's weekend battle - n3)
                                    ["Bianca: {player_name}! Welcome home! I've been training the whole time. Battle me!"],
                                    ["Bianca: Hehe... I lost. But I'm happy! Come back next weekend, okay?"],
                                    cond=["past_hall_of_fame", "weekday:sat,sun"],
                                    daily=["Bianca: One battle a day! Come back again, okay?"]),
                   0: _say("Man in town", "The power of science is amazing! Now you can use infrared to do all sorts of things "
                           "in the blink of an eye!"),
                   1: _say("Woman in town", "Do you think traveling with Pokemon changes people?"),
                   2: _say("Girl in town", "I've heard there are lots of Pokemon and people out in the world. Their stories get me "
                           "so excited!")},
             {}, {390: ("home", "hero"), 392: ("house", "bianca"), 394: ("house", "cheren"), 396: ("house", "lab")},
             rooms, title="Nuvema Town (two years ago)")
    for r, t in (("hero", "House"), ("hero_2f", "House 2F"), ("bianca", "Bianca's House"), ("bianca_2f", "Bianca's House 2F"),
                 ("cheren", "Cheren's House"), ("cheren_2f", "Cheren's House 2F"), ("lab", "Juniper Pok\u00e9mon Lab")):
        m["rooms"][r]["title"] = t
    return m


PAST_NUVEMA = _past(_past_nuvema)
PAST_NUVEMA["landings"] = [[9, 5]]   # (in and out by the Memory Link, in the lab: Route 1 two years ago is a later part)

# ---- 12c, part 3 (11-25): two years ago from Nuvema to Striaton, on White's maps (their grids are Black 2's own except
# Striaton's Gym, so 12a's joins carry over): Route 1 (317; its gate 318 - the far side "nothing of interest", shut), Accumula
# (397; 398-405, its gate 320), Route 2 (319), Striaton (6; 7 the Gym - the brothers' restaurant two years on - 8 the
# Center, 9 / 10 Fennel's, 11-14 houses, 15 the Trainers' School), the Dreamyard (152; 153 its basement). BW's own people,
# items, hidden items, trainers and wild tables (unova_trainers / unova_wild --white). The Gym: the three curtains open by
# their switches; the brother whose type beats your first partner battles you - Black 2's team for him (Jordan 11-25: Black
# 2's data where it has it) - and the Trio Badge is a keepsake (flag past_badge_trio). Each past Center has someone with a
# C-Gear who sends you back to today. Left for later parts: BW's story scenes (Team Plasma's speech in Accumula, N, Cheren and
# Bianca's battles, Fennel's Dream Mist and the Munna).
OUTSIDE_W1.update({318: 317, 320: 397, 398: 397, 399: 397, 400: -1, 401: 397, 402: -1, 403: 397, 404: -1, 405: 397,
                   7: 6, 8: 6, 9: 6, 10: -1, 11: 6, 12: -1, 13: 6, 14: -1, 15: 6})
PAST_HOME = {"text": "Trainer with a C-Gear", "action": "EVENT", "event": {
    "lines": ["Your C-Gear's Memory Link is still connected. Go back to your own time?",
              "Your C-Gear hums... You're back in Nuvema, today!"], "travel": "NUVEMA_TOWN", "land": ["lab", 6, 12]}}


def _pball(label, item, flag, name):
    return _ball(label, item, "w1_" + flag, name=name)


def _past_center(z, out_door, nurse, extra):
    return room(z, {nurse: {"text": "Pokémon Center", "action": "HEAL"}, **extra}, {}, out_door, extra_people=[(2, 13, PAST_HOME)])


def _past_west():
    out = {}
    out["route1"] = route(317, {
        1: _say("Man by the grass", "Wild Pokemon hide in the tall grass. Walk in it when you want to battle or catch them!"),
        8: _pball("Poke Ball across the water", "MAX_ETHER", "r1_max_ether", "a Max Ether"),
        9: _pball("Poke Ball on the south side", "PEARL", "r1_pearl", "a Pearl")},
        {}, exits={"^": ("PAST_ACCUMULA_TOWN", [(x, 0) for x in range(52, 58)]), "v": ("PAST_NUVEMA_TOWN", [(x, 63) for x in range(50, 56)])},
        trainers={5: "Pokemon Ranger Brenda", 6: "Fisherman Sean", 7: "Pokemon Ranger Claude"},
        hidden={"24,84": "BIG_MUSHROOM"},
        rooms={"gate": room(318, {0: _say("Gate guard", "There's nothing of interest beyond here, and the bulletin board's gone "
                                          "pitch black. Kind of refreshing, isn't it?"),
                                  1: _say("Backpacker in the gate", "Wasting money is bad, but wasting time is worse! Some things "
                                          "can only be done now!")}, {}, (6, 75))},
        inside={"6,75": "gate", "6,76": "gate", "6,77": "gate"}, title="Route 1 (two years ago)")
    _doors(out["route1"], out["route1"]["inside"])
    for box in ((0, 0, 31, 31), (32, 64, 63, 95)):
        _wall(out["route1"], *box)
    out["route1"]["edge_to"] = dict({"%d,0" % x: [x - 32, 30] for x in range(52, 58)}, **{"%d,63" % x: [x - 32, 1] for x in range(50, 56)})
    out["route1"]["rooms"]["gate"]["title"] = "Route Gate"

    acc_rooms = {
        "gate_w": room(320, {0: _say("Woman in the gate", "Watching the bulletin board change is so soothing!"),
                             1: _say("Gate guard", "Good afternoon, Trainer! This is a gate for travelers!")},
                       {}, (0, 7), exits_extra={319: ("<", "PAST_UNOVA_ROUTE_2")}),
        "center": _past_center(398, (28, 17), 5, {1: {"text": "Shop", "action": "SHOP"},
                                               3: _say("Woman by the PC", "Be sure to save before you take a break!")}),
        "house_w": room(399, {0: _say("Woman in the house", "When your Pokemon's HP goes down, take them to a Pokemon Center."),
                              1: _say("Lady in the house", "How many Poke Balls do you have? Buy some at a Pokemon Center's shop!"),
                              2: _say("Kid in the house", "Oh! Your Pokemon! You're so lucky. I want to be a Trainer too!")},
                        {}, (3, 20), stairs={400: ("^", "ROOM:house_w_2f")}),
        "house_w_2f": room(400, {0: _say("Woman upstairs", "Different ideas cause disputes... different ideas expand the world... "
                                         "I guess they're both right."),
                                 1: _say("Man upstairs", "We've just gotten married. Men and women are so different, aren't they?")},
                           {}, None, stairs={399: ("v", "ROOM:house_w")}),
        "house_n": room(401, {0: _say("Woman in the house", "On Route 2, many Trainers train their Pokemon by battling!"),
                              1: _say("Girl in the house", "Guess what I know! Pokemon can remember up to four moves at a time!")},
                        {}, (17, 6), stairs={402: ("^", "ROOM:house_n_2f")}),
        "house_n_2f": room(402, {0: _say("Woman upstairs", "Weak Pokemon, strong Pokemon, cool and cute Pokemon... so many to meet!"),
                                 1: _say("Man upstairs", "Wow, that Bag stores anything! Why not carry lots of Potions?")},
                           {}, None, stairs={401: ("v", "ROOM:house_n")}),
        "house_nw": room(403, {0: _say("Woman in the house", "Get strong and you move forward. Move forward and you get stronger!"),
                               2: _say("Man in the house", "Pokemon will be strong if you train them. Love is what's important!")},
                         {}, (9, 6), stairs={404: ("^", "ROOM:house_nw_2f")}),
        "house_nw_2f": room(404, {0: _say("Pokemon upstairs", "Skree skree!")}, {}, None, stairs={403: ("v", "ROOM:house_nw")}),
        "music": room(405, {0: _say("Lady at the piano", "Shall I play my favourite tune? Hee hee! Please listen."),
                            2: _say("Drummer", "My! Heart! As long as my heart beats! I will keep! On! Drumming!!"),
                            1: _say("Pokemon by the drums", "Chip kwip!")}, {}, (26, 8)),
    }
    acc = town(397, {0: _say("Man on the hill", "Beautiful scenery and relaxing sounds... I sure do love this place."),
                     1: _say("Woman in town", "What's this? You and your Pokemon somehow resemble each other!"),
                     2: _say("Lady in town", "Pokemon do everything they can for people, and people treat them with love."),
                     3: _say("Gentleman in town", "Let me give you the benefit of my experience: you can take six Pokemon with you!"),
                     28: _say("Girl by the grass", "Some wild Pokemon jump out and attack... but you can make friends with them!"),
                     11: _story_battle("N", 64, "w1_acc_n",
                                       ["N: Your Pokemon... It just said something. ...They're saying they want to be free. "
                                        "My name is N. Show me - let me hear your Pokemon's voice!"],
                                       ["N: ...I've never heard a Pokemon say such things. As long as Pokemon are kept in Poke "
                                        "Balls, they'll never be perfect beings. I have to change the world."])},
               {}, {398: ("center", "center"), 399: ("house", "house_w"), 401: ("house", "house_n"), 403: ("house", "house_nw"),
                    405: ("house", "music"), 320: ("gate", "gate_w", "PAST_UNOVA_ROUTE_2")},
               acc_rooms, edges={"v": ("PAST_UNOVA_ROUTE_1", [(x, 31) for x in range(20, 26)])}, title="Accumula Town (two years ago)")
    acc["edge_to"] = {"%d,31" % x: [x + 32, 1] for x in range(20, 26)}
    for r, t in (("gate_w", "Accumula Gate"), ("center", "Pokémon Center"), ("house_w", "House"), ("house_w_2f", "House 2F"),
                 ("house_n", "House"), ("house_n_2f", "House 2F"), ("house_nw", "House"), ("house_nw_2f", "House 2F"), ("music", "House")):
        acc["rooms"][r]["title"] = t
    out["accumula"] = acc

    r2 = route(319, {0: _say("Youngster on the road", "When your Pokemon are worn out, walk on the road! Wild Pokemon only "
                             "appear in the tall grass!"),
                     1: _say("Lass on the road", "Battles between Trainers are serious affairs you can't run from!"),
                     6: _pball("Poke Ball by the trees", "SUPER_POTION", "r2_super_potion", "a Super Potion"),
                     7: _pball("Poke Ball in the grass", "balls", "r2_poke_ball", "a Poke Ball"),
                     8: _pball("Poke Ball behind the boulder", "RARE_CANDY", "r2_rare_candy", "a Rare Candy"),
                     9: _pball("Poke Ball by the path", "POTION", "r2_potion", "a Potion"),
                     12: _pball("Poke Ball on the hill", "GREAT_BALL", "r2_great_ball", "a Great Ball"),
                     13: _pball("Poke Ball by the gate", "POTION", "r2_potion_2", "a Potion")},
               {}, exits={"^": ("PAST_STRIATON_CITY", [(x, 0) for x in range(48, 54)]), "v": ("PAST_ACCUMULA_TOWN", [(25, y) for y in range(39, 42)])},
               trainers={3: ("Youngster Jimmy", 1), 4: ("Lass Mali", 1), 5: ("Youngster Roland", 1)}, title="Route 2 (two years ago)",
               extra_people=[(49, 4, _story_battle("Bianca", (498, 499, 500), "w1_r2_bianca",
                                                   ["Bianca: Wait for meee! I caught a Pokemon! Let's battle, okay?"],
                                                   ["Bianca: Aww, I lost again! You and your Pokemon are so in sync!"]))])
    _wall(r2, 32, 32, 63, 63)
    _put_char(r2, 14, 46, "b")
    r2["edge_to"] = {"%d,0" % x: [x, 30] for x in range(48, 54)}
    out["route2"] = r2

    curtains = {16: "w1_gym_curtain_1", 26: "w1_gym_curtain_2", 36: "w1_gym_curtain_3"}
    gym_scenes = [{"trigger": {"zone": [x, row, x, row]}, "condition": ["not:" + flag], "flag": flag, "cast": [],
                   "call": ["Click! A switch... The curtain ahead swings open!"]}
                  for row, flag in curtains.items() for x in (9, 12, 15)]

    def brother(who, tid, starter, sheet):
        return {"text": who, "action": "EVENT", "_look": "sheet:" + sheet,
                "condition": ["world:unova_story:starter:%d" % starter, "not:past_badge_trio"], "event": {
                    "lines": ["%s: Welcome to the Striaton City Gym! I'm %s, and I'll be your opponent!" % (who, who)],
                    "battle": dict(_w1(tid, name=who, sprite="trio_cilan_chili_cress.png",
                                       dialogue={"player_won": ["%s: You're the real thing! Take this: the Trio Badge!" % who]}),
                                   **{"class": "GYM_LEADER", "rewards": {"balls": 4, "TM230": 1}}),   # (BW: TM83 Work Up)
                    "flag": "past_badge_trio"}}

    brothers = [brother("Chili", 11, 495, "w1_c179.png"), brother("Cress", 13, 498, "w1_c178.png"),   # (Fire against Snivy,
                brother("Cilan", 12, 501, "w1_c85.png"),                                               #  Water against Tepig, Grass
                dict(brother("Cilan", 12, 0, "w1_c85.png"), condition=["not:past_badge_trio"] + ["not:world:unova_story:starter:%d" % n for n in (495, 498, 501)]),       #  against Oshawott; else Cilan)
                _say("Cilan ", "Cilan: That Trio Badge is a keepsake of our battle. Come back two years on - we'll have a restaurant!",
                     _look="sheet:w1_c85.png", condition=["past_badge_trio"])]

    gym = room(7, {0: _say("Gym guide", "In this Gym you step on switches to open the curtains. Choose wisely!",
                           "I hope you'll always remember the moment you received this Gym Badge."),
                   3: brothers,   # (White stands all three on one spot, the one who battles you shown)
                   7: {"text": "Waiter Maxwell", "action": "EVENT", "condition": ["not:w1_gym_maxwell"], "event": {
                       "lines": ["Our menu is suited to each Trainer!"], "battle": _w1(9), "flag": "w1_gym_maxwell"}},
                   8: {"text": "Waitress Tia", "action": "EVENT", "condition": ["not:w1_gym_tia"], "event": {
                       "lines": ["Please enjoy your battle!"], "battle": _w1(10), "flag": "w1_gym_tia"}},
                   9: _say("Waitress", "Welcome! We're very proud of our menu, which we adjust to suit each Trainer!")},
               {}, (52, 10), scenes=gym_scenes)
    gym["barred"] = [{"tiles": [[x, row - 3] for x in range(9, 16)] + [[x, row - 2] for x in range(9, 16)], "until": {"condition": [flag]},
                      "lines": ["A curtain blocks the way. Maybe a switch opens it?"]} for row, flag in curtains.items()]
    st_rooms = {
        "gym": gym,
        "center": _past_center(8, (45, 11), 1, {0: {"text": "Shop", "action": "SHOP"},
                                             2: _say("Man by the counter", "The more Gym Badges you win, the more you can buy at a shop!"),
                                             3: _say("Woman by the PC", "More Pokemon means fewer lost battles, and more fun with the Pokedex!")}),
        "fennel": room(9, {0: _say("Man in the house", "After a battle my Pokemon evolved and changed its appearance!"),
                           1: _say("Woman in the house", "Some evolve and some don't... Pokemon are mysterious."),
                           2: _say("Kid in the house", "She may not look it, but Fennel is a great scientist!")},
                       {}, (53, 18), stairs={10: ("^", "ROOM:fennel_2f")}),
        "fennel_2f": room(10, {0: _say("Fennel", "Fennel: Did Juniper ask you to complete the Pokedex? I'm researching dreams! The "
                                       "Munna in the Dreamyard give off Dream Mist..."),
                               1: _say("Amanita", "Amanita: I maintain the Pokemon Storage System. Do you know about the Battle Box?")},
                          {}, None, stairs={9: ("v", "ROOM:fennel")}),
        "house_se": room(11, {0: _say("Lady in the house", "My husband and I are compatible... because he can't beat me in battle!"),
                              1: _say("Gentleman in the house", "Our relationship began with Pokemon battles. I never defeated her!")},
                         {}, (53, 23), stairs={12: ("^", "ROOM:house_se_2f")}),
        "house_se_2f": room(12, {0: _say("Man upstairs", "I went abroad to have Pokemon battles!"),
                                 1: _say("Gentleman upstairs", "Give a Pokemon a nickname and you grow attached to it."),
                                 2: _say("Nursery Aide upstairs", "Hi, traveling Trainer! Your family must be talking about you right now!")},
                            {}, None, stairs={11: ("v", "ROOM:house_se")}),
        "house_s": room(13, {0: _say("Boy in the house", "Lately I have a favourite model: Elesa! Her Pokemon are strong, too!"),
                             1: _say("Woman in the house", "You can tell how strong Trainers are by their Gym Badges!"),
                             2: _say("Man in the house", "The GTS links the world from the second floor of a Pokemon Center!")},
                        {}, (38, 22), stairs={14: ("^", "ROOM:house_s_2f")}),
        "house_s_2f": room(14, {0: _say("Girl upstairs", "Training six Pokemon at once is hard, so some Trainers focus on three."),
                                1: _say("Pokemon upstairs", "Skreee!"), 2: _say("Pokemon by the bed", "Fwee lee lee..."),
                                3: _say("Man upstairs", "I've trained only Fire types... They had no chance against Water types!")},
                           {}, None, stairs={13: ("v", "ROOM:house_s")}),
        "school": room(15, {0: _say("Teacher", "This Trainers' School exists for Trainers who want to know more about Pokemon!"),
                            1: _say("Ace Trainer in class", "Some moves can only be taught with TMs, and TMs can be used over and over."),
                            3: _say("Girl in class", "Abilities have all sorts of effects, many of them in battle!"),
                            4: _say("Boy in class", "You can stop a Pokemon's evolution by pressing B while it's evolving!"),
                            5: _story_battle("Cheren", (287, 288, 289), "w1_school_cheren",
                                             ["Cheren: You came to learn too? Good. Let's see what we've both learned - battle me!"],
                                             ["Cheren: ...Your Pokemon really trust you. I should study harder."],
                                             after=["Cheren: The Gym Leader uses the type strong against your partner. Prepare "
                                                    "for that."])},
                       {}, (38, 10)),
    }
    st = town(6, {0: _say("Hiker by the fountain", "No matter how often I challenge the Gym Leader, he always uses Pokemon I don't like..."),
                  1: _say("Boy in the garden", "A move of the user's own type gets stronger! The Gym Leader told me!"),
                  2: _say("Gentleman by the path", "At the old factory site, the Dreamyard, there's a Pokemon that can make dreams appear!"),
                  3: _say("Woman by the trees", "A TM can teach a move instantly, over and over, to different Pokemon!"),
                  4: _say("Girl by the school", "I studied at the Trainers' School when I was a beginner, too."),
                  5: _say("Woman by the houses", "Some Trainers train in the Dreamyard. You might find something there..."),
                  11: _say("Girl by the gate", "Grass types are weak against Fire, Water against Grass, Fire against Water!"),
                  13: _pball("Poke Ball in the garden", "X_SPEED", "st_x_speed", "an X Speed"),
                  14: _pball("Poke Ball by the south path", "GREAT_BALL", "st_great_ball", "a Great Ball")},
              {}, {7: ("house", "gym"), 8: ("center", "center"), 9: ("house", "fennel"), 11: ("house", "house_se"),
                   13: ("house", "house_s"), 15: ("house", "school")},
              st_rooms,
              edges={"v": ("PAST_UNOVA_ROUTE_2", [(x, 31) for x in range(48, 54)]),
                     "d": ("PAST_DREAMYARD", [(69, y) for y in range(4, 8)])},
              hidden={"8,3": "BALM_MUSHROOM", "26,6": "ZINC"}, title="Striaton City (two years ago)")
    st["edge_to"] = dict({"%d,31" % x: [x, 1] for x in range(48, 54)}, **{"69,%d" % y: [9, 26 + y - 4] for y in range(4, 8)})
    # (the north road to Route 3 two years ago: a later part; BW's man there wants a Gym Badge first)
    for r, t in (("gym", "Striaton Gym"), ("center", "Pokémon Center"), ("fennel", "House"), ("fennel_2f", "Fennel's Lab"),
                 ("house_se", "House"), ("house_se_2f", "House 2F"), ("house_s", "House"), ("house_s_2f", "House 2F"),
                 ("school", "Trainers' School")):
        st["rooms"][r]["title"] = t
    out["striaton"] = st

    dy = route(152, {21: _sage("Gorm", 190, [
                         "Gorm: Boo! Were you surprised? Oh, Trainer-who-destroyed-our-castle, I was quite surprised by you!",
                         "Gorm: Our plan was to surprise people by making our castle appear with the legendary Pokemon... Now that "
                         "I've seen your strength of spirit, I wonder if it would have worked at all. Take this with you."],
                         "Ah... And now, about Team Plasma... I am an officer of the International Police - you must tell me "
                         "everything!", "Musharna's Dream Mist shows dreams, but they are only illusions. The dreams you make real "
                         "yourself are the real dreams.", "TM088", "w1_sage_gorm"),
                     4: _pball("Poke Ball by the fence", "REPEL", "dy_repel", "a Repel"),
                     5: _pball("Poke Ball in the grass", "POTION", "dy_potion", "a Potion"),
                     6: _pball("Poke Ball by the ruins", "PARALYZE_HEAL", "dy_paralyze_heal", "a Paralyze Heal"),
                     14: _pball("Poke Ball in the old factory", "REVIVE", "dy_revive", "a Revive"),
                     15: _pball("Poke Ball by the stairs", "balls", "dy_poke_ball", "a Poke Ball"),
                     16: _pball("Poke Ball in the north", "HYPER_POTION", "dy_hyper_potion", "a Hyper Potion"),
                     22: _pball("Poke Ball by the furnace", "X_DEFENSE", "dy_x_defense", "an X Defense")},
               {}, exits={"<": ("PAST_STRIATON_CITY", [(8, y) for y in range(26, 30)]),
                          "b": ("PAST_DREAMYARD_B1F", [(x, y + k) for (x, y) in _DY_B1 for k in range(3)])},
               trainers={9: "Youngster Joey", 10: "Lass Eri"}, hidden={"19,45": "MAX_POTION", "41,16": "ULTRA_BALL"},
               title="Dreamyard (two years ago)")
    dy["split"] = True
    dy["edge_to"] = dict(DREAMYARD_MAP["edge_to"], **{"8,%d" % y: [68, 4 + y - 26] for y in range(26, 30)})
    out["dreamyard"] = dy
    dy1 = route(153, {8: _pball("Poke Ball in the basement", "TM270", "dy_tm270", "TM270 Dream Eater"),
                      9: _pball("Poke Ball by the machines", "TWISTED_SPOON", "dy_twisted_spoon", "a Twisted Spoon")},
                {}, exits={"^": ("PAST_DREAMYARD", [(26, 3), (3, 20), (26, 27)])},
                trainers={1: "Scientist Markus", 2: "Psychic Rudolf", 3: "Scientist Kathrine", 4: "Scientist Chan",
                          5: "Psychic Tommy", 6: "Psychic Future", 7: "Scientist Luke"},
                hidden={"24,8": "AWAKENING", "8,23": "AWAKENING", "8,12": "AWAKENING"}, title="Dreamyard B1F (two years ago)")
    dy1["split"] = True
    dy1["edge_to"] = dict(DREAMYARD_B1["edge_to"])
    out["dreamyard_b1"] = dy1
    return out


PAST_W = _past(_past_west)
PAST_NUVEMA["exits"]["^"] = "PAST_UNOVA_ROUTE_1"
for _x in range(18, 24):
    _put_char(PAST_NUVEMA, _x, 0, "^")
PAST_NUVEMA["edge_to"] = {"%d,0" % x: [x + 32, 62] for x in range(18, 24)}

# ---- 12c, part 4 (11-25): the past's Route 3 (321; 322 the preschool, 323 the Day Care), Wellspring Cave (324 / 325),
# Nacrene (16; 17 the Museum, 18 the Gym in its library - White's own room: the librarian's book riddle opens the way up -
# 19 Lenora's office, where she battles you with White's team (Black 2 has none for her: Jordan's "else BW's"), the Basic
# Badge a keepsake; 20 the Center, 21-26 houses and the cafe, 27 the gate) and Pinwheel Forest (154 / 155, 156 Rumination
# Field). Striaton's north road opens onto Route 3 with the Trio Badge (BW: the man there wants a badge). Pinwheel's way to
# Skyarrow Bridge waits for White's rail table.
OUTSIDE_W1.update({322: 321, 323: 321, 17: 16, 18: -1, 19: -1, 20: 16, 21: 16, 22: 16, 23: 16, 24: 16, 25: 16, 26: 16,
                   27: 16, 156: 155})


def _past_mid():
    out = {}
    r3 = route(321, {
        0: {"text": "Day-Care Man", "action": "DAYCARE"},
        1: _say("Kid by the playground", "It's hard to win a Double Battle if one Pokemon faints."),
        2: _say("Kid by the path", "Maybe I could have won if I'd used a Potion at some point?"),
        3: _say("Nursery Aide by the path", "Battling is popular at this Day Care. Go in the playground and you'll be pestered into it!"),
        28: _say("Kid by the preschool", "Sometimes they let us play with Pokemon!"),
        21: _story_battle("Cheren", (56, 57, 58), "w1_r3_cheren",
                          ["Cheren: {player_name}! I've been battling the preschoolers... Now let's see how strong we've both become!"],
                          ["Cheren: You're getting stronger. I'll have to catch up."]),
        17: _pball("Poke Ball in the west grass", "REPEL", "r3_repel", "a Repel"),
        18: _pball("Poke Ball by the pond", "FULL_HEAL", "r3_full_heal", "a Full Heal"),
        19: _pball("Poke Ball by the trees", "GREAT_BALL", "r3_great_ball", "a Great Ball"),
        25: _pball("Poke Ball by the cave", "MAX_ETHER", "r3_max_ether", "a Max Ether"),
        26: _pball("Poke Ball on the ledge", "HP_UP", "r3_hp_up", "an HP Up"),
        29: _pball("Poke Ball in the south", "SUPER_POTION", "r3_super_potion", "a Super Potion"),
        30: _pball("Poke Ball by the bridge", "ANTIDOTE", "r3_antidote", "an Antidote"),
        31: _pball("Poke Ball in the dark grass", "AWAKENING", "r3_awakening", "an Awakening")},
        {}, exits={"<": ("PAST_NACRENE_CITY", [(6, y) for y in range(54, 57)]), ">": ("PAST_STRIATON_CITY", [(x, 31) for x in range(77, 82)]),
                   "n": ("PAST_WELLSPRING_CAVE", [(7, 10), (7, 11)])},
        trainers={9: "Nursery Aide Autumn", 10: "Preschooler Wendy", 11: "Preschooler Tully", 12: "Preschooler Doyle",
                  13: "Pokemon Breeder Adelaide", 14: "School Kid Al", 15: "School Kid Marsha", 16: "School Kid Edgar",
                  20: "Pokemon Breeder Galen", 27: "School Kid Gina"},
        hidden={"53,14": "ULTRA_BALL", "58,45": "RARE_CANDY", "18,34": "RARE_CANDY"},
        rooms={"preschool": room(322, {0: _say("Day-Care couple's daughter", "I'm the daughter of the couple running the Day Care "
                                               "next door! Parents and daughter, all bringing up youngsters!"),
                                       1: _say("Preschooler", "Yeah! Yeah!"),
                                       2: _say("Preschooler ", "Rrrraaaaar! I'll run! You gonna chase me?"),
                                       4: _say("Preschooler  ", "Seriously. Guys are all just little boys.")}, {}, (68, 11)),
               "daycare": room(323, {0: {"text": "Day-Care Lady", "action": "DAYCARE"},
                                     1: _say("Man in the Day Care", "Pokemon in the Day Care learn new moves. Only four fit, so careful!")},
                               {}, (77, 11))},
        inside={"68,11": "preschool", "77,11": "daycare"}, title="Route 3 (two years ago)")
    _doors(r3, r3["inside"])
    _wall(r3, 64, 32, 95, 63)
    r3["split"] = True
    r3["edge_to"] = {"%d,31" % x: [x - 64, 1] for x in range(77, 82)}
    for r, t in (("preschool", "Preschool"), ("daycare", "Pokémon Day Care")):
        r3["rooms"][r]["title"] = t
    out["route3"] = r3

    # (part 25: BW's Wellspring Cave - one Grunt and his Patrat, then a Double Battle beside Cheren against two more; White's
    # 294, then 62 + 63, Cheren with his Route 3 team by your partner. Cheren stands at the file's n0, the Grunts n2-5)
    cheren_tag = _w1(56)
    tag = _w1(62, name="Team Plasma Grunt", sprite="plasma_grunt.png", battle_options={"double": True,
              "partner": {"name": "Cheren", "class": "PKMN_TRAINER", "sprite": "cheren.png", "team": cheren_tag["team"],
                          "levels": cheren_tag["levels"],
                          "team_choice": {s_: _TEAMS_W1[str(t_)]["team"] for s_, t_ in (("495", 56), ("498", 57), ("501", 58))}},
              "second_trainer": _w1(63, name="Team Plasma Grunt", sprite="plasma_grunt.png")},
              dialogue={"player_won": ["Grunt: We were just trying to free the Pokemon from people! ...Retreat!",
                                       "The Grunts fled deeper into the cave... then out past you, and away."]})
    ws_story = {
        4: {"text": "Team Plasma Grunt", "action": "EVENT", "condition": ["not:w1_ws_grunt"], "event": {
            "lines": ["Grunt: Pokemon should be liberated from foolish people like you! Team Plasma will show you!"],
            "battle": _w1(294, name="Team Plasma Grunt", sprite="plasma_grunt.png",
                          dialogue={"player_won": ["Grunt: Hmph! You got lucky... Guys! Get over here!"]}),
            "flag": "w1_ws_grunt"}},
        2: {"text": "Team Plasma Grunt ", "action": "EVENT", "condition": ["w1_ws_grunt", "not:w1_ws_plasma"], "event": {
            "lines": ["Grunt: So, you beat one of us. Two of us, then! Fight us in a Double Battle!",
                      "Cheren: Then {player_name} and I will battle together. Let's go!"],
            "battle": tag, "flag": "w1_ws_plasma"}},
        5: _say("Team Plasma Grunt  ", "Grunt: Don't get in Team Plasma's way!", condition=["not:w1_ws_plasma"]),
        3: _say("Team Plasma Grunt   ", "Grunt: These Pokemon need to be freed from people!", condition=["not:w1_ws_plasma"]),
        0: [_say("Cheren", "Cheren: Team Plasma, cornered in here... {player_name}, let's stop them together!",
                 condition=["not:w1_ws_plasma"], _look=RIVAL_SHEET["Cheren"]),
            _say("Cheren ", "Cheren: They ran off... Team Plasma says they'll liberate Pokemon, but they just take them. I'll "
                 "head on to Nacrene.", condition=["w1_ws_plasma"], _look=RIVAL_SHEET["Cheren"])]}
    out["ws"] = route(324, {**ws_story, 1: _pball("Poke Ball in the cave", "ESCAPE_ROPE", "ws_escape_rope", "an Escape Rope"),
                            6: _pball("Poke Ball by the water", "ELIXIR", "ws_elixir", "an Elixir"),
                            7: _pball("Poke Ball on the ledge", "TM018", "ws_tm018", "TM018 Thief")},
                      {}, exits={"v": ("PAST_UNOVA_ROUTE_3", [(30, 5), (31, 5)]), "b": ("PAST_WELLSPRING_CAVE_B1F", [(27, 23)])},
                      hidden={"20,11": "PP_UP", "23,12": "FULL_HEAL"}, title="Wellspring Cave (two years ago)")
    out["ws1"] = route(325, {0: _pball("Poke Ball on the north ledge", "TM158", "ws_tm158", "TM158 Focus Blast"),
                             1: _pball("Poke Ball by the spring", "MYSTIC_WATER", "ws_mystic_water", "a Mystic Water"),
                             2: _pball("Poke Ball in the south", "TM039", "ws_tm039", "TM039 Low Sweep"),
                             4: _pball("Poke Ball in the deep", "DIVE_BALL", "ws_dive_ball", "a Dive Ball")},
                       {}, exits={"^": ("PAST_WELLSPRING_CAVE", [(2, 58)])},
                       trainers={3: "Black Belt Edward", 5: "Battle Girl Xiao", 6: "Battle Girl Maggie"},
                       hidden={"22,4": "MAX_ELIXIR", "23,55": "MAX_POTION", "25,41": "REVIVE", "12,26": "HYPER_POTION"},
                       title="Wellspring Cave B1F (two years ago)")

    gym = room(18, {0: {"text": "Librarian", "action": "EVENT", "event": {
                        "lines": ["...Hmhm. Oh! Did you find the memo? What does it say? \"Flame burns inside its body, and it gives off "
                                  "smoke from its head while it runs.\"", "That's exactly how a locomotive looks! Here's the book... "
                                  "and look: behind it, the stairs to the Gym Leader!"],
                        "flag": "w1_nacrene_book", "done": ["Lenora's waiting upstairs. Good luck!"]}},
                    1: _say("Gym guide", "All Trainers in this Gym use Normal types. Just between you and me: Fighting types show "
                            "their strength here!"),
                    2: _say("Girl reading", "Looking for a book? \"Nice to Meet You, Pokemon\" is on a shelf near the entrance.")},
               {}, None, stairs={17: ("v", "ROOM:museum"), 19: ("^", "ROOM:office")})
    gym["barred"] = [{"tiles": [[11, 9], [12, 10]], "until": {"condition": ["w1_nacrene_book"]},
                      "lines": ["A bookshelf blocks the stairs. The librarian might know the right book."]}]
    office = room(19, {0: [{"text": "Lenora", "action": "EVENT", "condition": ["not:past_badge_basic"], "event": {
                               "lines": ["Lenora: Welcome! The director of the Nacrene Museum and the Nacrene Gym's Leader is me, Lenora!",
                                         "Lenora: Well then, challenger, let me research how you battle with the Pokemon you've raised!"],
                               "battle": dict(_w1(21, name="Lenora", sprite="lenora.png", dialogue={"player_won": [
                                   "Lenora: Your fighting style is so enchanting. You're worthy of this Basic Badge!"]}), **{"class": "GYM_LEADER", "rewards": {"balls": 4, "TM257": 1}}),   # (BW: TM67 Retaliate)
                               "flag": "past_badge_basic"}},
                           _say("Lenora ", "Lenora: Some problems you can't solve even if you think about them your whole life. "
                                "That's why my curiosity won't keep quiet!", condition=["past_badge_basic"])]},
                  {}, None, stairs={18: ("v", "ROOM:gym")})
    rooms = {
        "museum": room(17, {0: _say("Museum receptionist", "Welcome to the Nacrene Museum!"),
                            1: _say("Museum receptionist ", "You can get to the Pokemon Gym by going to the back of the museum!"),
                            2: _say("Hawes", "Hawes: At the end of the Gym, a very strong and kind Gym Leader is waiting. She happens "
                                    "to be my wife!"),
                            3: _say("Scientist by the meteorite", "Perhaps there's a Pokemon that came from space with this meteorite."),
                            4: _say("Man in the museum", "Rare Pokemon from around the world... Museums are packed with adventure!"),
                            5: _say("Girl in the museum", "The Gym Leader here studies Fossils and ancient artifacts."),
                            6: {"text": "Lenora", "action": "EVENT", "_look": "sheet:w1_c86.png",   # (part 32: BW, text 21)
                                "condition": ["w1_rc_ghetsis", "not:w1_dark_stone"], "event": {"lines": [
                                    "Lenora: Is this it? The stone found in the Desert Resort...",
                                    "Cedric Juniper: Surely... When I investigated Dragonspiral Tower, I found things from the "
                                    "same era as this Dark Stone!",
                                    "Lenora: Team Plasma tried to steal the Dragon Skull so they could revive the legendary "
                                    "dragon. {player_name}, if you would, take this...",
                                    "Alder: Wait! If you take this Dark Stone, you'll be the one to battle N if anything happens "
                                    "to me. Are you really all right with that?",
                                    "Alder: I understand. Then here it is. Prepare yourself. Be strong.",
                                    "{player_name} received the Dark Stone!",
                                    "Lenora: If things don't go as planned, you'll use this Dark Stone. We're counting on you."],
                                    "gift_item": {"DARK_STONE": 1}, "flag": "w1_dark_stone"}}},
                       {}, (36, 5), stairs={18: ("^", "ROOM:gym")},
                       scenes=[{"trigger": "enter", "condition": ["past_badge_basic", "not:w1_skull_stolen"],   # (part 29: BW)
                                "flag": "w1_skull_stolen", "cast": [], "call": [
                                    "Team Plasma Grunts burst into the museum!",
                                    "Grunt: We, Team Plasma, are taking the Dragon Skull - to liberate Pokemon! Smoke bombs!",
                                    "The room fills with smoke... When it clears, the Dragon Skull is gone!",
                                    "Lenora: The Dragon Skull! They've stolen it! Which way did they go?",
                                    "Burgh: Hey, Lenora! I saw some odd people in hoods running toward Pinwheel Forest!",
                                    "Lenora: After them! {player_name}, will you help us?"]}]),
        "gym": gym, "office": office,
        "center": _past_center(20, (29, 21), 0, {2: _say("Lass in the Center", "Audino jumps out of rustling grass, and gives lots of "
                                                         "Exp. Points!"),
                                                 3: _say("Hiker in the Center", "The Fossils in the museum came from Twist Mountain. "
                                                         "Clay donated them!"),
                                                 9: _say("Boy by the PC", "Choose HELP at a Center's PC and you learn so much!")}),
        "house_ne": room(22, {0: _say("Guitarist", "I play the guitar and battle every day, 'cause I enjoy it!"),
                              1: _say("Kid in the house", "Even the same kind of Pokemon can have different natures!"),
                              2: _say("Poet", "I am a poet... People dream when sleeping, but if a Pokemon dreams...")}, {}, (52, 6)),
        "house_se": room(23, {0: _say("Pokemon in the house", "Pwoof..."),
                              2: _say("Woman with a Pokemon", "Oh my, what a lovely Trainer! Your Pokemon seems very friendly toward you!"),
                              3: _say("Boy in the house", "Traded Pokemon grow fast, but without enough Badges they may not listen!")},
                         {}, (43, 18)),
        "house_sw": room(24, {0: _say("Black Belt", "Wireless trades let us swap Pokemon with people far away!"),
                              1: _say("Black Belt ", "I traded a Pokemon holding an item! It's like a present!"),
                              2: _say("Boy by the counter", "Dire Hit? In Unova it's called Dire Hit. ...Critical hits are powerful!")},
                         {}, (21, 18)),
        "studio": room(25, {0: _say("Boy in the studio", "Burgh's an artist, and the Gym Leader in Castelia City. We want to be like him!"),
                            1: _say("Artist in the studio", "Burgh used this warehouse until two years ago! He comes back with artist's block."),
                            2: _say("Ace Trainer in the studio", "Lots of items work when Pokemon hold them. Go find them!")}, {}, (13, 21)),
        "cafe": room(26, {0: _say("Waitress", "Welcome to Cafe Warehouse, a stylish cafe in a rural area!"),
                          1: _say("Man at a table", "The Battle Box at the Pokemon Center is a useful thing, I hear."),
                          2: _say("Woman at a table", "It doesn't matter that the cafe's in a place nobody knows."),
                          4: _say("Girl at a table", "The Striaton Gym Leaders are a great triplet combo!")}, {}, (16, 8)),   # (White's kitchen waitress stands out of reach)
        "gate_e": room(27, {0: _say("Gate guard", "Hello, Trainer! Potions are important for a trip!"),
                            2: _say("Lass in the gate", "I should have bought more Poke Balls! I missed the one I wanted!")},
                       {}, (63, 22), exits_extra={321: (">", "PAST_UNOVA_ROUTE_3")}),
    }
    nac = town(16, {0: _say("Accordionist", "How do you like the sound of accordions?"),
                    1: _say("Old man on the tracks", "Nacrene is highly fashionable! And if you're a bit ordinary, that's cool here too."),
                    2: _say("Woman by the storehouses", "These old storehouses were abandoned, until young artists made them studios."),
                    3: _say("Girl by the cafe", "That warehouse... They're selling something good inside."),
                    4: _say("Man by the warehouse", "It's just an old warehouse, but so popular! Makes me rethink what things are worth."),
                    6: _say("Burgh", "Burgh: They ran into Pinwheel Forest, west of here! I'll guard the way out to the bridge.",
                            condition=["w1_skull_stolen", "not:w1_pw_skull"]),
                    5: _say("Lenora", "Lenora: Team Plasma, in my museum... Please, help us get the Dragon Skull back!",
                            condition=["w1_skull_stolen", "not:w1_pw_skull"])},
               {}, {17: ("house", "museum"), 20: ("center", "center"), 22: ("house", "house_ne"), 23: ("house", "house_se"),
                    24: ("house", "house_sw"), 25: ("house", "studio"), 26: ("house", "cafe"), 27: ("gate", "gate_e", "PAST_UNOVA_ROUTE_3")},
               rooms, edges={"<": ("PAST_PINWHEEL_FOREST_OUTSIDE", [(0, y) for y in (10, 12, 13, 14, 15)])},
               hidden={"1,25": "REVIVE", "24,8": "ULTRA_BALL"}, title="Nacrene City (two years ago)",
               extra_people=[(34, 7, _story_battle(   # (part 25: BW's N steps out of the museum, the Gym's home, as you come)
                   "N", 65, "w1_nac_n",
                   ["N: ...Pokemon and people living together. Is that really happiness for Pokemon? I want to see a world where "
                    "Pokemon are perfect beings. Let me hear your Pokemon's voices again!"],
                   ["N: ...I have to become stronger. Strong enough to change the world. I'll awaken the legendary Pokemon - "
                    "and make it my friend."],
                   cond=["past_badge_trio", "not:past_badge_basic"]))])
    nac["edge_to"] = {"0,%d" % y: [30, y] for y in (10, 12, 13, 14, 15)}
    for r, t in (("museum", "Nacrene Museum"), ("gym", "Nacrene Gym"), ("office", "Lenora's Office"), ("center", "Pokémon Center"),
                 ("house_ne", "House"), ("house_se", "House"), ("house_sw", "House"), ("studio", "Warehouse Studio"),
                 ("cafe", "Cafe Warehouse"), ("gate_e", "Nacrene Gate")):
        nac["rooms"][r]["title"] = t
    out["nacrene"] = nac

    pwo = route(154, {0: _say("Lass by the path", "Go straight and it doesn't take long. Go the wrong way and it's a maze."),
                      4: _pball("Poke Ball by the puddles", "NET_BALL", "pwo_net_ball", "a Net Ball"),
                      5: _pball("Poke Ball on the tracks", "ANTIDOTE", "pwo_antidote", "an Antidote"),
                      6: _pball("Poke Ball in the south", "SUPER_POTION", "pwo_super_potion", "a Super Potion"),
                      7: _pball("Poke Ball by the fence", "GREAT_BALL", "pwo_great_ball", "a Great Ball"),
                      13: _pball("Poke Ball by the west fence", "ETHER", "pwo_ether", "an Ether")},
                {}, exits={"<": ("PAST_PINWHEEL_FOREST", [(8, y) for y in range(12, 16)]),
                           ">": ("PAST_NACRENE_CITY", [(31, y) for y in (10, 12, 13, 14, 15)])},
                trainers={2: "Youngster Zachary", 3: "Youngster Keita", 8: "Preschooler Homer", 9: "Preschooler Juliet",
                          10: "Battle Girl Lee", 12: "Nurse Shery", 14: "Black Belt Kentaro"},
                hidden={"27,6": "SUPER_POTION", "21,59": "ANTIDOTE", "52,44": "ETHER", "14,43": "TINY_MUSHROOM"},
                title="Pinwheel Forest (two years ago)")
    for box in ((32, 0, 63, 31), (38, 63, 63, 63)):
        _wall(pwo, *box)
    pwo["split"] = True
    pwo["edge_to"] = {"31,%d" % y: [1, y] for y in (10, 12, 13, 14, 15)}
    out["pwo"] = pwo

    pw = route(155, {   # (part 29: BW's Dragon Skull - the file's Grunts n5, n24, n25, then n26 with the skull; Lenora n4)
                     5: {"text": "Grunt in the woods", "action": "EVENT", "condition": ['w1_skull_stolen', 'not:w1_pw_g1'], "event": {"lines": ["Grunt: You're chasing us? Team Plasma won't be stopped!"], "flag": 'w1_pw_g1', "battle": _w1(295, name="Team Plasma Grunt", sprite="plasma_grunt.png", dialogue={"player_won": ["Grunt: Gah... The skull's further in!"]})}},
                     24: {"text": "Grunt by the stream", "action": "EVENT", "condition": ['w1_skull_stolen', 'not:w1_pw_g2'], "event": {"lines": ['Grunt: Get lost, kid! This forest is ours today!'], "flag": 'w1_pw_g2', "battle": _w1(309, name="Team Plasma Grunt", sprite="plasma_grunt.png", dialogue={"player_won": ['Grunt: Hmph... Fine, go on, see if we care.']})}},
                     25: {"text": "Grunt on the path", "action": "EVENT", "condition": ['w1_skull_stolen', 'not:w1_pw_g3'], "event": {"lines": ['Grunt: The Dragon Skull will help us find the legendary dragon!'], "flag": 'w1_pw_g3', "battle": _w1(296, name="Team Plasma Grunt", sprite="plasma_grunt.png", dialogue={"player_won": ["Grunt: You're tougher than you look..."]})}},
                     26: {"text": "Grunt with the skull", "action": "EVENT", "condition": ['w1_skull_stolen', 'w1_pw_g1', 'w1_pw_g2', 'w1_pw_g3', 'not:w1_pw_skull'], "event": {"lines": ["Grunt: You won't take the Dragon Skull from me!"], "flag": 'w1_pw_skull', "battle": _w1(297, name="Team Plasma Grunt", sprite="plasma_grunt.png", dialogue={"player_won": ['Grunt: No! ...Fine. Take the skull.', 'You got the Dragon Skull back!', "Gorm: Team Plasma's Sage, Gorm. Hand over that skull, child - or else.", "Burgh: Not so fast! Two Gym Leaders say you're done here.", 'Lenora: Back off, Gorm!', 'Gorm: ...Two Gym Leaders. Very well. Team Plasma - withdraw!', 'Team Plasma fled the forest.']})}},
                     4: _gift("Lenora", ["Lenora: Thank you! The Dragon Skull is safe, all thanks to you.",
                                         "Lenora: Please, take this as thanks.", "{player_name} received a Moon Stone!"],
                              "MOON_STONE", "w1_pw_moon", ["Lenora: Now, on to Castelia - Burgh's Gym is waiting!"],
                              condition=["w1_pw_skull", "not:w1_pw_moon"]),   # (she leaves once it's given, as BW: her spot
                     #  is the one-tile way back south - the Journal's PT_FULL stuck there, 11-29)
                     3: _say("Burgh", "Burgh: I'm guarding the way out to Skyarrow Bridge. Get that skull back!",
                             condition=["w1_skull_stolen", "not:w1_pw_skull"]),
                     0: _say("Runner in the forest", "I run every day! My goal is to be Unova's marathon champion!"),
                     1: _say("Worker in the forest", "The trees cut on this forest road go from Driftveil City out to the world."),
                     2: _say("Scientist in the forest", "Have you heard of phytoncides? They say that's why forests feel good!"),
                     28: _pball("Poke Ball by the stream", "PARALYZE_HEAL", "pw_paralyze_heal", "a Paralyze Heal"),
                     29: _pball("Poke Ball in the north woods", "TM081", "pw_tm081", "TM081 Grass Knot"),
                     30: _pball("Poke Ball in the west woods", "BIG_ROOT", "pw_big_root", "a Big Root"),
                     31: _pball("Poke Ball in the far east", "TM168", "pw_tm168", "TM168 Solar Beam"),
                     36: _pball("Poke Ball in the south woods", "SILVER_POWDER", "pw_silver_powder", "a Silver Powder"),
                     38: _pball("Poke Ball by the east path", "HYPER_POTION", "pw_hyper_potion", "a Hyper Potion"),
                     39: _pball("Poke Ball in the middle", "MIRACLE_SEED", "pw_miracle_seed", "a Miracle Seed"),
                     46: _pball("Poke Ball by the south path", "SUPER_POTION", "pw_super_potion", "a Super Potion"),
                     47: _pball("Poke Ball by the bridge", "ANTIDOTE", "pw_antidote", "an Antidote")},
               {}, exits={">": ("PAST_PINWHEEL_FOREST_OUTSIDE", [(86, y) for y in range(73, 78)])},
               trainers={6: "Twins Mayo & May", 7: "Twins Mayo & May", 8: "Lass Eva", 9: "Pokemon Ranger Miguel",
                         10: "Pokemon Ranger Forrest", 11: "Pokemon Ranger Irene", 12: "Pokemon Ranger Audra",
                         13: "School Kid Sammy", 14: "School Kid Millie", 15: "Youngster Nicholas"},
               hidden={"88,55": "RARE_CANDY", "14,56": "TINY_MUSHROOM", "35,80": "TINY_MUSHROOM"},
               rooms={"field": room(156, {}, {}, (107, 27))}, inside={"107,27": "field", "108,27": "field"},
               title="Pinwheel Forest (two years ago)")
    _doors(pw, pw["inside"])
    pw["split"] = True
    pw["rooms"]["field"]["title"] = "Rumination Field"
    out["pw"] = pw
    return out


PAST_M = _past(_past_mid)
_st = PAST_W["striaton"]
_st["exits"]["^"] = "PAST_UNOVA_ROUTE_3"
for _x in range(13, 18):
    _put_char(_st, _x, 0, "^")
_st["edge_to"].update({"%d,0" % x: [x + 64, 30] for x in range(13, 18)})
_st["gated_exits"] = {"PAST_UNOVA_ROUTE_3": ["past_badge_trio"]}   # (BW: the man on the north road wants a Gym Badge first)

CAS_PEOPLE = {
    251: {0: _say("Person in the gate 1", "Hello! If you cross the Skyarrow Bridge from here, you'll reach Castelia City."),
         2: _say("Person in the gate 2", "There are people who are obsessed with certain items. They'll even buy your items for a lot of money! You might even be able to sell items you can't use to these people, so maybe you...")},
    252: {0: _say("Person in the gate 1", 'Hello! If you cross the Skyarrow Bridge from this side, you will reach Pinwheel Forest and Nacrene City.'),
         1: _say("Person in the gate 2", "I walked so far! My legs are sore! ...Um, you don't have to look.")},
    28: {0: _say("Person on the avenue 1", "Hey there, Trainer! Are your Pokemon healthy? Being healthy's the best, because when you're healthy, you can do anything!"),
         1: _say("Person on the avenue 2", "...Grumble, grumble, grumble. Should I change my Pokemon's moves, or should I change my Pokemon? Grumble, grumble..."),
         2: _say("Person on the avenue 3", "Busy, busy! After I eat breakfast, I have to think about lunch. After eating lunch, I worry about dinner. Every day's the same. What a busy life!"),
         3: _say("Person on the avenue 4", 'When work\'s finally over... When my thrown Poke Ball rocks three times and I hear that great "click"... My life is full of things that give me joy!'),
         4: _say("Person on the avenue 5", "I'm a battling Clerk ! ...But my Pokemon are weak."),
         6: _say("Person on the avenue 6", 'My favorite way to spend my lunch break is watching ships at the dock.'),
         7: _say("Person on the avenue 7", 'At the Battle Company, we welcome Trainers who are proud of their skills.'),
         9: _say("Person on the avenue 8", "Next time, I'll do it! Next time, I want to eat a Casteliacone for sure!")},
    30: {0: _say("Person in the plaza 1", 'Hey, Trainer! Show me your paces! Give me a whirl!'),
         3: _say("Person in the plaza 2", 'Landscapes with people... Landscapes with Pokemon... Each has power and beauty, compelling me to draw them both. Oh, my studio is down Mode Street a bit.')},
    31: {2: {"text": "Team Plasma Grunt", "action": "EVENT", "condition": ["w1_cas_pier", "not:w1_cas_trio"], "event": {
             "lines": ["Grunt: You followed us here? Burgh I can handle... but you? Out of the way!"],
             "battle": _w1(552, name="Team Plasma Grunt", sprite="plasma_grunt.png",
                           dialogue={"player_won": ["Grunt: Ugh... Our Sages are inside. You won't get any further than this!"]}),
             "flag": "w1_cas_trio"}},
         3: _say("Grunt by the door", "Grunt: This building is off limits! Team Plasma business!", condition=["w1_cas_pier", "not:w1_cas_trio"]),
         4: _say("Grunt on guard", "Grunt: Liberating Pokemon is our noble cause!", condition=["w1_cas_pier", "not:w1_cas_trio"]),
         5: _say("Burgh by the building", "Burgh: They went in here! Come on - let's get that Munna back!",
                 condition=["w1_cas_pier", "not:w1_cas_munna"]),
         0: _say("Person on Gym Street 1", 'What Gym Leaders test is the strength of the bond between the challenger and his or her Pokemon!'),
         1: _say("Person on Gym Street 2", "Before challenging the Gym, you'll want to be sure you have enough Potions."),
         8: _say("Person on Gym Street 3", "Being a Pokemon Trainer doesn't necessarily make someone stronger. But everyone can love their Pokemon and enjoy playing together."),
         9: _say("Person on Gym Street 4", "I have six Poke Balls in my Bag! But, really, what I want is Great Balls and Ultra Balls! You can't buy them at the Poke Mart until you've collected Badges, though."),
         10: _say("Person on Gym Street 5", 'My Pokemon is soooo cute! It always makes me feel better when I come home!')},
    56: {   # (part 28: Team Plasma's building across from the Gym - White's 56: Ghetsis, Sages Gorm and Bronius, Grunts)
         0: {"text": "Ghetsis", "action": "EVENT", "condition": ["w1_cas_trio", "not:w1_cas_munna"], "event": {
             "lines": ["Ghetsis: Welcome. I am Ghetsis of Team Plasma. Let me tell you a legend...",
                       "Ghetsis: Long ago, twin heroes built Unova with a single dragon. When the brothers quarreled over truth "
                       "and ideals, the dragon split in two - and their war scarred the land.",
                       "Ghetsis: People who use Pokemon only for themselves... Pokemon must be liberated from them.",
                       "Burgh: Enough! Give back the girl's Munna. Here and now!",
                       "Ghetsis: ...Very well. We are not thieves. Return the Pokemon.",
                       "The Grunt hands back Bianca's Munna.",
                       "Ghetsis: We will meet again. Team Plasma - withdraw!",
                       "Team Plasma vanished in a puff of smoke!",
                       "Bianca: Munna! Oh, Munna... Thank you, everyone!"], "flag": "w1_cas_munna"}},
         1: _say("Sage Gorm", "Gorm: Hmph. A Gym Leader and a child, in Team Plasma's way again.", condition=["not:w1_cas_munna"]),
         2: _say("Sage Bronius", "Bronius: Lord Ghetsis will speak. Be silent and listen.", condition=["not:w1_cas_munna"]),
         3: _say("Team Plasma Grunt", "Grunt: ...", condition=["not:w1_cas_munna"]),
         4: _say("Team Plasma Grunt ", "Grunt: I'm only following Lord Ghetsis's orders!", condition=["not:w1_cas_munna"]),
         5: _say("Team Plasma Grunt  ", "Grunt: This Munna is going to be freed!", condition=["not:w1_cas_munna"]),
         6: _say("Burgh", "Burgh: Thanks for your help. Now - I'll be waiting at my Gym! Let's have a real battle!",
                 condition=["w1_cas_trio"]),
         7: _gift("Iris", ["Iris: You helped Bianca get her Munna back! Here, a thank-you!", "{player_name} received a Yache Berry!"],
                  "YACHE_BERRY", "w1_cas_yache", ["Iris: Hehe! See you around!"], condition=["w1_cas_munna"]),
         8: _say("Bianca", "Bianca: I'm so glad... Munna's safe. I'll get stronger, so this doesn't happen again!",
                 condition=["w1_cas_munna"])},
    32: {0: _say("Person on Route 4 Street 1", 'In Nimbasa City, where I work, I went to see a musical. Have you heard about it? The Pokemon Musical? Pokemon get all dressed up and dance to the music!'),
         1: _say("Person on Route 4 Street 2", 'Pokemon Trainers on Route 4 show combinations with Pokemon even during road construction!')},
    33: {0: _say("Person on Mode Street 1", "We sell Castelia City's famous Casteliacone here! But the owner closes the shop for the winter! Please come again when it gets warm!")},
    35: {},
    36: {0: _say("Person on Liberty Pier 1", "Hahaha! Strength is not in the size of a body. It's in the size of the heart!"),
         1: _say("Person on Liberty Pier 2", "Aren't Pokemon great? Even if they're fightin' someone bigger than them, up and at 'em they go!"),
         2: _say("Person on Liberty Pier 3", 'Your timing is perfect. The ship is about to leave. Please get aboard ship and wait.')},
    37: {0: _say("Person on Unity Pier 1", 'Both Pokemon and people will meet their destined partner someday! I believe it because my sister who got married said so!')},
    38: {4: _say("Burgh on the pier", "Burgh: Team Plasma took a Pokemon from this girl! I won't let them get away with it!",
                 condition=["w1_cas_called", "not:w1_cas_pier"]),
         2: _say("Iris on the pier", "Iris: Hey! I'm Iris! Those Plasma people are so mean - taking Pokemon like that!",
                 condition=["w1_cas_called", "not:w1_cas_pier"]),
         3: {"text": "Bianca", "action": "EVENT", "_look": "sheet:w1_c134.png", "condition": ["w1_cas_called", "not:w1_cas_pier"],
             "event": {"lines": ["Bianca: {player_name}! Team Plasma... they took my Munna! Two people in hoods just grabbed it and "
                                 "ran!", "A Plasma Grunt runs back toward the pier - and bolts the moment she sees Burgh!",
                                 "Burgh: There! After her! She's heading for the building across from my Gym!",
                                 "Iris: I'll stay with Bianca. Go, go!"], "flag": "w1_cas_pier"}},
         0: _say("Person on Prime Pier 1", "When someone is getting under your skin and you want to yell at them, scream at the ocean! ...When you're alone, of course."),
         1: _say("Person on Prime Pier 2", 'That black boat... What could it be?')},
    39: {},
    41: {0: _say("Person in the Center 1", "I want to know everyone's favorite kind of Pokemon!"),
         1: _say("Person in the Center 2", "When you're tired, take a rest! It's the same for people and Pokemon."),
         10: _say("Person in the Center 3", 'Wanna recover Pokemon? Oh, soooooorry!')},
}


# ---- 12c, part 5 (11-25): Skyarrow Bridge (249, rails: White's rail table found at 0x0209E03E) and Castelia City two years
# ago: the avenue (28) and its streets and piers (30-39) through Black 2's own Castelia wiring (castelia_room, the avenue's
# mouths) with White's grids - they're Black 2's own - and past names; the Center (41), the bridge gate (252), and Burgh's
# Gym (29: White's honeycomb - its honey walls, walked through in the game, are opened wherever they'd shut a cell's people
# off). Burgh battles with Black 2's team (he's Castelia's Leader in Black 2 too); the Insect Badge a keepsake. The office
# buildings, Thumb Pier and Route 4's gate stay shut for a later part. People: White's own lines (CAS_PEOPLE, generated from
# unova_check/b12c5_lines.txt).
OUTSIDE_W1.update({251: 249})
PAST_CAS_ROOMS = {30: "plaza", 31: "gym_street", 32: "route4_street", 33: "mode_street", 34: "castelia_street",
                  35: "narrow_street", 36: "liberty_pier", 37: "unity_pier", 38: "prime_pier", 39: "cruise_dock", 41: "center",
                  29: "gym", 252: "bridge_gate", 51: "gate_route4", 56: "plasma_hideout"}
PAST_CAS_AREAS = {249: "PAST_SKYARROW_BRIDGE", 326: "PAST_UNOVA_ROUTE_4"}   # (51 / 326: part 6)


def _open_honey(m, inside=(1, 1, 47, 45)):
    """The honey walls of White's Bug Gym: walked through in the game, so a wall that shuts people off is opened (the
    shortest way through wall tiles inside the gym's footprint, from what the door reaches)."""
    import collections
    art = [list(r) for r in m["art"]]
    h, w = len(art), len(art[0])
    walk = set('.N"')
    ex = set(m.get("exits") or {})
    start = [(x, y) for y in range(h) for x in range(w) if art[y][x] in ex]

    def reach():
        seen, q = set(start), collections.deque(start)
        while q:
            x, y = q.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (x + dx, y + dy)
                if 0 <= n[0] < w and 0 <= n[1] < h and n not in seen and art[n[1]][n[0]] in walk:
                    seen.add(n)
                    q.append(n)
        return seen
    for _ in range(20):
        seen = reach()
        cut = [(x, y) for y in range(h) for x in range(w) if art[y][x] == "N"
               and not any((x + dx, y + dy) in seen for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
        if not cut:
            break
        x0, y0, x1, y1 = inside
        prev, q, hit = {cut[0]: None}, collections.deque([cut[0]]), None
        while q and not hit:
            x, y = q.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (x + dx, y + dy)
                if n in prev or not (x0 <= n[0] <= x1 and y0 <= n[1] <= y1):
                    continue
                prev[n] = (x, y)
                if n in seen:
                    hit = n
                    break
                q.append(n)
        t = prev.get(hit)
        while t and t != cut[0]:
            if art[t[1]][t[0]] == "c":
                art[t[1]][t[0]] = "."
            t = prev[t]
    m["art"] = ["".join(r) for r in art]


def _past_castelia():
    global CASTELIA_ROOMS, CASTELIA_AREAS
    keep = CASTELIA_ROOMS, CASTELIA_AREAS
    CASTELIA_ROOMS, CASTELIA_AREAS = PAST_CAS_ROOMS, PAST_CAS_AREAS
    try:
        edges, to = {}, {}
        rows28 = GEO["28"]["rows"]
        ok = lambda x, y: 0 <= y < len(rows28) and 0 <= x < len(rows28[y]) and rows28[y][x] == "."
        touch = lambda b: any(ok(x + dx, y + dy) for x, y in b for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        for d in GEO["28"]["doors"]:
            t = _castelia_target(d)
            if not t or d["to"] in (41, 42, 44):
                continue
            ch = to.get(t) or "ghijklqtyz<>"[len(to)]
            to[t] = ch
            box = [(d["x"] + k, d["y"] + j) for k in range(d["w"]) for j in range(d["h"])]
            if not touch(box):
                for n in range(1, 4):
                    mv = next((m_ for m_ in ([(x - n, y) for x, y in box], [(x + n, y) for x, y in box], [(x, y - n) for x, y in box],
                                             [(x, y + n) for x, y in box]) if touch(m_)), None)
                    if mv:
                        box = mv
                        break
            edges.setdefault(ch, (t, []))[1].extend(box)
        names = {30: "Castelia plaza", 31: "Gym Street", 32: "Route 4 Street", 33: "Mode Street", 34: "Castelia Street",
                 35: "Narrow Street", 36: "Liberty Pier", 37: "Unity Pier", 38: "Prime Pier", 39: "Cruise Dock"}
        rooms = {PAST_CAS_ROOMS[z]: castelia_room(z, CAS_PEOPLE.get(z, {}), {}, title=t) for z, t in names.items()}
        rooms["center"] = castelia_room(41, {6: {"text": "Pokémon Center", "action": "HEAL"}, **CAS_PEOPLE.get(41, {})}, {},
                                        extra_people=[(2, 13, PAST_HOME)], title="Pokémon Center")
        rooms["bridge_gate"] = castelia_room(252, CAS_PEOPLE.get(252, {}), {}, title="Bridge Gate")
        rooms["plasma_hideout"] = castelia_room(56, CAS_PEOPLE.get(56, {}), {}, title="Building",
                                                extra_people=[(7, 7, dict(_pball("Smoke Ball on the floor", "SMOKE_BALL", "cas_smoke_ball",
                                                                                 "a Smoke Ball"), condition=["w1_cas_munna"]))])
        rooms["gym_street"] = castelia_room(31, CAS_PEOPLE.get(31, {}), {}, title="Gym Street", extra_people=[
            (23, 48, {"text": "Cheren", "action": "EVENT", "_look": "sheet:w1_c7.png",   # (part 28: Cheren comes out of the Gym,
                      "condition": ["not:past_badge_insect", "not:w1_cas_called"], "event": {   #  Burgh right behind - BW)
                          "lines": ["Cheren: {player_name}. I just won the Insect Badge.",
                                    "Burgh: Hey, you there! Are you a challenger? Sorry - Team Plasma's been seen at Prime Pier. "
                                    "Come with me!", "Burgh hurried off toward Prime Pier."],
                          "flag": "w1_cas_called"}})])
        rooms["gate_route4"] = castelia_room(51, {0: _say("Woman in the gate", "Route 4 is long! Be careful if you plan to follow it!"),
                                                  1: _say("Gate guard", "Nimbasa City is at the end of Route 4.")}, {}, title="Castelia Gate",
                                             extra_people=[(6, 8, _story_battle(   # (part 25: BW's "friendly battle", her Xtransceiver call)
                                                 "Bianca", (507, 508, 509), "w1_cas_bianca",
                                                 ["Bianca: {player_name}! You beat Burgh? Me too - well, almost! Let's have a "
                                                  "friendly battle, okay?"],
                                                 ["Bianca: Wow... I still lost! I'm going to get stronger, just you wait!"],
                                                 cond=["past_badge_insect"]))])
        gym = castelia_room(29, {
            9: [{"text": "Burgh", "action": "EVENT", "condition": ["w1_cas_munna", "not:past_badge_insect"], "event": {
                    "lines": ["Burgh: My bug Pokemon are scurrying with excitement about getting to battle you. Let's get straight to it!"],
                    "battle": _w1(22, name="Burgh", sprite="burgh.png", rewards={"balls": 4, "TM015": 1}, **{"class": "GYM_LEADER"},   # (BW: TM76 Struggle Bug; Jordan 11-29: BW's own team)
                               dialogue={"player_won": ["Burgh: Losing to you doesn't bug me, you're a-MAZ-ingly strong! Here: the Insect Badge!"]}),
                    "flag": "past_badge_insect"}},
                _say("Burgh ", "Burgh: It's the little things that count! Struggle Bug lowers the target's Sp. Atk, you know.",
                     condition=["past_badge_insect"])],
            10: _say("Gym guide", "The theme of this Gym is walking through walls! These funny honey walls may look impassable, "
                     "but if you try hard, it'll work out."),
            11: {"text": "Harlequin Louis", "action": "EVENT", "condition": ["not:w1_gym_louis"], "event": {
                "lines": ["Bug Gym Trainers like to be bugged!"], "battle": _w1(198), "flag": "w1_gym_louis"}},
            12: {"text": "Harlequin Jack", "action": "EVENT", "condition": ["not:w1_gym_jack"], "event": {
                "lines": ["Hiding makes battle instincts dull, you know."], "battle": _w1(196), "flag": "w1_gym_jack"}}},
            {}, title="Castelia Gym")
        _open_honey(gym)
        rooms["gym"] = gym
        cas = town(28, CAS_PEOPLE.get(28, {}), {}, {41: ("center", "center")}, rooms=rooms, edges=edges, split=True,
                   title="Castelia City (two years ago)")
        art = [list(r) for r in cas["art"]]
        _thin(art, set(to.values()))
        for y, r in enumerate(art):
            for x, c in enumerate(r):
                if c == "D" and not any(art[y + dy][x + dx] in ".N" for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0))
                                        if 0 <= y + dy < len(art) and 0 <= x + dx < len(r)):
                    if y + 1 < len(art) and art[y + 1][x] == "c":
                        art[y + 1][x] = "."
        cas["art"] = ["".join(r) for r in art]

        gate = room(251, CAS_PEOPLE.get(251, {}), {}, (89, 273), exits_extra={250: ("<", "PAST_PINWHEEL_FOREST")})
        gate["title"] = "Bridge Gate"
        sky = route(249, {}, {}, exits={"^": ("PAST_CASTELIA_CITY", [(112, y) for y in range(11, 16)])},
                    rooms={"gate": gate}, inside={"%d,273" % x: "gate" for x in range(89, 96)}, title="Skyarrow Bridge (two years ago)")
        _doors(sky, sky["inside"])
        for y in range(274, 278):
            for x in range(112, 116):
                if sky["art"][y][x] == ".":
                    _put_char(sky, x, y, "|")
        sky["split"] = True
        return {"castelia": cas, "sky": sky}
    finally:
        CASTELIA_ROOMS, CASTELIA_AREAS = keep


PAST_C = _past(_past_castelia)
_pw = PAST_M["pw"]
_pw["exits"]["^"] = "PAST_SKYARROW_BRIDGE"
for _x in range(72, 76):
    _put_char(_pw, _x, 23, "^")
_pw["barred"] = [{"tiles": [[_x, 23] for _x in range(72, 76)], "until": {"flag_condition": "w1_pw_skull"}, "look": "unseen",
                  "lines": ["Burgh: Hold it! Nobody leaves till Team Plasma gives back the Dragon Skull."]}]   # (part 29: BW)


# ---- 12c, part 6 (11-25): two years ago, Route 4 (White's own - BW's road works, north straight to Nimbasa's south gate 90;
# the houses 327 / 328; the desert turn-off as Black 2's), the Desert Resort (157, its gate 159, 158), Relic Castle's top two
# floors (160 / 161; the deeper floors and the desert's second entrance 190 wait), and Nimbasa (62; 65 the Center; 90 the
# south gate; 64 the amusement park; 63 Elesa's Gym - White's roller coaster: its four car stops (the file's triggers) carry
# you platform to platform as pads, to Elesa at the top; Black 2's team for her (Nimbasa's Leader in Black 2 too); the Bolt
# Badge a keepsake). The road north of Route 4's works opens with the Insect Badge (BW: the worker sends you to Burgh first).
# Nimbasa's other buildings and its west / east gates (Routes 5 / 16) wait for a later part.
OUTSIDE_W1.update({327: 326, 328: 326, 159: 157, 161: 160, 65: 62, 64: 62, 63: -1, 90: 62, 91: 62, 92: 62})


# ---- 12c, part 32 (11-29): Relic Castle's depths two years ago (White's 162-190): B2F-B5F down from B1F's stairs (the
# sand clears once N has left Dragonspiral with Reshiram, w1_dt_reshiram), Team Plasma's Grunts (222-227), and on B5F
# Ghetsis taunting Alder and Cheren (w1_rc_ghetsis); past B5F the maze of small rooms (166-180) to Ryoku's chamber 181 and
# the Volcarona room 182 (BW's, Lv 70 - shiny: Jordan 11-29, every legend two years ago is there too, shiny); 183-190 the
# far way out to the desert. Rooms joined by the file's own doors.
OUTSIDE_W1.update({z: -1 for z in range(162, 191)})
RC_ITEMS = {162: {0: ("TM114", "TM114 Shadow Ball", "rc_tm114"), 3: ("MAX_POTION", "a Max Potion", "rc_max_potion")},
            163: {0: ("PP_UP", "a PP Up", "rc_pp_up"), 1: ("MAX_REVIVE", "a Max Revive", "rc_max_revive")},
            164: {0: ("SUN_STONE", "a Sun Stone", "rc_sun_stone")}, 190: {0: ("TM149", "TM149 Earthquake", "rc_tm149")}}
RYOKU_PAST = _sage("Ryoku", 189, [
    "Ryoku: I was going to catch the Volcarona that lives in this Relic Castle and present it "
    "to Ghetsis. But the Shadow Triad say Ghetsis has gone somewhere...",
    "Ryoku: The Seven Sages always said we were complete when the seven of us were together. "
    "The dream is over. I no longer need this - Ghetsis gave it to me."],
    "Regarding Team Plasma... I am an officer of the International Police, and you must "
    "satisfy my request for information!", "Understood. But we don't know much about Ghetsis "
    "or our lord N. We haven't even figured out if they are father and son...",
    "TM129", "w1_sage_ryoku")   # (BW's chamber 181)
RC_GHETSIS = [{"trigger": "enter", "condition": ["w1_dt_reshiram", "not:w1_rc_ghetsis"], "flag": "w1_rc_ghetsis", "cast": [], "call": [
    "Cheren: Whew! I finally caught up.", "Alder: You two. Come here... Come to my side.",
    "Ghetsis: It looks like everyone is here. You are working hard to resurrect Zekrom, the other Dragon-type Pokemon... "
    "But the Dark Stone you seek is not here.",
    "Ghetsis: Congratulations, {player_name} - you were chosen by our king. If you would keep a world where Pokemon live "
    "alongside people, bring the other dragon of legend and battle our king.",
    "Alder: Release them, you say? Is the liberation you talk about just stealing Pokemon from people?",
    "Ghetsis: Team Plasma's king will show Unova he is stronger than a Champion who keeps Pokemon bound. Then he will give "
    "the order: Trainers, release your Pokemon!",
    "Alder: I won't lose! I'll fight for every Trainer who loves their Pokemon!",
    "Ghetsis: Our king has no interest in you. Victory is assured. ...Well then, farewell.",
    "Alder: Hmmm... It seems my only choice is to return to the League and battle N. But what about the Dark Stone?",
    "Cheren: Alder... Why don't we go outside for now?", "Alder: Yes... It's hard to breathe in here!",
    "Your Xtransceiver rings - Professor Juniper! \"Come to the Nacrene Museum, right away!\""]}]
RC_OPEN = {163: [(14, 12), (15, 12)], 164: [(7, 2), (16, 19)]}
RC_GRUNTS = {162: {1: 222, 2: 225}, 163: {2: 223, 3: 226}, 164: {2: 227, 1: 224}}
VOLCARONA_PAST = {"text": "Volcarona", "action": "BOSS", "color": "RED", "_look": "sheet:w1_c124.png",
                  "condition": ["not:w1_volcarona"],
                  "boss": {"id": 637, "name": "Volcarona", "level": 70, "victory_flag": "w1_volcarona", "is_shiny": True,
                           "lines": ["Something glows in the sand... Vuoooo!"]}}


def _rc_depths():
    """{room name: room} for White's 162-190, each joined by its own doors (161 is B1F, 158 the desert)."""
    rooms = {}
    for z in range(162, 191):
        people = {n: _pball("Poke Ball in the ruins", item, flag, name) for n, (item, name, flag) in RC_ITEMS.get(z, {}).items()}
        for n, tid in RC_GRUNTS.get(z, {}).items():
            people[n] = {"text": "Team Plasma Grunt" + " " * n, "action": "EVENT", "condition": ["w1_dt_reshiram", "not:w1_rc_%d" % tid],
                         "event": {"lines": ["Grunt: Team Plasma is searching these ruins! Get lost!"],
                                   "battle": _w1(tid, name="Team Plasma Grunt", sprite="plasma_grunt.png"), "flag": "w1_rc_%d" % tid}}
        if z == 165:
            people.update({0: _say("Ghetsis", "Ghetsis: ...", condition=["w1_dt_reshiram", "not:w1_rc_ghetsis"]),
                           1: _say("Alder", "Alder: You two. Come here...", condition=["w1_dt_reshiram", "not:w1_rc_ghetsis"])})   # (Cheren's own spot (23, 3) is in the wall where his scene starts: he speaks in it)
        if z == 181:
            people[0] = "RYOKU"   # (filled in below: the Sage hunt's Ryoku)
        if z == 182:
            people[0] = VOLCARONA_PAST
        letters, stairs, extra = iter("^<>+-"), {}, {}
        for dd in GEO[str(z)]["doors"]:
            to = dd["to"]
            if to == 161:
                stairs[161] = (next(letters), "ROOM:b1f")
            elif 162 <= to <= 190:
                stairs[to] = (next(letters), "ROOM:r%d" % to)
            elif to == 158:
                extra[158] = (next(letters), "PAST_DESERT_RESORT")
        rooms["r%d" % z] = (z, people, stairs, extra)
    return rooms


def _past_east():
    out = {}
    r4 = route(326, {
        11: _story_battle("Cheren", (403, 404, 405), "w1_r4_cheren",   # (part 25: BW's "meet up with Cheren")
                          ["Cheren: {player_name}. We both have the Insect Badge now... So which of us is really stronger? "
                           "Let's find out!"],
                          ["Cheren: ...I lost again. What is it you have that I don't?"], cond=["past_badge_insect"]),
        8: [_say("Worker on the road", "Hey! Trainer! There's a bit of a problem up ahead, you can't pass now. Go challenge the "
                 "Castelia City Gym!", condition=["not:past_badge_insect"]),
            _say("Worker on the road ", "Deep in the desert ahead, at the Desert Resort, there are ruins that have become a little "
                 "tourist spot!", condition=["past_badge_insect"])],
        9: _say("Woman by the road", "Ruins buried in the desert... It's like a grand adventure in a story."),
        10: _say("Man by the freeway", "When I look at the freeway, I feel exhilarated!"),
        20: _say("Hiker in the sand", "See how some sand is darker? Pokemon are hiding in the darker sand!"),
        4: _pball("Poke Ball by the road", "SUPER_POTION", "r4_super_potion", "a Super Potion"),
        12: _pball("Poke Ball in the south", "X_ACCURACY", "r4_x_accuracy", "an X Accuracy"),
        13: _pball("Poke Ball by the west houses", "GREAT_BALL", "r4_great_ball", "a Great Ball"),
        14: _pball("Poke Ball in the sand", "BURN_HEAL", "r4_burn_heal", "a Burn Heal"),
        17: _pball("Poke Ball by the works", "ETHER", "r4_ether", "an Ether"),
        18: _pball("Poke Ball by the desert road", "TM276", "r4_tm276", "TM276 Torment"),
        19: _pball("Poke Ball in the middle", "HYPER_POTION", "r4_hyper_potion", "a Hyper Potion")},
        {}, exits={"v": ("PAST_CASTELIA_CITY", [(x, 119) for x in range(45, 48)]), "^": ("PAST_NIMBASA_CITY", [(x, 9) for x in range(45, 48)]),
                   "<": ("PAST_DESERT_RESORT_ENTRANCE", [(x, 32) for x in range(15, 20)])},
        trainers={0: "Fisherman Andrew", 1: "Fisherman Hubert", 2: "Backpacker Anna", 3: "Backpacker Waylon", 5: "Worker Shelby",
                  6: "Backpacker Jerome", 7: "Backpacker Jill", 15: "Worker Scott", 16: "Parasol Lady April", 21: "Backpacker Keane",
                  22: "Worker Gus", 23: "Worker Zack"},
        hidden={"30,89": "ULTRA_BALL", "14,72": "BURN_HEAL", "18,118": "PEARL", "22,64": "ETHER", "51,54": "HYPER_POTION"},
        rooms={"house_s": room(327, {0: _say("Woman in the house", "If you're that full of energy, you can go anywhere, even in a "
                                             "sandstorm!"), 1: _say("Pokemon in the house", "Glugluglug!")}, {}, (38, 97)),
               "house_w": room(328, {0: _say("Worker in the house", "Sandstorms are terrible! But Rock, Ground and Steel types "
                                             "weather them without damage.")}, {}, (10, 56))},
        inside={"38,97": "house_s", "10,56": "house_w"}, title="Route 4 (two years ago)")
    _doors(r4, r4["inside"])
    _wall(r4, 0, 0, 31, 31)
    r4["split"] = True
    r4["gated_exits"] = {"PAST_NIMBASA_CITY": ["past_badge_insect"]}
    for r in ("house_s", "house_w"):
        r4["rooms"][r]["title"] = "House"
    out["r4"] = r4

    de = route(157, {0: _say("School Kid by the gate", "Go through the gate and head straight, and you'll find the ruins' newly "
                             "found entrance."),
                     1: _say("Woman by the gate", "I'm going to see the ruins, but I'm afraid of getting lost. The desert's huge!")},
               {}, exits={"v": ("PAST_UNOVA_ROUTE_4", [(x, 31) for x in range(47, 52)])},
               rooms={"gate": room(159, {0: _say("Gate guard", "The Desert Resort is especially known for the Relic Castle."),
                                         1: _say("School Kid in the gate", "Wild Pokemon turn up almost anywhere in the desert, "
                                                 "but they don't hide in the pale sand!")},
                                   {}, (18, 8), exits_extra={158: ("^", "PAST_DESERT_RESORT")})},
               inside={"18,8": "gate"}, title="Desert Resort (two years ago)")
    de["rooms"]["gate"]["title"] = "Route Gate"
    _doors(de, de["inside"])
    out["de"] = de
    out["desert"] = route(158, {
        0: _say("Black Belt in the sand", "I came to the Desert Resort to train... but there are so many Ground types, I'm in tatters."),
        1: {"text": "Hiker with Soft Sand", "action": "EVENT", "event": {
            "lines": ["If a Pokemon holds this Soft Sand, the power of its Ground-type moves goes up! Take it!",
                      "You received a Soft Sand!"], "gift_item": {"SOFT_SAND": 1}, "flag": "w1_desert_soft_sand",
            "done": ["They say the Relic Castle is a city built by the hero of old and the dragon that went with them."]}},
        10: _say("Traveler from Hoenn", "A sea of sand! I don't need Go-Goggles here! I came all the way from Hoenn."),
        11: _pball("Poke Ball in the north-west", "HEART_SCALE", "desert_heart_scale", "a Heart Scale"),
        12: _pball("Poke Ball in the sand", "SUPER_POTION", "desert_super_potion", "a Super Potion"),
        20: _pball("Poke Ball in the east", "BLACK_GLASSES", "desert_black_glasses", "a Black Glasses"),
        21: _pball("Poke Ball by the castle", "FRESH_WATER", "desert_fresh_water", "a Fresh Water"),
        22: _pball("Poke Ball in the south-west", "FIRE_STONE", "desert_fire_stone", "a Fire Stone"),
        23: _pball("Poke Ball in the far west", "TM036", "desert_tm036", "TM036 Rock Tomb"),
        24: _pball("Poke Ball in the middle", "STARDUST", "desert_stardust", "a Stardust")},
        {}, exits={"v": ("PAST_DESERT_RESORT_ENTRANCE", [(x, 83) for x in range(82, 85)]), "^": ("PAST_RELIC_CASTLE", [(61, 29)])},
        trainers={13: "Backpacker Kelsey", 14: "Backpacker Liz", 15: "Psychic Cybil", 16: "Backpacker Elaine", 17: "Psychic Low",
                  18: "Backpacker Nate", 19: "Psychic Gaven", 25: "Pokemon Ranger Jaden", 26: "Pokemon Ranger Mylene",
                  27: "Doctor Jerry"},
        hidden={"35,28": "ETHER", "81,26": "HYPER_POTION", "24,56": "STARDUST", "44,86": "RARE_CANDY"},
        title="Desert Resort (two years ago)")
    out["desert"]["split"] = True
    rc = route(160, {4: _say("Scientist in the ruins", "Two things I've learned about quicksand: walk through the middle and you "
                             "fall. Run through it, and you fall too!")},
               {}, exits={"v": ("PAST_DESERT_RESORT", [(21, 21)])},
               trainers={0: "Psychic Dua", 1: "Psychic Perry"},
               rooms={"b1f": room(161, {2: _pball("Poke Ball in the sand", "REVIVE", "rc_revive", "a Revive")}, {}, (20, 3),
                                  stairs={162: ("v", "ROOM:r162")},
                                  )},
               inside={"20,3": "b1f", "4,17": "b1f"}, title="Relic Castle (two years ago)")
    rc["rooms"]["b1f"]["title"] = "Relic Castle B1F"
    rc["rooms"]["b1f"]["hidden"] = {"10,10": "ELIXIR"}
    rc["rooms"]["b1f"]["split"] = True   # (two parts, each from its own way down)
    rc["rooms"]["b1f"]["barred"] = [{"tiles": [[13, 3]], "until": {"flag_condition": "w1_dt_reshiram"}, "look": "unseen",
                                     "lines": ["Sand fills the stairway down. A Worker says he'll clear it... someday."]}]
    # (part 32: the depths. B1F's stairs down (13, 3) open once the sand's cleared - N gone from Dragonspiral)
    for name, (z, people, stairs, extra) in _rc_depths().items():
        if people.get(0) == "RYOKU":
            people[0] = RYOKU_PAST
        r = room(z, people, {}, None, stairs=stairs, exits_extra=extra or None,
                 scenes=RC_GHETSIS if z == 165 else None)
        r["title"] = {162: "Relic Castle B2F", 163: "Relic Castle B3F", 164: "Relic Castle B4F", 165: "Relic Castle B5F",
                      182: "Relic Castle: the deepest room"}.get(z, "Relic Castle")
        r["split"] = True
        for _x, _y in RC_OPEN.get(z, ()):   # (where BW's flowing sand carries you across a wall the grid keeps)
            _put_char(r, _x, _y, ".")
        rc["rooms"][name] = r
    _doors(rc, rc["inside"])
    rc["split"] = True
    out["rc"] = rc

    # Elesa's Gym: the coaster's four car stops (the file's triggers) carry you up platform by platform; the top one back down
    gym_pads = [((13, 16), (29, 36)), ((29, 33), (45, 42)), ((46, 41), (28, 10)), ((25, 9), (13, 42))]
    gym_scenes = [{"trigger": {"zone": [a[0], a[1], a[0], a[1]]}, "cast": [], "room": ["gym", b[0], b[1]],
                   "call": ["You hop into the roller coaster car... Whoosh!"]} for a, b in gym_pads]
    gym_scenes.append({"trigger": {"zone": [6, 41, 6, 41]}, "cast": [], "room": ["gym", 13, 28],
                       "call": ["You hop into the roller coaster car... Whoosh!"]})
    gym = room(63, {1: _say("Gym guide", "Would you ever have guessed this Gym is a roller coaster? Hop in a car, and the platforms "
                            "will take you on!"),
                    4: _say("Rich Boy by the switch", "If you press the switches, the roller coaster's path will change."),
                    2: {"text": "Lady Magnolia", "action": "EVENT", "condition": ["not:w1_gym_magnolia"], "event": {
                        "lines": ["Shall we have a battle on the coaster?"], "battle": _w1(68), "flag": "w1_gym_magnolia"}},
                    3: {"text": "Rich Boy Cody", "action": "EVENT", "condition": ["not:w1_gym_cody"], "event": {
                        "lines": ["Whee! Battle me!"], "battle": _w1(66), "flag": "w1_gym_cody"}},
                    5: [{"text": "Elesa", "action": "EVENT", "condition": ["not:past_badge_bolt"], "event": {
                            "lines": ["Elesa: What you'd like to do and what your Pokemon would like to do... It's amazing when "
                                      "they're aligned. Show me!"],
                            "battle": _w1(23, name="Elesa", sprite="elesa.png", rewards={"balls": 4, "TM048": 1}, **{"class": "GYM_LEADER"},   # (BW: TM72 Volt Switch; Jordan 11-29: BW's own team)
                                       dialogue={"player_won": ["Elesa: Well, well... That was electrifying. Take the Bolt Badge!"]}),
                            "flag": "past_badge_bolt"}},
                        _say("Elesa ", "Elesa: You were dazzling. That Bolt Badge suits you.", condition=["past_badge_bolt"])]},
               {}, None, stairs={64: ("v", "ROOM:park")}, scenes=gym_scenes)
    gym["title"] = "Nimbasa Gym"
    park = room(64, {0: _say("Clown on the path", "Whooshing, swooshing roller coaster! Whirltwirlwhirltwirl... whoa!"),
                     1: _say("Clown by the wheel", "Spinning, spinning Ferris wheel! Climbing, climbing Ferris wheel!"),
                     2: _say("Girl in the park", "Look! Look! It's a clown!"),
                     3: _say("Woman in the park", "No matter how old you get, amusement parks are always exciting!"),
                     8: _pball("Poke Ball by the coaster", "X_ATTACK", "nim_x_attack", "an X Attack"),
                     4: _story_battle("N", 89, "w1_nim_n",   # (part 25: BW's Ferris wheel - the file's n4)
                                      ["N: Are you looking for Team Plasma? Let's ride the Ferris wheel - you can see everything "
                                       "from the top.", "The Ferris wheel climbs slowly over Nimbasa...",
                                       "N: I'll say it first: I am the king of Team Plasma. Ghetsis asked me to help him save "
                                       "Pokemon. ...The Grunts are getting away. I'll hold you here. Battle me!"],
                                      ["N: ...Sorry. I'm not going to lose next time. I have a destiny - to become the hero who "
                                       "changes the world!"])},
                {}, (52, 44), stairs={63: ("^", "ROOM:gym")})
    park["title"] = "Amusement Park"
    park["hidden"] = {"60,25": "SUPER_REPEL"}
    rooms = {"park": park, "gym": gym,
             "center": _past_center(65, (22, 51), 2, {1: _say("Woman in the Center", "Nimbasa City rocks! A guy near here gave me "
                                                                "an HM for free!"),
                                                      4: _say("Lady in the Center", "My beauteous Minccino! It'll be popular in musicals!"),
                                                      5: _say("Minccino", "Chulululucha!")}),
             "gate_s": room(90, {0: _say("Man in the gate", "Look at the bulletin board to see what's happening in Nimbasa!"),
                                 1: _say("Gate guard", "Come from Route 4? Nimbasa City is ahead. Come from Nimbasa? Route 4 is ahead!")},
                            {}, (45, 63), exits_extra={326: ("v", "PAST_UNOVA_ROUTE_4")}),
             "gate_w": room(91, {0: _say("Man in the gate", "I wonder who writes the news on the bulletin board..."),
                                 1: _say("Gate guard", "There are performers gathering on Route 5!")},
                            {}, (0, 21), exits_extra={329: ("<", "PAST_UNOVA_ROUTE_5")}),   # (91: part 7)
             "gate_e": room(92, {0: _say("Man in the gate", "A camper has been parked in Lostlorn Forest on Route 16. I wonder "
                                         "how long it's been there."),
                                 1: _say("Gate guard", "This way leads to Route 16!")},
                            {}, (63, 21), exits_extra={383: (">", "PAST_UNOVA_ROUTE_16")})}   # (92: part 18)
    nim = town(62, {0: _say("Athlete in town", "We athletes and our Pokemon show excellent teamwork! See it at Big Stadium!"),
                    1: _say("Clown in town", "Nimbasa is a major destination for Pokemon battles!"),
                    2: _say("Man by the station", "Riding from Gear Station to Anville Town feels a bit like a dream."),
                    3: _say("Woman in town", "Flashy Nimbasa makes me feel light, as if I were holding an Air Balloon."),
                    4: _say("Old man in town", "Performers are crowding around Route 5. It fills me with energy!"),
                    5: _say("Lady in town", "Nimbasa's Gym is in the amusement park! It must have a surprising gimmick!"),
                    6: _say("Girl in town", "I was a good girl, so I got to go to the amusement park!")},
               {}, {65: ("center", "center"), 64: ("house", "park"), 90: ("gate", "gate_s", "PAST_UNOVA_ROUTE_4"),
                    91: ("gate", "gate_w", "PAST_UNOVA_ROUTE_5"), 92: ("gate", "gate_e", "PAST_UNOVA_ROUTE_16")},
               rooms, title="Nimbasa City (two years ago)")
    for r, t in (("center", "Pokémon Center"), ("gate_s", "Nimbasa Gate"), ("gate_w", "Nimbasa Gate"), ("gate_e", "Nimbasa Gate")):
        nim["rooms"][r]["title"] = t
    out["nimbasa"] = nim
    return out


PAST_E = _past(_past_east)


# ---- 12c, part 7 (11-25): two years ago, Nimbasa's west gate (91) -> Route 5 (329, the trailer 330; its grid Black 2's own,
# so 5a's joins carry over) -> the Driftveil Drawbridge (253) -> Driftveil (96: White's own town; 99 the Center, 100-104 and
# 106 houses, 105 the market, 98 the Gym's hall with its elevator down into the mine 97 - White's mine is one block whose
# lower levels the elevators reach; on our grid only the shaft is walkable (export_rmxp NO_CROP_W1 97), so Clay waits at its
# top and the mine's workers are left for later; Black 2's team for Clay; the Quake Badge a keepsake). Route 6, Cold Storage
# and Driftveil's other ways out wait for a later part.
OUTSIDE_W1.update({91: 62, 330: 329, 98: 96, 97: -1, 99: 96, 100: 96, 101: 96, 102: 96, 103: 96, 104: 96, 105: 96, 106: 96})


def _past_drift():
    out = {}
    r5 = route(329, {
        8: {"text": "Musician on the road", "action": "EVENT", "event": {
            "lines": ["Hum fiercely! My battle song! Battle fiercely! My Pokemon!", "You're the best! Here! This is for you!",
                      "You received an Electric Guitar Prop!"], "world": "musical", "give_prop": 84, "flag": "w1_r5_guitar",
            "done": ["Take that Electric Guitar to the Musical Theater! Cooler than cool!"]}},
        15: [_say("Man by the bridge", "The drawbridge is raised so ships can pass. Ask Driftveil's Gym Leader, Clay... well, maybe.",
                  condition=["not:past_badge_bolt"]),
             _say("Man by the bridge ", "A bridge would be meaningless if no one ever crossed it. Bridges connect the world!",
                  condition=["past_badge_bolt"])],
        18: _say("Girl watching", "The Pokemon and the performers all have amazing moves!"),
        19: _say("Woman watching", "Being able to make people smile is a super-awesome talent!"),
        20: _say("Man watching", "The street performers are my favourites. They're so charming!"),
        2: _pball("Poke Ball by the trees", "HYPER_POTION", "r5_hyper_potion", "a Hyper Potion"),
        3: _pball("Poke Ball in the grass", "REVIVE", "r5_revive", "a Revive"),
        4: _pball("Poke Ball by the fence", "ZINC", "r5_zinc", "a Zinc"),
        16: _pball("Poke Ball by the gate", "GREAT_BALL", "r5_great_ball", "a Great Ball")},
        {}, exits={"<": ("PAST_DRIFTVEIL_DRAWBRIDGE", [(9, y) for y in range(15, 18)]), ">": ("PAST_NIMBASA_CITY", [(57, y) for y in range(21, 24)])},
        trainers={0: "Dancer Brian", 1: "Harlequin Paul", 5: "Baker Jenn", 6: "Backpacker Michael", 7: "Artist Horton",
                  9: "Backpacker Lois"},
        rooms={"trailer": room(330, {}, {}, (45, 18))}, inside={"45,18": "trailer"}, title="Route 5 (two years ago)",
        extra_people=[(55, 22, _story_battle(   # (part 26: BW's Cheren as you leave Nimbasa - White's n10, 58,22, is wall on its grid)
            "Cheren", (90, 91, 92), "w1_r5_cheren",
            ["Cheren: {player_name}! I got the Bolt Badge too. I've been thinking about what it means to be strong... "
             "Battle me and help me find out!"],
            ["Cheren: ...Still not enough. Being the Champion - is that really what I want?"], cond=["past_badge_bolt"])),
            (46, 20, {"text": "Cheren by the trailer", "action": "EVENT", "_look": RIVAL_SHEET["Cheren"],   # (part 27: BW's "Cheren's training")
                      "condition": ["past_hall_of_fame", "not:w1_cheren_vr"], "event": {
                          "lines": ["Cheren: {player_name}. I've been thinking about what Alder told me - about what strength is for.",
                                    "Cheren: I'm going to test myself on Victory Road. If you want a battle, you'll find me there. "
                                    "Once a day."], "flag": "w1_cheren_vr"}})])
    _doors(r5, r5["inside"])
    r5["rooms"]["trailer"]["title"] = "Trailer"
    r5["gated_exits"] = {"PAST_DRIFTVEIL_DRAWBRIDGE": ["past_badge_bolt"]}   # (BW: the bridge comes down once Elesa's beaten)
    r5["edge_to"] = {"9,%d" % y: [211, 45 + (y - 15) * 2] for y in range(15, 18)}
    out["r5"] = r5

    db = route(253, {0: _say("Woman on the bridge", "When a ship passes, the bridge goes up and down. Clay decides when the ships run!"),
                     1: _say("Boy on the bridge", "When Driftveil's mentioned, what comes to mind is the Cold Storage... and Charles!"),
                     2: _say("Man at the east end", "Bird Pokemon fly over the bridge. Their feathers drift down here!")},
               {}, exits={"<": ("PAST_DRIFTVEIL_CITY", [(43, y) for y in range(44, 51)]), ">": ("PAST_UNOVA_ROUTE_5", [(212, y) for y in range(44, 51)])},
               title="Driftveil Drawbridge (two years ago)")
    db["edge_to"] = dict({"43,%d" % y: [85, 47 + min(2, (y - 44) // 3)] for y in range(44, 51)},
                         **{"212,%d" % y: [10, 15 + min(2, (y - 44) // 3)] for y in range(44, 51)})
    out["db"] = db

    mine = room(97, {0: [{"text": "Clay", "action": "EVENT", "condition": ["not:past_badge_quake"], "event": {
                             "lines": ["Clay: So ya made it down here, did ya? This here's my mine! Let's see what ya got!"],
                             "battle": _w1(24, name="Clay", sprite="clay.png", rewards={"balls": 4, "TM028": 1}, **{"class": "GYM_LEADER"},   # (BW: TM78 Bulldoze; Jordan 11-29: BW's own team)
                                        dialogue={"player_won": ["Clay: Ya got me! Here, take this Quake Badge!"]}),
                             "flag": "past_badge_quake"}},
                         _say("Clay ", "Clay: That Quake Badge is a keepsake of a fine battle. Now get on!", condition=["past_badge_quake"])]},
                {}, None,
                scenes=[{"trigger": {"zone": [15, 23, 15, 23]}, "cast": [], "room": ["gym", 9, 5],
                         "call": ["You ride the elevator back up to the Gym's hall."]}])
    mine["landings"] = [[15, 21]]
    mine["title"] = "Driftveil Gym (the mine)"
    gym = room(98, {1: _say("Gym guide", "Clay uses Ground types! Just between you and me, Ground types aren't good against Water."),
                    2: _say("Gym attendant", "Welcome to the Driftveil Pokemon Gym! In this Gym, elevators are provided for your use.")},
               {}, (52, 16),
               scenes=[{"trigger": {"zone": [9, 4, 9, 4]}, "cast": [], "room": ["mine", 15, 21],
                        "call": ["You step into the elevator... down, down into the mine!"]}])
    gym["title"] = "Driftveil Gym"
    rooms = {
        "gym": gym, "mine": mine,
        "center": _past_center(99, (27, 28), 1, {2: _say("Woman in the Center", "Did you talk to Driftveil's famous heartbreaker?")}),
        "house_a": room(100, {0: _say("Pokemon in the house", "Skee!"),
                              1: _say("Woman in the house", "TV programs can teach you about Pokemon's moves and Abilities."),
                              2: _say("Boy in the house", "Some Pokemon evolve when they're traded! But why?!")}, {}, (27, 36)),
        "house_b": room(101, {}, {}, (34, 36)),
        "house_c": room(102, {1: _say("Woman in the house", "Water, Fire and Grass Pledge make a special effect when they're combined!")},
                        {}, (27, 45)),
        "house_d": room(103, {0: _say("Worker singing", "I work... in the Cold Storage... It's in the southernmost part of the city."),
                              1: _say("Woman in the house", "Even if your Pokemon's item is taken in battle, don't worry: it comes back after.")},
                        {}, (35, 45)),
        "house_n": room(104, {4: _say("Woman in the house", "Happiness is here today, gone tomorrow. Don't be greedy."),
                              5: _say("Man in the house", "Living is using the time given to you. You can't recall lost time."),
                              6: _say("Gentleman in the house", "After I crossed a bridge, a total stranger helped me. Helping each other "
                                      "is what matters!")}, {}, (37, 11)),
        "market": room(105, {0: {"text": "Shop", "action": "SHOP"},
                             3: _say("Woman at a stall", "Oh, I'm sorry. I'm all sold out. That Charles guy bought everything I had."),
                             9: _say("Nursery Aide at a stall", "The herbs from another region work well! But Pokemon think they're bitter."),
                             7: _pball("Poke Ball by the stalls", "BIG_PEARL", "drift_big_pearl", "a Big Pearl")}, {}, (14, 32)),
        "house_w": room(106, {1: _say("Man in the house", "Different kinds of Pokemon can learn different kinds of moves.")}, {}, (13, 27)),
    }
    rooms["market"]["hidden"] = {"7,13": "HEART_SCALE"}
    rooms["market"]["split"] = True
    drift = town(96, {0: _say("Man by the bridge", "How about our pride and joy, the drawbridge? We call it the Charizard Bridge!"),
                      1: _say("Worker in town", "Some kids are catching and training Pokemon near the Cold Storage."),
                      2: _say("Hiker by the water", "If my Pokemon knew Surf, I could go on top of the water!"),
                      3: _say("Girl in town", "Have you battled the Elite Four? You need eight Gym Badges first!"),
                      5: _say("Ace Trainer in town", "When I win, it's my Pokemon. When I lose, it's me. Get conceited and you get sloppy."),
                      15: _say("Boy by the harbour", "The Pokemon of lightning and the Pokemon of wind come and go as they please."),
                      16: _say("Ranger by the harbour", "Across the ocean there are lots of different people and Pokemon!"),
                      17: _say("Hiker in town", "The old guy on Route 6 is searching for legendary Pokemon."),
                      25: _say("Man by the market", "Bridges are amazing. They're a symbol of connecting the world!"),
                      26: _pball("Poke Ball in the north-west", "ULTRA_BALL", "drift_ultra_ball", "an Ultra Ball"),
                      27: _pball("Poke Ball by the water", "WATER_STONE", "drift_water_stone", "a Water Stone")},
                 {}, {98: ("house", "gym"), 99: ("center", "center"), 100: ("house", "house_a"), 101: ("house", "house_b"),
                      102: ("house", "house_c"), 103: ("house", "house_d"), 104: ("house", "house_n"), 105: ("house", "market"),
                      106: ("house", "house_w"), 253: ("gate", None, "PAST_DRIFTVEIL_DRAWBRIDGE")},
                 rooms, title="Driftveil City (two years ago)",
                 extra_people=[(3, 21, _story_battle(   # (part 26: BW's Bianca stops you on the way out to Route 6)
                     "Bianca", (491, 492, 493), "w1_drift_bianca",
                     ["Bianca: {player_name}! You got your fifth Badge?! Amazing... W-wait! Battle me before you go!"],
                     ["Bianca: You're so strong... I want to be strong like that, in my own way."],
                     cond=["past_badge_quake"]))])
    _wall(drift, 64, 0, 95, 31)
    for r, t in (("center", "Pokémon Center"), ("house_a", "House"), ("house_b", "House"), ("house_c", "House"),
                 ("house_d", "House"), ("house_n", "House"), ("market", "Driftveil Market"), ("house_w", "House")):
        drift["rooms"][r]["title"] = t
    out["drift"] = drift
    return out


PAST_D = _past(_past_drift)



# ---- 12c, part 8 (11-25): two years ago, south of Driftveil the Cold Storage (191 the yard, 192 the warehouse, 193 the
# container at its back: White's own; the Plasma raid is story for a later part, so only the workers and the items are
# here) and west of it Route 6 (331, the Season Research Lab 332 - show the scientist a Deerling in each season's coat
# for a Leaf Stone, as Black and White - and the rest house 336); Chargestone Cave (194-197: Black 2's grids, so its
# stones push the same way) and Mistralton City (107: White's own, 108 Skyla's Gym - White's cannons, as pads that shoot
# you from platform to platform; Black 2's team for Skyla; the Jet Badge a keepsake; 109 the Center, 110-112 houses).
# Route 7, Mistralton Cave and the airport's cargo run wait for a later part.
OUTSIDE_W1.update({192: 191, 193: 191, 332: 331, 336: 331, 108: 107, 109: 107, 110: 107, 111: 107, 112: 107})


def _past_storm():
    out = {}
    inner = room(193, {15: _pball("Poke Ball in the container", "NEVER_MELT_ICE", "cs_nevermeltice", "a NeverMeltIce"),
                       2: _sage("Zinzolin", 192, [
                           "Zinzolin: So, you returned? You're an odd Trainer. All right - I've time to satisfy your curiosity.",
                           "Zinzolin: Ghetsis gave me the sensation of being truly alive. Right now I'm shivering. I'm suffering, "
                           "but I'm alive.",
                           "Zinzolin: Pokemon and people live by relying on one another... is it necessary to separate them? I "
                           "have much to think about. Here, take this."],
                           "Indeed! I am an officer of the International Police, and I demand to hear all you know about Team "
                           "Plasma!", "It's too cold in here. Give me time to think, and I'll tell you what I know. Take me with "
                           "you.", "TM289", "w1_sage_zinzolin")},
                 {}, None, stairs={192: ("v", "ROOM:store")})
    inner["title"] = "Cold Storage (the container)"
    store = room(192, {
        3: _say("Worker by the containers", "When you walk through the containers, some places are frozen, so you go sliding "
                "around!"),
        **{n: {"text": name, "action": "EVENT", "condition": ["not:w1_cs_" + flag], "event": {
                "lines": [line], "battle": _w1(tid), "flag": "w1_cs_" + flag}}
           for n, tid, name, flag, line in (
               (2, 76, "Worker Patton", "patton", "Hey! No slacking off in the Cold Storage! Let's battle to warm up!"),
               (6, 72, "Worker Victor", "victor", "Brr! A battle's the best way to keep warm in here!"),
               (7, 73, "Worker Filipe", "filipe", "My Pokemon and I work in the cold every day. We're tough!"),
               (8, 74, "Worker Glenn", "glenn", "You came all the way in here? Then let's battle!"),
               (9, 75, "Worker Ryan", "ryan", "Careful on the ice! And careful of my Pokemon!"))},
        4: _pball("Poke Ball by the north wall", "HYPER_POTION", "cs_hyper_potion", "a Hyper Potion"),
        5: _pball("Poke Ball by the south door", "ICE_HEAL", "cs_ice_heal", "an Ice Heal"),
        10: _pball("Poke Ball between the containers", "TM188", "cs_tm188", "TM188 Scald"),
        11: _pball("Poke Ball in the west aisle", "NET_BALL", "cs_net_ball", "a Net Ball")},
        {}, (4, 24), stairs={193: ("^", "ROOM:inner")})
    store["title"] = "Cold Storage"
    cs = route(191, {
        1: _say("Worker by the gap", "You want to know about this place? This is the Cold Storage. Inside, there are Workers with "
                "their Pokemon!"),
        2: _say("Worker by the fence", "You can get to the Cold Storage through the gap between the fence and the container over "
                "there."),
        3: _say("Ace Trainer by the crates", "For a few loads, send it by Pokemon. For a lot of loads, send it by ship. Use the best "
                "method for your needs!"),
        4: _pball("Poke Ball by the west fence", "HEART_SCALE", "cs_heart_scale", "a Heart Scale"),
        5: _pball("Poke Ball by the warehouse", "ETHER", "cs_ether", "an Ether"),
        6: _pball("Poke Ball in the east yard", "PROTEIN", "cs_protein", "a Protein")},
        {}, exits={"^": ("PAST_DRIFTVEIL_CITY", [(x, 0) for x in range(15, 20)])},
        trainers={8: "Youngster Albert", 9: "Worker Eddie", 10: "Youngster Kenneth"},
        hidden={"42,21": "DIVE_BALL", "42,8": "HYPER_POTION", "16,15": "PP_UP"},
        rooms={"store": store, "inner": inner}, inside={"4,24": "store"}, title="Cold Storage (two years ago)")
    _doors(cs, cs["inside"])
    cs["edge_to"] = {"%d,0" % x: [x, 62] for x in range(15, 20)}
    out["cs"] = cs

    lab = room(332, {
        0: _say("Scientist by the door", "This is the Season Research Lab. Twist Mountain, just beyond Mistralton, has snow, "
                "depending on the season."),
        1: _say("Scientist by the cases", "Some Pokemon change their appearance depending on the season. Could that also be "
                "considered a type of evolution?"),
        2: {"text": "Scientist with the notes", "action": "EVENT", "event": {
            "world": "unova_story", "deerling_seasons": {
                "flag": "w1_lab_deerling", "seen": "w1_lab_deerling_seen", "gift": {"LEAF_STONE": 1},
                "ask": ["We research changes in nature that occur due to the seasons. Consider Deerling, which lives in this "
                        "forest: its appearance is said to change according to the season.",
                        "We're very busy, and we haven't had a chance to catch many Deerling to study. Please capture a "
                        "Deerling and show it to me, in each season's Form!"],
                "thanks": ["{form}! Thank you so much! I want to go catch my own Deerling right away!"],
                "again": ["We've already seen {form}. Please come back in another season with your Deerling!"],
                "all": ["Oh! It's you! Thanks to you, we've seen all of the Forms of Deerling. Now we can thoroughly study the "
                        "relationship between Pokemon, seasons and climate.", "Thank you very much. It isn't much, but please "
                        "accept this."],
                "done": ["Thanks to you, our research into the seasons is going splendidly!"]}}},
        6: _say("Scientist at the glass", "The temperature and humidity inside the case next to me are controlled by a machine."),
        3: _say("Deerling", "Droon..."), 4: _say("Deerling ", "Dreee! Dree dree!"), 5: _say("Deerling  ", "Dreen! Droooon!"),
        7: _say("Deerling   ", "Dreee!")}, {}, (39, 17))
    lab["title"] = "Season Research Lab"
    rest = room(336, {2: {"text": "Woman by the table", "action": "EVENT", "event": {"heal": True, "lines": [
        "Oh, dear! Your Pokemon... Somehow, they don't seem well. You should rest here for a little while.", "...",
        "What's this? Your Pokemon seem to be full of energy!"]}}}, {}, (20, 9))
    rest["title"] = "Rest House"
    r6 = route(331, {
        0: _say("Hiker on the path", "Chargestone Cave seems like a complicated maze, but actually it's a straight road."),
        1: _say("Girl by the river", "Pokemon with Dry Skin love Water-type moves and rainy weather. I'm talking about the Ability "
                "of these Pokemon, of course."),
        9: _say("Old man by the trees", "Here on Route 6, there's a place called Mistralton Cave. Deep in that cave, they say, you "
                "can find an amazing Pokemon called Cobalion, who protected Pokemon from a sea of fire in ancient Unova.",
                "I've heard that there are also Pokemon that should be called Cobalion's allies."),
        10: _pball("Poke Ball by the west bridge", "LEAF_STONE", "r6_leaf_stone", "a Leaf Stone"),
        11: _pball("Poke Ball by the cave river", "SILK_SCARF", "r6_silk_scarf", "a Silk Scarf"),
        12: _pball("Poke Ball north of the lab", "HYPER_POTION", "r6_hyper_potion", "a Hyper Potion"),
        13: _pball("Poke Ball in the south woods", "TM083", "r6_tm083", "TM083 Poison Jab"),
        14: _pball("Poke Ball by the lab's fence", "ELIXIR", "r6_elixir", "an Elixir")},
        {}, exits={"^": ("PAST_CHARGESTONE_CAVE_ENTRANCE", [(x, 0) for x in list(range(4, 12)) + list(range(16, 22))]),
                   ">": ("PAST_DRIFTVEIL_CITY", [(63, y) for y in range(50, 56)])},
        trainers={2: "Pokemon Ranger Shanti", 3: "Scientist Ron", 4: "Pokemon Ranger Richard", 5: "Parasol Lady Tihana",
                  6: "Parasol Lady Nicole", 7: "Scientist William", 8: "Scientist Maria"},
        hidden={"32,10": "TINY_MUSHROOM", "35,10": "BIG_MUSHROOM", "54,9": "TINY_MUSHROOM"},
        rooms={"lab": lab, "house": rest}, inside={"39,17": "lab", "20,9": "house"}, title="Route 6 (two years ago)")
    _doors(r6, r6["inside"])
    _wall(r6, 0, 32, 31, 63)
    r6["edge_to"] = dict({"%d,0" % x: [min(max(x, 6), 8), 30] for x in range(4, 12)},
                         **{"%d,0" % x: [min(max(x, 16), 18), 30] for x in range(16, 22)},
                         **{"63,%d" % y: [1, min(max(y - 31, 19), 23)] for y in range(50, 56)})
    out["r6"] = r6

    ce = route(194, {}, {}, exits={"v": ("PAST_UNOVA_ROUTE_6", [(x, 31) for x in (6, 7, 8, 16, 17, 18)]),
                                   "^": ("PAST_CHARGESTONE_CAVE", [(11, 19)])}, title="Chargestone Cave (two years ago)")
    ce["edge_to"] = {"%d,31" % x: [x, 1] for x in (6, 7, 8, 16, 17, 18)}
    out["ce"] = ce
    c1 = route(195, {
        4: _story_battle("N", 218, "w1_chargestone_n",   # (part 26: BW's N at the end of the last tunnel - White's n4)
                         ["N: You came. I want to find out what kind of dream you have... and I'll do it by battling you!"],
                         ["N: ...Your Pokemon say they want to be with you. I don't understand. I need to know more... "
                          "I'll be waiting, with the legendary Pokemon."]),
        1: _gift("Professor Juniper", ["Professor Juniper: {player_name}! I'm here researching Klink. Oh! Take this, for your "
                                       "Pokedex!", "{player_name} received a Lucky Egg!",
                                       "Professor Juniper: A Pokemon holding a Lucky Egg gets more Exp. Points in battle!"],
                 "LUCKY_EGG", "w1_cc_lucky_egg", ["Professor Juniper: {player_name}! Are you working on your Pokedex? Keep "
                                                  "encountering lots of Pokemon, so you can keep filling in those pages!"]),
        6: _pball("Poke Ball in the north room", "HEAL_BALL", "cc_heal_ball", "a Heal Ball"),
        7: _pball("Poke Ball by the first stones", "REVIVE", "cc_revive", "a Revive"),
        8: _pball("Poke Ball in the south-east", "IRON", "cc_iron", "an Iron"),
        9: _pball("Poke Ball by the east wall", "MAGNET", "cc_magnet", "a Magnet"),
        15: _pball("Poke Ball by the west wall", "PARALYZE_HEAL", "cc_paralyze_heal", "a Paralyze Heal"),
        16: _pball("Poke Ball past the bridge", "HYPER_POTION", "cc_hyper_potion", "a Hyper Potion")},
        {}, exits={"v": ("PAST_CHARGESTONE_CAVE_ENTRANCE", [(5, 60)]), "^": ("PAST_MISTRALTON_CITY", [(73, 5)]),
                   "<": ("PAST_CHARGESTONE_CAVE_B1F", [(53, 5), (20, 42), (64, 50)])},
        trainers={10: "Scientist Ronald", 11: "Ace Trainer Jared", 12: "Scientist Naoko", 13: "Ace Trainer Corky",
                  14: "Hiker Hardy", 17: "Scientist Orville"},
        hidden={"25,54": "HP_UP", "40,11": "MAX_POTION", "28,10": "ELIXIR"},
        extra_people=[(7, 45, _say("Bianca", "Bianca: I plan on staying here and catching Pokemon! Traveling is about encounters, "
                                   "you know!"))],   # (the file stands her on the Professor's tile: she steps aside)
        title="Chargestone Cave (two years ago)")
    c2 = route(196, {2: _pball("Poke Ball by the blue rocks", "THUNDER_STONE", "cc_thunder_stone", "a Thunder Stone"),
                     9: _pball("Poke Ball on the east ledge", "TIMER_BALL", "cc_timer_ball", "a Timer Ball")},
               {}, exits={"^": ("PAST_CHARGESTONE_CAVE", [(39, 5), (9, 42), (47, 50)]), "v": ("PAST_CHARGESTONE_CAVE_B2F", [(27, 8)])},
               trainers={8: "Doctor Wayne"}, hidden={"56,42": "REVIVE", "31,44": "PARALYZE_HEAL"},
               title="Chargestone Cave (two years ago)")
    c3 = route(197, {5: _sage("Bronius", 188, [
                         "Bronius: When I saw you in Castelia, I did not care about your existence. Here, Ghetsis tested you...",
                         "Bronius: The Pokemon of Team Plasma also fought for their Trainers. It was so obvious that I overlooked "
                         "it. Thank you for reminding me. Here, take this."],
                         "On the topic of Team Plasma... I am an officer of the International Police, so you would be wise to "
                         "share all you know.", "Those who left Team Plasma and treat Pokemon with respect - them, please forgive. "
                         "Those who won't, even I will never forgive!", "TM282", "w1_sage_bronius"),
                     0: _pball("Poke Ball in the north", "BRIGHT_POWDER", "cc_bright_powder", "a BrightPowder"),
                     3: _pball("Poke Ball on the lower level", "RARE_CANDY", "cc_rare_candy", "a Rare Candy"),
                     4: _pball("Poke Ball by the west wall", "HYPER_POTION", "cc_hyper_potion_b2", "a Hyper Potion")},
               {}, exits={"^": ("PAST_CHARGESTONE_CAVE_B1F", [(9, 7)])},
               trainers={1: "Ace Trainer Stella", 2: "Ace Trainer Allison"}, hidden={"10,33": "STAR_PIECE", "25,30": "PARALYZE_HEAL"},
               title="Chargestone Cave (two years ago)")
    for m, b2 in ((c1, CHARGE_1F), (c2, CHARGE_B1F), (c3, CHARGE_B2F)):   # (White's stones stand where Black 2's do, the same
        m["stones"] = [list(p) for p in b2["stones"]]                         #  model: White's file has no picture of its own
        m["stone_model"] = b2["stone_model"]                                  #  for it, so Black 2's is used)
    # (part 28: BW's Shadow Triad - they meet you at the cave's mouth and bring you to N, who warns you and leaves; and
    # again on the way down: Team Plasma waits below)
    c1.setdefault("scenes", []).append(
        {"trigger": "enter", "condition": ["not:w1_cs_triad"], "flag": "w1_cs_triad", "cast": [], "call": [
            "Three figures in black appear out of nowhere - the Shadow Triad!",
            "Shadow Triad: Lord N wishes to see you. Come.", "...",
            "N: In this cave, Team Plasma is waiting to test you. If you want to go on, you'll have to pass them.",
            "N: ...I'll be waiting further in. Let's see what kind of dream you have.",
            "N and the Shadow Triad vanished."]})
    c2.setdefault("scenes", []).append(
        {"trigger": "enter", "condition": ["w1_cs_triad", "not:w1_cs_triad_2"], "flag": "w1_cs_triad_2", "cast": [], "call": [
            "The Shadow Triad appears again!",
            "Shadow Triad: Team Plasma is waiting for you down here. Lord N's orders: show them your strength.",
            "The Shadow Triad vanished."]})
    out["c1"], out["c2"], out["c3"] = c1, c2, c3

    # Skyla's Gym: White's cannons shoot you platform to platform (the entrance, then east, the middle, the west, the north)
    # to Skyla at the top; a cannon by her sends you back down to the door.
    pads = [((14, 31), (25, 37)), ((28, 38), (27, 30)), ((13, 22), (10, 29)), ((2, 24), (28, 13)), ((28, 11), (7, 13)),
            ((17, 15), (14, 8)), ((7, 4), (12, 7)), ((11, 1), (15, 37))]
    shots = [{"trigger": {"zone": [a[0], a[1], a[0], a[1]]}, "cast": [], "room": ["gym", b[0], b[1]],
              "call": ["You climb into the cannon... BOOM! You're shot across the Gym!"]} for a, b in pads]
    gym = room(108, {
        0: _say("Gym guide", "Skyla's Gym is full of cannons! Step into one and you'll be shot to the next platform. Flying-types "
                "are weak to Electric, Ice and Rock moves!"),
        **{n: {"text": name, "action": "EVENT", "condition": ["not:w1_gym_" + flag], "event": {
                "lines": [line], "battle": _w1(tid), "flag": "w1_gym_" + flag}}
           for n, tid, name, flag, line in (
               (2, 70, "Pilot Ted", "ted", "Ready for takeoff? Let's battle!"),
               (3, 71, "Pilot Chase", "chase", "The cannons are a rush, aren't they? So is battling!"),
               (4, 125, "Worker Cliff", "cliff", "I keep these cannons working! Now let's see how you work!"),
               (5, 127, "Worker Brady", "brady", "You landed right in front of me! Battle!"),
               (6, 128, "Worker Arnold", "arnold", "This platform's a long way up. Think you can get past me?"))},
        1: [{"text": "Skyla", "action": "EVENT", "condition": ["w1_ct_bell", "not:past_badge_jet"], "event": {   # (BW: back from the tower)
                "lines": ["Skyla: Welcome to the Mistralton Gym! I'm Skyla, the Gym Leader. Let's see how high your "
                          "Pokemon can fly!"],
                "battle": _w1(25, name="Skyla", sprite="skyla.png", rewards={"balls": 4, "TM014": 1}, **{"class": "GYM_LEADER"},   # (BW: TM62 Acrobatics; Jordan 11-29: BW's own team)
                           dialogue={"player_won": ["Skyla: You're a fantastic Trainer! Here, the Jet Badge!"]}),
                "flag": "past_badge_jet"}},
            _say("Skyla ", "Skyla: That Jet Badge is proof you soared higher than me. Keep flying!",
                 condition=["past_badge_jet"])]},
        {}, (14, 12), scenes=shots)
    gym["title"] = "Mistralton Gym"
    rooms = {
        "gym": gym,
        "center": _past_center(109, (44, 48), 0, {
            4: {"text": "Shop", "action": "SHOP"},
            2: _say("Woman in the Center", "When a Pokemon learns Hidden Power, somehow I can tell what type that move will be!"),
            3: _say("Pilot in the Center", "The Entree and Pass Power... What in the world is the Entralink?")}),
        "house_kids": room(110, {
            0: _say("Boy by the table", "Cannons! Cannons! Skyla's Gym is full of cannons!"),
            1: [_say("Runway kid", "If you have a Gym Badge from Mistralton, I'll tell you something cool!",
                     condition=["not:past_badge_jet"]),
                {"text": "Runway kid ", "action": "EVENT", "condition": ["past_badge_jet"], "event": {
                    "lines": ["Wow! A Jet Badge! You won against Skyla! OK, I'll tell you something cool!",
                              "We left our treasure at the edge of the runway!"],
                    "flag": "w1_runway_secret", "done": ["Please use our Technical Machine with extra care!"]}}]},
            {}, (40, 39)),
        "cargo": room(111, {
            0: _say("Worker by the counter", "When you use Fly, you can return to a Pokemon Center you've already visited. But if "
                    "Pokemon don't know their destinations, they cannot fly there!"),
            1: _say("Minccino", "Chulululuwa!"),
            2: _say("Mechanic", "Because I know a lot about planes, I can maintain them! Because I know a lot about Pokemon, I can "
                    "be strong!"),
            3: _say("Worker by the window", "For the places that I cannot reach, I ask Flying- or Psychic-type Pokemon for help."),
            4: _say("Cargo clerk", "Hello! Deliver a lot of cargo quickly! This is Mistralton Cargo Service."),
            6: _say("Pilot by the tower", "Because of this control tower, planes can fly safely in the sky where there are no roads. "
                    "If Trainers lead Pokemon correctly, Pokemon will feel safe and fight well."),
            7: _say("Girl by the plane", "My dream was to become a Pilot and fly away, far away... I still have that dream in my "
                    "heart.")}, {}, (28, 39)),
        "house_tm": room(112, {
            0: _say("Woman in the house", "Our family is very fussy about Pokemon moves."),
            1: _say("Girl in the house", "Trading Sweet Hearts is one way to get Heart Scales. A lady in Driftveil City gives them "
                    "out, too."),
            2: {"text": "Move Reminder", "action": "EVENT", "event": {"lines": ["I'm the Move Reminder!"],
                                                                      "quips": "move_reminder"}},
            3: {"text": "Move Deleter", "action": "EVENT", "event": {"lines": ["I'm the Move Deleter!"],
                                                                     "quips": "move_deleter"}}}, {}, (54, 51)),
    }
    mist = town(107, {
        0: _say("Boy by the hangar", "Skyla's grandfather was a legendary Pilot. Skyla is our city's Gym Leader. She's a really "
                "nice person!"),
        1: _say("Man by the runway", "Planes! Their shapes! They are perfectly designed to fly! There is no excess in the "
                "mechanics for flying!"),
        2: _say("Pilot by the runway", "The only planes that fly out of Mistralton Airport are cargo planes. If Trainers want to "
                "fly, they can go with a Pokemon that knows Fly."),
        3: _say("Worker by the strip", "It's dangerous to play in a landing strip, but you should be OK on ours. We only have one "
                "cargo flight a day."),
        4: _say("Woman by the Center", "I hear many people have had their Pokemon stolen by Team Plasma..."),
        5: _say("Pokemon Ranger", "Pokemon and people worked together to open up desolate land and make a place where everyone "
                "could live."),
        11: _say("Pilot by the Gym", "Skyla completed her cargo-plane run. She must have gone somewhere after. Maybe to the "
                 "Celestial Tower on Route 7?", condition=["past_badge_jet"]),
        12: _pball("Poke Ball by the greenhouse", "TM278", "mist_tm278", "TM278 Sky Drop"),
        8: {"text": "The runway kids' treasure", "action": "EVENT", "condition": ["w1_runway_secret", "not:w1_runway_tm027"],
            "_look": "sheet:w1_item_ball.png", "event": {"lines": ["You found the runway kids' treasure: TM027 Aerial Ace!"],
                                                         "gift_item": {"TM027": 1}, "flag": "w1_runway_tm027"}}},
        {}, {108: ("gym", "gym"), 109: ("center", "center"), 110: ("house", "house_kids"), 111: ("house", "cargo"),
             112: ("house", "house_tm")},
        rooms, edges={"v": ("PAST_CHARGESTONE_CAVE", [(39, 55)])}, hidden={"8,81": "PARALYZE_HEAL", "22,83": "REPEL",
                                                                           "18,89": "MAX_ETHER"},
        title="Mistralton City (two years ago)")
    _wall(mist, 32, 0, 63, 31)
    _wall(mist, 32, 64, 63, 95)
    for r, t in (("center", "Pokémon Center"), ("house_kids", "House"), ("cargo", "Mistralton Cargo Service"), ("house_tm", "House")):
        mist["rooms"][r]["title"] = t
    out["mist"] = mist
    return out


PAST_S = _past(_past_storm)
# (Driftveil two years ago: west to Route 6, south to the Cold Storage)
for _y in range(19, 24):
    _put_char(PAST_D["drift"], 0, _y, "<")
for _x in range(15, 20):
    _put_char(PAST_D["drift"], _x, 63, "v")
PAST_D["drift"]["exits"].update({"<": "PAST_UNOVA_ROUTE_6", "v": "PAST_COLD_STORAGE"})
PAST_D["drift"]["edge_to"] = dict({"0,%d" % y: [62, min(max(y + 31, 50), 55)] for y in range(19, 24)},
                                  **{"%d,63" % x: [x, 1] for x in range(15, 20)})



# ---- 12c, part 9 (11-25): two years ago, north of Mistralton Route 7 (337, Black 2's grid; 343 the trade hiker's house -
# BW's trade: his Emolga for your Boldore - 344 the rest house), Celestial Tower (338-342: as BW, Skyla waits on the roof and
# her Gym opens once you've rung the bell with her; 1F and 4F walk on Black 2's grid - the same tower, White's own leaks
# past the walls) and Twist Mountain (198 the mouth: in with the Jet Badge; 200, 199, 201 and 202 its levels, 203 and 204
# side rooms: every passage joined to its own partner by the file's warps). Twist Mountain's winter tunnels, Cheren and
# Alder outside it, and the way out to Icirrus wait for a later part.
OUTSIDE_W1.update({343: 337, 344: 337, 203: 202, 204: 199})
for _z in ("338", "341"):   # (White's 1F / 4F walk grids leak past the tower's walls; the floors are Black 2's: the same tower)
    GEO_W1[_z] = dict(GEO_W1[_z], rows=list(GEO[_z]["rows"]))

TWIST_KEYS = {198: "PAST_TWIST_MOUNTAIN_ENTRANCE", 200: "PAST_TWIST_MOUNTAIN", 199: "PAST_TWIST_MOUNTAIN_MIDDLE",
              201: "PAST_TWIST_MOUNTAIN_UPPER", 202: "PAST_TWIST_MOUNTAIN_NORTH"}
TWIST_LETTER = {200: "^", 199: "v", 201: "<", 202: ">", 198: "n"}


def _twist_land(z, warp):
    """Where you come out of Twist Mountain zone z's passage number `warp`: the floor beside it (below first)."""
    g = GEO[str(z)]
    d = next(d for d in g["doors"] if d["warp"] == warp)
    rows = g["rows"]
    doors = {(o["x"], o["y"]) for o in g["doors"]}
    for dx, dy in ((0, 1), (0, -1), (-1, 0), (1, 0), (1, 1), (-1, 1)):
        x, y = d["x"] + dx, d["y"] + dy
        if 0 <= y < len(rows) and 0 <= x < len(rows[0]) and rows[y][x] != "c" and (x, y) not in doors:
            return [x, y]
    return [d["x"], d["y"] + 1]


def _twist_ways(z):
    """Zone z's passages to the other Twist Mountain zones: (exits for route(), edge_to: each passage to its partner)."""
    exits, edge_to = {}, {}
    for d in GEO[str(z)]["doors"]:
        if d["to"] not in TWIST_KEYS:
            continue
        L = TWIST_LETTER[d["to"]]
        exits.setdefault(L, (TWIST_KEYS[d["to"]], []))[1].append((d["x"], d["y"]))
        edge_to["%d,%d" % (d["x"], d["y"])] = _twist_land(d["to"], d["to_warp"])
    return exits, edge_to


def _past_peaks():
    out = {}
    trade = room(343, {
        0: {"text": "Hiker who wants Boldore", "action": "EVENT", "event": {
            "lines": ["Hi! Have you got a Boldore? Would you trade it for my Emolga?", "OK! Let's start our Pokemon trade!"],
            "trade": {"want": 525, "give": 587}, "flag": "w1_r7_trade",
            "fail": ["You don't have a Boldore? Come back when you do!"],
            "done": ["That Boldore's a fine one! Please take good care of Emolga, too."]}},
        1: _say("Girl in the house", "I love the moves Mega Drain and Giga Drain! Your opponent's HP is reduced, and the user's HP "
                "increases!"),
        2: _say("Pokemon in the house", "Fwoo-ooo-ooosh...")}, {}, (6, 36))
    trade["title"] = "House"
    rest = room(344, {
        0: _say("Granny by the stove", "I'm making a delicious soup with well-stewed vegetables.",
                "In one day, that stormy Pokemon makes a lap around the entire Unova region. In the mornings it's in the south, "
                "in the evenings in the north. It shows up here in the evenings!"),
        1: _say("Old man by the table", "Long ago, right around here, a certain Pokemon taught a lesson to Thundurus, who had been "
                "causing trouble.", "There's a shrine built to honour that Pokemon somewhere on Route 14."),
        2: _say("Boy in the house", "Know the electric bulletin boards? They'll tell you when lightning is crashing down "
                "somewhere!"),
        3: {"text": "Woman by the window", "action": "EVENT", "event": {"heal": True, "lines": [
            "Walking on the raised walkways is more tiring than you think, right?",
            "Oh my. Your Pokemon team... It seems all worn out. Rest for just a moment now!", "...",
            "Your Pokemon were fully healed!"]}}}, {}, (34, 18))
    rest["title"] = "Rest House"
    r7 = route(337, {
        13: _say("Hiker on the walkway", "That raised walkway... If you stand still, you'll fall off, so you have to keep moving."),
        7: _pball("Poke Ball in the south grass", "ULTRA_BALL", "r7_ultra_ball", "an Ultra Ball"),
        8: _pball("Poke Ball by the west walkway", "PP_UP", "r7_pp_up", "a PP Up"),
        9: _pball("Poke Ball on the east walkway", "TM105", "r7_tm105", "TM105 X-Scissor"),
        10: _pball("Poke Ball by the walkway", "MAX_ETHER", "r7_max_ether", "a Max Ether")},
        {}, exits={"v": ("PAST_MISTRALTON_CITY", [(x, 63) for x in range(17, 26)]),
                   "^": ("PAST_TWIST_MOUNTAIN_ENTRANCE", [(x, 0) for x in range(40, 56)]),
                   "n": ("PAST_CELESTIAL_TOWER", [(11, 8)])},
        trainers={0: "Youngster Mikey", 1: "Backpacker Ruth", 2: "Backpacker Terrance", 3: "Pokemon Ranger Pedro",
                  4: "Pokemon Ranger Mary", 5: "Youngster Parker", 11: "Harlequin Pat", 12: "Harlequin Ian"},
        rooms={"house_w": trade, "house_e": rest}, inside={"6,36": "house_w", "34,18": "house_e"},
        title="Route 7 (two years ago)")
    _doors(r7, r7["inside"])
    _wall(r7, 32, 32, 63, 63)
    r7["edge_to"] = dict({"%d,63" % x: [min(max(x + 32, 51), 55), 33] for x in range(17, 26)},
                         **{"%d,0" % x: [min(max(x - 32, 12), 19), 30] for x in range(40, 56)})
    out["r7"] = r7

    # Celestial Tower: the same ways up and down as Black 2's floors (the spiral ramps' ends)
    out["ct1"] = route(338, {0: _say("Woman by the door", "This is Celestial Tower, where Pokemon are laid to rest..."),
                             1: _say("Man by the stairs", "They say that when you ring the bell on top of this Tower, it pleases "
                                     "the resting spirits.")},
                       {}, exits={"v": ("PAST_UNOVA_ROUTE_7", [(10, 23), (11, 23), (12, 23)]),
                                  "^": ("PAST_CELESTIAL_TOWER_2F", [(8, 1), (9, 1), (10, 1)])}, title="Celestial Tower (two years ago)")
    out["ct2"] = route(339, {4: _pball("Poke Ball by the west graves", "TM107", "ct_tm107", "TM107 Will-O-Wisp"),
                             5: _pball("Poke Ball by the east graves", "HYPER_POTION", "ct_hyper_potion", "a Hyper Potion")},
                       {}, exits={"v": ("PAST_CELESTIAL_TOWER", [(9, 19), (10, 19), (11, 19), (12, 19)]),
                                  "^": ("PAST_CELESTIAL_TOWER_3F", [(12, 1), (13, 1), (14, 1)])},
                       trainers={0: "Pokéfan Georgia", 1: "Pokéfan Jude", 2: "Psychic Doreen", 3: "Lass Kara"},
                       title="Celestial Tower (two years ago)")
    out["ct3"] = route(340, {5: _pball("Poke Ball by the graves", "SPELL_TAG", "ct_spell_tag", "a Spell Tag")},
                       {}, exits={"v": ("PAST_CELESTIAL_TOWER_2F", [(5, 16), (6, 16), (7, 16)]),
                                  "^": ("PAST_CELESTIAL_TOWER_4F", [(9, 1), (10, 1), (11, 1), (12, 1)])},
                       trainers={0: "Psychic Belle", 1: "Psychic Micki", 2: "Psychic Lin", 3: "Psychic Bryce", 4: "Nurse Sachiko"},
                       title="Celestial Tower (two years ago)")
    out["ct4"] = route(341, {2: _pball("Poke Ball by the west graves", "TM061", "ct_tm061", "TM061 Shadow Claw"),
                             3: _pball("Poke Ball by the east graves", "REVIVE", "ct_revive", "a Revive")},
                       {}, exits={"v": ("PAST_CELESTIAL_TOWER_3F", [(7, 15), (8, 15), (9, 15), (10, 15)]),
                                  "^": ("PAST_CELESTIAL_TOWER_ROOF", [(9, 1), (10, 1), (11, 1), (12, 1)])},
                       trainers={0: "Ace Trainer Beckett", 1: "Ace Trainer Kassandra"}, title="Celestial Tower (two years ago)")
    roof = route(342, {0: [_say("Skyla", "Skyla: Oh, you came all the way up here! The Pokemon I came to check on is fine now.",
                                "Skyla: Since you're here, why don't you ring the bell? Come on, don't be shy!",
                                condition=["not:w1_ct_bell"]),
                           _say("Skyla ", "Skyla: The sound of the bell reflects the person who rings it. You're kind and strong! "
                                "Come and battle me at the Mistralton Gym!", condition=["w1_ct_bell", "not:past_badge_jet"])]},
                 {}, exits={"v": ("PAST_CELESTIAL_TOWER_4F", [(22, 14), (23, 14)])}, title="Celestial Tower (two years ago)")
    roof["sign_events"] = {"16,10": {"text": "The bell", "action": "EVENT", "event": {
        "lines": ["It's Celestial Tower's bell.", "{player_name} rang the bell...", "The sound of the bell reverberates through "
                  "the area...", "Skyla: What a beautiful tone! It's a kind sound, and a strong one. I'll be waiting for you at my "
                  "Gym!"], "flag": "w1_ct_bell"}}}
    _bell_roof(roof)
    out["ct5"] = roof

    # Twist Mountain
    mouth = route(198, {2: _story_battle(   # (part 26: BW's Cheren at the steps up to Twist Mountain - White's n2)
                            "Cheren", (539, 540, 541), "w1_tm_cheren",
                            ["Cheren: {player_name}. We both have the Jet Badge now. I've decided - I'll become the Champion. "
                             "Battle me!"],
                            ["Cheren: ...I see. I have to find my own reason to be strong."], cond=["past_badge_jet"]),
                        3: _say("Worker at the mouth", "You are {player_name}, aren't you? Clay told me about you. To go inside "
                                "Twist Mountain, you need to have a Gym Badge from the Mistralton Gym! The wild Pokemon here are "
                                "tougher.", condition=["not:past_badge_jet"])},
                  {}, exits={"v": ("PAST_UNOVA_ROUTE_7", [(x, 31) for x in range(12, 20)]), "^": ("PAST_TWIST_MOUNTAIN", [(12, 10)])},
                  trainers={0: "Hiker Terrell"}, hidden={"22,21": "ULTRA_BALL"}, title="Twist Mountain (two years ago)")
    mouth["edge_to"] = {"%d,31" % x: [x + 32, 1] for x in range(12, 20)}
    mouth["edge_to"]["12,10"] = _twist_land(200, next(d["to_warp"] for d in GEO["198"]["doors"] if d["to"] == 200))
    mouth["barred"] = [{"tiles": [[12, 10]], "until": {"flag_condition": "past_badge_jet"}, "look": "unseen",
                        "lines": ["You need a Gym Badge from the Mistralton Gym to go inside Twist Mountain!"]}]
    mouth["gated_exits"] = {"PAST_TWIST_MOUNTAIN": ["past_badge_jet"]}
    out["tm0"] = mouth
    floors = {
        200: ({3: _pball("Poke Ball by the north-east wall", "MOON_STONE", "tw_moon_stone", "a Moon Stone")},
              {0: "Worker Heath", 1: "Hiker Darrell", 2: "Battle Girl Sharon"}, {"43,55": "HYPER_POTION", "44,10": "STARDUST"}, {}),
        199: ({0: _say("Worker by the tracks", "Snow is so amazing... It's like a clean slate for the world.",
                       "In winter, the appearance of Twist Mountain changes. When I see that, I feel a sense of relief."),
               7: _say("Worker on the slope", "When I can stand firm, even though the ground beneath me is slanted, it makes me feel "
                       "even more alive!"),
               1: _pball("Poke Ball by the east tunnel", "MAX_POTION", "tw_max_potion", "a Max Potion"),
               2: _pball("Poke Ball by the west tunnel", "ETHER", "tw_ether", "an Ether"),
               4: _pball("Poke Ball in the south", "FULL_HEAL", "tw_full_heal", "a Full Heal"),
               6: _pball("Poke Ball in the north", "REVIVE", "tw_revive", "a Revive")},
              {3: "Ace Trainer Caroll", 5: "Worker Brand", 8: "Doctor Hank"},
              {"39,10": "IRON", "47,33": "RARE_CANDY", "27,11": "STARDUST"},
              {"side": (room(204, {}, {}, (21, 28)), "21,28")}),
        201: ({4: _pball("Poke Ball in the west", "PP_UP", "tw_pp_up", "a PP Up"),
               12: _pball("Poke Ball by the south-west wall", "NUGGET", "tw_nugget", "a Nugget"),
               13: _pball("Poke Ball in the middle", "TM103", "tw_tm103", "TM103 Substitute")},
              {0: "Worker Cairn", 1: "Worker Rob", 2: "Ace Trainer Jordan", 3: "Hiker Neil"},
              {"60,59": "STARDUST", "13,47": "REVIVE", "3,59": "ELIXIR"}, {}),
        202: ({9: _say("Worker digging", "If you look for something in an empty place like this, you can discover things!"),
               4: _pball("Poke Ball in the north-west", "ULTRA_BALL", "tw_ultra_ball", "an Ultra Ball"),
               8: _pball("Poke Ball in the south-east", "METAL_COAT", "tw_metal_coat", "a Metal Coat")},
              {0: "Worker Rich", 1: "Black Belt Teppei"}, {"16,18": "PROTEIN"},
              {"side": (room(203, {0: _pball("Poke Ball in the side cave", "TM093", "tw_tm093", "TM093 Flash Cannon")}, {},
                             (21, 49)), "21,49")}),
    }
    for z, (people, trainers, hidden, side) in floors.items():
        exits, edge_to = _twist_ways(z)
        m = route(z, people, {}, exits=exits, trainers=trainers, hidden=hidden,
                  rooms={k: r for k, (r, _a) in side.items()}, inside={a: k for k, (_r, a) in side.items()},
                  title="Twist Mountain (two years ago)")
        if side:
            _doors(m, m["inside"])
            for k, (r, _a) in side.items():
                m["rooms"][k]["title"] = "Twist Mountain"
        m["edge_to"] = edge_to
        m["split"] = True   # (each level in parts, each part reached by its own passages, as the file joins them)
        out["tm%d" % z] = m
    return out


PAST_P = _past(_past_peaks)
# (Mistralton two years ago: north to Route 7)
for _x in range(51, 56):
    _put_char(PAST_S["mist"], _x, 32, "^")
PAST_S["mist"]["exits"]["^"] = "PAST_UNOVA_ROUTE_7"
PAST_S["mist"]["edge_to"] = {"%d,32" % x: [x - 32, 62] for x in range(51, 56)}



# ---- 12c, part 10 (11-25): two years ago, Icirrus City (113: White's own town, its Route 8 corner walled; 114 Brycen's
# Gym - White's ice: export_rmxp ICE {0x18} marks the file's ice tiles "%", slid across as Snowpoint's (slide_ice); its
# spinners and switches aren't built, and every trainer and Brycen are reached by the slides alone (unova_b12c checks it);
# White's team for Brycen (Black 2 has no Gym for him); the Freeze Badge a keepsake and TM284 Frost Breath, his game's TM;
# 115 the Center, 116-118 houses, 117 Aha's quiz, 119 the Fan Club) and Dragonspiral Tower (205-213, Black 2's ways up;
# BW's Plasma raid, Cheren and Brycen's stand and N on the top floor are story for a later part). Twist Mountain's north
# level now opens into Icirrus. Route 8 and the Moor two years ago: a later part.
OUTSIDE_W1.update({114: 113, 115: 113, 116: 113, 117: 113, 119: 113, 206: 205,
                   207: -1, 208: -1, 209: -1, 210: -1, 211: -1, 212: -1, 213: -1})


GEO_W1["206"] = dict(GEO_W1["206"], rows=list(GEO["206"]["rows"]))   # (the grounds: White's import walls off its upper
#  floor where its people stand; Black 2's walk grid for the same tower)


def _past_freeze():
    out = {}
    battles = {n: {"text": name, "action": "EVENT", "condition": ["not:w1_gym_" + flag], "event": {
                   "lines": [line], "battle": _w1(tid), "flag": "w1_gym_" + flag}}
               for n, tid, name, flag, line in (
                   (0, 215, "Black Belt Grant", "grant", "Hoo-ah! Slide on over and battle me!"),
                   (12, 212, "Battle Girl Miriam", "miriam", "The ice keeps me sharp! Let's go!"),
                   (13, 216, "Black Belt Kendrew", "kendrew", "You slid all the way here? Then fight!"),
                   (14, 213, "Battle Girl Mikiko", "mikiko", "Brycen taught me to keep my footing. Can you?"),
                   (15, 214, "Battle Girl Chandra", "chandra", "Hya! Show me your strength!"),
                   (16, 217, "Black Belt Thomas", "thomas", "Only the strong reach Brycen. Prove it!"))}
    gym = room(114, {
        1: _gift("Gym guide", ["Hey! Please take this Fresh Water!"], "FRESH_WATER", "w1_icirrus_guide",
                 ["Ice can be melted with Fire or shattered with Fighting. Or you might want to smash it into dust with Rock or "
                  "Steel.", "The floor here is ice: once you start sliding, you won't stop till something stops you!"]),
        **battles,
        11: [{"text": "Brycen", "action": "EVENT", "condition": ["not:past_badge_freeze"], "event": {
                 "lines": ["Brycen: There is also strength in being with other people and Pokemon. Receiving their support makes "
                           "you stronger. I'll show you this power!"],
                 "battle": _w1(131, name="Brycen", sprite="brycen.png", rewards={"balls": 4, "TM284": 1}, **{"class": "GYM_LEADER"},
                               dialogue={"player_won": ["Brycen: You are wonderful! I am cooled to the core. Take the Freeze "
                                                        "Badge, and this TM: TM284 Frost Breath!"]}),
                 "flag": "past_badge_freeze"}},
             _say("Brycen ", "Brycen: The Freeze Badge is a keepsake of a heated battle. Keep moving forward!",
                  condition=["past_badge_freeze"])]},
        {}, (11, 7))
    gym["slide_ice"] = True
    gym["title"] = "Icirrus Gym"
    rooms = {
        "gym": gym,
        "center": _past_center(115, (24, 35), 0, {
            3: {"text": "Shop", "action": "SHOP"},
            2: _say("Ore Collector", "I collect stones, gems and minerals. I'll pay well for any you have to spare!")}),
        "house_c": room(116, {
            0: _say("Gentleman in the house", "They say ideals intermingled with truth, and the Dragonspiral Tower was created. "
                    "It has been there, watching us, for thousands of years..."),
            1: _say("Girl in the house", "Listen, listen! I heard that Brycen was in the movies a long time ago!"),
            2: _say("Woman in the house", "If we live a monotonous life, do we get used to it and stop thinking about changing "
                    "it?")}, {}, (25, 21)),
        "aha": room(117, {
            1: {"text": "Aha", "action": "EVENT", "event": {
                "lines": ["Aha: Do you like quiz shows? Here's today's question! ...Wye: Psst, the hint is in the name!",
                          "Aha: Correct! You win an Antidote!"],
                "gift_item": {"ANTIDOTE": 1}, "daily": True, "flag": "w1_icirrus_quiz",
                "done": ["Aha: That's all for today's quiz! Come back tomorrow!"]}},
            0: _say("Wye", "Wye: I want to be on TV soon!"), 2: _say("Ditoh", "Ditoh: Gussssssssstle!")}, {}, (23, 7)),
        "fan_club": room(119, {
            0: _say("Fan Club Chairman", "Welcome to the Pokemon Fan Club! Show me a Pokemon you've raised well, and I'll have "
                    "something for you!"),
            1: _say("Fan Club member", "Shall I check your Pokemon's mood? ...It looks very happy to be with you!"),
            2: _say("Munna", "Muuun!"), 3: _say("Pokemon in the club", "Glibalugga!")}, {}, (9, 21)),
    }
    ici = town(113, {
        19: _say("Man by the tower road", "Always, the tower looms, disdainful of the wind and snow. Perhaps its presence has a "
                 "special meaning for people."),
        6: _say("Dancer", "Dance, dance! Two dragons!"), 7: _say("Dancer ", "Spin! Spin! Turn and spin!"),
        8: _say("Dancer  ", "Spin apart! Mix and twirl!"), 9: _say("Dancer   ", "Mix it up, day and night! 'Cause today, "
                                                                  "everything's all right!"),
        18: _say("Parasol Lady in the wetlands", "When the wetlands freeze, it's slippery. I wonder how wetland Pokemon manage?",
                 "If you walk in the wetlands, you might surprise wild Pokemon into popping out!"),
        },   # (the file's Rare Candy (8, 30) sits in the west houses' wall on our grid: left out)
        {}, {114: ("gym", "gym"), 115: ("center", "center"), 116: ("house", "house_c"), 117: ("house", "aha"),
             119: ("house", "fan_club"), 202: ("gate", None, "PAST_TWIST_MOUNTAIN_NORTH")},   # (118, the ex-Rocket's house:
        #  reached from the south edge, the Moor's side - with Route 8)
        rooms, edges={"^": ("PAST_DRAGONSPIRAL_TOWER", [(x, 0) for x in range(17, 23)])},
        hidden={"34,63": "TINY_MUSHROOM", "37,63": "TINY_MUSHROOM", "39,63": "BIG_MUSHROOM", "13,30": "MAX_POTION",
                "31,46": "MAX_REVIVE", "60,35": "ULTRA_BALL", "62,36": "TIMER_BALL"},
        title="Icirrus City (two years ago)")
    _wall(ici, 32, 0, 63, 31)   # (Route 8's corner of the canvas)
    ici["edge_to"] = {"%d,0" % x: [x, 30] for x in range(17, 23)}
    for r, t in (("center", "Pokémon Center"), ("house_c", "House"), ("aha", "Aha's House"),
                 ("fan_club", "Pokémon Fan Club")):
        ici["rooms"][r]["title"] = t
    out["ici"] = ici

    tower = {
        "grounds": room(206, {
            **{n: {"text": name, "action": "EVENT", "condition": ["not:w1_dt_" + flag], "event": {
                    "lines": [line], "battle": _w1(tid), "flag": "w1_dt_" + flag}}
               for n, tid, name, flag, line in ((0, 106, "Ace Trainer Jesse", "jesse", "This tower is older than anyone knows. "
                                                 "Battle me in its shadow!"),
                                                (1, 102, "Ace Trainer Jamie", "jamie", "A legend sleeps up there. Show me you're "
                                                 "worthy!"))},
            7: _pball("Poke Ball in the grounds", "TM280", "dt_tm280", "TM280 Embargo")}, {}, (19, 13),
            stairs={207: ("^", "ROOM:f1")}),
        "f1": room(207, {}, {}, None, stairs={206: ("v", "ROOM:grounds"), 208: ("^", "ROOM:f2")}),
        "f2": room(208, {1: _pball("Poke Ball by the columns", "HYPER_POTION", "dt_hyper_potion", "a Hyper Potion"),
                         2: _pball("Poke Ball under a column", "STARDUST", "dt_stardust", "a Stardust")},
                   {}, None, stairs={207: ("v", "ROOM:f1"), 209: ("^", "ROOM:f3")}),
        "f3": room(209, {0: _pball("Poke Ball past the ramps", "SHINY_STONE", "dt_shiny_stone", "a Shiny Stone")},
                   {}, None, stairs={208: ("v", "ROOM:f2"), 210: ("^", "ROOM:f4")}),
        "f4": room(210, {13: _pball("Poke Ball in the north-east", "DRAGON_FANG", "dt_dragon_fang", "a Dragon Fang")},
                   {}, None, stairs={209: ("v", "ROOM:f3"), 211: ("^", "ROOM:f5")}),
        "f5": room(211, {0: _pball("Poke Ball on the outer ring", "STARDUST", "dt_stardust_5f", "a Stardust"),
                         1: _pball("Poke Ball past the ramp", "REVIVE", "dt_revive", "a Revive"),
                         2: _pball("Poke Ball on the inner ring", "STAR_PIECE", "dt_star_piece", "a Star Piece")},
                   {}, None, stairs={210: ("v", "ROOM:f4"), 212: ("^", "ROOM:f6")}),
        "f6": room(212, {5: _pball("Poke Ball on the path", "MAX_ELIXIR", "dt_max_elixir", "a Max Elixir")},
                   {}, None, stairs={211: ("v", "ROOM:f5"), 213: ("^", "ROOM:top")}),
        "top": room(213, {}, {}, None, stairs={212: ("v", "ROOM:f6")},   # (part 32: BW's N wakes Reshiram - text 221)
                    scenes=[{"trigger": "enter", "condition": ["not:w1_dt_reshiram"], "flag": "w1_dt_reshiram", "cast": [], "call": [
                        "At the top of the tower, N stands before a great white dragon - Reshiram!",
                        "N: What do you think, {player_name}? How do you like the beautiful form of the Pokemon who fights "
                        "beside the hero that will lead the way to a new world?",
                        "N: Now, Reshiram and I will head to the Pokemon League and defeat the Champion. A world for Pokemon "
                        "alone... It's finally going to be a reality.",
                        "N: If you want to stop me, you must become a hero as well! When Reshiram's counterpart, Zekrom, "
                        "recognizes you, we will finally be even.",
                        "N: My prediction... if the future I see is true, you will meet Zekrom.",
                        "Preeeeaah! Reshiram flew off with N...",
                        "Cheren: {player_name}, did you see what flew off just now? Why was N with the legendary Pokemon?",
                        "Brycen: Calm down! First, we go back. Deciding what to do next matters more.",
                        "At the tower's entrance, Alder is waiting.",
                        "Alder: So N has the dragon... The Relic Castle in the desert may hold a clue about the other one. "
                        "Go - see what you can find!"]}]),
    }
    tower["grounds"]["hidden"] = {"33,24": "HEART_SCALE"}
    for r, t in (("grounds", "Dragonspiral Tower"), ("f1", "Dragonspiral Tower 1F"), ("f2", "Dragonspiral Tower 2F"),
                 ("f3", "Dragonspiral Tower 3F"), ("f4", "Dragonspiral Tower 4F"), ("f5", "Dragonspiral Tower 5F"),
                 ("f6", "Dragonspiral Tower 6F"), ("top", "Dragonspiral Tower 7F")):
        tower[r]["title"] = t
    dt = route(205, {}, {}, exits={"v": ("PAST_ICIRRUS_CITY", [(x, 31) for x in range(17, 23)])},   # (the file's Nugget at
               rooms=tower, inside={"19,13": "grounds", "20,13": "grounds"},                       #  (14, 19) sits in the
               title="Dragonspiral Tower (two years ago)")                                          #  foot's wall: left out)
    _doors(dt, dt["inside"])
    dt["edge_to"] = {"%d,31" % x: [x, 1] for x in range(17, 23)}
    out["dt"] = dt
    return out


PAST_F = _past(_past_freeze)
# (Twist Mountain's north level: out to Icirrus by the file's door)
_put_char(PAST_P["tm202"], 61, 14, "^")
PAST_P["tm202"]["exits"]["^"] = "PAST_ICIRRUS_CITY"



# ---- 12c, part 11 (11-25): two years ago, Icirrus's east edge onto Route 8 (345, its Bridge Gate 347), the Moor of Icirrus
# (346), Tubeline Bridge (254: BW's bikers, Ghetsis and the Triad are story for later), Route 9 (348, its Bridge Gate 349,
# Shopping Mall Nine 350 and its stockroom 351 - the appliance boxes change Rotom's form, as Black and White) - all on Black
# 2's grids, so their joins carry over - and Opelucid City (120: White's own town; 121 the Gym - White's two dragons,
# the paths the file's switches open all walkable; the guard says the Leader is at home till you've met Drayden and Iris in his
# house 123 / 124, as BW; White's Leader Iris with her own team (Jordan 11-29); the Legend Badge and TM044 Dragon Tail;
# 122 the Center, 125 / 126, 127 / 128, 129 / 130 houses, the gates 131 (Route 9), 132 (Route 10) and 133 (Route 11) -
# the last two closed till those are built). Challenger's Cave (352), Opelucid's building 134: later.
OUTSIDE_W1.update({347: 345, 349: 348, 350: 348, 351: 348, 121: 120, 122: 120, 123: 120, 124: 120, 125: 120, 126: 120,
                   127: 120, 128: 120, 129: 120, 130: 120, 131: 120, 132: 120, 133: 120})


def _past_dragon():
    out = {}
    gate8 = room(347, {
        0: _say("Roughneck in the gate", "You know that vibration you feel on the soles of your feet when you're crossing the "
                "Tubeline Bridge? It's the coolest!"),
        1: _say("Scientist in the gate", "For train photographers like me, the Tubeline Bridge and Anville Town are both perfect "
                "spots for taking pictures!"),
        2: _say("Backpacker in the gate", "A giant steel bridge towering over the road ahead... I get excited just looking at this "
                "model of the Tubeline Bridge!")},
        {}, (52, 20), exits_extra={254: (">", "PAST_TUBELINE_BRIDGE")})
    gate8["title"] = "Bridge Gate"
    r8 = route(345, {
        12: {"text": "Parasol Lady with rocks", "action": "EVENT", "event": {
            "lines": ["That's right. I find rocks, and then I give them to people... That's my simple life. You rock..."],
            "gift_cycle": ["DAMP_ROCK", "HEAT_ROCK", "SMOOTH_ROCK"], "cycle_flag": "w1_r8_rock_cycle", "daily": True,
            "flag": "w1_r8_rock", "done": ["Come back tomorrow. I'll have found another rock by then..."]}},
        6: _pball("Poke Ball by the west marsh", "POISON_BARB", "r8_poison_barb", "a Poison Barb"),
        7: _pball("Poke Ball in the middle", "FULL_HEAL", "r8_full_heal", "a Full Heal"),
        8: _pball("Poke Ball by the trees", "TM148", "r8_tm148", "TM148 Sludge Bomb"),
        11: _pball("Poke Ball in the north-east", "ULTRA_BALL", "r8_ultra_ball", "an Ultra Ball")},
        {}, exits={"v": ("PAST_ICIRRUS_CITY", [(x, 31) for x in range(14, 20)]), "^": ("PAST_MOOR_OF_ICIRRUS", [(41, 5), (42, 5)])},
        trainers={1: "Fisherman Bruce", 2: "Pokemon Ranger Lewis", 3: "Parasol Lady Lumi", 4: "Parasol Lady Melita",
                  5: "Pokemon Ranger Annie"},
        hidden={"11,23": "MAX_ELIXIR", "32,6": "FULL_RESTORE"},
        rooms={"gate": gate8}, inside={"52,20": "gate"}, title="Route 8 (two years ago)")
    _doors(r8, r8["inside"])
    r8["edge_to"] = dict({"%d,31" % x: [x + 34, 33] for x in range(14, 20)}, **{"41,5": [29, 48], "42,5": [30, 48]})
    out["r8"] = r8
    moor = route(346, {
        10: _pball("Poke Ball by the east lake", "MAX_REVIVE", "moor_max_revive", "a Max Revive"),
        11: _pball("Poke Ball in the south", "CARBOS", "moor_carbos", "a Carbos"),
        12: _pball("Poke Ball in the north", "MAX_POTION", "moor_max_potion", "a Max Potion"),
        13: _pball("Poke Ball in the north-east", "MAX_ELIXIR", "moor_max_elixir", "a Max Elixir"),
        14: _pball("Poke Ball in the west", "ULTRA_BALL", "moor_ultra_ball", "an Ultra Ball")},
        {}, exits={"v": ("PAST_UNOVA_ROUTE_8", [(29, 49), (30, 49)])},
        trainers={6: "Fisherman Damon", 7: "Pokemon Ranger Harry", 8: "Parasol Lady Mariah", 9: "Pokemon Ranger Chloris"},
        hidden={"17,51": "MAX_ETHER", "42,40": "NUGGET", "38,28": "BIG_MUSHROOM", "20,12": "REVIVE"},
        title="Moor of Icirrus (two years ago)",
        extra_people=[(31, 46, _story_battle(   # (part 26: BW's Bianca on the Moor, after the Freeze Badge)
            "Bianca", (494, 495, 496), "w1_moor_bianca",
            ["Bianca: {player_name}! I've gotten so much stronger. Battle me, please!"],
            ["Bianca: You're the best, {player_name}! I've decided - I'll keep going, my own way!"],
            cond=["past_badge_freeze", "not:past_badge_legend"]))])
    moor["split"] = True
    moor["edge_to"] = {"29,49": [41, 6], "30,49": [42, 6]}
    out["moor"] = moor
    tl = route(254, {}, {}, scenes=[{"trigger": "enter", "condition": ["w1_dark_stone", "not:w1_tl_ghetsis"],   # (part 32)
                                     "flag": "w1_tl_ghetsis", "cast": [], "call": [
        "The Shadow Triad: ...Come.", "The Shadow Triad: Ghetsis. We brought the one you wanted.",
        "Ghetsis: Excellent. It seems that you have obtained the Dark Stone. I congratulate you on a job well done.",
        "Ghetsis: It is my lord N's thought that the two holders of the legendary Pokemon should put their beliefs on the line. "
        "That is not necessary. From his infancy, I gave him the education to become the hero of legend.",
        "Ghetsis and the Shadow Triad vanished."]}], exits={"^": ("PAST_UNOVA_ROUTE_9", [(x, 32) for x in range(7, 25)]),
                                   "v": ("PAST_UNOVA_ROUTE_8", [(x, 159) for x in range(7, 25)])},
               title="Tubeline Bridge (two years ago)")
    tl["split"] = True
    out["tl"] = tl

    gate9 = room(349, {0: _say("Boy in the gate", "Route 9 has a lot of Trainers for such a short route. Where people can ride, "
                               "similar people tend to gather!"),
                       1: _say("Woman in the gate", "Phew... I tried a little too hard. I bought way too much at Shopping Mall "
                               "Nine!")}, {}, (15, 15), exits_extra={254: ("<", "PAST_TUBELINE_BRIDGE")})
    gate9["title"] = "Bridge Gate"
    mall = room(350, {
        12: _MALL_SHOP("Cashier", "Welcome to Shopping Mall Nine! Medicine and travel goods here.",
                       ["POTION", "SUPER_POTION", "HYPER_POTION", "MAX_POTION", "REVIVE", "ANTIDOTE", "PARALYZE_HEAL", "BURN_HEAL",
                        "ICE_HEAL", "AWAKENING", "FULL_HEAL", "ESCAPE_ROPE", "POKE_TOY", "REPEL", "SUPER_REPEL", "MAX_REPEL"]),
        14: _MALL_SHOP("Poke Ball counter", "Poke Balls of every kind!",
                       ["POKE_BALLS", "GREAT_BALL", "ULTRA_BALL", "HEAL_BALL", "NET_BALL", "NEST_BALL", "DUSK_BALL", "QUICK_BALL",
                        "TIMER_BALL"]),
        13: _MALL_SHOP("TM counter", "TMs you won't find in any Poke Mart!", ["TM163", "TM152"]),
        15: _MALL_SHOP("Vitamin counter", "Raise your Pokemon's stats!", ["PROTEIN", "IRON", "CALCIUM", "ZINC", "CARBOS", "HP_UP"]),
        16: _MALL_SHOP("Battle item counter", "Items to swing a battle your way!",
                       ["X_SPEED", "X_ATTACK", "X_DEFENSE", "GUARD_SPEC", "DIRE_HIT", "X_ACCURACY", "X_SP_ATK", "X_SP_DEF"]),
        **{n: {"text": name, "action": "EVENT", "condition": ["not:w1_mall_" + flag], "event": {
                "lines": [line], "battle": _w1(tid), "flag": "w1_mall_" + flag}}
           for n, tid, name, flag, line in ((8, 107, "Lady Isabel", "isabel", "Shopping is a battle too, you know!"),
                                            (9, 97, "Waiter Bert", "bert", "A battle, served right away!"),
                                            (10, 98, "Waitress Flo", "flo", "Welcome! Your order... a battle?"),
                                            (11, 108, "Rich Boy Manuel", "manuel", "I can buy anything here! Even a win!"))},
        0: _say("Guard at the door", "On the first floor, they sell medicines. On the second floor, TMs and Mail. On the third, "
                "items for raising Pokemon!"),
        1: _say("Woman by the escalator", "There are even some people in the mall who will challenge you to battles."),
        2: _say("Boy by the TMs", "I come shop at the Shopping Mall a lot because I want all the TMs!"),
        3: _say("Woman by the vitamins", "The thing I buy most often is HP Up. There are also a lot of other items that catch my "
                "eye."),
        4: _say("Girl", "Playing hide-and-seek would be fun!"),
        6: _say("Worker by the stairs", "Have you heard? There's a cave along Route 9. I don't know exactly where it is or what's "
                "in it, though."),
        17: _say("Ace Trainer", "Good Trainers never use only brute force. They think about which Pokemon and moves to use in "
                 "battle.")}, {}, (37, 7), stairs={351: ("^", "ROOM:stockroom")})
    mall["title"] = "Shopping Mall Nine"
    stock = room(351, {0: _say("Worker in the stockroom", "This mountain of cardboard... They're all full of electronics we can't "
                               "sell anymore. I wonder if someone could put them to good use?"),
                       1: _pball("Poke Ball in the stockroom", "PP_UP", "mall_pp_up", "a PP Up")},
                 {}, (19, 13), stairs={350: ("v", "ROOM:mall")})
    stock["title"] = "Stockroom"
    stock["sign_events"] = STOCKROOM["sign_events"]
    r9 = route(348, {
        8: {"text": "Man by the trees", "action": "EVENT", "event": {
            "lines": ["What I just threw was TM043 Fling! You throw an item to do damage to the target, and the damage changes "
                      "depending on what you throw!", "{player_name} received TM043 Fling!"],
            "gift_item": {"TM043": 1}, "flag": "w1_r9_tm043", "done": ["Fling an item, and see what happens!"]}},
        9: _say("Black Belt by the cave", "Only strong Pokemon live in this cave! The Champion occasionally goes in for training, "
                "but you aren't ready for this challenge."),
        6: _pball("Poke Ball by the trees", "HP_UP", "r9_hp_up", "an HP Up"),
        7: _pball("Poke Ball in the grass", "FULL_RESTORE", "r9_full_restore", "a Full Restore")},
        {}, exits={">": ("PAST_OPELUCID_CITY", [(57, y) for y in range(14, 17)])},
        trainers={0: "Biker Phillip", 1: "Biker Zeke", 2: "Hooligans Jim & Cas", 3: "Roughneck Chance", 4: "Roughneck Reese",
                  5: "Hooligans Jim & Cas"},
        hidden={"22,21": "MAX_ETHER", "39,14": "LEMONADE"},
        rooms={"mall": mall, "stockroom": stock, "gate_w": gate9}, inside={"37,7": "mall", "38,7": "mall", "15,15": "gate_w"},
        title="Route 9 (two years ago)")
    _doors(r9, r9["inside"])
    out["r9"] = r9

    gym = room(121, {
        8: _gift("Gym guide", ["Welcome to the Opelucid Gym, the Unova region's strongest and biggest trial! First off, please "
                               "take this Fresh Water."], "FRESH_WATER", "w1_ope_guide",
                 ["The path around this Gym is shaped like two dragons. It changes as you go: climb the first dragon, and cross "
                  "over to the head of the second, where Iris waits!", "Dragon types are weak to Ice-type moves, and to "
                  "Dragon-type moves too!"]),
        9: _say("Veteran by the stairs", "Advancing or retreating is up to you. But if you proceed, prepare yourself! Moving "
                "forward halfheartedly is disrespectful to your Pokemon!"),
        **{n: {"text": name, "action": "EVENT", "condition": ["not:w1_gym_" + flag], "event": {
                "lines": [line], "battle": _w1(tid), "flag": "w1_gym_" + flag}}
           for n, tid, name, flag, line in ((0, 272, "Ace Trainer Tom", "tom", "You've come this far up the dragon? Then battle!"),
                                            (1, 271, "Ace Trainer Jose", "jose", "The dragon's path is long. Let's see if you can go on!"),
                                            (2, 265, "Ace Trainer Olwen", "olwen", "Dragons are strong and proud. So am I!"),
                                            (3, 270, "Ace Trainer Webster", "webster", "This is the Unova region's strongest trial!"),
                                            (5, 266, "Ace Trainer Clara", "clara", "Only the worthy reach the second dragon!"),
                                            (6, 275, "Veteran Kim", "kim", "Show me your strength, young one!"),
                                            (7, 267, "Ace Trainer Dara", "dara", "Let's see if you can tame a dragon!"))}},
        {}, (21, 16),
        extra_people=[(27, 3, [{"text": "Iris", "action": "EVENT", "_look": "sheet:w1_c92.png", "condition": ["not:past_badge_legend"], "event": {
                          "lines": ["Iris: Hiya! I'm Iris, the Gym Leader here! Me and my dragons are super strong - let's battle "
                                    "with everything we've got!"],
                          "battle": _w1(132, name="Iris", sprite="iris.png", rewards={"balls": 4, "TM044": 1}, **{"class": "GYM_LEADER"},   # (White's Leader, Jordan 11-29; BW: TM82 Dragon Tail)
                                        dialogue={"player_won": ["Iris: Wow! You and your Pokemon are amazing! Here - the Legend "
                                                                 "Badge, and this TM: TM044 Dragon Tail!"]}),
                          "flag": "past_badge_legend"}},
                       _say("Iris ", "Iris: That Legend Badge is a keepsake of our battle. Go on to the Pokemon League!",
                            condition=["past_badge_legend"], _look="sheet:w1_c92.png")])])
    gym["title"] = "Opelucid Gym"
    rooms = {
        "gym": gym,
        "center": _past_center(122, (41, 44), 3, {0: {"text": "Shop", "action": "SHOP"}}),
        "drayden": room(123, {
            0: {"text": "Drayden", "action": "EVENT", "condition": ["w1_dark_stone"], "event": {
                "lines": ["Drayden: What will it accomplish to separate the worlds of people and Pokemon? The way we live now, "
                          "with different beings understanding and forgiving each other, is surely right.",
                          "Drayden: You've come to challenge the Gym? Iris, the Gym Leader, will be waiting for you there."],
                "flag": "w1_ope_drayden_met",
                "done": ["Drayden: Iris will be waiting for you at the Gym."]}},
            1: _say("Iris  ", "Iris: Everyone, people and Pokemon, can get along and be happy. That's awesome!", "Iris: You're here to battle me? Okay! I'll head back to the Gym - come find me!", _look="sheet:w1_c92.png")},
            {}, (34, 31), stairs={124: ("^", "ROOM:drayden_2f")}),
        "drayden_2f": room(124, {
            0: _say("Iris's coach", "I am coaching Iris. But, honestly, she's been stronger than me ever since she came here!"),
            2: _say("Girl upstairs", "If a Pokemon holds a Ring Target, it can be hit even by a move that would usually have no "
                    "effect.")}, {}, (34, 31), stairs={123: ("v", "ROOM:drayden")}),
        "house_ne": room(125, {}, {}, (40, 16), stairs={126: ("^", "ROOM:house_ne_2f")}),
        "house_ne_2f": room(126, {}, {}, (40, 16), stairs={125: ("v", "ROOM:house_ne")}),
        "house_w": room(127, {
            1: _say("Woman in the house", "If you have a lot of Props, it makes you want to put them on Pokemon - and then to take "
                    "part in a musical!"),
            2: _say("Girl in the house", "63... 64... Oh, I was counting all the kinds of Props for musicals. There are about 100!")},
            {}, (14, 36), stairs={128: ("^", "ROOM:house_w_2f")}),
        "house_w_2f": room(128, {
            0: _say("Man upstairs", "Just between you and me? I used to be part of Team Plasma. But it's strange when everyone "
                    "around you thinks the same way, isn't it?"),
            1: _say("Woman upstairs", "I'm really not very good as a Trainer. So maybe Team Plasma has the right idea...")},
            {}, (14, 36), stairs={127: ("v", "ROOM:house_w")}),
        "house_n": room(129, {
            0: _say("Boy in the house", "The more this city develops, the more futuristic it will become. I want to grow up quickly!"),
            1: _say("Old man in the house", "If I had cherished old things, they could have reminded me of old days..."),
            2: _say("Woman by the window", "Your Pokemon put in a great effort!")},
            {}, (41, 26), stairs={130: ("^", "ROOM:house_n_2f")}),
        "house_n_2f": room(130, {}, {}, (41, 26), stairs={129: ("v", "ROOM:house_n")}),
        "gate_w": room(131, {1: _say("Man eating", "Munch, munch... I am happy when I am eating! But when I don't get food, I am "
                                     "angry! Hungry and angry... similar words, no?")},
                       {}, (0, 46), exits_extra={348: ("<", "PAST_UNOVA_ROUTE_9")}),
        "gate_n": room(132, {0: _say("Guard", "This way leads to Victory Road. But if you don't have eight Badges, you cannot reach "
                                     "the end."),
                             1: _say("Ace Trainer in the gate", "The trembling before the Pokemon League is a tremor of "
                                     "excitement!"),
                             2: _say("Veteran in the gate", "Victory Road stands in the way of a challenge to the Pokemon League. "
                                     "You need serious skills to get through it.")}, {}, (46, 6), exits_extra={355: ("^", "PAST_UNOVA_ROUTE_10")}),
        "gate_e": room(133, {0: _say("Guard", "Trainers heading to Route 11, safe travels!")}, {}, (63, 46),
                       exits_extra={365: (">", "PAST_UNOVA_ROUTE_11")}),   # (part 15a: Route 11 two years ago)
    }
    ope = town(120, {
        0: _say("Gym guard", "A challenger? I'm sorry, but currently, our Gym Leader is at home.",
                condition=["not:w1_ope_drayden_met"]),
        1: _say("Old man in town", "If all Pokemon are released, Trainers and Gym Leaders will no longer exist. For better or "
                "worse, the world would surely change..."),
        2: _say("Black Belt in town", "I spent so many happy days training my Pokemon as we grew stronger together..."),
        3: _say("Youngster in town", "Hey hey! That person called N had the legendary Pokemon with him, so he has to be the "
                "legendary hero, right?"),
        4: _say("Girl in town", "...No way! Without Pokemon, I'll be too lonely and sad! But am I only using my Pokemon, then...?"),
        25: _say("Old man by the gate", "So, have we really been making our Pokemon suffer...?"),
        26: _say("Woman by the Gym", "The legendary Pokemon is the symbol of Unova. Does that mean Team Plasma is right? ...I "
                 "don't know.")},
        {}, {121: ("gym", "gym"), 122: ("center", "center"), 123: ("house", "drayden"), 125: ("house", "house_ne"),
             127: ("house", "house_w"), 129: ("house", "house_n"), 131: ("gate", "gate_w", "PAST_UNOVA_ROUTE_9"),
             132: ("house", "gate_n"), 133: ("gate", "gate_e", "PAST_UNOVA_ROUTE_11")},
        rooms, hidden={"44,51": "MAX_REPEL", "35,20": "ULTRA_BALL"}, title="Opelucid City (two years ago)")
    for r, t in (("center", "Pokémon Center"), ("drayden", "Drayden's House"), ("drayden_2f", "Drayden's House 2F"),
                 ("house_ne", "House"), ("house_ne_2f", "House 2F"), ("house_w", "House"), ("house_w_2f", "House 2F"),
                 ("house_n", "House"), ("house_n_2f", "House 2F"), ("gate_w", "Opelucid Gate"), ("gate_n", "Opelucid Gate"),
                 ("gate_e", "Opelucid Gate")):
        ope["rooms"][r]["title"] = t
    out["ope"] = ope
    return out


PAST_O = _past(_past_dragon)
# (Icirrus two years ago: east onto Route 8, by the file's edge)
for _x in range(48, 54):
    _put_char(PAST_F["ici"], _x, 32, ">")
PAST_F["ici"]["exits"][">"] = "PAST_UNOVA_ROUTE_8"
PAST_F["ici"]["edge_to"].update({"%d,32" % x: [x - 34, 30] for x in range(48, 54)})



# ---- 12c, part 12 (11-26): two years ago, Opelucid's north gate (132) onto Route 10 (355: White's own; its eight Badge
# Check Gates 356-363 - each opens with that gate's keepsake badge, Trio to Legend, as BW's checks - and the hall 364) and
# Black and White's own Victory Road (214 the mountainside; its caves 215-228 as its rooms, every door joined to its own
# partner by the file's warps; the Trial Chamber 229 and the way up to the League (214's top door) wait for part 13 with
# the League and N's Castle, questions/UNOVA.md 21). Cheren and Bianca on Route 10 and in the caves: story for later.
OUTSIDE_W1.update({**{z: 355 for z in range(356, 365)}, **{z: 214 for z in range(215, 229)}})
PAST_BADGES = ["past_badge_trio", "past_badge_basic", "past_badge_insect", "past_badge_bolt", "past_badge_quake",
               "past_badge_jet", "past_badge_freeze", "past_badge_legend"]
PAST_BADGE_NAMES = ["Trio", "Basic", "Insect", "Bolt", "Quake", "Jet", "Freeze", "Legend"]


def _door_of(z, warp):
    return next(d for d in GEO[str(z)]["doors"] if d["warp"] == warp)


def _past_victory():
    out = {}
    # Route 10's gates: each a room after the last, its way on barred till that badge
    gates = {}
    for i, z in enumerate(range(356, 364)):
        up = next(d for d in GEO[str(z)]["doors"] if d["to"] == z + 1)
        badge, name = PAST_BADGES[i], PAST_BADGE_NAMES[i]
        g = room(z, {0: [_say("Badge Check guard", "This is Badge Check Gate %d. Only Trainers with the %s Badge may pass."
                              % (i + 1, name), condition=["not:" + badge]),
                         _say("Badge Check guard ", "You have the %s Badge! Please, go on through." % name,
                              condition=[badge])]},
                 {}, (82, 11) if i == 0 else None,
                 stairs={**({z - 1: ("v", "ROOM:gate%d" % i)} if i else {}), z + 1: ("^", "ROOM:gate%d" % (i + 2))})
        g["barred"] = [{"tiles": [[x, up["y"]] for x in range(up["x"], up["x"] + max(1, up["w"]))] +
                                 [[d["x"], d["y"]] for d in GEO[str(z)]["doors"] if d["to"] == z + 1 and d is not up],
                        "until": {"flag_condition": badge}, "look": "unseen",
                        "lines": ["Badge Check guard: You need the %s Badge to pass this gate!" % name]}]
        g["title"] = "Badge Check Gate %d" % (i + 1)
        gates["gate%d" % (i + 1)] = g
    hall = room(364, {}, {}, None, stairs={363: ("v", "ROOM:gate8")}, exits_extra={214: ("^", "PAST_VICTORY_ROAD")})
    hall["title"] = "Victory Road Gate"
    gates["gate9"] = hall
    if True:   # (the first gate's way down: out to the route, not to a room before it)
        gates["gate1"]["exits"]["v"] = "OUT:82,11"
    r10 = route(355, {
        0: _story_battle("Cheren", (588, 589, 590), "w1_r10_cheren",   # (part 27: BW's last rival battle before the League - n0)
                         ["Cheren: {player_name}. We've both got all eight Badges. Before the League... battle me. I want "
                          "to know what I've gained on this journey."],
                         ["Cheren: ...I see. Being strong isn't everything. I think I understand now."],
                         cond=["past_badge_legend"],
                         after=["Cheren: Go on. Victory Road is past the Badge Check Gates. I'll be right behind you."]),
        8: [_say("Bianca", "Bianca: Cheren! {player_name}! Wait for me!", condition=["past_badge_legend", "not:w1_r10_cheren"],
                 _look=RIVAL_SHEET["Bianca"]),
            {"text": "Bianca ", "action": "EVENT", "_look": RIVAL_SHEET["Bianca"], "condition": ["w1_r10_cheren"], "event": {
                "lines": ["Bianca: That was some battle! Here, let me heal your Pokemon.", "Your Pokemon were fully healed!",
                          "Bianca: And take these too - for the battles ahead!", "{player_name} received 3 Max Revives!"],
                "heal": True, "gift_item": {"MAX_REVIVE": 3}, "flag": "w1_r10_bianca",
                "done": ["Bianca: Good luck at the League! We'll cheer for you!"]}}],
        10: _pball("Poke Ball in the north grass", "DAWN_STONE", "r10_dawn_stone", "a Dawn Stone"),
        11: _pball("Poke Ball by the east gate", "FULL_RESTORE", "r10_full_restore", "a Full Restore"),
        13: _pball("Poke Ball on the bridge", "TM172", "r10_tm172", "TM172 Roar"),
        16: _pball("Poke Ball by the trees", "HYPER_POTION", "r10_hyper_potion", "a Hyper Potion"),
        17: _pball("Poke Ball in the west", "FULL_HEAL", "r10_full_heal", "a Full Heal")},
        {}, exits={"v": ("PAST_OPELUCID_CITY", [(x, 31) for x in range(14, 17)])},
        trainers={1: "Battle Girl Amy", 2: "Black Belt Corey", 3: "Hiker Bret", 4: "Ace Trainer Johan", 5: "Ace Trainer Cheyenne",
                  6: "Veteran Chester", 7: "Veteran Karla"},
        hidden={"17,16": "MAX_POTION"},
        rooms=gates, inside={"82,11": "gate1"}, title="Route 10 (two years ago)")
    _doors(r10, r10["inside"])
    out["r10"] = r10

    # Victory Road: the mountainside and its caves
    cave_people = {
        215: {0: _pball("Poke Ball in the cave", "MAX_REVIVE", "vr_max_revive", "a Max Revive")},
        216: {}, 217: {}, 218: {}, 219: {}, 220: {0: _pball("Poke Ball up the ledges", "RARE_CANDY", "vr_rare_candy", "a Rare Candy")},
        221: {}, 222: {}, 223: {1: _pball("Poke Ball by the wall", "TM078", "vr_tm078", "TM078 Dragon Claw")},
        224: {2: _pball("Poke Ball in the corner", "CALCIUM", "vr_calcium", "a Calcium")}, 225: {}, 226: {}, 227: {},
        228: {0: _story_battle("Cheren", (591, 592, 593), "w1_vr_cheren",   # (part 27: after the Hall of Fame, once a day - n0)
                               ["Cheren: {player_name}. I'm testing myself here, on Victory Road. Battle me!"],
                               ["Cheren: ...You're still ahead of me. Come back tomorrow - I'll be stronger."],
                               cond=["w1_cheren_vr"], daily=["Cheren: Once a day is enough. Come back tomorrow."])}}
    cave_battles = {216: (0, 244, "Ace Trainer Shanta"), 217: (0, 251, "Veteran Tiffany"), 218: (0, 245, "Ace Trainer Cathy"),
                    221: (0, 246, "Ace Trainer Dwayne"), 223: (0, 248, "Black Belt Tyrone"), 224: (0, 249, "Doctor Logan"),
                    226: (0, 247, "Ace Trainer David"), 227: (0, 250, "Veteran Martell")}
    cave_hidden = {217: {"7,11": "HYPER_POTION"}, 219: {"3,9": "ULTRA_BALL"}, 222: {"16,10": "MAX_REVIVE", "25,18": "MAX_POTION"},
                   224: {"6,9": "REVIVE"}, 227: {"20,24": "FULL_HEAL", "16,12": "CARBOS"}}
    for z, (n, tid, name) in cave_battles.items():
        cave_people[z][n] = {"text": name, "action": "EVENT", "condition": ["not:w1_vr_%d" % tid], "event": {
            "lines": ["Victory Road is the last trial before the League. Show me what you've got!"], "battle": _w1(tid),
            "flag": "w1_vr_%d" % tid}}
    caves, inside = {}, {}
    for z, people in cave_people.items():
        doors = GEO[str(z)]["doors"]
        outs = [d for d in doors if d["to"] == 214]
        first = _door_of(214, outs[0]["to_warp"]) if outs else None
        letters = iter(["^", "<", ">", "+", "-"])
        stairs = {d["to"]: (next(letters), "ROOM:cave%d" % d["to"]) for d in doors if 215 <= d["to"] <= 228}
        c = room(z, people, {}, (first["x"], first["y"]) if first else None, stairs=stairs)
        for k, d in enumerate(outs[1:]):   # (a second way back out: its own mat, to its own door on the mountainside)
            L = ["w", "u", "n"][k]
            p = _door_of(214, d["to_warp"])
            c["art"][d["y"]] = c["art"][d["y"]][:d["x"]] + L + c["art"][d["y"]][d["x"] + 1:]
            c["exits"][L] = "OUT:%d,%d" % (p["x"], p["y"])
        if z in cave_hidden:
            c["hidden"] = cave_hidden[z]
        c["title"] = "Victory Road"
        c["split"] = True   # (a cave's doors can open onto its own separate ledges: each a way in)
        caves["cave%d" % z] = c
    for d in GEO["214"]["doors"]:
        if 215 <= d["to"] <= 228:
            inside["%d,%d" % (d["x"], d["y"])] = "cave%d" % d["to"]
    vr = route(214, {
        0: _say("Veteran on the mountainside", "You can slide down the cliffs here at Victory Road! It takes some nerve the first "
                "time, but it's fun!"),
        7: _say("Ranger by the cliff", "It looks like there's an item down there... But it's such a long way! Do you have the "
                "courage?"),
        1: _pball("Poke Ball on the ledge", "FULL_RESTORE", "vr_full_restore", "a Full Restore"),
        2: _pball("Poke Ball on the high path", "TM147", "vr_tm147", "TM147 Wild Charge"),
        3: _pball("Poke Ball by the west caves", "NUGGET", "vr_nugget", "a Nugget"),
        8: _pball("Poke Ball in the east", "TM087", "vr_tm087", "TM087 Taunt"),
        9: _pball("Poke Ball below the summit", "FULL_HEAL", "vr_full_heal", "a Full Heal")},
        {}, exits={"v": ("PAST_UNOVA_ROUTE_10", [(31, 74), (32, 74), (33, 74)])},   # (the file's door (32, 75) sits in the cliff:
                                                                                #  the way down at its foot)
        rooms=caves, inside=inside, title="Victory Road (two years ago)")
    _doors(vr, vr["inside"])
    vr["split"] = True   # (the mountainside's ledges and paths, joined by its caves)
    vr["landings"] = [_twist_land(214, d["warp"]) for d in GEO["214"]["doors"] if 215 <= d["to"] <= 228]   # (each part of the
    #  mountainside is also reached out of a cave: where you land coming out of each one; unova_b12c 26 walks the whole chain)
    out["vr"] = vr
    return out


PAST_V = _past(_past_victory)



# ---- 12c, part 13 (11-26): two years ago, the Pokemon League as Black and White have it (questions/UNOVA.md 21): Victory
# Road's summit door onto the forecourt (136: White's own; the Center 146), the plaza 137 (Black 2's grid: its statue's lift
# once the four are beaten), the Elite Four's rooms 140-143 (White's own, on rails: the file's stairways come through as
# gaps, so each climb is laid along the column of its stair trigger - Black 2's rooms are the same single climb), the chamber
# 138 and the Champion's room 144: N has just beaten Alder; N's Castle rises (w1_castle_rose) and the stairway 139 climbs to
# its gate - N's Castle itself (264-278: Reshiram, N with Zekrom, Ghetsis) and Alder's battle after are part 14. White's Elite
# Four teams (Lv 48: the climax's own levels follow, N 50-52, Ghetsis 52); the Hall of Fame 145 waits for the end.
OUTSIDE_W1.update({137: 65535, 146: 136, 140: -1, 141: -1, 142: -1, 143: -1, 138: -1, 144: -1, 139: -1, 145: -1})
_PAST_E4 = [("Shauntal", 140, 228, 15, "w1_c93.png",
             ["Shauntal: \"Eyes brimming with dark flame...\" Oh! That's part of a novel I'm writing. I'm Shauntal of the Elite Four.",
              "Shauntal: The way you and your Pokemon look at each other... There's a story there. Let me read it!"],
             ["Shauntal: S-sorry! First, I must apologize to my Pokemon... It's not your fault! This is how battles always go."]),
            ("Grimsley", 141, 230, 15, "w1_c94.png",
             ["Grimsley: Man oh man... Challengers coming one right after another today. Well, no matter.",
              "Grimsley: I am Grimsley of the Elite Four, and I will fulfil my duty."],
             ["Grimsley: Whether or not luck smiles on you, only results matter. And a loss is a loss."]),
            ("Caitlin", 143, 231, 11, "w1_c96.png",
             ["Caitlin: ...You woke me. I am Caitlin of the Elite Four. I won't hold back, so neither should you."],
             ["Caitlin: You and your Pokemon are wonderful. Like a dream..."]),
            ("Marshal", 142, 229, 15, "w1_c95.png",
             ["Marshal: Greetings, challenger. My name is Marshal. I'm training under my mentor, Alder.",
              "Marshal: My mentor sees your potential as a Trainer. Let me test it!"],
             ["Marshal: Whew! Well done! As your battles continue, aim for even greater heights!"])]
_PAST_E4_FLAGS = ["w1_e4_" + n.lower() for n, *_r in _PAST_E4]


def _climb(r, col, top, bottom):
    """An Elite Four room's stairway (its rails don't come through): one tile wide along col, from the top platform down to
    the floor by the door, every tile of it a deck ("|", the highest surface under it, as Black 2's rooms' _high_walk)."""
    rows = [list(x) for x in r["art"]]
    for y in range(top, bottom + 1):
        if rows[y][col] == "c":
            rows[y][col] = "."
    r["art"] = ["".join(x) for x in rows]
    return _high_walk(r, bottom)


def _past_league():
    out = {}
    rooms = {}
    for name, z, tid, col, sheet, intro, won in _PAST_E4:
        flag = "w1_e4_" + name.lower()
        r = room(z, {0: [{"text": name, "action": "EVENT", "_look": "sheet:" + sheet, "condition": ["not:" + flag], "event": {
                              "lines": intro, "battle": _w1(tid, sprite=name.lower() + ".png", dialogue={"player_won": won}), "flag": flag}},
                         _say(name + " ", "%s: You've beaten me. Go on: the statue in the plaza will carry you onward." % name,
                              condition=[flag], _look="sheet:" + sheet)]},
                 {}, (0, 0), stairs={137: ("v", "ROOM:plaza")})
        tr = sorted(GEO[str(z)]["triggers"], key=lambda t: t["y"])
        _climb(r, col, tr[0]["y"], tr[-1]["y"])
        r["title"] = "%s's room" % name
        rooms[name.lower()] = r
    plaza = room(137, {}, {}, (31, 45), stairs={140: ("1", "ROOM:shauntal"), 141: ("g", "ROOM:grimsley"),
                                                143: ("h", "ROOM:caitlin"), 142: ("i", "ROOM:marshal")})
    plaza["title"] = "Pokémon League"
    _put_char(plaza, 39, 33, ".")   # (as Black 2's: Caitlin's door a tile past the rail's end)
    _put_char(plaza, 31, 44, "!")
    plaza["signs"] = [["A statue of the Pokemon League."]]
    plaza["sign_events"] = {"31,44": {"text": "Statue", "action": "EVENT", "event": {
        "requires": _PAST_E4_FLAGS,
        "fail": ["The plaque reads: 'Overcome the four Elite Four, and the way to the Champion will open.'"],
        "lift": [["Down to the Champion", "chamber", 31, 84]], "ask": "THE STATUE"}}}
    chamber = room(138, {}, {}, (0, 0), stairs={144: ("^", "ROOM:champion")})
    chamber["title"] = "Pokémon League"
    champ = room(144, {
        1: [_say("Alder", "Alder: I... I lost. I should have been able to show that boy the bond between me and my Pokemon...",
                 condition=["w1_castle_rose", "not:w1_ghetsis_beaten"]),
            {"text": "Alder ", "action": "EVENT", "condition": ["w1_ghetsis_beaten", "not:past_beat_alder"], "event": {
                "lines": ["Alder: So you stopped N, and Ghetsis too. Thank you. ...Now, will you battle me? As a Champion who "
                          "has seen what you can do, I want to know your strength for myself!"],
                "battle": _w1(407, name="Alder", sprite="alder.png", **{"class": "CHAMPION"},
                              dialogue={"player_won": ["Alder: Ha! Wonderful! You're the real thing! Go on, up the walkway: to the "
                                                       "Hall of Fame!"]}),
                "flag": "past_beat_alder"}},
            _say("Alder  ", "Alder: Go on to the Hall of Fame. You've earned it!", condition=["past_beat_alder"])],
        3: _say("Cheren", "Cheren: I'll look after Alder. You go on.", condition=["w1_castle_rose"])},
        {}, (0, 0), stairs={138: ("v", "ROOM:chamber"), 139: ("^", "ROOM:stairway")})
    champ["scenes"] = [{"trigger": "enter", "condition": ["not:w1_castle_rose"], "flag": "w1_castle_rose", "cast": [], "call": [
        "In the Champion's room, Alder kneels beside his fallen Pokemon. Before him stands N, and the great white dragon Reshiram.",
        "N: Alder has been defeated. I am the Champion now - and with Reshiram at my side, I will bring forth a world for Pokemon alone!",
        "N: If you would stop me, you must become a hero too. Come - if your Dark Stone answers you, the black dragon will awaken.",
        "The ground shakes! A vast castle bursts up out of the earth, swallowing the League in its walls...",
        "N: My castle. Come to the top, and we will settle this. Truth and ideals - and the future of Pokemon!",
        "N leapt onto Reshiram's back and flew off into the castle.",
        "Cheren: {player_name}! Are you all right? ...I'll look after Alder. You go on: the stairway behind the throne climbs to "
        "the castle!"]}]
    _r0 = champ["art"][0]   # (the file's door up to the stairway sits a tile west of the 3-wide hall it opens from)
    champ["art"][0] = _r0[:14] + "c^^^" + _r0[18:]
    champ["title"] = "Champion's room"
    stair = room(139, {}, {}, (0, 0), stairs={144: ("v", "ROOM:champion")}, exits_extra={264: ("^", "PAST_N_CASTLE")})
    stair["barred"] = [{"tiles": [[d["x"], d["y"]] for d in GEO["139"]["doors"] if d["to"] == 264], "look": "unseen",
                        "until": {"flag_condition": "w1_castle_rose"},
                        "lines": ["N's Castle looms above. Its great doors are shut fast... for now."]}]
    stair["title"] = "Stairway to N's Castle"
    hof = room(145, {}, {}, (0, 0))
    hof["title"] = "Hall of Fame"
    _put_char(hof, 8, 19, "v")
    hof["exits"] = {"v": "ROOM:champion"}
    hof["scenes"] = [{"trigger": "enter", "condition": ["past_beat_alder", "not:past_hall_of_fame"], "flag": "past_hall_of_fame",
                      "cast": [], "call": ["Alder: This is the Hall of Fame. Your team will be recorded here forever!"],
                      "event": {"scene": "hall_of_fame", "travel": "NUVEMA_TOWN", "land": ["lab", 6, 12], "flag": "past_hall_of_fame",
                                "lines": ["...The memory fades. Your C-Gear hums, and you're back in Nuvema, today."]}}]
    champ["links"] = {"16,6": ["hof", 8, 17]}
    champ["barred"] = [{"tiles": [[16, 6]], "until": {"flag_condition": "past_beat_alder"}, "look": "unseen",
                        "lines": ["The way to the Hall of Fame is closed."]}]
    rooms.update({"plaza": plaza, "chamber": chamber, "champion": champ, "stairway": stair, "hof": hof,
                  "center": room(146, {2: {"text": "Pokémon Center", "action": "HEAL"}, 1: {"text": "Shop", "action": "SHOP"},
                                       3: _say("Clerk", "Stock up! Past here there's no turning back till it's over.")},
                                 {}, (18, 47))})
    rooms["center"]["title"] = "Pokémon Center"
    lg = town(136, {0: _say("Veteran at the door", "Beyond here is the Pokemon League. Only the strongest Trainers make it this far."),
                    1: _say("Veteran by the steps", "The Elite Four wait inside, and after them the Champion. Good luck!")},
              {}, {137: ("house", "plaza"), 146: ("center", "center"), 214: ("gate", None, "PAST_VICTORY_ROAD")}, rooms,
              title="Pokémon League (two years ago)")
    out["lg"] = lg
    return out


PAST_L = _past(_past_league)
# (Victory Road two years ago: its summit door up to the League)
_put_char(PAST_V["vr"], 31, 13, "^")
PAST_V["vr"]["exits"]["^"] = "PAST_POKEMON_LEAGUE"



# ---- 12c, part 14 (11-26): two years ago, N's Castle (White's 264-278, questions/UNOVA.md 21: BW's ending). The entrance
# hall 264 (the Gym Leaders hold off the Sages: six Sages and eight Leaders stand as White's file has them, part 21), and four floors of halls (265, 269, 273, 277) each with its rooms: 266-268
# (Anthea heals you, Concordia), 270-272 (the lab; a Grunt's Ultra Ball; one back to the League's Center), 274-276 (N's
# room), and the throne room 278: N calls Reshiram, your Dark Stone wakes as Zekrom (Lv 50, to catch), then N (White's
# 586: Reshiram's team) and Ghetsis (232). Alder after, in the Champion's room (White's 407), then the Hall of Fame: the end
# of the memory, home to today.
OUTSIDE_W1.update({265: 264, **{z: -1 for z in range(266, 279)}})


ZEKROM_PAST = {"text": "Zekrom", "action": "BOSS", "color": "RED", "_look": "mon:644",
               "condition": ["w1_throne_talked", "w1_dark_stone", "not:w1_zekrom_awakened"],
               "boss": {"id": 644, "name": "Zekrom", "level": 50, "victory_flag": "w1_zekrom_awakened", "is_shiny": True,
                        "lines": ["The Dark Stone flares with light... and wakes as Zekrom!", "Zekrom: Grrrrrraaaaaagh!"]}}


def _past_castle():
    out = {}
    hall = lambda z, people, ways: room(z, people, {}, None, stairs=ways)
    grunt = lambda label, line: _say(label, line)
    rooms = {
        "hall2": room(265, {}, {}, (43, 4), stairs={266: ("<", "ROOM:r266"), 267: ("^", "ROOM:r267"), 268: (">", "ROOM:r268"),
                                                    269: ("u", "ROOM:hall3")}),
        "r266": hall(266, {0: grunt("Grunt", "Our lord N proved that he is stronger than the Champion! Now many Trainers will "
                                    "follow his orders!"),
                           1: grunt("Grunt ", "Ha ha! We, Team Plasma, were using the Pokemon we took from others all along!")},
                     {265: ("v", "ROOM:hall2")}),
        "r267": hall(267, {0: {"text": "Anthea", "action": "EVENT", "event": {"heal": True, "lines": [
                                   "Anthea: I am Anthea... Trainer. Before you go to confront my lord N, please take a moment to rest...",
                                   "...", "Anthea: Ah, good. Both you and your Pokemon regained energy..."]}},
                           1: _say("Concordia", "Concordia: Our lord N was raised apart from people, among Pokemon that people had "
                                   "hurt. That is why he trusts only Pokemon...", "Concordia: Please. Show him what people and "
                                   "Pokemon can be together.")}, {265: ("v", "ROOM:hall2")}),
        "r268": hall(268, {0: grunt("Grunt", "We had been secretly building this castle for several years, by overworking "
                                    "Pokemon that we took away."),
                           1: grunt("Grunt ", "Everything is going perfectly, as Ghetsis of the Seven Sages calculated and "
                                    "planned."),
                           2: _pball("Poke Ball in the room", "MAX_POTION", "nc_max_potion", "a Max Potion")},
                     {265: ("v", "ROOM:hall2")}),
        "hall3": hall(269, {}, {265: ("v", "ROOM:hall2"), 270: ("<", "ROOM:r270"), 271: ("^", "ROOM:r271"),
                                272: (">", "ROOM:r272"), 273: ("u", "ROOM:hall4")}),
        "r270": hall(270, {0: _say("Scientist", "Ha ha! Now we can even infiltrate the Pokemon Storage System inside every "
                                   "Trainer's PC! If our king wills it, every Pokemon in it will be released!"),
                           1: _say("Scientist ", "Ah, our young wanderer! Are you surprised? This castle is the hub of Team "
                                   "Plasma's - no, Ghetsis's - plans.")}, {269: ("v", "ROOM:hall3")}),
        "r271": hall(271, {0: _gift("Grunt", ["My lord N entrusted some Pokemon to me. I've grown fond of them... Here. Take "
                                              "this.", "{player_name} received an Ultra Ball!"], "ULTRA_BALL", "w1_nc_ultra_ball",
                                    ["I wonder if my lord N is right after all..."]),
                           1: _pball("Poke Ball in the room", "MAX_REVIVE", "nc_max_revive", "a Max Revive")},
                     {269: ("v", "ROOM:hall3")}),
        "r272": hall(272, {0: grunt("Grunt", "This Pokemon has become attached to me. But to me, a Pokemon is just a tool..."),
                           1: _say("Pokemon", "Skreeree..."),
                           2: {"text": "Grunt by the door", "action": "EVENT", "event": {
                               "lines": ["Will you go back to the Pokemon League's Pokemon Center? ...Go!"],
                               "travel": "PAST_POKEMON_LEAGUE", "land": ["center", 6, 12]}}},
                     {269: ("v", "ROOM:hall3")}),
        "hall4": hall(273, {}, {269: ("v", "ROOM:hall3"), 274: ("<", "ROOM:nroom"), 275: ("^", "ROOM:r275"),
                                276: (">", "ROOM:r276"), 277: ("u", "ROOM:hall5")}),
        "nroom": hall(274, {0: _pball("Poke Ball among the toys", "RARE_CANDY", "nc_rare_candy", "a Rare Candy")},
                      {273: ("v", "ROOM:hall4")}),
        "r275": hall(275, {0: grunt("Grunt", "Somewhere far from here, two other teams drew too much attention to themselves. "
                                    "That's why their plans failed."),
                           1: _pball("Poke Ball in the room", "FULL_RESTORE", "nc_full_restore", "a Full Restore")},
                     {273: ("v", "ROOM:hall4")}),
        "r276": hall(276, {0: grunt("Grunt", "A Trainer who loved Pokemon until yesterday... will release Pokemon today."),
                           1: grunt("Grunt ", "If we take Pokemon by force, people rebel. But if we manipulate their hearts...")},
                     {273: ("v", "ROOM:hall4")}),
        "hall5": hall(277, {}, {273: ("v", "ROOM:hall4"), 278: ("^", "ROOM:throne")}),
        "throne": room(278, {
            0: [{"text": "N", "action": "EVENT", "_look": "sheet:w1_c103.png", "condition": ["w1_zekrom_awakened", "not:w1_n_beaten"],
                 "event": {"lines": ["N: Zekrom has chosen you... Then show me! Show me the depth of your determination!"],
                           "battle": _w1(586, name="N", sprite="n.png",
                                         dialogue={"player_won": ["N: ...Your conviction is stronger than mine. Zekrom chose "
                                                                  "you... and Reshiram and I..."]}),
                           "flag": "w1_n_beaten"}},
                _say("N ", "N: Was my formula incorrect?", condition=["w1_n_beaten"], _look="sheet:w1_c103.png")],
            1: [{"text": "Ghetsis", "action": "EVENT", "condition": ["w1_n_beaten", "not:w1_ghetsis_beaten"], "event": {
                     "lines": ["Ghetsis: You fool! N was nothing but a puppet - a freak without a human heart! I raised him to be "
                               "the hero who would let Team Plasma rule Unova!",
                               "Ghetsis: I will crush you myself! No one can stop me!"],
                     "battle": _w1(232, name="Ghetsis", dialogue={"player_won": ["Ghetsis: How... how could I lose to some "
                                                                                 "random Trainer?!"]}),
                     "flag": "w1_ghetsis_beaten"}},
                _say("Ghetsis ", "Ghetsis: ...", condition=["w1_ghetsis_beaten"])],
            2: _say("Alder", "Alder: You've taken shameful advantage of N and his sincere, heartfelt beliefs.",
                    condition=["w1_ghetsis_beaten"]),
            },
            {}, None, stairs={277: ("v", "ROOM:hall5")},
            extra_people=[(14, 31, ZEKROM_PAST),
                          (15, 41, _say("Cheren", "Cheren: I'll never forgive you. Using power for your selfish and evil purposes!",
                                        condition=["w1_ghetsis_beaten"]))]),   # (the file stands Cheren on Ghetsis's tile)
    }
    rooms["throne"]["scenes"] = [
        {"trigger": "enter", "condition": ["not:w1_throne_talked"], "flag": "w1_throne_talked", "cast": [], "call": [
            "N sits on the throne at the end of the hall.",
            "N: I have been waiting. Show me the depth of your determination!",
            "With a roar, the white dragon Reshiram bursts through the wall behind the throne! Its blazing fire dries the "
            "water lining the hall to nothing.",
            "Suddenly, the Dark Stone leaps out of your Bag! It floats in the air, drinking in the aura around it...",
            "N: The Dark Stone... It's Zekrom! It is testing you. Show it what you are!"]}]
    rooms["hall5"]["scenes"] = [
        {"trigger": {"zone": [20, 5, 26, 7]}, "condition": ["not:w1_ghetsis_door"], "flag": "w1_ghetsis_door", "cast": [], "call": [
            "Ghetsis stands before the throne room's doors.",
            "Ghetsis: Ah, you've come. My ambitions are about to be realized. Let's see if you have what it takes to be the hero!",
            "Ghetsis: Go on in. Lord N is waiting."]}]
    titles = {"hall2": "N's Castle 2F", "hall3": "N's Castle 3F", "hall4": "N's Castle 4F", "hall5": "N's Castle 5F",
              "throne": "Throne Room", "nroom": "N's Room"}
    for k, r in rooms.items():
        r["title"] = titles.get(k, "N's Castle")
    # (the entrance hall as White's file stands it: six Sages in a row (n0-5), and the eight Leaders who burst in (n6-13,
    # shown once the scene has played: flag 601) - Lenora, Burgh, Elesa, Clay, Skyla, Brycen, Iris and Drayden by their
    # sheets. As in Black and White nobody here is fought: the Leaders hold the Sages while you climb)
    sage_lines = {0: ("Sage: Gym Leaders... You cannot stop what Ghetsis has set in motion."),
             1: ("Sage: Our king N will change this world. Your interference is meaningless."),
             2: ("Sage: Hmph. You may hold us here, but the castle has already risen."),
             3: ("Sage: Team Plasma's ideals will spread across all of Unova!"),
             4: ("Sage: Go, then. Lord N awaits you on his throne."),
             5: ("Sage: The Seven Sages will not be moved by children and Gym Leaders!")}
    sages = {n: _say("Sage" + " " * n, line) for n, line in sage_lines.items()}   # (labels kept unique)
    leaders = [(86, "Lenora", "Lenora: We'll hold these Sages right here. Go on - the castle is yours to climb!"),
               (87, "Burgh", "Burgh: Leave the Sages to us! Go on - stop N!"),
               (88, "Elesa", "Elesa: Don't look back. We've got this covered."),
               (89, "Clay", "Clay: Hmph! These old fellas ain't goin' anywhere. Get movin'!"),
               (90, "Skyla", "Skyla: Fly on up there and set things right!"),
               (91, "Brycen", "Brycen: The Sages will not pass us. Your battle lies above."),
               (92, "Iris", "Iris: Go get N! We'll keep these guys right here!"),
               (180, "Drayden", "Drayden: Face what lies ahead, Trainer. We will deal with the Sages.")]
    ldr = [(x, 14, _say(name, line, condition=["w1_castle_sages"], _look="sheet:w1_c%d.png" % c))
           for x, (c, name, line) in zip((18, 20, 22, 24, 26, 28, 30, 32), leaders)]
    entry = route(264, sages, {}, exits={"v": ("PAST_POKEMON_LEAGUE", [(25, 20)])}, extra_people=ldr,
                  scenes=[{"trigger": "enter", "condition": ["not:w1_castle_sages"], "flag": "w1_castle_sages", "cast": [], "call": [
                      "Six of the Seven Sages bar the way into N's Castle!",
                      "Then the Gym Leaders burst in behind you - Lenora, Burgh, Elesa, Clay, Skyla, Brycen, Iris and Drayden!",
                      "Burgh: Leave the Sages to us! Go on - stop N!"]}],
                  rooms=rooms, inside={"43,4": "hall2"}, title="N's Castle (two years ago)")
    _doors(entry, entry["inside"])
    out["castle"] = entry
    return out


PAST_N = _past(_past_castle)



# ---- 12c, part 15a (11-26): two years ago, east of Opelucid: Route 11 (365, its trailer 367: Black 2's grid and joins),
# Village Bridge (255: White's own; its houses 256-259 and 261, the rest house; the gates 366 west / 369 east), Route 12
# (368, Black 2's grid) and Lacunosa Town (406-411: Black 2's grid; as Black and White, its people are out by day and indoors
# by night - the file's day / night flags as "time:night" conditions). Route 13, Undella and the bay are part 15b; Village
# Bridge's house 260 (BW's moving-in story) and the room under the bridge 262 wait.
OUTSIDE_W1.update({367: 365, 366: 255, 369: 255, 256: 255, 257: 255, 258: 255, 259: 255, 260: 255, 261: 255, 262: 255,
                   407: 406, 408: 406, 409: 406, 410: 406, 411: 406})
DAY, NIGHT = ["not:time:night"], ["time:night"]


GEO_W1["255"] = dict(GEO_W1["255"], rows=[r[:96] for r in GEO["255"]["rows"]])   # (Village Bridge: White's import has only
#  the banks below the bridge; its deck and houses walk on Black 2's rows - the same bridge, every door where White's file has it)


def _past_far_east():
    out = {}
    r11 = route(365, {
        4: _pball("Poke Ball by the gate", "HYPER_POTION", "r11_hyper_potion", "a Hyper Potion"),
        5: _pball("Poke Ball on the cliff", "TM157", "r11_tm157", "TM157 Overheat"),
        6: _pball("Poke Ball by the river", "PROTECTOR", "r11_protector", "a Protector")},
        {}, exits={"<": ("PAST_OPELUCID_CITY", [(6, y) for y in range(14, 17)]), ">": ("PAST_VILLAGE_BRIDGE", [(55, y) for y in range(14, 17)])},
        trainers={0: "Backpacker Talon", 1: "Backpacker Corin", 2: "Pokemon Ranger Crofton", 3: "Pokemon Ranger Thalia"},
        hidden={"15,19": "HYPER_POTION", "17,8": "MAX_REVIVE"},
        rooms={"trailer": room(367, {0: _say("Ranger by the trailer", "Yahoo! There's an awful lot of nothing around here, isn't "
                                               "there?")}, {}, (39, 12))},
        inside={"39,12": "trailer"}, title="Route 11 (two years ago)")
    r11["rooms"]["trailer"]["title"] = "Trailer"
    _doors(r11, r11["inside"])
    r11["barred"] = [{"tiles": [[x, 12] for x in range(44, 49)], "until": {"item_condition": "WATERFALL"}, "look": "unseen",
                      "lines": ["The bank's too steep to climb. The way up is the falls: Waterfall!"]}]
    out["r11"] = r11

    sandwich = lambda label, line: _say(label, line.replace("{0109}", "Village"))
    houses = {
        "house_1": room(256, {0: _say("Old man", "Wahaha. Isn't this a beautiful bridge? It was built when my great-great-great-"
                                      "grandfather was a boy."),
                              1: _say("Boy", "My grandpa is a stonecutter for Village Bridge!"),
                              2: _say("Woman", "A long time ago, the river overflowed, and all the houses were washed away. So "
                                      "people built their houses on the bridge.")}, {}, (14, 27)),
        "bakery": room(257, {0: _say("Woman at the table", "I'm totally hooked on Village Sandwiches! We moved closer to the shop "
                                     "so I could eat there every day."),
                             1: _say("Man", "Thanks to the elderly man next door who takes care of it, the bridge always looks "
                                     "great."),
                             2: _say("Boy with a book", "Village Bridge is the oldest bridge in Unova. It says so right here in my "
                                     "book!")}, {}, (21, 27)),
        "waders": room(258, {0: {"text": "Hip Waders fisherman", "action": "EVENT", "event": {"world": "unova_story", "daily_catch": {
                                 "key": "w1_hip_waders", "species": [550, 318, 183, 418, 118, 129, 339, 592],
                                 "gift": {"NET_BALL": 3, "DIVE_BALL": 2},
                                 "ask": ["Yo! Member No. 2! I'll announce the Official Hip Waders Catch of the Day!",
                                         "The Pokemon we're fishing for today is {species}! Catch one today and show it to me!"],
                                 "won": ["Oh! A great {species}! Take these!"],
                                 "done": ["Today's a new day tomorrow, with a new Official Catch of the Day!"]}}}}, {}, (68, 27)),
        "house_4": room(259, {0: _say("Woman with a Soda Pop", "Soda Pop tastes even better when I drink it on the bridge."),
                              1: _say("Krokorok", "Buuuurp!"),
                              2: _say("Man by the window", "The uneven hills of Route 12 are great for training!")}, {}, (28, 27)),
        "under": room(262, {}, {}, (77, 46)),   # (part 30: the room under the bridge - nobody in it in White's file)
        "moving": room(260, {   # (part 30: BW's moving-in house - the man and his Patrat leave; after the Hall of Fame a couple
            #  looks round (the file's flags 836 / 837))
            0: _say("Man with his bags", "I will look for a new start! Patrat and I can do it together! Thank you, Village Bridge, "
                    "for making us who we are... and farewell!", condition=["not:past_hall_of_fame"]),
            1: _say("Patrat", "Patpat!", condition=["not:past_hall_of_fame"]),
            2: _say("Patrat ", "Patpat!", condition=["not:past_hall_of_fame"]),
            3: _say("Patrat  ", "Patpat!", condition=["not:past_hall_of_fame"]),
            4: _say("Patrat   ", "Patpat!", condition=["not:past_hall_of_fame"]),
            5: _say("Woman looking round", "Doesn't this house have great atmosphere? And it's on the bridge! We can move in "
                    "right away?!", condition=["past_hall_of_fame"]),
            6: _say("Man looking round", "Doesn't this room kind of smell like Patrat? ...I'd prefer a nice big villa in "
                    "Undella Town!", condition=["past_hall_of_fame"])}, {}, (76, 27)),
        "rest": room(261, {0: {"text": "Woman in the rest house", "action": "EVENT", "event": {"heal": True, "lines": [
                               "Oh, your Pokemon look pretty tired. Don't be shy. Take a nice long rest!", "...",
                               "Both you and your Pokemon are healthy and energetic!"]}}}, {}, (83, 27)),
        "gate_w": room(366, {0: _say("Gate guard", "As its name suggests, Village Bridge is a village like a bridge... No, a bridge "
                                     "like a village..."),
                             1: _say("Woman in the gate", "Pokemon love Village Sandwiches, too. A Berry topping is crucial to the "
                                     "taste.")}, {}, (2, 31), exits_extra={365: ("<", "PAST_UNOVA_ROUTE_11")}),
        "gate_e": room(369, {0: _say("Worker in the gate", "...I'm sorry. I forgot my uniform."),
                             1: _say("Old man in the gate", "It's difficult to decide which Pokemon is the best for my grandchild to "
                                     "meet first."),
                             2: _say("Girl in the gate", "My grandpa is going to catch a Pokemon for me!")},
                       {}, (93, 31), exits_extra={368: (">", "PAST_UNOVA_ROUTE_12")}),
    }
    for r, t in (("house_1", "House"), ("bakery", "Village Bridge Restaurant"), ("waders", "House"), ("house_4", "House"),
                 ("moving", "House"), ("under", "Under the Bridge"), ("rest", "Rest House"), ("gate_w", "Bridge Gate"), ("gate_e", "Bridge Gate")):
        houses[r]["title"] = t
    vb = route(255, {
        0: sandwich("Woman by the restaurant", "I'd like a {0109} sandwich. That's my Pokemon's favorite!"),
        5: sandwich("Girl by the restaurant", "Both my Pokemon and I are craving a {0109} sandwich! Please!"),
        6: sandwich("Lady by the restaurant", "My Pokemon has gourmet tastes. I'd like a {0109} sandwich, please."),
        7: sandwich("Man by the restaurant", "We're really hungry today. So, a large {0109} sandwich, please!"),
        1: _say("Swadloon", "Skwee weep..."), 2: _say("Krokorok", "Kroooko!"), 3: _say("Emolga", "Myu myuweee."),
        4: _say("Pikachu", "Pikaaaa!"),
        8: _say("Old man by the river", "During the day, I sunbathe. During the night, I moonbathe... Nature sinks into my body."),
        9: _say("Girl by the river", "My favorite thing to do nowadays is walking under the bridge!"),
        16: _say("Backpacker on the bridge", "I will cross all the bridges in Unova!"),
        19: _say("Derleth", "Derleth: Fweet fweet... Fweeeeeet fweet fweet..."),
        18: _say("Aickman", "Aickman: How about this? This sound! Doesn't it get to your heart? Your mind?"),
        17: _say("Russo", "Russo: La la la la la... Testing... Check one, check two."),
        15: _say("Koontz", "Koontz: Singing gives life to my spirit. Will you listen to the voice of my spirit?"),
        10: _pball("Poke Ball on the bank", "CALCIUM", "vb_calcium", "a Calcium"),
        11: _pball("Poke Ball by the river", "ULTRA_BALL", "vb_ultra_ball", "an Ultra Ball")},
        {}, exits={}, trainers={12: "School Kid Serena", 13: "Scientist Shannon"},
        hidden={"32,45": "LEFTOVERS", "83,13": "HP_UP", "85,8": "FULL_RESTORE"},
        rooms=houses, inside={"14,27": "house_1", "21,27": "bakery", "28,27": "house_4", "68,27": "waders", "76,27": "moving", "77,46": "under", "83,27": "rest",
                              "2,31": "gate_w", "93,31": "gate_e"},
        title="Village Bridge (two years ago)")
    _doors(vb, vb["inside"])
    out["vb"] = vb

    r12 = route(368, {
        6: _pball("Poke Ball by the gate", "FULL_HEAL", "r12_full_heal", "a Full Heal"),
        7: _pball("Poke Ball on the hill", "TM119", "r12_tm119", "TM119 Energy Ball"),
        8: _pball("Poke Ball up the slope", "REVIVE", "r12_revive", "a Revive")},
        {}, exits={">": ("PAST_LACUNOSA_TOWN", [(63, y) for y in range(25, 32)]), "<": ("PAST_VILLAGE_BRIDGE", [(7, y) for y in range(14, 17)])},
        trainers={0: "Backers Fey & Sue", 1: "Backers Fey & Sue", 2: "School Kid Jem", 3: "School Kid Ann", 4: "Pokemon Breeder Eustace",
                  5: "Pokemon Breeder Ethel"},
        hidden={"46,14": "TINY_MUSHROOM", "27,5": "TINY_MUSHROOM", "45,8": "BIG_MUSHROOM", "52,14": "TINY_MUSHROOM"},
        title="Route 12 (two years ago)")
    r12["edge_to"] = {"63,%d" % y: [1, y] for y in range(25, 32)}
    out["r12"] = r12

    hole = "At night, a scary monster comes out of the big hole, so you have to go home and be good!"
    fish = "Along the road ahead, there is a coastline that fishing fans love. Whirrrrr... plunk!"
    tales = "My grandma loves to tell old stories. She makes me listen to her long stories all the time!"
    ideas = "There are a lot of people in the world, and there are just as many different characteristics and ideas."
    lac_rooms = {
        "center": _past_center(407, (20, 24), 4, {
            1: {"text": "Shop", "action": "SHOP"},
            7: _say("Girl by the window", "Since early times in Sinnoh, people made a bouquet of Gracidea flowers to show their "
                    "feelings of gratitude."),
            8: _say("Policeman", "I don't have anything to do ever since I took a post here. Since nobody goes outside at night, "
                    "it's very peaceful.", condition=NIGHT)}),
        "house_sw": room(408, {0: _say("Woman in the house", "My Pokemon always goes off to play on its own. But it comes back "
                                       "before dark.", condition=NIGHT),
                               1: _say("Pokemon", "Gahoohoo...", condition=NIGHT),
                               2: _say("Old woman", "This is Lacunosa Town. Here, everyone lives according to the rules.",
                                       condition=NIGHT),
                               3: _say("Boy in the house", hole, condition=NIGHT)}, {}, (8, 24)),
        "elder": room(409, {0: _say("Girl in the house", "My grandma loves old stories! Sometimes, if it's late, she tells the one "
                                    "about the big hole...", condition=NIGHT)}, {}, (12, 9)),
        "house_n": room(410, {0: _say("Fisherman in the house", fish, condition=NIGHT)}, {}, (17, 9)),
        "house_ne": room(411, {0: _say("Parasol Lady", ideas, condition=NIGHT), 1: _say("Boy", hole, condition=NIGHT)}, {}, (27, 5),
                         extra_people=[   # (the file stands the rest of the town's night on one tile (4, 3): each its own spot here)
                             (6, 4, _say("Fisherman", fish, condition=NIGHT)), (9, 4, _say("Girl", tales, condition=NIGHT)),
                             (3, 6, _say("Woman", "My Pokemon always goes out to have fun without me.", condition=NIGHT)),
                             (10, 5, _say("Pokemon", "Gahoon! Gahoon!", condition=NIGHT)),
                             (7, 7, _say("Businessman", "I leave on a business trip again tomorrow.", condition=NIGHT)),
                             (4, 8, _say("Policeman", "Ever since I took a post here, I don't really have anything to do.",
                                         condition=NIGHT))]),
    }
    lac = town(406, {
        0: _say("Old woman by the gate", "Welcome to Lacunosa Town. In this town, people live as methodically as clockwork from "
                "morning to night.", condition=DAY),
        2: _say("Boy in town", hole, condition=DAY), 3: _say("Fisherman in town", fish, condition=DAY),
        4: _say("Girl in town", tales, condition=DAY), 5: _say("Parasol Lady in town", ideas, condition=DAY),
        6: _say("Policeman in town", "I don't have anything to do ever since I took a post here.", condition=DAY),
        7: _say("Pokemon in town", "Gahoo! Gahoo!", condition=DAY),
        8: _say("Woman in town", "My Pokemon always goes out for fun without me.", condition=DAY)},
        {}, {407: ("center", "center"), 408: ("house", "house_sw"), 409: ("house", "elder"), 410: ("house", "house_n"),
             411: ("house", "house_ne")},
        lac_rooms, edges={"<": ("PAST_UNOVA_ROUTE_12", [(0, y) for y in range(25, 32)])},
        hidden={"6,12": "ELIXIR", "24,9": "MAX_REPEL"}, title="Lacunosa Town (two years ago)")
    lac["edge_to"] = {"0,%d" % y: [62, y] for y in range(25, 32)}
    for r, t in (("center", "Pokémon Center"), ("house_sw", "House"), ("elder", "House"), ("house_n", "House"), ("house_ne", "House")):
        lac["rooms"][r]["title"] = t
    out["lac"] = lac
    return out


PAST_EA = _past(_past_far_east)



# ---- 12c, part 15b (11-26): two years ago, Lacunosa's east edge onto Route 13 (370: White's own 128 x 128, its empty canvas
# blocks walled; the houses 371 and 373; Giant Chasm's mouth at its top waits, closed), the Undella Gate (372) and Undella
# Town (412: White's own; the Center 413, the villas 415 and 416 - as Black and White, the holiday crowd is there in summer
# only, "season:summer") and Undella Bay (240: White's own, Surf; its swimmers). The bay's beach on Route 13's east edge
# (118-127, 111-127) has no way into White's bay on our grid: walled. Undella's 414 / 417 and Route 14 south: later.
OUTSIDE_W1.update({371: 370, 373: 370, 372: 412, 413: 412, 414: 412, 415: 412, 416: 412, 417: 412})
SUMMER = ["season:summer"]


def _past_south():
    out = {}
    r13 = route(370, {
        16: {"text": "Treasure hunter", "action": "EVENT", "event": {"world": "unova_story", "daily_gift": {
            "key": "w1_r13_treasure", "items": ["BLUE_FLUTE", "RED_FLUTE", "YELLOW_FLUTE", "BLACK_FLUTE", "WHITE_FLUTE"],
            "done": ["I'll be hunting for treasure here tomorrow, too. I may find something, so stop by."]},
            "lines": ["What am I doing? I'm hunting for TREASURE! Sometimes things are buried in the sand dunes.",
                      "I just found a treasure. But it's the same one as I found before, so I'll give you this one."]}},
        26: _say("Parasol Lady on the beach", "I'm not so good at talking, so I write Mail instead. ...Why did the letter I mailed "
                 "fall from the sky...?"),
        27: _say("Artist on the beach", "Eh? What's that? A letter fell from the sky? I see. That Wingull was working hard for us, "
                 "too!"),
        17: _pball("Poke Ball by the stairs", "MAX_ETHER", "r13_max_ether", "a Max Ether"),
        18: _pball("Poke Ball on the cliff", "RAZOR_CLAW", "r13_razor_claw", "a Razor Claw"),
        19: _pball("Poke Ball on the beach", "DEEP_SEA_SCALE", "r13_deep_sea_scale", "a DeepSeaScale"),
        # (20, TM120 Psychic at (52, 85): a pocket of the cliff our grid joins to nothing - its way in is off the walk data: left out)
        21: _pball("Poke Ball up north", "PRISM_SCALE", "r13_prism_scale", "a Prism Scale"),
        28: _pball("Poke Ball by the gate", "ELECTIRIZER", "r13_electirizer", "an Electirizer")},
        {}, exits={"<": ("PAST_LACUNOSA_TOWN", [(32, y) for y in range(14, 20)]), "v": ("PAST_UNDELLA_TOWN", [(112, 127), (113, 127), (114, 127)])},
        trainers={4: "Lass Fey", 5: "Youngster Astor", 6: "Parasol Lady Laura", 7: "Black Belt Benjamin", 8: "Twins Emy & Lin", 9: "Twins Emy & Lin", 10: "Gentleman Yan",
                  11: "Socialite Marian", 12: "Artist Zach", 13: "Fisherman Jones", 14: "Fisherman Mick", 15: "Fisherman Vince",
                  22: "Fisherman Pete"},
        hidden={"101,103": "PEARL", "105,107": "STARDUST", "97,105": "STARDUST", "76,81": "MAX_REVIVE", "76,88": "RARE_CANDY",
                "44,64": "HEART_SCALE", "4,55": "PEARL_STRING"},
        rooms={"house_w": room(371, {0: _say("Man in the house", "They say there's a sunken temple at the bottom of the sea around "
                                             "Undella Town. The plates rested in the temple...")}, {}, (4, 47)),
               "house_s": room(373, {1: _say("Woman in the house", "My husband can teach some Pokemon the ultimate moves! The "
                                             "blazing Fire-type, the restless Water-type, the quiet Grass-type...")}, {}, (37, 74))},
        inside={"4,47": "house_w", "37,74": "house_s"}, title="Route 13 (two years ago)")
    _doors(r13, r13["inside"])
    for box in ((0, 0, 31, 31), (64, 0, 127, 63), (0, 64, 31, 127), (96, 64, 127, 95), (118, 111, 127, 127)):
        _wall(r13, *box)
    r13["edge_to"] = {"32,%d" % y: [30, y] for y in range(14, 20)}
    r13["rooms"]["house_w"]["title"] = r13["rooms"]["house_s"]["title"] = "House"
    out["r13"] = r13

    gate = room(372, {0: _say("Gate receptionist", "I'm one of the gate receptionists. Our assigned places change daily. Can you "
                              "believe it?"),
                      1: _say("Man in the gate", "Do you check the electric bulletin boards? The news about Pokemon mass outbreaks "
                              "is hot now!")}, {}, (48, 7), exits_extra={370: ("^", "PAST_UNOVA_ROUTE_13")})
    gate["title"] = "Undella Gate"
    rooms = {
        "gate": gate,
        "center": _past_center(413, (56, 11), 4, {2: {"text": "Shop", "action": "SHOP"},
                                                  7: _say("Woman in the Center", "Isn't the Prism Scale beautiful? It may be good to "
                                                          "let a Pokemon hold it.")}),
        "villa_w": room(415, {0: _say("Gentleman in the villa", "Fun in summer... Hey! I'm just thinking out loud. Please don't "
                                      "listen to me!", condition=SUMMER),
                              1: _say("Rich Boy in the villa", "The best luxury is to enjoy just doing nothing.", condition=SUMMER)},
                        {}, (25, 11)),
        "villa_e": room(416, {0: _say("Rich Boy", "We come here for vacation from faraway Hoenn during the summer!", condition=SUMMER),
                              1: _say("Lady", "Hoenn is a nice place. Do you know a Trainer named Steven? He's reeeally strong!",
                                      condition=SUMMER)}, {}, (32, 11)),
        # (part 30: the Riches' villa 414 - after the Hall of Fame the family takes turns: Draco, Susan, Clairdonna,
        #  Zillion, Trish, then Miles, the head of the family; White's own teams. BW lets one more in each day: here each
        #  steps up once the one before is beaten)
        "riches": room(414, {}, {}, (12, 11), extra_people=[
            (x, 12, _story_battle(who, tid, "w1_riches_%d" % k, [hi], [won],
                                  cond=["past_hall_of_fame"] + (["w1_riches_%d" % (k - 1)] if k else []), after=[after]))
            for k, (x, who, tid, hi, won, after) in enumerate((
                (8, "Draco", 520, "Draco: Welcome to the Riches' villa! I'm bored stiff - battle me!",
                 "Draco: You're awesome! Come back - my family will want a turn!", "Draco: Hey, you're back! My family's waiting."),
                (10, "Susan", 547, "Susan: How are you? First my little brother, now me. Shall we?",
                 "Susan: None of the Riches is a match for you... I admire your strength!", "Susan: Please come again."),
                (12, "Clairdonna", 524, "Clairdonna: Hoho! Welcome! A battle with the young Trainer at last!",
                 "Clairdonna: Hoho! Pokemon battles with the whole family - what fun!", "Clairdonna: Hoho! Do visit again."),
                (14, "Zillion", 525, "Zillion: My grandchildren are itching for more battles. My turn!",
                 "Zillion: Children today are so strong!", "Zillion: Undella is such a relaxing place."),
                (16, "Trish", 523, "Trish: Today, for sure, I'll show you the real strength of the Riches!",
                 "Trish: A complete defeat... The Riches wish you every success.", "Trish: Please battle with me again sometime."),
                (18, "Miles", 548, "Miles: You came! You've beaten my family - now face the head of the Riches!",
                 "Miles: Sigh... It's still too early to call myself the head of the family.",
                 "Miles: The Riches have no more challengers for you. Well fought!")))]),
        # (Caitlin's villa 417: Cynthia after the Hall of Fame - a battle, then once a day in spring, as BW; Caitlin's at home;
        #  the female Gym Leaders visit in summer, Shauntal in spring - talk only)
        "caitlin": room(417, {
            0: [{"text": "Cynthia", "action": "EVENT", "_look": "sheet:w1_c215.png",
                 "condition": ["past_hall_of_fame", "not:w1_cynthia_beaten"], "event": {
                     "lines": ["Cynthia: So you're the Trainer who stopped Team Plasma. I'm Cynthia, Champion of Sinnoh.",
                               "Cynthia: I'd like to see your strength for myself. Shall we?"],
                     "battle": _w1(567, name="Cynthia", sprite="cynthia.png",
                                   dialogue={"player_won": ["Cynthia: Wonderful! You and your Pokemon are truly in tune.",
                                                            "Cynthia: In spring I'm here every day. Come and battle again!"]}),
                     "flag": "w1_cynthia_beaten"}},
                {"text": "Cynthia ", "action": "EVENT", "_look": "sheet:w1_c215.png",
                 "condition": ["w1_cynthia_beaten", "season:spring"], "event": {
                     "lines": ["Cynthia: Spring by the sea... Shall we battle today too?"], "daily": True, "flag": "w1_cynthia_today",
                     "battle": _w1(567, name="Cynthia", sprite="cynthia.png",
                                   dialogue={"player_won": ["Cynthia: Thank you. Let's battle again tomorrow."]}),
                     "done": ["Cynthia: That was a wonderful battle. Let's do it again tomorrow."]}},
                _say("Cynthia  ", "Cynthia: Once every few years, the Champions of each region gather to see who's strongest. "
                     "An interesting idea, don't you agree?", condition=["w1_cynthia_beaten", "not:season:spring"],
                     _look="sheet:w1_c215.png")],
            1: _say("Caitlin", "Caitlin: This is my villa. I let Cynthia use it. No matter how hard I try, I cannot defeat her... "
                    "but now I can reflect on how to improve.", condition=["past_hall_of_fame"]),
            2: _say("Shauntal", "Shauntal: A Champion from another region, at the seaside... What a scene for a story!",
                    condition=["past_hall_of_fame", "season:spring"]),
            3: _say("Iris", "Iris: Cynthia's so cool! I want to be a Champion like her someday!",
                    condition=["past_hall_of_fame", "season:summer"]),
            4: _say("Skyla", "Skyla: The sea breeze here is perfect! I could fly all day.", condition=["past_hall_of_fame", "season:summer"]),
            5: _say("Elesa", "Elesa: A summer villa by the sea... and Cynthia. How dazzling!",
                    condition=["past_hall_of_fame", "season:summer"]),
            6: _say("Lenora", "Lenora: I came to talk fossils with Cynthia. She knows so much about ancient myths!",
                    condition=["past_hall_of_fame", "season:summer"])}, {}, (40, 11)),
    }
    und = town(412, {
        3: _say("Ace Trainer on the beach", "Ah, Cynthia... Why are you so Cynthia...?", condition=SUMMER),
        4: _say("Maid on the beach", "Even Maids sometimes have to roost. Oh, I was confused! A Pokemon restores its HP when it "
                "uses Roost!", condition=SUMMER),
        5: _say("Parasol Lady on the beach", "The sunlight is strong... Depending on the Pokemon, that can be an advantage or a "
                "disadvantage.", condition=SUMMER),
        6: _say("Girl on the beach", "Yaaaay! Yaaay! Undella Town!!", condition=SUMMER),
        7: _pball("Poke Ball on the cliff", "BIG_NUGGET", "und_big_nugget", "a Big Nugget")},
        {}, {372: ("gate", "gate", "PAST_UNOVA_ROUTE_13"), 413: ("center", "center"), 415: ("house", "villa_w"),
             416: ("house", "villa_e"), 414: ("house", "riches"), 417: ("house", "caitlin")},
        rooms, edges={">": ("PAST_UNDELLA_BAY", [(63, y) for y in range(16, 25)])}, title="Undella Town (two years ago)")
    und["edge_to"] = {"63,%d" % y: [1, min(y + 32, 55)] for y in range(16, 25)}
    for r, t in (("center", "Pokémon Center"), ("villa_w", "Villa"), ("villa_e", "Villa"), ("riches", "The Riches' Villa"),
                 ("caitlin", "Caitlin's Villa")):
        und["rooms"][r]["title"] = t
    out["und"] = und

    bay = route(240, {}, {}, exits={"<": ("PAST_UNDELLA_TOWN", [(0, y) for y in range(48, 56)])},
                trainers={0: "Swimmer F Rebecca", 1: "Swimmer M Matt", 2: "Swimmer F Tyra", 3: "Swimmer M Bart",
                          4: "Swimmer F Larissa", 5: "Swimmer M Tim"},
                hidden={"4,38": "STARDUST", "5,43": "PEARL"}, title="Undella Bay (two years ago)")
    bay["split"] = True   # (crossed by Surf)
    bay["edge_to"] = {"0,%d" % y: [62, min(max(y - 32, 16), 24)] for y in range(48, 56)}
    out["bay"] = bay
    return out


PAST_SO = _past(_past_south)
# (Lacunosa two years ago: east onto Route 13)
for _y in range(14, 20):
    _put_char(PAST_EA["lac"], 31, _y, ">")
PAST_EA["lac"]["exits"][">"] = "PAST_UNOVA_ROUTE_13"
PAST_EA["lac"]["edge_to"].update({"31,%d" % y: [33, y] for y in range(14, 20)})



# ---- 12c, part 16 (11-26): two years ago, Undella's south edge onto Route 14 (374, Black 2's grid and joins; its Black Gate
# 375 to White Forest, which waits - closed) and the Abundant Shrine (376, its house 377). Landorus is left to today's shrine:
# one of each legend in a playthrough (Jordan 11-20), and Black and White's needs Tornadus and Thundurus both.
OUTSIDE_W1.update({375: 374, 377: 376})


def _past_shrine():
    out = {}
    gate = room(375, {0: _say("Gate guard", "Ahead is White Forest. ...I'm sorry, the way through is closed today."),
                      1: _say("Backpacker in the gate", "They say White Forest is full of trees and Pokemon, and almost no people.")},
                {}, (19, 56))
    gate["title"] = "Black Gate"
    r14 = route(374, {
        5: _sage("Giallo", 101, [
            "Giallo: Greetings to you, strong Trainer who came to Dragonspiral Tower.",
            "Giallo: If somewhere in this world there is someone who understands you, it feels like they're right beside you, "
            "however far apart. As N and his Pokemon understand one another, so do you and yours. Take this."],
            "Regarding Team Plasma... I am an officer of the International Police - you must supply the information I request!",
            "Indeed, I shall. Team Plasma changed me, but it could not change the world. I look forward to seeing how you lot "
            "will do.", "TM064", "w1_sage_giallo"),
        6: _pball("Poke Ball up the waterfall", "ULTRA_BALL", "r14_ultra_ball", "an Ultra Ball"),
        7: _pball("Poke Ball past the ledge", "REAPER_CLOTH", "r14_reaper_cloth", "a Reaper Cloth")},
        {}, exits={"^": ("PAST_UNDELLA_TOWN", [(x, 0) for x in range(43, 85)]), "s": ("PAST_ABUNDANT_SHRINE", [(5, 37), (6, 37)])},
        trainers={0: "Hiker Jebediah", 1: "Black Belt Jay", 2: "Fisherman Sid", 3: "Ace Trainer Kipp", 4: "Ace Trainer Junko",
                  8: "Backpacker Vicki"},
        hidden={"85,16": "MAX_ELIXIR"},
        rooms={"gate": gate}, inside={"19,56": "gate"}, title="Route 14 (two years ago)")
    _doors(r14, r14["inside"])
    r14["edge_to"] = {"%d,0" % x: [x - 32, 30] for x in range(43, 85)}
    r14["split"] = True
    out["r14"] = r14
    shrine = route(376, {
        4: _pball("Poke Ball in the trees", "TM161", "as_tm161", "TM161 Trick Room"),
        5: _pball("Poke Ball in the grass", "RARE_CANDY", "as_rare_candy", "a Rare Candy"),
        6: _pball("Poke Ball by the west trees", "RAZOR_FANG", "as_razor_fang", "a Razor Fang"),
        7: _pball("Poke Ball by the ruins", "TM125", "as_tm125", "TM125 Flamethrower"),
        8: _pball("Poke Ball by the pond", "HYPER_POTION", "as_hyper_potion", "a Hyper Potion")},
        {}, exits={"v": ("PAST_UNOVA_ROUTE_14", [(50, 54), (51, 54)])},
        trainers={9: "Youngster Lester", 10: "Youngster Wes", 11: "Lass Lurleen", 12: "Lass Maki"},
        hidden={"14,12": "TINY_MUSHROOM", "27,43": "BALM_MUSHROOM", "32,11": "BIG_MUSHROOM", "32,32": "TINY_MUSHROOM",
                "43,26": "TINY_MUSHROOM"},
        rooms={"house": room(377, {0: _say("Old man in the house", "People and Pokemon should work together to protect this "
                                           "bounteous land.", "Tornadus brings howling windstorms. Thundurus pelts us with "
                                           "lightning. When the two are together in the same place, the Great Landorus appears.",
                                           "It is the Great Landorus that protects this land. With its help, we are assured of "
                                           "rich soil and a prosperous harvest.")}, {}, (36, 46))},
        inside={"36,46": "house"}, title="Abundant Shrine (two years ago)")
    _doors(shrine, shrine["inside"])
    shrine["rooms"]["house"]["title"] = "House"
    shrine["split"] = True
    out["shrine"] = shrine
    return out


PAST_SH = _past(_past_shrine)
# (Undella two years ago: south onto Route 14, by the file's edge)
_und = PAST_SO["und"]
for _x in range(11, 53):
    if _und["art"][31][_x] in ".=,":
        _put_char(_und, _x, 31, "v")
_und["exits"]["v"] = "PAST_UNOVA_ROUTE_14"
_und["edge_to"].update({"%d,31" % x: [x + 32, 1] for x in range(11, 53)})



# ---- 12c, part 17 (11-26): two years ago, White Forest (424: White's own forest; its Center 425 and house 426; the folk
# who move in over time in Black and White - the file's flags - all there) between its two Black Gates: 375 from Route 14 and
# 379 from Route 15 (378, Black 2's grid: a dead end west, as Black and White - the Bridge Gate 380 to Marvelous Bridge, a
# Black 2 place, shut; the Poke Transfer Lab 381, the trailer 382 and its Ditto-for-Rotom trade).
OUTSIDE_W1.update({379: 378, 381: 378, 382: 378, 425: 424, 426: 424})


def _past_forest():
    out = {}
    gate15 = room(379, {0: _say("Gate guard", "Ahead is White Forest. It's a place where people and nature live in harmony."),
                        1: _say("Backpacker in the gate", "White Forest is full of trees and Pokemon, and almost no people."),
                        2: _say("Pokefan in the gate", "People move to White Forest from far away. I can see why!")},
                  {}, (57, 10), exits_extra={0: (">", "PAST_WHITE_FOREST")})
    gate15["title"] = "Black Gate"
    trailer = room(382, {0: {"text": "Scientist in the trailer", "action": "EVENT", "event": {
        "lines": ["I'll trade you my Rotom for a Ditto. Ditto's so mysterious, isn't it?"],
        "trade": {"want": 132, "give": 479, "level": 30}, "flag": "w1_r15_trade",
        "done": ["I am so grateful that you traded Pokemon with me! My research is making progress."]}}}, {}, (15, 15))
    trailer["title"] = "Trailer"
    lab = room(381, {0: _say("Scientist at the machine", "Welcome to the Poke Transfer Lab! We study how Pokemon move between "
                             "regions."),
                     1: _say("Scientist at the desk", "The machine is still being tuned. It will be marvelous when it works!"),
                     2: _say("Scientist by the shelves", "Pokemon from far away... I'd love to see them here someday."),
                     3: _say("Scientist by the window", "Route 15's cliffs keep visitors away, which is good for our research.")},
               {}, (32, 9))
    lab["title"] = "Poke Transfer Lab"
    r15 = route(378, {
        7: _pball("Poke Ball below the ledge", "UP_GRADE", "r15_up_grade", "an Up-Grade"),
        8: _pball("Poke Ball up the stairs", "TM045", "r15_tm045", "TM045 Venoshock")},
        {}, exits={},
        trainers={2: "Pokemon Ranger Shelly", 3: "Battle Girl Susie", 4: "Pokemon Ranger Keith", 5: "Hiker Kit", 6: "Pokéfan Elliot"},
        hidden={"23,4": "MAX_REVIVE", "31,25": "ULTRA_BALL"},
        rooms={"lab": lab, "trailer": trailer, "gate": gate15},
        inside={"32,9": "lab", "15,15": "trailer", "57,10": "gate", "57,11": "gate", "57,12": "gate"},
        title="Route 15 (two years ago)")
    _doors(r15, r15["inside"])
    for _x, _y in ((44, 21), (52, 24)):   # (the file's boulders, as Black 2's: Strength)
        _put_char(r15, _x, _y, "b")
    _put_char(r15, 56, 26, ".")
    r15["split"] = True
    out["r15"] = r15

    center = _past_center(425, (43, 36), 4, {1: {"text": "Shop", "action": "SHOP"},
                                            7: _say("Backpacker in the Center", "Many people have come here from Black City. Maybe "
                                                    "more will move here someday.")})
    house = room(426, {1: _say("Boy in the house", "Did you notice the sky's beauty today? Tomorrow will be fine, too!"),
                       2: _say("Woman in the house", "I need Berries for tomorrow's dinner, so go pick some, OK?"),
                       3: _say("Girl in the house", "Let's go Berry picking together!"),
                       4: _say("Girl by the table", "I'll work even harder raising my Pokemon!"),
                       5: _say("Man in the house", "There are so many things to consider, but that is part of the fun of Triple "
                               "Battles!")}, {}, (19, 46))
    house["title"] = "House"
    wf = town(424, {
        0: _say("Girl in the forest", "It feels so peaceful here. I love it!"),
        1: _say("Man by the trees", "When you're surrounded by trees, you feel like your entire being has become one with nature."),
        2: _say("Lady by the pond", "City life seems like it would be really nerve-racking..."),
        3: _say("Woman in the grass", "Fresh air! A comfortable breeze. Mmmm... This place has everything."),
        4: _say("Man by the path", "No surprises, no stress - that is the secret of a good life!"),
        5: _say("Girl by the path", "Pokemon are the same! They prefer to live in a natural setting, too."),
        6: _say("Woman by the hollow", "Here, everyone is pleasant and kind to everyone else. I want to work with everyone for the "
                "sake of this incredible forest!"),
        7: _say("Old man by the trees", "The force of nature commands our respect. It's what supports all life.")},
        {}, {425: ("center", "center"), 426: ("house", "house"), 375: ("gate", None, "PAST_UNOVA_ROUTE_14"),
             379: ("gate", None, "PAST_UNOVA_ROUTE_15")},
        {"center": center, "house": house}, title="White Forest (two years ago)")
    wf["rooms"]["center"]["title"] = "Pokémon Center"
    out["wf"] = wf
    return out


PAST_WF = _past(_past_forest)
# (Route 14's Black Gate two years ago: on into White Forest)
_g14 = PAST_SH["r14"]["rooms"]["gate"]
_d0 = next(d for d in GEO_W1["375"]["doors"] if d["to"] == 0)
for _k in range(max(1, _d0["w"])):
    _put_char(_g14, _d0["x"] + _k, _d0["y"], "s")
_g14["exits"]["s"] = "PAST_WHITE_FOREST"
_g14["people"] = [_say("Gate guard", "Ahead is White Forest. It's a place where people and nature live in harmony."),
                  _say("Backpacker in the gate", "They say White Forest is full of trees and Pokemon, and almost no people.")][:len(_g14["people"])]

# ======================================================================================================== batch 12b (11-25)
# Black 2's north after the title (walkthrough part 19): Tubeline Bridge (254: from Route 9's gate 349 to Route 8's gate
# 347), Route 8 (345: the rock giver, a Hip Wader), the Moor of Icirrus (346), Icirrus City (113: the old Gym 114, the
# Center 115 with the Ore Collector, houses 116 / 118, Aha's quiz 117, the Fan Club 119; the Shadow Triad east of the bridge -
# Black 2's 687 single, 688 triple and 689 rotation, played as doubles here (Jordan 11-19); Twist Mountain's door 202 to the
# menu area), Dragonspiral Tower (205 its foot; 206 the walled grounds; 207-213 the floors up to where the Dark Stone / Light
# Stone wakes: Zekrom (Black 2) / Reshiram (White 2) Lv 70). Joins: Route 8's south road (14-19) -> Icirrus's north-east
# opening (48-53: the crops sit 34 tiles apart); Icirrus's north road (17-22) -> the tower's foot, same x.
OUTSIDE.update({347: 345, 114: 113, 115: 113, 116: 113, 117: 113, 118: 113, 119: 113, 206: 205,
                207: -1, 208: -1, 209: -1, 210: -1, 211: -1, 212: -1, 213: -1})
_SKY_RUNNER_CHAIN.append("b2_tubeline_runner")   # (Black 2's thirsty runner is on Tubeline Bridge too: flag 860)
for _o in SKYARROW["people"]:
    if isinstance(_o, dict) and (_o.get("event") or {}).get("runner") == "b2_sky_runner":
        _o["event"]["chain"] = list(_SKY_RUNNER_CHAIN)

TUBELINE = route(254, {
    0: {"text": "Woman on the bridge", "action": "EVENT", "event": {
        "world": "unova_story", "lines": ["The trains are so LOUD! 70 decibels... 80... 100... 120 decibels!"],
        "show_ability": {"ability": "SOUNDPROOF", "flag": "b2_tl_soundproof", "gift": {},
                         "ask": ["How can anyone stand this noise?!"],
                         "thanks": ["Your {mon} doesn't mind the noise at all... When I speak in a low voice, I don't mind the "
                                    "trains either. I was the one being noisy, after all. Thank you."],
                         "done": ["When I speak in a low voice, I don't mind the train noise. Thanks to you!"]}}},
    2: {"text": "Battle Girl on the bridge", "action": "EVENT", "event": {
        "lines": ["Hah... hah... I tried to outrun the trains and got overheated! Here, take this, it's all about speed!",
                  "You received TM038 Flame Charge!"], "gift_item": {"TM038": 1}, "flag": "b2_tl_tm038",
        "done": ["Next time I'll beat that train!"]}},
    3: {"text": "Runner on the bridge", "action": "EVENT", "event": {"world": "unova_story", "runner": "b2_tubeline_runner"}},
    4: _say("Biker on the bridge", "We rode our motorbikes to our hearts' content... the breakneck team, Black Empoleon! Those "
            "were the days.")},
    {}, exits={"^": ("UNOVA_ROUTE_9", [(x, 32) for x in range(7, 25)]), "v": ("UNOVA_ROUTE_8", [(x, 159) for x in range(7, 25)])},
    title="Tubeline Bridge")
TUBELINE["split"] = True

R8_GATE = room(347, {0: _say("Backpacker in the gate", "For someone checking out rail lines all over the world, Anville Town "
                             "gets pretty high marks!"),
                     2: _say("Railway fan", "Watch it! There are many kinds of railway fans: riding fans, station fans, train-car "
                             "fans, schedule-table fans...")},
               {}, (52, 20), exits_extra={254: (">", "TUBELINE_BRIDGE")})
R8_GATE["title"] = "Bridge Gate"
ROUTE_8 = route(345, {
    0: {"text": "Parasol Lady with rocks", "action": "EVENT", "event": {
        "lines": ["That's right. I find rocks, and then I give them to people... That's my simple life. You rock..."],
        "gift_cycle": ["DAMP_ROCK", "HEAT_ROCK", "SMOOTH_ROCK"], "daily": True, "flag": "b2_r8_rock",
        "done": ["Come back tomorrow. I'll have found another rock by then..."]}},
    1: {"text": "Hip Waders fisherman", "action": "EVENT", "event": {"world": "unova_story", "daily_catch": {
        "key": "b2_r8_waders", "species": [618, 536, 339, 340, 550], "gift": {"NET_BALL": 3, "DIVE_BALL": 2},
        "ask": ["Hey there, Trainer! I'm a member of the Hip Waders!", "Today's Official Catch of the Day is {species}! Catch "
                "one today and show it to me!"],
        "won": ["Oh! A great {species}! Take these!"], "done": ["Tomorrow's a new day, with a new Catch of the Day!"]}}},
    2: _ball("Poke Ball by the west marsh", "TM148", "b2_r8_tm148", name="TM148 Sludge Bomb"),
    3: _ball("Poke Ball in the south pond", "BIG_PEARL", "b2_r8_big_pearl", name="a Big Pearl"),
    4: _ball("Poke Ball on the island", "NEST_BALL", "b2_r8_nest_ball", name="a Nest Ball")},
    {}, exits={"v": ("ICIRRUS_CITY", [(x, 31) for x in range(14, 20)]), "^": ("MOOR_OF_ICIRRUS", [(41, 5), (42, 5)])},
    trainers={5: "Youngster Astor", 6: "Lass Mai", 7: "Parasol Lady Tyra", 8: "Fisherman Ryder", 9: "Parasol Lady Ingrid"},
    hidden={"32,6": "MAX_REPEL", "4,27": "RARE_CANDY"},
    rooms={"gate": R8_GATE}, inside={"52,20": "gate"}, title="Route 8")
_doors(ROUTE_8, ROUTE_8["inside"])
ROUTE_8["edge_to"] = dict({"%d,31" % x: [x + 34, 33] for x in range(14, 20)}, **{"41,5": [29, 48], "42,5": [30, 48]})

MOOR = route(346, {
    0: _say("Old man in the moor", "Long ago, when a war between people started a great fire in this forest, a young Pokemon was "
            "separated from its parents.", "Cobalion, Terrakion and Virizion took care of it, and taught it all it needed to survive..."),
    3: _ball("Poke Ball in the south-east lake", "RARE_CANDY", "b2_moor_rare_candy", name="a Rare Candy"),
    5: _ball("Poke Ball past the boulder", "TM083", "b2_moor_tm083", name="TM083 Poison Jab"),
    6: _ball("Poke Ball by Fisherman Arnold", "GREEN_SHARD", "b2_moor_green_shard", name="a Green Shard"),
    7: _ball("Poke Ball in the north-east", "HEART_SCALE", "b2_moor_heart_scale", name="a Heart Scale"),
    8: _ball("Poke Ball by Ranger Parker", "FULL_HEAL", "b2_moor_full_heal", name="a Full Heal")},
    {}, exits={"v": ("UNOVA_ROUTE_8", [(29, 49), (30, 49)])},
    trainers={2: "Fisherman Eustace", 4: "Pokemon Ranger Parker", 9: "Pokemon Ranger Elaine", 10: "Fisherman Arnold"},
    hidden={"12,17": "BIG_MUSHROOM", "41,39": "DAWN_STONE", "21,46": "TINY_MUSHROOM"}, title="Moor of Icirrus")
MOOR["split"] = True   # (the south-west lake: past the boulder)
MOOR["edge_to"] = {"29,49": [41, 6], "30,49": [42, 6]}



# ---- 12c, part 18 (11-26): two years ago, Nimbasa's east gate (92) onto Route 16 (383, Black 2's grid: the small tree for
# Cut and the boulder as Black 2's; its Bridge Gate 384 up to Marvelous Bridge - a Black 2 place - shut: White's own guards
# say the bridge is being checked) and north into Lostlorn Forest (385: White's own; the camper 386; BW's Zoroark: part
# 22, below).
OUTSIDE_W1.update({384: 383, 386: 385})


def _past_lostlorn():
    out = {}
    gate = room(384, {0: _say("Roughneck by the machine", "Oh, awesome! That just made my day! This vending machine gave me an "
                              "extra drink! For free!!"),
                      1: _say("Parasol Lady in the gate", "A parasol inside the gate! Well, I really don't want to get wet and "
                              "dirty."),
                      2: _say("Woman in the gate", "I am me. You are you. ...You really don't know what to do when someone "
                              "suddenly says that, do you?")}, {}, (55, 15))
    gate["title"] = "Bridge Gate"
    r16 = route(383, {
        8: _say("Worker by the gate", "They said Marvelous Bridge is being checked!"),
        7: _pball("Poke Ball up north", "RARE_CANDY", "r16_rare_candy", "a Rare Candy"),
        9: _pball("Poke Ball past the boulder", "TM247", "r16_tm247", "TM247 Payback"),
        11: _pball("Poke Ball by the gate", "CHARCOAL", "r16_charcoal", "a Charcoal")},
        {}, exits={"<": ("PAST_NIMBASA_CITY", [(6, y) for y in range(21, 24)]), "^": ("PAST_LOSTLORN_FOREST", [(35, 0), (36, 0)])},
        trainers={0: "Backpacker Peter", 1: "Backpacker Stephen", 2: "Backpacker Lora", 3: "Cyclist Hector", 4: "Cyclist Krissa",
                  5: "Policeman Daniel"},
        rooms={"bridge_gate": gate}, inside={"55,15": "bridge_gate"}, title="Route 16 (two years ago)")
    for _y, _x, _c in ((9, 26, "2"), (21, 34, "b"), (21, 35, "b"), (20, 34, "."), (20, 35, ".")):   # (as Black 2's)
        r16["art"][_y] = r16["art"][_y][:_x] + _c + r16["art"][_y][_x + 1:]
    r16["art"][15] = r16["art"][15][:55] + "D" + r16["art"][15][56:]
    out["r16"] = r16
    camper = room(386, {0: _say("Man in the camper", "...")}, {}, (16, 17))
    camper["title"] = "Camper"
    # (BW's Zoroark, part 22: White's n1 - a man by the camper, flag 733 - shows only when one of the three beasts is with
    # you (BW wants the movie's event Raikou, Entei or Suicune; here any of the three); talk and the illusion breaks: a
    # Zoroark, Lv 25, to battle and catch. One per playthrough: it stays caught or beaten.)
    zor = [{"text": "Stranger" + " " * i, "action": "BOSS", "_look": "sheet:w1_c48.png",
            "condition": ["party_has:%d" % beast, "not:w1_ll_zoroark"],
            "boss": {"id": 571, "name": "Zoroark", "level": 25, "victory_flag": "w1_ll_zoroark",
                     "lines": ["A man stands among the trees, staring hard at your Pokemon...",
                               "Stranger: That Pokemon... It's one of the legendary beasts...!",
                               "The man's outline wavers like a mirage - it was an illusion! A Zoroark leaps out!"]}}
           for i, beast in enumerate((243, 244, 245))]
    ll = route(385, {1: zor,
                     2: _pball("Poke Ball in the stump", "BIG_MUSHROOM", "ll_big_mushroom", "a Big Mushroom"),
                     3: _pball("Poke Ball in the dark grass", "RARE_CANDY", "ll_rare_candy", "a Rare Candy")},
               {}, exits={"v": ("PAST_UNOVA_ROUTE_16", [(12, 52), (13, 52)])},
               hidden={"23,33": "PROTEIN"}, rooms={"camper": camper}, inside={"16,17": "camper"},
               title="Lostlorn Forest (two years ago)")
    _doors(ll, ll["inside"])
    out["ll"] = ll
    return out


PAST_LL = _past(_past_lostlorn)



# ---- 12c, part 19 (11-26): two years ago, west of Route 1 by Surf: Route 1's gate 318 onto Route 17 (423: the sea; its
# north-east block is the P2 Laboratory's island, 238, with the lab 239), and west of it Route 18 (387; the Ranger's house
# 388 - BW's Larvesta Egg, and the woman who heals you). Every shared edge joined by the zones' own places in White's world
# matrix (Route 18 x 19-20, Route 17 x 21-22 with the P2 block 22,22, Route 1 x 23-24). Route 17's currents, Rood the Sage
# on Route 18 and the Rare Bone buyer: later.
OUTSIDE_W1.update({388: 387, 239: 238})


_W1_CURRENTS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "unova_w1_currents.json"), encoding="utf-8"))


def _past_isles():
    out = {}
    W1 = GEO["423"]["rows"]
    L18 = GEO["387"]["rows"]
    P2 = GEO["238"]["rows"]
    o = lambda r, x, y: 0 <= y < len(r) and 0 <= x < len(r[0]) and r[y][x] != "c"
    to18 = [y for y in range(64) if o(W1, 0, y) and o(L18, 63, y)]          # (Route 17's west edge <-> Route 18's east edge)
    toP2_e = [y for y in range(32) if o(W1, 31, y) and o(P2, 0, y)]        # (east from Route 17 x 31 into the island's x 0)
    toP2_n = [x for x in range(32, 64) if o(W1, x, 32) and o(P2, x - 32, 31)]   # (north from Route 17 y 32 into its y 31)
    r17 = route(423, {
        5: _pball("Poke Ball on a shoal", "TM175", "r17_tm175", "TM175 Toxic"),
        6: _pball("Poke Ball on the sandbar", "DEEP_SEA_TOOTH", "r17_deep_sea_tooth", "a DeepSeaTooth")},
        {}, exits={"<": ("PAST_UNOVA_ROUTE_18", [(0, y) for y in to18]),
                   ">": ("PAST_P2_LABORATORY", [(32, y) for y in toP2_e]), "^": ("PAST_P2_LABORATORY", [(x, 31) for x in toP2_n if x != 32 or 31 not in toP2_e]),
                   "v": ("PAST_UNOVA_ROUTE_1", [(63, y) for y in (43, 44, 45)])},
        trainers={0: "Swimmer M Wright", 1: "Fisherman Lydon", 2: "Swimmer M Berke", 3: "Swimmer F Joyce", 4: "Swimmer F Caroline"},
        hidden={"31,5": "HEART_SCALE", "11,20": "HEART_SCALE", "1,22": "HEART_SCALE", "33,34": "BIG_PEARL"},
        title="Route 17 (two years ago)")
    _wall(r17, 33, 0, 63, 30)   # (the island's block: Route 17's canvas leaves it empty; its edges into it stay ways in)
    for _y in range(32):
        if _y not in toP2_e:
            _put_char(r17, 32, _y, "c")
    for _x in range(33, 64):
        if _x not in toP2_n:
            _put_char(r17, _x, 31, "c")
    r17["edge_to"] = {**{"%d,31" % x: [x - 32, 30] for x in toP2_n}, **{"0,%d" % y: [62, y] for y in to18},
                      **{"32,%d" % y: [1, y] for y in toP2_e}}
    r17["split"] = True   # (the sea: Surf)
    # (part 30: BW's currents, from White's own walk data - kanto_handoff/unova_map_tools/w1_currents.py writes them:
    # 0x94 east "]", 0x95 west "[", 0x96 north "{", 0x97 south "}")
    for _k, _c in _W1_CURRENTS.get("423", {}).items():
        _x, _y = (int(v) for v in _k.split(","))
        if r17["art"][_y][_x] == ".":
            _put_char(r17, _x, _y, _c)
    out["r17"] = r17
    house = room(388, {0: {"text": "Pokemon Ranger", "action": "EVENT", "condition": ["not:w1_r18_egg"], "event": {
                           "lines": ["Pokemon Eggs hatch when you carry them with you. Being around healthy Pokemon helps them grow!",
                                     "The sparkle in your eyes... I feel your kindness toward Pokemon! I will entrust the Egg I "
                                     "found to you.", "You received a Pokemon Egg!"],
                           "gift_egg": 636, "flag": "w1_r18_egg"}},
                       1: {"text": "Shady man", "action": "EVENT", "event": {   # (part 30: BW's Rare Bone buyer - White's n1)
                           "lines": ["Heh heh... A Rare Bone, is it? I'll take it off your hands. $10000 - no questions asked."],
                           "sell_item": {"item": "RARE_BONE", "price": 10000, "none": [
                               "Psst... If you ever find a Rare Bone, bring it to me. I pay $10000 for each one."]}}},
                       2: {"text": "Woman in the house", "action": "EVENT", "event": {"heal": True, "lines": [
                           "Wait! Wait! Aren't your Pokemon a bit tired? Here, don't be shy! Let them rest!", "...",
                           "Your Pokemon are so energetic!"]}}}, {}, (28, 33))
    house["title"] = "House"
    r18 = route(387, {
        7: _pball("Poke Ball on the cliff top", "TM295", "r18_tm295", "TM295 Telekinesis"),
        8: _pball("Poke Ball past the boulder", "DRAGON_SCALE", "r18_dragon_scale", "a Dragon Scale"),
        # (10, the Max Elixir at (34, 57): the pocket BW drops you into after its boulder - not on our walk grid: left out)
        11: _pball("Poke Ball in the west grass", "HM_WATERFALL", "r18_hm_waterfall", "HM05 Waterfall"),
        12: _pball("Poke Ball on the east shore", "HEART_SCALE", "r18_heart_scale", "a Heart Scale"),
        9: _gift("Rood", [   # (part 30: BW's Sage Rood, hiding here after Ghetsis falls - White's n9, text 419)
            "Rood: It smells of the sea here. This place has the same ocean smell as where I was born...",
            "Rood: Ghetsis wandered the lands of this world, collecting knowledge of all kinds while searching for "
            "like-minded people. From the moment we met, he understood what I desired.",
            "Rood: My lord N is a kind and excellent person who understands the hearts of Pokemon. But perhaps his "
            "ability to understand the hearts of people... was the price.",
            "Rood: Even that was part of the perfection of Ghetsis's plan. I cannot separate his truths from his lies.",
            "Rood: See this? I received it from Ghetsis, but I no longer need it. I hope you can put it to good use.",
            "{player_name} received TM275 Double Team!"], "TM275", "w1_rood_tm",
            ["Rood: Someday, if my lord N comes to understand the feelings of people as well as Pokemon, I would like us "
             "to gather again. More than anything, I want to see N confront Ghetsis."],
            condition=["w1_looker_met", "not:w1_rood_tm"])},   # (part 31: found in Looker's Sage hunt, then he goes with him)
        {}, exits={">": ("PAST_UNOVA_ROUTE_17", [(63, y) for y in to18])},
        trainers={2: "Backpacker Sam", 3: "Battle Girl Hillary", 4: "Veteran Ray", 5: "Hiker Jeremiah", 6: "Backpacker Kumiko"},
        hidden={"34,39": "CALCIUM", "43,21": "BIG_PEARL", "44,25": "PEARL"},
        rooms={"house": house}, inside={"28,33": "house"}, title="Route 18 (two years ago)")
    _doors(r18, r18["inside"])
    for p in GEO["387"]["people"]:   # (the file's boulders: Strength)
        if p["n"] in (0, 1):
            _put_char(r18, p["x"], p["y"], "b")
    r18["edge_to"] = {"63,%d" % y: [1, y] for y in to18}
    r18["split"] = True
    out["r18"] = r18
    lab = room(239, {1: _pball("Poke Ball by the machines", "DUBIOUS_DISC", "p2_dubious_disc", "a Dubious Disc")}, {}, (21, 7))
    lab["title"] = "P2 Laboratory"
    p2 = route(238, {1: _pball("Poke Ball by the lab", "TM126", "p2_tm126", "TM126 Thunderbolt")},
               {}, exits={"<": ("PAST_UNOVA_ROUTE_17", [(0, y) for y in toP2_e]), "v": ("PAST_UNOVA_ROUTE_17", [(x - 32, 31) for x in toP2_n])},
               trainers={0: "Scientist Nathan"}, rooms={"lab": lab}, inside={"21,7": "lab"}, title="P2 Laboratory (two years ago)")
    _doors(p2, p2["inside"])
    p2["edge_to"] = {**{"%d,31" % (x - 32): [x, 33] for x in toP2_n}, **{"0,%d" % y: [30, y] for y in toP2_e}}
    p2["split"] = True
    out["p2"] = p2
    return out


PAST_IS = _past(_past_isles)
# (Route 1's gate two years ago: on west to Route 17)
_g1 = PAST_W["route1"]["rooms"]["gate"]
_d17 = next(d for d in GEO_W1["318"]["doors"] if d["to"] == 423)
for _k in range(max(1, _d17.get("h", 1))):
    _put_char(_g1, _d17["x"], _d17["y"] + _k, "<")
_g1["exits"]["<"] = "PAST_UNOVA_ROUTE_17"



# ---- 12c, part 20 (11-26): two years ago, Giant Chasm off Route 13's north edge (230 the mouth, at block 21,4 right above
# Route 13's 20-23,5-8: its foot x 14-17 meets Route 13's x 46-49), the cave 231 (the file's boulders, Strength) and the
# crater forest 232. Kyurem's cave 234 is left out: Kyurem is today's (Black 2's Giant Chasm) - one of each legend a
# playthrough; 233, the forest's second state, too.
def _chasm_land(z, x, y):
    rows = GEO[str(z)]["rows"]
    for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
        if 0 <= y + dy < len(rows) and rows[y + dy][x + dx] != "c":
            return [x + dx, y + dy]
    return [x, y - 1]


def _past_chasm():
    out = {}
    foot = [x for x in range(14, 18)]
    mouth = route(230, {}, {}, exits={"v": ("PAST_UNOVA_ROUTE_13", [(x, 31) for x in foot]), "^": ("PAST_GIANT_CHASM_CAVE", [(12, 24)])},
                  title="Giant Chasm (two years ago)")
    mouth["edge_to"] = {**{"%d,31" % x: [x + 32, 1] for x in foot}, "12,24": _chasm_land(231, 23, 62)}
    out["mouth"] = mouth
    # (the file's three balls here - Star Pieces at 13,7 and 9,52, a Comet Shard at 39,7 - sit in pockets walled off on
    # White's grid: left out, like Route 13's TM120)
    cave = route(231, {},
        {}, exits={"v": ("PAST_GIANT_CHASM", [(23, 62)]), "^": ("PAST_GIANT_CHASM_FOREST", [(23, 50)])},
        hidden={"15,58": "BIG_MUSHROOM", "2,7": "TINY_MUSHROOM", "24,5": "TINY_MUSHROOM"},
        title="Giant Chasm (two years ago)")
    for p in GEO["231"]["people"]:   # (the file's boulders: Strength)
        if p["n"] in (0, 1, 2, 3):
            _put_char(cave, p["x"], p["y"], "b")
    _put_char(cave, 23, 48, "c")   # (the door to 233, the forest's other state: the one way on is 232's)
    cave["edge_to"] = {"23,62": _chasm_land(230, 12, 24), "23,50": _chasm_land(232, 26, 79)}
    cave["split"] = True
    out["cave"] = cave
    forest = route(232, {
        0: _pball("Poke Ball in the crater grass", "REVIVE", "gc_revive", "a Revive"),
        1: _pball("Poke Ball by the trees", "CARBOS", "gc_carbos", "a Carbos"),
        2: _pball("Poke Ball by the pond", "TM135", "gc_tm135", "TM135 Ice Beam"),
        3: _pball("Poke Ball in the east", "FULL_HEAL", "gc_full_heal", "a Full Heal"),
        4: _pball("Poke Ball in the west", "MAX_POTION", "gc_max_potion", "a Max Potion"),
        5: _pball("Poke Ball in the south grass", "TM054", "gc_tm054", "TM054 Psyshock"),
        6: _pball("Poke Ball in the south-west", "MAX_ELIXIR", "gc_max_elixir", "a Max Elixir"),
        7: _pball("Poke Ball in the south-east", "MAX_REVIVE", "gc_max_revive", "a Max Revive")},
        {}, exits={"v": ("PAST_GIANT_CHASM_CAVE", [(26, 79)])},
        title="Giant Chasm (two years ago)")
    _put_char(forest, 62, 21, "c")   # (Kyurem's cave 234: today's)
    for _x in (21, 22):   # (the 2-wide path up into the crater's north-west: White's grid walls its one row at y 47)
        _put_char(forest, _x, 47, ".")
    forest["edge_to"] = {"26,79": _chasm_land(231, 23, 50)}
    forest["split"] = True
    out["forest"] = forest
    return out


PAST_GC = _past(_past_chasm)
# (Route 13 two years ago: its north edge up into Giant Chasm)
_r13 = PAST_SO["r13"]
for _x in range(46, 50):
    _put_char(_r13, _x, 0, "^")
_r13["exits"]["^"] = "PAST_GIANT_CHASM"
_r13["edge_to"].update({"%d,0" % x: [x - 32, 30] for x in range(46, 50)})



def _triad(n, label, tid, double, flag, after):
    b = _b2(tid, dialogue={"player_won": ["Shadow Triad: ...We have seen your strength."]})
    if double:
        b["battle_options"] = {"double": True}
    return {"text": label, "action": "EVENT", "_look": "sheet:b2_c182.png",
            "condition": ["beat_unova_champion"] + (["%s" % after] if after else []) + ["not:" + flag], "event": {
                "lines": ["Shadow Triad: You are the one who defeated Lord Ghetsis. Show us that strength once more."],
                "battle": b, "flag": flag}}


ICIRRUS_ROOMS = {
    "gym": room(114, {0: _say("Woman in the old Gym", "Brycen decided to return to his acting roots. He's working hard at "
                              "Pokestar Studios now!")}, {}, (11, 7)),
    "center": room(115, {1: {"text": "Pokémon Center", "action": "HEAL"}, 0: {"text": "Shop", "action": "SHOP"},
                         2: _say("Clerk ", "Specialty Poke Balls are over here!"),
                         7: {"text": "Ore Collector", "action": "EVENT", "event": {
                             "lines": ["I collect stones, gems and minerals. Sell them to me at the counter: I pay well for "
                                       "Comet Shards and Pearl Strings!"]}},
                         9: {"text": "Battle Girl in the Center", "action": "EVENT", "event": {
                             "lines": ["You look like you train hard! Take this, it suits a fighter.", "You received a Black Belt!"],
                             "gift_item": {"BLACK_BELT": 1}, "flag": "b2_icirrus_black_belt",
                             "done": ["Keep training hard!"]}},
                         10: _say("Cubchoo", "Cuuub!")},
                    {}, (24, 35)),
    "house_c": room(116, {0: _say("Woman in the house", "After Brycen left, challengers stopped coming to the Gym... Things around "
                                  "you change, even if you don't."),
                          1: _say("Cubchoo", "Chooo!"),
                          2: _say("Girl in the house", "Hey! Brycen is a popular actor again, just like he used to be!"),
                          3: _say("Gentleman in the house", "Reshiram and Zekrom have lived for thousands of years. They have met "
                                  "many heroes... but the truth remains a mystery, and the world still isn't ideal.")},
                     {}, (25, 21)),
    "aha": room(117, {1: {"text": "Aha", "action": "EVENT", "event": {
                          "lines": ["Aha: Do you like quiz shows? Here's today's question! ...Wye: Psst, the hint is in the name!",
                                    "Aha: Correct! You win an Antidote!"],
                          "gift_item": {"ANTIDOTE": 1}, "daily": True, "flag": "b2_icirrus_quiz",
                          "done": ["Aha: That's all for today's quiz! Come back tomorrow!"]}},
                      0: _say("Wye", "Wye: I want to be on TV soon!"), 2: _say("Ditoh", "Ditoh: Gussssssssstle!")},
                 {}, (23, 7)),
    "fan_club": room(119, {2: {"text": "Fan Club member", "action": "EVENT", "event": {"lines": [
                               "Shall I check your Pokemon's mood? ...It looks very happy to be with you!"]}},
                           0: _say("Fan Club Chairman", "Welcome to the Pokemon Fan Club! Show me a Pokemon you've raised well, and "
                                   "I'll have something for you!"),
                           1: _say("Munna", "Muuun!"), 3: _say("Audino", "Dii?"), 4: _say("Roggenrola", "Rola."),
                           5: _say("Pokemon in the club", "Glibalugga!"), 6: _say("Ducklett", "Quaa!")},
                      {}, (9, 21)),
}
ICIRRUS = town(
    113, {1: _say("Man by the tower road", "Always, the tower looms over us, disdainful of the wind and snow. Perhaps it tells us "
                  "not to forget dreams and ideals..."),
          3: _say("Black Belt in town", "Brycen has trained in the martial arts with Ice-type Pokemon since he was a child. Now "
                  "he's an action star!"),
          4: _say("Singer", "Truth! Ideals! Two dragons!"), 5: _say("Singer ", "When one is divided, the world will broaden!"),
          6: _say("Singer  ", "Fused by splicers. Divided by splicers."),
          7: _say("Singer   ", "Truth and ideals. Move forward hand in hand!"),
          8: _say("Parasol Lady in the wetlands", "When the wetlands freeze, it's slippery. I wonder how wetland Pokemon manage?",
                  "If you walk in the wetlands, you might surprise wild Pokemon into popping out!"),
          10: _triad(10, "Shadow Triad", 687, False, "b2_triad_1", None),
          11: _triad(11, "Shadow Triad ", 688, True, "b2_triad_2", "b2_triad_1"),
          12: _triad(12, "Shadow Triad  ", 689, True, "b2_triad_3", "b2_triad_2"),
          15: _ball("Poke Ball past the bridge", "PP_UP", "b2_icirrus_pp_up", name="a PP Up")},
    {}, {114: ("house", "gym"), 115: ("center", "center"), 116: ("house", "house_c"), 117: ("house", "aha"),
         119: ("house", "fan_club"), 202: ("gate", None, "TWIST_MOUNTAIN")},
    ICIRRUS_ROOMS,
    edges={"^": ("DRAGONSPIRAL_TOWER", [(x, 0) for x in range(17, 23)]), ">": ("UNOVA_ROUTE_8", [(x, 32) for x in range(48, 54)])},
    title="Icirrus City")
_wall(ICIRRUS, 32, 0, 63, 31)   # (Route 8's corner of the canvas; the south-east house 118 and the west Max Elixir sit in parts
#  that join only past this crop's edges: left out till Icirrus is re-cropped)
ICIRRUS["edge_to"] = dict({"%d,0" % x: [x, 30] for x in range(17, 23)}, **{"%d,32" % x: [x - 34, 30] for x in range(48, 54)})
ICIRRUS["gated_exits"] = {"TWIST_MOUNTAIN": ["beat_unova_champion"]}
for _r, _t in (("gym", "Former Icirrus Gym"), ("center", "Pokémon Center"), ("house_c", "House"), ("aha", "Aha's House"),
               ("fan_club", "Pokémon Fan Club")):
    ICIRRUS["rooms"][_r]["title"] = _t

_DT_DRAGON = [{"text": n, "action": "BOSS", "color": "RED", "_look": "mon:%d" % pid,
               "condition": ["unova_version:" + v, "b2_n_beaten", "not:b2_dt_dragon"],
               "boss": {"id": pid, "name": n, "level": 70, "victory_flag": "b2_dt_dragon",
                        "lines": ["The %s in your Bag trembles... It floats up, drinking in the tower's aura, and wakes as %s!"
                                  % (stone, n)]}}
              for n, pid, v, stone in (("Zekrom", 644, "BLACK_2", "Dark Stone"), ("Reshiram", 643, "WHITE_2", "Light Stone"))]
DT_FLOORS = {
    "grounds": room(206, {0: _ball("Poke Ball in the grounds", "CARBOS", "b2_dt_carbos", name="a Carbos")}, {}, (19, 13),
                    stairs={207: ("^", "ROOM:f1")}),
    "f1": room(207, {}, {}, None, stairs={206: ("v", "ROOM:grounds"), 208: ("^", "ROOM:f2")}),
    "f2": room(208, {1: _ball("Poke Ball under a column", "ELIXIR", "b2_dt_elixir", name="an Elixir"),
                     2: _ball("Poke Ball on a broken column", "ULTRA_BALL", "b2_dt_ultra_ball", name="an Ultra Ball")},
               {}, None, stairs={207: ("v", "ROOM:f1"), 209: ("^", "ROOM:f3")}),
    "f3": room(209, {0: _ball("Poke Ball in the north-east", "PROTEIN", "b2_dt_protein", name="a Protein"),
                     1: _ball("Poke Ball past the ramps", "SHINY_STONE", "b2_dt_shiny_stone", name="a Shiny Stone")},
               {}, None, stairs={208: ("v", "ROOM:f2"), 210: ("^", "ROOM:f4")}),
    "f4": room(210, {0: _ball("Poke Ball in a row", "ADAMANT_ORB", "b2_dt_adamant_orb", name="an Adamant Orb"),
                     1: _ball("Poke Ball in a row ", "GRISEOUS_ORB", "b2_dt_griseous_orb", name="a Griseous Orb"),
                     2: _ball("Poke Ball in a row  ", "LUSTROUS_ORB", "b2_dt_lustrous_orb", name="a Lustrous Orb")},
               {}, None, stairs={209: ("v", "ROOM:f3"), 211: ("^", "ROOM:f5")}),
    "f5": room(211, {0: _ball("Poke Ball on the outer ring", "PP_MAX", "b2_dt_pp_max", name="a PP Max"),
                     1: _ball("Poke Ball by the column", "MAX_REVIVE", "b2_dt_max_revive", name="a Max Revive"),
                     2: _ball("Poke Ball on the inner ring", "TM078", "b2_dt_tm078", name="TM078 Dragon Claw")},
               {}, None, stairs={210: ("v", "ROOM:f4"), 212: ("^", "ROOM:f6")}),
    "f6": room(212, {0: _ball("Poke Ball on the path", "COMET_SHARD", "b2_dt_comet_shard", name="a Comet Shard")},
               {}, None, stairs={211: ("v", "ROOM:f5"), 213: ("^", "ROOM:top")}),
    "top": room(213, {0: _DT_DRAGON}, {}, None, stairs={212: ("v", "ROOM:f6")}),
}
DT_FLOORS["f2"]["hidden"] = {"15,2": "RED_SHARD"}
DT_FLOORS["top"]["hidden"] = {"22,8": "COMET_SHARD"}
for _r, _t in (("grounds", "Dragonspiral Tower"), ("f1", "Dragonspiral Tower 1F"), ("f2", "Dragonspiral Tower 2F"),
               ("f3", "Dragonspiral Tower 3F"), ("f4", "Dragonspiral Tower 4F"), ("f5", "Dragonspiral Tower 5F"),
               ("f6", "Dragonspiral Tower 6F"), ("top", "Dragonspiral Tower 7F")):
    DT_FLOORS[_r]["title"] = _t
DRAGONSPIRAL = route(205, {},   # (the file's NeverMeltIce at (14, 19) sits in the foot's wall on our grid: left out)
                     {}, exits={"v": ("ICIRRUS_CITY", [(x, 31) for x in range(17, 23)])},
                     rooms=DT_FLOORS, inside={"19,13": "grounds", "20,13": "grounds"}, title="Dragonspiral Tower")
_doors(DRAGONSPIRAL, DRAGONSPIRAL["inside"])
DRAGONSPIRAL["edge_to"] = {"%d,31" % x: [x, 1] for x in range(17, 23)}


MAPS = {"ASPERTIA_CITY": ASPERTIA, "UNOVA_ROUTE_19": ROUTE_19, "FLOCCESY_TOWN": FLOCCESY, "UNOVA_ROUTE_20": ROUTE_20,
        "FLOCCESY_RANCH_OUTSIDE": RANCH_OUTSIDE, "FLOCCESY_RANCH": RANCH, "PLEDGE_GROVE": PLEDGE_GROVE,
        "VIRBANK_CITY": VIRBANK, "VIRBANK_COMPLEX_OUTSIDE": COMPLEX_OUTSIDE, "VIRBANK_COMPLEX": COMPLEX, "POKESTAR_STUDIOS": POKESTAR,
        "CASTELIA_CITY": CASTELIA,
        "CASTELIA_SEWERS": SEWERS, "CASTELIA_EMPTY_LOT": EMPTY_LOT, "LIBERTY_GARDEN": LIBERTY_GARDEN,
        "ROYAL_UNOVA": ROYAL_UNOVA,
        "UNOVA_ROUTE_4": ROUTE_4, "DESERT_RESORT_ENTRANCE": DESERT_ENTRANCE, "DESERT_RESORT": DESERT_RESORT,
        "RELIC_CASTLE": RELIC_CASTLE, "JOIN_AVENUE": JOIN_AVENUE,
        "NIMBASA_CITY": NIMBASA, "UNOVA_ROUTE_16": ROUTE_16, "LOSTLORN_FOREST": LOSTLORN, "UNOVA_ROUTE_5": ROUTE_5,
        "ANVILLE_TOWN": ANVILLE, "DRIFTVEIL_CITY": DRIFTVEIL, "DRIFTVEIL_DRAWBRIDGE": DRAWBRIDGE,
        "PWT": PWT_GROUNDS, "PLASMA_FRIGATE": FRIGATE, "RELIC_PASSAGE_NORTH": RP_NORTH, "RELIC_PASSAGE_MIDDLE": RP_MIDDLE,
        "RELIC_PASSAGE": RP_SOUTH, "RELIC_CASTLE_DEPTHS": DEPTHS,
        "UNOVA_ROUTE_6": ROUTE_6, "CHARGESTONE_CAVE_ENTRANCE": CHARGE_ENTRANCE, "CHARGESTONE_CAVE": CHARGE_1F,   # (batch 6a)
        "CHARGESTONE_CAVE_B1F": CHARGE_B1F, "CHARGESTONE_CAVE_B2F": CHARGE_B2F, "MISTRALTON_CAVE": MISTRAL_1F,
        "MISTRALTON_CAVE_2F": MISTRAL_2F, "GUIDANCE_CHAMBER": GUIDANCE,
        "MISTRALTON_CITY": MISTRALTON, "UNOVA_ROUTE_7": ROUTE_7, "TWIST_MOUNTAIN_ENTRANCE": TWIST_MOUTH,   # (batch 6b)
        "CELESTIAL_TOWER": CT_1F, "CELESTIAL_TOWER_2F": CT_2F, "CELESTIAL_TOWER_3F": CT_3F, "CELESTIAL_TOWER_4F": CT_4F,
        "CELESTIAL_TOWER_ROOF": CT_ROOF,
        "LENTIMAS_TOWN": LENTIMAS, "REVERSAL_MOUNTAIN": REVERSAL, "REVERSAL_MOUNTAIN_ENTRY": RM_ENTRY,   # (batch 7a)
        "REVERSAL_MOUNTAIN_INSIDE": RM_INSIDE, "REVERSAL_MOUNTAIN_SOUTH": RM_SOUTH, "STRANGE_HOUSE": STRANGE_HOUSE,
        "UNDELLA_TOWN": UNDELLA, "UNDELLA_BAY": UNDELLA_BAY_MAP, "UNOVA_ROUTE_13": ROUTE_13, "LACUNOSA_TOWN": LACUNOSA,   # (batch 7b)
        "UNOVA_ROUTE_12": ROUTE_12, "VILLAGE_BRIDGE": VILLAGE_BRIDGE_MAP, "UNOVA_ROUTE_11": ROUTE_11,   # (batch 8a)
        "OPELUCID_CITY": OPELUCID,
        "UNOVA_ROUTE_9": ROUTE_9, "MARINE_TUBE": MARINE_TUBE_MAP,   # (batch 8b)
        "HUMILAU_CITY": HUMILAU, "UNOVA_ROUTE_22": ROUTE_22, "UNOVA_ROUTE_21": ROUTE_21, "SEASIDE_CAVE": SEASIDE,   # (batch 9a)
        "SEASIDE_CAVE_B1F": SEASIDE_B1F, "GIANT_CHASM": CHASM, "GIANT_CHASM_FOREST": FOREST,
        "GIANT_CHASM_CAVE": CHASM_CAVE,
        "UNOVA_ROUTE_23": ROUTE_23, "VICTORY_ROAD_UNOVA": VR_OUTSIDE, "VICTORY_ROAD_CAVE_1F": VR_1F, "VICTORY_ROAD_GROVE": VR_GROVE,
        "VICTORY_ROAD_RIVER": VR_RIVER, "VICTORY_ROAD_CAVE_2F": VR_2F, "VICTORY_ROAD_2F_BACK": VR_2F_BACK,
        "VICTORY_ROAD_MOUNTAINSIDE": VR_MOUNTAIN, "VICTORY_ROAD_3F": VR_3F, "VICTORY_ROAD_TUNNEL": VR_TUNNEL,   # (batch 10a)
        "UNOVA_POKEMON_LEAGUE": LEAGUE,   # (batch 10b)
        "UNOVA_ROUTE_14": ROUTE_14, "N_CASTLE": N_CAVE, "SKYARROW_BRIDGE": SKYARROW, "PINWHEEL_FOREST": PINWHEEL, "PINWHEEL_FOREST_OUTSIDE": PINWHEEL_OUT, "NACRENE_CITY": NACRENE, "UNOVA_ROUTE_3": ROUTE_3, "WELLSPRING_CAVE": WELLSPRING, "WELLSPRING_CAVE_B1F": WELLSPRING_B1, "STRIATON_CITY": STRIATON, "DREAMYARD": DREAMYARD_MAP, "DREAMYARD_B1F": DREAMYARD_B1, "UNOVA_ROUTE_2": ROUTE_2, "ACCUMULA_TOWN": ACCUMULA, "UNOVA_ROUTE_1": ROUTE_1, "NUVEMA_TOWN": NUVEMA, "PAST_NUVEMA_TOWN": PAST_NUVEMA, "PAST_UNOVA_ROUTE_1": PAST_W["route1"], "PAST_ACCUMULA_TOWN": PAST_W["accumula"], "PAST_UNOVA_ROUTE_2": PAST_W["route2"], "PAST_STRIATON_CITY": PAST_W["striaton"], "PAST_DREAMYARD": PAST_W["dreamyard"], "PAST_DREAMYARD_B1F": PAST_W["dreamyard_b1"], "PAST_UNOVA_ROUTE_3": PAST_M["route3"], "PAST_WELLSPRING_CAVE": PAST_M["ws"], "PAST_WELLSPRING_CAVE_B1F": PAST_M["ws1"], "PAST_NACRENE_CITY": PAST_M["nacrene"], "PAST_PINWHEEL_FOREST_OUTSIDE": PAST_M["pwo"], "PAST_PINWHEEL_FOREST": PAST_M["pw"], "PAST_CASTELIA_CITY": PAST_C["castelia"], "PAST_SKYARROW_BRIDGE": PAST_C["sky"], "PAST_UNOVA_ROUTE_4": PAST_E["r4"], "PAST_DESERT_RESORT_ENTRANCE": PAST_E["de"], "PAST_DESERT_RESORT": PAST_E["desert"], "PAST_RELIC_CASTLE": PAST_E["rc"], "PAST_NIMBASA_CITY": PAST_E["nimbasa"], "PAST_UNOVA_ROUTE_5": PAST_D["r5"], "PAST_DRIFTVEIL_DRAWBRIDGE": PAST_D["db"], "PAST_DRIFTVEIL_CITY": PAST_D["drift"], "PAST_COLD_STORAGE": PAST_S["cs"], "PAST_UNOVA_ROUTE_6": PAST_S["r6"], "PAST_CHARGESTONE_CAVE_ENTRANCE": PAST_S["ce"], "PAST_CHARGESTONE_CAVE": PAST_S["c1"], "PAST_CHARGESTONE_CAVE_B1F": PAST_S["c2"], "PAST_CHARGESTONE_CAVE_B2F": PAST_S["c3"], "PAST_MISTRALTON_CITY": PAST_S["mist"], "PAST_UNOVA_ROUTE_7": PAST_P["r7"], "PAST_CELESTIAL_TOWER": PAST_P["ct1"], "PAST_CELESTIAL_TOWER_2F": PAST_P["ct2"], "PAST_CELESTIAL_TOWER_3F": PAST_P["ct3"], "PAST_CELESTIAL_TOWER_4F": PAST_P["ct4"], "PAST_CELESTIAL_TOWER_ROOF": PAST_P["ct5"], "PAST_TWIST_MOUNTAIN_ENTRANCE": PAST_P["tm0"], "PAST_TWIST_MOUNTAIN": PAST_P["tm200"], "PAST_TWIST_MOUNTAIN_MIDDLE": PAST_P["tm199"], "PAST_TWIST_MOUNTAIN_UPPER": PAST_P["tm201"], "PAST_TWIST_MOUNTAIN_NORTH": PAST_P["tm202"], "PAST_ICIRRUS_CITY": PAST_F["ici"], "PAST_DRAGONSPIRAL_TOWER": PAST_F["dt"], "PAST_UNOVA_ROUTE_8": PAST_O["r8"], "PAST_MOOR_OF_ICIRRUS": PAST_O["moor"], "PAST_TUBELINE_BRIDGE": PAST_O["tl"], "PAST_UNOVA_ROUTE_9": PAST_O["r9"], "PAST_OPELUCID_CITY": PAST_O["ope"], "PAST_UNOVA_ROUTE_10": PAST_V["r10"], "PAST_VICTORY_ROAD": PAST_V["vr"], "PAST_POKEMON_LEAGUE": PAST_L["lg"], "PAST_N_CASTLE": PAST_N["castle"], "PAST_UNOVA_ROUTE_11": PAST_EA["r11"], "PAST_VILLAGE_BRIDGE": PAST_EA["vb"], "PAST_UNOVA_ROUTE_12": PAST_EA["r12"], "PAST_LACUNOSA_TOWN": PAST_EA["lac"], "PAST_UNOVA_ROUTE_13": PAST_SO["r13"], "PAST_UNDELLA_TOWN": PAST_SO["und"], "PAST_UNDELLA_BAY": PAST_SO["bay"], "PAST_UNOVA_ROUTE_14": PAST_SH["r14"], "PAST_ABUNDANT_SHRINE": PAST_SH["shrine"], "PAST_UNOVA_ROUTE_15": PAST_WF["r15"], "PAST_WHITE_FOREST": PAST_WF["wf"], "PAST_UNOVA_ROUTE_16": PAST_LL["r16"], "PAST_LOSTLORN_FOREST": PAST_LL["ll"], "PAST_UNOVA_ROUTE_17": PAST_IS["r17"], "PAST_UNOVA_ROUTE_18": PAST_IS["r18"], "PAST_P2_LABORATORY": PAST_IS["p2"], "PAST_GIANT_CHASM": PAST_GC["mouth"], "PAST_GIANT_CHASM_CAVE": PAST_GC["cave"], "PAST_GIANT_CHASM_FOREST": PAST_GC["forest"], "TUBELINE_BRIDGE": TUBELINE, "UNOVA_ROUTE_8": ROUTE_8, "MOOR_OF_ICIRRUS": MOOR, "ICIRRUS_CITY": ICIRRUS, "DRAGONSPIRAL_TOWER": DRAGONSPIRAL, "BLACK_CITY": BLACK_CITY, "WHITE_FOREST": WHITE_FOREST, "ABUNDANT_SHRINE": SHRINE, "UNOVA_ROUTE_15": ROUTE_15, "MARVELOUS_BRIDGE": BRIDGE}   # (batch 11a)
