"""Johto's region map painted in Hisui's style (Jordan 12-17: "can you try copying the art style of hisui for a johto map?").

Legends: Arceus's map (assets/graphics/region_maps/hisui/hisui.jpg) is a painting on parchment: a teal sea with ink wave
strokes, sandy shores inside a brown ink coastline, soft yellow-green land, mountains drawn as peaks (lit on one side,
shaded on the other), little pines for forests, a village drawn as a few houses, and cream clouds with ink edges. This
paints Johto that way. Where everything is - the coast, the sea, the highlands, Mt. Silver's snow - is read from
HeartGold / SoulSilver's own picture of the region (Bulbapedia's JohtoMap.png, the game's artwork; only its shapes are
used, at 1024 x 687); the towns, routes and landmarks are placed on it by hand from the same picture.

    python dev/builders/johto_painted_map.py <the artwork, 1024 wide> [out.png]     (a picture to look at)
    python dev/builders/johto_painted_map.py <the artwork, 1024 wide> --wire       (into the game: the picture, and
        map_points.json's Johto Town Map with its points on it; prints the roamers' spots for src/world/roamers.py)
Jordan 12-17, after four takes: "Wire it in".
"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "..", "assets", "fonts", "AlegreyaSC-Bold.ttf")
ML, MT, MR, MB = 120, 10, 70, 30   # (sea added round the artwork, in its pixels; Kanto runs on east)
W = 1920
K = W / (1024 + ML + MR)            # (the artwork's frame -> ours)
H = int((687 + MT + MB) * K)

INK = (84, 60, 40)            # (Hisui's own colours, sampled from its painting)
SAND = (228, 199, 137)
SEA = (100, 169, 159)
SEA_DEEP = (78, 140, 137)
LAND = (180, 192, 124)
LAND_DARK = (148, 160, 100)
ROCK = (191, 175, 120)
PAPER = (236, 222, 186)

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


def P(x, y):
    return (x + ML) * K, (y + MT) * K


def masks(art):
    """Sea, highland and snow from the artwork's colours, smoothed to painted shapes at our size."""
    a = np.asarray(art.convert("RGB")).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    hgt = a.shape[0]
    yy = np.arange(hgt)[:, None] * np.ones((1, a.shape[1]))
    xx = np.arange(a.shape[1])[None, :] * np.ones((hgt, 1))
    sea = ((b > r + 30) & (b > g - 25)) | ((yy > 615) & (r > 200))   # (the white haze along the bottom is sea)
    sea &= ~((xx > 780) & (yy < 330))   # (Mt. Silver's blue-grey snow is not water)
    grey = (np.abs(r - g) < 22) & (np.abs(g - b) < 26)
    brown = (r >= g - 4) & (r - b > 12) & ~sea
    hill = brown & ~sea & (xx > 430)   # (the north-west is forest under fog, not rock)
    snow = (b >= r - 6) & (r > 120) & (xx > 790) & (xx < 990) & (yy > 110) & (yy < 280) & ~(b > r + 30)

    rng = np.random.default_rng(5)
    def wobble(n, lo, hi):   # (a smooth random coast distance)
        v = rng.random(n // 40 + 3)
        v = np.interp(np.arange(n) / 40, np.arange(len(v)), v)
        return lo + (hi - lo) * np.convolve(v, np.ones(15) / 15, "same")

    def pad(m, coast):
        m = np.pad(m, ((MT, MB), (ML, MR)), mode="edge")
        if coast:   # (land ends a little past the artwork's left; north it runs on off the map, as the game's does)
            hh, ww = m.shape
            top = wobble(ww, 25, 75)
            left = wobble(hh, 20, 70)
            ys, xs = np.mgrid[0:hh, 0:ww]
            m &= ~(xs < ML - left[:, None] + 0 * xs)
        return m
    ys, xs = np.mgrid[0:hgt, 0:a.shape[1]]
    sea |= (ys > 560) & (xs < 300)   # (the haze along the bottom-left left a stray islet)
    sea, hill, snow = ~pad(~sea, True), pad(hill, False), pad(snow, False)

    def shape(m, blur, cut=128):
        im = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur))
        im = im.resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(blur * K))
        return np.asarray(im) > cut
    land = ~shape(sea, 3.5)
    return land, shape(hill, 5, 120) & land, shape(snow, 6, 110) & land


def noise(seed, scale, octaves=4):
    rng = np.random.default_rng(seed)
    out = np.zeros((H, W), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        s = max(2, int(scale / (2 ** o)))
        n = rng.random((H // s + 2, W // s + 2)).astype(np.float32)
        n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize(((W // s + 2) * s, (H // s + 2) * s), Image.BICUBIC))[:H, :W] / 255
        out += n * amp
        tot += amp
        amp *= .5
    return out / tot


def edge(m, width):
    """The band `width` pixels inside a mask's edge."""
    im = Image.fromarray((m * 255).astype(np.uint8))
    inner = np.asarray(im.filter(ImageFilter.MinFilter(width * 2 + 1))) > 128
    return m & ~inner


def ring(m, width):
    """The band `width` pixels outside a mask's edge."""
    im = Image.fromarray((m * 255).astype(np.uint8))
    return (np.asarray(im.filter(ImageFilter.MaxFilter(width * 2 + 1))) > 128) & ~m


def blend(base, col, a):
    a = np.clip(a, 0, 1)[..., None]
    return base * (1 - a) + np.array(col, np.float32) * a


def forest_field():
    """Where Johto's woods are thick: soft patches, painted darker with pines crowded in them."""
    return np.clip((noise(31, 110) - .54) * 7, 0, 1)


def streaks(seed):
    """Long sideways brush streaks for the wash on the plains."""
    rng = np.random.default_rng(seed)
    n = rng.random((H // 12 + 2, W // 110 + 2)).astype(np.float32)
    n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(6)))
    return n / 255


def paint_ground(land, hill, snow):
    n1, n2, n3 = noise(1, 160), noise(2, 40), noise(3, 10, 2)
    img = np.zeros((H, W, 3), np.float32)
    # sea: deeper away from the shore, light near it, a soft mottle
    near = np.asarray(Image.fromarray((land * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(60))) / 255
    img[:] = SEA_DEEP
    img = blend(img, SEA, .55 + near * 1.6)
    img = blend(img, (150, 198, 178), np.clip(near * 3.2 - .55, 0, .8))
    img *= (.93 + .1 * n1 + .05 * n2)[..., None]
    # land: yellow-green, mottled; the highlands rock-brown, Mt. Silver snowy
    g = blend(np.zeros_like(img) + LAND, LAND_DARK, np.clip(n1 * 1.6 - .5, 0, 1) * .8)
    g *= (.92 + .12 * n2 + .05 * n3)[..., None]
    st = streaks(41)   # (watercolour: sunny and shaded streaks of wash across the grass)
    g = blend(g, (204, 206, 140), np.clip(st * 2.2 - 1.15, 0, .45))
    g = blend(g, (136, 156, 96), np.clip(.95 - st * 2.2, 0, .35))
    fo = forest_field()
    g = blend(g, (112, 140, 84), fo * .75)
    hs = np.asarray(Image.fromarray((hill * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14))) / 255
    g = blend(g, ROCK, hs * (.75 + .25 * n2))
    ss = np.asarray(Image.fromarray((snow * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(18))) / 255
    g = blend(g, (232, 230, 222), ss * .9)
    img = np.where(land[..., None], g, img)
    # the shore: sand inside an ink line, a pale wash outside it
    sand = edge(land, 9)
    img = np.where(sand[..., None], blend(img, SAND, .85 * (.9 + .1 * n3)), img)
    img = np.where(edge(land, 2)[..., None], np.array(INK, np.float32), img)
    img = np.where(ring(land, 5)[..., None], blend(img, (150, 200, 186), .5), img)
    return img


def wave_strokes(d, land, rng):
    """Short ink strokes on the sea, as Hisui's painting has them."""
    for _ in range(420):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        L = rng.uniform(18, 46)
        ok = all(not land[min(H - 1, int(y)), min(W - 1, max(0, int(x + t)))] for t in (-L / 2 - 14, 0, L / 2 + 14))
        ok = ok and not land[max(0, int(y) - 14), int(x)] and not land[min(H - 1, int(y) + 14), int(x)]
        if ok:
            pts = [(x - L / 2 + L * t / 6, y + math.sin(t / 6 * math.pi * 2) * 2.2) for t in range(7)]
            d.line(pts, fill=(40, 100, 108, 150), width=2)


def peak(d, x, y, s, snowy=False, rng=None, layer=None, cap=False):
    """One painted mountain as Hisui paints them: pale top fading to green-olive foot, the shaded side blended softly
    into the lit one, a few pines on the lower slopes, a thin ink outline and ridge strokes."""
    Z = 2   # (drawn at twice the size, then shrunk: soft edges)
    w, h = int(s * 2.3) + 8, int(s * 1.25) + 8
    ox, oy = w // 2, h - 4
    tx = ox + rng.uniform(-.12, .12) * s
    top = (tx, oy - s)
    lw, rw = s * rng.uniform(.85, 1.1), s * rng.uniform(.85, 1.1)
    def ridge(a, b, n=5, j=.05):
        return [(a[0] + (b[0] - a[0]) * t / n + rng.uniform(-j, j) * s * (0 < t < n),
                 a[1] + (b[1] - a[1]) * t / n + rng.uniform(-j, j) * s * (0 < t < n)) for t in range(n + 1)]
    ls, rs = ridge((ox - lw, oy), top), ridge(top, (ox + rw, oy))
    outline = ls + rs[1:]
    m = Image.new("L", (w * Z, h * Z))
    ImageDraw.Draw(m).polygon([(a * Z, b * Z) for a, b in outline], fill=255)
    m = m.resize((w, h), Image.LANCZOS)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    up = np.clip((oy - yy) / s, 0, 1)                     # (0 at the foot, 1 at the top)
    # the shaded side: right of the line from the top down to a point near the foot
    fx = tx + rng.uniform(-.05, .15) * s
    side = (xx - (tx + (fx - tx) * (yy - top[1]) / max(1, oy - top[1]))) / (s * .10)
    shade = np.clip(side * .5 + .5, 0, 1)
    if snowy:
        lit_top, lit_foot, dark_top, dark_foot = (246, 246, 240), (186, 190, 178), (196, 206, 220), (130, 140, 140)
    else:
        lit_top, lit_foot, dark_top, dark_foot = (226, 212, 160), (176, 188, 116), (170, 152, 108), (120, 138, 92)
    k = np.clip(up * 1.3, 0, 1)[..., None]
    lit = np.array(lit_foot) * (1 - k) + np.array(lit_top) * k
    dark = np.array(dark_foot) * (1 - k) + np.array(dark_top) * k
    col = lit * (1 - shade[..., None]) + dark * shade[..., None]
    if cap:   # (a snowy top with a ragged line, as the peaks near Mt. Silver have)
        rag = np.sin(xx / max(4, s * .08)) * .04
        cm = np.clip((up - .62 + rag) * 10, 0, 1)[..., None]
        snowc = np.array((244, 244, 238)) * (1 - shade[..., None]) + np.array((190, 200, 214)) * shade[..., None]
        col = col * (1 - cm) + snowc * cm
    col *= (.94 + .08 * np.random.default_rng(int(x * 7 + y)).random((h, w)))[..., None]   # (paper grain in the wash)
    tile = Image.fromarray(np.dstack([np.clip(col, 0, 255), np.asarray(m)]).astype(np.uint8), "RGBA")
    td = ImageDraw.Draw(tile)
    for _ in range(int(s / 14) if not snowy else 0):   # (pines on the lower slopes)
        px = ox + rng.uniform(-.6, .6) * s
        py = oy - rng.uniform(.04, .3) * s
        if np.asarray(m)[int(min(h - 1, py)), int(min(w - 1, max(0, px)))] > 200:
            pine(td, px, py, rng.uniform(9, 13))
    for k2 in range(3):   # (ridge strokes running down from the top)
        t = rng.uniform(.15, .55)
        a = (top[0] + (rs[-1][0] - top[0]) * t * .4, top[1] + (oy - top[1]) * t * .4)
        td.line([a, (a[0] + s * rng.uniform(.05, .2), a[1] + s * rng.uniform(.25, .45))], fill=INK + (120,), width=2)
    td.line(outline, fill=INK + (235,), width=2, joint="curve")
    layer.alpha_composite(tile, (int(x - ox), int(y - oy)))


def pine(d, x, y, s):
    d.polygon([(x, y - s), (x - s * .42, y), (x + s * .42, y)], fill=(78, 112, 66, 255))
    d.polygon([(x, y - s), (x - s * .42, y), (x, y)], fill=(104, 138, 78, 255))
    d.line([(x - s * .42, y), (x, y - s), (x + s * .42, y)], fill=INK + (220,), width=2)
    d.line([(x, y), (x, y + s * .2)], fill=INK + (255,), width=2)


def sketch(d, pts, rng, width=2, col=INK + (235,), closed=False, jit=1.2):
    """An ink line drawn twice with a slightly shaky hand, as an artist's sketch."""
    if closed:
        pts = list(pts) + [pts[0]]
    for k in range(2):
        q = [(x + rng.uniform(-jit, jit), y + rng.uniform(-jit, jit)) for x, y in pts]
        d.line(q, fill=col[:3] + (col[3] if k == 0 else col[3] // 2,), width=width if k == 0 else max(1, width - 1))


def house(d, x, y, s, roof=(180, 104, 86), rng=None, big=False):
    """A sketched house seen from three-quarters: gabled front, side wall, hatched roof (Hisui's village)."""
    Z = 3
    w, h = s * (1.4 if big else 1.0), s * (.75 if big else .62)
    g, dx, dy = s * .42, s * .5, -s * .26
    tw, th = int(w + dx + 14), int(h + g - dy + 14)
    tile = Image.new("RGBA", (tw * Z, th * Z))
    td = ImageDraw.Draw(tile)
    ox, oy = 6, th - 6
    def T(px, py):
        return ((ox + px) * Z, (oy + py) * Z)
    x0, x1 = 0, w
    front = [T(x0, 0), T(x1, 0), T(x1, -h), T(w / 2, -h - g), T(x0, -h)]
    side = [T(x1, 0), T(x1 + dx, dy), T(x1 + dx, dy - h), T(x1, -h)]
    roof_p = [T(w / 2, -h - g), T(w / 2 + dx, -h - g + dy), T(x1 + dx + 2, dy - h + 2), T(x1 + 2, -h + 2)]
    td.polygon(side, fill=(178, 148, 118, 255))
    td.polygon(front, fill=(222, 198, 160, 255))
    td.polygon(roof_p, fill=roof + (255,))
    for t in np.linspace(.15, .85, 5 if not big else 7):   # (roof hatching along the slope)
        a0 = (roof_p[0][0] + (roof_p[1][0] - roof_p[0][0]) * t, roof_p[0][1] + (roof_p[1][1] - roof_p[0][1]) * t)
        a1 = (roof_p[3][0] + (roof_p[2][0] - roof_p[3][0]) * t, roof_p[3][1] + (roof_p[2][1] - roof_p[3][1]) * t)
        sketch(td, [a0, a1], rng, Z, (110, 60, 46, 170), jit=Z * .6)
    td.rectangle([T(w * .4, -h * .55)[0], T(0, -h * .55)[1], T(w * .6, 0)[0], T(0, 0)[1]], fill=(96, 66, 48, 255))   # (door)
    if big:
        for wx in (.15, .72):
            td.rectangle([T(w * wx, -h * .7)[0], T(0, -h * .7)[1], T(w * (wx + .13), 0)[0], T(0, -h * .45)[1]], fill=(110, 80, 60, 255))
    for poly in (front, side, roof_p):
        sketch(td, poly, rng, Z + 1, INK + (235,), closed=True, jit=Z * .7)
    tile = tile.resize((tw, th), Image.LANCZOS)
    d._image.alpha_composite(tile, (int(x - w / 2 - ox), int(y - oy)))


def clearing(d, x, y, r, rng):
    """The sandy ground a village stands on, its edge inked."""
    pts = [(x + math.cos(a) * r * rng.uniform(.85, 1.1) * 1.25, y + math.sin(a) * r * rng.uniform(.85, 1.1) * .8)
           for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)]
    d.polygon(pts, fill=(226, 200, 140, 235))
    sketch(d, pts, rng, 2, INK + (200,), closed=True, jit=1.5)


def hut(layer, x, y, s, rng):
    """A traditional house as HGSS's art draws Ecruteak's and Azalea's: low walls under a big rounded thatch."""
    def fn(td, T, Z):
        box3(td, T, Z, rng, -s * .5, s * .5, -s * .35, 0, s * .3, -s * .18, (210, 184, 146), (170, 140, 108))
        roof = [T(-s * .62, -s * .3), T(-s * .5, -s * .62), T(-s * .1, -s * .82), T(s * .5, -s * .8), T(s * .85, -s * .55),
                T(s * .88, -s * .45), T(s * .4, -s * .32)]
        td.polygon(roof, fill=(150, 110, 70, 255))
        for k in np.linspace(-.4, .7, 6):   # (thatch strokes)
            sketch(td, [T(s * k, -s * .76), T(s * (k - .05), -s * .36)], rng, Z, (96, 66, 44, 170), jit=Z * .4)
        sketch(td, roof + [roof[0]], rng, Z + 1, INK + (240,), jit=Z * .5)
    tile_draw(layer, x, y, s * 2, s * 1.3, fn, rng)


def block(layer, x, y, s, rng, roofc):
    """A city building, as Goldenrod's: a two-storey box with a flat coloured roof and window rows."""
    h = s * rng.uniform(.8, 1.3)
    def fn(td, T, Z):
        box3(td, T, Z, rng, -s * .45, s * .45, -h, 0, s * .32, -s * .2, (222, 210, 190), (176, 160, 140), roofc)
        for r in range(int(h / 7)):
            sketch(td, [T(-s * .32, -5 - r * 7), T(s * .32, -5 - r * 7)], rng, Z, (90, 110, 130, 200), jit=Z * .3)
    tile_draw(layer, x, y, s * 1.8, s * 2.1, fn, rng)


TOWN_STYLE = {"Ecruteak City": "trad", "Azalea Town": "trad", "Mahogany Town": "trad", "Goldenrod City": "block"}


def town(layer, name, x, y, kind, rng):
    d = ImageDraw.Draw(layer)
    style = TOWN_STYLE.get(name, "house")
    clearing(d, x, y + 2, 44 if kind == "city" else 32, rng)
    if kind == "city":
        spots = [(-24, 14), (22, 16), (-30, -8), (26, -6), (0, 24), (-6, -16)]
    else:
        spots = [(-16, 6), (16, 8), (0, -10)]
    items = []
    for i, (dx, dy) in enumerate(spots):
        role = "center" if i == 0 else "mart" if i == 1 else "home"   # (every town has its Pokemon Center and Mart)
        items.append((dy, dx, role))
    for dy, dx, role in sorted(items):
        if role == "center":
            house(d, x + dx, y + dy, 18, (204, 72, 60), rng, False)   # (the Center's red roof)
        elif role == "mart":
            house(d, x + dx, y + dy, 17, (70, 110, 176), rng, False)  # (the Mart's blue roof)
        elif style == "trad":
            hut(layer, x + dx, y + dy, 19, rng)
        elif style == "block":
            block(layer, x + dx, y + dy, 20, rng, [(214, 140, 70), (90, 130, 190), (200, 180, 110)][rng.integers(3)])
        else:
            house(d, x + dx, y + dy, 17, [(196, 100, 80), (184, 90, 72), (204, 112, 86), (170, 96, 80)][rng.integers(4)], rng)


def tile_draw(layer, x, y, w, h, fn, rng, Z=3):
    """Draw fn(td, T, Z) on a tile at Z times the size, origin at the tile's bottom middle, shrink it and lay it on the
    map with its bottom middle at (x, y): soft, hand-drawn edges."""
    tile = Image.new("RGBA", (int(w * Z), int(h * Z)))
    td = ImageDraw.Draw(tile)
    def T(px, py):
        return ((w / 2 + px) * Z, (h - 4 + py) * Z)
    fn(td, T, Z)
    tile = tile.resize((int(w), int(h)), Image.LANCZOS)
    layer.alpha_composite(tile, (int(x - w / 2), int(y - h + 4)))


def box3(td, T, Z, rng, x0, x1, top, base, dx, dy, front, side, roofc=None):
    """A sketched 3/4 box: front face, side face and (flat) top."""
    f = [T(x0, base), T(x1, base), T(x1, top), T(x0, top)]
    sd = [T(x1, base), T(x1 + dx, base + dy), T(x1 + dx, top + dy), T(x1, top)]
    tp = [T(x0, top), T(x1, top), T(x1 + dx, top + dy), T(x0 + dx, top + dy)]
    td.polygon(sd, fill=side + (255,))
    td.polygon(f, fill=front + (255,))
    td.polygon(tp, fill=(roofc or side) + (255,))
    for q in (f, sd, tp):
        sketch(td, q, rng, Z + 1, INK + (235,), closed=True, jit=Z * .6)


def eave_roof(td, T, Z, rng, cx, y, half, rise, col, gold=None):
    """A temple roof with upturned eaves, seen from the front."""
    pts = [T(cx - half - 3, y + 1), T(cx - half, y - 2), T(cx - half * .55, y - rise * .7), T(cx, y - rise),
           T(cx + half * .55, y - rise * .7), T(cx + half, y - 2), T(cx + half + 3, y + 1)]
    td.polygon(pts, fill=col + (255,))
    sketch(td, pts, rng, Z + 1, INK + (240,), jit=Z * .5)
    if gold:
        sketch(td, [T(cx - half - 3, y + 1), T(cx + half + 3, y + 1)], rng, Z, gold + (255,), jit=Z * .3)


def landmark(layer, kind, x, y, rng):
    if kind == "tin":   # (the Tin Tower: nine dark tiers, gold-edged eaves, a tall finial)
        def fn(td, T, Z):
            td.rectangle([*T(-20, -6), *T(20, 0)], fill=(150, 140, 128, 255))
            sketch(td, [T(-20, -6), T(20, -6), T(20, 0), T(-20, 0)], rng, Z, INK + (230,), True, Z * .5)
            yb = -6
            for i in range(9):
                bw = 13 - i * .9
                th = 9 - i * .3
                td.rectangle([*T(-bw, yb - th), *T(bw, yb)], fill=(116, 74, 52, 255))
                sketch(td, [T(-bw, yb), T(-bw, yb - th)], rng, Z, INK + (200,), jit=Z * .4)
                sketch(td, [T(bw, yb), T(bw, yb - th)], rng, Z, INK + (200,), jit=Z * .4)
                yb -= th
                eave_roof(td, T, Z, rng, 0, yb + 2, bw + 6, 5, (74, 60, 56), (214, 170, 84))
            sketch(td, [T(0, yb), T(0, yb - 18)], rng, Z + 1, (120, 96, 60, 255), jit=Z * .3)
            for r in range(3):
                td.ellipse([*T(-2.5, yb - 6 - r * 4), *T(2.5, yb - 3 - r * 4)], outline=INK + (220,), width=Z)
        tile_draw(layer, x, y, 60, 120, fn, rng)
    elif kind == "burned":   # (the Burned Tower: a charred two-tier hall, its top roof broken open)
        def fn(td, T, Z):
            td.rectangle([*T(-18, -16), *T(18, 0)], fill=(84, 66, 54, 255))
            sketch(td, [T(-18, 0), T(-18, -16), T(18, -16), T(18, 0)], rng, Z + 1, INK + (240,), jit=Z * .5)
            for px in (-12, -4, 4, 12):
                sketch(td, [T(px, 0), T(px, -16)], rng, Z, (50, 38, 32, 230), jit=Z * .4)
            eave_roof(td, T, Z, rng, 0, -15, 24, 7, (60, 50, 46))
            td.rectangle([*T(-11, -30), *T(11, -20)], fill=(70, 56, 46, 255))
            broken = [T(-17, -28), T(-12, -34), T(-6, -30), T(-2, -37), T(4, -31), T(9, -35), T(17, -28)]
            td.polygon(broken + [T(11, -26), T(-11, -26)], fill=(56, 46, 42, 255))
            sketch(td, broken, rng, Z + 1, INK + (240,), jit=Z * .5)
        tile_draw(layer, x, y, 60, 50, fn, rng)
    elif kind == "sprout":   # (Sprout Tower: a three-tier pagoda standing in its pond)
        def fn(td, T, Z):
            pond = [T(-26, 4), T(-30, -4), T(-18, -12), T(18, -12), T(30, -4), T(26, 4)]
            td.polygon(pond, fill=(126, 186, 180, 255))
            sketch(td, pond, rng, Z, INK + (220,), True, Z * .5)
            yb = -4
            for i in range(3):
                bw, th = 9 - i * 1.5, 11
                td.rectangle([*T(-bw, yb - th), *T(bw, yb)], fill=(150, 104, 70, 255))
                sketch(td, [T(-bw, yb), T(-bw, yb - th), T(bw, yb - th), T(bw, yb)], rng, Z, INK + (220,), jit=Z * .4)
                yb -= th
                eave_roof(td, T, Z, rng, 0, yb + 2, bw + 7, 6, (90, 96, 108))
            sketch(td, [T(0, yb), T(0, yb - 10)], rng, Z + 1, INK + (240,), jit=Z * .3)
        tile_draw(layer, x, y, 70, 64, fn, rng)
    elif kind == "lighthouse":   # (Olivine's lighthouse: a tall square tower of windows, the lamp on top)
        def fn(td, T, Z):
            box3(td, T, Z, rng, -14, 14, -14, 0, 8, -5, (214, 206, 190), (170, 160, 146), (150, 140, 130))
            box3(td, T, Z, rng, -8, 8, -74, -14, 5, -3, (206, 210, 214), (160, 168, 178), (130, 140, 150))
            for r in range(9):   # (rows of windows)
                yy = -20 - r * 6
                sketch(td, [T(-6, yy), T(6, yy)], rng, Z, (80, 110, 140, 220), jit=Z * .3)
            td.rectangle([*T(-6, -84), *T(6, -74)], fill=(250, 220, 120, 255))
            sketch(td, [T(-6, -74), T(-6, -84), T(6, -84), T(6, -74)], rng, Z, INK + (240,), True, Z * .4)
            td.polygon([T(-8, -84), T(0, -92), T(8, -84)], fill=(70, 90, 140, 255))
            sketch(td, [T(-8, -84), T(0, -92), T(8, -84)], rng, Z, INK + (240,), jit=Z * .3)
            for a in (-1, 1):   # (its light)
                sketch(td, [T(a * 9, -80), T(a * 20, -82)], rng, Z, (250, 220, 120, 200), jit=Z * .3)
        tile_draw(layer, x, y, 56, 100, fn, rng)
    elif kind == "radio":   # (the Radio Tower: a stepped spire with its antenna, dish domes at the foot)
        def fn(td, T, Z):
            for cx in (-15, 15):
                td.pieslice([*T(cx - 7, -10), *T(cx + 7, 4)], 180, 360, fill=(170, 200, 214, 255))
                sketch(td, [T(cx - 7, -3), T(cx, -10), T(cx + 7, -3)], rng, Z, INK + (230,), jit=Z * .3)
            box3(td, T, Z, rng, -10, 10, -26, 0, 6, -4, (210, 210, 206), (166, 166, 166), (140, 150, 160))
            box3(td, T, Z, rng, -7, 7, -50, -26, 4, -3, (220, 218, 210), (170, 170, 170), (140, 150, 160))
            box3(td, T, Z, rng, -4, 4, -66, -50, 3, -2, (226, 224, 216), (176, 176, 176), (140, 150, 160))
            td.ellipse([*T(-6, -72), *T(6, -62)], fill=(190, 200, 210, 255), outline=INK + (230,), width=Z)
            sketch(td, [T(0, -70), T(0, -96)], rng, Z + 1, INK + (250,), jit=Z * .2)
            for yy in (-78, -86):
                sketch(td, [T(-4, yy), T(4, yy)], rng, Z, INK + (220,), jit=Z * .2)
            td.ellipse([*T(-2.5, -100), *T(2.5, -95)], fill=(210, 70, 60, 255))
        tile_draw(layer, x, y, 56, 106, fn, rng)
    elif kind == "park":   # (the National Park: a round lawn, its ring path and fountain)
        def fn(td, T, Z):
            td.ellipse([*T(-30, -22), *T(30, 2)], fill=(150, 184, 104, 255), outline=INK + (230,), width=Z + 1)
            td.ellipse([*T(-20, -16), *T(20, -4)], outline=(232, 214, 170, 255), width=Z * 2)
            td.ellipse([*T(-7, -13), *T(7, -7)], fill=(130, 190, 196, 255), outline=INK + (230,), width=Z)
            for a in np.linspace(0, 2 * math.pi, 8, endpoint=False):
                px, py = T(26 * math.cos(a), -10 + 11 * math.sin(a))
                pine(td, px, py, 10 * Z)
        tile_draw(layer, x, y, 70, 44, fn, rng)
    elif kind == "ruins":   # (the Ruins of Alph: small stone chambers in the grass)
        def fn(td, T, Z):
            for cx, cy in ((-18, -6), (14, -8), (-2, 4)):
                box3(td, T, Z, rng, cx - 7, cx + 7, cy - 9, cy, 5, -3, (196, 188, 168), (150, 144, 130), (172, 166, 150))
                td.rectangle([*T(cx - 2, cy - 5), *T(cx + 2, cy)], fill=(70, 60, 54, 255))
        tile_draw(layer, x, y, 64, 36, fn, rng)
    elif kind == "rocks":   # (a Whirl Island: a jagged rock and the whirlpool by it)
        def fn(td, T, Z):
            r = [T(-12, 0), T(-10, -8), T(-4, -14), T(2, -10), T(7, -16), T(12, -6), T(13, 0)]
            td.polygon(r, fill=(150, 136, 116, 255))
            td.polygon([T(2, -10), T(7, -16), T(12, -6), T(13, 0), T(2, 0)], fill=(116, 104, 92, 255))
            sketch(td, r + [r[0]], rng, Z + 1, INK + (240,), jit=Z * .4)
            sp = [T(20 + math.cos(t) * t * 1.3, -4 + math.sin(t) * t * .6) for t in np.linspace(0, 4 * math.pi, 30)]
            sketch(td, sp, rng, Z, (230, 244, 240, 230), jit=Z * .2)
        tile_draw(layer, x, y, 64, 30, fn, rng)


def trail(d, pts, sea=False):
    """A route: a dotted ink trail (over the sea, a dashed lane)."""
    pts = [P(*p) for p in pts]
    step, dash = (14, 8) if sea else (10, 5)
    col = (236, 228, 206, 230) if sea else INK + (230,)
    acc = 0.0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        t = (step - acc) % step
        while t < L:
            a = (x0 + (x1 - x0) * t / L, y0 + (y1 - y0) * t / L)
            e = min(L, t + dash)
            b = (x0 + (x1 - x0) * e / L, y0 + (y1 - y0) * e / L)
            if sea:
                d.line([a, b], fill=col, width=4)
            else:
                d.line([a, b], fill=(236, 224, 190, 200), width=7)
                d.line([a, b], fill=col, width=3)
            t += step
        acc = (acc + L) % step


def river(d, pts):
    rng = random.Random(len(pts))
    raw = [P(*p) for p in pts]
    pts = []
    for (x0, y0), (x1, y1) in zip(raw, raw[1:]):
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 22))
        for t in range(n):
            pts.append((x0 + (x1 - x0) * t / n + rng.uniform(-5, 5), y0 + (y1 - y0) * t / n + rng.uniform(-5, 5)))
    pts.append(raw[-1])
    d.line(pts, fill=INK + (255,), width=9, joint="curve")
    d.line(pts, fill=(118, 182, 176, 255), width=5, joint="curve")


def clouds(spots, rng):
    """Hisui's clouds: cream bars merged into one shape, faint stains, a soft yellow-brown wash along each lower edge,
    and a thick, slightly uneven ink outline."""
    m = Image.new("L", (W, H))
    md = ImageDraw.Draw(m)
    for x, y, w in spots:
        r = 24
        for bx, by, bw in ((0, 0, w), (w * .12, -2 * r + 6, w * .55), (-w * .08, 2 * r - 6, w * .62)):
            md.rounded_rectangle([x + bx - bw / 2, y + by - r, x + bx + bw / 2, y + by + r], r, fill=255)
    m = m.filter(ImageFilter.GaussianBlur(2.5)).point(lambda v: 255 if v > 128 else 0)
    mask = np.asarray(m) > 0
    up = np.zeros_like(mask)
    up[:-16] = mask[16:]   # (the shape moved up: what it no longer covers is a lower edge)
    warm = np.asarray(Image.fromarray(((mask & ~up) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9))) / 255
    stain = noise(21, 50)
    col = np.zeros((H, W, 3), np.float32) + (240, 230, 206)
    col = blend(col, (222, 208, 176), np.clip(stain * 1.6 - .6, 0, .6))
    col = blend(col, (214, 180, 120), warm * .75 * mask)
    ink = ring(mask, 5)
    ink_n = noise(22, 8, 2)
    ink |= ring(mask, 6) & (ink_n > .55)   # (an uneven pen)
    out = np.zeros((H, W, 4), np.uint8)
    out[..., :3] = np.where(ink[..., None], np.array(INK), col).astype(np.uint8)
    out[..., 3] = ((mask | ink) * 255).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def label(d, text, x, y, size, font_path, bold=True):
    f = ImageFont.truetype(font_path, size)
    box = d.textbbox((0, 0), text, font=f)
    tx, ty = x - (box[2] - box[0]) / 2, y
    for dx in range(-3, 4):
        for dy in range(-3, 4):
            if dx * dx + dy * dy <= 10:
                d.text((tx + dx, ty + dy), text, font=f, fill=(244, 234, 206, 235))
    d.text((tx, ty), text, font=f, fill=(60, 38, 24, 255))


def paint(art):
    rng = np.random.default_rng(12)
    land, hill, snow = masks(art)
    img = Image.fromarray(np.clip(paint_ground(land, hill, snow), 0, 255).astype(np.uint8)).convert("RGBA")
    over = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(over)
    wave_strokes(d, land, random.Random(4))
    for r in RIVERS:
        river(d, r)
    # mountains: a peak every so often across the highlands, back to front
    keep = set()
    for x, y in [P(*p) for p, _ in [((t[1], t[2]), 0) for t in PLACES]]:
        keep.add((int(x // 60), int(y // 60)))
    near_route = np.zeros((H // 20 + 1, W // 20 + 1), bool)
    for rt in ROUTES:
        for (x0, y0), (x1, y1) in zip([P(*p) for p in rt], [P(*p) for p in rt][1:]):
            for t in np.linspace(0, 1, 40):
                near_route[int((y0 + (y1 - y0) * t) // 20), int((x0 + (x1 - x0) * t) // 20)] = True
    clear = np.asarray(Image.fromarray(near_route.astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(3))) > 0
    things = []
    fo = forest_field()
    silver = P(900, 250)
    shore = edge(land, 6)
    for gy in range(0, H, 22):
        for gx in range(0, W, 24):
            x, y = gx + rng.uniform(-8, 8), gy + rng.uniform(-6, 6)
            xi, yi = int(min(W - 1, max(0, x))), int(min(H - 1, max(0, y)))
            if (land[yi, xi] and not hill[yi, xi] and not snow[yi, xi] and not clear[yi // 20, xi // 20]
                    and rng.random() < (.7 if fo[yi, xi] > .5 else .035) and not shore[yi, xi]
                    and not any(math.hypot(x - P(px, py)[0], y - P(px, py)[1]) < 60 for _n, px, py, _k in PLACES)):
                things.append((y, "pine", x, rng.uniform(13, 19), False))
    for gy in range(0, H, 56):
        for gx in range(0, W, 80):
            x, y = gx + rng.uniform(-20, 20), gy + rng.uniform(-14, 14)
            xi, yi = int(min(W - 1, max(0, x))), int(min(H - 1, max(0, y)))
            if not land[yi, xi] or clear[yi // 20, xi // 20]:
                continue
            if any(math.hypot(x - P(px, py)[0], y - P(px, py)[1]) < 70 for _n, px, py, _k in PLACES):
                continue
            if hill[yi, xi] or snow[yi, xi]:
                s = rng.uniform(72, 130) * (1.3 if snow[yi, xi] else 1)
                if rng.random() < .6:
                    capped = math.hypot(x - silver[0], y - silver[1]) < 380 and s > 92
                    things.append((y, "peak", x, s, (bool(snow[yi, xi]), capped)))
    for y, kind, x, s, sn in sorted(things, key=lambda t: t[0]):
        if kind == "peak":
            peak(d, x, y, s, sn[0], rng, over, sn[1])
        else:
            pine(d, x, y, s * rng.uniform(.85, 1.1))
    for rt in SEA_ROUTES:
        trail(d, rt, sea=True)
    for rt in ROUTES:
        trail(d, rt)
    for name, x, y, kind in sorted(PLACES, key=lambda t: t[2]):
        town(over, name, *P(x, y), kind, rng)
    for kind, x, y in sorted(LANDMARKS, key=lambda t: t[2]):
        landmark(over, kind, *P(x, y), rng)
    # Mt. Silver: one great snowy peak over its range, as Hisui's Coronet stands over its own
    big = Image.new("RGBA", (W, H))
    db = ImageDraw.Draw(big)
    for dx, sz in ((-95, 90), (105, 100), (0, 150)):
        peak(db, P(900, 250)[0] + dx, P(900, 250)[1] + (0 if dx else 20), sz, True, rng, big)
    over = Image.alpha_composite(over, big)
    img = Image.alpha_composite(img, over)
    # clouds over the unexplored north-west and a corner of the sea, as Hisui's map keeps them
    cl = clouds([(200, 60, 420), (640, 40, 460), (1150, 50, 420), (1640, 70, 380), (1860, 330, 240),
                    (1640, H - 90, 340), (180, H - 100, 300)], rng)   # (the fog over the north, as HGSS's own map has it)
    img = Image.alpha_composite(img, cl)
    lab = Image.new("RGBA", (W, H))
    dl = ImageDraw.Draw(lab)
    shift = {"Mahogany Town": (10, 0), "Blackthorn City": (60, 0), "Ecruteak City": (-70, 0), "Goldenrod City": (-30, 0), "Cherrygrove City": (-60, 6), "New Bark Town": (40, 6),
             "Cianwood City": (0, 10)}
    for name, x, y, kind in PLACES:
        x, y = P(x, y)
        dx, dy = shift.get(name, (0, 0))
        label(dl, name, x + dx, y + 24 + dy, 32 if kind == "city" else 28, FONT)
    label(dl, "Kanto", *P(1050, 300), 34, FONT)   # (Kanto runs on off the east edge)
    for name, x, y in SPOTS:
        x, y = P(x, y)
        label(dl, name, x, y + 8, 22, FONT)
    img = Image.alpha_composite(img, lab)
    # parchment: a paper grain over all, the edges browned
    rgb = np.asarray(img.convert("RGB")).astype(np.float32)
    grain = noise(9, 6, 2)
    rgb *= (.94 + .09 * grain)[..., None]
    yy, xx = np.mgrid[0:H, 0:W]
    v = ((xx / W - .5) ** 2 * 1.2 + (yy / H - .5) ** 2 * 1.4)
    rgb = blend(rgb, (120, 92, 58), np.clip(v * 1.0 - .22, 0, .22))
    rgb = blend(rgb, PAPER, .05)
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))


FILE = "graphics/region_maps/johto_painted.jpg"


def wire(img):
    """Into the game: the picture, and Johto's Town Map entry pointed at it with its points moved onto it."""
    import json
    assets = os.path.join(HERE, "..", "..", "assets")
    img.save(os.path.join(assets, FILE), quality=92)
    mp = os.path.join(assets, "data", "map_points.json")
    with open(mp, encoding="utf-8") as f:
        data = json.load(f)
    data["region_maps"]["JOHTO"] = {"file": FILE, "look": "painted",
                                    "points": {k: [round(v) for v in P(*xy)] for k, xy in POINTS.items()}}
    with open(mp, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(data, indent=1, ensure_ascii=False))
    print("roamers.MAP_AT:", {f"JOHTO_ROUTE_{k}": tuple(round(v) for v in P(*xy)) for k, xy in ROUTE_AT.items()})


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    art = Image.open(args[0])
    img = paint(art)
    if "--wire" in sys.argv:
        wire(img)
    else:
        out = args[1] if len(args) > 1 else "johto_painted.png"
        img.save(out)
        print(out)
