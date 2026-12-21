"""The Sevii Islands, painted in Hisui's style. Their true shapes are FireRed's own three island maps (its Town Map draws land
and water routes apart; the composite Town Map we had draws every route as land, so it can't be traced), saved with Bulbapedia's
area pages. Each island is drawn bigger than the sea between them, each where FireRed has it. The tracing copy stays outside
the repo:
    python dev/builders/painted_maps/sevii.py "<sources>/sevii islands" "<sources>/maps/sevii_true_1024.png"
    python dev/builders/painted_map.py sevii "<sources>/maps/sevii_true_1024.png" [out.png | --wire]
"""
import numpy as np

KEY = "SEVII"
FILE = "graphics/region_maps/sevii_painted.jpg"
ART = (1024, 680)
ROUTE_PREFIX = "SEVII_ROUTE_"
ML = MT = MR = MB = 0
MIN_BLOB = 0

# each group: FireRed's map it is on (0-2), its box there, the middle of that box, and where that goes in the picture
G = 3.95   # (picture pixels to one of FireRed's)
GROUPS = {
    "one": (0, (10, 36, 36, 114), (23, 74), (176, 188)),
    "two": (0, (70, 70, 100, 114), (85, 92), (430, 128)),
    "three": (0, (114, 104, 170, 138), (142, 120), (766, 130)),
    "four": (1, (28, 44, 46, 60), (36, 52), (388, 330)),
    "navel": (1, (84, 74, 100, 90), (91, 82), (534, 282)),
    "five": (1, (118, 84, 164, 138), (141, 110), (836, 352)),
    "six": (2, (128, 14, 172, 94), (150, 54), (640, 500)),
    "seven": (2, (30, 60, 92, 122), (57, 93), (196, 530)),
    "birth": (2, (146, 112, 164, 132), (155, 122), (852, 594)),
}


def U(group, x, y):
    """A spot on FireRed's map -> the picture."""
    _n, _box, (cx, cy), (ax, ay) = GROUPS[group]
    return round(ax + (x - cx) * G), round(ay + (y - cy) * G)


# land the little map has no room to draw, under a town or a landmark: (group, x, y, half width, half height) in FireRed's pixels
ROOM = [("one", 20, 83.5, 8, 6.5), ("one", 28, 45, 14, 9), ("one", 19.5, 104, 6, 6), ("two", 83.5, 91, 10, 8), ("three", 156, 116, 8, 7),
        ("three", 123, 115.5, 8, 6), ("four", 36, 52, 14, 9), ("navel", 91, 82, 8, 6.5), ("five", 139.5, 108, 8.5, 6.5),
        ("five", 161, 92, 6, 5), ("five", 155.5, 134, 6.5, 5), ("five", 139.5, 91, 4, 3), 
        ("five", 124, 100, 5, 4), ("five", 148.5, 111, 6, 8), ("five", 157.5, 117, 2.6, 4), ("six", 135.5, 26, 6.5, 9), ("six", 155, 46, 9, 6),
        ("six", 152, 62, 8.5, 6.5), ("seven", 52, 65, 7, 5.5), ("seven", 52, 83.5, 8.5, 7), ("seven", 57, 97, 7, 9), ("birth", 155, 122, 7, 7),
        ("seven", 85.5, 116, 5, 3.6), ("six", 147, 84, 7, 5.5)]

HILLS = SNOWS = []
FORESTS = [(*U("three", 121, 115), 60, 44), (*U("six", 158, 45), 40, 40), (*U("two", 84, 83), 70, 50), (*U("one", 19, 106), 44, 30),
           (*U("birth", 155, 121), 44, 44)]

PLACES = [
    ("One Island", *U("one", 20, 83.5), "town"),
    ("Two Island", *U("two", 83.5, 92), "town"),
    ("Three Island", *U("three", 155.7, 116), "town"),
    ("Four Island", *U("four", 32, 53), "town"),
    ("Five Island", *U("five", 139.6, 108), "town"),
    ("Six Island", *U("six", 152, 61.5), "town"),
    ("Seven Island", *U("seven", 52, 83.5), "town"),
]
AT = {
    "MT_EMBER": U("one", 28, 42), "KINDLE_ROAD": U("one", 29, 67), "TREASURE_BEACH": U("one", 19.5, 102),
    "CAPE_BRINK": U("two", 84, 78), "BOND_BRIDGE": U("three", 138, 116), "BERRY_FOREST": U("three", 123, 116),
    "THREE_ISLE_PORT": U("three", 158, 127), "ICEFALL_CAVE": U("four", 44, 49), "NAVEL_ROCK": U("navel", 91, 83),
    "WATER_LABYRINTH": U("five", 131, 100), "RESORT_GORGEOUS": U("five", 139.5, 91), "LOST_CAVE": U("five", 161, 93),
    "FIVE_ISLE_MEADOW": U("five", 149, 107), "ROCKET_WAREHOUSE": U("five", 149, 115), "MEMORIAL_PILLAR": U("five", 155.5, 134.5),
    "SEVII_ALTERING_CAVE": U("six", 136, 22), "OUTCAST_ISLAND": U("six", 135, 31), "GREEN_PATH": U("six", 142, 46),
    "PATTERN_BUSH": U("six", 153, 46), "WATER_PATH": U("six", 164, 57), "RUIN_VALLEY": U("six", 156, 77), "DOTTED_HOLE": U("six", 147, 85),
    "TRAINER_TOWER": U("seven", 52, 66), "CANYON_ENTRANCE": U("seven", 54, 93), "SEVAULT_CANYON": U("seven", 61.5, 103),
    "TANOBY_RUINS": U("seven", 58, 115.5), "BIRTH_ISLAND": U("birth", 155, 123),
}
VIEW_KEYS = ["FARAWAY_ISLAND"]   # (on none of FireRed's maps, so no point; there, the Town Map still opens on Sevii)
SPOTS = [("Mt. Ember", *U("one", 28, 48)), ("Kindle Road", *AT["KINDLE_ROAD"]), ("Treasure Beach", *AT["TREASURE_BEACH"]),
         ("Cape Brink", *AT["CAPE_BRINK"]), ("Berry Forest", *AT["BERRY_FOREST"]), ("Icefall Cave", *AT["ICEFALL_CAVE"]),
         ("Resort Gorgeous", AT["RESORT_GORGEOUS"][0], AT["RESORT_GORGEOUS"][1] - 38), ("Lost Cave", *AT["LOST_CAVE"]), ("Memorial Pillar", *AT["MEMORIAL_PILLAR"]),
         ("Outcast Island", *AT["OUTCAST_ISLAND"]), ("Pattern Bush", *AT["PATTERN_BUSH"]), ("Ruin Valley", *AT["RUIN_VALLEY"]),
         ("Trainer Tower", *AT["TRAINER_TOWER"]), ("Sevault Canyon", *AT["SEVAULT_CANYON"]), ("Tanoby Ruins", *AT["TANOBY_RUINS"]),
         ("Navel Rock", *AT["NAVEL_ROCK"], "NAVEL_ROCK"), ("Birth Island", *AT["BIRTH_ISLAND"], "BIRTH_ISLAND")]   # (once you've been)

# trails over land, dashed lanes over the water routes FireRed's map colours blue
ROUTES = [
    [U("one", 21, 83), U("one", 28, 78), U("one", 29, 67), U("one", 31, 59)],                    # Kindle Road
    [U("two", 83.5, 91), U("two", 84, 78)],                                                       # Cape Brink
    [U("three", 155, 116), U("three", 144, 116)],                                                 # Bond Bridge
    [U("three", 156, 117), U("three", 158, 127)],                                                 # Three Isle Port
    [U("four", 32, 52), U("four", 43, 51)],                                                       # Icefall Cave
    [U("five", 140, 108), U("five", 149, 107), U("five", 149, 115)],                              # Five Isle Meadow
    [U("six", 135, 31), U("six", 136, 23)],                                                       # Outcast Island
    [U("six", 161, 47), U("six", 153, 46), U("six", 147, 46)],                                                       # Green Path's land end
    [U("six", 161, 69), U("six", 156, 77), U("six", 147, 85)],                                    # Ruin Valley
    [U("seven", 52, 84), U("seven", 54, 93), U("seven", 61.5, 103), U("seven", 62.5, 108)],         # Sevault Canyon
]
SEA_ROUTES = [
    [U("one", 31, 57), U("one", 28, 53)],                                                         # to Mt. Ember
    [U("one", 20, 88), U("one", 19.5, 99)],                                                       # to Treasure Beach
    [U("three", 144, 116), U("three", 129, 116)],                                                 # to Berry Forest
    [U("five", 139, 105), U("five", 137, 100), U("five", 128, 100)],                              # Water Labyrinth
    [U("five", 137, 100), U("five", 140, 91), U("five", 156, 92)],                                # Resort Gorgeous, Lost Cave
    [U("five", 150, 115), U("five", 154, 119), U("five", 155.5, 130)],                            # to the Memorial Pillar
    [U("six", 135, 34), U("six", 135, 46), U("six", 145, 46)],                                    # Green Path
    [U("six", 161, 49), U("six", 164, 57), U("six", 161, 68)],                                                       # Water Path
    [U("six", 155, 61), U("six", 164, 57)],
    [U("seven", 52, 79), U("seven", 52, 69)],                                                     # to Trainer Tower
    [U("seven", 34, 115), U("seven", 58, 115.5), U("seven", 80, 116)],                            # Tanoby Ruins
]
RIVERS = []

LANDMARKS = [
    ("volcano", *U("one", 28, 50)),
    ("cave", *U("four", 44, 50)), ("cave", *U("five", 161, 93.5)), ("cave", *U("six", 136, 22.5)), ("cave", *U("six", 147, 86)),
    ("crags", *U("seven", 57.5, 100)), ("crags", *U("six", 156, 82)), ("crags", *U("navel", 91, 84.5)),
    ("villa", *U("five", 139.5, 92)), ("pillar", *U("five", 155.5, 135.5)), ("trainer_tower", *U("seven", 52, 67)),
    ("ruins", *U("seven", 85.5, 116.5)),
]
POINTS = {n.upper().replace(" ", "_"): (x, y) for n, x, y, _k in PLACES} | AT
ROUTE_AT = {}
TOWN_STYLE = {}
SHIFT = {}
EXTRA_LABELS = []
BIG_PEAKS = []
CLOUDS = [(1830, 60, 260), (1090, 50, 230), (1850, -70, 240), (70, -40, 230), (50, 640, 220)]


def rules(a, r, g, b, xx, yy):
    """The tracing picture's own flat colours: blue sea, green land."""
    return b > g, np.zeros_like(r, bool), np.zeros_like(r, bool)


def trace(folder, out):
    """FireRed's three island maps (three pages' copies each, so the red "you are here" box drops out) -> the tracing picture."""
    import glob
    from PIL import Image, ImageDraw
    pages = [("Kindle_Road", "Bond_Bridge", "Treasure_Beach"), ("Water_Labyrinth", "Resort_Gorgeous", "Five_Isle_Meadow"),
             ("Water_Path", "Tanoby_Ruins", "Outcast_Island")]
    maps = []
    for names in pages:
        a = np.stack([np.asarray(Image.open(glob.glob(f"{folder}/*/*Islands_{n}_Map.png")[0]).convert("RGB")) for n in names])
        a = np.median(a, 0).astype(int)
        r, g, b = a[..., 0], a[..., 1], a[..., 2]
        maps.append(((g > r + 40) & (g > b + 40)) | ((r > 200) & (g > 140) & (b < 110)))   # (its greens; its orange hills)
    big = 4
    im = Image.new("L", (ART[0] * big, ART[1] * big))
    d = ImageDraw.Draw(im)
    for name, (n, (x0, y0, x1, y1), _c, _at) in GROUPS.items():
        for y in range(y0, y1):
            for x in range(x0, x1):
                if maps[n][y, x]:
                    ax, ay = U(name, x, y)
                    d.rectangle([(ax - .6) * big, (ay - .6) * big, (ax + G + .6) * big, (ay + G + .6) * big], fill=255)
    for name, x, y, w, h in ROOM:
        ax, ay = U(name, x, y)
        d.ellipse([(ax - w * G) * big, (ay - h * G) * big, (ax + w * G) * big, (ay + h * G) * big], fill=255)
    m = np.asarray(im.resize(ART, Image.LANCZOS)) > 128
    Image.fromarray(np.where(m[..., None], (110, 170, 90), (60, 120, 200)).astype(np.uint8)).save(out)
    print(out)


if __name__ == "__main__":
    import sys
    trace(*sys.argv[1:3])
