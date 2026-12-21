"""Alola, painted in Hisui's style. Its four islands are Ultra Moon's own Town Map pictures (archive a/2/3/8, read by kanto_handoff/alola_rom_tools/smtownmap.py),
laid out as the game's upper screen lays them (alola_town_map.py there writes the tracing picture). M, A, U, P turn a spot on Bulbapedia's sheet of Melemele, Akala,
Ula'ula or Poni (sources/alola/*_Map.png: the same pictures at four times the size, one place lit on each) into a spot here, so each place stands on its own ground.
    python dev/builders/painted_map.py alola "<sources>/maps/alola_1024.png" [out.png | --wire]
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from painted_maps.orre import mark, INK, WHITE, SHADE, STONE, DARK

KEY = "ALOLA"
FILE = "graphics/region_maps/alola_painted.jpg"
ART = (1024, 726)
ROUTE_PREFIX = "ALOLA_ROUTE_"
ML, MT, MR, MB = 40, 34, 36, 26
MIN_BLOB = 90
NAME_SIZE = .8
CLEAR = True
TREES = "palm"

on = lambda x0, y0: lambda x, y: (x0 + .5 * x, y0 + .5 * y)
M, A, U, P = on(36, 19), on(400, 4), on(666, 298), on(40, 470)
AETHER = (505, 510)

PLACES = [(n, *at, k) for n, at, k in (
    ("Iki Town", M(272, 218), "town"), ("Hau'oli City", M(165, 350), "city"),
    ("Heahea City", A(190, 520), "city"), ("Paniola Town", A(290, 372), "town"), ("Konikoni City", A(85, 645), "city"),
    ("Malie City", U(430, 300), "city"), ("Tapu Village", U(285, 676), "town"), ("Po Town", U(140, 110), "town"), ("Seafolk Village", P(257, 412), "town"))]
SPOTS = [(n, *at, *key) for n, at, *key in (
    ("Verdant Cavern", M(228, 122)), ("Ten Carat Hill", M(455, 500)), ("Big Wave Beach", M(10, 128)), ("Melemele Meadow", M(380, 214)),
    ("Brooklet Hill", A(200, 335)), ("Lush Jungle", A(345, 142)), ("Wela Volcano Park", A(440, 245)), ("Royal Avenue", A(425, 420)), ("Hano Grand Resort", A(440, 560)), ("Memorial Hill", A(215, 735)),
    ("Mount Hokulani", U(320, 300)), ("Mount Lanakila", U(290, 486)), ("Haina Desert", U(432, 590)), ("Blush Mountain", U(610, 470)), ("Lake of the Sunne", U(188, 390)),
    ("Vast Poni Canyon", P(410, 260)), ("Altar of the Sunne", P(346, 150)), ("Battle Tree", P(357, 70)), ("Aether Paradise", AETHER), ("Exeggutor Island", P(70, 392), "EXEGGUTOR_ISLAND"))]
EXTRA_LABELS = [("Melemele Island", 170, -16, 40), ("Akala Island", 800, 90, 40), ("Ula'ula Island", 905, 300, 40), ("Poni Island", 330, 455, 40)]

AT = {"IKI_TOWN": M(262, 225), "HAUOLI_CITY": M(165, 345), "HAUOLI_OUTSKIRTS": M(425, 372), "MAHALO_TRAIL": M(296, 198), "MAHALO_BRIDGE": M(312, 158), "RUINS_OF_CONFLICT": M(290, 120), "MELEMELE_MEADOW": M(362, 196),
      "SEAWARD_CAVE": M(354, 120), "KALAE_BAY": M(435, 160), "MELEMELE_SEA": M(585, 480), "VERDANT_CAVERN": M(228, 118), "HAUOLI_CEMETERY": M(62, 185), "BIG_WAVE_BEACH": M(0, 118), "SANDY_CAVE": M(30, 158),
      "TEN_CARAT_HILL": M(450, 425), "FARTHEST_HOLLOW": M(456, 478),
      "HEAHEA_CITY": A(190, 520), "HEAHEA_BEACH": A(104, 460), "PANIOLA_TOWN": A(290, 372), "PANIOLA_RANCH": A(305, 316), "ROYAL_AVENUE": A(425, 400), "HANO_GRAND_RESORT": A(425, 512), "HANO_BEACH": A(482, 574),
      "KONIKONI_CITY": A(85, 645), "BROOKLET_HILL": A(205, 305), "WELA_VOLCANO_PARK": A(440, 190), "LUSH_JUNGLE": A(345, 125), "DIGLETTS_TUNNEL": A(222, 590), "AKALA_OUTSKIRTS": A(288, 716), "MEMORIAL_HILL": A(210, 724),
      "RUINS_OF_LIFE": A(277, 640), "DIVIDING_PEAK_TUNNEL": A(425, 112), "PIKACHU_VALLEY": A(242, 420),
      "MALIE_CITY": U(430, 300), "MALIE_GARDEN": U(500, 285), "MOUNT_HOKULANI": U(325, 290), "HOKULANI_OBSERVATORY": U(307, 205), "BLUSH_MOUNTAIN": U(550, 500), "ULAULA_BEACH": U(650, 630), "HAINA_DESERT": U(420, 512),
      "RUINS_OF_ABUNDANCE": U(419, 428), "TAPU_VILLAGE": U(285, 676), "THRIFTY_MEGAMART": U(325, 748), "AETHER_HOUSE": U(240, 622), "ULAULA_MEADOW": U(104, 385), "LAKE_OF_THE_SUNNE_MOONE": U(188, 357), "PO_TOWN": U(140, 110),
      "MOUNT_LANAKILA": U(290, 585), "ALOLA_POKEMON_LEAGUE": U(290, 470),
      "SEAFOLK_VILLAGE": P(257, 412), "PONI_WILDS": P(280, 295), "ANCIENT_PONI_PATH": P(372, 368), "PONI_BREAKER_COAST": P(480, 400), "RUINS_OF_HOPE": P(532, 388), "PONI_GROVE": P(466, 345), "PONI_PLAINS": P(560, 310),
      "PONI_MEADOW": P(540, 195), "PONI_COAST": P(600, 180), "PONI_GAUNTLET": P(510, 95), "RESOLUTION_CAVE": P(474, 150), "BATTLE_TREE": P(357, 45), "VAST_PONI_CANYON": P(405, 218), "ALTAR_SUNNE_MOONE": P(350, 132),
      "EXEGGUTOR_ISLAND": P(70, 380), "AETHER_PARADISE": AETHER}
ROUTE = {1: M(410, 285), 2: M(95, 232), 3: M(320, 68), 4: A(236, 466), 5: A(330, 250), 6: A(347, 440), 7: A(545, 160), 8: A(390, 56), 9: A(145, 736), 10: U(290, 398), 11: U(480, 382), 12: U(650, 450), 13: U(412, 690),
         14: U(262, 752), 15: U(125, 612), 16: U(112, 460), 17: U(170, 225)}
POINTS = dict(AT) | {f"ALOLA_ROUTE_{k}": v for k, v in ROUTE.items()}
ROUTE_AT = {}
SAME = {"LAKE_OF_THE_MOONE": "LAKE_OF_THE_SUNNE_MOONE"}
# (No spot, Jordan 12-21: Festival Plaza with Team Rocket's Castle, Ultra Space and Ultra Megalopolis aren't on Alola's map, and nobody flies there.)

m = lambda *q: [M(*v) for v in q]
a = lambda *q: [A(*v) for v in q]
u = lambda *q: [U(*v) for v in q]
o = lambda *q: [P(*v) for v in q]
ROUTES = [
    m((272, 218), (300, 250), (340, 290), (410, 285), (470, 262), (490, 310), (505, 355), (440, 386), (372, 418), (280, 372), (165, 350)), m((165, 350), (92, 330), (95, 232), (95, 150), (160, 110), (228, 122)),
    m((160, 110), (240, 80), (320, 62), (352, 100), (354, 160), (362, 200), (345, 262), (380, 285)), m((272, 218), (296, 198), (312, 158), (296, 122)), m((95, 150), (40, 130), (6, 116)), m((455, 384), (456, 430)),
    a((190, 520), (230, 480), (236, 440), (288, 420), (290, 372)), a((290, 372), (305, 316), (335, 290), (330, 220), (345, 160), (345, 125)), a((330, 250), (270, 235), (225, 275), (205, 305)),
    a((335, 290), (347, 360), (347, 440), (350, 500), (300, 520), (190, 520)), a((345, 160), (285, 150), (290, 112), (320, 62), (390, 54), (470, 62), (486, 100), (520, 160), (505, 240), (505, 330), (425, 400), (352, 400)),
    a((350, 500), (385, 500), (425, 520), (460, 556), (500, 588)), a((240, 540), (222, 590), (277, 640), (288, 716), (210, 724), (145, 730), (85, 645)),
    u((430, 300), (390, 350), (340, 398), (290, 398), (245, 340), (250, 300)), u((290, 398), (345, 350), (320, 280), (307, 205)), u((430, 300), (415, 380), (480, 382), (570, 396), (650, 450), (690, 520), (650, 570), (600, 640), (500, 670), (412, 690), (285, 676)),
    u((412, 660), (404, 580), (420, 500), (419, 428)), u((285, 676), (288, 600), (290, 470)), u((285, 676), (262, 752), (325, 748)), u((285, 676), (225, 690), (205, 645)),
    u((120, 470), (92, 420), (104, 385), (102, 300), (160, 260), (190, 200), (210, 165), (140, 110)), u((104, 385), (188, 357)),
    o((257, 330), (280, 295), (262, 250)), o((280, 300), (345, 340), (372, 372), (405, 300), (405, 218), (374, 160), (352, 125)), o((372, 372), (430, 375), (466, 345), (520, 325), (560, 310), (585, 250), (540, 195)), o((585, 250), (600, 180), (510, 95), (430, 80), (357, 62)), o((430, 375), (480, 400), (532, 388)), o((510, 95), (474, 150))]


def lane(*q):
    """A ferry's lane: a smooth bend through a few spots."""
    q = [np.array(v, float) for v in (q[0], *q, q[-1])]
    out = [tuple(.5 * (2 * b + (c - a_) * t + (2 * a_ - 5 * b + 4 * c - d) * t * t + (3 * b - a_ - 3 * c + d) * t ** 3)) for a_, b, c, d in zip(q, q[1:], q[2:], q[3:]) for t in np.linspace(0, 1, 9)[:-1]]
    return out + [tuple(q[-1])]


SEA_ROUTES = [lane(M(222, 486), (150, 320), (270, 350), (360, 300), A(60, 540)), lane(A(60, 545), (395, 400), (440, 470), (480, 500)), lane((545, 505), (620, 440), (640, 340), A(500, 600)),
              lane(A(560, 590), (760, 300), (860, 345), (985, 400), U(630, 345)), lane(U(200, 650), U(150, 700), (630, 652), (480, 650), (330, 712), P(262, 474)), lane(P(196, 412), P(160, 420), P(112, 368))]
RIVERS = []
SEAS = [[P(*v) for v in ((508, 418), (580, 418), (580, 480), (508, 480))]]   # (a spike of black rock)
HILLS = [(*at, w, h) for at, w, h in (
    (M(320, 62), 110, 34), (M(235, 160), 70, 40), (A(440, 230), 110, 100), (A(200, 600), 90, 44), (A(300, 590), 70, 40), (A(545, 400), 34, 100), (U(320, 290), 90, 110), (U(600, 560), 130, 90),
    (U(240, 215), 50, 50), (P(400, 190), 200, 120), (P(320, 240), 130, 80), (P(520, 170), 110, 70), (P(450, 280), 130, 60))]
SNOWS = [(*U(290, 500), 62, 84)]
SANDS = [(*at, w, h) for at, w, h in ((U(422, 520), 100, 150), (M(300, 395), 50, 24), (M(10, 112), 44, 34), (A(500, 600), 80, 26), (A(110, 460), 36, 32), (U(130, 490), 60, 16), (U(650, 630), 48, 24), (P(218, 285), 14, 36), (M(405, 210), 16, 36))]
BARE = [(*U(420, 515), 62, 100), (*A(440, 230), 100, 90), (*U(290, 500), 70, 100)]
FORESTS = [(*at, w, h) for at, w, h in (
    (M(180, 200), 60, 46), (M(400, 285), 80, 22), (A(350, 150), 40, 36), (A(260, 250), 60, 60), (A(235, 430), 40, 40), (A(230, 640), 100, 40), (U(150, 330), 60, 60), (U(200, 130), 50, 40), (U(330, 740), 44, 20), (P(560, 290), 60, 40), (P(290, 300), 40, 26), (P(400, 65), 36, 18))]
BIG_PEAKS = [(U(292, 545), [(-26, -10, 58), (30, -8, 56), (0, 4, 92)])]
PEAK_BEHIND = True
CLOUDS = [(1730, 90, 330), (60, 760, 230), (1080, 1345, 300), (1900, 480, 180), (1900, 1330, 330), (30, 1310, 260), (700, 20, 200)]
TOWN_STYLE = {"Malie City": "trad", "Seafolk Village": "none", "Iki Town": "trad"}
SHIFT = {"Seafolk Village": (0, 14)}


def rules(arr, r, g, b, xx, yy):
    """The tracing picture's one flat sea."""
    no = np.zeros(r.shape, bool)
    return np.abs(r - 40) + np.abs(g - 90) + np.abs(b - 140) < 14, no, no


# ---- the landmarks, each after the games' own place ----
GLASS, BLUE, RED, GOLD, PINK, GREEN = (150, 194, 208), (92, 128, 176), (194, 90, 72), (222, 186, 90), (222, 142, 170), (112, 146, 80)
PALE, WOOD, GREY, LAVA = (232, 224, 208), (172, 126, 86), (164, 164, 168), (226, 122, 62)


def palmtree(q, x, y, h):
    q.fill([(x - 1.6, y), (x + 1.6, y), (x + 1, y - h), (x - 1, y - h)], WOOD)
    for t in (200, 235, 270, 305, 340):
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t)); q.fill([(x, y - h - 1), (x + c * 6 - s * 2, y - h + s * 6), (x + c * 11, y - h + s * 5 + 3), (x + c * 6 + s * 1, y - h + s * 4 + 3)], GREEN)


@mark(60, 44)
def stage(q):
    """Iki Town's wooden ring for the grand trial, torches at its corners."""
    q.fill([(-20, 0), (20, 0), (20, -5), (-20, -5)], (142, 102, 72)); q.fill([(-20, -5), (20, -5), (14, -14), (-14, -14)], WOOD); q.oval(0, -9.5, 8, 3, (214, 170, 116))
    for x, y in ((-22, 0), (22, 0), (-15, -13), (15, -13)): q.line([(x, y), (x, y - 13)], (120, 84, 60), 255, 3); q.fill([(x - 3, y - 13), (x + 3, y - 13), (x, y - 21)], LAVA)


@mark(66, 40)
def marina(q):
    """A ferry terminal: white hall, blue roofs, the ship beside it."""
    q.fill([(-26, 0), (6, 0), (6, -10), (-26, -10)], PALE); q.fill([(-28, -10), (8, -10), (3, -18), (-23, -18)], BLUE); q.fill([(-14, 0), (-7, 0), (-7, -7), (-14, -7)], DARK)
    q.fill([(9, 0), (27, 0), (31, -7), (7, -7)], WHITE); q.fill([(12, -7), (25, -7), (23, -13), (13, -13)], GLASS); q.fill([(17, -13), (21, -13), (21, -20), (17, -20)], RED)


@mark(96, 66)
def crater(q):
    """Ten Carat Hill: a round, furrowed old crater by the sea, green in its hollow."""
    q.fill([(-42, 0), (-36, -20), (-26, -36), (-12, -44), (12, -44), (27, -36), (37, -20), (43, 0), (20, 5), (-20, 5)], (182, 162, 120)); q.fill([(12, -44), (27, -36), (37, -20), (43, 0), (20, 5), (14, -26)], (146, 126, 96), False)
    q.oval(0, -36, 21, 8, (96, 116, 72)); q.oval(1, -34, 12, 4, (66, 84, 58), False)
    for x0, x1 in ((-20, -31), (-12, -17), (-3, -4), (7, 9), (15, 23), (21, 33)): q.line([(x0, -29), (x1, -1)], (120, 100, 74), 255, 2)


@mark(64, 50)
def shrine(q):
    """One of the four tapus' ruins: great worn stones, a mask of the island's colour over the door."""
    q.fill([(-22, 0), (-20, -20), (-9, -20), (-9, 0)], STONE); q.fill([(9, 0), (9, -20), (20, -20), (22, 0)], (176, 170, 150)); q.fill([(-25, -20), (25, -20), (21, -30), (-21, -30)], STONE); q.fill([(-9, 0), (9, 0), (9, -20), (-9, -20)], DARK)
    q.fill([(-6, -20), (6, -20), (8, -33), (0, -41), (-8, -33)], GOLD); q.oval(-3, -30, 1.6, 2, DARK); q.oval(3, -30, 1.6, 2, DARK)


@mark(60, 42)
def cavern(q):
    """A cave mouth hung with green."""
    q.fill([(-25, 0), (-20, -18), (-6, -30), (12, -26), (22, -12), (25, 0)], (138, 128, 100)); q.fill([(-9, 0), (9, 0), (7, -13), (0, -17), (-7, -13)], DARK)
    for x, y, r in ((-14, -21, 7), (0, -29, 8), (14, -22, 7), (-22, -8, 5), (21, -8, 5)): q.oval(x, y, r, r * .7, GREEN)


@mark(66, 48)
def pools(q):
    """Brooklet Hill: clear pools one under another, water falling between them."""
    q.fill([(-26, 0), (-20, -30), (6, -34), (24, -18), (27, 0)], (140, 158, 96))
    q.oval(-6, -28, 13, 5, (116, 196, 204)); q.fill([(-10, -25), (-2, -25), (-1, -16), (-9, -16)], (190, 226, 228)); q.oval(2, -14, 15, 5, (104, 186, 200)); q.fill([(5, -11), (13, -11), (14, -3), (6, -3)], (190, 226, 228)); q.oval(8, -1, 17, 5, (92, 176, 196))


@mark(150, 116)
def wela(q):
    """Wela Volcano: a great dark cone, its crater aglow."""
    q.fill([(-68, 0), (-46, -34), (-26, -66), (-15, -84), (15, -84), (28, -64), (48, -32), (70, 0), (24, 5), (-26, 5)], (142, 98, 76)); q.fill([(-68, 0), (-46, -34), (-26, -66), (-15, -84), (-6, -82), (-14, -50), (-24, 4), (-40, 4)], (176, 130, 98), False)
    q.fill([(8, -82), (15, -84), (28, -64), (48, -32), (70, 0), (40, 4), (22, -40)], (106, 72, 62), False)
    q.oval(0, -84, 15, 5, (86, 52, 46)); q.oval(0, -83, 10, 3, LAVA, False)
    for pts in (((-3, -80), (-6, -62), (-2, -48)), ((6, -80), (12, -64), (10, -52), (16, -40))): q.line(pts, LAVA, 255, 3)
    for x0, y0, x1, y1 in ((-20, -62, -42, -14), (-8, -44, -18, -4), (6, -36, 12, -2), (26, -52, 46, -12)): q.line([(x0, y0), (x1, y1)], (92, 62, 54), 255, 2)
    for x, y, r in ((-4, -96, 7), (5, -103, 9)): q.oval(x, y, r, r * .7, (222, 214, 204), False)


@mark(84, 52)
def jungle(q):
    """Lush Jungle: broad leaves crowding round a dark way in."""
    for x, y, r in ((-26, -12, 12), (26, -12, 12), (-14, -24, 13), (14, -24, 13), (0, -30, 13)): q.oval(x, y, r, r * .85, (84, 128, 74)); q.oval(x - 3, y - 3, r * .5, r * .4, (124, 162, 88), False)
    q.fill([(-10, 0), (10, 0), (8, -14), (0, -19), (-8, -14)], (52, 64, 46))
    palmtree(q, -30, 0, 17); palmtree(q, 31, 0, 19)


@mark(78, 50)
def dome(q):
    """Royal Avenue's Battle Royal Dome."""
    q.fill([(-28, 0), (28, 0), (28, -13), (-28, -13)], PALE); q.oval(0, -13, 28, 22, (104, 112, 158), True, 180, 360); q.fill([(-7, -33), (7, -33), (11, -13), (-11, -13)], (142, 150, 190), False); q.fill([(-28, -13), (28, -13), (28, -17), (-28, -17)], GOLD); q.fill([(-7, 0), (7, 0), (7, -10), (-7, -10)], RED)
    for x in (-19, 19): q.line([(x, -4), (x, -11)], (120, 130, 150), 255, 3)


@mark(84, 58)
def resort(q):
    """The Hano Grand Resort: white wings over blue pools, palms before it."""
    q.fill([(-30, 0), (30, 0), (26, -9), (-26, -9)], (112, 190, 208)); q.fill([(-28, -9), (28, -9), (28, -27), (-28, -27)], WHITE); q.fill([(-31, -27), (31, -27), (25, -34), (-25, -34)], RED); q.fill([(-9, -9), (9, -9), (9, -38), (-9, -38)], PALE); q.fill([(-12, -38), (12, -38), (0, -49)], RED)
    for x in (-23, -16, 16, 23): q.line([(x, -13), (x, -23)], (120, 150, 170), 255, 3)
    q.fill([(-4, -9), (4, -9), (4, -20), (-4, -20)], BLUE); palmtree(q, -33, 0, 21); palmtree(q, 33, 0, 21)


@mark(56, 60)
def lighthouse(q):
    """Konikoni's lighthouse at the end of its market street."""
    q.fill([(-17, 0), (17, 0), (11, -7), (-12, -7)], (170, 162, 146)); q.fill([(-7, -6), (7, -6), (4, -38), (-4, -38)], WHITE); q.fill([(-6, -16), (6, -16), (5, -25), (-5, -25)], RED); q.fill([(-6, -38), (6, -38), (6, -42), (-6, -42)], GREY); q.fill([(-4, -42), (4, -42), (4, -48), (-4, -48)], GOLD); q.fill([(-6, -48), (6, -48), (0, -55)], RED)


@mark(56, 30)
def meadow(q):
    """Melemele Meadow: a hollow thick with yellow flowers."""
    q.oval(0, -10, 24, 9, (166, 184, 96))
    for i in range(20): t = i * 2.4; r = (i + 1) ** .5 / 4.7; q.oval(math.cos(t) * r * 21, -10 + math.sin(t) * r * 7.4, 2.1, 1.8, GOLD if i % 4 else WHITE)


@mark(100, 60)
def canyon(q):
    """Vast Poni Canyon: broken cliffs in bands of rock, a rope bridge over the gap."""
    for s, x in ((-1, -27), (1, 27)):
        q.fill([(x - 20, 0), (x - 16, -30), (x - 6, -40), (x + 8, -38), (x + 17, -26), (x + 20, 0)], (198, 160, 112)); q.fill([(x + 5, 0), (x + 6, -37), (x + 17, -26), (x + 20, 0)], (156, 120, 88), False)
        for y in (-9, -18, -27): q.line([(x - 17, y), (x - 4, y - 2), (x + 17, y + 1)], (134, 98, 72), 255, 2)
    q.line([(-10, -26), (0, -20), (10, -26)], WOOD, 255, 4); q.line([(-10, -31), (0, -25), (10, -31)], (120, 88, 64), 255)


@mark(100, 56)
def dunes(q):
    """The Haina Desert: pale dunes blown over one another."""
    q.oval(0, -20, 42, 20, (232, 206, 146), False)
    for x, y, w in ((-16, -26, 22), (15, -22, 24), (-10, -10, 26)):
        q.fill([(x - w, y + 3), (x - w * .3, y - 7), (x + w * .1, y - 5), (x + w, y + 3)], (242, 220, 166), False); q.fill([(x - w * .3, y - 7), (x + w * .1, y - 5), (x + w, y + 3), (x + w * .1, y + 2)], (208, 176, 118), False); q.line([(x - w, y + 3), (x - w * .3, y - 7), (x + w * .1, y - 5), (x + w, y + 3)], (140, 108, 74), 255, 2)


@mark(64, 44)
def barn(q):
    """Paniola Ranch: the red barn, its fence and paddock."""
    q.fill([(-12, -5), (12, -5), (12, -20), (-12, -20)], (178, 86, 66)); q.fill([(-15, -20), (-8, -29), (8, -29), (15, -20)], (122, 82, 66)); q.fill([(-4, -5), (4, -5), (4, -15), (-4, -15)], PALE); q.line([(-4, -5), (4, -15)]); q.line([(4, -5), (-4, -15)])
    q.line([(-28, -3), (28, -3)], PALE, 255, 2); q.line([(-28, -7), (-14, -7)], PALE, 255, 2); q.line([(14, -7), (28, -7)], PALE, 255, 2)
    for x in (-28, -21, -14, 14, 21, 28): q.line([(x, 0), (x, -9)], PALE, 255, 2)


@mark(56, 40)
def graves(q):
    """Memorial Hill: rows of white stones."""
    for x, y in ((-16, -14), (-5, -15), (6, -15), (17, -14), (-21, -2), (-8, -2), (5, -2), (18, -2)): q.fill([(x - 3.4, y), (x + 3.4, y), (x + 3.4, y - 7), (x, y - 11), (x - 3.4, y - 7)], (214, 212, 204))


@mark(80, 62)
def observatory(q):
    """The Hokulani Observatory: a white dome open to the stars, on the mountain's flat top."""
    q.fill([(-34, 0), (34, 0), (24, -9), (-24, -9)], (150, 124, 104)); q.fill([(-20, -8), (20, -8), (20, -22), (-20, -22)], PALE); q.oval(0, -22, 18, 19, WHITE, True, 180, 360); q.fill([(1, -41), (7, -39), (11, -22), (3, -22)], (70, 84, 118)); q.fill([(5, -31), (9, -29), (19, -45), (15, -47)], GREY); q.fill([(-14, -8), (-6, -8), (-6, -17), (-14, -17)], BLUE)


@mark(66, 74)
def pagoda(q):
    """Malie Garden: the golden pavilion over its pond, a red bridge."""
    q.oval(0, -4, 28, 7, (128, 184, 186))
    q.fill([(-11, -5), (11, -5), (11, -17), (-11, -17)], (214, 176, 98)); q.fill([(-18, -16), (18, -16), (11, -24), (-11, -24)], (96, 94, 110)); q.fill([(-8, -24), (8, -24), (8, -34), (-8, -34)], GOLD); q.fill([(-14, -33), (14, -33), (0, -45)], (96, 94, 110)); q.line([(0, -45), (0, -52)], GOLD, 255, 3)
    for x in (-5, 0, 5): q.line([(x, -7), (x, -15)])
    q.line([(13, -5), (20, -9), (27, -5)], RED, 255, 4)


@mark(76, 60)
def palace(q):
    """The Pokemon League on Lanakila's top: white walls and crystal spires."""
    q.fill([(-28, 0), (28, 0), (23, -8), (-23, -8)], (206, 218, 228)); q.fill([(-19, -7), (19, -7), (19, -22), (-19, -22)], WHITE); q.fill([(-22, -22), (22, -22), (14, -30), (-14, -30)], (122, 148, 190))
    for x, h in ((-20, 34), (20, 34), (-10, 42), (10, 42), (0, 52)): q.fill([(x - 3.4, -20), (x + 3.4, -20), (x + 3, 6 - h), (x, -h - 3), (x - 3, 6 - h)], (166, 206, 226))
    q.fill([(-4, -7), (4, -7), (4, -17), (-4, -17)], GOLD)


@mark(70, 38)
def altarlake(q):
    """The Lake of the Sunne / Moone: rings of water about a stone altar."""
    q.oval(0, -12, 29, 13, (176, 170, 148)); q.oval(0, -12, 25, 10.5, (86, 152, 196)); q.oval(0, -12, 13, 5.5, (188, 180, 156)); q.oval(0, -13, 7, 3, GOLD); q.fill([(-3, 0), (3, 0), (2, -8), (-2, -8)], (188, 180, 156))


@mark(96, 66)
def walls(q):
    """Po Town: high white walls round a drowned town, and the Shady House behind."""
    q.fill([(-40, -6), (40, -6), (33, -40), (-33, -40)], (120, 132, 88))
    q.fill([(-33, -34), (33, -34), (33, -43), (-33, -43)], (200, 198, 190))
    q.fill([(-10, -30), (10, -30), (10, -45), (-10, -45)], (150, 116, 128)); q.fill([(-14, -44), (14, -44), (7, -55), (-7, -55)], (92, 72, 92)); q.fill([(-3, -30), (3, -30), (3, -38), (-3, -38)], DARK)
    for x, y in ((-24, -20), (-12, -13), (12, -14), (24, -21)): q.fill([(x - 6, y), (x + 6, y), (x + 6, y - 7), (x - 6, y - 7)], (206, 190, 170)); q.fill([(x - 8, y - 7), (x + 8, y - 7), (x, y - 13)], (156, 96, 84))
    q.fill([(-42, 0), (-8, 0), (-8, -11), (-42, -11)], (226, 222, 212)); q.fill([(8, 0), (42, 0), (42, -11), (8, -11)], (226, 222, 212)); q.fill([(-8, 0), (8, 0), (8, -9), (-8, -9)], (108, 96, 104))


@mark(50, 38)
def whitehouse(q):
    """Aether House, white and low."""
    q.fill([(-19, 0), (19, 0), (19, -11), (-19, -11)], WHITE); q.fill([(-21, -11), (21, -11), (15, -18), (-15, -18)], (206, 214, 222)); q.fill([(-4, 0), (4, 0), (4, -8), (-4, -8)], GOLD); q.oval(0, -20, 5, 5, GOLD)
    for x in (-13, 12): q.line([(x, -4), (x, -8)], (120, 150, 180), 255, 3)


@mark(70, 50)
def geothermal(q):
    """Blush Mountain's geothermal plant: round tanks and white steam."""
    for x, h in ((-18, 18), (0, 22), (17, 17)): q.fill([(x - 7, 0), (x + 7, 0), (x + 5, -h), (x - 5, -h)], (196, 200, 204)); q.oval(x, -h, 5, 2, (110, 116, 124)); q.oval(x + 1, -h - 7, 5, 4, WHITE, False); q.oval(x + 4, -h - 13, 6, 4.6, WHITE, False)
    q.fill([(-27, 0), (27, 0), (27, -5), (-27, -5)], (150, 156, 166)); q.line([(-24, -8), (24, -8)], RED, 255, 3)


@mark(84, 70)
def altar(q):
    """The Altar of the Sunne / Moone: long stairs up to an open ring of stone."""
    q.fill([(-32, 0), (32, 0), (22, -26), (-22, -26)], (186, 172, 142)); q.fill([(-8, 0), (8, 0), (5, -26), (-5, -26)], PALE)
    for y in (-5, -10, -15, -20): q.line([(-7, y), (7, y)])
    q.fill([(-25, -25), (25, -25), (25, -30), (-25, -30)], STONE)
    for x in (-21, 21): q.fill([(x - 4, -29), (x + 4, -29), (x + 3, -50), (x - 3, -50)], STONE); q.fill([(x - 5, -50), (x + 5, -50), (x, -58)], GOLD)
    q.oval(0, -43, 12, 12, GOLD); q.oval(0, -43, 7.5, 7.5, (92, 104, 160))


@mark(76, 78)
def battletree(q):
    """The Battle Tree: one enormous old tree, lamps in its boughs."""
    q.fill([(-15, 0), (-6, -11), (-7, -30), (7, -30), (6, -11), (15, 0), (4, -4), (-4, -4)], (140, 102, 76))
    for x, y, r in ((-19, -34, 14), (19, -34, 14), (-9, -48, 15), (10, -48, 15), (0, -35, 14)): q.oval(x, y, r, r * .8, (82, 136, 92)); q.oval(x - 3, y - 4, r * .5, r * .34, (126, 174, 112), False)
    for x, y in ((-18, -28), (0, -27), (17, -28), (-6, -44), (10, -42)): q.oval(x, y, 2.2, 2.6, GOLD)


@mark(130, 78)
def seafolk(q):
    """Seafolk Village: boats shaped like Pokemon moored to floating boardwalks."""
    q.fill([(-46, -18), (46, -18), (46, -23), (-46, -23)], WOOD); q.fill([(-3, -2), (3, -2), (3, -50), (-3, -50)], WOOD); q.fill([(-26, -40), (26, -40), (26, -44), (-26, -44)], WOOD); q.fill([(-13, -14), (13, -14), (13, -28), (-13, -28)], (212, 178, 124))
    q.fill([(-9, -18), (9, -18), (9, -27), (-9, -27)], PALE); q.fill([(-13, -27), (13, -27), (0, -39)], (96, 148, 116))
    # (the Wailord Restaurant, the Magikarp, the Gyarados and the Steelix boats)
    q.oval(-42, -31, 13, 8, (88, 130, 180)); q.oval(-42, -27, 11, 4, PALE, False); q.oval(-49, -33, 1.4, 1.6, DARK); q.fill([(-30, -31), (-24, -38), (-23, -28)], (88, 130, 180))
    q.oval(42, -31, 11, 8, (220, 112, 76)); q.fill([(52, -31), (60, -38), (60, -25)], GOLD); q.oval(36, -33, 1.6, 2, WHITE); q.fill([(39, -39), (43, -45), (47, -38)], GOLD)
    q.oval(-32, -8, 12, 6, (104, 156, 190)); q.fill([(-43, -9), (-49, -17), (-39, -14)], (104, 156, 190)); q.fill([(-38, -13), (-32, -20), (-26, -13)], PALE)
    q.oval(32, -8, 13, 5.5, GREY); q.fill([(43, -10), (52, -14), (50, -5)], GREY); q.fill([(26, -13), (38, -13), (36, -19), (28, -19)], PALE)
    for x in (-24, 24): q.fill([(x - 6, -44), (x + 6, -44), (x + 6, -51), (x - 6, -51)], PALE); q.fill([(x - 8, -51), (x + 8, -51), (x, -59)], RED if x < 0 else BLUE)


@mark(40, 40)
def palms(q):
    """Exeggutor Island's palms."""
    for x, y, h in ((-9, -4, 17), (9, -5, 19), (0, 0, 24)): palmtree(q, x, y, h)


@mark(170, 110)
def aether(q):
    """Aether Paradise: a great white floating island, its tower and domes over the sea."""
    q.fill([(-62, -4), (62, -4), (50, 6), (-50, 6)], (150, 164, 184)); q.fill([(-72, -14), (72, -14), (62, -3), (-62, -3)], (204, 212, 222)); q.fill([(-72, -14), (72, -14), (52, -34), (-52, -34)], WHITE)
    q.oval(0, -23, 21, 7, (140, 196, 186)); q.oval(0, -24, 11, 4, (112, 164, 118), False)
    for s in (-1, 1): q.fill([(s * 26, -18), (s * 54, -18), (s * 48, -33), (s * 27, -33)], (224, 230, 236)); q.fill([(s * 28, -24), (s * 50, -24), (s * 47, -29), (s * 28, -29)], (126, 168, 206))
    q.fill([(-23, -33), (23, -33), (18, -52), (-18, -52)], (236, 240, 242)); q.oval(0, -52, 24, 11, WHITE); q.fill([(-10, -53), (10, -53), (7, -78), (-7, -78)], (222, 228, 234)); q.fill([(1, -53), (10, -53), (7, -78), (1, -78)], (178, 192, 210), False); q.oval(0, -79, 12, 5, WHITE); q.fill([(-4, -82), (4, -82), (0, -97)], GOLD)
    for y in (-60, -67): q.line([(-7, y), (7, y)], (96, 140, 190), 255, 3)


MARKS = {k: globals()[k] for k in ("stage marina crater shrine cavern pools wela jungle dome resort lighthouse barn dunes meadow canyon graves observatory pagoda palace altarlake walls whitehouse geothermal altar battletree seafolk palms aether").split()}
LANDS = [[(124, 222), (148, 222), (148, 246), (124, 246)], [P(*v) for v in ((410, 70), (480, 80), (480, 130), (410, 130))]]   # (a dock's gap, a pool in the Gauntlet)
LANDMARKS = [(k, *at) for k, at in (
    ("stage", M(276, 196)), ("meadow", M(380, 208)), ("canyon", P(418, 246)), ("marina", M(205, 478)), ("crater", M(456, 500)), ("shrine", M(296, 122)), ("cavern", M(228, 122)),
    ("pools", A(200, 335)), ("wela", A(445, 262)), ("jungle", A(345, 142)), ("dome", A(425, 418)), ("resort", A(436, 540)), ("lighthouse", A(60, 622)), ("barn", A(312, 322)), ("graves", A(212, 730)), ("shrine", A(280, 652)), ("marina", A(84, 520)),
    ("observatory", U(307, 215)), ("pagoda", U(510, 290)), ("palace", U(290, 468)), ("altarlake", U(188, 380)), ("walls", U(140, 140)), ("whitehouse", U(232, 632)), ("geothermal", U(545, 450)), ("shrine", U(419, 438)), ("dunes", U(436, 570)), ("marina", U(600, 350)),
    ("altar", P(346, 165)), ("battletree", P(357, 80)), ("seafolk", P(257, 440)), ("shrine", P(528, 392)), ("palms", P(62, 392)), ("palms", P(100, 360)), ("aether", AETHER))]
