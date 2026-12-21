"""Kalos, painted in Hisui's style. The coast and rivers are traced from Pokemon X's own Town Map picture (archive a/0/6/9, townmap_bg1: 320 x 210), every
town, dungeon and route stands where that screen's own layout puts it (townmap_lower.bclyt; both read by kanto_handoff/kalos_map_tools/xtownmap.py), and
the mountains, snow, autumn woods and landmarks follow the games' artwork of the region (shapes and places only). p(x, y): X's picture grown four times.
    python dev/builders/painted_map.py kalos "<sources>/maps/kalos_1024.png" [out.png | --wire]
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from painted_maps.orre import mark, INK, WHITE, SHADE, STONE, DARK

KEY = "KALOS"
FILE = "graphics/region_maps/kalos_painted.jpg"
ART = (1024, 672)
ROUTE_PREFIX = "KALOS_ROUTE_"
ML, MT, MR, MB = 44, 40, 62, 36
MIN_BLOB = 40


def p(x, y):
    return x * .8, y * .8


def ring(x, y, w, h, n=16, k=.10):
    cx, cy = p(x, y)
    return [(cx + math.cos(t) * w * (1 + k * math.sin(3 * t + x)), cy + math.sin(t) * h * (1 + k * math.cos(2 * t + y))) for t in np.linspace(0, 2 * math.pi, n, False)]


path = lambda *pts: [p(*q) for q in pts]
MAINLAND = path((640, -300), (628, 0), (612, 28), (598, 62), (570, 76), (560, 94), (572, 108), (592, 118), (597, 142), (580, 150), (560, 154), (540, 168), (515, 174), (492, 178), (478, 192),
                (455, 200), (436, 208), (420, 222), (412, 242), (402, 262), (385, 272), (362, 270), (344, 258), (330, 244), (312, 238), (292, 242), (274, 244), (270, 232), (252, 216), (230, 209), (206, 212),
                (199, 232), (204, 252), (220, 266), (210, 278), (184, 280), (160, 286), (136, 286), (118, 290), (110, 310), (85, 318), (60, 330), (32, 350), (20, 372), (40, 374), (52, 380), (38, 388),
                (36, 402), (50, 420), (66, 438), (80, 448), (100, 452), (114, 460), (118, 476), (136, 490), (152, 492), (164, 480), (172, 464), (192, 458), (204, 452), (200, 474), (204, 500), (220, 528),
                (244, 546), (256, 560), (252, 582), (244, 606), (244, 642), (258, 666), (290, 676), (328, 680), (326, 700), (312, 726), (304, 752), (312, 772), (330, 778), (352, 770), (368, 762), (380, 772),
                (366, 796), (356, 812), (346, 840), (330, 1100), (1700, 1100), (1700, -300))
LANDS = [MAINLAND, ring(148, 250, 19, 13), ring(320, 156, 21, 14), ring(338, 206, 10, 7), ring(372, 226, 9, 6), ring(304, 212, 8, 5), ring(172, 504, 10, 7), ring(222, 566, 8, 6), ring(214, 600, 10, 6)]
SEAS = []

PLACES = [(n, *p(x, y), k) for n, x, y, k in (
    ("Vaniville Town", 848, 720, "town"), ("Aquacorde Town", 848, 628, "town"), ("Santalune City", 788, 476, "city"), ("Lumiose City", 660, 312, "city"), ("Camphrier Town", 524, 484, "town"),
    ("Cyllage City", 224, 480, "city"), ("Ambrette Town", 288, 636, "town"), ("Geosenge Town", 116, 400, "town"), ("Shalour City", 192, 304, "city"), ("Coumarine City", 440, 252, "city"),
    ("Laverre City", 660, 98, "city"), ("Dendemille Town", 876, 252, "town"), ("Anistar City", 1124, 320, "city"), ("Couriway Town", 1192, 384, "town"), ("Snowbelle City", 1084, 468, "city"),
    ("Kiloude City", 960, 776, "city"))]
SPOTS = [(n, *p(x, y), *key) for n, x, y, *key in (
    ("Pok\u00e9mon League", 940, 372), ("Victory Road", 940, 462), ("Parfum Palace", 376, 380), ("Battle Chateau", 420, 456), ("Glittering Cave", 464, 636), ("Frost Cavern", 928, 196),
    ("Reflection Cave", 236, 366), ("Connecting Cave", 284, 484), ("Terminus Cave", 1228, 318), ("Power Plant", 492, 344), ("Lost Hotel", 760, 220), ("Santalune Forest", 860, 540),
    ("Pok\u00e9 Ball Factory", 660, 46), ("Azure Bay", 384, 196), ("Pok\u00e9mon Village", 1032, 636, "POKEMON_VILLAGE"))]

AT = {"VANIVILLE_TOWN": (848, 720), "AQUACORDE_TOWN": (848, 628), "SANTALUNE_CITY": (788, 476), "LUMIOSE_CITY": (660, 312), "CAMPHRIER_TOWN": (524, 484), "CYLLAGE_CITY": (224, 480),
      "AMBRETTE_TOWN": (288, 636), "GEOSENGE_TOWN": (116, 400), "SHALOUR_CITY": (192, 304), "COUMARINE_CITY": (440, 252), "LAVERRE_CITY": (660, 98), "DENDEMILLE_TOWN": (876, 252),
      "ANISTAR_CITY": (1124, 320), "COURIWAY_TOWN": (1192, 384), "SNOWBELLE_CITY": (1084, 468), "KILOUDE_CITY": (960, 776), "KALOS_POKEMON_LEAGUE": (940, 368), "KALOS_LEAGUE_GATE": (940, 414),
      "VICTORY_ROAD_KALOS": (940, 460), "PARFUM_PALACE": (376, 376), "BATTLE_CHATEAU": (412, 446), "GLITTERING_CAVE": (464, 632), "FROST_CAVERN": (928, 192), "REFLECTION_CAVE": (138, 344),
      "CONNECTING_CAVE": (284, 480), "TERMINUS_CAVE": (1228, 316), "KALOS_POWER_PLANT": (492, 340), "LOST_HOTEL": (760, 216), "SANTALUNE_FOREST": (848, 540), "POKEBALL_FACTORY": (660, 46),
      "AZURE_BAY": (384, 200), "SEA_SPIRITS_DEN": (320, 152), "POKEMON_VILLAGE": (1032, 632), "UNKNOWN_DUNGEON": (1066, 652), "GEOSENGE_FLARE_HQ": (86, 376)}
ROUTE = {1: (848, 672), 2: (848, 582), 3: (812, 508), 4: (736, 408), 5: (580, 416), 6: (444, 424), 7: (400, 482), 8: (256, 564), 9: (376, 636), 10: (168, 440), 11: (128, 369), 12: (312, 276), 13: (536, 280),
         14: (660, 192), 15: (772, 172), 16: (784, 280), 17: (1000, 284), 18: (1160, 352), 19: (1140, 428), 20: (1060, 556), 21: (1008, 464), 22: (868, 468)}
POINTS = {k: p(*v) for k, v in AT.items()} | {f"KALOS_ROUTE_{k}": p(*v) for k, v in ROUTE.items()}
_PARTS = ("LUMIOSE_SOUTH_WEST LUMIOSE_NORTH LUMIOSE_NORTH_EAST LUMIOSE_PLAZAS LUMIOSE_PLAZAS_SOUTH LUMIOSE_CENTRICO LYSANDRE_LABS XEROSIC_HIDEOUT "
          "LUMIOSE_GATE_SOUTH LUMIOSE_GATE_WEST LUMIOSE_GATE_R13 LUMIOSE_GATE_R14 LUMIOSE_GATE_R16 HYPERSPACE_LUMIOSE HYPERSPACE_LUMIOSE_CITY HYPERSPACE_LUMIOSE_SOUTH_WEST "
          "HYPERSPACE_LUMIOSE_NORTH HYPERSPACE_LUMIOSE_NORTH_EAST HYPERSPACE_LUMIOSE_PLAZAS HYPERSPACE_LUMIOSE_PLAZAS_SOUTH HYPERSPACE_LUMIOSE_CENTRICO").split()
SAME = {k: "LUMIOSE_CITY" for k in _PARTS} | {f"WILD_ZONE_{i}": "LUMIOSE_CITY" for i in range(1, 21)} | {   # (a part of a place, a gate: where the map shows you)
    "AMBRETTE_GATE": "KALOS_ROUTE_9", "DENDEMILLE_GATE_WEST": "DENDEMILLE_TOWN", "DENDEMILLE_GATE_EAST": "DENDEMILLE_TOWN", "ANISTAR_GATE_WEST": "ANISTAR_CITY",
    "TERMINUS_DEPTHS": "TERMINUS_CAVE", "FRIEND_SAFARI": "KILOUDE_CITY"}
ROUTE_AT = {k: p(*v) for k, v in ROUTE.items()}   # (the roaming bird's: src/world/roamers.py)

ROUTES = [
    path((848, 720), (850, 672), (848, 628)), path((848, 628), (846, 582), (848, 540)), path((848, 540), (814, 510), (788, 476)), path((788, 476), (736, 408), (690, 342)), path((632, 342), (580, 416), (524, 484)),
    path((524, 484), (444, 424), (376, 380)), path((524, 484), (462, 486), (400, 482), (340, 480), (284, 482), (224, 480)), path((236, 500), (264, 560), (288, 636)), path((288, 636), (376, 640), (464, 636)),
    path((224, 480), (168, 440), (116, 400)), path((116, 400), (124, 378), (140, 352), (192, 304)), path((192, 304), (250, 288), (312, 278), (380, 284), (440, 252)), path((440, 252), (500, 268), (536, 280), (606, 296)),
    path((660, 250), (662, 192), (660, 98)), path((660, 98), (660, 46)), path((660, 98), (720, 134), (772, 172), (876, 252)), path((772, 172), (760, 216)), path((716, 296), (784, 280), (876, 252)),
    path((876, 252), (906, 222), (928, 196)), path((876, 252), (940, 270), (1000, 284), (1060, 300), (1124, 320)), path((1124, 320), (1160, 352), (1192, 384)), path((1160, 352), (1228, 318)),
    path((1192, 384), (1140, 428), (1084, 468)), path((1084, 468), (1068, 520), (1056, 560), (1032, 632)), path((1084, 468), (1008, 466), (940, 460)), path((940, 460), (940, 368)), path((940, 460), (868, 468), (788, 476))]
SEA_ROUTES = [path((428, 226), (384, 200), (340, 166))]
RIVERS = [
    path((204, 452), (228, 440), (286, 420), (330, 436), (372, 450), (420, 466), (458, 500), (500, 516), (560, 512), (610, 500), (650, 470), (700, 460), (744, 484), (764, 514), (800, 540), (820, 580), (812, 610), (790, 650), (776, 700), (770, 736)),
    path((590, 508), (606, 540), (604, 578), (574, 600), (560, 632), (566, 668), (606, 704)), path((360, 764), (400, 742), (440, 716), (496, 702), (512, 726), (532, 754), (596, 772)),
    path((398, 264), (430, 306), (490, 312), (560, 300), (610, 282)), path((714, 340), (744, 360), (800, 362), (846, 350)),
    path((716, -40), (740, 20), (784, 76), (816, 136), (832, 176), (900, 210), (1000, 226), (1084, 262), (1128, 284), (1200, 290), (1254, 310), (1262, 350), (1210, 372)),
    path((1176, 400), (1160, 440), (1130, 500), (1092, 560), (1084, 640), (1070, 700), (1040, 744), (980, 738), (930, 716)), path((1086, 640), (1112, 612), (1180, 622), (1290, 584)),
    path((816, 140), (790, 214), (740, 254), (708, 270)), path((1150, -40), (1180, 60), (1210, 150), (1300, 168))]
HILLS = [(*p(x, y), w * .8, h * .8) for x, y, w, h in (
    (290, 386, 190, 90), (340, 352, 90, 50), (400, 556, 190, 90), (330, 590, 100, 60), (440, 600, 60, 40), (346, 716, 50, 50), (680, 560, 90, 70), (560, 380, 70, 60), (560, 790, 300, 120), (720, 760, 200, 150),
    (870, 800, 120, 60), (1090, 770, 200, 150), (1200, 700, 260, 260), (1180, 560, 170, 130), (940, 560, 110, 170), (1240, 460, 120, 120), (860, 60, 220, 130), (1010, 100, 260, 170), (1250, 60, 160, 160),
    (1270, 230, 100, 80), (884, 392, 50, 50), (1280, 380, 60, 100), (940, 680, 90, 60))]
SNOWS = [(*p(x, y), w * .8, h * .8) for x, y, w, h in ((1010, 130, 360, 220), (900, 226, 170, 90), (1010, 270, 210, 110), (1050, 350, 130, 110), (1080, 460, 180, 130), (1050, 410, 110, 120))]
SNOWFIELD = True   # (Route 17 and Snowbelle lie in snow)
AUTUMN = [(*p(x, y), w * .8, h * .8) for x, y, w, h in ((664, 96, 200, 170), (680, 190, 130, 80), (780, 200, 150, 90), (1030, 600, 170, 170), (940, 380, 110, 100))]   # (Laverre, Route 15, the League, Route 20)
SANDS = [(*p(x, y), w * .8, h * .8) for x, y, w, h in ((500, 300, 200, 100), (226, 520, 40, 90))]   # (the Lumiose Badlands, Cyllage's beach)
BARE = [(*p(510, 310), 210, 90)]   # (no pines in the badlands)
FORESTS = [(*p(x, y), w * .8, h * .8) for x, y, w, h in ((90, 350, 130, 80), (60, 400, 70, 80), (840, 545, 150, 70), (740, 560, 90, 80), (720, 440, 60, 60), (640, 440, 110, 70), (850, 320, 90, 80), (590, 640, 130, 90),
           (1030, 620, 150, 150), (664, 100, 180, 150), (690, 190, 120, 70), (780, 200, 120, 60), (940, 330, 110, 60), (890, 640, 60, 120), (510, 220, 90, 40), (230, 240, 60, 40), (460, 540, 70, 40), (1180, 240, 100, 40))]
BIG_PEAKS = [(p(1040, 212), [(-104, -24, 128), (112, -16, 120), (0, 0, 190)])]   # (the snowy mountain over Frost Cavern)
PEAK_BEHIND = True
CAP_NEAR = [(p(1040, 180), 330)]
CLOUDS = [(150, 56, 380), (120, 1190, 330), (24, 700, 150), (1660, 24, 330), (1860, 1000, 330), (60, -90, 380), (1800, -60, 320)]
TOWN_STYLE = {"Lumiose City": "none", "Coumarine City": "house", "Anistar City": "house", "Laverre City": "trad", "Geosenge Town": "trad"}
SHIFT = {"Lumiose City": (0, 62), "Shalour City": (45, 0)}
EXTRA_LABELS = []
NAME_SIZE = .84
CLEAR = True   # (the game keeps its names off the landmarks)


def rules(a, r, g, b, xx, yy):
    no = np.zeros(r.shape, bool)
    return ~no, no, no   # (all sea: the land is LANDS)


# ---- the landmarks, each after the games' own building ----
GLASS, BLUE, RED, GOLD, BRICK, PINK = (156, 194, 206), (92, 118, 170), (196, 88, 74), (222, 188, 92), (196, 140, 108), (222, 142, 180)
PALE, WOOD, GREY = (228, 220, 206), (172, 126, 86), (166, 166, 168)


@mark(210, 190)
def lumiose(q):
    """Lumiose City: a wheel of white blocks round its avenues, Prism Tower on the hub."""
    e = lambda t, r: (math.cos(t) * r * 88, -52 + math.sin(t) * r * 50)
    full = np.linspace(0, 2 * math.pi, 49)
    q.fill([e(t, 1.08) for t in full], (214, 200, 164)); q.fill([e(t, .62) for t in full], (206, 194, 160), False)
    for r0, r1, n, h in ((.78, 1.0, 15, 17), (.36, .6, 10, 15)):
        for i in sorted(range(n), key=lambda i: math.sin((i + .5) / n * 2 * math.pi)):
            a, b = (i + .12) / n * 2 * math.pi, (i + .88) / n * 2 * math.pi
            top = [(x, y - h) for x, y in [e(t, r1) for t in np.linspace(a, b, 5)] + [e(t, r0) for t in np.linspace(b, a, 5)]]
            foot = [e(t, r1) for t in np.linspace(a, b, 5)]
            if math.sin((a + b) / 2) > -.2: q.fill(foot + [(x, y - h) for x, y in foot[::-1]], (206, 198, 186)); q.line([(x, y - h * .45) for x, y in foot], (110, 130, 150), 255)
            else: q.fill([e(t, r0) for t in np.linspace(a, b, 5)] + [(x, y - h) for x, y in [e(t, r0) for t in np.linspace(b, a, 5)]], (206, 198, 186))
            q.fill(top, (126, 150, 184) if i % 3 else (238, 234, 224))
    # (Prism Tower: four legs, a waist, a spire)
    q.fill([(-17, -46), (-10, -46), (-5, -66), (5, -66), (10, -46), (17, -46), (7, -84), (4, -118), (-4, -118), (-7, -84)], (236, 232, 222)); q.fill([(5, -66), (10, -46), (17, -46), (7, -84), (4, -118), (0, -118), (2, -80)], (184, 194, 208), False)
    q.fill([(-9, -80), (9, -80), (8, -86), (-8, -86)], GOLD); q.fill([(-4, -118), (4, -118), (0, -140)], GLASS); q.line([(-5, -96), (5, -96)]); q.line([(-5, -106), (5, -106)])


@mark(80, 104)
def mastery(q):
    """Shalour's Tower of Mastery: a white abbey with red roofs heaped up to a spire, on its own rock in the sea."""
    q.fill([(-30, 0), (30, 0), (25, -16), (-25, -16)], (176, 166, 146)); q.fill([(-23, -15), (23, -15), (20, -34), (-20, -34)], PALE)
    for x, b, h in ((-17, -30, 18), (17, -30, 18), (-9, -34, 26), (9, -34, 26)): q.fill([(x - 5, b), (x + 5, b), (x + 5, b - h), (x - 5, b - h)], PALE); q.fill([(x - 7, b - h), (x + 7, b - h), (x, b - h - 13)], RED)
    q.fill([(-7, -34), (7, -34), (6, -70), (-6, -70)], WHITE); q.fill([(2, -34), (7, -34), (6, -70), (2, -70)], SHADE, False); q.fill([(-8, -70), (8, -70), (0, -94)], BLUE)
    for y in (-46, -58): q.line([(-6, y), (6, y)])
    q.fill([(-4, -15), (4, -15), (3, -25), (-3, -25)], DARK)


@mark(104, 70)
def palace(q):
    """Parfum Palace: a long gilded front with a tall blue roof, its garden and pools before it."""
    q.fill([(-46, 0), (46, 0), (38, -14), (-38, -14)], (136, 168, 92)); q.fill([(-9, -1), (9, -1), (7, -13), (-7, -13)], (146, 196, 206))
    for x in (-28, 28): q.fill([(x - 9, -3), (x + 9, -3), (x + 7, -11), (x - 7, -11)], (168, 190, 108)); q.oval(x, -7, 3, 2, PINK)
    q.fill([(-40, -14), (40, -14), (40, -32), (-40, -32)], (232, 216, 176))
    for x in range(-34, 35, 8): q.line([(x, -17), (x, -28)], (120, 130, 150), 255, 2)
    q.fill([(-42, -32), (42, -32), (36, -43), (-36, -43)], BLUE)
    q.fill([(-10, -14), (10, -14), (10, -42), (-10, -42)], (240, 226, 190)); q.fill([(-12, -42), (12, -42), (7, -58), (-7, -58)], BLUE); q.fill([(-4, -14), (4, -14), (4, -25), (-4, -25)], GOLD); q.line([(0, -58), (0, -66)], GOLD, 255, 2)


@mark(54, 60)
def chateau(q):
    """The Battle Chateau: a blue-roofed manor with round towers, by its lake."""
    q.fill([(-16, 0), (16, 0), (16, -18), (-16, -18)], PALE); q.fill([(-18, -18), (18, -18), (10, -32), (-10, -32)], BLUE)
    for x in (-18, 18): q.fill([(x - 5, 0), (x + 5, 0), (x + 5, -26), (x - 5, -26)], PALE); q.fill([(x - 7, -26), (x + 7, -26), (x, -44)], BLUE)
    q.fill([(-4, 0), (4, 0), (4, -10), (-4, -10)], WOOD)


@mark(56, 58)
def keep(q):
    """Shabboneau Castle by Camphrier: an old grey keep with its moat."""
    q.oval(0, -3, 25, 7, (136, 184, 186)); q.fill([(-17, -4), (17, -4), (17, -24), (-17, -24)], GREY)
    for x in (-16, 16): q.fill([(x - 6, -3), (x + 6, -3), (x + 6, -32), (x - 6, -32)], (182, 180, 176)); q.fill([(x - 8, -32), (x + 8, -32), (x, -46)], (112, 116, 136))
    for x in (-7, 0, 7): q.fill([(x - 2, -24), (x + 2, -24), (x + 2, -28), (x - 2, -28)], GREY)
    q.fill([(-5, -4), (5, -4), (4, -15), (-4, -15)], DARK)


@mark(46, 60)
def windmill(q):
    """Dendemille's windmill."""
    q.fill([(-10, 0), (10, 0), (6, -30), (-6, -30)], (234, 226, 210)); q.fill([(2, 0), (10, 0), (6, -30), (2, -30)], SHADE, False); q.fill([(-8, -30), (8, -30), (0, -41)], (124, 98, 82)); q.fill([(-3, 0), (3, 0), (3, -9), (-3, -9)], WOOD)
    for k in range(4):
        t = math.radians(28 + 90 * k); c, s = math.cos(t), math.sin(t); q.fill([(c * 3 - s, -31 + s * 3 + c), (c * 21 - s * 4, -31 + s * 21 + c * 4), (c * 21 + s * 4, -31 + s * 21 - c * 4)], PALE)


@mark(70, 78)
def treehouse(q):
    """Laverre's Gym: a great hollow tree with a house in its crown."""
    q.fill([(-16, 0), (-7, -9), (-8, -34), (8, -34), (7, -9), (16, 0), (5, -4), (-5, -4)], (142, 102, 74)); q.fill([(-4, -5), (4, -5), (3, -15), (-3, -15)], DARK)
    for x, y, r, c in ((-17, -40, 14, (196, 120, 62)), (17, -40, 14, (184, 104, 60)), (0, -50, 19, (222, 154, 76))): q.oval(x, y, r, r * .8, c)
    q.fill([(-8, -40), (8, -40), (8, -52), (-8, -52)], (240, 214, 206)); q.fill([(-11, -51), (11, -51), (0, -63)], PINK); q.fill([(-3, -42), (3, -42), (3, -48), (-3, -48)], GOLD)


@mark(62, 58)
def factory(q):
    """The Poke Ball Factory: grey halls with a great Poke Ball on the roof."""
    q.fill([(-26, 0), (26, 0), (26, -16), (-26, -16)], (202, 200, 196)); q.fill([(-26, -16), (26, -16), (20, -22), (-20, -22)], (134, 146, 164)); q.fill([(-6, 0), (6, 0), (6, -10), (-6, -10)], (112, 128, 150))
    for x in (-18, 18): q.fill([(x - 4, -20), (x + 4, -20), (x + 3, -36), (x - 3, -36)], (178, 176, 176))
    q.oval(0, -33, 14, 13, WHITE); q.oval(0, -33, 14, 13, RED, True, 180, 360); q.line([(-14, -33), (14, -33)], INK, 255, 3); q.oval(0, -33, 4, 4, WHITE)


@mark(84, 58)
def plant(q):
    """The Power Plant in the badlands: sun panels like flowers, and white wind wheels."""
    q.fill([(-18, 0), (18, 0), (18, -11), (-18, -11)], (190, 184, 176)); q.oval(0, -12, 13, 8, (140, 158, 178), True, 180, 360)
    for x, h in ((-30, 34), (28, 40)):
        q.line([(x, 0), (x, -h)], (236, 234, 226), 255, 3); q.line([(x - 1.6, 0), (x - 1.6, -h)])
        for k in range(3): t = math.radians(-90 + 120 * k + x); q.line([(x, -h), (x + math.cos(t) * 13, -h + math.sin(t) * 13)], WHITE, 255, 3); q.line([(x, -h), (x + math.cos(t) * 13, -h + math.sin(t) * 13)], INK, 150)
    for x in (-13, 13): q.line([(x, -10), (x, -22)]); q.oval(x, -25, 8, 5, (88, 108, 152)); q.line([(x - 8, -25), (x + 8, -25)], (200, 210, 224), 255)


@mark(66, 36)
def menhirs(q):
    """The standing stones round Geosenge and along Route 10."""
    for x, y, h in ((-22, -12, 11), (-9, -16, 13), (8, -16, 12), (22, -11, 12), (-15, -2, 14), (2, 0, 16), (18, -1, 13)): q.fill([(x - 4, y), (x + 4, y), (x + 2.6, y - h), (x - 1, y - h - 2), (x - 3, y - h + 2)], (176, 172, 160)); q.line([(x + 1.6, y - 1), (x + 1, y - h + 2)])


@mark(56, 66)
def sundial(q):
    """Anistar's sundial: a tall pink crystal on its round terrace over the water."""
    q.oval(0, -5, 22, 7, (198, 184, 170)); q.oval(0, -7, 14, 4, (222, 208, 190))
    for x, h, w in ((-9, 26, 5), (9, 28, 5), (-4, 42, 6), (5, 50, 6)): q.fill([(x - w, -7), (x + w * .8, -7), (x + w, -h * .6), (x, -h - 6), (x - w * 1.1, -h * .65)], PINK); q.fill([(x, -7), (x + w * .8, -7), (x + w, -h * .6), (x, -h - 6)], (186, 104, 156), False)


@mark(76, 62)
def falls(q):
    """Couriway: the train's red viaduct over the waterfalls."""
    q.fill([(-34, 0), (34, 0), (30, -26), (-30, -26)], (168, 150, 124))
    for x, w in ((-18, 7), (0, 9), (19, 7)): q.fill([(x - w, -1), (x + w, -1), (x + w * .8, -26), (x - w * .8, -26)], (170, 214, 222)); q.line([(x - 2, -23), (x - 2, -4)], WHITE, 255, 2); q.line([(x + 3, -22), (x + 3, -6)], WHITE, 255)
    q.fill([(-36, -38), (36, -38), (36, -44), (-36, -44)], RED)
    for x in range(-30, 31, 12): q.fill([(x - 1.6, -26), (x + 1.6, -26), (x + 1.6, -38), (x - 1.6, -38)], RED)
    q.line([(-34, -46), (34, -46)], INK, 255, 2)


@mark(110, 116)
def league(q):
    """The Kalos League: a cathedral of a castle, white and red, gold at its peaks, on its own height."""
    q.fill([(-50, 0), (50, 0), (38, -20), (-38, -20)], (190, 150, 108)); q.fill([(-6, 0), (6, 0), (4, -20), (-4, -20)], PALE)
    q.fill([(-32, -19), (32, -19), (32, -42), (-32, -42)], (236, 226, 210))
    for x, h in ((-30, 44), (30, 44), (-17, 58), (17, 58)): q.fill([(x - 6, -19), (x + 6, -19), (x + 5, -19 - h), (x - 5, -19 - h)], (240, 232, 218)); q.fill([(x - 8, -19 - h), (x + 8, -19 - h), (x, -36 - h)], RED); q.line([(x, -26), (x, -10 - h)], (130, 140, 160), 255, 2)
    q.fill([(-10, -19), (10, -19), (8, -80), (-8, -80)], WHITE); q.fill([(2, -19), (10, -19), (8, -80), (2, -80)], SHADE, False); q.fill([(-11, -80), (11, -80), (0, -106)], GOLD); q.oval(0, -58, 6, 6, GLASS); q.fill([(-6, -19), (6, -19), (5, -33), (-5, -33)], DARK)


@mark(56, 44)
def aquarium(q):
    """Ambrette's aquarium: its round blue pool on a pale hall."""
    q.fill([(-22, 0), (22, 0), (20, -18), (-20, -18)], PALE); q.oval(0, -19, 20, 8, (226, 222, 212)); q.oval(0, -20, 14, 5, (92, 168, 206)); q.fill([(-5, 0), (5, 0), (5, -9), (-5, -9)], BLUE)
    q.fill([(-3, -20), (4, -27), (9, -24), (4, -21), (8, -17)], (150, 190, 222))


@mark(50, 40)
def fountain(q):
    """Santalune's fountain, the stone Roselia on it."""
    q.oval(0, -6, 21, 8, STONE); q.oval(0, -8, 17, 5, (142, 198, 208)); q.fill([(-3, -8), (3, -8), (2, -20), (-2, -20)], STONE); q.oval(0, -24, 5, 5, (188, 186, 176))
    for x in (-8, 8): q.oval(x, -22, 3.4, 3.4, RED if x < 0 else BLUE); q.line([(x * .4, -18), (x, -21)])


@mark(64, 60)
def hotel(q):
    """The Lost Hotel: a broken block, windows gone."""
    q.fill([(-22, 0), (-22, -30), (-12, -34), (-6, -28), (2, -38), (10, -30), (20, -26), (20, 0)], (170, 160, 150)); q.fill([(10, 0), (10, -30), (20, -26), (20, 0)], (134, 126, 122), False)
    for x in (-16, -7, 2): 
        for y in (-8, -18): q.fill([(x - 2.6, y), (x + 2.6, y), (x + 2.6, y - 6), (x - 2.6, y - 6)], DARK)


@mark(58, 34)
def glade(q):
    """The Pokemon Village: a hollow of flowers and little huts of leaves, deep in the woods."""
    q.oval(0, -9, 26, 10, (186, 206, 112))
    for x, y in ((-12, -8), (10, -6)): q.oval(x, y, 7, 8, (120, 154, 82), True, 180, 360); q.fill([(x - 2, y), (x + 2, y), (x + 2, y - 4), (x - 2, y - 4)], DARK)
    for x, y, c in ((-2, -13, PINK), (4, -14, GOLD), (-18, -5, GOLD), (18, -10, PINK), (0, -4, WHITE)): q.oval(x, y, 2, 2, c)


@mark(74, 50)
def crystals(q):
    """Glittering Cave: a cave mouth in the cliff, crystals shining round it."""
    q.fill([(-30, 0), (-24, -20), (-8, -32), (12, -28), (26, -14), (30, 0)], (176, 148, 116)); q.fill([(-9, 0), (9, 0), (7, -13), (0, -17), (-7, -13)], DARK)
    for x, y, h, c in ((-17, -3, 14, (134, 196, 214)), (17, -2, 13, (150, 172, 222)), (-13, -20, 9, (190, 170, 220)), (12, -19, 9, (134, 196, 214))): q.fill([(x - 3, y), (x + 3, y), (x + 3, y - h * .6), (x, y - h), (x - 3, y - h * .6)], c)


@mark(72, 50)
def icecave(q):
    """Frost Cavern: an icy mouth at the mountain's foot."""
    q.fill([(-30, 0), (-22, -22), (-4, -34), (14, -28), (28, -10), (30, 0)], (222, 230, 236)); q.fill([(8, 0), (6, -31), (14, -28), (28, -10), (30, 0)], (176, 194, 212), False); q.fill([(-9, 0), (9, 0), (7, -14), (0, -18), (-7, -14)], (74, 92, 116))
    for x in (-6, -1, 5): q.fill([(x - 2, -14), (x + 2, -14), (x, -7)], WHITE)


@mark(60, 46)
def maison(q):
    """Kiloude's Battle Maison."""
    q.fill([(-24, 0), (24, 0), (24, -18), (-24, -18)], (238, 222, 172)); q.fill([(-26, -18), (26, -18), (18, -28), (-18, -28)], (118, 104, 144)); q.fill([(-8, 0), (8, 0), (8, -24), (-8, -24)], (246, 234, 194)); q.fill([(-10, -24), (10, -24), (0, -36)], GOLD); q.fill([(-3, 0), (3, 0), (3, -10), (-3, -10)], WOOD)
    for x in (-18, 18): q.line([(x, -4), (x, -14)], (120, 130, 150), 255, 3)


@mark(46, 40)
def den(q):
    """The Sea Spirit's Den: a rock in the bay with a cave at the water."""
    q.fill([(-20, 0), (-14, -16), (-3, -27), (9, -20), (18, -6), (20, 0)], (160, 154, 140)); q.fill([(4, 0), (2, -24), (9, -20), (18, -6), (20, 0)], (124, 120, 112), False); q.fill([(-7, 0), (6, 0), (4, -10), (-5, -10)], DARK)


@mark(60, 52)
def harbour(q):
    """Coumarine's hillside: the monorail running up past the greenhouse Gym."""
    q.fill([(-22, 0), (4, 0), (4, -10), (-22, -10)], PALE); q.oval(-9, -10, 13, 12, (150, 194, 160), True, 180, 360); q.line([(-9, -10), (-9, -22)]); q.line([(-16, -10), (-13, -19)]); q.line([(-2, -10), (-5, -19)])
    q.line([(-4, -4), (26, -34)], (120, 124, 136), 255, 4); q.fill([(8, -17), (17, -26), (20, -22), (11, -13)], RED)
    for x, y in ((8, -14), (20, -27)): q.line([(x, y), (x, y + 12)], INK, 255, 2)


@mark(96, 56)
def grove(q):
    """Santalune Forest: tall trees close together, the path running in under them."""
    for x, y, h in ((-30, -12, 24), (-14, -16, 27), (4, -17, 28), (22, -13, 25), (-36, 0, 25), (-20, 1, 28), (20, 1, 28), (36, 0, 24)):
        q.fill([(x - 2, y), (x + 2, y), (x + 2, y - 8), (x - 2, y - 8)], WOOD); q.oval(x, y - h * .62, 10, h * .42, (104, 142, 80)); q.oval(x - 2.5, y - h * .7, 5, h * .24, (134, 168, 98), False)


MARKS = {k: globals()[k] for k in ("lumiose mastery palace chateau keep windmill treehouse factory plant menhirs sundial falls league aquarium fountain hotel glade crystals icecave maison den harbour grove").split()}
LANDMARKS = [(k, *p(x, y)) for k, x, y in (
    ("lumiose", 660, 350), ("mastery", 148, 254), ("palace", 376, 396), ("chateau", 424, 448), ("keep", 488, 462), ("windmill", 838, 236), ("treehouse", 708, 118), ("factory", 660, 54), ("plant", 492, 352),
    ("menhirs", 72, 414), ("menhirs", 150, 456), ("sundial", 1092, 296), ("falls", 1226, 404), ("league", 940, 390), ("aquarium", 262, 628), ("fountain", 752, 486), ("hotel", 760, 226), ("glade", 1032, 644),
    ("crystals", 464, 646), ("icecave", 928, 204), ("maison", 1000, 780), ("den", 320, 160), ("harbour", 474, 238), ("grove", 848, 556), ("cave", 138, 354), ("cave", 284, 492), ("cave", 1230, 328), ("cave", 940, 474))]
