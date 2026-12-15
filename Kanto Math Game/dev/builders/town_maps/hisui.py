"""Hisui's walkable maps (12-01, the pilot): Legends: Arceus's own ground and models at 2 m a tile (rooms 1 m), live 3D.

The layout comes from hisui_geo.json, which kanto_handoff/hisui_rom_tools/hisui_import.py writes from Jordan's own file
(the walk grid from the game's height map, models and water; doors from its scene links; people with their spot at every
story stage; the game's place names) and each map's live 3D scene (assets/3d/hisui, "la_ground/<scene>.png"). This file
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
    import copy
    for name, look, who in (("Akari", AKARI, "male_player"), ("Rei", REI, "female_player")):
        ev = copy.deepcopy(event or {})   # (each senior's own battle: a shallow copy shared one, 12-02)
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
         condition=["hi_to_village", "not:beat_hisui_champion"]),
    # (after the credits, batch 6: the rift you fell through opens again - every region you haven't played, Sinnoh first)
    _ev("Professor Laventon", LAVENTON, {"world": "region_portal", "lines": [
        "Laventon: Look - the tear in the sky, right where I found you! It's open again.",
        "Laventon: Wherever it leads, you'll always have a home in Hisui. Go on, if you wish!"]},
        ["beat_hisui_champion"]),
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
        "Zisu: First, a lesson. A move your Pokemon has mastered can be used two ways.",   # (styles: G8, 12-15)
        "Zisu: Agile Style - weaker, but your Pokemon's next turn comes sooner. Strong Style - harder, but it waits longer.",
        "Zisu: Your Pokemon master moves as they grow. A Seed of Mastery can teach one early - bring me one any time.",
        "Zisu: Out in the wilds, a battle can come at you any time. Your senior's here - show me what you've learned!"]},
        [W + "rank:1", "not:hi_zisu_lesson"]),
    _ev("Zisu", ZISU, {"world": "hisui_grit", "zisu": True, "lines": [   # (her services, PLA's: moves, Grit; canon gaps G3)
        "Zisu: Good form! What'll it be - a new move, mastering one, or trading up your Grit?"]}, ["hi_zisu_lesson"]),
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
    # (G11, 12-15: Legends: Arceus's research report - every task done since the last, credited as research points)
    _ev("Professor Laventon", LAVENTON, {"world": "hisui_research", "report": True, "lines": []}, ["hi_buizel_shown"]),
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
# Anvin's counter (canon gaps G4, 12-14: src/world/hisui_craft.py): his first talk after the entry trial is Mission 3, "The
# Basics of Crafting" (the Crafting Kit, Apricorns and Tumblestones); then CRAFT / his materials / his recipes / the goods
# he always sold (his CRAFT is the Craftworks' bench).
_add(_r["craftworks"], "CRAFTWORKS", 4, 8, [
    _ev("Anvin", ANVIN, {"world": "hisui_craft", "anvin": True, "lines": []}, ["hi_trial_caught"]),
    {"text": "Anvin", "action": "SHOP", "_look": ANVIN}])
CRAFT_BENCH = _ev("Crafting bench", "none", {"world": "hisui_craft", "craft": True, "lines": []})   # (its name over it:
# the camps' benches are part of their 3D scenery, which we can't point at otherwise)
JUB["scenes"] = [
    {"trigger": "enter", "condition": ["hi_to_village", "not:hi_village_seen"], "flag": "hi_village_seen", "cast": [],
     "call": ["(Jubilife Village: wooden houses, busy streets, and a tall hall over everything.)"]},
    # (the pilot's end, 12-01; 12-02: every batch built - the word from the hall stays, "as far as Hisui goes" gone)
    {"trigger": "enter", "condition": ["hi_senior_battled", "not:hi_pilot_end"], "flag": "hi_pilot_end", "cast": [],
     "call": ["(Word comes down from the Galaxy Hall: the Commander's next orders will take you deeper into Hisui.)"]},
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
_add(ASP, "ASPIRATION_HILL", 62, 59, dict(CRAFT_BENCH))   # (its crafting bench, G4)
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
        "Mai: Lian, its warden, is at Grandtree Arena, south-east past The Heartwood. Please - help him.",
        "Mai: The falls cut the Heights off from the forest below. Come - I'll show you the clan's trail down."],
        "travel": "GRANDTREE_ARENA", "land_floor": [0, *_open_near("GRANDTREE_ARENA", 24, 48)]},
        ["hi_m6", "not:hi_mai_met"]),
    # (hisui-2 12-02, the playthrough: the Heights' side of Obsidian Falls has no walk down to the Heartwood - rock and the
    #  falls' basin between, no way in the file - so Mai takes you to Grandtree Arena, when you meet her and after)
    _ev("Warden Mai", MAI, {"lines": ["Mai: Grandtree Arena, then? Follow me - the clan's trail down."],
                            "travel": "GRANDTREE_ARENA", "land_floor": [0, *_open_near("GRANDTREE_ARENA", 24, 48)]},
        ["hi_mai_met", "not:hi_kleavor_calmed"]),
    _ev("Warden Mai", MAI, {"flag": "hi_ride_wyrdeer", "gift_item": {"CELESTICA_FLUTE": 1, "MIND_PLATE": 1},
                            "world": "hisui_story", "mount": "wyrdeer", "lines": [
        "Mai: You calmed Lord Kleavor! The whole clan owes you.",
        "Mai: Take this Celestica Flute. Play it, and my Wyrdeer will come to carry you - nobody crosses the Fieldlands"
        " faster!", "{player_name} received the Celestica Flute! Wyrdeer can now be called.",
        "Wyrdeer nuzzles you... and drops an old plate in your hands. {player_name} received the Mind Plate!",
        "(Play the Celestica Flute from the Bag to change your ride, or to get down.)"]},
        ["hi_kleavor_calmed", "not:hi_ride_wyrdeer"]),
    _say("Warden Mai", "Mai: Wyrdeer will come whenever you play the flute.", _look=MAI, condition=["hi_ride_wyrdeer"]),
])
_add(_DH, "DEERTRACK_HEIGHTS", 21, 118, {"text": "Heights Camp", "action": "HEAL", "_look": GUARD_M})
_add(_DH, "DEERTRACK_HEIGHTS", 23, 119, dict(CRAFT_BENCH))   # (its crafting bench, G4)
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
    _ev("Warden Lian", LIAN, {"flag": "hi_insect_plate", "gift_item": {"INSECT_PLATE": 1}, "lines": [
        "Lian: Lord Kleavor is himself again. Thank you, truly.",
        "Lian: Before he ran off, he left this for you - an old stone plate. He wants you to have it.",
        "{player_name} received the Insect Plate!",
        "Lian: The way back up is all cliffs. Come on - I know the forest path to the Heights camp."],
        "travel": "DEERTRACK_HEIGHTS", "land_floor": [0, *_open_near("DEERTRACK_HEIGHTS", 21, 117)]},
        ["hi_kleavor_calmed", "not:hi_insect_plate"]),   # (hisui-2 12-02, run 2: the plate and the walk back in one talk)
    # (hisui-2 12-02, the playthrough's stuck spot: the Heartwood side only drops down - no way back up to the Heights
    #  on foot before Basculegion - so Lian walks you back to the Heights camp, where Mai waits with Wyrdeer)
    _ev("Warden Lian", LIAN, {"lines": ["Lian: Lord Kleavor is himself again. Thank you, truly.",
        "Lian: The way back up is all cliffs. Come on - I know the forest path to the Heights camp."],
        "travel": "DEERTRACK_HEIGHTS", "land_floor": [0, *_open_near("DEERTRACK_HEIGHTS", 21, 117)]}, ["hi_insect_plate"]),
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


def _reach_near(m, x, y, sea=False, clear=0):
    """The nearest tile to (x, y) you can walk to from the map's ways out (the arena's middle is a raised platform in the
    grid: the Noble waits at the nearest tile you can reach). sea: reached by water too (an island: Basculegion).
    clear: that many tiles from anyone standing there (ValueError: no room)."""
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
    folk = [(c, r) for r in range(H) for c in range(W) if a[r][c] == "N"] if clear else []
    return min((p for p in seen if a[p[1]][p[0]] in OPEN
                and all(abs(p[0] - c) + abs(p[1] - r) >= clear for c, r in folk)),
               key=lambda p: abs(p[0] - x) + abs(p[1] - y))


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
    _add(m, key, x + 2, y + 1, dict(CRAFT_BENCH))   # (every camp's crafting bench, G4)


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
    _ev("Warden Arezu", AREZU, {"flag": "hi_meadow_plate", "gift_item": {"MEADOW_PLATE": 1}, "lines": [
        "Arezu: Lord Lilligant is dancing again. ...Thank you.",
        "Arezu: It left this where it danced - a plate. I think it was meant for you.",
        "{player_name} received the Meadow Plate!"]}, ["hi_lilligant_calmed", "not:hi_meadow_plate"]),
    _say("Warden Arezu", "Arezu: Lord Lilligant is dancing again. ...Thank you.", _look=AREZU,
         condition=["hi_meadow_plate"]),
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
    _ev("Warden Calaba", CALABA, {"flag": "hi_ride_ursaluna", "gift_item": {"MARSH_BALM": 10, "EARTH_PLATE": 1}, "lines": [
        "Calaba: My Ursaluna, calm as a pond! You've earned the recipe - here are ten Marsh Balms for Lord Lilligant.",
        "Calaba: And Ursaluna will come when you play your flute. Its nose finds what's buried under the ground!",
        "{player_name} received 10 Marsh Balms! Ursaluna can now be called.",
        "Ursaluna digs at your feet and turns up an old plate. {player_name} received the Earth Plate!",
        "(Ride Ursaluna to sniff out buried things: walk onto the spot it points you to and it digs.)"]},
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
        "Basculegion surfaces with something in its jaws - an old plate. {player_name} received the Splash Plate!",
        "{player_name} can now ride Basculegion across the water! Firespit Island is out to the north-east."],
        "gift_item": {"SPLASH_PLATE": 1}},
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
for (_n, _look, _sid, _lv, _need, _flag, _line), (_x, _y) in zip(_SIS, ((49, 49), (51, 47), (51, 46))):   # (hisui-2 12-02: round Molten Arena's floor, each with
    # an open side - the old spots were rock, so all three snapped into a one-tile niche: Clover and Charm walled in)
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
    _ev("Warden Iscan", ISCAN, {"flag": "hi_flame_plate", "gift_item": {"FLAME_PLATE": 1}, "lines": [
        "Iscan: The Coastlands have their lord again. ...I think I'll sleep for a week.",
        "Iscan: Oh - Lord Arcanine dropped this for you before he went. A plate, warm as a hearth stone.",
        "{player_name} received the Flame Plate!"]}, ["hi_arcanine_calmed", "not:hi_flame_plate"]),
    _say("Warden Iscan", "Iscan: The Coastlands have their lord again. ...I think I'll sleep for a week.", _look=ISCAN,
         condition=["hi_flame_plate"]),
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



# ============================================================================================ batch 4: the Coronet Highlands
# (hisui-2, 12-02, the split agreed with the Hisui session: this block only.) hisui-2's 9 maps of ha_area04 (Jordan's
# 3 x 3 cut) as routes joined edge to edge (_join); Wayward Cave by its two mouths (Wayward Wood, Sonorous Path). The
# Temple of Sinnoh and the Stone Portal up to it wait for batch 6's story (the game opens them there). Three camps:
# Highlands Camp (Wayward Wood: Jubilife's gate leads there at four stars), Mountain Camp (Sonorous Path), Summit Camp
# (Moonview Arena).
# Story (mission 12, "Scaling Perilous Heights", in our words): Kamado with Adaman - the Highlands' Noble, Electrode, is
# in a frenzy - and Melli, its warden, who won't have the Galaxy Team near it; Adaman battles you outside the hall
# (Leafeon 36, Eevee 18); Cyllene sends you to the Training Grounds, where Irida introduces Ingo, warden of Sneasler;
# Laventon at the Highlands Camp; Ingo and Melli by Wayward Cave; Ingo lights the cave's torches Melli put out; Melli
# blocks the way out (Skuntank 40); Volo in the Ancient Quarry; Ingo's battle at Clamberclaw Cliffs (Machoke 41,
# Tangela 41, Gliscor 42) and Sneasler's ride (rock climbing) with the Toxic Plate; Melli again at Moonview Arena
# (Skuntank 44, Zubat 22, Skorupi 22); Adaman makes him help with the Mountain Balms; the Noble Electrode Lv. 46 and
# the Zap Plate; Cyllene's fifth star (the Alabaster Icelands). Teams and levels: the game's own trainer files
# (trdata_trainer11_02 / 05_02 / 04_01 / 05_01).
HIGH = [k for k, e in GEO.items() if e["area"] == "ha_area04" and e.get("outdoor") and k != "TEMPLE_OF_SINNOH"]
HIGH_MAPS = {k: _base(k) for k in HIGH}
for _i, _a in enumerate(HIGH):
    for _b in HIGH[_i + 1:]:
        _join(_a, HIGH_MAPS[_a], _b, HIGH_MAPS[_b])

# Wayward Cave: its two mouths (the file's own links), a letter each, both ways.
KEYS.update({"WAYWARD_CAVE": "HISUI_WAYWARD_CAVE"})   # (12-02: Sinnoh has a WAYWARD_CAVE: Hisui's clobbered it in town_maps.json)
WAYWARD = _base("WAYWARD_CAVE")
WAYWARD["theme"] = "cave"
for _i, _d in enumerate(GEO["WAYWARD_CAVE"]["doors"]):
    _ch = "^v"[_i]
    _set(WAYWARD, _d["x"], _d["y"], _ch)
    WAYWARD["exits"][_ch] = _d["to"]
    WAYWARD["edge_to"]["%d,%d" % (_d["x"], _d["y"])] = list(_d["arrive"])
    _out = HIGH_MAPS[_d["to"]]
    _back = next(d for d in GEO[_d["to"]]["doors"] if d.get("to") == "WAYWARD_CAVE")
    _ch2 = next(c for c in "nkqyz" if c not in _out["exits"])
    _set(_out, _back["x"], _back["y"], _ch2)
    _out["exits"][_ch2] = _key("WAYWARD_CAVE")
    _out["edge_to"]["%d,%d" % (_back["x"], _back["y"])] = list(_back["arrive"])
HIGH_MAPS["WAYWARD_CAVE"] = WAYWARD

# ---- travel: Jubilife's gate to the Highlands Camp (four stars); the three camps back to Jubilife
_WW, _SP, _MV = HIGH_MAPS["WAYWARD_WOOD"], HIGH_MAPS["SONOROUS_PATH"], HIGH_MAPS["MOONVIEW_ARENA"]
CAMPS["ha_area04"] = ("WAYWARD_WOOD", _open_near("WAYWARD_WOOD", 129, 75), 4, "the Coronet Highlands")
_gate_add("ha_area04")
for _m, _k, (_hx, _hy), (_bx, _by), _name in ((_WW, "WAYWARD_WOOD", (131, 75), (127, 73), "Highlands Camp"),
                                               (_SP, "SONOROUS_PATH", (96, 62), (93, 61), "Mountain Camp"),
                                               (_MV, "MOONVIEW_ARENA", (71, 81), (68, 82), "Summit Camp")):
    _add(_m, _k, _hx, _hy, {"text": _name, "action": "HEAL", "_look": GUARD_M})
    _camp_home(_m, _k, _bx, _by)

# ---- the story (mission 12)
ADAMAN, MELLI, INGO = "sheet:hi_adaman.png", "sheet:hi_melli.png", "sheet:hi_ingo.png"
_more(_r["hall_3f"], "Commander Kamado", [
    _ev("Commander Kamado", KAMADO, {"flag": "hi_m12", "lines": [
        "Kamado: The Coronet Highlands. Their Noble, Electrode, has been blasting the mountainside since its frenzy began.",
        "Adaman: Lord Electrode stores up lightning and lets it go all at once. Now every blast is huge. I'm Adaman, leader"
        " of the Diamond Clan - the Highlands are our land.",
        "Melli: And Lord Electrode is MY charge! Its warden, Melli. Nobody asked me about sending some Galaxy newbie.",
        "Kamado: The decision is made. The Pearl Clan will see you safely up the mountain. Dismissed."]},
        ["hi_m11", W + "rank:4", "not:hi_m12"]),
    _say("Commander Kamado", "Kamado: The Highlands, and Lord Electrode. Ingo of the Pearl Clan will guide you.",
         _look=KAMADO, condition=["hi_m12", "not:hi_electrode_calmed"]),
    _ev("Commander Kamado", KAMADO, {"flag": "hi_m13", "lines": [
        "Kamado: Four Nobles calmed. Even the Diamond Clan can't argue with that.",
        "Kamado: See Cyllene. The Alabaster Icelands are all that's left."]},
        ["hi_electrode_calmed", "not:hi_m13"]),
    _say("Commander Kamado", "Kamado: The Alabaster Icelands. Dress warmly.", _look=KAMADO, condition=["hi_m13"]),
], W + "rank:4")   # (rank:4 hides "The Coronet Highlands. Be ready." as batch 3 hid its own last line on rank:3)
_add(JUB, "JUBILIFE_VILLAGE", 49, 25, [
    _ev("Adaman", ADAMAN, {"flag": "hi_adaman4_battled", "heal": True, "lines": [
        "Adaman: Melli says you can't handle Lord Electrode. Let's prove him wrong - battle me, right here!"],
        "battle": {"name": "Adaman", "class": "CLAN_LEADER", "sprite": "adaman.png", "team": [470, 133], "levels": [36, 18],
                   "rewards": {"balls": 5}, "dialogue": {"player_won": [
                       "Adaman: Ha! See, Melli? Told you.", "Melli: ...Hmph. Lucky. I'm going back up the mountain.",
                       "Adaman: Cyllene wanted a word with you before you go. See you in the Highlands!"]}}},
        ["hi_m12", "not:hi_adaman4_battled"]),
    _say("Adaman", "Adaman: Cyllene's in the hall. Then the Highlands!", _look=ADAMAN,
         condition=["hi_adaman4_battled", "not:hi_ingo_met"]),
])
_add(JUB, "JUBILIFE_VILLAGE", 51, 25, _say("Warden Melli", "Melli: Galaxy people. Building fences round the mountain"
                                           " now, are you?", _look=MELLI, condition=["hi_m12", "not:hi_adaman4_battled"]))
_more(_r["hall_1f"], "Cyllene", [
    _ev("Cyllene", CYLLENE, {"flag": "hi_cyllene_ingo", "lines": [
        "Cyllene: The Highlands sit right under the rift. Four stars is the least I'd send.",
        "Cyllene: And you'll need a guide who knows the mountain. Go to the Training Grounds - he's waiting there."]},
        ["hi_adaman4_battled", "not:hi_cyllene_ingo"]),
    _say("Cyllene", "Cyllene: Your guide is at the Training Grounds.", _look=CYLLENE,
         condition=["hi_cyllene_ingo", "not:hi_electrode_calmed"]),
    _ev("Cyllene", CYLLENE, {"world": "hisui_story", "rank": 5, "flag": "hi_rank5", "lines": [
        "Cyllene: Lord Electrode, calmed - and the Diamond Clan grateful. Your fifth star.",
        "Cyllene: The Alabaster Icelands are open to you now."]}, ["hi_electrode_calmed", "not:" + W + "rank:5"]),
    _say("Cyllene", "Cyllene: Five stars. The Commander barely frowned today.", _look=CYLLENE, condition=[W + "rank:5"]),
], "hi_adaman4_battled")   # ("Four stars..." stays till Adaman's battle, so two of hers never show at once)
_add(JUB, "JUBILIFE_VILLAGE", 20, 23, [
    _ev("Ingo", INGO, {"flag": "hi_ingo_met", "lines": [
        "Irida: There you are. This is Ingo, warden of the Pearl Clan's Sneasler.",
        "Irida: He came out of nowhere one day too - no memory of where from. Sound familiar?",
        "Ingo: A pleasure. I know the mountain's ways well. Take the front gate to the Highlands Camp - I will meet you"
        " there!"]}, ["hi_cyllene_ingo", "not:hi_ingo_met"]),
    _say("Ingo", "Ingo: The Highlands Camp, through the front gate. All aboard!", _look=INGO,
         condition=["hi_ingo_met", "not:hi_wayward_brief"]),
])
_add(JUB, "JUBILIFE_VILLAGE", 21, 23, _say("Irida", "Irida: Ingo knows the Highlands better than anyone. Trust him.",
                                           _look=IRIDA, condition=["hi_cyllene_ingo", "not:hi_electrode_calmed"]))
_add(_WW, "WAYWARD_WOOD", 126, 76, [
    _say("Professor Laventon", "Laventon: Look at that - the rift, right over Mount Coronet. Splendid and terrifying!",
         "Laventon: Ingo's waiting by the cave, up the path to the north-west.", _look=LAVENTON,
         condition=["hi_ingo_met", "not:hi_electrode_calmed"]),
])
_add(_WW, "WAYWARD_WOOD", 54, 40, [
    _ev("Ingo", INGO, {"flag": "hi_wayward_brief", "lines": [
        "Ingo: Lord Electrode suffers. Its blasts shake the whole mountain...",
        "Melli: Battle? No. Not here. Lord Electrode's frenzy is a blessing from almighty Sinnoh - it makes him stronger!"
        " Go home to your village.",
        "Ingo: ...He has gone back up. I do not agree with him. Shall we press on? Meet me inside Wayward Cave."]},
        ["hi_ingo_met", "not:hi_wayward_brief"]),
    _say("Ingo", "Ingo: Wayward Cave, just here. Stay close inside - it is dark.", _look=INGO,
         condition=["hi_wayward_brief", "not:hi_wayward_lit"]),
])
_add(WAYWARD, "WAYWARD_CAVE", 26, 60, [
    _ev("Ingo", INGO, {"flag": "hi_wayward_lit", "lines": [
        "Ingo: Before I came to Hisui I worked... on something long, that ran on rails. I cannot remember more.",
        "Ingo: Look - the torches, all piled up and put out. Melli wants to slow us down. There - lit again.",
        "Ingo: I came through the rift too. The Pearl Clan took me in. Go on ahead - the way out is just there."]},
        ["hi_wayward_brief", "not:hi_wayward_lit"]),
])
_wd = next(d for d in GEO["SONOROUS_PATH"]["doors"] if d.get("to") == "WAYWARD_CAVE")
_add(_SP, "SONOROUS_PATH", _wd["x"] + 2, _wd["y"] - 3, [
    _ev("Warden Melli", MELLI, {"flag": "hi_melli1_battled", "heal": True, "lines": [
        "Melli: You got through the dark? Ugh. Fine - you're not going one step further. Not past me!"],
        "battle": {"name": "Warden Melli", "class": "WARDEN", "sprite": "melli.png", "team": [435], "levels": [40],
                   "rewards": {"balls": 3}, "dialogue": {"player_won": [
                       "Melli: ...A tactical retreat! That's all this is!"]}}},
        ["hi_wayward_lit", "not:hi_melli1_battled"]),
])
# (hisui-2 12-02, the playthrough's run 2: Clamberclaw's ledge where Ingo waits joins only the Celestica Ruins, and
#  before Sneasler no walk reaches it from here - the cheapest climbs 11 rock tiles on four maps. Ingo leads the way.)
_add(_SP, "SONOROUS_PATH", _wd["x"] - 1, _wd["y"] - 3, _ev(
    "Ingo", INGO, {"lines": ["Ingo: Clamberclaw Cliffs are past the Ancient Quarry - a hard way for a person on foot.",
                             "Ingo: Follow me. I know a path the Pearl Clan uses."],
                   "travel": "CLAMBERCLAW_CLIFFS", "land_floor": [0, *_open_near("CLAMBERCLAW_CLIFFS", 44, 106)]},
    ["hi_melli1_battled", "not:hi_ingo_battled"]))
_AQ = HIGH_MAPS["ANCIENT_QUARRY"]
_add(_AQ, "ANCIENT_QUARRY", 119, 35, [
    _ev("Volo", VOLO, {"flag": "hi_volo4_met", "lines": [
        "Volo: Fancy meeting you here! They say the stones of the Temple of Sinnoh were cut from this very quarry.",
        "Volo: You came through the rift, didn't you? Did you see anything inside? I think something on the other side is"
        " making that strange lightning...",
        "Volo: A rift opened over Hisui once before, you know. It closed. Now it's back. Curious, isn't it? Well, farewell!"]},
        ["hi_melli1_battled", "not:hi_volo4_met"]),
    _say("Volo", "Volo: Rifts and plates and old gods... Hisui never gets dull!", _look=VOLO,
         condition=["hi_volo4_met", "not:hi_electrode_calmed"]),
])
_CC = HIGH_MAPS["CLAMBERCLAW_CLIFFS"]
_add(_CC, "CLAMBERCLAW_CLIFFS", 44, 104, [
    _ev("Ingo", INGO, {"flag": "hi_ingo_battled", "heal": True, "lines": [
        "Ingo: Clamberclaw Cliffs. No person can climb them - but Sneasler can, as if it knew some hidden move...",
        "Ingo: Battle me. Perhaps it will bring back more of what I have lost!"],
        "battle": {"name": "Warden Ingo", "class": "WARDEN", "sprite": "ingo_hisui.png", "team": [67, 114, 472],
                   "levels": [41, 41, 42], "rewards": {"balls": 5}, "dialogue": {"player_won": [
                       "Ingo: Bravo! Yes... I battled like this every day, once. On the rails. I am sure of it."]}}},
        ["hi_melli1_battled", "not:hi_ingo_battled"]),
    _ev("Ingo", INGO, {"flag": "hi_ride_sneasler", "gift_item": {"TOXIC_PLATE": 1}, "lines": [
        "Ingo: Now - the Celestica Flute! Sneasler, come! ...Play yours too, so it knows your tune.",
        "Ingo: It likes you. It even brought you a gift - a stone tablet, the Toxic Plate.",
        "Ingo: With Sneasler you can climb the cliffs to Moonview Arena. I must go back to the village. Good luck!",
        "{player_name} received the Toxic Plate! Sneasler can now be called to climb."]},
        ["hi_ingo_battled", "not:hi_ride_sneasler"]),
])
_add(_MV, "MOONVIEW_ARENA", 36, 70, [
    _ev("Warden Melli", MELLI, {"flag": "hi_melli2_battled", "heal": True, "lines": [
        "Melli: You climbed all the way up?! This is Lord Electrode's arena. You'll have to beat all three of us!"],
        "battle": {"name": "Warden Melli", "class": "WARDEN", "sprite": "melli.png", "team": [435, 41, 451],
                   "levels": [44, 22, 22], "rewards": {"balls": 3}, "dialogue": {"player_won": [
                       "Melli: I didn't LOSE. I just didn't have time to train them properly!"]}}},
        ["hi_ride_sneasler", "not:hi_melli2_battled"]),
    _say("Warden Melli", "Melli: Hmph. Throw the balms, then. Gently.", _look=MELLI,
         condition=["hi_mountain_balms", "not:hi_electrode_calmed"]),
    _say("Warden Melli", "Melli: You took Sinnoh's blessing away from him... but he does look happier. Don't tell anyone"
         " I said that.", _look=MELLI, condition=["hi_electrode_calmed"]),
])
_add(_MV, "MOONVIEW_ARENA", 38, 71, [
    _ev("Adaman", ADAMAN, {"flag": "hi_mountain_balms", "gift_item": {"MOUNTAIN_BALM": 10}, "lines": [
        "Melli: And anyway, I forgot what food Lord Electrode likes. So no balms. Too bad!",
        "Adaman: Melli. Lord Electrode is hurting. You're its warden - act like it.",
        "Melli: ...Fine! Fine. Here. Mix these in - there.",
        "Adaman: Mountain Balms! Throw them at Lord Electrode when it stops to recharge.",
        "{player_name} received 10 Mountain Balms!"]}, ["hi_melli2_battled", "not:hi_mountain_balms"]),
    _say("Adaman", "Adaman: Lord Electrode is in the middle of the arena. Careful of the blasts!", _look=ADAMAN,
         condition=["hi_mountain_balms", "not:hi_electrode_calmed"]),
    _ev("Adaman", ADAMAN, {"flag": "hi_zap_plate", "gift_item": {"ZAP_PLATE": 1}, "lines": [
        "Adaman: Lord Electrode rolled off - but it left you this. The Zap Plate. Thanks for ending its suffering.",
        "Ingo: I came back up when the mountain went quiet. Where I came from, people and Pokemon worked side by side.",
        "Ingo: Only by not fearing them can people move forward. ...I remember that much now.",
        "{player_name} received the Zap Plate!"]}, ["hi_electrode_calmed", "not:hi_zap_plate"]),
    _say("Adaman", "Adaman: The Highlands are quiet again. Report to your Commander - and tell him the Diamond Clan"
         " says thanks.", _look=ADAMAN, condition=["hi_zap_plate"]),
])
_MV["boss_spot"] = list(_reach_near(_MV, 27, 66))   # (Moonview Arena's middle: the Noble Electrode)
for _k, _m in HIGH_MAPS.items():
    _m["split"] = True
    MAPS[_key(_k)] = _m
for _m in MAPS.values():
    _m["art"] = ["".join(r) for r in _m["art"]]



# ============================================================================================ batch 5: the Alabaster Icelands
# hisui-2's 13 maps of ha_area05 (Jordan's cut) joined by land and sea; the Pearl Clan's tents off the Pearl Settlement;
# the caves by their mouths (Icepeak Cavern, the Secret Hollow, the Ice Column Chamber, Bonechill Cave, Hibernal Cave,
# Crevasse Passage); Snowpoint Temple's 1F, 2F and top floor, from the settlement (its sealed Plate Door down to B1 / B2
# and Acuity Cavern stay shut till the post-game). The temple's 2F: three great doors that open to the titans' marks
# pressed in order - the order read off the game's own statues on the way to each (PLA's own orders).
# Story (mission 13, in our words): Kamado: the last Noble, Avalugg; your senior's test at the Snowfields Camp; Adaman and
# Irida bickering; Gaeric at Avalugg's Legacy (a double battle); only Braviary can reach the Eternal Ice - Sabi, its warden,
# makes you chase her: Icebound Falls, Lake Acuity, the Pearl Settlement, then through Snowpoint Temple to its top; her
# battle, then Braviary's; the Braviary ride and the Sky Plate; the Eternal Ice on Avalugg's Legacy; Volo and Gaeric on
# the way; Gaeric's Snow Balms; the Noble Avalugg at Icepeak Arena; the Icicle Plate; Cyllene's sixth star.
KEYS.update({"LAKE_ACUITY": "HISUI_LAKE_ACUITY"})
ICE = [k for k, e in GEO.items() if e["area"] == "ha_area05" and e.get("outdoor")]
ICE_MAPS = {k: _base(k) for k in ICE}
for _i, _a in enumerate(ICE):
    for _b in ICE[_i + 1:]:
        _join(_a, ICE_MAPS[_a], _b, ICE_MAPS[_b])
        _join_sea(_a, ICE_MAPS[_a], _b, ICE_MAPS[_b])
DOOR_LETTERS = "nghilmrt"   # (a map's own doors into caves and floors, a letter per place it leads to)


def _wire(key, m, maps):
    """Every one of key's doors (the file's own links) that leads to a map in maps: a way out there, landing where the
    file lands you. A letter per place."""
    n = 0
    for d in GEO[key]["doors"]:
        if d.get("to") not in maps:
            continue
        tgt = _key(d["to"])
        ch = next((c for c, t in m["exits"].items() if t == tgt and c in DOOR_LETTERS), None) or \
            next(c for c in DOOR_LETTERS if c not in m["exits"])
        _set(m, d["x"], d["y"], ch)
        m["exits"][ch] = tgt
        m["edge_to"]["%d,%d" % (d["x"], d["y"])] = list(d["arrive"])
        n += 1
    return n


ICE_CAVES = ["ICEPEAK_CAVERN", "SECRET_HOLLOW", "ICE_COLUMN_CHAMBER", "BONECHILL_CAVE", "HIBERNAL_CAVE", "CREVASSE_PASSAGE"]
TEMPLE = ["SNOWPOINT_TEMPLE_1F", "SNOWPOINT_TEMPLE_2F", "SNOWPOINT_TEMPLE_TOP"]
for _k in ICE_CAVES + TEMPLE:
    ICE_MAPS[_k] = _base(_k)
    ICE_MAPS[_k]["theme"] = "cave"
for _k in list(ICE_MAPS):
    _wire(_k, ICE_MAPS[_k], ICE_MAPS)
for _dk, _rk, _name in (("DOOR_AREA05_TO_AREA05_S04", "PEARL_TENT", "tent"), ("DOOR_AREA05_TO_AREA05_S04_a", "PEARL_TENT_A", "tent_a"),
                            ("DOOR_AREA05_TO_AREA05_S04_b", "PEARL_TENT_B", "tent_b"), ("DOOR_AREA05_TO_AREA05_S04_c", "PEARL_TENT_C", "tent_c"),
                            ("DOOR_AREA05_TO_AREA05_S04_d", "PEARL_TENT_D", "tent_d")):
    _route_room(ICE_MAPS["PEARL_SETTLEMENT"], "PEARL_SETTLEMENT", _dk, _rk, _name)
# (the settlement's two temple doors share one tile in the file: it leads in at 1F; the top floor's door brings you out there)
_PS = ICE_MAPS["PEARL_SETTLEMENT"]
_ps_door = next(d for d in GEO["PEARL_SETTLEMENT"]["doors"] if d["to"] == "SNOWPOINT_TEMPLE_1F")
_set(_PS, _ps_door["x"], _ps_door["y"], next(c for c, t in _PS["exits"].items() if t == "SNOWPOINT_TEMPLE_1F"))
_PS["edge_to"]["%d,%d" % (_ps_door["x"], _ps_door["y"])] = list(_ps_door["arrive"])
# (hisui-2 12-02, the playthrough's stuck spot: the file's door tile, (0, 27), is the grid's west edge - the temple stands
#  outside the settlement's grid, so the door was clamped into solid rock and nothing reached Snowpoint Temple. Its row
#  kept, it moves east to the first rock of that row, on the open plain's west cliff: 1F's door there, the top floor's
#  way out just below it; each temple side lands you by its own.)
_ps_old = (_ps_door["x"], _ps_door["y"])
_ps_row = _PS["art"][_ps_old[1]]
_ps_x = next(x for x in range(len(_ps_row) - 1) if _ps_row[x] == "c" and _ps_row[x + 1] in OPEN) if _ps_old[0] == 0 else None
if _ps_x is not None:
    _ps_top = next(d for d in GEO["PEARL_SETTLEMENT"]["doors"] if d["to"] == "SNOWPOINT_TEMPLE_TOP")
    _set(_PS, _ps_old[0], _ps_old[1], "c")
    _PS["edge_to"].pop("%d,%d" % _ps_old, None)
    for (_dx, _dy), _to, _arr in (((_ps_x, _ps_old[1]), "SNOWPOINT_TEMPLE_1F", _ps_door["arrive"]),
                                   ((_ps_x, _ps_old[1] + 1), "SNOWPOINT_TEMPLE_TOP", _ps_top["arrive"])):
        _set(_PS, _dx, _dy, next(c for c, t in _PS["exits"].items() if t == _to))
        _PS["edge_to"]["%d,%d" % (_dx, _dy)] = list(_arr)
        for _k, _v in list(ICE_MAPS[_to].get("edge_to", {}).items()):
            if tuple(_v) == _ps_old:
                ICE_MAPS[_to]["edge_to"][_k] = [_dx, _dy]

# ---- Snowpoint Temple's three doors (2F): the titans' marks, pressed in the order the statues before each show
SEALS = {"d1": ("EVDOOR_01", ("ROCK", "STEEL", "ICE")), "d2": ("EVDOOR_02", ("ICE", "ROCK", "STEEL", "ROCK", "ICE")),
         "d3": ("EVDOOR_03", ("STEEL", "ICE", "ROCK", "ICE", "STEEL", "ROCK"))}
TITAN = {"ROCK": (377, "Regirock"), "ICE": (378, "Regice"), "STEEL": (379, "Registeel")}
_T2 = ICE_MAPS["SNOWPOINT_TEMPLE_2F"]
_gates = {g["name"]: [tuple(t) for t in g["tiles"]] for g in GEO["SNOWPOINT_TEMPLE_2F"].get("gates", [])}


def _path(m, a, b, through=()):
    """The shortest walk from a to b on m (its open tiles, and through)."""
    art, prev, todo = m["art"], {a: None}, [a]
    ok = set(through)
    while todo:
        nxt = []
        for t in todo:
            if t == b:
                out = []
                while t is not None:
                    out.append(t)
                    t = prev[t]
                return out[::-1]
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (t[0] + dx, t[1] + dy)
                if n not in prev and 0 <= n[1] < len(art) and 0 <= n[0] < len(art[0]) and (art[n[1]][n[0]] in OPEN or n in ok):
                    prev[n] = t
                    nxt.append(n)
        todo = nxt
    return []


def _beside(m, path, i, taken):
    """An open tile beside path step i that isn't on the path (a statue stands to the side)."""
    on = set(path)
    x, y = path[i]
    for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2), (1, 0), (-1, 0), (0, 1), (0, -1)):
        n = (x + dx, y + dy)
        if 0 <= n[1] < len(m["art"]) and 0 <= n[0] < len(m["art"][0]) and m["art"][n[1]][n[0]] in OPEN and n not in on \
                and n not in taken and n not in _all_doors:   # (never on a door's own shut tiles: the third door's
            return n                                          #  panels stood inside it and could never be reached; 12-03)
    return None


_all_doors = [t for g, _seq in SEALS.values() for t in _gates[g]]
_start = tuple(next(d["arrive"] for d in GEO["SNOWPOINT_TEMPLE_1F"]["doors"] if d["to"] == "SNOWPOINT_TEMPLE_2F"))
_taken = set()
for _code, (_gname, _seq) in SEALS.items():
    _goal = min(_gates[_gname], key=lambda t: abs(t[0] - _start[0]) + abs(t[1] - _start[1]))
    _p = _path(_T2, _start, _goal, through=_all_doors)
    _p = [t for t in _p if t not in _all_doors]   # (the walk up to the door, not through it)
    _ahead = [t for t in _gates[_gname] if t not in _p]
    _panel = _beside(_T2, _p, len(_p) - 2, _taken) or next(t for t in reversed(_p[:-1]) if t not in _all_doors)
    _taken.add(_panel)
    _add(_T2, "SNOWPOINT_TEMPLE_2F", _panel[0], _panel[1], [   # (one figure, a pick of the three marks: a map spot shows one
        _ev("Door panels", PEARL, {"world": "hisui_story", "panel": _code, "lines": []},   #  person at a time - three
            ["not:hi_door_" + _code])]                                                    #  "Press" people only ever pressed Rock; 12-02)
        + [_say("Pearl Clan", "Pearl Clan: The great door stands open. The titans approve!", _look=PEARL,
                condition=["hi_door_" + _code])], snap=False)
    _T2.setdefault("barred", []).append({"tiles": [list(t) for t in _gates[_gname]], "until": {"condition": ["hi_door_" + _code]},
                                         "look": "unseen", "lines": ["A great stone door. Three panels on it bear marks:"
                                                                     " Rock, Steel and Ice."]})
    _start = _gates[_gname][len(_gates[_gname]) // 2]

# The statues themselves: the game's own 14 (hisui-2's points, from their placement names "<door>_statue_<mark>_<n>"),
# read like signs - walk up to one and it tells its mark and the way it looks (the way on to the next).
_WAY = {"u": "north", "d": "south", "l": "west", "r": "east"}
_sg = []
for _pt in GEO["SNOWPOINT_TEMPLE_2F"].get("points", []):
    if _pt.get("kind") == "statue":
        _tn = TITAN[_pt["mark"].upper()][1]
        _a2 = _T2["art"]
        _by = lambda t: any(0 <= t[1] + dy < len(_a2) and 0 <= t[0] + dx < len(_a2[0]) and _a2[t[1] + dy][t[0] + dx] in OPEN
                            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        _sx, _sy = min(((x, y) for y in range(_pt["y"] - 3, _pt["y"] + 4) for x in range(_pt["x"] - 3, _pt["x"] + 4)
                        if 0 <= y < len(_a2) and 0 <= x < len(_a2[0]) and _a2[y][x] == "c" and _by((x, y))),
                       key=lambda t: abs(t[0] - _pt["x"]) + abs(t[1] - _pt["y"]))   # (the statue's tile, or the
        _set(_T2, _sx, _sy, "!")                                                      #  plinth beside it you can reach)
        _sg.append((_sy, _sx, ["An old statue of %s. Its chest bears the mark of %s." % (_tn, _pt["mark"].title()),
                                         "It gazes %s." % _WAY.get(_pt.get("dir"), "ahead")]))
_T2["signs"] = [l for _y, _x, l in sorted(_sg)]

# ---- travel: Jubilife's gate to the Snowfields Camp (five stars); both camps back to Jubilife
_WV, _IC = ICE_MAPS["WHITEOUT_VALLEY"], ICE_MAPS["ICEPEAK_CAMP"]
CAMPS["ha_area05"] = ("WHITEOUT_VALLEY", _open_near("WHITEOUT_VALLEY", 7, 74), 5, "the Alabaster Icelands")
_gate_add("ha_area05")
_add(_WV, "WHITEOUT_VALLEY", 8, 76, {"text": "Snowfields Camp", "action": "HEAL", "_look": GUARD_M})
_camp_home(_WV, "WHITEOUT_VALLEY", 5, 69)
_add(_IC, "ICEPEAK_CAMP", 78, 39, {"text": "Icepeak Camp", "action": "HEAL", "_look": GUARD_M})
_camp_home(_IC, "ICEPEAK_CAMP", 81, 33)

# ---- the story (mission 13)
GAERIC, SABI, ADAMAN = "sheet:hi_gaeric.png", "sheet:hi_sabi.png", "sheet:hi_adaman.png"
_SEN5 = (_senior(
    ["hi_m13", "not:hi_ice_senior"],
    "{senior}: The Icelands! Laventon wonders if we should even be calming Avalugg - it hasn't hurt anyone. Hmm...",
    "{senior}: Either way, it's dangerous out here. Let me make sure you're ready!",
    event={"flag": "hi_ice_senior", "heal": True,
           "battle": {"name": "Survey Corps Senior", "class": "GALAXY_TEAM", "sprite": "akari.png", "team": [122, 397, 25],
                      "levels": [46, 46, 47], "rewards": {"balls": 5},
                      "dialogue": {"player_won": ["Senior: You're amazing. Adaman and Irida went on ahead - to Avalugg's"
                                                  " Legacy, east of here."]}}})
    + _senior(["hi_ice_senior"], "{senior}: Avalugg's Legacy is east. Stay warm!"))
for _o in _SEN5:
    if (_o.get("event") or {}).get("battle"):
        _o["event"]["battle"].update(name=_o["text"], sprite=_o["text"].lower() + ".png")
_add(_WV, "WHITEOUT_VALLEY", 10, 72, _SEN5)
_add(_WV, "WHITEOUT_VALLEY", 14, 50, _say("Adaman", "Adaman: Pearls and their cold feet. ...Irida, that was a joke.",
                                          _look=ADAMAN, condition=["hi_m13", "not:hi_gaeric_battled"]))
_add(_WV, "WHITEOUT_VALLEY", 16, 50, _say("Irida", "Irida: Gaeric is my teacher. He won't be easy to convince.",
                                          _look=IRIDA, condition=["hi_m13", "not:hi_gaeric_battled"]))
_AL = ICE_MAPS["AVALUGGS_LEGACY"]
_add(_AL, "AVALUGGS_LEGACY", 50, 84, [
    _ev("Warden Gaeric", GAERIC, {"flag": "hi_gaeric_battled", "heal": True, "lines": [
        "Gaeric: So you're the one who fell from the sky. I'm Gaeric, Lord Avalugg's warden.",
        "Gaeric: Lord Avalugg sleeps in his frenzy. He's hurt no one. Why calm him? ...Words are easy. Show me your heart!"],
        "battle": {"name": "Warden Gaeric", "class": "WARDEN", "sprite": "gaeric.png", "team": [362, 478],
                   "levels": [48, 24], "double": True, "rewards": {"balls": 5}, "dialogue": {"player_won": [
                       "Gaeric: Hah! Fine. To calm Lord Avalugg you'll need balms made from Eternal Ice - from the top of"
                       " this old iceberg, where only wings can reach.",
                       "Gaeric: Braviary could take you. Its warden is Sabi... who is, I think, standing on that ice."]}}},
        ["hi_ice_senior", "not:hi_gaeric_battled"]),
    _say("Warden Gaeric", "Gaeric: Catch Sabi, win Braviary, bring me the Eternal Ice.", _look=GAERIC,
         condition=["hi_gaeric_battled", "not:hi_eternal_ice"]),
    _say("Warden Gaeric", "Gaeric: The Eternal Ice! Meet me at Icepeak Arena, to the south-east.", _look=GAERIC,
         condition=["hi_eternal_ice", "not:hi_avalugg_calmed"]),
])
_add(_AL, "AVALUGGS_LEGACY", 49, 85, _say("Adaman", "Adaman: Sabi's one of ours. She's... a lot. You'll see.",
                                          _look=ADAMAN, condition=["hi_gaeric_battled", "not:hi_ride_braviary"]))
# Sabi's chase: on the ice here, then Icebound Falls, Lake Acuity, the Pearl Settlement - and into the temple
_CHASE = (("AVALUGGS_LEGACY", (61, 82), "hi_gaeric_battled", "hi_sabi1",
           "Sabi: I knew you'd come - I dreamed it! You need Braviary? Then catch me first! Bye-bye!"),
          ("ICEBOUND_FALLS", (93, 10), "hi_sabi1", "hi_sabi2", "Sabi: Too slow! Try the lake next - if you can!"),
          ("LAKE_ACUITY", (107, 28), "hi_sabi2", "hi_sabi3", "Sabi: Still following? I like you. Meet me at the Pearl"
           " Settlement, by the temple!"),
          ("PEARL_SETTLEMENT", (3, 30), "hi_sabi3", "hi_sabi4", "Sabi: Snowpoint Temple! I'll wait for you at the very"
           " top. Its doors only open to the old marks... pay attention!"))
for _k, (_sx, _sy), _need, _flag, _line in _CHASE:
    _sx, _sy = _reach_near(ICE_MAPS[_k], _sx, _sy)   # (on ground you can walk to: some of the file's spots are up on ledges)
    _add(ICE_MAPS[_k], _k, _sx, _sy, [
        _ev("Warden Sabi", SABI, {"flag": _flag, "lines": [_line]}, [_need, "not:" + _flag]),
    ])
_add(_PS, "PEARL_SETTLEMENT", 5, 32, _say(
    "Pearl Clan", "Pearl Clan: The temple's doors answer to the titans' marks. Read the statues on the way - in the order"
    " you pass them - then press the panels in that order.", _look=PEARL))
for _x, _y, _line in ((21, 93, "Pearl Clan: Gaeric hasn't climbed Avalugg's Legacy in years. He keeps trying."),
                      (41, 84, "Pearl Clan: Irida's young to lead us. But she listens - more than some."),
                      (47, 87, "Pearl Clan: The temple's older than the settlement. Older than anyone knows.")):
    _add(_PS, "PEARL_SETTLEMENT", _x, _y, _say("Pearl Clan", _line, _look=PEARL))
_TT = ICE_MAPS["SNOWPOINT_TEMPLE_TOP"]
_add(_TT, "SNOWPOINT_TEMPLE_TOP", 66, 113, [
    _ev("Warden Sabi", SABI, {"flag": "hi_sabi_battled", "heal": True, "lines": [
        "Sabi: You made it through the doors! My dream said you would. My other dream says you'll fly with Braviary...",
        "Sabi: But dreams need help. Beat me first!"],
        "battle": {"name": "Warden Sabi", "class": "WARDEN", "sprite": "sabi.png", "team": [464, 467, 466],
                   "levels": [50, 30, 30], "double": True, "rewards": {"balls": 5}, "dialogue": {"player_won": [
                       "Sabi: Wow! Okay - Braviary's waiting just ahead. It wants to see you for itself!"]}}},
        ["hi_sabi4", "hi_door_d3", "not:hi_sabi_battled"]),
    _say("Warden Sabi", "Sabi: Braviary's just ahead. Go on!", _look=SABI,
         condition=["hi_sabi_battled", "not:hi_braviary_won"]),
    _ev("Warden Sabi", SABI, {"flag": "hi_ride_braviary", "gift_item": {"SKY_PLATE": 1}, "lines": [
        "Sabi: You beat Braviary! ...Just kidding about flying off without you. Here - play your flute for it.",
        "Braviary learns the sound of your playing, and drops an old plate at your feet. {player_name} received the"
        " Sky Plate!", "{player_name} can now fly on Braviary - between the camps, and over to the top of Avalugg's"
        " Legacy for the Eternal Ice!"]}, ["hi_braviary_won", "not:hi_ride_braviary"]),
    _say("Warden Sabi", "Sabi: The Eternal Ice is on top of Avalugg's Legacy. Fly, fly!", _look=SABI,
         condition=["hi_ride_braviary"]),
])
_TT["boss_spot"] = list(_reach_near(_TT, 66, 106))   # (Braviary waits on the temple's top)
_add(_AL, "AVALUGGS_LEGACY", 58, 70, [
    _ev("Braviary", "mon:2050", {"flag": "hi_eternal_ice", "gift_item": {"ETERNAL_ICE": 1}, "lines": [
        "Braviary sets you down on the old iceberg. Great spears of ice stand all around...",
        "{player_name} took a piece of the Eternal Ice!",
        "Gaeric: (from below) You did it! I... finally climbed up myself. Bring it to Icepeak Arena!"]},
        ["hi_ride_braviary", "not:hi_eternal_ice"]),
])
_add(ICE_MAPS["ICE_ROCK"], "ICE_ROCK", 47, 15, _say(
    "Volo", "Volo: Delivering Swordcaps to Gaeric! And a tip: Lord Avalugg throws ice, shoots icicles, and makes the"
    " ground itself bite. Good luck!", _look=VOLO, condition=["hi_eternal_ice", "not:hi_avalugg_calmed"]))
_IA = ICE_MAPS["ICEPEAK_ARENA"]
_add(_IA, "ICEPEAK_ARENA", 85, 117, [
    _ev("Warden Gaeric", GAERIC, {"flag": "hi_snow_balms", "gift_item": {"SNOW_BALM": 10}, "lines": [
        "Gaeric: The Eternal Ice - here, I'll work it into balms. Snow Balms, ten of them.",
        "Gaeric: Lord Avalugg is huge. You can't go round him - stand your ground and throw true.",
        "{player_name} received 10 Snow Balms!"]}, ["hi_eternal_ice", "not:hi_snow_balms"]),
    _say("Warden Gaeric", "Gaeric: Lord Avalugg sleeps in the arena above. Go!", _look=GAERIC,
         condition=["hi_snow_balms", "not:hi_avalugg_calmed"]),
    _ev("Warden Gaeric", GAERIC, {"flag": "hi_icicle_plate", "gift_item": {"ICICLE_PLATE": 1}, "lines": [
        "Gaeric: The great lord, calmed by a child who fell from the sky... I was wrong about you.",
        "Gaeric: He left this for you. {player_name} received the Icicle Plate!"]},
        ["hi_avalugg_calmed", "not:hi_icicle_plate"]),
    _say("Warden Gaeric", "Gaeric: People and Pokemon, working together. Maybe that's the answer.", _look=GAERIC,
         condition=["hi_icicle_plate"]),
])
for _x, _who, _look, _line in ((86, "Irida", IRIDA, "Irida: Gaeric worries for the clan. But you've shown us what people"
                                " and Pokemon can do together."),
                               (87, "Adaman", ADAMAN, "Adaman: All five Nobles calm. Maybe now the rift will close..."),
                               (88, "Warden Sabi", SABI, "Sabi: I dreamed this too! Mostly.")):
    _add(_IA, "ICEPEAK_ARENA", _x, 117, _say(_who, _line, _look=_look, condition=["hi_avalugg_calmed"]))
_IA["boss_spot"] = list(_reach_near(_IA, 91, 100))
_more(_r["hall_3f"], "Commander Kamado", [
    _say("Commander Kamado", "Kamado: All five Nobles calmed... Rest. I need to think.", _look=KAMADO,
         condition=["hi_avalugg_calmed"]),
], "hi_avalugg_calmed")
_more(_r["hall_1f"], "Cyllene", [
    _ev("Cyllene", CYLLENE, {"world": "hisui_story", "rank": 6, "flag": "hi_rank6", "lines": [
        "Cyllene: Every Noble calmed. Even I'm impressed. Your sixth star."]}, ["hi_avalugg_calmed", "not:" + W + "rank:6"]),
    _say("Cyllene", "Cyllene: Six stars. Don't let the sky fall on your head.", _look=CYLLENE, condition=[W + "rank:6"]),
], "hi_avalugg_calmed")
for _k, _m in ICE_MAPS.items():
    _m["split"] = True
    MAPS[_key(_k)] = _m
for _m in MAPS.values():
    _m["art"] = ["".join(r) for r in _m["art"]]


# ======================================================================================= batch 6: the red sky to the credits
# (hisui-2, 12-02, the split agreed with the Hisui session: this block only.) Maps: the Ancient Retreat (Cogita's home a
# room off it), the three lake caverns off their lakes, the Stone Portal between Celestica Ruins and the Temple of Sinnoh's
# summit path, the temple stairway (foot and top, its landings joined) and the Temple of Sinnoh under the red sky - the
# stairway and the sky temple reached as the game takes you there (a word with the people at the door), not by walking.
# Story (missions 13-18, in our words): the sky turns red; Kamado blames you and banishes you; Cyllene sees you out to the
# Fieldlands Camp; Lian and Mai can't help; Volo takes you to Cogita's Ancient Retreat; Adaman or Irida (the choice picks
# Dialga or Palkia first); the three lake trials - alpha Goodra, Overqwil and Zoroark Lv. 58, then Mesprit's Plume,
# Azelf's Fang and Uxie's Claw; the Red Chain at the Shrouded Ruins; Cyllene takes you back; Volo at the Summit Camp; Beni
# in the Stone Portal; Kamado at the temple steps; Dialga or Palkia caught at the altar; the other bursts out of the rift;
# the Origin Ore at Primeval Grotto (Charm); the Origin Ball; the Origin Forme battle; the festival - the credits.
# Teams: the game's own trainer files (trdata_trainer08_01 Beni, 09_01 Kamado, 01_02 Charm). The plume / fang / claw /
# chain / ore / Origin Ball and Space / Time Balms are key items (src/pokemon/items.py); while you're banished Jubilife is shut (Aspiration Hill barred, the camps' way home hidden); the legends are Kalos's "legend" event (a catchable boss);
# the Origin Forme is a noble-style boss at the altar (hisui_areas: form "origin", balm gauge 6 - Time Balms for Palkia,
# Space Balms for Dialga), then caught with the Origin Ball; the credits are the flag hi_credits.
KEYS.update({"VERITY_CAVERN": "HISUI_VERITY_CAVERN", "VALOR_CAVERN": "HISUI_VALOR_CAVERN", "ACUITY_CAVERN": "HISUI_ACUITY_CAVERN"})
COGITA, BENI, MELLI6 = "sheet:hi_cogita.png", "sheet:hi_beni.png", "sheet:hi_melli.png"   # (Cogita: the elder sheet in her colours, 12-02)
LAKES = {"VERITY_CAVERN": (FIELD_MAPS, "LAKE_VERITY"), "VALOR_CAVERN": (MIRE_MAPS, "LAKE_VALOR"),
         "ACUITY_CAVERN": (ICE_MAPS, "LAKE_ACUITY")}
LATE_MAPS = {}

# (hisui-2 12-02, the playthrough's run 2: each lake's cavern door sits in the island rock the file's walk grid gives it -
#  Verity's behind a one-tile ledge, Valor's and Acuity's boxed in. A way is cut from the door straight to the nearest
#  ground or water in front of it, the shortest of the four ways, so you walk - or swim - up to it.)
def _carve_door(m, to):
    a = m["art"]
    H, W = len(a), len(a[0])
    chars = {c for c, t in m["exits"].items() if t == to}
    for y, row in enumerate(a):
        for x, c in enumerate(row):
            if c not in chars:
                continue
            best = None
            for dx, dy in ((0, 1), (-1, 0), (1, 0), (0, -1)):
                k, run = 1, []
                while 0 <= x + dx * k < W and 0 <= y + dy * k < H and a[y + dy * k][x + dx * k] == "c":
                    run.append((x + dx * k, y + dy * k))
                    k += 1
                end = (x + dx * k, y + dy * k)
                if run and 0 <= end[0] < W and 0 <= end[1] < H and a[end[1]][end[0]] in OPEN + "o" and (best is None or len(run) < len(best)):
                    best = run
            for tx, ty in best or ():
                _set(m, tx, ty, ".")



def _far(m, key):
    """The open tile farthest from a map's ways in (a cavern's back: where its guardian waits)."""
    a = m["art"]
    H, W = len(a), len(a[0])
    start = [tuple(map(int, k.split(","))) for k in m["edge_to"]]
    seen = {s: 0 for s in start}
    todo = list(start)
    while todo:
        x, y = todo.pop(0)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + dx, y + dy)
            if 0 <= n[0] < W and 0 <= n[1] < H and n not in seen and a[n[1]][n[0]] in OPEN:
                seen[n] = seen[(x, y)] + 1
                todo.append(n)
    return max(seen, key=seen.get)


def _go(text, look, where, x, y, lines, cond, flag=None, **kw):
    """Someone who takes you somewhere (Volo's lifts, Cyllene's escort): lines, then you're on map `where` at (x, y)."""
    ev = {"lines": list(lines), "travel": _key(where)}
    ev["land" if where == "HISUI_JUBILIFE" else "land_floor"] = [None if where == "HISUI_JUBILIFE" else 0, x, y]
    if flag:
        ev["flag"] = flag
    ev.update(kw)
    return _ev(text, look, ev, cond)


def _add6(m, key, x, y, opt):
    """_add on ground you can walk to from the map's ways in (the file's spots and the places' middles can sit on a ledge);
    a map with no way out (the sky temple, reached by the story) as _add."""
    if any(c in "".join(m["art"]) for c in "<>^vjkqyzn" + DOOR_LETTERS):
        x, y = _reach_near(m, x, y)
    _add(m, key, x, y, opt)


# ---- maps
def _shore(m, starts):
    """(hisui-2 12-02, run 2) The ground you can walk to from starts; if none of it touches the water, the shortest
    straight cut through the rock rim to it - a beach to swim from (the lakes' walk grids ring their water with rock)."""
    a = m["art"]
    H, W = len(a), len(a[0])
    walk = set(OPEN) | set(m["exits"]) | {"N"}
    seen, todo = set(starts), list(starts)
    while todo:
        x, y = todo.pop()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + dx, y + dy)
            if 0 <= n[0] < W and 0 <= n[1] < H and n not in seen and a[n[1]][n[0]] in walk:
                seen.add(n)
                todo.append(n)
    if any(0 <= x + dx < W and 0 <= y + dy < H and a[y + dy][x + dx] == "o"
           for x, y in seen for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
        return None
    best = None
    for x, y in seen:
        if a[y][x] not in OPEN:
            continue
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            k, run = 1, []
            while 0 <= x + dx * k < W and 0 <= y + dy * k < H and a[y + dy * k][x + dx * k] == "c":
                run.append((x + dx * k, y + dy * k))
                k += 1
            end = (x + dx * k, y + dy * k)
            if run and 0 <= end[0] < W and 0 <= end[1] < H and a[end[1]][end[0]] == "o" and (best is None or len(run) < len(best)):
                best = run
    for tx, ty in best or ():
        _set(m, tx, ty, ".")
    return best


def _lake_shores(m, door_to):
    """A lake's cavern-door side and its ways-out side each reach the water (Basculegion between them)."""
    a = m["art"]
    door = [(x, y) for y, r in enumerate(a) for x, c in enumerate(r) if m["exits"].get(c) == door_to]
    outs = [(x, y) for y, r in enumerate(a) for x, c in enumerate(r) if c in m["exits"] and m["exits"][c] != door_to]
    return _shore(m, door), _shore(m, outs)


AR = _base("ANCIENT_RETREAT")
_route_room(AR, "ANCIENT_RETREAT", "DOOR_AREA06_TO_AREA06_S01", "COGITAS_HOME", "home")
LATE_MAPS["ANCIENT_RETREAT"] = AR
for _cv, (_maps, _lake) in LAKES.items():
    _c = _base(_cv)
    _c["theme"] = "cave"
    _wire(_cv, _c, {_lake: 1})
    _wire(_lake, _maps[_lake], {_cv: 1})
    LATE_MAPS[_cv] = _c
    _carve_door(_maps[_lake], KEYS[_cv])   # (hisui-2 12-02: its door walked up to - _carve_door)
PORTAL = _base("STONE_PORTAL")
PORTAL["theme"] = "cave"
SUMMIT = _base("TEMPLE_OF_SINNOH")
_wire("STONE_PORTAL", PORTAL, {"CELESTICA_RUINS": 1, "TEMPLE_OF_SINNOH": 1})
_wire("CELESTICA_RUINS", HIGH_MAPS["CELESTICA_RUINS"], {"STONE_PORTAL": 1})
for _d in GEO["CELESTICA_RUINS"]["doors"]:   # (the encyclopedia, 12-02: the portal waits for mission 17 - you're taken back first)
    if _d.get("to") == "STONE_PORTAL":
        HIGH_MAPS["CELESTICA_RUINS"].setdefault("barred", []).append({
            "tiles": [[_d["x"], _d["y"]]], "until": {"condition": ["hi_reinstated"]},
            "lines": ["Guard: The Stone Portal is shut. No one goes up the mountain without the Galaxy Team's say-so."]})
_wire("TEMPLE_OF_SINNOH", SUMMIT, {"STONE_PORTAL": 1})
STAIR_FOOT, STAIR_TOP, SKY = _base("TEMPLE_STAIRWAY"), _base("TEMPLE_STAIRWAY_TOP"), _base("TEMPLE_OF_SINNOH_SKY")
for _m in (STAIR_FOOT, STAIR_TOP, SKY):
    _m["theme"] = "cave"
_wire("TEMPLE_STAIRWAY", STAIR_FOOT, {"TEMPLE_STAIRWAY_TOP": 1})
_wire("TEMPLE_STAIRWAY_TOP", STAIR_TOP, {"TEMPLE_STAIRWAY": 1})
# (hisui-2 12-02, the playthrough's stuck spot: the top's way down sits inside the map with a strip of open ground above
#  it, and an edge arrival steps north off an inside door - into that 6-tile pocket, not the climb to the plaza.
#  Rock over the strip, so you land on the stairs' own side.)
for _y, _row in enumerate(STAIR_TOP["art"]):
    for _x, _c in enumerate(_row):
        if _c == "n" and _y > 0 and STAIR_TOP["art"][_y - 1][_x] in OPEN:
            _set(STAIR_TOP, _x, _y - 1, "c")
LATE_MAPS.update({"STONE_PORTAL": PORTAL, "TEMPLE_OF_SINNOH": SUMMIT, "TEMPLE_STAIRWAY": STAIR_FOOT,
                  "TEMPLE_STAIRWAY_TOP": STAIR_TOP, "TEMPLE_OF_SINNOH_SKY": SKY})
AR_LAND = _open_near("ANCIENT_RETREAT", 46, 26)       # (where the story's lifts set you down: the builder starts from them)
SKY_LAND = _open_near("TEMPLE_OF_SINNOH_SKY", 54, 4)
FOOT_LAND = _open_near("TEMPLE_STAIRWAY", 31, 5)
AR["landings"], SKY["landings"] = [list(AR_LAND)], [list(SKY_LAND)]
_ALTAR = _open_near("TEMPLE_OF_SINNOH_SKY", 54, 236)   # (the sky temple's top platform: the altar end; no ways out to walk from)

# ---- mission 13: the red sky, the banishment
ADAMAN6, IRIDA6, LIAN6, MAI6 = "sheet:hi_adaman.png", IRIDA, LIAN, MAI
_add6(JUB, "JUBILIFE_VILLAGE", 45, 26, [
    _ev("Professor Laventon", LAVENTON, {"flag": "hi_red_sky", "lines": [
        "Laventon: You felt that blast too? Look up - the whole sky has gone red!",
        "Laventon: The rift's grown bigger, not smaller. Something's pouring out of it. The Commander wants you - now."]},
        [W + "rank:6", "not:hi_red_sky"]),
    _say("Professor Laventon", "Laventon: Banished? That's... I'm so sorry, my friend. We'll set this right.",
         _look=LAVENTON, condition=["hi_banished", "not:hi_reinstated"]),
])
_more(_r["hall_3f"], "Commander Kamado", [
    _ev("Commander Kamado", KAMADO, {"flag": "hi_banished", "lines": [
        "Kamado: Kleavor was struck by the rift's lightning the night you fell from it. That's no coincidence.",
        "Kamado: You came from the rift, like that lightning. Calming the Nobles only won you the trust you needed.",
        "Irida: That's not fair! Nothing they've done says so.",
        "Adaman: A kid can't make the sky change colour, Commander.",
        "Kamado: Then prove it. Until the sky is as it was, you are no longer one of the Galaxy Team.",
        "Kamado: You are banished from Jubilife Village. Be grateful I let you walk out."]},
        ["hi_red_sky", "not:hi_banished"]),
    _say("Commander Kamado", "Kamado: Out. Until you can explain the sky.", _look=KAMADO,
         condition=["hi_banished", "not:hi_reinstated"]),
], "hi_red_sky")
_more(_r["hall_1f"], "Cyllene", [
    _say("Cyllene", "Cyllene: The Commander wants you upstairs. Immediately.", _look=CYLLENE,
         condition=["hi_red_sky", "not:hi_banished"]),
    _go("Cyllene", CYLLENE, "ASPIRATION_HILL", 58, 61, [
        "Cyllene: I admitted you to the Galaxy Team. So I'll see you out myself.",
        "Cyllene: The clans owe you. Find their wardens. And do not die - that's an order.",
        "Cyllene: You can't choose how people see you. Only whether you hold to what you are."],
        ["hi_banished", "not:hi_escorted"], flag="hi_escorted"),
    _say("Cyllene", "Cyllene: You shouldn't be in here. ...Be careful out there.", _look=CYLLENE,
         condition=["hi_escorted", "not:hi_red_chain"]),
], "hi_red_sky")
_more(_GA, "Warden Lian", [
    _ev("Warden Lian", LIAN, {"flag": "hi_lian6", "lines": [
        "Lian: You... The whole Pearl Clan's in a panic over that sky. I can't take you in - it'd put Lady Irida in a"
        " terrible spot.", "Lian: Try Mai of the Diamond Clan. She's at the Worn Bridge, by Obsidian Falls."]},
        ["hi_escorted", "not:hi_lian6"]),
], "hi_escorted")
_OF = FIELD_MAPS["OBSIDIAN_FALLS"]
_add6(_OF, "OBSIDIAN_FALLS", 19, 21, [
    _ev("Warden Mai", MAI, {"flag": "hi_mai6", "lines": [
        "Mai: I heard. Adaman told me. ...I'm sorry. If the Diamond Clan hid you, the Galaxy Team could turn on us.",
        "Mai: You'll find a way. Just... not with me."]}, ["hi_lian6", "not:hi_mai6"]),
])
_add6(_OF, "OBSIDIAN_FALLS", 22, 21, [
    _go("Volo", VOLO, "ANCIENT_RETREAT", *AR_LAND, [
        "Volo: There you are! The Ginkgo Guild doesn't abandon its best customers.",
        "Volo: I know a hideaway no one else does. Follow me!"], ["hi_mai6", "not:hi_retreat"], flag="hi_retreat"),
])

# ---- the Ancient Retreat: Cogita, then Adaman or Irida
_add6(AR, "ANCIENT_RETREAT", 41, 26, [
    _ev("Cogita", COGITA, {"flag": "hi_cogita_duty", "lines": [
        "Cogita: Volo. Again. ...And this is the one who calmed the Nobles? Then my duty is finally at hand.",
        "Cogita: The rift is a door to other worlds. In one of them dwells almighty Sinnoh - the one the Diamond Clan calls"
        " time and the Pearl Clan calls space. Both are true; one doesn't exist without the other.",
        "Cogita: At each of the three great lakes lives a being of the mind. Pass their trials, and their gifts will make"
        " the Red Chain - the thing that binds the world together.",
        "Cogita: That's the tale as it was handed to me. Whether it's true... you'll find out."]},
        ["hi_retreat", "not:hi_cogita_duty"]),
    _say("Cogita", "Cogita: The lakes: Verity, Valor, Acuity. Their caverns open to whoever the tale is about.",
         _look=COGITA, condition=["hi_cogita_duty", "not:hi_red_chain"]),
])
_CHOOSE = ["hi_cogita_duty", "not:hi_ally_adaman", "not:hi_ally_irida"]
_add6(AR, "ANCIENT_RETREAT", 44, 25, [
    _ev("Adaman", ADAMAN6, {"flag": "hi_ally_adaman", "lines": [
        "Adaman: We can't be seen helping you - but one of us can slip away. Pick me, and the Diamond Clan's god of time"
        " goes with you.", "Irida: Then I'll stay and keep an eye on the Commander. Good luck."]}, _CHOOSE),
    _say("Adaman", "Adaman: Which lake first? Just tell me when you're ready.", _look=ADAMAN6,
         condition=["hi_ally_adaman", "not:hi_red_chain"]),
])
_add6(AR, "ANCIENT_RETREAT", 45, 24, [
    _ev("Irida", IRIDA6, {"flag": "hi_ally_irida", "lines": [
        "Irida: Only one of us can come without the Commander noticing. Choose me, and the Pearl Clan's god of space is with"
        " you.", "Adaman: Fine, fine. I'll watch Kamado. Look after each other."]}, _CHOOSE),
    _say("Irida", "Irida: Which lake first? I'll meet you there.", _look=IRIDA6,
         condition=["hi_ally_irida", "not:hi_red_chain"]),
])
_ALLY = ["hi_cogita_duty", "not:hi_red_chain"]
_LANDS = {"VERITY_CAVERN": "Lake Verity", "VALOR_CAVERN": "Lake Valor", "ACUITY_CAVERN": "Lake Acuity"}
_opts = []
for _cv, (_maps, _lake) in LAKES.items():
    _d = next(d for d in GEO[_lake]["doors"] if d.get("to") == _cv)
    _la = _maps[_lake]["art"]   # (the nearest open tile to the door on the map as built - its cut way in front; the file's
    _lx, _ly = min(((abs(x - _d["x"]) + abs(y - _d["y"]), x, y) for y, r in enumerate(_la) for x, c in enumerate(r)   # spot
                    if c in OPEN))[1:]                                                                                 # was rock)
    _opts.append({"text": _LANDS[_cv], "to": _key(_lake), "land_floor": [0, _lx, _ly]})
# (Volo by the way out: one Volo and the engine's pick-list - on a field map a list at one spot isn't a menu, only the first
#  whose condition holds shows, so the old three always went to Lake Verity; the hisui main session, 12-03)
_add6(AR, "ANCIENT_RETREAT", 47, 27, _ev("Volo", VOLO, {"lines": ["Volo: Which lake shall it be? I know the way to all three."],
                                                        "travel_choices": _opts, "ask": "WHICH LAKE?",
                                                        "cancel": ["Volo: Whenever you're ready, then!"]}, _ALLY))

# ---- the lake trials (missions 14-16)
GUARD = {"VERITY_CAVERN": ("Mesprit", 481, "hi_goodra_beaten", "hi_mesprit_plume", {"MESPRIT_PLUME": 1}, [
             "Mesprit: ...You came. Share your feelings with me - your joy, and your sorrow.",
             "Mesprit: Yes. I felt them. Take my plume.", "{player_name} received Mesprit's Plume!"]),
         "VALOR_CAVERN": ("Azelf", 482, "hi_overqwil_beaten", "hi_azelf_fang", {"AZELF_FANG": 1}, [
             "Azelf: Strike me, if you can. ...Missed. Will you give up?", "You keep throwing. Again. And again.",
             "Azelf: ...Such will. Very well - it hits! Take my fang.", "{player_name} received Azelf's Fang!"]),
         "ACUITY_CAVERN": ("Uxie", 480, "hi_zoroark_beaten", "hi_uxie_claw", {"UXIE_CLAW": 1}, [])}
for _cv, (_name, _sid, _beaten, _flag, _gift, _lines) in GUARD.items():
    _c = LATE_MAPS[_cv]
    _c["boss_spot"] = list(_far(_c, _cv))   # (its alpha: hisui_areas BOSSES)
    _bx, _by = _c["boss_spot"]
    _ally = [_say("Adaman", "Adaman: Something strong's in there. Careful.", _look=ADAMAN6, condition=["hi_ally_adaman", "not:" + _flag]),
             _say("Irida", "Irida: Something's waiting inside. Be careful.", _look=IRIDA6, condition=["hi_ally_irida", "not:" + _flag])]
    _add6(_c, _cv, 21, 56, _ally)
    if _lines:
        _add6(_c, _cv, _bx, _by - 2, _ev(_name, "mon:%d" % _sid, {"flag": _flag, "gift_item": _gift, "lines": _lines},
                                         [_beaten, "not:" + _flag]))
    _back = _go("Volo", VOLO, "ANCIENT_RETREAT", *AR_LAND, [
        "Volo: You did it! Let's tell Mistress Cogita."], [_flag, "not:hi_red_chain"])
    _add6(_c, _cv, 23, 58, _back)
# Uxie's riddle (PLA's own): how many eyes - Combee, Zubat, Unown, Magneton, Dusclops - "one by one, yet all at once"
_cv = "ACUITY_CAVERN"
_bx, _by = LATE_MAPS[_cv]["boss_spot"]
_add6(LATE_MAPS[_cv], _cv, _bx, _by - 2, [
    _ev("Uxie", "mon:480", {"quiz": [{
        "q": "Uxie: Combee, Zubat, Unown, Magneton, Dusclops. How many eyes has each - one by one, yet all at once?",
        "options": ["60131", "50131", "60213", "61031"], "right": 0}],   # (by its place in the list, as the quiz checks it - "60131" could never be right; 12-03)
        "must_be_right": True, "quiz_flag": "hi_uxie_answer",
        "wrong": ["Uxie: No. Count again - each one, in order."],
        "after": ["Uxie: Six, zero, one, three, one. ...Correct."]}, ["hi_zoroark_beaten", "not:hi_uxie_answer"]),
    _ev("Uxie", "mon:480", {"flag": "hi_uxie_claw", "gift_item": {"UXIE_CLAW": 1}, "lines": [
        "Uxie: Knowledge, shown. Take my claw.", "{player_name} received Uxie's Claw!"]},
        ["hi_uxie_answer", "not:hi_uxie_claw"]),
])

# ---- the Red Chain (the Shrouded Ruins, Diamond Settlement), back to Jubilife
_THREE = ["hi_mesprit_plume", "hi_azelf_fang", "hi_uxie_claw"]
_add6(AR, "ANCIENT_RETREAT", 40, 28, _go("Cogita", COGITA, "DIAMOND_SETTLEMENT", *_open_near("DIAMOND_SETTLEMENT", 94, 75), [
    "Cogita: The plume, the fang and the claw. Then the tale is true. The Shrouded Ruins - come."],
    _THREE + ["not:hi_red_chain"]))
_add6(MIRE_MAPS["DIAMOND_SETTLEMENT"], "DIAMOND_SETTLEMENT", 94, 73, [
    _ev("Cogita", COGITA, {"flag": "hi_red_chain", "gift_item": {"RED_CHAIN": 1}, "lines": [
        "Mesprit, Azelf and Uxie appear around you. Their gifts glow... and twist together into a chain of red light.",
        "{player_name} received the Red Chain!",
        "Cogita: My family carried that tale for generations. ...It's done. I can rest.",
        "Volo: News from the Guild: Commander Kamado is climbing Mount Coronet himself. Hurry to Jubilife!"]},
        _THREE + ["not:hi_red_chain"]),
    _go("Volo", VOLO, "HISUI_JUBILIFE", 76, 28, ["Volo: To Jubilife - before the Commander does something rash!"],
        ["hi_red_chain", "not:hi_reinstated"]),
])
_more(_r["hall_1f"], "Cyllene", [
    _ev("Cyllene", CYLLENE, {"flag": "hi_reinstated", "lines": [
        "Cyllene: You didn't die. Good - orders are orders.",
        "Cyllene: The Red Chain? ...The Commander went to the Temple of Sinnoh without knowing it exists.",
        "Cyllene: New orders: you're back in the Galaxy Team at your old rank. Take the chain to the summit, by the Summit"
        " Camp and the Stone Portal - and come back alive."]}, ["hi_red_chain", "not:hi_reinstated"]),
    _say("Cyllene", "Cyllene: The summit. The Stone Portal is above the Summit Camp.", _look=CYLLENE,
         condition=["hi_reinstated", "not:hi_credits"]),
], "hi_red_chain")

# ---- mission 17: atop Mount Coronet
_add6(_MV, "MOONVIEW_ARENA", 73, 79, [
    _ev("Volo", VOLO, {"flag": "hi_volo_summit", "gift_item": {"MAX_POTION": 3}, "lines": [
        "Volo: Back in the Galaxy Team! Congratulations - have these Max Potions.",
        "Volo: Both clan leaders went up ahead. I'll set up shop near the top."]}, ["hi_reinstated", "not:hi_volo_summit"]),
])
_add6(HIGH_MAPS["CELESTICA_RUINS"], "CELESTICA_RUINS", 19, 15, _say(
    "Security Corps", "Guard: Guarding the Stone Portal... what's the point any more? Go on through.", _look=GUARD_M,
    condition=["hi_reinstated", "not:hi_credits"]))
_add6(PORTAL, "STONE_PORTAL", 8, 37, [
    _ev("Beni", BENI, {"flag": "hi_beni_battled", "heal": True, "lines": [
        "Beni: I'd rather be at the Wallflower. But the Commander's right hand has a job: no one gets past.",
        "(A puff of smoke - Beni's in a ninja's garb!) Beni: Show me what you've got!"],
        "battle": {"name": "Beni", "class": "GALAXY_TEAM", "sprite": "sd_beni_ninja.png", "team": [429, 903, 282, 475],
                   "levels": [59, 59, 60, 60], "rewards": {"balls": 5}, "dialogue": {"player_won": [
                       "Beni: Hm. You'll do. Kamado only wants Hisui safe - save him from himself, if it comes to it."]}}},
        ["hi_reinstated", "not:hi_beni_battled"]),
])
_add6(SUMMIT, "TEMPLE_OF_SINNOH", 21, 48, [
    _say("Adaman", "Adaman: The Commander won't let us near. If anyone can talk sense into him, it's you.", _look=ADAMAN6,
         condition=["hi_beni_battled", "not:hi_kamado_battled"]),
])
_add6(SUMMIT, "TEMPLE_OF_SINNOH", 22, 48, [
    _say("Irida", "Irida: You brought the Red Chain? Then you're the only one who can stop this.", _look=IRIDA6,
         condition=["hi_beni_battled", "not:hi_kamado_battled"]),
])
_add6(SUMMIT, "TEMPLE_OF_SINNOH", 25, 62, {"text": "Volo's Shop", "action": "SHOP", "_look": VOLO})
_add6(SUMMIT, "TEMPLE_OF_SINNOH", 21, 43, [
    _ev("Commander Kamado", KAMADO, {"flag": "hi_kamado_battled", "heal": True, "lines": [
        "Kamado: A red chain from a children's tale. You expect me to stake Hisui on that?",
        "Kamado: Then show me your strength. Beat me, and I'll believe you."],
        "battle": {"name": "Commander Kamado", "class": "GALAXY_TEAM", "sprite": "kamado.png", "team": [2050, 76, 36, 143],
                   "levels": [61, 61, 61, 62], "rewards": {"balls": 5}, "dialogue": {"player_won": [
                       "Kamado: ...I was wrong about you. I have no right to ask - but please. Whatever waits past the"
                       " rift, face it. For everyone in Hisui."]}}},
        ["hi_beni_battled", "not:hi_kamado_battled"]),
    _go("Commander Kamado", KAMADO, "TEMPLE_STAIRWAY", *FOOT_LAND, ["Kamado: The temple. We'll be right behind you."],
        ["hi_kamado_battled", "not:hi_credits"]),
])
STAIR_TOP["boss_spot"] = list(_open_near("TEMPLE_STAIRWAY_TOP", 32, 96))   # (the plaza at the top: Dialga or Palkia)
SKY["boss_spot"] = list(_ALTAR)                                               # (the altar: the Origin Forme)
_px, _py = STAIR_TOP["boss_spot"]
_voice = {"hi_ally_adaman": ("Adaman", "Dialga", "Palkia"), "hi_ally_irida": ("Irida", "Palkia", "Dialga")}
_plaza = []
for _ally_f, (_who, _n1, _n2) in _voice.items():
    _plaza += [
        _ev("Commander Kamado", KAMADO, {"flag": "hi_ultra_balls", "gift_item": {"ULTRA_BALL": 10}, "lines": [
            "%s: (in a voice not their own) You who hold the Red Chain... catch me. For the battle to come." % _who,
            "Kamado: Take these Ultra Balls. Whatever comes through the rift - catch it.",
            "{player_name} received 10 Ultra Balls!",
            "The rift tears open above the plaza - %s steps through! The Red Chain wraps it... and it breaks free!" % _n1]},
            ["hi_kamado_battled", _ally_f, "not:hi_ultra_balls"]),
        _say("Commander Kamado", "Kamado: There - %s! Weaken it and catch it!" % _n1, _look=KAMADO,
             condition=["hi_ultra_balls", _ally_f, "not:hi_legend1"]),
        _go("Commander Kamado", KAMADO, "MOONVIEW_ARENA", 71, 83, [
            "%s: (the voice again) Space-time is torn. The frenzied one comes to fight." % _who,
            "The rift roars - and %s bursts out of it, raging!" % _n2,
            "Kamado: Everyone - back to the Summit Camp! Now!"], ["hi_legend1", _ally_f, "not:hi_m18"], flag="hi_m18"),
    ]
_add6(STAIR_TOP, "TEMPLE_STAIRWAY_TOP", _px, _py + 3, _plaza)
_add6(STAIR_TOP, "TEMPLE_STAIRWAY_TOP", _px - 3, _py + 4, _go(
    "The Temple of Sinnoh", "sheet:hi_security_m.png", "TEMPLE_OF_SINNOH_SKY", *SKY_LAND,
    ["The temple's great doors stand open. Something waits inside..."], ["hi_origin_ball", "not:hi_credits"]))
_ax, _ay = _ALTAR
_add6(SKY, "TEMPLE_OF_SINNOH_SKY", _ax, _ay + 3, [
    _say("Commander Kamado", "Kamado: It's waiting at the altar. Your legend is with you - go.", _look=KAMADO,
         condition=["hi_origin_ball", "not:hi_origin_calmed"]),
] + [   # (the Origin Ball catches it - yours, Lv. 65; Hisui session 12-02)
    _ev("Commander Kamado", KAMADO, {"flag": "hi_credits", "gift_pokemon": _sid, "gift_level": 65, "lines": [
        "The Origin Ball flies true - %s is caught! The sky turns blue again, and the rift closes." % _nm,
        "Kamado: ...It's over. (He wipes his eyes.) Tonight Jubilife holds the greatest festival Hisui has ever seen -"
        " the Galaxy Team, the Diamond Clan, the Pearl Clan. All of us.", "You look back at the temple one last time..."]},
        ["hi_origin_calmed", _ally_f, "not:hi_credits"])
    for _ally_f, _sid, _nm in (("hi_ally_adaman", 484, "Palkia"), ("hi_ally_irida", 483, "Dialga"))
] + [
    # (the festival: the credits are Hisui's title, beat_hisui_champion - its Hall of Fame, with no call from Mom (Hisui
    #  has none of its own), then down to Prelude Beach, where the rift you fell through waits: Agreed 12-01, the portal)
    _ev("Commander Kamado", KAMADO, {"scene": "hall_of_fame", "flag": "beat_hisui_champion", "call": False,
                                     "travel": "PRELUDE_BEACH", "land": [None, 76, 30], "lines": [
        "(Jubilife's festival lasts all night. Lanterns, songs, and every clan together.)",
        "(At dawn, something pulls you back toward the beach where it all began...)"]},
        ["hi_credits", "not:beat_hisui_champion"]),
])

# ---- the banishment (world:hisui_story:banished - hi_banished and not hi_reinstated): Jubilife shut to you
ASP.setdefault("barred", []).append({"tiles": [[0, y] for y in range(28, 33)], "look": "unseen",
                                     "until": {"condition": ["not:world:hisui_story:banished"]},
                                     "lines": ["Guard: Sorry. The Commander's orders - you're not to set foot in the village."]})
for _m in MAPS.values():   # (every camp's "Back to Jubilife": not while you're banished)
    for _o in _m.get("people", []):
        for _c in (_o if isinstance(_o, list) else [_o]):
            if isinstance(_c, dict) and _c.get("text") == "Back to Jubilife":
                _c["condition"] = list(_c.get("condition") or []) + ["not:world:hisui_story:banished"]

# ---- mission 18: the counterpart
_add6(_MV, "MOONVIEW_ARENA", 70, 84, [
    _ev("Professor Laventon", LAVENTON, {"flag": "hi_ore_task", "lines": [
        "Kamado: I owe the clans an apology. And you most of all. I'm sorry.",
        "Laventon: The rift's energy sent the Nobles into frenzies, and now this second legend. The voice said: the Red"
        " Chain, a vessel of human make - a Poke Ball! - and a stone of creation's beginning.",
        "Laventon: Your Plates! An ore of the same stuff... Origin Ore, let's call it. Lian was looking into it for Volo.",
        "Lian: The Primeval Grotto, on Celestica Trail. Meet me there."]}, ["hi_m18", "not:hi_ore_task"]),
    _go("Professor Laventon", LAVENTON, "HISUI_JUBILIFE", 76, 28, [
        "Laventon: Origin Ore! Back to the village - your senior can craft the rest."], ["hi_origin_ore", "not:hi_origin_ball"]),
])
_CT = HIGH_MAPS["CELESTICA_TRAIL"]
_add6(_CT, "CELESTICA_TRAIL", 45, 12, [
    _ev("Charm", CHARM, {"flag": "hi_charm6_battled", "heal": True, "lines": [
        "Coin: Those ore deposits are ours!", "Adaman and Irida square off against Coin and Clover...",
        "Charm: Which leaves you with me, survey kid."],
        "battle": {"name": "Charm", "class": "BANDIT", "sprite": "charm.png", "team": [112, 94], "levels": [61, 62],
                   "rewards": {"balls": 3}, "dialogue": {"player_won": ["Charm: Not again! Sisters - smoke!"]}}},
        ["hi_ore_task", "not:hi_charm6_battled"]),
    _ev("Warden Lian", LIAN, {"flag": "hi_origin_ore", "gift_item": {"ORIGIN_ORE": 1}, "lines": [
        "Lian: Sliggoo, dig gently... there! Origin Ore.", "{player_name} received the Origin Ore!"]},
        ["hi_charm6_battled", "not:hi_origin_ore"]),
])
_more(_r["hall_1f"], "Cyllene", [
    _ev("Cyllene", CYLLENE, {"flag": "hi_origin_ball", "gift_item": {"ORIGIN_BALL": 1, "TIME_BALM": 10, "SPACE_BALM": 10},
                             "lines": [
        "Your senior works the chain's pieces, the Origin Ore and a plain Poke Ball together...",
        "Laventon: The Origin Ball! One of a kind - made for that one Pokemon.",
        "Cyllene: And balms for the fight, from Calaba's recipes. Go.",
        "{player_name} received the Origin Ball, 10 Time Balms and 10 Space Balms!"]}, ["hi_origin_ore", "not:hi_origin_ball"]),
], "hi_origin_ore")   # ("The summit..." stays till the ore is found)
# (G11, 12-15: past the sixth star - the story's last - Cyllene promotes on research points alone, at the game's own
#  thresholds; every entry Complete and Arceus's too: her Shiny Charm. src/world/hisui_research.py)
_more(_r["hall_1f"], "Cyllene", [
    _ev("Cyllene", CYLLENE, {"world": "hisui_research", "promote": True, "lines": []}, ["world:hisui_research:promote"]),
    _ev("Cyllene", CYLLENE, {"world": "hisui_research", "shiny_charm": True, "lines": []},
        ["world:hisui_research:shiny_charm"]),
], "world:hisui_research:promote")
_add6(JUB, "JUBILIFE_VILLAGE", 74, 30, _say(
    "Cogita", "Cogita: Take the legend you caught with you. Time and space must stand together against it.", _look=COGITA,
    condition=["hi_origin_ball", "not:hi_credits"]))
for _k, _m in LATE_MAPS.items():
    _m["split"] = True
    MAPS[_key(_k)] = _m
for _m in MAPS.values():
    _m["art"] = ["".join(r) for r in _m["art"]]


# ================================================================================================ batch 7: the post-game
# (hisui-2, 12-02, the split agreed with the Hisui session: this block only.) After the credits (beat_hisui_champion), PLA's
# missions 20-27, in our words: Volo's lead - an alpha Vespiquen in Grueling Grove and the Stone Plate; Cogita's five
# plates: the lake trio caught (the Draco Plate), Heatran in the Lava Dome Sanctum (Iron), Cresselia at Moonview (Dread),
# Regigigas behind Snowpoint's Plate Door (Blank), Kamado's rematch at Prelude Beach (Fist); Cogita's Pixie Plate, Volo at
# the Sacred Plaza, then Volo's betrayal at the temple, Giratina twice (Spooky Plate); the Hisui Pokedex done, the Azure
# Flute, Arceus. And Turnback Cave's Giratina, and the Forces of Nature where the file's spawners stand (Tornadus,
# Thundurus, Landorus; Enamorus once the three are caught). Levels: the game's own tables (the legends Lv. 70; the
# story's alpha Vespiquen isn't in them: 60), teams its trainer files (trdata_trainer09_02 Kamado, 10_01 Volo).
# Places opened here (shut till now): the Lava Dome Sanctum off Firespit Island, Turnback Cave off Spring Path, the
# Snowpoint Temple's B1 / B2 behind the Plate Door. Heatran's fire barrier (Jordan 12-02): four fires to put out with mud
# first - in the batch 9 block. Arceus is a Noble battle (Azure Balms,
# noble.BALMS), then gives itself to you.
POST = "beat_hisui_champion"
DEX_DONE = W + "dex_complete"   # (the Hisui Pokedex caught: asked of the Hisui session 12-02)
LATE7 = {}
PLATES5 = ["hi_draco_plate", "hi_iron_plate", "hi_dread_plate", "hi_blank_plate", "hi_fist_plate"]

# ---- the places
LAVA = _base("LAVA_DOME_SANCTUM")
LAVA["theme"] = "cave"
_wire("LAVA_DOME_SANCTUM", LAVA, {"FIRESPIT_ISLAND": 1})
_wire("FIRESPIT_ISLAND", COAST_MAPS["FIRESPIT_ISLAND"], {"LAVA_DOME_SANCTUM": 1})
KEYS.update({"TURNBACK_CAVE": "HISUI_TURNBACK_CAVE"})   # (Sinnoh has a TURNBACK_CAVE too)
TURN = _base("TURNBACK_CAVE")
TURN["theme"] = "cave"
_wire("TURNBACK_CAVE", TURN, {"SPRING_PATH": 1})
_wire("SPRING_PATH", COAST_MAPS["SPRING_PATH"], {"TURNBACK_CAVE": 1})
TB1, TB2 = _base("SNOWPOINT_TEMPLE_B1"), _base("SNOWPOINT_TEMPLE_B2")
for _m in (TB1, TB2):
    _m["theme"] = "cave"
_wire("SNOWPOINT_TEMPLE_B1", TB1, {"SNOWPOINT_TEMPLE_1F": 1, "SNOWPOINT_TEMPLE_B2": 1})
_wire("SNOWPOINT_TEMPLE_B2", TB2, {"SNOWPOINT_TEMPLE_B1": 1})
_T1 = ICE_MAPS["SNOWPOINT_TEMPLE_1F"]
_wire("SNOWPOINT_TEMPLE_1F", _T1, {"SNOWPOINT_TEMPLE_B1": 1})
_pd = next(d for d in GEO["SNOWPOINT_TEMPLE_1F"]["doors"] if d["id"] == "PLATE_DOOR")
_T1.setdefault("barred", []).append({"tiles": [[_pd["x"], _pd["y"]]], "until": {"condition": ["hi_plate_door"]},
                                     "lines": ["A great stone door, carved with the shapes of plates. It won't budge."]})
LATE7.update({"LAVA_DOME_SANCTUM": LAVA, "TURNBACK_CAVE": TURN, "SNOWPOINT_TEMPLE_B1": TB1, "SNOWPOINT_TEMPLE_B2": TB2})
for _k, _m in (("LAVA_DOME_SANCTUM", LAVA), ("TURNBACK_CAVE", TURN), ("SNOWPOINT_TEMPLE_B2", TB2)):
    _m["boss_spot"] = list(_far(_m, _k))   # (hisui_areas BOSSES: Heatran, Giratina, Regigigas)


def _plate(m, key, x, y, who, look, flag, item, cond, lines):
    """Someone who hands you a plate once its legend is caught or beaten."""
    _add6(m, key, x, y, _ev(who, look, {"flag": flag, "gift_item": {item: 1}, "lines": list(lines)}, cond))


# ---- mission 20: the researcher of myths
_add6(_DH, "DEERTRACK_HEIGHTS", 20, 118, [
    _ev("Volo", VOLO, {"flag": "hi_volo_lead", "lines": [
        "Volo: Back from the festival? I've been studying old carvings - a tale of someone who works with Pokemon to gather"
        " the pieces of an all-encompassing god... Arceus.",
        "Volo: Your Plates have carvings on their backs! Let's gather them all, together. First: Grueling Grove, to the"
        " north-east. Something strong lives there."]}, [POST, "not:hi_volo_lead"]),
])
_GG = FIELD_MAPS["GRUELING_GROVE"]
_GG["boss_spot"] = list(_reach_near(_GG, 75, 39))
_plate(_GG, "GRUELING_GROVE", 77, 41, "Volo", VOLO, "hi_stone_plate", "STONE_PLATE", ["hi_vespiquen_beaten", "not:hi_stone_plate"], [
    "Volo: Look - it was guarding this! The Stone Plate. Let's show Mistress Cogita.", "{player_name} received the Stone Plate!"])
_add6(_GG, "GRUELING_GROVE", 79, 41, _go("Volo", VOLO, "ANCIENT_RETREAT", *AR_LAND, ["Volo: To the Ancient Retreat!"],
                                         ["hi_stone_plate", "not:hi_plate_tasks"]))
_add6(AR, "ANCIENT_RETREAT", 39, 27, [
    _ev("Cogita", COGITA, {"flag": "hi_plate_tasks", "lines": [
        "Cogita: A plate. The old tales speak of more: one the lakes' three beings keep, one in the fire mountain, one with"
        " the moon's own Pokemon, one behind a sealed door in the snow, and one... a man by the sea has it.",
        "Volo: Five! I'll dig through my notes. You go and find them."]}, ["hi_stone_plate", "not:hi_plate_tasks"]),
    _ev("Cogita", COGITA, {"flag": "hi_pixie_plate", "gift_item": {"PIXIE_PLATE": 1}, "lines": [
        "Cogita: All five? ...Then have this one too. I've been using it to chop vegetables. The Pixie Plate.",
        "Volo: Statues of Dialga and Palkia stand at the Sacred Plaza. Meet me there.", "{player_name} received the Pixie Plate!"]},
        PLATES5 + ["not:hi_pixie_plate"]),
])
_add6(AR, "ANCIENT_RETREAT", 49, 28, _go("Back to Jubilife", GUARD_M, "HISUI_JUBILIFE", 76, 28, [
    "Guard: Heading back to the village?"], [POST, "not:world:hisui_story:banished"]))   # (the Retreat's way out, after the credits)

# ---- mission 21: the plate of the lakes
_add6(JUB, "JUBILIFE_VILLAGE", 75, 31, [
    _ev("Commander Kamado", KAMADO, {"flag": "hi_kamado_msg", "lines": [
        "Kamado: A message from Cogita: you're gathering plates for Volo. I have one too. Meet me at Prelude Beach when"
        " you're ready."]}, ["hi_plate_tasks", "not:hi_kamado_msg"]),
])
_TRIO = ["hi_mesprit_caught", "hi_azelf_caught", "hi_uxie_caught"]
for _cv in LAKES:
    _plate(LATE_MAPS[_cv], _cv, 23, 60, "Volo", VOLO, "hi_draco_plate", "DRACO_PLATE", _TRIO + ["not:hi_draco_plate"], [
        "Volo: All three beings of the lakes! And look what they left - the Draco Plate.", "{player_name} received the Draco Plate!"])

# ---- mission 22: the plate of Firespit Island
_add6(COAST_MAPS["GINKGO_LANDING"], "GINKGO_LANDING", 43, 58, [
    _ev("Warden Palina", PALINA, {"flag": "hi_heatran_task", "lines": [
        "Palina: Something's wrong on Firespit Island again - the dome by Molten Arena is roaring.",
        "Irida: Iscan's already there. Go on - we'll follow."]}, ["hi_plate_tasks", "not:hi_heatran_task"]),
])
_plate(LAVA, "LAVA_DOME_SANCTUM", 18, 9, "Warden Iscan", ISCAN, "hi_iron_plate", "IRON_PLATE",
       ["hi_heatran_caught", "not:hi_iron_plate"], ["Iscan: You caught it?! ...There was a plate under it. The Iron Plate.",
                                                   "{player_name} received the Iron Plate!"])

# ---- mission 23: the plate of Moonview Arena
_add6(_MV, "MOONVIEW_ARENA", 34, 71, [
    _ev("Warden Calaba", CALABA, {"flag": "hi_cresselia_task", "lines": [
        "Calaba: You've heard? The moon's own Pokemon, Cresselia, has come down into the arena.",
        "Melli: And I want it caught! Not by me. By you. Obviously."]}, ["hi_plate_tasks", "not:hi_cresselia_task"]),
])
_plate(_MV, "MOONVIEW_ARENA", 33, 72, "Warden Calaba", CALABA, "hi_dread_plate", "DREAD_PLATE",
       ["hi_cresselia_caught", "not:hi_dread_plate"], ["Calaba: The moon's light left this behind. The Dread Plate.",
                                                      "{player_name} received the Dread Plate!"])

# ---- mission 24: the plate of Snowpoint Temple
_pdx, _pdy = _open_near("SNOWPOINT_TEMPLE_1F", _pd["x"], _pd["y"] - 2)
_add6(_T1, "SNOWPOINT_TEMPLE_1F", _pdx, _pdy, [
    _ev("Adaman", ADAMAN6, {"flag": "hi_plate_door", "lines": [
        "Adaman: This door's never opened. Sabi says nobody knows what's behind it.",
        "Your plates glow... the carvings on the door glow back. With a deep grind, the door slides open!"]},
        ["hi_plate_tasks", "not:hi_plate_door"]),
])
_plate(TB2, "SNOWPOINT_TEMPLE_B2", *_open_near("SNOWPOINT_TEMPLE_B2", 69, 140), "Warden Sabi", "sheet:hi_sabi.png",
       "hi_blank_plate", "BLANK_PLATE", ["hi_regigigas_caught", "not:hi_blank_plate"],
       ["Sabi: The titans' master, sleeping down here all this time... It left this. The Blank Plate.",
        "{player_name} received the Blank Plate!"])

# ---- mission 25: the plate of Prelude Beach
_add6(BEACH, "PRELUDE_BEACH", 72, 34, [
    _ev("Commander Kamado", KAMADO, {"flag": "hi_kamado7_battled", "heal": True, "lines": [
        "Kamado: This is where you fell from the sky. I have a plate - and I'll give it only to someone who beats me."],
        "battle": {"name": "Commander Kamado", "class": "GALAXY_TEAM", "sprite": "kamado.png", "team": [76, 36, 2050, 214, 143],
                   "levels": [65, 65, 65, 65, 66], "rewards": {"balls": 5}, "dialogue": {"player_won": [
                       "Kamado: Hmph. The sky chose well."]}}}, ["hi_kamado_msg", "not:hi_kamado7_battled"]),
    _ev("Commander Kamado", KAMADO, {"flag": "hi_fist_plate", "gift_item": {"FIST_PLATE": 1}, "lines": [
        "Kamado: As promised - the Fist Plate.", "{player_name} received the Fist Plate!"]},
        ["hi_kamado7_battled", "not:hi_fist_plate"]),
    _go("Commander Kamado", KAMADO, "ANCIENT_RETREAT", *AR_LAND, ["Kamado: Cogita will want to see that. Go."],
        ["hi_fist_plate", "not:hi_pixie_plate"]),
])

# ---- mission 26: seeking the remaining plates - Volo, Giratina
_SPL = HIGH_MAPS["SACRED_PLAZA"]
_add6(_SPL, "SACRED_PLAZA", 107, 40, [
    _ev("Volo", VOLO, {"flag": "hi_volo_plaza", "lines": [
        "Volo: Dialga's statue, Palkia's... and here, where a third once stood. Giratina's.",
        "Volo: Where would Giratina appear, I wonder? ...The Temple of Sinnoh, of course. Meet me at the top!"]},
        ["hi_pixie_plate", "not:hi_volo_plaza"]),
])
_add6(STAIR_TOP, "TEMPLE_STAIRWAY_TOP", _px - 3, _py + 5, _go(
    "The Temple of Sinnoh", "sheet:hi_security_m.png", "TEMPLE_OF_SINNOH_SKY", *SKY_LAND,
    ["The temple's great doors stand open..."], ["hi_volo_plaza"]))
_add6(SKY, "TEMPLE_OF_SINNOH_SKY", _ax + 2, _ay + 3, [
    _ev("Volo", VOLO, {"flag": "hi_volo7_battled", "heal": False, "lines": [
        "Volo: ...Seventeen plates. And I have the eighteenth. I tore the rift open, chasing Giratina, all to meet Arceus.",
        "Volo: Every plate you gathered, you gathered for me. Now hand them over!"],
        "battle": {"name": "Volo", "class": "GINKGO_GUILD", "sprite": "volo.png", "team": [442, 407, 468, 2040, 448, 445],
                   "levels": [68, 68, 68, 68, 68, 68], "rewards": {"balls": 5}, "dialogue": {"player_won": [
                       "Volo: No... Giratina! Come!"]}}}, ["hi_volo_plaza", "not:hi_volo7_battled"]),
    _ev("Volo", VOLO, {"flag": "hi_spooky_plate", "gift_item": {"SPOOKY_PLATE": 1}, "lines": [
        "Volo: ...Beaten twice over. Fine. The last plate - the Spooky Plate. Do what you like with it.",
        "{player_name} received the Spooky Plate!"]}, ["hi_giratina2", "not:hi_spooky_plate"]),
])

# ---- mission 27: the deified Pokemon
_add6(JUB, "JUBILIFE_VILLAGE", 78, 31, [
    _ev("Professor Laventon", LAVENTON, {"flag": "hi_azure_flute", "gift_item": {"AZURE_FLUTE": 1, "AZURE_BALM": 10}, "lines": [
        "Laventon: Every Pokemon of Hisui, caught! Do you know what you've done? ...Then this is yours.",
        "Laventon: A flute of the sky's own blue. Play it at the Temple of Sinnoh - and take these balms; it won't come"
        " quietly.", "{player_name} received the Azure Flute and 10 Azure Balms!"]},
        ["hi_spooky_plate", DEX_DONE, "not:hi_azure_flute"]),
])
_add6(STAIR_TOP, "TEMPLE_STAIRWAY_TOP", _px + 3, _py + 5, _go(
    "The Azure Flute", "mon:493", "TEMPLE_OF_SINNOH_SKY", *SKY_LAND,
    ["You play the Azure Flute. The temple's doors answer..."], ["hi_azure_flute", "not:hi_arceus"]))
_add6(SKY, "TEMPLE_OF_SINNOH_SKY", _ax - 2, _ay + 3, _ev("Arceus", "mon:493", {
    "flag": "hi_arceus_given", "gift_pokemon": 493, "gift_level": 75, "lines": [
        "Arceus: ...You met every life in this land. Take a part of me with you.", "{player_name} received Arceus!"]},
    ["hi_arceus", "not:hi_arceus_given"]))

# ---- the Forces of Nature (where the file's spawners stand) and Turnback Cave's Giratina: hisui_areas BOSSES
for _maps, _k, _x, _y, _sea in ((ICE_MAPS, "BONECHILL_WASTES", 33, 59, False), (COAST_MAPS, "SANDS_REACH", 41, 24, True),
                                (FIELD_MAPS, "RAMANAS_ISLAND", 11, 43, False), (MIRE_MAPS, "SCARLET_BOG", 67, 20, False)):
    _maps[_k]["boss_spot"] = list(_reach_near(_maps[_k], _x, _y, sea=_sea) if _sea else _reach_near(_maps[_k], _x, _y))

# ---- the mythicals (Jordan 12-02: "add the mythicals if they are in the game" - PLA has all four). PLA's requests in our
# (Jordan 12-02, cards: gated on our own saves - Shaymin and Darkrai once Sinnoh's Champion is beaten, Manaphy and Phione
#  once Hoenn's: the Hisui session set the conditions over the "been to Galar / Sinnoh" first build)
# words: Shaymin (request 92: Medi of the Diamond Clan, a Gracidea, Floaro Gardens - PLA asks for a Sword / Shield save:
# here, having been to Galar), Darkrai (request 93: Cael of the Pearl Clan by Laventon, Clamberclaw Cliffs at night - PLA
# asks for a Brilliant Diamond / Shining Pearl save: here, having been to Sinnoh), Manaphy and Phione (Buizel, Mantyke and
# Overqwil with you in Seaside Hollow: a Phione, then Manaphy Lv. 50; a Phione again after - PLA's three Phione at once
# and its evening hour aren't in: one Phione, any hour). Levels: Serebii's PLA pages (Shaymin's also the file's own table).
_add6(_DH, "DEERTRACK_HEIGHTS", 22, 119, [
    _ev("Medi", DIAMOND, {"flag": "hi_shaymin_task", "gift_item": {"GRACIDEA": 1}, "lines": [
        "Medi: Long ago a little flower Pokemon thanked me for watering its garden - Floaro Gardens, to the north-west.",
        "Medi: The flowers there have wilted. Take this Gracidea... maybe it will come back for you.",
        "{player_name} received a Gracidea!"]}, [POST, "beat_sinnoh_champion", "not:hi_shaymin_task"]),
    _say("Medi", "Medi: A flower Pokemon came to me once... You'd need to have seen far lands to believe me.", _look=DIAMOND,
         condition=[POST, "not:beat_sinnoh_champion"]),
    _ev("Medi", DIAMOND, {"flag": "hi_rq92_done", "gift_item": {"GRIT_ROCK": 1}, "lines": [   # (PLA's request 92 reward:
        "Medi: The gardens are blooming again... You found it, didn't you? Thank you.",       #  a Grit Rock - canon gaps G3)
        "{player_name} received a Grit Rock!"]}, ["hi_shaymin_caught", "not:hi_rq92_done"]),
])
_FG = FIELD_MAPS["FLOARO_GARDENS"]
_FG["boss_spot"] = list(_reach_near(_FG, 78, 72))   # (where the file's Shaymin spawner stands)
_add6(JUB, "JUBILIFE_VILLAGE", 80, 31, [
    _ev("Cael", PEARL, {"flag": "hi_darkrai_task", "lines": [
        "Cael: Every night the same nightmare... a shadow on Clamberclaw Cliffs. Could you look? At night - it only comes then."]},
        [POST, "beat_sinnoh_champion", "not:hi_darkrai_task"]),
])
_CC["boss_spot"] = list(_reach_near(_CC, 75, 65))
_SH = COAST_MAPS["SEASIDE_HOLLOW"]
_SH["boss_spot"] = list(_far(_SH, "SEASIDE_HOLLOW"))
_add6(_SH, "SEASIDE_HOLLOW", *_open_near("SEASIDE_HOLLOW", 20 - 2, 40 - 12), [   # (12-06: the file's spawners stand at
    # (20, 40) in the world (its origin 2, 12 off the grid), on the cave floor - no pool in the room model, IsWater off)
    # (Jordan 12-02: three Phione at once, in the evening, as PLA - a horde battle; then Manaphy at the back)
    _ev("Three Phione", "mon:489", {"world": "hisui_requests", "horde": [489, 489, 489], "level": 50, "flag": "hi_phione1",
                                    "lines": ["The song swells... three Phione appear before you!"]},
        ["beat_hoenn_champion", "party_has:418", "party_has:458", "party_has:904", "time:night", "not:hi_phione1"]),
    # (the hint after it: on a field map only the first whose condition holds shows - hisui-2 12-03)
    _say("A faint song", "A faint song echoes in the hollow... as if it's waiting for a Buizel, a Mantyke and an Overqwil.",
         condition=["beat_hoenn_champion", "not:hi_phione1"]),
])

# ================================================================================================= batch 8: Daybreak
# (Numbers in this block are the game's SCRIPT numbers (sub_NNN); the requests' shown numbers: 201-208 = #95-102,
# 258 = #103, 250 = #104, 257 = #105 (the Ultimate Balloon Race: the Hisui session's Moonview Taggart, hi_balloon_ultimate),
# 252 = #106, 256 = #107, 261-275 = #108-122.)
# (hisui-2, 12-02, the split agreed with the Hisui session: this block only.) PLA's free update, its requests 201-258 from
# the game file's own text (message/English script/sub_200-258, common/questlist_sub), in our words. After the credits:
# Mai's Munchlax leads to a pack of Zorua on Ramanas Island (201); then "massive mass outbreaks" in rainstorms, area by
# area with Mai - the Fieldlands (202), the Mirelands with Melli's Aguav Berries (203), the Coastlands with Irida and your
# senior's battle at Ginkgo Landing (204), a Zorua posing as Mai at the Secret Hollow (205), the Highlands with Sabi and
# Adaman (206), the Icelands in blizzards with Lian and Melli (207) - and the sunrise over the Fieldlands, "Daybreak"
# (208). Then: Zisu's secret weapon, Ress (250); Adaman and Irida, each against your lone Dialga / Palkia (252 / 256 -
# PLA wants their Origin Formes: the Adamant Crystal / Lustrous Globe change yours, but it isn't required); Kochika's alpha Onix in
# Oreburrow Tunnel (258). Teams: the file's trainer files (trdata_trainer13_04A senior, 21_01 Ress, 11_05 Adaman,
# 12_05 Irida). An area's outbreaks done = flag "hi_mmo_done_<area>" (set by the outbreak spots - the Hisui session's
# engine call); 3 spots each, as PLA.
# Left out / changed: PLA's crafting (questions 10 open): Mai's fake errand wants no Mushroom Cakes - the Zorua just runs;
# Gaeric only recommends Sticky Globs (PLA's words: he bought the recipe), Adaman's materials are bag items (12-14);
# PLA's Grit Rocks are Grit Rocks now (requests 88, 91, 92 - 12-14). The senior brings the
# Sinnoh starter of your starter's type (below, 12-02). The alpha Onix's level isn't in the file's tables (a scripted
# spawn): Lv. 70, the post-game's legends' level. The balloon race, the Training Grounds' formats and the Eternal Battle
# Reverie are built (12-02).
DAWN = "hi_daybreak"
MMO_AREAS = ["ha_area01", "ha_area02", "ha_area03", "ha_area04", "ha_area05"]


def _mmo(area):
    return "hi_mmo_done_" + area


def _camp_land(area):
    m, (x, y) = CAMPS[area][0], CAMPS[area][1]
    return m, x, y


_ZOR = "mon:570"   # (the Zorua posing as Mai)

# ---- 201: a new anomaly
_add6(JUB, "JUBILIFE_VILLAGE", 72, 27, [
    _ev("Warden Mai", MAI, {"flag": "hi_db_anomaly", "lines": [
        "Mai: You again! I've hardly kept up with Munchlax lately - he keeps running off in one direction.",
        "Your Arc Phone flickers at Munchlax... and marks a spot: Ramanas Island, in the Fieldlands.",
        "Mai: Something new stirring, perhaps? Would you look into it for me?"]}, [POST, "not:hi_db_anomaly"]),
    _say("Warden Mai", "Mai: Ramanas Island, in the Obsidian Fieldlands. Munchlax is sure of it.", _look=MAI,
         condition=["hi_db_anomaly", "not:hi_db_zorua_seen"]),
    _ev("Warden Mai", MAI, {"flag": "hi_db_mai_report", "lines": [
        "Mai: A pack of Zorua? On Ramanas Island? They live in the icelands - not there.",
        "Mai: ...Munchlax, is that what you wanted me to see? Hm. Tell your captain - this may be the start of something."]},
        ["hi_db_zorua_seen", "not:hi_db_mai_report"]),
    _ev("Warden Mai", MAI, {"world": "hisui_outbreaks", "aguav": True, "lines": [
        "Mai: An Aguav Berry for Munchlax? He'll tell us where today's outbreaks are."]}, ["hi_db_mmo2"]),
])
_add6(FIELD_MAPS["RAMANAS_ISLAND"], "RAMANAS_ISLAND", 20, 40, _ev(
    "A pack of Zorua", _ZOR, {"flag": "hi_db_zorua_seen", "lines": [
        "A pack of Zorua - a dozen at least - darts between the rocks... then they're gone.",
        "Better tell Mai about the Zorua."]}, ["hi_db_anomaly", "not:hi_db_zorua_seen"], no_tag=True))
_add6(_r["hall_3f"], "GALAXY_HALL_3F", 20, 12, [
    _ev("Captain Cyllene", CYLLENE, {"flag": "hi_db_orders", "lines": [
        "Cyllene: Zorua, far from home. Leftover energy from the rift, perhaps.",
        "Mai: It's worse - after you left, Munchlax pointed at place after place, and every one had an outbreak. All at once!",
        "Cyllene: Then call it a massive mass outbreak. Your new orders: investigate it. Mai will meet you at the front gate."]},
        ["hi_db_mai_report", "not:hi_db_orders"]),
])

# ---- 202-207: with Mai, area by area (the front gate -> the area's camp; 3 outbreaks; report at the camp)
_STEPS = [   # area, the flag that opens it, the flag it gives, camp words, finish words
    ("ha_area01", "hi_db_orders", "hi_db_mmo1", "Mai: Munchlax ran off into a rainstorm, and outbreaks sprang up all around"
     " him. Check three of the '?' spots on your map.", [
        "Mai: Every one of them came in pouring rain. Do Pokemon gather in a storm?",
        "Calaba: Rainstorm outbreaks? I've never heard of them. Ask at Arezu's - where people gather, news gathers."]),
    ("ha_area02", "hi_db_arezu", "hi_db_mmo2", "Melli: Hey ho! The great Melli has solved your mystery: they gather to praise"
     " ME. Here - Aguav Berries, for your adorable efforts. ...Munchlax ate five! And your map now shows what's at each"
     " spot. Three spots, please.", [
        "Mai: Done in the Mirelands too. Irida's come to help with the coast."]),
    ("ha_area03", "hi_db_mmo2", "hi_db_mmo3", "Gaeric: Rain outbreaks? Slow them down with a Sticky Glob, I say! Now, three"
     " spots - off you go.", [
        "Mai: Three more. And your senior has something to tell us - they're waiting at Ginkgo Landing."]),
    ("ha_area04", "hi_db_mai_real", "hi_db_mmo4", "Sabi: I saw it in a vision - someone running from a crowd of alphas! I got"
     " them out. Be careful, OK? Three spots.", [
        "Adaman: Thought I'd bring something useful - stuff for those Sticky Globs. Maybe this is a test from mighty Dialga...",
        "Mai: Only the icelands left."]),
    ("ha_area05", "hi_db_mmo4", "hi_db_mmo5", "Irida: Here it's not rain - it's blizzards. Lian and Melli will split the other"
     " spots; you take three.", [
        "Mai: Melli and Lian finished the last one - together, somehow. We still don't know the cause...",
        "Irida: Then come along, all of you. There's somewhere we have to be before morning!"]),
]
_GATE_MAI = []
# (canon gaps G1, 12-14: Adaman's "materials for those Sticky Glob things" are real - PLA's recipe, Bulbapedia's Crafting:
#  Spoiled Apricorn + Ball of Mud + Caster Fern; how many he gives isn't in the text: ours, enough for three)
STICKY_STUFF = {"SPOILED_APRICORN": 3, "BALL_OF_MUD": 3, "CASTER_FERN": 3}
_BRIEF = {"ha_area02": ("Warden Melli", MELLI), "ha_area03": ("Warden Gaeric", GAERIC), "ha_area04": ("Warden Sabi", SABI),
          "ha_area05": ("Irida", IRIDA)}   # (the encyclopedia, 12-02: the brief's words are theirs, so are the people)
for _area, _open, _done, _camp_words, _end in _STEPS:
    _cm, _cx, _cy = _camp_land(_area)
    _name = CAMPS[_area][3]
    _GATE_MAI.append(_go("Warden Mai", MAI, _cm, _cx, _cy, ["Mai: To %s, then. Munchlax is ready!" % _name],
                         [_open, "not:" + _done], flag=_done + "_go"))
    _cmaps = next(d for d in (FIELD_MAPS, MIRE_MAPS, COAST_MAPS, HIGH_MAPS, ICE_MAPS) if _cm in d)
    _add6(_cmaps[_cm], _cm, _cx + 2, _cy + 1, [
        _ev(*_BRIEF.get(_area, ("Warden Mai", MAI)), dict({"flag": _done + "_brief", "lines": [_camp_words]},
                                   **({"gift_item": {"AGUAV_BERRY": 10}} if _area == "ha_area02" else {})),
            [_done + "_go", "not:" + _done + "_brief"]),
        _say("Warden Mai", "Mai: Three '?' spots on your map - catch or beat what's gathered there.", _look=MAI,
             condition=[_done + "_brief", "not:" + _mmo(_area)]),
        _ev("Warden Mai", MAI, dict({"flag": _done, "lines": list(_end)}, **({"gift_item": STICKY_STUFF, "lines": list(_end[:1]) + [
            "{player_name} received the Sticky Glob materials: 3 Spoiled Apricorns, 3 Balls of Mud and 3 Caster Ferns!"]
            + list(_end[1:])} if _area == "ha_area04" else {})), [_mmo(_area), "not:" + _done]),
    ])
_add6(JUB, "JUBILIFE_VILLAGE", 74, 27, _GATE_MAI)

# 203: Arezu's rumour (by the Galaxy Hall: Hisui's hairdresser room isn't in this builder)
_add6(JUB, "JUBILIFE_VILLAGE", 66, 30, _ev("Warden Arezu", AREZU, {"flag": "hi_db_arezu", "lines": [
    "Arezu: Mistress Calaba told me! I bet the outbreaks are a Pokemon festival - like Clefairy dancing under a full moon.",
    "Arezu: Though a Diamond Clan friend swears she saw an outbreak of ALPHAS in the Crimson Mirelands...",
    "Mai: Alphas, gathering? Then the Mirelands are next."]}, ["hi_db_mmo1", "not:hi_db_arezu"]))

# 204: your senior's battle at Ginkgo Landing, and the theory (trdata_trainer13_04A/B/C, 14_04A/B/C: Jordan 12-02 - the
# senior brings the Sinnoh starter of your starter's type: Torterra for Rowlet, Infernape for Cyndaquil, Empoleon for
# Oshawott; the starter screen's flag starter_hisui; none recorded (an old save): the team without it)
_SR = []
for _st, _sin in ((722, 389), (155, 392), (501, 395), (None, None)):
    _SR += _senior(["hi_db_mmo3", "not:hi_db_senior"] + (["world:hisui_requests:starter:%d" % _st] if _st else
                                                          ["not:starter_hisui"]),
                   "{senior}: You fell from the sky, and you've solved so much... I need to know I can keep up. Battle me"
                   " - right here on the beach!",
                   event={"flag": "hi_db_senior", "heal": True,
                          "battle": {"name": "Survey Corps Senior", "class": "GALAXY_TEAM", "sprite": "akari.png",
                                     "team": [35, 122, 398] + ([_sin] if _sin else []) + [25],
                                     "levels": [61, 62, 62] + ([63] if _sin else []) + [63], "rewards": {"balls": 5},
                                     "dialogue": {"player_won": ["Senior: Still not enough... Pikachu, you feel it too,"
                                                                 " right?"]}}})
for _o, _spr in zip(_SR, ("akari.png", "rei.png") * 4):
    _o["event"]["battle"]["sprite"] = _spr
    _o["event"]["battle"]["name"] = _o["text"]
_SR += _senior(["hi_db_senior"], "{senior}: The professor and I think the outbreaks gather round traces of the rift's energy."
               " But why the rain? Keep at it!")
_add6(COAST_MAPS["GINKGO_LANDING"], "GINKGO_LANDING", 36, 60, _SR)

# 205: "Mai" at the front gate - a Zorua's trick (no Mushroom Cakes in our game: it just runs)
_add6(JUB, "JUBILIFE_VILLAGE", 70, 27, [
    _ev("Warden Mai", MAI, {"flag": "hi_db_trick_task", "lines": [
        "Mai: ...Hehe. I've heard a rumour - the key to the outbreaks. Meet me in the Secret Hollow, in the Alabaster Icelands."
        " My tricky treat strategy!"]}, ["hi_db_senior", "not:hi_db_trick_task"]),
])
_SHW = ICE_MAPS["SECRET_HOLLOW"]
_add6(_SHW, "SECRET_HOLLOW", *_far(_SHW, "SECRET_HOLLOW"), _ev("Warden Mai", MAI, {"flag": "hi_db_trick", "lines": [
    "Mai: Hehehe... you came! Now close your eyes...",
    "When you open them, a Zorua is bounding off into the dark - and \"Mai\" is gone."]},
    ["hi_db_trick_task", "not:hi_db_trick"]))
_add6(JUB, "JUBILIFE_VILLAGE", 68, 31, [
    _ev("Warden Lian", LIAN, {"flag": "hi_db_lian_gift", "gift_item": {"AGUAV_BERRY": 10, "EXP_CANDY_L": 1}, "lines": [
        "Lian: Melli came all the way to the icelands to boast about his berries. So - mine. Far better than his, naturally.",
        "Lian: Oh, and Mai's waiting for you here in the village.", "{player_name} received 10 Aguav Berries and an Exp. Candy L!"]},
        ["hi_db_trick", "not:hi_db_lian_gift"]),
])
_add6(JUB, "JUBILIFE_VILLAGE", 76, 31, _ev("Warden Mai", MAI, {"flag": "hi_db_mai_real", "lines": [
    "Mai: A tricky treat strategy? In the Secret Hollow? I never said any such thing.",
    "Mai: ...Irida had an odd errand from \"me\" too. Pokemon wearing people's faces - Zorua, surely.",
    "Mai: Never mind that: outbreaks in the Coronet Highlands now. To the front gate when you're ready."]},
    ["hi_db_lian_gift", "not:hi_db_mai_real"]))

# 208: Daybreak - the sunrise over the Fieldlands (Aspiration Hill), with Adaman, Irida and Mai
_add6(JUB, "JUBILIFE_VILLAGE", 78, 27, _go("Warden Irida", IRIDA, "ASPIRATION_HILL", 50, 40,
                                         ["Irida: Hurry - we'll miss it!"], ["hi_db_mmo5", "not:" + DAWN], flag="hi_db_dawn_go"))
_add6(ASP, "ASPIRATION_HILL", 52, 40, [
    _ev("Adaman", ADAMAN, {"flag": DAWN, "lines": [
        "Over the Obsidian Fieldlands, the sky goes from grey to gold.",
        "Irida: This land, given to us by mighty Palkia... and this moment, given by mighty Dialga. It takes both.",
        "Adaman: Hisui's changing fast. People'll live with Pokemon in ways we can't guess yet. How d'you think they'll live?",
        "Mai: Whatever comes, Munchlax and I will keep helping. Perhaps the outbreaks are a gift - for all you've changed here."]},
        ["hi_db_dawn_go", "not:" + DAWN]),
    _go("Back to Jubilife", GUARD_M, "HISUI_JUBILIFE", 76, 28, ["Guard: Back to the village?"],
        [DAWN, "not:world:hisui_story:banished"]),
])

# ---- 250: the Security Corps' secret weapon (Ress, at the front gate)
_add6(JUB, "JUBILIFE_VILLAGE", 19, 21, [
    _ev("Zisu", ZISU, {"flag": "hi_db_ress_task", "lines": [
        "Zisu: We've a secret weapon in the Security Corps - a real battle master. Fancy facing them? Front gate!"]},
        [POST, "not:hi_db_ress_task"]),
])
_add6(JUB, "JUBILIFE_VILLAGE", 79, 26, [
    _ev("Ress", GUARD_M, {"flag": "hi_db_ress", "heal": True, "lines": [
        "Zisu: Here's our ace in the hole - Ress!",
        "Ress: I'm just a guardsman, Captain. But while I guard this gate, nobody beats me!"],
        "battle": {"name": "Ress", "class": "GALAXY_TEAM", "sprite": "ress.png", "team": [399, 396, 403],
                   "levels": [62, 62, 62], "rewards": {"balls": 5}, "dialogue": {"player_won": [
                       "Ress: To be expected. My first job was keeping Bidoof out of the village... Stay safe out there."]}}},
        ["hi_db_ress_task", "not:hi_db_ress"]),
    _say("Ress", "Ress: I'll keep the gate. Everything except Bidoof.", _look=GUARD_M, condition=["hi_db_ress"]),
])

# ---- 252 / 256: Adaman and Irida against your lone Dialga / Palkia (party_only)
_add6(HIGH_MAPS["CELESTICA_RUINS"], "CELESTICA_RUINS", 22, 15, [
    _ev("Adaman", ADAMAN, {"flag": "hi_db_adaman_task", "lines": [
        "Adaman: Time changes everything but the sea. Gramps said mighty Dialga has an otherworldly form...",
        "Adaman: I want to see if my partners can stand against it. Bring mighty Dialga - alone."]},
        [DAWN, "not:hi_db_adaman_task"]),
    _say("Adaman", "Adaman: Just mighty Dialga, nothing else with you. Then we'll talk!", _look=ADAMAN,
         condition=["hi_db_adaman_task", "not:party_only:483", "not:hi_db_adaman_hope"]),
    _ev("Adaman", ADAMAN, {"flag": "hi_db_adaman_hope", "heal": True, "lines": [
        "Adaman: Mighty Dialga! Let me stand before you as leader of the Diamond Clan!"],
        "battle": {"name": "Adaman", "class": "CLAN_LEADER", "sprite": "adaman.png", "team": [470, 197, 134],
                   "levels": [65, 34, 34], "rewards": {"balls": 5}, "dialogue": {"player_won": [
                       "Adaman: Still shaking... When you battle all-out, you understand each other. My clan'll train at"
                       " Jubilife's grounds - see you there!"]}}}, ["hi_db_adaman_task", "party_only:483", "not:hi_db_adaman_hope"]),
])
_add6(_DS, "DIAMOND_SETTLEMENT", 30, 30, [
    _ev("Irida", IRIDA, {"flag": "hi_db_irida_task", "lines": [
        "Irida: I came to play my flute for the Diamond Clan. And I've learned mighty Palkia has an otherworldly form...",
        "Irida: I want to battle it - to prove our clan's belief was real. Bring mighty Palkia, alone."]},
        [DAWN, "not:hi_db_irida_task"]),
    _say("Irida", "Irida: Only mighty Palkia, please - nothing else with you.", _look=IRIDA,
         condition=["hi_db_irida_task", "not:party_only:484", "not:hi_db_irida_wish"]),
    _ev("Irida", IRIDA, {"flag": "hi_db_irida_wish", "heal": True, "lines": [
        "Irida: To step into this great wide world takes bravery!"],
        "battle": {"name": "Irida", "class": "CLAN_LEADER", "sprite": "irida.png", "team": [471, 196, 136],
                   "levels": [65, 34, 34], "rewards": {"balls": 5}, "dialogue": {"player_won": [
                       "Irida: As vast as space itself... The Pearl Clan will bring its battles to Jubilife's grounds!"]}}},
        ["hi_db_irida_task", "party_only:484", "not:hi_db_irida_wish"]),
])

# ---- 258: Kochika and the alpha Onix (hisui_areas BOSSES: OREBURROW_TUNNEL)
_KO = "sheet:hi_villager_m.png"   # (Kochika: no sheet yet - a villager stands in)
_add6(TUNNEL, "OREBURROW_TUNNEL", *_open_near("OREBURROW_TUNNEL", 10, 10), [
    _ev("Kochika", _KO, {"flag": "hi_db_onix_task", "lines": [
        "Kochika: I want to dig for good stone here, but something's raging in the tunnel - glowing red eyes. Calm it down?"]},
        [POST, "not:hi_db_onix_task"]),
    _ev("Kochika", _KO, {"flag": "hi_db_kochika", "gift_item": {"EXP_CANDY_L": 1}, "lines": [
        "Kochika: It calmed right down... Wait - were you just trying to dig a tunnel? Then we'll dig together, partner!",
        "Kochika: Take this, for helping. {player_name} received an Exp. Candy L!"]}, ["hi_db_onix_calmed", "not:hi_db_kochika"]),
])
TUNNEL["boss_spot"] = list(_far(TUNNEL, "OREBURROW_TUNNEL"))

# ---- the outbreak spots (src/world/hisui_outbreaks.py): every FSYS_NEW_OUTBREAK spot of the file, on our maps
# (town_maps/hisui_outbreaks.json, kanto_handoff/hisui_rom_tools/ploutbreaks.py); shown only on a day it has a pack.
# (The look: an Unown stand-in - PLA marks them "?" on the map; the pack itself shows when you walk up.)
OUTBREAKS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hisui_outbreaks.json"),
                           encoding="utf-8"))["areas"]
_ALLMAPS = (FIELD_MAPS, MIRE_MAPS, COAST_MAPS, HIGH_MAPS, ICE_MAPS, LATE_MAPS)
for _area, _a in OUTBREAKS.items():
    for _mk, _x, _y, _fl in _a["spots"]:
        _d = next((d for d in _ALLMAPS if _mk in d), None)
        if _d is None:
            continue
        _m = _d[_mk]
        if any(c in "".join(_m["art"]) for c in "<>^vjkqyzn" + DOOR_LETTERS):
            try:
                _x, _y = _reach_near(_m, _x, _y)
            except ValueError:   # (reached only by water: an island)
                _x, _y = _reach_near(_m, _x, _y, sea=True)
        _add(_m, _mk, _x, _y, _ev("Massive mass outbreak", "mon:201", {"world": "hisui_outbreaks", "spot": _fl,
                                                                     "at": [_x, _y]},
                                  ["world:hisui_outbreaks:spot:" + _fl], no_tag=True))

# ---- the Training Grounds after Daybreak (src/world/hisui_training.py): Kamado asks you there; Ingo's Path of Tenacity /
# Path of Solitude; two Security Corps boards for Ingo's regular battles (PLA's list); Gared's fifteen (requests 261-275)
_TGO = ["hi_db_training"]
_add6(JUB, "JUBILIFE_VILLAGE", 24, 19, _ev("Commander Kamado", KAMADO, {"flag": "hi_db_training", "lines": [
    "Kamado: I once thought Pokemon were terrifying. You helped me see otherwise - and now some in this village enjoy"
    " battling with them.", "Kamado: I've had Ingo lay out new kinds of battle at the Training Grounds. Ask him about them."]},
    [DAWN, "not:hi_db_training"]))
_add6(JUB, "JUBILIFE_VILLAGE", 21, 16, [
    _ev("Path of Tenacity: " + _cn, INGO, {"world": "hisui_training", "tenacity": _ck, "lines": []},
        _TGO + ["world:hisui_training:clan:" + _ck])
    for _ck, _cn in (("galaxy", "Galaxy Team"), ("diamond", "Diamond Clan"), ("pearl", "Pearl Clan"))] + [
    _ev("Path of Solitude", INGO, {"world": "hisui_training", "solitude": True, "lines": []}, _TGO),
])
_REG = [("bren", "Bren"), ("wenton", "Wenton"), ("zisu", "Zisu"), ("senior", "Your senior"), ("kamado", "Kamado"),
        ("beni", "Beni"), ("ingo", "Ingo"), ("ingo2", "Ingo - tougher"), ("mai", "Mai"), ("sabi", "Sabi"), ("ress", "Ress"),
        ("ingo3", "Ingo - with alphas")]
for _i, (_x, _y) in enumerate(((17, 16), (25, 16))):
    _add6(JUB, "JUBILIFE_VILLAGE", _x, _y, [
        _ev("Battle " + _nm, GUARD_M if _i == 0 else GUARD_F, {"world": "hisui_training", "regular": _rk, "lines": []}, _TGO)
        for _rk, _nm in _REG[_i * 6:_i * 6 + 6]])
_add6(JUB, "JUBILIFE_VILLAGE", 23, 22, _ev("Gared", GUARD_M, {"world": "hisui_training", "gared": True, "lines": [
    "Gared: Have you tried Ingo's Path of Solitude? Here's my challenge: win it with Bidoof, Wormadam, Kleavor, Bastiodon,"
    " Wurmple, Rotom, Magikarp, Lilligant, Eevee, Kricketot, Abra, Roselia, Sneasel, Blissey and Roserade!"]}, _TGO))

# ---- the Eternal Battle Reverie (src/world/hisui_reverie.py): after Daybreak, your bed at night; Arceus's trial in the
# room while a Reverie is on (three challenges, two wishes, leave)
_QR = _r["quarters"]
_REV = "world:hisui_reverie:"
_add(_QR, "YOUR_QUARTERS", 4, 4, _ev("Your bed", "mon:493", {
    "world": "hisui_reverie", "enter": True, "lines": ["You can hear a voice calling to you... You answer the call."]},
    [DAWN, "time:night", _REV + "open"], no_tag=True))
_add(_QR, "YOUR_QUARTERS", 4, 12, [
    _ev(_t, "mon:493", dict({"world": "hisui_reverie", "lines": []}, **_e), [_REV + "in_run"])
    for _t, _e in (("Hear the challenges", {"hear": True}), ("First challenge", {"pick": 0}),
                   ("Second challenge", {"pick": 1}), ("Third challenge", {"pick": 2}),
                   ("Make a wish", {"wish": "menu"}),   # (PLA's wishes, their costs rising: G9 12-15)
                   ("Leave the Reverie", {"leave": True}))])

# ============================================================================================ batch 9: requests
# (hisui-2, 12-02, the split agreed with the Hisui session: this block only.) PLA's side requests the earlier batches
# didn't take, from the game file's own text (common/questlist_sub, script/sub_NNN). Things to find on the maps
# (src/world/hisui_collect.py; spots from kanto_handoff/hisui_rom_tools/plcollect.py -> town_maps/hisui_collect.json):
# - request #22 (the game's script sub_033), Vessa's wisps: she meets you in Jubilife at night (from three stars) and gives the Odd Keystone; 107 wisps
#   on the maps (the file's MKRG_ID_001-107; one Coastlands wisp off our cut maps sits at the nearest edge); her prizes
#   every 20; then the Shrouded Ruins (the file's MKRG_ID_LAST spot) at night: the last wisp, and Spiritomb.
# - the Unown search (no request number in the game; Laventon's script sub_029): the file's 28 spots (UNNN_ID_001-028 = A-Z, !, ?), each meets its Unown once; Laventon's prize
#   for all 28. (Looks: a Litwick stands in for a wisp's flame; the Unown show as themselves.)
COLLECT = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hisui_collect.json"), encoding="utf-8"))
_COL = "world:hisui_collect:"
_MAPS9 = dict(JUBILIFE_VILLAGE=JUB, PRELUDE_BEACH=BEACH)


def _map9(mk):
    if mk in _MAPS9:
        return _MAPS9[mk]
    return next((d[mk] for d in _ALLMAPS if mk in d), None)


def _at9(opt, x, y):
    for o in (opt if isinstance(opt, list) else [opt]):
        if isinstance(o, dict) and isinstance(o.get("event"), dict) and "at" in o["event"]:
            o["event"]["at"] = [x, y]


def _spot9(mk, x, y, opt):
    m = _map9(mk)
    if m is None:
        return None
    if any(c in "".join(m["art"]) for c in "<>^vjkqyzn" + DOOR_LETTERS):
        try:
            x, y = _reach_near(m, x, y)
        except ValueError:
            x, y = _reach_near(m, x, y, sea=True)
    _at9(opt, x, y)
    try:
        _add(m, mk, x, y, opt)
    except TypeError:   # (no land at all - Lunker's Lair, a sea map. A land Pokemon never stands on the water (Jordan
        a = m["art"]    #  12-06): on the rock islet the spot sits on, at its water's edge - a little shelf of open ground
        H, W = len(a), len(a[0])   # there, met from the water riding Basculegion)

        def _wet(xx, yy):
            return any(0 <= yy + v < H and 0 <= xx + u < W and a[yy + v][xx + u] == "o"
                       for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        best = min(((abs(xx - x) + abs(yy - y), xx, yy) for yy, r in enumerate(a) for xx, c in enumerate(r)
                    if c == "c" and _wet(xx, yy)), default=None)
        if best is None:
            print("  (batch 9: no tile for a spot on %s at %d,%d)" % (mk, x, y))
            return None
        x, y = best[1], best[2]
        for u, v in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            if 0 <= y + v < H and 0 <= x + u < W and a[y + v][x + u] == "c":
                _set(m, x + u, y + v, ".")
        _at9(opt, x, y)
        _add(m, mk, x, y, opt, snap=False)
    return x, y


for _mk, _x, _y, _id in COLLECT["wisps"]:
    if _id == "MKRG_ID_LAST":
        _spot9(_mk, _x, _y, [
            _ev("Vessa", "sheet:hi_vessa.png", {"world": "hisui_collect", "seal": True, "lines": [
                "Vessa: You came! Let's get started, shall we?"]}, ["hi_wisps_all", "time:night", "not:hi_wisps_sealed"]),
            _ev("A strange presence", "mon:442", {"world": "hisui_collect", "spiritomb": True, "at": []},
                ["hi_wisps_sealed", "not:hi_spiritomb_met"], no_tag=True),
        ])
        continue
    _n = int(_id.rsplit("_", 1)[1])
    _spot9(_mk, _x, _y, _ev("A wisp", "mon:607", {"world": "hisui_collect", "wisp": _n, "lines": []},
                            [_COL + "wisp:%d" % _n], no_tag=True))
for _mk, _x, _y, _id, _letter in COLLECT["unown"]:
    _spot9(_mk, _x, _y, _ev("Unown", "mon:201", {"world": "hisui_collect", "unown": _letter, "at": []},
                            [_COL + "unown:" + _letter], no_tag=True))
_add6(JUB, "JUBILIFE_VILLAGE", 52, 33, [
    _ev("Vessa", "sheet:hi_vessa.png", {"flag": "hi_odd_keystone", "gift_item": {"ODD_KEYSTONE": 1}, "lines": [
        "Vessa: I've been waiting for you... I'm Vessa. Something terrible's happened: long ago a being that brought"
        " calamity was sealed away - and the seal's come undone.",
        "Vessa: Its wisps scattered all over Hisui. A hundred and seven! With this Odd Keystone you can see them. Gather"
        " them all for me? I'll give you rewards as you go!", "{player_name} received the Odd Keystone!"]},
        [W + "rank:3", "time:night", "not:hi_odd_keystone"]),
    _ev("Vessa", "sheet:hi_vessa.png", {"world": "hisui_collect", "vessa": True, "lines": []},
        ["hi_odd_keystone", "time:night", "not:hi_wisps_sealed"]),
])
_add6(JUB, "JUBILIFE_VILLAGE", 77, 33, [
    _ev("Professor Laventon", LAVENTON, {"flag": "hi_unown_prize", "gift_item": {"EXP_CANDY_L": 5}, "lines": [
        "Laventon: All twenty-eight shapes of Unown! The carvings at the Solaceon Ruins were them all along.",
        "Laventon: Splendid research - take these. {player_name} received 5 Exp. Candy L!"]},
        [_COL + "unown_all", "not:hi_unown_prize"]),
])


# ---- the side requests (the game's shown numbers; flags hi_rq<n>_task / hi_rq<n>_done; src/world/hisui_requests.py)
# From the file's text (script/sub_NNN; the inventory: side-session notes hisui_requests_1_94.md), in our words. Each
# request opens at the star rank its area opens (Fieldlands 1, Mirelands 2, Coastlands 3, Highlands 4, Icelands 5).
# Rewards: the text's where it names one; otherwise ours (a Star Piece; an Exp. Candy L for a finished Pokedex entry; a
# Nugget after a battle). "Pokedex entry finished" = that species caught (our Pokedex has no research tasks). Levels of
# the request battles aren't in the text: ours, by area (Fieldlands 15 .. Icelands 55). Sizes (#4), where caught (#57),
# alphas, the Burmy / Shellos cloaks and seas (#45, #73), #62's Pokemon (Turtwig, Jordan) and #26's target practice are
# all built (12-02, hisui-2's engine pieces). Requests feeding the Hisui session's systems set the flags it reads: hi_store_wares_1-4 (#23,
# #43, #61, #71), hi_clothier_open (#24), hi_hairdresser_open (#59), hi_farm_1-3 (#27, #42, #60); crafted goods are
# bought from its shops (MUSHROOM_CAKE, BEAN_CAKE, GRAIN_CAKE, HONEY_CAKE...: see "the requests on the shop goods").
_RQW = "world:hisui_requests:"
_LV = {1: 15, 2: 25, 3: 35, 4: 45, 5: 55}


def _jfree(hx, hy):
    """A free spot in Jubilife near (hx, hy): open all round, nobody within three tiles."""
    a = JUB["art"]
    best = None
    for y in range(2, len(a) - 2):
        for x in range(2, len(a[0]) - 2):
            if a[y][x] not in OPEN or any(a[y + dy][x + dx] not in OPEN for dy in (-1, 0, 1) for dx in (-1, 0, 1)):
                continue
            if any(a[yy][xx] == "N" for yy in range(max(0, y - 3), min(len(a), y + 4))
                   for xx in range(max(0, x - 3), min(len(a[0]), x + 4))):
                continue
            d = abs(x - hx) + abs(y - hy)
            if best is None or d < best[0]:
                best = (d, x, y)
    return best[1], best[2]


def _put(mk, x, y, opts):
    if mk == "J":
        x, y = _jfree(x, y)
        _add(JUB, "JUBILIFE_VILLAGE", x, y, opts)
        return x, y
    return _spot9(mk, x, y, opts)


def _rq(n, who, look, where, rank, ask, need, done, gift=None, give=None, take=None, battle=None, spots=(), cond=(),
        wait=None, thanks=None, flag_also=None, extra=None):
    """One request: its giver at `where` (map key, x, y; "J" = Jubilife, a free spot near x, y), asked once its rank is
    reached; done once `need` holds (a give, a take, a battle first if any); `spots`: places of its own on the maps
    (map key, x, y, look, text, event) - each sets its own flag."""
    t, d = "hi_rq%d_task" % n, "hi_rq%d_done" % n
    opts = [_ev(who, look, {"flag": t, "lines": list(ask)}, [W + "rank:%d" % rank] + list(cond) + ["not:" + t])]
    need = list(need)
    if battle:
        bw = "hi_rq%d_won" % n
        opts.append(_ev(who, look, {"flag": bw, "heal": True, "lines": [], "battle": dict(battle, rewards={"balls": 3})},
                        [t] + need + ["not:" + bw]))
        need = need + [bw]
    if give:
        ev = {"world": "hisui_requests", "give": give, "flag": d, "gift": dict(gift or {}), "lines": list(done)}
    elif take:
        ev = {"world": "hisui_requests", "take": dict(take), "flag": d, "gift": dict(gift or {}), "lines": list(done)}
    else:
        ev = {"flag": d, "lines": list(done)}
        if gift:
            ev["gift_item"] = dict(gift)
    if flag_also:
        ev["also_flags"] = list(flag_also)
    ev.update(extra or {})
    opts.append(_ev(who, look, ev, [t] + need + ["not:" + d]))
    if wait and len(need) == 1:
        opts.append(_say(who, wait, _look=look, condition=[t, "not:" + d, "not:" + need[0]]))
    opts.append(_say(who, thanks or "%s: Thanks again for your help!" % who.split(" (")[0], _look=look, condition=[d]))
    _put(where[0], where[1], where[2], opts)
    for mk, x, y, look2, text, ev2, cond2 in spots:
        _put(mk, x, y, _ev(text, look2, ev2, [t] + list(cond2), no_tag=True))


def _show(n, who, look, where, rank, sid, ask, done, gift=None, **kw):
    _rq(n, who, look, where, rank, ask, ["party_has:%d" % sid], done, gift=gift or {"STAR_PIECE": 1},
        wait="%s: Have you found it yet?" % who, **kw)


def _dex(n, who, look, where, rank, sid, name, **kw):
    _rq(n, who, look, where, rank, ["%s: I'd love to know everything about %s. Could you catch one and finish its"
                                    " Pokedex entry?" % (who, name)],
        [W + "caught:%d" % sid], ["%s: So that's %s! Thank you." % (who, name)], gift={"EXP_CANDY_L": 1},
        wait="%s: Have you caught a %s yet?" % (who, name), **kw)


def _givemon(n, who, look, where, rank, sid, name, ask, done, gift=None, **kw):
    _rq(n, who, look, where, rank, ask, ["party_has:%d" % sid], done, gift=gift or {"STAR_PIECE": 1}, give=sid,
        wait="%s: Bring me a %s, please!" % (who, name), **kw)


def _meet(sid, level, flag, shiny=False):
    return {"world": "hisui_requests", "meet": sid, "level": level, "flag": flag, "at": [], "shiny": shiny}


V_M, V_F = "sheet:hi_villager_m.png", "sheet:hi_villager_f.png"
# -- Jubilife and the Obsidian Fieldlands (rank 1)
_givemon(1, "Beauregard", GUARD_M, ("J", 40, 30), 1, 265, "Wurmple",
         ["Beauregard: They say Wurmple evolve into two different things. I want to raise one myself - catch me a Wurmple?"],
         ["Beauregard: A Wurmple! Let's see what it becomes."])
_show(2, "Marli", V_F, ("J", 46, 34), 1, 396, ["Marli: A Starly's the cutest thing in the Fieldlands. Show me one?"],
      ["Marli: Look at it! Thank you!"])
_show(3, "Toshi", V_M, ("J", 52, 36), 1, 403, ["Toshi: I've forgotten what a Shinx's ears look like... could you show me one?"],
      ["Toshi: Those ears! Now I remember."])
_rq(4, "Dorian", GUARD_M, ("J", 58, 30), 1, ["Dorian: My Buizel's tiny. Bring me a bigger one - bigger than most - and I'll"
                                                " trade you something good for it."],
    [_RQW + "size_over:418:155"], ["Dorian: Now that's a Buizel!"], gift={"STAR_PIECE": 1}, give=418,
    extra={"min_size": 155}, wait="Dorian: A big Buizel, please - an L or bigger!")   # (Jordan 12-02: SV's sizes - over M)
_rq(5, "Sho", V_M, ("J", 34, 40), 1, ["Sho: Awesome people carry loads of Poke Balls. Can you give me five?"],
    [_RQW + "item:POKE_BALLS:5"], ["Sho: Five Poke Balls! I'm awesome now."], gift={"GRIT_DUST": 3},   # (PLA's: Grit Dust x3)
    take={"POKE_BALLS": 5}, wait="Sho: Five Poke Balls, please!")
_rq(7, "Miki", GUARD_F, ("J", 70, 34), 1, ["Miki: A boy named Taki went to Prelude Beach to play with a Drifloon and isn't"
                                            " back. Could you look - after dark?"],
    ["hi_rq7_found"], ["Miki: The Drifloon wouldn't let him go? ...Well, he's home now. Thank you!"], gift={"STAR_PIECE": 1},
    spots=[("PRELUDE_BEACH", 40, 30, "mon:425", "Taki and a Drifloon",
            {"flag": "hi_rq7_found", "lines": ["Taki: My Drifloon friend won't let go of me! ...Oh, it's letting go now. I'll head home."]},
            ["time:night"])])
_rq(8, "Tsumugi", GUARD_F, ("J", 62, 38), 1, ["Tsumugi: Wild Bidoof keep sneaking into the village. With a Bidoof of your own"
                                               " you could find them - three of them!"],
    ["hi_rq8_a", "hi_rq8_b", "hi_rq8_c"], ["Tsumugi: All three! The village is safe from Bidoof... for now."],
    gift={"STAR_PIECE": 1},
    spots=[("J", hx, hy, "mon:399", "A Bidoof", {"flag": f, "lines": ["Your Bidoof sniffs it out - a pest Bidoof! It scurries"
                                                                       " out of the village."]}, ["party_has:399"])
           for hx, hy, f in ((20, 40, "hi_rq8_a"), (45, 55, "hi_rq8_b"), (70, 50, "hi_rq8_c"))])
_show(9, "Clarissa", GUARD_F, ("J", 26, 34), 1, 41, ["Clarissa: Do Zubat really have no eyes? Catch one and show me."],
      ["Clarissa: ...No eyes at all. Fascinating!"])
_show(10, "Beauregard", GUARD_M, ("J", 40, 34), 1, 266, ["Beauregard: Mine became a Cascoon! Is there another kind? Show me a"
                                                         " Silcoon."], ["Beauregard: A Silcoon! So they DO split."],
      cond=["hi_rq1_done"])
_dex(11, "Yeo", V_M, ("J", 30, 26), 1, 401, "Kricketot")
_givemon(12, "Radisa", V_F, ("J", 50, 44), 1, 74, "Geodude",
         ["Radisa: I need a good pickling stone - a Geodude from Deertrack Heights would do nicely."],
         ["Radisa: Perfect weight! My pickles will be the best."])
_rq(13, "Bjorn", V_M, ("J", 28, 50), 1, ["Bjorn: Berry trees would help the farm. Can you spare three Cheri Berries?"],
    [_RQW + "item:CHERI_BERRY:3"], ["Bjorn: Three Cheri Berries! A tip, then: Pokemon love shaking trees."],
    take={"CHERI_BERRY": 3}, gift={"STAR_PIECE": 1}, wait="Bjorn: Three Cheri Berries, please!")
_rq(14, "Andra", V_F, ("J", 56, 50), 1, ["Andra: Five Oran Berries would help me so much."],
    [_RQW + "item:ORAN_BERRY:5"], ["Andra: Five! Thank you!"], take={"ORAN_BERRY": 5}, gift={"STAR_PIECE": 1},
    wait="Andra: Five Oran Berries, please!")
_rq(16, "Sanqua", "sheet:hi_villager_m.png", ("J", 64, 22), 1,
    ["Sanqua: Something knocks around my quarters at midnight... Come by at night and look?"], ["hi_rq16_found"],
    ["Sanqua: A Pichu I once helped? It came back to thank me!"], gift={"STAR_PIECE": 1},
    spots=[("J", 66, 20, "mon:172", "A little shadow", {"flag": "hi_rq16_found", "lines": [
        "It's a Pichu! It squeaks happily - it must know Sanqua."]}, ["time:night"])])
_dex(17, "Kichi", V_M, ("J", 24, 48), 1, 421, "Cherrim")
_rq(19, "Yota", V_M, ("J", 48, 24), 1, ["Yota: I saw a Ponyta on the Horseshoe Plains that looked all wrong! Find it for me?"],
    ["hi_rq19_met"], ["Yota: You found it! A Ponyta like no other."], gift={"STAR_PIECE": 1},
    spots=[("HORSESHOE_PLAINS", 60, 40, "mon:77", "A peculiar Ponyta", _meet(77, 15, "hi_rq19_met", shiny=True), [])])
_rq(20, "Paira", V_F, ("J", 36, 22), 1, ["Paira: A red will-o'-the-wisp on Windswept Run, at night! Catch it to show Waka"
                                          " I'm not lying!"],
    ["hi_rq20_met", "party_has:390"], ["Paira: A Chimchar's tail! Waka will have to believe me now."], gift={"STAR_PIECE": 1},
    spots=[("WINDSWEPT_RUN", 40, 40, "mon:390", "A red glow", _meet(390, 15, "hi_rq20_met"), ["time:night"])])
_rq(21, "Andra", V_F, ("J", 56, 54), 1, ["Andra: A Mr. Mime keeps lurking in the back alley. Sneak up on it?"],
    ["hi_rq21_found"], ["Andra: It's been tidying the alley all this time? How sweet."], gift={"STAR_PIECE": 1},
    cond=["hi_rq14_done"],
    spots=[("J", 12, 52, "mon:122", "Mr. Mime", {"flag": "hi_rq21_found", "lines": [
        "The Mr. Mime startles... then mimes sweeping the alley clean. It's been helping all along."]}, [])])
_rq(28, "Belamy", V_M, ("J", 54, 26), 1, ["Belamy: Let me see how close you are to your lead Pokemon. Come back once you're"
                                           " the best of friends!"],
    ["lead_friend:200"], ["Belamy: Inseparable! What a bond."], gift={"SOOTHE_BELL": 1},
    wait="Belamy: Not yet the best of friends - keep at it!")
_givemon(33, "Morel", V_M, ("J", 32, 44), 2, 47, "Parasect",
         ["Morel: A massive mushroom! A Parasect's would do - bring me one?"],
         ["Morel: ...It's still attached. Never mind! Thank you."])
_givemon(34, "Pesselle", "sheet:hi_pesselle.png", ("J", 42, 48), 2, 453, "Croagunk",
         ["Pesselle: Croagunk's poison makes good medicine. Could you bring one from the Mirelands?"],
         ["Pesselle: Wonderful - the Medical Corps thanks you."])
_rq(35, "Ren", GUARD_M, ("J", 22, 22), 2, ["Ren: Think a lone Pachirisu can beat my Ursaring? Bring one - just the one."],
    ["party_only:417"], ["Ren: Beaten by a Pachirisu! I've a lot to learn."], gift={"NUGGET": 1},
    battle={"name": "Ren", "class": "GALAXY_TEAM", "sprite": "security.png", "team": [217], "levels": [25]})
_dex(39, "Ceci", V_F, ("J", 38, 52), 1, 129, "Magikarp")
_dex(30, "Berra", V_F, ("J", 32, 56), 2, 315, "Roselia")
# #26 target practice (Jordan 12-02; src/minigames/target_practice.py): the practice field on Aspiration Hill, by the camp
_rq(26, "Practice field host", GUARD_M, ("ASPIRATION_HILL", 50, 56), 1, ["Host: Fancy your aim? Score 10,000 at target"
                                                                         " practice and I'll call you big-league material!"],
    ["hi_target_won"], ["Host: Ten thousand! The big leagues are calling."], gift={"STAR_PIECE": 1})
_add6(ASP, "ASPIRATION_HILL", 52, 56, _ev("Target practice", GUARD_M, {"minigame": "target_practice", "prize_flag": "hi_target_won",
                                                                      "prize": {"EXP_CANDY_M": 1},
                                                                      "lines": ["Host: Hit the target with the answer!"]},
                                          [W + "rank:1"]))
# #18 a Pokeshi Doll (Jordan 12-02: the item, the Poke Doll's icon): Anvin carves one for a Tiny Mushroom's paint
_rq(18, "Anvin", ANVIN, ("J", 33, 30), 1, ["Anvin: I want to carve Pokeshi Dolls - little wooden Pokemon. Bring me a Tiny"
                                           " Mushroom for the paint and the first one's yours!"],
    [_RQW + "item:TINY_MUSHROOM:1"], ["Anvin: Here - your very own Pokeshi Doll!"], take={"TINY_MUSHROOM": 1},
    gift={"POKESHI_DOLL": 1}, wait="Anvin: A Tiny Mushroom, for the paint!")
# The close-out's species gaps (12-02): space-time distortions at the file's wormhole spots (src/world/hisui_distortions.py:
# some days, one spot per area; drawn by src/world/hisui_distortion_fx.py - the dome, motes and sparks, 12-03) and Cherubi where the file's spawner stands in
# The Heartwood (once a day - PLA's tree Pokemon have no tree data in our dumps).
for _area, _dd in COLLECT.get("distortions", {}).items():
    for _n, (_mk, _x, _y) in enumerate(_dd["spots"]):
        _spot9(_mk, _x, _y, _ev("A space-time distortion", "none", {"world": "hisui_distortions", "spot": [_area, _n],
                                                                           "at": [], "lines": []},
                                ["world:hisui_distortions:spot:%s:%d" % (_area, _n)], no_tag=True))
for _mk, _x, _y, _lo, _hi in COLLECT.get("cherubi", []):
    _spot9(_mk, _x, _y, _ev("A sweet-smelling tree", "mon:420", dict(_meet(420, _lo, "hi_tree_cherubi"), daily=True,
                                                                     lines=["A Cherubi drops out of the tree!"]),
                            ["world:hisui_requests:fresh:hi_tree_cherubi"], no_tag=True))
# Heatran's fire barrier (Jordan 12-02, PLA's mission 22): four fires ring Heatran in the Lava Dome Sanctum - mud from the
# cave floor puts each out (PLA: Mud Balls thrown); all four out -> hi_heatran_doused, and Heatran can be fought
# (hisui_areas LAVA_DOME_SANCTUM's condition).
_hx, _hy = LAVA["boss_spot"]
for _i, (_dx, _dy) in enumerate(((-3, 0), (3, 0), (0, -3), (0, 3)), 1):
    try:
        _fx, _fy = _reach_near(LAVA, _hx + _dx, _hy + _dy)
    except ValueError:
        _fx, _fy = _open_near("LAVA_DOME_SANCTUM", _hx + _dx, _hy + _dy)
    _add(LAVA, "LAVA_DOME_SANCTUM", _fx, _fy, _ev("A wall of fire", "mon:126", {
        "world": "hisui_requests", "douse": _i, "of": 4, "prefix": "hi_fire_", "done": "hi_heatran_doused", "lines": []},
        ["hi_heatran_task", "not:hi_fire_%d" % _i], no_tag=True))
_show(62, "Dagero", V_M, ("J", 36, 38), 3, 387, ["Dagero: My river photo has a Pokemon with a pair of leaves on its head."
                                                 " Find it and show me?"],
      ["Dagero: A Turtwig! That's the one."], cond=["hi_rq44_done"])   # (Jordan 12-02: it's Turtwig)
# -- the requests on the Hisui session's shop goods (12-02: crafted goods are bought - items.py FIELD, Jubilife and every
# camp; its keys). PLA's gathered materials (Hearty Grains, Pop Pods, Crunchy Salt, Sand Radishes, Springy Mushrooms...)
# aren't items in our game: each asks for the cake made from them instead (our pick). #18 (the Pokeshi Doll), #26
# (target practice) and #62 (Turtwig) are built (12-02).
_rq(6, "Morel", V_M, ("J", 32, 40), 1, ["Morel: I've a cake idea - mushrooms! Bring me one Tiny Mushroom to try."],
    [_RQW + "item:TINY_MUSHROOM:1"], ["Morel: It works! Here - Mushroom Cakes for you. Pokemon love them."],
    take={"TINY_MUSHROOM": 1}, gift={"MUSHROOM_CAKE": 3}, wait="Morel: One Tiny Mushroom, please!")
for _n, _rank, _cake, _wares, _say1, _cond in (
        (23, 1, "GRAIN_CAKE", "hi_store_wares_1", "Tao Hua won't sell to Choy - unless someone brings him three Grain Cakes,"
                                                   " from the Mirelands' Hearty Grains.", []),
        (43, 3, "BEAN_CAKE", "hi_store_wares_2", "More wares? Tao Hua wants three Bean Cakes this time.", ["hi_rq23_done"]),
        (61, 4, "HONEY_CAKE", "hi_store_wares_3", "Tao Hua again! Three Honey Cakes, he says.", ["hi_rq43_done"]),
        (71, 5, "MUSHROOM_CAKE", "hi_store_wares_4", "One last time: three Mushroom Cakes for Tao Hua.", ["hi_rq61_done"])):
    _rq(_n, "Choy", "sheet:hi_choy.png", ("J", 38, 30), _rank, ["Choy: " + _say1],
        [_RQW + "item:%s:3" % _cake], ["Tao Hua: Fine, fine - I'll send Choy new goods. (Choy's shop has new wares!)"],
        take={_cake: 3}, gift={"STAR_PIECE": 1}, flag_also=[_wares], cond=_cond,
        wait="Choy: Three %s for Tao Hua, please!" % _cake.replace("_", " ").title())
_rq(48, "Floaro", GUARD_M, ("J", 54, 40), 2, ["Floaro: Canala's Eevee won't come near me. Something tasty might help - two"
                                              " Grain Cakes and a Honey Cake?"],
    [_RQW + "item:GRAIN_CAKE:2", _RQW + "item:HONEY_CAKE:1"], ["Floaro: The Eevee ate right out of my hand!"],
    take={"GRAIN_CAKE": 2, "HONEY_CAKE": 1}, gift={"STAR_PIECE": 1})
_rq(52, "Floaro", GUARD_M, ("J", 54, 44), 2, ["Floaro: Canala's Eevee is missing! Find it - and a Bean Cake might coax it home."],
    ["hi_rq52_found"], ["Floaro: It evolved into an Umbreon?! Take a stone, for your trouble."],
    gift={"FIRE_STONE": 1, "WATER_STONE": 1, "THUNDER_STONE": 1}, cond=["hi_rq48_done"],
    spots=[("J", 14, 30, "mon:197", "An Umbreon", {"world": "hisui_requests", "take": {"BEAN_CAKE": 1}, "flag": "hi_rq52_found",
                                                    "gift": {}, "lines": ["The Umbreon nibbles the Bean Cake... it's Canala's"
                                                                          " Eevee, evolved! It trots home."]},
            ["time:night", _RQW + "item:BEAN_CAKE:1"])])
_rq(54, "Bonn", V_M, ("J", 60, 34), 2, ["Bonn: I'm working on a swap snack. A Mushroom Cake and a Bean Cake, to start?"],
    [_RQW + "item:MUSHROOM_CAKE:1", _RQW + "item:BEAN_CAKE:1"], ["Bonn: Delicious! The swap snack's done - thank you."],
    take={"MUSHROOM_CAKE": 1, "BEAN_CAKE": 1}, gift={"STAR_PIECE": 1})
_rq(55, "Maris", V_F, ("J", 66, 48), 3, ["Maris: A Piplup's too hungry to move, out on the beach. A Bean Cake would save it!"],
    ["hi_rq55_fed"], ["Maris: It's waddling again! Thank you."], gift={"STAR_PIECE": 1},
    spots=[("GINKGO_LANDING", 50, 60, "mon:393", "A hungry Piplup", {"world": "hisui_requests", "take": {"BEAN_CAKE": 1},
                                                                     "flag": "hi_rq55_fed", "gift": {},
                                                                     "lines": ["The Piplup gobbles the Bean Cake!"]},
            [_RQW + "item:BEAN_CAKE:1"])])
_rq(80, "Radisa", V_F, ("J", 50, 40), 5, ["Radisa: The perfect pickle needs something special - two Grain Cakes and two Bean"
                                          " Cakes, crumbled in!"],
    [_RQW + "item:GRAIN_CAKE:2", _RQW + "item:BEAN_CAKE:2"], ["Radisa: Perfect! My pickles have never been better."],
    take={"GRAIN_CAKE": 2, "BEAN_CAKE": 2}, gift={"STAR_PIECE": 1}, cond=["hi_rq12_done"])

_rq(73, "Leif", V_M, ("J", 64, 56), 4, ["Leif: Duna, Tarush and I can't agree what a real Burmy looks like. Show us one in a"
                                         " Plant Cloak and one in a Sandy Cloak - both with you!"],
    [_RQW + "form:412:normal", _RQW + "form:412:sandy", W + "caught:412"],
    ["Leif: So every cloak is a real Burmy! Argument over."], gift={"EXP_CANDY_L": 1})   # (Jordan 12-02: Plant and Sandy, both with you)
_show(41, "Asabei", V_F, ("J", 44, 20), 2, 431, ["Asabei: There's a Bidoof-sized Pokemon with a curly tail. Show me one!"],
      ["Asabei: A Glameow! That tail is so elegant."])
_show(50, "Netta", GUARD_F, ("J", 60, 44), 3, 456, ["Netta: A Pokemon with two tail fins swims off the coast. Show me?"],
      ["Netta: A Finneon - two tails indeed!"])
_dex(53, "Radisa", V_F, ("J", 50, 48), 3, 224, "Octillery")
_dex(56, "Bosley", GUARD_M, ("J", 66, 42), 1, 67, "Machoke")
_rq(57, "Almous", V_M, ("J", 20, 30), 4, ["Almous: Honey tastes of where the Combee lives! Bring me three - one caught in"
                                             " Grueling Grove, one on Aipom Hill, one on Ramanas Island."],
    [_RQW + "caught_in:415:GRUELING_GROVE", _RQW + "caught_in:415:AIPOM_HILL", _RQW + "caught_in:415:RAMANAS_ISLAND"],
    ["Almous: Three Combee, three kinds of honey. Thank you!"], gift={"STAR_PIECE": 1})   # (Jordan 12-02: where caught)
_dex(64, "Ward", V_M, ("J", 72, 46), 1, 92, "Gastly")
_rq(72, "Pesselle", "sheet:hi_pesselle.png", ("J", 42, 52), 2,
    ["Pesselle: An easy errand: twenty Oran Berries for the Medical Corps!"],
    [_RQW + "item:ORAN_BERRY:20"], ["Pesselle: Twenty! You really did it."], take={"ORAN_BERRY": 20},
    gift={"NUGGET": 1}, wait="Pesselle: Twenty Oran Berries, please!")
_rq(85, "Ida", V_F, ("J", 68, 54), 1, ["Ida: The Chimecho under my eaves needs a new home. Help me find one?"],
    ["hi_rq85_d"], ["Ida: Next door suits it - I can still hear it ring. Thank you!"], gift={"STAR_PIECE": 1},
    spots=[("J", hx, hy, "mon:358", text, {"flag": f, "lines": [line]}, c)
           for hx, hy, text, f, line, c in (
               (26, 52, "The farmhouse", "hi_rq85_a", "Chimecho rings once... and drifts away. Not here.", []),
               (76, 40, "The beach hut", "hi_rq85_b", "Too salty, it seems. Chimecho drifts on.", ["hi_rq85_a"]),
               (18, 18, "The Training Grounds", "hi_rq85_c", "Too noisy! Chimecho flees.", ["hi_rq85_b"]),
               (70, 52, "The house next door", "hi_rq85_d", "Chimecho settles under the eaves and rings softly.", ["hi_rq85_c"]))])
_rq(88, "Lucario's trainer", GUARD_M, ("J", 24, 20), 5, ["Trainer: My Lucario reads auras. It wants to battle you."],
    [], ["Trainer: Steely! Come back for a rematch any time."], gift={"GRIT_ROCK": 1},   # (PLA's request 88: a Grit Rock)
    battle={"name": "Lucario's trainer", "class": "GALAXY_TEAM", "sprite": "security.png", "team": [448], "levels": [55]})
# -- the Crimson Mirelands (rank 2)
_rq(29, "Anise", V_F, ("J", 46, 40), 2, ["Anise: Bitter leaves make good medicine - from a three-leaved Pokemon in the"
                                           " Mirelands. Bring me one?"],
    ["party_has:548"], ["Anise: A Petilil! Its leaves are just right."], gift={"STAR_PIECE": 1}, give=548,
    wait="Anise: A three-leaved Pokemon, from the Mirelands!")
_rq(31, "Camp builder", GUARD_M, ("SCARLET_BOG", 60, 40), 2, ["Builder: Stunky keep stinking out the camp site. Drive"
                                                                " them off?"],
    ["hi_rq31_met"], ["Builder: Fresh air at last! The Bogbound Camp's yours to use."], gift={"STAR_PIECE": 1},
    spots=[("SCARLET_BOG", 56, 44, "mon:434", "Three Stunky", {"world": "hisui_requests", "horde": [434, 434, 434],
                                                                "level": 24, "flag": "hi_rq31_met", "lines": []}, [])])
_rq(32, "Martia", DIAMOND, ("DIAMOND_SETTLEMENT", 40, 34), 2,
    ["Martia: My Psyduck's head hurts so. A man from my home in Jubilife has a Secret Medicine..."],
    ["hi_rq32_medicine"], ["Martia: Its headache's gone! Thank you!"], gift={"STAR_PIECE": 1},
    spots=[("J", 30, 36, V_M, "A man from the Mirelands", {"flag": "hi_rq32_medicine", "lines": [
        "Man: For Martia's Psyduck? Take this Secret Medicine to her."]}, [])])
_rq(36, "Odo", V_M, ("SCARLET_BOG", 64, 44), 2, ["Odo: My plants want water - a Pokemon that knows Water Pulse would help."],
    ["hi_rq36_met"], ["Odo: The 'tree' was a Sudowoodo all along! Thank you."], gift={"STAR_PIECE": 1},
    spots=[("SCARLET_BOG", 68, 46, "mon:185", "A strange tree", dict(_meet(185, 26, "hi_rq36_met"), lines=[
        "You water the 'tree' with Water Pulse - it jumps up, furious! A Sudowoodo!"]), ["party_move:WATER-PULSE"])])
_show(37, "Risa", V_F, ("J", 52, 52), 2, 114, ["Risa: A Pokemon covered in blue vines - the smell takes me home. Show me?"],
      ["Risa: A Tangela! That scent..."])
_rq(38, "Zeke", V_M, ("J", 34, 18), 2, ["Zeke: My sister Wanda's lost in the Mirelands! Your Ursaluna could sniff her out."],
    ["hi_rq38_found"], ["Zeke: Wanda's home! Thank you!"], gift={"STAR_PIECE": 1}, cond=["hi_ride_ursaluna"],
    spots=[("GAPEJAW_BOG", 50, 50, V_F, "Wanda", {"flag": "hi_rq38_found", "lines": [
        "Wanda: You found me! Ursaluna's nose is amazing. I'll head home."]}, [])])
_rq(40, "Yojiro", V_M, ("J", 64, 30), 2, ["Yojiro: I lost my charm in a Mirelands swamp. An alpha Hippowdon sits on it!"],
    ["hi_rq40_met"], ["Yojiro: My charm! Thank you!"], gift={"STAR_PIECE": 1},
    spots=[("SCARLET_BOG", 40, 30, "mon:450", "A huge Hippowdon", _meet(450, 30, "hi_rq40_met"), [])])
# -- the Cobalt Coastlands (rank 3)
_rq(46, "Gully", V_F, ("GINKGO_LANDING", 30, 50), 3, ["Gully: Yorrich went to build the Coastlands Camp and hasn't come"
                                                        " back. Find him?"],
    ["hi_rq46_met"], ["Gully: Chatot scared him stiff? Thanks for chasing them off!"], gift={"STAR_PIECE": 1},
    spots=[("GINKGO_LANDING", 60, 40, "mon:441", "Yorrich and the Chatot", {"world": "hisui_requests", "horde": [441, 441],
                                                                             "level": 34, "flag": "hi_rq46_met",
                                                                             "lines": ["Yorrich: H-help! These Chatot won't let me be!"]}, [])])
_rq(49, "Hiko", V_M, ("GINKGO_LANDING", 34, 56), 3, ["Hiko: An Aipom stole my pack! It ran to Aipom Hill."],
    ["hi_rq49_met"], ["Hiko: My pack! Thank you."], gift={"STAR_PIECE": 1},
    spots=[("AIPOM_HILL", 40, 40, "mon:190", "An Aipom with a pack", _meet(190, 34, "hi_rq49_met"), [])])
_show(51, "Hiemo", V_M, ("RAMANAS_ISLAND", 24, 40), 3, 123, ["Hiemo: A Pokemon with a scythe on each arm cut my roses... show me?"],
      ["Hiemo: A Scyther! Maybe it was trimming them."])
_rq(58, "Zeke", V_M, ("GINKGO_LANDING", 26, 58), 3, ["Zeke: Wanda's stranded somewhere off the coast now!"],
    ["hi_rq58_found"], ["Zeke: Home safe again!"], gift={"STAR_PIECE": 1}, cond=["hi_rq38_done"],
    spots=[("CASTAWAY_SHORE", 40, 40, V_F, "Wanda", {"flag": "hi_rq58_found", "lines": ["Wanda: Again! ...Thank you."]}, [])])
_givemon(68, "Gully", V_F, ("J", 74, 30), 4, 299, "Nosepass",
         ["Gully: A Nosepass never wanders - one would keep me from getting lost in Wayward Cave!"],
         ["Gully: It points north! I'll never be lost again."])
# -- the Coronet Highlands (rank 4)
_rq(65, "Merchant", V_M, ("SONOROUS_PATH", 40, 40), 4, ["Merchant: A Bronzor blocks the camp site. What does it want?"],
    ["hi_rq65_found"], ["Merchant: Its friend was hurt? Now I can set up shop at the Mountain Camp."], gift={"STAR_PIECE": 1},
    spots=[("SONOROUS_PATH", 50, 50, "mon:436", "A hurt Bronzor", {"flag": "hi_rq65_found", "lines": [
        "A Bronzor lies cracked on the ground; another hovers by it. You tend to it - both drift off together."]}, [])])
_rq(67, "Astair", V_F, ("J", 40, 56), 4, ["Astair: Do Clefairy really dance at Fabled Spring under the full moon? Go and"
                                           " see - at night."],
    ["hi_rq67_seen"], ["Astair: They do dance! How lovely."], gift={"STAR_PIECE": 1},
    spots=[("FABLED_SPRING", 40, 40, "mon:35", "Clefairy", {"flag": "hi_rq67_seen", "lines": [
        "Under the moon, a ring of Clefairy dances round the spring."]}, ["time:night"])])
_rq(69, "Zeke", V_M, ("WAYWARD_WOOD", 120, 70), 4, ["Zeke: Honchkrow blew Wanda off a cliff in the Highlands!"],
    ["hi_rq69_found"], ["Zeke: She's all right? Thank goodness."], gift={"STAR_PIECE": 1}, cond=["hi_rq58_done"],
    spots=[("CLAMBERCLAW_CLIFFS", 60, 60, V_F, "Wanda", {"flag": "hi_rq69_found", "lines": ["Wanda: Caught on a ledge... thank you!"]}, [])])
_rq(87, "Senki", V_F, ("SONOROUS_PATH", 44, 36), 4, ["Senki: My Spheal rolled away down the slopes!"],
    ["hi_rq87_found"], ["Senki: My Spheal! This is for everything."], gift={"STAR_PIECE": 1},
    spots=[("CELESTICA_TRAIL", 40, 40, "mon:363", "A Spheal", {"flag": "hi_rq87_found", "lines": [
        "The Spheal stops rolling and claps. It bounces back toward Senki."]}, [])])
# -- the Alabaster Icelands (rank 5)
_rq(74, "Pippa", V_F, ("AVALUGGS_LEGACY", 40, 40), 5, ["Pippa: An angry Abomasnow won't let me pass!"],
    ["hi_rq74_met"], ["Pippa: Calm at last. Blissey and I thank you."], gift={"STAR_PIECE": 1},
    spots=[("AVALUGGS_LEGACY", 50, 50, "mon:460", "An angry Abomasnow", _meet(460, 55, "hi_rq74_met"), [])])
_rq(76, "Morel", V_M, ("HEARTS_CRAG", 40, 40), 5, ["Morel: A Swinub's nose finds mushrooms in the snow. Dig up three?"],
    ["hi_rq76_a", "hi_rq76_b", "hi_rq76_c"], ["Morel: Three mushrooms! Delicious."], gift={"BIG_MUSHROOM": 1},
    spots=[("HEARTS_CRAG", hx, hy, "mon:220", "A snowy patch", {"flag": f, "gift_item": {"TINY_MUSHROOM": 1},
                                                                  "lines": ["Your Swinub digs... a mushroom!"]}, ["party_has:220"])
           for hx, hy, f in ((30, 30, "hi_rq76_a"), (50, 40, "hi_rq76_b"), (40, 60, "hi_rq76_c"))])
_rq(77, "Zeke", V_M, ("DEERTRACK_HEIGHTS", 30, 110), 5, ["Zeke: Wanda's in the Fieldlands and Paras are after her!"],
    ["hi_rq77_met"], ["Zeke: Safe again. Thank you!"], gift={"STAR_PIECE": 1}, cond=["hi_rq69_done"],
    spots=[("NATURES_PANTRY", 40, 40, "mon:46", "Wanda and the Paras", {"world": "hisui_requests", "horde": [46, 46, 46],
                                                                        "level": 20, "flag": "hi_rq77_met",
                                                                        "lines": ["Wanda: Paras everywhere! Help!"]}, [])])
_rq(78, "Brice", V_M, ("ICEPEAK_CAMP", 30, 30), 5, ["Brice: Craig from the Construction Corps went missing by the falls."],
    ["hi_rq78_found"], ["Brice: Craig's back! The Icepeak Camp's open for you."], gift={"STAR_PIECE": 1},
    spots=[("ICEBOUND_FALLS", 40, 40, GUARD_M, "Craig", {"flag": "hi_rq78_found", "lines": ["Craig: Lost in the snow... thanks!"]}, [])])
_rq(81, "Brice", V_M, ("ICEPEAK_CAMP", 34, 30), 5, ["Brice: The fire keeps dying. A Fire-type would keep it going."],
    ["party_type:FIRE"], ["Brice: That's a fire! Thank you."], gift={"STAR_PIECE": 1}, cond=["hi_rq78_done"],
    wait="Brice: A Fire-type Pokemon, please!")
_rq(82, "Mani", V_M, ("J", 76, 26), 5, ["Mani: An old village stood on the Avalanche Slopes once. Search for its traces?"],
    ["hi_rq82_found"], ["Mani: An old journal... from the lost village. Thank you."], gift={"STAR_PIECE": 1},
    spots=[("AVALANCHE_SLOPES", 40, 40, "mon:478", "A Froslass", {"flag": "hi_rq82_found", "lines": [
        "A Froslass hovers by the ruins - and drops an old journal at your feet."]}, [])])
_rq(83, "Keaka", V_M, ("WHITEOUT_VALLEY", 14, 70), 5, ["Keaka: Five of my snow-white Vulpix are lost on the Avalanche"
                                                         " Slopes!"],
    ["hi_rq83_%d" % i for i in range(5)], ["Keaka: All five! Please - take one with you."], gift=None,
    extra={"gift_pokemon": 2006, "gift_level": 50},
    spots=[("AVALANCHE_SLOPES", 20 + 12 * i, 30 + 8 * i, "mon:2006", "A snow-white Vulpix",
            {"flag": "hi_rq83_%d" % i, "lines": ["The little Vulpix yips and runs home."]}, []) for i in range(5)])
_dex(84, "Dominia", V_F, ("J", 58, 20), 5, 712, "Bergmite")
_rq(86, "Wanda", V_F, ("WHITEOUT_VALLEY", 18, 74), 5, ["Wanda: Now Zeke's the one who's lost! A Glalie cornered him."],
    ["hi_rq86_met"], ["Wanda: My brother's safe! Thank you."], gift={"STAR_PIECE": 1}, cond=["hi_rq77_done"],
    spots=[("AVALANCHE_SLOPES", 60, 60, "mon:362", "Zeke and a Glalie", dict(_meet(362, 55, "hi_rq86_met"), lines=[
        "Zeke: That Glalie's had me cornered for hours!"]), [])])
_rq(89, "Adaman", ADAMAN, ("DIAMOND_SETTLEMENT", 44, 30), 5, ["Adaman: Our clan's treasure goes to someone strong. Battle me!"],
    [], ["Adaman: The Diamond Clan's treasure - it's yours."], gift={"ADAMANT_ORB": 1}, cond=["beat_hisui_champion"],
    battle={"name": "Adaman", "class": "CLAN_LEADER", "sprite": "adaman.png", "team": [470, 197, 134], "levels": [64, 32, 32]})
_rq(90, "Irida", IRIDA, ("PEARL_SETTLEMENT", 40, 40), 5, ["Irida: Our clan's treasure - win it from me!"],
    [], ["Irida: The Pearl Clan's treasure, the Lustrous Globe - yours."], gift={"LUSTROUS_ORB": 1}, cond=["beat_hisui_champion"],
    battle={"name": "Irida", "class": "CLAN_LEADER", "sprite": "irida.png", "team": [471, 196, 136], "levels": [64, 32, 32]})
_rq(91, "Professor Laventon", LAVENTON, ("J", 74, 36), 5, ["Laventon: A huge shadow's been seen in the Coastlands - near"
                                                           " Spring Path. Look into it?"],
    ["hi_giratina_caught"], ["Laventon: Giratina itself! Remarkable."], gift={"GRIT_ROCK": 1}, cond=["hi_spooky_plate"])   # (PLA's: a Grit Rock)
_rq(94, "Cogita", COGITA, ("ANCIENT_RETREAT", 41, 27), 5, ["Cogita: Four beings of wind, thunder, earth and love roam Hisui."
                                                             " Catch them all - then I'll show you their other faces."],
    ["hi_tornadus_caught", "hi_thundurus_caught", "hi_landorus_caught", "hi_enamorus_caught"],
    ["Cogita: All four. This Reveal Glass shows their other forms."], gift={"REVEAL_GLASS": 1}, cond=["beat_hisui_champion"])
# -- people only, for the Hisui session's systems (shops, clothier, hairdresser, farm, photos): the request done sets
# the flag its system reads; each check is a party check here
_rq(24, "Anthe", "sheet:hi_anthe.png", ("J", 46, 26), 2, ["Anthe: Hippopotas give me ideas! Show me a male and a female"
                                                          " - both with you?"],
    [_RQW + "gender:449:M", _RQW + "gender:449:F"], ["Anthe: Brilliant! New clothes are coming."],
    gift={"STAR_PIECE": 1}, flag_also=["hi_clothier_open"])   # (Jordan 12-02: the real check - one of each)
_show(63, "Anthe", "sheet:hi_anthe.png", ("J", 46, 30), 1, 413, ["Anthe: A Wormadam wears its cloak so well. Show me?"],
      ["Anthe: So fashionable!"], cond=["hi_rq24_done"])
_rq(45, "Anthe", "sheet:hi_anthe.png", ("J", 48, 28), 3, ["Anthe: Shellos of the west sea (the Fieldlands) and the east sea"
                                                          " (the Coastlands) - show me both?"],
    [_RQW + "form:422:normal", _RQW + "form:422:east"], ["Anthe: Such colours!"], gift={"STAR_PIECE": 1},
    cond=["hi_rq24_done"])   # (Jordan 12-02: both seas; East Sea Shellos live in the Coastlands - hisui_areas alt_forms)
_rq(70, "Anthe", "sheet:hi_anthe.png", ("J", 50, 26), 4, ["Anthe: Red, Blue and Green Shards from the distortions - one"
                                                           " of each, for new colours?"],
    [_RQW + "item:RED_SHARD:1", _RQW + "item:BLUE_SHARD:1", _RQW + "item:GREEN_SHARD:1"], ["Anthe: New colours!"],
    take={"RED_SHARD": 1, "BLUE_SHARD": 1, "GREEN_SHARD": 1}, gift={"STAR_PIECE": 1}, cond=["hi_rq24_done"])
_show(59, "Arezu", AREZU, ("J", 62, 26), 4, 200, ["Arezu: A Misdreavus's hair! I'm inspired. Show me one?"],
      ["Arezu: New hairstyles, coming up!"], flag_also=["hi_hairdresser_open"])
_show(75, "Arezu", AREZU, ("J", 62, 30), 5, 281, ["Arezu: Kirlia's hair is perfect! Show me one?"],
      ["Arezu: More styles and colours!"], cond=["hi_rq59_done"])
_show(25, "Dagero", V_M, ("J", 36, 30), 1, 427, ["Dagero: There's a fluffy Pokemon in my woodland photo."
                                                                    " Find it and show me?"], ["Dagero: A Buneary! That's it."])
_show(44, "Dagero", V_M, ("J", 36, 34), 2, 355, ["Dagero: My nighttime photo has a strange Pokemon in it. Find it?"],
      ["Dagero: A Duskull! Spooky."], cond=["hi_rq25_done"])
_rq(27, "Miller", V_M, ("J", 22, 54), 1, ["Miller: The fields need plowing. Lend me a Ground-type?"],
    ["party_type:GROUND"], ["Miller: Plowed! More fields for the farm."], gift={"STAR_PIECE": 1}, flag_also=["hi_farm_1"],
    wait="Miller: A Ground-type Pokemon, please!")
_rq(42, "Miller", V_M, ("J", 22, 58), 3, ["Miller: The fields need water now. A Pokemon with a Water-type move?"],
    [_RQW + "move_type:WATER"], ["Miller: Watered! More fields."], gift={"STAR_PIECE": 1}, flag_also=["hi_farm_2"],
    cond=["hi_rq27_done"], wait="Miller: Something that can water the fields, please!")
_rq(60, "Miller", V_M, ("J", 26, 58), 4, ["Miller: Rocks in the fields! A Pokemon that knows Rock Smash?"],
    ["party_move:ROCK-SMASH"], ["Miller: Smashed! More fields."], gift={"STAR_PIECE": 1}, flag_also=["hi_farm_3"],
    cond=["hi_rq42_done"], wait="Miller: Rock Smash, please!")
_rq(66, "Warden Iscan", ISCAN, ("PRELUDE_BEACH", 60, 30), 3, ["Iscan: Laventon posted a riddle: the sea's legend comes to"
                                                                " a Buizel, a Mantyke and an Overqwil together. Seaside Hollow!"],
    ["hi_manaphy_caught"], ["Iscan: Manaphy! The sea's own legend."], gift={"EXP_CANDY_L": 1}, cond=["beat_hoenn_champion"])

for _k, _m in LATE7.items():
    _m["split"] = True
    MAPS[_key(_k)] = _m
for _m in MAPS.values():
    _m["art"] = ["".join(r) for r in _m["art"]]


# ---- the balloon races (Jordan 12-02: "build it now"): Taggart at the file's own four balloon-race hosts (Fieldlands,
# Coastlands, Highlands, Icelands), once Braviary carries you - src/minigames/balloon_race.py; a prize on each first win
# (ours: PLA's race prizes aren't in our dumps)
TAGGART = "sheet:hi_villager_m.png"
for _k, _gk, (_tx, _ty), _course, _prize in (
        ("DEERTRACK_HEIGHTS", "DEERTRACK_HEIGHTS", (21, 114), "ha_area01", {"STAR_PIECE": 1, "EXP_CANDY_L": 2}),
        ("TOMBOLO_WALK", "TOMBOLO_WALK", (10, 14), "ha_area03", {"STAR_PIECE": 2, "EXP_CANDY_L": 3}),
        ("MOONVIEW_ARENA", "MOONVIEW_ARENA", (76, 81), "ha_area04", {"COMET_SHARD": 1, "EXP_CANDY_L": 3}),
        ("ICEPEAK_CAMP", "ICEPEAK_CAMP", (79, 39), "ha_area05", {"COMET_SHARD": 1, "EXP_CANDY_L": 5})):
    _m = MAPS[_key(_k)]
    _x, _y = _reach_near(_m, _tx, _ty)
    _add(_m, _gk, _x, _y, [
        _say("Balloon race", "Taggart: Balloon races, on the wings of a Braviary! Come back once one carries you.",
             _look=TAGGART, condition=["not:hi_ride_braviary"]),
        _ev("Balloon race", TAGGART, {"minigame": "balloon_race", "course": _course, "prize_flag": "hi_balloon_%s" % _course,
                                      "prize": _prize, "won": ["Taggart: Splendid flying! Here's your prize."],
                                      "lines": ["Taggart: Ready? Steer Braviary into the balloons and answer to pop them!"]},
            ["hi_ride_braviary"]),
    ] + ([   # (PLA's Ultimate Balloon Race, request 105: 40 balloons - at Moonview once its own course is won)
        _ev("Ultimate race", TAGGART, {"minigame": "balloon_race", "course": "ultimate", "prize_flag": "hi_balloon_ultimate",
                                       "prize": {"COMET_SHARD": 2, "EXP_CANDY_L": 10},
                                       "won": ["Taggart: Forty! I've never seen flying like it. The grand prize is yours!"],
                                       "lines": ["Taggart: The Ultimate Balloon Race: forty balloons. Only the best try it!"]},
            ["hi_balloon_ha_area04"])] if _course == "ha_area04" else []), snap=False)

# ============================================================================== batch 9: Jubilife's systems (Hisui session)
# (Jordan 12-02, questions 11-16) Crafting is out - shops sell it: the General Store and the Craftworks stock what PLA
# crafts by your rank (the Mart's own badge tiers, Hisui's stars), and every camp now has its supplies (the same shelf).
# Simona's Trading Post: Merit Points for Pokemon given away, spent on its shelf; Marie's Pastures: your storage; Lucille:
# the Shiny Charm once your Hisui Pokedex is complete (src/world/hisui_village.py). The Clothier and the Hairdresser:
# walkable rooms with their keepers, cosmetic only (no outfits). The Miss Fortune sisters' ambushes after the credits:
# each sister once a day at the file's own bandit spots (rematch teams: Bulbapedia's first sets).
VILLAGE = "hisui_village"
ANTHE, EDITH = "sheet:hi_anthe.png", "sheet:hi_townsfolk_17.png"
_add(JUB, "JUBILIFE_VILLAGE", 34, 23, [
    _ev("Simona", "sheet:hi_townsfolk_16.png", {"world": VILLAGE, "trade_give": True, "lines": []}, ["hi_joined"]),
    _ev("Trading Post shelf", "sheet:hi_townsfolk_16.png", {"world": VILLAGE, "trade_shop": True, "lines": []}, ["hi_joined"]),
])
_add(JUB, "JUBILIFE_VILLAGE", 73, 45, _ev("Marie", "sheet:hi_villager_f.png", {"world": VILLAGE, "pastures": True, "lines": []},
                                          ["hi_joined"]))
_add(JUB, "JUBILIFE_VILLAGE", 33, 10, _ev("Lucille", "sheet:hi_elder_f3.png", {"world": VILLAGE, "charm": True, "lines": []},
                                          ["hi_joined"]))
_door(JUB, 63, 30, "house", "clothier", _letters)
# Tuli's cart (G4, 12-14: the Ginkgo Guild's plants and Berries, more after each mission - src/world/hisui_craft.py
# TULI_STOCK; PLA: from Mission 8, between Galaxy Hall and your quarters). Tuli has no sheet yet: a villager stands in.
_add(JUB, "HISUI_JUBILIFE", *_jfree(54, 26), _ev("Tuli", "sheet:hi_tuli.png", {"world": "hisui_craft", "tuli": True, "lines": []}, ["hi_m8"]))
_door(JUB, 58, 30, "house", "hairdresser", _letters)
JUB["rooms"]["clothier"] = _room("CLOTHIER", (63, 30))
JUB["rooms"]["hairdresser"] = _room("HAIRDRESSER", (58, 30))
_add(JUB["rooms"]["clothier"], "CLOTHIER", 6, 3, [   # (open with hisui-2's request 24: hi_clothier_open)
    _say("Anthe", "Anthe: We're still sewing the first stock! Come back once the shop's open.", _look=ANTHE,
         condition=["not:hi_clothier_open"]),
    _say("Anthe", "Anthe: Welcome to the Clothier! Hisui's colours are inspiring - have a look around.", _look=ANTHE,
         condition=["hi_clothier_open"]),
])
_add(JUB["rooms"]["hairdresser"], "HAIRDRESSER", 6, 4, [   # (open with hisui-2's request 59: hi_hairdresser_open)
    _say("Hairdresser", "Hairdresser: A trim? We're still setting up - come back another day!", _look=EDITH,
         condition=["not:hi_hairdresser_open"]),
    _say("Hairdresser", "Hairdresser: Welcome! Sit down, sit down - a new look for a new land.", _look=EDITH,
         condition=["hi_hairdresser_open", "not:hi_daybreak"]),
    _say("Warden Arezu", "Arezu: Yes, I work here now too. Don't stare. ...Sit, if you want a trim.", _look=AREZU,
         condition=["hi_hairdresser_open", "hi_daybreak"]),
])
# the Farm (hisui-2's requests 27 / 42 / 60 open its plots: hi_farm_1..3): Colza's harvest, once a day, more per plot
_more(JUB, "Colza", [
    _ev("Colza", "sheet:hi_colza.png", {"flag": "hi_farm_pick", "daily": True, "gift_item": _gifts, "lines": [
        "Colza: Today's harvest - take your share!"] + ["{player_name} received %d %s!" % (n, k.replace("_", " ").title())
                                                        for k, n in _gifts.items()],
        "done": ["Colza: That's today's share. Come back tomorrow!"]}, _cond)
    for _gifts, _cond in (({"ORAN_BERRY": 3}, ["hi_farm_1", "not:hi_farm_2"]),
                          ({"ORAN_BERRY": 3, "SITRUS_BERRY": 2}, ["hi_farm_2", "not:hi_farm_3"]),
                          ({"ORAN_BERRY": 3, "SITRUS_BERRY": 2, "LUM_BERRY": 1}, ["hi_farm_3"]))], "hi_farm_1")
# every camp's supplies: a shopkeeper beside its heal person (12-02: the two had shared one spot, where only the first -
# the heal - could ever be met; a map spot shows one person at a time)
for _k, _m in MAPS.items():
    if _k in ("HISUI_JUBILIFE", "PRELUDE_BEACH"):
        continue
    _ns = sorted((y, x) for y, r in enumerate(_m["art"]) for x, c in enumerate(r) if c == "N")
    _heal = [(_ns[_i][1], _ns[_i][0], _o) for _i, _o in enumerate(_m.get("people", []))
             if isinstance(_o, dict) and _o.get("action") == "HEAL" and _i < len(_ns)]
    for _x, _y, _o in _heal:
        _add(_m, _k, _x + 1, _y, {"text": _o["text"] + " supplies", "action": "SHOP", "_look": _o.get("_look")})
# the Miss Fortune sisters' ambushes (post-game): once a day each, where the file sets them
_AMBUSH = {1: ("Coin", COIN, [454], [39]), 2: ("Charm", CHARM, [112, 94], [40, 41]), 3: ("Clover", CLOVER, [460], [41])}
_seen = set()
for _gk, _e in GEO.items():
    for _p in _e.get("people", []):
        _n = _p["name"]
        if "_bandit_" not in _n or "npc" in _n or _key(_gk) not in MAPS:
            continue
        _st = next(((s["x"], s["y"]) for s in _p["stages"] if s["x"] >= 0), None)
        _who = int(_n[-1])
        if not _st or (_who, _e["area"]) in _seen:
            continue
        _seen.add((_who, _e["area"]))
        _nm, _lk, _team, _lv = _AMBUSH[_who]
        _m = MAPS[_key(_gk)]
        _x, _y = _reach_near(_m, *_st)
        _add(_m, _gk, _x, _y, _ev(_nm, _lk, {"flag": "hi_ambush_%s_%s" % (_nm.lower(), _e["area"]), "daily": True,
                                              "heal": True, "lines": ["%s: Thought you'd stroll by unnoticed? Hand it over!" % _nm],
                                              "battle": {"name": _nm, "class": "BANDIT", "sprite": _nm.lower() + ".png",
                                                         "team": _team, "levels": _lv, "rewards": {"balls": 3},
                                                         "dialogue": {"player_won": ["%s: Hmph! Lucky again..." % _nm]}}},
                                   ["beat_hisui_champion"]), snap=False)


# ---- the temple after the credits (Journal lane's walk-check, 12-02): Kamado's lift up is gone once the credits roll and
# the sky temple has no way down - a Galaxy guard on the summit takes you up the steps, and one at the sky temple's door
# brings you back down to the summit, for missions 26-27 (Volo, Giratina, Arceus) and after
_SUMMIT_LAND = _open_near("TEMPLE_OF_SINNOH", 21, 45)
_add6(SUMMIT, "TEMPLE_OF_SINNOH", 23, 45, _go("Temple steps", GUARD_M, "TEMPLE_STAIRWAY", *FOOT_LAND,
                                              ["Guard: The steps up to the temple. Mind your footing."], ["hi_credits"]))
_add6(SKY, "TEMPLE_OF_SINNOH_SKY", SKY_LAND[0] + 2, SKY_LAND[1], _go("Way down", GUARD_M, "TEMPLE_OF_SINNOH", *_SUMMIT_LAND,
                                                                     ["Guard: Heading back down to the summit?"],
                                                                     ["hi_credits"]))


# ============================================================================== Ursaluna's dig spots (every walked area, 12-02)
# The game's own buried things: each area's "search_items" (kanto_handoff/hisui_rom_tools/content/areas/<area>.json) -
# a spot and up to five around it, where Ursaluna's nose finds something: each spot names its area's loot set (Field_03:
# common_01-04, common_01_snow), stored "DIG:<set>" and rolled at dig time from the game's own table (G1b, 12-15:
# dev/builders/hisui_dig.py -> assets/data/hisui_dig.json; src/world/hisui_rides.dig_roll). They go in each map's
# "hidden" {"x,y": "DIG:<set>"}: only dug up while you
# ride Ursaluna (src/world/hisui_rides.py; dungeon._hidden_item), its panel pointing the way. The Old Verse spots
# (search_item_poem*) wait for the Old Verses (request 16, batch 9).


def _content_dir():
    here = os.path.dirname(os.path.abspath(__file__))
    for up in range(10):
        d = os.path.join(here, *([".."] * up), "kanto_handoff", "hisui_rom_tools", "content", "areas")
        if os.path.isdir(d):
            return d
    return None


def _dig_spots():
    root = _content_dir()
    if not root:
        return 0
    rev = {v: k for k, v in KEYS.items()}
    tables, n = {}, 0
    for key, m in MAPS.items():
        g = GEO.get(rev.get(key, key))
        if not g or not g.get("outdoor") or "_s" in g["area"]:
            continue
        if g["area"] not in tables:
            p = os.path.join(root, g["area"] + ".json")
            tables[g["area"]] = json.load(open(p, encoding="utf-8")).get("search_items", {}).get("Table", []) if os.path.isfile(p) else []
        (ox, oz), w, h = g["origin"], g["w"], g["h"]
        art = m["art"]
        for t in tables[g["area"]]:
            ident = str(t.get("Identifier", ""))
            if "poem" in ident:
                continue
            for pt in t.get("Field_02") or []:
                c = pt["Coordinates"]
                offs = [{"X": 0, "Z": 0}] + [t.get(f) for f in ("Field_08", "Field_10", "Field_12", "Field_14", "Field_16")]
                for i, o in enumerate(offs):
                    if not o or (i and not (o.get("X") or o.get("Z"))):
                        continue
                    x, y = int((c["X"] + o["X"]) / 2.0 - ox), int((c["Z"] + o["Z"]) / 2.0 - oz)
                    if not (0 <= x < w and 0 <= y < h):
                        continue
                    best = min(((abs(xx - x) + abs(yy - y), xx, yy) for yy in range(max(0, y - 3), min(h, y + 4))
                                for xx in range(max(0, x - 3), min(w, x + 4)) if art[yy][xx] in OPEN), default=None)
                    if best is None:
                        continue
                    spot = "%d,%d" % (best[1], best[2])
                    hidden = m.setdefault("hidden", {})
                    if spot not in hidden:
                        hidden[spot] = "DIG:" + (str(t.get("Field_03") or "") or "common_01")
                        n += 1
    return n


DIG_COUNT = _dig_spots()


# Lost satchels (canon gaps G1, 12-14): PLA's come from other players, online; ours lie on the field maps - two a map, a
# new one each day once taken back to the Trading Post's Lost & Found (src/world/hisui_village.py "satchel"). Drawn as PLA's
# own Lost Satchel icon (dungeon_sprites "AREA:Lost Satchel" -> {"item": "LOST_SATCHEL"}: dev/builders/hisui_item_icons.py).
def _satchels():
    rev = {v: k for k, v in KEYS.items()}
    out = []
    field = set().union(*(map(_key, ms) for ms in (FIELD_MAPS, MIRE_MAPS, COAST_MAPS, HIGH_MAPS, ICE_MAPS)))
    for key, m in MAPS.items():   # (all five areas' field maps: only the Fieldlands' had them until 12-15)
        g = GEO.get(rev.get(key, key))
        if key not in field or not g or not g.get("outdoor") or "_s" in g["area"]:
            continue
        H, W_ = len(m["art"]), len(m["art"][0])
        sea = False
        try:
            _reach_near(m, 0, 0)
        except ValueError:   # (an island: no way in on foot, reached over the water)
            sea = True
            try:
                _reach_near(m, 0, 0, sea=True)
            except ValueError:
                print("no satchels:", key)
                continue
        digs = sorted(tuple(map(int, p.split(","))) for p in (m.get("hidden") or {}))   # (beside one of the file's dig
        for i, (fx, fy) in enumerate(((0.3, 0.35), (0.7, 0.65))):                     #  spots: dry ground - the grid's
            x, y = _reach_near(m, int(W_ * fx), int(H * fy), sea)                           #  open tiles take in shallow streams)
            if digs:
                dx, dy = min(digs, key=lambda p: abs(p[0] - x) + abs(p[1] - y))
                x, y = _reach_near(m, dx + 1, dy, sea)
            try:   # (room of its own: not crowding a wisp off its islet)
                x, y = _reach_near(m, x, y, sea, clear=3)
            except ValueError:
                print("no room for a satchel:", key)
                continue
            sid = "%s_%d" % (key.lower(), i + 1)
            _add(m, key, x, y, _ev("Lost Satchel", "", {"world": "hisui_village", "satchel": sid, "lines": []},
                                   ["world:hisui_village:satchel:" + sid, W + "rank:1"]))
            out.append(key)
    return sorted(set(out))


SATCHEL_MAPS = _satchels()


# (hisui-2 12-02, the playthrough's run 2: each lake's cavern side and its ways-out side reach the water, a beach cut
#  through the rock rim where they don't - Lake Verity's north shore, Valor's island. Last of all, after everyone's
#  placed, so no one snaps onto a beach.)
for _cv, (_maps, _lake) in LAKES.items():
    _lake_shores(_maps[_lake], KEYS[_cv])
