"""Hoenn, painted in Hisui's style.
The shapes come from Pokemon Emerald's own land and Town Map (sources/maps/hoenn_1024.png,
1024 x 683 flat colours: blue sea, green land, brown high ground; places from hoenn_places.json).
The tracing source stays outside the repo. Map data by Gemini, coast, names and landmarks after it.
    python dev/builders/painted_map.py hoenn <hoenn_1024.png> [out.png | --wire]
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from painted_maps.orre import mark, WHITE, DARK

KEY = "HOENN"
FILE = "graphics/region_maps/hoenn_painted.jpg"
ART = (1024, 683)
ROUTE_PREFIX = "HOENN_ROUTE_"
ML, MT, MR, MB = 36, 16, 40, 16
NAME_SIZE = .8
CLEAR = True
OPEN = ("volcano",)
LANES_AT_SEA = True

# The artwork's land touches its left, top and right edges: sea there, or thin strips run off the map. Remove Pacifidlog's green square so the raft village floats on open sea
SEAS = [
    [(-60, -60), (1100, -60), (1100, 7), (-60, 7)], [(-60, -60), (9, -60), (9, 740), (-60, 740)], [(1014, -60), (1100, -60), (1100, 740), (1014, 740)],
    [(614, 400), (648, 400), (648, 459), (614, 459)],
]

# Extra highland ovals only where Emerald's flat brown needs reinforcement
HILLS = [
    (256, 152, 72, 62),    # Mt. Chimney volcanic peak
]

# Deserts and beaches: (x, y, width, height) in artwork pixels
SANDS = [
    (324, 156, 46, 98),    # Route 111 Desert
    (324, 468, 36, 46),    # Slateport Beach
]

# Volcanic ash country around Fallarbor Town and Route 113
ASH = [
    (226, 85, 168, 44),    # Fallarbor + Route 113 ashfall
]

# Thick dark woods and jungle: (x, y, width, height) in artwork pixels
FORESTS = [
    (56, 356, 48, 52),     # Petalburg Woods
    (446, 134, 68, 126),   # Fortree & Route 119 jungle
    (597, 154, 58, 48),    # Safari Zone
]

# All 16 towns/cities, taken from hoenn_places.json
PLACES = [
    ("Littleroot Town", 188, 461, "town"),
    ("Oldale Town", 188, 392, "town"),
    ("Dewford Town", 119, 563, "town"),
    ("Lavaridge Town", 222, 188, "town"),
    ("Fallarbor Town", 154, 85, "town"),
    ("Verdanturf Town", 188, 290, "town"),
    ("Pacifidlog Town", 631, 427, "town"),
    ("Petalburg City", 85, 392, "city"),
    ("Slateport City", 324, 444, "city"),
    ("Mauville City", 341, 290, "city"),
    ("Rustboro City", 51, 273, "city"),
    ("Fortree City", 461, 85, "city"),
    ("Lilycove City", 683, 188, "city"),
    ("Mossdeep City", 887, 256, "city"),
    ("Sootopolis City", 768, 324, "city"),
    ("Ever Grande City", 973, 375, "city"),
]

# Best-known named spots; 4th element holds back secret place names until visited
SPOTS = [
    ("Mt. Chimney", 256, 154),
    ("Mt. Pyre", 597, 262),
    ("Meteor Falls", 85, 154),
    ("Petalburg Woods", 112, 336),
    ("Sky Pillar", 735, 395),
    ("Battle Frontier", 802, 505),
    ("Safari Zone", 597, 154),
    ("Abandoned Ship", 256, 563),
    ("Southern Island", 461, 563, "HOENN_SOUTHERN_ISLAND"),
    ("Mirage Island", 775, 427, "HOENN_MIRAGE_ISLAND"),
    ("Marine Cave", 51, 492, "HOENN_MARINE_CAVE"),
    ("Terra Cave", 66, 112, "HOENN_TERRA_CAVE"),
]

# Land trails following Emerald's Town Map orange bars: routes 101-104, 110-121, 123
ROUTES = [
    [(188, 461), (188, 427), (188, 392)],                                       # 101
    [(188, 392), (136, 392), (85, 392)],                                        # 102
    [(188, 392), (188, 358), (239, 358), (298, 358), (324, 358)],               # 103
    [(85, 392), (76, 376), (51, 358), (51, 316), (51, 273)],                    # 104
    [(324, 444), (324, 392), (324, 358), (324, 318), (341, 290)],               # 110
    [(341, 290), (324, 256), (324, 210), (324, 170), (324, 122), (324, 85)],    # 111
    [(324, 188), (273, 188), (222, 188)],                                       # 112
    [(324, 85), (239, 85), (154, 85)],                                          # 113
    [(154, 85), (112, 85), (102, 119), (85, 154)],                              # 114
    [(85, 154), (51, 154), (51, 188), (51, 232), (51, 273)],                    # 115
    [(51, 273), (102, 256), (136, 256), (188, 256), (188, 290)],                # 116
    [(188, 290), (256, 290), (341, 290)],                                       # 117
    [(341, 290), (382, 290), (409, 290), (427, 290)],                           # 118
    [(427, 290), (427, 232), (427, 170), (427, 120), (461, 85)],                # 119
    [(461, 85), (495, 85), (495, 136), (495, 188)],                             # 120
    [(495, 188), (546, 188), (580, 188), (642, 188), (683, 188)],               # 121
    [(427, 290), (492, 290), (529, 290), (588, 290), (597, 276)],               # 123
]

# Water lanes following Emerald's Town Map blue bars: routes 105-109, 122, 124-134
SEA_ROUTES = [
    [(51, 392), (51, 461), (51, 512)],                                          # 105
    [(51, 512), (51, 536), (88, 558), (119, 563)],                              # 106
    [(119, 563), (188, 563), (239, 563)],                                       # 107
    [(239, 563), (273, 563), (324, 563)],                                       # 108
    [(324, 563), (324, 529), (324, 480), (324, 444)],                           # 109
    [(597, 188), (597, 222), (597, 260)],                                       # 122
    [(683, 188), (744, 188), (785, 222), (836, 256), (887, 256)],               # 124
    [(887, 256), (887, 205)],                                                   # 125
    [(785, 222), (768, 276), (768, 324)],                                       # 126
    [(887, 256), (870, 324), (870, 392)],                                       # 127
    [(768, 324), (812, 392), (887, 392), (973, 392), (973, 375)],               # 128
    [(887, 392), (887, 427)],                                                   # 129
    [(887, 427), (802, 427)],                                                   # 130
    [(802, 427), (700, 427), (631, 427)],                                       # 131
    [(631, 427), (580, 427)],                                                   # 132
    [(580, 427), (495, 427)],                                                   # 133
    [(495, 427), (392, 427), (324, 427)],                                       # 134
]

RIVERS = []

# All fixed-spot areas from assets/data/hoenn_area_data.json + hoenn_places.json (88 unique points).
# No fixed spot: Omega Ruby's Mirage spots (they move), the sky, the S.S. Tidal (it sails).
POINTS = {
    # 16 towns/cities
    "LITTLEROOT_TOWN": (188, 461),
    "OLDALE_TOWN": (188, 392),
    "DEWFORD_TOWN": (119, 563),
    "LAVARIDGE_TOWN": (222, 188),
    "FALLARBOR_TOWN": (154, 85),
    "VERDANTURF_TOWN": (188, 290),
    "PACIFIDLOG_TOWN": (631, 427),
    "PETALBURG_CITY": (85, 392),
    "SLATEPORT_CITY": (324, 444),
    "MAUVILLE_CITY": (341, 290),
    "RUSTBORO_CITY": (51, 273),
    "FORTREE_CITY": (461, 85),
    "LILYCOVE_CITY": (683, 188),
    "MOSSDEEP_CITY": (887, 256),
    "SOOTOPOLIS_CITY": (768, 324),
    "EVER_GRANDE_CITY": (973, 375),
    # 34 routes (same as ROUTE_AT)
    "HOENN_ROUTE_101": (188, 427),
    "HOENN_ROUTE_102": (136, 392),
    "HOENN_ROUTE_103": (226, 356),
    "HOENN_ROUTE_104": (51, 358),
    "HOENN_ROUTE_105": (51, 461),
    "HOENN_ROUTE_106": (68, 546),
    "HOENN_ROUTE_107": (188, 563),
    "HOENN_ROUTE_108": (276, 563),
    "HOENN_ROUTE_109": (324, 529),
    "HOENN_ROUTE_110": (324, 358),
    "HOENN_ROUTE_111": (324, 170),
    "HOENN_ROUTE_112": (273, 188),
    "HOENN_ROUTE_113": (239, 85),
    "HOENN_ROUTE_114": (112, 85),
    "HOENN_ROUTE_115": (51, 188),
    "HOENN_ROUTE_116": (140, 256),
    "HOENN_ROUTE_117": (256, 290),
    "HOENN_ROUTE_118": (409, 290),
    "HOENN_ROUTE_119": (427, 170),
    "HOENN_ROUTE_120": (495, 146),
    "HOENN_ROUTE_121": (580, 188),
    "HOENN_ROUTE_122": (597, 258),
    "HOENN_ROUTE_123": (529, 290),
    "HOENN_ROUTE_124": (785, 222),
    "HOENN_ROUTE_125": (887, 205),
    "HOENN_ROUTE_126": (768, 286),   # moved off Sootopolis
    "HOENN_ROUTE_127": (870, 324),
    "HOENN_ROUTE_128": (892, 392),
    "HOENN_ROUTE_129": (887, 427),
    "HOENN_ROUTE_130": (802, 427),
    "HOENN_ROUTE_131": (700, 427),
    "HOENN_ROUTE_132": (580, 427),
    "HOENN_ROUTE_133": (495, 427),
    "HOENN_ROUTE_134": (392, 427),
    # Caves, landmarks and sub-areas from hoenn_places.json (moved apart where shared)
    "HOENN_ABANDONED_SHIP": (256, 563),
    "HOENN_ANCIENT_TOMB": (495, 166),
    "HOENN_BATTLE_FRONTIER": (802, 505),
    "HOENN_CAVE_OF_ORIGIN": (752, 312),   # moved off Sootopolis
    "HOENN_DESERT_RUINS": (324, 192),
    "HOENN_FIERY_PATH": (294, 188),
    "HOENN_GRANITE_CAVE": (95, 565),
    "HOENN_ISLAND_CAVE": (51, 427),
    "HOENN_JAGGED_PASS": (290, 154),
    "HOENN_METEOR_FALLS": (85, 154),
    "HOENN_MIRAGE_ISLAND": (775, 427),    # moved off Pacifidlog onto Route 130
    "HOENN_MT_CHIMNEY": (256, 154),
    "HOENN_MT_PYRE": (594, 238),
    "HOENN_NEW_MAUVILLE": (324, 324),
    "HOENN_PETALBURG_WOODS": (51, 338),   # moved off Route 104
    "HOENN_RUSTURF_TUNNEL": (119, 256),
    "HOENN_SAFARI_ZONE": (597, 154),
    "HOENN_SCORCHED_SLAB": (495, 85),
    "HOENN_SEAFLOOR_CAVERN": (870, 392),
    "HOENN_SEALED_CHAMBER": (427, 427),
    "HOENN_SHOAL_CAVE": (878, 233),
    "HOENN_SKY_PILLAR": (735, 395),       # moved onto Sky Pillar island
    "HOENN_SOUTHERN_ISLAND": (461, 563),
    "HOENN_TEAM_HIDEOUT": (704, 188),
    "HOENN_VICTORY_ROAD": (973, 396),
    # Fixed areas placed beside their leading area
    "HOENN_ALTERING_CAVE": (205, 344),
    "HOENN_ARTISAN_CAVE": (801, 524),
    "HOENN_BATTLE_PYRAMID": (801, 486),
    "HOENN_DESERT_UNDERPASS": (131, 66),
    "HOENN_MAGMA_HIDEOUT": (275, 169),
    "HOENN_MARINE_CAVE": (51, 492),
    "HOENN_MIRAGE_TOWER": (324, 150),
    "HOENN_OCEANIC_MUSEUM": (332, 464),
    "HOENN_SPACE_CENTER": (905, 250),
    "HOENN_TERRA_CAVE": (70, 112),
    "HOENN_TRAINER_HILL": (328, 256),
    "HOENN_TRICK_HOUSE": (324, 386),
    "HOENN_WEATHER_INSTITUTE": (427, 146),
}

# Roaming Latias / Latios: each route's own spot
ROUTE_AT = {k: POINTS[f"HOENN_ROUTE_{k}"] for k in range(101, 135)}

# (an indoor area: the place it belongs to, where the map shows you)
SAME = {"FORTREE_CITY_UPPER": "FORTREE_CITY"} | {f"HOENN_TRICK_HOUSE_{k}": "HOENN_TRICK_HOUSE" for k in range(1, 7)}

TOWN_STYLE = {k: "none" for k in ("Sootopolis City", "Fortree City", "Ever Grande City", "Slateport City", "Lilycove City", "Rustboro City", "Mauville City", "Mossdeep City", "Pacifidlog Town")}
SHIFT = {"Oldale Town": (112, 0)}   # (off Route 101's marker)
EXTRA_LABELS = []
BIG_PEAKS = []
CAP_NEAR = []

CLOUDS = [
    (110, 70, 260),
    (1810, 75, 260),
    (1790, -80, 280),
    (120, -85, 260),
]


def rules(a, r, g, b, xx, yy):
    """Hoenn's flat tracing colours: sea blue (b > g), highland brown (r > g), no snow."""
    sea = b > g
    hill = (r > g) & ~sea
    snow = np.zeros_like(sea, dtype=bool)
    return sea, hill, snow


# ---- the landmarks, after the game's own maps of each place (Emerald's and Omega Ruby's) ----
GLASS, BLUE, RED, GOLD, GREEN, LEAF = (150, 194, 208), (92, 122, 176), (196, 88, 72), (222, 188, 98), (116, 148, 84), (92, 134, 74)
PALE, WOOD, GREY, SLATE, CREAM, TILE, WATER, FOAM, THATCH = (232, 224, 208), (172, 126, 86), (164, 164, 170), (104, 104, 124), (222, 204, 164), (200, 108, 82), (84, 142, 176), (226, 240, 240), (222, 182, 92)


def box(q, x, y, w, h, col, roof=None, rh=8):
    q.fill([(x - w, y), (x + w, y), (x + w, y - h), (x - w, y - h)], col)
    if roof: q.fill([(x - w - 2, y - h), (x + w + 2, y - h), (x, y - h - rh)], roof)


def flat(q, x, y, w, h, col, roof):
    """A house under a broad hipped roof."""
    q.fill([(x - w, y), (x + w, y), (x + w, y - h), (x - w, y - h)], col); q.fill([(x - w - 2, y - h + 1), (x + w + 2, y - h + 1), (x + w - 3, y - h - 6), (x - w + 3, y - h - 6)], roof)
    q.fill([(x - 1.8, y), (x + 1.8, y), (x + 1.8, y - 5), (x - 1.8, y - 5)], DARK)


@mark(134, 100, 1.0)
def sootopolis(q):
    """Sootopolis: a drowned white crater, its houses on terraces climbing the inner wall round the lagoon, open to the sea only from below."""
    ring = [(-60, -30), (-57, -50), (-44, -66), (-24, -78), (0, -84), (26, -79), (45, -66), (58, -49), (61, -30), (52, -13), (32, -3), (0, 0), (-34, -3), (-53, -14)]
    q.fill(ring, (206, 200, 188)); q.fill([(x * .92, -40 + (y + 40) * .86 - 2) for x, y in ring], (240, 234, 220)); q.fill([(x * .76, -40 + (y + 40) * .68 - 1) for x, y in ring], (222, 214, 198)); q.fill([(x * .62, -40 + (y + 40) * .52) for x, y in ring], (240, 234, 220))
    q.oval(0, -37, 30, 16, WATER); q.oval(-6, -40, 15, 5, (124, 178, 200), False)
    for i, (x, y) in enumerate(ring):
        n = ring[(i + 1) % len(ring)]; m = ((x + n[0]) / 2, (y + n[1]) / 2); q.line([m, (m[0] * .9, -40 + (m[1] + 40) * .88)], (150, 140, 126), 255)
    for x, y in ((-46, -36), (46, -36), (-37, -52), (37, -52), (-19, -61), (19, -61), (-39, -19), (39, -19)): box(q, x, y, 4.6, 7, WHITE, (112, 156, 196), 5)
    q.fill([(-7, -54), (7, -54), (6, -64), (0, -68), (-6, -64)], (196, 188, 174)); q.oval(0, -54, 3.4, 6, DARK, True, 180, 360); q.oval(0, -44, 6, 3.4, GREEN); q.oval(0, -47, 5, 4.4, LEAF)
    q.oval(0, -28, 9, 3.6, CREAM); box(q, 0, -28, 5, 5, PALE, GOLD, 5)


@mark(78, 84, .95)
def pyre(q):
    """Mt. Pyre: a steep burial mountain wrapped in mist, a green path up to the graves on its crown."""
    q.fill([(-29, 0), (-25, -20), (-18, -38), (-12, -56), (-5, -66), (6, -67), (13, -56), (19, -38), (26, -19), (30, 0)], (158, 134, 122)); q.fill([(6, -67), (13, -56), (19, -38), (26, -19), (30, 0), (9, 0), (10, -30)], (126, 104, 98), False)
    for y, w in ((-14, 25), (-28, 21), (-42, 16)): q.line([(-w, y), (-w * .3, y + 3), (w * .4, y - 1), (w, y + 1)], (92, 70, 66), 255, 2)
    q.fill([(-3, 0), (4, 0), (2, -20), (6, -36), (0, -54), (-4, -54), (1, -36), (-3, -20)], (136, 164, 106), False); q.oval(0, -64, 9, 3.6, (136, 164, 106))
    for x, y in ((-6, -64), (0, -67), (6, -64), (-10, -44), (11, -44), (-15, -28), (15, -28), (-18, -13), (18, -13)): q.fill([(x - 2.3, y), (x + 2.3, y), (x + 2.3, y - 5), (x, y - 7.4), (x - 2.3, y - 5)], (226, 222, 214))
    for x, y, r in ((-24, -34, 13), (22, -48, 12), (-18, -6, 14), (22, -8, 13)): q.oval(x, y, r, r * .32, (228, 230, 224), False)


@mark(118, 66, 1.05)
def fortree(q):
    """Fortree: wooden huts among the great treetops, rope bridges strung from one to the next."""
    for a, b in (((-40, -26), (-14, -30)), ((-14, -30), (14, -30)), ((14, -30), (40, -26))):
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 5); q.line([a, m, b], WOOD, 255, 4); q.line([(a[0], a[1] - 5), (m[0], m[1] - 5), (b[0], b[1] - 5)], WOOD, 255); [q.line([(m[0] + k, m[1] - 4), (m[0] + k, m[1])], WOOD, 255) for k in (-6, 0, 6)]
    for x, y in ((-42, 0), (-14, -4), (14, -4), (42, 0)):
        q.fill([(x - 3, y), (x + 3, y), (x + 2.4, y - 24), (x - 2.4, y - 24)], (146, 106, 72)); [q.oval(x + dx, y - 40 + dy, r, r * .8, LEAF) for dx, dy, r in ((-8, 2, 9), (8, 2, 9), (0, -5, 10))]
        q.fill([(x - 11, y - 24), (x + 11, y - 24), (x + 11, y - 27), (x - 11, y - 27)], WOOD); box(q, x, y - 27, 7, 8, CREAM, (166, 116, 72), 8); q.fill([(x - 2, y - 27), (x + 2, y - 27), (x + 2, y - 32), (x - 2, y - 32)], DARK)
    for x in (-28, 0, 28): q.oval(x, -5, 8, 5, GREEN)


@mark(56, 104, .92)
def skypillar(q):
    """The Sky Pillar: an ancient round tower, floor on narrowing floor, its crown broken and its bands worn."""
    for k, (w, y) in enumerate(((19, 0), (16.5, -17), (14.5, -33), (12.5, -48), (11, -62))):
        h = 17 - k * .8; q.fill([(-w, y), (w, y), (w - 1, y - h), (-w + 1, y - h)], (208, 190, 152)); q.fill([(w * .35, y), (w, y), (w - 1, y - h), (w * .35, y - h)], (172, 152, 120), False)
        q.fill([(-w - 1.6, y - h + 3), (w + 1.6, y - h + 3), (w + 1.6, y - h), (-w - 1.6, y - h)], (110, 146, 124)); [q.oval(x * w, y - 3, 2.2, 6, DARK, False, 180, 360) for x in ((-.5, 0, .5) if k else (-.55, .55))]
    q.fill([(-10, -76), (10, -76), (10, -82), (6, -79), (4, -88), (0, -81), (-4, -92), (-7, -83), (-10, -86)], (208, 190, 152)); q.oval(0, 0, 4.6, 9, DARK, True, 180, 360); q.line([(5, -40), (2, -46), (6, -52)], (110, 88, 70), 255); q.oval(-14, 0, 7, 3, GREEN); q.oval(15, 0, 6, 3, GREEN)


@mark(92, 104, 1.0)
def evergrande(q):
    """Ever Grande: the great waterfall, flowered terraces above it and the Pokémon League's hall on the height."""
    q.fill([(-40, 0), (-39, -20), (-30, -34), (-23, -52), (23, -53), (31, -35), (39, -20), (41, 0)], (170, 142, 122)); q.fill([(-29, -34), (30, -35), (23, -53), (-23, -52)], (142, 168, 106)); q.fill([(-39, -20), (-16, -20), (-16, -30), (-30, -34)], (142, 168, 106)); q.fill([(39, -20), (16, -20), (16, -30), (30, -34)], (142, 168, 106))
    q.fill([(-15, 0), (15, 0), (13, -31), (-13, -31)], WATER); [q.line([(x, -30), (x * 1.12, -2)], FOAM, 255, 2) for x in (-10, -5, 0, 5, 10)]; q.oval(0, 0, 18, 4, FOAM, False)
    for x, y in ((-27, -24), (-22, -26), (25, -24), (21, -27), (-20, -40), (20, -41)): q.oval(x, y, 1.8, 1.8, (226, 140, 160), False)
    q.fill([(-22, -45), (22, -45), (22, -60), (-22, -60)], PALE); q.fill([(-26, -59), (26, -59), (19, -68), (-19, -68)], (92, 128, 176)); box(q, 0, -66, 9, 10, WHITE, GOLD, 9)
    for x in (-22, 22): q.fill([(x - 4, -45), (x + 4, -45), (x + 4, -68), (x - 4, -68)], WHITE); q.fill([(x - 6, -67), (x + 6, -67), (x, -78)], (92, 128, 176))
    for x in (-12, 12): q.fill([(x - 2.4, -49), (x + 2.4, -49), (x + 2.4, -56), (x - 2.4, -56)], GLASS)
    q.oval(0, -45, 5, 10, DARK, True, 180, 360)


@mark(96, 62, 1.05)
def slateport(q):
    """Slateport: striped market stalls, the harbour's red hall, the white lighthouse over the sea."""
    flat(q, -8, -15, 12, 11, PALE, TILE); flat(q, -31, -14, 8, 9, WHITE, BLUE); q.fill([(26, -2), (38, -2), (36, -34), (28, -34)], WHITE); q.fill([(26.6, -11), (37.4, -11), (37, -18), (27, -18)], (126, 158, 196)); q.fill([(25, -34), (39, -34), (39, -37), (25, -37)], GREY); q.oval(32, -38, 5, 7, GOLD, True, 180, 360); flat(q, 12, -12, 7, 8, PALE, SLATE)
    for x, c in ((-34, RED), (-18, BLUE), (-2, (112, 160, 104)), (14, RED)): q.line([(x - 5.4, 0), (x - 5.4, -7)], WOOD, 255, 2); q.line([(x + 5.4, 0), (x + 5.4, -7)], WOOD, 255, 2); q.fill([(x - 7.5, -6), (x + 7.5, -6), (x + 5.4, -12), (x - 5.4, -12)], c); q.line([(x - 2.4, -6), (x - 1.8, -12)], WHITE, 255, 2); q.line([(x + 2.4, -6), (x + 1.8, -12)], WHITE, 255, 2)


@mark(100, 68, 1.0)
def lilycove(q):
    """Lilycove: the department store above the bay, the museum's white columns, the lighthouse out on its cape."""
    q.fill([(-20, -12), (4, -12), (4, -46), (-20, -46)], (240, 228, 206)); q.fill([(-23, -45), (7, -45), (4, -50), (-20, -50)], TILE); [q.fill([(x - 2.6, y), (x + 2.6, y), (x + 2.6, y - 5), (x - 2.6, y - 5)], GLASS) for x in (-15, -8, -1) for y in (-20, -29, -38)]
    q.fill([(-44, -9), (-25, -9), (-25, -22), (-44, -22)], WHITE); q.fill([(-46, -21), (-23, -21), (-34.5, -30)], (180, 196, 214)); [q.line([(x, -10), (x, -20)], (150, 160, 176), 255, 2) for x in (-41, -36.5, -32.5, -28)]
    for x, y, c in ((-28, 0, TILE), (-9, 0, BLUE), (11, -3, TILE)): flat(q, x, y, 7.5, 7, PALE, c)
    q.oval(35, -1, 12, 4, CREAM); q.fill([(31, -2), (40, -2), (38.4, -32), (32.6, -32)], WHITE); q.fill([(31.6, -12), (39.4, -12), (39, -19), (32, -19)], RED); q.fill([(30.4, -32), (40.6, -32), (40.6, -35), (30.4, -35)], GREY); q.oval(35.5, -35, 4, 6.6, GOLD, True, 180, 360)


@mark(92, 60, 1.05)
def rustboro(q):
    """Rustboro: streets of cut stone, the Devon Corporation's great block over them."""
    q.fill([(-17, -14), (17, -14), (17, -42), (-17, -42)], (214, 196, 160)); q.fill([(-20, -41), (20, -41), (17, -47), (-17, -47)], (170, 150, 118)); [q.fill([(x - 2.4, y), (x + 2.4, y), (x + 2.4, y - 5), (x - 2.4, y - 5)], GLASS) for x in (-11, -4, 4, 11) for y in (-24, -33)]; q.fill([(-4, -14), (4, -14), (4, -22), (-4, -22)], DARK)
    for x, y, h, c in ((-32, -10, 16, CREAM), (32, -10, 17, (206, 188, 152)), (-23, 0, 11, (206, 188, 152)), (0, 0, 9, CREAM), (23, 0, 11, CREAM)):
        q.fill([(x - 9, y), (x + 9, y), (x + 9, y - h), (x - 9, y - h)], c); q.fill([(x - 10.5, y - h + 1), (x + 10.5, y - h + 1), (x + 10.5, y - h - 2.4), (x - 10.5, y - h - 2.4)], (158, 138, 108)); q.line([(x - 8, y - 4), (x - 3, y - 4)], (158, 138, 108), 255); q.line([(x + 2, y - 7), (x + 8, y - 7)], (158, 138, 108), 255); q.fill([(x - 2, y), (x + 2, y), (x + 2, y - 5), (x - 2, y - 5)], DARK)


@mark(96, 70, 1.0)
def mauville(q):
    """Mauville: the bright city of the crossroads, the Game Corner's lamps and Wattson's Gym among its roofs."""
    for x, y, w, h, c, r in ((-26, -12, 9, 26, (232, 220, 168), GOLD), (-6, -16, 9, 38, (240, 232, 214), (196, 120, 84)), (14, -14, 9, 29, (214, 222, 232), BLUE), (32, -9, 8, 19, (232, 220, 168), TILE)):
        q.fill([(x - w, y), (x + w, y), (x + w, y - h), (x - w, y - h)], c); q.fill([(x - w - 1.6, y - h + 1), (x + w + 1.6, y - h + 1), (x + w - 1.6, y - h - 5), (x - w + 1.6, y - h - 5)], r); [q.fill([(x + k - 2, y - j), (x + k + 2, y - j), (x + k + 2, y - j - 4.4), (x + k - 2, y - j - 4.4)], GLASS) for k in (-4, 4) for j in range(9, h - 5, 8)]
    q.fill([(-39, 0), (-12, 0), (-12, -12), (-39, -12)], (206, 120, 110)); q.fill([(-41, -11), (-10, -11), (-13, -17), (-38, -17)], GOLD); [q.oval(x, -14, 1.5, 1.5, WHITE, False) for x in (-35, -29, -23, -17)]; q.oval(-25.5, 0, 4, 8, DARK, True, 180, 360)
    q.fill([(2, 0), (26, 0), (26, -10), (2, -10)], PALE); q.fill([(-1, -9), (29, -9), (22, -17), (6, -17)], GOLD); q.fill([(15, -28), (10, -19), (14, -19), (12, -12), (19, -21), (15, -21)], (250, 226, 110)); q.oval(14, 0, 4, 7, DARK, True, 180, 360)


@mark(92, 78, 1.0)
def mossdeep(q):
    """Mossdeep: the Space Center and its rocket on the pad, blue-roofed houses by the shore."""
    q.line([(20, -6), (20, -50)], GREY, 255, 3); q.line([(20, -46), (30, -46)], GREY, 255, 2); q.line([(20, -28), (28, -28)], GREY, 255, 2); q.fill([(18, -4), (42, -4), (40, -9), (20, -9)], GREY)
    q.fill([(26, -10), (36, -10), (36, -44), (31, -60), (26, -44)], WHITE); q.fill([(26, -44), (36, -44), (31, -60)], RED); q.oval(31, -36, 2.4, 2.4, GLASS); [q.fill([(31 + s * 5, -22), (31 + s * 11, -9), (31 + s * 5, -11)], RED) for s in (-1, 1)]
    q.fill([(-20, -12), (12, -12), (12, -28), (-20, -28)], WHITE); q.fill([(-22, -27), (14, -27), (11, -31), (-19, -31)], BLUE); q.oval(-4, -31, 8, 8, GLASS, True, 180, 360); [q.fill([(x - 2.6, -17), (x + 2.6, -17), (x + 2.6, -23), (x - 2.6, -23)], GLASS) for x in (-14, -4, 6)]
    for x, y, c in ((-34, -7, TILE), (-22, 1, BLUE), (-3, 1, TILE)): flat(q, x, y, 7.5, 7, PALE, c)


@mark(96, 58, 1.0)
def pacifidlog(q):
    """Pacifidlog: thatched huts on log rafts, tied together by floating planks."""
    q.line([(-28, -20), (0, -26), (28, -20)], WOOD, 255, 4); q.line([(-28, -20), (-20, -3), (20, -3), (28, -20)], WOOD, 255, 4); q.line([(0, -26), (0, -4)], WOOD, 255, 4)
    for x, y, c in ((0, -24, THATCH), (-29, -17, THATCH), (29, -17, THATCH), (-19, 0, THATCH), (19, 0, THATCH)):
        q.fill([(x - 13, y), (x + 13, y), (x + 11, y - 5), (x - 11, y - 5)], WOOD); q.line([(x - 12, y - 2), (x + 12, y - 2)], (110, 78, 50), 255); q.fill([(x - 7, y - 4), (x + 7, y - 4), (x + 7, y - 10), (x - 7, y - 10)], CREAM); q.fill([(x - 10, y - 9), (x + 10, y - 9), (x + 5, y - 17), (x - 5, y - 17)], c); q.oval(x, y - 18, 3.4, 2.6, (238, 204, 112)); q.fill([(x - 2, y - 4), (x + 2, y - 4), (x + 2, y - 8), (x - 2, y - 8)], DARK)


@mark(58, 40, 1.0)
def springs(q):
    """Lavaridge's hot springs: a rock-ringed pool, steam rising."""
    [q.oval(math.cos(math.radians(a)) * 20, -9 + math.sin(math.radians(a)) * 7.4, 5, 4, (150, 140, 132)) for a in range(0, 360, 36)]; q.oval(0, -9, 16, 5.6, (128, 196, 200)); q.oval(-4, -10, 7, 2, (192, 226, 224), False)
    for x in (-8, 1, 9): q.line([(x, -14), (x - 2.4, -19), (x + 1.6, -24), (x - 1, -30)], (238, 238, 232), 255, 3)


@mark(70, 62, 1.0)
def frontier(q):
    """The Battle Frontier: the Battle Tower between the Dome and the Pyramid."""
    q.fill([(-7, -8), (9, -8), (7, -46), (-5, -46)], (226, 214, 190)); q.fill([(-8, -45), (10, -45), (1, -56)], RED); [q.fill([(-3, y), (5, y), (5, y - 4), (-3, y - 4)], GLASS) for y in (-16, -25, -34)]
    q.fill([(-31, -1), (-6, -1), (-6, -10), (-31, -10)], PALE); q.oval(-18.5, -10, 13, 12, (104, 148, 190), True, 180, 360); q.line([(-18.5, -22), (-18.5, -10)], WHITE, 255)
    q.fill([(5, 0), (33, 0), (19, -23)], (214, 180, 114)); q.fill([(19, -23), (33, 0), (24, 0)], (182, 148, 92), False); [q.line([(19 - w, y), (19 + w, y)], (150, 118, 74), 255) for y, w in ((-6, 10), (-12, 6.5))]


@mark(66, 44, .95)
def ship(q):
    """The Abandoned Ship, run aground and listing, its paint long gone."""
    q.fill([(-26, -7), (-18, 3), (19, 5), (28, -13), (-26, -13)], (160, 112, 84)); q.fill([(-22, -1), (-18, 3), (19, 5), (23, -2)], (122, 78, 60), False); q.fill([(-14, -13), (-12, -23), (11, -22), (12, -13)], (214, 200, 176)); q.fill([(-3, -23), (-1, -34), (6, -33), (5, -23)], (150, 84, 64)); [q.oval(x, -18, 2, 2, DARK, False) for x in (-8, -1, 6)]
    q.line([(18, -13), (21, -33)], WOOD, 255, 2); q.line([(-28, 4), (-12, 6), (6, 5), (28, 7)], FOAM, 255, 3); q.line([(-6, -7), (2, -3), (-1, 1)], (92, 58, 44), 255, 2)


@mark(40, 58, .95)
def mirage(q):
    """The Mirage Tower: a wavering spire of sand and stone in the desert."""
    q.fill([(-13, 0), (13, 0), (9, -14), (10, -28), (6, -46), (1, -40), (-3, -50), (-7, -38), (-9, -26), (-10, -14)], (226, 196, 134)); q.fill([(3, 0), (13, 0), (9, -14), (10, -28), (6, -46), (4, -28)], (194, 160, 104), False)
    [q.line([(-w, y), (w, y + 1)], (150, 116, 72), 255) for y, w in ((-13, 9), (-26, 8), (-36, 6))]; [q.oval(x, y, 2, 3.6, DARK, False, 180, 360) for x, y in ((-3, -17), (3, -29), (-2, -31))]; q.oval(0, 0, 4, 8, DARK, True, 180, 360); q.oval(0, 0, 18, 3, (232, 208, 148), False)


@mark(56, 46, 1.0)
def meteor(q):
    """Meteor Falls: a cave mouth with the waterfall pouring down beside it."""
    q.fill([(-25, 0), (-22, -20), (-12, -33), (5, -36), (18, -26), (25, 0)], (168, 142, 116)); q.fill([(5, -36), (18, -26), (25, 0), (15, 0)], (134, 110, 92), False); q.oval(-9, 0, 7, 14, DARK, True, 180, 360)
    q.fill([(2, 0), (13, 0), (11, -27), (4, -28)], WATER); q.line([(5.6, -26), (4.6, -2)], FOAM, 255, 2); q.line([(9, -26), (10, -2)], FOAM, 255, 2); q.oval(7, 0, 11, 3.4, FOAM, False)


MARKS = {k: globals()[k] for k in "sootopolis pyre fortree skypillar evergrande slateport lilycove rustboro mauville mossdeep pacifidlog springs frontier ship mirage meteor".split()}
LANDMARKS = [("volcano", 256, 154), ("pyre", 597, 253), ("sootopolis", 768, 350), ("skypillar", 737, 400), ("evergrande", 973, 398), ("mossdeep", 884, 268), ("mirage", 324, 152), ("ship", 256, 566), ("slateport", 326, 462),
             ("lilycove", 680, 203), ("rustboro", 56, 285), ("mauville", 338, 302), ("frontier", 802, 516), ("pacifidlog", 631, 440), ("fortree", 461, 99), ("springs", 226, 200), ("meteor", 85, 160),
             ("cave", 88, 568), ("cave", 122, 256)]
