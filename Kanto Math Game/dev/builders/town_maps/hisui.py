"""Hisui's walkable maps (12-01, the pilot): Legends: Arceus's own ground and models at 2 m a tile (rooms 1 m), live 3D.

The layout comes from hisui_geo.json, which kanto_handoff/hisui_rom_tools/hisui_import.py writes from Jordan's own file
(the walk grid from the game's height map, models and water; doors from its scene links; people with their spot at every
story stage; the game's place names) and each map's live 3D scene (assets/la_3d, "la_ground/<scene>.png"). This file
adds what the file can't say in our words: who each person is and what they say, what each door opens, the story.
People are fan-made 2D sheets (dev/builders/hisui_people.py, hi_*.png). Plan: kanto_handoff/ROADMAP_HISUI.md; answers:
questions/HISUI.md.

Map keys: the geo's own names, except where an older region already uses the name (Sinnoh's menu-era Hisui):
JUBILIFE_VILLAGE -> HISUI_JUBILIFE (later: LAKE_VERITY / LAKE_VALOR / SOLACEON_RUINS get HISUI_ too).

The pilot (Legends: Arceus's prologue and missions 1-5, in our words): you fall through the rift onto Prelude Beach;
Professor Laventon's three Pokemon have run off - you catch them back; he takes you to Jubilife Village and the Galaxy
Hall, where Commander Kamado lets you try out; a night in your quarters; at the front gate Laventon lets you pick a
partner and Volo, a Ginkgo Guild merchant, battles you; in the Obsidian Fieldlands your Survey Corps senior (Akari for a
boy, Rei for a girl) gives you Kamado's entry trial - catch a Bidoof, a Starly and a Shinx; Kamado makes you a member;
Cyllene sets you up; Laventon gives the Pokedex and asks for a Buizel; Cyllene's first star; the Training Grounds, where
your senior battles you. Flags hi_*; conditions and events src/world/hisui_story.py.
No stand-in sheets left in the pilot (12-01).
"""
import json
import os

GEO = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hisui_geo.json"), encoding="utf-8"))
LETTERS = "ABCEFGHIJKLMOPQRSTUVWYZ"          # (building letters: not D, N or X)
OPEN = '.",s'
STARTED = "received_starter_hisui"
W = "world:hisui_story:"
KEYS = {"JUBILIFE_VILLAGE": "HISUI_JUBILIFE"}   # (geo key -> map key where the plain name is taken)

# The cast's sheets (hi_*.png: dev/builders/hisui_people.py). Stand-ins marked.
LAVENTON = "sheet:hi_laventon.png"      # (Jordan 12-01: sheet 19 of his saves)
KAMADO = "sheet:hi_kamado.png"           # (Jordan 12-01: his template, colours swapped - hisui_recolour.py)
ZISU = "sheet:hi_zisu.png"               # (Jordan 12-01: sheet 16, red hair + a big ponytail: hisui_zisu.py)
CYLLENE, VOLO, AKARI, REI = "sheet:hi_cyllene.png", "sheet:hi_volo.png", "sheet:hi_akari.png", "sheet:hi_rei.png"
ANVIN, NURSE, GUARD_M, GUARD_F = "sheet:hi_anvin.png", "sheet:hi_nurse.png", "sheet:hi_security_m.png", "sheet:hi_security_f.png"


def _say(text, *lines, **kw):
    out = {"text": text, "action": "EVENT", "event": {"lines": list(lines)}}
    out.update(kw)
    return out


def _ev(text, look, event, cond=(), **kw):
    out = {"text": text, "action": "EVENT", "_look": look, "event": event, "condition": list(cond)}
    out.update(kw)
    return out


def _senior(cond, *lines, event=None):
    """Your Survey Corps senior: Akari for a boy, Rei for a girl (as Legends: Arceus)."""
    out = []
    for name, look, who in (("Akari", AKARI, "male_player"), ("Rei", REI, "female_player")):
        ev = dict(event or {})
        ev["lines"] = [l.replace("{senior}", name) for l in lines] + list(ev.get("lines", []))
        out.append(_ev(name, look, ev, list(cond) + [W + who]))
    return out


def _picture(g):
    return {"_picture": {"f": "la_ground/%s.png" % g["scene"], "at": list(g["scene_at"]), "px": 32},
            "_buildings_in_picture": True, "_signs_in_picture": True, "_shadows": True}


def _open_near(key, x, y, ok=OPEN):
    """The nearest open tile to (x, y) on key's grid."""
    rows = GEO[key]["rows"]
    best = None
    for yy, r in enumerate(rows):
        for xx, c in enumerate(r):
            if c in ok:
                d = abs(xx - x) + abs(yy - y)
                if best is None or d < best[0]:
                    best = (d, xx, yy)
    return best[1], best[2]


def _base(key, room=False):
    g = GEO[key]
    m = {"art": list(g["rows"]), "exits": {}, "buildings": {}, "roofs": _picture(g), "signs": [], "people": [],
         "edge_to": {}}
    if room:
        m["theme"] = "room"
    return m


def _add(m, key, x, y, opt, snap=True):
    """Someone on the map at (x, y) (or the nearest open tile), slotted in the reading order the walker pairs them by."""
    if snap:
        x, y = _open_near(key, x, y, ok=OPEN) if m["art"][y][x] not in OPEN else (x, y)
    ns = sorted((b, a) for b, r in enumerate(m["art"]) for a, c in enumerate(r) if c == "N")
    i = sum(1 for t in ns if t < (y, x))
    m["art"][y] = m["art"][y][:x] + "N" + m["art"][y][x + 1:]
    m["people"].insert(i, opt)


def _set(m, x, y, ch):
    m["art"][y] = m["art"][y][:x] + ch + m["art"][y][x + 1:]


def _door(m, x, y, kind, room, letters):
    """A one-row building round a door tile: its inside is room."""
    _set(m, x, y, "D")
    L = next(letters)
    for xx in (x - 1, x + 1):
        if 0 <= xx < len(m["art"][0]) and m["art"][y][xx] == "c":
            _set(m, xx, y, L)
    m["buildings"][L] = kind
    m.setdefault("inside", {})["%d,%d" % (x, y)] = room


def _link(a_key, a, b_key, b):
    """Join two maps that meet in the file's world on one line (alola.py's _link): every tile open on both sides."""
    ga, gb = GEO[a_key], GEO[b_key]
    (ax, az), (bx, bz) = ga["origin"], gb["origin"]
    if az + ga["h"] == bz:
        pairs = [((x, ga["h"] - 1), (x + ax - bx, 0), "v", "^") for x in range(ga["w"])]
    elif bz + gb["h"] == az:
        pairs = [((x, 0), (x + ax - bx, gb["h"] - 1), "^", "v") for x in range(ga["w"])]
    elif ax + ga["w"] == bx:
        pairs = [((ga["w"] - 1, y), (0, y + az - bz), ">", "<") for y in range(ga["h"])]
    else:
        pairs = [((0, y), (gb["w"] - 1, y + az - bz), "<", ">") for y in range(ga["h"])]
    n = 0
    for (x1, y1), (x2, y2), ca, cb in pairs:
        if not (0 <= x2 < gb["w"] and 0 <= y2 < gb["h"]):
            continue
        if a["art"][y1][x1] in OPEN and b["art"][y2][x2] in OPEN:
            _set(a, x1, y1, ca)
            _set(b, x2, y2, cb)
            a["edge_to"]["%d,%d" % (x1, y1)] = [x2, y2]
            b["edge_to"]["%d,%d" % (x2, y2)] = [x1, y1]
            n += 1
    if n:
        a["exits"][ca], b["exits"][cb] = KEYS.get(b_key, b_key), KEYS.get(a_key, a_key)
    return n


def _gate(a, a_key, a_tiles, ca, b, b_key, b_tiles, cb):
    """A way between two maps the file keeps in different areas (Jubilife's front gate onto the Fieldlands' road):
    a_tiles on a lead to b_tiles on b (paired in order, the last reused), and back."""
    for i, (x, y) in enumerate(a_tiles):
        _set(a, x, y, ca)
        a["edge_to"]["%d,%d" % (x, y)] = list(b_tiles[min(i, len(b_tiles) - 1)])
    for i, (x, y) in enumerate(b_tiles):
        _set(b, x, y, cb)
        b["edge_to"]["%d,%d" % (x, y)] = list(a_tiles[min(i, len(a_tiles) - 1)])
    a["exits"][ca], b["exits"][cb] = KEYS.get(b_key, b_key), KEYS.get(a_key, a_key)


def _room(key, out_xy, links=()):
    """A room: its door back outside ("v" -> OUT below the town's door) and its stairs to other rooms (ROOM:name)."""
    m = _base(key, room=True)
    chars = iter("^<>ghijkqr")
    for d in GEO[key]["doors"]:
        if d.get("to") in ("JUBILIFE_VILLAGE",):
            _set(m, d["x"], d["y"], "v")
            m["exits"]["v"] = "OUT:%d,%d" % out_xy
        elif d.get("to") in dict(links):
            tgt = "ROOM:" + dict(links)[d["to"]]
            ch = next((c for c, t in m["exits"].items() if t == tgt), None) or next(chars)
            _set(m, d["x"], d["y"], ch)
            m["exits"][ch] = tgt
    return m


# =============================================================================================== Prelude Beach (prologue)
BEACH = _base("PRELUDE_BEACH")
BEACH["scenes"] = [
    {"trigger": "enter", "condition": ["not:hi_met_laventon"], "flag": "hi_met_laventon", "cast": [],
     "call": ["(You open your eyes to the sound of waves. A man in a long coat is peering down at you.)",
              "Man: Goodness, you fell right out of that tear in the sky! Are you hurt? I'm Laventon - Professor Laventon,"
              " Pokemon researcher with the Galaxy Expedition Team.",
              "Laventon: You've no Pokemon of your own? And my three have run off along the beach... Would you catch them"
              " back for me? Walk up to each one - I'll lend you some Poke Balls."]},
]
_RUN = {722: ("Rowlet", (40, 40)), 155: ("Cyndaquil", (58, 34)), 501: ("Oshawott", (30, 50))}
for _sid, (_nm, (_x, _y)) in _RUN.items():
    _add(BEACH, "PRELUDE_BEACH", _x, _y, _ev(
        _nm, "mon:%d" % _sid, {"world": "hisui_story", "runaway": _sid,
                               "lines": ["The %s looks up at you, curious." % _nm,
                                         "You threw one of Laventon's Poke Balls... Gotcha! %s was caught!" % _nm]},
        ["hi_met_laventon", "not:hi_runaway_%d" % _sid], no_tag=True))
_add(BEACH, "PRELUDE_BEACH", 78, 28, [
    _say("Professor Laventon", "Laventon: My three are somewhere along the beach - a Rowlet, a Cyndaquil and an Oshawott."
         " Walk up to each one!", _look=LAVENTON, condition=["hi_met_laventon", "not:" + W + "laventon_three"]),
    _ev("Professor Laventon", LAVENTON, {"flag": "hi_to_village", "lines": [
        "Laventon: All three, and so quickly! You've a knack for this.",
        "Laventon: Come with me to Jubilife Village, just north of here. The Galaxy Team will want to meet someone who"
        " fell from the sky - and handles Pokemon like you do!"]},
        ["hi_met_laventon", W + "laventon_three", "not:hi_to_village"]),
    _say("Professor Laventon", "Laventon: Jubilife Village is just north, up the path. After you!", _look=LAVENTON,
         condition=["hi_to_village"]),
])

# ============================================================================================== Jubilife Village + rooms
JUB = _base("JUBILIFE_VILLAGE")
_letters = iter(LETTERS)
_jdoors = {d["id"]: d for d in GEO["JUBILIFE_VILLAGE"]["doors"]}
_door(JUB, 47, 23, "gate", "hall_1f", _letters)                 # (the Galaxy Hall's front door)
_door(JUB, 61, 25, "house", "quarters", _letters)               # (your quarters)
_door(JUB, 45, 47, "house", "craftworks", _letters)             # (the Craftworks, Anvin's)
# (the rooftop door to 3F is left out: Jubilife's grid doesn't walk the roof - the hall's stairs reach 3F)
JUB["rooms"] = {
    "hall_1f": _room("GALAXY_HALL_1F", (47, 23), {"GALAXY_HALL_B1": "hall_b1", "GALAXY_HALL_2F": "hall_2f"}),
    "hall_b1": _room("GALAXY_HALL_B1", (47, 23), {"GALAXY_HALL_1F": "hall_1f"}),
    "hall_2f": _room("GALAXY_HALL_2F", (47, 23), {"GALAXY_HALL_1F": "hall_1f", "GALAXY_HALL_3F": "hall_3f"}),
    "hall_3f": _room("GALAXY_HALL_3F", (47, 23), {"GALAXY_HALL_2F": "hall_2f"}),
    "quarters": _room("YOUR_QUARTERS", (61, 25)),
    "craftworks": _room("CRAFTWORKS", (45, 47)),
}
_r = JUB["rooms"]

# Jubilife's people (the file's own spots for each): Laventon by the south gate, then at the front gate; Volo there too.
_add(JUB, "JUBILIFE_VILLAGE", 47, 68, [
    _say("Professor Laventon", "Laventon: Welcome to Jubilife Village! Everyone here came from far away to settle this"
         " land - just like you, in a way.", "Laventon: The Galaxy Hall is the big building at the top of the main street."
         " Go on in - I'll meet you inside!", _look=LAVENTON, condition=["hi_to_village", "not:hi_kamado_met"]),
])
_add(JUB, "JUBILIFE_VILLAGE", 77, 29, [
    _ev("Professor Laventon", LAVENTON, {"starter": "HISUI", "lines": [
        "Laventon: Good morning! Today's your entry trial, out in the Obsidian Fieldlands.",
        "Laventon: You'll need a partner of your own. Rowlet, Cyndaquil or Oshawott - pick whichever you like!"]},
        ["hi_rested", "not:" + STARTED]),
    _say("Professor Laventon", "Laventon: Your senior in the Survey Corps is waiting at the Fieldlands Camp, out through"
         " the gate. Good luck!", _look=LAVENTON, condition=[STARTED, "not:hi_joined"]),
])
_add(JUB, "JUBILIFE_VILLAGE", 74, 27, [
    _ev("Volo", VOLO, {"flag": "hi_volo_battled", "heal": True, "lines": [
        "Merchant: Well now, a new face! I'm Volo, a merchant with the Ginkgo Guild.",
        "Volo: A new partner Pokemon, too? Then let's see what you two can do together!"],
        "battle": {"name": "Volo", "class": "GINKGO_GUILD", "sprite": "volo.png", "team": [175], "levels": [5],
                   "movesets": {"175": ["POUND", "GROWL"]}, "rewards": {"balls": 3},
                   "dialogue": {"player_won": ["Volo: Splendid! You'll do well out there. Do come by the Ginkgo Guild's"
                                               " cart if you need anything!"]}}},
        [STARTED, "not:hi_volo_battled"]),
    _say("Volo", "Volo: The Fieldlands are full of wild Pokemon. Mind they don't catch you first!", _look=VOLO,
         condition=["hi_volo_battled", "not:hi_joined"]),
])
_add(JUB, "JUBILIFE_VILLAGE", 79, 29, _say(
    "Security Corps", "Guard: Beyond this gate are the Obsidian Fieldlands. Wild Pokemon there aren't like the ones in"
    " the village - stay sharp!", _look=GUARD_M))
_add(JUB, "JUBILIFE_VILLAGE", 52, 31, {"text": "General Store", "action": "SHOP", "_look": "sheet:hi_townsfolk_22.png"})
_add(JUB, "JUBILIFE_VILLAGE", 35, 29, _say(
    "Anvin", "Anvin: Welcome to the Craftworks! Come inside if you need Poke Balls - we make 'em fresh.", _look=ANVIN))
_add(JUB, "JUBILIFE_VILLAGE", 26, 50, _say(
    "Colza", "Colza: The farm feeds the whole village. Even the Pokemon pitch in!", _look="sheet:hi_colza.png"))
_add(JUB, "JUBILIFE_VILLAGE", 31, 9, _say(
    "Villager", "Villager: This little shrine honours the Pokemon of the land. We still don't understand them very well.",
    _look="sheet:hi_villager_f.png"))
_add(JUB, "JUBILIFE_VILLAGE", 55, 40, _say(
    "Villager", "Villager: Some folks here are still scared of Pokemon. The Galaxy Team says that'll change.",
    _look="sheet:hi_villager_m.png"))
# The Training Grounds (north-west): Zisu, then your senior's battle (mission 5).
_add(JUB, "JUBILIFE_VILLAGE", 19, 18, [
    _say("Zisu", "Zisu: The Training Grounds are for the Security Corps. Come back once you've earned your first star!",
         _look=ZISU, condition=["not:" + W + "rank:1"]),
    _ev("Zisu", ZISU, {"flag": "hi_zisu_lesson", "lines": [
        "Zisu: So you're the one with the star already! I'm Zisu, captain of the Security Corps.",
        "Zisu: Out in the wilds, a battle can come at you any time. Your senior's here - show me what you've learned!"]},
        [W + "rank:1", "not:hi_zisu_lesson"]),
    _say("Zisu", "Zisu: Good form! Keep training, and come back any time.", _look=ZISU, condition=["hi_zisu_lesson"]),
])
_TG = _senior(["hi_zisu_lesson", "not:hi_senior_battled"],
              "{senior}: All right, let's do this properly! My Pikachu's been itching for a battle.",
              event={"flag": "hi_senior_battled", "heal": True,
                     "battle": {"name": "Survey Corps Senior", "class": "GALAXY_TEAM", "sprite": "akari.png",
                                "team": [25], "levels": [9], "movesets": {"25": ["THUNDER-SHOCK", "QUICK-ATTACK", "TAIL-WHIP"]},
                                "rewards": {"balls": 5}, "dialogue": {"player_won": [
                                    "Senior: Wow, you've gotten strong! The Commander was right to take you on."]}}})
for _o, _spr in zip(_TG, ("akari.png", "rei.png")):
    _o["event"]["battle"]["sprite"] = _spr
    _o["event"]["battle"]["name"] = _o["text"]
_TG += _senior(["hi_senior_battled"], "{senior}: That's the Survey Corps for you - research by day, battles when we"
               " must! The Crimson Mirelands open at two stars. See you out there!")
_add(JUB, "JUBILIFE_VILLAGE", 22, 20, _TG)

# Galaxy Hall 1F: Laventon, Cyllene, the Medical Corps (healing).
_add(_r["hall_1f"], "GALAXY_HALL_1F", 31, 21, [
    _say("Professor Laventon", "Laventon: The Commander's office is at the very top of the hall - take the stairs up two"
         " floors. Don't be nervous!", _look=LAVENTON, condition=["hi_to_village", "not:hi_kamado_met"]),
    _say("Professor Laventon", "Laventon: Rest well tonight - your quarters are just across the street, east of the"
         " hall.", _look=LAVENTON, condition=["hi_kamado_met", "not:hi_rested"]),
    _ev("Professor Laventon", LAVENTON, {"flag": "received_pokedex_hisui", "lines": [
        "Laventon: A member at last! Then you'll need this: a Pokedex. Fill it with what you learn of each Pokemon.",
        "{player_name} received the Pokedex!",
        "Laventon: First request: I've never studied a Buizel up close. They play by the water on the Horseshoe Plains."
        " Catch one for me?"]}, ["hi_cyllene_set", "not:received_pokedex_hisui"]),
    _say("Professor Laventon", "Laventon: A Buizel, from the Horseshoe Plains - east of Aspiration Hill, by the water!",
         _look=LAVENTON, condition=["received_pokedex_hisui", "not:" + W + "caught:418"]),
    _ev("Professor Laventon", LAVENTON, {"flag": "hi_buizel_shown", "lines": [
        "Laventon: A Buizel! Look at that tail - two tails! Wonderful research. Go and tell Cyllene, she keeps the"
        " records."]}, ["received_pokedex_hisui", W + "caught:418", "not:hi_buizel_shown"]),
    _say("Professor Laventon", "Laventon: Every Pokemon you catch tells us more about Hisui. Keep it up!", _look=LAVENTON,
         condition=["hi_buizel_shown"]),
])
_add(_r["hall_1f"], "GALAXY_HALL_1F", 33, 8, [
    _say("Cyllene", "Cyllene: I'm Cyllene, captain of the Survey Corps. Members only beyond this desk.", _look=CYLLENE,
         condition=["not:hi_joined"]),
    _ev("Cyllene", CYLLENE, {"flag": "hi_cyllene_set", "gift_item": {"balls": 10, "POTION": 3}, "lines": [
        "Cyllene: So you're my newest Survey Corps member. Then listen well: we research Pokemon, and we report.",
        "Cyllene: Poke Balls and Potions - the Craftworks sells more. Now go and see the professor.",
        "{player_name} received 10 Poke Balls and 3 Potions!"]}, ["hi_joined", "not:hi_cyllene_set"]),
    _say("Cyllene", "Cyllene: Professor Laventon has your first request.", _look=CYLLENE,
         condition=["hi_cyllene_set", "not:hi_buizel_shown"]),
    _ev("Cyllene", CYLLENE, {"world": "hisui_story", "rank": 1, "flag": "hi_rank1", "lines": [
        "Cyllene: The professor told me about your Buizel. Good, solid work.",
        "Cyllene: That earns you your first star. Report to Zisu at the Training Grounds - she'll want to see you."]},
        ["hi_buizel_shown", "not:" + W + "rank:1"]),
    _say("Cyllene", "Cyllene: Earn enough research and you'll rise in rank - and the Commander will trust you with more"
         " of Hisui.", _look=CYLLENE, condition=[W + "rank:1"]),
])
_add(_r["hall_1f"], "GALAXY_HALL_1F", 19, 20, {"text": "Medical Corps", "action": "HEAL", "_look": NURSE})
# Galaxy Hall 3F: Commander Kamado's office.
_add(_r["hall_3f"], "GALAXY_HALL_3F", 10, 17, [
    _say("Commander Kamado", "Kamado: The professor tells me you fell from the sky. I don't trust what I can't explain.",
         _look=KAMADO, condition=["not:hi_to_village"]),
    _ev("Commander Kamado", KAMADO, {"flag": "hi_kamado_met", "lines": [
        "Kamado: I'm Kamado, Commander of the Galaxy Expedition Team. So you're the one who fell out of the sky.",
        "Kamado: Hisui's Pokemon are dangerous, and most of my people fear them. Yet you caught three in a morning.",
        "Kamado: Very well. Tomorrow, an entry trial in the Obsidian Fieldlands. Pass, and you may join the Survey Corps.",
        "Kamado: Fail, and you leave Jubilife. Get some rest - your quarters are across the street."]},
        ["hi_to_village", "not:hi_kamado_met"]),
    _say("Commander Kamado", "Kamado: Bidoof, Starly, Shinx. Catch all three and report to me.", _look=KAMADO,
         condition=["hi_kamado_met", "not:hi_trial_caught"]),
    _ev("Commander Kamado", KAMADO, {"flag": "hi_joined", "lines": [
        "Kamado: All three, and your senior speaks well of you. ...Fine. Welcome to the Galaxy Team's Survey Corps.",
        "Kamado: Here's your uniform. Wear it with pride - and report to Captain Cyllene downstairs."]},
        ["hi_trial_caught", "not:hi_joined"]),
    _say("Commander Kamado", "Kamado: The Galaxy Team brings order to this land. Do your part.", _look=KAMADO,
         condition=["hi_joined"]),
])
_r["quarters"]["scenes"] = [
    {"trigger": "enter", "condition": ["hi_kamado_met", "not:hi_rested"], "flag": "hi_rested", "cast": [], "heal": True,
     "call": ["(A small room with a bed and a window over the main street. You fall asleep the moment you lie down.)",
              "(Morning. Someone knocks: Laventon's voice - he'll wait for you at the village's front gate, to the east.)"]},
]
_add(_r["craftworks"], "CRAFTWORKS", 4, 8, {"text": "Anvin", "action": "SHOP", "_look": ANVIN})
JUB["scenes"] = [
    {"trigger": "enter", "condition": ["hi_to_village", "not:hi_village_seen"], "flag": "hi_village_seen", "cast": [],
     "call": ["(Jubilife Village: wooden houses, busy streets, and a tall hall over everything.)"]},
    # (the pilot's end, 12-01 - Jordan: Hisui shows on the start screen now; the rest of Hisui comes batch by batch)
    {"trigger": "enter", "condition": ["hi_senior_battled", "not:hi_pilot_end"], "flag": "hi_pilot_end", "cast": [],
     "call": ["(Word comes down from the Galaxy Hall: the Commander's next orders will take you deeper into Hisui.)",
              "(That's as far as Hisui goes for now - more of it is on its way! Explore Jubilife and the Fieldlands"
              " until then.)"]},
]
# The front gate closes the Fieldlands till you have a partner (Laventon's there with the three).
JUB["barred"] = [{"tiles": [[80, y] for y in range(26, 31)], "look": "unseen",
                  "until": {"condition": [STARTED]},
                  "lines": ["Guard: You can't go out into the Fieldlands without a Pokemon of your own!"]}]

# =================================================================================== the Obsidian Fieldlands (the trial)
ASP = _base("ASPIRATION_HILL")
HOR = _base("HORSESHOE_PLAINS")
ASP["scenes"] = [
    {"trigger": "enter", "condition": [STARTED, "not:hi_trial_brief"], "flag": "hi_trial_brief", "cast": [],
     "call": ["(The Obsidian Fieldlands: open hills as far as you can see, and wild Pokemon everywhere.)"]},
]
_add(ASP, "ASPIRATION_HILL", 59, 61, _senior(
    [STARTED, "not:hi_trial_given"],
    "{senior}: There you are! I'm your senior in the Survey Corps. The Commander asked me to watch your trial.",
    "{senior}: Catch a Bidoof, a Starly and a Shinx - all three live around Aspiration Hill. Weaken them in battle, or"
    " try a quick catch!", event={"flag": "hi_trial_given", "gift_item": {"balls": 10},
                                 "lines": ["{player_name} received 10 Poke Balls!"]})
    + _senior(["hi_trial_given", "not:" + W + "caught_all:399,396,403"],
              "{senior}: Bidoof, Starly and Shinx. You can do it!")
    + _senior(["hi_trial_given", W + "caught_all:399,396,403", "not:hi_trial_caught"],
              "{senior}: All three! You passed! Back to the Galaxy Hall - report to the Commander on the top floor.",
              event={"flag": "hi_trial_caught"})
    + _senior(["hi_trial_caught"], "{senior}: This camp is our base out here. Rest at the tent whenever you need to."))
_add(ASP, "ASPIRATION_HILL", 60, 58, {"text": "Camp", "action": "HEAL", "_look": GUARD_F})   # (the Fieldlands Camp: heal)
_link("ASPIRATION_HILL", ASP, "HORSESHOE_PLAINS", HOR)
_gate(JUB, "JUBILIFE_VILLAGE", [(80, y) for y in range(26, 31)], ">",
      ASP, "ASPIRATION_HILL", [(0, y) for y in range(28, 33)], "<")

MAPS = {"PRELUDE_BEACH": BEACH, "HISUI_JUBILIFE": JUB, "ASPIRATION_HILL": ASP, "HORSESHOE_PLAINS": HOR}
_link("JUBILIFE_VILLAGE", JUB, "PRELUDE_BEACH", BEACH)
for _m in MAPS.values():
    _m["art"] = ["".join(r) for r in _m["art"]]
