"""Paldea's people as Gen 5 walking sheets from Scarlet's models (sprites branch 12-12, Jordan: "draw them from existing
base walk sheets ... take clothing/bodyparts from other sprites to match ... make sure the blending is good, outlines").

Each sheet starts from a Black 2 (or our own Gen 5) sheet with a body like the model's, repainted to the model's colours
(kanto_handoff/paldea_rom_tools/svchara.py renders: sources/paldea/models/<who>/views.png), with parts from other
sheets spliced in where the base lacks them, faces drawn by hand, and every outside edge re-outlined in black.

    python dev/builders/paldea_walkers.py              all of them
    python dev/builders/paldea_walkers.py hideko ...   some
Writes assets/graphics/dungeon/characters/paldea/g5_<who>.png.
"""
import os
import sys
sys.path.append(os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")))
from src.core.sprite_paths import char_at   # noqa: E402
from PIL import Image

CHARS = os.path.join("assets", "graphics", "dungeon", "characters")
OUTDIR = os.path.join(CHARS, "paldea")
K = (0, 0, 0, 255)
CLEAR = (0, 0, 0, 0)


def c(r, g, b):
    return (r, g, b, 255)


def sheet(name):
    return Image.open(char_at(CHARS, name + ".png")).convert("RGBA")


class Frame:
    """One 32x48 frame of a sheet, read and written in frame coordinates. r = row (0 down, 1 left, 2 right, 3 up)."""

    def __init__(self, im, r, f):
        self.im, self.r, self.f, self.px = im, r, f, im.load()
        self.ox, self.oy = f * 32, r * 48
        ys = [y for y in range(48) if any(self.get(x, y)[3] for x in range(32))]
        self.top, self.bottom = (min(ys), max(ys)) if ys else (0, 47)
        xs = [x for x in range(32) if any(self.get(x, y)[3] for y in range(48))]
        self.left, self.right = (min(xs), max(xs)) if xs else (0, 31)

    def get(self, x, y):
        return self.px[self.ox + x, self.oy + y] if 0 <= x < 32 and 0 <= y < 48 else CLEAR

    def set(self, x, y, p):
        if 0 <= x < 32 and 0 <= y < 48:
            self.px[self.ox + x, self.oy + y] = p

    def opaque(self, x, y):
        return self.get(x, y)[3] > 0

    def cells(self):
        for y in range(48):
            for x in range(32):
                if self.opaque(x, y):
                    yield x, y, self.get(x, y)


def frames(im):
    for r in range(4):
        for f in range(4):
            yield Frame(im, r, f)


def recolour(fr, mapping, where=lambda x, y, dy: True):
    """Swap colours by an exact map where `where(x, y, dy)` (dy = rows below the frame's top) holds."""
    for x, y, p in list(fr.cells()):
        q = mapping.get(p[:3])
        if q is not None and where(x, y, y - fr.top):
            fr.set(x, y, q if len(q) == 4 else q + (255,))


def reoutline(im):
    """Black on every opaque pixel that touches the clear outside (a spliced part's edge joins the figure's outline)."""
    for fr in frames(im):
        edge = [(x, y) for x, y, p in fr.cells()
                if any(not fr.opaque(x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
        for x, y in edge:
            fr.set(x, y, K)


SKINS = {(255, 213, 189), (213, 156, 115), (238, 189, 156)}   # (Black 2's light skin: an eye has it above and below)


def eyes(fr, skins=SKINS):
    """The eyes: black pixels in the face rows with skin straight above and below (frame coords). The back row has none."""
    if fr.r == 3:
        return []
    out = []
    for y in range(fr.top + 9, fr.top + 18):
        for x in range(1, 31):
            p = fr.get(x, y)
            if p[3] and p[:3] == (0, 0, 0) and fr.get(x, y - 1)[:3] in skins and fr.get(x, y + 1)[:3] in skins \
                    and fr.get(x, y - 1)[3] and fr.get(x, y + 1)[3]:
                out.append((x, y))
    return out


def eye_groups(fr):
    """The eyes' pixels in runs along their row: [[(x, y), ...], ...] left to right."""
    e = sorted(eyes(fr))
    groups = []
    for x, y in e:
        if groups and x - groups[-1][-1][0] <= 1 and y == groups[-1][-1][1]:
            groups[-1].append((x, y))
        else:
            groups.append([(x, y)])
    return groups


RIM, LENS, BRIDGE = c(57, 65, 74), c(238, 240, 246), c(98, 106, 123)


def glasses(fr, rim=RIM, lens=LENS, bridge=BRIDGE):
    """Black 2's glasses (its scientist, b2_c73): white lenses where the eyes were, a slate rim over them and down
    their outer sides, a grey bridge between; from the side one lens, the rim over it and its arm back to the ear."""
    gs = eye_groups(fr)
    if not gs:
        return
    if fr.r == 0 and len(gs) >= 2:
        gs = [gs[0], gs[-1]]
        for g in gs:
            xs = [x for x, _ in g]
            y = g[0][1]
            for x in xs:
                fr.set(x, y, lens)
                fr.set(x, y - 1, rim)
            fr.set(min(xs) - 1, y - 1, rim)
            fr.set(max(xs) + 1, y - 1, rim)
        y = gs[0][0][1]
        fr.set(max(x for x, _ in gs[0]) + 1, y, rim)
        fr.set(min(x for x, _ in gs[1]) - 1, y, rim)
        for x in range(max(x for x, _ in gs[0]) + 2, min(x for x, _ in gs[1]) - 1):
            fr.set(x, y - 1, bridge)
    elif fr.r in (1, 2):
        g = gs[0] if fr.r == 1 else gs[-1]
        xs = [x for x, _ in g]
        y = g[0][1]
        front = min(xs) - 1 if fr.r == 1 else max(xs) + 1
        for x in xs:
            fr.set(x, y, lens)
        for x in range(min(xs) - 1, max(xs) + 2):
            fr.set(x, y - 1, rim)
        fr.set(front, y, rim)
        step = 1 if fr.r == 1 else -1     # (the arm back toward the ear, two pixels)
        back = max(xs) + 1 if fr.r == 1 else min(xs) - 1
        for k in range(1, 3):
            q = fr.get(back + step * (k - 1) + step, y - 1)
            if q[3] and q[:3] in ((255, 213, 189), (213, 156, 115)):
                fr.set(back + step * (k - 1) + step, y - 1, rim)


def patch(fr, dy, x0, text, pal):
    """Paint one row by text from x0, dy rows under the frame's top: each letter a colour of pal ('#' black, '.' skip,
    ' ' clear)."""
    for i, ch in enumerate(text):
        if ch == ".":
            continue
        fr.set(x0 + i, fr.top + dy, K if ch == "#" else CLEAR if ch == " " else pal[ch])


def mirror_side(im):
    """Row 2 (facing right) made the mirror of row 1 (left), as Black 2's own sheets have it."""
    from PIL import ImageOps
    for f in range(4):
        im.paste(ImageOps.mirror(im.crop((f * 32, 48, f * 32 + 32, 96))), (f * 32, 96))


def save(im, who):
    os.makedirs(OUTDIR, exist_ok=True)
    p = os.path.join(OUTDIR, "g5_%s.png" % who)
    im.save(p)
    return p


# ---------------------------------------------------------------------------------------------------------------- people

def hideko():
    """Hideko (Kitakami's grandmother, Scarlet tr1360_grandmother): Black 2's old woman (b2_c29, grey bun already),
    the purple top made the model's beige, the khaki skirt black capri trousers over bare shins and dark sandals,
    round glasses over her eyes."""
    im = sheet("b2_c29")
    TOP = {(106, 57, 98): c(168, 128, 84), (164, 74, 148): c(214, 176, 126)}
    PANTS = {(106, 98, 74): c(38, 36, 44), (148, 139, 98): c(66, 64, 76)}
    FRAME, LENS = c(70, 66, 74), c(206, 222, 230)
    for fr in frames(im):
        recolour(fr, TOP)
        recolour(fr, PANTS, lambda x, y, dy: dy < 25)
        # the feet: the last two rows were brown socks and grey shoes; bare ankles and dark sandals
        recolour(fr, {(65, 41, 24): c(213, 156, 115)}, lambda x, y, dy: y == fr.bottom - 1)
        recolour(fr, {(164, 164, 164): c(60, 40, 40), (131, 131, 131): c(60, 40, 40)}, lambda x, y, dy: y == fr.bottom)
        glasses(fr)
    reoutline(im)
    return im


def yukito():
    """Yukito (Kitakami's grandfather, tr1350_grandfather): Black 2's grey-haired old man (b2_c187), his sunglasses
    taken off for stern eyes under grey brows, a grey goatee under the moustache he has, the white shirt and tie made
    the model's dark green shirt, the trousers brown shorts over bare shins, dark sandals."""
    im = sheet("b2_c187")
    P = {"a": c(131, 131, 131), "b": c(205, 205, 222), "c": c(197, 131, 90), "d": c(123, 74, 49), "e": c(230, 172, 148)}
    SHIRT = {(222, 222, 230): c(98, 140, 86), (172, 172, 189): c(72, 110, 66), (139, 139, 164): c(54, 86, 52),
             (106, 106, 131): c(40, 64, 40), (123, 49, 32): c(72, 110, 66), (98, 32, 16): c(54, 86, 52)}
    SHORTS = {(123, 49, 32): c(116, 86, 60), (98, 32, 16): c(84, 60, 42)}
    for fr in frames(im):
        if fr.r == 2:
            continue
        top = fr.top
        legs = fr.bottom - 4      # (hips row: the trousers' top in Black 2's sheet)
        # shins bare under the shorts (the row above the shoes), the shoes dark sandals
        recolour(fr, {(123, 49, 32): P["e"], (98, 32, 16): P["c"], (172, 172, 189): P["e"], (139, 139, 164): P["c"]},
                 lambda x, y, dy: y == fr.bottom - 2)
        recolour(fr, SHIRT, lambda x, y, dy: dy >= 16 and y < legs)
        recolour(fr, SHORTS, lambda x, y, dy: y >= legs)
        recolour(fr, {(74, 41, 41): c(58, 46, 40)}, lambda x, y, dy: y == fr.bottom - 1)
        if fr.r == 0:
            patch(fr, 10, 12, "aa....aa", P)                 # (grey brows)
            patch(fr, 11, 12, "e#eeee#e", P)
            patch(fr, 12, 11, "ee#eccee#ee", {**P, "c": P["c"]})
            patch(fr, 12, 11, "ee#ecce#ee", P)
            patch(fr, 15, 14, "abba", P)                     # (the goatee under the moustache)
            for x in (12, 19):                               # (Jordan 12-13: the eyes' whites, as Black 2 draws them)
                fr.set(x, top + 11, c(255, 255, 255)); fr.set(x, top + 12, c(255, 255, 255))
        elif fr.r == 1:
            patch(fr, 10, 11, "aa", P)
            patch(fr, 11, 9, "ee#ecc", P)
            patch(fr, 12, 10, "e#ec", P)
            patch(fr, 15, 10, "aba", P)
            fr.set(12, top + 11, c(255, 255, 255)); fr.set(12, top + 12, c(255, 255, 255))
    mirror_side(im)
    reoutline(im)
    return im


# ---- the Ogre Clan's mask (Jordan 12-13: "ogerpon mask for the sprite"): drawn at head size after the Generation 9
# Pack's Teal Mask Ogerpon follower (Graphics/Characters/Followers/OGERPON_8.png; Gen 9 overworlds by Azria,
# DarkusShadow, EduarPokeN, Carmanekko, StarWolff, Caruban) - its teal crown and white star, the pale horns, leaves
# round an orange face with white eye slits and fangs. '.' keeps what is under it (the back shows the wearer's hair).
MASK_PAL = {"w": c(240, 248, 236), "p": c(178, 216, 161), "t": c(9, 164, 156), "u": c(6, 123, 118), "v": c(4, 83, 79),
            "g": c(97, 167, 27), "h": c(74, 139, 39), "o": c(219, 156, 94), "q": c(170, 104, 40), "k": c(40, 46, 36)}
MASK_FRONT = [
    "..#....##....#..",
    ".#p#..#tt#..#p#.",
    ".#wp##tttt##pw#.",
    "..#wpvttttvpw#..",
    ".#g#pvtwwtvp#g#.",
    "#hg#vtwwwwtv#gh#",
    "#ghg#vtwwtv#ghg#",
    "#hghg#vuuv#ghgh#",
    "#ghg##k##k##ghg#",
    "#hg#wwk##kww#gh#",
    ".#hg#oo##oo#gh#.",
    ".#gh#w#oo#w#hg#.",
    "..#hg#o##o#gh#..",
    "...#hg#qq#gh#...",
    "....###..###....",
]
MASK_SIDE = [          # (facing left; mirrored for right)
    ".#..........",
    "#p#..##.....",
    "#wp##tt#....",
    ".#wptttt#...",
    "..#vtwwtt#..",
    ".#vtwwwwtv#.",
    "#ovttwwttvg#",
    "#oovvuuuv#h#",
    "#ww#k#ghghg#",
    "#o#oo#hghgh#",
    "#o####ghghg#",
    "#ow#o#hghg#.",
    ".#oo#ghghg#.",
    "..##hghgh#..",
    "...######...",
]
MASK_BACK = [
    "..#..........#..",
    ".#p#........#p#.",
    ".#pp#......#pp#.",
    "..#p#......#p#..",
    ".#g#........#g#.",
    "#hg#........#gh#",
    "#ghg#......#ghg#",
    "#hgh#kkkkkk#hgh#",
    "#ghg#......#ghg#",
    "#hg#........#gh#",
    ".#hg#......#gh#.",
    ".#gh#......#hg#.",
    "..#hg#....#gh#..",
    "...#h#....#h#...",
    "....#......#....",
]


def stamp(fr, rows, x0, y0, pal):
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch != ".":
                fr.set(x0 + i, y0 + j, K if ch == "#" else pal[ch])


def erase(fr, gone):
    """Take out the pixels gone(x, y, p) says, and mend the edge: a cleared pixel next to what stays coloured becomes
    its outline, and black left with nothing coloured beside it (the old part's own outline) goes too."""
    for x, y, p in list(fr.cells()):
        if gone(x, y, p):
            fr.set(x, y, CLEAR)
    coloured = lambda x, y: fr.opaque(x, y) and fr.get(x, y)[:3] != (0, 0, 0)
    for x, y, p in list(fr.cells()):
        if p[:3] == (0, 0, 0) and not any(coloured(x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            fr.set(x, y, CLEAR)
    add = [(x, y) for y in range(48) for x in range(32) if not fr.opaque(x, y)
           and any(coloured(x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    for x, y in add:
        fr.set(x, y, K)


ACE_HAIR = {(49, 57, 90), (49, 123, 131), (65, 156, 172), (82, 189, 205)}


def ogre(base, body, hair):
    """An Ogre Clan member on Black 2's Ace Trainer (Jordan 12-13): the head under the mask, the rest of the hair
    (the woman's twintails) taken off, `body` the clothes' colour map, `hair` the colour her or his own hair shows
    from behind."""
    im = sheet(base)
    HAIRMAP = dict(zip(sorted(ACE_HAIR, key=sum), hair))
    for fr in frames(im):
        if fr.r == 2:
            continue
        top = fr.top
        cx = 16
        if fr.r == 1:
            x0 = min(x for x in range(32) if fr.opaque(x, top + 8)) - 1
            box = (x0, x0 + len(MASK_SIDE[0]) - 1)
        else:
            x0 = cx - 8
            box = (x0, x0 + 15)
        # the hair outside the mask (twintails, the ponytail behind a side view) and the ears beside it go
        erase(fr, lambda x, y, p: (p[:3] in ACE_HAIR and not (box[0] <= x <= box[1] and y <= top + 14))
              or (y <= top + 14 and not box[0] <= x <= box[1]))
        if fr.r == 0:     # (from the front the mask is all there is of the head: nothing of it shows round the corners)
            erase(fr, lambda x, y, p: y <= top + 14 and box[0] <= x <= box[1])
        recolour(fr, body, lambda x, y, dy: dy >= 15)
        recolour(fr, HAIRMAP)
        stamp(fr, MASK_FRONT if fr.r == 0 else MASK_SIDE if fr.r == 1 else MASK_BACK, x0, top, MASK_PAL)
    mirror_side(im)
    reoutline(im)
    return im


def ogre_clan_f():
    """Ogre Clan woman (tr1310_scaryf, its .trmmt's masked set tex_00; Jordan's VS pictures): black jacket with gold
    trim open over a red crop top, black joggers, white trainers; pink-purple hair behind the mask."""
    G, R = c(222, 182, 40), {(230, 148, 0): c(196, 54, 56), (172, 98, 0): c(140, 34, 40), (255, 189, 57): c(236, 96, 86)}
    body = {(74, 74, 74): c(34, 34, 42), (115, 115, 115): c(62, 60, 72), (123, 41, 24): G, **R}
    im = ogre("b2_c31", body, [c(96, 50, 96), c(150, 84, 140), c(186, 120, 176), c(214, 158, 206)])
    return im


def ogre_clan_m():
    """Ogre Clan man (tr1300_scarym, tex_00; Jordan's VS pictures): purple tee with a white front panel, purple
    joggers, black trainers; short black hair behind the mask."""
    body = {(74, 74, 74): c(66, 38, 104), (115, 115, 115): c(104, 70, 150), (230, 148, 0): c(232, 232, 240),
            (172, 98, 0): c(176, 172, 196), (255, 189, 57): c(255, 255, 255), (123, 41, 24): c(54, 30, 84)}
    return ogre("b2_c30", body, [c(20, 20, 26), c(38, 38, 46), c(58, 58, 68), c(80, 80, 92)])


def transplant(im, donor, rows=14):
    """Another sheet's head on this body, frame by frame (the same row and step): the donor's top `rows` rows (hair to
    chin) set so its chin row lands on this body's (both Black 2 heads are rows+1 tall), the old head cleared first,
    the seam mended (the outline round the new head joins the shoulders')."""
    dn = sheet(donor)
    for fr in frames(im):
        d = Frame(dn, fr.r, fr.f)
        top = fr.top
        off = top + 1 - d.top
        erase(fr, lambda x, y, p: y <= top + rows)
        for y in range(d.top, d.top + rows):
            for x in range(32):
                q = d.get(x, y)
                if q[3]:
                    fr.set(x, y + off, q)
    return im


ACE_SKIN = {(255, 213, 189): "light", (213, 156, 115): "mid", (123, 74, 49): "dark"}
DARK_SKIN = {"light": c(205, 139, 106), "mid": c(180, 98, 65), "dark": c(123, 65, 32)}   # (b2_c133's)


def skin_to(fr, tones, where=lambda x, y, dy: True):
    recolour(fr, {k: tones[v] for k, v in ACE_SKIN.items()}, where)


def kitakami_tough_m():
    """Kitakami's tough, the man (tr1300_scarym's plain set, Jordan 12-13: Ace Trainer body): Black 2's Ace Trainer
    (b2_c30, his own round head kept, Jordan 12-13 "top head too blocky" for a borrowed one), dark skin, the hair black
    with a yellow headband round it; black tee with a gold chain, black shorts over bare shins, red trainers."""
    im = sheet("b2_c30")
    HAIR = dict(zip(sorted(ACE_HAIR, key=sum), [c(14, 14, 18), c(30, 28, 34), c(48, 46, 56), c(70, 68, 80)]))
    BAND, BANDD = c(236, 200, 44), c(186, 146, 20)
    body = {(74, 74, 74): c(28, 28, 34), (115, 115, 115): c(52, 52, 60), (230, 148, 0): c(40, 40, 46),
            (172, 98, 0): c(28, 28, 34), (255, 189, 57): c(62, 62, 70), (123, 41, 24): c(28, 28, 34)}
    for fr in frames(im):
        if fr.r == 2:
            continue
        top = fr.top
        for x in range(32):          # (the headband: the hair's row six under the crown, all the way round)
            p = fr.get(x, top + 6)[:3]
            if p in ACE_HAIR:
                fr.set(x, top + 6, BANDD if p == (49, 57, 90) else BAND)
        recolour(fr, HAIR)
        recolour(fr, {(74, 74, 74): DARK_SKIN["mid"], (115, 115, 115): DARK_SKIN["light"]}, lambda x, y, dy: y == fr.bottom - 2)
        recolour(fr, {(230, 148, 0): c(206, 44, 44), (172, 98, 0): c(150, 30, 30)}, lambda x, y, dy: y >= fr.bottom - 1)
        recolour(fr, {(230, 148, 0): c(222, 182, 40), (255, 189, 57): c(250, 220, 90)}, lambda x, y, dy: dy == 15)
        recolour(fr, body, lambda x, y, dy: dy >= 15)
        skin_to(fr, DARK_SKIN)
    mirror_side(im)
    reoutline(im)
    return im


def kitakami_tough_f():
    """Kitakami's tough, the woman (tr1310_scaryf's plain set; Ace Trainer body): her twintails off for one high
    ponytail, dark skin, dark-blond hair; white coat with teal trim open over a grey crop top, denim shorts over bare
    legs, white trainers."""
    im = sheet("b2_c31")
    HAIR = dict(zip(sorted(ACE_HAIR, key=sum), [c(84, 60, 30), c(140, 104, 50), c(178, 140, 70), c(210, 176, 100)]))
    body = {(74, 74, 74): c(196, 198, 210), (115, 115, 115): c(240, 240, 246), (230, 148, 0): c(112, 112, 122),
            (172, 98, 0): c(80, 80, 90), (255, 189, 57): c(150, 150, 160), (123, 41, 24): c(180, 98, 65)}
    legsmap = {(74, 74, 74): c(62, 88, 136), (115, 115, 115): c(96, 128, 178)}
    PT = [" ## ", "#ab#", "#ba#", "#ab#", " #b#", "  # "]          # (the ponytail, seen from the side, behind the head)
    for fr in frames(im):
        if fr.r == 2:
            continue
        top = fr.top
        hx = (min(x for x in range(32) if fr.opaque(x, top + 6)), max(x for x in range(32) if fr.opaque(x, top + 6)))
        # the twintails go: hair outside the head's own width, below the crown
        erase(fr, lambda x, y, p: p[:3] in ACE_HAIR and (x < 8 or x > 23) and y > top + 6)
        erase(fr, lambda x, y, p: p[:3] in ACE_HAIR and y > top + 14)
        erase(fr, lambda x, y, p: p[:3] in ((230, 148, 0), (255, 189, 57), (172, 98, 0)) and y <= top + 14)   # (her ties)
        if fr.r == 1:
            erase(fr, lambda x, y, p: p[:3] in ACE_HAIR and x > 20 and y > top + 8)
        recolour(fr, legsmap, lambda x, y, dy: dy >= 21)
        recolour(fr, {(230, 148, 0): c(240, 240, 246), (172, 98, 0): c(196, 198, 210)}, lambda x, y, dy: y >= fr.bottom - 1)
        recolour(fr, body, lambda x, y, dy: dy >= 15)
        skin_to(fr, DARK_SKIN)
        recolour(fr, HAIR)
        # the ponytail tied high at the back of the crown
        hp = {"a": c(178, 140, 70), "b": c(140, 104, 50)}
        if fr.r == 1:
            for j, row in enumerate(PT):
                for i, ch in enumerate(row):
                    if ch != " " and not fr.opaque(hx[1] - 1 + i, top - 1 + j) or ch == "#" and False:
                        fr.set(hx[1] - 1 + i, top - 1 + j, K if ch == "#" else hp[ch])
        elif fr.r in (0, 3):
            for j, row in enumerate(["#ab#", "#ba#", " ## "] if fr.r == 0 else [" ## ", "#ab#", "#ba#", "#ab#", "#ba#"]):
                for i, ch in enumerate(row):
                    xx, yy = 14 + i, top - 2 + j if fr.r == 0 else top - 1 + j
                    if ch != " " and (fr.r == 3 or not fr.opaque(xx, yy)):
                        fr.set(xx, yy, K if ch == "#" else hp[ch])
    mirror_side(im)
    reoutline(im)
    return im


def drayton():
    """Drayton (tr1050_bbsenior; Jordan 12-13: Ace Trainer body): Black 2's Ace Trainer, his hair white and swept up in
    three rounded spikes (triangles grown from the crown, outlined after) with a purple streak at the front; black
    jacket over a white shirt, a long purple skirt to the ankles with a gold hem, white trainers."""
    im = sheet("b2_c30")
    HAIR = dict(zip(sorted(ACE_HAIR, key=sum), [c(120, 120, 136), c(176, 176, 190), c(214, 214, 224), c(244, 244, 250)]))
    STREAK = c(140, 90, 200)
    body = {(74, 74, 74): c(30, 30, 38), (115, 115, 115): c(58, 58, 70), (230, 148, 0): c(236, 236, 244),
            (172, 98, 0): c(176, 178, 196), (255, 189, 57): c(255, 255, 255), (123, 41, 24): c(222, 182, 40)}
    SK, SKD, HEM = c(128, 76, 200), c(92, 52, 156), c(222, 182, 40)
    for fr in frames(im):
        if fr.r == 2:
            continue
        top = fr.top
        legs0 = top + 21
        recolour(fr, {(230, 148, 0): c(244, 244, 250), (172, 98, 0): c(190, 190, 204)}, lambda x, y, dy: y >= fr.bottom - 1)
        recolour(fr, {(74, 74, 74): SKD, (115, 115, 115): SK}, lambda x, y, dy: y >= legs0)
        for y in range(legs0, fr.bottom - 1):
            xs = [x for x in range(32) if fr.get(x, y)[:3] in (SK[:3], SKD[:3])]
            if len(xs) >= 2:
                for x in range(min(xs), max(xs) + 1):
                    if fr.get(x, y)[:3] == (0, 0, 0) or not fr.opaque(x, y):
                        fr.set(x, y, SKD)
        recolour(fr, {SK[:3]: HEM, SKD[:3]: c(176, 138, 24)}, lambda x, y, dy: y == fr.bottom - 2)
        recolour(fr, {(230, 148, 0): SK, (172, 98, 0): SKD, (255, 189, 57): SK, (123, 41, 24): HEM},
                 lambda x, y, dy: dy >= 19)
        recolour(fr, body, lambda x, y, dy: dy >= 15)
        recolour(fr, HAIR)
        L, D = HAIR[(82, 189, 205)], HAIR[(65, 156, 172)]
        for cx in ((12, 16, 20) if fr.r != 1 else (13, 17, 20)):
            tuft(fr, cx, top - 2, L, D)
        if fr.r == 0:
            for y in range(top + 2, top + 7):
                if fr.get(18, y)[:3] in [v[:3] for v in HAIR.values()]:
                    fr.set(18, y, STREAK)
        elif fr.r == 1:
            for y in range(top + 2, top + 6):
                if fr.get(11, y)[:3] in [v[:3] for v in HAIR.values()]:
                    fr.set(11, y, STREAK)
    mirror_side(im)
    reoutline(im)
    return im


def snacksworth():
    """Snacksworth (tr1820_sweets; Jordan 12-13: an old man): Black 2's old man (b2_c25), his bald head given the model's
    grey hair slicked back with sideburns (painted over the scalp in the skin's own light-to-dark order, so the head
    keeps its shading); the green shirt a navy suit over a pale blue shirt and dark tie, navy trousers."""
    im = sheet("b2_c25")
    HAIR = {(255, 213, 189): c(146, 146, 156), (213, 156, 115): c(110, 110, 120), (123, 74, 49): c(78, 78, 88),
            (65, 41, 24): c(52, 52, 60)}
    SUIT = {(82, 115, 90): c(46, 58, 100), (98, 172, 123): c(70, 86, 136), (32, 41, 32): c(24, 28, 54),
            (172, 172, 172): c(70, 86, 136), (255, 255, 255): c(70, 86, 136), (41, 65, 98): c(30, 38, 72), (74, 106, 156): c(52, 64, 110)}
    SHIRT, TIE = c(156, 204, 232), c(40, 40, 56)
    for fr in frames(im):
        if fr.r == 2:
            continue
        top = fr.top
        head = [(x, y) for x, y, p in fr.cells() if y <= top + 13 and p[:3] in HAIR]

        def hair_here(x, y):
            if fr.r == 3:
                return y <= top + 10
            if y <= top + 3:
                return True
            row = [xx for xx in range(32) if fr.opaque(xx, y) and fr.get(xx, y)[:3] != (0, 0, 0)]
            if not row or y > top + 9:
                return False
            if fr.r == 0:
                return x <= min(row) + 1 or x >= max(row) - 1
            return x >= min(row) + 7 and y <= top + 11
        for x, y in head:
            if hair_here(x, y):
                fr.set(x, y, HAIR[fr.get(x, y)[:3]])
        recolour(fr, SUIT, lambda x, y, dy: dy >= 14)
        if fr.r == 0:
            for dy, xs in ((15, range(13, 19)), (16, range(14, 18)), (17, range(15, 17))):
                for x in xs:
                    if fr.opaque(x, top + dy):
                        fr.set(x, top + dy, SHIRT)
            for dy in (16, 17, 18, 19):
                for x in (15, 16):
                    if fr.opaque(x, top + dy):
                        fr.set(x, top + dy, TIE)
    mirror_side(im)
    reoutline(im)
    return im


GOLD, GOLDL, GOLDD, GOLDDD = c(226, 182, 70), c(248, 216, 118), c(184, 140, 48), c(130, 96, 30)


def tuft(fr, cx, y0, light, dark):
    """One spike of hair rising from the crown: a 3-row triangle (its point at y0), filled, its outline added after."""
    for j, half in enumerate((0, 1, 2)):
        for x in range(cx - half, cx + half + 1):
            fr.set(x, y0 + j, light if x <= cx else dark)


def billy():
    """Billy of the Glitterati (tr0900_richman; gold, as the cards have him): Black 2's Black Belt (b2_c46, his gi, belt
    and bare feet already), the hair golden blond, the red headband gone into the hair (Jordan 12-13: he wears
    sunglasses pushed up on his head, not a band), the back of his head filled down to the nape where its tails hung,
    blue-purple sunglasses on his hair; the gi gold with a faint dotted pattern."""
    im = sheet("b2_c46")
    HL, HD = c(246, 208, 96), c(206, 150, 44)
    HAIR = {(41, 41, 41): HD, (65, 65, 65): HL, (139, 32, 32): HD, (222, 74, 90): HL}
    GI = {(205, 189, 172): GOLD, (156, 139, 123): GOLDD, (106, 98, 98): GOLDDD, (255, 255, 255): GOLDL}
    LENS, LENSL = c(92, 84, 196), c(146, 136, 232)
    SKIN = c(213, 156, 115)
    for fr in frames(im):
        if fr.r == 2:
            continue
        top = fr.top
        if fr.r == 1:      # (the tails past the back of his head, from the side)
            erase(fr, lambda x, y, p: p[:3] in ((139, 32, 32), (222, 74, 90)) and x >= 22)
        if fr.r == 3:      # the nape: the tails' rows made the back of the head narrowing to a short neck
            for y in range(top + 11, top + 16):
                for x in range(9, 23):
                    if fr.opaque(x, y) and y < top + 16:
                        fr.set(x, y, CLEAR)
            # (Jordan 12-13: no pencil neck) the hair full width to the nape, then a short neck as wide as the head's
            # lower half, shaded at its sides
            for y, (a, b) in zip(range(top + 11, top + 16), ((9, 22), (9, 22), (10, 21), (10, 21), (10, 21))):
                for x in range(a, b + 1):
                    edge = x in (a, b)
                    if y < top + 14:
                        fr.set(x, y, K if edge or (y == top + 13 and x in (a + 1, b - 1)) else
                               (HD if x in (a + 1, b - 1) or y == top + 13 else HL))
                    else:
                        fr.set(x, y, K if edge else (c(180, 120, 84) if x in (a + 1, b - 1) else SKIN))
        recolour(fr, HAIR, lambda x, y, dy: dy <= 14)
        recolour(fr, GI, lambda x, y, dy: dy >= 15)
        for x, y, p in list(fr.cells()):
            if p[:3] == GOLD[:3] and (x * 3 + y * 5) % 7 == 0:
                fr.set(x, y, GOLDD)
        y = top + 4            # the sunglasses on his hair
        if fr.r == 0:
            for x0 in (11, 17):
                for x in range(x0, x0 + 4):
                    fr.set(x, y - 1, K)
                    fr.set(x, y, LENSL if x == x0 + 1 else LENS)
                    fr.set(x, y + 1, K)
            fr.set(15, y, K); fr.set(16, y, K)
        elif fr.r == 1:
            for x in range(9, 13):
                fr.set(x, y - 1, K)
                fr.set(x, y, LENSL if x == 10 else LENS)
                fr.set(x, y + 1, K)
            for x in range(13, 18):
                fr.set(x, y, K)
        elif fr.r == 3:
            for x in range(9, 23):
                if fr.get(x, y + 1)[:3] in (HL[:3], HD[:3]) and x in (9, 10, 21, 22):
                    fr.set(x, y + 1, K)
    mirror_side(im)
    reoutline(im)
    return im


def onare():
    """O'Nare of the Glitterati (tr0910_richf; gold, as the cards have her; Jordan 12-13: a young lady's body): Black 2's
    young woman with the high ponytail (b2_c22), her hair dyed grey (the locks at her cheeks kept, as the card has them),
    the tie and ponytail gold, tan skin, gold-rimmed blue-purple sunglasses; a gold dress with a band
    of black diamonds at the waist, bare legs, gold flats."""
    im = sheet("b2_c22")
    HC = [(82, 57, 8), (172, 115, 65), (205, 148, 74), (238, 180, 82), (246, 222, 164)]
    GREY = dict(zip(HC, [c(64, 64, 74), c(128, 128, 142), c(168, 168, 182), c(208, 208, 218), c(242, 242, 248)]))
    GOLDH = dict(zip(HC, [c(110, 78, 20), GOLDDD, GOLDD, GOLD, GOLDL]))
    SKIN = {(255, 213, 189): c(216, 160, 112), (213, 156, 115): c(172, 114, 74), (123, 74, 49): c(112, 68, 42)}
    DRESS = {(164, 41, 90): GOLDDD, (238, 90, 139): GOLDD, (255, 156, 189): GOLD, (82, 106, 205): GOLD,
             (41, 49, 65): GOLDDD}
    FRAME, LENS, LENSL = c(226, 186, 60), c(92, 84, 196), c(146, 136, 232)
    for fr in frames(im):
        if fr.r == 2:
            continue
        top = fr.top
        hair = lambda p: p[:3] in HC
        if fr.r == 0:
            gold = lambda x, y: y <= top + 2
        elif fr.r == 1:
            gold = lambda x, y: x >= 21
        else:
            gold = lambda x, y: y <= top + 2 or (13 <= x <= 18 and top + 4 <= y <= top + 10)   # (the bun)
        for x, y, p in list(fr.cells()):
            if hair(p):
                fr.set(x, y, (GOLDH if gold(x, y) else GREY)[p[:3]])
        recolour(fr, SKIN)
        recolour(fr, DRESS, lambda x, y, dy: dy >= 16)
        waist = top + 23
        for x in range(32):
            if fr.get(x, waist)[:3] in (GOLD[:3], GOLDD[:3], GOLDDD[:3]):
                fr.set(x, waist, K if x % 2 == 0 else GOLD)
        y = top + 13
        if fr.r == 0:
            for x0 in (11, 17):
                for x in range(x0, x0 + 4):
                    fr.set(x, y, FRAME)
                    fr.set(x, y + 1, LENSL if x == x0 + 1 else LENS)
            fr.set(15, y, FRAME); fr.set(16, y, FRAME)
        elif fr.r == 1:
            for x in range(10, 14):
                fr.set(x, y - 1, FRAME)
                fr.set(x, y, LENSL if x == 11 else LENS)
            fr.set(14, y - 1, FRAME); fr.set(15, y - 1, FRAME)
    mirror_side(im)
    reoutline(im)
    return im


def knot(fr, x0, y0, light, dark):
    """A small top-knot tied on the crown (Kieran as Champion)."""
    for j, row in enumerate([" ## ", "#ab#", "#ba#"]):
        for i, ch in enumerate(row):
            if ch != " ":
                fr.set(x0 + i, y0 + j, K if ch == "#" else (light if ch == "a" else dark))


def crispin():
    """Crispin (tr1040_bbfire; a Blueberry student body, g5_student_blueberry_m2): the spiky hair red-orange, the
    uniform a white chef's coat, a grey apron-skirt with a red hem over the legs, blue shorts under it."""
    im = sheet("g5_student_blueberry_m2")
    HAIR = {(168, 144, 78): c(150, 46, 30), (212, 192, 122): c(214, 84, 46), (242, 230, 168): c(246, 132, 76)}
    COAT = {(30, 42, 104): c(150, 152, 170), (46, 64, 150): c(206, 208, 222), (70, 96, 200): c(246, 246, 250),
            (18, 26, 68): c(150, 152, 170)}
    for fr in frames(im):
        if fr.r == 2:
            continue
        b = fr.bottom
        recolour(fr, HAIR)
        recolour(fr, {(30, 42, 104): c(150, 150, 164), (46, 64, 150): c(196, 196, 208), (70, 96, 200): c(222, 222, 232),
                      (18, 26, 68): c(150, 150, 164)}, lambda x, y, dy: b - 4 <= y <= b - 4)
        recolour(fr, {(30, 42, 104): c(40, 60, 140), (46, 64, 150): c(66, 92, 186), (70, 96, 200): c(66, 92, 186),
                      (18, 26, 68): c(40, 60, 140)}, lambda x, y, dy: y == b - 3)
        recolour(fr, {(150, 150, 164): c(180, 40, 44), (196, 196, 208): c(220, 60, 60), (222, 222, 232): c(220, 60, 60)},
                 lambda x, y, dy: y == b - 4 and False)
        recolour(fr, COAT, lambda x, y, dy: dy >= 15)
        for x in range(32):          # (the apron's red hem: its lowest row)
            if fr.get(x, b - 4)[:3] in ((150, 150, 164), (196, 196, 208), (222, 222, 232)) and \
                    fr.get(x, b - 3)[:3] in ((40, 60, 140), (66, 92, 186), (0, 0, 0)):
                pass
    mirror_side(im)
    reoutline(im)
    return im


def amarys():
    """Amarys (tr1070_bbmetal; Blueberry student body g5_student_blueberry_f4, her dark skin and hair already): white
    glasses, grey round headphones over the ears, the navy uniform kept as her jumpsuit, grey boots."""
    im = sheet("g5_student_blueberry_f4")
    PH, PHD = c(170, 174, 186), c(116, 120, 134)
    for fr in frames(im):
        if fr.r == 2:
            continue
        top = fr.top
        # white-framed glasses by hand (her dark skin hides Black 2's eye finder): the rim over each eye, its sides,
        # the bridge; from the side one lens's rim and the arm back to the ear
        W, G = c(240, 242, 248), c(150, 154, 168)
        y = fr.top + 10
        if fr.r == 0:
            for x in (11, 12, 13, 14, 17, 18, 19, 20):
                fr.set(x, y, W)
            fr.set(15, y, G); fr.set(16, y, G)
            fr.set(11, y + 1, W); fr.set(20, y + 1, W)
        elif fr.r == 1:
            for x in (11, 12, 13, 14):
                fr.set(x, y, W)
            fr.set(11, y + 1, W)
            fr.set(15, y, G); fr.set(16, y, G)
        recolour(fr, {(106, 74, 52): c(120, 124, 136)}, lambda x, y, dy: y >= fr.bottom - 2)
        # the headphones: a round grey pad over each ear (one from the side), the band over the crown
        ears = []
        if fr.r in (0, 3):
            ears = [(6, top + 6), (23, top + 6)]
        elif fr.r == 1:
            ears = [(17, top + 6)]
        for ex, ey in ears:
            for j, row in enumerate([" ## ", "#ab#", "#bb#", " ## "]):
                for i, ch in enumerate(row):
                    if ch != " ":
                        fr.set(ex + i, ey + j, K if ch == "#" else (PH if ch == "a" else PHD))
    mirror_side(im)
    reoutline(im)
    return im


def lacey():
    """Lacey (tr1060_bbfairy; Blueberry student body g5_student_blueberry_f1, her bob already): the hair pink, the
    uniform a long lilac coat open over a white shirt with a red tie, navy trousers to the shoes."""
    im = sheet("g5_student_blueberry_f1")
    HAIR = {(18, 22, 46): c(140, 44, 96), (30, 36, 72): c(210, 92, 148), (46, 54, 102): c(234, 136, 180),
            (70, 80, 138): c(250, 184, 212)}
    COAT = {(110, 118, 144): c(140, 110, 186), (210, 216, 230): c(186, 160, 222), (246, 248, 252): c(216, 198, 242),
            (168, 172, 184): c(140, 110, 186)}
    NAVY, NAVYL = c(36, 44, 92), c(58, 70, 130)
    for fr in frames(im):
        if fr.r == 2:
            continue
        b, top = fr.bottom, fr.top
        recolour(fr, HAIR, lambda x, y, dy: dy <= 15)
        recolour(fr, {(213, 156, 115): NAVY, (255, 213, 189): NAVYL, (123, 74, 49): NAVY}, lambda x, y, dy: y >= b - 3)
        recolour(fr, COAT, lambda x, y, dy: dy >= 15)
        if fr.r == 0:
            for dy in range(16, 21):
                for x in (14, 15, 16, 17):
                    if fr.get(x, top + dy)[:3] not in ((0, 0, 0),) and fr.opaque(x, top + dy):
                        fr.set(x, top + dy, c(246, 246, 250) if x in (14, 17) else c(200, 40, 48))
    mirror_side(im)
    reoutline(im)
    return im


def miriam():
    """Miriam (tr0120_tnursing; Black 2's lab-coated woman b2_c74): the long hair lilac-pink, her glasses taken off (the
    eyes as Black 2 draws a woman's), the red tie a cream sweater, a purple skirt under the coat's hem."""
    im = sheet("b2_c74")
    HAIR = {(8, 8, 8): c(112, 60, 110), (41, 41, 65): c(170, 104, 160), (74, 74, 98): c(210, 150, 198),
            (131, 131, 164): c(238, 196, 226)}
    for fr in frames(im):
        if fr.r == 2:
            continue
        top, b = fr.top, fr.bottom
        recolour(fr, {(98, 106, 123): c(255, 213, 189)}, lambda x, y, dy: dy <= 14)     # (the glasses' rims)
        # (8,8,8) is her hair's darkest shade and her eyes too: the eyes (it with skin above or below, on the face's
        # rows) stay dark
        skin = {(255, 213, 189), (238, 189, 156), (213, 156, 115)}
        skin |= {(255, 255, 255)}
        face = (11, 20) if fr.r == 0 else (9, 14)
        keep = {(x, y): p[:3] for x, y, p in fr.cells() if p[:3] in ((8, 8, 8), (41, 41, 65)) and
                top + 8 <= y <= top + 13 and face[0] <= x <= face[1] and fr.r != 3 and
                any(fr.get(x + a, y + b)[:3] in skin for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0)))}
        recolour(fr, HAIR, lambda x, y, dy: (x, y) not in keep)
        for (x, y), q in keep.items():
            fr.set(x, y, c(40, 22, 52) if q == (8, 8, 8) else c(86, 48, 104))
        recolour(fr, {(156, 49, 65): c(236, 220, 180), (82, 24, 32): c(196, 176, 136)}, lambda x, y, dy: dy >= 15 and y < b - 2)
        for y in (b - 4, b - 3):
            xs = [x for x in range(32) if fr.get(x, y)[:3] in ((213, 213, 230), (156, 148, 189))]
            if fr.r == 0 and xs:
                for x in range(14, 18):
                    fr.set(x, y, c(122, 70, 150) if y == b - 3 else c(152, 96, 180))
    mirror_side(im)
    reoutline(im)
    return im


def gym_staff():
    """Paldea's Gym staff woman (tr0930_stafff; Black 2's long-haired woman b2_c53): dark skin, the hair near-black,
    a dark suit over a light blue shirt, a lanyard's gold card on her chest, dark trousers."""
    im = sheet("b2_c53")
    HAIR = {(41, 32, 41): c(22, 20, 26), (65, 41, 57): c(36, 32, 40), (115, 90, 82): c(60, 54, 64), (148, 123, 115): c(88, 80, 92)}
    SUIT = {(106, 57, 57): c(24, 26, 36), (180, 74, 74): c(40, 44, 58), (246, 123, 123): c(64, 70, 90),
            (172, 189, 213): c(150, 196, 232), (115, 90, 82): c(40, 44, 58), (148, 123, 115): c(64, 70, 90)}
    for fr in frames(im):
        if fr.r == 2:
            continue
        top = fr.top
        recolour(fr, SUIT, lambda x, y, dy: dy >= 17)
        recolour(fr, {(180, 74, 74): c(36, 32, 40), (246, 123, 123): c(60, 54, 64)}, lambda x, y, dy: dy < 17)  # (clip)
        recolour(fr, HAIR)
        skin_to(fr, DARK_SKIN)
        if fr.r == 0:
            fr.set(15, top + 19, c(236, 200, 60))
            fr.set(16, top + 19, c(236, 200, 60))
    mirror_side(im)
    reoutline(im)
    return im


def kieran_champion():
    """Kieran as Champion (tr0800_kieranchamp): his own sheet (g5_kieran), the headband off and his hair tied up in a
    top-knot, purple through; the white jacket kept, the blue shirt a red tank, the shorts white."""
    im = sheet("g5_kieran")
    HAIR = {(242, 208, 56): c(100, 64, 140), (184, 144, 24): c(70, 44, 100), (38, 42, 62): c(70, 44, 100),
            (58, 63, 94): c(100, 64, 140), (86, 92, 132): c(136, 96, 180), (28, 28, 46): c(46, 28, 70)}
    for fr in frames(im):
        if fr.r == 2:
            continue
        top = fr.top
        recolour(fr, HAIR, lambda x, y, dy: dy <= 15)
        recolour(fr, {(48, 80, 168): c(206, 42, 42), (34, 56, 122): c(150, 28, 28), (26, 38, 80): c(196, 198, 212),
                      (42, 58, 112): c(236, 238, 242)}, lambda x, y, dy: dy >= 15)
        if fr.r in (0, 3):
            knot(fr, 14, top - 3, c(136, 96, 180), c(100, 64, 140))
        elif fr.r == 1:
            knot(fr, 18, top - 2, c(136, 96, 180), c(100, 64, 140))
    mirror_side(im)
    reoutline(im)
    return im


PEOPLE = {"crispin": crispin, "amarys": amarys, "lacey": lacey, "miriam": miriam, "gym_staff": gym_staff, "kieran_champion": kieran_champion, "billy": billy, "onare": onare, "snacksworth": snacksworth, "kitakami_tough_m": kitakami_tough_m, "kitakami_tough_f": kitakami_tough_f, "drayton": drayton, "hideko": hideko, "yukito": yukito, "ogre_clan_f": ogre_clan_f, "ogre_clan_m": ogre_clan_m}


def main(argv):
    who = argv[1:] or list(PEOPLE)
    for w in who:
        print(save(PEOPLE[w](), w))


if __name__ == "__main__":
    main(sys.argv)
