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
                                "travel": "ISLE_OF_ARMOR", "land_floor": [1, 10, 5]}, ["gl_ioa_slowpoke"]),
])


# ============================================================================== 10b: the story to Kubfu (12-07)
# Bulbapedia, The Isle of Armor parts 1-3. The rival student is Klara in Sword, Avery in Shield. Every battle has the
# walkthrough's two level sets, Lv.A/B: A while you're on the Gym Challenge, B once you're Champion (the Isle's wild
# Pokemon are Lv 60+ after the title: part 6) - two copies of each battle, one per set.
KLARA, AVERY = "sheet:gl_klara.png", "sheet:kx_psychic.png"          # (Avery: a stand-in till his sheet, Jordan 12-07)
MUSTARD, HONEY = "sheet:kx_veteran_m.png", "sheet:kx_lady.png"        # (stand-ins till their sheets)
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
_dj["scenes"] = _fight_scenes((14, 14, 26, 18), (20, 9), "gl_ioa_mustard1_s", IOA_M1, look=MUSTARD)
SLOW_FLAGS = ["gl_ioa_slow1", "gl_ioa_slow2", "gl_ioa_slow3"]
_add(_dj, 20, 8, _fight_opts("Mustard", IOA_M1, look=MUSTARD) + [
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
         condition=["gl_ioa_trial1"]),
])
_add(_dj, 7, 8, _say("Student", "Student: The Master used to be Galar's Champion, you know. Undefeated for eighteen"
                     " years!", _look=STUDENT_M))
_add(_dj, 13, 3, _say("Student", "Student: Every student trains hard here. And eats loads. Honey's cooking is the best!",
                      _look=STUDENT_F))
_add(_dj, 26, 9, _say("Student", "Student: I failed the Slowpoke trial three times. They're SO fast!", _look=STUDENT_M))
_add(_dj, 9, 15, {"text": "Rest", "action": "HEAL", "_look": STUDENT_F})

# Step 5 - Trial 1: three fast Galarian Slowpoke in the Soothing Wetlands (Lv 17, Bulbapedia part 2). A battle you
# can't run from; beaten, it drops its piece of the uniform.
for _i, (_x, _y) in enumerate(((95, 186), (118, 192), (100, 203))):
    _add(IN, _x, _y, [
        _ev("Slowpoke", "mon:%d" % IOA_SLOWPOKE,
            {"lines": ["(A Galarian Slowpoke zips round in circles - it's holding a scrap of uniform!)"],
             "world": "galar_story", "boss": {"id": IOA_SLOWPOKE, "level": lv, "flag": SLOW_FLAGS[_i]}},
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
    _add(_f5, 7, 7 if _tn == "waters" else 6, _fight_opts("Mustard", _mk, look=MUSTARD) + [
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
