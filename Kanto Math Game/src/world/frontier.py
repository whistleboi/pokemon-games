"""Hoenn's Battle Frontier (Emerald), made simple (Jordan, 11-14): each of the seven facilities is a streak of
single trainer battles against random Frontier trainers with random Frontier Pokemon (Emerald's own lists:
assets/data/frontier_gen3.json, from Bulbapedia), then the facility's Frontier Brain.
- First challenge: 5 wins in a row, then the Brain (the Silver Symbol).
- After that: 10 wins in a row, then the Brain's stronger team (the Gold Symbol). Again after that: 10 and the Gold team.
  (Jordan, 11-14: shorter streaks, "more realistic for kids": intervals of 5.)
- A loss ends the streak (no whiting out: the team is healed and you're back in the lobby).
- The team is healed before every battle of a streak, as the Frontier does.
The streak's count is a story flag, "frontier_<facility>_wins"; the Symbols "frontier_<facility>_silver" / "_gold".
All seven Silver Symbols: hoenn_battle_frontier_cleared (the Journal's Battle Frontier mission)."""
import json
import os
import random

FIRST, AGAIN = 5, 10
MAISONS = {"maison"}   # (the Battle Maisons: a Chatelaine, no Symbol - Hoenn's, and Kalos's two below)

# (Hoenn's Brains: Emerald's own pictures em_tp_82-88, hoenn_rom_tools/em_trainer_pics.py; Nita: sd_nita.png, as Kalos's Maison - 12-08)
# facility: (its Brain's title and name, sprite, Silver team, Gold team (Emerald's), the Symbol's name)
# The Factory's Head Noland battles with rental Pokemon in Emerald: here his team is three random strong ones.
BRAINS = {
    "tower": ("Salon Maiden Anabel", "em_tp_82.png", [65, 244, 143], [243, 381, 143], "Ability"),
    "dome": ("Dome Ace Tucker", "em_tp_83.png", [260, 373, 6], [373, 376, 380], "Tactics"),
    "palace": ("Palace Maven Spenser", "em_tp_84.png", [169, 289, 131], [245, 94, 289], "Spirits"),
    "arena": ("Arena Tycoon Greta", "em_tp_85.png", [214, 197, 292], [197, 94, 286], "Guts"),
    "factory": ("Factory Head Noland", "em_tp_86.png", None, None, "Knowledge"),
    "pike": ("Pike Queen Lucy", "em_tp_87.png", [336, 350, 213], [130, 208, 350], "Luck"),
    "pyramid": ("Pyramid King Brandon", "em_tp_88.png", [377, 378, 379], [243, 244, 245], "Brave"),
    # the Battle Maison (Omega Ruby / Alpha Sapphire's, from the Battle Resort: Jordan 11-14, in Emerald's Battle Tent):
    # its singles Chatelaine, Nita; her teams kept to Hoenn's Gen 1-3 Pokemon (Jordan: Gen 3 or earlier for Hoenn)
    "maison": ("Chatelaine Nita", "sd_nita.png", [36, 282, 350], [282, 376, 373], "Maison"),
    # Johto's Battle Frontier (HeartGold / SoulSilver; Jordan 11-16: "real streaks per facility"). The Brains' teams and moves are the
    # game file's own (a/2/0/2 trainers, a/2/0/3 sets; first print = Silver, second = Gold). Thorton (rentals) and Argenta (the Hall's
    # pool) have no fixed team in the game: a random strong one here, as for Emerald's Noland. Prints, not Symbols.
    # (12-08: each Brain's own picture, Platinum's - the same five Brains as HGSS's Frontier; were master.png)
    "jtower": ("Tower Tycoon Palmer", "palmer.png", [464, 350, 149], [485, 488, 486], "Tower"),
    "jfactory": ("Factory Head Thorton", "thorton.png", None, None, "Factory"),
    "jhall": ("Hall Matron Argenta", "argenta.png", None, None, "Hall"),
    "jcastle": ("Castle Valet Darach", "darach.png", [395, 398, 229], [395, 475, 244], "Castle"),
    "jarcade": ("Arcade Star Dahlia", "dahlia.png", [308, 272, 477], [257, 468, 145], "Arcade"),
}
# The Johto Brains' own moves (HGSS, by species; Darach's first of his two sets for each).
BRAIN_MOVES = {
    "jtower": ({"464": ["ROCK-WRECKER", "EARTHQUAKE", "CRUNCH", "ROAR"], "350": ["SURF", "ICE-BEAM", "ATTRACT", "HYPNOSIS"],
                "149": ["DRAGON-CLAW", "AERIAL-ACE", "THUNDER-WAVE", "DRAGON-DANCE"]},
               {"485": ["MAGMA-STORM", "FLASH-CANNON", "EARTH-POWER", "EXPLOSION"], "488": ["PSYCHIC", "ICE-BEAM", "SIGNAL-BEAM", "MOONLIGHT"],
                "486": ["CRUSH-GRIP", "EARTHQUAKE", "STONE-EDGE", "DRAIN-PUNCH"]}),
    "jarcade": ({"308": ["ZEN-HEADBUTT", "REVERSAL", "ENDURE", "FAKE-OUT"], "272": ["WATERFALL", "RAZOR-LEAF", "DRAIN-PUNCH", "SWORDS-DANCE"],
                 "477": ["SHADOW-PUNCH", "FLING", "WILL-O-WISP", "TRICK-ROOM"]},
                {"257": ["FLARE-BLITZ", "SUPERPOWER", "THUNDER-PUNCH", "NIGHT-SLASH"], "468": ["HYPER-BEAM", "AIR-SLASH", "AURA-SPHERE", "PSYCHIC"],
                 "145": ["THUNDERBOLT", "AIR-CUTTER", "HEAT-WAVE", "SIGNAL-BEAM"]}),
    "jcastle": ({"395": ["WATERFALL", "METAL-CLAW", "BRICK-BREAK", "KNOCK-OFF"], "398": ["RETURN", "AERIAL-ACE", "DOUBLE-TEAM", "ROOST"],
                 "229": ["FIRE-FANG", "CRUNCH", "ROAR", "COUNTER"]},
                {"395": ["SURF", "EARTHQUAKE", "BLIZZARD", "SIGNAL-BEAM"], "475": ["PSYCHO-CUT", "STONE-EDGE", "AERIAL-ACE", "X-SCISSOR"],
                 "244": ["FIRE-BLAST", "SOLAR-BEAM", "HYPER-BEAM", "SUNNY-DAY"]}),
}
# The Gen IV Brains' held items, in team order (Silver team, Gold team): Serebii's Pokearth Battle Frontier page for Platinum
# (sources/sinnoh, Jordan 11-22); HGSS's Brains are the same people with the same sets.
BRAIN_HELD = {
    "jtower": (["FOCUS_BAND", "SHELL_BELL", "LUM_BERRY"], ["FOCUS_SASH", "LEFTOVERS", "BRIGHT_POWDER"]),
    "jcastle": (["RAZOR_CLAW", "KINGS_ROCK", "FOCUS_SASH"], ["QUICK_CLAW", "SCOPE_LENS", "SHUCA_BERRY"]),
    "jarcade": (["SALAC_BERRY", "MUSCLE_BAND", "IRON_BALL"], ["WHITE_HERB", "EXPERT_BELT", "BRIGHT_POWDER"]),
}
JOHTO_FIVE = ["jtower", "jfactory", "jhall", "jcastle", "jarcade"]
# Sinnoh's Battle Frontier (Platinum; Jordan 11-22: "that is the next place to build"): the same five facilities and Brains as
# HeartGold / SoulSilver's (HGSS reused Platinum's Frontier: the same map, D32, its rooms tile for tile), its own streaks and Prints.
SINNOH_FIVE = ["stower", "sfactory", "shall", "scastle", "sarcade"]
for _j, _s in zip(JOHTO_FIVE, SINNOH_FIVE):
    BRAINS[_s] = BRAINS[_j]
    if _j in BRAIN_MOVES:
        BRAIN_MOVES[_s] = BRAIN_MOVES[_j]
    if _j in BRAIN_HELD:
        BRAIN_HELD[_s] = BRAIN_HELD[_j]
for _s, _pic in zip(SINNOH_FIVE, ("palmer.png", "thorton.png", "argenta.png", "darach.png", "dahlia.png")):   # (12-08: Platinum's
    BRAINS[_s] = (BRAINS[_s][0], _pic) + tuple(BRAINS[_s][2:])                                              #  own portraits, trfgra 97, 99-102)
GEN4 = set(JOHTO_FIVE) | set(SINNOH_FIVE)   # (Gen IV's facilities: its own trainers, Prints not Symbols)
FRONTIER_SEVEN = [f for f in BRAINS if f != "maison" and f not in GEN4]   # (the Symbols: the Maison gives none of its own)
NAMES = {"tower": "Battle Tower", "dome": "Battle Dome", "palace": "Battle Palace", "arena": "Battle Arena",
         "factory": "Battle Factory", "pike": "Battle Pike", "pyramid": "Battle Pyramid", "maison": "Battle Maison",
         "jtower": "Battle Tower", "jfactory": "Battle Factory", "jhall": "Battle Hall", "jcastle": "Battle Castle", "jarcade": "Battle Arcade",
         "stower": "Battle Tower", "sfactory": "Battle Factory", "shall": "Battle Hall", "scastle": "Battle Castle", "sarcade": "Battle Arcade"}
# Orre's Battle Tower (the fan game Pokemon Orre 2.1.1's, after Orre's League - Jordan 11-24, questions/ORRE.md 10b: "all
# three"): no Brain, an endless streak each, its best kept. "otower" single battles (three Pokemon a side, Lv 50); "otower2"
# 2-on-2 double battles (exactly two Pokemon); "olc" the Little Cup (three unevolved Pokemon that can still evolve, Lv 5 or
# under; the tower's seller has some for BP - src/world/orre_frontier.py). Emerald's Frontier trainers, Gen 3 Pokemon.
ENDLESS = {"otower": (3, 50, False), "otower2": (2, 50, True), "olc": (3, 5, False)}   # facility: (team size, level, double)
NAMES.update({"otower": "Battle Tower", "otower2": "Battle Tower's 2-on-2", "olc": "Battle Tower's Little Cup"})
# Hoenn's Battle Tower, its other two rooms (Emerald's Double and Multi Battle Rooms; Jordan 11-24, questions/HOENN.md 15): no
# Brain there in Emerald (Anabel battles in the singles room only), so an endless streak each, its best kept, as Orre's. Lv None:
# the opponents' levels are the Frontier's usual. The Multi room: you and a partner you pick (src/world/hoenn_frontier.py)
# against two Trainers, two Pokemon each, as Emerald's.
ENDLESS.update({"tower_double": (4, None, True), "tower_multi": (2, None, True)})
# Alola's Battle Tree (Ultra Sun / Ultra Moon, past Poni Gauntlet; Alola batch 14b): its two Battle Legends - Red in the Single
# Battles, Blue in the Double Battles (four Pokemon a side) - with the Frontier's streaks (FIRST, then AGAIN, as the others).
# Their teams: Ultra Moon's own (trainers 159 / 160, the first battle's; the same for the Gold: the file's Tree teams
# vary by streak, a/2/8 not read yet). No Symbols: your name on the Tree's board.
BRAINS["tree"] = ("Battle Legend Red", "red.png", [25, 131, 143, 3, 6, 9], [25, 131, 143, 3, 6, 9], "Tree")
BRAINS["tree_double"] = ("Battle Legend Blue", "blue.png", [65, 68, 142, 103, 59, 130], [65, 68, 142, 103, 59, 130], "Tree")
_RED = {"25": ["VOLT-TACKLE", "QUICK-ATTACK", "LIGHT-SCREEN", "NUZZLE"], "131": ["SURF", "BLIZZARD", "ICE-SHARD", "PSYCHIC"],
        "143": ["BODY-SLAM", "HEAVY-SLAM", "CRUNCH", "HIGH-HORSEPOWER"], "3": ["LEAF-STORM", "LEECH-SEED", "SLUDGE-BOMB", "EARTHQUAKE"],
        "6": ["FIRE-BLAST", "AIR-SLASH", "FOCUS-BLAST", "WILL-O-WISP"], "9": ["HYDRO-PUMP", "FLASH-CANNON", "DARK-PULSE", "ICE-BEAM"]}
_BLUE = {"65": ["PSYCHIC", "FUTURE-SIGHT", "SHADOW-BALL", "REFLECT"], "68": ["CROSS-CHOP", "BULK-UP", "KNOCK-OFF", "POISON-JAB"],
         "142": ["ROCK-SLIDE", "CRUNCH", "IRON-HEAD", "SKY-DROP"], "103": ["LEAF-STORM", "PSYCHIC", "SLUDGE-BOMB", "HYPNOSIS"],
         "59": ["EXTREME-SPEED", "FLARE-BLITZ", "THUNDER-FANG", "BULLDOZE"], "130": ["AQUA-TAIL", "CRUNCH", "ICE-FANG", "DRAGON-DANCE"]}
BRAIN_MOVES.update({"tree": (_RED, _RED), "tree_double": (_BLUE, _BLUE)})
BRAIN_HELD["tree"] = (["LIGHT_BALL", None, None, None, None, None], ["LIGHT_BALL", None, None, None, None, None])
NAMES.update({"tree": "Battle Tree", "tree_double": "Battle Tree's Double Battles"})
TREE = {"tree", "tree_double"}
DOUBLES = {"tree_double"}   # (four a side, two out at once)
# The Tree's Multi Battles (Alola batch 18c; the counter, the partners you scout: src/world/battle_tree.py): you and a
# partner against two Trainers, two Pokemon each; Red and Blue together at the end of the streak (the same streaks).
BRAINS["tree_multi"] = ("Battle Legends Red & Blue", "red.png", [25, 131, 65, 68], [3, 6, 59, 130], "Tree")
NAMES["tree_multi"] = "Battle Tree's Multi Battles"
TREE.add("tree_multi")
# The Tree's Super courses (Alola batch 19, Ultra Sun / Ultra Moon's Super Single, Double and Multi Battles): each opens once
# that format's Battle Legend has fallen in its normal course (its "silver" flag); the counter then asks which course
# (src/world/battle_tree.py). Their own streaks, stronger Trainers from the start, the Legends' second teams every time;
# SUPER_WINS to the Legend (USUM's 50th battle; our streaks are shorter, as the normal course's 20 is our 5 / 10).
SUPER = {"tree": "tree_super", "tree_double": "tree_double_super", "tree_multi": "tree_multi_super"}
SUPER_OF = {v: k for k, v in SUPER.items()}
SUPER_WINS = AGAIN
for _n, _s in SUPER.items():
    BRAINS[_s] = BRAINS[_n]
    if _n in BRAIN_MOVES:
        BRAIN_MOVES[_s] = BRAIN_MOVES[_n]
    if _n in BRAIN_HELD:
        BRAIN_HELD[_s] = BRAIN_HELD[_n]
NAMES.update({"tree_super": "Battle Tree's Super Single Battles", "tree_double_super": "Battle Tree's Super Double Battles",
              "tree_multi_super": "Battle Tree's Super Multi Battles"})
TREE.update(SUPER_OF)
DOUBLES.add("tree_double_super")


def super_open(game, fac):
    """True once this Tree format's Super course is open (its Battle Legend beaten in the normal course)."""
    return fac in SUPER and bool(_flags(game).get(f"frontier_{fac}_silver"))
# Alola's Battle Agency (Festival Plaza's, left out - questions/ALOLA.md 6: it stands as Royal Avenue's counter; Alola
# batch 16a): three Pokemon a side at Lv. 50, an endless streak, its best kept, BP for each win (no Brain, as Orre's Tower).
ENDLESS["agency"] = (3, 50, False)
NAMES["agency"] = "Battle Agency"
NAMES.update({"tower_double": "Battle Tower's Double Battle Room", "tower_multi": "Battle Tower's Multi Battle Room"})
_LC = None


def lc_pool(game):
    """The Little Cup's Pokemon: Gen 3 and earlier, the first of a line that still evolves by level (no legends, no babies
    that only evolve by friendship)."""
    global _LC
    if _LC is None:
        with open(os.path.join(game.assets.assets_dir, "data", "pokemon_levels.json"), encoding="utf-8") as f:
            lv = json.load(f)
        pairs = [tuple(int(x) for x in k.split(">")) + (v,) for k, v in lv["pairs"].items()]
        later = {b for a, b, _v in pairs}
        _LC = sorted({a for a, b, v in pairs if a <= 386 and b <= 386 and a not in later and isinstance(v, dict) and v.get("level")})
    return _LC


def best(game, fac):
    return int(_flags(game).get(f"frontier_{fac}_best", 0) or 0)


def rule_problem(game, fac):
    """Why your party can't enter this facility (lines), else None."""
    if fac not in ENDLESS:
        return None
    team = [p for p in game.story_manager.player_team if p is not None and not getattr(p, "is_egg", False)]
    if fac in ("tower_double", "tower_multi") and len([p for p in team if p.current_hp > 0]) < (2 if fac == "tower_double" else 1):
        return ["Double battles take at least two Pokemon that can battle. Heal your team or bring more, then come back."]
    if fac == "tower_multi" and not _flags(game).get("frontier_multi_partner"):
        return ["Please choose a partner first!"]
    if fac == "otower2" and len(team) != 2:
        return ["The 2-on-2 challenge takes exactly two Pokemon. Leave the rest in the PC, then come back."]
    if fac == "olc":
        pool = set(lc_pool(game))
        bad = [p for p in team if int(p.level) > 5 or int(getattr(p, "id", 0)) not in pool]
        if len(team) != 3 or bad:
            return ["The Little Cup takes exactly three Pokemon, each Lv 5 or under and not yet evolved - ones that can still evolve.",
                    "The seller here has some for Battle Points."]
    return None


_DATA = None
_DATA4 = None


def data4(game):
    """Platinum / HeartGold / SoulSilver's own Frontier trainers (assets/data/frontier_gen4.json: 300, none repeating Emerald's;
    Jordan 11-22: "add the missing frontier trainers from johto"). Johto's facilities draw from these."""
    global _DATA4
    if _DATA4 is None:
        with open(os.path.join(game.assets.assets_dir, "data", "frontier_gen4.json"), encoding="utf-8") as f:
            _DATA4 = json.load(f)
    return _DATA4


def data(game):
    global _DATA
    if _DATA is None:
        with open(os.path.join(game.assets.assets_dir, "data", "frontier_gen3.json"), encoding="utf-8") as f:
            _DATA = json.load(f)
    return _DATA


def _flags(game):
    return game.story_manager.story_flags


def wins(game, fac):
    return int(_flags(game).get(f"frontier_{fac}_wins", 0) or 0)


def goal(game, fac):
    """Wins needed before the Brain: 5 the first time, 10 after the Silver Symbol. (Orre's endless streaks: no Brain.)"""
    if fac in ENDLESS:
        return 10 ** 9
    if fac in SUPER_OF:   # (the Tree's Super courses: the same every time)
        return SUPER_WINS
    return AGAIN if _flags(game).get(f"frontier_{fac}_silver") else FIRST


def trainer_column(game, fac):
    """Which of Emerald's eight trainer columns (its battles 1-7, 8-14, ... 50-56) may appear now. Our streaks are shorter
    (FIRST wins to the Silver Symbol, AGAIN to the Gold), so the columns are spread over them: 0-3 on the way to the Silver,
    4-7 to the Gold - every column's trainers turn up (with wins // 7 only the first two ever did; the encyclopedia, 11-24)."""
    w = wins(game, fac)
    if _flags(game).get(f"frontier_{fac}_silver") or fac in SUPER_OF:
        return min(7, 4 + w * 4 // max(1, AGAIN))
    return min(3, w * 4 // max(1, FIRST))


def brain_next(game, fac):
    return wins(game, fac) >= goal(game, fac)


def _team(game, groups, n=3, fac=None):
    src = data4(game) if fac in GEN4 and data4(game).get("groups") else data(game)   # (Johto and Sinnoh: Gen IV's own Tower sets' Pokemon - HGSS's are Platinum's, 11-24)
    pool = [i for g in groups for i in src["groups"].get(str(g), [])]
    team = []
    while len(team) < n and pool:
        pid = random.choice(pool)
        pool = [i for i in pool if i != pid]
        team.append(pid)
    return team


def _groups(game, fac):
    """Stronger Pokemon as the streak goes on (Emerald's groups - Johto's from HGSS: 0 the weakest, 3 the strongest)."""
    w, g = wins(game, fac), goal(game, fac)
    if g == FIRST:
        return [0, 1] if w < 2 else [1, 2] if w < 4 else [2, 3]
    return [2, 3] if w < 5 else [3]


# Emerald's picture number for each of its Frontier classes (frontier_gen3.json "class"; em_trainer_pics.json)
EM_PIC = {"Triathlete♂": 56, "Triathlete♀": 57, "Bug Maniac": 31, "Ruin Maniac": 16, "Collector": 5, "Youngster": 53,
          "Lass": 77, "Fisherman": 55, "Guitarist": 27, "Bird Keeper": 4, "Sailor": 68, "Hiker": 0, "Kindler": 28, "Gentleman": 35,
          "Cooltrainer♂": 3, "Cooltrainer♀": 20, "Dragon Tamer": 62, "Pokéfan♂": 51, "Pokéfan♀": 52,
          "PKMN Breeder♂": 32, "PKMN Breeder♀": 2, "Parasol Lady": 65, "Beauty": 22, "Aroma Lady": 15, "Black Belt": 11,
          "Battle Girl": 64, "Expert♂": 9, "Expert♀": 24, "Psychic♂": 33, "Psychic♀": 34, "Hex Maniac": 14,
          "PokéManiac": 25, "PKMN Ranger♂": 74, "PKMN Ranger♀": 75, "School Kid♂": 48, "School Kid♀": 49,
          "Rich Boy": 23, "Lady": 21, "Camper": 29, "Picnicker": 30, "Tuber♂": 19, "Tuber♀": 18, "Swimmer♂": 7,
          "Swimmer♀": 66, "Bug Catcher": 73, "Ninja Boy": 63}
EMERALD_FACS = {"tower", "dome", "palace", "arena", "factory", "pike", "pyramid", "tower_double", "tower_multi", "maison"}


def _pic(t, fac):
    """A Frontier trainer's battle picture. Hoenn's facilities show Emerald's own picture of the class (em_tp_<n>.png,
    hoenn_rom_tools/em_trainer_pics.py; 12-08, the game's own art first); everywhere else the shared one in frontier_gen3.json."""
    n = EM_PIC.get(t["class"]) if fac in EMERALD_FACS else None
    return f"em_tp_{n}.png" if n is not None else t["sprite"]


def next_trainer(game, fac):
    """The next opponent's trainer info (as a trainer_pool entry): a random Frontier trainer, or the Brain."""
    if fac in ENDLESS:   # (Orre's Battle Tower: Emerald's trainers; the Little Cup's from its own pool)
        n, lvl, double = ENDLESS[fac]
        t = random.choice(data(game)["trainers"])
        cls = t["class"].rstrip("♂♀")
        w = wins(game, fac)
        team = random.sample(lc_pool(game), n) if fac == "olc" else _team(game, [2, 3] if w < 10 else [3], n)
        info = {"name": f"{cls} {t['name']}", "class": cls.upper().replace(" ", "_").replace("É", "E").replace("é", "E"),
                "sprite": _pic(t, fac), "team": team}
        if lvl:
            info["levels"] = [lvl] * len(team)
        if double:
            info["double"] = True
        if fac == "tower_multi":   # (a second Trainer beside the first, and your partner beside you: Emerald's Multi room)
            t2 = random.choice(data(game)["trainers"])
            c2 = t2["class"].rstrip("♂♀")
            from src.world import hoenn_frontier
            info["battle_options"] = {"double": True, "partner": hoenn_frontier.partner_info(game),
                                      "second_trainer": {"name": f"{c2} {t2['name']}", "sprite": _pic(t2, fac), "team": _team(game, [2, 3] if w < 10 else [3], n),
                                                         "class": c2.upper().replace(" ", "_").replace("É", "E").replace("é", "E")}}
        return info
    if brain_next(game, fac):
        title, sprite, silver, gold, _sym = BRAINS[fac]
        is_gold = bool(_flags(game).get(f"frontier_{fac}_silver")) or fac in SUPER_OF   # (a Super course: the second team)
        team = (gold if is_gold else silver) or _team(game, [3], fac=fac)
        info = {"name": title, "class": "BATTLE_LEGEND" if fac in TREE else "FRONTIER_BRAIN", "sprite": sprite,
                "team": list(team), "is_boss_battle": True, "rewards": {"balls": 5}}
        if fac in BRAIN_MOVES:
            info["movesets"] = dict(BRAIN_MOVES[fac][1 if is_gold else 0])
        if fac in BRAIN_HELD:   # (their held items, by team slot)
            info["held"] = list(BRAIN_HELD[fac][1 if is_gold else 0])
        if fac in DOUBLES:   # (Blue's Double Battle)
            info["double"] = True
        return super_cap(fac, info)
    if fac in TREE:   # (the Tree's own Trainers and sets, Ultra Moon's: src/world/battle_tree.py, Alola batch 20)
        from src.world import battle_tree
        return super_cap(fac, battle_tree.tree_trainer(game, fac))
    return next_plain(game, fac)


SUPER_LEVEL = 50


def super_cap(fac, info):
    """The Tree's Super courses are fought at Lv. 50 (Alola gap G1, 12-14, as USUM): every foe Lv. 50, yours above it battle
    at 50 for that battle (main's "level_cap": no Exp.)."""
    if fac in SUPER_OF:
        info["levels"] = [SUPER_LEVEL] * len(info.get("team") or [])
        info["battle_options"] = dict(info.get("battle_options") or {}, level_cap=SUPER_LEVEL)
    return info


def next_plain(game, fac):
    """A random Frontier Trainer for this point of the streak (not the Brain)."""
    col = trainer_column(game, fac)
    pool = data4(game)["trainers"] if fac in GEN4 else data(game)["trainers"]   # (Johto and Sinnoh: Gen IV's own trainers)
    trainers = [t for t in pool if col in t["cols"]] or pool
    t = random.choice(trainers)
    cls = t["class"].rstrip("♂♀")
    info = {"name": f"{cls} {t['name']}", "class": cls.upper().replace(" ", "_").replace("É", "E").replace("é", "E"),
            "sprite": _pic(t, fac), "team": _team(game, _groups(game, fac), n=4 if fac in DOUBLES else 3, fac=fac)}
    if fac in DOUBLES:
        info["double"] = True
    return info


def intro_lines(game, fac):
    """The attendant's words before a battle."""
    w, g = wins(game, fac), goal(game, fac)
    name = NAMES[fac]
    if fac in ENDLESS:
        if w == 0:
            return [f"Welcome to the {name}! Win as many battles in a row as you can - the streak never ends until you lose.",
                    f"Your best so far: {best(game, fac)}. Your team will be healed before every battle. Here comes your first opponent!"]
        return [f"Your streak: {w} win{'s' if w != 1 else ''} (best {best(game, fac)}). Your team has been healed. Here comes the next!"]
    if brain_next(game, fac):
        if fac in TOWERS:
            return [f"{w} wins in a row! The tower's owner, {BRAINS[fac][0]}, will battle you himself!"]
        if fac in MAISONS:
            return [f"{w} wins in a row! The Chatelaine herself, {BRAINS[fac][0]}, will battle you!"]
        if fac in TREE:
            return [f"{w} wins in a row! The {BRAINS[fac][0]} is waiting at the top of the Tree!"]
        return [f"{w} wins in a row! The {name}'s Frontier Brain, {BRAINS[fac][0]}, wants to battle you!"]
    if w == 0 and fac in TREE:
        return [f"Welcome to the Battle Tree! Win {g} {'Super ' if fac in SUPER_OF else ''}{'Double' if fac in DOUBLES else 'Single'} "
                f"Battles in a row and the {BRAINS[fac][0]} will battle you.", "Your team will be healed before every battle. Good luck!"]
    if w == 0 and fac in TOWERS:
        return [f"Welcome to the {name}! Win {g} {'double' if fac in DOUBLES else 'single'} battles in a row and {BRAINS[fac][0]} will battle you.",
                "Your team will be healed before every battle. This way to the battle room!"]
    if w == 0 and fac in MAISONS:
        return [f"Welcome to the Battle Maison! Win {g} {battle_word(fac)} battles in a row and the Chatelaine will battle you.",
                "Your team will be healed before every battle. This way to the battle room!"]
    if w == 0:
        return [f"Welcome to the {name}! Win {g} battles in a row to face its Frontier Brain.",
                "Your team will be healed before every battle. Here comes your first opponent!"]
    return [f"Your streak: {w} win{'s' if w != 1 else ''}. Battle {w + 1} of {g}. Your team has been healed. Good luck!"]


def heal(game):
    for p in game.story_manager.player_team:
        if p is not None:
            p.heal_full()


def after_battle(game, fac, won):
    """A streak battle's end. Returns lines to show back in the lobby (or [])."""
    flags = _flags(game)
    key = f"frontier_{fac}_wins"
    # (all-time counts and the run of wins with the Brain's battle in it: Hoenn's Ranking Hall and the lounge's gambler,
    #  src/world/hoenn_frontier.py, 11-24)
    flags[f"frontier_{fac}_{'won' if won else 'lost'}"] = int(flags.get(f"frontier_{fac}_{'won' if won else 'lost'}", 0) or 0) + 1
    flags[f"frontier_{fac}_run"] = (int(flags.get(f"frontier_{fac}_run", 0) or 0) + 1) if won else 0
    if fac not in ENDLESS:
        flags[f"frontier_{fac}_best"] = max(int(flags.get(f"frontier_{fac}_best", 0) or 0), flags[f"frontier_{fac}_run"])
    if not won:
        w = wins(game, fac)
        flags[key] = 0
        heal(game)
        return [f"Your streak ended at {w} win{'s' if w != 1 else ''}. Your team was healed. Try again any time!"]
    from src.world import battle_points as _bp   # (Battle Points for every win, more for a Brain: 11-22)
    if fac in ENDLESS:   # (Orre's Battle Tower: no Brain; the best streak kept)
        flags[key] = wins(game, fac) + 1
        flags[f"frontier_{fac}_best"] = max(best(game, fac), wins(game, fac))
        got = _bp.add_bp(game.story_manager, _bp.WIN_BP)
        return [f"You earned {got} BP! You have {_bp.bp(game.story_manager)} BP."] if got else []
    if not brain_next(game, fac):
        flags[key] = wins(game, fac) + 1
        got = _bp.add_bp(game.story_manager, _bp.WIN_BP)
        return [f"You earned {got} BP! You have {_bp.bp(game.story_manager)} BP."] if got else []
    flags[key] = 0
    title, _s, _a, _b, sym = BRAINS[fac]
    first = not flags.get(f"frontier_{fac}_silver")
    _bp.add_bp(game.story_manager, _bp.BRAIN_BP if first else _bp.BRAIN_GOLD_BP)
    flags[f"frontier_{fac}_silver" if first else f"frontier_{fac}_gold"] = True
    _mark = "Print" if fac in GEN4 else "Symbol"   # (Platinum / HGSS: Prints)
    lines = [f"You beat {title}! You earned the {'Silver' if first else 'Gold'} {sym} {_mark}!"] if fac not in MAISONS | TREE else         [f"You beat {title}! Your name goes up on the {'Tower' if fac in TOWERS else 'Maison' if fac in MAISONS else 'Tree'}'s wall of {'champions' if first else 'grand champions'}!"]
    lines.append(f"You earned {_bp.BRAIN_BP if first else _bp.BRAIN_GOLD_BP} BP! You have {_bp.bp(game.story_manager)} BP.")
    if first and fac not in SUPER_OF:
        lines.append(f"Next time it's {AGAIN} wins in a row for a battle with {BRAINS[fac][0] if fac in TOWERS else 'the Chatelaine' if fac in MAISONS else 'the Battle Legend' if fac in TREE else 'the Brain'}'s real team.")
    if fac in TREE:   # (Alola batch 19, Ultra Sun / Ultra Moon: a Battle Legend beaten - the Tree's ribbon for the team;
        from src.world import alola_ribbons   #  the first time in a normal course, that format's Super course opens)
        rib = "BATTLE_TREE_MASTER" if fac in SUPER_OF else "BATTLE_TREE_GREAT"
        if alola_ribbons.give(alola_ribbons.team(game.story_manager), rib):
            lines.append(f"Your team received the {alola_ribbons.label(rib)}!")
        if first and fac in SUPER:
            lines.append(f"The {NAMES[SUPER[fac]]} are open to you now! Pick the Super course at the counter.")
        if not flags.get("al_tree_megastones"):   # (USUM: Red's four Mega Stones, once you've beaten a Battle Legend on the Tree)
            flags["al_tree_megastones"] = True
            for _st in ("CHARIZARDITE_X", "CHARIZARDITE_Y", "VENUSAURITE", "BLASTOISINITE"):
                game.story_manager.add_item(_st, 1)
            lines.append("Red: ...! (Red handed you the Charizardite X and Y, the Venusaurite and the Blastoisinite!)")
    if fac.startswith("j") and all(flags.get(f"frontier_{f}_silver") for f in JOHTO_FIVE) and not flags.get("johto_battle_frontier_cleared"):
        flags["johto_battle_frontier_cleared"] = True
        lines.append("You hold a Silver Print from every facility in the Battle Frontier!")
    if fac in SINNOH_FIVE and all(flags.get(f"frontier_{f}_silver") for f in SINNOH_FIVE) and not flags.get("sinnoh_battle_frontier_cleared"):
        flags["sinnoh_battle_frontier_cleared"] = True
        lines.append("You hold a Silver Print from every facility in the Battle Frontier!")
    if fac not in GEN4 and all(flags.get(f"frontier_{f}_silver") for f in FRONTIER_SEVEN) and not flags.get("hoenn_battle_frontier_cleared"):
        flags["hoenn_battle_frontier_cleared"] = True
        lines.append("You hold a Symbol from every facility in the Battle Frontier!")
    return lines


def symbols(game):
    """[(facility, 'gold' / 'silver' / None)] for the record."""
    f = _flags(game)
    return [(fac, "gold" if f.get(f"frontier_{fac}_gold") else "silver" if f.get(f"frontier_{fac}_silver") else None)
            for fac in FRONTIER_SEVEN]


# ---------------------------------------------------------------- Kalos's Battle Maison (Kiloude City; Jordan 11-30)
# X / Y's own Maison (Serebii's X / Y Battle Maison page, read 11-30): Nita runs the single battles, Evelyn the doubles (Dana's
# triples and Morgan's rotations aren't in our battles). The first Chatelaine battle is X's standard team (her 20th battle),
# the Gold one her Super team (the 50th); our streaks are the Frontier's (5, then 10). The Maison's trainers: Gen IV's
# Frontier trainers (frontier_gen4.json) - X's own Maison trainers aren't read from the game yet.
BRAINS.update({"kmaison": ("Chatelaine Nita", "sd_nita.png", [40, 432, 326], [645, 641, 642], "Maison"),
               "kmaison2": ("Chatelaine Evelyn", "sd_evelyn.png", [57, 53, 417, 457], [245, 244, 243, 381], "Maison")})
BRAIN_MOVES.update({
    "kmaison": ({"40": ["DISARMING-VOICE", "THUNDERBOLT", "FOCUS-BLAST", "ROUND"], "432": ["HYPNOSIS", "DREAM-EATER", "SHADOW-BALL", "ROUND"],
                 "326": ["PSYCHIC", "ENERGY-BALL", "SHADOW-BALL", "POWER-GEM"]},
                {"645": ["FOCUS-BLAST", "GRASS-KNOT", "EARTH-POWER", "EXTRASENSORY"], "641": ["FOCUS-BLAST", "DOUBLE-TEAM", "SUBSTITUTE", "HURRICANE"],
                 "642": ["CRUNCH", "SKY-DROP", "U-TURN", "WILD-CHARGE"]}),
    "kmaison2": ({"57": ["CROSS-CHOP", "STONE-EDGE", "EARTHQUAKE", "REVENGE"], "53": ["FAKE-OUT", "DARK-PULSE", "ROUND", "POWER-GEM"],
                  "417": ["LIGHT-SCREEN", "VOLT-SWITCH", "U-TURN", "SUPER-FANG"], "457": ["SURF", "ICE-BEAM", "RAIN-DANCE", "SILVER-WIND"]},
                 {"245": ["ICY-WIND", "SURF", "BLIZZARD", "PROTECT"], "244": ["SACRED-FIRE", "IRON-HEAD", "STONE-EDGE", "PROTECT"],
                  "243": ["THUNDERBOLT", "VOLT-SWITCH", "SHADOW-BALL", "PROTECT"], "381": ["CALM-MIND", "LUSTER-PURGE", "DRAGON-PULSE", "RECOVER"]})})
BRAIN_HELD.update({"kmaison": (["SHELL_BELL", "BIG_ROOT", "WISE_GLASSES"], ["CHOICE_SCARF", "YACHE_BERRY", "SITRUS_BERRY"]),
                   "kmaison2": (["SCOPE_LENS", "LIFE_ORB", "SITRUS_BERRY", "EXPERT_BELT"], ["LUM_BERRY", "LIFE_ORB", "AIR_BALLOON", "LAX_INCENSE"])})
NAMES.update({"kmaison": "Battle Maison", "kmaison2": "Battle Maison's doubles"})
MAISONS.update({"kmaison", "kmaison2"})
GEN4.update({"kmaison", "kmaison2"})   # (their trainers and Pokemon: Gen IV's Frontier sets)
DOUBLES.update({"kmaison2"})   # (beside the Battle Tree's doubles)
# The Maison's Multi Battles (12-11, Jordan: X's Multi first of the missing pieces): you and a partner (Shauna, Tierno or
# Trevor, with X's pairs) against two Maison Trainers, two Pokemon each; at the streak's end Evelyn with Dana or Morgan (their
# Normal teams), after that Nita with Dana or Morgan (their Super teams) - two of each sister's team, picked at random, as X.
# Its battles are put together in src/world/kalos_story.py (maison_multi_next); here only its streak's names.
BRAINS["kmaison_multi"] = ("the Chatelaine sisters", "sd_evelyn.png", [57, 53, 417, 457], [645, 641, 642], "Maison")
NAMES["kmaison_multi"] = "Battle Maison's Multi Battles"
MAISONS.add("kmaison_multi")
GEN4.add("kmaison_multi")
# The Maison's Triple Battles (Chatelaine Dana) and Rotation Battles (Chatelaine Morgan) (12-11, Jordan: "Triple and rotation";
# the engines are src/states/battle_triple.py and battle_rotation.py). X's teams from Bulbapedia's Battle Maison page (saved
# in sources/kalos): six a side in a Triple Battle, four in a Rotation Battle; the Chatelaine's Normal team at the first
# streak's end, her Super team after that.
BRAINS.update({"kmaison3": ("Chatelaine Dana", "sd_dana.png", [221, 691, 547, 82, 203, 219], [144, 145, 146, 377, 378, 379], "Maison"),
               "kmaison4": ("Chatelaine Morgan", "sd_morgan.png", [226, 586, 317, 707], [638, 639, 640, 380], "Maison")})
BRAIN_MOVES.update({
    "kmaison3": ({"221": ["BLIZZARD", "THRASH", "EARTHQUAKE", "HAIL"], "691": ["WATERFALL", "FACADE", "DOUBLE-TEAM", "POISON-TAIL"],
                  "547": ["ENERGY-BALL", "MOONBLAST", "LEECH-SEED", "TAILWIND"], "82": ["THUNDERBOLT", "FLASH-CANNON", "SCREECH", "METAL-SOUND"],
                  "203": ["PSYCHIC", "THUNDERBOLT", "ENERGY-BALL", "DAZZLING-GLEAM"], "219": ["OVERHEAT", "EARTH-POWER", "GYRO-BALL", "BODY-SLAM"]},
                 {"144": ["FROST-BREATH", "REFLECT", "STEEL-WING", "U-TURN"], "145": ["THUNDER", "LIGHT-SCREEN", "RAIN-DANCE", "DRILL-PECK"],
                  "146": ["OVERHEAT", "AIR-SLASH", "TAILWIND", "WILL-O-WISP"], "377": ["ICE-PUNCH", "ROCK-SLIDE", "DRAIN-PUNCH", "EARTHQUAKE"],
                  "378": ["THUNDER", "BLIZZARD", "FOCUS-BLAST", "THUNDER-WAVE"], "379": ["ROCK-POLISH", "EARTHQUAKE", "IRON-HEAD", "THUNDER-PUNCH"]}),
    "kmaison4": ({"226": ["AIR-SLASH", "SCALD", "WIDE-GUARD", "AQUA-RING"], "586": ["HORN-LEECH", "DOUBLE-EDGE", "MEGAHORN", "LEECH-SEED"],
                  "317": ["STOCKPILE", "TOXIC", "PROTECT", "EARTHQUAKE"], "707": ["FLASH-CANNON", "RECYCLE", "DRAINING-KISS", "METAL-SOUND"]},
                 {"638": ["METAL-BURST", "SACRED-SWORD", "QUICK-ATTACK", "IRON-HEAD"], "639": ["SWORDS-DANCE", "SACRED-SWORD", "EARTHQUAKE", "ROCK-SLIDE"],
                  "640": ["LEAF-BLADE", "STONE-EDGE", "SACRED-SWORD", "PROTECT"], "380": ["CALM-MIND", "MIST-BALL", "DRAGON-PULSE", "RECOVER"]})})
BRAIN_HELD.update({"kmaison3": (["PERSIM_BERRY", "BRIGHT_POWDER", "SITRUS_BERRY", "SHUCA_BERRY", "COLBUR_BERRY", "WHITE_HERB"],
                                ["CHARTI_BERRY", "PETAYA_BERRY", "WHITE_HERB", "LUMINOUS_MOSS", "ZOOM_LENS", "KINGS_ROCK"]),
                   "kmaison4": (["WACAN_BERRY", "SHELL_BELL", "BLACK_SLUDGE", "APICOT_BERRY"],
                                ["MARANGA_BERRY", "SITRUS_BERRY", "COBA_BERRY", "LAX_INCENSE"])})
NAMES.update({"kmaison3": "Battle Maison's Triple Battles", "kmaison4": "Battle Maison's Rotation Battles"})
MAISONS.update({"kmaison3", "kmaison4"})
GEN4.update({"kmaison3", "kmaison4"})
TRIPLES = {"kmaison3": 6}     # (facility: how many each side brings)
ROTATIONS = {"kmaison4": 4}
_next_trainer = next_trainer


def next_trainer(game, fac):
    """As above; the Maison's doubles are double battles, its Chatelaine's four too; its triples and rotations theirs."""
    info = _next_trainer(game, fac)
    if fac in DOUBLES:
        info["double"] = True
        if len(info.get("team") or []) < 2:
            info["team"] = _team(game, _groups(game, fac), 2, fac=fac)
    for table, key in ((TRIPLES, "triple"), (ROTATIONS, "rotation")):
        if fac in table:
            info[key] = True
            if not info.get("is_boss_battle"):
                info["team"] = _team(game, _groups(game, fac), table[fac], fac=fac)
    return info


def battle_word(fac):
    """single / double / triple / rotation: the kind of battle a facility's streak is."""
    return ("triple" if fac in TRIPLES else "rotation" if fac in ROTATIONS else "double" if fac in DOUBLES else "single")


# ---------------------------------------------------------------- Kalos's Battle Maison: X's own rules (12-11, Jordan: "X's 20 / 50",
# "X's trainers and sets", "X's Lv 50 rule"; Bulbapedia's Battle Maison page, saved in sources/kalos)
# - Normal: the Chatelaine is the 20th battle, and the streak ends there; beating her the first time opens that format's
#   Super challenge (its own facility, "<fac>_super": the receptionist asks Normal or Super). Super: the Chatelaine with her
#   Super team on the 50th; the streak goes on after her (7 BP a win). Each kind keeps its own streak.
# - Battle Points by the win's number, X's table: Normal 1 (1-10), 2 (11-19), 20 (the Chatelaine); Super 2 (1-10),
#   3 (11-20), 4 (21-30), 5 (31-40), 6 (41-49), 50 (the Chatelaine), 7 (51 on).
# - The trainers: X's own (kalos_maison.json, kanto_handoff/kalos_map_tools/xmaison.py): the Normal trainers and sets in the
#   Normal challenges, the Super ones in Super; each brings Pokemon from their own pool, with X's moves, held items, natures
#   and effort values; two the same species or item never. Which trainers turn up as the streak goes on is ours (X's
#   tables for that aren't read): the list's order, weakest first, spread over the streak.
# - Lv 50: every opponent Lv 50, yours above 50 battle at 50 ("level_cap": no Exp.).
KMAISON_BASE = ("kmaison", "kmaison2", "kmaison3", "kmaison4", "kmaison_multi")
KMAISON_SUPER = {f: f + "_super" for f in KMAISON_BASE}
KMAISON_NORMAL_OF = {v: k for k, v in KMAISON_SUPER.items()}
KMAISON = set(KMAISON_BASE) | set(KMAISON_NORMAL_OF)
KMAISON_GOAL, KMAISON_SUPER_GOAL, KMAISON_LEVEL = 20, 50, 50
_KWORD = {"kmaison": "Single", "kmaison2": "Double", "kmaison3": "Triple", "kmaison4": "Rotation", "kmaison_multi": "Multi"}
for _f, _sf in KMAISON_SUPER.items():
    BRAINS[_sf] = BRAINS[_f]
    if _f in BRAIN_MOVES:
        BRAIN_MOVES[_sf] = BRAIN_MOVES[_f]
    if _f in BRAIN_HELD:
        BRAIN_HELD[_sf] = BRAIN_HELD[_f]
    NAMES[_sf] = "Battle Maison's Super %s Battles" % _KWORD[_f]
    MAISONS.add(_sf)
    GEN4.add(_sf)
    for _tab in (DOUBLES, TRIPLES, ROTATIONS):
        if _f in _tab:
            _tab.add(_sf) if isinstance(_tab, set) else _tab.__setitem__(_sf, _tab[_f])
NAMES.update({"kmaison": "Battle Maison's Single Battles", "kmaison2": "Battle Maison's Double Battles",
              "kmaison3": "Battle Maison's Triple Battles", "kmaison4": "Battle Maison's Rotation Battles"})
# Hoenn's Battle Maison (Omega Ruby / Alpha Sapphire's, at the Battle Resort; Hoenn G6, 12-14): the same five formats and
# Super challenges, the same Chatelaines' teams (Bulbapedia's Battle Maison page lists one set for X, Y, OR and AS) and
# X's rules, as streaks of their own ("hmaison..."; one save can have both regions' Maisons). Its Multi partners are
# ORAS's (kalos_story.MAISON_PARTNERS_HOENN). The trainers are X's Maison trainers (ORAS's own list isn't read yet).
HMAISON_OF = {}
for _f in KMAISON_BASE + tuple(KMAISON_SUPER.values()):
    _h = "h" + _f[1:]
    HMAISON_OF[_h] = _f
    BRAINS[_h] = BRAINS[_f]
    for _tab in (BRAIN_MOVES, BRAIN_HELD, NAMES):
        if _f in _tab:
            _tab[_h] = _tab[_f]
    for _tab in (MAISONS, GEN4, DOUBLES, TRIPLES, ROTATIONS):
        if _f in _tab:
            _tab.add(_h) if isinstance(_tab, set) else _tab.__setitem__(_h, _tab[_f])
HMAISON_BASE = tuple("h" + f[1:] for f in KMAISON_BASE)
for _f in HMAISON_BASE:
    KMAISON_SUPER[_f] = _f + "_super"
KMAISON_NORMAL_OF.update({v: k for k, v in KMAISON_SUPER.items() if k in HMAISON_BASE})
KMAISON = KMAISON | set(HMAISON_OF)
_KDATA = None


def kmaison_data(game):
    global _KDATA
    if _KDATA is None:
        with open(os.path.join(game.assets.assets_dir, "data", "kalos_maison.json"), encoding="utf-8") as f:
            _KDATA = json.load(f)
    return _KDATA


def kmaison_super(fac):
    return fac in KMAISON_NORMAL_OF


def kmaison_super_open(game, fac):
    """The Super challenge of this format is open: its Chatelaine beaten in the Normal one."""
    return bool(_flags(game).get(f"frontier_{KMAISON_NORMAL_OF.get(fac, fac)}_silver"))


def kmaison_bp(fac, n, brain):
    """X's Battle Points for the n-th win in a row."""
    if not kmaison_super(fac):
        return 20 if brain else 1 if n <= 10 else 2
    if brain:
        return 50
    return 2 if n <= 10 else 3 if n <= 20 else 4 if n <= 30 else 5 if n <= 40 else 6 if n <= 49 else 7


def kmaison_trainer(game, fac, n):
    """An X Maison Trainer (Normal or Super) for this point of the streak, with n Pokemon from their own pool."""
    tier = "super" if kmaison_super(fac) else "normal"
    d = kmaison_data(game)[tier]
    me = str(getattr(game, "player_character", "") or "").lower()
    trainers = [t for t in d["trainers"] if t.get("rival") != me and len({d["sets"][str(i)]["species"] for i in t["sets"]}) >= n]
    w, g = wins(game, fac), (KMAISON_SUPER_GOAL if tier == "super" else KMAISON_GOAL)
    at = min(len(trainers) - 1, len(trainers) * min(w, g - 1) // g)
    span = max(4, len(trainers) // 6)
    t = random.choice(trainers[max(0, at - span):at + span + 1])
    pool = list(t["sets"])
    random.shuffle(pool)
    picked, species, items = [], set(), set()
    for strict in (True, False):   # (no two the same species, nor the same held item - unless the pool runs short)
        for i in pool:
            s = d["sets"][str(i)]
            if len(picked) >= n or s["species"] in species or (strict and s.get("item") and s["item"] in items) or i in picked:
                continue
            picked.append(i)
            species.add(s["species"])
            if s.get("item"):
                items.add(s["item"])
    sets = [d["sets"][str(i)] for i in picked]
    return {"name": f"{t['class_name']} {t['name']}", "class": t["class"], "sprite": t["sprite"],
            "team": [s["species"] for s in sets], "levels": [KMAISON_LEVEL] * len(sets),
            "team_moves": [s["moves"] for s in sets], "held": [s.get("item") for s in sets],
            "team_natures": [s.get("nature") for s in sets], "team_evs": [s.get("evs") or {} for s in sets],
            "battle_options": {"level_cap": KMAISON_LEVEL}}


_goal_before_kmaison = goal


def goal(game, fac):
    if fac in KMAISON:   # (Normal: 20; Super: 50, then the streak goes on with no Chatelaine)
        if not kmaison_super(fac):
            return KMAISON_GOAL
        return KMAISON_SUPER_GOAL if wins(game, fac) < KMAISON_SUPER_GOAL else 10 ** 9
    return _goal_before_kmaison(game, fac)


_brain_next_before_kmaison = brain_next


def brain_next(game, fac):
    if fac in KMAISON:   # (X: the Chatelaine IS the 20th / 50th battle - after 19 / 49 wins)
        return wins(game, fac) == goal(game, fac) - 1
    return _brain_next_before_kmaison(game, fac)


_next_trainer_before_kmaison = next_trainer


def next_trainer(game, fac):
    if fac not in KMAISON:
        return _next_trainer_before_kmaison(game, fac)
    n = 6 if fac in TRIPLES else 4 if fac in DOUBLES or fac in ROTATIONS else 2 if fac.endswith(("maison_multi", "maison_multi_super")) else 3
    if brain_next(game, fac):
        info = _next_trainer_before_kmaison(game, fac)   # (the Chatelaine: her Normal team, or her Super one in Super)
        sup = kmaison_super(fac)
        title, _sp, silver, gold, _sym = BRAINS[fac]
        info["team"] = list(gold if sup else silver)
        if fac in BRAIN_MOVES:
            info["movesets"] = dict(BRAIN_MOVES[fac][1 if sup else 0])
        if fac in BRAIN_HELD:
            info["held"] = list(BRAIN_HELD[fac][1 if sup else 0])
        info["levels"] = [KMAISON_LEVEL] * len(info["team"])
        info["battle_options"] = {"level_cap": KMAISON_LEVEL}
    else:
        info = kmaison_trainer(game, fac, n)
    for table, key in ((DOUBLES, "double"), (TRIPLES, "triple"), (ROTATIONS, "rotation")):
        if fac in table:
            info[key] = True
    return info


_intro_before_kmaison = intro_lines


def intro_lines(game, fac):
    if fac not in KMAISON or brain_next(game, fac):
        return _intro_before_kmaison(game, fac)
    w, word = wins(game, fac), battle_word(fac)
    if w == 0 and kmaison_super(fac):
        return [f"Welcome to the Super {word.capitalize()} Battles! The Chatelaine waits at your 50th win in a row - and the streak "
                "goes on after her.", "Every Pokemon battles at Lv. 50 at most. Your team will be healed before every battle."]
    if w == 0:
        return [f"Welcome to the Battle Maison! Win 20 {word} battles in a row and the Chatelaine will battle you.",
                "Every Pokemon battles at Lv. 50 at most. Your team will be healed before every battle."]
    g = goal(game, fac)
    left = f" Battle {w + 1} of {g}." if g < 10 ** 9 else f" Battle {w + 1}."
    return [f"Your streak: {w} win{'s' if w != 1 else ''}.{left} Your team has been healed. Good luck!"]


_after_battle_before_kmaison = after_battle


def after_battle(game, fac, won):
    if fac not in KMAISON:
        return _after_battle_before_kmaison(game, fac, won)
    flags = _flags(game)
    key = f"frontier_{fac}_wins"
    flags[f"frontier_{fac}_{'won' if won else 'lost'}"] = int(flags.get(f"frontier_{fac}_{'won' if won else 'lost'}", 0) or 0) + 1
    if not won:
        w = wins(game, fac)
        flags[key] = 0
        heal(game)
        return [f"Your streak ended at {w} win{'s' if w != 1 else ''}. Your team was healed. Try again any time!"]
    from src.world import battle_points as _bp
    brain = brain_next(game, fac)
    n = wins(game, fac) + 1
    flags[f"frontier_{fac}_best"] = max(int(flags.get(f"frontier_{fac}_best", 0) or 0), n)
    got = _bp.add_bp(game.story_manager, kmaison_bp(fac, n, brain))
    lines = []
    if brain:
        title = BRAINS[fac][0]
        if kmaison_super(fac):
            flags[f"frontier_{fac}_gold"] = True
            lines.append(f"You beat {title} at her very best! Your name goes up on the Maison's wall of grand champions!")
        else:
            first = not flags.get(f"frontier_{fac}_silver")
            flags[f"frontier_{fac}_silver"] = True
            lines.append(f"You beat {title}! Your name goes up on the Maison's wall of champions!")
            if first:
                lines.append(f"The {NAMES[KMAISON_SUPER[fac]]} are open to you now! Ask for Super at the counter.")
    if brain:   # (X: every Pokemon in the battle gets the Skillful Battler Ribbon - Normal - or the Expert Battler Ribbon - Super)
        from src.world import alola_ribbons
        rib = "EXPERT_BATTLER" if kmaison_super(fac) else "SKILLFUL_BATTLER"
        if alola_ribbons.give(alola_ribbons.team(game.story_manager), rib):
            lines.append(f"Your team received the {alola_ribbons.label(rib)}!")
    flags[key] = 0 if brain and not kmaison_super(fac) else n   # (Normal ends at the Chatelaine; Super goes on)
    lines.append(f"You earned {got} BP! You have {_bp.bp(game.story_manager)} BP.")
    return lines


# ---------------------------------------------------------------- Galar's Battle Tower (Wyndon, once Rose Tower; Galar batch 9)
# Sword / Shield's tower (Bulbapedia's Battle Tower (Galar) page, 12-06): Leon took it over after the Darkest Day; single and
# double battles, then Leon himself (he always brings Charizard). Our streaks are the Frontier's (5, then 10); its trainers are
# Gen IV's Frontier sets (Sword / Shield's own tower trainers aren't read from the game yet), as Kalos's Maison does.
BRAINS.update({"gtower": ("Leon", "leon.png", [681, 887, 6], [612, 887, 6], "Tower"),
               "gtower2": ("Leon", "leon.png", [681, 887, 612, 6], [681, 887, 612, 6], "Tower")})
NAMES.update({"gtower": "Battle Tower", "gtower2": "Battle Tower's Double Battles"})
MAISONS.update({"gtower", "gtower2"})
TOWERS = {"gtower", "gtower2"}   # (no Symbol: the rank Leon caps, as the Maison's Chatelaines; but the desk names him, not a Chatelaine)
GEN4.update({"gtower", "gtower2"})
DOUBLES.update({"gtower2"})


# ---------------------------------------------------------------- the Frontier's own rules (Hoenn G6b, 12-14)
# Emerald's facilities battle by their own rules (src/world/frontier_rules.py; Bulbapedia's facility pages): the Battle
# Arena's three-turn bouts judged on Mind / Skill / Body, in the order entered, no switching or items; the Battle Palace's
# Pokemon picking their own moves by their Nature. Brains included (Greta and Spenser battle by their own rules too).
RULES = {
    "arena": {"arena": True, "no_bag": True,
              "no_switch": "In the Battle Arena, Pokemon battle one on one, in the order they were entered!"},
    "palace": {"palace": True, "no_bag": True},
    "factory": {"no_bag": True},   # (and "rental": the streak's rentals - added in next_trainer)
}
RULE_WORDS = {
    "arena": "In the Battle Arena, your Pokemon battle one on one, in order, for three turns. If both still stand, the "
             "judges score them on Mind, Skill and Body, and the loser leaves the battle.",
    "palace": "In the Battle Palace, your Pokemon choose their own moves - their Natures decide how they battle. You can "
              "only cheer them on with your sums!",
    "factory": "Your own team waits here at the counter. Your rentals are as strong as the Trainers you face.",
}
_next_trainer_before_rules = next_trainer


def next_trainer(game, fac):
    info = _next_trainer_before_rules(game, fac)
    kind = RULE_OF.get(fac, fac)
    rules = RULES.get(kind)
    if rules:
        info["battle_options"] = dict(info.get("battle_options") or {}, **rules)
    if kind == "factory":   # (the Factory: your rentals, and the foes you may swap for after a win - frontier_rules.py)
        from src.world import frontier_rules
        info["battle_options"]["rental"] = frontier_rules.rentals(game, fac)
        _flags(game)[f"frontier_{fac}_foe_next"] = list(info.get("team") or [])
    return info


_after_before_rules = after_battle


def after_battle(game, fac, won):
    lines = _after_before_rules(game, fac, won)
    if RULE_OF.get(fac, fac) == "factory":   # (a win: the beaten team's Pokemon can be swapped in; the streak over: rentals back)
        from src.world import frontier_rules
        flags = _flags(game)
        if won and wins(game, fac) > 0:
            flags[f"frontier_{fac}_foe_last"] = list(flags.get(f"frontier_{fac}_foe_next") or [])
            flags[f"frontier_{fac}_swap"] = True
        else:
            frontier_rules.clear(game, fac)
            lines = list(lines) + ["Your rentals were returned. Your own team is waiting for you."]
    return lines


RULE_OF = {}   # (a facility that battles by another's rules: the Battle Tents, below)
RULE_OF["jfactory"] = "factory"   # (HGSS's Battle Factory: rentals, six to choose three, a swap after each win - Johto, 12-14)
_intro_before_rules = intro_lines


def intro_lines(game, fac):
    lines = _intro_before_rules(game, fac)
    words = RULE_WORDS.get(RULE_OF.get(fac, fac))
    if words and wins(game, fac) == 0 and not brain_next(game, fac):
        lines = [lines[0], words] + list(lines[1:]) if lines else [words]
    return lines


# ---------------------------------------------------------------- Emerald's Battle Tents (Hoenn G6b, 12-14)
# Bulbapedia's Slateport / Verdanturf / Fallarbor pages: three small sites of the Frontier's rules, where the Contest Halls
# stand (Emerald put its Tents in their place). Three Trainers in a row, every Pokemon at Lv 30 (Slateport: six rentals,
# keep three, a swap after each win), then the Tent's prize: a Full Heal, a Nest Ball, a Hyper Potion. No Brain, no BP.
TENTS = {"tent_slateport": ("factory", "Slateport Battle Tent", "FULL_HEAL"),
         "tent_verdanturf": ("palace", "Verdanturf Battle Tent", "NEST_BALL"),
         "tent_fallarbor": ("arena", "Fallarbor Battle Tent", "HYPER_POTION")}
TENT_WINS, TENT_LEVEL = 3, 30
for _t, (_kind, _name, _prize) in TENTS.items():
    RULE_OF[_t] = _kind
    NAMES[_t] = _name
TENT_WORDS = {"factory": "Here you battle with rental Pokemon - all at Lv 30. Beat three Trainers in a row to win a prize!",
              "palace": "Here your Pokemon choose their own moves, by their Natures. Everyone battles at Lv 30. Beat three "
                        "Trainers in a row to win a prize!",
              "arena": "Here Pokemon battle one on one for three turns, then the judges decide. Everyone battles at Lv 30. "
                       "Beat three Trainers in a row to win a prize!"}
_next_before_tents, _intro_before_tents, _after_before_tents = next_trainer, intro_lines, after_battle


def next_trainer(game, fac):
    if fac not in TENTS:
        return _next_before_tents(game, fac)
    t = random.choice([x for x in data(game)["trainers"] if 0 in x["cols"]] or data(game)["trainers"])
    cls = t["class"].rstrip("♂♀")
    kind = TENTS[fac][0]
    info = {"name": f"{cls} {t['name']}", "class": cls.upper().replace(" ", "_").replace("É", "E").replace("é", "E"),
            "sprite": f"em_tp_{EM_PIC[t['class']]}.png" if t["class"] in EM_PIC else t["sprite"],
            "team": _team(game, [0, 1] if wins(game, fac) < 2 else [1, 2], 3), "levels": [TENT_LEVEL] * 3, "rewards": {"balls": 0},
            "battle_options": dict(RULES[kind], flat_level=TENT_LEVEL)}
    if kind == "factory":
        from src.world import frontier_rules
        info["battle_options"]["rental"] = frontier_rules.rentals(game, fac)
        _flags(game)[f"frontier_{fac}_foe_next"] = list(info["team"])
    else:
        info["battle_options"]["level_cap"] = TENT_LEVEL   # (yours above Lv 30 battle at 30, as the Maison's at 50)
    return info


def intro_lines(game, fac):
    if fac not in TENTS:
        return _intro_before_tents(game, fac)
    w = wins(game, fac)
    if w == 0:
        return [f"Welcome to the {NAMES[fac]}!", TENT_WORDS[TENTS[fac][0]], "Here comes your first opponent!"]
    return [f"{w} win{'s' if w != 1 else ''} so far! {TENT_WINS - w} more to go. Your team has been healed. Here comes the next!"]


def after_battle(game, fac, won):
    if fac not in TENTS:
        return _after_before_tents(game, fac, won)
    flags = _flags(game)
    kind, name, prize = TENTS[fac]
    from src.world import frontier_rules
    if not won:
        flags[f"frontier_{fac}_wins"] = 0
        heal(game)
        frontier_rules.clear(game, fac)
        return ["Too bad! Your challenge is over. Your team was healed. Try again any time!"]
    w = wins(game, fac) + 1
    flags[f"frontier_{fac}_won"] = int(flags.get(f"frontier_{fac}_won", 0) or 0) + 1
    if w < TENT_WINS:
        flags[f"frontier_{fac}_wins"] = w
        if kind == "factory":
            flags[f"frontier_{fac}_foe_last"] = list(flags.get(f"frontier_{fac}_foe_next") or [])
            flags[f"frontier_{fac}_swap"] = True
        return [f"{w} win{'s' if w != 1 else ''}! Talk to me when you're ready for the next."]
    flags[f"frontier_{fac}_wins"] = 0
    flags[f"frontier_{fac}_cleared"] = int(flags.get(f"frontier_{fac}_cleared", 0) or 0) + 1
    frontier_rules.clear(game, fac)
    heal(game)
    game.story_manager.add_item(prize, 1)
    from src.pokemon import forms
    return [f"Congratulations! You beat three Trainers in a row at the {name}!",
            f"{getattr(game, 'player_name', 'You')} received a {forms.item_label(prize).upper()}!"]


# ---------------------------------------------------------------- the Battle Dome's tournaments (Hoenn G8, 12-14)
# Emerald's rules (src/world/frontier_rules.py, the Dome part): a tournament of 16 a challenge, four rounds; the card and
# two of three before each round; Dome Ace Tucker the 2nd seed, met in the final of your 2nd tournament (the Silver
# Symbol), then of your 3rd after that (the Gold).
RULES["dome"] = {"no_bag": True}
RULE_WORDS["dome"] = ("In the Battle Dome you battle in tournaments of 16 Trainers - four rounds to win one. Before each "
                      "round you see your opponent's card, then both of you pick two of your three Pokemon. You enter "
                      "your first three.")
_goal_before_dome, _next_before_dome, _after_before_dome, _problem_before_dome = goal, next_trainer, after_battle, rule_problem


def _is_dome(fac):
    return RULE_OF.get(fac, fac) == "dome" and fac not in TENTS


def goal(game, fac):
    if _is_dome(fac):
        from src.world import frontier_rules as fr
        return fr.DOME_AGAIN if _flags(game).get(f"frontier_{fac}_silver") else fr.DOME_FIRST
    return _goal_before_dome(game, fac)


def rule_problem(game, fac):
    if _is_dome(fac):
        from src.world import frontier_rules as fr
        if len(fr.dome_team(game)) < 3:
            return ["The Battle Dome takes three Pokemon - you enter your first three. Bring three, then come back."]
        return None
    return _problem_before_dome(game, fac)


def next_trainer(game, fac):
    if not _is_dome(fac):
        return _next_before_dome(game, fac)
    from src.world import frontier_rules as fr
    w = wins(game, fac)
    b = fr.bracket(game, fac)
    if not b or b.get("round") != w % fr.ROUNDS_DOME:   # (a new tournament - with Tucker if its final is his battle)
        b = fr.new_bracket(game, fac, tucker=(w - w % fr.ROUNDS_DOME + fr.ROUNDS_DOME - 1 == goal(game, fac)))
        for _r in range(w % fr.ROUNDS_DOME):   # (an old streak picked up mid-tournament: the rounds before, played)
            fr.play_round(game, fac)
            b = fr.bracket(game, fac) or b
    slot = b["slots"][fr.opponent_slot(b)]
    three = list(slot["team"])
    if brain_next(game, fac) or slot.get("tucker"):
        title, sprite, _s, _g, _sym = BRAINS[fac]
        sets = {s[0]: s for s in fr.TUCKER[1 if _flags(game).get(f"frontier_{fac}_silver") else 0]}
        three = list(sets)
        info = {"name": title, "class": "FRONTIER_BRAIN", "sprite": sprite, "is_boss_battle": True, "rewards": {"balls": 5},
                "movesets": {str(k): list(v[2]) for k, v in sets.items()}, "held_items": {str(k): v[1] for k, v in sets.items()}}
    else:
        info = {"name": slot["name"], "class": slot["class"], "sprite": slot["sprite"],
                "movesets": {str(pid): fr._moves_at(game, pid, b["lv"]) for pid in three}}
    yours = [int(getattr(game.story_manager.player_team[i], "id", 0)) for i in fr.dome_team(game)]
    two = fr.choose_two(game, three, yours, info["movesets"])
    info["_dome_three"] = three
    if info.get("is_boss_battle"):
        info["_dome_evs"] = [dict(sets[pid][4]) for pid in three]
    info["team"] = two
    if info.get("is_boss_battle"):
        info["team_natures"] = [sets[pid][3] for pid in two]
        info["team_evs"] = [dict(sets[pid][4]) for pid in two]
    info["battle_options"] = dict(RULES["dome"])
    return info


def after_battle(game, fac, won):
    if not _is_dome(fac):
        return _after_before_dome(game, fac, won)
    from src.world import frontier_rules as fr
    b, brain = fr.bracket(game, fac), brain_next(game, fac)
    flags = _flags(game)
    extra = []
    if won and b:
        final = b["round"] == fr.ROUNDS_DOME - 1
        extra = fr.play_round(game, fac)
        if final:
            flags[f"frontier_{fac}_titles"] = int(flags.get(f"frontier_{fac}_titles", 0) or 0) + 1
            extra = [f"You won the Battle Dome tournament{' - Tucker beaten in the final' if brain else ''}! "
                     f"(Tournaments won: {flags[f'frontier_{fac}_titles']}.)"]
        elif not brain:
            extra = [f"You're through to {fr.ROUND_NAMES[b['round']]}!"] + extra
    if not won or brain:
        flags.pop(f"frontier_{fac}_bracket", None)
    lines = list(_after_before_dome(game, fac, won) or [])
    return extra + ["Next time, Tucker waits in the final of your third tournament - with his real team."
                    if l.startswith(f"Next time it's {AGAIN} wins") else l for l in lines]


_intro_before_dome = intro_lines


def intro_lines(game, fac):
    if not _is_dome(fac):
        return _intro_before_dome(game, fac)
    from src.world import frontier_rules as fr
    w = wins(game, fac)
    nth = "third" if _flags(game).get(f"frontier_{fac}_silver") else "second"
    if brain_next(game, fac):
        return ["It's the final! Your opponent is the Battle Dome's Frontier Brain, Dome Ace Tucker!"]
    if w == 0:
        return ["Welcome to the Battle Dome!", RULE_WORDS["dome"],
                f"Win your {nth} tournament in a row and Dome Ace Tucker will be waiting for you in its final.",
                "Your team will be healed before every round. Here's your first opponent!"]
    return [f"{w} win{'s' if w != 1 else ''} in a row. Your team has been healed. On to {fr.ROUND_NAMES[w % fr.ROUNDS_DOME]}!"]


# ---------------------------------------------------------------- the Battle Pike's rooms (Hoenn G8b, 12-14)
# Emerald's rules (src/world/frontier_rules.py, the Pike part): seven rooms a pass, three paths before each, eight events;
# the streak counts passes; Lucy in the last room after 2 passes in a row (Silver), then 10 (Gold).
RULE_WORDS["pike"] = ("In the Battle Pike, a pass is seven rooms - choose one of three paths before each. A room may hold a "
                      "battle, a wild Pokemon, someone who heals you... or something worse. Your Pokemon are not healed "
                      "between rooms. You enter your first three.")
_goal_before_pike, _brain_before_pike, _next_before_pike = goal, brain_next, next_trainer
_after_before_pike, _problem_before_pike, _intro_before_pike = after_battle, rule_problem, intro_lines


def _is_pike(fac):
    return RULE_OF.get(fac, fac) == "pike" and fac not in TENTS


def goal(game, fac):
    if _is_pike(fac):
        from src.world import frontier_rules as fr
        return fr.PIKE_AGAIN if _flags(game).get(f"frontier_{fac}_silver") else fr.PIKE_FIRST
    return _goal_before_pike(game, fac)


def brain_next(game, fac):
    if _is_pike(fac):   # (Lucy: the last room of the pass after enough passes in a row)
        from src.world import frontier_rules as fr
        return wins(game, fac) >= goal(game, fac) and fr.pike_room(game, fac) == fr.PIKE_ROOMS - 1
    return _brain_before_pike(game, fac)


def rule_problem(game, fac):
    if _is_pike(fac):
        from src.world import frontier_rules as fr
        if len(fr.dome_team(game)) < 3:
            return ["The Battle Pike takes three Pokemon - you enter your first three. Bring three, then come back."]
        if all(p.current_hp <= 0 for p in fr.three(game)):
            return ["Your Pokemon can't battle. Your challenge is over."]
        return None
    return _problem_before_pike(game, fac)


def next_trainer(game, fac):
    if _is_pike(fac):
        from src.world import frontier_rules as fr
        return fr.pike_trainer(game, fac, "brain" if brain_next(game, fac) else "single")
    return _next_before_pike(game, fac)


def after_battle(game, fac, won):
    if not _is_pike(fac):
        return _after_before_pike(game, fac, won)
    from src.world import frontier_rules as fr
    brain = brain_next(game, fac)
    lines = fr.pike_after(game, fac, won)
    if lines is not None:
        return lines
    out = list(_after_before_pike(game, fac, won) or [])   # (Lucy beaten: the Symbol; lost: the streak over)
    _flags(game)[f"frontier_{fac}_room"] = 0
    _flags(game).pop(f"frontier_{fac}_on", None)
    if not won:
        import re as _re
        out = [_re.sub(r" win(s?)\b", lambda m: " passes" if m.group(1) else " pass", l) if l.startswith("Your streak ended") else l for l in out]
    return [l for l in out if not l.startswith("Next time it's")] + (
        ["Next time, Lucy waits after ten passes in a row - with her real team."] if won and brain and _flags(game).get(f"frontier_{fac}_gold") is None else [])


def intro_lines(game, fac):
    if not _is_pike(fac):
        return _intro_before_pike(game, fac)
    from src.world import frontier_rules as fr
    if wins(game, fac) == 0 and fr.pike_room(game, fac) == 0:
        return ["Welcome to the Battle Pike!", RULE_WORDS["pike"],
                f"Make it through {goal(game, fac)} passes in a row and the Pike Queen will be waiting for you."]
    return []

# ---------------------------------------------------------------- Emerald's Battle Pyramid (Hoenn G8c, 12-14)
# Walked: src/world/battle_pyramid.py. Its wins are rounds cleared in a row; Brandon waits at the peak of the third round
# (Silver), then the tenth (Gold).
_goal_before_pyramid = goal


def goal(game, fac):
    if fac == "pyramid":
        return 9 if _flags(game).get("frontier_pyramid_silver") else 2
    return _goal_before_pyramid(game, fac)


# ---------------------------------------------------------------- Sinnoh's Battle Factory (Platinum; Sinnoh G9-1, 12-14)
# Bulbapedia's Battle Factory (Generation IV) page: rental Pokemon only - six offered, keep three, and after each win you may
# swap one for one of the beaten Trainer's (Hoenn's counter, frontier_rules.py: the same rules as Emerald's). Platinum's
# Level 50 room: every Pokemon in the battle at Lv 50, Factory Head Thorton too. (Its Open Level room and Double/Multi
# rooms: later G9 batches.)
SINNOH_FACTORY_LEVEL = 50
RULE_OF["sfactory"] = "factory"
_next_trainer_before_sfactory = next_trainer


def next_trainer(game, fac):
    info = _next_trainer_before_sfactory(game, fac)
    if fac == "sfactory":
        info["battle_options"] = dict(info.get("battle_options") or {}, flat_level=SINNOH_FACTORY_LEVEL)
        info["levels"] = [SINNOH_FACTORY_LEVEL] * len(info.get("team") or [])
    if fac == "shall":   # (Sinnoh G9-2: the Battle Hall - one Pokemon, a type picked each battle; src/world/frontier_hall.py)
        from src.world import frontier_hall
        info = frontier_hall.next_trainer(game, info)
    if fac == "scastle":   # (Sinnoh G9-3: the Battle Castle - Castle Points, no healing between battles; frontier_castle.py)
        from src.world import frontier_castle
        info = frontier_castle.next_trainer(game, info)
    if fac == "sarcade":   # (Sinnoh G9-4: the Battle Arcade - the game board's event; src/world/frontier_arcade.py)
        from src.world import frontier_arcade
        info = frontier_arcade.next_trainer(game, info)
    return info


# ---------------------------------------------------------------- Sinnoh's Battle Hall (Platinum; Sinnoh G9-2, 12-14)
RULE_OF["shall"] = "hall"
RULE_OF["scastle"] = "castle"   # (Sinnoh G9-3)
RULE_OF["sarcade"] = "arcade"   # (Sinnoh G9-4)
_after_before_shall = after_battle


def after_battle(game, fac, won):
    lines = _after_before_shall(game, fac, won)
    if fac == "shall":
        from src.world import frontier_hall
        lines = frontier_hall.after_battle(game, won) + list(lines)
    if fac == "scastle":
        from src.world import frontier_castle
        lines = frontier_castle.after_battle(game, won) + list(lines)
    if fac == "sarcade":
        from src.world import frontier_arcade
        lines = frontier_arcade.after_battle(game, won) + list(lines)
    return lines


# Sinnoh G9-5 (12-14): the Battle Tower's Double and Multi Battle Rooms, as Platinum's - no Palmer there (he battles in the
# Single room only), so endless streaks, the best kept, BP for each win; Platinum's own Trainers, and in the Multi room one
# of the five Stat Trainers beside you (src/world/frontier_tower.py; the attendant asks which room).
ENDLESS.update({"stower_double": (4, None, True), "stower_multi": (2, None, True)})
NAMES.update({"stower_double": "Battle Tower's Double Battle Room", "stower_multi": "Battle Tower's Multi Battle Room"})
GEN4.update({"stower_double", "stower_multi"})
# (G9-6: the Factory's Double Battles, as Platinum's - three rentals of six, two out at a time, Lv 50; no Thorton there,
#  he battles in the singles only: an endless streak like the Tower's Double room. The Factory's own rules: RULE_OF.)
ENDLESS["sfactory_double"] = (3, 50, True)
NAMES["sfactory_double"] = "Battle Factory's Double Battles"
GEN4.add("sfactory_double")
RULE_OF["sfactory_double"] = "factory"
_next_trainer_before_stower = next_trainer
_rule_problem_before_stower = rule_problem


def next_trainer(game, fac):
    if fac in ("stower_double", "stower_multi", "sfactory_double", "sfactory_double_open"):
        from src.world import frontier_tower
        return frontier_tower.next_trainer(game, fac)
    return _next_trainer_before_stower(game, fac)


def rule_problem(game, fac):
    if fac in ("stower_double", "stower_multi"):
        from src.world import frontier_tower
        return frontier_tower.rule_problem(game, fac)
    return _rule_problem_before_stower(game, fac)


# Sinnoh G9 leftovers (d), 12-14: the Factory's Open Level, as Platinum's (Bulbapedia, Battle Factory (Generation IV)) - Single
# and Double Battles both have a Level 50 and an Open Level challenge, each its own streak; in the Open Level every rental and
# every foe is Lv 100 and the sets run three rounds ahead. Thorton waits in the Open singles too; the Open doubles are endless,
# as the Lv 50 ones. (Platinum's other facilities have no Open Level: the Tower, Castle and Arcade are Lv 50, the Hall by Rank.)
SINNOH_FACTORY_OPEN = 100
ENDLESS["sfactory_double_open"] = (3, SINNOH_FACTORY_OPEN, True)
NAMES.update({"sfactory_open": "Battle Factory's Open Level", "sfactory_double_open": "Battle Factory's Open Level Double Battles"})
GEN4.update({"sfactory_open", "sfactory_double_open"})
RULE_OF.update({"sfactory_open": "factory", "sfactory_double_open": "factory"})
BRAINS["sfactory_open"] = BRAINS["sfactory"]
_next_trainer_before_sfactory_open = next_trainer
_groups_before_sfactory_open = _groups


def _groups(game, fac):
    if fac == "sfactory_open":   # (three rounds ahead of the Lv 50 room: its strongest sets from the start)
        return [2, 3] if wins(game, fac) < 2 and not _flags(game).get(f"frontier_{fac}_silver") else [3]
    if fac == "sfactory_double_open":
        return [3]
    return _groups_before_sfactory_open(game, fac)


def next_trainer(game, fac):
    if fac == "sfactory_double_open":
        from src.world import frontier_tower
        return frontier_tower.next_trainer(game, fac)
    info = _next_trainer_before_sfactory_open(game, fac)
    if fac == "sfactory_open":
        info["battle_options"] = dict(info.get("battle_options") or {}, flat_level=SINNOH_FACTORY_OPEN)
        info["levels"] = [SINNOH_FACTORY_OPEN] * len(info.get("team") or [])
    return info
