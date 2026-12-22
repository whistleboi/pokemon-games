"""The whole world on one sheet, as an old adventure map in Hisui's style (Jordan 12-21: "look at a new world map based on the
regional maps ... doesnt need to be a 1:1 stitched together map ... can be exaggerated in some aspects, like an old adventure
map, but should be comparable and recognizable"). Every region is the true shape its own painted Town Map has
(dev/builders/painted_maps/<region>.py), set smaller, with a few of that map's own landmarks drawn big. Where each region
lies follows Jordan's guide picture; the land between regions (Sinnoh down to Johto and Kanto, Kalos to Paldea, Unova to
Orre and the far north) is ours.

    python dev/builders/painted_world.py "<sources>/maps" [out.png]

    python dev/builders/painted_world.py "<sources>/maps" --wire   (into the game: assets/graphics/region_maps/world_painted.jpg and
        map_points.json's "world": each region's boxes on it and how its own Town Map's spots carry over, for src/states/world_map.py)

Reading a region's shape from its tracing takes a few seconds each: they are kept in <sources>/maps/world/<region>.npy
(delete one after its tracing or colour rules change).
"""
import math
import os
import random
import sys
from types import SimpleNamespace

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import painted_map as pm

GAME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "graphics")
W, H = 2560, 1440        # the finished map; every place below is in these pixels
Z = 1.5                  # painted this much bigger, then shrunk
SEA, LAND, HILL, SNOW, WOOD, DESERT, ROCK = range(7)

# region: (scale, a point of its own Town Map, where that point goes); a scale below 0 turns the region round (Galar, Jordan 12-21: "on the
#  world map, crown tundra should be on the north. galar's regional map is flipped" - its own map has Wyndon at the top)
AT = {
    "galar": (-.26, (980, 700), (335, 354)),
    "kalos": (.330, (960, 630), (395, 735)),
    "paldea": (.330, (680, 700), (405, 1165)),
    "sinnoh": (.325, (840, 640), (1040, 345)),
    "johto": (.235, (1613, 411), (1118, 690)),
    "kanto": (.265, (175, 415), (1118, 690)),
    "hoenn": (.265, (900, 600), (915, 1090)),
    "sevii": (.125, (960, 637), (1268, 978)),
    "orange": (.140, (960, 615), (1612, 945)),
    "alola": (.225, (960, 685), (1535, 1242)),
    "decolore": (.115, (960, 615), (1645, 645)),
    "unova": (.320, (960, 630), (2185, 540)),
    "orre": (.300, (960, 626), (2132, 1150)),
}
PIECES = {               # (parts of a region's map set apart, a little bigger: (region, box on its map, scale, where its middle goes))
    "blueberry": ("paldea", (1430, 800, 1850, 1200), .200, (2448, 778)),
}
CUT = {                  # (land kept: the rest of the map, running off its own edges, becomes sea)
    "galar": None, "paldea": (0, 0, 1330, 1364), "sinnoh": None, "unova": None,
    "kalos": (0, 60, 1850, 1240), "johto": (0, 60, 1640, 1149), "kanto": (150, 0, 1920, 1272),
}
# the land between: (outline, class), under the regions
BETWEEN = [
    # Kitakami: a valley inland, wooded mountains on every side; its own map has no coast, so this one is ours
    ([(1392, 268), (1440, 246), (1500, 238), (1560, 252), (1604, 274), (1622, 318), (1602, 356), (1614, 404), (1566, 440), (1508, 432), (1462, 452), (1408, 430), (1378, 386), (1392, 340), (1368, 304)], LAND),
    ([(1380, 262), (1500, 246), (1612, 256), (1626, 330), (1616, 430), (1560, 380), (1562, 312), (1500, 288), (1430, 306), (1420, 360), (1450, 412), (1560, 420), (1500, 450), (1390, 440), (1370, 350)], WOOD),
    ([(1452, 312), (1530, 306), (1548, 350), (1500, 372), (1448, 356)], HILL),
    ([(985, 530), (1095, 530), (1150, 590), (1290, 596), (1290, 640), (1000, 640), (900, 610)], LAND),
    ([(1015, 520), (1075, 520), (1110, 600), (1180, 640), (1060, 660), (1010, 600)], HILL),
    ([(480, 880), (650, 870), (640, 990), (612, 1090), (510, 1070), (520, 980)], LAND),
    ([(500, 890), (640, 880), (622, 990), (600, 1075), (530, 1050), (535, 980)], HILL),
    ([(1905, 150), (2010, 110), (2180, 128), (2330, 100), (2475, 140), (2500, 260), (2494, 442), (2420, 452), (2380, 470), (2300, 420), (1960, 430),
      (1950, 640), (1868, 738), (1892, 785), (1985, 806), (2130, 812), (2260, 850), (2390, 868), (2440, 960), (2430, 1100), (2468, 1220), (2446, 1320),
      (2380, 1390), (2240, 1378), (2130, 1382), (2050, 1366), (2028, 1322), (2070, 960), (1862, 1102), (1806, 1048), (1812, 950), (1790, 850), (1776, 770), (1796, 700),
      (1760, 610), (1800, 520), (1772, 420), (1850, 330), (1838, 230)], LAND),
    ([(1960, 130), (2170, 100), (2340, 95), (2500, 130), (2505, 210), (2340, 235), (2200, 205), (2030, 225)], SNOW),
    ([(2280, 225), (2360, 215), (2400, 330), (2330, 350)], HILL),
    ([(1890, 300), (1950, 290), (1960, 400), (1900, 420)], HILL),
    ([(1850, 480), (1905, 470), (1890, 660), (1830, 700)], HILL),
    ([(1810, 800), (1960, 780), (2090, 850), (2230, 870), (2230, 930), (2020, 930), (1850, 880)], DESERT),
    ([(2330, 1000), (2480, 960), (2480, 1400), (1960, 1420), (1960, 1325), (2330, 1320)], DESERT),
    ([(1900, 770), (2010, 830), (1985, 880), (1900, 840)], ROCK),
    ([(1790, 330), (1850, 340), (1840, 450), (1780, 440)], WOOD),
    ([(1770, 720), (1840, 730), (1830, 800), (1750, 800)], WOOD),
    ([(2300, 870), (2400, 900), (2425, 1000), (2350, 990)], WOOD),
]
WATER = [[(2086, 352), (2085, 330), (2092, 306), (2104, 284), (2112, 268), (2126, 250)], [(2184, 352), (2185, 332), (2178, 308), (2168, 286), (2158, 268), (2146, 250)],
         [(2133, 118), (2126, 146), (2134, 176), (2128, 206), (2136, 240)]]   # Unova's rivers, up to their lake
LAKES = [(2136, 244, 26, 13)]

# landmarks: (region, its drawing, x, y on its own map or None for its own spot, size)
MARKS = [
    ("johto", "tin", None, 1.0), ("johto", "radio", None, .9), ("johto", "lighthouse", None, .75), ("johto", "ruins", None, .8),
    ("kanto", "silph", None, .85), ("kanto", "pokemon_tower", None, .75), ("kanto", "cave", (700, 330), 1.0),
    ("sinnoh", "volcano", None, .8), ("sinnoh", "league", None, .8), ("sinnoh", "temple", None, .8), ("sinnoh", "tv", None, .7), ("sinnoh", "galactic", None, .7),
    ("hoenn", "volcano", None, .95), ("hoenn", "sootopolis", None, .7), ("hoenn", "pyre", None, .6), ("hoenn", "evergrande", None, .65),
    ("hoenn", "fortree", None, .6), ("hoenn", "mossdeep", None, .65),
    ("kalos", "lumiose", (960, 570), .95), ("kalos", "mastery", None, .8), ("kalos", "palace", (560, 640), .8), ("kalos", "league", None, .9),
    ("kalos", "sundial", None, .9), ("kalos", "falls", None, .75), ("kalos", "treehouse", None, .8),
    ("galar", "wyndon", (975, 320), .85), ("galar", "rosetower", (978, 165), .75), ("galar", "hammerlocke", None, .8), ("galar", "motostoke", None, .85), ("galar", "dojo", None, .9),
    ("galar", "ballonlea", None, .7), ("galar", "dynatree", None, .8),
    ("paldea", "crater", (690, 850), .72), ("paldea", "academy", (690, 1090), .85), ("paldea", "levincia", None, .7), ("paldea", "medali", None, .7), ("paldea", "cascarrafa", None, .7),
    ("alola", "wela", None, .85), ("alola", "aether", None, 1.0), ("alola", "altar", None, .8), ("alola", "canyon", None, .8), ("alola", "resort", None, .7), ("alola", "pagoda", None, .8),
    ("unova", "league", None, .9), ("unova", "entralink", (950, 610), .8), ("unova", "castelia", (968, 1110), .85), ("unova", "skyarrow", None, .7), ("unova", "wheel", (860, 760), .7),
    ("unova", "dragonspiral", None, .8), ("unova", "windmills", (690, 380), .7), ("unova", "pagoda", (1640, 560), .7), ("unova", "works", None, .8),
    ("orre", "mt_battle", (1391, 420), 1.0), ("orre", "realgam", None, .85), ("orre", "gateon", None, .9), ("orre", "libra", None, .8), ("orre", "train", None, .75), ("orre", "citadark", None, .9),
    ("orre", "colosseum", None, .7), ("orre", "relic", None, .8), ("orre", "dome", None, .75),
    ("sevii", "volcano", None, .5), ("sevii", "trainer_tower", None, .6), ("orange", "stadium", None, .55), ("orange", "snow_peak", None, .55), ("orange", "great_tree", (1623, 223), .55), ("decolore", "arena", (1010, 660), .5), ("decolore", "light", (800, 600), .4), ("decolore", "museum", (1282, 1105), .32), ("decolore", "torom", (1219, 160), .3), ("decolore", "greatcave", None, .36), ("decolore", "comet", None, .36), ("decolore", "farm", None, .4), ("decolore", "cove", None, .36), ("decolore", "crags", None, .4), ("decolore", "den", None, .4), ("decolore", "dome", None, .34), ("decolore", "butterfree", None, .4),
]
FREE = [                 # (landmarks away from their region's own ground: region, drawing, x, y here, size)
    ("paldea", "hall", 1540, 366, .8), ("paldea", "plaza", 2452, 784, .95),
    ("johto", "ruins", 1062, 598, .75), ("kanto", "ss_anne", 1432, 912, .75), ("decolore", "queen", 1548, 748, .7),
]
PEAKS = {                # great mountains, at (x, y) on a region's own map: each (dx, dy, size)
    "sinnoh": [((829, 560), True, [(-60, -14, 52), (60, -10, 56), (0, 8, 104)])],
    "johto": [((1613, 440), True, [(-52, -8, 46), (54, -6, 48), (0, 8, 84)])],
    "kalos": [((1488, 300), True, [(-58, -14, 66), (58, -8, 62), (0, 8, 100)])],
    "paldea": [((861, 330), True, [(-48, -8, 44), (48, -4, 44), (0, 8, 74)]), ],
    "galar": [((967, 1426), True, [(-46, -8, 42), (46, -4, 40), (0, 6, 68)])],
    "alola": [((1487, 1050), True, [(-26, -6, 30), (30, -4, 30), (0, 6, 52)])],
    "unova": [((455, 610), True, [(-54, -14, 60), (52, -6, 54), (0, 8, 96)]), ((1403, 520), True, [(-46, -4, 48), (46, -4, 46), (0, 8, 84)])],
}
LANES = [                # the ships, sea to sea
    [(352, 505), (358, 535), (392, 560)], [(640, 640), (740, 600), (800, 520), (850, 500)], [(690, 740), (735, 715), (775, 700)],
    [(905, 745), (880, 830), (860, 900), (850, 950)], [(1385, 848), (1382, 890), (1362, 935)], [(1410, 848), (1420, 905), (1490, 930)],
    [(1500, 740), (1560, 730), (1590, 710)], [(1730, 600), (1760, 590), (1800, 605)], [(1240, 450), (1310, 430), (1372, 390)],
    [(1165, 1165), (1240, 1200), (1335, 1185)], [(1735, 1200), (1850, 1190), (1960, 1130)], [(1660, 1045), (1662, 1080), (1630, 1118)],
    [(620, 1250), (700, 1235), (755, 1195)], [(2395, 700), (2440, 740), (2450, 770)]]
RIBBONS = [("Galar", 545, 300), ("Kalos", 160, 895), ("Paldea", 700, 1310), ("Sinnoh", 1330, 175), ("Johto", 792, 822), ("Kanto", 1400, 545), ("Hoenn", 1040, 1290),
           ("Sevii Islands", 1282, 1092), ("Orange Islands", 1618, 822), ("Alola", 1290, 1262), ("Kitakami", 1495, 208), ("Decolore Islands", 1640, 508),
           ("Unova", 2085, 752), ("Orre", 1935, 1362)]
NAMES = [("Crown Tundra", 338, 116), ("Isle of Armor", 156, 372), ("Mt. Coronet", 1040, 330), ("Mt. Silver", 1118, 712), ("Mt. Chimney", 817, 1016),
         ("Mt. Battle", 2262, 1096), ("Area Zero", 410, 1120), ("Blueberry Academy", 2425, 826), ("Aether Paradise", 1522, 1308), ("Sinjoh Ruins", 1062, 602),
         ("Oni Mountain", 1495, 354), ("Citadark Isle", 1911, 1288)]
CLOUDS = [(1800, 190, 130), (2470, 60, 200), (700, 60, 170), (1230, 1380, 170), (90, 640, 120)]
BEASTS = [(321, 735, 900, 100, .30), (249, 735, 482, 88, .30), (130, 870, 1335, 84, .34), (131, 1790, 1090, 70, .34), (279, 1690, 330, 66, .30), (226, 2290, 765, 60, .3), (382, 90, 1240, 96, .3)]


BOXES = {"PALDEA": [[1368, 238, 1626, 456]]}   # (filled by world(); Kitakami's land is ours, under the regions)
# how a spot on a region's own Town Map (its 1920-wide picture) carries over here: [box on that map or None, scale, a point there, where it goes]
PARTS = {"PALDEA": [[[0, 0, 1330, 1364], *AT["paldea"]], [[1330, 0, 1920, 700], .345, (1633, 341), (1497, 355)], [[1330, 700, 1920, 1364], .2, (1640, 1000), (2448, 778)]]}


def classes(name, maps):
    """Each spot of a region's painted map, at half its size: sea, land, highland, snow, wood, desert or bare rock."""
    kept = os.path.join(maps, "world", name + ".npy")
    if os.path.exists(kept):
        return np.load(kept)
    pm.use(name)
    art = Image.open(os.path.join(maps, ("sevii_true" if name == "sevii" else name) + "_1024.png"))
    land, hill, snow = pm.masks(art)
    pm.GROUND = pm.grounds(art)
    c = land.astype(np.uint8)
    c[(pm.forest_field() > .5) & land] = WOOD
    if pm.GROUND:
        c[(pm.GROUND[0] > .5) & land] = DESERT
        c[(pm.GROUND[2] > .5) & land] = ROCK
    c[hill], c[snow] = HILL, SNOW
    os.makedirs(os.path.dirname(kept), exist_ok=True)
    np.save(kept, c[::2, ::2])
    return c[::2, ::2]


def wobble(w, h, seed, scale, amp):
    """How far a hand-drawn edge strays, at every pixel."""
    keep = pm.W, getattr(pm, "H", h)
    pm.W, pm.H = w, h
    out = [(pm.noise(seed + k, scale, 4) - .5) * 2 * amp for k in (0, 50)]
    pm.W, pm.H = keep
    return out


def world(maps):
    """The world's own classes: the land between, then every region laid on it."""
    w, h = int(W * Z), int(H * Z)
    c = np.zeros((h, w), np.uint8)
    yy, xx = np.mgrid[0:h, 0:w]
    a, b = wobble(w, h, 71, 110, 40)
    a2, b2 = wobble(w, h, 171, 26, 9)
    sx, sy = np.clip(xx + a + a2, 0, w - 1).astype(int), np.clip(yy + b + b2, 0, h - 1).astype(int)
    for pts, k in BETWEEN:
        m = Image.new("L", (w, h))
        ImageDraw.Draw(m).polygon([(x * Z, y * Z) for x, y in pts], fill=255)
        m = np.asarray(m.filter(ImageFilter.GaussianBlur(14)))[sy, sx] > 128
        c[m if k == LAND else m & (c > 0)] = k
    jobs = [(n, None, *AT[n]) for n in ("sinnoh", "johto", "kanto", "unova", "orre", "kalos", "paldea", "galar", "hoenn", "sevii", "orange", "alola", "decolore")]
    for reg, box, s, to in PIECES.values():
        jobs.append((reg, box, s, ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2), to))
    for n, box, s, at, to in jobs:
        src = classes(n, maps).copy()
        cut = box or CUT.get(n)
        if cut:   # (what lies past the cut is sea, along a coast as uneven as any other)
            q, r = wobble(src.shape[1], src.shape[0], 91, 120, 62)
            q2, r2 = wobble(src.shape[1], src.shape[0], 191, 24, 10)
            gy, gx = np.mgrid[0:src.shape[0], 0:src.shape[1]]
            if box:
                q = r = q2 = r2 = 0
            px, py = (gx + q + q2) * 2, (gy + r + r2) * 2
            mx, my, hw, hh = (cut[0] + cut[2]) / 2, (cut[1] + cut[3]) / 2, (cut[2] - cut[0]) / 2, (cut[3] - cut[1]) / 2
            ro = 0 if n != "kalos" else 330   # (Kalos runs off its map at two corners: rounded)
            ex, ey = np.maximum(0, abs(px - mx) - hw + ro), np.maximum(0, abs(py - my) - hh + ro)
            src[(np.hypot(ex, ey) > ro) if ro else (ex > 0) | (ey > 0)] = SEA
        if s < 0:   # (turned round: its south is the world's north)
            src = src[::-1, ::-1]
            at, s = (src.shape[1] * 2 - at[0], src.shape[0] * 2 - at[1]), -s
        f = 2 * s * Z
        tw, th = int(src.shape[1] * f), int(src.shape[0] * f)
        x0, y0 = int((to[0] - at[0] * s) * Z), int((to[1] - at[1] * s) * Z)
        best, pick = np.zeros((th, tw), np.float32) - 1, np.zeros((th, tw), np.uint8)
        for k in range(7):   # (each class shrunk by itself: soft, clean edges)
            v = np.asarray(Image.fromarray((src == k).astype(np.uint8) * 255).resize((tw, th), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.6))).astype(np.float32)
            if k == SEA:
                v = v * 1.0 + .5
                sea = v > 128
            else:
                pick = np.where(v > best, k, pick)
                best = np.maximum(best, v)
        pick[sea] = SEA
        X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(w, x0 + tw), min(h, y0 + th)
        part = pick[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
        dst = c[Y0:Y1, X0:X1]
        ys, xs = np.nonzero(part > 0)
        if len(xs):   # (where the region lies: a tap there opens its own map)
            BOXES.setdefault("PALDEA" if box else n.upper(), []).append([round((X0 + xs.min()) / Z), round((Y0 + ys.min()) / Z), round((X0 + xs.max()) / Z), round((Y0 + ys.max()) / Z)])
        if n in ("unova", "orre") and not box:   # (its bays and rivers too: the land between runs up to its edges)
            dst[:] = part
        else:
            dst[part > 0] = part[part > 0]
    m = Image.new("L", (w, h))
    d = ImageDraw.Draw(m)
    for r in WATER:
        d.line([(x * Z, y * Z) for x, y in r], fill=255, width=int(8 * Z), joint="curve")
    for x, y, rx, ry in LAKES:
        d.ellipse([(x - rx) * Z, (y - ry) * Z, (x + rx) * Z, (y + ry) * Z], fill=255)
    c[np.asarray(m.filter(ImageFilter.GaussianBlur(3)))> 128] = SEA
    return c


def there(region, x, y):
    s, at, to = AT[region]
    return (to[0] + (x - at[0]) * s) * Z, (to[1] + (y - at[1]) * s) * Z


def drawings():
    """Every landmark on its own sheet, its foot at (350, 560), and each region's places and trails, read before the world's frame is set."""
    out, own, trails, towns = {}, {}, {}, {}
    for n in AT:
        pm.use(n)
        for k, x, y in pm.LANDMARKS:
            own.setdefault((n, k), pm.P(x, y))
        for r, k in [(m[0], m[1]) for m in MARKS] + [(m[0], m[1]) for m in FREE]:
            if r == n and (n, k) not in out:
                t = Image.new("RGBA", (700, 700))
                pm.landmark(t, k, 350, 560, np.random.default_rng(12))
                out[n, k] = t
        trails[n] = [[pm.P(*p) for p in r] for r in pm.ROUTES]
        towns[n] = [(pm.P(x, y), kind) for _t, x, y, kind in pm.PLACES]
    return out, own, trails, towns


def ribbon(layer, text, x, y, size, rng, tail=26):
    """A name on a parchment ribbon, its ends folded behind it."""
    f = ImageFont.truetype(pm.FONT, size)
    d = ImageDraw.Draw(layer)
    tw = d.textlength(text, font=f)
    hw, hh = tw / 2 + size * .45, size * .62
    bow = size * .13
    for s in (-1, 1):
        q = [(x + s * (hw - size * .3), y - hh + size * .34), (x + s * (hw + tail), y - hh + size * .42), (x + s * (hw + tail * .55), y + size * .3), (x + s * (hw + tail), y + hh + size * .32),
             (x + s * (hw - size * .3), y + hh + size * .26)]
        d.polygon(q, fill=(206, 184, 138, 255))
        pm.sketch(d, q, rng, 4, closed=True, jit=1.2)
        fold = [(x + s * hw, y + hh), (x + s * (hw - size * .3), y + hh + size * .26), (x + s * (hw - size * .3), y + hh - 4)]
        d.polygon(fold, fill=(150, 122, 82, 255))
    top = [(x - hw + 2 * hw * t, y - hh - bow * math.sin(t * math.pi)) for t in np.linspace(0, 1, 13)]
    low = [(px, py + 2 * hh) for px, py in reversed(top)]
    d.polygon(top + low, fill=(238, 224, 188, 255))
    pm.sketch(d, top + low, rng, 4, closed=True, jit=1)
    d.text((x, y - bow * .8), text, font=f, fill=(60, 38, 24, 255), anchor="mm")


def compass(layer, x, y, r, rng):
    d = ImageDraw.Draw(layer)
    for q, w in ((r * .78, 5), (r * .70, 2), (r * .42, 3)):
        d.ellipse([x - q, y - q, x + q, y + q], outline=pm.INK + (220,), width=w)
    for k in range(32):
        a = k * math.pi / 16
        d.line([(x + math.cos(a) * r * .70, y + math.sin(a) * r * .70), (x + math.cos(a) * r * .78, y + math.sin(a) * r * .78)], fill=pm.INK + (220,), width=3)
    for size, off, light, dark in ((.62, math.pi / 4, (226, 204, 150), (150, 120, 76)), (1.0, 0, (244, 232, 200), (172, 96, 70))):
        for k in range(4):
            a = off + k * math.pi / 2
            tip = (x + math.cos(a) * r * size, y + math.sin(a) * r * size)
            for s, col in ((-1, light), (1, dark)):
                b = (x + math.cos(a + s * math.pi / 4) * r * .17, y + math.sin(a + s * math.pi / 4) * r * .17)
                d.polygon([(x, y), b, tip], fill=col + (255,))
                pm.sketch(d, [(x, y), b, tip], rng, 3, closed=True, jit=.8)
    f = ImageFont.truetype(pm.FONT, int(r * .42))
    for t, dx, dy in (("N", 0, -1.22), ("E", 1.2, 0), ("S", 0, 1.22), ("W", -1.24, 0)):
        d.text((x + dx * r, y + dy * r), t, font=f, fill=(60, 38, 24, 255), anchor="mm", stroke_width=5, stroke_fill=(236, 222, 186, 235))


def beasts(img):
    """What swims and flies out there: the game's own Pokemon as faint ink shadows, as old maps have their sea beasts."""
    for n, x, y, size, a in BEASTS:
        if not size:
            continue
        s = Image.open(os.path.join(GAME, "sprites", "pokemon", f"{n}.png")).convert("RGBA")
        s = s.crop(s.getbbox())
        k = size * Z / max(s.size)
        s = s.resize((int(s.width * k), int(s.height * k)), Image.LANCZOS)
        g = np.asarray(s.convert("L")).astype(np.float32) / 255
        al = np.asarray(s)[..., 3] / 255
        out = np.zeros((s.height, s.width, 4), np.uint8)
        out[..., :3] = (np.array((34, 74, 84)) * (1 - g[..., None] * .5) + np.array((150, 196, 180)) * g[..., None] * .5)
        out[..., 3] = al * 255 * min(1, a * 2)
        img.alpha_composite(Image.fromarray(out, "RGBA"), (int(x * Z - s.width / 2), int(y * Z - s.height / 2)))


def frame(img, rng):
    """The sheet's parchment edge: two inked rules and a scroll in each corner."""
    w, h = img.size
    m = int(34 * Z)
    n = np.asarray(img.convert("RGB")).astype(np.float32)
    yy, xx = np.mgrid[0:h, 0:w]
    out = (xx < m) | (yy < m) | (xx >= w - m) | (yy >= h - m)
    paper = pm.blend(np.zeros_like(n) + pm.PAPER, (206, 178, 124), np.clip(pm.noise(61, 200) * 1.6 - .5, 0, .6))
    img = Image.fromarray(np.where(out[..., None], paper, n).astype(np.uint8)).convert("RGBA")
    over = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(over)
    d.rectangle([m, m, w - m, h - m], outline=pm.INK + (255,), width=7)
    d.rectangle([m - 14, m - 14, w - m + 14, h - m + 14], outline=(150, 112, 62, 255), width=4)
    d.rectangle([m + 13, m + 13, w - m - 13, h - m - 13], outline=(150, 112, 62, 200), width=3)
    for cx, cy, sx, sy in ((m, m, 1, 1), (w - m, m, -1, 1), (m, h - m, 1, -1), (w - m, h - m, -1, -1)):
        d.polygon([(cx, cy), (cx + sx * 150, cy), (cx + sx * 96, cy + sy * 40), (cx + sx * 40, cy + sy * 96), (cx, cy + sy * 150)], fill=(222, 200, 150, 255), outline=pm.INK + (255,), width=5)
        for flip in (0, 1):   # (a scroll along each side)
            pts = []
            for t in np.linspace(0, 1, 40):
                q, a = 34 * (1 - t) + 4, t * 4.2 * math.pi
                u, v = 92 + math.cos(a) * q * .8, 26 + math.sin(a) * q * .55
                pts.append((cx + sx * (v if flip else u), cy + sy * (u if flip else v)))
            d.line(pts, fill=(134, 94, 52, 255), width=5, joint="curve")
        d.ellipse([cx + sx * 34 - 13, cy + sy * 34 - 13, cx + sx * 34 + 13, cy + sy * 34 + 13], fill=(172, 96, 70, 255), outline=pm.INK + (255,), width=4)
    return Image.alpha_composite(img, over)


STOOD = []   # (ground=True: the mountains left off the ground, for soaring to stand up: (x, y, size, look))


def paint(maps, ground=False):
    """The world map; ground: the soaring ground instead (make_soaring_painted.py): no sea beasts, clouds, words or frame,
    left at its painted size, with its classes: (picture, classes)."""
    c = world(maps)
    art, own, trails, towns = drawings()
    h, w = c.shape
    pm.W, pm.H, pm.K, pm.ML, pm.MT = w, h, 1, 0, 0
    pm.R = SimpleNamespace(TREES="")
    rng = np.random.default_rng(12)
    def soft(m):
        return np.asarray(Image.fromarray(m.astype(np.uint8) * 255).filter(ImageFilter.GaussianBlur(7))) / 255
    pm.GROUND = [soft(c == DESERT), soft(c == WOOD), soft(c == ROCK)]
    land = c > 0
    img = Image.fromarray(np.clip(pm.paint_ground(land, c == HILL, c == SNOW), 0, 255).astype(np.uint8)).convert("RGBA")
    over = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(over)
    pm.wave_strokes(d, land, random.Random(4))
    pm.wave_strokes(d, land, random.Random(5))
    for lane in LANES:
        q = [(x * Z, y * Z) for x, y in lane]
        for _ in range(3):   # (its corners rounded)
            q = [q[0]] + [p for a, b in zip(q, q[1:]) for p in ((a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25), (a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75))] + [q[-1]]
        pm.trail(d, q, True, land)
    # what each region's south is planted with, and where nothing may stand (its landmarks and towns)
    spots = []
    for n, k, xy, size in MARKS:
        x, y = there(n, *(xy or own[n, k]))
        spots.append((x, y, art[n, k], size))
    for n, k, x, y, size in FREE:
        spots.append((x * Z, y * Z, art[n, k], size))
    homes = [(*there(n, *p), "isle" if n in ("sevii", "orange") else kind) for n in towns if n != "decolore" for p, kind in towns[n] if not (n == "paldea" and p[0] > 1330)] + [(1478 * Z, 402 * Z, "town")]
    great = [(*there(n, *at), snowy, parts) for n, all_ in PEAKS.items() for at, snowy, parts in all_ if parts] + [(1495 * Z, 346 * Z, False, [(-46, -8, 52), (50, -6, 50), (0, 8, 80)])]   # (the last: Oni Mountain)
    def busy(x, y, r):
        return (any(abs(x - q[0]) < r + 42 * q[3] and -r * .8 < q[1] - y < r * .5 + 80 * q[3] for q in spots)
                or any(math.hypot(x - q[0], y - q[1]) < r * .7 + 14 for q in homes))
    south = np.zeros((h, w), bool)
    for x0, y0, x1, y1 in ((1300, 1090, 1780, 1420), (1470, 840, 1760, 1050), (1520, 540, 1760, 740)):
        south[int(y0 * Z):int(y1 * Z), int(x0 * Z):int(x1 * Z)] = True
    shore = pm.edge(land, 7)
    things = []
    for gy in range(0, h, 19):
        for gx in range(0, w, 21):
            x, y = gx + rng.uniform(-7, 7), gy + rng.uniform(-6, 6)
            xi, yi = int(np.clip(x, 0, w - 1)), int(np.clip(y, 0, h - 1))
            k = c[yi, xi]
            if k in (LAND, WOOD, SNOW) and not shore[yi, xi] and rng.random() < {WOOD: .72, LAND: .05, SNOW: .06}[k] and not busy(x, y, 8):
                things.append((y, "palm" if south[yi, xi] else "pine", x, rng.uniform(13, 18), k == SNOW))
    for gy in range(0, h, 44):
        for gx in range(0, w, 62):
            x, y = gx + rng.uniform(-16, 16), gy + rng.uniform(-11, 11)
            xi, yi = int(np.clip(x, 0, w - 1)), int(np.clip(y, 0, h - 1))
            k = c[yi, xi]
            if k not in (HILL, SNOW, ROCK) or k == SNOW and rng.random() < .55:
                continue
            s = rng.uniform(46, 88)
            def on(s):
                return all(land[int(np.clip(y + dy, 0, h - 1)), int(np.clip(x + dx, 0, w - 1))] for dx, dy in ((-s * 1.1, 0), (s * 1.1, 0), (-s * .6, 5), (s * .6, 5), (0, 7)))
            while s >= 30 and not on(s):
                s *= .85
            if s >= 30 and rng.random() < .8 and not busy(x, y, s * .8) and not any(abs(x - g[0]) < 70 + s and -60 < y - g[1] < 26 for g in great):
                things.append((y, "peak", x, s, k))
    STOOD.clear()
    for y, kind, x, s, k in sorted(things, key=lambda t: t[0]):
        if kind == "peak" and ground:   # (soaring: the mountain stands up in 3D, not painted on the ground)
            desert = bool(pm.GROUND[0][int(min(h - 1, y)), int(min(w - 1, x))] > .3) or k == ROCK
            STOOD.append((x, y, s, "snow" if k == SNOW else "rock" if desert else "hill"))
        elif kind == "peak":
            keep = pm.GROUND
            pm.GROUND = keep if k == ROCK else None
            pm.peak(d, x, y, s, k == SNOW, rng, over)
            pm.GROUND = keep
        else:
            getattr(pm, kind)(d, x, y, s)
            if k:
                d.line([(x - s * .2, y - s * .8), (x, y - s), (x + s * .16, y - s * .82)], fill=(246, 248, 246, 235), width=3)
    for x, y, snowy, parts in great:
        for dx, dy, size in parts:
            if ground:
                STOOD.append((x + dx, y + dy, size * 1.25, "snow" if snowy else "hill"))
            else:
                pm.peak(d, x + dx, y + dy, size, snowy, rng, over)
    for n in trails:   # (every region's own roads, thin)
        for r in trails[n]:
            q = [there(n, *p) for p in r]
            acc = 0
            for (x0, y0), (x1, y1) in zip(q, q[1:]):
                L = math.hypot(x1 - x0, y1 - y0)
                t = (9 - acc) % 9
                while t < L:
                    p = (x0 + (x1 - x0) * t / L, y0 + (y1 - y0) * t / L)
                    e = (x0 + (x1 - x0) * min(L, t + 5) / L, y0 + (y1 - y0) * min(L, t + 5) / L)
                    if land[int(np.clip(p[1], 0, h - 1)), int(np.clip(p[0], 0, w - 1))]:
                        d.line([p, e], fill=pm.INK + (190,), width=2)
                    t += 9
                acc = (acc + L) % 9
    jobs = [(y, 0, x, kind) for x, y, kind in homes if kind in ("city", "town", "isle") and not any(abs(x - q[0]) < 34 * q[3] + 8 and -20 < q[1] - y < 70 * q[3] for q in spots)]
    jobs = [j for j in jobs if j[3] != "none"] + [(y, 1, x, (t, size)) for x, y, t, size in spots]
    for y, mark, x, what in sorted(jobs, key=lambda j: (j[0], j[1])):
        if mark:
            t, size = what
            b = t.getbbox()
            t = t.crop(b).resize((max(1, int((b[2] - b[0]) * size)), max(1, int((b[3] - b[1]) * size))), Image.LANCZOS)
            over.alpha_composite(t, (max(0, int(x + (b[0] - 350) * size)), max(0, int(y + (b[1] - 560) * size))))
        else:
            for i, (dx, dy) in enumerate(((2, -7), (-11, 2), (11, 3)) if what == "city" else ((-7, 0), (8, 2)) if what == "town" else ((0, 2),)):
                pm.house(d, x + dx, y + dy, 13 if what != "isle" else 11, ((196, 100, 80), (204, 72, 60), (70, 110, 176))[i], rng)
    img = Image.alpha_composite(img, over)
    if ground:
        rgb = np.asarray(img.convert("RGB")).astype(np.float32) * (.96 + .06 * pm.noise(9, 8, 2))[..., None]
        return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)), c
    beasts(img)
    img = Image.alpha_composite(img, pm.clouds([(x * Z, y * Z, q * Z) for x, y, q in CLOUDS], rng))
    lab = Image.new("RGBA", (w, h))
    compass(lab, 735 * Z, 318 * Z, 62 * Z, rng)
    dl = ImageDraw.Draw(lab)
    for text, x, y in NAMES:
        pm.label(dl, text, x * Z, y * Z, 31, pm.FONT)
    for text, x, y in RIBBONS:
        ribbon(lab, text, x * Z, y * Z, 40 if "Islands" in text or text == "Kitakami" else 52, rng)
    img = Image.alpha_composite(img, lab)
    rgb = np.asarray(img.convert("RGB")).astype(np.float32) * (.94 + .09 * pm.noise(9, 8, 2))[..., None]
    yy, xx = np.mgrid[0:h, 0:w]
    rgb = pm.blend(rgb, (120, 92, 58), np.clip((xx / w - .5) ** 2 * 1.1 + (yy / h - .5) ** 2 * 1.1 - .25, 0, .22))
    img = frame(Image.fromarray(np.clip(pm.blend(rgb, pm.PAPER, .05), 0, 255).astype(np.uint8)).convert("RGBA"), rng)
    title = Image.new("RGBA", (w, h))
    ribbon(title, "The World of Pokémon", w / 2, 58 * Z, 86, rng, 64)
    return Image.alpha_composite(img, title).convert("RGB").resize((W, H), Image.LANCZOS)


def wire(img):
    """Into the game: the picture, and map_points.json's "world" entry."""
    import json
    assets = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets")
    img.save(os.path.join(assets, "graphics", "region_maps", "world_painted.jpg"), quality=90)
    mp = os.path.join(assets, "data", "map_points.json")
    with open(mp, encoding="utf-8") as f:
        data = json.load(f)
    files = {k: e.get("file") for k, e in data["region_maps"].items()}
    parts = {n.upper(): [[None, s, list(at), list(to)]] for n, (s, at, to) in AT.items()} | {k: [[b, s, list(at), list(to)] for b, s, at, to in v] for k, v in PARTS.items()}
    data["world"] = {"file": "graphics/region_maps/world_painted.jpg", "size": [W, H], "boxes": BOXES,
                     "parts": {k: {"file": files.get(k), "parts": v} for k, v in parts.items()}, "same": {"HISUI": "SINNOH"}}
    with open(mp, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(data, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    img = paint(sys.argv[1])
    if "--wire" in sys.argv:
        wire(img)
    else:
        img.save(sys.argv[2] if len(sys.argv) > 2 else "world_painted.png")
