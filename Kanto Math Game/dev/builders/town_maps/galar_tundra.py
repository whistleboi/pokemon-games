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
PEONY, PEONIA = "sheet:kx_wulfric.png", "sheet:kx_punk_f.png"           # (stand-ins till their sheets)
MAYOR, LAIR_SCI = "sheet:kx_ramos.png", "sheet:kx_scientist_f.png"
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
_add(_lr, 7, 6, [_say("Scientist", "Scientist: Have a lovely Dynamax Adventure! The desk's right there when you're ready.",
                      _look=LAIR_SCI, condition=["gl_ct_lair"])])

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
# Dynite Ore glinting round the tundra (eight, where Shield's first item balls lie): enough for the seeds.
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
