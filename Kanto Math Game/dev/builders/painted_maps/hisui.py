"""Hisui, painted with the same hand as every other region (Jordan 12-21: "make a new hisui ... remake it exactly how it is, just
with your builder"). The tracing picture is Legends: Arceus's own map of all Hisui (assets/graphics/region_maps/hisui/hisui.jpg),
shrunk to 1024 wide; the painting comes out at its size (1920 x 1080) with no margin, so every place, each land's outline
(hisui/lands.png) and the game's clouds over the lands not yet open (hisui/cover*.png) stay where they were. Only what that map
shows is drawn: Jubilife Village, Mt. Coronet under its cloud, the three lakes, the marsh, Firespit Island; no names (the game
writes the lands' own).
    python dev/builders/painted_maps/hisui.py <out_1024.png>          (the tracing picture)
    python dev/builders/painted_map.py hisui <hisui_1024.png> [out.png | --wire]
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from painted_maps.orre import mark, INK, WHITE, SHADE, STONE, DARK

KEY = "HISUI"
FILE = "graphics/region_maps/hisui_painted.jpg"
ART = (1024, 576)
ROUTE_PREFIX = "HISUI_"
ML = MT = MR = MB = 0
F = 1024 / 1920   # (the game's map -> the tracing picture)


def S(x, y):
    """A pixel of the game's own map (1920 x 1080) -> the tracing picture."""
    return round(x * F, 1), round(y * F, 1)


# the game's clouds: over the sea they're sea underneath; the south-west one hides the tip of the Fieldlands
CLOUD_BOXES = [(1120, 15, 1560, 195), (95, 305, 450, 405), (1625, 180, 1785, 255), (1500, 830, 1840, 955), (0, 795, 465, 1010)]
SEAS = [[S(x, y) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))] for x0, y0, x1, y1 in CLOUD_BOXES]
def _channel(pts, w):
    """A channel of the game's map (its pixels) as sea: a quad for each stretch, w wide."""
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        dx, dy = x1 - x0, y1 - y0
        n = math.hypot(dx, dy) or 1
        ox, oy = -dy / n * w / 2, dx / n * w / 2
        out.append([S(x0 + ox - dx / n * 6, y0 + oy - dy / n * 6), S(x1 + ox + dx / n * 6, y1 + oy + dy / n * 6),
                    S(x1 - ox + dx / n * 6, y1 - oy + dy / n * 6), S(x0 - ox - dx / n * 6, y0 - oy - dy / n * 6)])
    return out


# the channels that part the Fieldlands round Jubilife's rise (too narrow to come through the tracing)
CHANNELS = [(((755, 360), (730, 400), (745, 450), (770, 470), (740, 495), (710, 500)), 22),
            (((710, 500), (680, 502), (610, 515), (550, 525), (495, 520)), 26),
            (((710, 500), (695, 560), (720, 620), (708, 662), (704, 700), (712, 780), (730, 820), (742, 905)), 24),
            (((714, 664), (790, 660), (860, 680), (897, 716), (882, 760), (850, 782), (780, 787), (724, 792)), 22)]
SEAS += [q for pts, w in CHANNELS for q in _channel(pts, w)]
LAKES = ((528, 765, 120, 62), (1360, 590, 130, 66), (706, 86, 120, 56), (1290, 692, 62, 28), (1338, 688, 62, 26), (1292, 752, 64, 26),
         (1356, 714, 40, 22), (1412, 724, 30, 18))   # (Verity, Valor, Acuity, the marsh's pools: the game's pixels, x, y, width, height)
SEAS += [[S(x + math.cos(t) * w / 2, y + math.sin(t) * h / 2) for t in np.linspace(0, 2 * math.pi, 24, False)] for x, y, w, h in LAKES]
SNOWS = [(*S(x, y), w * F, h * F) for x, y, w, h in ((720, 150, 290, 250), (880, 240, 330, 190), (1000, 280, 150, 90), (640, 220, 120, 150))]   # (the Icelands)
LANDS = [[S(x, y) for x, y in ((150, 828), (300, 842), (420, 880), (462, 960), (452, 1010), (430, 1080), (250, 1080), (226, 1000), (140, 900))]]
MIN_BLOB = 60
KEEP = [S(*p) for p in ((680, 820), (1712, 410), (1745, 420), (1600, 300),   # (the islet by the Fieldlands, the Coastlands' rocks, Firespit)
                        (530, 765), (1360, 590), (705, 85), (1290, 692), (1336, 688), (1292, 752), (1352, 712))]   # (Verity, Valor, Acuity, the marsh's pools)
PEAK_SCALE = .6        # (Hisui's many smaller hills)
ROCK_ON_DESERT = True   # (bare rock only in the Mirelands)
SEED = 7
FORESTS = [(*S(x, y), w * F, h * F) for x, y, w, h in (
    (640, 470, 150, 90), (420, 700, 160, 90), (600, 720, 120, 80), (760, 600, 120, 80), (900, 760, 220, 120), (1050, 880, 200, 140),
    (1120, 700, 160, 120), (1250, 450, 150, 90), (1500, 420, 140, 90), (1580, 560, 140, 90), (1000, 420, 120, 80), (860, 1000, 200, 90))]


def rules(a, r, g, b, xx, yy):
    """Legends: Arceus's colours: a teal sea, olive land, darker green slopes, the Icelands' pale snow."""
    sea = (b > r + 18) & (g > r + 18)
    out = np.zeros_like(r, bool)
    for x0, y0, x1, y1 in CLOUD_BOXES:
        out |= (xx >= x0 * F) & (xx <= x1 * F) & (yy >= y0 * F) & (yy <= y1 * F)
    snow = np.zeros_like(r, bool)   # (the Icelands: SNOWS)
    hill = ~sea & ~out & ~((xx < 470 * F) & (yy > 940 * F)) & (((r < 176) & (g < 182)) | ((r > g + 22) & (g > b + 28) & (r < 205)))
    return sea, hill, snow


def ground(r, g, b):
    """The Crimson Mirelands' brown country; no forest or rock from the colours (the woods come from FORESTS)."""
    xx = np.arange(r.shape[1])[None, :] * np.ones((r.shape[0], 1))
    yy = np.arange(r.shape[0])[:, None] * np.ones((1, r.shape[1]))
    mire = (((xx - 1360 * F) / (230 * F)) ** 2 + ((yy - 640 * F) / (150 * F)) ** 2) < 1
    woods = np.zeros_like(r, bool)   # (the woods: FORESTS, as the game's map has its pines)
    for x, y, w, h in FORESTS:
        woods |= (((xx - x) / (w / 2)) ** 2 + ((yy - y) / (h / 2)) ** 2) < 1
    return mire & (r > g + 18) & (g > b + 30), woods, np.zeros_like(r, bool)


PLACES = []
SPOTS = []
EXTRA_LABELS = []
TOWN_STYLE = {}
SHIFT = {}
ROUTES = []
SEA_ROUTES = []
ROUTE_AT = {}
RIVERS = [[S(x, y) for x, y in pts] for pts in (
    ((738, 398), (716, 430), (712, 468), (690, 500), (672, 520)),                       # (down from the Icelands past the Fieldlands' hills)
    ((1100, 390), (1120, 420), (1150, 450), (1170, 470), (1158, 482)),                   # (the Coronet's east stream)
    ((1165, 575), (1190, 615), (1220, 650), (1260, 690), (1300, 720), (1330, 730), (1370, 750)),   # (the Mirelands' river to the sea)
    ((900, 640), (940, 628), (985, 625)),                                                # (the little stream under the Coronet)
)]
CLOUDS = [(1338, 102, 440), (275, 357, 340), (1700, 214, 150), (1668, 892, 330), (230, 905, 460), (950, 380, 160)]


def _points():
    """Every place of Hisui where the game's map has it (the old entry's points, from Legends: Arceus's own map)."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "assets", "data", "map_points.json")
    with open(path, encoding="utf-8") as f:
        e = json.load(f)["region_maps"][KEY]
    return {k: S(*p) for k, p in (e.get("points") or {}).items()}


POINTS = _points()

# ---- what Legends: Arceus draws on its map, sketched by our hand ----
WOOD, ROOF, TIMBER, CLAY, FENCE = (150, 104, 70), (150, 82, 60), (186, 128, 84), (198, 150, 110), (120, 88, 60)


@mark(150, 190, 1.0)
def jubilife(q):
    """Jubilife Village: the Galaxy Team's three-storey hall on its rise, the houses below it, the fence round the fields."""
    q.fill([(-34, -86), (34, -86), (34, -120), (-34, -120)], CLAY); q.fill([(-38, -119), (0, -146), (38, -119)], ROOF)
    q.fill([(-14, -120), (14, -120), (14, -150), (-14, -150)], CLAY); q.fill([(-18, -149), (0, -164), (18, -149)], ROOF)
    [q.fill([(x - 3, -92), (x + 3, -92), (x + 3, -110), (x - 3, -110)], WOOD) for x in (-24, -12, 12, 24)]; q.fill([(-5, -86), (5, -86), (5, -104), (-5, -104)], DARK)
    q.line([(0, -86), (0, -62)], TIMBER, 255, 4)
    for x, y in ((-22, -52), (20, -52), (-26, -14), (16, -14)):
        q.fill([(x - 13, y), (x + 13, y), (x + 13, y - 12), (x - 13, y - 12)], CLAY); q.fill([(x - 16, y - 11), (x, y - 22), (x + 16, y - 11)], ROOF)
    for y in (-36, 6):
        q.line([(-56, y), (56, y)], FENCE, 255, 2); [q.line([(x, y), (x, y - 6)], FENCE, 255, 2) for x in range(-56, 57, 14)]
    q.line([(-56, -36), (-56, 6)], FENCE, 255, 2); q.line([(56, -36), (56, 6)], FENCE, 255, 2)


@mark(130, 120, 1.0)
def firespit(q):
    """Firespit Island: a red-hot cone alone in the sea, its smoke trailing off."""
    q.fill([(-56, 0), (-22, -62), (-10, -70), (10, -70), (22, -62), (56, 0)], (150, 104, 82)); q.fill([(10, -70), (22, -62), (56, 0), (14, 0)], (122, 82, 64), False)
    q.fill([(-10, -70), (10, -70), (6, -56), (2, -40), (-4, -54)], (220, 96, 52)); q.oval(0, -70, 11, 4, (236, 150, 70))
    q.line([(-12, -40), (-20, -14)], (110, 70, 54), 255, 2); q.line([(14, -46), (24, -16)], (110, 70, 54), 255, 2)


MARKS = {"jubilife": jubilife, "firespit": firespit}
LANDMARKS = [("jubilife", *S(600, 640)), ("firespit", *S(1605, 335))]
BIG_PEAKS = [(S(950, 650), [(0, 0, 250, False), (-110, 40, 140, False), (120, 50, 150, False)])]   # (Mt. Coronet, the Temple of Sinnoh in its cloud)
CAP_NEAR = []

if __name__ == "__main__":
    from PIL import Image
    here = os.path.dirname(os.path.abspath(__file__))
    Image.open(os.path.join(here, "..", "..", "..", "assets", "graphics", "region_maps", "hisui", "hisui.jpg")).convert("RGB").resize(ART, Image.LANCZOS).save(sys.argv[1])
    print(sys.argv[1])
