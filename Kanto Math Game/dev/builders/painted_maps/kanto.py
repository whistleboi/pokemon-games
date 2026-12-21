"""Kanto, painted in Hisui's style.
The shapes come from Pokémon: Let's Go, Pikachu! and Let's Go, Eevee!'s own artwork of the region
(Bulbapedia's PE_Kanto_Map.png by kawayoo, 2571 x 1818, used at 1024 x 724; only its shapes are used,
it is not shipped). Towns, routes and landmarks are placed by hand from it.
    python dev/builders/painted_map.py kanto <the artwork, 1024 wide> [out.png | --wire]
"""
import numpy as np

KEY = "KANTO"
FILE = "graphics/region_maps/kanto_painted.jpg"
ART = (1024, 724)
ROUTE_PREFIX = "KANTO_ROUTE_"
ML, MT, MR, MB = 220, 80, 120, 100   # (wide west margin for Johto; sea around north/east/south like Johto)
COAST_LEFT = False                   # (Johto joins Kanto by land and runs off the west edge)
COAST_TOP = True
COAST_RIGHT = True
COAST_BOTTOM = True

# Johto's east edge running off the west side of the map, joined to Kanto past Indigo Plateau / Viridian / Route 22
# and curving down along Route 26-27's south coast.
LANDS = [
    [(-240, 20), (45, 20), (95, 110), (110, 210), (165, 315), (150, 385),
     (88, 455), (25, 496), (-65, 502), (-160, 494), (-240, 480)],
    [(322, 220), (362, 220), (362, 260), (322, 260)],   # Close top of channel west of Celadon
    [(366, 634), (412, 634), (416, 650), (408, 662), (370, 662), (362, 650)],   # Seafoam Islands on Route 20 sea lane
]

# Sink the old south Seafoam blob so only the island on the Cinnabar-Fuchsia lane remains
SEAS = [
    [(362, 666), (422, 666), (422, 700), (362, 700)],
]

# Specks from Pokemon drawn on the LGPE artwork read as tiny lakes/islands; clear blobs under 400 px
# except real islands & lakes named in KEEP.
MIN_BLOB = 400
KEEP = [
    (222, 668),   # Cinnabar Island
    (389, 648),   # Seafoam Islands (on Cinnabar-Fuchsia sea lane)
    (517, 409),   # Vermilion Bay
    (472, 526),   # Fuchsia / Safari lagoon
    (641, 94),    # Cerulean Cape water
]

# Mountains the green LGPE artwork doesn't color brown: (x, y, width, height) ovals in artwork pixels
HILLS = [
    (395, 86, 165, 108),    # Mt. Moon (shifted slightly north of route trail so peaks draw cleanly)
    (792, 205, 130, 110),   # Rock Tunnel range north of Lavender
    (108, 130, 96, 150),    # Victory Road & Indigo Plateau range
    (72, 260, 96, 220),     # Johto border range west of Viridian
    (-95, 225, 175, 145),   # Mt. Silver range on Johto's east edge
]

# Snowy ground on Johto's Mt. Silver
SNOWS = [
    (-95, 220, 120, 95),
]

# Thick dark woods with crowded pines: (x, y, width, height) ovals in artwork pixels
FORESTS = [
    (235, 245, 74, 92),     # Viridian Forest
    (182, 160, 68, 74),     # Woods west of Pewter
    (290, 178, 66, 60),     # Woods east of Pewter
]

# places, in the artwork's frame: (name, x, y, kind)  kind: city / town
PLACES = [
    ("Indigo Plateau", 102, 96, "town"),
    ("Pewter City", 238, 150, "city"),
    ("Cerulean City", 560, 108, "city"),
    ("Celadon City", 484, 242, "city"),
    ("Saffron City", 628, 250, "city"),
    ("Lavender Town", 778, 292, "town"),
    ("Viridian City", 235, 330, "city"),
    ("Vermilion City", 648, 386, "city"),
    ("Pallet Town", 235, 462, "town"),
    ("Fuchsia City", 516, 558, "city"),
    ("Cinnabar Island", 222, 668, "town"),
]

SPOTS = [
    ("Mt. Silver", -95, 232),
    ("Tohjo Falls", -60, 428),
    ("Bill's House", 659, 13),
    ("Mt. Moon", 395, 118),
    ("Rock Tunnel", 756, 200),    # Separated from Power Plant, over the mountain ridge north of Lavender
    ("Power Plant", 884, 150),    # East by the river coast
    ("Victory Road", 112, 168),
    ("Viridian Forest", 235, 245),
    ("Cycling Road", 368, 420),   # On the coast road from Celadon south to Fuchsia
    ("Safari Zone", 516, 524),
    ("Seafoam Islands", 389, 648),
]

ROUTES = [   # (from the game's own Town Map grid: dev/builders/painted_routes.py)
    [(235, 330), (234, 379), (232, 420), (235, 462)],   # 1
    [(238, 150), (232, 197), (227, 240), (230, 283), (235, 330)],   # 2
    [(238, 150), (270, 150), (300, 148), (334, 146), (369, 145), (366, 97)],   # 3
    [(366, 97), (402, 97), (438, 98), (474, 99), (506, 102), (531, 105), (560, 108)],   # 4
    [(560, 108), (580, 156), (613, 202), (628, 250)],   # 5
    [(628, 250), (627, 300), (636, 343), (648, 386)],   # 6
    [(484, 242), (528, 246), (580, 249), (628, 250)],   # 7
    [(628, 250), (661, 254), (696, 265), (737, 282), (778, 292)],   # 8
    [(560, 108), (610, 128), (644, 128), (665, 113), (713, 119), (758, 123)],   # 9 (south of Cerulean Cape water)
    [(758, 123), (766, 179), (773, 237)],   # 10
    [(778, 292), (773, 237)],   # 10_SOUTH
    [(648, 386), (680, 393), (711, 400), (746, 412), (784, 419)],   # 11
    [(778, 292), (780, 336), (782, 376), (784, 419), (786, 465), (787, 513), (749, 509)],   # 12
    [(674, 510), (710, 505), (749, 509)],   # 13
    [(674, 510), (665, 554), (618, 555)],   # 14
    [(516, 558), (564, 557), (618, 555)],   # 15
    [(356, 287), (358, 243), (374, 243), (410, 243), (447, 242), (484, 242)],   # 16
    [(356, 287), (356, 338), (357, 387), (356, 438), (356, 485), (361, 538)],   # 17
    [(361, 538), (385, 547), (421, 542), (454, 550), (483, 554), (516, 558)],   # 18
    [(146, 283), (149, 330), (193, 329), (235, 330)],   # 22
    [(102, 96), (117, 144), (133, 191), (141, 237), (146, 283)],   # 23
    [(615, 10), (573, 8), (565, 58), (560, 108)],   # 24
    [(615, 10), (659, 13)],   # 25
]

SEA_ROUTES = [   # (from the game's own Town Map grid: dev/builders/painted_routes.py)
    [(516, 558), (525, 606), (535, 654), (497, 652)],   # 19
    [(222, 668), (265, 662), (308, 654), (350, 649), (389, 648), (426, 648), (462, 650), (497, 652)],   # 20
    [(235, 462), (234, 524), (225, 605), (222, 668)],   # 21
]

RIVERS = [
    [(-55, 355), (-55, 425), (-40, 495)],                                         # Tohjo Falls stream
    [(560, 108), (566, 72), (566, 40)],                                           # Cerulean Cape stream
    [(836, 155), (868, 155), (892, 178)],                                         # Power Plant river
]

LANDMARKS = [
    ("silph", 636, 240),
    ("celadon_dept", 472, 232),
    ("pokemon_tower", 794, 282),
    ("power_plant", 872, 156),
    ("ss_anne", 602, 392),
    ("cave", 498, 76),    # CERULEAN_CAVE (moved further NW clear of Cerulean City's houses)
    ("cave", 276, 232),   # DIGGLETT_CAVE (moved down beside Route 2, clear of Pewter's houses & label)
    ("cave", 395, 118),   # MT_MOON
    ("cave", 756, 200),   # ROCK_TUNNEL
    ("cave", 112, 168),   # VICTORY_ROAD
]

# (each route: the middle of its own trail in ROUTES; 20 west of Seafoam, so both can be pointed at)
# All 56 Town Map points from assets/data/map_points.json region_maps.KANTO.points (artwork frame)
POINTS = {
    "BILLS_HOUSE": (659, 13),
    "CELADON_CITY": (484, 242),
    "CELADON_GAME_CORNER": (498, 258),
    "CERULEAN_CAVE": (498, 76),
    "CERULEAN_CITY": (560, 108),
    "CINNABAR_ISLAND": (222, 668),
    "CINNABAR_VOLCANO": (232, 654),
    "DIGGLETT_CAVE": (276, 232),
    "FUCHSIA_CITY": (516, 558),
    "INDIGO_PLATEAU": (102, 96),
    "KANTO_POKEMON_TOWER": (792, 286),
    "KANTO_ROUTE_1": (233, 396),
    "KANTO_ROUTE_10": (766, 180),
    "KANTO_ROUTE_10_SOUTH": (776, 264),
    "KANTO_ROUTE_11": (716, 402),
    "KANTO_ROUTE_12": (784, 422),
    "KANTO_ROUTE_13": (711, 505),
    "KANTO_ROUTE_14": (664, 554),
    "KANTO_ROUTE_15": (567, 557),
    "KANTO_ROUTE_16": (399, 243),
    "KANTO_ROUTE_17": (356, 413),
    "KANTO_ROUTE_18": (438, 546),
    "KANTO_ROUTE_19": (529, 625),
    "KANTO_ROUTE_2": (227, 240),
    "KANTO_ROUTE_20": (308, 654),
    "KANTO_ROUTE_21": (229, 565),
    "KANTO_ROUTE_22": (168, 330),
    "KANTO_ROUTE_23": (132, 188),
    "KANTO_ROUTE_24": (568, 37),
    "KANTO_ROUTE_25": (637, 12),
    "KANTO_ROUTE_3": (328, 146),
    "KANTO_ROUTE_4": (463, 99),
    "KANTO_ROUTE_5": (596, 178),
    "KANTO_ROUTE_6": (631, 319),
    "KANTO_ROUTE_7": (556, 248),
    "KANTO_ROUTE_8": (704, 268),
    "KANTO_ROUTE_9": (657, 119),
    "KANTO_SS_ANNE": (602, 392),
    "LAVENDER_TOWN": (778, 292),
    "MT_MOON": (395, 118),
    "PALLET_TOWN": (235, 462),
    "PEWTER_CITY": (238, 150),
    "POKEMON_LEAGUE_GATE": (146, 324),
    "POKEMON_MANSION": (214, 668),
    "POWER_PLANT": (872, 156),
    "ROCKET_HIDEOUT": (498, 260),
    "ROCK_TUNNEL": (756, 200),
    "SAFARI_ZONE": (516, 524),
    "SAFFRON_CITY": (628, 250),
    "SEAFOAM_ISLANDS": (389, 648),
    "SILPH_CITY": (637, 212),
    "UNDERGROUND_PATH": (628, 305),
    "VERMILLION_CITY": (648, 386),
    "VICTORY_ROAD": (112, 168),
    "VIRIDIAN_CITY": (235, 330),
    "VIRIDIAN_FOREST": (235, 245),
}

# Where each route sits, for roaming Pokémon (src/world/roamers.py KANTO_AT)
ROUTE_AT = {
    "1": (233, 396),
    "2": (227, 240),
    "3": (328, 146),
    "4": (463, 99),
    "5": (596, 178),
    "6": (631, 319),
    "7": (556, 248),
    "8": (704, 268),
    "9": (657, 119),
    "10": (766, 180),
    "10_SOUTH": (776, 264),
    "11": (716, 402),
    "12": (784, 422),
    "13": (711, 505),
    "14": (664, 554),
    "15": (567, 557),
    "16": (399, 243),
    "17": (356, 413),
    "18": (438, 546),
    "21": (229, 565),
    "22": (168, 330),
    "23": (132, 188),
    "24": (568, 37),
    "25": (637, 12),
}

TOWN_STYLE = {
    "Saffron City": "block",
    "Celadon City": "block",
    "Vermilion City": "block",
    "Lavender Town": "trad",
}

SHIFT = {
    "Indigo Plateau": (22, 4),
    "Cerulean City": (-56, -2),
    "Celadon City": (-54, 4),
    "Saffron City": (44, 4),
    "Lavender Town": (58, 4),
    "Vermilion City": (46, 6),
    "Viridian City": (-68, 0),
    "Pallet Town": (-52, 4),
    "Fuchsia City": (0, 10),
    "Cinnabar Island": (0, 8),
}

# Label on Johto's land itself (not the sea)
EXTRA_LABELS = [("Johto", -125, 340, 36)]

# Great snowy peak on Johto's Mt. Silver, plus snowy caps on nearby peaks
BIG_PEAKS = [((-95, 215), [(-68, 8, 78), (64, 12, 82), (0, 22, 118)])]
CAP_NEAR = [((-95, 215), 240)]

# Soft cream clouds in the sea corners and upper outer edges (map pixels; negative y counts from bottom)
CLOUDS = [
    (160, 58, 290),
    (1740, 68, 300),
    (1810, 340, 230),
    (1800, 740, 240),
    (1710, -85, 340),
    (220, -85, 320),
]


def rules(a, r, g, b, xx, yy):
    """Sea, highland and snow from LGPE Kanto's artwork colours (PE_Kanto_Map.png)."""
    sea = (b > r + 20) & (b > g - 15)
    # Keep western Indigo Plateau cliffs & north-west corner as land
    sea &= ~((xx < 120) & (yy < 130))
    # Clear stray cloud-like speckles in the open southern & eastern ocean
    sea |= (yy > 605) & (xx > 460)
    sea |= (yy > 605) & (xx < 160)
    sea |= (xx > 910) & (yy > 80)
    # Brown / warm rock ridges for real highlands (plus HILLS ovals above)
    brown = (r >= g - 4) & (r - b > 14) & ~sea
    hill = brown & ~sea
    # Keep Pallet Town's west coast flat (no stray mountain beside Pallet)
    hill &= ~((xx < 260) & (yy > 400) & (yy < 520))
    # Keep Bill's House / Route 25 clear of stray brown mountain peaks
    hill &= ~((xx > 610) & (xx < 740) & (yy < 65))
    # Snow on Mt. Silver is added via SNOWS above
    snow = np.zeros_like(sea, dtype=bool)
    return sea, hill, snow
