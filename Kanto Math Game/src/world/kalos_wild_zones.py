"""Legends: Z-A's Wild Zones on our Lumiose (12-14 canon gap G10, Jordan: "our Lumiose is too small for 20 zones" - five
gates on its streets, one per district, each rotating Z-A's wild pools). Z-A's twenty zones are each a small fenced park of
their own (WILD_ZONE_1 .. 20, kalos.py: each a park cut from one of X's own maps - Jordan 12-14, "3x as big, not a
square", "make 20 areas"), four to a gate - zones 1, 6, 11, 16 from the first, 2, 7, 12, 17 from the next, and so on. A gate
turns to its next zone as the world's light changes - at dawn (4:00), midday (12:00) and nightfall (20:00) by the game clock
(src/world/game_clock.py) - so a gate's four zones take a game-day and a third to come round (Jordan 12-14), from those
the story has opened - and the zone a mission needs while it needs it (MM03's first catches, MM40's three Alphas, Xerneas).

Each zone's Pokemon, levels and fixed Alphas are Bulbapedia's (Walkthrough: Pokemon Legends: Z-A, Parts 3-27, saved in
sources/kalos 11-30); Wild Zone 1's levels aren't given (3-6 here). Wild Zone 20's dozens of Alphas: four of them here.
Not built: Z-A's 5 percent wild Alphas after MM05, time-of-day and weather slots, rooftops.

    ZONES[n]                     {"mons": [[species, lo, hi]], "alphas": [[species, lo, hi]]}
    gate_of(n)                   the gate (0-4) a zone opens from
    open_zones(story, gate)      the gate's zones the story has opened
    today(story, gate, t=None)   the zone the gate opens now (t: a datetime, else the game clock)
    wild_tables(n)               a zone's grass, as src/world/wild_tables.py reads it"""
import datetime

GATES = [("LUMIOSE_CITY", "South Boulevard"), ("LUMIOSE_SOUTH_WEST", "South Boulevard's west side"), ("LUMIOSE_NORTH", "North Boulevard"),
         ("LUMIOSE_NORTH_EAST", "North Boulevard's east side"), ("LUMIOSE_PLAZAS_SOUTH", "the plazas")]

# (where you come in through each gate: its park's way in - checked by the builder, kalos.py _wz_park)
ENTRY = {1: (23, 33), 2: (50, 66), 3: (13, 56), 4: (20, 100), 5: (37, 60), 6: (97, 31), 7: (23, 52),
         8: (40, 64), 9: (14, 60), 10: (23, 64), 11: (19, 56), 12: (43, 48), 13: (59, 68), 14: (35, 92),
         15: (35, 48), 16: (71, 43), 17: (45, 42), 18: (52, 61), 19: (35, 47), 20: (18, 64)}

# (when each opens: the main mission Bulbapedia's walkthrough first sends you there in - its story flag.
#  8-10 after MM09, which ends here with the Rogue Mega Absol and has no flag of its own; 14-15 after MM19's sewers, as
#  the Rust Syndicate turns up, Part 15)
MM09 = "za_rogue_absol"
OPENS = {1: "za_mm02", 2: "za_mm04", 3: "za_mm04", 4: "za_mm04", 5: "za_mm05", 6: "za_mm06", 7: "za_mm07", 8: MM09,
         9: MM09, 10: MM09, 11: "za_mm14", 12: "za_mm14", 13: "za_mm14", 14: "za_mm19", 15: "za_mm19",
         16: "za_mm24", 17: "za_mm24", 18: "za_mm30", 19: "za_mm30", 20: "za_mm38"}

# (a zone held open while a mission needs it: [flags that start it], [flags that end it])
PINS = {1: (["za_mm03b"], ["za_mm03"]),
        3: (["za_mm40_mable"], ["za_alpha_steelix"]),
        5: (["za_mm40_mable"], ["za_alpha_gallade"]),
        9: (["za_mm40_mable"], ["za_alpha_pangoro"]),
        11: (["za_mm40_report"], ["za_xerneas"])}

ZONES = {
    1: {"mons": [[13, 3, 6], [16, 3, 6], [172, 3, 6], [179, 3, 6], [659, 3, 6], [661, 3, 6], [664, 3, 6]],
         "alphas": []},
    2: {"mons": [[14, 7, 8], [120, 5, 7], [129, 5, 7], [406, 5, 6], [504, 5, 7], [688, 5, 8]],
         "alphas": [[129, 30, 32], [120, 30, 32]]},
    3: {"mons": [[25, 6, 8], [667, 6, 8], [669, 5, 7], [672, 6, 8], [674, 7, 8], [677, 7, 8]],
         "alphas": [[661, 30, 31], [667, 23, 24]]},
    4: {"mons": [[23, 8, 10], [92, 9, 10], [167, 7, 8], [504, 8, 9], [665, 9, 10], [679, 10, 11]],
         "alphas": [[167, 20, 21]]},
    5: {"mons": [[16, 11, 13], [17, 18, 20], [63, 12, 14], [69, 11, 13], [309, 16, 19], [504, 11, 13], [543, 14, 15], [659, 11, 13], [661, 11, 13], [662, 18, 20], [688, 13, 14]],
         "alphas": [[69, 24, 25], [544, 27, 28]]},
    6: {"mons": [[129, 17, 20], [180, 19, 20], [228, 17, 18], [307, 19, 20], [333, 17, 19], [427, 17, 18], [688, 19, 20]],
         "alphas": [[25, 40, 42], [229, 32, 33], [688, 32, 34]]},
    7: {"mons": [[449, 20, 22], [531, 20, 22], [582, 19, 21], [14, 19, 20], [670, 20, 21], [315, 20, 22], [92, 19, 21], [353, 20, 22]],
         "alphas": [[662, 32, 33]]},
    8: {"mons": [[552, 29, 30], [551, 23, 24], [443, 24, 25], [529, 23, 25], [66, 24, 26], [322, 23, 24]],
         "alphas": [[552, 37, 38], [323, 39, 40]]},
    9: {"mons": [[703, 28, 30], [677, 27, 29], [662, 27, 30], [64, 28, 30], [302, 28, 30], [303, 27, 29]],
         "alphas": [[678, 41, 42], [310, 40, 41]]},
    10: {"mons": [[79, 30, 32], [24, 31, 33], [505, 30, 32], [69, 29, 31], [318, 30, 31], [319, 30, 32], [120, 31, 33], [602, 31, 32]],
         "alphas": [[319, 41, 43], [505, 41, 43], [24, 50, 52]]},
    11: {"mons": [[130, 31, 32], [692, 30, 31], [676, 30, 32], [686, 31, 33], [79, 30, 31], [618, 31, 32]],
         "alphas": [[80, 42, 44], [693, 42, 44]]},
    12: {"mons": [[225, 32, 35], [66, 32, 33], [459, 32, 33], [712, 32, 33], [582, 35, 35], [673, 32, 34], [361, 32, 34], [67, 34, 35], [713, 34, 35]],
         "alphas": [[460, 43, 45], [713, 54, 56]]},
    13: {"mons": [[708, 36, 37], [666, 36, 37], [214, 36, 38], [127, 36, 38], [70, 36, 37], [123, 37, 39]],
         "alphas": [[70, 46, 47], [709, 47, 48]]},
    14: {"mons": [[694, 37, 38], [529, 28, 37], [95, 37, 39], [304, 28, 37], [305, 38, 39], [530, 38, 39], [587, 36, 37]],
         "alphas": [[530, 48, 49]]},
    15: {"mons": [[15, 41, 42], [93, 40, 41], [246, 40, 43], [353, 40, 41], [544, 40, 41], [545, 42, 43], [710, 42, 43]],
         "alphas": [[15, 51, 52], [354, 52, 53], [711, 52, 53]]},
    16: {"mons": [[870, 41, 42], [180, 40, 41], [121, 41, 43], [689, 41, 43], [308, 40, 42], [671, 42, 43], [656, 20, 25]],
         "alphas": [[181, 52, 53]]},
    17: {"mons": [[707, 44, 46], [608, 45, 46], [227, 45, 46], [663, 45, 46], [660, 44, 46], [650, 20, 25], [668, 44, 47]],
         "alphas": [[668, 56, 57], [303, 56, 57]]},
    18: {"mons": [[714, 44, 45], [653, 20, 25], [371, 44, 45], [334, 46, 47], [715, 48, 49], [333, 44, 45]],
         "alphas": [[373, 61, 62], [428, 55, 56]]},
    19: {"mons": [[133, 48, 49], [676, 48, 51], [780, 49, 51], [115, 50, 51], [531, 50, 51], [35, 48, 50], [173, 49, 50]],
         "alphas": [[676, 58, 61], [35, 58, 60]]},
    20: {"mons": [[306, 54, 55], [560, 54, 56], [569, 53, 55], [1, 53, 54], [152, 54, 55], [407, 53, 54], [282, 53, 54], [4, 53, 54], [498, 54, 55], [450, 54, 55], [448, 54, 55], [7, 53, 54], [158, 54, 55], [687, 54, 55], [691, 53, 54], [702, 53, 54]],
         "alphas": [[149, 64, 65], [248, 64, 65], [376, 63, 64], [445, 64, 65]]},
}

# (the Wild Zone TMs, left from gap G3: where Bulbapedia's walkthrough finds them - Work Up up WZ1's ladders, Aerial Ace up
#  WZ3's stairs, Fire Spin past WZ4's thorns, Water Pulse on WZ6's rooftops, Ice Beam in WZ12's court. Ours by move.)
TMS = {1: ("TM230", "Work Up"), 3: ("TM027", "Aerial Ace"), 4: ("TM024", "Fire Spin"), 6: ("TM011", "Water Pulse"),
       12: ("TM135", "Ice Beam")}


def gate_of(n):
    return (int(n) - 1) % len(GATES)


def area(n):
    return "WILD_ZONE_%d" % int(n)


def opened(story, n):
    """The story has opened zone n."""
    return bool(story.story_flags.get(OPENS[n]))


def open_zones(story, gate):
    return [n for n in sorted(ZONES) if gate_of(n) == gate and opened(story, n)]


def pinned(story, gate):
    flags = story.story_flags
    for n, (start, end) in sorted(PINS.items()):
        if gate_of(n) == gate and all(flags.get(f) for f in start) and not any(flags.get(f) for f in end):
            return n
    return None


TURNS = (4, 12, 20)   # (the hours a gate turns: dawn, midday, nightfall - three a day, eight hours each)


def turn(t=None):
    """How many times the gates have turned, counted from the first dawn (one count every eight hours)."""
    if t is None:
        from src.world import game_clock
        t = game_clock.now()
    return t.date().toordinal() * len(TURNS) + sum(1 for h in TURNS if t.hour >= h) - 1


def until(t=None):
    """The next turn's name ("midday", "nightfall", "dawn")."""
    if t is None:
        from src.world import game_clock
        t = game_clock.now()
    return {0: "dawn", 1: "midday", 2: "nightfall", 3: "dawn"}[sum(1 for h in TURNS if t.hour >= h)]


def today(story, gate, t=None):
    """The zone this gate opens now (None: none open yet)."""
    pin = pinned(story, gate)
    if pin:
        return pin
    zs = open_zones(story, gate)
    if not zs:
        return None
    return zs[turn(t) % len(zs)]


def wild_tables(n):
    mons = ZONES[int(n)]["mons"]
    share = max(1, 100 // max(1, len(mons)))
    return {"ALL": {"grass": [[pid, 0, share, lo, hi] for pid, lo, hi in mons]}}


def alpha_flag(n, k, day=None):
    """An Alpha met today (each comes back the next day, as Z-A's fixed Alphas do)."""
    if day is None:   # (the game clock's day: a bench's rest moves it too)
        from src.world import game_clock
        day = game_clock.now().date()
    return "za_wz%d_alpha%d@%s" % (int(n), int(k), day.isoformat())
