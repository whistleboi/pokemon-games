"""The Orange Islands, painted in Hisui's style. Their shapes, places and routes are Orange Islands Beta 5.7's own Town Map (our
Orange's source game): its picture (tile screen 0x8028f8, tiles 0x86b0e0, palettes 0x3ef2dc in the game file, read as FireRed's by
kanto_handoff/frlg_map_tools/fregion_map.py) and its place grid (0x3f2490, FireRed's second map). Its routes A to X are our 49 to 74.
The tracing copy stays outside the repo:
    python dev/builders/painted_maps/orange.py "<sources>/orange islands/town map/orange_5.7_town_map.png" "<sources>/maps/orange_1024.png"
    python dev/builders/painted_map.py orange "<sources>/maps/orange_1024.png" [out.png | --wire]
"""
import numpy as np

KEY = "ORANGE"
FILE = "graphics/region_maps/orange_painted.jpg"
ART = (1024, 664)
ROUTE_PREFIX = "ORANGE_ROUTE_"
ML = MR = 12
MT, MB = 6, 2
MIN_BLOB = 0
TREES = "palm"
LANES_AT_SEA = True
GX, GY = 5.45, 5.0   # (picture pixels to one of the game's; a little wider than tall, to fill the screen)


def T(cx, cy):
    """A spot on the game's place grid (a square's middle is .5) -> the picture."""
    return round((8 * cx + 4) * GX), round((8 * cy + 6) * GY)


# (name, area, grid square's middle, kind)
TOWNS = [("Valencia Island", "VALENCIA_ISLAND", 4.6, 11.5), ("Tangelo Island", "TANGELO_ISLAND", 1.6, 10.5), ("Mikan Island", "MIKAN_ISLAND", 1.6, 7.5),
         ("Mandarin North", "MANDARIN_NORTH", 4.5, 6.4), ("Sunburst Island", "SUNBURST_ISLAND", 4.6, 8.5), ("Kinnow Island", "KINNOW_ISLAND", 14.6, 8.5),
         ("Navel Island", "NAVEL_ISLAND", 20.4, 7.75), ("Moro Island", "MORO_ISLAND", 19.4, 11.5), ("Golden Island", "GOLDEN_ISLAND", 15.6, 12.4),
         ("Murcott Island", "MURCOTT_ISLAND", 17.6, 13.5), ("Mandarin South", "MANDARIN_SOUTH", 12.4, 14.5), ("Yambera", "YAMBERA", 12.4, 12.5),
         ("Trovitopolis", "TROVITOPOLIS", 10.4, 13.6), ("Trovita Island", "TROVITA_ISLAND", 8.4, 13.4), ("Shamouti Island", "SHAMOUTI_ISLAND", 11.4, 4.4),
         ("Ascorbia Island", "ASCORBIA_ISLAND", 18.6, 2.4), ("Kumquat Island", "KUMQUAT_ISLAND", 11.5, 2.4), ("Pummelo Island", "PUMMELO_ISLAND", 6.6, 1.4),
         ("Tarroco Island", "TARROCO_ISLAND", 8.5, .5), ("Hamlin Island", "HAMLIN_ISLAND", 10.6, .4), ("Desert Town", "ORANGE_ROUTE_64", 10.4, 12.45)]   # (Route 64's own town)
WILD = [("Pinkan Island", "PINKAN_ISLAND", 8.2, 9.5), ("Fukuhara Island", "FUKUHARA_ISLAND", 12.2, 9.6), ("Grapefruit Islands", "SEVEN_GRAPEFRUITS", 20.1, 9.3),
        ("Cleopatra Island", "CLEOPATRA_ISLAND", 15.3, 4.3), ("Butwal Island", "BUTWAL_ISLAND", 16.3, 2.3), ("Rind Island", "RIND_ISLAND", 6.4, 3.4),
        ("Salveyo Island", "SALVEYO_ISLAND", 3.9, 2.4), ("Fairchild Island", "FAIRCHILD_ISLAND", 10, 7.8), ("Crystal Cave", "CRYSTAL_CAVE", 5.9, 8.1)]
PLACES = [(n, *T(x, y), "city" if n == "Trovitopolis" else "town") for n, _k, x, y in TOWNS]
SPOTS = [(n, *T(x, y)) for n, _k, x, y in WILD]
POINTS = {k: T(x, y) for _n, k, x, y in TOWNS + WILD} | {k: T(x, y) for k, x, y in (
    # places with no square of their own on the game's map, by their town; Shamouti's three islets under it
    ("FIRE_ISLAND", 10.5, 5.8), ("ICE_ISLAND", 11.2, 5.95), ("LIGHTNING_ISLAND", 11.9, 5.8), ("MT_NAVEL", 21.1, 6.75), ("BAY_CAVE", 12.9, 9.45),
    ("TANGELO_JUNGLE", 2.4, 10.1), ("VALENCIA_PARK", 5.4, 11.2), ("ASCORBIA_FOREST", 19.5, 2.1), ("MURCOTT_MEADOWS", 18.6, 13.5),
    ("MANDARIN_UNDERGROUND", 4.2, 5.9), ("TROVITOPOLIS_SEWERS", 11, 14.2), ("HAMLIN_FIELDS", 11.3, .3), ("SHOWBOAT", 15.5, 8.9),
    # the routes, each on its own squares (the game's A to X)
    ("ORANGE_ROUTE_49", 2.8, 11.5), ("ORANGE_ROUTE_50", 1.5, 9), ("ORANGE_ROUTE_53", 2.5, 6.5), ("ORANGE_ROUTE_54", 4.5, 7.55),
    ("ORANGE_ROUTE_55", 5.7, 9.5), ("ORANGE_ROUTE_56", 9.5, 9.5), ("ORANGE_ROUTE_57", 14, 9.5), ("ORANGE_ROUTE_58", 18.7, 7.5),
    ("ORANGE_ROUTE_59", 20.5, 8.45), ("ORANGE_ROUTE_59_SOUTH", 19.5, 10.4), ("ORANGE_ROUTE_60", 17.2, 11.5), ("ORANGE_ROUTE_61", 16.4, 13.5),
    ("ORANGE_ROUTE_62", 15, 14.5), ("ORANGE_ROUTE_63", 12.4, 13.5), ("ORANGE_ROUTE_65", 9.4, 13.5), ("ORANGE_ROUTE_66", 8.5, 12.1),
    ("ORANGE_ROUTE_67", 12.5, 6), ("ORANGE_ROUTE_68", 17, 4.5), ("ORANGE_ROUTE_69", 14, 2.5), ("ORANGE_ROUTE_70", 9.5, 2.5),
    ("ORANGE_ROUTE_71", 8.4, 3.5), ("ORANGE_ROUTE_72", 4.5, 3.5), ("ORANGE_ROUTE_73", 7.5, .5), ("ORANGE_ROUTE_74", 9.5, .5))}
# (New Island, the airship and the way back to Pallet Town aren't on the game's map)


def way(*pts):
    return [T(*p) for p in pts]


ROUTES = [way((8.4, 13.5), (10.4, 13.5)), way((10.4, 13.6), (10.4, 12.5), (12.4, 12.5)), way((12.4, 12.5), (12.4, 14.5))]   # (Mandarin's three)
SEA_ROUTES = [
    way((1.5, 6.5), (1.5, 11.5), (4.5, 11.5)), way((1.5, 6.5), (4.5, 6.5), (4.5, 11.5)), way((4.5, 9.5), (14.5, 9.5), (14.5, 7.5), (20.5, 7.5)),
    way((20.5, 7.5), (20.5, 9.5)), way((19.5, 9.5), (19.5, 11.5), (15.5, 11.5), (15.5, 13.5), (17.5, 13.5), (17.5, 14.5), (12.5, 14.5)),
    way((12.5, 6.5), (9.5, 6.5), (9.5, 11.5), (8.5, 11.5), (8.5, 13.5)), way((12.5, 6.5), (12.5, 4.5), (18.5, 4.5), (18.5, 2.5), (9.5, 2.5), (9.5, 3.5)),
    way((9.5, 3.5), (4.5, 3.5), (4.5, 1.5), (6.5, 1.5)), way((6.5, 1.5), (6.5, .5), (10.5, .5))]
RIVERS = []

# land under a town's or a cave's mark on the game's map, and islets a little bigger: (grid x, y, half width, half height in squares)
ROOM = [(x, y, .74, .58) for _n, _k, x, y in TOWNS] + [
    (10.5, 5.8, .27, .21), (11.2, 5.95, .27, .21), (11.9, 5.8, .27, .21), (21, 7.25, 1.15, .6), (5.9, 8.4, .65, .42), (2.4, 10.4, .55, .5), (5.4, 11.3, .5, .5),
    (19.4, 2.3, .55, .5), (18.6, 13.6, .7, .5), (12.65, 9.55, .85, .45), (4.3, 6, .7, .45), (15.4, 8.7, .45, .4), (10.2, 8, .9, .6), (11.2, .4, .65, .45),
    (8.2, 9.5, .7, .45), (10.6, 13.7, .9, .7), (9.3, 14.1, .6, .4), (7.35, 1.55, .74, .42)] + [(x, y, .27, .21) for x, y in (
    (18.45, 8.75), (19.05, 9.4), (19.55, 8.7), (20.1, 9.3), (20.75, 8.8), (20.85, 9.65), (21.4, 9.2))]   # (the seven Grapefruits)
# the game's drawings that stand up off the land - its great trees, two hills - not shapes of the land: (x0, y0, x1, y1)
OFF = [(2, 9, 3.05, 9.95), (5, 9.9, 6.1, 10.9), (19, .8, 20.3, 1.85), (10, 6.4, 11.1, 7.45), (17.9, 12.1, 19.1, 13), (12.1, 10.8, 13.4, 11.85),
       (20, 5.5, 21.8, 6.9), (5.3, 7.2, 6.7, 8),
       (10.3, 5.05, 12.3, 5.9), (18.4, 8.3, 21.5, 10.1)]   # (and the small islets ROOM draws a little apart)

HILLS = SNOWS = []
FORESTS = [(*T(x, y), w, h) for x, y, w, h in ((2.4, 10.4, 50, 40), (5.4, 11.3, 44, 40), (19.4, 2.2, 50, 40), (10.2, 7.8, 80, 44), (18.8, 13.6, 60, 40),
                                              (10.6, 14.9, 130, 50), (8.2, 9.5, 40, 20))]
SANDS = [(*T(10.9, 12.55), 130, 50), (*T(15.6, 12.4), 90, 50), (*T(17.4, 7.2), 60, 40)]   # (Mandarin's desert, Golden Island, the sandbank)
LANDMARKS = [
    ("snow_peak", *T(21.05, 7.15)), ("cave", *T(5.95, 8.35)), ("cave", *T(12.9, 9.6)),
    ("great_tree", *T(2.55, 10.35)), ("great_tree", *T(5.5, 11.2)), ("great_tree", *T(19.55, 2.15)), ("great_tree", *T(10.5, 7.75)), ("great_tree", *T(18.7, 13.5)),
    ("great_tree", *T(9.7, 14.85)), ("great_tree", *T(11.1, 15)),
    ("stadium", *T(7.45, 1.7)),   # (the Orange League's, on Pummelo)
    ("whirl", *T(7, 9.0)), ("whirl", *T(8.45, 8.6)), ("whirl", *T(9.15, 9.05)), ("whirl", *T(8.45, 10.6)),
]
ROUTE_AT = {}
TOWN_STYLE = {"Trovitopolis": "block"}
SHIFT = {"Kinnow Island": (24, -104), "Tarroco Island": (-78, -100)}   # (over their islands: under, one read as Fukuhara's, one hid the stadium)
EXTRA_LABELS = []
BIG_PEAKS = []
CLOUDS = [(1860, 50, 220), (40, 60, 240), (1840, -50, 260), (90, -60, 260), (560, 1190, 200)]


def rules(a, r, g, b, xx, yy):
    """The tracing picture's own flat colours: blue sea, green land."""
    return b > g, np.zeros_like(r, bool), np.zeros_like(r, bool)


def trace(src, out):
    """The game's Town Map picture (240 x 160) -> the tracing picture: its land, the town marks' own ground under them."""
    from PIL import Image, ImageDraw
    a = np.asarray(Image.open(src).convert("RGB")).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    land = ((g > b + 25) & (g > 60)) | ((r > b + 30) & (r > 90))   # (greens, brown shores, sand; the red marks too: ROOM covers them)
    land[:18] = land[:, :24] = land[:, 216:] = False
    land[130:150, 196:216] = False   # (the button)
    for x0, y0, x1, y1 in OFF:
        land[round((y0 + 4) * 8):round((y1 + 4) * 8), round((x0 + 4) * 8):round((x1 + 4) * 8)] = False
    for _n, _k, x, y in TOWNS:   # (the marks' squares: only what ROOM gives)
        cx, cy = int(x) + 4, int(max(0, y)) + 4
        land[cy * 8:cy * 8 + 8, cx * 8:cx * 8 + 8] = False
    big = 4
    im = Image.new("L", (ART[0] * big, ART[1] * big))
    d = ImageDraw.Draw(im)
    for y, x in np.argwhere(land):
        ax, ay = T(x / 8 - 4, y / 8 - 4)
        d.rectangle([(ax - .6) * big, (ay - .6) * big, (ax + GX + .6) * big, (ay + GY + .6) * big], fill=255)
    for x, y, w, h in ROOM:
        ax, ay = T(x, y)
        d.ellipse([(ax - w * 8 * GX) * big, (ay - h * 8 * GY) * big, (ax + w * 8 * GX) * big, (ay + h * 8 * GY) * big], fill=255)
    d.rectangle([v * big for v in (*T(9.6, 12.1), *T(12.9, 14.6))], fill=255)   # (Mandarin's own middle, under its three towns and roads)
    m = np.asarray(im.resize(ART, Image.LANCZOS)) > 128
    Image.fromarray(np.where(m[..., None], (110, 170, 90), (60, 120, 200)).astype(np.uint8)).save(out)
    print(out)


if __name__ == "__main__":
    import sys
    trace(*sys.argv[1:3])
