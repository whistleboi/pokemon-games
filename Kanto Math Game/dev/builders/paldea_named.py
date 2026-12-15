"""Paldea's named people who still wore a Black 2 stand-in, from Scarlet's own models (sprites branch 12-15, Jordan's sign-off
answers). Who wears which model: the game's scene files (kanto_handoff/paldea_rom_tools/find_people.py), each in the skin and
hair colours its scene picks (svrace.py):
  Youssef           ajito_doku_010 student_a            tr0620_schildm 01_03 race00 (Naranja; Violet's is our Uva twin)
  MC Sledge         gym_ghost_020                       tr0440_backpacker race02, his pack off
  Regular           a_t06_g10 (the Treasure Eatery)     tr0840_oldm 00_02 race02
  Peachy            Mossui's shop                       tr1380_villagefs
  Shige, Aya        s2_side01_0095 / _0190              tr1500_villagerm 00 race02, tr1510_villagerf 20 race03
  Reese             a_sch_2_clubroom_itemmachine        tr1720_bmachine
  Synclaire         s2_sub_041                          tr1400_breseacher
  Instructor        sdc02_0070 (the Coastal class)      tr1800_bbtm race00
(Mr. Walksabout is Clavell's plain model, tr0080: he already wears Clavell's sheet. Snacksworth, tr1820, is done.)

    python dev/builders/paldea_named.py [who ...]     -> characters/paldea/g5_<who>.png
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paldea_walkers import K, c, frames, glasses, mirror_side, recolour, reoutline, save, sheet   # noqa: E402

L1, L2, L3, L4 = (255, 213, 189), (238, 189, 156), (213, 156, 115), (123, 74, 49)   # (Black 2's skin, light to its edge)
DARK = {L1: c(158, 102, 74), L2: c(140, 88, 62), L3: c(118, 72, 50), L4: c(70, 40, 30)}


def put(fr, y, xs, p):
    """Paint those columns of one row, where the figure is already painted (frame coords, y from a standing frame's 46th)."""
    y += fr.bottom - 46 if fr.bottom in (45, 46, 47) else 0
    for x in xs:
        if fr.opaque(x, y) and fr.get(x, y) != K:
            fr.set(x, y, p)


def region(fr, mapping, y0, y1, x0=0, x1=31):
    recolour(fr, mapping, lambda x, y, dy: y0 <= y <= y1 and x0 <= x <= x1)


def reese():
    """Reese: Black 2's scientist woman (b2_c74: the coat, the glasses and the long hair are the model's), her hair near
    black, black rims, a brighter red tie, blue and white leggings into white boots."""
    im = sheet("b2_c74")
    for fr in frames(im):
        recolour(fr, {(41, 41, 65): c(30, 28, 36), (74, 74, 98): c(50, 47, 58), (131, 131, 164): c(92, 88, 104)})
        region(fr, {(98, 106, 123): c(26, 26, 34)}, 27, 31)
        region(fr, {(156, 49, 65): c(222, 48, 44), (82, 24, 32): c(160, 30, 34)}, 33, 41)
        region(fr, {L3: c(52, 88, 190), L4: c(34, 58, 134)}, fr.bottom - 2, fr.bottom - 2)
        region(fr, {(82, 24, 32): c(214, 60, 56), (156, 49, 65): c(240, 240, 246)}, fr.bottom - 1, fr.bottom)
    reoutline(im)
    return im


def synclaire():
    """Synclaire: the school girl's big loose hair (b2_c15) as black curls, the model's dark skin, the dress a white lab
    coat over a red shirt and dark tie, navy trousers, brown shoes."""
    im = sheet("b2_c15")
    HAIR = {(65, 41, 8): c(40, 36, 42), (90, 57, 41): c(58, 53, 62), (123, 74, 90): c(96, 90, 104), (41, 24, 0): c(16, 14, 18)}
    COAT = {(123, 123, 123): c(176, 176, 196), (164, 164, 164): c(240, 240, 246), (180, 139, 65): c(214, 214, 228),
            (238, 230, 115): c(240, 240, 246), (106, 98, 98): c(150, 150, 172), (90, 90, 32): c(196, 196, 212)}
    for fr in frames(im):
        neck = {x: fr.get(x, y) for y in (37,) for x in range(32)}   # noqa: F841
        shoe = fr.bottom - 1
        region(fr, {(65, 41, 8): c(96, 62, 46), (90, 57, 41): c(124, 84, 62)}, shoe, fr.bottom)
        region(fr, {L1: c(52, 60, 88), L3: c(40, 46, 70)}, shoe - 2, shoe - 1)
        recolour(fr, COAT, lambda x, y, dy: dy >= 15)
        recolour(fr, HAIR)
        for x, y, p in list(fr.cells()):   # (the curls: a lit tip every few pixels, each with its shade under it)
            if p == c(40, 36, 42) and (x * 2 + y * 3) % 7 == 0 and y < shoe - 6:
                fr.set(x, y, c(70, 64, 76))
            elif p == c(40, 36, 42) and (x * 2 + (y - 1) * 3) % 7 == 0:
                fr.set(x, y, c(24, 21, 27))
        y = fr.top + 16
        if fr.r == 0:
            for x in (15, 16):
                fr.set(x, y, c(120, 34, 36)); fr.set(x, y + 1, c(52, 48, 58)); fr.set(x, y + 2, c(52, 48, 58))
            for x in (14, 17):
                fr.set(x, y, c(218, 62, 54)); fr.set(x, y + 1, c(218, 62, 54))
            for k in range(3, 6):
                fr.set(15, y + k, c(176, 176, 196))
        recolour(fr, DARK)
    reoutline(im)
    return im


def peachy():
    """Peachy ("the little old lady who runs it"): Black 2's short-haired grey old-timer (b2_c69), his moustache off, the
    green work clothes her yellow jumper over the shop's blue apron (its white bag mark), dark trousers."""
    im = sheet("b2_c69")
    cols = {p[:3] for fr in frames(im) for _, _, p in fr.cells()}
    greens = sorted((p for p in cols if p[1] > p[0] + 12 and p[1] > p[2]), key=sum)
    YEL = [c(150, 112, 56), c(196, 158, 84), c(234, 204, 128), c(250, 230, 170)]
    BLU = [c(44, 62, 120), c(66, 92, 164), c(94, 124, 204), c(128, 156, 226)]

    def ramp(to):
        n = len(greens)
        return {g: to[min(3, round(i * 3 / max(1, n - 1)))] for i, g in enumerate(greens)}
    for fr in frames(im):
        waist = fr.bottom - 6
        region(fr, ramp(YEL), 0, waist - 1)
        region(fr, ramp(BLU) if fr.r != 3 else ramp([c(40, 38, 44), c(52, 50, 58), c(64, 62, 72), c(78, 76, 86)]), waist, fr.bottom - 3)
        region(fr, ramp([c(40, 38, 44), c(52, 50, 58), c(64, 62, 72), c(78, 76, 86)]), fr.bottom - 2, fr.bottom)
        m = fr.bottom - 11   # (the moustache, two rows: skin again, and a small smile)
        if fr.r in (0, 1, 2):
            recolour(fr, {(189, 189, 189): c(*L1), (255, 255, 255): c(*L1), (98, 98, 98): c(*L3)},
                     lambda x, y, dy: m - 2 <= y <= m and (9 <= x <= 22 if fr.r == 0 else x <= 13 if fr.r == 1 else x >= 18))
        if fr.r == 0:
            for x in (15, 16):
                fr.set(x, waist + 2, c(220, 230, 250))
                fr.set(x, m - 1, c(196, 110, 92))
    reoutline(im)
    return im


def mc_sledge():
    """MC Sledge: the long-haired guitar man's body (b2_c33), his hair near black, the Hiker's round hat (b2_c63) in dark
    grey without the sunglasses, a red tank top with bare arms, a dark belt, pale grey cargo capris, stubble."""
    im, hat = sheet("b2_c33"), sheet("b2_c63")
    HAIR = {(98, 82, 57): c(74, 58, 54), (139, 106, 57): c(104, 84, 78), (74, 57, 41): c(54, 42, 40), (49, 41, 32): c(34, 26, 26)}
    HAT = {(197, 164, 74): c(98, 98, 104), (164, 131, 49): c(72, 72, 78), (106, 90, 57): c(50, 50, 56)}
    RED = {(255, 255, 255): c(226, 72, 56), (172, 189, 213): c(184, 48, 42), (57, 57, 57): c(184, 48, 42), (82, 82, 82): c(206, 60, 48),
           (41, 41, 41): c(140, 34, 34)}
    for fr, h in zip(list(frames(im)), list(frames(hat))):
        if fr.r == 2:
            continue
        b = fr.bottom
        region(fr, {(57, 57, 57): c(70, 70, 76)}, b - 1, b)
        region(fr, {(180, 74, 49): c(190, 192, 182), (123, 41, 24): c(152, 154, 144), (41, 41, 41): c(152, 154, 144),
                    (57, 57, 57): c(190, 192, 182)}, b - 4, b - 2)
        arm = c(238, 189, 156), c(213, 156, 115)
        for x, y, p in list(fr.cells()):
            if not b - 11 <= y <= b - 5 or p == K:
                continue
            outer = (x <= 11 or x >= 20) if fr.r in (0, 3) else p[:3] == (82, 82, 82)
            if outer and p[:3] in RED:
                fr.set(x, y, arm[0] if p[:3] == (82, 82, 82) else arm[1])
        region(fr, {k: v for k, v in RED.items()}, b - 12, b - 6)
        region(fr, {k: c(64, 62, 68) for k in RED}, b - 5, b - 5)
        if fr.r == 0:
            fr.set(15, b - 5, c(206, 206, 212)); fr.set(16, b - 5, c(206, 206, 212))
        recolour(fr, HAIR)
        # the hat, on the head where this frame has it
        d = fr.top - h.top
        low = 10 if fr.r != 3 else 9
        for x in range(32):
            for y in range(h.top, h.top + low + 1):
                p = h.get(x, y)
                if not p[3]:
                    if y <= h.top + 6:
                        fr.set(x, y + d, (0, 0, 0, 0))
                    continue
                if y > h.top + 8 and p[:3] not in HAT:
                    continue
                q = HAT.get(p[:3])
                if q is None:   # (the sunglasses' black and grey on it: the band)
                    inside = all(h.opaque(x + a, y + e) for a, e in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                    q = c(50, 50, 56) if inside and h.top + 4 < y else K
                fr.set(x, y + d, q)
        if fr.r == 0:
            BE = c(112, 86, 76)
            put(fr, 33, range(12, 20), BE); put(fr, 32, (11, 12, 13, 18, 19, 20), BE); put(fr, 32, (15, 16), c(196, 148, 122))
    mirror_side(im)
    reoutline(im)
    return im


def shige():
    """Shige: the youngster with his cap on backwards (b2_c11), the cap navy, a pale checked shirt with a white towel round
    the neck, black shorts over bare shins, dark sandals."""
    im = sheet("b2_c11")
    OR = [(255, 106, 41), (238, 90, 8), (180, 82, 0), (115, 57, 8)]
    CAP = dict(zip(OR, (c(94, 104, 150), c(66, 76, 120), c(48, 55, 92), c(30, 35, 62))))
    SHIRT = dict(zip(OR, (c(240, 236, 224), c(224, 217, 200), c(196, 188, 168), c(150, 142, 124))))
    for fr in frames(im):
        split = fr.bottom - 10 if fr.r != 3 else fr.bottom - 10
        recolour(fr, CAP, lambda x, y, dy: y < split)
        recolour(fr, SHIRT, lambda x, y, dy: y >= split)
        recolour(fr, {(49, 41, 24): c(40, 33, 32), (49, 49, 41): c(48, 40, 38)}, lambda x, y, dy: y < split)
        recolour(fr, {(205, 205, 213): c(70, 67, 74), (82, 82, 65): c(42, 40, 46), (49, 49, 41): c(42, 40, 46), (131, 131, 131): c(56, 53, 60)},
                 lambda x, y, dy: fr.bottom - 4 <= y <= fr.bottom - 2)
        recolour(fr, {(82, 82, 65): c(58, 46, 44), (49, 49, 41): c(58, 46, 44), (49, 41, 24): c(58, 46, 44)}, lambda x, y, dy: y >= fr.bottom - 1)
        recolour(fr, {(131, 131, 131): c(236, 236, 242), (205, 205, 213): c(250, 250, 252)}, lambda x, y, dy: split <= y <= fr.bottom - 5)
        if fr.r == 0:     # (the towel's two ends down the front)
            for y in range(split + 1, split + 5):
                for x in (13, 18):
                    if fr.get(x, y) != K:
                        fr.set(x, y, c(250, 250, 252) if y < split + 4 else c(204, 204, 214))
        for x, y, p in list(fr.cells()):      # (the shirt's faint check)
            if p == c(224, 217, 200) and y % 3 == 0:
                fr.set(x, y, c(210, 202, 184))
    reoutline(im)
    return im


def aya():
    """Aya: the woman with her hair tied at the back (b2_c23), the hair ash blonde, a sand shirt with a brown leaf print, a
    white scarf at the neck, dark green capris, black sandals."""
    im = sheet("b2_c23")
    HAIR = {(74, 41, 74): c(156, 130, 72), (123, 74, 90): c(192, 166, 98), (156, 106, 123): c(230, 210, 146), (49, 32, 49): c(112, 90, 46)}
    TOP = {(230, 115, 164): c(214, 200, 170), (156, 106, 123): c(186, 170, 138), (123, 74, 90): c(150, 132, 102),
           (238, 230, 123): c(222, 210, 182), (164, 131, 74): c(172, 154, 122), (74, 41, 74): c(120, 104, 80)}
    LEG = {(82, 106, 131): c(62, 74, 42), (115, 172, 189): c(88, 102, 58)}
    for fr in frames(im):
        b = fr.bottom
        neck = b - 10
        for x, y, p in list(fr.cells()):
            q = TOP.get(p[:3]) if y >= neck else None
            if q is not None:
                if y >= b - 1:
                    q = c(54, 48, 52)
                elif p[:3] == (238, 230, 123) and (x * 3 + y * 5) % 8 == 0:
                    q = c(160, 130, 84)
                fr.set(x, y, q)
        recolour(fr, HAIR, lambda x, y, dy: y < neck)
        recolour(fr, LEG)
        W, S = c(246, 246, 250), c(206, 206, 218)
        if fr.r == 0:
            put(fr, 36, range(12, 20), W); put(fr, 37, (14, 15), S); put(fr, 37, (16, 17), W); put(fr, 38, (17, 18), W)
        elif fr.r == 3:
            put(fr, 36, range(12, 20), W)
        else:
            put(fr, 36, range(12, 20), W)
    reoutline(im)
    return im


def instructor():
    """The Coastal class's instructor: the scientist man (b2_c73: his swept hair and glasses are the model's), the hair
    blond, dark skin and a short beard, the coat a white suit over a blue shirt and a red tie, black shoes."""
    im = sheet("b2_c73")
    HAIR = {(24, 32, 49): c(140, 106, 36), (57, 65, 74): c(204, 168, 70), (90, 106, 123): c(240, 214, 118)}
    SUIT = {(213, 213, 230): c(228, 228, 236), (156, 148, 189): c(180, 180, 198), (255, 255, 255): c(248, 248, 252)}
    RIM, BEARD = c(28, 26, 32), c(58, 36, 30)
    for fr in frames(im):
        b = fr.bottom
        face = []
        for x, y, p in fr.cells():      # (the glasses: their slate pixels among the face's, kept apart from the hair's slate)
            if fr.r != 3 and fr.top + 9 <= y <= fr.top + 12 and p[:3] in ((57, 65, 74), (98, 106, 123)):
                near = sum(fr.get(x + a, y + e)[:3] in (L1, L3, (255, 255, 255)) for a, e in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                inside = 9 <= x <= 22 if fr.r == 0 else (x <= 15 if fr.r == 1 else x >= 16)
                if near and inside:
                    face.append((x, y))
        region(fr, HAIR, 0, fr.top + 14)
        for x, y in face:
            fr.set(x, y, RIM)
        # the suit
        region(fr, {(24, 32, 49): c(180, 180, 198), (57, 65, 74): c(214, 214, 224), (90, 106, 123): c(228, 228, 236),
                    (98, 106, 123): c(160, 160, 180)}, fr.top + 15, b - 2)
        region(fr, {(24, 32, 49): c(40, 38, 44), (57, 65, 74): c(52, 50, 58)}, b - 1, b)
        recolour(fr, SUIT, lambda x, y, dy: dy >= 15)
        region(fr, {(32, 74, 123): c(168, 32, 34), (49, 106, 197): c(226, 56, 48)}, fr.top + 14, b)
        if fr.r == 0:
            for y in range(fr.top + 16, fr.top + 20):
                for x in (13, 14, 17, 18):
                    if fr.get(x, y)[:3] in ((248, 248, 252), (180, 180, 198), (160, 160, 180)) and abs(x - 15.5) < 3.4 - (y - fr.top - 16) * .5:
                        fr.set(x, y, c(44, 96, 206))
            for y in (b - 4, b - 3):
                for x in (15, 16):
                    fr.set(x, y, c(160, 160, 180))
        recolour(fr, DARK)
        y = fr.top + 14
        if fr.r == 0:
            for x in (11, 12, 19, 20):
                if fr.get(x, y - 1) != K: fr.set(x, y - 1, BEARD)
            for x in (12, 13, 14, 17, 18, 19):
                if fr.get(x, y) != K: fr.set(x, y, BEARD)
        elif fr.r in (1, 2):
            s = 1 if fr.r == 1 else -1
            x0 = 10 if fr.r == 1 else 21
            for k in range(1, 7):
                for yy in ((y - 1, y) if k > 2 else (y,)):
                    if fr.get(x0 + s * k, yy)[:3] in tuple(v[:3] for v in DARK.values()):
                        fr.set(x0 + s * k, yy, BEARD)
    reoutline(im)
    return im


def regular():
    """The regular at the Treasure Eatery: the flat-capped old man (b2_c32), the cap pale grey, grey hair and moustache,
    red-brown glasses, a dark green jumper with a white collar, blue jeans, grey shoes."""
    im = sheet("b2_c32")
    CAP = {(156, 98, 65): c(214, 214, 218), (115, 74, 49): c(186, 186, 192), (82, 82, 82): c(170, 170, 177), (57, 57, 57): c(140, 140, 148),
           (65, 57, 49): c(150, 150, 158), (41, 41, 41): c(120, 120, 128)}
    KNIT = {(82, 82, 82): c(88, 122, 56), (57, 57, 57): c(66, 96, 42), (41, 41, 41): c(48, 72, 30), (32, 32, 32): c(48, 72, 30),
            (115, 32, 32): c(66, 96, 42)}
    JEAN = {(82, 82, 82): c(104, 136, 172), (57, 57, 57): c(88, 118, 154), (41, 41, 41): c(66, 92, 126), (32, 32, 32): c(66, 92, 126),
            (115, 74, 49): c(66, 92, 126), (65, 57, 49): c(66, 92, 126)}
    for fr in frames(im):
        b, t = fr.bottom, fr.top
        region(fr, CAP, 0, t + 10 if fr.r != 3 else t + 10)
        region(fr, {(65, 57, 49): c(186, 186, 192), (32, 32, 32): c(150, 150, 158), (57, 57, 57): c(150, 150, 158)}, t + 11, t + 15)
        region(fr, {(82, 82, 82): c(112, 112, 120), (65, 57, 49): c(112, 112, 120), (115, 74, 49): c(112, 112, 120)}, b - 1, b)
        region(fr, JEAN, b - 4, b - 2)
        region(fr, KNIT, t + 16, b - 5)
        GL, MO = c(128, 52, 46), c(206, 206, 212)
        if fr.r == 0:
            for x in (11, 12, 13, 18, 19, 20):
                if fr.get(x, t + 12) != K: fr.set(x, t + 12, GL)
            fr.set(15, t + 12, c(168, 110, 92)); fr.set(16, t + 12, c(168, 110, 92)); fr.set(14, t + 13, GL); fr.set(17, t + 13, GL)
            for x in range(13, 19):
                fr.set(x, t + 15, MO)
            for x in (14, 15, 16, 17):
                if fr.get(x, t + 17) != K: fr.set(x, t + 17, c(240, 240, 246))
        elif fr.r in (1, 2):
            s, x0 = (1, 10) if fr.r == 1 else (-1, 21)
            for k in range(0, 5):
                if fr.get(x0 + s * k, t + 12) != K and fr.opaque(x0 + s * k, t + 12): fr.set(x0 + s * k, t + 12, GL)
            for k in range(1, 4):
                if fr.get(x0 + s * k, t + 14) != K: fr.set(x0 + s * k, t + 14, MO)
    reoutline(im)
    return im


def youssef(uva=False):
    """Youssef: our Academy boy (g5_student_*_m1) with the model's dark skin, round white glasses, the winter blazer in pale
    grey, the school's brimmed hat (Black 2's b2_c76: its crown dark red, the brim white over and blue under) and the
    brown school bag on his back."""
    im, hat = sheet("g5_student_%s_m1" % ("uva" if uva else "naranja")), sheet("b2_c76")
    CROWN = {(106, 164, 255): c(116, 38, 44), (82, 115, 197): c(88, 26, 34), (49, 82, 139): c(64, 18, 26), (49, 41, 32): c(40, 12, 18)}
    if uva:
        CROWN = {(106, 164, 255): c(84, 46, 124), (82, 115, 197): c(64, 34, 98), (49, 82, 139): c(46, 24, 72), (49, 41, 32): c(28, 14, 46)}
    BAND = {(230, 90, 156): c(240, 240, 246), (148, 41, 74): c(204, 204, 216)}
    UNDER = {(106, 164, 255): c(62, 108, 190), (82, 115, 197): c(46, 82, 154), (49, 82, 139): c(34, 60, 120), (49, 41, 32): c(26, 24, 34)}
    OVER = {(106, 164, 255): c(246, 246, 250), (82, 115, 197): c(224, 224, 234), (49, 82, 139): c(190, 190, 206), (49, 41, 32): c(26, 24, 34)}
    for fr, h in zip(list(frames(im)), list(frames(hat))):
        recolour(fr, {(212, 230, 250): c(222, 222, 228), (166, 194, 236): c(190, 190, 200), (124, 152, 204): c(150, 150, 164), (88, 112, 158): c(116, 116, 132)})
        recolour(fr, DARK)
        if fr.r == 3:
            b = fr.bottom
            for y in range(b - 9, b - 3):
                for x in range(12, 20):
                    edge = y in (b - 9, b - 4) or x in (12, 19)
                    fr.set(x, y, c(96, 56, 30) if edge else c(58, 50, 52) if y >= b - 6 else c(164, 100, 52))
        d = fr.top - h.top - 1
        n = 10 if fr.r == 3 else 9
        for y in range(h.top, h.top + n + 1):
            for x in range(32):
                p = h.get(x, y)
                if not p[3] or (y - h.top > 8 and p[:3] in (L4, (74, 57, 41), L3)):
                    if y - h.top <= 6:
                        fr.set(x, y + d, (0, 0, 0, 0))
                    continue
                outer = y - h.top >= 4 and not (11 <= x <= 20 and y - h.top < 6)
                brim = y - h.top >= 7 or (outer and (x <= 10 or x >= 21))
                pal = (UNDER if fr.r == 0 else OVER) if brim else CROWN
                fr.set(x, y + d, BAND.get(p[:3]) or pal.get(p[:3]) or K)
        RIM, e = c(206, 210, 220), fr.bottom - 14    # (his round pale frames, round the eyes he has)
        ring = ((10, e - 1), (11, e - 2), (12, e - 2), (13, e - 1), (13, e), (12, e + 1), (11, e + 1)) if fr.r == 0 else \
               ((8, e - 2), (9, e - 2), (10, e - 1), (10, e), (9, e + 1), (8, e + 1), (11, e - 1), (12, e - 1)) if fr.r == 1 else ()
        for x, y in ring:
            for q in ((x, 31 - x) if fr.r == 0 else (x,)):
                if fr.get(q, y) != K and fr.opaque(q, y):
                    fr.set(q, y, RIM)
    mirror_side(im)
    reoutline(im)
    return im


def both_legs(im):
    """Black 2 keeps one step for most people's front and back (frames 1 and 3 alike): the other leg's is its mirror."""
    from PIL import ImageOps
    for r in (0, 3):
        a, b = (im.crop((f * 32, r * 48, f * 32 + 32, r * 48 + 48)) for f in (1, 3))
        if a.tobytes() == b.tobytes():
            im.paste(ImageOps.mirror(a), (96, r * 48))
    return im


PEOPLE = {"reese": reese, "synclaire": synclaire, "peachy": peachy, "mc_sledge": mc_sledge, "shige": shige, "aya": aya,
          "bb_instructor": instructor, "eatery_regular": regular, "student_naranja_youssef": youssef,
          "student_uva_youssef": lambda: youssef(True)}

if __name__ == "__main__":
    for who in sys.argv[1:] or PEOPLE:
        print(save(both_legs(PEOPLE[who]()), who))
