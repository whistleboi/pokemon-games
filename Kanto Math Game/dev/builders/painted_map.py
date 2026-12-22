"""Every region's Town Map painted in Hisui's style (Jordan 12-17: "Your work overrides the new kanto map. your work was what
I was going for"). Legends: Arceus's map (assets/graphics/region_maps/hisui/hisui.jpg) is a painting on parchment: a teal sea
with ink wave strokes, sandy shores inside a brown ink coastline, soft olive land with darker woods, big soft mountains,
sketched villages and landmarks, and cream clouds with a warm wash under them. This paints a region that way. Its true
shape is read from the region's own official artwork; each region's places, routes, landmarks and colour rules live in
dev/builders/painted_maps/<region>.py (johto.py is the first; copy it for a new one).

    python dev/builders/painted_map.py <region> <the artwork> [out.png]   (a picture to look at)
    python dev/builders/painted_map.py <region> <the artwork> --masks [out.png]   (how the region's rules() read the art)
    python dev/builders/painted_map.py <region> <the artwork> --wire      (into the game: the picture, and map_points.json's
        Town Map entry for the region with its points on it; prints the roamers' spots for src/world/roamers.py)
How to make a new region's (for another AI too): dev/builders/painted_maps/HOWTO.md
"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "..", "assets", "fonts", "Fondamento-Regular.ttf")   # (the game's: src/states/map_names.py)
W = 1920
R = None   # (the region being painted: use())
GROUND = None   # (its desert, forest and rock, where its artwork tells them apart: grounds())

INK = (84, 60, 40)            # (Hisui's own colours, sampled from its painting)
SAND = (228, 199, 137)
SEA = (100, 169, 159)
SEA_DEEP = (78, 140, 137)
LAND = (180, 192, 124)
LAND_DARK = (148, 160, 100)
ROCK = (191, 175, 120)
PAPER = (236, 222, 186)

def use(name):
    """Paint this region next: its module's places and rules become the painter's (and the frame's size)."""
    global R, K, H
    import importlib.util
    spec = importlib.util.spec_from_file_location("painted_" + name, os.path.join(HERE, "painted_maps", name + ".py"))
    R = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(R)
    for k in ("ML", "MT", "MR", "MB", "PLACES", "SPOTS", "ROUTES", "SEA_ROUTES", "RIVERS", "LANDMARKS", "POINTS", "ROUTE_AT",
              "TOWN_STYLE"):
        globals()[k] = getattr(R, k)
    K = W / (R.ART[0] + ML + MR)       # (the artwork's frame -> ours)
    H = int((R.ART[1] + MT + MB) * K)


def P(x, y):
    return (x + ML) * K, (y + MT) * K


def masks(art):
    """Sea, highland and snow from the artwork's colours, smoothed to painted shapes at our size."""
    a = np.asarray(art.convert("RGB")).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    hgt = a.shape[0]
    yy = np.arange(hgt)[:, None] * np.ones((1, a.shape[1]))
    xx = np.arange(a.shape[1])[None, :] * np.ones((hgt, 1))
    sea, hill, snow = R.rules(a, r, g, b, xx, yy)
    if getattr(R, "MIN_BLOB", 0):   # (specks - Pokemon drawn on the artwork - read as lakes and islands: gone)
        sea = despeck(sea, R.MIN_BLOB, getattr(R, "KEEP", []))

    rng = np.random.default_rng(5)
    def wobble(n, lo, hi):   # (a smooth random coast distance)
        v = rng.random(n // 40 + 3)
        v = np.interp(np.arange(n) / 40, np.arange(len(v)), v)
        return lo + (hi - lo) * np.convolve(v, np.ones(15) / 15, "same")

    def pad(m, coast):
        m = np.pad(m, ((MT, MB), (ML, MR)), mode="edge")
        if coast:   # (land ends a little past the artwork's edges the region names; elsewhere it runs on off the map)
            hh, ww = m.shape
            top = wobble(ww, 25, 75)
            left = wobble(hh, 20, 70)
            right, bottom = wobble(hh, 20, 70), wobble(ww, 25, 75)   # (after the first two: Johto's coast stays as it was)
            ys, xs = np.mgrid[0:hh, 0:ww]
            if getattr(R, "COAST_LEFT", False):
                m &= ~(xs < ML - left[:, None] + 0 * xs)
            if getattr(R, "COAST_TOP", False):
                m &= ~(ys < MT - top[None, :] + 0 * ys)
            if getattr(R, "COAST_RIGHT", False):
                m &= ~(xs >= ww - MR + right[:, None] + 0 * xs)
            if getattr(R, "COAST_BOTTOM", False):
                m &= ~(ys >= hh - MB + bottom[None, :] + 0 * ys)
        return m
    sea, hill, snow = ~pad(~sea, True), pad(hill, False), pad(snow, False)
    # placed by hand, in the artwork's pixels (they may run past its edges, into the added sea):
    #   LANDS / SEAS: polygons made land or sea - a neighbouring region's land the artwork leaves out (Johto, west of Kanto)
    #   HILLS / SNOWS: ovals (x, y, width, height) of mountains or snow the artwork doesn't show
    if any(getattr(R, k, None) for k in ("LANDS", "SEAS", "HILLS", "SNOWS")):
        hh, ww = sea.shape
        def poly(pts):
            im = Image.new("L", (ww, hh))
            ImageDraw.Draw(im).polygon([(x + ML, y + MT) for x, y in pts], fill=255)
            return np.asarray(im) > 0
        for pts in getattr(R, "LANDS", []):
            sea &= ~poly(pts)
        for pts in getattr(R, "SEAS", []):
            sea |= poly(pts)
        py, px = np.mgrid[0:hh, 0:ww]
        px, py = px - ML, py - MT
        for x, y, w, h in getattr(R, "HILLS", []):
            hill |= ~sea & (((px - x) / (w / 2)) ** 2 + ((py - y) / (h / 2)) ** 2 <= 1)
        for x, y, w, h in getattr(R, "SNOWS", []):
            snow |= ~sea & (((px - x) / (w / 2)) ** 2 + ((py - y) / (h / 2)) ** 2 <= 1)

    def shape(m, blur, cut=128):
        im = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur))
        im = im.resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(blur * K))
        return np.asarray(im) > cut
    land = ~shape(sea, 3.5)
    return land, shape(hill, 5, 120) & land, shape(snow, 6, 110) & land


def grounds(art):
    """A region whose artwork tells its ground apart (its ground()): desert, forest and bare rock, as soft masks at our size, or None."""
    if not hasattr(R, "ground"):
        return None
    a = np.asarray(art.convert("RGB")).astype(np.float32)
    out = []
    for m in R.ground(a[..., 0], a[..., 1], a[..., 2]):
        im = Image.fromarray((np.pad(m, ((MT, MB), (ML, MR)), mode="edge") * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))
        out.append(np.asarray(im.resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(9))) / 255)
    return out


def blobs(m):
    """The 4-connected patches of a mask: [(flat indices, touches the edge)]."""
    from collections import deque
    hh, ww = m.shape
    flat = m.ravel()
    seen = np.zeros(flat.size, bool)
    out = []
    for start in np.flatnonzero(flat):
        if seen[start]:
            continue
        seen[start] = True
        q, got, edge_ = deque([start]), [start], False
        while q:
            i = q.popleft()
            y, x = divmod(int(i), ww)
            if x == 0 or y == 0 or x == ww - 1 or y == hh - 1:
                edge_ = True
            for j, ok in ((i - 1, x > 0), (i + 1, x < ww - 1), (i - ww, y > 0), (i + ww, y < hh - 1)):
                if ok and flat[j] and not seen[j]:
                    seen[j] = True
                    q.append(j)
                    got.append(j)
        out.append((np.array(got), edge_))
    return out


def despeck(sea, size, keep):
    """Lakes and islands smaller than size (artwork pixels) filled in, unless a KEEP point is in them."""
    ww = sea.shape[1]
    kept = {int(y) * ww + int(x) for x, y in keep}
    sea = sea.copy()
    for mask, value in ((~sea, True), (sea, False)):   # (islands sink, then lakes fill)
        for idx, at_edge in blobs(mask):
            if len(idx) < size and not (value is False and at_edge) and not kept.intersection(idx.tolist()):
                sea.ravel()[idx] = value
        mask = None
    return sea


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
    """Where the woods are thick: soft patches, painted darker with pines crowded in them (from noise, and the region's
    FORESTS placed by hand: Viridian Forest, Ilex)."""
    if GROUND:
        return np.clip(GROUND[1] * 1.6 - .3, 0, 1)
    f = np.clip((noise(31, 110) - .54) * 7, 0, 1)
    if getattr(R, "FORESTS", []):
        yy, xx = np.mgrid[0:H, 0:W]
        hand = np.zeros((H, W), np.float32)
        for x, y, w, h in R.FORESTS:
            cx, cy = P(x, y)
            hand = np.maximum(hand, np.clip(1.6 - 1.6 * (((xx - cx) / (w * K / 2)) ** 2 + ((yy - cy) / (h * K / 2)) ** 2), 0, 1))
        f = np.maximum(f, hand)
    return f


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
    if GROUND:
        g = blend(g, np.array((228, 200, 138)) * (.94 + .09 * n1 + .05 * n3)[..., None], np.clip(GROUND[0] * 1.3 - .15, 0, 1) * .92)
        g = blend(g, (206, 170, 112), np.clip(GROUND[0] * 1.3 - .15, 0, 1) * np.clip(st * 2.4 - 1.2, 0, .5))
        g = blend(g, np.array((176, 150, 114)) * (.9 + .16 * n2)[..., None], GROUND[2] * .9)
    if getattr(R, "SANDS", []):   # (deserts and sandbanks: ovals x, y, width, height in the artwork's pixels)
        yy, xx = np.mgrid[0:H, 0:W]
        for x, y, w, h in R.SANDS:
            cx, cy = P(x, y)
            g = blend(g, (230, 204, 140), np.clip(1.7 - 1.7 * (((xx - cx) / (w * K / 2)) ** 2 + ((yy - cy) / (h * K / 2)) ** 2), 0, .9) * (.85 + .15 * n2))
    if getattr(R, "AUTUMN", []):   # (autumn woods: ovals, their grass turned gold)
        yy, xx = np.mgrid[0:H, 0:W]
        for x, y, w, h in R.AUTUMN:
            cx, cy = P(x, y)
            g = blend(g, (216, 178, 104), np.clip(1.5 - 1.5 * (((xx - cx) / (w * K / 2)) ** 2 + ((yy - cy) / (h * K / 2)) ** 2), 0, .7) * (.8 + .2 * n2))
    if getattr(R, "ASH", []):   # (volcanic ash country: ovals x, y, width, height in the artwork's pixels - Gemini's, for Hoenn)
        yy, xx = np.mgrid[0:H, 0:W]
        for x, y, w, h in R.ASH:
            cx, cy = P(x, y)
            g = blend(g, (166, 162, 152), np.clip(1.7 - 1.7 * (((xx - cx) / (w * K / 2)) ** 2 + ((yy - cy) / (h * K / 2)) ** 2), 0, .88) * (.86 + .14 * n2))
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


STAND = None   # (a list: soaring's grounds - every mountain is listed here as (x, y, size, look), not painted; soaring_peaks.py)


def peak(d, x, y, s, snowy=False, rng=None, layer=None, cap=False):
    """One painted mountain as Hisui paints them: pale top fading to green-olive foot, the shaded side blended softly
    into the lit one, a few pines on the lower slopes, a thin ink outline and ridge strokes."""
    if STAND is not None:
        desert = GROUND and (not getattr(R, "ROCK_ON_DESERT", False) or GROUND[0][int(min(H - 1, max(0, y))), int(min(W - 1, max(0, x)))] > .3)
        STAND.append((x, y, s, "snow" if snowy or cap else "rock" if desert else "hill"))
        return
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
        if GROUND and (not getattr(R, "ROCK_ON_DESERT", False) or GROUND[0][int(min(H - 1, max(0, y))), int(min(W - 1, max(0, x)))] > .3):   # (a desert's
            #  mountains: bare rock; ROCK_ON_DESERT - Hisui's Mirelands: only those standing on it)
            lit_top, lit_foot, dark_top, dark_foot = (234, 214, 172), (208, 182, 136), (172, 142, 110), (152, 124, 96)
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
    for _ in range(int(s / 14) if not snowy and not (GROUND and not getattr(R, "ROCK_ON_DESERT", False)) else 0):   # (pines on the lower slopes)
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


def maple(d, x, y, s):
    """A round tree in autumn's red and gold (a region's AUTUMN: Kalos, round Laverre and by the League)."""
    lit, dark = [((226, 158, 74), (190, 112, 56)), ((214, 124, 66), (170, 84, 52)), ((230, 186, 92), (196, 140, 64))][int(x * 7 + y * 3) % 3]
    r = s * .42
    d.line([(x, y + s * .16), (x, y - s * .3)], fill=INK + (255,), width=3)
    d.ellipse([x - r, y - s, x + r, y - s * .1], fill=dark + (255,), outline=INK + (225,), width=2)
    d.ellipse([x - r * .72, y - s * .92, x + r * .34, y - s * .34], fill=lit + (255,))


def palm(d, x, y, s):
    """A palm, for a region of the south (its TREES = "palm")."""
    s *= 1.25
    top = (x + s * .16, y - s * .85)
    d.line([(x, y), (x + s * .03, y - s * .45), top], fill=INK + (255,), width=4)
    d.line([(x, y), (x + s * .03, y - s * .45), top], fill=(168, 128, 84, 255), width=2)
    for dx, dy, c in ((-.62, .12, 0), (.6, .16, 0), (-.42, -.22, 1), (.44, -.2, 1), (-.3, .38, 0), (.34, .4, 0)):
        tip, mid = (top[0] + dx * s, top[1] + dy * s), (top[0] + dx * s * .55, top[1] + dy * s * .5 - s * .16)
        d.line([top, mid, tip], fill=INK + (230,), width=5, joint="curve")
        d.line([top, mid, tip], fill=(116, 152, 80, 255) if c else (84, 122, 68, 255), width=3, joint="curve")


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


def town(layer, name, x, y, kind, rng):
    d = ImageDraw.Draw(layer)
    style = TOWN_STYLE.get(name, "house")
    if style == "none":   # (a city all of its own drawing: Castelia, a landmark in its region's file)
        return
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
    if kind in getattr(R, "MARKS", {}):   # (a region's own drawings: in its file)
        return R.MARKS[kind](sys.modules[__name__], layer, x, y, rng)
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
    elif kind == "cave":   # (a cave or tunnel - Mt. Moon, Rock Tunnel: a rocky hill, its dark mouth at the foot)
        def fn(td, T, Z):
            hill = [T(-30, 0), T(-24, -12), T(-15, -22), T(-6, -27), T(3, -25), T(11, -29), T(20, -19), T(27, -9), T(31, 0)]
            td.polygon(hill, fill=(176, 158, 118, 255))
            td.polygon([T(3, -25), T(11, -29), T(20, -19), T(27, -9), T(31, 0), T(6, 0)], fill=(146, 128, 98, 255))
            sketch(td, hill, rng, Z + 1, INK + (240,), jit=Z * .5)
            for a_, b_ in (((-15, -22), (-10, -12)), ((11, -29), (8, -16)), ((-24, -12), (-20, -5))):
                sketch(td, [T(*a_), T(*b_)], rng, Z, INK + (170,), jit=Z * .4)
            mouth = [T(-9, 0), T(-8, -7), T(-4, -11), T(1, -11), T(5, -7), T(6, 0)]
            td.polygon(mouth, fill=(48, 36, 30, 255))
            sketch(td, mouth, rng, Z + 1, INK + (255,), jit=Z * .3)
            for bx in (-22, 16, 24):
                td.ellipse([*T(bx - 3, -3), *T(bx + 3, 1)], fill=(150, 136, 116, 255), outline=INK + (220,), width=Z)
        tile_draw(layer, x, y, 72, 40, fn, rng)
    elif kind == "rocks":   # (a Whirl Island: a jagged rock and the whirlpool by it)
        def fn(td, T, Z):
            r = [T(-12, 0), T(-10, -8), T(-4, -14), T(2, -10), T(7, -16), T(12, -6), T(13, 0)]
            td.polygon(r, fill=(150, 136, 116, 255))
            td.polygon([T(2, -10), T(7, -16), T(12, -6), T(13, 0), T(2, 0)], fill=(116, 104, 92, 255))
            sketch(td, r + [r[0]], rng, Z + 1, INK + (240,), jit=Z * .4)
            sp = [T(20 + math.cos(t) * t * 1.3, -4 + math.sin(t) * t * .6) for t in np.linspace(0, 4 * math.pi, 30)]
            sketch(td, sp, rng, Z, (230, 244, 240, 230), jit=Z * .2)
        tile_draw(layer, x, y, 64, 30, fn, rng)
    elif kind == "silph":   # (Silph Co. HQ: tall 11-story modern glass-and-steel skyscraper in Saffron)
        def fn(td, T, Z):
            # Entrance podium
            box3(td, T, Z, rng, -18, 18, -14, 0, 8, -5, (206, 210, 214), (156, 166, 178), (130, 142, 156))
            # Main skyscraper shaft
            box3(td, T, Z, rng, -14, 14, -78, -14, 7, -4, (222, 226, 232), (168, 182, 198), (120, 142, 168))
            # Blue glass curtain-wall window bands
            for r in range(8):
                yy = -20 - r * 7
                sketch(td, [T(-11, yy), T(11, yy)], rng, Z + 1, (76, 114, 156, 235), jit=Z * .25)
                sketch(td, [T(15, yy - 1), T(20, yy - 4)], rng, Z, (60, 92, 130, 220), jit=Z * .2)
            # Crown band and circular Silph emblem
            td.rectangle([*T(-14, -84), *T(14, -78)], fill=(86, 120, 162, 255))
            sketch(td, [T(-14, -78), T(-14, -84), T(14, -84), T(14, -78)], rng, Z + 1, INK + (240,), True, Z * .3)
            td.ellipse([*T(-5, -83), *T(5, -73)], fill=(242, 240, 234, 255), outline=INK + (235,), width=Z)
            td.pieslice([*T(-5, -83), *T(5, -73)], 180, 360, fill=(210, 74, 68, 255))
            sketch(td, [T(-5, -78), T(5, -78)], rng, Z, INK + (235,), jit=Z * .2)
            # Entrance double doors
            td.rectangle([*T(-5, -8), *T(5, 0)], fill=(70, 94, 120, 255))
            sketch(td, [T(-5, 0), T(-5, -8), T(5, -8), T(5, 0)], rng, Z, INK + (230,), jit=Z * .25)
        tile_draw(layer, x, y, 60, 98, fn, rng)
    elif kind == "celadon_dept":   # (Celadon Department Store: wide 5-story + rooftop shopping mall)
        def fn(td, T, Z):
            # Wide cream/tan boxy store body
            box3(td, T, Z, rng, -26, 26, -34, 0, 10, -6, (232, 222, 198), (192, 182, 160), (168, 188, 174))
            # Teal-green awning / sign bands between floors
            for yy in (-28, -20, -12):
                sketch(td, [T(-25, yy), T(25, yy)], rng, Z + 1, (72, 138, 126, 235), jit=Z * .3)
                sketch(td, [T(-22, yy - 3), T(22, yy - 3)], rng, Z, (96, 124, 146, 215), jit=Z * .25)
            # Rooftop terrace parapet & little rooftop shelter
            box3(td, T, Z, rng, -10, 8, -42, -36, 4, -2, (214, 206, 186), (170, 164, 148), (120, 150, 140))
            for tx in (-20, 16):
                px, py = T(tx, -36)
                pine(td, px, py, 7 * Z)
            # Double sliding doors
            td.rectangle([*T(-14, -7), *T(-6, 0)], fill=(78, 110, 124, 255))
            td.rectangle([*T(6, -7), *T(14, 0)], fill=(78, 110, 124, 255))
            sketch(td, [T(-26, -34), T(26, -34)], rng, Z + 1, (64, 122, 110, 255), jit=Z * .3)
        tile_draw(layer, x, y, 76, 60, fn, rng)
    elif kind == "pokemon_tower":   # (Pokemon Tower: tall somber grey-lavender 7-story memorial tower)
        def fn(td, T, Z):
            # Stone stepped plinth
            td.rectangle([*T(-18, -6), *T(18, 0)], fill=(144, 138, 146, 255))
            sketch(td, [T(-18, -6), T(18, -6), T(18, 0), T(-18, 0)], rng, Z, INK + (235,), True, Z * .4)
            yb = -6
            for i in range(6):
                bw = 13 - i * 1.1
                th = 10 - i * 0.4
                td.rectangle([*T(-bw, yb - th), *T(bw, yb)], fill=(158, 150, 166, 255))
                sketch(td, [T(-bw, yb), T(-bw, yb - th)], rng, Z, INK + (220,), jit=Z * .35)
                sketch(td, [T(bw, yb), T(bw, yb - th)], rng, Z, INK + (220,), jit=Z * .35)
                # Small dark arched window
                td.rectangle([*T(-2.2, yb - th + 3), *T(2.2, yb - 1)], fill=(68, 60, 74, 255))
                yb -= th
                # Flat-tiered somber slate cornice
                td.rectangle([*T(-bw - 2.5, yb - 2), *T(bw + 2.5, yb + 1)], fill=(104, 98, 114, 255))
                sketch(td, [T(-bw - 2.5, yb - 2), T(bw + 2.5, yb - 2)], rng, Z + 1, INK + (235,), jit=Z * .3)
            # Tapered memorial roof & finial
            roof = [T(-11, yb - 2), T(0, yb - 15), T(11, yb - 2)]
            td.polygon(roof, fill=(92, 84, 104, 255))
            sketch(td, roof, rng, Z + 1, INK + (245,), True, Z * .35)
            sketch(td, [T(0, yb - 15), T(0, yb - 24)], rng, Z + 1, INK + (245,), jit=Z * .2)
        tile_draw(layer, x, y, 56, 100, fn, rng)
    elif kind == "power_plant":   # (Power Plant: industrial steel hall with twin red-white smokestacks)
        def fn(td, T, Z):
            # Twin smokestacks behind main hall
            for sx in (-12, 0):
                td.rectangle([*T(sx - 3.5, -52), *T(sx + 3.5, -20)], fill=(196, 192, 184, 255))
                td.rectangle([*T(sx - 3.5, -46), *T(sx + 3.5, -40)], fill=(196, 86, 72, 255))
                td.rectangle([*T(sx - 3.5, -34), *T(sx + 3.5, -29)], fill=(196, 86, 72, 255))
                sketch(td, [T(sx - 3.5, -20), T(sx - 3.5, -52), T(sx + 3.5, -52), T(sx + 3.5, -20)], rng, Z, INK + (235,), jit=Z * .3)
                # Little puff of steam
                td.ellipse([*T(sx - 2, -62), *T(sx + 8, -54)], fill=(238, 232, 218, 200))
            # Industrial boxy hall
            box3(td, T, Z, rng, -20, 16, -24, 0, 8, -5, (176, 178, 176), (138, 142, 142), (124, 128, 130))
            # Vertical corrugated ribs
            for rx in (-14, -8, -2, 4, 10):
                sketch(td, [T(rx, -2), T(rx, -22)], rng, Z, (112, 114, 116, 200), jit=Z * .25)
            # Small dark industrial door
            td.rectangle([*T(4, -10), *T(12, 0)], fill=(70, 74, 78, 255))
        tile_draw(layer, x, y, 64, 72, fn, rng)
    elif kind == "ss_anne":   # (S.S. Anne: classic white luxury cruise liner docked in Vermilion Bay)
        def fn(td, T, Z):
            # Hull: dark navy lower hull + red waterline stripe
            hull = [T(-32, -8), T(28, -8), T(34, -2), T(22, 4), T(-28, 4)]
            td.polygon(hull, fill=(64, 78, 104, 255))
            sketch(td, [T(-28, 1), T(27, 1)], rng, Z + 1, (196, 68, 60, 255), jit=Z * .25)
            sketch(td, hull, rng, Z + 1, INK + (245,), True, Z * .35)
            # White passenger decks
            td.polygon([T(-28, -8), T(24, -8), T(20, -18), T(-24, -18)], fill=(238, 234, 224, 255))
            sketch(td, [T(-28, -8), T(24, -8), T(20, -18), T(-24, -18)], rng, Z + 1, INK + (235,), True, Z * .3)
            # Portholes / deck windows
            for wx in (-20, -12, -4, 4, 12):
                td.ellipse([*T(wx - 2, -15), *T(wx + 2, -11)], fill=(68, 92, 118, 255))
            # Bridge cabin
            td.rectangle([*T(-14, -26), *T(12, -18)], fill=(244, 240, 230, 255))
            sketch(td, [T(-14, -18), T(-14, -26), T(12, -26), T(12, -18)], rng, Z, INK + (235,), True, Z * .3)
            # Twin red-and-black funnels
            for fx in (-10, 4):
                td.polygon([T(fx - 3, -26), T(fx + 3, -26), T(fx + 2, -38), T(fx - 4, -38)], fill=(198, 72, 62, 255))
                td.polygon([T(fx - 3.5, -35), T(fx + 2.2, -35), T(fx + 2, -38), T(fx - 4, -38)], fill=(54, 48, 46, 255))
                sketch(td, [T(fx - 3, -26), T(fx + 3, -26), T(fx + 2, -38), T(fx - 4, -38)], rng, Z, INK + (240,), True, Z * .25)
            # Soft steam & wake ripples
            td.ellipse([*T(-12, -45), *T(-2, -39)], fill=(240, 236, 224, 195))
            sketch(td, [T(-32, 6), T(26, 6)], rng, Z, (236, 244, 240, 220), jit=Z * .3)
        tile_draw(layer, x, y, 82, 60, fn, rng)

    elif kind == "volcano":   # (Mt. Ember: a broad dark cone, its crater glowing, smoke drifting off)
        def fn(td, T_, Z):
            def T(px, py):
                return T_(px * 1.3, py * 1.3)
            for sx, sy, sr in ((3, -96, 8), (12, -105, 10), (25, -111, 8)):
                td.ellipse([*T(sx - sr, sy - sr * .7), *T(sx + sr, sy + sr * .7)], fill=(226, 218, 202, 215))
                sketch(td, [T(sx - sr, sy), T(sx - sr * .5, sy - sr * .7), T(sx + sr * .5, sy - sr * .7), T(sx + sr, sy)], rng, Z, INK + (110,), jit=Z * .4)
            cone = [T(-62, 0), T(-44, -20), T(-30, -46), T(-17, -80), T(-8, -76), T(3, -79), T(16, -82), T(29, -48), T(46, -19), T(64, 0)]
            td.polygon(cone, fill=(182, 150, 108, 255))
            td.polygon([T(4, -79), T(16, -82), T(29, -48), T(46, -19), T(64, 0), T(18, 0), T(10, -38)], fill=(134, 104, 82, 255))
            td.polygon([T(-62, 0), T(-44, -20), T(-30, -12), T(-8, -18), T(14, -10), T(46, -19), T(64, 0)], fill=(136, 146, 92, 255))
            td.polygon([T(-17, -80), T(-8, -76), T(3, -79), T(16, -82), T(8, -86), T(-9, -85)], fill=(206, 92, 58, 255))
            for run in ([(-8, -77), (-11, -62), (-7, -50)], [(4, -78), (7, -60), (3, -44), (8, -34)]):   # (lava down its face)
                sketch(td, [T(*q) for q in run], rng, Z * 3, (212, 104, 62, 255), jit=Z * .3)
            for run in ([(-24, -52), (-34, -28)], [(-15, -60), (-20, -30)], [(22, -56), (30, -28)], [(30, -34), (42, -14)], [(14, -44), (18, -18)]):
                sketch(td, [T(*q) for q in run], rng, Z, INK + (150,), jit=Z * .4)
            sketch(td, [T(-17, -80), T(-9, -85), T(8, -86), T(16, -82)], rng, Z + 1, INK + (235,), jit=Z * .3)
            sketch(td, cone, rng, Z + 1, INK + (245,), jit=Z * .5)
        tile_draw(layer, x, y, 180, 164, fn, rng)
    elif kind == "crags":   # (a few small peaks, on islands too small for the painted ranges)
        d = ImageDraw.Draw(layer)
        for dx, dy, s in ((-15, -7, 30), (17, -5, 27), (1, 0, 34)):
            peak(d, x + dx, y + dy, s, False, rng, layer)
    elif kind == "villa":   # (Selphy's house on Resort Gorgeous)
        house(ImageDraw.Draw(layer), x, y, 18, (196, 110, 150), rng, True)
    elif kind == "pillar":   # (the Memorial Pillar: a stone on its stepped foot)
        def fn(td, T, Z):
            box3(td, T, Z, rng, -13, 11, -5, 0, 6, -4, (196, 188, 170), (156, 148, 132), (212, 204, 186))
            box3(td, T, Z, rng, -6, 4, -36, -6, 4, -3, (214, 208, 194), (168, 160, 146), (226, 220, 206))
            sketch(td, [T(-3, -28), T(1, -28)], rng, Z, INK + (170,), jit=Z * .2)
            sketch(td, [T(-3, -23), T(1, -23)], rng, Z, INK + (170,), jit=Z * .2)
        tile_draw(layer, x, y, 44, 52, fn, rng)
    elif kind == "trainer_tower":   # (Trainer Tower: a tall pale tower block, blue window bands and a flat blue roof)
        def fn(td, T, Z):
            box3(td, T, Z, rng, -19, 13, -11, 0, 9, -6, (214, 204, 184), (168, 156, 138), (120, 146, 178))
            box3(td, T, Z, rng, -13, 7, -58, -12, 8, -5, (228, 220, 204), (180, 170, 154), (96, 130, 176))
            for wy in range(-52, -14, 8):
                td.rectangle([*T(-10, wy), *T(4, wy + 4)], fill=(108, 146, 184, 255))
            td.rectangle([*T(-7, -8), *T(1, 0)], fill=(92, 70, 58, 255))
        tile_draw(layer, x, y, 60, 78, fn, rng)

    elif kind == "snow_peak":   # (one tall snowy mountain: Navel Island's)
        peak(ImageDraw.Draw(layer), x - 26, y + 1, 36, False, rng, layer)
        peak(ImageDraw.Draw(layer), x + 6, y + 4, 72, True, rng, layer)
    elif kind == "great_tree":   # (the Orange Islands' great round trees, as the game's own map draws their woods)
        def fn(td, T, Z):
            td.polygon([T(-4, 0), T(-3, -18), T(3, -18), T(5, 0)], fill=(158, 118, 78, 255))
            sketch(td, [T(-4, 0), T(-3, -18)], rng, Z, INK + (235,), jit=Z * .3)
            sketch(td, [T(5, 0), T(3, -18)], rng, Z, INK + (235,), jit=Z * .3)
            crown = [T(math.cos(t) * 21 * (1 + .07 * math.sin(t * 5)), -33 + math.sin(t) * 19 * (1 + .07 * math.sin(t * 5))) for t in np.linspace(0, 2 * math.pi, 26)]
            td.polygon(crown, fill=(96, 134, 72, 255))
            td.ellipse([*T(-15, -49), *T(9, -28)], fill=(134, 166, 90, 255))
            td.ellipse([*T(-10, -47), *T(2, -37)], fill=(164, 188, 108, 255))
            for px, py in ((-12, -24), (2, -21), (11, -30), (8, -42), (-4, -33)):
                sketch(td, [T(px - 3, py), T(px, py + 2), T(px + 3, py)], rng, Z, INK + (130,), jit=Z * .3)
            sketch(td, crown, rng, Z + 1, INK + (240,), jit=Z * .4)
        tile_draw(layer, x, y, 52, 62, fn, rng)
    elif kind == "stadium":   # (a League's arena: an oval bowl of stands round its field, flags on the rim)
        def fn(td, T, Z):
            td.ellipse([*T(-30, -24), *T(30, 0)], fill=(176, 150, 122, 255))
            td.rectangle([*T(-30, -22), *T(30, -12)], fill=(176, 150, 122, 255))
            td.ellipse([*T(-30, -34), *T(30, -10)], fill=(224, 208, 180, 255))
            td.ellipse([*T(-19, -29), *T(19, -15)], fill=(132, 166, 92, 255))
            sketch(td, [T(math.cos(t) * 30, -22 + math.sin(t) * 12) for t in np.linspace(0, 2 * math.pi, 30)], rng, Z + 1, INK + (240,), jit=Z * .3)
            sketch(td, [T(math.cos(t) * 19, -22 + math.sin(t) * 7) for t in np.linspace(0, 2 * math.pi, 24)], rng, Z, INK + (210,), jit=Z * .3)
            sketch(td, [T(-30, -22)] + [T(-math.cos(t) * 30, -12 + math.sin(t) * 12) for t in np.linspace(0, math.pi, 20)] + [T(30, -22)], rng, Z + 1, INK + (240,), jit=Z * .3)
            for ax in (-20, -10, 0, 10, 20):   # (arches in the outer wall)
                td.rectangle([*T(ax - 2, -9 + (10 - abs(ax) * .3) * .3), *T(ax + 2, -3 + (10 - abs(ax) * .3) * .3)], fill=(104, 78, 62, 255))
            sketch(td, [T(0, -29), T(0, -15)], rng, Z, (236, 232, 214, 230), jit=Z * .2)
            for fx, fy, c in ((-28, -26, (232, 140, 60)), (0, -34, (206, 78, 62)), (28, -26, (232, 140, 60))):
                sketch(td, [T(fx, fy), T(fx, fy - 12)], rng, Z, INK + (235,), jit=Z * .2)
                td.polygon([T(fx, fy - 12), T(fx + 8, fy - 9.5), T(fx, fy - 7)], fill=c + (255,))
        tile_draw(layer, x, y, 76, 56, fn, rng)
    elif kind == "whirl":   # (a whirlpool in the open sea)
        def fn(td, T, Z):
            for turn in (0, math.pi):
                pts = [T(math.cos(t + turn) * t * 3.1, -11 + math.sin(t + turn) * t * 1.75) for t in np.linspace(.6, 6.6, 26)]
                td.line(pts, fill=(232, 240, 226, 235), width=Z * 2, joint="curve")
                td.line([(a + Z, b + Z) for a, b in pts], fill=(46, 104, 112, 150), width=Z)
        tile_draw(layer, x, y, 50, 32, fn, rng)


def trail(d, pts, sea=False, land=None):
    """A route: a dotted ink trail (over the sea, a dashed lane; none of it on the land, given that)."""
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
            if land is not None and any(land[int(min(H - 1, max(0, q[1]))), int(min(W - 1, max(0, q[0])))] for q in (a, b)):
                t += step
                continue
            if sea:
                d.line([a, b], fill=col, width=4)
            else:
                d.line([a, b], fill=(236, 224, 190, 200), width=7)
                d.line([a, b], fill=col, width=3)
            t += step
        acc = (acc + L) % step


def route_report(land):
    """Printed while painting, so sloppy trails are caught: a land route over water, a route end at no town or other
    route, two routes running side by side, and sharp zigzags. Coordinates are in the artwork's pixels."""
    seen = []
    towns = [(x, y) for _n, x, y, _k in PLACES] + list(POINTS.values()) + [(s[1], s[2]) for s in SPOTS]
    ends = towns
    for i, rt in enumerate(ROUTES):
        others = [p for j, r2 in enumerate(ROUTES + SEA_ROUTES) if j != i for p in r2]
        wet = []
        for (x0, y0), (x1, y1) in zip(rt, rt[1:]):
            for t in np.linspace(0, 1, 25)[1:-1]:
                x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
                X, Y = P(x, y)
                if 0 <= X < W and 0 <= Y < H and not land[int(Y), int(X)]:
                    wet.append((round(x), round(y)))
        if wet:
            print(f"ROUTES[{i}] crosses water near {wet[len(wet) // 2]} ({len(wet)} spots): bend it round the coast, unless "
                  "the game's route crosses water there too")
        for e in (rt[0], rt[-1]):
            X, Y = P(*e)
            if not (40 < X < W - 40 and 40 < Y < H - 40):   # (runs off the map: fine)
                continue
            if not any(math.hypot(e[0] - x, e[1] - y) < 22 for x, y in towns + others):
                print(f"ROUTES[{i}] ends at {e}, at no town or other route: join it to one")
        for a, b, c in zip(rt, rt[1:], rt[2:]):
            v1, v2 = (b[0] - a[0], b[1] - a[1]), (c[0] - b[0], c[1] - b[1])
            n = math.hypot(*v1) * math.hypot(*v2)
            if n and (v1[0] * v2[0] + v1[1] * v2[1]) / n < -.2:
                print(f"ROUTES[{i}] doubles back at {b}: a zigzag")
        for (x0, y0), (x1, y1) in zip(rt, rt[1:]):
            for t in np.linspace(0, 1, 12):
                x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
                near = [j for j, x2, y2 in seen if j != i and math.hypot(x - x2, y - y2) < 9]
                seen.append((i, x, y))
                joins = ends + [p for r2 in ROUTES + SEA_ROUTES for p in (r2[0], r2[-1])]
                if near and min(math.hypot(x - P_[0], y - P_[1]) for P_ in joins) > 20:
                    print(f"ROUTES[{i}] runs on top of ROUTES[{near[0]}] near ({round(x)}, {round(y)}): share one trail")
                    break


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


def labels():
    """The map's names: [text, x, y, kind, area key or None], (x, y) the middle of the name's top in map pixels."""
    out = []
    shift = getattr(R, "SHIFT", {})
    for name, x, y, kind in PLACES:
        x, y = P(x, y)
        dx, dy = shift.get(name, (0, 0))
        out.append([name, round(x + dx), round(y + 24 + dy), kind, None])
    for name, x, y, _size in getattr(R, "EXTRA_LABELS", []):   # (a neighbour running on off the edge)
        x, y = P(x, y)
        out.append([name, round(x), round(y), "land", None])
    for name, x, y, *key in SPOTS:   # (a 4th: the area whose name waits till you've been there)
        x, y = P(x, y)
        out.append([name, round(x), round(y + 8), "spot", key[0] if key else None])
    return out


def pictures():
    """Each landmark's box [left, top, right, bottom] in map pixels, for a region with CLEAR = True: the game keeps its names off them."""
    out = []
    for kind, x, y in LANDMARKS:
        if kind in getattr(R, "OPEN", ()):   # (a crater: a name may stand on it)
            continue
        layer = Image.new("RGBA", (W, H))
        landmark(layer, kind, *P(x, y), np.random.default_rng(12))
        if layer.getbbox():
            out.append(list(layer.getbbox()))
    return out


def paint(art, names=True):
    """names: written on the picture, to look at. Not on the game's: it writes them itself (src/states/map_names.py)."""
    rng = np.random.default_rng(getattr(R, "SEED", 12))   # (SEED: another scatter of hills and pines, where 12 drops a hill on a landmark)
    global GROUND
    land, hill, snow = masks(art)
    GROUND = grounds(art)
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
    SF = getattr(R, "SNOWFIELD", False)   # (Sinnoh's north: snow on flat land too, snowy pines on it, peaks only on the highland)
    fo = forest_field()
    caps = [(P(*c), r) for c, r in getattr(R, "CAP_NEAR", [])]
    shore = edge(land, 6)
    bare = [(P(x, y), w * K / 2, h * K / 2) for x, y, w, h in getattr(R, "BARE", [])]   # (ovals no pine grows in: Unova's desert)
    for gy in range(0, H, 22):
        for gx in range(0, W, 24):
            x, y = gx + rng.uniform(-8, 8), gy + rng.uniform(-6, 6)
            xi, yi = int(min(W - 1, max(0, x))), int(min(H - 1, max(0, y)))
            if (land[yi, xi] and not (GROUND and GROUND[0][yi, xi] + GROUND[2][yi, xi] > .3) and not hill[yi, xi] and not (snow[yi, xi] and not SF) and not clear[yi // 20, xi // 20]
                    and rng.random() < (.7 if fo[yi, xi] > .5 else .035) and not shore[yi, xi]
                    and not any(math.hypot(x - P(px, py)[0], y - P(px, py)[1]) < 60 for _n, px, py, _k in PLACES)
                    and not any(((x - c[0]) / a) ** 2 + ((y - c[1]) / b) ** 2 < 1 for c, a, b in bare)):
                things.append((y, "pine", x, rng.uniform(13, 19), bool(SF and snow[yi, xi])))
    ps = getattr(R, "PEAK_SCALE", 1)   # (smaller, closer mountains: Hisui's many hills)
    for gy in range(0, H, round(56 * ps)):
        for gx in range(0, W, round(80 * ps)):
            x, y = gx + rng.uniform(-20, 20) * ps, gy + rng.uniform(-14, 14) * ps
            xi, yi = int(min(W - 1, max(0, x))), int(min(H - 1, max(0, y)))
            if not land[yi, xi] or clear[yi // 20, xi // 20]:
                continue
            if any(math.hypot(x - P(px, py)[0], y - P(px, py)[1]) < 70 for _n, px, py, _k in PLACES):
                continue
            if hill[yi, xi] or snow[yi, xi] and not SF:
                s = rng.uniform(72, 130) * (1.3 if snow[yi, xi] else 1) * ps
                def on_land(s):   # (both ends of the base, and a little below, on land: no slopes in the sea)
                    return all(land[int(min(H - 1, max(0, y + dy))), int(min(W - 1, max(0, x + dx)))]
                               for dx, dy in ((-s * 1.15, 0), (s * 1.15, 0), (-s * .6, 6), (s * .6, 6), (0, 8)))
                while s >= 50 * ps and not on_land(s):
                    s *= .85
                if rng.random() < .6 and s >= 50 * ps:
                    capped = s > 92 and any(math.hypot(x - c[0], y - c[1]) < r for c, r in caps)
                    things.append((y, "peak", x, s, (bool(snow[yi, xi]), capped)))
    for y, kind, x, s, sn in sorted(things, key=lambda t: t[0]):
        if kind == "peak":
            peak(d, x, y, s, sn[0], rng, over, sn[1])
        else:
            fall = any((x - P(ax, ay)[0]) ** 2 / (aw * K / 2) ** 2 + (y - P(ax, ay)[1]) ** 2 / (ah * K / 2) ** 2 < 1 for ax, ay, aw, ah in getattr(R, "AUTUMN", []))
            (maple if fall else palm if getattr(R, "TREES", "") == "palm" else pine)(d, x, y, s * rng.uniform(.85, 1.1))
            if sn:   # (snow on its boughs)
                for k in (.95, .6):
                    d.line([(x - s * .2, y - s * k + s * .16), (x, y - s * k), (x + s * .16, y - s * k + s * .14)], fill=(246, 248, 246, 235), width=3)
    if getattr(R, "PEAK_BEHIND", False):   # (a great peak with towns at its foot: drawn first, under them and the trails)
        for at, parts in R.BIG_PEAKS:
            for dx, dy, sz, *sn in parts:
                peak(d, P(*at)[0] + dx, P(*at)[1] + dy, sz, sn[0] if sn else True, rng, over)
    route_report(land)
    for rt in SEA_ROUTES:
        trail(d, rt, True, land if getattr(R, "LANES_AT_SEA", False) else None)
    for rt in ROUTES:
        trail(d, rt)
    for name, x, y, kind in sorted(PLACES, key=lambda t: t[2]):
        town(over, name, *P(x, y), kind, rng)
    for kind, x, y in sorted(LANDMARKS, key=lambda t: t[2]):
        landmark(over, kind, *P(x, y), rng)
    # a great snowy peak over its range (Johto's Mt. Silver), as Hisui's Coronet stands over its own
    big = Image.new("RGBA", (W, H))
    db = ImageDraw.Draw(big)
    for at, parts in [] if getattr(R, "PEAK_BEHIND", False) else getattr(R, "BIG_PEAKS", []):
        for dx, dy, sz, *sn in parts:   # (a 4th value, False: a great green mountain - Hisui's Coronet)
            peak(db, P(*at)[0] + dx, P(*at)[1] + dy, sz, sn[0] if sn else True, rng, big)
    over = Image.alpha_composite(over, big)
    img = Image.alpha_composite(img, over)
    # clouds over the places not yet reached and the corners of the sea, as Hisui's map keeps them
    cl = clouds([(x, y if y >= 0 else H + y, w) for x, y, w in R.CLOUDS], rng)
    img = Image.alpha_composite(img, cl)
    lab = Image.new("RGBA", (W, H))
    dl = ImageDraw.Draw(lab)
    for name, x, y, kind, _key in labels() if names else ():
        label(dl, name, x, y, {"city": 46, "town": 42, "land": 52}.get(kind, 34), FONT)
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


def wire(img):
    """Into the game: the picture, and the region's Town Map entry pointed at it with its points moved onto it."""
    import json
    assets = os.path.join(HERE, "..", "..", "assets")
    img.save(os.path.join(assets, R.FILE), quality=92)
    mp = os.path.join(assets, "data", "map_points.json")
    with open(mp, encoding="utf-8") as f:
        data = json.load(f)
    old = data["region_maps"].get(R.KEY) or {}
    new = {"file": R.FILE, "look": "painted", "points": {k: [round(v) for v in P(*xy)] for k, xy in POINTS.items()},
           "labels": labels()}
    if getattr(R, "NAME_SIZE", None):
        new["name_size"] = R.NAME_SIZE
    if getattr(R, "CLEAR", False):
        new["pictures"] = pictures()
    if getattr(R, "ERAS", None):   # (Unova two years ago: the places of that time, shown while you're there)
        new["eras"] = {era: {k: [round(v) for v in P(*xy)] for k, xy in pts.items()} for era, pts in R.ERAS.items()}
    if getattr(R, "SAME", None):   # (a cave's floor: the place it belongs to, where the map shows you)
        new["same"] = R.SAME
    lost = sorted(set(old.get("points") or {}) - set(new["points"]))
    if lost:
        sys.exit(f"POINTS is missing places the old map had: {lost}")
    if old.get("look") != "painted" and old.get("file"):   # (the old picture and its points kept, for code drawn on them:
        new["pixel_file"], new["pixel_points"] = old["file"], old.get("points") or {}   # Hoenn's soaring, the Poketch)
        if old.get("cells"):   # (the game's own grid: dev/builders/painted_routes.py takes routes from it)
            new["pixel_grid"], new["pixel_cells"] = old.get("grid"), old["cells"]
    elif old.get("pixel_file"):
        new["pixel_file"], new["pixel_points"] = old["pixel_file"], old["pixel_points"]
        for k in ("pixel_grid", "pixel_cells"):
            if k in old:
                new[k] = old[k]
    data["region_maps"][R.KEY] = new
    view = data.get("sub_views", {}).get(R.KEY)
    if view is not None:   # (a part of another region - Sevii: every place drawn here opens this map, not its region's)
        view += [k for k in list(POINTS) + getattr(R, "VIEW_KEYS", []) if k not in view]
    with open(mp, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(data, indent=1, ensure_ascii=False))
    if ROUTE_AT:
        print("roamers.MAP_AT:", {f"{R.ROUTE_PREFIX}{k}": tuple(round(v) for v in P(*xy)) for k, xy in ROUTE_AT.items()})


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    use(args.pop(0))
    art = Image.open(args[0])
    if "--masks" in sys.argv:   # (how rules() reads the artwork: sea blue, land green, highland brown, snow white)
        land, hill, snow = masks(art)
        m = np.zeros((H, W, 3), np.uint8) + np.array((60, 120, 200), np.uint8)
        m[land] = (110, 170, 90)
        m[hill] = (150, 110, 70)
        m[snow] = (240, 240, 240)
        out = args[1] if len(args) > 1 else R.KEY.lower() + "_masks.png"
        Image.fromarray(m).save(out)
        print(out)
        sys.exit()
    img = paint(art, names="--wire" not in sys.argv)
    if "--wire" in sys.argv:
        wire(img)
    else:
        out = args[1] if len(args) > 1 else R.KEY.lower() + "_painted.png"
        img.save(out)
        print(out)
