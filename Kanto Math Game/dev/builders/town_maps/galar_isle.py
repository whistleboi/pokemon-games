"""Galar batch 10 (12-07): the Isle of Armor, walkable (Shield's wr02 maps: galar_geo.json's ISLE_OF_ARMOR_SOUTH / _NORTH
and their rooms). exec'd in galar.py's namespace just before its MAPS dict, so every helper there (_base, _room, _door,
_link, _add, _say, _ev, _both ...) is in reach; it adds IS (ISLE_OF_ARMOR: the Fields of Honor, the station and the
Master Dojo) and IN (ISLE_OF_ARMOR_NORTH: the rest of the island and the Towers of Two Fists).

Timing (Jordan 12-07, "Like Shield"): the train runs once you've signed up for the Gym Challenge in Motostoke - catch
the Galarian Slowpoke loafing at Wedgehurst station (it comes back till it's caught), then the ticket man lets you
board. The island is low-level before the Champion ("early" in galar_area_data.json), high after.
"""
KEYS["ISLE_OF_ARMOR_SOUTH"] = "ISLE_OF_ARMOR"
OUTSIDE = OUTSIDE + ("ISLE_OF_ARMOR_SOUTH", "ISLE_OF_ARMOR_NORTH")
IOA_SLOWPOKE = 2022   # (Galarian Slowpoke)

IS = _base("ISLE_OF_ARMOR_SOUTH")
IN = _base("ISLE_OF_ARMOR_NORTH")
_letters = iter(LETTERS)
_isd = _door_of("ISLE_OF_ARMOR_SOUTH", "ARMOR_STATION")
_door(IS, *_isd, "station", "station", _letters)
_idd = _door_of("ISLE_OF_ARMOR_SOUTH", "MASTER_DOJO")
_door(IS, *_idd, "dojo", "dojo", _letters)
IS["rooms"] = {"station": _room("ARMOR_STATION", _isd),
               "dojo": _room("MASTER_DOJO", _idd, links=[("MASTER_DOJO_2", "court")]),
               "court": _room("MASTER_DOJO_2", _idd, links=[("MASTER_DOJO", "dojo")])}
IS["labels"] = {"station": "ARMOR STATION", "dojo": "MASTER DOJO"}

# The Towers of Two Fists on the north side: five floors each, the stairs up at (10,2), down at (13,10).
_letters = iter(LETTERS)
IN["rooms"] = {}
for _tk, _tn, _kind in (("TOWER_OF_WATERS", "waters", "tower"), ("TOWER_OF_DARKNESS", "darkness", "sprout")):
    _td = _door_of("ISLE_OF_ARMOR_NORTH", _tk + "_1")
    _door(IN, *_td, _kind, _tn + "_1", _letters)
    for _i in range(1, 6):
        _lk = ([(_tk + "_%d" % (_i - 1), _tn + "_%d" % (_i - 1))] if _i > 1 else []) + \
              ([(_tk + "_%d" % (_i + 1), _tn + "_%d" % (_i + 1))] if _i < 5 else [])
        IN["rooms"][_tn + "_%d" % _i] = _room(_tk + "_%d" % _i, _td, links=_lk)
IN["labels"] = {"tower": "TOWER OF WATERS", "sprout": "TOWER OF DARKNESS"}
_link("ISLE_OF_ARMOR_NORTH", IN, "ISLE_OF_ARMOR_SOUTH", IS)


def _isle_trim():
    """Keep only the north/south crossings you can walk to from the station: the file's shared line also runs along
    shore bits that only touch across the water."""
    import collections
    mp = {"ISLE_OF_ARMOR_NORTH": IN, "ISLE_OF_ARMOR_SOUTH": IS}
    world = {}
    for k, m in mp.items():
        ox, oz = GEO[k]["origin"]
        for y, r in enumerate(m["art"]):
            for x, c in enumerate(r):
                world[(x + ox, y + oz)] = (k, x, y, c)
    ox, oz = GEO["ISLE_OF_ARMOR_SOUTH"]["origin"]
    start = (_isd[0] + ox, _isd[1] + 1 + oz)
    seen, todo = {start}, collections.deque([start])
    while todo:
        x, y = todo.popleft()
        for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if n not in seen and n in world and world[n][3] in OPEN + "^v":
                seen.add(n)
                todo.append(n)
    for k, m in mp.items():
        ox, oz = GEO[k]["origin"]
        for xy in list(m["edge_to"]):
            x, y = map(int, xy.split(","))
            if (x + ox, y + oz) not in seen:
                m["art"][y][x] = "."
                del m["edge_to"][xy]


_isle_trim()

# Armor Station: the shop, the nurse, and the train home.
_as = IS["rooms"]["station"]
_add(_as, 10, 2, {"text": "Shop", "action": "SHOP", "_look": STAND_INS["tr0142_00_clerkM"]})
_add(_as, 7, 2, {"text": "Nurse", "action": "HEAL", "_look": STAND_INS["tr0138_00_pc"]})
_add(_as, 4, 4, _ev("Ticket man", RAILMAN, {"lines": ["Ticket man: Back to the mainland? All aboard for Wedgehurst!"],
                                             "travel": "WEDGEHURST", "land": ["station", 10, 5]}))
_add(_as, 2, 2, _say("Gentleman", "Gentleman: The whole island's a training ground. Even the Pokemon here look"
                     " like they've been doing push-ups!", _look=STAND_INS["tr0153_00_oldM"]))

# Wedgehurst station: the Galarian Slowpoke on the platform, then the Armor Pass (Bulbapedia, The Isle of Armor part 1).
_wst = WH["rooms"]["station"]
_add(_wst, 2, 3, _ev("Slowpoke", "mon:%d" % IOA_SLOWPOKE,
                     {"lines": ["(A Slowpoke with a yellow-tipped head is lazing on the platform, blocking the trains...)",
                                "(It yawns and turns to face you!)"],
                      "world": "galar_story", "wild_fixed": [IOA_SLOWPOKE, 12], "catch_flag": "gl_ioa_slowpoke"},
                     ["gl_registered", "not:gl_ioa_slowpoke"], no_tag=True))
_add(_wst, 7, 2, [
    _say("Ticket man", "Ticket man: That Slowpoke's been dozing on the platform all week - the trains can't get"
         " past! Could you catch it for us? It'll keep wandering back till somebody does.", _look=RAILMAN,
         condition=["gl_registered", "not:gl_ioa_slowpoke"]),
    _ev("Ticket man", RAILMAN, {"lines": ["Ticket man: You caught the Slowpoke! The line's clear, thank you.",
                                          "Ticket man: Oh, you've an Armor Pass! The train to the Isle of Armor"
                                          " leaves right away. All aboard!"],
                                "travel": "ISLE_OF_ARMOR", "land": ["station", 10, 5]}, ["gl_ioa_slowpoke"]),
])
