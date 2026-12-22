"""The Decolore Islands, painted in Hisui's style. No game or show ever mapped them: these are our own islands, each in the true shape it
is walked in (its coast, high ground and buildings are its plan's: kanto_handoff/decolore_map_tools/<island>.py, in tiles). They lie in a
ring the show and its fans never drew either (its one view of them, in the ending "Summerly Slope", is of wooded islands scattered round open
water, islets beside them): Jordan 12-21, "more circular would be more interesting". Paladin Island and its Tournament lie in the middle. The tracing copy stays outside the repo:
    python dev/builders/painted_maps/decolore.py "<sources>/maps/decolore_1024.png"
    python dev/builders/painted_map.py decolore "<sources>/maps/decolore_1024.png" [out.png | --wire]
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from painted_maps.orre import mark as _mark, WHITE, DARK

KEY = "DECOLORE"
FILE = "graphics/region_maps/decolore_painted.jpg"
ART = (1024, 652)
ROUTE_PREFIX = "UNOVA_ROUTE_"
ML = MR = 6
MT = MB = 6
MIN_BLOB = 0
TREES = "palm"
LANES_AT_SEA = True
NAME_SIZE = .84
CLEAR = True
Z = 1.3   # (tracing pixels to a tile)

def mark(w, h, scale=1.0):
    return _mark(w, h, scale * 1.5)   # (small islands, big sketches: an old sailor's map)


# island: its middle on the map, its size in tiles, its coast (and islets), its high rock, its water
ISLES = {
    "honey": (948, 212, 68, 96,
        [[(53.5, 66), (51.5, 73), (49, 80), (44, 84), (38, 86), (30, 86.5), (22, 85), (17, 81), (14, 75), (13, 66), (13.5, 58), (12, 51), (9, 44), (6, 36), (5, 26), (7, 16), (12, 8), (20, 5), (30, 6), (38, 7.5), (46, 5), (54, 6), (60, 10), (63, 18), (63, 28), (60, 36), (57, 43), (55.5, 50), (55, 58)]],
        [[(17.5, 50), (14, 42), (12, 34), (11.5, 24), (14.5, 15), (21, 11), (28, 11.5), (32, 16), (32, 24), (32.5, 33), (35.5, 40), (38, 47), (37.5, 56.5), (36, 59), (28, 59.5), (20, 59.5), (18, 57)]], []),
    "scalchop": (812, 104, 84, 96,
        [[(6.5, 65), (5, 62), (3, 58.5), (2, 55), (1.5, 52), (1, 48.5), (1.5, 45), (2, 42.5), (3, 39.5), (4.5, 37), (6.5, 35), (8.5, 33), (10.5, 31), (12, 27.5), (13.5, 24), (15, 21), (17.5, 18), (20, 15.5), (23, 13.5), (26, 12), (29, 11.5), (32.5, 11), (36, 11), (39, 11.5), (42.5, 12), (46, 11), (49, 11), (52.5, 11), (56, 11.5), (59, 12.5), (62, 14.5), (65, 16.5), (67, 19), (69.5, 22), (71, 25), (72.5, 28.5), (74, 32), (76, 33.5), (78, 35.5), (80, 38), (81.5, 40.5), (82.5, 43), (83, 46), (83, 49.5), (82.5, 53), (81.5, 56), (80.5, 59.5), (78.5, 63), (58, 75), (55, 82), (50, 86.5), (34, 86.5), (29, 82), (26, 75)]],
        [[(19.5, 43), (21, 39.5), (23.5, 36.5), (26.5, 33.5), (30, 31), (33.5, 29.5), (37, 28.5), (41, 28), (45, 28), (49, 29), (52.5, 30.5), (56, 32.5), (59, 35), (61.5, 38), (64, 41), (64, 44.5), (61, 43), (58, 42), (55, 41), (52, 40), (49, 39.5), (46, 39), (43, 39), (39.5, 39), (36.5, 39.5), (33.5, 40), (30.5, 40.5), (27.5, 41.5), (24.5, 42.5), (21.5, 44)]], []),
    "spectrala": (948, 410, 76, 116,
        [[(26.5, 60), (18, 58.5), (10, 53), (6, 44), (5, 33), (8, 22), (14, 13), (23, 7), (34, 5), (46, 6), (57, 10), (65, 18), (69, 28), (68, 40), (62, 50), (52, 56.5), (42, 59), (35, 60.5), (33.5, 63.5), (33, 67), (33.5, 70.5), (36.5, 74), (46, 74.5), (56, 77.5), (64, 84), (66, 92), (61, 100), (52, 105.5), (42, 107), (31, 106.5), (20, 103), (11, 96), (9, 88), (13, 80), (21, 75), (26.5, 73), (29, 70.5), (29, 67), (29, 63.5)]],
        [[(51, 18.5), (56.5, 24), (57.5, 32), (54, 36), (52.5, 28), (50, 22)]], []),
    "torom": (652, 86, 92, 104,
        [[(46, 98.5), (34, 98), (22, 95), (12, 88), (7, 78), (6, 66), (8.5, 56), (6.5, 46), (7, 34), (12, 22), (20, 13), (31, 7), (44, 5), (57, 6.5), (69, 12), (78, 21), (84, 33), (84.5, 46), (82, 56), (85.5, 66), (84.5, 78), (79, 88), (69, 95), (57, 98)]],
        [[(12.5, 36), (13, 44), (20, 48.5), (33, 49), (46, 47.5), (60, 49), (72, 48), (78, 42), (78, 33), (72, 23), (64, 16), (54, 12), (42, 11), (30, 13), (20, 20)]], []),
    "pirates": (322, 92, 88, 92,
        [[(48, 74), (41, 66), (38.5, 56), (36, 45), (36.5, 32), (41, 20), (49, 11), (60, 7), (71, 10), (79, 19), (82, 31), (81, 45), (78.5, 56), (72, 66), (62, 73), (55, 75.5)], [(9, 73), (11, 65), (18, 60.5), (28, 60.5), (35.5, 66), (37.5, 73), (33, 80), (24, 83.5), (14, 81.5)]],
        [[(47, 34), (47.5, 25), (53, 18), (61, 15), (68, 17.5), (73, 24), (74, 33), (71, 38), (65, 35), (66, 29), (62, 25), (55, 25.5), (52.5, 30), (52, 37)]], []),
    "wayfarer": (166, 140, 84, 96,
        [[(41, 86), (30, 85.5), (19, 81), (11, 73), (7, 62), (8, 50), (6.5, 38), (8, 26), (14, 15), (24, 8.5), (36, 6.5), (48, 6), (60, 8.5), (70, 15), (76, 26), (77, 38), (74.5, 50), (76.5, 60), (73, 71), (64, 79.5), (53, 84.5)]],
        [[(46, 27), (47, 19), (53, 14.5), (60, 15.5), (66, 21), (68, 29), (64.5, 34.5), (57, 35.5), (50, 33)]], []),
    "capacia": (76, 344, 96, 158,
        [[(46, 152), (33, 150), (22, 145), (13, 136), (9, 124), (11, 112), (8, 100), (10, 86), (7, 72), (9, 58), (13, 46), (11, 34), (17, 22), (28, 14), (42, 10), (56, 11), (68, 16), (77, 25), (80, 36), (78, 46), (84, 58), (87, 72), (85, 86), (88, 100), (86, 114), (82, 128), (74, 140), (60, 149)]],
        [[(16, 64), (17, 56), (27, 51), (40, 51), (47, 57), (47.5, 67), (42, 73), (30, 74), (19, 71)]], [[(56, 65), (62, 61), (71, 61.5), (76, 67), (75, 74), (68, 78), (60, 77), (55, 72)]]),
    "harvest": (212, 540, 88, 100,
        [[(43, 94), (31, 92.5), (20, 88), (12, 79), (8, 68), (9, 56), (6.5, 44), (8, 31), (14, 19), (24, 11), (36, 7.5), (49, 7), (61, 9.5), (72, 16), (79, 27), (81, 40), (78.5, 52), (81, 64), (77, 76), (68, 86), (56, 92)]],
        [[(17, 32), (22, 24), (30, 18.5), (37, 19), (40, 25), (38, 32), (29, 36), (20, 37)]], []),
    "frond": (686, 562, 78, 80,
        [[(38, 73), (28, 72), (18, 67), (10, 58), (7, 46), (8, 33), (13, 22), (22, 13), (34, 9), (47, 9.5), (58, 15), (66, 24), (69.5, 36), (69, 48), (63, 60), (52, 69)]],
        [], []),
    "deserted": (822, 520, 84, 110,
        [[(14, 100), (8, 88), (6, 70), (7, 52), (9, 36), (15, 22), (26, 12), (40, 8), (55, 9), (68, 16), (76, 28), (78, 44), (78, 62), (77, 80), (73, 95), (65, 101), (60, 96), (57, 93.5), (49, 95), (38, 95), (30, 93), (27, 97), (21, 102)]],
        [[(12, 93), (10, 74), (19, 70), (24, 80), (23, 93), (18, 97.5)]], []),
    "caveisle": (536, 560, 88, 98,
        [[(44, 91), (33, 90), (22, 85), (13, 76), (8, 63), (7, 50), (9, 36), (14, 24), (23, 14), (36, 9), (50, 8), (63, 12), (73, 20), (79, 32), (81, 46), (80, 60), (75, 72), (66, 83), (55, 89)]],
        [[(18, 40), (20, 28), (28, 20), (38, 17), (50, 16), (60, 20), (68, 28), (71, 40), (66, 45), (56, 43.5), (48, 42.5), (40, 42.5), (28, 44)]], []),
    "cometisle": (482, 96, 84, 114,
        [[(16, 101), (9, 90), (5, 74), (6, 56), (7, 38), (12, 20), (22, 9), (40, 4), (56, 6), (70, 14), (77, 28), (79, 46), (79, 64), (77, 82), (70, 96), (58, 102), (46, 104), (34, 104)]],
        [[(14, 68), (13, 54), (15, 36), (21, 21), (30, 13), (42, 9.5), (54, 11), (64, 19), (70, 32), (71, 48), (71, 64), (62, 71), (48, 72), (34, 72), (22, 72)]], []),
    "observatory": (372, 552, 88, 112,
        [[(18, 99), (10, 88), (6, 72), (7, 54), (9, 36), (15, 20), (27, 10), (44, 6), (60, 9), (73, 19), (80, 34), (82, 52), (81, 72), (77, 88), (68, 97), (56, 100), (44, 102), (30, 102)]],
        [[(14.5, 58), (15, 38), (21, 24), (31, 15), (44, 11.5), (57, 14), (68, 23), (74, 36), (75, 52), (71, 61), (58, 62.5), (42, 63), (26, 63)]], []),
    "exploud": (312, 316, 84, 92,
        [[(16, 78), (8, 66), (6, 50), (8, 34), (14, 20), (26, 11), (42, 8), (56, 9), (69, 13), (78, 24), (79, 36), (76, 44), (76, 58), (71, 71), (60, 79), (46, 82), (30, 82)]],
        [[(16, 46), (15, 36), (21, 24), (31, 16), (43, 13), (53, 14), (55, 24), (56, 36), (50, 44), (42, 47), (28, 48)]], []),
    "paladin": (556, 326, 140, 104,
        [[(20, 92), (11, 82), (7, 66), (6, 50), (8, 34), (15, 22), (28, 13), (46, 10), (66, 11), (86, 8), (106, 9), (122, 16), (132, 30), (134, 48), (131, 66), (122, 80), (108, 88), (92, 90), (76, 91), (62, 94), (46, 95), (30, 95)]],
        [], []),
    "bfisle": (90, 92, 40, 32,   # (Butterfree Isle, off the timetable north-west of Wayfarer: where its Butterfree go; D13, hub 12-21)
        [[(20, 29), (11, 27.5), (5, 22), (3.5, 15), (6, 8.5), (12, 4), (20, 3), (28, 4.5), (34, 9), (36.5, 15.5), (34, 22), (28, 27)]],
        [], []),
    "tower": (694, 356, 34, 26,   # (the Paladin Tower's islet, east of Paladin: D11, hub 12-21)
        [[(17, 23), (9, 21.5), (4, 17), (3, 11), (6, 6), (12, 3), (19, 2.5), (26, 4), (31, 8.5), (32, 14.5), (29.5, 20), (24, 22.5)]],
        [], []),
}


def T(isle, x, y):
    """A tile of an island -> the picture."""
    cx, cy, w, h = ISLES[isle][:4]
    return round(cx + (x - w / 2) * Z, 1), round(cy + (y - h / 2) * Z, 1)


PLACES = [(n, *T(i, x, y), kind) for n, i, x, y, kind in (
    ("Honey Island", "honey", 34, 76, "town"), ("Scalchop Island", "scalchop", 42, 76, "town"), ("Grand Spectrala", "spectrala", 40, 98, "town"),
    ("Torom Island", "torom", 48, 86, "town"), ("Pirate Isles", "pirates", 54, 68, "town"), ("Wayfarer Island", "wayfarer", 42, 78, "town"),
    ("Capacia Island", "capacia", 47, 144, "town"), ("Harvest Island", "harvest", 46, 84, "town"), ("Frond Island", "frond", 40, 64, "town"),
    ("Cave Island", "caveisle", 44, 82, "town"), ("Comet Island", "cometisle", 42, 98, "town"), ("Observatory Island", "observatory", 44, 90, "town"),
    ("Exploud Island", "exploud", 42, 76, "town"), ("Paladin Island", "paladin", 60, 84, "city"))]
SPOTS = [("Captain's Island", *T("deserted", 42, 107), "DESERTED_ISLAND"), ("Decolore Queen", 752, 352)]
POINTS = {k: T(i, x, y) for k, i, x, y in (
    ("HONEY_ISLAND", "honey", 31, 74), ("UNOVA_ROUTE_24", "honey", 22, 34), ("HONEY_MEADOW", "honey", 49, 22), ("SCALCHOP_ISLAND", "scalchop", 42, 72),
    ("SCALCHOP_COAST", "scalchop", 42, 26), ("GRAND_SPECTRALA_ISLAND", "spectrala", 40, 92), ("SPECTRALA_WOODS", "spectrala", 37, 34),
    ("TOROM_ISLAND", "torom", 50, 82), ("TOROM_PEAK", "torom", 46, 30), ("DECOLORE_PIRATE_ISLES", "pirates", 58, 54), ("WAYFARER_ISLAND", "wayfarer", 42, 66),
    ("CAPACIA_ISLAND", "capacia", 47, 126), ("CAPACIA_HEIGHTS", "capacia", 42, 74), ("CAPACIA_PORT", "capacia", 50, 32), ("HARVEST_ISLAND", "harvest", 46, 74),
    ("FROND_ISLAND", "frond", 38, 52), ("DESERTED_ISLAND", "deserted", 44, 66), ("CAVE_ISLAND", "caveisle", 44, 70), ("DECOLORE_GREAT_CAVE", "caveisle", 44, 40),
    ("COMET_ISLAND", "cometisle", 42, 78), ("CONLEY_HALL", "cometisle", 42, 48), ("OBSERVATORY_ISLAND", "observatory", 48, 76), ("EXPLOUD_ISLAND", "exploud", 42, 62),
    ("EXPLOUD_DEN", "exploud", 42, 36), ("PALADIN_ISLAND", "paladin", 46, 64), ("PALADIN_FIELDS", "paladin", 104, 60), ("PALADIN_TOWER_ISLE", "tower", 17, 16), ("BUTTERFREE_ISLE", "bfisle", 20, 18))} | {"DECOLORE_FERRY": (752, 344)}
SAME = {"DECOLORE_OLD_FERRY": "DECOLORE_FERRY", "DECOLORE_WHIRLPOOL_GROTTO": "FROND_ISLAND"}   # (under Frond's whirlpool)
VIEW_KEYS = list(SAME)   # (the old ferry opens this map too)
ROUTES = []
# the Queen's course: once round the lagoon
def _course(*stops):
    """A smooth line through the stops."""
    p = list(stops); p = [p[0]] + p + [p[-1]]; out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for t in np.linspace(0, 1, 4)[:-1]:
            out.append(tuple(round(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3), 1) for k in (0, 1)))
    return out + [p[-1]]


_LOOP = [(512 + math.copysign(abs(math.cos(a)) ** .8, math.cos(a)) * 338, 322 + math.copysign(abs(math.sin(a)) ** .8, math.sin(a)) * 128) for a in np.linspace(0, 2 * math.pi, 31)]
SEA_ROUTES = [[(round(x, 1), round(y, 1)) for x, y in _LOOP], _course((1034, 312), (940, 308), (850, 322)), _course((174, 330), (160, 420), (110, 494), (50, 524), (-6, 530)), _course((720, 226), (690, 270), (654, 312)), _course((372, 330), (420, 338), (456, 332))]
RIVERS = []
HILLS = SNOWS = []
ISLETS = ((880, 196, 8, 6), (1000, 300, 7, 5), (736, 150, 7, 5), (728, 30, 9, 6), (566, 34, 8, 6), (404, 40, 7, 5), (398, 54, 4, 3), (240, 196, 9, 6), (252, 208, 4, 3), (90, 86, 10, 7), (104, 98, 4, 3), (22, 206, 7, 5), (150, 440, 8, 6), (292, 486, 7, 5),
          (452, 474, 8, 6), (612, 486, 8, 5), (756, 480, 7, 5), (890, 594, 10, 7), (904, 606, 4, 3), (1004, 520, 8, 6), (420, 268, 9, 6), (408, 276, 4, 3), (664, 392, 8, 6), (236, 362, 8, 6), (380, 384, 5, 4))   # (x, y, half width, half height)
WOODS = (("honey", 26, 14, 34, 20), ("honey", 46, 44, 18, 26), ("scalchop", 72, 46, 14, 18), ("scalchop", 12, 46, 14, 18), ("spectrala", 38, 30, 66, 52), ("torom", 74, 62, 18, 30), ("torom", 16, 74, 14, 26),
         ("pirates", 58, 14, 34, 12), ("pirates", 48, 56, 14, 22), ("wayfarer", 60, 24, 36, 30), ("wayfarer", 20, 32, 24, 34), ("capacia", 30, 116, 34, 40), ("capacia", 66, 112, 24, 34), ("capacia", 66, 52, 30, 16), ("harvest", 24, 22, 36, 26), ("harvest", 68, 56, 24, 20),
         ("frond", 38, 24, 48, 24), ("frond", 64, 40, 16, 24), ("deserted", 24, 66, 28, 30), ("deserted", 64, 66, 26, 34), ("deserted", 44, 16, 44, 12), ("caveisle", 22, 64, 28, 40), ("caveisle", 68, 66, 24, 36), ("cometisle", 16, 82, 18, 34), ("cometisle", 68, 82, 18, 34),
         ("observatory", 18, 72, 16, 34), ("observatory", 72, 72, 16, 34), ("exploud", 20, 66, 24, 26), ("exploud", 66, 56, 18, 26), ("paladin", 96, 26, 56, 28), ("paladin", 84, 58, 18, 40), ("paladin", 44, 28, 26, 22))   # (island, its tiles' middle, width, height)
TOWN_STYLE = {n: "none" for n, *_ in PLACES}
SHIFT = {}
EXTRA_LABELS = []
BIG_PEAKS = []
CLOUDS = [(60, 40, 260), (1880, 30, 220), (60, -50, 260), (1880, -60, 230)]
ROUTE_AT = {}


def rules(a, r, g, b, xx, yy):
    """The tracing picture's own flat colours: blue sea, green land."""
    return b > g, np.zeros_like(r, bool), np.zeros_like(r, bool)


def ground(r, g, b):
    """No desert; the woods; the islands' high rock."""
    return np.zeros_like(r, bool), (g < 125) & (r < 80) & (b < 90), (r > 125) & (g > b)


def shore(pts, seed):
    """A plan's coast with an old map's small bays and points along it."""
    rng, p = np.random.default_rng(seed), np.array(pts, float); q = np.roll(p, -1, 0); n = np.maximum(2, (np.hypot(*(q - p).T) / 1.5).astype(int))
    line = np.concatenate([a + (b - a) * np.linspace(0, 1, k, endpoint=False)[:, None] for a, b, k in zip(p, q, n)])
    t = np.linspace(0, 2 * np.pi, len(line), endpoint=False); w = sum(rng.uniform(.5, 1) * np.sin(f * t + rng.uniform(0, 6.3)) for f in (7, 11, 16, 23)) * .85
    d = np.roll(line, -1, 0) - np.roll(line, 1, 0); d /= np.maximum(1e-6, np.hypot(*d.T))[:, None]
    return [tuple(v) for v in line + np.c_[d[:, 1], -d[:, 0]] * w[:, None]]


def trace(out):
    """The islands' plans -> the tracing picture."""
    from PIL import Image, ImageDraw
    big = 4
    im = Image.new("RGB", (ART[0] * big, ART[1] * big), (60, 120, 200)); d = ImageDraw.Draw(im)
    for n, (k, (_x, _y, _w, _h, coasts, rock, water)) in enumerate(ISLES.items()):
        for pts in coasts:
            d.polygon([tuple(v * big for v in T(k, *p)) for p in shore(pts, n + 3)], fill=(110, 170, 90))
        for i, x, y, w, h in WOODS:
            if i == k:
                (ax, ay), (bx, by) = T(k, x - w / 2, y - h / 2), T(k, x + w / 2, y + h / 2); d.ellipse([v * big for v in (ax, ay, bx, by)], fill=(60, 110, 60))
        for shapes, c in ((rock, (150, 130, 90)), (water, (60, 120, 200))):
            for pts in shapes:
                d.polygon([tuple(v * big for v in T(k, *p)) for p in pts], fill=c)
    for n, (x, y, w, h) in enumerate(ISLETS):
        d.polygon([tuple(v * big for v in p) for p in ((x + math.cos(a) * w * 1.6 * (1 + .2 * math.sin(3 * a + n)), y + math.sin(a) * h * 1.6 * (1 + .2 * math.cos(2 * a + n))) for a in np.linspace(0, 6.1, 22))], fill=(110, 170, 90))
    x0, y0 = T("spectrala", 32, 52); x1, y1 = T("spectrala", 44, 76)   # (the sandbar: wide enough to see)
    d.rectangle([v * big for v in (x0, y0, x1, y1)], fill=(110, 170, 90))
    im.resize(ART, Image.LANCZOS).save(out); print(out)


# ---- what stands on each island, after its own scene in the game ----
RED, BLUE, GOLD, GLASS, LEAF, GREEN = (200, 84, 70), (92, 124, 176), (224, 188, 96), (156, 198, 210), (92, 134, 74), (118, 150, 84)
STONE, WOOD, CREAM, ROCKC, SHADE, THATCH, FOAM, PINK = (184, 176, 160), (168, 122, 82), (226, 210, 172), (172, 136, 106), (134, 102, 82), (206, 120, 78), (232, 242, 240), (222, 130, 156)


def hut(q, x, y, w, h, col, roof):
    q.fill([(x - w, y), (x + w, y), (x + w, y - h), (x - w, y - h)], col); q.fill([(x - w - 2, y - h + 1), (x + w + 2, y - h + 1), (x + w - 3, y - h - 6), (x - w + 3, y - h - 6)], roof)
    q.fill([(x - 1.8, y), (x + 1.8, y), (x + 1.8, y - 5), (x - 1.8, y - 5)], DARK)


def center(q, x, y):
    """The islands' Pokemon Center: white walls, a red dome."""
    q.fill([(x - 9, y), (x + 9, y), (x + 9, y - 8), (x - 9, y - 8)], WHITE); q.oval(x, y - 7, 10, 9, RED, True, 180, 360); q.oval(x, y - 10, 2.4, 2.4, WHITE); q.fill([(x - 2.4, y), (x + 2.4, y), (x + 2.4, y - 5), (x - 2.4, y - 5)], GLASS)


def stall(q, x, y, c=RED):
    q.line([(x - 4.6, y), (x - 4.6, y - 6)], WOOD, 255, 2); q.line([(x + 4.6, y), (x + 4.6, y - 6)], WOOD, 255, 2); q.fill([(x - 7, y - 5), (x + 7, y - 5), (x + 5, y - 11), (x - 5, y - 11)], c); q.line([(x - 1.6, y - 5), (x - 1.2, y - 11)], WHITE, 255, 2)


def flowers(q, spots, c):
    for x, y in spots:
        q.oval(x, y, 2.1, 1.7, c, False)


def crag(q, x, y, w, h):
    """A rocky height."""
    q.fill([(x - w, y), (x - w * .62, y - h * .55), (x - w * .3, y - h * .78), (x, y - h), (x + w * .34, y - h * .7), (x + w * .66, y - h * .48), (x + w, y)], ROCKC); q.fill([(x, y - h), (x + w * .34, y - h * .7), (x + w * .66, y - h * .48), (x + w, y), (x + w * .2, y), (x + w * .12, y - h * .5)], SHADE, False)


def cave(q, x, y, r=7):
    q.oval(x, y, r, r * 1.7, DARK, True, 180, 360)


@mark(62, 40, 1.0)
def honeytown(q):
    """Honey's harbour: the Center, the honey cafe, the cottages up the street."""
    hut(q, 14, -14, 8, 8, CREAM, THATCH); center(q, -10, -2); hut(q, 13, 0, 8, 8, WHITE, BLUE); stall(q, 27, -1, GOLD)


@mark(56, 52, 1.0)
def meadow(q):
    """Honey Meadow: a hive hung in a great old tree over the flowers."""
    q.fill([(-3, 0), (3, 0), (2, -20), (-2, -20)], WOOD); [q.oval(x, y, 11, 9, LEAF) for x, y in ((-9, -26), (9, -26), (0, -34))]
    q.oval(9, -13, 5, 6.6, GOLD); q.line([(5, -15), (13, -15)], (170, 126, 50), 255); q.line([(5, -11), (13, -11)], (170, 126, 50), 255); q.oval(9, -9.6, 1.4, 1.4, DARK, False)
    flowers(q, [(-22, -4), (-16, 0), (-12, -6), (16, -2), (22, -5), (-6, -1), (26, 0)], GOLD); flowers(q, [(-19, -8), (-24, 0), (20, 1), (10, 1)], PINK)


@mark(60, 66, 1.0)
def crags(q):
    """Route 24's mountain path."""
    crag(q, 0, 0, 20, 46); q.line([(-9, 0), (5, -8), (-5, -18), (3, -27)], CREAM, 255, 3)


@mark(146, 104, 1.0)
def shell(q):
    """Scalchop: the shell-shaped island, its ribs for paths, its rings for terraces, the festival pool at the hinge."""
    for a in (-62, -38, -13, 13, 38, 62):
        s, c = math.sin(math.radians(a)), math.cos(math.radians(a)); q.line([(s * 22, -36 - c * 10), (s * 58, -36 - c * 54)], (214, 192, 130), 255, 4)
    for rr in (34, 50, 64): q.line([(math.sin(math.radians(a)) * rr, -36 - math.cos(math.radians(a)) * rr * .88) for a in range(-66, 67, 11)], (134, 118, 76), 255, 2)
    q.fill([(-17, -20), (17, -20), (17, -31), (-17, -31)], (120, 180, 200)); q.line([(-11, -26), (11, -26)], WOOD, 255, 4)
    center(q, -30, -9); stall(q, -9, -7); stall(q, 9, -7, BLUE); hut(q, 30, -9, 8, 8, CREAM, THATCH)


@mark(96, 66, 1.0)
def mist(q):
    """Spectrala's Islet: a deep wood in the mist, an old Pokemon Center in the middle of it."""
    for x, y in ((-30, -26), (-14, -36), (4, -40), (22, -34), (34, -22), (-36, -10), (36, -6)): q.fill([(x - 2, y), (x + 2, y), (x + 2, y - 8), (x - 2, y - 8)], WOOD); q.oval(x, y - 13, 8, 8, LEAF)
    center(q, 0, -14)
    for x, y, r in ((-24, -16, 17), (22, -20, 15), (0, -4, 21), (30, -40, 12)): q.oval(x, y, r, r * .28, (232, 234, 230), False)


@mark(66, 34, 1.0)
def spectown(q):
    """Grand Spectrala: the quiet harbour."""
    hut(q, -18, 0, 8, 8, CREAM, THATCH); hut(q, 3, 0, 9, 10, WHITE, BLUE); hut(q, 22, -3, 7, 8, CREAM, WOOD)


@mark(86, 74, 1.0)
def masts(q):
    """Torom Peak: bare orange rock under its transmission towers, red cables from one to the next."""
    crag(q, 0, 0, 37, 34)
    for x, y, h in ((-22, -13, 28), (0, -30, 34), (22, -12, 27)):
        q.line([(x - 6, y), (x, y - h)], STONE, 255, 2); q.line([(x + 6, y), (x, y - h)], STONE, 255, 2); [q.line([(x - 6 + 6 * k, y - h * k), (x + 6 - 6 * k, y - h * k)], STONE, 255, 2) for k in (.3, .6)]; q.line([(x - 6, y - h * .8), (x + 6, y - h * .8)], STONE, 255, 2)
    q.line([(-22, -36), (-11, -42), (0, -59), (11, -42), (22, -34)], RED, 255, 2)


@mark(92, 44, 1.0)
def torom(q):
    """Torom's town and its power plant."""
    q.fill([(-38, -10), (-10, -10), (-10, -24), (-38, -24)], WHITE); q.fill([(-40, -23), (-8, -23), (-11, -28), (-37, -28)], (150, 160, 170)); q.oval(-24, -28, 8, 8, STONE, True, 180, 360); q.fill([(-20, -14), (-15, -21), (-17, -21), (-13, -27), (-22, -19), (-19, -19)], GOLD)
    center(q, 20, -2); hut(q, -4, 0, 8, 8, CREAM, THATCH); hut(q, 38, -10, 7, 8, CREAM, WOOD)


@mark(92, 80, 1.0)
def cove(q):
    """The Pirate Isles: dark rocks round a hidden cove, a skull-flagged mast behind them."""
    q.line([(16, -40), (16, -70)], WOOD, 255, 3); q.fill([(17, -70), (34, -68), (33, -57), (17, -58)], DARK); q.oval(25, -65, 3, 3, WHITE, False); q.line([(22, -60), (28, -60)], WHITE, 255, 2)
    q.fill([(-34, 0), (-30, -24), (-20, -40), (-8, -48), (4, -42), (18, -50), (30, -36), (36, -14), (38, 0)], (122, 106, 116)); q.fill([(18, -50), (30, -36), (36, -14), (38, 0), (22, 0)], (92, 78, 92), False); cave(q, 0, 0, 10); q.oval(0, 0, 9, 3, (100, 160, 176), False)


@mark(56, 34, 1.0)
def resort(q):
    """The resort town, its Center and stall."""
    hut(q, -12, -6, 8, 8, CREAM, THATCH); center(q, 12, -2); stall(q, -21, 2)


@mark(30, 30, 1.0)
def guard(q):
    """The Coast Guard's hut on its rock."""
    hut(q, 0, 0, 8, 9, CREAM, RED); q.line([(10, 0), (10, -20)], WOOD, 255, 2); q.fill([(11, -20), (20, -17), (11, -14)], BLUE)


@mark(110, 80, 1.0)
def butterfree(q):
    """Wayfarer: the meadow in flower, and the Butterfree setting out over it."""
    flowers(q, [(-34 + k * 9.5, -4 - (k * 7) % 13) for k in range(8)], GOLD); flowers(q, [(-30 + k * 11, -12 + (k * 5) % 9) for k in range(6)], (238, 220, 120)); flowers(q, [(-26, -18), (-8, -19), (14, -20), (30, -17)], PINK)
    for x, y, s in ((-22, -40, 1), (4, -56, 1.15), (28, -38, .9)):
        for k in (-1, 1): q.oval(x + k * 6 * s, y - 3 * s, 5.6 * s, 6 * s, WHITE); q.oval(x + k * 5 * s, y + 5 * s, 3.8 * s, 4 * s, WHITE); q.line([(x, y - 5 * s), (x + k * 3 * s, y - 11 * s)], DARK, 255)
        q.oval(x, y, 2.6 * s, 6 * s, (112, 98, 160))


@mark(64, 56, 1.0)
def bfgrove(q):
    """Butterfree Isle: a flowering berry tree in a ring of flowers, its Butterfree resting round it."""
    flowers(q, [(-20 + k * 8, -2 - (k * 5) % 7) for k in range(6)], PINK); flowers(q, [(-16 + k * 9, -8 + (k * 3) % 5) for k in range(5)], GOLD)
    q.fill([(-2, -4), (2, -4), (2, -18), (-2, -18)], WOOD)
    q.oval(0, -26, 13, 10, (120, 160, 92)); q.oval(-5, -29, 3, 3, PINK, False); q.oval(6, -24, 3, 3, PINK, False); q.oval(1, -32, 2.6, 2.6, RED, False)
    for x, y, s in ((-20, -30, .75), (20, -36, .8), (4, -48, .7)):
        for k in (-1, 1): q.oval(x + k * 6 * s, y - 3 * s, 5.6 * s, 6 * s, WHITE); q.oval(x + k * 5 * s, y + 5 * s, 3.8 * s, 4 * s, WHITE); q.line([(x, y - 5 * s), (x + k * 3 * s, y - 11 * s)], DARK, 255)
        q.oval(x, y, 2.6 * s, 6 * s, (112, 98, 160))


@mark(56, 30, 1.0)
def waytown(q):
    """Wayfarer's Center and its Migration Hut."""
    hut(q, -14, 0, 9, 9, CREAM, WOOD); center(q, 13, 0)


@mark(70, 34, 1.0)
def capaport(q):
    """Capacia Port: the town asleep on the far side."""
    hut(q, -24, -2, 8, 9, CREAM, (118, 150, 104)); hut(q, -5, -4, 9, 10, WHITE, (118, 150, 104)); center(q, 15, -3); hut(q, 30, 1, 6, 7, CREAM, THATCH)


@mark(60, 62, 1.0)
def shrine(q):
    """The Shrine of the Mountain: a star compass between its moon pillars, a light over it."""
    crag(q, 0, 0, 26, 26)
    for x in (-13, 13): q.fill([(x - 2.4, -20), (x + 2.4, -20), (x + 2.4, -38), (x - 2.4, -38)], STONE); q.oval(x, -42, 5, 5, STONE); q.oval(x + 1.6, -43.6, 3.4, 3.4, (232, 226, 206), False)
    q.fill([(0 + math.cos(math.radians(a - 90)) * (10 if k % 2 == 0 else 4.4), -38 + math.sin(math.radians(a - 90)) * (10 if k % 2 == 0 else 4.4)) for k, a in enumerate(range(0, 360, 36))], (250, 226, 120))


@mark(100, 72, 1.0)
def farm(q):
    """Harvest: the barn over its wheat, the sumo ring on the green."""
    q.fill([(-42, -22), (-14, -22), (-14, -36), (-42, -36)], (190, 96, 74)); q.fill([(-45, -35), (-11, -35), (-17, -46), (-28, -51), (-39, -46)], THATCH); q.fill([(-32, -22), (-24, -22), (-24, -32), (-32, -32)], WHITE); q.line([(-32, -22), (-24, -32)], (190, 96, 74), 255); q.line([(-24, -22), (-32, -32)], (190, 96, 74), 255)
    q.fill([(-42, -2), (-10, -2), (-13, -18), (-39, -18)], (226, 192, 100)); [q.line([(-39 + k * 6.4, -2), (-36.6 + k * 5.2, -18)], (184, 146, 66), 255) for k in range(1, 5)]
    q.fill([(8, -20), (18, -13), (32, -13), (42, -20), (42, -30), (32, -37), (18, -37), (8, -30)], CREAM); q.oval(25, -25, 11, 7.4, WOOD); stall(q, 14, -2); stall(q, 32, -4, GOLD)


@mark(62, 32, 1.0)
def harvtown(q):
    """Harvest's township."""
    hut(q, -20, 0, 8, 8, CREAM, THATCH); center(q, 0, -1); hut(q, 20, -2, 8, 9, WHITE, BLUE)


@mark(84, 60, 1.0)
def museum(q):
    """Frond: the pirate museum with its ship's wheel, among tall red flowers and palms."""
    for x, y in ((-30, -14), (31, -16), (-20, -30)):
        q.line([(x, y), (x + 1.6, y - 12), (x + 4, y - 22)], WOOD, 255, 3); [q.line([(x + 4, y - 22), (x + 4 + dx * .6, y - 22 + dy - 3), (x + 4 + dx, y - 22 + dy)], LEAF, 255, 4) for dx, dy in ((-11, 2), (-7, -6), (4, -8), (11, -3), (10, 5))]
    q.fill([(-16, -12), (18, -12), (18, -28), (-16, -28)], CREAM); q.fill([(-20, -27), (22, -27), (14, -38), (-12, -38)], WOOD); q.oval(1, -29, 6.4, 6.4, GOLD); q.oval(1, -29, 3, 3, CREAM); q.fill([(-3, -12), (5, -12), (5, -21), (-3, -21)], DARK)
    center(q, -24, -2); hut(q, 27, 0, 7, 7, CREAM, THATCH); flowers(q, [(-9, -6), (-4, -2), (2, -7), (8, -3), (13, -7), (-13, -1), (18, -8)], (206, 62, 62))


@mark(74, 60, 1.0)
def wreck(q):
    """The captain's old ship, high on the sand of its hidden bay."""
    q.line([(-6, -16), (-10, -52)], WOOD, 255, 4); q.line([(12, -14), (13, -42)], WOOD, 255, 4); q.line([(-20, -38), (4, -42)], WOOD, 255, 3); q.fill([(-18, -37), (2, -40), (0, -24), (-9, -27), (-15, -22)], (226, 216, 190))
    q.fill([(-34, -20), (-26, -4), (-14, 0), (18, 0), (28, -8), (32, -24), (20, -16), (-20, -14)], (134, 96, 68)); q.line([(-28, -9), (28, -9)], (92, 62, 44), 255, 2); [q.oval(x, -6, 1.8, 1.8, DARK, False) for x in (-14, -4, 6, 16)]


@mark(76, 46, 1.0)
def star(q):
    """The mountain top's great star, its stone Pokemon round it."""
    q.oval(0, -17, 33, 14, (178, 154, 118)); q.fill([(math.cos(math.radians(k * 36 - 90)) * (28 if k % 2 == 0 else 11), -17 + math.sin(math.radians(k * 36 - 90)) * (12 if k % 2 == 0 else 4.8)) for k in range(10)], (118, 186, 204))
    for x, y in ((-26, -24), (26, -24), (-20, -5), (20, -5)): q.fill([(x - 3, y), (x + 3, y), (x + 2, y - 11), (x - 2, y - 11)], STONE)


@mark(96, 70, 1.0)
def greatcave(q):
    """Cave Island: the great cave behind the woods."""
    crag(q, 0, 0, 42, 56); cave(q, -3, 0, 12); cave(q, 24, -13, 4.6); [q.fill([(-3 + k * 6 - 2, -17 + abs(k) * 3), (-3 + k * 6 + 2, -17 + abs(k) * 3), (-3 + k * 6, -10 + abs(k) * 3)], SHADE, False) for k in (-1, 0, 1)]


@mark(40, 26, 1.0)
def cavehut(q):
    """The hut by Cave Island's pier."""
    hut(q, 6, 0, 8, 8, CREAM, WOOD); stall(q, -11, 1)


@mark(104, 110, 1.0)
def comet(q):
    """Comet Island: Conley's old castle under standing stones, and the Hero's Comet going over."""
    q.fill([(8, -86), (46, -103), (14, -80)], (206, 230, 238), False); q.fill([(8, -86), (36, -92), (12, -81)], (238, 246, 246), False); q.oval(8, -84, 5, 5, (252, 250, 226))
    for x, y, h in ((-34, -26, 17), (-27, -38, 15), (34, -26, 17), (27, -38, 15), (-40, -12, 14), (40, -12, 14)): q.fill([(x - 4, y), (x + 4, y), (x + 3, y - h), (x - 1, y - h - 2.4), (x - 3.4, y - h * .8)], STONE)
    q.fill([(-20, 0), (20, 0), (20, -24), (-20, -24)], (190, 180, 160)); [q.fill([(x - 3, -24), (x + 3, -24), (x + 3, -28), (x - 3, -28)], (190, 180, 160)) for x in (-9, 0, 9)]
    for x, h in ((-22, 40), (22, 32)): q.fill([(x - 7, 0), (x + 7, 0), (x + 7, -h), (x - 7, -h)], (206, 196, 174)); [q.fill([(x + k - 2, -h), (x + k + 2, -h), (x + k + 2, -h - 4), (x + k - 2, -h - 4)], (206, 196, 174)) for k in (-5, 0, 5)]; q.fill([(x - 1.4, -h + 12), (x + 1.4, -h + 12), (x + 1.4, -h + 6), (x - 1.4, -h + 6)], DARK)
    cave(q, 0, 0, 6); q.line([(9, -22), (12, -14), (8, -8)], (134, 122, 104), 255)


@mark(84, 70, 1.0)
def dome(q):
    """The observatory on the mountain top: its great dome open to the sky, small dishes by it."""
    crag(q, 0, 0, 36, 18); q.fill([(-22, -12), (22, -12), (22, -28), (-22, -28)], WHITE); [q.fill([(x - 2.4, -16), (x + 2.4, -16), (x + 2.4, -23), (x - 2.4, -23)], GLASS) for x in (-15, -6, 6, 15)]; q.oval(0, -28, 20, 22, (206, 214, 222), True, 180, 360)
    q.fill([(3, -30), (9, -30), (12, -46), (6, -49)], DARK); q.fill([(5, -36), (9, -36), (19, -57), (13, -60)], GOLD); q.oval(-32, -14, 7, 4.4, WHITE); q.line([(-32, -11), (-32, -4)], STONE, 255, 2); q.oval(33, -12, 6, 4, WHITE); q.line([(33, -9), (33, -3)], STONE, 255, 2)


@mark(66, 34, 1.0)
def obstown(q):
    """The little town under it."""
    hut(q, -21, -4, 8, 8, CREAM, THATCH); hut(q, -12, 2, 6, 7, CREAM, WOOD); center(q, 17, 0)


@mark(100, 72, 1.0)
def den(q):
    """Exploud's den: a cave in the green hill, sound rolling out of it."""
    q.fill([(-38, 0), (-33, -22), (-20, -38), (-2, -46), (18, -40), (33, -24), (40, 0)], GREEN); q.fill([(18, -40), (33, -24), (40, 0), (22, 0)], LEAF, False); q.fill([(-18, 0), (-14, -18), (0, -25), (14, -18), (18, 0)], ROCKC); cave(q, 0, 0, 10)
    for r in (17, 24, 31): q.line([(0 + math.cos(math.radians(a)) * r, -10 + math.sin(math.radians(a)) * r) for a in range(-150, -112, 9)], (250, 244, 222), 255, 3)


@mark(44, 24, 1.0)
def picnic(q):
    """The picnic by the shore: a cake stall, hay, a cloth on the grass."""
    stall(q, 9, -2, PINK); q.fill([(-18, 0), (-4, 0), (-7, -6), (-15, -6)], WHITE); q.line([(-14.6, 0), (-12.8, -6)], RED, 255, 2); q.line([(-9, 0), (-9.6, -6)], RED, 255, 2)


@mark(42, 76, 1.0)
def light(q):
    """Paladin's lighthouse on its headland."""
    crag(q, 0, 0, 18, 18); q.fill([(-7, -12), (7, -12), (5, -54), (-5, -54)], WHITE); q.fill([(-6.6, -20), (6.6, -20), (6.2, -28), (-6.2, -28)], RED); q.fill([(-5.8, -38), (5.8, -38), (5.4, -46), (-5.4, -46)], RED); q.fill([(-8, -53), (8, -53), (8, -56), (-8, -56)], STONE); q.oval(0, -56, 5, 9, GOLD, True, 180, 360)


@mark(80, 46, 1.0)
def arena(q):
    """The Paladin Tournament's ring in the middle of town, its flags up."""
    q.fill([(-34, -14), (0, -30), (34, -14), (0, 2)], STONE); q.fill([(-14, -14), (0, -21), (14, -14), (0, -7)], (94, 98, 122)); q.oval(1, -14, 5, 2.6, WHITE, False); q.oval(3, -14.6, 4, 2, (94, 98, 122), False)
    for x, y, c in ((-34, -14, RED), (34, -14, RED), (0, -30, BLUE)): q.line([(x, y), (x, y - 15)], WOOD, 255, 2); q.fill([(x + 1, y - 15), (x + 11, y - 12), (x + 1, y - 9)], c)


@mark(96, 34, 1.0)
def palatown(q):
    """Paladin's seaport."""
    hut(q, -36, -4, 7, 8, CREAM, WOOD); center(q, -17, -1); stall(q, 2, 0, BLUE); hut(q, 20, -1, 9, 10, WHITE, BLUE); hut(q, 38, -5, 7, 8, CREAM, THATCH)


@mark(62, 48, 1.0)
def fields(q):
    """Paladin Fields: the red barn, its hay, the wheat."""
    q.fill([(-4, -10), (20, -10), (20, -23), (-4, -23)], CREAM); q.fill([(-8, -22), (24, -22), (16, -35), (0, -35)], (206, 112, 72)); q.fill([(5, -10), (11, -10), (11, -18), (5, -18)], WOOD); q.oval(-14, -9, 6, 4.4, GOLD); q.oval(-19, -4, 6, 4.4, GOLD)
    q.fill([(-6, 2), (24, 2), (21, -7), (-3, -7)], (226, 192, 100)); [q.line([(k * 6, 2), (k * 5.4 + 1, -7)], (184, 146, 66), 255) for k in range(0, 4)]


@mark(46, 72, 1.0)
def maison(q):
    """The Paladin Tower: X's Battle Maison, white with blue roofs and gold trim, its tall middle tower flying a pennant."""
    q.fill([(-20, 0), (20, 0), (20, -16), (-20, -16)], WHITE); q.fill([(-22, -15), (22, -15), (17, -22), (-17, -22)], BLUE)
    [q.fill([(x - 1.6, -2), (x + 1.6, -2), (x + 1.6, -11), (x - 1.6, -11)], GLASS) for x in (-15, -9, 9, 15)]
    q.fill([(-7, 0), (7, 0), (7, -42), (-7, -42)], CREAM); q.fill([(-8, -41), (8, -41), (8, -44), (-8, -44)], GOLD); q.fill([(-8, -44), (8, -44), (0, -58)], BLUE)
    [q.fill([(-3.4, y), (3.4, y), (3.4, y - 6), (-3.4, y - 6)], GLASS) for y in (-18, -28)]; q.fill([(-3, 0), (3, 0), (3, -8), (-3, -8)], DARK)
    q.line([(0, -58), (0, -66)], WOOD, 255, 2); q.fill([(1, -66), (10, -63), (1, -60)], RED)


@mark(86, 58, 1.0)
def queen(q):
    """The Decolore Queen, white and gold, under way."""
    q.fill([(-36, -13), (-29, 0), (28, 0), (40, -17), (30, -14)], WHITE); q.fill([(-32, -5), (-29, 0), (28, 0), (32, -5)], (206, 138, 66), False); q.fill([(-26, -13), (22, -14), (18, -22), (-24, -22)], (240, 234, 216)); q.fill([(-20, -22), (12, -22), (8, -30), (-18, -30)], WHITE)
    [q.oval(x, -17.6, 1.7, 1.7, (92, 134, 160), False) for x in range(-20, 18, 6)]; [q.oval(x, -26, 1.5, 1.5, (92, 134, 160), False) for x in range(-14, 8, 5)]; q.fill([(-10, -30), (-2, -30), (-4, -42), (-12, -42)], (206, 138, 66)); q.line([(-42, 3), (-24, 5), (-4, 3), (16, 5), (36, 3)], FOAM, 255, 3)


_PUT = (("crags", "honey", 24, 40), ("meadow", "honey", 49, 28), ("honeytown", "honey", 32, 78), ("shell", "scalchop", 42, 84), ("mist", "spectrala", 38, 52), ("spectown", "spectrala", 39, 100),
        ("masts", "torom", 46, 48), ("torom", "torom", 46, 86), ("cove", "pirates", 59, 42), ("resort", "pirates", 59, 66), ("guard", "pirates", 23, 77), ("butterfree", "wayfarer", 42, 56),
        ("waytown", "wayfarer", 42, 80), ("capaport", "capacia", 49, 38), ("shrine", "capacia", 28, 78), ("farm", "harvest", 43, 58), ("harvtown", "harvest", 46, 84), ("museum", "frond", 39, 62),
        ("star", "deserted", 45, 46), ("wreck", "deserted", 42, 96), ("greatcave", "caveisle", 43, 48), ("cavehut", "caveisle", 47, 84), ("comet", "cometisle", 42, 64), ("dome", "observatory", 46, 42),
        ("obstown", "observatory", 43, 90), ("den", "exploud", 38, 50), ("picnic", "exploud", 46, 76), ("light", "paladin", 26, 44), ("arena", "paladin", 62, 64), ("palatown", "paladin", 48, 88), ("fields", "paladin", 107, 76), ("maison", "tower", 17, 18), ("bfgrove", "bfisle", 20, 22))
MARKS = {k: globals()[k] for k, *_ in _PUT} | {"queen": queen}
LANDMARKS = [(k, *T(i, x, y)) for k, i, x, y in _PUT] + [("queen", 752, 344)]

if __name__ == "__main__":
    trace(sys.argv[1])
