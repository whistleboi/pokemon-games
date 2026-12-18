"""Johto's region map painted in Hisui's style (Jordan 12-17: "can you try copying the art style of hisui for a johto map?").

Legends: Arceus's map (assets/graphics/region_maps/hisui/hisui.jpg) is a painting on parchment: a teal sea with ink wave
strokes, sandy shores inside a brown ink coastline, soft yellow-green land, mountains drawn as peaks (lit on one side,
shaded on the other), little pines for forests, a village drawn as a few houses, and cream clouds with ink edges. This
paints Johto that way. Where everything is - the coast, the sea, the highlands, Mt. Silver's snow - is read from
HeartGold / SoulSilver's own picture of the region (Bulbapedia's JohtoMap.png, the game's artwork; only its shapes are
used, at 1024 x 687); the towns, routes and landmarks are placed on it by hand from the same picture.

    python dev/builders/johto_painted_map.py <the artwork, 1024 wide> [out.png]
A look trial first (the hub, 12-17): nothing in the game uses it yet.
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
    ("Blackthorn City", 702, 228, "city"), ("Indigo Plateau", 946, 322, "town")]
SPOTS = [("Lake of Rage", 560, 112), ("Ilex Forest", 412, 500), ("National Park", 378, 298), ("Ruins of Alph", 456, 362),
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
TOWERS = [("pagoda", 418, 188), ("lighthouse", 246, 330), ("radio", 404, 404), ("dome", 378, 298)]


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


def peak(d, x, y, s, snowy=False, rng=None, layer=None):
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


def town(d, x, y, kind, rng):
    n = 5 if kind == "city" else 3
    clearing(d, x, y + 2, 40 if kind == "city" else 30, rng)
    spots = [(-22, 14), (20, 16), (-28, -8), (24, -6), (0, 22)][:n] if kind == "city" else [(-16, 6), (16, 8), (0, -10)]
    roofs = [(196, 100, 80), (184, 90, 72), (204, 112, 86), (170, 96, 80)]
    items = [(dy, dx, False) for dx, dy in spots]
    if kind == "city":
        items.append((-14, 0, True))   # (one big hall in the middle, as Hisui's village has)
    for dy, dx, big in sorted(items):
        house(d, x + dx, y + dy, 17 if not big else 24, roofs[rng.integers(len(roofs))], rng, big)


def tower(d, kind, x, y):
    if kind == "pagoda":   # (the Tin Tower: tiers)
        for i in range(5):
            w, yy = 30 - i * 5, y - i * 12
            d.rectangle([x - w / 2 + 4, yy - 10, x + w / 2 - 4, yy], fill=(196, 160, 110, 255), outline=INK + (255,), width=2)
            d.polygon([(x - w / 2 - 4, yy - 9), (x, yy - 15), (x + w / 2 + 4, yy - 9)], fill=(150, 70, 52, 255), outline=INK + (255,))
        d.line([(x, y - 70), (x, y - 86)], fill=INK + (255,), width=3)
    elif kind == "lighthouse":
        d.polygon([(x - 9, y), (x - 5, y - 52), (x + 5, y - 52), (x + 9, y)], fill=(240, 232, 214, 255), outline=INK + (255,))
        d.rectangle([x - 7, y - 64, x + 7, y - 52], fill=(250, 214, 120, 255), outline=INK + (255,), width=2)
        d.polygon([(x - 9, y - 64), (x, y - 76), (x + 9, y - 64)], fill=(170, 80, 58, 255), outline=INK + (255,))
    elif kind == "radio":
        d.polygon([(x - 10, y), (x - 6, y - 58), (x + 6, y - 58), (x + 10, y)], fill=(214, 206, 196, 255), outline=INK + (255,))
        d.line([(x, y - 58), (x, y - 84)], fill=INK + (255,), width=3)
        d.ellipse([x - 5, y - 90, x + 5, y - 80], fill=(200, 70, 60, 255), outline=INK + (255,))
    elif kind == "dome":   # (the National Park's round garden)
        d.ellipse([x - 26, y - 14, x + 26, y + 14], fill=(160, 186, 104, 255), outline=INK + (255,), width=2)
        d.ellipse([x - 9, y - 5, x + 9, y + 5], fill=(120, 180, 186, 255), outline=INK + (255,), width=2)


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
    for gy in range(0, H, 40):
        for gx in range(0, W, 52):
            x, y = gx + rng.uniform(-14, 14), gy + rng.uniform(-10, 10)
            xi, yi = int(min(W - 1, max(0, x))), int(min(H - 1, max(0, y)))
            if not land[yi, xi] or clear[yi // 20, xi // 20]:
                continue
            if any(math.hypot(x - P(px, py)[0], y - P(px, py)[1]) < 70 for _n, px, py, _k in PLACES):
                continue
            if hill[yi, xi] or snow[yi, xi]:
                s = rng.uniform(46, 84) * (1.5 if snow[yi, xi] else 1)
                if rng.random() < (.75 if snow[yi, xi] else .5):
                    things.append((y, "peak", x, s, bool(snow[yi, xi])))
            elif rng.random() < .34 and not edge(land, 1)[yi, xi]:
                things.append((y, "pines", x, rng.uniform(14, 20), False))
    for y, kind, x, s, sn in sorted(things, key=lambda t: t[0]):
        if kind == "peak":
            peak(d, x, y, s, sn, rng, over)
        else:
            for dx, dy in ((0, 0), (-12, 6), (11, 5)):
                if rng.random() < .85:
                    pine(d, x + dx, y + dy, s * rng.uniform(.8, 1.1))
    for rt in SEA_ROUTES:
        trail(d, rt, sea=True)
    for rt in ROUTES:
        trail(d, rt)
    for kind, x, y in TOWERS:
        tower(d, kind, *P(x, y))
    for name, x, y, kind in sorted(PLACES, key=lambda t: t[2]):
        town(d, *P(x, y), kind, rng)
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


if __name__ == "__main__":
    art = Image.open(sys.argv[1])
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "..", "assets", "graphics", "region_maps", "johto_painted.png")
    paint(art).save(out)
    print(out)
