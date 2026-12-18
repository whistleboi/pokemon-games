"""Johto, painted in Hisui's style (Jordan 12-17: "can you try copying the art style of hisui for a johto map?" ... "Wire it
in"). The shapes come from HeartGold / SoulSilver's own artwork of the region (Bulbapedia's JohtoMap.png, 1961 x 1316,
used at 1024 x 687; only its shapes are used, it is not shipped). Towns, routes and landmarks are placed by hand from it.
    python dev/builders/painted_map.py johto <the artwork, 1024 wide> [out.png | --wire]
"""
import numpy as np

KEY = "JOHTO"
FILE = "graphics/region_maps/johto_painted.jpg"
ART = (1024, 687)
ROUTE_PREFIX = "JOHTO_ROUTE_"
ML, MT, MR, MB = 120, 10, 70, 30   # (sea added round the artwork, in its pixels; Kanto runs on east)
COAST_LEFT = True                   # (the land ends a little past the artwork's left edge)
# places, in the artwork's frame: (name, x, y, kind)  kind: city / town / spot / sea
PLACES = [
    ("Cianwood City", 96, 338, "town"), ("Olivine City", 270, 322, "city"), ("Goldenrod City", 386, 428, "city"),
    ("Ecruteak City", 426, 236, "city"), ("Violet City", 516, 318, "city"), ("Azalea Town", 452, 545, "town"),
    ("Cherrygrove City", 584, 466, "town"), ("New Bark Town", 702, 470, "town"), ("Mahogany Town", 580, 234, "town"),
    ("Blackthorn City", 702, 228, "city"), ("Silver League", 946, 322, "town")]
SPOTS = [("Lake of Rage", 560, 112), ("Ilex Forest", 412, 500), ("National Park", 378, 298), ("Ruins of Alph", 436, 360),
         ("Mt. Mortar", 505, 196), ("Mt. Silver", 900, 268), ("Whirl Islands", 250, 425), ("Union Cave", 525, 450),
         ("Ice Path", 640, 206), ("Tohjo Falls", 902, 452), ("Safari Zone", 30, 388)]
ROUTES = [   # (dotted trails; "sea": over the water)
    [(584, 466), (640, 463), (702, 470)],                                   # 29
    [(702, 470), (760, 472), (840, 468), (902, 462), (930, 440), (932, 380), (946, 322)],   # 27, 26
    [(946, 322), (902, 318), (900, 250)],                                   # 28
    [(584, 466), (590, 410), (592, 350), (588, 322), (540, 318)],          # 30, 31
    [(516, 330), (506, 380), (505, 440), (488, 468), (462, 520), (452, 545)],   # 32, 33
    [(452, 545), (414, 512), (398, 470), (390, 445)],                      # Ilex, 34
    [(386, 410), (386, 340), (378, 300)],                                   # 35
    [(378, 300), (430, 302), (480, 306), (516, 318)],                       # 36
    [(440, 302), (434, 262), (426, 240)],                                   # 37
    [(410, 236), (340, 236), (288, 242), (286, 285), (272, 318)],          # 38, 39
    [(578, 234), (565, 180), (560, 122)],                                   # 43
    [(442, 240), (500, 244), (540, 240), (578, 234)],                       # 42
    [(580, 234), (630, 238), (668, 234), (702, 228)],                       # 44, Ice Path
    [(702, 240), (690, 280), (690, 400), (660, 440), (640, 463)],          # 45, 46
    [(96, 360), (60, 390), (18, 400)],                                      # 47, 48
]
SEA_ROUTES = [[(285, 350), (262, 390), (220, 392), (160, 372), (120, 350)]]   # 40, 41
RIVERS = [[(700, 236), (690, 280), (688, 400), (720, 430), (760, 468)], [(0, 396), (40, 404), (80, 418)],
          [(560, 130), (566, 170), (575, 225)]]
LANDMARKS = [("tin", 418, 196), ("burned", 400, 222), ("sprout", 524, 282), ("lighthouse", 254, 314), ("radio", 356, 410),
             ("park", 378, 302), ("ruins", 432, 350), ("rocks", 226, 404), ("rocks", 264, 402), ("rocks", 230, 432), ("rocks", 266, 434)]
# (each after HGSS's own artwork of Johto: the Tin Tower in the trees north of Ecruteak, the Burned Tower in it, Sprout
# Tower in Violet's pond, Olivine's lighthouse on its north-west edge, the Radio Tower on Goldenrod's west waterfront)


# The Town Map's points (map_points.json "region_maps" JOHTO), in the artwork's frame: each town on its own houses.
POINTS = {
    "NEW_BARK_TOWN": (702, 470), "CHERRYGROVE_CITY": (584, 466), "VIOLET_CITY": (516, 318), "AZALEA_TOWN": (452, 545),
    "GOLDENROD_CITY": (386, 428), "ECRUTEAK_CITY": (426, 236), "OLIVINE_CITY": (270, 322), "CIANWOOD_CITY": (96, 338),
    "MAHOGANY_TOWN": (580, 234), "BLACKTHORN_CITY": (702, 228), "RUINS_OF_ALPH": (432, 350),
    "ECRUTEAK_DANCE_THEATER": (446, 226), "POKEATHLON_DOME": (390, 385), "OLIVINE_LIGHTHOUSE": (254, 312),
    "MR_POKEMONS_HOUSE": (592, 385), "MT_SILVER_CITY": (900, 300), "SILVER_LEAGUE_PLATEAU": (946, 322)}
# Where each route sits, for the roaming beasts (src/world/roamers.py MAP_AT): along its trail.
ROUTE_AT = {29: (640, 463), 30: (590, 410), 31: (565, 320), 32: (506, 400), 33: (470, 520), 34: (394, 470), 35: (386, 365),
            36: (450, 304), 37: (434, 262), 38: (340, 236), 39: (287, 270), 42: (510, 242), 43: (565, 170), 44: (630, 236),
            45: (690, 320), 46: (660, 440)}



TOWN_STYLE = {"Ecruteak City": "trad", "Azalea Town": "trad", "Mahogany Town": "trad", "Goldenrod City": "block"}
SHIFT = {"Mahogany Town": (10, 0), "Blackthorn City": (60, 0), "Ecruteak City": (-70, 0), "Goldenrod City": (-30, 0),
         "Cherrygrove City": (-60, 6), "New Bark Town": (40, 6), "Cianwood City": (0, 10)}   # (label nudges, in map pixels)
EXTRA_LABELS = [("Kanto", 1050, 300, 34)]   # (Kanto runs on off the east edge)
# Mt. Silver: one great snowy peak over its range, as Hisui's Coronet stands over its own; peaks near it get snowy tops
BIG_PEAKS = [((900, 250), [(-95, 0, 90), (105, 0, 100), (0, 20, 150)])]
CAP_NEAR = [((900, 250), 380)]
# clouds (map pixels; a negative y counts from the bottom): the fog over the north, as HGSS's own map has it
CLOUDS = [(200, 60, 420), (640, 40, 460), (1150, 50, 420), (1640, 70, 380), (1860, 330, 240), (1640, -90, 340), (180, -100, 300)]


def rules(a, r, g, b, xx, yy):
    """Sea, highland and snow from HGSS's artwork's colours."""
    sea = ((b > r + 30) & (b > g - 25)) | ((yy > 615) & (r > 200))   # (the white haze along the bottom is sea)
    sea &= ~((xx > 780) & (yy < 330))   # (Mt. Silver's blue-grey snow is not water)
    brown = (r >= g - 4) & (r - b > 12) & ~sea
    hill = brown & ~sea & (xx > 430)   # (the north-west is forest under fog, not rock)
    snow = (b >= r - 6) & (r > 120) & (xx > 790) & (xx < 990) & (yy > 110) & (yy < 280) & ~(b > r + 30)
    sea |= (yy > 560) & (xx < 300)   # (the haze along the bottom-left left a stray islet)
    return sea, hill, snow
