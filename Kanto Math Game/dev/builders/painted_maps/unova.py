"""Unova, painted in Hisui's style. The land is traced by hand from the games' own artwork of the region (Black 2 and White 2's map of Unova: its coast,
rivers, mountains, desert and landmarks, shapes and places only), and every town and route was compared with Black 2's own world grid (map matrix 0,
29 x 27: kanto_handoff/unova_map_tools/unova_town_map.py prints it and draws the tracing picture from LAND below). p(x, y) is a spot on that artwork.
    python dev/builders/painted_map.py unova "<sources>/maps/unova_1024.png" [out.png | --wire]
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from painted_maps.orre import mark, INK, WHITE, SHADE, STONE, DARK

KEY = "UNOVA"
FILE = "graphics/region_maps/unova_painted.jpg"
ART = (1024, 670)
ROUTE_PREFIX = "UNOVA_ROUTE_"
ML, MT, MR, MB = 40, 34, 66, 36
MIN_BLOB = 60


def p(x, y):
    return x, y - 49


def ring(x, y, w, h, n=16, k=.10):
    cx, cy = p(x, y)
    return [(cx + math.cos(t) * w * (1 + k * math.sin(3 * t + x)), cy + math.sin(t) * h * (1 + k * math.cos(2 * t + y))) for t in np.linspace(0, 2 * math.pi, n, False)]


# the three lands, parted by Unova's two rivers; they run on off the map to the north and west, as the game's own does
WEST = [p(*q) for q in ((-400, -300), (337, -300), (337, 80), (345, 105), (365, 130), (383, 155), (391, 180), (392, 205), (396, 235), (386, 258), (367, 280), (358, 305), (357, 330), (350, 355),
        (342, 385), (332, 415), (326, 440), (312, 462), (290, 476), (280, 486), (293, 500), (293, 518), (275, 540), (250, 568), (225, 592), (205, 596), (194, 590), (189, 605), (165, 625),
        (135, 640), (105, 655), (72, 672), (48, 690), (10, 706), (-60, 722), (-400, 760))]
MIDDLE = [p(*q) for q in ((352, -300), (352, 80), (364, 105), (386, 128), (399, 155), (406, 180), (414, 205), (425, 232), (428, 245), (419, 262), (421, 290), (409, 315), (399, 335), (396, 360),
          (393, 385), (402, 410), (400, 440), (400, 480), (401, 520), (411, 555), (420, 590), (432, 618), (470, 640), (530, 648), (590, 638), (622, 618), (640, 580), (655, 555), (668, 520),
          (675, 490), (682, 455), (678, 430), (660, 420), (648, 400), (640, 375), (637, 345), (634, 310), (640, 280), (638, 250), (612, 228), (590, 212), (570, 195), (556, 170), (537, 130),
          (522, 105), (515, 85), (515, -300))]
EAST = [p(*q) for q in ((531, -300), (531, 85), (543, 105), (556, 128), (569, 155), (582, 183), (603, 203), (640, 214), (665, 235), (678, 260), (675, 290), (668, 315), (662, 340), (668, 370),
        (682, 395), (700, 415), (725, 435), (740, 455), (745, 475), (735, 490), (715, 500), (712, 520), (725, 545), (750, 560), (780, 575), (820, 585), (850, 592), (880, 605), (886, 620),
        (870, 632), (855, 645), (850, 665), (865, 685), (890, 695), (920, 690), (945, 670), (965, 645), (975, 615), (977, 590), (988, 560), (985, 520), (972, 480), (955, 450), (925, 430),
        (895, 415), (885, 385), (885, 355), (900, 330), (912, 295), (920, 260), (930, 235), (965, 222), (1000, 208), (1040, 192), (1400, 150), (1400, -300))]
LANDS = [WEST, MIDDLE, EAST, ring(284, 608, 27, 17), ring(353, 658, 31, 20), ring(780, 657, 21, 14), ring(828, 627, 15, 10), ring(966, 252, 27, 17), ring(946, 288, 16, 10)]
SEAS = [ring(822, 478, 22, 13), ring(306, 148, 26, 11), ring(228, 150, 27, 12)]   # (the lake by Route 3, the Moor's pools, the water round Dragonspiral Tower)
KEEP = [p(822, 478), p(306, 148), p(228, 150)]

PLACES = [(n, *p(x, y), k) for n, x, y, k in (
    ("Aspertia City", 48, 606, "city"), ("Floccesy Town", 110, 556, "town"), ("Virbank City", 254, 528, "city"), ("Castelia City", 530, 592, "city"), ("Nimbasa City", 520, 412, "city"),
    ("Driftveil City", 290, 402, "city"), ("Mistralton City", 92, 306, "city"), ("Icirrus City", 322, 186, "city"), ("Opelucid City", 492, 212, "city"), ("Lacunosa Town", 816, 214, "town"),
    ("Undella Town", 868, 324, "town"), ("Humilau City", 966, 250, "town"), ("Lentimas Town", 712, 318, "town"), ("Black City", 746, 394, "city"), ("Nacrene City", 786, 494, "city"),
    ("Striaton City", 905, 458, "city"), ("Accumula Town", 902, 530, "town"), ("Nuvema Town", 936, 626, "town"), ("Anville Town", 62, 158, "town"))]
SPOTS = [(n, *p(x, y), *key) for n, x, y, *key in (
    ("Pok\u00e9mon League", 618, 104), ("Victory Road", 690, 136), ("Dragonspiral Tower", 228, 152), ("Twist Mountain", 232, 250), ("Celestial Tower", 98, 254), ("Chargestone Cave", 152, 356),
    ("Entralink", 518, 336), ("Desert Resort", 446, 480), ("Reversal Mountain", 804, 292), ("Giant Chasm", 880, 184), ("Pinwheel Forest", 744, 520), ("Skyarrow Bridge", 676, 556),
    ("Liberty Garden", 284, 612), ("Unity Tower", 353, 664), ("Pok\u00e9star Studios", 268, 490))]   # (the White Forest: its point, no printed name)

AT = {
    "ASPERTIA_CITY": (48, 606), "FLOCCESY_TOWN": (110, 556), "FLOCCESY_RANCH": (146, 500), "VIRBANK_CITY": (254, 528), "VIRBANK_COMPLEX": (226, 576), "POKESTAR_STUDIOS": (266, 494),
    "CASTELIA_CITY": (530, 592), "NIMBASA_CITY": (520, 412), "DRIFTVEIL_CITY": (290, 402), "PWT": (294, 446), "MISTRALTON_CITY": (92, 306), "ICIRRUS_CITY": (322, 186), "OPELUCID_CITY": (492, 212),
    "LACUNOSA_TOWN": (816, 214), "UNDELLA_TOWN": (868, 324), "UNDELLA_BAY": (946, 332), "SEASIDE_CAVE": (946, 288), "HUMILAU_CITY": (966, 250), "LENTIMAS_TOWN": (712, 318), "STRANGE_HOUSE": (740, 304),
    "REVERSAL_MOUNTAIN": (800, 304), "BLACK_CITY": (746, 394), "WHITE_FOREST": (746, 394), "NACRENE_CITY": (786, 494), "STRIATON_CITY": (905, 458), "ACCUMULA_TOWN": (902, 530),
    "NUVEMA_TOWN": (936, 626), "ANVILLE_TOWN": (62, 158), "UNOVA_POKEMON_LEAGUE": (618, 104), "VICTORY_ROAD_UNOVA": (690, 136), "N_CASTLE": (590, 86), "DRAGONSPIRAL_TOWER": (228, 146),
    "MOOR_OF_ICIRRUS": (308, 150), "TWIST_MOUNTAIN": (262, 214), "CELESTIAL_TOWER": (98, 256), "CHARGESTONE_CAVE": (152, 352), "MISTRALTON_CAVE": (196, 352), "ENTRALINK": (518, 336),
    "DESERT_RESORT": (456, 478), "RELIC_CASTLE": (426, 496), "JOIN_AVENUE": (521, 446), "LOSTLORN_FOREST": (604, 392), "PINWHEEL_FOREST": (752, 520), "DREAMYARD": (942, 462),
    "WELLSPRING_CAVE": (828, 446), "GIANT_CHASM": (880, 182), "ABUNDANT_SHRINE": (806, 352), "LIBERTY_GARDEN": (284, 610), "UNITY_TOWER": (353, 660), "P2_LABORATORY": (828, 627),
    "SKYARROW_BRIDGE": (684, 550), "DRIFTVEIL_DRAWBRIDGE": (378, 412), "TUBELINE_BRIDGE": (402, 214), "VILLAGE_BRIDGE": (604, 212), "MARVELOUS_BRIDGE": (678, 412), "PLEDGE_GROVE": (152, 474),
    "MARINE_TUBE": (916, 300), "PLASMA_FRIGATE": (880, 156), "CLAY_TUNNEL": (256, 384), "CASTELIA_SEWERS": (500, 618), "NATURE_PRESERVE": (470, 118), "CHALLENGERS_CAVE": (456, 184), "CAVE_OF_BEING": (170, 562), "ABYSSAL_RUINS": (980, 356)}
ROUTE = {1: (918, 584), 2: (904, 494), 3: (850, 476), 4: (524, 500), 5: (444, 412), 6: (212, 388), 7: (124, 268), 8: (362, 188), 9: (446, 214), 11: (552, 214), 12: (714, 216), 13: (862, 262),
         14: (836, 366), 15: (712, 424), 16: (596, 418), 17: (856, 640), 18: (780, 657), 19: (78, 584), 20: (184, 536), 21: (950, 312 - 8), 22: (920, 208), 23: (776, 134)}
AT["UNDELLA_BAY"] = (924, 346)
ROUTE[21] = (962, 274)
POINTS = {k: p(*v) for k, v in AT.items()} | {f"UNOVA_ROUTE_{k}": p(*v) for k, v in ROUTE.items()}
ROUTE_AT = {}


def _eras():
    """(ERAS, SAME): the places as they were two years ago (the Memory Link's own PAST_ areas) on today's spots, and the place each floor
    of a cave or tower belongs to, from the game's own list of Unova's areas."""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "assets", "data", "unova_area_data.json"), encoding="utf-8") as f:
        areas = json.load(f)["STORY_PROGRESSION"]
    then = {"PAST_COLD_STORAGE": p(294, 446), "PAST_UNOVA_ROUTE_10": p(538, 160), "PAST_POKEMON_LEAGUE": POINTS["UNOVA_POKEMON_LEAGUE"], "PAST_VICTORY_ROAD": POINTS["VICTORY_ROAD_UNOVA"]}
    then |= {k: POINTS[k[5:]] for k in areas if k.startswith("PAST_") and k[5:] in POINTS}
    same = {"UNDERGROUND_RUINS": "CLAY_TUNNEL", "GUIDANCE_CHAMBER": "MISTRALTON_CAVE", "CASTELIA_EMPTY_LOT": "CASTELIA_CITY", "ROYAL_UNOVA": "CASTELIA_CITY", "RELIC_PASSAGE": "CASTELIA_SEWERS",
            "RELIC_PASSAGE_MIDDLE": "RELIC_CASTLE", "RELIC_PASSAGE_NORTH": "PWT"}   # (the Royal Unova sails from Castelia; the Relic Passage: Castelia's sewers to the PWT)
    for k in areas:
        if k in POINTS or k in then or k in same:
            continue
        home = then if k.startswith("PAST_") else POINTS
        stem = k
        while stem and stem not in home:
            stem = stem.rpartition("_")[0]
        same[k] = stem or ("VICTORY_ROAD_UNOVA" if k.startswith("VICTORY_ROAD_") else sys.exit(f"no place for {k}"))
    return {"past": then}, same


ERAS, SAME = _eras()

path = lambda *pts: [p(*q) for q in pts]
ROUTES = [
    path((48, 606), (78, 584), (110, 556)), path((110, 556), (124, 524), (146, 502)), path((110, 556), (150, 540), (184, 536), (222, 530), (254, 528)), path((254, 528), (266, 494)),
    path((290, 402), (240, 392), (196, 386), (164, 372), (150, 354)), path((150, 354), (118, 336), (92, 306)), path((92, 306), (96, 282), (122, 262), (134, 272)),
    path((292, 206), (322, 186)), path((322, 186), (362, 190), (386, 208), (422, 214), (492, 212)), path((492, 212), (552, 214), (586, 212)), path((632, 214), (714, 216), (816, 214)),
    path((816, 214), (862, 232), (880, 250), (868, 284), (868, 324)), path((816, 214), (870, 206), (920, 208), (930, 222)), path((880, 206), (880, 184)),
    path((868, 324), (852, 356), (820, 370), (790, 384), (746, 394)), path((746, 394), (716, 416), (694, 416)), path((664, 410), (640, 412), (596, 418), (520, 412)), path((520, 412), (444, 412), (408, 410)),
    path((348, 410), (322, 406), (290, 402)), path((520, 412), (524, 500), (530, 560)), path((524, 484), (484, 478), (450, 480)), path((718, 520), (752, 512), (786, 494)),
    path((786, 494), (810, 456), (850, 462), (868, 470), (905, 458)), path((905, 458), (906, 494), (902, 530)), path((902, 530), (916, 566), (918, 596), (936, 626)),
    path((816, 214), (806, 178), (776, 142), (742, 126), (706, 134), (660, 126), (636, 112)), path((712, 318), (740, 330), (786, 334), (840, 330), (868, 324))]
SEA_ROUTES = [path((886, 632), (850, 634), (828, 640), (802, 656)), path((954, 268), (958, 296), (930, 324), (886, 326))]
RIVERS = []
HILLS = []
_SCRUB = [(438, 456, 70, 40), (450, 508, 80, 60), (486, 470, 80, 60), (564, 470, 90, 70), (616, 486, 100, 90), (560, 520, 110, 70), (640, 452, 60, 40), (500, 530, 90, 40)]
SANDS = [(*p(x, y), w * 1.5, h * 1.4) for x, y, w, h in _SCRUB]   # (the desert between Nimbasa and Castelia)
BARE = [(*p(540, 496), 300, 150)]
FORESTS = [(*p(x, y), w, h) for x, y, w, h in ((180, 112, 200, 60), (100, 200, 90, 70), (330, 250, 60, 80), (330, 330, 40, 80), (60, 470, 120, 80), (190, 470, 90, 50), (80, 640, 90, 50), (440, 130, 90, 80),
           (470, 270, 70, 60), (580, 270, 60, 60), (450, 360, 70, 60), (590, 360, 80, 60), (740, 180, 120, 40), (700, 90, 120, 50), (880, 120, 160, 70), (960, 150, 90, 60), (740, 250, 80, 30),
           (740, 524, 50, 60), (830, 530, 110, 70), (930, 520, 60, 70), (880, 570, 70, 50), (900, 656, 60, 60), (640, 180, 60, 40), (820, 400, 90, 50), (590, 390, 60, 40))]
CLOUDS = [(120, 40, 340), (720, 20, 300), (1700, 60, 420), (60, -90, 380), (1120, -40, 300), (1800, -80, 340), (1860, 700, 180), (20, 700, 170)]
TOWN_STYLE = {"Castelia City": "none", "Nimbasa City": "block", "Black City": "block", "Opelucid City": "block", "Nacrene City": "house", "Icirrus City": "trad", "Lacunosa Town": "trad"}
SHIFT = {"Humilau City": (34, -92), "Accumula Town": (104, -34), "Undella Town": (18, 0)}   # (beside their houses)
EXTRA_LABELS = []
NAME_SIZE = .84
PEAK_BEHIND = True
# (Twist Mountain and the ridge beside it; Reversal Mountain; the dark ridge between Mistralton and Driftveil)
BIG_PEAKS = [(p(236, 330), [(-104, -40, 140), (96, -8, 104), (0, 0, 206)]), (p(786, 336), [(-88, -4, 92), (82, -6, 92), (0, 0, 184)]), (p(140, 462), [(-96, 0, 96), (96, 0, 104), (0, 0, 176)])]
CAP_NEAR = [(p(236, 280), 300), (p(786, 290), 290)]


def rules(a, r, g, b, xx, yy):
    return b > g, r > g + 20, np.zeros(r.shape, bool)


# ---- the landmarks, each after the building in the games' artwork and Black 2's own models ----
GLASS, BLUE, RED, RUST, GOLD, BRICK = (156, 194, 206), (92, 122, 168), (196, 92, 76), (186, 106, 74), (222, 188, 92), (196, 140, 108)
GREY, PALE, WOOD = (150, 152, 158), (220, 214, 204), (172, 126, 86)


@mark(300, 190)
def castelia(q):
    """Castelia: a wall of towers on the harbour's edge, its five piers out in the water like a comb."""
    for x0, x1, y in ((-112, -92, 2), (-68, -46, 12), (-16, 10, 17), (40, 62, 11), (86, 106, 1)):
        q.fill([(x0, -26), (x1, -26), (x1 + (x1 + x0) * .03, y - 8), (x0 + (x1 + x0) * .03, y - 8)], (170, 168, 170)); q.line([((x0 + x1) / 2, -20), ((x0 + x1) / 2 * 1.04, y - 12)])
    q.fill([(-124, -44), (124, -44), (112, -26), (60, -15), (0, -11), (-60, -15), (-112, -26)], (186, 182, 180))
    rng = np.random.default_rng(5); cols = [(214, 196, 168), (170, 174, 184), (196, 160, 140), (150, 162, 178), (222, 214, 200), (178, 186, 176)]
    for row, (base, n, hi, wide) in enumerate(((-70, 11, 76, 108), (-52, 12, 62, 116), (-32, 11, 48, 104))):
        for i in range(n):
            x = -wide + 2 * wide * i / (n - 1) + rng.uniform(-3, 3); b = base + 14 * (1 - (x / wide) ** 2) * (row / 2); h = hi * rng.uniform(.72, 1.15) * (1 - .35 * abs(x / wide)); w = rng.uniform(8, 11); c = cols[rng.integers(6)]
            q.fill([(x - w, b), (x + w, b), (x + w, b - h), (x - w, b - h)], c); q.fill([(x + w * .3, b), (x + w, b), (x + w, b - h), (x + w * .3, b - h)], tuple(int(v * .78) for v in c), False)
            q.fill([(x - w, b - h), (x + w, b - h), (x + w - 3, b - h - 4), (x - w + 3, b - h - 4)], tuple(min(255, int(v * 1.1)) for v in c))
            for y in np.arange(b - h + 6, b - 4, 7): q.line([(x - w + 2, y), (x + w - 2, y)], INK, 110)


def _bridge(col, arches, w, h, tower=False):
    def draw(q):
        q.fill([(-w, -6), (w, -6), (w, -11), (-w, -11)], col)
        n = arches; s = 2 * w / n
        for i in range(n):
            c = -w + s * (i + .5); up = [(c + math.cos(t) * s * .48, -10 - math.sin(t) * h) for t in np.linspace(0, math.pi, 16)]
            q.fill(up + [(c + math.cos(t) * s * .37, -10 - math.sin(t) * (h - 5)) for t in np.linspace(math.pi, 0, 16)], col)
            for k in (-.25, 0, .25): q.line([(c + s * k, -11), (c + s * k, -9 - (h - 3) * math.sqrt(max(0, 1 - (k / .45) ** 2)))])
        for x in np.linspace(-w * .8, w * .8, n + 1): q.fill([(x - 2.5, 0), (x + 2.5, 0), (x + 2, -7), (x - 2, -7)], SHADE)
    return draw


drawbridge = mark(116, 42)(_bridge(RED, 3, 50, 18))
tubeline = mark(92, 44)(_bridge((104, 122, 146), 2, 40, 22))
marvelous = mark(96, 40)(_bridge((206, 220, 224), 2, 42, 19))


@mark(96, 50)
def village_bridge(q):
    """The Village Bridge: an old stone bridge, little houses standing on it."""
    q.fill([(-42, -6), (42, -6), (42, -15), (-42, -15)], BRICK)
    for x in (-26, 0, 26): q.oval(x, -2, 9, 9, (120, 176, 186), True, 180, 360)
    for x, r in ((-28, RED), (-8, WOOD), (12, RED), (30, WOOD)): q.fill([(x - 7, -15), (x + 7, -15), (x + 7, -24), (x - 7, -24)], PALE); q.fill([(x - 9, -23), (x + 9, -23), (x, -33)], r)


@mark(200, 100)
def skyarrow(q):
    """The Skyarrow Bridge: the long white span from Castelia to Pinwheel Forest, hung from two pairs of towers."""
    y = lambda x: -8 - (x + 90) / 180 * 44   # (it climbs to the north-east, as on the artwork)
    q.fill([(-90, y(-90)), (90, y(90)), (90, y(90) - 5), (-90, y(-90) - 5)], (214, 220, 226))
    for x in (-38, 34):
        for d in (-5, 5): q.fill([(x + d - 2, y(x) + 10), (x + d + 2, y(x) + 10), (x + d + 1.5, y(x) - 40), (x + d - 1.5, y(x) - 40)], (160, 178, 204))
        q.line([(x - 5, y(x) - 26), (x + 5, y(x) - 26)], INK, 240, 2)
    for a, b in ((-90, -38), (-38, 34), (34, 90)):
        ya, yb = (y(a) - (38 if a in (-38, 34) else 4)), (y(b) - (38 if b in (-38, 34) else 4)); pts = [(a + (b - a) * t, ya + (yb - ya) * t + math.sin(math.pi * t) * 16) for t in np.linspace(0, 1, 14)]
        q.line(pts, (110, 128, 156), 255, 2)
        for px_, py_ in pts[2:-2:2]: q.line([(px_, py_), (px_, y(px_) - 5)])


@mark(170, 116)
def entralink(q):
    """The Entralink: a green isle on a pillar of rock, inside a ring of cliffs."""
    q.oval(0, -48, 76, 46, (206, 190, 164)); q.oval(0, -50, 66, 38, (162, 128, 98)); q.fill([(-46, -56), (46, -56), (40, -24), (16, -16), (-16, -16), (-40, -24)], (184, 144, 106))
    for x in (-32, -18, 0, 18, 32): q.line([(x, -38), (x * .94, -20)])
    q.oval(0, -56, 47, 24, (128, 164, 88)); q.oval(0, -56, 30, 14, (156, 186, 108))
    q.fill([(-5, -52), (5, -52), (4, -66), (-4, -66)], WOOD); q.oval(0, -72, 14, 11, (88, 132, 74))


@mark(112, 100)
def league(q):
    """The Pokemon League: four halls round the great stair, high on its own table of rock."""
    q.fill([(-50, -4), (-34, -44), (34, -44), (50, -4), (28, 3), (-28, 3)], (186, 142, 100)); q.fill([(12, 2), (16, -44), (34, -44), (50, -4), (28, 3)], (152, 112, 82), False)
    for y in (-14, -26, -36): q.line([(-46 + (y + 4) * -.35, y), (46 - (y + 4) * -.35, y)])
    q.oval(0, -45, 34, 9, (206, 178, 132)); q.fill([(-4, 1), (4, 1), (3, -46), (-3, -46)], PALE)
    for x, h in ((-22, 22), (22, 22), (-11, 30), (11, 30)): q.fill([(x - 5, -44), (x + 5, -44), (x + 4, -44 - h), (x - 4, -44 - h)], (214, 206, 196)); q.fill([(x - 6, -44 - h), (x + 6, -44 - h), (x, -52 - h)], BLUE)
    q.fill([(-6, -44), (6, -44), (5, -66), (-5, -66)], (236, 230, 218)); q.fill([(-7, -66), (7, -66), (0, -80)], GOLD)


@mark(46, 96)
def dragonspiral(q):
    """Dragonspiral Tower: the oldest tower in Unova, round and broken-topped, standing in its water."""
    q.oval(0, -4, 20, 6, (150, 142, 128)); q.fill([(-13, -5), (13, -5), (11, -74), (6, -80), (2, -72), (-4, -82), (-11, -76)], (198, 184, 156)); q.fill([(4, -5), (13, -5), (11, -74), (6, -78), (4, -72)], (160, 146, 124), False)
    for y in (-18, -32, -46, -60): q.line([(-12, y), (0, y - 4), (12, y)])
    q.fill([(-4, -5), (4, -5), (3, -15), (-3, -15)], DARK)


@mark(40, 72)
def celestial(q):
    """The Celestial Tower: a pale tower of graves with its bell on top."""
    q.fill([(-13, 0), (13, 0), (9, -46), (-9, -46)], (226, 222, 206)); q.fill([(3, 0), (13, 0), (9, -46), (3, -46)], (188, 184, 172), False)
    for y in (-14, -28, -40): q.line([(-12, y), (12, y)])
    q.oval(0, -47, 12, 4, PALE); q.fill([(-7, -49), (7, -49), (0, -64)], (142, 156, 150)); q.oval(0, -51, 3, 3, GOLD); q.fill([(-4, 0), (4, 0), (4, -9), (-4, -9)], DARK)


@mark(70, 34)
def runway(q):
    """Mistralton's airfield: the runway and the glass houses by it."""
    q.fill([(-30, 0), (4, 0), (18, -24), (-8, -24)], (168, 168, 170)); q.line([(-12, -2), (4, -22)], WHITE, 255, 2)
    q.fill([(-4, -10), (-16, -14), (-14, -16), (-1, -14), (8, -20), (10, -18), (2, -10), (0, -4), (-3, -4)], WHITE); q.fill([(20, -4), (32, -4), (32, -12), (20, -12)], GLASS); q.oval(26, -12, 6, 4, GLASS, True, 180, 360)


@mark(74, 50)
def windmills(q):
    """Icirrus's old wooden windmills."""
    for x, h, a in ((-18, 26, 15), (16, 30, 40)):
        q.fill([(x - 9, 0), (x + 9, 0), (x + 5, -h), (x - 5, -h)], (190, 156, 116)); q.fill([(x - 7, -h), (x + 7, -h), (x, -h - 9)], (138, 100, 76))
        for k in range(4):
            t = math.radians(a + 90 * k); c, s = math.cos(t), math.sin(t); q.fill([(x + c * 3 - s * 1, -h + s * 3 + c), (x + c * 16 - s * 3, -h + s * 16 + c * 3), (x + c * 16 + s * 3, -h + s * 16 - c * 3)], PALE)


@mark(60, 72)
def wheel(q):
    """Nimbasa's great Ferris wheel, the Rondez-View."""
    q.line([(-12, 0), (0, -34), (12, 0)], (120, 128, 150), 255, 4); r = 26
    ring_ = [(math.cos(t) * r, -36 + math.sin(t) * r) for t in np.linspace(0, 2 * math.pi, 33)]; q.line(ring_, (214, 110, 120), 255, 4); q.line([(x * .82, -36 + (y + 36) * .82) for x, y in ring_], INK, 200)
    for k in range(8):
        t = math.pi * k / 4; q.line([(0, -36), (math.cos(t) * r, -36 + math.sin(t) * r)], (150, 130, 150), 255); q.oval(math.cos(t) * r, -36 + math.sin(t) * r, 4, 4, (GOLD, GLASS, (226, 140, 150))[k % 3])
    q.oval(0, -36, 5, 5, GOLD)


@mark(74, 46)
def stadium(q):
    """The Pokemon World Tournament's hall, by Driftveil's shore."""
    q.fill([(-32, 0), (32, 0), (30, -14), (-30, -14)], (92, 128, 180)); q.oval(0, -15, 31, 9, (206, 214, 224)); q.oval(0, -17, 22, 14, GLASS, True, 180, 360)
    for x in (-24, -12, 12, 24): q.line([(x, -1), (x, -13)], WHITE, 255, 2)
    q.fill([(-6, 0), (6, 0), (6, -10), (-6, -10)], GOLD); q.line([(0, -31), (0, -40)], RED, 255, 2)


@mark(70, 46)
def studios(q):
    """Pokestar Studios: its gate with the star over it, and two sound stages."""
    for x, c in ((-22, (226, 176, 92)), (22, (120, 172, 128))): q.fill([(x - 11, 0), (x + 11, 0), (x + 11, -13), (x - 11, -13)], PALE); q.oval(x, -13, 12, 8, c, True, 180, 360)
    for x in (-8, 8): q.fill([(x - 2, 0), (x + 2, 0), (x + 2, -22), (x - 2, -22)], RED)
    q.fill([(-11, -21), (11, -21), (11, -26), (-11, -26)], RED); q.fill([(math.sin(math.pi * k / 5) * (8 if k % 2 == 0 else 3.4), -33 - math.cos(math.pi * k / 5) * (8 if k % 2 == 0 else 3.4)) for k in range(10)], GOLD)


@mark(64, 62)
def works(q):
    """The Virbank Complex: red and white chimneys over tanks and pipes."""
    for x in (-20, -6, 8): 
        for i in range(4): q.fill([(x - 4, -14 - 9 * i), (x + 4, -14 - 9 * i), (x + 3.6, -23 - 9 * i), (x - 3.6, -23 - 9 * i)], (WHITE, RED)[i % 2])
    q.fill([(-28, 0), (14, 0), (14, -15), (-28, -15)], (142, 152, 160)); q.line([(-28, -8), (14, -8)]); q.oval(22, -8, 8, 8, (110, 150, 130)); q.fill([(14, 0), (30, 0), (30, -7), (14, -7)], (110, 150, 130)); q.line([(-14, -14), (-14, -1)])


@mark(40, 58)
def lighthouse(q):
    """Liberty Garden's lighthouse."""
    q.fill([(-11, 0), (11, 0), (9, -8), (-9, -8)], PALE); q.fill([(-7, -8), (7, -8), (5, -36), (-5, -36)], WHITE); q.fill([(2, -8), (7, -8), (5, -36), (2, -36)], SHADE, False); q.oval(0, -37, 8, 3, BLUE); q.fill([(-5, -38), (5, -38), (5, -46), (-5, -46)], GLASS); q.fill([(-7, -46), (7, -46), (0, -54)], BLUE)


@mark(44, 82)
def unity(q):
    """Unity Tower: the slim grey tower alone on its island."""
    q.fill([(-15, 0), (15, 0), (13, -12), (-13, -12)], (142, 160, 164)); q.fill([(-8, -12), (8, -12), (6, -62), (-6, -62)], (176, 190, 196)); q.fill([(2, -12), (8, -12), (6, -62), (2, -62)], (136, 150, 160), False)
    for y in range(-56, -14, 8): q.line([(-7, y), (7, y)])
    q.oval(0, -63, 9, 3, PALE); q.line([(0, -64), (0, -78)], INK, 240, 2)


@mark(66, 40)
def ruin(q):
    """The Desert Resort: the Relic Castle's broken top out of the sand, a fallen statue by it."""
    q.fill([(-26, 0), (-20, -16), (-10, -16), (-8, -26), (6, -26), (8, -16), (18, -16), (24, 0)], (214, 180, 122)); q.fill([(6, -26), (8, -16), (18, -16), (24, 0), (10, 0)], (180, 146, 98), False); q.line([(-22, -8), (20, -8)]); q.fill([(-5, 0), (5, 0), (4, -10), (-4, -10)], DARK)
    q.fill([(-14, -16), (-10, -16), (-10, -24), (-14, -24)], (214, 180, 122))


@mark(80, 26)
def scrub(q):
    """Dry brown scrub and low rocks in the desert."""
    for x, y, w in ((-24, -8, 9), (-6, -3, 6), (8, -11, 10), (26, -5, 7)):
        q.fill([(x - w, y + 2), (x - w * .5, y - 3), (x + w * .2, y - 5), (x + w, y + 1), (x + w * .3, y + 4)], (196, 152, 104)); q.line([(x - w * .4, y + 1), (x + w * .4, y)])


@mark(60, 40)
def gate(q):
    """Join Avenue's arch, north of the desert."""
    q.oval(0, -10, 20, 20, (150, 190, 214), True, 180, 360); q.oval(0, -10, 13, 13, (226, 206, 158), True, 180, 360)
    for x in (-17, 17): q.fill([(x - 4, 0), (x + 4, 0), (x + 4, -11), (x - 4, -11)], PALE)


@mark(66, 52)
def chasm(q):
    """The Giant Chasm: a crater fallen star, a cave mouth in its wall."""
    q.oval(0, -18, 29, 17, (160, 112, 84)); q.oval(0, -21, 22, 11, (98, 122, 76)); q.fill([(-7, -2), (7, -2), (5, -12), (-5, -12)], DARK)
    for x in (-20, -13, 13, 20): q.line([(x, -6), (x * .9, -13)])


@mark(70, 46)
def gorge(q):
    """Victory Road: a maze of cliffs with water falling through it."""
    for x, y, w in ((-18, -10, 15), (16, -12, 16), (0, -24, 18)): q.fill([(x - w, y + 9), (x + w, y + 9), (x + w * .8, y - 6), (x - w * .8, y - 6)], (194, 144, 106)); q.oval(x, y - 6, w * .8, 4, (150, 170, 100)); q.line([(x - w * .5, y + 7), (x - w * .4, y - 1)])
    q.fill([(-3, 2), (4, 2), (3, -16), (-2, -16)], (130, 188, 204)); q.fill([(-24, -1), (-16, -1), (-17, -8), (-23, -8)], DARK)


@mark(48, 50)
def pagoda(q):
    """The Abundant Shrine: a small red shrine in the woods."""
    q.fill([(-10, 0), (10, 0), (10, -14), (-10, -14)], PALE); q.fill([(-4, 0), (4, 0), (4, -9), (-4, -9)], DARK); q.fill([(-18, -13), (18, -13), (9, -23), (-9, -23)], RED); q.fill([(-8, -23), (8, -23), (8, -29), (-8, -29)], PALE); q.fill([(-14, -28), (14, -28), (0, -39)], RED)


@mark(62, 40)
def turntable(q):
    """Anville's railway: the round engine house, a red engine before it."""
    q.fill([(math.cos(t) * 26, -8 - math.sin(t) * 20) for t in np.linspace(.15, math.pi - .15, 18)] + [(math.cos(t) * 15, -8 - math.sin(t) * 10) for t in np.linspace(math.pi - .15, .15, 18)], (158, 104, 82))
    for t in np.linspace(.4, math.pi - .4, 6): q.line([(math.cos(t) * 25, -8 - math.sin(t) * 19), (math.cos(t) * 15, -8 - math.sin(t) * 10)])
    q.fill([(-7, 2), (7, 2), (7, -8), (-7, -8)], RED); q.oval(0, -8, 7, 4, RED, True, 180, 360); q.fill([(-4, -4), (4, -4), (4, -8), (-4, -8)], GLASS)


@mark(56, 48)
def dreamyard(q):
    """The Dreamyard: the burnt-out walls of an old laboratory."""
    q.fill([(-22, 0), (-22, -20), (-14, -26), (-10, -16), (-2, -24), (4, -12), (12, -22), (20, -14), (20, 0)], (168, 160, 158)); q.fill([(4, 0), (4, -12), (12, -22), (20, -14), (20, 0)], (132, 126, 128), False)
    for x in (-16, -4, 12): q.fill([(x - 3, -4), (x + 3, -4), (x + 3, -11), (x - 3, -11)], DARK)


MARKS = {k: v for k, v in globals().items() if callable(v) and k in ("castelia drawbridge tubeline marvelous village_bridge skyarrow entralink league dragonspiral celestial runway windmills wheel stadium "
         "studios works lighthouse unity ruin gate chasm gorge pagoda turntable dreamyard scrub").split()}
LANDMARKS = [(k, *p(x, y)) for k, x, y in (
    ("league", 618, 124), ("gorge", 690, 142), ("chasm", 880, 190), ("dragonspiral", 228, 152), ("windmills", 346, 170), ("celestial", 98, 262), ("runway", 70, 330), ("turntable", 62, 142), ("cave", 150, 356),
    ("scrub", 448, 456), ("scrub", 470, 528), ("scrub", 584, 462), ("scrub", 632, 486), ("scrub", 574, 520), ("scrub", 420, 520), ("entralink", 518, 372), ("tubeline", 402, 220), ("village_bridge", 607, 220), ("drawbridge", 378, 418), ("marvelous", 679, 418), ("wheel", 566, 410), ("gate", 521, 456), ("ruin", 444, 486), ("stadium", 292, 452),
    ("studios", 262, 498), ("works", 222, 584), ("pagoda", 806, 360), ("dreamyard", 946, 456), ("castelia", 530, 662), ("skyarrow", 680, 580), ("lighthouse", 284, 612), ("unity", 353, 662), ("cave", 830, 446))]
