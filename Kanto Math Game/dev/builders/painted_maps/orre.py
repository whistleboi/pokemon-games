"""Orre, painted in Hisui's style, its desert too. Its land, and each place and what stands there, are Pokemon XD's own world map: a 3D
model on the disc (worldmap.fsys, w_map), seen from above by kanto_handoff/orre_rom_tools/orre_world_map.py, which writes the tracing
picture, every place's spot in it and a sheet of the 18 landmarks. Its roads follow the map Colosseum and XD print (world_map.fsys,
menu_039). The areas only the fan game Pokemon Orre has sit where its Town Map puts them.
    python dev/builders/painted_map.py orre "<sources>/maps/orre_1024.png" [out.png | --wire]
"""
import math

import numpy as np

KEY = "ORRE"
FILE = "graphics/region_maps/orre_painted.jpg"
ART = (1024, 668)
ROUTE_PREFIX = "ORRE_ROUTE_"
ML = MR = MT = MB = 0
MIN_BLOB = 60
KEEP = [(580, 432), (795, 610)]

PLACES = [("Phenac City", 790, 556, "town"), ("Pyrite Town", 484, 562, "town"), ("Agate Village", 512, 256, "town"), ("Gateon Port", 236, 262, "town")]
SPOTS = [("Outskirt Stand", 912, 556), ("Realgam Tower", 676, 531), ("Mt. Battle", 720, 200), ("Orre Colosseum", 404, 465), ("Snagem Hideout", 940, 368),
         ("Pok\u00e9mon HQ Lab", 294, 94), ("Kaminko's House", 372, 312), ("Cipher Lab", 660, 412), ("Key Lair", 872, 262), ("S.S. Libra", 822, 442),
         ("Rock Spot", 926, 462), ("Oasis Spot", 545, 440), ("Cave Spot", 700, 306), ("Safari Zone", 392, 62), ("Battle Frontier", 962, 132),
         ("Shopping Mall", 640, 612), ("Citadark Isle", 120, 560, "XD_CITADARK_ISLE")]
POINTS = {
    "PHENAC_CITY": (790, 556), "PYRITE_TOWN": (484, 562), "AGATE_VILLAGE": (512, 256), "GATEON_PORT": (236, 262), "REALGAM_TOWER": (676, 528),
    "OUTSKIRT_STAND": (912, 552), "MT_BATTLE": (712, 200), "ORRE_COLOSSEUM": (404, 460), "SNAGEM_HIDEOUT": (940, 362), "POKEMON_HQ_LAB": (294, 88),
    "KAMINKO_HOUSE": (372, 306), "XD_CIPHER_LAB": (660, 406), "XD_CIPHER_KEY_LAIR": (872, 256), "SS_LIBRA": (822, 436), "ORRE_POKE_SPOTS": (926, 458),
    "OASIS_POKE_SPOT": (545, 436), "CAVE_POKE_SPOT": (700, 302), "XD_CITADARK_ISLE": (120, 554),
    # what each town and place leads to, by it
    "PYRITE_BUILDING": (460, 545), "PYRITE_CAVE": (458, 580), "THE_UNDER": (484, 590), "UNDER_COLOSSEUM": (508, 602), "XD_ONBS": (520, 578),
    "DEEP_COLOSSEUM": (474, 618), "CONSTRUCTION_LOT": (568, 606), "SHADOW_PKMN_LAB": (632, 392), "CIPHER_COMMAND": (706, 512),
    "PRESTIGE_PRECEPT_CENTER": (764, 578), "RELIC_CAVE": (540, 276), "RELIC_FOREST": (482, 222), "MARINE_CAVE": (344, 384),
    "ORRE_DESERT": (610, 500), "ORRE_SHOPPING_MALL": (640, 606), "ORRE_SAFARI_GATE": (404, 100), "ORRE_SAFARI_ZONE": (392, 56),
    "ORRE_BATTLE_FRONTIER": (962, 126)}
# (Orre's Sky Pillar, Birth Island, New Island and Lake of Rage are flown to from Realgam Tower: on none of the maps)
ROUTES = [
    [(912, 552), (868, 568), (790, 556)], [(790, 556), (740, 528), (676, 538)], [(676, 538), (610, 545), (550, 572), (484, 562)],
    [(790, 556), (735, 594), (640, 612), (560, 604), (484, 562)],
    [(484, 562), (452, 508), (404, 470)], [(404, 470), (420, 420), (400, 370), (446, 300), (512, 256)], [(512, 256), (566, 238), (600, 300), (650, 362)],
    [(660, 412), (676, 384), (728, 360)], [(676, 538), (690, 470), (660, 412)], [(912, 552), (956, 500), (926, 462)],
    [(926, 462), (968, 420), (940, 368)], [(940, 368), (930, 310), (872, 262)], [(872, 262), (930, 200), (962, 132)],
    [(446, 300), (372, 312)], [(236, 262), (262, 190), (294, 94)], [(294, 94), (350, 84), (392, 62)], [(790, 556), (806, 498), (822, 442)],
    [(372, 312), (340, 262), (262, 190)]]
SEA_ROUTES = []
HILLS = [(590, 40, 170, 110), (850, 50, 190, 120)]   # (the foothills behind it)
RIVERS = [[(423, -4), (421, 50), (445, 95), (462, 104), (449, 140)], [(478, 146), (528, 184), (548, 240), (556, 300), (574, 350), (579, 420)]]
SEAS = [[(100, 668), (0, 668), (0, 300), (100, 400)]]
LANDS = [[(208 + 34, 262 + 30), (204, 284), (196, 258), (212, 236), (246, 232), (274, 244), (282, 268), (268, 290)],   # (Gateon's quay)
         [(70, 566), (80, 540), (106, 524), (140, 526), (168, 544), (172, 570), (148, 590), (96, 590)]]   # (Citadark Isle, brought in from the open sea)
CLOUDS = [(40, 40, 240), (130, -40, 280), (1880, 40, 200), (1870, -50, 240), (1080, 1246, 220), (1130, 0, 260), (330, 380, 0)][:6]
TOWN_STYLE = {"Phenac City": "block"}
SHIFT = {}
EXTRA_LABELS = []
BIG_PEAKS = []
ROUTE_AT = {}
LANDMARKS = [
    ("mt_battle", 742, 140), ("train", 916, 548), ("dome", 826, 552), ("glass_dome", 522, 558), ("relic", 548, 250), ("gateon", 272, 280),
    ("realgam", 676, 530), ("colosseum", 404, 466), ("snagem", 940, 368), ("hq_lab", 294, 96), ("kaminko", 372, 312), ("lab", 660, 412), ("key_lair", 872, 262),
    ("libra", 822, 442), ("spot_rock", 926, 462), ("spot_oasis", 545, 440), ("spot_cave", 700, 306), ("safari", 392, 64), ("tower", 962, 134), ("mall", 640, 612),
    ("citadark", 120, 566), ("whirl", 62, 590), ("whirl", 176, 610), ("ridge", 452, 530), ("ridge", 586, 636), ("ridge", 846, 400), ("ridge", 992, 500),
    ("ridge", 985, 330), ("dune", 600, 470), ("dune", 740, 470), ("dune", 560, 520), ("dune", 880, 612), ("dune", 700, 640), ("dune", 450, 640),
    ("dune", 960, 600), ("dune", 920, 60), ("dune", 960, 250), ("dune", 735, 430), ("dune", 870, 500)]


def rules(a, r, g, b, xx, yy):
    """The tracing picture's flat colours: blues are sea, river and lake. (Mt. Battle is drawn whole: no painted ranges.)"""
    return b > g, np.zeros_like(r, bool), np.zeros_like(r, bool)


def ground(r, g, b):
    """Desert, forest and bare rock, by the same colours."""
    return r > 200, (g < 125) & (r < 90) & (b < 90), (r > 120) & (r < 180) & (g > b + 20)


# ---- the 18 places' own buildings, sketched from their models (sources/maps/orre_landmarks.png) ----
INK = (84, 60, 40)
WHITE, SHADE, STONE, DARK = (230, 226, 214), (184, 178, 168), (212, 190, 152), (92, 74, 64)


def mark(w, h, scale=1.0):
    """A sketch on a tile w x h, its foot at (x, y): fn(pen), pen.fill / line / oval in the tile's own units."""
    def deco(fn):
        def go(pm, layer, x, y, rng):
            def on_tile(td, T_, Z):
                class Pen:
                    def T(self, p):
                        return T_(p[0] * scale, p[1] * scale)

                    def fill(self, pts, col, ink=True):
                        q = [self.T(p) for p in pts]
                        td.polygon(q, fill=tuple(col) + (255,))
                        if ink:
                            pm.sketch(td, q, rng, Z + 1, INK + (240,), closed=True, jit=Z * .4)

                    # (a thin line is a paler one: on a tile a see-through pen would cut a hole)
                    def line(self, pts, col=INK, a=210, w=1):
                        pts, col = [self.T(p) for p in pts], tuple(int(v + (q - v) * (1 - a / 255) * .8) for v, q in zip(col, (196, 170, 130))) + (255,)
                        for _ in range(2):
                            td.line([(x + rng.uniform(-.3, .3) * Z, y + rng.uniform(-.3, .3) * Z) for x, y in pts], fill=col, width=Z * w, joint="curve")

                    def oval(self, cx, cy, rx, ry, col, ink=True, a0=0, a1=360):
                        self.fill([(cx + math.cos(math.radians(t)) * rx, cy + math.sin(math.radians(t)) * ry) for t in np.linspace(a0, a1, 26)], col, ink)
                fn(Pen())
            pm.tile_draw(layer, x, y, w * scale, h * scale, on_tile, rng)
        return go
    return deco


def mountain(pm, layer, x, top, rng, half=300, high=420):
    """Mt. Battle's body, the one great mountain of Orre: bare rock washed in light from the west, its furrows running down from the crater's
    rim, its foot fading into the sand. Its top middle is at (x, top)."""
    from PIL import Image, ImageDraw, ImageFilter
    w, h = 2 * half + 40, high + 60
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    t = (yy - 20) / high                      # (0 at the rim, 1 at the foot)
    tc = np.clip(t, 0, 1.12)
    n1, n2, n3 = pm.noise(51, 46), pm.noise(52, 120), pm.noise(53, 12, 2)
    at = lambda n, a, b: n[np.clip(b, 0, pm.H - 1).astype(int), np.clip(a, 0, pm.W - 1).astype(int)]
    wide = 44 + (half - 44) * (.30 * tc + .70 * tc ** 2.1)
    side = xx - w / 2
    u = side / wide
    edge = 1 + (at(n1, 300 + 200 * np.sign(side), tc * 520 + 60) - .5) * .34 * np.clip(tc * 3, 0, 1)   # (a rugged outline)
    foot = 1.0 + (at(n2, xx * 1.6, xx * 0 + 40) - .5) * .16 - .10 * np.clip(np.abs(u) - .35, 0, 1) ** 1.5
    rim = (at(n1, xx * 3, xx * 0 + 90) - .5) * .05
    body = (np.abs(u) < edge) & (t > rim) & (t < foot)
    fold = u + (at(n2, xx * 1.2 + 200, yy + 300) - .5) * .5    # (furrows: noise stretched down the slope, wandering)
    def relief(f):
        return at(n1, 960 + f * 520, 200 + tc * 210) * .65 + at(n1, 700 + f * 1100, 500 + tc * 330) * .35
    r0 = relief(fold)
    light = np.clip((relief(fold + .035) - relief(fold - .035)) * 5.5, -1, 1)
    big = np.clip((u + .05 + (at(n2, yy * 1.5, xx) - .5) * .6) * 2.2, -1, 1)     # (the whole mountain's own dark east side)
    lit, mid, dark = np.array((236, 214, 170.)), np.array((190, 162, 122.)), np.array((112, 88, 74.))
    v = np.clip(light * .62 - big * .42, -1, 1)[..., None]
    col = np.where(v > 0, mid + (lit - mid) * v, mid + (dark - mid) * -v)
    col = col * (.93 + .14 * at(n3, xx, yy))[..., None]
    crease = np.clip((.40 - r0) * 9, 0, 1) * np.clip(tc * 5, 0, 1)               # (ink in the deepest furrows)
    col = col * (1 - crease[..., None] * .5) + np.array(INK) * crease[..., None] * .5
    bowl = ((side - 2) / 37) ** 2 + ((yy - 24) / 11) ** 2 < 1
    col = np.where(bowl[..., None], np.array((92, 72, 64)), col)
    fade = np.clip((foot - t) / .10, 0, 1)
    m = np.asarray(Image.fromarray((body * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1))) / 255
    line = body & ~(np.asarray(Image.fromarray((body * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(5))) > 0) & (fade > .55)
    col = np.where(line[..., None], np.array(INK), col)
    tile = Image.fromarray(np.dstack([np.clip(col, 0, 255), m * fade * 255]).astype(np.uint8), "RGBA")
    layer.alpha_composite(tile, (int(x - w / 2), int(top - 20)))


@mark(400, 300)
def decks(p):
    """Mt. Battle's three battle decks, the walks between them and the ways up."""
    p.line([(-176, 0), (-150, -40), (-168, -72), (-128, -104), (-150, -140), (-116, -186)], (244, 224, 178), 255, 3)
    p.line([(-26, -4), (4, -58), (-36, -120), (-104, -176)], (244, 224, 178), 255, 3)
    for a, b in (((-112, -196), (-58, -236)), ((-58, -236), (-14, -196))):
        p.line([a, b], (208, 146, 62), 255, 4); p.line([(a[0], a[1] + 4), (b[0], b[1] + 4)], INK, 200)
    for x, y in ((-58, -240), (-116, -196), (-10, -194)):
        p.fill([(x - 12, y), (x - 9, y + 16), (x + 9, y + 16), (x + 12, y)], (176, 116, 54)); p.oval(x, y, 18, 8, (238, 190, 92)); p.oval(x, y, 9, 4, (250, 226, 160), False)


@mark(76, 60, 1.05)
def train(p):
    """The Outskirt Stand: an old copper locomotive for a diner."""
    p.fill([(-30, -6), (18, -6), (18, -24), (-30, -24)], (196, 112, 72))
    p.fill([(-34, -6), (-14, -6), (-14, -36), (-34, -36)], (214, 128, 82)); p.fill([(-37, -36), (-11, -36), (-14, -41), (-34, -41)], (150, 78, 54))
    p.oval(20, -15, 8, 10, (226, 146, 98)); p.oval(20, -15, 3, 4, (120, 62, 46), False)
    for x in (-4, 6): p.fill([(x, -24), (x + 5, -24), (x + 5, -40), (x, -40)], (176, 96, 64))
    p.fill([(-30, -32), (-19, -32), (-19, -23), (-30, -23)], (92, 74, 70)); p.line([(-10, -15), (12, -15)], (120, 62, 46))
    for x in (-26, -14, 0, 12): p.oval(x, -4, 5, 5, (110, 78, 62))


@mark(80, 56, 1.05)
def dome(p):
    """Phenac's stadium: a low white drum under a sea-green roof, a palm beside it."""
    p.fill([(-28, -20), (-24, -2), (-10, 2), (10, 2), (24, -2), (28, -20)], (240, 232, 206)); p.oval(0, -21, 28, 11, (126, 184, 170)); p.oval(0, -24, 11, 5, (246, 240, 222))
    for x in (-16, -4, 8, 18): p.line([(x, -9), (x, -1)], INK, 150)
    p.fill([(-22, -8), (-13, -5), (-20, 6), (-28, 3)], (226, 214, 180))
    p.line([(33, 0), (34, -26)], (150, 106, 70), 255, 3)
    for dx, dy in ((-11, 4), (10, 5), (-9, -7), (9, -7), (0, -11)): p.line([(34, -27), (34 + dx * .6, -30 + dy * .5), (34 + dx, -27 + dy)], (84, 128, 70), 255, 3)


@mark(76, 72)
def glass_dome(p):
    """Pyrite's colosseum: a patched steel globe over the mine's lift tower."""
    p.oval(8, -34, 26, 26, (172, 186, 190)); p.fill([(8 + math.cos(t) * 26, -34 + math.sin(t) * 26) for t in np.linspace(-.6, 1.7, 14)] + [(14, -30)], (128, 142, 150), False)
    for k in (-.6, -.2, .2, .6): p.line([(8 + math.cos(t) * 26 * math.cos(math.asin(k)), -34 + 26 * k + math.sin(t) * 3) for t in np.linspace(0, math.pi, 8)], INK, 130)
    for k in (-.62, -.2, .22, .64): p.line([(8 + math.sin(t) * 26 * k * 1.2, -34 - math.cos(t) * 26) for t in np.linspace(.35, 2.8, 8)], INK, 130)
    p.fill([(-30, 0), (-10, 0), (-13, -34), (-27, -34)], (124, 96, 78)); p.fill([(-33, -34), (-7, -34), (-10, -43), (-30, -43)], (86, 92, 104))
    p.line([(-29, -2), (-13, -32)]); p.line([(-11, -2), (-27, -32)])
    p.line([(8 - 26, -34), (8 - 20, -52), (8, -60), (28, -52), (34, -34), (28, -15), (8, -8), (-6, -12)], INK, 240, 2)


@mark(60, 72)
def relic(p):
    """Agate's Relic Stone: an old white trunk on its mossy root."""
    p.oval(0, -10, 24, 10, (104, 142, 74)); p.fill([(-20, -8), (-10, 2), (0, -2), (11, 3), (21, -8), (10, -14), (-10, -14)], (124, 94, 66))
    p.fill([(-15, -12), (-8, -26), (-10, -44), (-3, -40), (1, -66), (6, -42), (12, -48), (8, -24), (15, -11), (4, -14)], (232, 222, 196))
    for a in ([(-6, -16), (-3, -38)], [(1, -16), (2, -54)], [(7, -16), (5, -34)]): p.line(a, INK, 140)


@mark(46, 84)
def gateon(p):
    """Gateon's lighthouse: white, wide-headed, on its square foot."""
    p.fill([(-17, 0), (17, 0), (17, -15), (-17, -15)], (232, 222, 200)); p.oval(0, -16, 12, 4, (150, 176, 196))
    p.fill([(-9, -17), (9, -17), (7, -54), (-7, -54)], WHITE); p.fill([(2, -17), (9, -17), (7, -54), (2, -54)], SHADE, False)
    p.fill([(-14, -54), (14, -54), (12, -62), (-12, -62)], (222, 214, 196)); p.fill([(-8, -62), (8, -62), (8, -71), (-8, -71)], (246, 214, 120)); p.oval(0, -73, 12, 4, (168, 184, 196))
    p.line([(-3, -22), (-3, -48)], INK, 110)


@mark(84, 128, 1.05)
def realgam(p):
    """Realgam Tower: a white city in the air on one slim stem, its great spire between two lesser ones."""
    p.fill([(-3, 0), (3, 0), (6, -40), (-6, -40)], SHADE); p.line([(-15, 0), (-2, -30)]); p.line([(15, 0), (2, -30)]); p.oval(0, -2, 10, 4, WHITE)
    p.fill([(-24, -50), (-10, -38), (10, -38), (24, -50), (16, -56), (-16, -56)], (200, 208, 214))
    for x, t in ((-30, -88), (30, -88)):
        p.fill([(x - 7, -42), (x + 7, -42), (x + 8, -53), (x - 8, -53)], WHITE); p.fill([(x - 3, -53), (x + 3, -53), (x + 1.5, t), (x - 1.5, t)], (216, 216, 212)); p.line([(x, t), (x, t - 9)], INK, 230)
    p.fill([(-16, -54), (16, -54), (12, -72), (-12, -72)], WHITE); p.fill([(4, -54), (16, -54), (12, -72), (4, -72)], (170, 184, 196), False)
    p.fill([(-7, -72), (7, -72), (3.5, -108), (-3.5, -108)], WHITE); p.line([(0, -108), (0, -122)], INK, 240, 2)
    for y in (-58, -64, -78, -86, -94): p.line([(-5, y), (5, y)], (96, 118, 140), 190)


@mark(90, 80, 1.05)
def colosseum(p):
    """Orre Colosseum: a stone ring in the grip of a giant rock hand."""
    for q in ([(-34, -14), (-38, -50), (-28, -64), (-20, -44), (-18, -18)], [(-20, -20), (-18, -62), (-6, -72), (1, -50), (-4, -20)], [(-2, -22), (6, -58), (17, -60), (17, -34), (10, -18)]):
        p.fill(q, (196, 166, 122)); p.line([(q[1][0] + 6, q[1][1] + 8), (q[0][0] + 7, q[0][1] - 8)], INK, 120)
    p.fill([(-36, -16), (-30, -2), (-10, 5), (14, 4), (32, -4), (38, -17)], (206, 180, 138)); p.oval(1, -17, 37, 14, (226, 204, 164)); p.oval(1, -15, 25, 9, (196, 168, 126)); p.oval(1, -13, 13, 5, (236, 218, 180))
    p.fill([(-24, -2), (-27, -26), (-20, -32), (-13, -20), (-14, 1)], (182, 150, 108))
    for x in (-4, 8, 20): p.line([(x, -1), (x, 3)], INK, 130)


@mark(80, 74)
def snagem(p):
    """Team Snagem's hideout: a blockhouse in the hollow of a great rock."""
    p.fill([(-34, 0), (-36, -34), (-24, -58), (-4, -68), (16, -62), (32, -42), (35, -4)], (190, 156, 108)); p.fill([(16, -62), (32, -42), (35, -4), (20, -2), (22, -34)], (154, 122, 86), False)
    p.oval(0, -20, 22, 24, (122, 94, 72), False)
    p.fill([(-19, 0), (19, 0), (19, -20), (-19, -20)], (216, 206, 190)); p.fill([(-11, -20), (11, -20), (8, -35), (-8, -35)], (150, 142, 136)); p.fill([(-5, 0), (5, 0), (5, -12), (-5, -12)], DARK)
    for x in (-13, 13): p.fill([(x - 3, -9), (x + 3, -9), (x + 3, -14), (x - 3, -14)], (120, 150, 166))
    p.line([(-25, -46), (-29, -14)], INK, 120); p.line([(26, -40), (29, -10)], INK, 120)


@mark(88, 54, 1.05)
def hq_lab(p):
    """The Pokemon HQ Lab: a long white hall and a round one banded blue."""
    p.fill([(-36, 0), (6, 0), (6, -17), (-36, -17)], WHITE); p.fill([(-36, -17), (6, -17), (14, -27), (-26, -27)], (204, 208, 208))
    for x in (-30, -20, -10): p.fill([(x, -5), (x + 6, -5), (x + 6, -11), (x, -11)], (96, 116, 158))
    p.fill([(2, -24), (4, 1), (18, 4), (32, 1), (34, -24)], WHITE); p.fill([(3, -8), (4, -2), (18, 1), (32, -2), (33, -8), (18, -4)], (86, 106, 156)); p.fill([(2, -20), (3, -14), (18, -11), (33, -14), (34, -20), (18, -16)], (86, 106, 156))
    p.oval(18, -26, 16, 7, (214, 216, 214)); p.oval(18, -27, 8, 3.5, (150, 176, 196))


@mark(92, 66)
def kaminko(p):
    """Dr. Kaminko's house: crooked and grey behind its wall, dead trees round it."""
    for b in ([(-26, -6), (-32, -28), (-42, -36)], [(-31, -26), (-24, -40)], [(-29, -20), (-42, -22)], [(28, -6), (34, -26), (42, -30)], [(33, -22), (28, -36)]): p.line(b, (112, 84, 66), 255, 2)
    p.fill([(-16, -4), (12, -4), (12, -24), (-16, -24)], (168, 160, 158)); p.fill([(-20, -23), (-4, -46), (4, -44), (16, -23)], (96, 88, 100)); p.fill([(8, -24), (20, -24), (20, -42), (8, -42)], (150, 142, 144)); p.fill([(5, -41), (14, -58), (23, -41)], (84, 78, 92))
    for x, y in ((-11, -15), (3, -15), (12, -35)): p.fill([(x, y), (x + 5, y), (x + 5, y - 6), (x, y - 6)], (240, 200, 96))
    p.fill([(-6, -4), (0, -4), (0, -13), (-6, -13)], DARK); p.fill([(-32, 2), (32, 2), (32, -6), (-32, -6)], (140, 130, 124)); p.fill([(-7, 2), (3, 2), (3, -6), (-7, -6)], DARK)


@mark(92, 48, 1.05)
def lab(p):
    """Cipher's lab: a long white barrel-roofed hall in the sand."""
    p.fill([(-38, 0), (28, 0), (28, -13), (-38, -13)], WHITE); p.fill([(28, 0), (38, -7), (38, -19), (28, -13)], SHADE); p.fill([(-38, -13), (-34, -25), (-26, -29), (36, -29), (38, -19), (28, -13)], (238, 234, 224))
    for x in np.linspace(-28, 22, 6): p.line([(x, -13), (x + 3, -24), (x + 9, -29)], INK, 140)
    p.fill([(-10, 0), (2, 0), (2, -10), (-10, -10)], (110, 90, 84))
    for x in (-32, -22, 8, 18): p.fill([(x, -4), (x + 6, -4), (x + 6, -9), (x, -9)], (176, 108, 96))


@mark(80, 60, 1.05)
def key_lair(p):
    """Cipher's key lair: a stepped pyramid of dark blue stone."""
    for k, (hw, y0, y1) in enumerate(((34, 0, -13), (25, -13, -25), (16, -25, -36), (8, -36, -45))):
        p.fill([(-hw, y0), (hw * .35, y0 + 5 - k), (hw * .35, y1 + 5 - k), (-hw * .9, y1)], (136, 156, 162)); p.fill([(hw * .35, y0 + 5 - k), (hw, y0 - 3), (hw * .9, y1 - 3), (hw * .35, y1 + 5 - k)], (96, 114, 124))
        p.fill([(-hw * .9, y1), (hw * .35, y1 + 5 - k), (hw * .9, y1 - 3), (-hw * .2, y1 - 6)], (164, 180, 182))
    p.fill([(-12, 2), (-3, 3), (-3, -8), (-12, -9)], (64, 62, 72))


@mark(100, 62)
def libra(p):
    """The S.S. Libra: a liner broken in two, stranded in the desert."""
    p.fill([(-40, -12), (-32, 0), (12, 3), (18, -20), (-28, -19)], (160, 62, 56)); p.fill([(-40, -12), (-34, -3), (13, -1), (15, -8), (-36, -9)], (72, 62, 68), False); p.fill([(-28, -19), (18, -20), (12, -25), (-18, -24)], (228, 206, 160))
    p.fill([(-14, -23), (8, -24), (6, -35), (-10, -34)], WHITE); p.fill([(-6, -35), (2, -35), (1, -46), (-5, -46)], (170, 66, 58))
    for x in (-10, -4, 2): p.fill([(x, -26), (x + 3, -26), (x + 3, -30), (x, -30)], (96, 130, 156))
    p.fill([(24, 2), (42, -2), (40, -30), (30, -22)], (160, 62, 56)); p.fill([(24, 2), (30, -22), (22, -14)], (228, 206, 160)); p.line([(-44, 3), (-20, 6), (16, 6), (46, 2)], (190, 156, 106), 255, 3)


def spot(col, inner):
    def fn(p):
        p.fill([(-22, -11), (-19, 1), (0, 6), (19, 1), (22, -11)], tuple(int(c * .86) for c in col)); p.oval(0, -12, 22, 8.5, col); p.oval(0, -12, 15, 5.5, inner)
        for t in (-14, -5, 5, 14): p.line([(t, -2), (t, 3)], INK, 120)
    return mark(56, 34, 1.05)(fn)


@mark(80, 58)
def safari(p):
    """The Safari Zone's gate, between its woods."""
    p.fill([(-24, 0), (-16, 0), (-16, -30), (-24, -30)], (160, 114, 74)); p.fill([(16, 0), (24, 0), (24, -30), (16, -30)], (160, 114, 74)); p.fill([(-31, -28), (31, -28), (25, -42), (-25, -42)], (112, 148, 78)); p.oval(0, -35, 5, 5, (236, 214, 150))
    for x in (-10, 0, 10): p.line([(x, 0), (x, -14)], (128, 92, 62), 230, 2)
    p.line([(-16, -10), (16, -10)], (128, 92, 62), 230, 2)


@mark(64, 90)
def tower(p):
    """The Battle Frontier's tower."""
    p.fill([(-24, 0), (24, 0), (24, -16), (-24, -16)], (212, 186, 144)); p.fill([(-13, -16), (13, -16), (10, -62), (-10, -62)], (226, 206, 168)); p.fill([(3, -16), (13, -16), (10, -62), (3, -62)], (180, 152, 118), False)
    p.oval(0, -64, 15, 6, (190, 84, 66)); p.fill([(-7, -67), (7, -67), (0, -82)], (232, 184, 84))
    for y in (-26, -36, -46, -56): p.line([(-7, y), (7, y)], (112, 88, 72), 190)
    p.fill([(-5, 0), (5, 0), (5, -11), (-5, -11)], DARK)


@mark(80, 50)
def mall(p):
    """Realgam's shopping mall."""
    p.fill([(-32, 0), (32, 0), (32, -24), (-32, -24)], (232, 216, 184)); p.fill([(-36, -24), (36, -24), (30, -34), (-30, -34)], (198, 104, 78))
    for k in range(-3, 3): p.fill([(k * 9 + 1, -10), (k * 9 + 9, -10), (k * 9 + 9, -18), (k * 9 + 1, -18)], (124, 160, 178))
    p.fill([(-7, 0), (7, 0), (7, -9), (-7, -9)], DARK)


@mark(124, 100, .84)
def citadark(p):
    """Citadark Isle: Cipher's fortress on a volcano in the open sea."""
    p.fill([(-54, 0), (-38, -18), (-22, -46), (-8, -62), (8, -60), (24, -40), (40, -16), (56, 0)], (138, 112, 96)); p.fill([(8, -60), (24, -40), (40, -16), (56, 0), (14, 0)], (106, 82, 74), False); p.fill([(-8, -62), (8, -60), (2, -54)], (208, 92, 60))
    for a in ([(-14, -50), (-26, -14)], [(4, -48), (2, -14)], [(18, -42), (28, -10)]): p.line(a, INK, 150)
    p.fill([(-22, -8), (14, -8), (14, -28), (-22, -28)], (98, 94, 110))
    for x, t in ((-20, -52), (-6, -66), (8, -48)): p.fill([(x - 4, -26), (x + 4, -26), (x + 3, t), (x - 3, t)], (120, 116, 132)); p.fill([(x - 5, t), (x + 5, t), (x, t - 10)], (74, 66, 86))
    for x in (-15, -5, 5): p.fill([(x, -14), (x + 3, -14), (x + 3, -20), (x, -20)], (238, 186, 90))


@mark(124, 52)
def ridge(p):
    """A run of desert cliffs."""
    top = [(-54, -14), (-42, -30), (-24, -28), (-14, -38), (4, -35), (16, -26), (32, -31), (46, -20), (56, -8)]
    p.fill(top + [(50, 0), (28, 4), (6, -4), (-16, 5), (-40, 0)], (178, 142, 98)); p.fill(top + [(44, -14), (30, -22), (16, -18), (4, -26), (-14, -29), (-24, -20), (-42, -21)], (222, 192, 138), False)
    for x in np.linspace(-44, 46, 12): p.line([(x, -17 - 4 * math.sin(x)), (x - 2, -4)], INK, 130)
    p.line(top, INK, 235, 2)


@mark(100, 26)
def dune(p):
    """Wind lines in the sand."""
    for x, y, w in ((-10, -12, 30), (14, -5, 26)): p.line([(x - w, y), (x - w * .4, y - 5), (x + w * .1, y - 6), (x + w, y + 1)], (172, 134, 86), 190, 2)


MARKS = {"mt_battle": lambda pm, layer, x, y, rng: (mountain(pm, layer, x, y, rng), decks(pm, layer, x, y + 412, rng)), "train": train, "dome": dome, "glass_dome": glass_dome, "relic": relic, "gateon": gateon,
         "realgam": realgam, "colosseum": colosseum, "snagem": snagem, "hq_lab": hq_lab, "kaminko": kaminko, "lab": lab, "key_lair": key_lair, "libra": libra,
         "spot_rock": spot((214, 188, 150), (196, 168, 128)), "spot_oasis": spot((222, 204, 162), (92, 164, 166)), "spot_cave": spot((190, 188, 200), (158, 156, 172)),
         "safari": safari, "tower": tower, "mall": mall, "citadark": citadark, "ridge": ridge, "dune": dune}
