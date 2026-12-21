"""Paldea, painted in Hisui's style, traced from Scarlet's own map screen (ymap: 500 m tiles), every place where the game's metres put it. Kitakami and Blueberry
Academy's Terarium, lands of their own in the game, lie to the east: their spots there are ours. Kitakami is a valley inland, wooded mountains on
every side and no coast on its own map (Jordan 12-21: "Redraw Kitakami"): the woods round it and their western shore are ours, running off the east edge. All read from the game file by
kanto_handoff/paldea_rom_tools (svtownmap.py, paldea_town_map.py, which writes the tracing picture).
    P, K, B: world metres (east, north) in Paldea, Kitakami, the Terarium; G, Q: pixels of the 1400-wide pictures of Paldea's and Kitakami's maps.
    python dev/builders/painted_map.py paldea "<sources>/maps/paldea_1024.png" [out.png | --wire]
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from painted_maps.orre import mark, INK, WHITE, SHADE, STONE, DARK

KEY = "PALDEA"
FILE = "graphics/region_maps/paldea_painted.jpg"
ART = (1024, 726)
ROUTE_PREFIX = "PALDEA_"
ML, MT, MR, MB = 40, 34, 36, 22
SEED = 21   # (12 drops a hill on the Fairy crew's base)
MIN_BLOB = 40
NAME_SIZE = .8
CLEAR = True
OPEN = ("crater", "pool", "dome")   # (landmarks a name may stand on)

P = lambda x, n: (14 + (x - 200) * .155, 32 + (4900 - n) * .155)
K = lambda x, n: (784 + (x - 260) * .145, 52 + (1760 - n) * .145)
B = lambda x, n: (888 + (x - 1000) * .1, 540 - (n - 1000) * .1)
G = lambda x, y: P(x / .28, (1400 - y) / .28)
Q = lambda x, y: K(x / .7, (1400 - y) / .7)

PLACES = [(n, *at, k) for n, at, k in (
    ("Mesagoza", G(669, 965), "city"), ("Cabo Poco", G(695, 1192), "town"), ("Los Platos", G(672, 1084), "town"), ("Cortondo", G(398, 938), "town"), ("Artazon", G(1045, 905), "town"),
    ("Levincia", G(1160, 668), "city"), ("Zapapico", G(882, 610), "town"), ("Cascarrafa", G(415, 600), "city"), ("Porto Marinada", G(140, 548), "town"), ("Medali", G(558, 505), "city"),
    ("Montenevera", G(765, 258), "town"), ("Alfornada", G(238, 1098), "town"), ("Mossui Town", Q(798, 1035), "town"))]
SPOTS = [(n, *at) for n, at in (
    ("Area Zero", G(662, 740)), ("Pokémon League", G(480, 782)), ("Asado Desert", G(250, 628)), ("Casseroya Lake", G(330, 330)), ("Glaseado Mountain", G(830, 180)), ("Tagtree Thicket", G(920, 480)),
    ("Socarrat Trail", G(300, 128)), ("Kitakami Hall", Q(1010, 850)), ("Oni Mountain", Q(560, 700)), ("Timeless Woods", Q(1050, 330)),
    ("Blueberry Academy", B(1000, -60)))]
EXTRA_LABELS = [("Kitakami", 900, 14, 40)]

W_ = {"MESAGOZA": (2390, 1640), "MESAGOZA_WEST": (2262, 1660), "MESAGOZA_EAST": (2522, 1660), "ACADEMY": (2394, 1790), "AREA_ONE_ROAD": (2400, 1252), "AREA_ONE_NORTH": (2394, 1410), "AREA_ONE_EAST": (2858, 976),
      "AREA_TWO": (1676, 1750), "AREA_THREE": (3058, 1802), "AREA_FOUR": (1782, 1168), "AREA_FIVE": (3186, 1336), "SOUTH_SIX": (1080, 1300), "ALFORNADA": (850, 1080), "ALFORNADA_CAVERN": (862, 1240),
      "WEST_ONE_SOUTH": (972, 1908), "WEST_ONE_NORTH": (1094, 2456), "WEST_TWO": (970, 3246), "WEST_THREE": (1938, 3420), "ASADO_DESERT": (944, 2844), "CASCARRAFA": (1486, 2860), "PORTO_MARINADA": (500, 3040),
      "SEGIN_BASE": (1506, 2580), "MEDALI": (1996, 3204), "DALIZAPA": (2600, 3200), "NAVI_BASE": (3090, 3190), "TAGTREE": (3336, 3330), "ZAPAPICO": (3144, 2810), "EAST_ONE": (3500, 2300), "EAST_TWO": (3868, 2424),
      "EAST_THREE": (3762, 3018), "SCHEDAR_BASE": (3570, 2004), "ARTAZON": (3740, 1784), "LEVINCIA": (4158, 2626), "GLASEADO": (2848, 3672), "GLASEADO_NORTH": (2450, 4300), "MONTENEVERA": (2724, 4084),
      "NORTH_ONE": (3300, 4470), "NORTH_TWO": (4060, 3860), "NORTH_THREE": (2130, 4600), "RUCHBAH_BASE": (2238, 4770), "CAPH_BASE": (4348, 3620), "CASSEROYA": (1286, 3990), "SOCARRAT_TRAIL": (1100, 4498),
      "LEAGUE": (1928, 2130), "AREA_ZERO_UPPER": (2368, 2514),
      "EAST_SEA_1": (4640, 2078), "EAST_SEA_2": (4712, 3116), "NORTH_SEA_1": (3960, 4480), "NORTH_SEA_2": (3214, 4900), "NORTH_SEA_3": (1608, 4874), "NORTH_SEA_4": (380, 4500), "WEST_SEA_1": (240, 3136),
      "WEST_SEA_2": (216, 1878), "SOUTH_SEA_1": (420, 700), "SOUTH_SEA_2": (1984, 680), "SOUTH_SEA_3": (2948, 660), "SOUTH_SEA_4": (3850, 1140)}
POINTS = {"PALDEA_" + k: P(*v) for k, v in W_.items()}
POINTS |= {"CABO_POCO": P(2460, 740), "PALDEA_ROUTE_1": P(2440, 880), "INLET_GROTTO": P(2600, 960), "LOS_PLATOS": P(2394, 1096)}
POINTS |= {k: K(*v) for k, v in {
    "MOSSUI_TOWN": (1136, 528), "KITAKAMI_HALL": (1402, 830), "KITAKAMI": (1000, 290), "APPLE_HILLS": (900, 524), "KITAKAMI_REVELERS_ROAD": (1410, 470), "INFERNAL_PASS": (640, 960), "ONI_MOUNTAIN": (1040, 1060),
    "WISTFUL_FIELDS": (440, 602), "MOSSFELL_CONFLUENCE": (1690, 480), "FELLHORN_GORGE": (1610, 1240), "KITAKAMI_PARADISE_BARRENS": (500, 1520), "KITAKAMI_TIMELESS_WOODS": (1470, 1580), "CHILLING_WATERHEAD": (1250, 1130),
    "ONIS_MAW": (960, 800), "DREADED_DEN": (1160, 880)}.items()}
POINTS |= {k: B(*v) for k, v in {"TERARIUM_CENTRAL_PLAZA": (1000, 1010), "SAVANNA_BIOME": (1434, 534), "COASTAL_BIOME": (1330, 1560), "CANYON_BIOME": (560, 500), "POLAR_BIOME": (560, 1480), "CHARGESTONE_CAVERN": (520, 960), "TORCHLIT_LABYRINTH": (1290, 1090)}.items()}
ZERO = "PALDEA_AREA_ZERO_UPPER"
SAME = {k: ZERO for k in ("PALDEA_AREA_ZERO_LOWER", "PALDEA_AREA_ZERO_DEPTHS", "PALDEA_OTHER_AREA_ZERO_UPPER", "PALDEA_OTHER_AREA_ZERO_LOWER", "PALDEA_OTHER_AREA_ZERO_DEPTHS", "PALDEA_ZERO_LAB", "PALDEA_OTHER_ZERO_LAB",
                          "UNDERDEPTHS_UPPER", "UNDERDEPTHS_LOWER", "UNDERDEPTHS_CHAMBER")} | {"PALDEA_LEAGUE_ROOF": "PALDEA_LEAGUE"} | {k: "ONI_MOUNTAIN" for k in (
                              "ONI_MOUNTAIN_CAVE", "ONI_MOUNTAIN_CAVE_MIDDLE", "ONI_MOUNTAIN_CAVE_TOP")}
ROUTE_AT = {}

g = lambda *q: [G(*v) for v in q]
k_ = lambda *q: [Q(*v) for v in q]
b_ = lambda *q: [B(*v) for v in q]
ROUTES = [
    g((695, 1192), (694, 1150), (672, 1084), (668, 1030), (669, 965)), g((605, 935), (520, 938), (460, 930), (398, 938)), g((398, 938), (330, 890), (275, 822), (222, 846), (196, 900), (216, 970), (206, 1040), (238, 1098)),
    g((275, 822), (290, 740), (350, 690), (400, 640), (415, 600)), g((415, 560), (380, 490), (300, 470), (200, 505), (140, 548)), g((415, 600), (470, 560), (520, 530), (558, 505)),
    g((558, 505), (640, 480), (728, 504), (790, 480), (806, 420), (806, 350), (765, 258)), g((735, 935), (790, 930), (850, 905), (930, 890), (1045, 905)), g((1045, 905), (1010, 845), (1000, 775), (1090, 745), (1160, 668)),
    g((1160, 640), (1090, 600), (980, 570), (882, 610)), g((882, 610), (850, 560), (800, 520), (728, 504)), g((980, 570), (990, 500), (1010, 420), (1080, 330), (1130, 320)), g((765, 258), (690, 190), (640, 140), (628, 85)),
    g((690, 190), (560, 190), (450, 160), (330, 100)), g((605, 935), (556, 915), (542, 860), (540, 812)),
    k_((798, 1035), (915, 1010), (1060, 1000), (1012, 900), (970, 815)), k_((798, 1035), (700, 1060), (600, 1080), (470, 1080), (330, 960), (270, 800), (240, 600), (290, 460), (420, 330), (640, 270)),
    k_((1060, 1000), (1185, 930), (1210, 760), (1190, 560), (1130, 420), (1050, 300)), k_((798, 1035), (740, 1150), (640, 1220), (612, 1310), (622, 1395)),
    b_((560, 1480), (1000, 1010), (1434, 534)), b_((560, 500), (1000, 1010), (1330, 1560))]
SEA_ROUTES = []
RIVERS = [g((150, 437), (290, 440), (400, 450), (455, 412), (580, 385), (660, 350), (700, 300), (745, 315)), g((410, 450), (432, 500), (424, 560)), g((160, 770), (200, 805), (270, 800), (400, 812), (500, 825), (560, 850), (596, 900)),
          g((270, 800), (310, 870), (330, 960), (420, 1010), (490, 1030), (575, 1010), (590, 970)), g((780, 960), (850, 1000), (910, 1050), (1010, 1060)), g((845, 690), (900, 655), (1000, 645), (1060, 670), (1120, 660)),
          g((945, 655), (995, 770), (1060, 820), (1120, 800), (1190, 750)), g((880, 425), (1000, 470), (1060, 490), (1150, 490), (1290, 522)), g((630, 95), (610, 140), (550, 165), (530, 240)), g((835, 280), (860, 130), (950, 92)),
          g((330, 1060), (390, 1080), (415, 1145)), k_((730, -400), (715, -250), (700, -110), (690, -40), (640, 40), (622, 110), (645, 170), (640, 220), (720, 270), (810, 310)), k_((825, 340), (790, 460), (750, 560)), k_((845, 780), (930, 740), (1030, 640)),
          k_((820, 890), (808, 980), (860, 1060), (930, 1130), (1050, 1160), (1150, 1050), (1140, 850)), k_((1050, 1160), (1085, 1220), (1160, 1270), (1290, 1282), (1460, 1330), (1780, 1345))]
LANDS = []
SEAS = [g((110, 268), (225, 272), (225, 298), (110, 292)), g((110, 352), (235, 362), (235, 386), (110, 380)), k_((1035, 590), (1100, 575), (1150, 640), (1166, 740), (1156, 790), (1110, 770), (1050, 760), (1040, 680)), k_((770, 285), (860, 270), (860, 320), (930, 312), (930, 330), (840, 345), (820, 390), (790, 380)), k_((196, 1062), (270, 1050), (330, 1090), (326, 1160), (236, 1168))]
ov = lambda f, z: lambda x, y, w, h: (*f(x, y), w * z, h * z)
go, qo = ov(G, .554), ov(Q, .207)
HILLS = [go(*v) for v in ((330, 110, 180, 60), (860, 280, 330, 130), (980, 230, 60, 220), (720, 150, 110, 50), (110, 730, 60, 150), (180, 1010, 90, 60), (320, 1060, 90, 110), (460, 700, 60, 60), (1010, 545, 240, 60),
                          (1120, 400, 120, 150), (870, 930, 160, 90), (980, 1010, 90, 60), (560, 1090, 110, 60), (800, 1050, 70, 60), (220, 850, 60, 50), (620, 470, 60, 60))] + [
    qo(640, 660, 480, 330), (850, 12, 90, 34), (985, 8, 90, 30), (1040, 120, 44, 70), (1040, 215, 44, 60), (766, 90, 26, 50), (*B(480, 480), 50, 44), (*B(560, 1620), 50, 30)]
SNOWS = []
SNOWFIELD = True
SANDS = [go(*v) for v in ((250, 610, 280, 130), (1010, 560, 250, 130), (1110, 365, 100, 70), (870, 930, 180, 110), (430, 930, 160, 130), (980, 1010, 100, 70), (662, 705, 370, 340), (1000, 1080, 40, 30))] + [qo(300, 340, 320, 260), qo(660, 620, 700, 500), (*B(1420, 540), 70, 60)]
BARE = [go(*v) for v in ((250, 610, 300, 150), (662, 705, 380, 360), (669, 935, 160, 130), (1160, 665, 100, 130), (430, 930, 130, 100))] + [qo(300, 340, 330, 270), (*B(1000, 1000), 60, 50)]
FORESTS = [go(*v) for v in ((890, 500, 130, 90), (700, 1050, 260, 90), (850, 1100, 120, 50), (480, 780, 130, 60), (1120, 800, 160, 70), (500, 420, 160, 60), (230, 900, 100, 60), (1050, 260, 80, 40), (460, 1110, 110, 50))] + [
    qo(1050, 310, 330, 240), qo(1040, 300, 260, 160), qo(330, 1000, 200, 160), qo(1180, 1100, 100, 100), qo(230, 620, 80, 160), qo(620, 1130, 200, 60), (772, 60, 44, 70), (760, 170, 50, 100), (900, 24, 250, 46), (1036, 60, 50, 90), (1036, 170, 50, 90), (1030, 285, 70, 80), (900, 305, 240, 40), (800, 282, 60, 40), (*B(560, 820), 50, 26)]
BIG_PEAKS = [(G(850, 330), [(-46, -6, 74), (52, 0, 78), (4, 8, 112)]), (Q(640, 830), [(-46, 6, 74), (48, 8, 70), (0, 16, 128)])]
PEAK_BEHIND = True
CAP_NEAR = [(G(860, 270), 330), (B(560, 1500), 90)]
CLOUDS = [(90, 60, 260), (1440, 700, 200), (1890, 760, 200), (20, 1290, 240), (1380, 1310, 380), (1880, 1240, 260), (1225, 100, 170), (1900, 120, 170)]
TOWN_STYLE = {k: "none" for k in ("Mesagoza", "Levincia", "Cascarrafa", "Medali", "Porto Marinada", "Montenevera", "Alfornada", "Artazon", "Zapapico", "Cabo Poco", "Cortondo")} | {"Mossui Town": "trad"}
SHIFT = {}


def rules(arr, r, g, b, xx, yy):
    """The tracing picture's flat colours."""
    near = lambda c: np.abs(r - c[0]) + np.abs(g - c[1]) + np.abs(b - c[2]) < 30
    return near((40, 90, 140)), np.zeros(r.shape, bool), near((226, 232, 236))


# ---- the landmarks, each after the photo Scarlet's own map shows of the place ----
GLASS, BLUE, RED, GOLD, PINK, GREEN = (150, 194, 208), (92, 122, 176), (196, 88, 72), (222, 188, 98), (214, 120, 150), (116, 148, 84)
PALE, WOOD, GREY, SLATE, TEAL, PLUM, CREAM, TILE, NAVY = (232, 224, 208), (172, 126, 86), (164, 164, 170), (104, 104, 124), (96, 190, 186), (150, 112, 164), (226, 206, 164), (206, 128, 82), (72, 92, 150)


def box(q, x, y, w, h, col, roof=None, rh=8):
    q.fill([(x - w, y), (x + w, y), (x + w, y - h), (x - w, y - h)], col)
    if roof: q.fill([(x - w - 2, y - h), (x + w + 2, y - h), (x, y - h - rh)], roof)


def ball(q, x, y, r, top=PLUM):
    q.oval(x, y, r, r, WHITE); q.oval(x, y, r, r, top, True, 180, 360); q.line([(x - r, y), (x + r, y)], INK, 255); q.oval(x, y, r * .3, r * .3, WHITE)


@mark(300, 290)
def crater(q):
    """The Great Crater of Paldea: a ring of cliffs round a sea of cloud, Area Zero's glimmer far below."""
    rim = [((x - 662) * .967, (y - 852) * .967) for x, y in ((520, 705), (556, 668), (582, 645), (590, 592), (660, 562), (700, 574), (738, 590), (752, 620), (796, 652), (790, 720), (806, 790), (792, 845), (720, 830), (640, 800),
                                                             (590, 765), (545, 742))]
    c = (-2, -140); to = lambda p, t, dy=0: (c[0] + (p[0] - c[0]) * t, c[1] + (p[1] - c[1]) * t + dy)
    q.fill([to(p, 1.05) for p in rim], (206, 178, 132)); q.fill(rim, (146, 118, 92))
    q.fill([to(p, .9, 9) for p in rim], (112, 98, 96), False)
    for i, p in enumerate(rim):
        n = rim[(i + 1) % len(rim)]
        for t in (0, .33, .66): m = (p[0] + (n[0] - p[0]) * t, p[1] + (n[1] - p[1]) * t); q.line([m, to(m, .88, 7)], (92, 72, 60), 255)
    q.fill([to(p, .8, 14) for p in rim], (206, 218, 216), False)
    for x, y, r in ((-70, -150, 26), (-36, -186, 28), (14, -210, 30), (62, -190, 28), (88, -140, 26), (92, -80, 24), (52, -62, 26), (2, -78, 28), (-44, -106, 28), (-10, -140, 40), (44, -132, 38), (20, -170, 34)):
        q.oval(x, y + 4, r * 1.25, r * .7, (186, 204, 206), False); q.oval(x, y, r * 1.2, r * .62, (240, 240, 232), False)
    for x, y in ((-52, -140), (8, -196), (66, -168), (62, -92), (-6, -104)): q.line([(x - 14, y + 3), (x - 6, y - 3), (x + 4, y - 4), (x + 14, y + 2)], (150, 168, 172), 255)


@mark(150, 120, 1.1)
def academy(q):
    """Mesagoza: walls and tiled roofs climbing to the Academy, its great Poké Ball held between tall spires."""
    q.fill([(-62, 0), (62, 0), (58, -20), (-58, -20)], CREAM); [q.fill([(x - 6, 0), (x + 6, 0), (x + 6, -28), (x - 6, -28)], (212, 186, 142)) for x in (-58, -22, 22, 58)]
    for x in (-58, -22, 22, 58): [q.fill([(x + k - 1.6, -28), (x + k + 1.6, -28), (x + k + 1.6, -31), (x + k - 1.6, -31)], (212, 186, 142)) for k in (-4.4, 0, 4.4)]
    q.oval(0, 0, 8, 14, DARK, True, 180, 360)
    for x, y in ((-46, -18), (-32, -22), (34, -22), (47, -18), (-40, -31), (40, -31)): box(q, x, y, 7, 9, PALE, TILE, 7)
    q.fill([(-34, -34), (34, -34), (34, -52), (-34, -52)], (206, 170, 122)); q.fill([(-37, -51), (37, -51), (31, -58), (-31, -58)], (136, 104, 88))
    for x in range(-28, 32, 8): q.oval(x, -37, 2.4, 7, DARK, False, 180, 360)
    for x, h, w in ((-13, 34, 5), (13, 34, 5), (0, 44, 6)): q.fill([(x - w, -52), (x + w, -52), (x + w - 1, -52 - h * .55), (x - w + 1, -52 - h * .55)], (214, 180, 130)); q.fill([(x - w, -51 - h * .55), (x + w, -51 - h * .55), (x, -56 - h * 1.12)], NAVY)
    ball(q, 0, -72, 9.5); q.fill([(24, -52), (36, -52), (36, -62), (24, -62)], PALE); q.oval(30, -62, 10, 8, GLASS, True, 180, 360)
    q.fill([(-34, -52), (-27, -52), (-28, -68), (-33, -68)], (206, 170, 122)); q.oval(-30.5, -72, 8, 6, GREEN)


@mark(70, 54, 1.0)
def league(q):
    """The Pokémon League: a white hall with slanting horns, dark glass between."""
    q.fill([(-27, 0), (27, 0), (30, -24), (-30, -24)], (226, 230, 236)); q.fill([(-14, 0), (14, 0), (16, -26), (-16, -26)], SLATE); [q.line([(x, -2), (x * 1.15, -24)], WHITE, 255) for x in (-7, 0, 7)]
    q.fill([(-33, -23), (33, -23), (28, -30), (-28, -30)], WHITE); [q.fill([(s * 20, -30), (s * 27, -30), (s * 30, -44)], (214, 220, 230)) for s in (-1, 1)]; ball(q, 0, -31, 6, RED)


@mark(34, 62, 1.05)
def lighthouse(q):
    """Poco Path's lighthouse, red and white under its broad round lamp room."""
    q.fill([(-8, 0), (8, 0), (5.5, -36), (-5.5, -36)], WHITE); [q.fill([(-w, y), (w, y), (w - .6, y - 6), (-w + .6, y - 6)], RED) for y, w in ((-5, 7.4), (-18, 6.6))]
    q.fill([(-12, -36), (12, -36), (9, -41), (-9, -41)], PALE); q.oval(0, -44, 13, 4.4, (214, 206, 200)); q.oval(0, -47, 9, 4, RED); q.line([(0, -50), (0, -56)], INK, 255); q.fill([(-10, 0), (10, 0), (10, -3), (-10, -3)], GREY)


@mark(66, 44, 1.0)
def caboPoco(q):
    """Cabo Poco: Nemona's blue mansion and your own yellow house with its orange roof."""
    q.fill([(-31, -4), (-3, -4), (-3, -20), (-31, -20)], (140, 162, 206)); q.fill([(-33, -19), (-1, -19), (-6, -28), (-28, -28)], NAVY); q.oval(-17, -20, 6, 7, PALE, True, 180, 360); [q.line([(x, -8), (x, -15)], WHITE, 255, 3) for x in (-26, -21, -13, -8)]
    box(q, 15, 0, 13, 12, (240, 216, 140)); q.fill([(0, -11), (30, -11), (24, -20), (6, -20)], TILE); q.fill([(12, 0), (18, 0), (18, -7), (12, -7)], WOOD); [q.fill([(x - 2, -4), (x + 2, -4), (x + 2, -8), (x - 2, -8)], GLASS) for x in (6, 24)]


@mark(82, 48, 1.05)
def cortondo(q):
    """Cortondo: white houses under yellow roofs among the olive trees."""
    for x, y in ((-30, -14), (30, -15), (-36, -1), (36, -2)): q.fill([(x - 1.4, y), (x + 1.4, y), (x + 1, y - 7), (x - 1, y - 7)], WOOD); q.oval(x, y - 10, 6.5, 5, (142, 158, 96)); q.oval(x + 2, y - 9, 1.3, 1.6, (96, 110, 60), False)
    for x, y, w in ((-14, -12, 9), (12, -14, 10), (-18, 0, 9), (4, 0, 11), (21, -1, 7)): box(q, x, y, w, 9, WHITE); q.fill([(x - w - 2, y - 8), (x + w + 2, y - 8), (x + w - 3, y - 16), (x - w + 3, y - 16)], GOLD); q.fill([(x - 2, y), (x + 2, y), (x + 2, y - 5), (x - 2, y - 5)], WOOD)


@mark(78, 62, 1.0)
def artazon(q):
    """Artazon: a white windmill over red-roofed houses, tall sunflowers at the gate."""
    q.fill([(-9, -8), (9, -8), (6, -36), (-6, -36)], PALE); q.fill([(-8, -35), (8, -35), (0, -45)], TILE)
    for a in (35, 125, 215, 305): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); q.fill([(0, -34), (c * 19 - s * 3, -34 + s * 19 + c * 3), (c * 19 + s * 3, -34 + s * 19 - c * 3)], WHITE)
    for x, y in ((-21, -5), (21, -6)): box(q, x, y, 9, 9, CREAM, (190, 100, 84), 8)
    for x, y in ((-31, 0), (-12, 0), (11, 0), (31, 0)): q.line([(x, y), (x, y - 11)], (96, 130, 70), 255, 2); q.oval(x, y - 13, 5, 5, GOLD); q.oval(x, y - 13, 2.2, 2.2, WOOD, False)


@mark(110, 100, 1.0)
def levincia(q):
    """Levincia: blue glass towers over the bay, the round Gym stage on the water before them."""
    for x, y, w, h, c in ((-26, -18, 7, 38, BLUE), (-11, -22, 8, 58, NAVY), (6, -22, 7, 48, (120, 160, 200)), (21, -20, 8, 64, BLUE), (36, -14, 7, 32, (120, 160, 200)), (-40, -12, 7, 22, TEAL)):
        q.fill([(x - w, y), (x + w, y), (x + w, y - h), (x - w + 3, y - h - 5), (x - w, y - h)], c); [q.line([(x - w + 3, y - k), (x + w - 3, y - k)], (206, 226, 238), 255) for k in range(5, h - 2, 7)]
    q.oval(0, -8, 36, 9, (196, 204, 220)); q.oval(0, -9, 27, 6, (104, 170, 176), False); q.oval(0, -9, 14, 4, GOLD); q.line([(-28, -9), (-14, -9)], (196, 204, 220), 255, 3); q.line([(14, -9), (28, -9)], (196, 204, 220), 255, 3)


@mark(64, 48, 1.0)
def zapapico(q):
    """Zapapico: a mining town, its winding wheel over white houses."""
    q.line([(-13, 0), (-4, -34)], WOOD, 255, 4); q.line([(9, 0), (0, -34)], WOOD, 255, 4); q.line([(-9, -14), (6, -14)], WOOD, 255, 3); q.oval(-2, -34, 7, 7, GREY); q.oval(-2, -34, 3, 3, PALE); q.line([(5, -34), (18, -9)], INK, 255)
    for x, y in ((-20, 0), (18, 0)): box(q, x, y, 9, 10, WHITE); q.fill([(x - 11, y - 9), (x + 11, y - 9), (x + 8, y - 14), (x - 8, y - 14)], (188, 160, 122))
    q.oval(0, 0, 6, 9, DARK, True, 180, 360)


@mark(84, 66, 1.05)
def cascarrafa(q):
    """Cascarrafa: tiers of blue-tiled terraces, water spilling from the top."""
    for w, y, h, c in ((37, 0, 14, CREAM), (28, -14, 13, PALE), (19, -27, 12, CREAM), (10, -39, 9, PALE)): q.fill([(-w, y), (w, y), (w - 2, y - h), (-w + 2, y - h)], c); q.fill([(-w - 1, y - h + 1), (w + 1, y - h + 1), (w - 1, y - h - 3), (-w + 1, y - h - 3)], (88, 132, 190))
    q.fill([(-5, -48), (5, -48), (8, 0), (-8, 0)], (140, 204, 222), False); [q.line([(x * .6, -47), (x, -1)], WHITE, 255, 2) for x in (-4, 0, 4)]
    [q.oval(x, y, 2.4, 6, (110, 96, 100), False, 180, 360) for x, y in ((-28, -1), (-18, -1), (18, -1), (28, -1), (-20, -15), (20, -15))]; q.oval(0, -51, 9, 3, (140, 204, 222))


@mark(74, 46, 1.0)
def porto(q):
    """Porto Marinada: the auction hall's red-ribbed roofs, striped stalls along the quay."""
    q.fill([(-27, 0), (27, 0), (27, -12), (-27, -12)], PALE); q.fill([(-31, -11), (31, -11), (0, -34)], (120, 140, 176)); [q.line([(x, -12), (0, -33)], RED, 255, 3) for x in (-30, -10, 10, 30)]; [q.oval(x, 0, 5, 9, GLASS, True, 180, 360) for x in (-14, 0, 14)]
    for x, c in ((-29, RED), (29, BLUE)): q.fill([(x - 7, -6), (x + 7, -6), (x + 5, -13), (x - 5, -13)], c); q.line([(x, -6), (x, -13)], WHITE, 255, 3); q.line([(x - 6, 0), (x - 6, -6)], INK, 255); q.line([(x + 6, 0), (x + 6, -6)], INK, 255)


@mark(82, 58, 1.0)
def medali(q):
    """Medali: tall cream houses round the Treasure Eatery's long tiled front."""
    for x, y, w, h, c in ((-28, -8, 8, 28, CREAM), (-12, -12, 8, 34, PALE), (8, -12, 8, 30, CREAM), (27, -8, 9, 26, PALE)): q.fill([(x - w, y), (x + w, y), (x + w, y - h), (x - w, y - h)], c); q.fill([(x - w - 1.5, y - h + 1), (x + w + 1.5, y - h + 1), (x + w - 3, y - h - 6), (x - w + 3, y - h - 6)], SLATE); [q.fill([(x + k - 1.6, y - j), (x + k + 1.6, y - j), (x + k + 1.6, y - j - 4), (x + k - 1.6, y - j - 4)], GLASS) for k in (-4, 4) for j in range(8, h - 5, 8)]
    q.fill([(-25, 0), (25, 0), (25, -12), (-25, -12)], (240, 232, 214)); q.fill([(-28, -11), (28, -11), (23, -18), (-23, -18)], (110, 80, 72)); q.fill([(-7, -13), (7, -13), (7, -18), (-7, -18)], WOOD); [q.fill([(x - 3, 0), (x + 3, 0), (x + 3, -8), (x - 3, -8)], (246, 206, 110)) for x in (-16, 0, 16)]


@mark(76, 52, 1.05)
def montenevera(q):
    """Montenevera: snowy roofs round Ryme's open-air stage."""
    for x, y in ((-26, -8), (26, -8)): box(q, x, y, 8, 11, (168, 158, 186)); q.fill([(x - 11, y - 10), (x + 11, y - 10), (x, y - 22)], WHITE); q.fill([(x - 2, y), (x + 2, y), (x + 2, y - 5), (x - 2, y - 5)], GOLD)
    q.fill([(-19, 0), (19, 0), (17, -5), (-17, -5)], SLATE); [q.line([(x, -5), (x, -32)], (70, 70, 96), 255, 4) for x in (-16, 16)]; q.fill([(-19, -31), (19, -31), (19, -36), (-19, -36)], (90, 90, 116)); q.oval(0, -30, 11, 3.4, PLUM)
    [q.fill([(s * 16, -31), (s * 23, -29), (s * 22, -17), (s * 16, -19)], PLUM) for s in (-1, 1)]; [q.fill([(x, -28), (x - 5, -6), (x + 5, -6)], (240, 230, 180), False) for x in (-6, 6)]


@mark(78, 58, 1.0)
def alfornada(q):
    """Alfornada: terraces of bright red and orange roofs, the potters' white kiln towers above."""
    q.fill([(-34, 0), (-30, -14), (-16, -26), (14, -27), (30, -14), (34, 0)], (214, 160, 112))
    for x, y in ((-12, -24), (10, -25)): q.fill([(x - 5, y), (x + 5, y), (x + 4, y - 15), (x - 4, y - 15)], WHITE); q.oval(x, y - 15, 5, 5, (232, 136, 84), True, 180, 360)
    for x, y, c in ((-22, -13, RED), (-2, -15, (232, 140, 80)), (19, -13, RED), (-25, 0, (232, 140, 80)), (-9, 0, RED), (8, 0, (232, 140, 80)), (24, 0, RED)): box(q, x, y, 7, 7, CREAM, c, 7)


@mark(56, 34, 1.0)
def rink(q):
    """Glaseado's Gym: the snow slope's rink with its red boards."""
    q.fill([(-24, -2), (4, 0), (24, -10), (-4, -14)], (196, 228, 240)); q.line([(-24, -2), (4, 0), (24, -10), (-4, -14), (-24, -2)], RED, 255, 3); q.fill([(-12, -14), (4, -15), (4, -28), (-12, -28)], WHITE); q.oval(-4, -21, 4, 4, RED)


def base(q, c, d):
    q.line([(-9, 0), (6, -24)], WOOD, 255, 3); q.line([(9, 0), (-6, -24)], WOOD, 255, 3); q.fill([(5, -25), (22, -20), (18, -8), (2, -14)], c); q.fill([(-5, -25), (-22, -20), (-18, -8), (-2, -14)], c)
    q.fill([(12, -20), (15, -15), (9, -14)], d, False); q.fill([(-12, -20), (-15, -15), (-9, -14)], d, False); q.fill([(-11, 0), (11, 0), (7, -5), (-7, -5)], GOLD)


@mark(50, 30, .9)
def segin(q):
    """Team Star's Dark crew: its crossed banners."""
    base(q, (74, 64, 88), GOLD)


@mark(50, 30, .9)
def schedar(q):
    """Team Star's Fire crew."""
    base(q, RED, GOLD)


@mark(50, 30, .9)
def navi(q):
    """Team Star's Poison crew."""
    base(q, (140, 84, 160), PINK)


@mark(50, 30, .9)
def ruchbah(q):
    """Team Star's Fairy crew."""
    base(q, PINK, GOLD)


@mark(50, 30, .9)
def caph(q):
    """Team Star's Fighting crew."""
    base(q, (228, 170, 70), WHITE)


@mark(56, 54, 1.05)
def hall(q):
    """Kitakami Hall: red gates up a stone stair to the shrine under the pines."""
    q.fill([(-9, 0), (9, 0), (5, -26), (-5, -26)], (196, 190, 184)); [q.line([(-8 + k * .5, -4 * k), (8 - k * .5, -4 * k)], (130, 124, 120), 255) for k in range(1, 7)]
    q.fill([(-17, -24), (17, -24), (17, -32), (-17, -32)], PALE); q.fill([(-22, -31), (22, -31), (12, -43), (-12, -43)], RED); q.fill([(-4, -24), (4, -24), (4, -31), (-4, -31)], DARK)
    for y, w in ((-3, 15), (-15, 11)): q.line([(-w, y), (0, y - 17)], RED, 255, 5); q.line([(w, y), (0, y - 17)], RED, 255, 5)
    [q.fill([(x - 7, y), (x + 7, y), (x, y - 20)], (92, 124, 80)) for x, y in ((-22, -8), (22, -8))]


@mark(60, 30, 1.1)
def pool(q):
    """The Crystal Pool in Oni Mountain's crown, shining blue-green."""
    q.oval(0, -11, 24, 9, WHITE); q.oval(0, -11, 17, 6, (110, 214, 208)); q.oval(-3, -12, 8, 2.6, (206, 246, 238), False); [q.fill([(x - 2, y), (x + 2, y), (x, y - 9)], (170, 236, 232)) for x, y in ((-20, -10), (19, -9), (8, -17))]


@mark(74, 44, 1.0)
def plaza(q):
    """The Terarium's central plaza: white block walls with a rainbow sheen."""
    for x, y, w, h, c in ((-24, -6, 8, 18, (226, 214, 240)), (24, -6, 8, 18, (212, 236, 236)), (-9, -9, 8, 26, WHITE), (9, -9, 8, 22, (240, 232, 214)), (-16, 0, 9, 11, WHITE), (16, 0, 9, 11, (244, 222, 232)), (0, 0, 9, 13, WHITE)):
        q.fill([(x - w, y), (x + w, y), (x + w, y - h), (x - w, y - h)], c); [q.fill([(x + k - 1.7, y - h), (x + k + 1.7, y - h), (x + k + 1.7, y - h - 3), (x + k - 1.7, y - h - 3)], c) for k in (-w + 2, 0, w - 2)]
    q.oval(0, 0, 4, 8, PLUM, True, 180, 360)


@mark(390, 384)
def dome(q):
    """The rim of Blueberry Academy's undersea dome, ringing the Terarium."""
    for r in (184, 178): q.line([(math.cos(math.radians(a)) * r, -186 + math.sin(math.radians(a)) * r) for a in range(0, 361, 6)], (150, 200, 214), 255, 3)
    for a in range(0, 360, 30): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); q.oval(c * 181, -186 + s * 181, 5, 5, (92, 132, 186))


MARKS = {k: globals()[k] for k in ("crater academy league lighthouse caboPoco cortondo artazon levincia zapapico cascarrafa porto medali montenevera alfornada rink segin schedar navi ruchbah caph hall pool plaza dome").split()}
LANDMARKS = [("crater", *G(662, 852)), ("academy", *G(669, 968)), ("league", *G(540, 815)), ("lighthouse", *G(735, 1150)), ("caboPoco", *G(690, 1200)), ("cortondo", *G(398, 945)), ("artazon", *G(1045, 912)),
             ("levincia", *G(1160, 705)), ("zapapico", *G(882, 612)), ("cascarrafa", *G(415, 612)), ("porto", *G(142, 555)), ("medali", *G(558, 515)), ("montenevera", *G(765, 268)), ("alfornada", *G(238, 1108)),
             ("rink", *G(812, 350)), ("segin", *G(440, 690)), ("schedar", *G(985, 830)), ("navi", *G(850, 520)), ("ruchbah", *G(610, 85)), ("caph", *G(1215, 392)),
             ("hall", *Q(960, 850)), ("pool", *Q(640, 640)), ("dome", *B(1000, -70)), ("plaza", *B(1000, 960))]
