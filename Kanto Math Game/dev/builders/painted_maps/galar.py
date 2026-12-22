"""Galar, painted in Hisui's style. The mainland is Shield's own Town Map painting (bin/appli/townmap: a tall scroll, made wider here), and every place on it stands
where that screen's layout puts it; the Isle of Armor and the Crown Tundra, which that screen leaves out, are the game's own ground seen from above. All read from the
game file by kanto_handoff/galar_rom_tools (swtownmap.py, galar_town_map.py, which writes the tracing picture). The Isle east of Galar, as the game's own
full map has it; the tundra is Galar's own south, under Postwick, one landmass with it (Jordan 12-21: "not connected by landbridge").
    S: a spot on the Town Map painting at a third of its size; I: on the Isle's ground (its world tiles); T: on the tundra's (world tiles).
    python dev/builders/painted_map.py galar "<sources>/maps/galar_1024.png" [out.png | --wire]
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from painted_maps.orre import mark, INK, WHITE, SHADE, STONE, DARK

KEY = "GALAR"
FILE = "graphics/region_maps/galar_painted.jpg"
ART = (1024, 1040)
ROUTE_PREFIX = "GALAR_ROUTE_"
ML, MT, MR, MB = 40, 40, 36, 20
MIN_BLOB = 40
NAME_SIZE = .8
CLEAR = True

YS, YA = (0, 55, 221, 366, 445, 540, 620, 810, 945, 1073, 1160, 1330, 1480, 1590, 1644), (-12, 14, 78, 134, 166, 212, 254, 342, 404, 462, 502, 572, 632, 682, 706)
S = lambda x, y: (298 + .69 * x, float(np.interp(y, YS, YA)))
I = lambda x, y: (764 + .64 * ((x + 40) * .9394 - 185), 306 + .64 * ((y + 40) * .9394 - 135))
T = lambda x, y: (394 + .3 * (2 * x - 110), 711 + .3 * (2 * y - 210))

PLACES = [(n, *at, k) for n, at, k in (
    ("Postwick", S(326, 1586), "town"), ("Wedgehurst", S(326, 1480), "town"), ("Motostoke", S(304, 1062), "city"), ("Turffield", S(147, 946), "town"), ("Hulbury", S(455, 942), "town"),
    ("Hammerlocke", S(312, 800), "city"), ("Stow-on-Side", S(142, 744), "town"), ("Ballonlea", S(122, 567), "town"), ("Circhester", S(514, 618), "city"), ("Spikemuth", S(566, 806), "town"),
    ("Wyndon", S(311, 366), "city"))]
SPOTS = [(n, *at) for n, at in (
    ("Slumbering Weald", S(140, 1622)), ("Rose Tower", S(410, 90)), ("Wild Area", S(300, 1262)), ("Glimwood Tangle", S(20, 672)),
    ("Isle of Armor", I(330, 345)), ("Master Dojo", I(400, 412)), ("Tower of Waters", I(190, 238)), ("Tower of Darkness", I(510, 255)), ("Honeycalm Island", I(280, 160)),
    ("Freezington", T(130, 330)), ("Crown Shrine", T(248, 118)), ("Max Lair", T(110, 226)), ("Dyna Tree", T(255, 560)), ("Giant's Bed", T(230, 412)))]
EXTRA_LABELS = [("Crown Tundra", 470, 880, 40)]

AT = {"POSTWICK": S(326, 1600), "WEDGEHURST": S(326, 1480), "SLUMBERING_WEALD": S(220, 1600), "WEALD_ALTAR": S(186, 1562), "MEETUP_SPOT": S(290, 1330), "WILD_AREA": S(290, 1235), "WILD_AREA_NORTH": S(318, 900),
      "MOTOSTOKE": S(304, 1073), "MOTOSTOKE_OUTSKIRTS": S(398, 1071), "GALAR_MINE": S(108, 1028), "GALAR_MINE_NO_2": S(490, 1024), "TURFFIELD": S(147, 946), "HULBURY": S(455, 942), "HAMMERLOCKE": S(312, 809),
      "STOW_ON_SIDE": S(150, 734), "GLIMWOOD_TANGLE": S(151, 644), "BALLONLEA": S(122, 567), "GALAR_ROUTE_9_TUNNEL": S(468, 809), "OUTER_SPIKEMUTH": S(520, 770), "SPIKEMUTH": S(560, 809),
      "STEAMDRIFT_WAY": S(458, 652), "CIRCHESTER": S(514, 618), "WYNDON": S(311, 366), "ROSE_TOWER": S(311, 221), "GALAR_ROUTE_2_LAKESIDE": S(436, 1420),
      "ISLE_OF_ARMOR": I(363, 385), "ISLE_OF_ARMOR_NORTH": I(350, 250), "ISLE_SEA_WEST": I(90, 300), "ISLE_SEA_NORTH": I(280, 140), "ISLE_SEA_SOUTHWEST": I(110, 500), "ISLE_SEA_SOUTH": I(290, 532), "ISLE_SEA_SOUTHEAST": I(520, 400),
      "CROWN_TUNDRA": T(130, 307), "MAX_LAIR": T(160, 244), "CROWN_TUNDRA_SOUTH": T(240, 392), "CROWN_TUNDRA_EAST": T(453, 330)}
ROUTE = {"1": S(326, 1530), "2": S(376, 1449), "3": S(178, 1071), "4": S(116, 975), "5": S(234, 945), "6": S(182, 776), "7": S(405, 809), "8": S(440, 717), "9": S(568, 660), "10": S(314, 520)}
POINTS = dict(AT) | {f"GALAR_ROUTE_{k}": v for k, v in ROUTE.items()}
ROUTE_AT = {}

s = lambda *q: [S(*v) for v in q]
i = lambda *q: [I(*v) for v in q]
t = lambda *q: [T(*v) for v in q]
ROUTES = [
    s((326, 1590), (326, 1541), (326, 1480)), s((326, 1480), (330, 1455), (376, 1449), (420, 1446), (436, 1420)), s((326, 1590), (260, 1604), (220, 1600), (186, 1562)),
    s((326, 1480), (300, 1430), (300, 1380), (290, 1330)), s((290, 1330), (290, 1235), (304, 1160), (304, 1073)),
    s((304, 1073), (240, 1071), (178, 1071), (108, 1064), (108, 1028)), s((108, 1028), (112, 980), (128, 958), (147, 946)), s((147, 946), (234, 945), (318, 945), (400, 945), (455, 942)),
    s((455, 942), (462, 985), (490, 1024), (450, 1064), (398, 1071)), s((398, 1071), (304, 1073)), s((398, 1071), (374, 1010), (330, 960), (318, 900), (312, 809)),
    s((312, 809), (240, 809), (186, 800), (180, 770), (150, 734)), s((150, 734), (152, 690), (151, 644), (140, 600), (122, 567)), s((312, 809), (405, 809), (468, 809), (520, 806), (560, 809)),
    s((420, 809), (424, 750), (440, 717), (458, 652)), s((458, 652), (470, 626), (514, 618)), s((514, 618), (556, 620), (568, 660), (562, 706), (534, 744), (520, 806)),
    s((312, 560), (340, 538), (352, 510), (312, 466), (311, 366)), s((311, 366), (311, 290), (311, 221)),
    i((309, 452), (345, 420), (363, 385), (350, 320), (350, 250)), i((350, 250), (420, 235), (470, 232)), i((350, 250), (300, 262), (262, 250), (226, 230)),
    t((78, 268), (120, 262), (160, 252)), t((120, 262), (130, 307), (170, 350), (240, 392)), t((130, 307), (190, 290), (230, 230), (256, 180), (248, 146)), t((240, 392), (300, 420), (300, 480), (262, 528)),
    t((240, 392), (330, 366), (400, 350), (453, 330))]
SEA_ROUTES = []
RIVERS = [s((200, 1128), (260, 1126), (380, 1126), (440, 1124), (490, 1108), (575, 1100)), s((-30, 330), (100, 328), (240, 326), (380, 326), (520, 330), (640, 332)),
          s((206, 1128), (200, 1010), (222, 900), (206, 852), (150, 836)), s((560, 1404), (500, 1412), (400, 1420), (398, 1500), (320, 1522), (306, 1600), (300, 1650))]
LANDS = [[(704, 306), (730, 306), (730, 334), (704, 334)], s((92, 700), (180, 700), (180, 775), (92, 775))]
SEAS = [[(648, 353), (712, 351), (716, 367), (650, 366)], s((365, 1378), (392, 1370), (420, 1390), (424, 1412), (384, 1416)), s((212, 1200), (246, 1195), (240, 1230), (244, 1285), (208, 1285)), s((330, 1192), (372, 1190), (374, 1250), (386, 1320), (352, 1300), (348, 1215)), s((496, 700), (560, 716), (556, 740), (520, 760), (486, 744))]
HILLS = [(*at, w, h) for at, w, h in (
    (S(150, 420), 70, 60), (S(530, 490), 90, 50), (S(310, 640), 90, 50), (S(70, 640), 60, 40), (S(210, 740), 34, 30), (S(255, 700), 40, 30), (S(80, 1010), 40, 30), (S(465, 1030), 60, 60), (S(60, 140), 90, 30), 
    (S(150, 1420), 70, 60), (S(500, 1540), 90, 50), (S(440, 1300), 70, 50), (S(140, 1130), 50, 34), (S(20, 260), 60, 40),
    (T(300, 200), 110, 60), (T(120, 160), 70, 50), (T(300, 280), 100, 50), (T(410, 330), 40, 60), (T(100, 460), 60, 26), (I(490, 170), 70, 60))]
SNOWS = []
SNOWFIELD = True
SANDS = [(*at, w, h) for at, w, h in ((S(140, 740), 110, 84), (S(130, 1050), 90, 34), (S(450, 705), 60, 34), (I(490, 170), 60, 50))]
BARE = [(*S(140, 740), 100, 70), (*I(490, 170), 80, 70), (*S(300, 230), 200, 130), (*S(300, 1240), 130, 90)]
FORESTS = [(*at, w, h) for at, w, h in ((S(150, 1560), 110, 70), (S(110, 560), 130, 90), (S(110, 640), 120, 40), (S(180, 1590), 120, 60), (I(330, 270), 60, 44), (S(560, 1590), 90, 50), (T(230, 410), 90, 20), (T(320, 470), 40, 40), (T(170, 520), 40, 50))]
BIG_PEAKS = [(T(255, 215), [(-34, -8, 66), (36, -4, 62), (0, 6, 92)])]
PEAK_BEHIND = True
CAP_NEAR = [(S(480, 440), 330), (S(150, 420), 120), (T(200, 150), 300)]
CLOUDS = [(150, 120, 400), (1720, 110, 380), (60, 560, 240), (1880, 420, 160), (1600, 1300, 380), (1900, 1130, 200), (220, 1450, 300), (1640, -160, 360), (260, -90, 280)]
TOWN_STYLE = {"Wyndon": "none", "Hammerlocke": "none", "Spikemuth": "none", "Stow-on-Side": "none", "Motostoke": "none", "Ballonlea": "none", "Hulbury": "none"}
SHIFT = {"Turffield": (60, 0)}


def rules(arr, r, g, b, xx, yy):
    """The tracing picture's flat colours."""
    near = lambda c: np.abs(r - c[0]) + np.abs(g - c[1]) + np.abs(b - c[2]) < 30
    return near((40, 90, 140)), np.zeros(r.shape, bool), near((226, 232, 236))


# ---- the landmarks, each after the one drawn on Shield's own Town Map ----
GLASS, BLUE, RED, GOLD, PINK, GREEN = (150, 194, 208), (92, 122, 176), (190, 92, 76), (218, 184, 96), (214, 100, 136), (116, 148, 84)
PALE, WOOD, GREY, BRICK, SLATE, TEAL, PLUM = (232, 224, 208), (172, 126, 86), (164, 164, 170), (186, 112, 88), (104, 104, 124), (96, 200, 186), (150, 112, 164)


def box(q, x, y, w, h, col, roof=None, rh=8):
    q.fill([(x - w, y), (x + w, y), (x + w, y - h), (x - w, y - h)], col)
    if roof: q.fill([(x - w - 2, y - h), (x + w + 2, y - h), (x, y - h - rh)], roof)


def arena(q, x, y, w, col, legs):
    """A Gym's stadium: a ribbed bowl leaning out, its roof ring held by slanting masts."""
    q.fill([(x - w, y - 3), (x - w * .8, y), (x + w * .8, y), (x + w, y - 3), (x + w * 1.08, y - 14), (x - w * 1.08, y - 14)], col)
    q.oval(x, y - 14, w * 1.08, 5, tuple(int(v * .8) for v in col)); q.oval(x, y - 13.4, w * .74, 2.8, (150, 170, 104))
    for k in (-.8, -.3, .3, .8): q.line([(x + k * w, y), (x + k * w * 1.16, y - 21)], legs, 255, 3)
    q.line([(x - w * .95, y - 6), (x + w * .95, y - 6)], tuple(int(v * .72) for v in col), 255)


@mark(150, 150, 1.45)
def wyndon(q):
    """Wyndon: the clock tower's hall, the great wheel, the Station and the rose stadium by the river, blocks behind."""
    for x, h, c in ((-66, 50, BLUE), (-56, 64, GREY), (-46, 46, SLATE), (66, 52, BLUE), (56, 66, GREY), (46, 48, SLATE)):
        q.fill([(x - 5, -34), (x + 5, -34), (x + 5, -34 - h), (x - 5, -34 - h)], c)
        for y in range(8, h - 4, 9): q.line([(x - 3, -34 - y), (x + 3, -34 - y)], PALE, 255)
    q.oval(-22, -56, 19, 19, PALE, True); q.oval(-22, -56, 15.5, 15.5, (176, 186, 120), False)
    for k in range(8):
        a = math.radians(45 * k); q.line([(-22, -56), (-22 + math.cos(a) * 17, -56 + math.sin(a) * 17)], (120, 120, 130), 255); q.oval(-22 + math.cos(a) * 18, -56 + math.sin(a) * 18, 2.6, 2.6, TEAL)
    q.fill([(-60, -24), (-24, -24), (-24, -42), (-60, -42)], (178, 142, 98)); q.fill([(-62, -42), (-22, -42), (-28, -49), (-56, -49)], (92, 84, 92))
    q.fill([(-47, -42), (-37, -42), (-37, -72), (-47, -72)], (190, 154, 106)); q.fill([(-48, -72), (-36, -72), (-42, -86)], (82, 82, 94)); q.oval(-42, -64, 3.4, 3.4, WHITE)
    for x in range(-57, -25, 6): q.line([(x, -27), (x, -38)], (110, 82, 60), 255)
    q.oval(44, -34, 25, 10, PINK); q.line([(20, -32), (24, -52), (64, -52), (68, -32)], WHITE, 255, 4)
    for x in (28, 38, 50, 60): q.fill([(x - 8, -32), (x + 8, -32), (x + 5, -46), (x, -50), (x - 5, -46)], PINK)
    box(q, 6, -4, 19, 18, BRICK); q.oval(6, -20, 17, 13, GLASS, True, 180, 360); q.line([(6, -33), (6, -20)], WHITE, 255); q.line([(-5, -30), (-5, -20)], WHITE, 255); q.line([(17, -30), (17, -20)], WHITE, 255)
    for x in (-6, 2, 10, 18): q.fill([(x - 2.4, -4), (x + 2.4, -4), (x + 2.4, -13), (x - 2.4, -13)], DARK)


@mark(60, 130, 1.1)
def rosetower(q):
    """Rose Tower: a slim violet spire in a green ribbon, its dome on top like a hat."""
    q.fill([(-17, 0), (17, 0), (8, -92), (-8, -92)], (128, 118, 162)); q.fill([(5, 0), (17, 0), (8, -92), (3, -92)], (100, 92, 136), False)
    for k in range(5): y = -8 - 17 * k; w = 17 - 1.9 * k; q.fill([(-w, y), (w + 2, y - 11), (w + 1, y - 16), (-w, y - 6)], TEAL)
    q.oval(0, -92, 25, 5, (96, 96, 150)); q.oval(0, -93, 21, 21, (74, 82, 136), True, 180, 360); q.oval(-8, -104, 4, 2.4, WHITE, False)
    q.line([(0, -113), (0, -93)], (150, 160, 210), 255); q.fill([(-3, -113), (3, -113), (0, -128)], TEAL); q.oval(0, 0, 7, 9, DARK, True, 180, 360)


@mark(84, 66, 1.25)
def ballonlea(q):
    """Ballonlea: giant glowing mushrooms over the violet stadium and a white cottage."""
    for x, y, h, w, c in ((-26, -14, 40, 14, GLASS), (-10, -20, 38, 11, (120, 186, 216)), (24, -18, 32, 11, GOLD), (34, -8, 22, 9, (150, 220, 190)), (-36, -6, 20, 9, (150, 220, 190))):
        q.fill([(x - 2, y), (x + 2, y), (x + 1.4, y - h), (x - 1.4, y - h)], PALE); q.oval(x, y - h + 2, w, w * .72, c, True, 180, 360); q.line([(x - w * .6, y - h - 2), (x + w * .5, y - h - 3)], WHITE, 255)
    arena(q, 2, -9, 22, PLUM, PINK); box(q, -18, 0, 9, 7, WHITE, PLUM, 6); box(q, -4, 1, 6, 6, WHITE, PLUM, 5)
    for x, c in ((14, PINK), (22, GOLD)): q.fill([(x - 1, 0), (x + 1, 0), (x + 1, -6), (x - 1, -6)], PALE); q.oval(x, -5, 5, 4, c, True, 180, 360)


@mark(70, 62, 1.2)
def stow(q):
    """Stow-on-Side: the stadium in the cliffs, the old carved wall and its ladders below."""
    q.fill([(-34, 0), (-30, -20), (-20, -28), (20, -29), (31, -19), (34, 0)], (200, 164, 98)); arena(q, 0, -26, 20, (190, 144, 80), (132, 96, 62))
    q.fill([(-12, 0), (12, 0), (12, -9), (7, -9), (7, -15), (-7, -15), (-7, -9), (-12, -9)], (176, 138, 84)); q.oval(0, 0, 4, 7, DARK, True, 180, 360)
    for x in (-24, 24): q.line([(x - 2.4, -2), (x - 2.4, -18)], TEAL, 255); q.line([(x + 2.4, -2), (x + 2.4, -18)], TEAL, 255); [q.line([(x - 2.4, y), (x + 2.4, y)], TEAL, 255) for y in (-5, -9, -13)]


@mark(110, 96, 1.35)
def hammerlocke(q):
    """Hammerlocke: a dark castle under the Energy Plant's orb, great arms held out either side."""
    for sx in (-1, 1):
        for y, w in ((-34, 46), (-46, 38)):
            q.fill([(sx * 12, y), (sx * w, y - 7), (sx * w, y - 13), (sx * 12, y - 7)], (124, 124, 138)); q.fill([(sx * w - 4, y - 5), (sx * w + 4, y - 5), (sx * w + 4, y - 16), (sx * w - 4, y - 16)], SLATE)
        box(q, sx * 27, 0, 10, 20, (120, 120, 134)); q.fill([(sx * 27 - 12, -20), (sx * 27 + 12, -20), (sx * 27 + 8, -25), (sx * 27 - 8, -25)], SLATE); q.line([(sx * 27, -5), (sx * 27, -12)], GOLD, 255, 2)
    q.fill([(-17, 0), (17, 0), (14, -44), (-14, -44)], (138, 138, 152)); q.fill([(-18, -44), (18, -44), (8, -58), (-8, -58)], (94, 104, 156)); q.fill([(-3, -58), (3, -58), (2, -66), (-2, -66)], SLATE)
    q.oval(0, -74, 11, 9, (130, 130, 144)); q.oval(0, -74, 5, 5, WHITE); [q.fill([(x - 2, -82), (x + 2, -82), (x * 1.2, -90)], SLATE) for x in (-6, 0, 6)]
    q.oval(0, 0, 7, 14, DARK, True, 180, 360)
    for x in (-9, 0, 9): q.line([(x, -24), (x, -36)], GOLD, 255, 2)


@mark(100, 78, 1.35)
def motostoke(q):
    """Motostoke: red-brick works with smoking chimneys, the clock tower, the long wall and its gate on the Wild Area."""
    for x in (-34, -21): box(q, x, -20, 6, 13, BRICK, (104, 92, 100), 7); q.fill([(x + 2, -38), (x + 5, -38), (x + 5, -46), (x + 2, -46)], SLATE); q.oval(x + 7, -50, 5, 3, WHITE); q.oval(x + 13, -54, 4, 2.6, WHITE)
    q.fill([(-6, -20), (36, -20), (33, -38), (-3, -38)], BRICK); q.fill([(-6, -38), (36, -38), (30, -46), (0, -46)], (104, 92, 100)); q.fill([(8, -20), (22, -20), (22, -34), (8, -34)], GLASS)
    q.fill([(10, -46), (20, -46), (20, -64), (10, -64)], BRICK); q.fill([(9, -64), (21, -64), (15, -76)], (84, 84, 98)); q.oval(15, -56, 3.6, 3.6, WHITE)
    q.fill([(-46, 0), (46, 0), (46, -14), (-46, -14)], (180, 106, 82))
    for x in (-44, -27, -14, 14, 27, 44): q.fill([(x - 2.5, 0), (x + 2.5, 0), (x + 2.5, -19), (x - 2.5, -19)], (150, 84, 68))
    q.fill([(-10, 0), (10, 0), (10, -17), (0, -23), (-10, -17)], BRICK); q.oval(0, 0, 5, 10, DARK, True, 180, 360)


@mark(76, 46, 1.2)
def turffield(q):
    """Turffield: the green stadium between standing stones."""
    arena(q, 0, -7, 20, (160, 154, 74), (84, 116, 60))
    for x in (-30, 30): [q.fill([(x + d - 2.4, 0), (x + d + 2.4, 0), (x + d + 2, -13), (x + d - 2, -13)], GREY) for d in (-4, 4)]; q.fill([(x - 8, -13), (x + 8, -13), (x + 7, -18), (x - 7, -18)], GREY)


@mark(74, 54, 1.25)
def hulbury(q):
    """Hulbury: the blue stadium by the water and its red-ringed lighthouse."""
    arena(q, -10, -2, 20, (116, 152, 206), (70, 100, 164)); q.fill([(18, 0), (32, 0), (29, -30), (21, -30)], WHITE)
    for y in (-6, -18): q.fill([(20, y), (30.6, y), (30, y - 6), (20.6, y - 6)], RED)
    q.fill([(19, -30), (31, -30), (31, -33), (19, -33)], SLATE); q.fill([(21.5, -33), (28.5, -33), (28.5, -40), (21.5, -40)], GOLD); q.fill([(20, -40), (30, -40), (25, -47)], RED)


@mark(80, 54, 1.3)
def circhester(q):
    """Circhester: the stadium in the snow and the steaming Hero's Bath between crenellated halls."""
    arena(q, 0, -26, 20, (170, 160, 150), (110, 102, 98))
    for x in (-26, 26): box(q, x, -3, 11, 14, (214, 200, 158)); [q.fill([(x + d - 2, -17), (x + d + 2, -17), (x + d + 2, -20), (x + d - 2, -20)], SLATE) for d in (-9, -3, 3, 9)]; [q.line([(x + d, -7), (x + d, -13)], (110, 96, 80), 255, 2) for d in (-6, 0, 6)]
    q.fill([(-12, 0), (12, 0), (12, -14), (-12, -14)], GREY); q.fill([(-9, -2.5), (9, -2.5), (9, -11.5), (-9, -11.5)], (110, 182, 204)); [q.line([(x, -9), (x + 2, -13), (x, -17), (x + 2, -21)], WHITE, 255, 2) for x in (-5, 1, 6)]


@mark(60, 42, 1.25)
def spikemuth(q):
    """Spikemuth: a dark row of shuttered shops, neon pink and teal."""
    for x, w, h, c in ((-19, 9, 24, (112, 98, 128)), (0, 10, 21, (98, 90, 114)), (19, 9, 26, (118, 102, 134))):
        q.fill([(x - w, 0), (x + w, 0), (x + w, -h), (x - w, -h)], c); q.fill([(x - w - 1, -h), (x + w + 1, -h), (x + w - 3, -h - 7), (x - w + 3, -h - 7)], (72, 68, 84)); q.fill([(x - w + 2, 0), (x + w - 2, 0), (x + w - 2, -8), (x - w + 2, -8)], PINK if x else TEAL)
        q.fill([(x - 3, -12), (x + 3, -12), (x + 3, -18), (x - 3, -18)], TEAL if x else GOLD)
    q.oval(19, -13, 4, 4, PINK)


@mark(56, 42, 1.2)
def cottage(q):
    """Postwick: thatch over cream walls, a red-roofed farmhouse by it."""
    box(q, 13, 0, 11, 12, PALE); q.fill([(0, -12), (26, -12), (22, -21), (4, -21)], (196, 100, 92)); [q.line([(x, -4), (x, -9)], BLUE, 255, 3) for x in (7, 13, 19)]
    q.fill([(-26, 0), (-3, 0), (-3, -9), (-26, -9)], (240, 228, 196)); q.fill([(-29, -8), (0, -8), (-6, -22), (-22, -23)], (214, 160, 84)); q.fill([(-17, 0), (-12, 0), (-12, -7), (-17, -7)], WOOD)


@mark(50, 42, 1.2)
def lab(q):
    """Wedgehurst's lab: white timbered walls under violet gables."""
    box(q, 0, 0, 20, 15, WHITE); q.fill([(-23, -15), (23, -15), (15, -25), (-15, -25)], PLUM); q.fill([(-6, -15), (12, -15), (3, -36)], (130, 96, 146)); q.fill([(-3, 0), (3, 0), (3, -9), (-3, -9)], WOOD)
    for x in (-14, 13): q.fill([(x - 4, -5), (x + 4, -5), (x + 4, -11), (x - 4, -11)], GLASS); q.line([(x, -5), (x, -11)], INK, 255)


@mark(54, 44, 1.1)
def lakehouse(q):
    """Professor Magnolia's house on the lake, its glasshouse beside it."""
    q.oval(16, -26, 11, 11, (100, 150, 150)); box(q, -4, 0, 16, 17, (150, 120, 176)); q.fill([(-23, -17), (15, -17), (9, -28), (-17, -28)], (110, 78, 136)); q.fill([(12, 0), (25, 0), (25, -9), (18.5, -14), (12, -9)], GLASS)
    for x in (-14, -4, 6): q.fill([(x - 2.6, -6), (x + 2.6, -6), (x + 2.6, -12), (x - 2.6, -12)], (240, 214, 130))


@mark(48, 46, 1.2)
def altar(q):
    """The Slumbering Weald: a mossy stone arch in the mist."""
    q.oval(0, -4, 22, 6, (206, 216, 208), False)
    q.fill([(-15, 0), (-9, 0), (-8, -20), (0, -28), (8, -20), (9, 0), (15, 0), (14, -24), (0, -38), (-14, -24)], (150, 160, 146)); [q.oval(x, y, 4, 2.4, GREEN, False) for x, y in ((-12, -18), (6, -31), (12, -12))]
    q.line([(-22, -5), (-8, -7), (8, -5), (22, -7)], WHITE, 255, 3)


@mark(50, 40, 1.15)
def mine(q):
    """A Galar mine: a rocky mound cut open, a rail and glinting ore inside."""
    q.fill([(-23, 0), (-19, -18), (-9, -29), (5, -31), (17, -20), (23, 0)], (164, 134, 96)); q.fill([(8, -30), (17, -20), (23, 0), (12, 0)], (132, 104, 78), False); q.fill([(-10, 0), (-9, -13), (0, -20), (9, -13), (10, 0)], (76, 68, 74))
    q.line([(-4, 0), (-1, -11)], GREY, 255, 2); q.line([(4, 0), (1, -11)], GREY, 255, 2); [q.oval(x, y, 1.7, 1.7, c, False) for x, y, c in ((-14, -13, (226, 90, 90)), (-3, -24, (110, 196, 220)), (15, -9, GOLD))]


@mark(64, 34, 1.1)
def bridge(q):
    """The great stone bridge over the northern Wild Area."""
    q.fill([(-31, -14), (31, -14), (31, -22), (-31, -22)], (206, 178, 134)); [q.fill([(x - 3, 0), (x + 3, 0), (x + 3, -14), (x - 3, -14)], (190, 160, 118)) for x in (-28, -14, 0, 14, 28)]
    for x in (-21, -7, 7, 21): q.oval(x, -9, 5, 5, (138, 112, 84), True, 180, 360)
    [q.fill([(x - 2, -22), (x + 2, -22), (x + 2, -25), (x - 2, -25)], (206, 178, 134)) for x in range(-28, 30, 8)]


@mark(40, 44)
def watchtower(q):
    """The Wild Area's ruined watchtower."""
    q.fill([(-10, 0), (10, 0), (9, -26), (5, -34), (2, -27), (-3, -38), (-9, -30)], (142, 140, 148)); q.fill([(-3, 0), (3, 0), (3, -9), (-3, -9)], DARK); q.line([(-4, -18), (-4, -24)], DARK, 255, 3); q.oval(12, -3, 6, 4, GREEN)


@mark(50, 38)
def ruins8(q):
    """Route 8's old fort: broken yellow walls and a gate."""
    q.fill([(-24, 0), (24, 0), (24, -14), (14, -14), (14, -21), (6, -21), (6, -14), (-8, -14), (-8, -25), (-17, -25), (-17, -16), (-24, -16)], (212, 176, 106)); q.oval(0, 0, 5, 9, DARK, True, 180, 360); q.line([(-22, -7), (-9, -7)], (150, 118, 72), 255); q.line([(8, -8), (22, -8)], (150, 118, 72), 255)


@mark(56, 48, 1.3)
def dojo(q):
    """The Master Dojo: a low hall under a wide curved roof."""
    q.fill([(-21, 0), (21, 0), (21, -13), (-21, -13)], (226, 200, 150)); q.fill([(-28, -12), (28, -12), (19, -22), (-19, -22)], (106, 84, 90)); q.fill([(-15, -22), (15, -22), (15, -28), (-15, -28)], PALE); q.fill([(-20, -27), (20, -27), (10, -38), (-10, -38)], (106, 84, 90))
    q.fill([(-6, 0), (6, 0), (6, -10), (-6, -10)], (150, 66, 56)); [q.line([(x, 0), (x, -12)], RED, 255, 3) for x in (-20, -11, 11, 20)]; q.oval(0, -32, 3, 3, GOLD)


def tower(q, wall, roof, sign):
    for k in range(5): w = 12 - 1.3 * k; y = -9.5 * k; q.fill([(-w, y), (w, y), (w - .6, y - 7), (-w + .6, y - 7)], wall); q.fill([(-w - 5, y - 6), (w + 5, y - 6), (w - 1, y - 10.5), (-w + 1, y - 10.5)], roof)
    q.line([(0, -48), (0, -57)], INK, 255, 2); q.fill([(-3, 0), (3, 0), (3, -6), (-3, -6)], DARK); q.oval(0, -14, 2.6, 2.6, sign)


@mark(44, 62, 1.2)
def waters(q):
    """The Tower of Waters."""
    tower(q, PALE, (84, 132, 182), (110, 182, 222))


@mark(44, 62, 1.2)
def darkness(q):
    """The Tower of Darkness."""
    tower(q, (206, 186, 176), (150, 62, 66), DARK)


@mark(50, 56, 0.9)
def honeytree(q):
    """Honeycalm Island's one great honey tree."""
    q.fill([(-4, 0), (4, 0), (3, -18), (-3, -18)], WOOD); [q.oval(x, y, r, r * .8, (138, 168, 84)) for x, y, r in ((-11, -24, 11), (11, -25, 11), (0, -34, 13))]; [q.oval(x, y, 2.4, 3, GOLD) for x, y in ((-10, -18), (8, -19), (0, -27))]


@mark(66, 38, 1.2)
def freezington(q):
    """Freezington: snow-laden cottages round a field."""
    for x, y in ((-21, -9), (19, -11), (-8, 0), (12, 0)): box(q, x, y, 8, 8, (178, 132, 100)); q.fill([(x - 11, y - 7), (x + 11, y - 7), (x, y - 18)], WHITE); q.fill([(x - 2, y), (x + 2, y), (x + 2, y - 5), (x - 2, y - 5)], (246, 206, 110))


@mark(64, 60, 1.2)
def shrine(q):
    """The Crown Shrine, high on the mountain: broken pillars before a stone hall."""
    q.fill([(-26, 0), (26, 0), (22, -6), (-22, -6)], (196, 202, 212)); [q.fill([(x - 2.8, -6), (x + 2.8, -6), (x + 2.8, -6 - h), (x - 2.8, -6 - h)], (222, 226, 232)) for x, h in ((-18, 22), (-9, 26), (9, 26), (18, 15))]
    q.fill([(-23, -30), (14, -32), (0, -48), (-15, -42)], (176, 186, 204)); q.fill([(-5, -6), (5, -6), (5, -20), (-5, -20)], (70, 80, 110)); q.line([(-20, -31), (12, -33)], WHITE, 255, 2)


@mark(58, 44, 1.15)
def lair(q):
    """The Max Lair: a rocky den, its red light pouring up."""
    q.fill([(-9, -18), (9, -18), (13, -42), (-13, -42)], (226, 122, 150), False); q.fill([(-27, 0), (-20, -18), (-9, -23), (9, -24), (20, -17), (27, 0)], (142, 134, 150)); q.oval(0, 0, 10, 15, (120, 40, 72), True, 180, 360); q.oval(0, 0, 5, 9, (236, 110, 140), False, 180, 360)


@mark(64, 70, 1.2)
def dynatree(q):
    """The Dyna Tree: broad and red-crowned on its hill inside the lake."""
    q.oval(0, -3, 28, 6, GREEN); q.fill([(-6, -3), (7, -3), (4, -30), (-4, -30)], WOOD); q.line([(0, -22), (-13, -34)], WOOD, 255, 4); q.line([(0, -24), (13, -36)], WOOD, 255, 4)
    [q.oval(x, y, r, r * .72, c) for x, y, r, c in ((-15, -40, 13, (206, 92, 92)), (15, -42, 13, (196, 84, 88)), (0, -50, 16, (216, 106, 100)))]; [q.oval(x, y, 2.2, 2.2, GOLD, False) for x, y in ((-14, -38), (4, -50), (15, -42))]


MARKS = {k: globals()[k] for k in ("wyndon rosetower ballonlea stow hammerlocke motostoke turffield hulbury circhester spikemuth cottage lab lakehouse altar mine bridge watchtower ruins8 dojo waters darkness "
                                   "honeytree freezington shrine lair dynatree").split()}
LANDMARKS = [("rosetower", *S(311, 200)), ("wyndon", *S(311, 372)), ("ballonlea", *S(122, 580)), ("stow", *S(142, 742)), ("hammerlocke", *S(312, 812)), ("motostoke", *S(304, 1140)),
             ("turffield", *S(147, 920)), ("hulbury", *S(474, 958)), ("circhester", *S(514, 580)), ("spikemuth", *S(566, 812)), ("cottage", *S(390, 1590)), ("lab", *S(368, 1505)), ("lakehouse", *S(448, 1400)),
             ("altar", *S(190, 1585)), ("mine", *S(96, 1050)), ("mine", *S(505, 1062)), ("bridge", *S(318, 958)), ("watchtower", *S(212, 1185)), ("ruins8", *S(420, 740)),
             ("dojo", *I(363, 400)), ("waters", *I(223, 236)), ("darkness", *I(483, 240)), ("honeytree", *I(280, 145)),
             ("freezington", *T(130, 316)), ("shrine", *T(248, 146)), ("lair", *T(160, 256)), ("dynatree", *T(255, 530))]
