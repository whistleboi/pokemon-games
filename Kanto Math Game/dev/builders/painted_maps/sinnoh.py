"""Sinnoh, painted in Hisui's style. Its land is Platinum's own Town Map (graphic/tmap_gra.narc), and every place, route and trail stands on its own
square of the game's 30 x 30 world grid (data/tmap_block.dat): kanto_handoff/sinnoh_map_tools/sinnoh_town_map.py writes the tracing picture and
the squares. g(x, y) turns a square into a spot on the picture, so nothing here is placed by eye. The landmarks are sketched from Platinum's own models.
    python dev/builders/painted_map.py sinnoh "<sources>/maps/sinnoh_1024.png" [out.png | --wire]
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from painted_maps.orre import mark, INK, WHITE, SHADE, STONE, DARK

KEY = "SINNOH"
FILE = "graphics/region_maps/sinnoh_painted.jpg"
ART = (1024, 952)
ROUTE_PREFIX = "SINNOH_ROUTE_"
ML, MT, MR, MB = 250, 70, 342, 50
COAST_LEFT = COAST_TOP = COAST_RIGHT = COAST_BOTTOM = True   # (Platinum's map is cut off at its edges: the land closes a little past them)
MIN_BLOB = 900
KEEP = [(810, 630)]   # (Sendoff Spring)


def g(x, y):
    """A square of the world grid -> the middle of it on the tracing picture (32 pixels a square)."""
    return round(32 * x + 48), round(32 * y - 40)


def blob(x, y, w, h, n=14, k=.16):
    """A small piece of land round a square: a little uneven, as a coast is."""
    cx, cy = g(x, y)
    return [(cx + math.cos(t) * w * (1 + k * math.sin(3 * t + x)), cy + math.sin(t) * h * (1 + k * math.cos(2 * t + y))) for t in np.linspace(0, 2 * math.pi, n, False)]


TOWNS = [("Twinleaf Town", 3, 27, "town"), ("Sandgem Town", 5, 26, "town"), ("Jubilife City", 4.5, 23.5, "city"), ("Canalave City", 1, 22.5, "city"),
         ("Oreburgh City", 8.6, 23.2, "city"), ("Floaroma Town", 5, 19.5, "town"), ("Eterna City", 9.4, 16.3, "city"), ("Hearthome City", 14.5, 21.5, "city"),
         ("Solaceon Town", 17.5, 20, "town"), ("Celestic Town", 14, 16, "town"), ("Veilstone City", 21.5, 18.5, "city"), ("Pastoria City", 18.6, 25.6, "city"),
         ("Sunyshore City", 26.5, 23.5, "city"), ("Snowpoint City", 11, 6.5, "town"), ("Fight Area", 19.5, 13, "town"), ("Survival Area", 20, 10, "town"),
         ("Resort Area", 25, 14, "town")]
PLACES = [(n, *g(x, y), k) for n, x, y, k in TOWNS]
# (names for the places the story turns on; the Windworks, Ironworks and Lost Tower have their buildings, and their names when pointed at)
SPOTS = [(n, *g(x, y), *key) for n, x, y, *key in (
    ("Pok\u00e9mon League", 26, 17.2), ("Lake Verity", 1.5, 25.6), ("Lake Valor", 21.2, 23.6), ("Lake Acuity", 9.4, 6.4), ("Mt. Coronet", 12.4, 14.6), ("Eterna Forest", 6.6, 16.4),
    ("Iron Island", 3, 15), ("Great Marsh", 18.5, 24.2), ("Stark Mountain", 23, 7), ("Battle Frontier", 22, 11.3),
    ("Fullmoon Island", 1, 8, "FULLMOON_ISLAND"), ("Newmoon Island", 4, 8, "NEWMOON_ISLAND"),
    ("Flower Paradise", 28, 6, "FLOWER_PARADISE"), ("Sendoff Spring", 25.6, 20.3, "SENDOFF_SPRING"))]

AT = {   # (each on its own square)
    "TWINLEAF_TOWN": (3, 27), "SANDGEM_TOWN": (5, 26), "JUBILIFE_CITY": (4.5, 23.5), "CANALAVE_CITY": (1, 22.5), "OREBURGH_CITY": (8.6, 23.2), "FLOAROMA_TOWN": (5, 19.5),
    "ETERNA_CITY": (9.4, 16.3), "HEARTHOME_CITY": (14.5, 21.5), "SOLACEON_TOWN": (17.5, 20), "CELESTIC_TOWN": (14, 16), "VEILSTONE_CITY": (21.5, 18.5), "PASTORIA_CITY": (18.6, 25.6),
    "SUNYSHORE_CITY": (26.5, 23.5), "SNOWPOINT_CITY": (11, 6.5), "FIGHT_AREA": (19.5, 13), "SURVIVAL_AREA": (20, 10), "RESORT_AREA": (25, 14), "SINNOH_POKEMON_LEAGUE": (26, 17),
    "LAKE_VERITY": (1.4, 25.4), "VERITY_LAKEFRONT": (2.4, 26.1), "LAKE_VALOR": (21.2, 23.3), "VALOR_LAKEFRONT": (22, 24.1), "LAKE_ACUITY": (9.3, 6.3), "ACUITY_LAKEFRONT": (9.9, 7.2),
    "MT_CORONET_BASE": (11, 21), "SPEAR_PILLAR": (12.4, 14), "ETERNA_FOREST": (6.6, 16.3), "ETERNA_FOREST_OUTSKIRTS": (6.2, 17.2), "OLD_CHATEAU": (7.4, 15.6), "FLOAROMA_MEADOW": (4.6, 18.7),
    "FUEGO_IRONWORKS": (4.7, 17.6), "VALLEY_WINDWORKS": (7.4, 20), "RAVAGED_PATH": (4.2, 21.9), "OREBURGH_GATE": (7, 23.6), "OREBURGH_MINE": (8.8, 24.4), "WAYWARD_CAVE": (9.9, 19.4),
    "ETERNA_GALACTIC_BUILDING": (9.8, 15.4), "GALACTIC_WAREHOUSE": (20.6, 17.8), "TEAM_GALACTIC_HQ": (22, 17.6), "MANIAC_TUNNEL": (22.9, 20), "LOST_TOWER": (17.8, 21.4),
    "SOLACEON_RUINS": (18.5, 19.8), "TROPHY_GARDEN": (13.4, 23.8), "GREAT_MARSH": (18.5, 24.3), "SENDOFF_SPRING": (23.4, 21.6), "TURNBACK_CAVE": (24.1, 21), "VICTORY_ROAD_SINNOH": (26, 18.2),
    "SNOWPOINT_TEMPLE": (11, 5.4), "IRON_ISLAND": (3, 15), "FULLMOON_ISLAND": (1, 8), "NEWMOON_ISLAND": (4, 8), "FLOWER_PARADISE": (28, 6), "STARK_MOUNTAIN": (23, 7), "SINNOH_BATTLE_FRONTIER": (20.8, 12),
    "SINJOH_CABIN": (14, 17.6)}
ROUTE = {   # (each route at the middle of its own trail)
    201: (4, 26), 202: (5, 25), 203: (6, 23), 204: (5, 21.2), 205: (6, 18.4), 206: (9, 19), 207: (9.8, 22), 208: (12.8, 22), 209: (16.6, 22), 210: (17, 17), 211: (11.2, 16),
    212: (14.4, 26), 213: (20.6, 25.5), 214: (22, 20.9), 215: (19, 18), 216: (10.5, 12), 217: (9, 9.5), 218: (2.6, 23), 219: (5, 27), 220: (5.7, 28), 221: (8, 28), 222: (24, 24), 223: (26, 20.5),
    224: (27.6, 15.9), 225: (19, 11.2), 226: (21.8, 10), 227: (23, 8.6), 228: (24, 11.5), 229: (24.2, 13), 230: (22, 13)}
POINTS = {k: g(*v) for k, v in AT.items()} | {f"SINNOH_ROUTE_{k}": g(*v) for k, v in ROUTE.items()}
# (Grand Underground, the Distortion World, the Hall of Origin and the rift's Spear Pillar are under, beyond or above the map: on none of the squares)
VIEW_KEYS = ["GRAND_UNDERGROUND", "DISTORTION_WORLD", "HALL_OF_ORIGIN", "SPEAR_PILLAR_RIFT"]
ROUTE_AT = {k: g(*v) for k, v in ROUTE.items() if k in (*range(201, 219), 221, 222)}   # (the roamers' routes: src/world/roamers.py)

path = lambda *pts: [g(*p) for p in pts]
ROUTES = [
    path((3, 27), (3, 26), (5, 26)), path((3, 26), (2.4, 26.1)), path((5, 26), (5, 24.6), (4.5, 23.5)), path((4.5, 23.5), (6, 23), (8.6, 23.2)),
    path((4.5, 23.5), (5, 22.4), (5, 19.5)), path((5, 19.5), (6, 19.8), (6, 18), (6.4, 17), (7.2, 16.1), (9.4, 16.3)), path((6, 19.8), (7.4, 20.1)),
    path((9.4, 16.3), (9, 17.6), (9, 22), (8.6, 23.2)), path((9, 22), (12, 22), (14.5, 21.5)), path((14.5, 21.5), (16, 22), (17, 22), (17, 20.8), (17.5, 20)),
    path((17.5, 20), (17, 19), (17, 16), (14, 16)), path((9.4, 16.3), (11.4, 16.1), (14, 16)), path((14.5, 21.5), (14, 22.8), (14, 26), (17, 26), (18.6, 25.6)),
    path((18.6, 25.6), (20, 25.6), (22, 25.4), (22.4, 24)), path((21.5, 18.5), (22, 20), (22, 22), (22.4, 24)), path((22.4, 24), (25, 24), (26.5, 23.5)),
    path((17, 18), (21.5, 18.5)), path((11, 12), (9, 12), (9, 7.6), (10, 7.1), (11, 6.5)), path((6.8, 28), (9.2, 28)),
    path((4.5, 23.5), (3.2, 23)), path((2, 23), (1, 22.5)), path((26, 17), (27, 17), (27.2, 16), (28, 15)),
    path((19.5, 13), (19, 12), (19, 10.4), (20, 10)), path((19.5, 13), (20.8, 12.1)), path((23, 10), (23, 7.4)), path((23, 10), (24, 10), (24, 13), (25, 14))]
SEA_ROUTES = [path((3.2, 23), (2, 23)), path((5, 26), (5, 28), (6.8, 28)), path((26.5, 23.5), (26, 22.4), (26, 17.6)), path((20, 10), (23, 10)), path((19.5, 13), (24, 13))]
RIVERS = []
LANDS = [blob(1, 22.6, 40, 50), blob(26, 17.4, 44, 46), blob(27, 16.4, 34, 34), blob(25.1, 14, 44, 36), blob(8, 28, 70, 30), blob(22.4, 24.6, 40, 34),
         blob(1, 8, 26, 20), blob(4, 8, 27, 19), blob(28, 6, 24, 19), blob(3, 15, 34, 30), blob(26.6, 23.5, 50, 38), blob(28, 15, 34, 28), blob(22.2, 17.6, 52, 34), blob(20.8, 12, 40, 26), blob(21.2, 25.2, 56, 26), blob(27.6, 23.6, 34, 34)]
# the three lakes, as large as the map draws them (Platinum's towns' squares half cover two of them)
SEAS = [   # (and the edges Platinum's map cuts off, rounded into capes)
        blob(1.3, 25.3, 25, 20, k=.08), blob(21.1, 23.3, 27, 20, k=.08), blob(9.2, 6.2, 24, 18, k=.08),
        [(300, 935), (380, 948), (412, 972), (452, 992), (490, 976), (516, 948), (640, 935), (640, 1040), (300, 1040)],   # (the south cape)
        [(150, -80), (204, 20), (222, -22), (252, -46), (296, -56), (340, -44), (372, -20), (400, 30), (460, -80)],   # (the north cape)
        [(620, -80), (668, 10), (684, -26), (712, -44), (742, -34), (762, 6), (820, -80)],   # (above Stark Mountain)
        [(-120, 500), (12, 552), (-18, 580), (-34, 628), (-30, 690), (-44, 730), (-26, 790), (-10, 832), (10, 850), (-120, 900)],   # (west of Lake Verity)
        [(1130, 330), (1010, 372), (1040, 396), (1046, 420), (1010, 446), (1130, 480)]]
HILLS = []
FORESTS = [(*g(6.5, 16.4), 100, 90), (*g(13.6, 24.2), 50, 90), (*g(23.6, 21.4), 110, 90), (*g(16, 19), 60, 90), (*g(19.8, 21.6), 90, 80), (*g(16.2, 24.2), 70, 90), (*g(20.2, 20.8), 90, 70), (*g(6.9, 21.4), 70, 50), (*g(19.4, 17), 110, 40),
           (*g(2.6, 24.8), 60, 40), (*g(11.4, 26.4), 90, 80), (*g(6.8, 25.6), 60, 60), (*g(10, 9.6), 50, 90), (*g(7.4, 9), 50, 130), (*g(21.6, 7.6), 60, 90), (*g(25.4, 11), 30, 60)]
SNOWFIELD = True   # (the north's snow lies on flat land too, with snowy pines: Routes 216 and 217, Lake Acuity, Snowpoint)
CLOUDS = [(150, 60, 360), (980, 30, 300), (1800, 70, 360), (170, -70, 400), (1240, -40, 300), (1780, -90, 420), (40, 640, 200)]
TOWN_STYLE = {"Jubilife City": "block", "Veilstone City": "block", "Celestic Town": "trad"}
NAME_SIZE = .84   # (18 towns on narrow land)
SHIFT = {"Sandgem Town": (118, -14), "Oreburgh City": (84, -34)}   # (beside their houses: Twinleaf's name needs the room below)
EXTRA_LABELS = []
BIG_PEAKS = [(g(12.5, 14.9), [(-118, -30, 96), (124, -26, 104), (0, 0, 196)])]   # (Mt. Coronet)
PEAK_BEHIND = True
CAP_NEAR = [(g(12.5, 14.5), 330)]


def rules(a, r, gr, b, xx, yy):
    """The tracing picture's flat colours: blue sea and lakes, brown mountains. The snow is the north of the mainland, by the grid: from Route 216 up."""
    line = 384 + 26 * np.sin(xx / 61) + 12 * np.sin(xx / 23)
    return b > gr, r > gr + 20, (yy < line) & (xx < 610)


# ---- the landmarks, each sketched from Platinum's own model of it ----
BLUE, GLASS, GOLD, RED = (98, 128, 168), (150, 190, 204), (222, 186, 82), (188, 96, 78)


@mark(60, 104)
def tv(p):
    """Jubilife TV: a stepped tower of blue glass, its aerial on top."""
    for y0, y1, w in ((0, -40, 17), (-40, -62, 13), (-62, -74, 8)):
        p.fill([(-w, y0), (w, y0), (w - 1, y1), (-w + 1, y1)], GLASS if w > 10 else BLUE); p.fill([(w * .35, y0), (w, y0), (w - 1, y1), (w * .35, y1)], BLUE, False)
        for y in range(int(y1) + 7, int(y0) - 3, 8): p.line([(-w + 1, y), (w - 1, y)], INK, 130)
        p.fill([(-w - 3, y1), (w + 3, y1), (w, y1 - 4), (-w, y1 - 4)], (72, 100, 140))
    p.line([(0, -76), (0, -102)], (72, 100, 140), 255, 3); p.line([(-5, -86), (5, -86)]); p.fill([(-5, 0), (5, 0), (5, -9), (-5, -9)], GOLD)


@mark(96, 64)
def mine(p):
    """The Oreburgh Mine: a coal heap, and conveyors on red girders up to the works."""
    p.fill([(-44, 0), (-36, -20), (-26, -26), (-15, -19), (-6, 0)], (108, 98, 94)); p.line([(-34, -16), (-28, -6)]); p.line([(-22, -20), (-16, -4)])
    p.fill([(18, -24), (44, -24), (44, -44), (18, -44)], (216, 198, 158))
    for x in (22, 31, 40): p.fill([(x - 3, -44), (x + 3, -44), (x + 3, -58), (x - 3, -58)], WHITE); p.line([(x - 3, -52), (x + 3, -52)], RED, 255, 3)
    for x, h in ((2, 14), (22, 26), (38, 26)):
        p.line([(x - 4, 0), (x - 3, -h)], RED, 255, 2); p.line([(x + 4, 0), (x + 3, -h)], RED, 255, 2); p.line([(x - 4, -2), (x + 3, -h * .5), (x - 3, -h)], RED, 255)
    p.fill([(-8, -8), (-6, -14), (40, -34), (42, -27)], (84, 140, 152)); p.line([(-6, -11), (40, -31)])


@mark(104, 78)
def windworks(p):
    """The Valley Windworks: white turbines round a small hall under a glass dome."""
    p.fill([(-14, 0), (14, 0), (14, -20), (-14, -20)], (206, 140, 104)); p.fill([(-17, -20), (17, -20), (15, -26), (-15, -26)], (226, 200, 136)); p.oval(0, -26, 11, 11, (206, 220, 224), True, 180, 360)
    p.fill([(-4, 0), (4, 0), (4, -11), (-4, -11)], DARK)
    for x, y, h, a in ((-38, 0, 50, 20), (38, -2, 54, 75), (-22, -20, 40, 50), (27, -24, 36, 5)):
        p.fill([(x - 3, y), (x + 3, y), (x + 1.5, y - h), (x - 1.5, y - h)], WHITE)
        for q in range(3):
            t = math.radians(a + 120 * q); c, s = math.cos(t), math.sin(t); r = h * .46
            p.fill([(x, y - h), (x + c * r * .4 - s * 3.4, y - h + s * r * .4 + c * 3.4), (x + c * r, y - h + s * r)], (240, 240, 232))
        p.oval(x, y - h, 2.6, 2.6, BLUE)


@mark(76, 60)
def ironworks(p):
    """The Fuego Ironworks: a long brick hall of three gables, a chimney on each."""
    for x in (-20, 0, 20): p.fill([(x - 5, -32), (x + 5, -32), (x + 5, -52), (x - 5, -52)], (138, 128, 126)); p.fill([(x - 7, -52), (x + 7, -52), (x + 6, -56), (x - 6, -56)], (104, 96, 96))
    p.fill([(-31, 0), (31, 0), (31, -20), (-31, -20)], (214, 180, 134))
    for x in (-20, 0, 20): p.fill([(x - 12, -19), (x + 12, -19), (x, -37)], (122, 112, 112)); p.fill([(x - 8, -19), (x + 8, -19), (x, -31)], (226, 192, 120)); p.line([(x - 3, -22), (x + 3, -22)])
    p.fill([(-8, 0), (8, 0), (8, -13), (-8, -13)], DARK)
    for x in (-24, -16, 17, 25): p.fill([(x - 3, -6), (x + 3, -6), (x + 3, -12), (x - 3, -12)], WHITE)
    p.line([(-31, -14), (-31, 0)], RED, 255, 3); p.line([(31, -14), (31, 0)], RED, 255, 3)


@mark(52, 86)
def galactic(p):
    """Team Galactic's Eterna Building: a grey tower on a blue foot, a gold ring round its white head."""
    p.fill([(-19, 0), (19, 0), (17, -18), (-17, -18)], (74, 88, 132)); p.fill([(-5, 0), (5, 0), (5, -12), (-5, -12)], GOLD)
    p.fill([(-12, -18), (12, -18), (10, -46), (-10, -46)], (150, 148, 150)); p.fill([(3, -18), (12, -18), (10, -46), (3, -46)], (116, 114, 120), False)
    for y in (-25, -32, -39): p.line([(-10, y), (10, y)], INK, 150)
    p.oval(0, -50, 23, 8, GOLD); p.oval(0, -53, 15, 6, (246, 220, 130), False); p.oval(0, -58, 13, 12, WHITE); p.line([(-12, -58), (12, -58)], BLUE, 255, 2); p.line([(0, -70), (0, -80)])


@mark(82, 52)
def contest(p):
    """Hearthome's Contest Hall: a round sandstone hall under a white ribbed dome."""
    p.fill([(-37, -20), (-33, -3), (-14, 2), (14, 2), (33, -3), (37, -20)], (212, 184, 134)); p.oval(0, -21, 37, 9, (226, 200, 150))
    p.fill([(math.cos(t) * 32, -23 - math.sin(t) * 24) for t in np.linspace(0, math.pi, 20)], (238, 236, 230))
    for k in (-.75, -.35, .1, .5, .85): p.line([(32 * k, -23), (24 * k, -36), (0, -47)], INK, 120)
    p.fill([(-6, 2), (6, 2), (6, -11), (-6, -11)], BLUE)
    for x in (-28, -18, 18, 28): p.oval(x, -7, 3, 5, (176, 142, 98))


@mark(38, 74)
def lost_tower(p):
    """The Lost Tower: a tall pale obelisk with dark windows, on its stone foot."""
    p.fill([(-15, 0), (15, 0), (13, -9), (-13, -9)], (172, 166, 160)); p.fill([(-9, -9), (9, -9), (6, -54), (-6, -54)], (222, 218, 208)); p.fill([(2, -9), (9, -9), (6, -54), (2, -54)], (178, 174, 170), False)
    p.fill([(-7, -54), (7, -54), (0, -72)], (206, 202, 194))
    for y in (-20, -32, -44): p.fill([(-3, y), (2, y), (2, y - 6), (-3, y - 6)], DARK)
    p.fill([(-4, 0), (4, 0), (4, -8), (-4, -8)], DARK)


@mark(48, 46)
def shrine(p):
    """Celestic's shrine: a small wooden hall, its red gable with crossed beams."""
    p.fill([(-13, 0), (13, 0), (13, -16), (-13, -16)], (176, 132, 88)); p.fill([(-7, 0), (7, 0), (7, -12), (-7, -12)], (214, 172, 106)); p.line([(0, 0), (0, -12)])
    p.fill([(-21, -11), (0, -34), (21, -11), (16, -9), (0, -25), (-16, -9)], RED); p.fill([(-13, -14), (13, -14), (0, -26)], (150, 104, 74))
    p.line([(-5, -28), (6, -42)], (206, 122, 98), 255, 3); p.line([(5, -28), (-6, -42)], (206, 122, 98), 255, 3)


@mark(88, 76)
def hq(p):
    """Team Galactic's Veilstone HQ: blue blocks, a white dome between them, a gold arch over it all."""
    p.fill([(math.cos(t) * 27, -36 - math.sin(t) * 34) for t in np.linspace(-.1, math.pi + .1, 22)] + [(math.cos(t) * 20, -36 - math.sin(t) * 27) for t in np.linspace(math.pi + .1, -.1, 22)], GOLD)
    p.fill([(math.cos(t) * 19, -30 - math.sin(t) * 25) for t in np.linspace(0, math.pi, 18)], (228, 234, 232)); p.line([(-10, -31), (-5, -53)], INK, 120); p.line([(10, -31), (5, -53)], INK, 120); p.oval(0, -42, 4, 4, GOLD)
    p.fill([(-30, 0), (30, 0), (30, -30), (-30, -30)], (74, 92, 146))
    for s in (-1, 1): p.fill([(22 * s, 0), (38 * s, 0), (38 * s, -42), (22 * s, -42)], (88, 106, 160)); p.fill([(20 * s, -42), (40 * s, -42), (38 * s, -46), (22 * s, -46)], (150, 150, 158))
    for y in (-12, -20, -28, -36):
        for s in (-1, 1): p.line([(25 * s, y), (35 * s, y)], (214, 224, 232), 255, 2)
    for y in (-18, -25): p.line([(-18, y), (18, y)], (214, 224, 232), 255, 2)
    for x in (-8, 8): p.fill([(x - 5, 0), (x + 5, 0), (x + 4, -11), (x - 4, -11)], GOLD); p.fill([(x - 3, 0), (x + 3, 0), (x + 2, -8), (x - 2, -8)], GLASS, False)


@mark(84, 52)
def bridge(p):
    """Canalave's drawbridge over its canal: two wooden gates, their beams reaching out to lift the deck."""
    p.fill([(-22, 2), (22, 2), (22, -8), (-22, -8)], (120, 176, 186)); p.fill([(-24, -8), (24, -8), (24, -14), (-24, -14)], (186, 134, 86))
    for x in (-14, -4, 6, 16): p.line([(x, -8), (x, -14)], INK, 150)
    for s in (-1, 1):
        for x in (24, 31): p.fill([(x * s - 2, 0), (x * s + 2, 0), (x * s + 2, -36), (x * s - 2, -36)], (164, 110, 68))
        p.fill([(6 * s, -40), (40 * s, -34), (40 * s, -38), (6 * s, -44)], (190, 136, 84)); p.line([(7 * s, -41), (5 * s, -14)]); p.line([(25 * s, -24), (31 * s, -16)])


@mark(60, 58)
def marsh(p):
    """The Great Marsh's gate: a round lookout of glass over the way in."""
    p.fill([(-20, 0), (20, 0), (18, -24), (-18, -24)], (134, 158, 126)); p.fill([(-9, 0), (9, 0), (9, -18), (-9, -18)], DARK); p.line([(-9, -4), (9, -4)], (200, 200, 190), 255, 2)
    p.oval(0, -26, 23, 6, (110, 132, 116)); p.fill([(-20, -27), (20, -27), (22, -40), (-22, -40)], GLASS); p.oval(0, -41, 23, 7, (118, 164, 124))
    for x in (-13, -5, 4, 12): p.line([(x, -28), (x * 1.1, -39)], INK, 150)
    for x, h in ((-27, 14), (-24, 19), (25, 16), (28, 11)): p.line([(x, 0), (x + 1, -h)], (96, 128, 70), 255, 2)


@mark(52, 96)
def light(p):
    """The Vista Lighthouse: a white and red tower, its glass head wide and blue."""
    p.fill([(-17, 0), (17, 0), (13, -12), (-13, -12)], (196, 188, 178)); p.fill([(-11, -12), (11, -12), (7, -58), (-7, -58)], (240, 236, 226))
    p.fill([(-10, -20), (10, -20), (9, -32), (-9, -32)], RED); p.fill([(-8.5, -43), (8.5, -43), (7.5, -54), (-7.5, -54)], RED); p.fill([(3, -12), (11, -12), (7, -58), (3, -58)], (184, 160, 150), False)
    p.oval(0, -60, 17, 5, SHADE); p.fill([(-15, -61), (15, -61), (18, -74), (-18, -74)], GLASS); p.oval(0, -75, 19, 5, BLUE); p.fill([(-12, -77), (12, -77), (0, -88)], BLUE); p.line([(0, -88), (0, -94)])
    for x in (-8, 0, 8): p.line([(x, -62), (x * 1.2, -73)], INK, 150)


@mark(104, 130)
def league(p):
    """The Pokemon League: a pale cathedral with tall red spires, high over its waterfall."""
    p.fill([(-44, 0), (-47, -22), (-38, -46), (38, -46), (47, -22), (44, 0)], (178, 142, 112)); p.fill([(20, 0), (22, -46), (38, -46), (47, -22), (44, 0)], (146, 112, 90), False)
    for y in (-14, -30): p.line([(-45, y), (-14, y + 3)], INK, 170); p.line([(14, y + 3), (45, y)], INK, 170)
    p.fill([(-13, 1), (13, 1), (12, -46), (-12, -46)], (136, 192, 204))
    for x in (-8, -2, 4, 9): p.line([(x, -44), (x, -2)], (226, 240, 240), 255, 1)
    p.fill([(-42, -45), (42, -45), (36, -52), (-36, -52)], (134, 160, 96))
    for x, w, h, r in ((-20, 8, 30, 34), (20, 8, 30, 34), (0, 8, 36, 40)):
        p.fill([(x - w, -50), (x + w, -50), (x + w, -50 - h), (x - w, -50 - h)], (216, 210, 204)); p.fill([(x - w - 1, -50 - h), (x + w + 1, -50 - h), (x, -50 - h - r)], (198, 104, 92)); p.line([(x + 2, -52 - h), (x, -46 - h - r * .7)], INK, 140)
        p.fill([(x - 2, -60 - h * .4), (x + 2, -60 - h * .4), (x + 2, -50 - h * .8), (x - 2, -50 - h * .8)], DARK)
    p.fill([(-28, -49), (28, -49), (28, -68), (0, -78), (-28, -68)], (228, 222, 214)); p.oval(0, -66, 5, 5, (126, 206, 198)); p.fill([(-6, -49), (6, -49), (5, -58), (-5, -58)], DARK)
    for x in (-21, -14, 14, 21): p.fill([(x - 2, -52), (x + 2, -52), (x + 2, -62), (x, -65), (x - 2, -62)], (138, 126, 122))


@mark(70, 46)
def temple(p):
    """The Snowpoint Temple: a low old hall of pale stone, snow along its roof."""
    p.fill([(-28, 0), (28, 0), (26, -5), (-26, -5)], (188, 190, 192)); p.fill([(-23, -5), (23, -5), (22, -22), (-22, -22)], (168, 174, 180)); p.fill([(-7, -5), (7, -5), (6, -18), (-6, -18)], DARK)
    for x in (-17, -11, 11, 17): p.fill([(x - 2, -5), (x + 2, -5), (x + 2, -22), (x - 2, -22)], (214, 218, 220))
    p.fill([(-30, -22), (30, -22), (22, -31), (-22, -31)], (150, 158, 168)); p.fill([(-29, -24), (-22, -33), (22, -33), (29, -24), (18, -27), (6, -25), (-8, -27), (-18, -25)], (246, 248, 248))


@mark(60, 90)
def frontier(p):
    """The Battle Frontier: the Battle Tower, grey glass between brick-red sides, two masts on top."""
    p.fill([(-24, 0), (24, 0), (20, -12), (-20, -12)], (96, 168, 166)); p.fill([(-19, -10), (19, -10), (21, -66), (-21, -66)], (176, 172, 178))
    for s in (-1, 1): p.fill([(14 * s, -10), (19 * s, -10), (21 * s, -70), (16 * s, -70)], RED); p.line([(18 * s, -70), (19 * s, -86)], INK, 240, 2)
    p.fill([(-4, -14), (4, -14), (4.5, -64), (-4.5, -64)], WHITE)
    for y in range(-60, -14, 7): p.line([(-12, y), (12, y)], INK, 150)
    p.fill([(-5, 2), (5, 2), (4, -10), (-4, -10)], (226, 220, 210))


@mark(66, 56)
def iron_isle(p):
    """Iron Island: a stepped brown rock, stairs up it, the blue-roofed hut."""
    for y0, y1, w0, w1, c in ((0, -14, 29, 26, 0), (-14, -28, 22, 19, 8), (-28, -40, 14, 11, 16)):
        p.fill([(-w0 + 4, y0), (w0, y0), (w1, y1), (-w1 + 4, y1)], (176 + c, 136 + c, 110 + c)); p.fill([(w0 * .5, y0), (w0, y0), (w1, y1), (w1 * .5, y1)], (142 + c, 106 + c, 86 + c), False); p.line([(-w1 + 6, y1 + 5), (w1 - 3, y1 + 5)], INK, 140)
    p.fill([(1, -1), (7, -1), (7, -27), (1, -27)], (222, 210, 176))
    for y in range(-24, -2, 4): p.line([(1, y), (7, y)], INK, 150)
    p.fill([(-17, -14), (-6, -14), (-6, -21), (-17, -21)], WHITE); p.fill([(-19, -21), (-4, -21), (-7, -27), (-16, -27)], (70, 84, 150))


@mark(58, 50)
def chateau(p):
    """The Old Chateau: a shut-up old mansion among the trees."""
    p.fill([(-22, 0), (22, 0), (22, -18), (-22, -18)], (168, 146, 120)); p.fill([(-26, -17), (26, -17), (19, -29), (-19, -29)], (96, 82, 84))
    for x in (-15, 15): p.fill([(x - 7, -18), (x + 7, -18), (x, -36)], (112, 94, 94)); p.fill([(x - 2, -20), (x + 2, -20), (x + 2, -26), (x - 2, -26)], DARK)
    p.fill([(-4, 0), (4, 0), (4, -11), (-4, -11)], DARK)
    for x in (-15, -9, 10, 16): p.fill([(x - 2, -6), (x + 2, -6), (x + 2, -12), (x - 2, -12)], (90, 80, 84))


@mark(26, 20)
def lake_isle(p):
    """The cavern in the middle of each of the three lakes."""
    p.fill([(-10, 1), (-7, -8), (-1, -13), (6, -9), (10, 1)], (166, 150, 128)); p.fill([(-3, 1), (3, 1), (2, -6), (-2, -6)], DARK)


MARKS = {"tv": tv, "mine": mine, "windworks": windworks, "ironworks": ironworks, "galactic": galactic, "contest": contest, "lost_tower": lost_tower, "shrine": shrine, "hq": hq,
         "bridge": bridge, "marsh": marsh, "light": light, "league": league, "temple": temple, "frontier": frontier, "iron_isle": iron_isle, "chateau": chateau, "lake_isle": lake_isle}
LANDMARKS = [(k, *g(x, y)) for k, x, y in (
    ("tv", 3.2, 23.2), ("mine", 8.9, 25.4), ("windworks", 8, 20.1), ("ironworks", 4.3, 17.7), ("galactic", 10.6, 15.6), ("contest", 14.5, 20.4), ("lost_tower", 18.1, 21.7),
    ("shrine", 14.4, 14.9), ("hq", 22.4, 17.3), ("bridge", 1, 21.4), ("marsh", 18.6, 24.4), ("light", 27.8, 23.6), ("league", 26, 17.7), ("temple", 11, 5.4), ("frontier", 20.9, 12.2),
    ("iron_isle", 3, 15.5), ("chateau", 7.6, 15.6), ("lake_isle", 1.3, 25.4), ("lake_isle", 21.1, 23.4), ("lake_isle", 9.2, 6.3), ("volcano", 23, 7.3), ("cave", 7, 24), ("cave", 10.4, 19.6),
    ("ruins", 18.8, 19.7), ("cave", 23.3, 19.8))]
