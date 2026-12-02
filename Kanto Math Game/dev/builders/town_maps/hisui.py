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
        if m["art"][y][x] not in OPEN:   # (that tile's taken now - someone else snapped there: the nearest still open)
            best = min(((abs(xx - x) + abs(yy - y), xx, yy) for yy, r in enumerate(m["art"]) for xx, c in enumerate(r)
                        if c in OPEN), default=None)
            x, y = best[1], best[2]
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



# ============================================================================== batch 1: the rest of the Obsidian Fieldlands
# The Fieldlands as hisui-2 cut them on Jordan's 4 x 4 grid (questions/HISUI.md): every outdoor map of ha_area01 is a
# route (the route walker: wild Pokemon from the game's own spawners, dev/builders/hisui_wild.py), joined edge to edge
# with every map it meets. A map can meet two on one side (the bottom row is cut on its own columns), so each
# neighbour gets its own way-out letter (routes take any lowercase letter in "exits"). Oreburrow Tunnel: its own cave
# map, its two mouths (the file's links) to Obsidian Falls and The Heartwood North. Verity Cavern (the lake's island)
# stays shut till the post-game. The balloon-race walls (ride_N) and the Noble arena's wall are only up during those
# events in the game: left open.
# Story (missions 6-7, in our words): Kamado sends you to the Heights Camp - the Noble Kleavor is in a frenzy; Mai, the
# Diamond Clan's warden of Wyrdeer, waits there; at Grandtree Arena Kleavor's warden Lian and the Pearl Clan's leader
# Irida test you; then the Noble itself (a boss battle - the balm-math Noble battle, questions 7, is its own engine
# card); after, the Celestica Flute and Wyrdeer, and Cyllene's second star (the Crimson Mirelands open at two stars).
FIELD = [k for k, e in GEO.items() if e["area"] == "ha_area01" and e.get("outdoor")]
KEYS.update({"LAKE_VERITY": "HISUI_LAKE_VERITY"})


def _key(k):
    return KEYS.get(k, k)


def _meet(a_key, b_key):
    """How two crops meet: (side of a, [(a tile), (b tile)] along the shared line) or None."""
    ga, gb = GEO[a_key], GEO[b_key]
    (ax, az), (bx, bz) = ga["origin"], gb["origin"]
    pairs = []
    if az + ga["h"] == bz or bz + gb["h"] == az:
        down = az + ga["h"] == bz
        for x in range(max(ax, bx), min(ax + ga["w"], bx + gb["w"])):
            pairs.append(((x - ax, ga["h"] - 1 if down else 0), (x - bx, 0 if down else gb["h"] - 1)))
        return ("s" if down else "n"), pairs
    if ax + ga["w"] == bx or bx + gb["w"] == ax:
        east = ax + ga["w"] == bx
        for z in range(max(az, bz), min(az + ga["h"], bz + gb["h"])):
            pairs.append(((ga["w"] - 1 if east else 0, z - az), (0 if east else gb["w"] - 1, z - bz)))
        return ("e" if east else "w"), pairs
    return None


_MAIN = {"n": "^", "s": "v", "e": ">", "w": "<"}


def _letter(m, side, target):
    for ch in _MAIN[side] + "jkqyz":
        if m["exits"].get(ch) in (None, target):
            return ch
    raise ValueError("too many ways out")


def _join(a_key, a, b_key, b):
    """_link for maps that may meet part-way and may have several neighbours on a side: a letter per neighbour."""
    meet = _meet(a_key, b_key)
    if not meet or not meet[1]:
        return 0
    side, pairs = meet
    back = {"n": "s", "s": "n", "e": "w", "w": "e"}[side]
    ca, cb = _letter(a, side, _key(b_key)), _letter(b, back, _key(a_key))
    n = 0
    for (x1, y1), (x2, y2) in pairs:
        if a["art"][y1][x1] in OPEN and b["art"][y2][x2] in OPEN:
            _set(a, x1, y1, ca)
            _set(b, x2, y2, cb)
            a["edge_to"]["%d,%d" % (x1, y1)] = [x2, y2]
            b["edge_to"]["%d,%d" % (x2, y2)] = [x1, y1]
            n += 1
    if n:
        a["exits"][ca], b["exits"][cb] = _key(b_key), _key(a_key)
    return n


FIELD_MAPS = {"ASPIRATION_HILL": ASP, "HORSESHOE_PLAINS": HOR}
for _k in FIELD:
    if _k not in FIELD_MAPS:
        FIELD_MAPS[_k] = _base(_k)
for _i, _a in enumerate(FIELD):
    for _b in FIELD[_i + 1:]:
        if {_a, _b} != {"ASPIRATION_HILL", "HORSESHOE_PLAINS"}:   # (the pilot joined those two)
            _join(_a, FIELD_MAPS[_a], _b, FIELD_MAPS[_b])

# Oreburrow Tunnel: the cave between Obsidian Falls and The Heartwood North (the file's own cave links).
TUNNEL = _base("OREBURROW_TUNNEL")
TUNNEL["theme"] = "cave"
for _i, _d in enumerate(GEO["OREBURROW_TUNNEL"]["doors"]):
    _ch = "^v"[_i]
    _set(TUNNEL, _d["x"], _d["y"], _ch)
    TUNNEL["exits"][_ch] = _d["to"]
    TUNNEL["edge_to"]["%d,%d" % (_d["x"], _d["y"])] = list(_d["arrive"])
    _out = FIELD_MAPS[_d["to"]]
    _back = next(d for d in GEO[_d["to"]]["doors"] if d.get("to") == "OREBURROW_TUNNEL")
    _ch2 = next(c for c in "nkqyz" if c not in _out["exits"])
    _set(_out, _back["x"], _back["y"], _ch2)
    _out["exits"][_ch2] = "OREBURROW_TUNNEL"
    _out["edge_to"]["%d,%d" % (_back["x"], _back["y"])] = list(_back["arrive"])
FIELD_MAPS["OREBURROW_TUNNEL"] = TUNNEL

# -------------------------------------------------------------------------------------------- batch 1: the story


def _more(m, text, opts, last_until):
    """More options for someone already standing on the map (by name), put ahead of their last, catch-all line - which
    now only shows till last_until (a condition), so two never show at once (that opens a pick-one menu)."""
    for i, p in enumerate(m["people"]):
        lst = p if isinstance(p, list) else [p]
        if any(isinstance(o, dict) and o.get("text") == text for o in lst):
            last = dict(lst[-1], condition=list(lst[-1].get("condition", [])) + ["not:" + last_until])
            m["people"][i] = lst[:-1] + [last] + list(opts)
            return
    raise KeyError(text)


LIAN = "sheet:hi_lian.png"   # (the wardens from the clan bases, Jordan 12-01: dev/builders/hisui_wardens.py)
MAI = "sheet:hi_mai.png"
IRIDA = "sheet:hi_irida.png"
_more(_r["hall_3f"], "Commander Kamado", [
    _ev("Commander Kamado", KAMADO, {"flag": "hi_m6", "lines": [
        "Kamado: You've done well. Now I need you for something only a Survey Corps member can do.",
        "Kamado: The Noble Pokemon of the Fieldlands, Kleavor, has fallen into a frenzy. It's attacking anything near it.",
        "Kamado: Go to the Heights Camp in the Deertrack Heights. The Diamond Clan's warden will meet you there."]},
        ["hi_senior_battled", "not:hi_m6"]),
    _say("Commander Kamado", "Kamado: The Noble's frenzy won't wait. Get to the Heights Camp.", _look=KAMADO,
         condition=["hi_m6", "not:hi_kleavor_calmed"]),
    _say("Commander Kamado", "Kamado: A Noble, calmed. Report to Cyllene - you've earned it.", _look=KAMADO,
         condition=["hi_kleavor_calmed"]),
], "hi_senior_battled")
_DH = FIELD_MAPS["DEERTRACK_HEIGHTS"]
_add(_DH, "DEERTRACK_HEIGHTS", 19, 104, [
    _ev("Warden Mai", MAI, {"flag": "hi_mai_met", "lines": [
        "Mai: You're the one from the Galaxy Team? I'm Mai, warden of the Diamond Clan's Wyrdeer.",
        "Mai: Lord Kleavor is the Noble of these woods. Something has driven it wild - it won't even know its own warden.",
        "Mai: Lian, its warden, is at Grandtree Arena, south-east past The Heartwood. Please - help him."]},
        ["hi_m6", "not:hi_mai_met"]),
    _say("Warden Mai", "Mai: Grandtree Arena is south-east, past The Heartwood. Hurry!", _look=MAI,
         condition=["hi_mai_met", "not:hi_kleavor_calmed"]),
    _ev("Warden Mai", MAI, {"flag": "hi_ride_wyrdeer", "gift_item": {"CELESTICA_FLUTE": 1}, "lines": [
        "Mai: You calmed Lord Kleavor! The whole clan owes you.",
        "Mai: Take this Celestica Flute. Play it, and my Wyrdeer will come to carry you - nobody crosses the Fieldlands"
        " faster!", "{player_name} received the Celestica Flute! Wyrdeer can now be called."]},
        ["hi_kleavor_calmed", "not:hi_ride_wyrdeer"]),
    _say("Warden Mai", "Mai: Wyrdeer will come whenever you play the flute.", _look=MAI, condition=["hi_ride_wyrdeer"]),
])
_add(_DH, "DEERTRACK_HEIGHTS", 21, 118, {"text": "Heights Camp", "action": "HEAL", "_look": GUARD_M})
_GA = FIELD_MAPS["GRANDTREE_ARENA"]
_add(_GA, "GRANDTREE_ARENA", 24, 46, [
    _ev("Warden Lian", LIAN, {"flag": "hi_lian_battled", "heal": True, "gift_item": {"FOREST_BALM": 10}, "lines": [
        "Lian: Mai sent you? I'm Lian, Lord Kleavor's warden. If you mean to face him, first face me!"],
        "battle": {"name": "Warden Lian", "class": "WARDEN", "sprite": "lian.png", "team": [704], "levels": [15],
                   "rewards": {"balls": 3}, "dialogue": {"player_won": [
                       "Lian: ...You're the real thing. Lord Kleavor waits in the middle of the arena.",
                       "Lian: Take these Forest Balms - Lord Kleavor loves them. Throw them at him to calm his frenzy!",
                       "{player_name} received 10 Forest Balms!"]}}},
        ["hi_mai_met", "not:hi_lian_battled"]),
    _say("Warden Lian", "Lian: Lord Kleavor... please be careful.", _look=LIAN,
         condition=["hi_lian_battled", "not:hi_kleavor_calmed"]),
    _say("Warden Lian", "Lian: Lord Kleavor is himself again. Thank you, truly.", _look=LIAN, condition=["hi_kleavor_calmed"]),
])
_add(_GA, "GRANDTREE_ARENA", 26, 47, [
    _ev("Irida", IRIDA, {"flag": "hi_irida_battled", "heal": True, "lines": [
        "Irida: I'm Irida, leader of the Pearl Clan. So the Galaxy Team sends a newcomer to face a Noble?",
        "Irida: Then show me you're strong enough to survive it!"],
        "battle": {"name": "Irida", "class": "CLAN_LEADER", "sprite": "irida.png", "team": [471], "levels": [17],
                   "rewards": {"balls": 5}, "dialogue": {"player_won": ["Irida: ...Very well. Go - and calm Lord Kleavor."]}}},
        ["hi_lian_battled", "not:hi_irida_battled"]),
    _say("Irida", "Irida: Weaken the Noble in battle, and its frenzy will pass.", _look=IRIDA,
         condition=["hi_irida_battled", "not:hi_kleavor_calmed"]),
    _say("Irida", "Irida: You calmed a Noble. Perhaps the Galaxy Team isn't so useless after all.", _look=IRIDA,
         condition=["hi_kleavor_calmed"]),
])


def _reach_near(m, x, y, sea=False):
    """The nearest tile to (x, y) you can walk to from the map's ways out (the arena's middle is a raised platform in the
    grid: the Noble waits at the nearest tile you can reach). sea: reached by water too (an island: Basculegion)."""
    a = m["art"]
    H, W = len(a), len(a[0])
    outs = "<>^vjkqyzn" + ("".join(m.get("surf_exits", ())) if sea else "")
    ok = set(OPEN) | set(outs) | (set("o") if sea else set())
    todo = [(c, r) for r in range(H) for c in range(W) if a[r][c] in outs]
    seen = set(todo)
    while todo:
        cx, cy = todo.pop()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (cx + dx, cy + dy)
            if 0 <= n[0] < W and 0 <= n[1] < H and n not in seen and a[n[1]][n[0]] in ok:
                seen.add(n)
                todo.append(n)
    return min((p for p in seen if a[p[1]][p[0]] in OPEN), key=lambda p: abs(p[0] - x) + abs(p[1] - y))


_GA["boss_spot"] = list(_reach_near(_GA, 32, 62))   # (the Noble by the middle of its arena: area_boss)
_more(_r["hall_1f"], "Cyllene", [
    _ev("Cyllene", CYLLENE, {"world": "hisui_story", "rank": 2, "flag": "hi_rank2", "lines": [
        "Cyllene: A Noble, calmed. The Commander is pleased - and so am I. That's your second star.",
        "Cyllene: The Crimson Mirelands are open to you now."]}, ["hi_kleavor_calmed", "not:" + W + "rank:2"]),
    _say("Cyllene", "Cyllene: Two stars. Keep your research coming.", _look=CYLLENE, condition=[W + "rank:2"]),
], "hi_kleavor_calmed")
for _k, _m in FIELD_MAPS.items():
    _m["split"] = True   # (open fields: cliff-cut pockets are reached from the map beyond them, as in the game - or by ride)
    MAPS[_key(_k)] = _m
for _m in MAPS.values():
    _m["art"] = ["".join(r) for r in _m["art"]]



# ============================================================================================ batch 2: the Crimson Mirelands
# hisui-2's 12 maps of ha_area02 (Jordan's 3 x 4 cut), routes joined edge to edge (_join); the Diamond Clan's tents as
# rooms off Diamond Settlement and Solaceon Ruins (the file's own doors); Solaceon Ruins' cave by its mouth. Valor
# Cavern (the lake's island) stays shut till the post-game. The areas are reached as in PLA, from Jubilife's front gate
# (the gate guard: each area once your rank opens it) and back from each area's camp.
# Story (missions 8-9, in our words): Kamado sends you to the Mirelands - the Diamond Clan's Lilligant is in a frenzy;
# your senior tests you at the Mirelands Camp; Arezu, Lilligant's warden, at the Diamond Settlement: only the Pearl
# Clan's Calaba makes the balm that calms it; Volo at the Solaceon Ruins (and an old wall fragment); Coin of the Miss
# Fortune sisters jumps you in the Golden Lowlands; Calaba at Sludge Mound wants the fragment, then her own Ursaluna,
# wild at Ursa's Ring, calmed; Ursaluna's ride and the Marsh Balms; the Noble Lilligant at Brava Arena; Cyllene's third
# star (the Cobalt Coastlands open). Then Kamado's next mission (9).
KEYS.update({"LAKE_VALOR": "HISUI_LAKE_VALOR", "SOLACEON_RUINS": "HISUI_SOLACEON_RUINS"})
MIRE = [k for k, e in GEO.items() if e["area"] == "ha_area02" and e.get("outdoor")]
MIRE_MAPS = {k: _base(k) for k in MIRE}
for _i, _a in enumerate(MIRE):
    for _b in MIRE[_i + 1:]:
        _join(_a, MIRE_MAPS[_a], _b, MIRE_MAPS[_b])


def _route_room(m, key, door, room_key, room_name):
    """A route's door into its room (dungeon.with_rooms): the door tile becomes "D", the room its own small map."""
    d = next(d for d in GEO[key]["doors"] if d["id"] == door)
    _set(m, d["x"], d["y"], "D")
    m.setdefault("inside", {})["%d,%d" % (d["x"], d["y"])] = room_name
    r = _base(room_key, room=True)
    back = GEO[room_key]["doors"][0]
    _set(r, back["x"], back["y"], "v")
    r["exits"]["v"] = "OUT:%d,%d" % (d["x"], d["y"])
    m.setdefault("rooms", {})[room_name] = r
    m.setdefault("buildings", {})


_route_room(MIRE_MAPS["DIAMOND_SETTLEMENT"], "DIAMOND_SETTLEMENT", "DOOR_AREA02_TO_AREA02_S01", "DIAMOND_TENT", "tent")
_route_room(MIRE_MAPS["DIAMOND_SETTLEMENT"], "DIAMOND_SETTLEMENT", "DOOR_AREA02_TO_AREA02_S01_b", "DIAMOND_TENT_B", "tent_b")
_route_room(MIRE_MAPS["DIAMOND_SETTLEMENT"], "DIAMOND_SETTLEMENT", "DOOR_AREA02_TO_AREA02_S01_c", "DIAMOND_TENT_C", "tent_c")
_route_room(MIRE_MAPS["SOLACEON_RUINS"], "SOLACEON_RUINS", "DOOR_AREA02_TO_AREA02_S01_a", "DIAMOND_TENT_A", "tent_a")
_route_room(MIRE_MAPS["SOLACEON_RUINS"], "SOLACEON_RUINS", "DOOR_AREA02_TO_AREA02_S01_d", "DIAMOND_TENT_D", "tent_d")
RUINS_CAVE = _base("SOLACEON_RUINS_INSIDE")
RUINS_CAVE["theme"] = "cave"
_d = GEO["SOLACEON_RUINS_INSIDE"]["doors"][0]
_set(RUINS_CAVE, _d["x"], _d["y"], "^")
RUINS_CAVE["exits"]["^"] = _key("SOLACEON_RUINS")
RUINS_CAVE["edge_to"]["%d,%d" % (_d["x"], _d["y"])] = list(_d["arrive"])
_back = next(d for d in GEO["SOLACEON_RUINS"]["doors"] if d.get("to") == "SOLACEON_RUINS_INSIDE")
_set(MIRE_MAPS["SOLACEON_RUINS"], _back["x"], _back["y"], "n")
MIRE_MAPS["SOLACEON_RUINS"]["exits"]["n"] = "SOLACEON_RUINS_INSIDE"
MIRE_MAPS["SOLACEON_RUINS"]["edge_to"]["%d,%d" % (_back["x"], _back["y"])] = list(_back["arrive"])
MIRE_MAPS["SOLACEON_RUINS_INSIDE"] = RUINS_CAVE

# ---- travel between the areas: Jubilife's front gate and each camp (PLA's own way across Hisui)
CAMPS = {   # area: (its camp's map, the camp's tile, the rank that opens it, the area's name)
    "ha_area01": ("ASPIRATION_HILL", (58, 61), 0, "the Obsidian Fieldlands"),
    "ha_area02": ("GOLDEN_LOWLANDS", (63, 46), 2, "the Crimson Mirelands"),
}


def _gate_options():
    out = []
    for area, (camp, (x, y), rank, name) in CAMPS.items():
        cond = [STARTED] + ([W + "rank:%d" % rank] if rank else [])
        out.append({"text": "To " + name.split(" ", 1)[1] if name.startswith("the ") else name, "action": "EVENT",
                    "_look": GUARD_M, "condition": cond,
                    "event": {"lines": ["Guard: Off to %s? Mind yourself out there." % name],
                              "travel": camp, "land_floor": [0, x, y]}})
    return out


_more(JUB, "Security Corps", _gate_options(), STARTED)


def _camp_home(m, key, x, y):
    _add(m, key, x, y, {"text": "Back to Jubilife", "action": "EVENT", "_look": GUARD_F,
                        "event": {"lines": ["Guard: Heading back to the village? Safe travels."],
                                  "travel": "HISUI_JUBILIFE", "land": [None, 76, 28]}})


_camp_home(MIRE_MAPS["GOLDEN_LOWLANDS"], "GOLDEN_LOWLANDS", 65, 44)
_add(MIRE_MAPS["SLUDGE_MOUND"], "SLUDGE_MOUND", 95, 24, _say(
    "Pearl Clan", "Pearl Clan: Calaba's herbs cure anything. Except her temper.", _look="sheet:hi_pearl_clan.png"))

# ---- the story (missions 8-9)
AREZU, CALABA, COIN = "sheet:hi_arezu.png", "sheet:hi_calaba.png", "sheet:hi_coin.png"   # (Coin: the Pearl base, recoloured)
DIAMOND, PEARL = "sheet:hi_diamond_clan.png", "sheet:hi_pearl_clan.png"   # (unnamed clan folk: the clan bases, Jordan 12-01)
_more(_r["hall_3f"], "Commander Kamado", [
    _ev("Commander Kamado", KAMADO, {"flag": "hi_m8", "lines": [
        "Kamado: Another Noble has lost itself - Lilligant, in the Crimson Mirelands. The Diamond Clan's warden, Arezu, has"
        " asked for our help.", "Kamado: Take the front gate's road to the Mirelands Camp. Don't come back without results."]},
        [W + "rank:2", "not:hi_m8"]),
    _say("Commander Kamado", "Kamado: The Mirelands. Go.", _look=KAMADO, condition=["hi_m8", "not:hi_lilligant_calmed"]),
    _ev("Commander Kamado", KAMADO, {"flag": "hi_m9", "lines": [
        "Kamado: Two Nobles calmed. The clans are starting to trust the Galaxy Team - because of you.",
        "Kamado: Rest, then report to Cyllene. Your next mission will take you to the coast."]},
        ["hi_lilligant_calmed", "not:hi_m9"]),
    _say("Commander Kamado", "Kamado: The Cobalt Coastlands await.", _look=KAMADO, condition=["hi_m9"]),
], W + "rank:2")
_GL = MIRE_MAPS["GOLDEN_LOWLANDS"]
_SEN2 = (_senior(
    ["hi_m8", "not:hi_mire_senior"],
    "{senior}: Made it to the Mirelands! Before you go on - let's see how much you've grown.",
    event={"flag": "hi_mire_senior", "heal": True, "gift_item": {"STEALTH_SPRAY": 3},
           "lines": ["{player_name} received 3 Stealth Sprays!"],
           "battle": {"name": "Survey Corps Senior", "class": "GALAXY_TEAM", "sprite": "akari.png", "team": [439, 25],
                      "levels": [19, 20], "rewards": {"balls": 5},
                      "dialogue": {"player_won": ["Senior: You're getting really strong! Go help that warden."]}}})
    + _senior(["hi_mire_senior"], "{senior}: The Diamond Settlement is north-east of here. Good luck!"))
for _o in _SEN2:
    if (_o.get("event") or {}).get("battle"):
        _o["event"]["battle"].update(name=_o["text"], sprite=_o["text"].lower() + ".png")
_add(_GL, "GOLDEN_LOWLANDS", 62, 47, _SEN2)
_add(_GL, "GOLDEN_LOWLANDS", 64, 45, {"text": "Mirelands Camp", "action": "HEAL", "_look": GUARD_M})
_add(_GL, "GOLDEN_LOWLANDS", 70, 70, [
    _ev("Coin", COIN, {"flag": "hi_coin_battled", "heal": True, "lines": [
        "Bandit: Hold it! We're the Miss Fortune sisters, and I'm Coin. Hand over your things - or battle me for them!"],
        "battle": {"name": "Coin", "class": "BANDIT", "sprite": "coin.png", "team": [454], "levels": [23],
                   "rewards": {"balls": 3}, "dialogue": {"player_won": ["Coin: Ugh! My sisters will hear about this!"]}}},
        ["hi_mire_senior", "not:hi_coin_battled"]),
])
_DS = MIRE_MAPS["DIAMOND_SETTLEMENT"]
_add(_DS, "DIAMOND_SETTLEMENT", 31, 154, [
    _ev("Warden Arezu", AREZU, {"flag": "hi_arezu_met", "lines": [
        "Arezu: You're from the Galaxy Team? ...Fine. I'm Arezu, warden of Lord Lilligant.",
        "Arezu: Lord Lilligant is wild with pain, and it won't touch the balm I make. Only one person knows the old recipe:"
        " Calaba, the Pearl Clan's warden. She's at Sludge Mound, down in the bogs to the south.",
        "Arezu: She won't help a Diamond. But maybe she'll help you."]}, ["hi_mire_senior", "not:hi_arezu_met"]),
    _say("Warden Arezu", "Arezu: Calaba's at Sludge Mound, south in the bogs. Please hurry.", _look=AREZU,
         condition=["hi_arezu_met", "not:hi_ride_ursaluna"]),
    _say("Warden Arezu", "Arezu: Marsh Balms! Then Lord Lilligant waits at Brava Arena, at the settlement's west end.",
         _look=AREZU, condition=["hi_ride_ursaluna", "not:hi_lilligant_calmed"]),
    _say("Warden Arezu", "Arezu: Lord Lilligant is dancing again. ...Thank you.", _look=AREZU,
         condition=["hi_lilligant_calmed"]),
])
_DS["boss_spot"] = list(_reach_near(_DS, 7, 46))   # (Brava Arena's middle, on the settlement's west edge)
for _x, _y, _line in ((96, 150, "Diamond Clan: We follow the god of time. The Galaxy Team just builds fences and calls it progress."),
                      (104, 146, "Diamond Clan: Lord Lilligant dances when the bog flowers bloom. Not lately, though..."),
                      (90, 140, "Diamond Clan: Adaman leads us. Arezu tends Lord Lilligant - don't get between those two and a bad mood!")):
    _add(_DS, "DIAMOND_SETTLEMENT", _x, _y, _say("Diamond Clan", _line, _look=DIAMOND))
_add(_DS["rooms"]["tent"], "DIAMOND_TENT", 5, 6, _say("Diamond Clan", "Diamond Clan: The tent's warm. Sit, if you like - outsiders rarely come in.", _look=DIAMOND))
_SR = MIRE_MAPS["SOLACEON_RUINS"]
_add(_SR, "SOLACEON_RUINS", 6, 37, [
    _ev("Volo", VOLO, {"flag": "hi_volo2_battled", "heal": True, "gift_item": {"WALL_FRAGMENT": 1}, "lines": [
        "Volo: Well, if it isn't my favourite newcomer! These ruins are full of old writings. Fascinating!",
        "Volo: Shall we see how you've grown? Then this wall fragment I found is yours - I hear Calaba collects them."],
        "battle": {"name": "Volo", "class": "GINKGO_GUILD", "sprite": "volo.png", "team": [175, 443], "levels": [22, 22],
                   "rewards": {"balls": 3}, "dialogue": {"player_won": [
                       "Volo: Marvellous! Take the fragment - I'm sure it'll come in handy.",
                       "{player_name} received a Wall Fragment!"]}}},
        ["hi_arezu_met", "not:hi_volo2_battled"]),
    _say("Volo", "Volo: Old ruins, old gods... Hisui is full of stories, isn't it?", _look=VOLO,
         condition=["hi_volo2_battled"]),
])
_SM = MIRE_MAPS["SLUDGE_MOUND"]
_add(_SM, "SLUDGE_MOUND", 91, 20, [
    _say("Warden Calaba", "Calaba: Hmph. A Galaxy youngster wants something from an old Pearl woman?", _look=CALABA,
         condition=["hi_arezu_met", "not:hi_volo2_battled"]),
    _ev("Warden Calaba", CALABA, {"flag": "hi_calaba_task", "lines": [
        "Calaba: A wall fragment? Oh my. You may have a use after all. I'm Calaba, warden of the Pearl Clan.",
        "Calaba: The balm recipe? First, my Ursaluna has wandered off to Ursa's Ring, east of here, and it's in a mood.",
        "Calaba: Calm it for me and we'll talk. Take these - it loves them."],
        "gift_item": {"MARSH_BALM": 6}}, ["hi_volo2_battled", "not:hi_calaba_task"]),
    _say("Warden Calaba", "Calaba: Ursa's Ring is east. Throw the balms, child!", _look=CALABA,
         condition=["hi_calaba_task", "not:hi_ursaluna_calmed"]),
    _ev("Warden Calaba", CALABA, {"flag": "hi_ride_ursaluna", "gift_item": {"MARSH_BALM": 10}, "lines": [
        "Calaba: My Ursaluna, calm as a pond! You've earned the recipe - here are ten Marsh Balms for Lord Lilligant.",
        "Calaba: And Ursaluna will come when you play your flute. Its nose finds what's buried under the ground!",
        "{player_name} received 10 Marsh Balms! Ursaluna can now be called."]},
        ["hi_ursaluna_calmed", "not:hi_ride_ursaluna"]),
    _say("Warden Calaba", "Calaba: Go on - Lord Lilligant won't calm itself.", _look=CALABA,
         condition=["hi_ride_ursaluna"]),
])
_add(MIRE_MAPS["SCARLET_BOG"], "SCARLET_BOG", 121, 83, {"text": "Bogbound Camp", "action": "HEAL", "_look": GUARD_M})
_camp_home(MIRE_MAPS["SCARLET_BOG"], "SCARLET_BOG", 119, 85)
_UR = MIRE_MAPS["URSAS_RING"]
_UR["boss_spot"] = list(_reach_near(_UR, 72, 55))
_more(_r["hall_1f"], "Cyllene", [
    _ev("Cyllene", CYLLENE, {"world": "hisui_story", "rank": 3, "flag": "hi_rank3", "lines": [
        "Cyllene: Lilligant too. You make the rest of the Survey Corps look slow. Your third star.",
        "Cyllene: The Cobalt Coastlands are open to you now."]}, ["hi_lilligant_calmed", "not:" + W + "rank:3"]),
    _say("Cyllene", "Cyllene: Three stars. Don't let it go to your head.", _look=CYLLENE, condition=[W + "rank:3"]),
], "hi_lilligant_calmed")
for _k, _m in MIRE_MAPS.items():
    _m["split"] = True
    MAPS[_key(_k)] = _m
for _m in MAPS.values():
    _m["art"] = ["".join(r) for r in _m["art"]]



# ============================================================================================ batch 3: the Cobalt Coastlands
# hisui-2's 16 maps of ha_area03 (Jordan's cut), routes joined edge to edge on land (_join) and, where the sea runs on
# across a cut, by sea too (_join_sea: a letter of its own, listed in the map's "surf_exits" - you surf across it on
# Basculegion). Firespit Island is reached by sea only, as in the game. Iscan's home is a room off Aipom Hill; Seaside
# Hollow's cave by its mouth on Castaway Shore. Turnback Cave and Lava Dome Sanctum stay shut till the post-game.
# Story (missions 10-11, in our words): Kamado and Irida - the Coastlands have no Noble since their old lord, an Arcanine,
# died; Irida tests you at the Beachside Camp; Palina, its warden, at the tip of Veilstone Cape with the lord's shy heir;
# only Basculegion crosses to Firespit Island - Iscan of the Diamond Clan, at Aipom Hill (Volo passing), needs a Dusclops
# from Deadwood Haunt for its food; Basculegion fed at Ginkgo Landing, and its ride; the Miss Fortune sisters take the
# wrong Growlithe to Firespit Island; the three of them at Molten Arena; the heir comes, evolves, and the rift's light
# sends it into a frenzy; Iscan's Volcano Balms; the Noble Arcanine; Cyllene's fourth star (the Coronet Highlands).
COAST = [k for k, e in GEO.items() if e["area"] == "ha_area03" and e.get("outdoor")]
COAST_MAPS = {k: _base(k) for k in COAST}
SEA_LETTERS = "wuapedf"   # (dungeon's art: open letters, free for ways out)


def _join_sea(a_key, a, b_key, b):
    """Where the sea runs on across the cut between two maps: a surf way out each side (its own letter, in "surf_exits")."""
    meet = _meet(a_key, b_key)
    if not meet:
        return 0
    side, pairs = meet
    pairs = [(p, q) for p, q in pairs if a["art"][p[1]][p[0]] == "o" and b["art"][q[1]][q[0]] == "o"]
    if not pairs:
        return 0

    def letter(m, target):
        return next(c for c in SEA_LETTERS if m["exits"].get(c) in (None, target))
    ca, cb = letter(a, _key(b_key)), letter(b, _key(a_key))
    for (x1, y1), (x2, y2) in pairs:
        _set(a, x1, y1, ca)
        _set(b, x2, y2, cb)
        a["edge_to"]["%d,%d" % (x1, y1)] = [x2, y2]
        b["edge_to"]["%d,%d" % (x2, y2)] = [x1, y1]
    a["exits"][ca], b["exits"][cb] = _key(b_key), _key(a_key)
    for m, c in ((a, ca), (b, cb)):
        if c not in m.setdefault("surf_exits", []):
            m["surf_exits"].append(c)
    return len(pairs)


for _i, _a in enumerate(COAST):
    for _b in COAST[_i + 1:]:
        _join(_a, COAST_MAPS[_a], _b, COAST_MAPS[_b])
        _join_sea(_a, COAST_MAPS[_a], _b, COAST_MAPS[_b])


def _cave(key, out_key, out_map, ch="n"):
    """A cave or hollow off a route by its one mouth (the file's own link), joined both ways."""
    c = _base(key)
    c["theme"] = "cave"
    d = GEO[key]["doors"][0]
    _set(c, d["x"], d["y"], "^")
    c["exits"]["^"] = _key(out_key)
    c["edge_to"]["%d,%d" % (d["x"], d["y"])] = list(d["arrive"])
    back = next(d for d in GEO[out_key]["doors"] if d.get("to") == key)
    _set(out_map, back["x"], back["y"], ch)
    out_map["exits"][ch] = key
    out_map["edge_to"]["%d,%d" % (back["x"], back["y"])] = list(back["arrive"])
    return c


COAST_MAPS["SEASIDE_HOLLOW"] = _cave("SEASIDE_HOLLOW", "CASTAWAY_SHORE", COAST_MAPS["CASTAWAY_SHORE"])
_route_room(COAST_MAPS["AIPOM_HILL"], "AIPOM_HILL", "DOOR_AREA03_TO_AREA03_S01", "ISCANS_HOME", "home")

# ---- travel: Jubilife's gate to the Beachside Camp (three stars); both camps back to Jubilife
CAMPS["ha_area03"] = ("GINKGO_LANDING", (21, 55), 3, "the Cobalt Coastlands")


def _gate_add(area):
    """One more of the gate guard's ways out (beside the ones already there: the guard's pick-one menu)."""
    camp, (x, y), rank, name = CAMPS[area]
    for i, p in enumerate(JUB["people"]):
        lst = p if isinstance(p, list) else [p]
        if any(isinstance(o, dict) and o.get("event", {}).get("travel") for o in lst):
            JUB["people"][i] = lst + [{"text": "To " + name.split(" ", 1)[1], "action": "EVENT", "_look": GUARD_M,
                                       "condition": [STARTED, W + "rank:%d" % rank],
                                       "event": {"lines": ["Guard: Off to %s? Mind yourself out there." % name],
                                                 "travel": camp, "land_floor": [0, x, y]}}]
            return
    raise KeyError("gate guard")


_gate_add("ha_area03")
_GK = COAST_MAPS["GINKGO_LANDING"]
_add(_GK, "GINKGO_LANDING", 18, 53, {"text": "Beachside Camp", "action": "HEAL", "_look": GUARD_M})
_camp_home(_GK, "GINKGO_LANDING", 26, 52)
_TW = COAST_MAPS["TOMBOLO_WALK"]
_add(_TW, "TOMBOLO_WALK", 2, 13, {"text": "Coastlands Camp", "action": "HEAL", "_look": GUARD_M})
_camp_home(_TW, "TOMBOLO_WALK", 8, 14)

# ---- the story (missions 10-11)
ISCAN, PALINA = "sheet:hi_iscan.png", "sheet:hi_palina.png"
CHARM, CLOVER = "sheet:hi_charm.png", "sheet:hi_clover.png"   # (the Pearl base recoloured, like Coin: hisui_wardens.py)
_more(_r["hall_3f"], "Commander Kamado", [
    _ev("Commander Kamado", KAMADO, {"flag": "hi_m10", "lines": [
        "Irida: Commander. The Cobalt Coastlands have had no Noble since their lord, an Arcanine, died a few years ago.",
        "Irida: But people see strange shadows on his island now, and talk of ghosts attacking. I want it looked into.",
        "Kamado: Then the Survey Corps will go. Irida will meet you at the Beachside Camp - take the front gate."]},
        ["hi_m9", W + "rank:3", "not:hi_m10"]),
    _say("Commander Kamado", "Kamado: Irida is waiting at the Beachside Camp in the Coastlands.", _look=KAMADO,
         condition=["hi_m10", "not:hi_arcanine_calmed"]),
    _ev("Commander Kamado", KAMADO, {"flag": "hi_m11", "lines": [
        "Kamado: A new lord for the Coastlands, and the Pearl Clan in our debt. Good work.",
        "Kamado: See Cyllene. The Coronet Highlands are next - the Diamond Clan's own Noble lives there."]},
        ["hi_arcanine_calmed", "not:hi_m11"]),
    _say("Commander Kamado", "Kamado: The Coronet Highlands. Be ready.", _look=KAMADO, condition=["hi_m11"]),
], W + "rank:3")
_add(_GK, "GINKGO_LANDING", 41, 57, [
    _ev("Irida", IRIDA, {"flag": "hi_irida3_battled", "heal": True, "lines": [
        "Irida: You came. Before we go on, let's see if you've grown since Grandtree Arena!"],
        "battle": {"name": "Irida", "class": "CLAN_LEADER", "sprite": "irida.png", "team": [471, 133], "levels": [30, 15],
                   "rewards": {"balls": 5}, "dialogue": {"player_won": [
                       "Irida: Stronger again! Listen - the island's warden is Palina. She hasn't raised a new lord yet.",
                       "Irida: The old lord left a pup, a Growlithe. Help her, please. She's at the tip of Veilstone Cape."]}}},
        ["hi_m10", "not:hi_irida3_battled"]),
    _say("Irida", "Irida: Palina is at the tip of Veilstone Cape, north-east along the shore.", _look=IRIDA,
         condition=["hi_irida3_battled", "not:hi_arcanine_calmed"]),
])
_VC = COAST_MAPS["VEILSTONE_CAPE"]
_add(_VC, "VEILSTONE_CAPE", 100, 68, [
    _ev("Warden Palina", PALINA, {"flag": "hi_palina_met", "lines": [
        "Palina: Hello there! I'm Palina, warden of the Coastlands' lord. Or I would be, if we had one.",
        "Palina: These two Growlithe... the little shy one is the old lord's child. His father died saving him from the sea.",
        "Palina: He isn't ready to be a lord, and I won't push him. You want to reach Firespit Island? Only Basculegion"
        " can swim that far. Ask Iscan of the Diamond Clan - he lives on Aipom Hill, south-west."]},
        ["hi_irida3_battled", "not:hi_palina_met"]),
    _say("Warden Palina", "Palina: Iscan's on Aipom Hill. Tell him I sent you - he'll go red, it's very funny.",
         _look=PALINA, condition=["hi_palina_met", "not:hi_ride_basculegion"]),
])
_add(_VC, "VEILSTONE_CAPE", 98, 70, _say("Pearl Clan", "Pearl Clan: A lord who's scared of water... Palina is too soft on him.",
                                          _look=PEARL))
_AH = COAST_MAPS["AIPOM_HILL"]
_add(_AH, "AIPOM_HILL", 100, 66, _say("Volo", "Volo: Why, hello! I'm hunting for old plates here - they say Sinnoh left"
                                      " them all over Hisui. Iscan's home is just there. He's... a bit jumpy.",
                                      _look=VOLO, condition=["hi_palina_met", "not:hi_iscan_task"]))
_add(_AH, "AIPOM_HILL", 113, 70, [
    _ev("Warden Iscan", ISCAN, {"flag": "hi_iscan_task", "lines": [
        "Iscan: W-who's there? Oh. A person. I'm Iscan, the Diamond Clan's warden of Basculegion.",
        "Iscan: You need Basculegion to cross the sea? It only comes for its favourite food, and that needs a Dusclops to"
        " make. Dusclops live in Deadwood Haunt, east of here... I am NOT going in there. Could you catch one?"]},
        ["hi_palina_met", "not:hi_iscan_task"]),
    _say("Warden Iscan", "Iscan: A Dusclops, from Deadwood Haunt. Please. I'll wait. Inside. With the door shut.",
         _look=ISCAN, condition=["hi_iscan_task", "not:" + W + "caught:356", "not:hi_basculegion_food"]),
    _ev("Warden Iscan", ISCAN, {"flag": "hi_basculegion_food", "gift_item": {"BASCULEGION_FOOD": 1}, "lines": [
        "Iscan: You really caught one?! ...Right. With Dusclops' help - there. A ball of Basculegion's favourite food.",
        "Iscan: Meet me on the beach at Ginkgo Landing, by the camp. We'll call it there.",
        "{player_name} received the Basculegion Food!"]},
        ["hi_iscan_task", W + "caught:356", "not:hi_basculegion_food"]),
    _say("Warden Iscan", "Iscan: Ginkgo Landing - I'll be there!", _look=ISCAN,
         condition=["hi_basculegion_food", "not:hi_ride_basculegion"]),
])
_add(_GK, "GINKGO_LANDING", 111, 60, [
    _ev("Warden Iscan", ISCAN, {"flag": "hi_ride_basculegion", "lines": [
        "Iscan: Here it comes - Basculegion! Give it the food... It likes you! Now play your flute for it.",
        "Palina: Iscan and Basculegion saved my life the day the old lord died. ...Don't tell anyone about us two, okay?",
        "Bandit: Thanks for the tip! That big Growlithe must be the new lord - we'll take him! See you on Firespit Island!",
        "Palina: The Miss Fortune sisters! They took the wrong one - but he's still one of mine!",
        "{player_name} can now ride Basculegion across the water! Firespit Island is out to the north-east."]},
        ["hi_basculegion_food", "not:hi_ride_basculegion"]),
    _say("Warden Iscan", "Iscan: Firespit Island's to the north-east... I'll, uh, meet you there.", _look=ISCAN,
         condition=["hi_ride_basculegion", "not:hi_arcanine_calmed"]),
])
_FS = COAST_MAPS["FIRESPIT_ISLAND"]
# (the sisters' own teams, Bulbapedia: Coin's Toxicroak, Clover's Abomasnow, Charm - the eldest, last - Rhydon and
#  Gengar; the walkthrough gives no levels for this fight: ours, under the Noble's 36)
_SIS = (("Coin", COIN, [454], [33], "hi_ride_basculegion", "hi_fs_coin",
         "Coin: You followed us across the sea?! This Growlithe's ours - the new lord!"),
        ("Clover", CLOVER, [460], [34], "hi_fs_coin", "hi_fs_clover",
         "Clover: Stand back, sisters - I'll handle this one. Go, Abomasnow!"),
        ("Charm", CHARM, [112, 94], [34, 35], "hi_fs_clover", "hi_fs_sisters",
         "Charm: Oh, look. The pest again. I have a score to settle with the Galaxy Team - and you'll pay it."))
for (_n, _look, _sid, _lv, _need, _flag, _line), (_x, _y) in zip(_SIS, ((47, 49), (46, 49), (48, 50))):
    _add(_FS, "FIRESPIT_ISLAND", _x, _y, [
        _ev(_n, _look, {"flag": _flag, "heal": True, "lines": [_line],
                        "battle": {"name": _n, "class": "BANDIT", "sprite": _n.lower() + ".png", "team": _sid,
                                   "levels": _lv, "rewards": {"balls": 3},
                                   "dialogue": {"player_won": ["%s: No fair!" % _n]}}}, [_need, "not:" + _flag]),
        _say(_n, "%s: That Growlithe... it's glowing!" % _n, _look=_look, condition=[_flag, "not:hi_arcanine_calmed"]),
    ])
_add(_FS, "FIRESPIT_ISLAND", 56, 58, [
    _say("Warden Iscan", "Iscan: The sisters are up at Molten Arena... you first. I'll guard the rear. From here.",
         _look=ISCAN, condition=["hi_ride_basculegion", "not:hi_fs_sisters"]),
    _ev("Warden Iscan", ISCAN, {"flag": "hi_volcano_balms", "gift_item": {"VOLCANO_BALM": 10}, "lines": [
        "Palina: The lord's son swam all the way here - he's not afraid of the sea any more! ...He's evolving!",
        "Palina: That light from the sky - it struck him! He's in a frenzy, just like the other Nobles!",
        "Iscan: I've got what we need for balms. Give me a moment... Here! Volcano Balms - throw them at the new lord!",
        "{player_name} received 10 Volcano Balms!"]}, ["hi_fs_sisters", "not:hi_volcano_balms"]),
    _say("Warden Iscan", "Iscan: The new lord is in Molten Arena. Go on - throw the balms!", _look=ISCAN,
         condition=["hi_volcano_balms", "not:hi_arcanine_calmed"]),
    _say("Warden Iscan", "Iscan: The Coastlands have their lord again. ...I think I'll sleep for a week.", _look=ISCAN,
         condition=["hi_arcanine_calmed"]),
])
_add(_FS, "FIRESPIT_ISLAND", 68, 47, [
    _say("Warden Palina", "Palina: Lord Arcanine is himself again. His father was watching over him all along, I think.",
         _look=PALINA, condition=["hi_arcanine_calmed"]),
])
_add(_FS, "FIRESPIT_ISLAND", 66, 47, [
    _say("Irida", "Irida: I took over the clan so young, I never knew what kind of leader to be. Now I do: one who"
         " protects Hisui. Battle me again some day - we'll both get stronger.", _look=IRIDA,
         condition=["hi_arcanine_calmed"]),
])
_FS["boss_spot"] = list(_reach_near(_FS, 47, 46, sea=True))   # (Molten Arena's middle: the Noble Arcanine)
_more(_r["hall_1f"], "Cyllene", [
    _ev("Cyllene", CYLLENE, {"world": "hisui_story", "rank": 4, "flag": "hi_rank4", "lines": [
        "Cyllene: The Coastlands have a lord again, and the Pearl Clan owes us. Your fourth star.",
        "Cyllene: The Coronet Highlands are open to you now."]}, ["hi_arcanine_calmed", "not:" + W + "rank:4"]),
    _say("Cyllene", "Cyllene: Four stars. Even Zisu is impressed - don't tell her I said so.", _look=CYLLENE,
         condition=[W + "rank:4"]),
], "hi_arcanine_calmed")
for _k, _m in COAST_MAPS.items():
    _m["split"] = True
    MAPS[_key(_k)] = _m
for _m in MAPS.values():
    _m["art"] = ["".join(r) for r in _m["art"]]
