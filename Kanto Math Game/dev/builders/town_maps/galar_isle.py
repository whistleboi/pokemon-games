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
IS["art"][55][0] = "c"   # (a sea tile on the west edge the 3D scene doesn't reach: one hole there and the whole map draws flat)
_letters = iter(LETTERS)
_isd = _door_of("ISLE_OF_ARMOR_SOUTH", "ARMOR_STATION")
_door(IS, *_isd, "station", "station", _letters)
_idd = _door_of("ISLE_OF_ARMOR_SOUTH", "MASTER_DOJO")
_door(IS, *_idd, "dojo", "dojo", _letters)
IS["rooms"] = {"station": _room("ARMOR_STATION", _isd),
               "dojo": _room("MASTER_DOJO", _idd, links=[("MASTER_DOJO_2", "court")]),
               "court": _room("MASTER_DOJO_2", _idd, links=[("MASTER_DOJO", "dojo")])}
IS["labels"] = {"station": "ARMOR STATION", "dojo": "MASTER DOJO"}
for _rn, _tt in (("station", "Armor Station"), ("dojo", "Master Dojo"), ("court", "Battle Court")):
    IS["rooms"][_rn]["title"] = _tt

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
        IN["rooms"][_tn + "_%d" % _i]["title"] = "%s %dF" % (_tk.replace("_", " ").title().replace(" Of ", " of "), _i)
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
    return seen


ISLE_REACH = _isle_trim()   # (world tiles you can walk to from the station: where the Diglett may hide)

# Armor Station: the shop, the nurse, and the train home.
_as = IS["rooms"]["station"]
_add(_as, 10, 2, {"text": "Shop", "action": "SHOP", "_look": STAND_INS["tr0142_00_clerkM"]})
_add(_as, 7, 2, {"text": "Nurse", "action": "HEAL", "_look": STAND_INS["tr0138_00_pc"]})
_add(_as, 4, 4, _ev("Ticket man", RAILMAN, {"lines": ["Ticket man: Back to the mainland? All aboard for Wedgehurst!"],
                                             "travel": "WEDGEHURST", "land": ["station", 10, 5]}))
# The Doctor who hands out the Isle of Armor Pokedex's reward: the Mark Charm, for every one of its Pokemon caught
# (Zarude aside) - Bulbapedia's Mark Charm (Armor Station). Canon gap G7, 12-14.
_add(_as, 12, 3, [
    _ev("Doctor", "sheet:gl_doctor_m.png",
        {"lines": ["Doctor: You've caught every Pokemon in the Isle of Armor Pokedex?! What a remarkable feat!",
                   "Doctor: Here - take this Mark Charm. With it, you'll find wild Pokemon wearing marks far more often.",
                   "You received the Mark Charm!"],
         "gift_item": {"MARK_CHARM": 1}, "flag": "gl_ioa_markcharm"},
        ["world:galar_marks:isle_dex", "not:gl_ioa_markcharm"]),
    _say("Doctor", "Doctor: I study the island's Pokemon. Catch every one in the Isle of Armor Pokedex and I'll give"
         " you something that turns up Pokemon wearing marks.", _look="sheet:gl_doctor_m.png",
         condition=["not:world:galar_marks:isle_dex", "not:gl_ioa_markcharm"]),
    _say("Doctor", "Doctor: Marks show where and when a Pokemon was met - the weather, the hour, even its mood."
         " The Mark Charm makes them turn up far more often.", _look="sheet:gl_doctor_m.png",
         condition=["gl_ioa_markcharm"]),
])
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
                                "travel": "ISLE_OF_ARMOR", "land_floor": [1, 10, 5]}, ["gl_ioa_slowpoke"]),
])


# ============================================================================== 10b: the story to Kubfu (12-07)
# Bulbapedia, The Isle of Armor parts 1-3. The rival student is Klara in Sword, Avery in Shield. Every battle has the
# walkthrough's two level sets, Lv.A/B: A while you're on the Gym Challenge, B once you're Champion (the Isle's wild
# Pokemon are Lv 60+ after the title: part 6) - two copies of each battle, one per set.
KLARA, AVERY = "sheet:gl_klara.png", "sheet:gl_avery.png"           # (Avery: Jordan's sheet 12-07)
MUSTARD, HONEY = "sheet:gl_mustard.png", "sheet:g5_honey.png"         # (Mustard: Jordan's sheet 12-07; Honey: Jordan's Gemini sheet, Gen 5 cut, 12-08)
MUSTARD_FIGHT = "sheet:gl_mustard_battle.png"   # (Mustard as he battles you: Jordan's "called battle" sheet)
STUDENT_M, STUDENT_F = "sheet:kx_blackbelt.png", "sheet:kx_battle_girl.png"
LOW, HIGH = "not:beat_galar_champion", "beat_galar_champion"
_RIVAL = {SWORD: ("Klara", KLARA, "lass.png"), SHIELD: ("Avery", AVERY, "psychic_m.png")}


def _ioa_fight(flag, who, team, lo, hi, sets, lines=(), won=(), lost=(), balls=4, cls="DOJO_STUDENT", sprite=None, **bx):
    """One story battle as [(event, condition)]: the Gym Challenge's levels (lo) and the post-game's (hi)."""
    out = []
    for lv, cond in ((lo, LOW), (hi, HIGH)):
        out.append(({"lines": list(lines), "flag": flag, "heal": True, "battle": {
            "name": who, "class": cls, "sprite": sprite, "is_boss_battle": True, "team": list(team), "levels": list(lv),
            "movesets": dict(sets), "rewards": {"balls": balls},
            "dialogue": {"player_won": list(won), "player_lost": list(lost) or ["%s: Ha! Back to training with you!" % who]},
            **bx}}, cond))
    return out


def _rival_fight(flag, sw, sh, lines_sw=(), lines_sh=(), won_sw=(), won_sh=(), balls=4):
    """The rival student's battle on each version: sw / sh = (team, lo levels, hi levels, movesets)."""
    out = []
    for side, (team, lo, hi, sets), lines, won in ((SWORD, sw, lines_sw, won_sw), (SHIELD, sh, lines_sh, won_sh)):
        nm, look, spr = _RIVAL[side]
        out += [(ev, [c, side], look) for ev, c in _ioa_fight(flag, nm, team, lo, hi, sets, lines, won, balls=balls,
                                                                sprite=spr)]
    return out


def _fight_opts(text, variants, look=None, cond=()):
    """A person who starts the battle when you talk to them (once per variant's conditions)."""
    out = []
    for v in variants:
        ev, c, lk = (v + (look,))[:3] if len(v) == 2 else v
        out.append(_ev(text, lk, ev, list(cond) + (c if isinstance(c, list) else [c]) + ["not:" + ev["flag"]]))
    return out


def _fight_scenes(zone, at, scene_flag, variants, look=None, cond=(), leave=None):
    """The battle as a scene: they walk up and the battle starts; won, the scene's done (the person stays as backup)."""
    out = []
    for v in variants:
        ev, c, lk = (v + (look,))[:3] if len(v) == 2 else v
        cc = list(cond) + (c if isinstance(c, list) else [c]) + ["not:" + ev["flag"]]
        kw = {"leave": leave} if leave else {"stay": True}
        out.append({"trigger": {"zone": list(zone)}, "condition": cc, "flag": scene_flag,
                    "cast": [_cast(lk[6:], at, [], event=ev, **kw)]})
    return out


def _rv(opt_sw, opt_sh):   # (a line that names the rival: Klara's on Sword, Avery's on Shield)
    return _both(opt_sw, opt_sh)


# Step 2 - Armor Station: the would-be student flees; the rival takes you for him, then battles you outside.
IOA_R1 = _rival_fight(
    "gl_ioa_rival1",
    ([543, IOA_SLOWPOKE], [10, 12], [58, 60], {"543": ["POISON-TAIL"], str(IOA_SLOWPOKE): ["CONFUSION", "ACID"]}),
    ([63, IOA_SLOWPOKE], [10, 12], [58, 60], {"63": ["CONFUSION"], str(IOA_SLOWPOKE): ["CONFUSION", "ACID"]}),
    lines_sw=["Klara: Right, new student - a proper battle, to see if you're Dojo material! Ready?"],
    lines_sh=["Avery: Very well. A formal battle - let us see what this so-called new student can do."],
    won_sw=["Klara: Wha-? No way! Ugh... you don't want to go to that Dojo anyway. Honest!"],
    won_sh=["Avery: Impossible... Hmph. The Dojo is no place for someone like you. Go home!"])
_as["scenes"] = [
    {"trigger": {"zone": [1, 1, 12, 6]}, "condition": ["not:gl_ioa_arrived", side], "flag": "gl_ioa_arrived",
     "cast": [_cast(STAND_INS["tr0149_00_youngM"][6:], (10, 5),
                    ["Young man: I'm meant to sign up at the Master Dojo today... but who's THAT? Nope! I'm getting the"
                     " next train home!"], leave=[10, 6]),
              _cast(lk[6:], (8, 3), [ln])]}
    for side, lk, ln in ((SWORD, KLARA, "Klara: Oi! You're the new student, yeah? I'm Klara - your escort to the Dojo."
                                        " Outside, and we'll see what you've got!"),
                         (SHIELD, AVERY, "Avery: You there - the new student, I presume. I am Avery, your escort to the"
                                         " Dojo. Step outside. I shall test you first."))]
IS.setdefault("scenes", [])
IS["scenes"] += _fight_scenes((126, 83, 138, 90), (132, 86), "gl_ioa_rival1_s", IOA_R1, cond=["gl_ioa_arrived"])
_add(IS, 132, 86, _fight_opts("Rival", IOA_R1, cond=["gl_ioa_arrived"]) + _rv(
    _say("Klara", "Klara: Hmph. Off you go to the Dojo, then. See if I care.", _look=KLARA,
         condition=["gl_ioa_rival1", "not:gl_ioa_door"]),
    _say("Avery", "Avery: The Dojo is just ahead. Not that I'd recommend it.", _look=AVERY,
         condition=["gl_ioa_rival1", "not:gl_ioa_door"])))

# Step 4 - the Dojo's door: the rival tells Honey the new student went home... and here you are.
IS["scenes"] += [
    {"trigger": {"zone": [176, 16, 190, 26]}, "condition": ["gl_ioa_rival1", "not:gl_ioa_door", side], "flag": "gl_ioa_door",
     "cast": [_cast(lk[6:], (182, 18), [ln], stay=True),
              _cast(HONEY[6:], (181, 18), ["Honey: Oh! So the new student's here after all? And %s said you'd gone"
                                           " home... Fibbing, were we, dear?" % nm,
                                           "%s: I-I... must've got mixed up!" % nm,
                                           "Honey: Never mind! I'm Honey, the Master's wife. Do come in - Mustard's"
                                           " dying to meet you!"])]}
    for side, nm, lk, ln in ((SWORD, "Klara", KLARA, "Klara: ...so yeah, Honey, the new student took one look and went"
                                                     " home. Such a shame! Teehee!"),
                             (SHIELD, "Avery", AVERY, "Avery: ...and so, Mrs. Honey, the new student has regrettably"
                                                      " returned to the mainland."))]

# The Dojo (Shield's i0101): Mustard battles you the moment you walk in (same team on both versions).
_dj = IS["rooms"]["dojo"]
IOA_M1 = _ioa_fight("gl_ioa_mustard1", "Mustard", [619, 403], [13, 13], [61, 61],
                {"619": ["FAKE-OUT", "FORCE-PALM", "U-TURN"], "403": ["SPARK", "BITE"]},
                lines=["Mustard: Hello hello! A new student! I'm Mustard, the Dojo Master. Before anything else -"
                       " let's have a battle!"],
                won=["Mustard: Oh ho! Marvellous! You'll make a fine student. Welcome to the Master Dojo!"],
                lost=["Mustard: Hmm hm! Not bad at all. Come back and try again whenever you like!"],
                cls="DOJO_MASTER", sprite="mustard.png", balls=6)
_dj["scenes"] = _fight_scenes((14, 14, 26, 18), (20, 9), "gl_ioa_mustard1_s", IOA_M1, look=MUSTARD_FIGHT)
SLOW_FLAGS = ["gl_ioa_slow1", "gl_ioa_slow2", "gl_ioa_slow3"]
_add(_dj, 20, 8, _fight_opts("Mustard", IOA_M1, look=MUSTARD_FIGHT) + [
    # Trial 1 passed: the rival's uniform back, and Honey's gift (part 2: Bulbasaur or Squirtle, Lv 5).
    _ev("Mustard", MUSTARD, {"lines": ["Mustard: All three Slowpoke beaten! You pass the first trial!",
                                        "Honey: And here's a present for passing, dear. Pick whichever you like!"],
                              "flag": "gl_ioa_trial1", "heal": True,
                              "choose": {"flag": "gl_ioa_gift", "pokemon": True, "level": 5,
                                         "ask": "Which Pokemon will you take?",
                                         "choices": [{"text": "Bulbasaur", "value": 1}, {"text": "Squirtle", "value": 7}],
                                         "done": ["Honey: Look after it, now! It's got a special sort of power in it."]}},
        ["gl_ioa_mustard1"] + SLOW_FLAGS + ["not:gl_ioa_trial1"]),
    _say("Mustard", "Mustard: Your uniform's on - you look the part! Now, the first trial: three speedy Slowpoke ran off"
         " with the uniform. Find them in the Soothing Wetlands, west of here, and beat all three!",
         _look=MUSTARD, condition=["gl_ioa_mustard1", "not:gl_ioa_trial1"]),
    # Trial 2: the Max Mushrooms (the Forest of Focus's were eaten - try the Warm-Up Tunnel).
    _ev("Mustard", MUSTARD, {"lines": ["Mustard: Max Mushrooms! Splendid. You pass the second trial!",
                                        "Honey: Into the pot they go... Max Soup for everyone!",
                                        "(Every student slurps a bowl of Max Soup. Even the ones who failed.)"],
                              "flag": "gl_ioa_trial2", "heal": True},
        ["gl_ioa_rival2", "not:gl_ioa_trial2"]),
    _say("Mustard", "Mustard: The second trial! Bring back Max Mushrooms - three of them, growing together. The Forest of"
         " Focus's have all been eaten, mind... Try the Warm-Up Tunnel, past the Training Lowlands!",
         _look=MUSTARD, condition=["gl_ioa_trial1", "not:gl_ioa_trial2"]),
    _say("Mustard", "Mustard: The final trial waits on the Battle Court, out the back. Off you go!",
         _look=MUSTARD, condition=["gl_ioa_trial2", "not:mustard_gave_kubfu"]),
    _say("Mustard", "Mustard: How's Kubfu getting on? Walk with it, camp with it - the closer you are, the stronger it"
         " grows!", _look=MUSTARD, condition=["mustard_gave_kubfu"]),
])
_add(_dj, 28, 15, [
    _say("Honey", "Honey: Mustard's ever so pleased you're here, dear. Don't let him work you too hard!", _look=HONEY,
         condition=["not:gl_ioa_trial1"]),
    _say("Honey", "Honey: There's a kitchen through there, and a room to rest. Make yourself at home!", _look=HONEY,
         condition=["gl_ioa_trial1", "not:gl_ioa_soup"]),
    {"text": "Honey", "action": "EVENT", "_look": HONEY, "condition": ["gl_ioa_soup"],   # (G12 12-15: her Max Soup -
     "event": {"world": "galar_dynamax", "kitchen": True}},                             #  src/world/galar_dynamax.py)
])
_add(_dj, 7, 8, _say("Student", "Student: The Master used to be Galar's Champion, you know. Undefeated for eighteen"
                     " years!", _look=STUDENT_M))
_add(_dj, 13, 3, _say("Student", "Student: Every student trains hard here. And eats loads. Honey's cooking is the best!",
                      _look=STUDENT_F))
_add(_dj, 26, 9, _say("Student", "Student: I failed the Slowpoke trial three times. They're SO fast!", _look=STUDENT_M))
_add(_dj, 9, 15, {"text": "Rest", "action": "HEAL", "_look": STUDENT_F})
# Hyde, Mustard and Honey's son (G3 12-14, Shield): his Porygon, with its Hidden Ability, once you've beaten his dad a
# third time (the final trial). He never leaves the dojo.
_add(_dj, 31, 11, [
    _say("Hyde", "Hyde: I made the Exp. Charm, you know. Dad says I should go outside more. I disagree.",
         _look=STAND_INS["tr0147_00_childrenM"], condition=["not:gl_ioa_final"]),
    _ev("Hyde", STAND_INS["tr0147_00_childrenM"], {
        "lines": ["Hyde: You beat Dad three times. Statistically, that's not luck.",
                  "Hyde: Here. A Porygon - it's made of data, like my best work. It's got a rare Ability, too."],
        "gift_pokemon": 137, "gift_level": 25, "gift_ability": "hidden", "flag": "gl_ioa_porygon"},
        ["gl_ioa_final", "not:gl_ioa_porygon"]),
    _say("Hyde", "Hyde: Look after that Porygon. I'll want a full report.",
         _look=STAND_INS["tr0147_00_childrenM"], condition=["gl_ioa_porygon"]),
])
# G13 batch 1 (12-15): Hyde's Cram-o-matic beside him (src/world/galar_cram.py: 500 W to start it, then four items in),
# the Dojo student who teaches the Isle's new moves for Armorite Ore, Digging Pa and Ma on the Training Lowlands, and the
# Workout Sea woman who resets EVs (src/world/galar_armorite.py; places ours - by Hyde, by the trial student, by the
# Lowlands' item spots, beside the twig weaver).
_add(_dj, 33, 11, {"text": "Cram-o-matic", "action": "EVENT", "_look": "mon:845", "no_tag": True,
                   "event": {"world": "galar_cram"}})
_add(_dj, 36, 12, {"text": "Student", "action": "EVENT", "_look": STUDENT_M,
                   "event": {"world": "galar_armorite", "who": "tutor"}})
_add(IN, 226, 104, {"text": "Digging Pa", "action": "EVENT", "_look": STAND_INS["tr0151_00_middleM"],
                    "event": {"world": "galar_armorite", "who": "pa"}})
_add(IN, 228, 104, {"text": "Digging Ma", "action": "EVENT", "_look": STAND_INS["tr0152_00_middleF"],
                    "event": {"world": "galar_armorite", "who": "ma"}})

# Step 5 - Trial 1: three fast Galarian Slowpoke in the Soothing Wetlands (Lv 17, Bulbapedia part 2). A battle you
# can't run from; beaten, it drops its piece of the uniform.
for _i, (_x, _y) in enumerate(((95, 186), (118, 192), (100, 203))):
    _add(IN, _x, _y, [
        _ev("Slowpoke", "mon:%d" % IOA_SLOWPOKE,
            {"lines": ["(A Galarian Slowpoke zips round in circles - it's holding a scrap of uniform!)"],
             "world": "galar_story", "boss": {"id": IOA_SLOWPOKE, "level": lv, "flag": SLOW_FLAGS[_i],
                                              "stages": {"SPE": 6},   # (Shield's trial Slowpoke: Speed +6, G1 12-14)
                                              "stages_line": "The Slowpoke is moving incredibly fast!"}},
            ["gl_ioa_mustard1", "not:" + SLOW_FLAGS[_i], c], no_tag=True)
        for lv, c in ((17, LOW), (60, HIGH))])
_add(IN, 105, 180, [
    _say("Student", "Student: Three Slowpoke, faster than anything! The Master says they ran off this way.",
         _look=STUDENT_M, condition=["gl_ioa_mustard1", "not:gl_ioa_trial1"]),
    _say("Student", "Student: The Wetlands are lovely and quiet now the Slowpoke have stopped racing about.",
         _look=STUDENT_M, condition=["gl_ioa_trial1"]),
])

# Step 6 - Trial 2: the Max Mushrooms by the Warm-Up Tunnel's way out to Potbottom Desert; the rival wants them too.
_add(IN, 257, 73, _ev("Max Mushrooms", BALL, {"lines": ["(Three big mushrooms grow together here - Max Mushrooms!)"],
                                               "gift_item": {"MAX_MUSHROOMS": 3}, "flag": "gl_ioa_mushrooms"},
                      ["gl_ioa_trial1", "not:gl_ioa_mushrooms"], no_tag=True))
IOA_R2 = _rival_fight(
    "gl_ioa_rival2",
    ([IOA_SLOWPOKE, 109, 544], [18, 18, 19], [62, 62, 63],
     {str(IOA_SLOWPOKE): ["CONFUSION", "ACID"], "109": ["CLEAR-SMOG", "ASSURANCE"], "544": ["POISON-TAIL", "BUG-BITE"]}),
    ([IOA_SLOWPOKE, 527, 64], [18, 18, 19], [62, 62, 63],
     {str(IOA_SLOWPOKE): ["ACID", "CONFUSION"], "527": ["CONFUSION", "AIR-CUTTER"], "64": ["PSYBEAM", "SWIFT"]}),
    lines_sw=["Klara: Oi! Those are MY mushrooms - I saw 'em first! Hand 'em over, or else!"],
    lines_sh=["Avery: Those Max Mushrooms are mine. I spotted them first. Surrender them at once!"],
    won_sw=["Klara: Ugh! Fine, keep them! I know where there's better ones anyway!"],
    won_sh=["Avery: Tch... Keep them. I happen to know of far superior mushrooms."], balls=5)
IN.setdefault("scenes", [])
IN["scenes"] += _fight_scenes((248, 68, 266, 80), (258, 74), "gl_ioa_rival2_s", IOA_R2, cond=["gl_ioa_mushrooms"],
                              leave=[258, 84])
_add(IN, 255, 76, _fight_opts("Rival", IOA_R2, cond=["gl_ioa_mushrooms"]))

# Step 7 - Trial 3 on the Battle Court (Shield's i0110, a Power Spot): the rival, Galarian Slowbro as the ace.
_ct = IS["rooms"]["court"]
IOA_R3 = _rival_fight(
    "gl_ioa_rival3",
    ([451, 2025, 544, 2023], [23, 24, 24, 25], [65, 66, 66, 67],
     {"451": ["BITE", "POISON-FANG"], "2025": ["CLEAR-SMOG", "ASSURANCE"], "544": ["POISON-TAIL", "BUG-BITE"],
      "2023": ["WATER-PULSE", "SHELL-SIDE-ARM", "CONFUSION"]}),
    ([2020, 528, 64, 2023], [23, 24, 24, 25], [65, 66, 66, 67],
     {"2020": ["PSYBEAM", "FAIRY-WIND"], "528": ["CONFUSION", "AIR-CUTTER"], "64": ["PSYBEAM", "SWIFT"],
      "2023": ["WATER-PULSE", "SHELL-SIDE-ARM", "CONFUSION"]}),
    lines_sw=["Klara: The secret armour's gonna be mine! And I'm not above a dirty trick or two... Toxic Spikes, go!",
              "(Klara scatters poison spikes on your side of the court before the battle's even begun!)"],
    lines_sh=["Avery: The secret armour belongs to me. And to be sure of it... Psychic power, rise!",
              "(Avery fills the court with strange psychic power before the battle's even begun!)"],
    won_sw=["Klara: No... no way! After everything I did...!"],
    won_sh=["Avery: I... lost? Even with my psychic powers...?"], balls=8)
for _v in IOA_R3:   # (G12 12-15: the Battle Court is a Power Spot - the rival Dynamaxes Galarian Slowbro at once, as in Shield)
    _v[0]["battle"]["battle_options"] = {"power_spot": True, "foe_dynamax": True, "foe_dynamax_slot": 3}
_ct["scenes"] = _fight_scenes((70, 60, 92, 100), (81, 45), "gl_ioa_rival3_s", IOA_R3, cond=["gl_ioa_trial2"])
_add(_ct, 81, 42, _fight_opts("Rival", IOA_R3, cond=["gl_ioa_trial2"]))
_add(_ct, 81, 87, [
    _ev("Mustard", MUSTARD, {"lines": ["Mustard: Splendid! You've passed all three trials. The secret armour is yours!",
                                        "Mustard: Here it is... Kubfu! It's been training with me for a while now.",
                                        "Mustard: Kubfu, this is your new partner. Raise it well, and one day it'll take"
                                        " on one of the Towers of Two Fists!"],
                              "gift_pokemon": 891, "gift_level": 10, "flag": "mustard_gave_kubfu", "heal": True},
        ["gl_ioa_rival3", "not:mustard_gave_kubfu"]),
    _say("Mustard", "Mustard: The final trial! You against your fellow student, here on the Battle Court. Winner takes"
         " the secret armour!", _look=MUSTARD, condition=["gl_ioa_trial2", "not:gl_ioa_rival3"]),
    _say("Mustard", "Mustard: Kubfu looks happy already! Bring it back to me once you're the best of friends.",
         _look=MUSTARD, condition=["mustard_gave_kubfu"]),
])
_add(_ct, 79, 76, _say("Honey", "Honey: A battle on the Court! Oh, I do love watching these.", _look=HONEY,
                       condition=["gl_ioa_trial2"]))


# ============================================================================== 10c: Kubfu, the Towers of Two Fists (12-07)
# Bulbapedia part 4 + The Isle of Armor page: while you're raising Kubfu, Dojo students wait at Brawlers' Cave, Challenge
# Road, Loop Lagoon and Potbottom Desert to share the view with it - all four and you're the best of friends. Then one
# tower: only Kubfu may climb (the rest wait in the boxes), a student a floor, Mustard and his own Kubfu at the top; the
# scroll there makes it Single Strike (Darkness) or Rapid Strike (Waters) Urshifu. The other tower shuts for good.
VIEWS = (("brawlers", "Brawlers' Cave", IN, 197, 185, STUDENT_M, "the waterfall tumbling into the cave's pool"),
         ("road", "Challenge Road", IN, 260, 137, STUDENT_M, "the whole island laid out below the cliffs"),
         ("lagoon", "Loop Lagoon", IS, 68, 36, STUDENT_F, "the lagoon, ringed by its great stone arch"),
         ("desert", "Potbottom Desert", IN, 254, 65, STUDENT_F, "the sand stretching off to the sea"))
VIEW_FLAGS = ["gl_ioa_view_" + v[0] for v in VIEWS]
for _k, _nm, _m, _x, _y, _lk, _what in VIEWS:
    _add(_m, _x, _y, [
        _ev("Student", _lk, {"lines": ["Student: Oh, you've brought Kubfu! The Master said you might. Come and look -",
                                        "(You and Kubfu gaze out at %s together.)" % _what,
                                        "(Kubfu seems to have grown a little fonder of you!)"], "flag": "gl_ioa_view_" + _k},
            ["mustard_gave_kubfu", "party_has:891", "not:gl_ioa_view_" + _k]),
        _say("Student", "Student: Bring Kubfu along with you! The view here's one to share.", _look=_lk,
             condition=["mustard_gave_kubfu", "not:party_has:891", "not:gl_ioa_view_" + _k]),
        _say("Student", "Student: %s's my favourite spot on the whole island." % _nm, _look=_lk,
             condition=["gl_ioa_view_" + _k]),
    ])
# Mustard: the best of friends -> pick a tower (the Dojo's spot: these go before his Kubfu line, which then waits behind).
_mo = _dj["people"]
_mi = next(i for i, o in enumerate(_mo) if isinstance(o, list) and any(c.get("text") == "Mustard" for c in o))
_mo[_mi][-1:-1] = [
    _ev("Mustard", MUSTARD, {"lines": ["Mustard: Oh ho! Kubfu trusts you completely now - the best of friends!",
                                        "Mustard: Then it's time. Take Kubfu to one of the Towers of Two Fists: the Tower of"
                                        " Darkness up Challenge Road, or the Tower of Waters by Challenge Beach.",
                                        "Mustard: Choose carefully. Kubfu can only ever climb one of them!"],
                              "flag": "gl_ioa_friends"}, ["mustard_gave_kubfu"] + VIEW_FLAGS + ["not:gl_ioa_friends"]),
    _say("Mustard", "Mustard: The Tower of Darkness, or the Tower of Waters... Only Kubfu can go in, mind. I'll be"
         " waiting at the top!", _look=MUSTARD, condition=["gl_ioa_friends", "not:gl_ioa_urshifu"]),
    _say("Mustard", "Mustard: Urshifu! Splendid, splendid. You two make a fine team.", _look=MUSTARD,
         condition=["gl_ioa_urshifu"]),
]
_mo[_mi][-1]["condition"] = ["mustard_gave_kubfu", "not:gl_ioa_friends"]   # (Kubfu's "walk with it" line: till you're friends)

TOWERS = {"darkness": ("TOWER OF DARKNESS", 8004, "Single Strike", [(570, 23, 65), (559, 24, 66), (686, 25, 67), (552, 26, 68)]),
          "waters": ("TOWER OF WATERS", 8005, "Rapid Strike", [(54, 23, 65), (98, 24, 66), (183, 25, 67), (61, 26, 68)])}
IN.setdefault("barred", [])
for _tn, (_label, _ursh, _style, _students) in TOWERS.items():
    _other = "waters" if _tn == "darkness" else "darkness"
    _td = next(tuple(int(v) for v in k.split(",")) for k, r in IN["inside"].items() if r == _tn + "_1")
    IN["barred"].append({"tiles": [list(_td)], "look": "unseen",
                         "until": {"condition": ["gl_ioa_friends", "party_only:891", "not:gl_ioa_tower_" + _other]},
                         "lines": ["(The %s's great door won't budge.)" % _label.title().replace(" Of ", " of "),
                                   "(Mustard said only Kubfu may climb a tower - once you're the best of friends - and only"
                                   " one of the two. The rest of your team waits in your boxes.)"]})
    _f1 = IN["rooms"][_tn + "_1"]
    _f1["scenes"] = [{"trigger": {"zone": [1, 8, 14, 15]}, "condition": ["not:gl_ioa_tower_" + _tn], "flag": "gl_ioa_tower_" + _tn,
                      "cast": [_cast(STUDENT_F[6:], (8, 7), ["Student: The %s! So this is the one you've chosen." % _label.title().replace(" Of ", " of "),
                                                            "(Far off across the island, the other tower's door booms shut.)"],
                                     stay=True)]}]
    for _i, (_sp, _lo, _hi) in enumerate(_students, 1):
        _f = IN["rooms"]["%s_%d" % (_tn, _i)]
        _vs = _ioa_fight("gl_ioa_%s_%d" % (_tn, _i), "Dojo Student", [_sp], [_lo], [_hi], {},
                         lines=["Student: Floor %d of the tower! Show me what you and Kubfu have learned!" % _i],
                         won=["Student: Kubfu's getting strong! Go on up."], sprite="blackbelt.png" if _i % 2 else "battle_girl.png",
                         balls=3)
        _add(_f, 8, 7, _fight_opts("Student", _vs, look=STUDENT_M if _i % 2 else STUDENT_F) + [
            _say("Student", "Student: Up you go - the Master's waiting at the top.", _look=STUDENT_M if _i % 2 else STUDENT_F,
                 condition=["gl_ioa_%s_%d" % (_tn, _i)])])
        if _i < 4:   # (the stairs up stay shut till the floor's student is beaten)
            _up = next((x, y) for y, r in enumerate(_f["art"]) for x, c in enumerate(r)
                       if _f["exits"].get(c) == "ROOM:%s_%d" % (_tn, _i + 1))
        else:
            _up = next((x, y) for y, r in enumerate(_f["art"]) for x, c in enumerate(r) if _f["exits"].get(c) == "ROOM:%s_5" % _tn)
        _f["barred"] = [{"tiles": [list(_up)], "look": "unseen", "until": {"condition": ["gl_ioa_%s_%d" % (_tn, _i)]},
                         "lines": ["(A student stands guard. Beat them first!)"]}]
    # 5F: Mustard and his own Kubfu (Focus Sash; Aerial Ace first, then Focus Energy), then the scroll.
    _f5 = IN["rooms"][_tn + "_5"]
    _mk = _ioa_fight("gl_ioa_mustard_" + _tn, "Mustard", [891], [30], [70], {"891": ["AERIAL-ACE", "FOCUS-ENERGY", "BRICK-BREAK"]},
                     lines=["Mustard: You made it to the top! Now, Kubfu against Kubfu - show me how far you've come!"],
                     won=["Mustard: Hoo hoo! Your Kubfu's grown strong indeed. Go on - let it read the scroll."],
                     cls="DOJO_MASTER", sprite="mustard.png", balls=10, held_items={"891": "FOCUS_SASH"})
    _add(_f5, 7, 7 if _tn == "waters" else 6, _fight_opts("Mustard", _mk, look=MUSTARD_FIGHT) + [
        _ev("Mustard", MUSTARD, {"lines": ["Mustard: The scroll of the %s! Kubfu, read it well..." % _label.title().replace(" Of ", " of "),
                                            "(Kubfu studies the scroll... and a fierce light fills its eyes!)",
                                            "Mustard: Here - my League Card, too. You've earned it!"],
                                  "evolve": {"891": _ursh}, "flag": "gl_ioa_urshifu", "requires": ["party_has:891"],
                                  "fail": ["Mustard: Bring Kubfu here to read the scroll!"]},
            ["gl_ioa_mustard_" + _tn, "not:gl_ioa_urshifu"]),
        _say("Mustard", "Mustard: %s Urshifu! You'll be unstoppable, the pair of you." % _style, _look=MUSTARD,
             condition=["gl_ioa_mustard_" + _tn, "gl_ioa_urshifu"])])
    _add(_f5, 10, 7 if _tn == "waters" else 6, _say("Honey", "Honey: Up all those stairs at my age! Worth it, though.",
                                                     _look=HONEY, condition=["gl_ioa_friends"]))


# ============================================================================== 10d: the post-game, the Diglett (12-07)
# Bulbapedia parts 7-8: once Urshifu's evolved and the brothers are dealt with (Hop's last battle), Hop turns up at the
# Dojo; the secret ingredient (the Forest of Focus: Lilligant's nectar, the Applin's tree; Honeycalm Island's Vespiquen,
# Lv 80, can't be caught) - Max Honey; Max Soup; Mustard's last battle on the Battle Court, the Urshifu style you didn't
# pick; the rival's League Card in Potbottom Desert.
_hop_in = ["gl_pg_hop_final", "gl_ioa_urshifu"]
_add(_dj, 16, 12, [
    _ev("Hop", HOP, {"lines": ["Hop: Oh - hiya, mate! Sonia sent me to study Dynamax out here. The Master says I can stay!",
                               "Mustard: Hop tells me Urshifu can Gigantamax... but it can't stand Max Mushrooms. There's"
                               " a secret ingredient. Now what was it...?",
                               "Hop: Something sweet... honey! I bet it's honey! I'll check the Forest of Focus - meet you"
                               " there, by the Wetlands!"], "flag": "gl_ioa_hop"}, _hop_in + ["not:gl_ioa_hop"]),
])
_add(IN, 105, 175, _say("Hop", "Hop: A Petilil's lost its mum! A Lilligant, at the far end of the forest, I reckon. And"
                        " Lilligant make nectar... let's go!", _look=HOP, condition=["gl_ioa_hop", "not:gl_ioa_forest1"]))
_add(IN, 190, 150, _ev("Lilligant", "mon:549", {
    "lines": ["(A Lilligant! The little Petilil runs to it - mum's found!)",
              "(The Lilligant gives you some nectar to say thanks.)",
              "Hop: Nectar... but it's not sticky at all. That's not the secret ingredient. What about that Applin, up the"
              " path?"], "flag": "gl_ioa_forest1"}, ["gl_ioa_hop", "not:gl_ioa_forest1"], no_tag=True))
_add(IN, 172, 121, _ev("Applin", "mon:840", {
    "lines": ["(The Applin rolls away and hides! You give its berry tree a shake...)",
              "(...and it drops right on your head! It leaves a little nectar behind - not the right stuff either.)",
              "Hop: Honey... honey... Honeycalm Island! That's got to be it! Race you there, mate!"],
    "flag": "gl_ioa_forest2"}, ["gl_ioa_forest1", "not:gl_ioa_forest2"], no_tag=True))
_add(IN, 79, 25, [
    _say("Hop", "Hop: Loads of Combee, but no Vespiquen... and my Power Spot Detector's going mad at that big tree!",
         _look=HOP, condition=["gl_ioa_forest2", "not:gl_ioa_vespiquen"]),
    _ev("Hop", HOP, {"lines": ["Hop: You did it! And look what it left behind - Max Honey!"],
                     "gift_item": {"MAX_HONEY": 1}, "flag": "gl_ioa_maxhoney"}, ["gl_ioa_vespiquen", "not:gl_ioa_maxhoney"]),
    _say("Hop", "Hop: Back to the Dojo with that honey!", _look=HOP, condition=["gl_ioa_maxhoney", "not:gl_ioa_soup"]),
])
_add(IN, 80, 23, _ev("Big tree", "mon:416", {
    "lines": ["(You shake the great tree... a Vespiquen bursts out, huge and glowing red - a Dynamax Pokemon!)"],
    "world": "galar_story", "boss": {"id": 416, "level": 80, "flag": "gl_ioa_vespiquen"}},
    ["gl_ioa_forest2", "not:gl_ioa_vespiquen"], no_tag=True))
_mo[_mi][-1:-1] = [_ev("Mustard", MUSTARD, {
    "lines": ["Mustard: Max Honey! Of course, of course - I knew it all along. Hoo hoo!",
              "Honey: Three Max Mushrooms and the honey... one Max Soup, coming up!",
              "(Urshifu slurps the soup down. It can Gigantamax now!)",
              "Mustard: And now... one more battle, on the Battle Court. Just you and me!",
              "Hop: I'll leave you two to it. Thanks for the help, mate - see you back home!"],
    "flag": "gl_ioa_soup", "take_item": {"MAX_MUSHROOMS": 3, "MAX_HONEY": 1}, "world": "galar_story", "max_soup": True,
    "requires": ["world:galar_story:items:MAX_MUSHROOMS:3", "world:galar_story:items:MAX_HONEY:1"],
    "fail": ["Mustard: Max Honey! Splendid! But Max Soup needs three Max Mushrooms too - they grow in the forests. Hoo hoo!"]},
    ["gl_ioa_maxhoney", "not:gl_ioa_soup"])]
_MF = [(620, ["FAKE-OUT", "CLOSE-COMBAT", "BLAZE-KICK", "U-TURN"]), (405, ["WILD-CHARGE", "CRUNCH", "PSYCHIC-FANGS", "PLAY-ROUGH"]),
       (823, ["IRON-HEAD", "BRAVE-BIRD", "LIGHT-SCREEN", "BODY-PRESS"]), (745, ["STONE-EDGE", "ACCELEROCK", "PLAY-ROUGH", "STEALTH-ROCK"]),
       (784, ["CLANGING-SCALES", "FLASH-CANNON", "AURA-SPHERE", "CLANGOROUS-SOUL"])]
_final = []
for _took, _ursh, _mv in (("darkness", 8005, ["SURGING-STRIKES", "CLOSE-COMBAT", "POISON-JAB", "IRON-HEAD"]),
                          ("waters", 8004, ["WICKED-BLOW", "CLOSE-COMBAT", "POISON-JAB", "IRON-HEAD"])):
    _ev_f = {"lines": ["Mustard: No holding back now! This is the real me!"], "flag": "gl_ioa_final", "heal": True, "battle": {
        "name": "Mustard", "class": "DOJO_MASTER", "sprite": "mustard.png", "is_boss_battle": True,
        "team": [t for t, _m in _MF] + [_ursh], "levels": [73, 73, 74, 75, 75, 75], "team_moves": [m for _t, m in _MF] + [_mv],
        "rewards": {"balls": 15},
        "battle_options": {"power_spot": True, "foe_dynamax": True, "foe_dynamax_slot": 5},   # (G12: Urshifu Gigantamaxes at once)
        "dialogue": {"player_won": ["Mustard: Hoo hoo hoo! Magnificent! You're the finest student this Dojo's ever had!"],
                     "player_lost": ["Mustard: A good battle! Come back when you're ready for another."]}}}
    _final.append(_ev("Mustard", MUSTARD, _ev_f, ["gl_ioa_soup", "gl_ioa_tower_" + _took, "not:gl_ioa_final"]))
_mc = next(i for i, o in enumerate(_ct["people"]) if isinstance(o, list) and any(c.get("text") == "Mustard" for c in o))
_ct["people"][_mc][0:0] = _final + [
    _say("Mustard", "Mustard: My rare League Card - it's yours. And now... Max Soup for every student! Hoo hoo!",
         _look=MUSTARD, condition=["gl_ioa_final"])]
_add(IN, 256, 67, _rv(
    _say("Klara", "Klara: Oh! It's you. I'm training a Slowpoke for our rematch - and I'm gonna win! Here, have my rare"
         " League Card. Don't get used to it!", _look=KLARA, condition=["gl_ioa_final"]),
    _say("Avery", "Avery: You. I am training a Slowpoke for our next battle. Take my rare League Card... and remember"
         " the name Avery!", _look=AVERY, condition=["gl_ioa_final"])))

# The Diglett hunt, condensed (Jordan 12-07): 30 Alolan Diglett across the island instead of 150, the Worker by the
# Dojo's bridge; his gifts (Bulbapedia's Fields of Honor page, each with its Hidden Ability but Raichu, never Shiny) at
# counts scaled to 30: 5 Meowth, 10 Slowpoke (King's Rock), 14 Vulpix, 17 Sandshrew, 20 Raichu, 23 Marowak, 26 Exeggutor,
# 28 Rowlet / Litten / Popplio (your first partner's type), 30 Diglett.
_DIG_ZONES = (("z_wr0201", 5), ("z_wr0202", 6), ("z_wr0203", 2), ("z_wr0204", 2), ("z_wr0205", 2), ("z_wr0206", 2),
              ("z_wr0207", 2), ("z_wr0208", 2), ("z_wr0209", 4), ("z_wr0210", 1), ("z_wr0211", 2))   # (Honeycalm Island's:
#  the Wetlands - the island's only reached over the sea)
DIG_TOTAL = sum(n for _z, n in _DIG_ZONES)


def _dig_spots():
    """Each zone's Diglett, spread through its own walkable tiles (both halves; the order of the file's tiles)."""
    out = []
    for zk, n in _DIG_ZONES:
        tiles = []
        for key, m in (("ISLE_OF_ARMOR_SOUTH", IS), ("ISLE_OF_ARMOR_NORTH", IN)):
            g, (ox, oz) = GEO[key], GEO[key]["origin"]
            if zk not in g["zones"]:
                continue
            ch = "0123456789abcdefghijklmnopqrstuvwxyz"[g["zones"].index(zk)]
            tiles += [(m, x, y) for y, r in enumerate(g["zone_rows"]) for x, c in enumerate(r)
                      if c == ch and m["art"][y][x] in '."' and (x + ox, y + oz) in ISLE_REACH]
        tiles.sort(key=lambda t: (t[0] is IN, t[2], t[1]))
        out += [tiles[(i * 2 + 1) * len(tiles) // (2 * n)] for i in range(n)] if tiles else []
    return out


for _i, (_m, _x, _y) in enumerate(_dig_spots(), 1):
    _add(_m, _x, _y, _ev("Diglett", "mon:2008", {
        "lines": ["(Three little hairs poke up out of the ground... an Alolan Diglett!)",
                  "(It pops up, waves, and tunnels off back to its Trainer.)"], "flag": "gl_ioa_dig_%d" % _i},
        ["gl_ioa_digtalk", "not:gl_ioa_dig_%d" % _i], no_tag=True))
_DIG_GIFTS = ((5, 2010, 5, "hidden", None), (10, 79, 10, "hidden", "KINGS_ROCK"), (14, 2006, 5, "hidden", None),
              (17, 2004, 5, "hidden", None), (20, 2003, 30, None, None), (23, 2018, 30, "hidden", None),
              (26, 2017, 30, "hidden", None), (28, {"810": 722, "813": 725, "816": 728, "default": 722}, 5, "hidden", None),
              (30, 2008, 20, "hidden", None))
_dw = [_ev("Diglett Trainer", STAND_INS["tr0155_00_muscle"], {
    "lines": ["Worker: Oi, that's my Diglett! ...Well, one of 'em. I've lost the whole lot round the island - %d of them!"
              % DIG_TOTAL, "Worker: Look for three little hairs poking out of the ground. Find 'em and I'll make it worth"
              " your while!"], "flag": "gl_ioa_digtalk"}, ["not:gl_ioa_digtalk"])]
for _n, _pid, _lvl, _ab, _held in _DIG_GIFTS:
    _g = {"lines": ["Worker: That's %d Diglett home! Here - a thank-you from me." % _n], "gift_pokemon": _pid,
          "gift_level": _lvl, "gift_no_shiny": True, "flag": "gl_ioa_digr_%d" % _n}
    if _ab:
        _g["gift_ability"] = _ab
    if _held:
        _g["gift_held"] = _held
    _dw.append(_ev("Diglett Trainer", STAND_INS["tr0155_00_muscle"], _g,
                   ["world:galar_story:diglett_%d" % _n, "not:gl_ioa_digr_%d" % _n]))
_dw.append(_say("Diglett Trainer", "Worker: Every last one of my Diglett, home safe! You're a star.",
                _look=STAND_INS["tr0155_00_muscle"], condition=["gl_ioa_digr_%d" % DIG_TOTAL]))
_dw.append(_say("Diglett Trainer", "Worker: Keep looking! Three little hairs, poking out of the ground.",
                _look=STAND_INS["tr0155_00_muscle"], condition=["gl_ioa_digtalk"]))
_add(IS, 174, 51, _dw)
_add(IS, 176, 51, _say("Notice board", "(DIGLETT WANTED! %d lost round the Isle of Armor. Found one? Tell the Worker by"
                     " the bridge.)" % DIG_TOTAL, _look="unseen"))


# ----------------------------------------------------------------------------------------------------- the Isle's seas
# 12-09 (Jordan: "Sea islands first"; galar_check/cuts_isle_sea.png, OK'd 12-06 - "get out to all those red dots"): the
# rest of a_wr0201's water plane in five maps round the island, by the water bike (gl_bike_water) - the Insular Sea's
# island and Stepping-Stone Sea's north (west), the Honeycalm Sea (north), Stepping-Stone's south (southwest), the
# Workout Sea's south and its big east islet (south, southeast). Each joins its neighbours across the water (and the
# little shore it shares), as the tundra's parts do; crossings you can't reach from Armor Station are dropped again.
# Their hidden items are Shield's own (galar_hidden.json, by _canon_hidden); no townsfolk.
# Left out, as on the island itself: the item balls (Shield fills them at random each day).
SEA_KEYS = ("ISLE_SEA_WEST", "ISLE_SEA_NORTH", "ISLE_SEA_SOUTHWEST", "ISLE_SEA_SOUTH", "ISLE_SEA_SOUTHEAST")
OUTSIDE = OUTSIDE + SEA_KEYS
_SEA = {k: _base(k) for k in SEA_KEYS}
# Tiles on the seams the scenes don't reach (one hole and the whole map draws flat): walled, from galar_sea_holes.json
# (dev/builders/galar_sea_holes.py reads them off the scenes).
_SEA_HOLES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "galar_sea_holes.json"), encoding="utf-8"))
for _k, _hs in _SEA_HOLES.items():
    for _x, _y in _hs:
        _SEA[_k]["art"][_y][_x] = "c"
_ISLE_ALL = dict(_SEA, ISLE_OF_ARMOR_NORTH=IN, ISLE_OF_ARMOR_SOUTH=IS)
_SEA_CHARS = "hjkqgilty"   # (walk_town.MORE_EXIT_CHARS: the ones the walker reads as ways out)


def _sea_char(m):
    used = set(m["exits"]) | {c for r in m["art"] for c in r}
    return next(c for c in _SEA_CHARS if c not in used)


def _sea_link(a_key, b_key, water_only=False):
    """Join two of the Isle's maps along their shared line (or the part of it they share), over water and shore alike:
    each side its own exit letter (a map's side may meet two maps)."""
    ga, gb = GEO[a_key], GEO[b_key]
    a, b = _ISLE_ALL[a_key], _ISLE_ALL[b_key]
    (ax, az), (bx, bz) = ga["origin"], gb["origin"]
    if az + ga["h"] == bz:
        pairs = [((x, ga["h"] - 1), (x + ax - bx, 0)) for x in range(ga["w"])]
    elif ax + ga["w"] == bx:
        pairs = [((ga["w"] - 1, y), (0, y + az - bz)) for y in range(ga["h"])]
    else:
        raise ValueError("%s and %s don't meet" % (a_key, b_key))
    ok = "o" if water_only else OPEN + "o"
    ca, cb = _sea_char(a), _sea_char(b)
    n = 0
    for (x1, y1), (x2, y2) in pairs:
        if 0 <= x2 < gb["w"] and 0 <= y2 < gb["h"] and a["art"][y1][x1] in ok and b["art"][y2][x2] in ok:
            a.setdefault("_sea_was", {})["%d,%d" % (x1, y1)] = a["art"][y1][x1]
            b.setdefault("_sea_was", {})["%d,%d" % (x2, y2)] = b["art"][y2][x2]
            a["art"][y1][x1], b["art"][y2][x2] = ca, cb
            a["edge_to"]["%d,%d" % (x1, y1)] = [x2, y2]
            b["edge_to"]["%d,%d" % (x2, y2)] = [x1, y1]
            n += 1
    assert n, "%s / %s: no open tile on the shared line" % (a_key, b_key)
    a["exits"][ca], b["exits"][cb] = KEYS.get(b_key, b_key), KEYS.get(a_key, a_key)


for _a, _b, _w in (("ISLE_SEA_WEST", "ISLE_SEA_NORTH", False), ("ISLE_SEA_WEST", "ISLE_OF_ARMOR_NORTH", False),
                   ("ISLE_SEA_WEST", "ISLE_SEA_SOUTHWEST", False), ("ISLE_SEA_WEST", "ISLE_OF_ARMOR_SOUTH", False),
                   ("ISLE_SEA_NORTH", "ISLE_OF_ARMOR_NORTH", False), ("ISLE_OF_ARMOR_NORTH", "ISLE_SEA_SOUTHEAST", False),
                   ("ISLE_OF_ARMOR_NORTH", "ISLE_OF_ARMOR_SOUTH", True),   # (their land crossings are _link's; this the sea's)
                   ("ISLE_SEA_SOUTHWEST", "ISLE_OF_ARMOR_SOUTH", False), ("ISLE_SEA_SOUTHWEST", "ISLE_SEA_SOUTH", False),
                   ("ISLE_OF_ARMOR_SOUTH", "ISLE_SEA_SOUTH", False), ("ISLE_OF_ARMOR_SOUTH", "ISLE_SEA_SOUTHEAST", False),
                   ("ISLE_SEA_SOUTH", "ISLE_SEA_SOUTHEAST", False)):
    _sea_link(_a, _b, _w)


def _sea_trim():
    """Keep the crossings you can get to from Armor Station on foot or by the water bike; the rest go back."""
    world = {}
    for k, m in _ISLE_ALL.items():
        ox, oz = GEO[k]["origin"]
        for y, r in enumerate(m["art"]):
            for x, c in enumerate(r):
                world[(x + ox, y + oz)] = c
    walk = set(OPEN + "o^v") | {c for m in _ISLE_ALL.values() for c in m["exits"] if c in _SEA_CHARS}
    ox, oz = GEO["ISLE_OF_ARMOR_SOUTH"]["origin"]
    start = (_isd[0] + ox, _isd[1] + 1 + oz)
    seen, todo = {start}, collections.deque([start])
    while todo:
        x, y = todo.popleft()
        for nb in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if nb not in seen and world.get(nb) in walk:
                seen.add(nb)
                todo.append(nb)
    for k, m in _ISLE_ALL.items():
        ox, oz = GEO[k]["origin"]
        for xy, was in list((m.get("_sea_was") or {}).items()):
            x, y = map(int, xy.split(","))
            if (x + ox, y + oz) not in seen:
                m["art"][y][x] = was
                del m["edge_to"][xy]
        m.pop("_sea_was", None)
        for ch in [c for c in m["exits"] if c in _SEA_CHARS]:
            if not any(ch in r for r in m["art"]):
                del m["exits"][ch]
    return seen


import collections   # noqa: E402
ISLE_SEA_REACH = _sea_trim()
for _m in _ISLE_ALL.values():   # (each map's water reached from more than one side: the build's check starts at every way out)
    _m["parts"] = True
# (No townsfolk out here: the file's "TradeNPC" figures are the spots its one wandering trader may stand at - our Regina
# - and "SUB018_NPC" is a side job's; they stood here as Townspeople with Wedgehurst's lines until 12-15.)
ISW, ISN, ISSW, ISS, ISSE = (_SEA[k] for k in SEA_KEYS)


# ------------------------------------------------------------------------------------------------------ the item balls
# 12-09 (Jordan: "place the item balls"): Shield's 57 item balls on the Isle and its seas, at the file's own spots
# (galar_geo.json's ItemNormal / ItemRare). The file leaves each ball's contents to its script, so they come from
# Bulbapedia's area pages (saved in sources/galar: Items, each with where it lies), matched spot by spot - a zone's TRs
# on its ItemRare balls (they line up in every zone), the rest by the page's directions and landmarks (the towers, the
# Dojo, the station, the caves, the dens). A TR is the TM of its move here. Left out: Warm-Up Tunnel's Max Mushrooms x3
# (no ball for it in the file), the gifts and Berry-tree drops the pages list beside the balls.
_TR = lambda n, mv: ({n: 1}, "%s (%s)" % (n, mv))   # noqa: E731
ISLE_BALLS = (
    # (map, x, y, flag, gift, name) - Soothing Wetlands
    (IN, 139, 191, "tr77", *_TR("TM081", "Grass Knot")), (IN, 169, 219, "tr45", *_TR("TM209", "Muddy Water")),
    (IN, 67, 222, "tr26", *_TR("TM047", "Endure")), (IN, 144, 221, "sludge", {"BLACK_SLUDGE": 1}, "Black Sludge"),
    (IN, 167, 232, "damp", {"DAMP_ROCK": 1}, "a Damp Rock"), (IN, 86, 177, "doll", {"POKE_DOLL": 1}, "a Poke Doll"),
    (IN, 154, 205, "protein", {"PROTEIN": 1}, "a Protein"),
    # Forest of Focus
    (IN, 163, 155, "tr78", *_TR("TM214", "Sludge Wave")), (IN, 192, 152, "leaf", {"LEAF_STONE": 1}, "a Leaf Stone"),
    (IN, 141, 148, "hyper", {"HYPER_POTION": 1}, "a Hyper Potion"), (IN, 140, 134, "shed", {"SHED_SHELL": 1}, "a Shed Shell"),
    (IN, 115, 135, "seed", {"MIRACLE_SEED": 1}, "a Miracle Seed"),
    # Challenge Beach (behind the Tower of Waters: Mystic Water, TR98)
    (IN, 19, 107, "mystic", {"MYSTIC_WATER": 1}, "Mystic Water"), (IN, 22, 104, "tr98", *_TR("TM110", "Liquidation")),
    (IN, 83, 166, "tr80", *_TR("TM072", "Electro Ball")), (IN, 54, 180, "zinc", {"ZINC": 1}, "a Zinc"),
    (IN, 46, 213, "cell", {"CELL_BATTERY": 1}, "a Cell Battery"),
    # Challenge Road (behind the Tower of Darkness: Black Glasses, TR95)
    (IN, 263, 160, "coat", {"METAL_COAT": 1}, "a Metal Coat"), (IN, 263, 124, "band", {"MUSCLE_BAND": 1}, "a Muscle Band"),
    (IN, 287, 110, "glasses", {"BLACK_GLASSES": 1}, "Black Glasses"), (IN, 283, 108, "tr95", *_TR("TM221", "Throat Chop")),
    # Brawlers' Cave
    (IN, 265, 173, "tr31", *_TR("TM265", "Iron Tail")), (IN, 241, 185, "iron", {"IRON": 1}, "an Iron"),
    (IN, 225, 167, "bone", {"RARE_BONE": 1}, "a Rare Bone"),
    # Courageous Cavern
    (IN, 90, 208, "tr37", *_TR("TM087", "Taunt")), (IN, 80, 250, "icy", {"ICY_ROCK": 1}, "an Icy Rock"),
    # Training Lowlands and the Warm-Up Tunnel
    (IN, 186, 98, "tr49", *_TR("TM129", "Calm Mind")), (IN, 234, 136, "carbos", {"CARBOS": 1}, "a Carbos"),
    (IN, 238, 113, "milk", {"MOOMOO_MILK": 1}, "a Moomoo Milk"), (IN, 243, 90, "upgrade", {"UPGRADE": 1}, "an Upgrade"),
    (IN, 247, 78, "tr76", *_TR("TM116", "Stealth Rock")),
    # Potbottom Desert
    (IN, 309, 28, "tr21", *_TR("TM134", "Reversal")), (IN, 312, 74, "tr87", *_TR("TM106", "Drill Run")),
    (IN, 271, 44, "helmet", {"ROCKY_HELMET": 1}, "a Rocky Helmet"), (IN, 275, 72, "smooth", {"SMOOTH_ROCK": 1}, "a Smooth Rock"),
    (IN, 289, 50, "flame", {"FLAME_ORB": 1}, "a Flame Orb"), (IN, 295, 32, "fire", {"FIRE_STONE": 1}, "a Fire Stone"),
    (IN, 319, 52, "protector", {"PROTECTOR": 1}, "a Protector"),
    # Honeycalm Sea and Island (TR19 a tile up its dead end: the file's spot, 116,101, joins the path only by a corner)
    (IN, 115, 100, "tr19", *_TR("TM266", "Tri Attack")), (IN, 166, 31, "scale", {"DRAGON_SCALE": 1}, "a Dragon Scale"),
    (IN, 80, 22, "tr96", *_TR("TM131", "Pollen Puff")),
    # Fields of Honor (round the station and the Master Dojo)
    (IS, 101, 93, "maxrevive", {"MAX_REVIVE": 1}, "a Max Revive"), (IS, 157, 51, "sun", {"SUN_STONE": 1}, "a Sun Stone"),
    (IS, 174, 10, "belt", {"EXPERT_BELT": 1}, "an Expert Belt"), (IS, 203, 14, "tr64", *_TR("TM158", "Focus Blast")),
    (IS, 211, 32, "hpup", {"HP_UP": 1}, "an HP Up"),
    # Loop Lagoon
    (IS, 50, 8, "tr25", *_TR("TM054", "Psyshock")), (IS, 23, 32, "incense", {"SEA_INCENSE": 1}, "a Sea Incense"),
    (IS, 67, 53, "heat", {"HEAT_ROCK": 1}, "a Heat Rock"),
    # Workout Sea (TR43 on the Rotom island's cliff; Destiny Knot on the Ditto island, the big east islet)
    (ISS, 9, 32, "tr43", *_TR("TM157", "Overheat")), (IS, 157, 122, "candy", {"RARE_CANDY": 1}, "a Rare Candy"),
    (ISS, 176, 62, "calcium", {"CALCIUM": 1}, "a Calcium"), (ISSE, 10, 150, "disc", {"DUBIOUS_DISC": 1}, "a Dubious Disc"),
    (ISSE, 72, 18, "knot", {"DESTINY_KNOT": 1}, "a Destiny Knot"),
    # Stepping-Stone Sea and the Insular Sea
    (ISW, 156, 286, "tr89", *_TR("TM160", "Hurricane")), (ISSW, 133, 83, "toxic", {"TOXIC_ORB": 1}, "a Toxic Orb"),
    (ISW, 135, 133, "tr62", *_TR("TM115", "Dragon Pulse")),
)
for _m, _x, _y, _f, _g, _nm in ISLE_BALLS:
    _ball(_m, _x, _y, "gl_ioa_ball_" + _f, _g, _nm)
# The Workout Sea islet's twig weaver (Shield's z_wr0221_WIFE_I): eight Galarica Twigs for a Galarica Cuff (G3 12-14).
_add(ISSE, 53, 12, _ev("Woman", STAND_INS["tr0152_00_middleF"], {   # (workerF: no sheet yet)
    "world": "galar_story", "lines": ["Woman: I weave Galarica Twigs into a cuff that Galarian Slowpoke just love."],
    "twig_trade": {"need": 8, "give": "GALARICA_CUFF", "flag": "gl_ioa_cuff",
                   "short": ["Woman: Bring me {need} Galarica Twigs and I'll make you one. (You have {have}.)"],
                   "thanks": ["Woman: Snip, twist, weave... there! A Galarica Cuff."],
                   "done": ["Woman: Put that Cuff on a Galarian Slowpoke's arm and see what happens!"]}}))
_add(ISSE, 56, 12, {"text": "Woman", "action": "EVENT", "_look": STAND_INS["tr0152_00_middleF"],   # (G13: ten ore, EVs reset)
                    "event": {"world": "galar_armorite", "who": "evs"}})

# G13 batch 2 (12-15, src/world/galar_dojo.py): Restricted Sparring's student on the Battle Court, the rival's and Honey's
# daily rematches there (Honey also takes the Dojo's Watt donations), the vending machine the donations fill, and Regina
# the wandering trader - the Workout Sea, then the Training Lowlands by the Challenge Road steps, then the Soothing
# Wetlands by the Dojo's path, moving on after each trade (places ours).
_add(_ct, 83, 89, {"text": "Student", "action": "EVENT", "_look": STUDENT_F, "condition": ["gl_ioa_final"],
                   "event": {"world": "galar_dojo", "who": "spar"}})
for _side, _nm in ((SWORD, "Klara"), (SHIELD, "Avery")):
    _add(_ct, 84, 42, {"text": _nm, "action": "EVENT", "_look": _RIVAL[_side][1], "condition": ["gl_ioa_final", _side],
                       "event": {"world": "galar_dojo", "who": "rival"}})
_add(_ct, 77, 76, {"text": "Honey", "action": "EVENT", "_look": HONEY, "condition": ["gl_ioa_final"],
                   "event": {"world": "galar_dojo", "who": "honey"}})
_add(_dj, 34, 14, {"text": "Student", "action": "EVENT", "_look": STUDENT_M,   # (minds the vending machines)
                   "condition": ["gl_ioa_final"], "event": {"world": "galar_dojo", "who": "vending"}})
for _m, _x, _y, _c in ((ISSE, 59, 12, ["not:gl_regina_1", "not:gl_regina_2"]), (IN, 232, 106, ["gl_regina_1"]),
                       (IN, 150, 207, ["gl_regina_2"])):
    _add(_m, _x, _y, {"text": "Regina", "action": "EVENT", "_look": STAND_INS["tr0150_00_youngF"],
                      "condition": list(_c), "event": {"world": "galar_dojo", "who": "regina"}})
