"""Galar batch 11 (12-07): the Crown Tundra, walkable (Shield's wr03 maps: galar_geo.json's CROWN_TUNDRA_NORTH / _SOUTH /
_EAST and their rooms). exec'd in galar.py's namespace after galar_isle.py, just before its MAPS dict, so every helper there
(_base, _room, _door, _add, _say, _ev, _both, _ioa_fight ...) is in reach; it adds CTN (CROWN_TUNDRA: the Slippery Slope,
Freezington, Frostpoint Field, the Snowslide Slope up to the Crown Shrine), CTS (CROWN_TUNDRA_SOUTH: the Giant's Bed, the
Old Cemetery, the Giant's Foot, Ballimere Lake, Dyna Tree Hill) and CTE (CROWN_TUNDRA_EAST: the Roaring-Sea Caves, the
Frigid Sea, Three-Point Pass).

Timing (Jordan 12-07, "Like the Isle"): the train runs once you've signed up for the Gym Challenge in Motostoke; the tundra
is low-level before the Champion ("early" in galar_area_data.json), high after. Its rivers and the Frigid Sea take the
Rotom Bike's water mode (gl_bike_water), as in the game.
"""
import collections

KEYS["CROWN_TUNDRA_NORTH"] = "CROWN_TUNDRA"
OUTSIDE = OUTSIDE + ("CROWN_TUNDRA_NORTH", "CROWN_TUNDRA_SOUTH", "CROWN_TUNDRA_EAST")

CTN = _base("CROWN_TUNDRA_NORTH")
CTS = _base("CROWN_TUNDRA_SOUTH")
CTE = _base("CROWN_TUNDRA_EAST")
# Sea tiles on the Frigid Sea's outer edge the 3D scene doesn't reach (one hole and the whole map draws flat): walled.
_CTE_HOLES = ((99, 1), (105, 1), (111, 1), (136, 1), (143, 1), (149, 1), (161, 1), (162, 1), (163, 1), (169, 1), (175, 1),
              (186, 1), (201, 9), (202, 9), (202, 10), (202, 25), (201, 26), (202, 26), (200, 27), (201, 27), (202, 32),
              (201, 33), (202, 33), (202, 38), (201, 39), (202, 41), (201, 53), (202, 53), (202, 54), (201, 59), (202, 59),
              (202, 60), (200, 65), (202, 67), (201, 72), (201, 78), (202, 78), (202, 79), (202, 90), (201, 91), (202, 92),
              (201, 97), (202, 97), (202, 98), (201, 103), (201, 115), (202, 115), (201, 116), (202, 117), (201, 133),
              (202, 133), (0, 149))
for _x, _y in _CTE_HOLES:
    CTE["art"][_y][_x] = "c"
_CT = {"CROWN_TUNDRA_NORTH": CTN, "CROWN_TUNDRA_SOUTH": CTS, "CROWN_TUNDRA_EAST": CTE}

# The rooms: (map, geo key of the room, room name, building kind, label). Kinds are only how the building's tag is keyed.
_CT_ROOMS = (
    (CTN, "CROWN_TUNDRA_STATION", "station", "station", "CROWN TUNDRA STATION", "Crown Tundra Station"),
    (CTN, "MAX_LAIR", "lair", "dome", "MAX LAIR", "Max Lair"),
    (CTN, "FREEZINGTON_HOUSE_2", "inn", "hotel", "FREEZE INN", "The Freeze Inn"),
    (CTN, "FREEZINGTON_HOUSE_1", "mayor", "elder", "MAYOR'S HOUSE", "The Mayor's House"),
    (CTN, "FREEZINGTON_HOUSE_3", "house3", "house", None, "Freezington house"),
    (CTN, "FREEZINGTON_HOUSE_4", "house4", "home", None, "Freezington house"),
    (CTN, "ICEBERG_RUINS", "iceberg", "kabuto", "ICEBERG RUINS", "Iceberg Ruins"),
    (CTN, "CROWN_SHRINE", "shrine", "burned", "CROWN SHRINE", "Crown Shrine"),
    (CTS, "IRON_RUINS", "iron", "omanyte", "IRON RUINS", "Iron Ruins"),
    (CTS, "ROCK_PEAK_RUINS", "rock", "ruins", "ROCK PEAK RUINS", "Rock Peak Ruins"),
    (CTE, "SPLIT_DECISION_RUINS", "split", "aerodactyl", "SPLIT-DECISION RUINS", "Split-Decision Ruins"),
)
_ct_letters = {id(CTN): iter(LETTERS), id(CTS): iter(LETTERS), id(CTE): iter(LETTERS)}
for _m in (CTN, CTS, CTE):
    _m["rooms"], _m["labels"] = {}, {}
for _m, _rk, _rn, _kind, _lab, _title in _CT_ROOMS:
    _mk = next(k for k, v in _CT.items() if v is _m)
    _dxy = _door_of(_mk, _rk)
    _door(_m, *_dxy, _kind, _rn, _ct_letters[id(_m)])
    _m["rooms"][_rn] = _room(_rk, _dxy)
    _m["rooms"][_rn]["title"] = _title
    if _lab:
        _m["labels"][_kind] = _lab


def _ct_link(a_key, b_key, chars=None):
    """_link with water: the tundra's three parts meet across rivers and the Frigid Sea as well as on land - every tile
    open (or water) on both sides is a crossing; _ct_trim then drops the ones you can't get to."""
    ga, gb = GEO[a_key], GEO[b_key]
    a, b = _CT[a_key], _CT[b_key]
    (ax, az), (bx, bz) = ga["origin"], gb["origin"]
    if az + ga["h"] == bz:
        pairs = [((x, ga["h"] - 1), (x + ax - bx, 0), "v", "^") for x in range(ga["w"])]
    elif ax + ga["w"] == bx:
        pairs = [((ga["w"] - 1, y), (0, y + az - bz), ">", "<") for y in range(ga["h"])]
    else:
        raise ValueError("%s and %s don't meet" % (a_key, b_key))
    if chars:
        pairs = [(t1, t2) + tuple(chars) for t1, t2, _ca, _cb in pairs]
    n = 0
    for (x1, y1), (x2, y2), ca, cb in pairs:
        if 0 <= x2 < gb["w"] and 0 <= y2 < gb["h"] and a["art"][y1][x1] in OPEN + "o" and b["art"][y2][x2] in OPEN + "o":
            a.setdefault("_ct_was", {})["%d,%d" % (x1, y1)] = a["art"][y1][x1]
            b.setdefault("_ct_was", {})["%d,%d" % (x2, y2)] = b["art"][y2][x2]
            a["art"][y1][x1], b["art"][y2][x2] = ca, cb
            a["edge_to"]["%d,%d" % (x1, y1)] = [x2, y2]
            b["edge_to"]["%d,%d" % (x2, y2)] = [x1, y1]
            n += 1
    assert n, "%s / %s: no open tile on the shared line" % (a_key, b_key)
    a["exits"][ca], b["exits"][cb] = KEYS.get(b_key, b_key), KEYS.get(a_key, a_key)


_ct_link("CROWN_TUNDRA_NORTH", "CROWN_TUNDRA_SOUTH")
_ct_link("CROWN_TUNDRA_NORTH", "CROWN_TUNDRA_EAST")
_ct_link("CROWN_TUNDRA_SOUTH", "CROWN_TUNDRA_EAST", chars=("h", "j"))


def _ct_trim():
    """Keep the crossings you can get to from the station (on foot, or on the bike's water mode); the rest go back to what
    they were. Returns the world tiles you can reach."""
    world = {}
    for k, m in _CT.items():
        ox, oz = GEO[k]["origin"]
        for y, r in enumerate(m["art"]):
            for x, c in enumerate(r):
                world[(x + ox, y + oz)] = (k, x, y, c)
    ox, oz = GEO["CROWN_TUNDRA_NORTH"]["origin"]
    sx, sy = _door_of("CROWN_TUNDRA_NORTH", "CROWN_TUNDRA_STATION")
    start = (sx + ox, sy + 1 + oz)
    seen, todo = {start}, collections.deque([start])
    while todo:
        x, y = todo.popleft()
        for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if n not in seen and n in world and world[n][3] in OPEN + "o^v<>hj":
                seen.add(n)
                todo.append(n)
    for k, m in _CT.items():
        ox, oz = GEO[k]["origin"]
        for xy in list(m["edge_to"]):
            x, y = map(int, xy.split(","))
            if (x + ox, y + oz) not in seen:
                m["art"][y][x] = m["_ct_was"][xy]
                del m["edge_to"][xy]
        m.pop("_ct_was", None)
    return seen


CT_REACH = _ct_trim()
for _m in (CTN, CTS, CTE):   # (each part reached by its own crossings and over the water: the build's check starts from every way in)
    _m["parts"] = True

# Crown Tundra Station: the shop, the nurse, the train home (Shield's s0101).
_cs = CTN["rooms"]["station"]
_add(_cs, 10, 2, {"text": "Shop", "action": "SHOP", "_look": STAND_INS["tr0142_00_clerkM"]})
_add(_cs, 7, 2, {"text": "Nurse", "action": "HEAL", "_look": STAND_INS["tr0138_00_pc"]})
_add(_cs, 4, 2, _ev("Ticket man", RAILMAN, {"lines": ["Ticket man: Back to the mainland? All aboard for Wedgehurst!"],
                                             "travel": "WEDGEHURST", "land": ["station", 10, 5]}))
_add(_cs, 1, 4, _say("Traveller", "Traveller: Brr! You'd better wrap up warm out there. The snow never lets up on the"
                     " tundra.", _look=STAND_INS["tr0151_00_middleM"]))

# Wedgehurst station: a second attendant for the Crown Tundra line, from the Gym Challenge sign-up.
_add(WH["rooms"]["station"], 9, 2, [
    _ev("Ticket man", RAILMAN, {"lines": ["Ticket man: The Crown Tundra line? Wrap up warm - it's a snowy one up there!"
                                          " All aboard!"], "travel": "CROWN_TUNDRA", "land_floor": [1, 10, 5]},
        ["gl_registered"]),
    _say("Ticket man", "Ticket man: The Crown Tundra line's only for Gym Challengers, I'm afraid. Sign up in Motostoke"
         " first!", _look=RAILMAN, condition=["not:gl_registered"]),
])


# ============================================================================== 11b: Peony, Freezington, Calyrex (12-07)
# Bulbapedia, The Crown Tundra parts 1-2. Every battle has two level sets, as the Isle's: A while you're on the Gym
# Challenge (the tundra opens at the sign-up - Jordan "Like the Isle"), B once you're Champion (the game's own).
PEONY, PEONIA = "sheet:gl_peony.png", "sheet:g5_peonia.png"            # (Peony: Jordan's sheet 12-07; Peonia: Jordan's Gemini sheet 12-09)
MAYOR, LAIR_SCI = "sheet:pt_gentleman.png", "sheet:kx_scientist_f.png"
OLD_M, OLD_F = "sheet:kx_gentleman.png", "sheet:kx_lady.png"
CALYREX, GLASTRIER, SPECTRIER, ICE_RIDER, SHADOW_RIDER = 898, 896, 897, 8006, 8007
CT_LV = {"peony": ([24, 24], [70, 70]), "calyrex": (28, 80), "steed": (30, 75), "rider": (32, 80)}


def _ct_boss(text, pid, flag, which, lines, cond, look=None):
    """A wild legend you must beat (no balls, no running), as options: its Gym Challenge level and its post-game one."""
    lo, hi = CT_LV[which]
    return [_ev(text, look or "mon:%d" % pid,
                {"lines": list(lines), "world": "galar_story", "boss": {"id": pid, "level": lv, "flag": flag}},
                list(cond) + ["not:" + flag, c], no_tag=True) for lv, c in ((lo, LOW), (hi, HIGH))]


# Part 1 - the Slippery Slope: Peony and Peonia arguing outside the station; Peony battles you (Copperajah, Aggron).
CT_PEONY = _ioa_fight("gl_ct_peony", "Peony", [879, 306], *CT_LV["peony"],
                      {"879": ["HIGH-HORSEPOWER", "HEAVY-SLAM", "PLAY-ROUGH", "SUPERPOWER"],
                       "306": ["BODY-PRESS", "STONE-EDGE", "CRUNCH", "IRON-HEAD"]},
                      lines=["Peony: Hey hey hey! A Trainer, fresh off the train! Perfect timing - you can settle this!",
                             "Peonia: Dad, NO. I'm going to the Max Lair, and that's final!",
                             "Peony: Let's have ourselves a battle while I think about it!"],
                      won=["Peony: Ultra-mega-WOW! You're tougher than steel!"],
                      lost=["Peony: Ha! Tough as steel, me! ...Wait, where'd Nia go?"],
                      cls="PKMN_TRAINER", sprite="peony.png", balls=6, held_items={"306": "SITRUS_BERRY"})
CTN.setdefault("scenes", [])
CTN["scenes"] += _fight_scenes((5, 126, 16, 138), (10, 132), "gl_ct_peony_s", CT_PEONY, look=PEONY)
_add(CTN, 10, 132, _fight_opts("Peony", CT_PEONY, look=PEONY) + [
    _say("Peony", "Peony: Nia ran off while we were battling! She was on about the Max Lair... it's east, across the"
         " Slippery Slope. Come on!", _look=PEONY, condition=["gl_ct_peony", "not:gl_ct_lair"])])

# The Max Lair: the scientist explains Dynamax Adventures (galar-2's run: {"world": "max_lair", "desk": True}); after your
# first adventure, Peonia - she used you as a decoy - and Peony, flat on his back, hands you his League Card.
_lr = CTN["rooms"]["lair"]
_lr["scenes"] = [
    {"trigger": {"zone": [4, 14, 15, 22]}, "condition": ["gl_ct_peony", "not:gl_ct_lair"], "flag": "gl_ct_lair",
     "cast": [_cast(PEONY[6:], (9, 10), ["Peony: Let me in! My daughter's in there!"], stay=True),
              _cast(LAIR_SCI[6:], (10, 9), [
                  "Scientist: Nobody goes into the den without hearing how Dynamax Adventures work first! You two can go"
                  " in together - listen closely.",
                  "Scientist: You head in as a team of four, each with a rental Pokemon. Choose your path, beat the Dynamax"
                  " Pokemon on it, and catch it if you like - you can swap your rental for it.",
                  "Scientist: Make it through and a legendary Pokemon waits at the end. But four faints between you, and"
                  " you're out!",
                  "Peony: Right, got it! Nia, I'm coming!",
                  "(Peony charges into the den without listening to a word of it.)",
                  "Scientist: ...He reminds me of Chairman Rose, somehow. Off you go whenever you're ready."])]},
    {"trigger": {"zone": [4, 4, 16, 22]}, "condition": ["gl_ct_adventure1", "not:gl_ct_peonia"], "flag": "gl_ct_peonia",
     "cast": [_cast(PEONIA[6:], (4, 13), [
                  "Peonia: Sorry for using you as a decoy! I just HAD to try the Dynamax Adventures.",
                  "Peonia: Dad used to be a Gym Leader, you know. Now he wants to hunt legends with me... but I'd rather"
                  " stay here and do more adventures.",
                  "Peonia: Ooh, I know! You go with him instead! Bye!"], leave=[4, 2]),
              _cast(PEONY[6:], (9, 10), [
                  "Peony: Oof... my back. Nia's off again? And she's signed you up in her place?",
                  "Peony: Ha! Then you're on my expedition team! Here - my League Card. Meet me at my place in"
                  " Freezington, down the hill. Let's go on an adven-tour!"], leave=[9, 23])]},
]
_add(_lr, 7, 6, [_ev("Scientist", LAIR_SCI, {"lines": ["Scientist: Ready for a Dynamax Adventure?"], "world": "max_lair",
                                              "desk": True}, ["gl_ct_lair"]),
                 _say("Scientist", "Scientist: Nobody goes in without hearing the rules first!", _look=LAIR_SCI,
                      condition=["not:gl_ct_lair"])])
# After the first run (galar-2's hooks): Peonia's Pokemon of the day; Peony, his daily battle once Clue 4 is solved.
_add(_lr, 4, 9, _ev("Peonia", PEONIA, {"lines": [], "world": "max_lair", "peonia": True}, ["gl_ct_peonia"]))
_add(_lr, 12, 9, _ev("Peony", PEONY, {"lines": [], "world": "max_lair", "peony": True}, ["gl_ct_peonia"]))

# Part 1 - Freezington: the Mayor; Peony's base, the Freeze Inn (Shield's i0201: the pillow on the table is the Wooden Crown).
CTN["scenes"] += [
    {"trigger": {"zone": [52, 176, 66, 190]}, "condition": ["gl_ct_peonia", "not:gl_ct_town"], "flag": "gl_ct_town",
     "cast": [_cast(MAYOR[6:], (66, 182), [
         "Mayor: Welcome to Freezington! Come to hear the legend of the King of Bountiful Harvests too, have you?",
         "Mayor: Pfft - it's only an old myth. Here, a sweatshirt with the King on it, as a memento.",
         "Mayor: That wooden statue's meant to be him... though it always looks like it's missing something.",
         "(Peony waves you over to a house with his flag outside: the Freeze Inn.)"])]}]
_inn = CTN["rooms"]["inn"]
_add(_inn, 3, 4, [
    _ev("Peony", PEONY, {"lines": [
        "Peony: Welcome to base camp! I've got three legends for us: the King of Bountiful Harvests, a red tree where"
        " legendary Pokemon gather, and giants who sleep in ruins!",
        "Peony: You're the expedition chief - I'll stay here in case Nia turns up. Here's your Expedition Uniform, and"
        " three Legendary Clues. Start with number one, eh?"],
        "gift_item": {"LEGENDARY_CLUE_1": 1, "LEGENDARY_CLUE_2": 1, "LEGENDARY_CLUE_3": 1}, "flag": "gl_ct_inn"},
        ["gl_ct_town", "not:gl_ct_inn"]),
    _ev("Peony", PEONY, {"lines": ["Peony: Oh, and since you're the Champion - take this. A Master Ball! For the legends."],
                         "gift_item": {"MASTER_BALL": 1}, "flag": "gl_ct_masterball"},
        ["gl_ct_inn", "beat_galar_champion", "not:gl_ct_masterball"]),
    _say("Peony", "Peony: That block on the table? My new pillow! ...What, you reckon it's legendary? Take it, then!",
         _look=PEONY, condition=["gl_ct_inn", "not:gl_ct_crown"]),
    _ev("Peony", PEONY, {"lines": [
        "Peony: I had the strangest dream... a king with a massive head, riding a horse! ...You caught it? For real?!",
        "Peony: Legendary Clue 1, solved! Ultra-mega-brilliant!"], "flag": "gl_ct_clue1"},
        ["gl_ct_calyrex", "not:gl_ct_clue1"]),
    _say("Peony", "Peony: How's the expedition going, chief? I'll hold the fort here!", _look=PEONY,
         condition=["gl_ct_crown"]),
])
_add(_inn, 5, 6, _say("Peonia's bed", "(Nobody's slept here in a while.)", _look="unseen", condition=["gl_ct_inn"]))
_add(_inn, 8, 8, _ev("Wooden block", BALL, {"lines": ["(A strange, crown-shaped block of wood... Peony's 'pillow'.)",
                                                       "You got the Wooden Crown!"],
                                             "gift_item": {"WOODEN_CROWN": 1}, "flag": "gl_ct_crown"},
                     ["gl_ct_inn", "not:gl_ct_crown"], no_tag=True))

# Part 2 - the statue (Shield's ZOU at 64,171): the Wooden Crown goes back on its head; Calyrex comes out to test you.
_add(CTN, 64, 172, [
    _ev("Statue", "unseen", {"lines": ["(You put the Wooden Crown back on the statue's head. A perfect fit!)",
                                       "(...A cry rings out from somewhere. Something steps out of the statue's shadow!)"],
                             "take_item": {"WOODEN_CROWN": 1}, "flag": "gl_ct_statue"},
        ["gl_ct_crown", "not:gl_ct_statue"], no_tag=True),
    _say("Statue", "(A wooden statue of a king on a great steed. Its head looks a bit small.)", _look="unseen",
         condition=["not:gl_ct_statue"]),
    _say("Statue", "(The King of Bountiful Harvests, crown and all. Its head is huge now!)", _look="unseen",
         condition=["gl_ct_statue"])])
_add(CTN, 64, 174, _ct_boss("Calyrex", CALYREX, "gl_ct_calyrex1", "calyrex",
                            ["(The little Pokemon from the statue wants to test your strength!)"], ["gl_ct_statue"]))

# Calyrex speaks through Peony: ask the townsfolk what they remember (four people; the two by the crops as one).
_CALY = [("gl_ct_calyrex1", "not:gl_ct_possessed", "gl_ct_possessed", [
    "Peony: What's all the racket out- ...Wh-whoa! My body's moving on its own!",
    "Calyrex (through Peony): I am Calyrex, the King of Bountiful Harvests. Thank you for restoring my statue.",
    "Calyrex: Once, the people here revered me. Now none believe, and my power has all but faded.",
    "Calyrex: Ask the villagers what they remember of me. Return when you have heard them."], None),
         (["gl_ct_ask1_crops", "gl_ct_ask1_pair", "gl_ct_ask1_mayor"], "not:gl_ct_calyrex2", "gl_ct_calyrex2", [
    "Calyrex: ...So they do not believe. As I feared.",
    "Calyrex: Perhaps if I were reunited with my loyal steed, as in the statue... Ask them of my steed. Someone may"
    " remember.", "(Calyrex lets go of Peony. He wanders back to the inn, rubbing his head.)"], None),
         ("gl_ct_book", "not:gl_ct_carrots", "gl_ct_carrots", [
    "Calyrex: Carrots! Yes... my steed could never resist them.",
    "Calyrex: If we grow the right carrot, it may come out of hiding. First we need carrot seeds. The gentleman by the"
    " village crops may have some."], None)]
_add(CTN, 63, 175, [_ev("Calyrex", "mon:%d" % CALYREX, {"lines": ln, "flag": fl}, (a if isinstance(a, list) else [a]) + [b],
                        no_tag=True)
                    for a, b, fl, ln, _x in _CALY] +
     [_say("Calyrex", "Calyrex: Go on - ask the villagers.", _look="mon:%d" % CALYREX, no_tag=True,
           condition=["gl_ct_possessed", "not:gl_ct_calyrex2"]),
      _say("Calyrex", "Calyrex: Ask them of my steed.", _look="mon:%d" % CALYREX, no_tag=True,
           condition=["gl_ct_calyrex2", "not:gl_ct_book"])])

# The villagers (round 1: what they remember of the King; round 2: his steed).
_ASK = (("crops", 73, 174, OLD_M,
         "Villager: The King of Bountiful Harvests? Never seen him. And the crops won't grow like they used to...",
         "Villager: His steed? There's a picture in an old book somewhere, I think... Ask the Mayor."),
        ("pair", 75, 176, OLD_F,
         "Villager: The King? Granny used to tell stories, but nobody believes them now. Do they, Swablu?",
         "Villager: The Mayor? He's not home - gone up to the fields in the Giant's Bed, west of Frostpoint Field."),
        ("mayor", 70, 184, MAYOR,
         "Mayor: The King's a fairy tale! Real legends don't hide behind statues.", None))
for _k, _x, _y, _lk, _l1, _l2 in _ASK:
    _opts_k = [_ev("Villager" if _k != "mayor" else "Mayor", _lk, {"lines": [_l1], "flag": "gl_ct_ask1_" + _k},
                   ["gl_ct_possessed", "not:gl_ct_ask1_" + _k])]
    if _k == "mayor":
        _opts_k.append(_say("Mayor", "Mayor: Welcome to Freezington, the coldest village in Galar!", _look=MAYOR,
                            condition=[{"any": ["not:gl_ct_possessed", "gl_ct_ask1_mayor"]},
                                       {"any": ["not:gl_ct_calyrex2", "gl_ct_mayor_bed"]}]))
    if _l2:
        _opts_k.append(_ev("Villager", _lk, {"lines": [_l2], "flag": "gl_ct_ask2_" + _k},
                           ["gl_ct_calyrex2", "not:gl_ct_ask2_" + _k]))
    _add(CTN, _x, _y, _opts_k)
# The Mayor among the crops in the Giant's Bed (Shield's z_wr0304 VILCHIEF, 127,40): back to his house to talk.
_add(CTS, 127, 40, [_ev("Mayor", MAYOR, {"lines": [
    "Mayor: These fields used to feed the whole village... now nothing'll grow. Eh? The King's steed?",
    "Mayor: Come round to my house in Freezington - I'll tell you what I know."], "flag": "gl_ct_mayor_bed"},
    ["gl_ct_ask2_pair", "not:gl_ct_mayor_bed"])])
# His house (Shield's i0101; its door shut till then - CLOSED_DOOR) and the bookshelf (EVENT_BOOK, 11,7).
CTN.setdefault("barred", []).append({"tiles": [[69, 185]], "look": "unseen", "until": {"condition": ["gl_ct_mayor_bed"]},
                                     "lines": ["(The door's locked. Nobody's home.)"]})
_my = CTN["rooms"]["mayor"]
_add(_my, 4, 3, [
    _say("Mayor", "Mayor: The steed loved a certain vegetable, the old tales say... I can't for the life of me remember"
         " which. Try the bookshelf - the fourth book.", _look=MAYOR, condition=["gl_ct_mayor_bed", "not:gl_ct_book"]),
    _say("Mayor", "Mayor: Good luck with your carrots!", _look=MAYOR, condition=["gl_ct_book", "not:gl_ct_steed_beat"]),
])
_add(_my, 11, 7, _ev("Bookshelf", "unseen", {"lines": [
    "(Hardy Crops for the Tundra: '...in old times, the King's loyal steed was fond of carrots grown here...')"],
    "flag": "gl_ct_book"}, ["gl_ct_mayor_bed", "not:gl_ct_book"], no_tag=True))

# The carrot seeds: eight Dynite Ore (the Max Lair's rewards, and glints round the tundra).
_add(CTN, 82, 175, [
    _ev("Gentleman", OLD_M, {"lines": ["Gentleman: Carrot seeds? I've a few. Eight Dynite Ore and they're yours.",
                                       "(You handed over eight Dynite Ore.)", "You got the Carrot Seeds!"],
                             "take_item": {"DYNITE_ORE": 8}, "gift_item": {"CARROT_SEEDS": 1}, "flag": "gl_ct_seeds"},
        ["gl_ct_carrots", "not:gl_ct_seeds", "world:galar_story:items:DYNITE_ORE:8"]),
    _say("Gentleman", "Gentleman: Carrot seeds cost eight Dynite Ore. You'll find it round the tundra, or in the Max Lair.",
         _look=OLD_M, condition=["gl_ct_carrots", "not:gl_ct_seeds"]),
    _say("Gentleman", "Gentleman: The crops do look happier lately.", _look=OLD_M, condition=["gl_ct_seeds"])])
# ------------------------------------------------------------------------------------------------------ the item balls
# 12-09 (Jordan: "Crown Tundra leftovers"): Shield's item balls on the tundra, at the file's own spots (galar_geo.json's
# ItemNormal / ItemRare), like the Isle's. Bulbapedia's tundra pages leave most spots blank, so the contents and where
# each lies come from Serebii's PokeEarth area pages (serebii.net/pokearth/galar/<area>.shtml), matched spot by spot - a
# zone's TRs on its ItemRare balls (they line up in every zone), the rest by the pages' directions (the station, the
# ruins, the temples, the dens, the islands). A TR is the TM of its move here. Left out: Slippery Slope's TR44 Cosmic
# Power by the Max Lair (no Cosmic Power TM in this game), the Crown Shrine's King's Rock (inside), the gifts and
# Berry-tree drops the pages list beside the balls.
# The Tunnel to the Top's lower half (its south mouth's alcove, the Moon Stone, the way to Snowslide Slope's TR83) joins
# the upper path by a slope the file's floor leaves one tile short: opened, as the game walks it.
CTN["art"][86][218] = "."
_TR = lambda n, mv: ({n: 1}, "%s (%s)" % (n, mv))   # noqa: E731
TUNDRA_BALLS = (
    # (map, x, y, flag, gift, name) - Slippery Slope
    (CTN, 35, 107, "incense", {"ODD_INCENSE": 1}, "an Odd Incense"), (CTN, 12, 138, "restore", {"FULL_RESTORE": 1}, "a Full Restore"),
    (CTN, 32, 144, "ultra", {"ULTRA_BALL": 1}, "an Ultra Ball"),
    # Freezington (TR17 by the Slippery Slope way in, TR73 down the dead end past the Freeze Inn)
    (CTN, 57, 158, "tr17", *_TR("TM128", "Amnesia")), (CTN, 63, 191, "tr73", *_TR("TM102", "Gunk Shot")),
    (CTN, 63, 163, "blunder", {"BLUNDER_POLICY": 1}, "a Blunder Policy"),
    (CTN, 71, 162, "umbrella", {"UTILITY_UMBRELLA": 1}, "a Utility Umbrella"),
    (CTN, 86, 175, "charcoal", {"CHARCOAL": 1}, "a Charcoal"), (CTN, 52, 168, "cap", {"BOTTLE_CAP": 1}, "a Bottle Cap"),
    # Frostpoint Field
    (CTN, 86, 204, "revive", {"MAX_REVIVE": 1}, "a Max Revive"), (CTN, 12, 186, "sash", {"FOCUS_SASH": 1}, "a Focus Sash"),
    # Snowslide Slope (TR05 by the Iceberg Ruins, TR83 by the Tunnel to the Top, TR53 in the southern ruins)
    (CTN, 137, 115, "tr05", *_TR("TM135", "Ice Beam")), (CTN, 177, 88, "tr83", *_TR("TM296", "Ally Switch")),
    (CTN, 188, 163, "tr53", *_TR("TM167", "Close Combat")), (CTN, 219, 170, "heal", {"FULL_HEAL": 1}, "a Full Heal"),
    (CTN, 120, 141, "spray", {"THROAT_SPRAY": 1}, "a Throat Spray"), (CTN, 139, 129, "dusk", {"DUSK_STONE": 1}, "a Dusk Stone"),
    (CTN, 110, 111, "restore2", {"FULL_RESTORE": 1}, "a Full Restore"), (CTN, 151, 137, "eject", {"EJECT_PACK": 1}, "an Eject Pack"),
    # Tunnel to the Top
    (CTN, 225, 69, "tr15", *_TR("TM141", "Fire Blast")), (CTN, 207, 102, "fang", {"DRAGON_FANG": 1}, "a Dragon Fang"),
    (CTN, 219, 89, "moon", {"MOON_STONE": 1}, "a Moon Stone"), (CTN, 220, 80, "goggles", {"SAFETY_GOGGLES": 1}, "Safety Goggles"),
    (CTN, 237, 86, "ppup", {"PP_UP": 1}, "a PP Up"), (CTN, 240, 55, "boots", {"HEAVY_DUTY_BOOTS": 1}, "Heavy-Duty Boots"),
    (CTN, 259, 67, "candy", {"RARE_CANDY": 1}, "a Rare Candy"), (CTN, 259, 75, "magma", {"MAGMARIZER": 1}, "a Magmarizer"),
    # Path to the Peak, the Crown Shrine
    (CTN, 216, 56, "ice", {"ICE_STONE": 1}, "an Ice Stone"), (CTN, 183, 7, "tr11", *_TR("TM120", "Psychic")),
    (CTN, 166, 7, "revive2", {"MAX_REVIVE": 1}, "a Max Revive"),
    # Roaring-Sea Caves (TR92 by the Galarica Wreath woman, reached from the Frigid Sea; TR10 on the Three-Point Pass side)
    (CTN, 279, 155, "candy2", {"RARE_CANDY": 1}, "a Rare Candy"), (CTE, 6, 79, "nugget", {"BIG_NUGGET": 1}, "a Big Nugget"),
    (CTE, 31, 65, "tr92", *_TR("TM079", "Dazzling Gleam")), (CTE, 52, 101, "tr10", *_TR("TM149", "Earthquake")),
    (CTE, 35, 104, "tr18", *_TR("TM095", "Leech Life")),
    # Giant's Bed (TR70 outside the Iron Ruins, TR75 by the Rock Peak Ruins, TR30 up the cliff in the north lake)
    (CTS, 22, 51, "tr70", *_TR("TM093", "Flash Cannon")), (CTS, 279, 95, "tr75", *_TR("TM150", "Stone Edge")),
    (CTS, 191, 18, "tr30", *_TR("TM122", "Encore")), (CTS, 41, 63, "potion", {"MAX_POTION": 1}, "a Max Potion"),
    (CTS, 109, 27, "cracked", {"CRACKED_POT": 1}, "a Cracked Pot"), (CTS, 135, 31, "room", {"ROOM_SERVICE": 1}, "Room Service"),
    (CTS, 190, 43, "electirizer", {"ELECTIRIZER": 1}, "an Electirizer"), (CTS, 173, 119, "orb", {"LIFE_ORB": 1}, "a Life Orb"),
    (CTS, 282, 76, "vest", {"ASSAULT_VEST": 1}, "an Assault Vest"), (CTS, 202, 70, "claw", {"RAZOR_CLAW": 1}, "a Razor Claw"),
    # Old Cemetery (TR33 east of the crop field)
    (CTS, 178, 77, "tr33", *_TR("TM114", "Shadow Ball")), (CTS, 157, 79, "doll", {"POKE_DOLL": 1}, "a Poke Doll"),
    (CTS, 165, 72, "bell", {"SOOTHE_BELL": 1}, "a Soothe Bell"),
    # Giant's Foot (TR58 in the east ruins' top corner)
    (CTE, 7, 133, "tr58", *_TR("TM094", "Dark Pulse")), (CTS, 263, 18, "band", {"BINDING_BAND": 1}, "a Binding Band"),
    (CTE, 0, 140, "iron", {"IRON_BALL": 1}, "an Iron Ball"), (CTE, 16, 152, "barb", {"POISON_BARB": 1}, "a Poison Barb"),
    # Frigid Sea (TR03 and the Dive Ball on the island, the Shell Bell in the cave nook by Three-Point Pass)
    (CTE, 129, 70, "tr03", *_TR("TM142", "Hydro Pump")), (CTE, 139, 89, "dive", {"DIVE_BALL": 1}, "a Dive Ball"),
    (CTE, 69, 114, "shell", {"SHELL_BELL": 1}, "a Shell Bell"),
    # Three-Point Pass (behind the Split-Decision Ruins' pillars)
    (CTE, 87, 129, "tr24", *_TR("TM156", "Outrage")), (CTE, 86, 122, "tr09", *_TR("TM166", "Thunder")),
    # Ballimere Lake (TR65 on the lake's island, TR20 by Spiritomb's grave), Lakeside Cave, Dyna Tree Hill
    (CTS, 150, 208, "tr65", *_TR("TM119", "Energy Ball")), (CTS, 233, 194, "tr20", *_TR("TM103", "Substitute")),
    (CTS, 132, 138, "prism", {"PRISM_SCALE": 1}, "a Prism Scale"), (CTS, 141, 180, "metronome", {"METRONOME": 1}, "a Metronome"),
    (CTS, 227, 248, "ppup2", {"PP_UP": 1}, "a PP Up"), (CTS, 122, 241, "candy3", {"RARE_CANDY": 1}, "a Rare Candy"),
    (CTS, 112, 223, "dawn", {"DAWN_STONE": 1}, "a Dawn Stone"), (CTS, 154, 226, "cap2", {"BOTTLE_CAP": 1}, "a Bottle Cap"),
    (CTS, 131, 224, "chipped", {"CHIPPED_POT": 1}, "a Chipped Pot"),
    (CTS, 264, 164, "shiny", {"SHINY_STONE": 1}, "a Shiny Stone"), (CTS, 169, 189, "tr66", *_TR("TM164", "Brave Bird")),
)
for _m, _x, _y, _f, _g, _nm in TUNDRA_BALLS:
    _ball(_m, _x, _y, "gl_ct_ball_" + _f, _g, _nm)
# The Roaring-Sea Caves' twig weaver (Shield's z_wr0311_OLD02_F, by TR92): fifteen Galarica Twigs for a Galarica Wreath
# (G3 12-14).
_add(CTE, 25, 63, _ev("Old woman", STAND_INS["tr0154_00_oldF"], {   # (old2f: no sheet yet)
    "world": "galar_story", "lines": ["Old woman: A wreath of Galarica Twigs, on a Galarian Slowpoke's head... a fine sight."],
    "twig_trade": {"need": 15, "give": "GALARICA_WREATH", "flag": "gl_ct_wreath",
                   "short": ["Old woman: {need} Galarica Twigs, dear, and I'll weave you a wreath. (You have {have}.)"],
                   "thanks": ["Old woman: There. A Galarica Wreath, as good as any I've made."],
                   "done": ["Old woman: Crown a Galarian Slowpoke with that Wreath, dear."]}}))

# Dynite Ore glinting round the tundra (eight, beside Shield's first item balls - the balls keep their spots): enough
# for the seeds.
_ORE = [(CTN, it) for it in GEO["CROWN_TUNDRA_NORTH"]["items"] if not it.get("hidden")][:5] + \
       [(CTS, it) for it in GEO["CROWN_TUNDRA_SOUTH"]["items"] if not it.get("hidden")][:3]
for _i, (_m, _it) in enumerate(_ORE, 1):
    _add(_m, _it["x"], _it["y"], _ev("Glint", BALL, {"lines": ["You found a Dynite Ore!"], "gift_item": {"DYNITE_ORE": 1},
                                                     "flag": "gl_ct_ore_%d" % _i}, ["not:gl_ct_ore_%d" % _i], no_tag=True))

# Plant the seeds: Snowslide Slope's field (Iceroot: Glastrier) or the Old Cemetery's (Shaderoot: Spectrier) - one only.
for _m, _x, _y, _val, _carrot, _steed in ((CTN, 200, 163, "ice", "Iceroot", "Glastrier"),
                                          (CTS, 171, 74, "shadow", "Shaderoot", "Spectrier")):
    _add(_m, _x, _y, [_ev("Field", "unseen", {"lines": [
        "(A little crop field. Plant the Carrot Seeds here?)",
        "Calyrex (appearing): Seeds sown here will grow a %s Carrot - it will lure %s. Once planted, there is no going"
        " back. Are you sure?" % (_carrot, _steed)],
        "choose": {"flag": "gl_ct_steed", "ask": "Plant the seeds here?", "choices": [{"text": "Plant them here", "value": _val}],
                   "done": ["(Calyrex sings and dances... and a single %s Carrot sprouts!)" % _carrot,
                            "You got the %s Carrot!" % _carrot,
                            "(Something huge thunders past toward Freezington, drawn by the smell!)"]}},
        ["gl_ct_seeds", "not:gl_ct_steed"], no_tag=True),
        _say("Field", "(A little crop field.)", _look="unseen", no_tag=True, condition=["gl_ct_steed"])])

# The steed in Freezington: beat it; it leaves its Mane Hair; Calyrex makes a Radiant Petal; Peony weaves the Reins.
_add(CTN, 70, 177, [o for _val, _pid in (("ice", GLASTRIER), ("shadow", SPECTRIER))
                    for o in _ct_boss("Steed", _pid, "gl_ct_steed_beat", "steed",
                                      ["(The steed rampages through the village... and turns on you!)"],
                                      ["gl_ct_steed", "world:galar_story:steed:" + _val])])
_add(CTN, 71, 178, [_ev("Mane hair", BALL, {"lines": ["(Calyrex calls out - its steed gallops off into the hills.)",
                                                       "(It left a tuft of its mane behind.)", "You got the %s!" % _h.replace("_", " ").title()],
                                             "gift_item": {_h: 1}, "flag": "gl_ct_hair"},
                        ["gl_ct_steed_beat", "not:gl_ct_hair", "world:galar_story:steed:" + _v], no_tag=True)
                    for _v, _h in (("ice", "WHITE_MANE_HAIR"), ("shadow", "BLACK_MANE_HAIR"))])
_add(CTN, 62, 175, [_ev("Calyrex", "mon:%d" % CALYREX, {"lines": [
    "Calyrex: You drove off my steed without harm to anyone. Thank you.",
    "Calyrex: To ride it again, I need the Reins of Unity, woven from its mane and a special blossom. I have strength"
    " enough to make the blossom...", "You got the Radiant Petal!",
    "Calyrex: The Mayor's family once wove the Reins. Take the hair and the petal to him."],
    "gift_item": {"RADIANT_PETAL": 1}, "flag": "gl_ct_petal"}, ["gl_ct_hair", "not:gl_ct_petal"], no_tag=True)])
_add(_my, 6, 5, [_ev("Peony", PEONY, {"lines": [
    "Mayor: Weave the Reins of Unity? I'll try... no, it's no good. My hands aren't what they were.",
    "Peony: Oi, Mayor, your hot water's out! ...What's all this? Weaving? Give it here!",
    "(Peony weaves the hair and the petal together without a second thought. They're perfect.)",
    "You got the Reins of Unity!",
    "Calyrex (through Peony): My steed waits at the Crown Shrine, atop the mountain. Meet me there."],
    "take_item": {"WHITE_MANE_HAIR": 1, "BLACK_MANE_HAIR": 1, "RADIANT_PETAL": 1},
    "gift_item": {"REINS_OF_UNITY": 1}, "flag": "gl_ct_reins"}, ["gl_ct_petal", "not:gl_ct_reins"])])

# The Crown Shrine (Shield's d0701): the carrot in the basket (DAIZA, 8,26); Calyrex rides its steed - catch it.
_sh = CTN["rooms"]["shrine"]
_add(_sh, 10, 26, _ev("Calyrex", "mon:%d" % CALYREX, {"lines": [
    "Calyrex: You came. Put the carrot in the basket by the stable, then hide with me.",
    "(The steed trots in, drawn by the carrot... Calyrex leaps onto its back with the Reins of Unity!)",
    "Calyrex: At last - my true form. Thank you for believing in me.",
    "Calyrex: One last thing: prove your strength once more, and I will join you.",
    "(Calyrex sends Peony home to the Freeze Inn.)"], "flag": "gl_ct_fused"},
    ["gl_ct_reins", "not:gl_ct_fused"], no_tag=True))
_add(_sh, 18, 20, [_ev("Calyrex", "mon:%d" % _rid, {
    "lines": ["(Calyrex, the King of Bountiful Harvests, stands tall on its steed!)"],
    "world": "galar_story", "wild_fixed": [_rid, lv], "catch_flag": "gl_ct_calyrex"},
    ["gl_ct_fused", "not:gl_ct_calyrex", "world:galar_story:steed:" + _val, c], no_tag=True)
    for _val, _rid in (("ice", ICE_RIDER), ("shadow", SHADOW_RIDER))
    for lv, c in ((CT_LV["rider"][0], LOW), (CT_LV["rider"][1], HIGH))])


# ============================================================================== 11c: the Regis, the birds, the Swords (12-07)
# Bulbapedia, The Crown Tundra parts 3-4 (Legendary Clues 2 and 3, Sonia's Swords of Justice), Jordan's cards 12-07:
# the birds walk their areas and come back till caught; 20 footprints each; Spiritomb after 32 trainers beaten.
CT_LV.update({"regi": (34, 70), "bird": (34, 70), "sword": (34, 70), "keldeo": (36, 65), "tomb": (34, 65)})
_CT_KEY = {id(CTN): "CROWN_TUNDRA_NORTH", id(CTS): "CROWN_TUNDRA_SOUTH", id(CTE): "CROWN_TUNDRA_EAST"}


def _ct_spot(m, x, y, taken=()):
    """The open tile nearest (x, y) on a tundra part that you can walk to from the station."""
    ox, oz = GEO[_CT_KEY[id(m)]]["origin"]
    return min(((a, b) for b, r in enumerate(m["art"]) for a, c in enumerate(r)
                if c in OPEN and (a + ox, b + oz) in CT_REACH and (a, b) not in taken),
               key=lambda t: abs(t[0] - x) + abs(t[1] - y))


def _wild_opts(text, pid, flag, which, lines, cond, look=None):
    """A legend you can battle again and again till you catch it: its Gym Challenge level, its post-game one."""
    lo, hi = CT_LV[which]
    return [_ev(text, look or "mon:%d" % pid, {"lines": list(lines), "world": "galar_story", "wild_fixed": [pid, lv],
                                                "catch_flag": flag},
                list(cond) + ["not:" + flag, c], no_tag=True) for lv, c in ((lo, LOW), (hi, HIGH))]


# The Regis (Legendary Clue 2): four ruins, each door sealed by its own riddle; inside, step on every panel (Shield's
# RegiPanel spots), then the statue wakes. Split-Decision: one of Regieleki or Regidrago, your pick, for good.
REGIROCK, REGICE, REGISTEEL, REGIELEKI, REGIDRAGO = 377, 378, 379, 894, 895
_REGI_DOORS = (
    (CTS, "ROCK_PEAK_RUINS", "rock", ["world:galar_story:lead_holds:EVERSTONE"],
     ["(Words are carved on the door: 'The one who leads must carry a stone that never changes.')"],
     ["(The Pokemon at the front of your party holds an Everstone... The door rumbles open!)"]),
    (CTN, "ICEBERG_RUINS", "iceberg", ["party_first:615"],
     ["(Words are carved on the door: 'Let the one who leads be a crystal of snow.')"],
     ["(Your Cryogonal glitters at the front of your party... The door rumbles open!)"]),
    (CTS, "IRON_RUINS", "iron", [],
     ["(Words are carved on the door: 'Sing out with a whistle.')"],
     ["(Words are carved on the door: 'Sing out with a whistle.')", "(You whistle a tune... The door rumbles open!)"]),
    (CTE, "SPLIT_DECISION_RUINS", "split", ["party_has:377", "party_has:378", "party_has:379"],
     ["(Words are carved on the door: 'Rock, ice and iron, come together.')"],
     ["(Regirock, Regice and Registeel stir in their Poke Balls... The door rumbles open!)"]),
)
for _m, _rk, _rn, _cond, _shut, _opened in _REGI_DOORS:
    _dx, _dy = _door_of(_CT_KEY[id(_m)], _rk)
    _m.setdefault("barred", []).append({"tiles": [[_dx, _dy]], "look": "unseen", "lines": _shut,
                                        "until": {"flag_condition": "gl_ct_%s_open" % _rn},
                                        "open_with": {"condition": _cond, "flag": "gl_ct_%s_open" % _rn, "lines": _opened}})
    _rm = _m["rooms"][_rn]
    _pans = [(t["x"], t["y"]) for t in GEO[_rk]["triggers"] if "_PanelPos_" in t["id"]]
    _rm.setdefault("scenes", [])
    for _i, (_px, _py) in enumerate(_pans, 1):
        _rm["scenes"].append({"trigger": {"zone": [_px, _py, _px, _py]}, "flag": "gl_ct_%s_p%d" % (_rn, _i), "cast": [],
                              "call": ["(The panel under your feet lights up!)"]})
    _lit = ["gl_ct_%s_p%d" % (_rn, _i) for _i in range(1, len(_pans) + 1)]
    if _rn != "split":
        _pid = {"rock": REGIROCK, "iceberg": REGICE, "iron": REGISTEEL}[_rn]
        _nm = {"rock": "Regirock", "iceberg": "Regice", "iron": "Registeel"}[_rn]
        _add(_rm, 10, 3, _wild_opts(_nm, _pid, "gl_ct_" + _nm.lower(), "regi",
                                    ["(Every panel shines... The statue's eyes flash. It's moving!)"], _lit) +
             [_say("Statue", "(A great statue, its patterned face dark. The panels on the floor are dim.)", _look="unseen",
                   no_tag=True, condition=[{"any": ["not:" + f for f in _lit]}]),
              _say("Statue", "(Only an empty pedestal now.)", _look="unseen", no_tag=True,
                   condition=["gl_ct_" + _nm.lower()])])
    else:
        _add(_rm, 10, 3, [
            _ev("Statue", "unseen", {"lines": ["(Every panel shines... Two shapes stir in the stone. Only one can wake.)"],
                                     "choose": {"flag": "gl_ct_split_pick", "ask": "Which one will you wake?", "choices": [
                                         {"text": "Regieleki", "value": "eleki"}, {"text": "Regidrago", "value": "drago"}],
                                         "done": ["(The other shape crumbles back into the stone.)"]}},
                _lit + ["not:gl_ct_split_pick"], no_tag=True)] +
            [o for _v, _pid, _nm in (("eleki", REGIELEKI, "Regieleki"), ("drago", REGIDRAGO, "Regidrago"))
             for o in _wild_opts(_nm, _pid, "gl_ct_" + _nm.lower(), "regi", ["(The statue's eyes flash. It's moving!)"],
                                 _lit + ["world:galar_story:flag:gl_ct_split_pick:" + _v])] +
            [_say("Statue", "(Two shapes are carved together in the stone. The panels on the floor are dim.)",
                  _look="unseen", no_tag=True, condition=[{"any": ["not:" + f for f in _lit]}]),
             _say("Statue", "(Only an empty pedestal now.)", _look="unseen", no_tag=True,
                  condition=[{"any": ["gl_ct_regieleki", "gl_ct_regidrago"]}])])

# The birds (Legendary Clue 3): at Dyna Tree Hill three birds land on the red tree, then scatter - Articuno to the
# Snowslide Slope, Zapdos to the Wild Area round Lake Axewell, Moltres to the Isle of Armor by the station. Each walks
# its patch (Jordan 12-07: "they travel in a path around their areas") and fights you again till caught.
ARTICUNO_G, ZAPDOS_G, MOLTRES_G = 2027, 2028, 2029
CTS.setdefault("scenes", []).append(
    {"trigger": {"zone": [192, 184, 204, 196]}, "condition": ["gl_ct_inn", "not:gl_ct_birds"], "flag": "gl_ct_birds",
     "cast": [], "call": ["(A huge red tree crowns the hill. Three great birds swoop down onto its branches...)",
                          "(They look nothing like the birds in the old stories - dark, fierce, strange.)",
                          "(With a cry they scatter: one into the snow, one toward the Wild Area, one over the sea.)"]})


def _bird(m, xy, pid, name, flag, walk=(6, 6)):
    x, y = xy
    _add(m, x, y, _wild_opts(name, pid, flag, "bird", ["(%s spots you and swoops!)" % name], ["gl_ct_birds"]))
    m.setdefault("moves", {})["%d,%d" % (x, y)] = {"m": "wander", "r": list(walk)}


def _open_near(m, x, y):
    return min(_open(m), key=lambda t: abs(t[0] - x) + abs(t[1] - y))


_bird(CTN, _ct_spot(CTN, 167, 144), ARTICUNO_G, "Articuno", "gl_ct_articuno")
_bird(WA, _open_near(WA, 154, 109), ZAPDOS_G, "Zapdos", "gl_ct_zapdos")
_bird(IS, _open_near(IS, 133, 90), MOLTRES_G, "Moltres", "gl_ct_moltres")

# Peony's thanks for Clues 2 and 3, at the inn (his list, before his everyday line).
_innp = next(o for o in _inn["people"] if isinstance(o, list) and any(p.get("text") == "Peony" for p in o))
_innp[-1:-1] = [
    _ev("Peony", PEONY, {"lines": ["Peony: Giants sleeping in ruins - and you woke one up and caught it?! Legendary Clue 2,"
                                   " solved!"], "flag": "gl_ct_clue2"},
        [{"any": ["gl_ct_regieleki", "gl_ct_regidrago"]}, "not:gl_ct_clue2"]),
    _ev("Peony", PEONY, {"lines": ["Peony: All three birds from the red tree?! Legendary Clue 3, done and dusted!",
                                   "Peony: You're the best expedition chief a fella could ask for!"], "flag": "gl_ct_clue3"},
        ["gl_ct_articuno", "gl_ct_zapdos", "gl_ct_moltres", "not:gl_ct_clue3"]),
]

# Peony's calls (G5 12-14): once a Legendary Clue's done, your Rotom Phone rings out on the tundra - Peony, wanting you
# back at the Freeze Inn to hear all about it. Heard once, wherever on the tundra you next step out.
_CALLS = (("gl_ct_call1", ["gl_ct_calyrex", "not:gl_ct_clue1"],
           ["Peony: You caught the King of Bountiful Harvests?! Ultra-mega-WOW! Get yourself back to the inn, chief!"]),
          ("gl_ct_call2", [{"any": ["gl_ct_regieleki", "gl_ct_regidrago"]}, "not:gl_ct_clue2"],
           ["Peony: The fella at the ruins says the last giant's woken up and gone off with you! Come tell me about it!"]),
          ("gl_ct_call3", ["gl_ct_articuno", "gl_ct_zapdos", "gl_ct_moltres", "not:gl_ct_clue3"],
           ["Peony: All three of those birds?! You're a legend yourself! Inn. Now. I want the whole story!"]))
for _m in (CTN, CTS, CTE):
    _m.setdefault("scenes", []).extend(
        {"trigger": "enter", "condition": list(_c), "flag": _f, "cast": [],
         "call": ["(Your Rotom Phone is ringing... It's Peony!)"] + list(_l)} for _f, _c, _l in _CALLS)

# The Swords of Justice (Sonia, Frostpoint Field): 20 footprints each (Jordan 12-07, condensed from the game's 50), taken
# from Shield's own footprint spots; once you've 20, Sonia works out where it is.
COBALION, TERRAKION, VIRIZION, KELDEO, SPIRITOMB = 638, 639, 640, 647, 442
_SWORDS = (("virizion", "BIRIZION", VIRIZION, "Virizion", CTS, (155, 52), "the Giant's Bed", "EXP_CANDY_S"),
           ("cobalion", "KOBARUON", COBALION, "Cobalion", CTE, (119, 80), "the Frigid Sea", "EXP_CANDY_M"),
           ("terrakion", "TERAKION", TERRAKION, "Terrakion", CTS, (254, 154), "Lakeside Cave", "EXP_CANDY_L"))
_sx, _sy = 55, 178
_add(CTN, _sx, _sy, [
    _ev("Sonia", SONIA, {"lines": [
        "Sonia: Oh! Fancy meeting you here! I'm researching a legend - three Pokemon who protect other Pokemon.",
        "Sonia: The Swords of Justice! Their footprints are all over the tundra. Find twenty of one kind and I'll work out"
        " where it's hiding."], "flag": "gl_ct_sonia"}, ["gl_ct_inn", "not:gl_ct_sonia"])] +
    [_ev("Sonia", SONIA, {"lines": ["Sonia: Twenty %s footprints! Let me see... they all lead toward %s. Go!" % (_nm, _pl)],
                          "flag": "gl_ct_sonia_" + _k},
         ["gl_ct_sonia", "world:galar_story:count:gl_ct_fp_%s_:20" % _k, "not:gl_ct_sonia_" + _k])
     for _k, _g, _pid, _nm, _m, _at, _pl, _c in _SWORDS] +
    [_ev("Sonia", SONIA, {"lines": ["Sonia: You caught %s?! Here - take this, for helping my research." % _nm,
                                    "You got an %s!" % _c.replace("_", " ").title().replace("Exp", "Exp.")],
                          "gift_item": {_c: 1}, "flag": "gl_ct_candy_" + _k}, ["gl_ct_" + _k, "not:gl_ct_candy_" + _k])
     for _k, _g, _pid, _nm, _m, _at, _pl, _c in _SWORDS] +
    [_say("Sonia", "Sonia: Keep an eye out for footprints - twenty of a kind and I'll know where to look!", _look=SONIA,
          condition=["gl_ct_sonia"])])
for _k, _g, _pid, _nm, _m, _at, _pl, _c in _SWORDS:
    _x, _y = _ct_spot(_m, *_at)
    _add(_m, _x, _y, _wild_opts(_nm, _pid, "gl_ct_" + _k, "sword", ["(%s stands proud before you!)" % _nm],
                                ["gl_ct_sonia_" + _k]))
# Keldeo: on Ballimere Lake's island once the three Swords are with you (Shield's KELDHIO_BIG spot).
_add(CTS, *_ct_spot(CTS, 145, 219), _wild_opts("Keldeo", KELDEO, "gl_ct_keldeo", "keldeo",
                                               ["(A Pokemon gallops over the water to meet the three Swords... Keldeo!)"],
                                               ["party_has:638", "party_has:639", "party_has:640"]))
# Spiritomb: the Old Cemetery's tombstone - look at it, beat 32 Trainers, look again (Jordan 12-07).
_add(CTS, *_ct_spot(CTS, 162, 70), [
    _ev("Tombstone", "unseen", {"lines": ["(An old tombstone. Something stirs... a voice: 'Bring me the strength of"
                                          " thirty-two Trainers...')"],
                                "world": "galar_story", "count_wins": "gl_ct_tomb_wins"},
        ["not:gl_ct_tomb_wins", "not:gl_ct_spiritomb"], no_tag=True)] +
    _wild_opts("Tombstone", SPIRITOMB, "gl_ct_spiritomb", "tomb", ["(The tombstone shudders... Spiritomb!)"],
               ["world:galar_story:wins_since:gl_ct_tomb_wins:32"], look="unseen") +
    [_say("Tombstone", "(The tombstone is silent. Beat more Trainers and come back.)", _look="unseen", no_tag=True,
          condition=["not:gl_ct_spiritomb"]),
     _say("Tombstone", "(An old, quiet tombstone.)", _look="unseen", no_tag=True, condition=["gl_ct_spiritomb"])])

# The footprints last (zones on open ground, not under anyone): 20 of each, evenly through Shield's spots.
_fp_taken = {}
for _k, _g, _pid, _nm, _m0, _at, _pl, _c in _SWORDS:
    _spots = []
    for _mk, _m in _CT.items():
        for _t in GEO[_mk]["file_gates"]:
            if _g in str(_t.get("id")):
                _xy = _ct_spot(_m, _t["x"], _t["y"], _fp_taken.setdefault(id(_m), set()))
                if abs(_xy[0] - _t["x"]) + abs(_xy[1] - _t["y"]) <= 4:
                    _spots.append((_m, _xy))
                    _fp_taken[id(_m)].add(_xy)
    _pick = [_spots[round(i * (len(_spots) - 1) / 19)] for i in range(20)]
    assert len({(id(a), b) for a, b in _pick}) == 20, (_nm, len(_spots))
    for _i, (_m, (_x, _y)) in enumerate(_pick, 1):
        _m.setdefault("scenes", []).append({"trigger": {"zone": [_x, _y, _x, _y]}, "condition": ["gl_ct_sonia"],
                                            "flag": "gl_ct_fp_%s_%d" % (_k, _i), "cast": [],
                                            "call": ["(Footprints in the snow... %s's! Sonia will want to know.)" % _nm]})


# ============================================================================== 11d: the Galarian Star Tournament (12-07)
# Wyndon Stadium, once you're Champion and Legendary Clue 1 is solved (Jordan 12-07: "Yes, simple"): pick Hop or Marnie,
# three tag Double Battles (Bulbapedia, The Crown Tundra part 7's line-ups; full teams since G5), then enter again for BP.


# (G5 12-14: every entrant's whole team as the games have it - Bulbapedia's Galarian Star Tournament page, three Pokemon
#  each at their own levels with their own moves; Sword's and Shield's own where they differ. Our extract of Shield's file
#  holds no Crown Tundra trainers, so the page stands in for its TRID_*_ST.)
def _gst_full(name, cls, sprite, rows, **kw):
    """rows: "species lv move/move/move/move" (moves as the page has them)."""
    team, levels, moves = [], [], []
    for r in rows:
        sp, lv, mv = r.split(" ", 2)
        team.append(int(sp))
        levels.append(int(lv))
        moves.append([m.strip().upper().replace(" ", "-").replace("'", "") for m in mv.split("/")])
    return dict({"name": name, "class": cls, "sprite": sprite, "team": team, "levels": levels, "team_moves": moves,
                 "rewards": {"balls": 2}}, **kw)


_HOP_ST = {"810": "812 70 Drum Beating/Slam/Knock Off/High Horsepower", "813": "815 70 Gunk Shot/Iron Head/Pyro Ball/Low Sweep",
           "816": "818 70 Snipe Shot/Sucker Punch/Ice Beam/Dark Pulse"}   # (by your starter: Hop's is the one it's weak to)
_HOP_ST_OF = {"810": "813", "813": "816", "816": "810"}


def _hop(legend):
    base = _gst_full("Hop", "PKMN_TRAINER", "hop.png", ["832 69 Cotton Guard/Double Kick/Double-Edge/Headbutt", legend,
                                                         _HOP_ST["816"]])
    base["team_choice"] = {k: [832, int(legend.split()[0]), int(_HOP_ST[v].split()[0])] for k, v in _HOP_ST_OF.items()}
    base["movesets"] = {_HOP_ST[v].split()[0]: _gst_full("", "", "", [_HOP_ST[v]])["team_moves"][0] for v in _HOP_ST}
    base.pop("team_moves")
    base["movesets"]["832"] = ["COTTON-GUARD", "DOUBLE-KICK", "DOUBLE-EDGE", "HEADBUTT"]
    base["movesets"][legend.split()[0]] = _gst_full("", "", "", [legend])["team_moves"][0]
    return base


GST_PARTNER = {("hop", SWORD): _hop("889 70 Crunch/Behemoth Bash/Iron Defense/Play Rough"),
               ("hop", SHIELD): _hop("888 70 Crunch/Behemoth Blade/Swords Dance/Close Combat")}
GST_PARTNER[("marnie", SWORD)] = GST_PARTNER[("marnie", SHIELD)] = _gst_full("Marnie", "PKMN_TRAINER", "marnie.png", [
    "877 73 Aura Wheel/Seed Bomb/Torment/Quick Attack", "560 72 Ice Punch/Thunder Punch/Drain Punch/Crunch",
    "861 74 Spirit Break/Darkest Lariat/Bulk Up/Play Rough"])
_NESSA = _gst_full("Nessa", "GYM_LEADER", "nessa.png", ["768 72 First Impression/Liquidation/Swords Dance/Shadow Claw",
                   "748 73 Baneful Bunker/Recover/Venoshock/Liquidation", "834 74 Liquidation/Jaw Lock/Rock Tomb/Crunch"])
GST_R1 = {SWORD: (_gst_full("Milo", "GYM_LEADER", "milo.png", ["275 72 Leaf Blade/Throat Chop/Body Slam/Fake Out",
                  "421 73 Sunny Day/Solar Beam/Dazzling Gleam/Weather Ball", "841 74 Grav Apple/Dragon Rush/Dragon Dance/Acrobatics"]),
                  _NESSA),
          SHIELD: (_gst_full("Milo", "GYM_LEADER", "milo.png", ["272 72 Seed Bomb/Waterfall/Body Slam/Fake Out",
                   "421 73 Sunny Day/Solar Beam/Dazzling Gleam/Weather Ball", "842 74 Apple Acid/Dragon Pulse/Iron Defense/Recover"]),
                   _NESSA)}
GST_R2 = {SWORD: (_gst_full("Bea", "GYM_LEADER", "bea_fighting_allister_ghost.png", [
                      "701 72 Flying Press/Swords Dance/High Jump Kick/Poison Jab", "870 73 No Retreat/Megahorn/Close Combat/Throat Chop",
                      "68 74 Fire Punch/Knock Off/Cross Chop/Ice Punch"]),
                  _gst_full("Gordie", "GYM_LEADER", "gordie_rock_melony_ice.png", [
                      "213 72 Sticky Web/Stealth Rock/Gastro Acid/Rock Tomb", "248 73 Crunch/Stone Edge/Body Press/Ice Punch",
                      "839 74 Tar Shot/Earthquake/Flare Blitz/Stone Edge"])),
          SHIELD: (_gst_full("Allister", "GYM_LEADER", "sd_allister.png", [
                       "477 72 Shadow Punch/Fire Punch/Ice Punch/Disable", "864 73 Hex/Strength Sap/Ancient Power/Amnesia",
                       "94 74 Shadow Ball/Sludge Bomb/Dark Pulse/Hypnosis"]),
                   _gst_full("Melony", "GYM_LEADER", "sd_melony.png", [
                       "866 72 Freeze-Dry/Psychic/Energy Ball/Nasty Plot", "555 73 Flare Blitz/Icicle Crash/Stone Edge/Earthquake",
                       "131 74 Blizzard/Hydro Pump/Thunder/Life Dew"]))}
_RAIHAN = _gst_full("Raihan", "GYM_LEADER", "raihan.png", ["330 75 Sandstorm/Dragon Claw/Earthquake/Crunch",
                    "706 74 Life Dew/Thunder/Hydro Pump/Sludge Bomb", "884 76 Dragon Claw/Iron Head/Stone Edge/Body Press"])
GST_FINAL = {"hop": (_gst_full("Leon", "CHAMPION", "leon.png", ["681 80 King's Shield/Shadow Ball/Sacred Sword/Steel Beam",
                     "887 78 Shadow Ball/Flamethrower/Thunderbolt/Draco Meteor", "6 80 Fire Blast/Air Slash/Solar Beam/Ancient Power"]),
                     _RAIHAN),
             "marnie": (_gst_full("Piers", "GYM_LEADER", "piers.png", ["435 73 Sucker Punch/Screech/Toxic/Snarl",
                        "849 73 Overdrive/Sludge Bomb/Taunt/Venom Drench", "862 74 Obstruct/Throat Chop/Counter/Shadow Claw"]),
                        _RAIHAN)}
GST_OPEN = ["beat_galar_champion", "gl_ct_clue1"]
GST_FLAGS = ["gl_gst_r1", "gl_gst_r2", "gl_gst_r3", "gl_gst_paid", "gl_gst_partner"]


def _gst_fight(flag, pk, foes, lines, won, cond, side=SWORD):
    a, b = foes
    battle = dict(a, is_boss_battle=True, battle_options={"double": True, "partner": GST_PARTNER[(pk, side)], "second_trainer": b},
                  dialogue={"player_won": list(won), "player_lost": ["%s: Good match! Try again any time." % a["name"]]})
    return _ev("Receptionist", STAFF, {"lines": list(lines), "flag": flag, "heal": True, "battle": battle},
               list(cond) + ["world:galar_story:flag:gl_gst_partner:" + pk, "not:" + flag, side])


_gst = [_ev("Receptionist", STAFF, {"lines": [
    "Receptionist: Welcome to the Galarian Star Tournament! Champions, Gym Leaders and friends, battling in pairs!",
    "Receptionist: Who'll be your partner?"],
    "choose": {"flag": "gl_gst_partner", "ask": "Pick your partner",
               "choices": [{"text": "Hop", "value": "hop"}, {"text": "Marnie", "value": "marnie"}],
               "done": ["Receptionist: A fine team! Talk to me when you're ready for the first round."]}},
    GST_OPEN + ["not:gl_gst_partner"])]
for _pk in ("hop", "marnie"):
    for _side in (SWORD, SHIELD):
        _gst.append(_gst_fight("gl_gst_r1", _pk, GST_R1[_side], ["Receptionist: Round one: Milo and Nessa! Off you go!"],
                               ["Milo: Well, that's us out! You two make a grand pair."], GST_OPEN, _side))
    for _side in (SWORD, SHIELD):
        _a, _b = GST_R2[_side]
        _gst.append(_gst_fight("gl_gst_r2", _pk, GST_R2[_side],
                               ["Receptionist: The semi-final: %s and %s!" % (_a["name"], _b["name"])],
                               ["%s: ...We lost. You were the stronger pair." % _a["name"]], GST_OPEN + ["gl_gst_r1"], _side))
    for _side in (SWORD, SHIELD):
        _a, _b = GST_FINAL[_pk]
        _gst.append(_gst_fight("gl_gst_r3", _pk, GST_FINAL[_pk],
                               ["Receptionist: The final! %s and %s await!" % (_a["name"], _b["name"])],
                               ["%s: What a final! The Star Tournament's yours!" % _a["name"]], GST_OPEN + ["gl_gst_r2"], _side))
_gst += [
    _ev("Receptionist", STAFF, {"lines": ["Receptionist: Champions of the Galarian Star Tournament! Congratulations!"],
                                "world": "galar_story", "bp": 10, "flag": "gl_gst_paid",
                                "also_flag": "gl_gst_won"},
        GST_OPEN + ["gl_gst_r3", "not:gl_gst_paid"]),
    _ev("Receptionist", STAFF, {"lines": ["Receptionist: Enter again? The bracket's reset - pick your partner when you're"
                                          " ready!"], "unset_flags": list(GST_FLAGS)}, GST_OPEN + ["gl_gst_paid"]),
    _say("Receptionist", "Receptionist: The Galarian Star Tournament - for Champions only, I'm afraid. And Peony's been"
         " asking for you up on the Crown Tundra...", _look=STAFF,
         condition=[{"any": ["not:beat_galar_champion", "not:gl_ct_clue1"]}]),
]
_add(_wsl, 24, 5, _gst)
