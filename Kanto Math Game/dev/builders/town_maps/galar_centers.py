# Galar's Pokemon Centers (12-07, Region Checklist "Centers / Marts from one builder, each town's own people"). Run by
# galar.py (exec, sharing its helpers) after the rooms are built. Every Center room is Shield's own (galar_geo.json); this
# adds the people the file has there that the rooms lacked:
#   the second clerk in the big cities' Centers (the file's SHOP02), with that Center's own shelf - Bulbapedia's town
#     pages (sources/galar): Motostoke's two, Hammerlocke's three, Wyndon's two; the TMs by move (assets/data/tms.json);
#   Hammerlocke's middle Center's League Staff and its BP exchange (src/world/battle_points.py "swsh_hammerlocke");
#   the townsfolk at their own spots, each a line about their town.
# Every townsperson the file has in a Center now stands there (12-07): the last eight on Jordan's sheets or an older
# game's class as their stand-in look (galar.py STAND_INS).
_CENTER_ROOM = {"MOTOSTOKE_CENTER": (MO, "center"), "MOTOSTOKE_CENTER_2": (MO, "center_2"),
                "TURFFIELD_CENTER": (TF, "center"), "HULBURY_CENTER": (HU, "center"),
                "HAMMERLOCKE_CENTER": (HL, "center"), "HAMMERLOCKE_CENTER_2": (HL, "center_2"),
                "HAMMERLOCKE_CENTER_3": (HL, "center_3"), "WYNDON_CENTER": (WY, "center"),
                "WYNDON_CENTER_2": (WY, "center_2"), "BALLONLEA_CENTER": (BL, "center"),
                "SPIKEMUTH_CENTER": (SP, "center")}
_TMS = {d.get("move"): k for k, d in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..",
                                                                 "assets", "data", "tms.json"), encoding="utf-8")).items()}


def _tm(move, price):
    return "%s$%d" % (_TMS[move], price)


SECOND_CLERK = {   # (geo room: its line, its shelf - "ITEM$price", the game's prices)
    "MOTOSTOKE_CENTER": ("Clerk: This counter's got Motostoke's specials. Handy for a new Challenger!",
                         ["HEAL_BALL$300", "NET_BALL$1000", "NEST_BALL$1000", "X_ATTACK$1000", "X_DEFENSE$2000",
                          "X_SP_ATK$1000", "X_SP_DEF$2000"]),
    "MOTOSTOKE_CENTER_2": ("Clerk: Moves for the battles ahead - every one a TM.",
                           [_tm(m, 10000) for m in ("FALSE-SWIPE", "ROUND", "LIGHT-SCREEN", "REFLECT", "SAFEGUARD",
                                                    "PROTECT", "HELPING-HAND")]),
    "HAMMERLOCKE_CENTER": ("Clerk: Weather and more! Hammerlocke's west counter sells these TMs.",
                           [_tm(m, 10000) for m in ("BULLET-SEED", "FIRE-SPIN", "BRINE", "THIEF", "SANDSTORM",
                                                    "RAIN-DANCE", "SUNNY-DAY", "HAIL")]),
    "HAMMERLOCKE_CENTER_2": ("Clerk: Special Poke Balls and battle items - a city this old has seen every kind.",
                             ["DIVE_BALL$1000", "DUSK_BALL$1000", "TIMER_BALL$1000", "X_SPEED$1000", "X_ACCURACY$1000",
                              "GUARD_SPEC$1500", "DIRE_HIT$1000"]),
    "HAMMERLOCKE_CENTER_3": ("Clerk: Our east counter's TMs. Strong moves for the road to Wyndon.",
                             [_tm("MEGA-PUNCH", 10000), _tm("MEGA-KICK", 40000)]
                             + [_tm(m, 30000) for m in ("THUNDER-FANG", "ICE-FANG", "FIRE-FANG", "WEATHER-BALL")]
                             + [_tm(m, 20000) for m in ("GRASSY-TERRAIN", "MISTY-TERRAIN", "ELECTRIC-TERRAIN",
                                                        "PSYCHIC-TERRAIN")]),
    "WYNDON_CENTER": ("Clerk: The best of the best, for Trainers who've come all the way to Wyndon.",
                      ["LUXURY_BALL$3000", "QUICK_BALL$1000", "REPEAT_BALL$1000", "HP_UP$10000", "PROTEIN$10000",
                       "IRON$10000", "CALCIUM$10000", "ZINC$10000", "CARBOS$10000"]),
    "WYNDON_CENTER_2": ("Clerk: The strongest TMs in Galar. Priced to match!",
                        [_tm(m, 50000) for m in ("FIRE-PUNCH", "ICE-PUNCH", "THUNDER-PUNCH", "DRAIN-PUNCH", "SOLAR-BLADE",
                                                 "HYPER-BEAM", "GIGA-IMPACT")]
                        + [_tm(m, 30000) for m in ("POWER-SWAP", "GUARD-SWAP", "SPEED-SWAP")]),
}
CENTER_FOLK = {   # (geo room, the file's name for them: what they say)
    ("MOTOSTOKE_CENTER", "CUSTOMER01"): "These cafe seats are always full on match days.",
    ("MOTOSTOKE_CENTER", "CUSTOMER02"): "I came for the opening ceremony and stayed for the curry!",
    ("MOTOSTOKE_CENTER", "YOUNG_F"): "Poke Jobs pay well if you've got Pokemon to spare. Check the computer!",
    ("MOTOSTOKE_CENTER_2", "MUSCLE"): "Kabu trains in the stadium every morning. Hot stuff!",
    ("TURFFIELD_CENTER", "BREEDER_M"): "The farmers here say the Wooloo know Milo better than his own family.",
    ("TURFFIELD_CENTER", "CHILDREN_M"): "Have you seen the giant drawing on the hillside? Nobody knows who made it!",
    ("HULBURY_CENTER", "YOUNG_M"): "Fresh fish from the harbour every morning. The seafood restaurant's the best!",
    ("HAMMERLOCKE_CENTER", "MIDDLE_M"): "The vault under the stadium holds Galar's oldest treasures, they say.",
    ("WYNDON_CENTER", "MIDDLE_M"): "Rose Tower stands right in the middle of the city. Can't miss it!",
    ("WYNDON_CENTER", "INFANT_M"): "I'm gonna watch Leon in the big stadium!",
    ("WYNDON_CENTER_2", "WOMEN"): "Wyndon has the best boutiques in Galar. Worth every penny.",
    # (12-07: the last eight, on the looks STAND_INS gives them now - Jordan's sheets or an older game's class)
    ("BALLONLEA_CENTER", "BUCKPACKER"): "I hiked in through Glimwood Tangle. Mind the glowing mushrooms!",
    ("HAMMERLOCKE_CENTER_2", "MINISKIRT"): "Raihan's last in line before the Finals. Nobody gets past him easily!",
    ("HAMMERLOCKE_CENTER_2", "DANCER"): "I practise my routine for the stadium crowds. The Wyndon stage is next!",
    ("HAMMERLOCKE_CENTER_3", "RAILRADMAN"): "Trains from Hammerlocke run to Wyndon, Motostoke and beyond. Busy station!",
    ("MOTOSTOKE_CENTER_2", "WORKER_M"): "The power plant keeps this whole city running. Hot work, mind!",
    ("SPIKEMUTH_CENTER", "YELL_M"): "Spikemuth's got no Power Spot, so no Dynamax here. We like it that way!",
    ("WYNDON_CENTER", "GENTLEMAN"): "I've watched every Championship since Leon's first. What a run.",
    ("WYNDON_CENTER_2", "POLICE"): "Big crowds for the Finals. Keep your Poke Balls close, Trainer!",
}
SHOP_CLERK = STAND_INS["tr0142_00_clerkM"]


def _file_spot(key, tail):
    p = next(p for p in GEO[key]["people"] if p["name"].split("_", 3)[-1] == tail)
    return p["x"], p["y"], p["look"]


for _key, (_line, _stock) in SECOND_CLERK.items():
    _m, _rn = _CENTER_ROOM[_key]
    _x, _y, _lk = _file_spot(_key, "SHOP02")
    _add(_m["rooms"][_rn], _x, _y, {"text": "Shop", "action": "EVENT", "_look": SHOP_CLERK,
                                    "event": {"lines": [_line], "stock": list(_stock)}})
for (_key, _tail), _line in CENTER_FOLK.items():
    _m, _rn = _CENTER_ROOM[_key]
    _x, _y, _lk = _file_spot(_key, _tail)
    _add(_m["rooms"][_rn], _x, _y, _say("Townsperson", _line, _look=STAND_INS[_lk], no_tag=True))
# The Rotomi at every Center's ATM spot (the file's ATM): Poke Jobs, offline (G10 12-15, src/world/galar_jobs.py) - a
# Rotom as its stand-in look.
for _key, (_m, _rn) in dict(_CENTER_ROOM, WEDGEHURST_CENTER=(WH, "center"), STOW_CENTER=(ST, "center"),
                            CIRCHESTER_CENTER=(CI, "center")).items():
    _x, _y, _lk = _file_spot(_key, "ATM")
    _add(_m["rooms"][_rn], _x, _y, {"text": "Rotomi", "action": "EVENT", "_look": "mon:479",
                                    "event": {"world": "galar_jobs"}})
_x, _y, _lk = _file_spot("HAMMERLOCKE_CENTER_2", "LEAGUESTAFF_F")   # (Shield's BP exchange: the League Staff at the end)
_add(HL["rooms"]["center_2"], _x, _y, {"text": "BP exchange", "action": "BP_SHOP", "shop": "swsh_hammerlocke", "_look": STAFF})
