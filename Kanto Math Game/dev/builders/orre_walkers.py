"""Orre's people as Gen 5 walking sheets from Colosseum's and XD's own 3D models (sprites branch 12-13; the hub, for
Jordan's Orre decisions: "we will use the games own models to build walksheets").

The models come straight off Jordan's discs: kanto_handoff/orre_rom_tools/hsd.py reads a battle model (.pkx) into an
.obj, render_obj.py draws it (front / side / back: sources/orre/models/disc/<who>/views.png). Each sheet starts from a
Black 2 sheet with a body like the model's, repainted to the model's colours, with parts from other sheets spliced in
where the base lacks them, faces kept or drawn by hand, and every outside edge re-outlined in black (the rules in
paldea_walkers.py: fan-made first, the model as the style source, no drawing from scratch).

    python dev/builders/orre_walkers.py              all of them
    python dev/builders/orre_walkers.py snagem ...   some
Writes assets/graphics/dungeon/characters/orre/g5_orre_<who>.png.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paldea_walkers import CHARS, CLEAR, K, c, frames, mirror_side, reoutline, sheet   # noqa: E402

OUTDIR = os.path.join(CHARS, "orre")


def save(im, who):
    os.makedirs(OUTDIR, exist_ok=True)
    p = os.path.join(OUTDIR, "g5_orre_%s.png" % who)
    im.save(p)
    return p


def remap(fr, mapping, where=lambda x, y: True):
    """Swap colours by an exact map where `where(x, y)` holds (frame coordinates)."""
    for x, y, p in list(fr.cells()):
        q = mapping.get(p[:3])
        if q is not None and where(x, y):
            fr.set(x, y, q if len(q) == 4 else q + (255,))


def put(fr, x, y, p):
    if fr.opaque(x, y) or p == K:
        fr.set(x, y, p)


# ---------------------------------------------------------------------------------------------------------------- people

def snagem():
    """Team Snagem's grunt (Colosseum pkx_snach_zako_a1; XD's snatchdan wears the same): bald, a headset over the ears,
    a red sleeveless vest with a high collar over a dark grey shirt, dark trousers, big black gloves. Base: Black 2's
    bald man in a dark suit (b2_c61) - his head as it is, the suit repainted."""
    im = sheet("b2_c61")
    SKIN = {(230, 189, 148), (222, 139, 106), (156, 82, 49), (82, 41, 16), (255, 255, 255)}
    VEST = {(24, 32, 32): c(150, 30, 34), (57, 57, 65): c(206, 52, 46), (156, 156, 156): c(240, 110, 92)}
    SHIRT = {(24, 32, 32): c(44, 46, 52), (57, 57, 65): c(84, 86, 94), (156, 156, 156): c(116, 118, 126),
             (255, 255, 255): c(116, 118, 126)}
    ARM = {(24, 32, 32): c(196, 120, 84), (57, 57, 65): c(230, 172, 128), (156, 156, 156): c(244, 208, 172)}
    GLOVE = {(106, 41, 41): c(24, 24, 28), (255, 65, 49): c(58, 58, 66)}
    DARK = ((24, 32, 32), (57, 57, 65))
    for fr in frames(im):
        if fr.r == 2:
            continue
        body = [y for y in range(48) if any(fr.get(x, y)[:3] in DARK and fr.opaque(x, y) for x in range(32))]
        top = min(body) if body else 34
        legs = top + 8   # (below the jacket: trousers)
        if fr.r in (0, 3):
            torso = lambda x, y: 12 <= x <= 19
            gap = lambda x, y: fr.r == 0 and 14 <= x <= 17
            remap(fr, SHIRT, lambda x, y: gap(x, y) and top <= y < legs)
            remap(fr, VEST, lambda x, y: torso(x, y) and not gap(x, y) and y < legs)
            remap(fr, ARM, lambda x, y: not torso(x, y) and y < legs)   # (bare arms)
        else:   # (side: the arm is what lies before the first inner black line, under the shoulder)
            arm = set()
            for y in range(top + 3, legs):
                xs = [x for x in range(32) if fr.opaque(x, y)]
                if not xs:
                    continue
                for x in range(xs[0] + 1, xs[-1]):
                    if fr.get(x, y)[:3] == (0, 0, 0):
                        arm |= {(q, y) for q in range(xs[0] + 1, x)}
                        break
            remap(fr, ARM, lambda x, y: (x, y) in arm)
            remap(fr, VEST, lambda x, y: y < legs and (x, y) not in arm)
        remap(fr, GLOVE)
        remap(fr, {(24, 32, 32): c(30, 30, 36), (57, 57, 65): c(58, 58, 66), (156, 156, 156): c(92, 92, 100)})   # trousers
        # the headset: a black ear cup each side of the head, at ear height
        heads = [y for y in range(48) if any(fr.get(x, y)[:3] in SKIN for x in range(32))]
        if not heads:
            continue
        ey = min(heads) + 8
        row = [x for x in range(32) if fr.opaque(x, ey)]
        cup = ((0, 0, K), (1, 0, K), (2, 0, K), (0, 1, K), (1, 1, c(70, 70, 80)), (2, 1, K), (0, 2, K), (1, 2, c(40, 40, 48)),
               (2, 2, K), (1, 3, K))
        if fr.r in (0, 3):
            for x0 in (min(row) - 1, max(row) - 1):
                for dx, dy, p in cup:
                    fr.set(x0 + dx, ey + dy - 1, p)
        else:
            x0 = min(row) + int(0.74 * (max(row) - min(row))) - 1
            ey += 1
            for dx, dy, p in ((0, 0, K), (1, 0, K), (2, 0, K), (0, 1, K), (1, 1, c(84, 84, 96)), (2, 1, K), (0, 2, K),
                              (1, 2, K), (2, 2, K)):
                fr.set(x0 + dx, ey + dy, p)
    mirror_side(im)
    reoutline(im)
    return save(im, "snagem")


JOBS = {"snagem": snagem}


def splice_head(base, donor, rows=15):
    """The donor's head (its top `rows` rows, frame by frame) in place of the base's, top lined up."""
    for fb, fd in zip(frames(base), frames(donor)):
        for y in range(rows):
            for x in range(32):
                fb.set(x, fb.top + y, fd.get(x, fd.top + y))
    return base


def justy():
    """Justy, the Pre Gym's leader (XD pkx_seigi_0101): blue-violet hair with long bangs, a black turtleneck under a
    long off-white coat with a gold zip line, plum trousers. Base: Black 2's Scientist (b2_c73: the long white coat)
    with the head of Black 2's Ace Trainer (b2_c30: the same hair length, no glasses), the hair repainted."""
    im = splice_head(sheet("b2_c73"), sheet("b2_c30"))
    HAIR = {(49, 57, 90): c(44, 38, 92), (49, 123, 131): c(86, 78, 168), (65, 156, 172): c(116, 112, 204),
            (82, 189, 205): c(160, 158, 232)}
    for fr in frames(im):
        neck = fr.top + 15
        remap(fr, HAIR, lambda x, y: y < neck)
        remap(fr, {(213, 213, 230): c(222, 222, 214), (156, 148, 189): c(160, 160, 156), (255, 255, 255): c(246, 246, 238),
                   (98, 106, 123): c(120, 120, 116)}, lambda x, y: y >= neck)
        remap(fr, {(49, 106, 197): c(226, 196, 92), (32, 74, 123): c(168, 136, 52)}, lambda x, y: y >= neck)   # (the zip)
        # the collar: the turtleneck, black; the trousers, plum
        remap(fr, {(57, 65, 74): c(40, 36, 44), (24, 32, 49): c(24, 22, 28), (90, 106, 123): c(64, 60, 70)},
              lambda x, y: neck <= y < neck + 2)
        remap(fr, {(57, 65, 74): c(112, 52, 96), (24, 32, 49): c(72, 30, 62), (90, 106, 123): c(140, 76, 122)},
              lambda x, y: y >= neck + 2)
    reoutline(im)
    return save(im, "justy")


JOBS["justy"] = justy


def teacher():
    """Orre's Teacher class (Colosseum pkx_sensei_a1; Glais and Holen): purple hair tied back, pink glasses, a mustard
    jacket and skirt with navy trim, bare legs, navy shoes. Base: Black 2's woman scientist (b2_c74: glasses, long hair,
    a coat to the knee) repainted."""
    im = sheet("b2_c74")
    for fr in frames(im):
        neck = fr.top + 15
        remap(fr, {(41, 41, 65): c(88, 42, 116), (74, 74, 98): c(136, 74, 168), (131, 131, 164): c(184, 128, 212),
                   (8, 8, 8): c(46, 20, 62)})
        remap(fr, {(98, 106, 123): c(214, 88, 150)}, lambda x, y: y < neck)   # (the glasses' rims)
        remap(fr, {(213, 213, 230): c(214, 174, 46), (255, 255, 255): c(242, 212, 98), (156, 148, 189): c(162, 124, 26),
                   (98, 106, 123): c(110, 82, 18), (156, 49, 65): c(44, 56, 116), (82, 24, 32): c(30, 36, 82)},
              lambda x, y: y >= neck)
        # tied back: no long locks down the front; at the back and side only a ponytail to the shoulder blades
        HAIR = {(88, 42, 116), (136, 74, 168), (184, 128, 212), (46, 20, 62)}
        mid = (fr.left + fr.right) / 2
        for x, y, p in list(fr.cells()):
            if p[:3] not in HAIR:
                continue
            dy = y - fr.top
            if fr.r == 0:
                cut = dy >= 11 and (x <= 10 or x >= 21)
            elif fr.r == 3:
                cut = dy >= 15 and not (abs(x + 0.5 - mid) <= 2.5 and dy <= 20)
            else:
                back = max(q for q in range(32) if fr.opaque(q, y)) if fr.r == 1 else min(q for q in range(32) if fr.opaque(q, y))
                cut = dy >= 14 and not (dy <= 18 and abs(x - (back - 2 if fr.r == 1 else back + 2)) <= 1)
            if cut:
                inside = fr.opaque(x, y + 3) and any(fr.get(x, y + k)[:3] in ((214, 174, 46), (242, 212, 98), (162, 124, 26)) for k in (1, 2, 3))
                fr.set(x, y, c(214, 174, 46) if inside and dy >= 16 else CLEAR)
    reoutline(im)
    return save(im, "teacher")


JOBS["teacher"] = teacher


def splice_chin(base, donor, base_neck, donor_neck):
    """The donor's head in place of the base's, lined up at the chin: rows above `base_neck` (counted from each frame's
    top) cleared, then the donor's rows above `donor_neck` laid in, shifted so its neck meets the base's."""
    for fb, fd in zip(frames(base), frames(donor)):
        bt, dt = fb.top, fd.top
        for y in range(0, bt + base_neck):
            for x in range(32):
                fb.set(x, y, CLEAR)
        shift = (dt + donor_neck) - (bt + base_neck)
        for y in range(0, dt + donor_neck):
            for x in range(32):
                p = fd.get(x, y)
                if p[3]:
                    fb.set(x, y - shift, p)
    return base


def battlus():
    """Mt. Battle's master Battlus (XD pkx_battleyama_a1): a wild red mane, a tanned scarred face, a bead necklace, a
    pale muscled body with gold armbands, a long navy apron with a red line down the front, white trousers, bare feet.
    Base: Black 2's Black Belt (b2_c46: the build, bare feet) with the head of b2_c179 (the red spiked hair)."""
    im = splice_chin(sheet("b2_c46"), sheet("b2_c179"), 16, 18)
    for fr in frames(im):
        tops = [y for y in range(48) if any(fr.get(x, y)[:3] in ((205, 189, 172), (106, 98, 98)) for x in range(32))]
        neck = min(tops) if tops else fr.top + 16
        remap(fr, {(255, 213, 189): c(234, 180, 136), (213, 156, 115): c(190, 124, 84)}, lambda x, y: y < neck)
        remap(fr, {(205, 189, 172): c(224, 226, 230), (106, 98, 98): c(128, 132, 144), (156, 139, 123): c(178, 182, 192),
                   (255, 255, 255): c(250, 250, 252)}, lambda x, y: y >= neck)
        legs = [y for y in range(48) if fr.opaque(15, y)]
        if fr.r == 0:   # the apron: navy, a red line down its middle, from the waist over the gap between the legs
            for y in range(neck + 7, fr.bottom):
                lo, hi = (12, 19) if y < fr.bottom - 1 else (14, 17)
                for x in range(lo, hi + 1):
                    edge = x in (lo, hi) or y == fr.bottom - 1
                    fr.set(x, y, K if edge else c(200, 52, 60) if x in (15, 16) and y > neck + 8 else
                           c(60, 54, 120) if x in (lo + 1, hi - 1) else c(40, 36, 86))
            for x, col in ((13, c(200, 52, 60)), (15, c(70, 180, 170)), (16, c(200, 52, 60)), (18, c(70, 180, 170))):   # (the beads)
                if fr.opaque(x, neck + 1):
                    fr.set(x, neck + 1, col)
        elif fr.r == 3:
            for y in range(neck + 7, fr.bottom - 1):   # (the apron's ties and its back edge: a navy band at the waist)
                for x in range(12, 20):
                    if fr.opaque(x, y) and fr.get(x, y) != K and y <= neck + 7:
                        fr.set(x, y, c(40, 36, 86))
        else:
            front = min(x for x in range(32) if fr.opaque(x, neck + 9)) if fr.r == 1 else max(x for x in range(32) if fr.opaque(x, neck + 9))
            for y in range(neck + 7, fr.bottom - 1):
                for x in ((front + 1, front + 2) if fr.r == 1 else (front - 1, front - 2)):
                    if fr.opaque(x, y) and fr.get(x, y) != K:
                        fr.set(x, y, c(40, 36, 86))
        # gold armbands: the arms' band just under the shoulder
        for x in range(32):
            y = neck + 4
            if (fr.r in (0, 3) and (x <= 9 or x >= 22)) and fr.opaque(x, y) and fr.get(x, y) != K:
                fr.set(x, y, c(226, 186, 52))
    reoutline(im)
    return save(im, "battlus")


JOBS["battlus"] = battlus


def cipher_rd():
    """Cipher's R&D man (XD, model 48; The Models Resource's rip xd_cipher_rd): short brown hair, grey wraparound shades,
    a long white lab coat over a navy top, navy trousers. Base: Black 2's Scientist (b2_c73: the coat and glasses), his
    hair browned, the glasses made one dark visor, the trousers navy."""
    im = sheet("b2_c73")
    for fr in frames(im):
        neck = fr.top + 15
        remap(fr, {(57, 65, 74): c(104, 70, 44), (90, 106, 123): c(150, 108, 70), (24, 32, 49): c(62, 40, 26)},
              lambda x, y: y < neck)
        remap(fr, {(255, 255, 255): c(78, 88, 104)}, lambda x, y: neck - 6 <= y < neck)   # (the visor's lenses)
        remap(fr, {(57, 65, 74): c(40, 46, 74), (24, 32, 49): c(24, 28, 48), (90, 106, 123): c(64, 72, 104),
                   (49, 106, 197): c(40, 46, 74), (32, 74, 123): c(24, 28, 48)}, lambda x, y: y >= neck)
        # a glint on the visor: its top-left lens pixel
        vis = [(x, y) for x, y, p in fr.cells() if p[:3] == (78, 88, 104)]
        if vis:
            fr.set(*min(vis, key=lambda q: (q[1], q[0])), c(168, 184, 204))
    reoutline(im)
    return save(im, "cipher_rd")


def area_leader_m():
    """XD's Area Leader (man; models 31/34/35, also Super Trainers): swept red-brown hair, a long grey coat with a red
    zip line and a blue badge on the chest over a black top, black trousers. Base: Black 2's Ace Trainer (b2_c30, the
    long coat) repainted."""
    im = sheet("b2_c30")
    for fr in frames(im):
        neck = fr.top + 15
        remap(fr, {(49, 57, 90): c(70, 26, 22), (49, 123, 131): c(124, 46, 34), (65, 156, 172): c(162, 70, 50),
                   (82, 189, 205): c(198, 106, 78)}, lambda x, y: y < neck)
        remap(fr, {(74, 74, 74): c(46, 46, 52), (115, 115, 115): c(150, 150, 156), (255, 255, 255): c(196, 196, 202),
                   (230, 148, 0): c(176, 176, 182), (172, 98, 0): c(124, 124, 132), (123, 41, 24): c(28, 28, 34),
                   (255, 189, 57): c(80, 140, 210)}, lambda x, y: y >= neck)
        remap(fr, {(49, 57, 90): c(30, 30, 36), (49, 123, 131): c(52, 52, 60), (65, 156, 172): c(76, 76, 86),
                   (82, 189, 205): c(96, 96, 108)}, lambda x, y: y >= neck)
        if fr.r == 0:   # the zip: a red line down the middle of the coat
            for y in range(neck + 2, fr.bottom - 4):
                for x in (15, 16):
                    if fr.get(x, y)[:3] in ((176, 176, 182), (124, 124, 132), (150, 150, 156), (196, 196, 202)):
                        fr.set(x, y, c(186, 40, 40) if x == 15 else c(124, 26, 30))
    reoutline(im)
    return save(im, "area_leader_m")


def area_leader_f():
    """XD's Area Leader (woman; model 32, also Super Trainers): long straight crimson hair with bangs, a violet dress
    with a white collar and a lace hem, dark violet stockings, black shoes. Base: Black 2's young woman with long
    straight hair and a dress (b2_c53) repainted."""
    im = sheet("b2_c53")
    for fr in frames(im):
        neck = fr.top + 15
        legs = fr.bottom - 3
        hair = lambda x, y: y < legs
        remap(fr, {(65, 41, 57): c(150, 30, 48), (115, 90, 82): c(196, 58, 70), (148, 123, 115): c(228, 104, 106),
                   (41, 32, 41): c(88, 14, 30)}, hair)
        remap(fr, {(65, 41, 57): c(66, 40, 98), (115, 90, 82): c(96, 66, 134), (148, 123, 115): c(122, 92, 160),
                   (41, 32, 41): c(40, 24, 62)}, lambda x, y: y >= legs)
        remap(fr, {(180, 74, 74): c(196, 58, 70), (246, 123, 123): c(196, 58, 70), (106, 57, 57): c(150, 30, 48)},
              lambda x, y: y < neck)   # (her hair clip: the hair's own red)
        remap(fr, {(180, 74, 74): c(118, 88, 176), (246, 123, 123): c(156, 128, 210), (106, 57, 57): c(76, 54, 124),
                   (172, 189, 213): c(232, 232, 240)}, lambda x, y: y >= neck)
    reoutline(im)
    return save(im, "area_leader_f")


JOBS.update(cipher_rd=cipher_rd, area_leader_m=area_leader_m, area_leader_f=area_leader_f)


def exol():
    """Cipher Commander Exol (XD model 13, pkx_agent2_m_0101 - the big Cipher Peon build he shares with a few peons): a
    silver helmet with side wings whose visor hides the eyes, a black hood round the jaw, bulky silver armour over a
    black suit, a red scarf. Base: Black 2's Team Plasma grunt (b2_c98: the hood framing the face, the armoured suit),
    the hood made the helmet, the eyes and hair under a visor."""
    im = sheet("b2_c98")
    HOOD = {(197, 213, 230): c(218, 220, 226), (172, 189, 205): c(186, 188, 196), (139, 164, 180): c(150, 152, 162),
            (98, 131, 148): c(104, 106, 116), (32, 90, 106): c(52, 54, 62)}
    FACE = {(238, 90, 32), (164, 57, 16), (65, 65, 49), (255, 213, 189), (213, 156, 115), (123, 74, 49), (172, 189, 213),
            (255, 255, 255)}
    BLACK = {(139, 164, 180): c(58, 58, 66), (98, 131, 148): c(38, 38, 44), (197, 213, 230): c(84, 84, 94),
             (172, 189, 205): c(70, 70, 80), (32, 90, 106): c(26, 26, 30), (65, 65, 49): c(26, 26, 30)}
    for fr in frames(im):
        t = fr.top
        neck = t + 16
        # the visor: over the hair and eyes (the face's top rows), silver with a dark lower lip
        for x, y, p in list(fr.cells()):
            dy = y - t
            eye = p[:3] == (32, 90, 106) and dy == 12 and 11 <= x <= 20 and fr.r != 3
            if (p[:3] in FACE or eye) and 7 <= dy <= 12 and p != K:
                fr.set(x, y, c(52, 54, 62) if dy == 12 else c(204, 206, 214) if dy == 8 else c(178, 180, 190))
        for x, y, p in list(fr.cells()):   # (the Plasma badge's black lines on the hood: smoothed into the helmet)
            if p == K and 1 <= y - t <= 6 and fr.opaque(x - 1, y) and fr.opaque(x + 1, y) and fr.opaque(x, y - 1) and fr.opaque(x, y + 1):
                fr.set(x, y, c(172, 189, 205))
        if fr.r == 0:   # (a stern mouth)
            for x in (15, 16):
                if fr.get(x, t + 14)[:3] == (255, 213, 189):
                    fr.set(x, t + 14, c(150, 84, 60))
        # the hood beside the jaw: black; the rest of the hood, silver
        side = (lambda x, y: x <= 10 or x >= 21) if fr.r == 0 else (lambda x, y: False)
        remap(fr, BLACK, lambda x, y: t + 8 <= y < neck and side(x, y))
        remap(fr, HOOD, lambda x, y: y < neck)
        # the body: silver armour on the chest and shoulders, black arms and legs
        arms = (lambda x, y: x <= 11 or x >= 20) if fr.r in (0, 3) else (lambda x, y: False)
        legs = lambda x, y: y >= fr.bottom - 3
        remap(fr, BLACK, lambda x, y: y >= neck and (arms(x, y) or legs(x, y)))
        remap(fr, {(172, 189, 213): c(178, 180, 190), (255, 255, 255): c(232, 234, 240)}, lambda x, y: y >= neck and (arms(x, y) or legs(x, y)))
        remap(fr, {(172, 189, 213): c(58, 58, 66), (255, 255, 255): c(84, 84, 94)}, lambda x, y: legs(x, y))
        remap(fr, {(172, 189, 213): c(178, 180, 190), (255, 255, 255): c(232, 234, 240)}, lambda x, y: y >= neck)
        remap(fr, HOOD, lambda x, y: y >= neck)
        # the red scarf: round the neck, its tail down his back
        for x in range(32):
            if fr.opaque(x, neck) and fr.get(x, neck) != K and 11 <= x <= 20:
                fr.set(x, neck, c(196, 40, 44))
        if fr.r == 3:
            for y in range(neck + 1, neck + 7):
                for x in (13, 14):
                    if fr.opaque(x, y):
                        fr.set(x, y, c(196, 40, 44) if x == 13 else c(140, 24, 30))
    reoutline(im)
    return save(im, "exol")


JOBS["exol"] = exol


def chobin():
    """Chobin, Dr. Kaminko's aide (XD pkx_chopper / The Models Resource's xd_chobin): short and round, a big blue
    side-swept mop of hair, huge round swirl glasses, a yellow bow tie, a long white lab coat, teal trousers, red shoes.
    Base: Black 2's round, stocky man (b2_c27: the big head of hair, the short round body) repainted, the glasses
    drawn over his eyes in Black 2's own line style."""
    im = sheet("b2_c27")
    LENS = [".##.", "#wg#", "#gw#", ".##."]
    for fr in frames(im):
        neck = fr.top + 16
        remap(fr, {(106, 65, 32): c(46, 96, 172), (131, 82, 49): c(72, 128, 204), (156, 98, 65): c(116, 168, 230),
                   (65, 49, 32): c(26, 52, 112)}, lambda x, y: y < neck)
        low = fr.bottom
        remap(fr, {(32, 82, 65): c(232, 232, 238), (49, 115, 90): c(252, 252, 255), (24, 49, 41): c(168, 168, 182),
                   (74, 106, 156): c(222, 222, 230), (41, 65, 98): c(172, 172, 186), (172, 172, 172): c(252, 252, 255)},
              lambda x, y: neck <= y < low - 1)
        remap(fr, {(74, 106, 156): c(44, 150, 140), (41, 65, 98): c(26, 104, 98), (255, 255, 255): c(70, 180, 168),
                   (172, 172, 172): c(70, 180, 168), (32, 82, 65): c(44, 150, 140)}, lambda x, y: y == low - 1)
        remap(fr, {(131, 82, 49): c(196, 44, 44), (123, 74, 49): c(140, 26, 30), (65, 49, 32): c(110, 20, 24)},
              lambda x, y: y >= low - 1)
        if fr.r == 0:   # (the bow tie)
            for x, col in ((14, c(240, 202, 44)), (15, c(196, 150, 20)), (16, c(196, 150, 20)), (17, c(240, 202, 44))):
                if fr.opaque(x, neck):
                    fr.set(x, neck, col)
        pal = {"#": K, "w": c(246, 246, 252), "g": c(140, 150, 184)}
        ey = fr.top + 12   # (this sheet's eyes: one black pixel each, white beside it)
        eyes = [x for x in range(2, 30) if fr.get(x, ey) == K and fr.opaque(x - 1, ey) and fr.opaque(x + 1, ey)
                and (fr.get(x - 1, ey)[:3] in ((255, 213, 189), (255, 255, 255)) or fr.get(x + 1, ey)[:3] in ((255, 213, 189), (255, 255, 255)))]
        if fr.r == 3 or not eyes:
            continue
        if fr.r == 0:
            spots = [eyes[0] - 2, eyes[-1] - 1]
        else:
            spots = [eyes[0] - 2] if fr.r == 1 else [eyes[-1] - 1]
        for x0 in spots:
            for j, line in enumerate(LENS):
                for i, ch in enumerate(line):
                    if ch != ".":
                        fr.set(x0 + i, ey - 2 + j, pal[ch])
    reoutline(im)
    return save(im, "chobin")


JOBS["chobin"] = chobin


def zook():
    """Thug Zook (XD model 23 / The Models Resource's xd_zook): a muscled tough, a blond flat-top, a red T-shirt with a
    white zigzag across the chest, dark red and black shorts, wristbands, boots. Base: Black 2's basketball player
    (b2_c133: the muscled arms and build), lighter-skinned, the vest made a red T-shirt."""
    im = sheet("b2_c133")
    for fr in frames(im):
        neck = fr.top + 15
        waist = fr.top + 23
        remap(fr, {(82, 49, 41): c(214, 184, 92), (49, 32, 32): c(150, 118, 50)}, lambda x, y: y < neck)
        for x, y, p in list(fr.cells()):   # (the flat top catches the light)
            if p[:3] == (214, 184, 92) and y - fr.top <= 3:
                fr.set(x, y, c(242, 222, 140))
        remap(fr, {(205, 139, 106): c(250, 212, 170), (180, 98, 65): c(232, 176, 128),
                   (123, 65, 32): c(178, 112, 70), (172, 189, 213): c(250, 212, 170)}, lambda x, y: y < neck)
        remap(fr, {(82, 49, 41): c(150, 92, 58), (205, 139, 106): c(250, 212, 170), (180, 98, 65): c(232, 176, 128),
                   (123, 65, 32): c(178, 112, 70)}, lambda x, y: y >= neck)
        remap(fr, {(57, 180, 57): c(212, 50, 46), (32, 139, 32): c(156, 30, 32), (32, 65, 24): c(96, 18, 22),
                   (205, 205, 57): c(184, 38, 40), (139, 148, 57): c(128, 24, 28)}, lambda x, y: y < waist)
        remap(fr, {(57, 180, 57): c(150, 32, 38), (32, 139, 32): c(64, 22, 26), (32, 65, 24): c(30, 12, 14),
                   (205, 205, 57): c(150, 32, 38), (139, 148, 57): c(64, 22, 26)}, lambda x, y: y >= waist)
        if fr.r in (0, 3):   # (short sleeves over the shoulders)
            for x, y, p in list(fr.cells()):
                if neck + 1 <= y <= neck + 3 and (x <= 10 or x >= 21) and p[:3] in ((232, 176, 128), (250, 212, 170), (178, 112, 70), (150, 92, 58)):
                    fr.set(x, y, c(212, 50, 46) if p[:3] in ((250, 212, 170), (232, 176, 128)) else c(156, 30, 32))
        if fr.r == 0:   # (the zigzag)
            for x, y in ((12, 4), (13, 3), (14, 2), (15, 3), (16, 4), (17, 3), (18, 2), (19, 3)):
                if fr.opaque(x, neck + y) and fr.get(x, neck + y) != K:
                    fr.set(x, neck + y, c(246, 246, 246))
    reoutline(im)
    return save(im, "zook")


JOBS["zook"] = zook


def agnol():
    """Deep King Agnol (Colosseum; The Models Resource's colo_agnol): a big wrestler, dark purple hair slicked back to
    the shoulders, purple paint round the eyes, a fishnet shirt under an open studded purple vest, a gold belt, purple
    trousers, white boots. Base: Black 2's basketball player (b2_c133: the build and bare arms), the vest's middle made
    the fishnet, its sides the purple vest."""
    im = sheet("b2_c133")
    NET = (c(210, 150, 104), c(156, 98, 62))
    for fr in frames(im):
        neck = fr.top + 15
        waist = fr.top + 23
        remap(fr, {(82, 49, 41): c(86, 40, 120), (49, 32, 32): c(52, 22, 78)}, lambda x, y: y < neck)
        for x, y, p in list(fr.cells()):   # (slick: a sheen along the top)
            if p[:3] == (86, 40, 120) and y - fr.top <= 2:
                fr.set(x, y, c(132, 82, 170))
        remap(fr, {(82, 49, 41): c(120, 62, 36)}, lambda x, y: y >= neck)
        # the vest: purple at the sides and shoulders, the fishnet between
        mid = lambda x, y: 13 <= x <= 18 if fr.r == 0 else False
        for x, y, p in list(fr.cells()):
            if p[:3] in ((57, 180, 57), (32, 139, 32), (32, 65, 24), (205, 205, 57), (139, 148, 57)) and y < waist:
                if fr.r == 0 and mid(x, y):
                    fr.set(x, y, NET[(x + y) % 2])
                else:
                    dark = p[:3] in ((32, 65, 24), (32, 139, 32), (139, 148, 57))
                    fr.set(x, y, c(84, 30, 128) if dark else c(128, 60, 176))
        if fr.r == 0:   # (the vest's studs)
            for x in (12, 19):
                if fr.get(x, neck + 4)[:3] in ((84, 30, 128), (128, 60, 176)):
                    fr.set(x, neck + 4, c(214, 214, 224))
        # the gold belt, then purple trousers and white boots
        for x in range(32):
            if fr.opaque(x, waist) and fr.get(x, waist) != K:
                fr.set(x, waist, c(206, 180, 56))
        remap(fr, {(57, 180, 57): c(98, 44, 140), (32, 139, 32): c(70, 28, 104), (32, 65, 24): c(44, 16, 68),
                   (205, 205, 57): c(98, 44, 140), (139, 148, 57): c(70, 28, 104)}, lambda x, y: y > waist)
        remap(fr, {(41, 41, 41): c(226, 226, 220)}, lambda x, y: y >= fr.bottom - 2)
        # long hair down the back of the neck (back and side views)
        if fr.r != 0:
            for y in range(neck, neck + 3):
                xs = [x for x in range(32) if fr.opaque(x, y)]
                if not xs:
                    continue
                if fr.r == 3:
                    span = range(12, 20)
                else:
                    edge = max(xs) if fr.r == 1 else min(xs)
                    span = range(edge - 3, edge + 1) if fr.r == 1 else range(edge, edge + 4)
                for x in span:
                    if fr.opaque(x, y) and fr.get(x, y) != K:
                        fr.set(x, y, c(86, 40, 120) if y < neck + 2 else c(52, 22, 78))
        # face paint: purple at the eyes' outer corners
        if fr.r != 3:
            ey = [(x, y) for x, y, p in fr.cells() if p == K and fr.top + 9 <= y <= fr.top + 13 and fr.get(x - 1, y)[3]
                  and fr.get(x + 1, y)[3] and fr.get(x, y - 1)[:3] in ((250, 212, 170), (232, 176, 128))]
            for x, y in ey:
                for dx in (-1, 1):
                    q = fr.get(x + dx, y - 1)
                    if q[:3] in ((250, 212, 170), (232, 176, 128)):
                        fr.set(x + dx, y - 1, c(120, 50, 150))
        remap(fr, {(205, 139, 106): c(238, 186, 140), (180, 98, 65): c(212, 150, 104), (123, 65, 32): c(156, 98, 62),
                   (172, 189, 213): c(238, 186, 140)})
    reoutline(im)
    return save(im, "agnol")


JOBS["agnol"] = agnol


def cail():
    """Rogue Cail (XD model 58; The Models Resource's colo_cail): shaggy green hair with bangs, orange goggles pushed up
    on the head, a black bodysuit with orange panels at the shoulders and knees, black gloves. Base: Black 2's young man
    with long bangs (b2_c178) repainted, the goggles laid across his hair."""
    im = sheet("b2_c178")
    OR, ORD = c(236, 152, 40), c(176, 98, 24)
    for fr in frames(im):
        neck = fr.top + 15
        remap(fr, {(98, 148, 222): c(150, 212, 92), (90, 115, 172): c(98, 172, 66), (57, 65, 131): c(58, 120, 46),
                   (41, 41, 98): c(30, 76, 32)}, lambda x, y: y < neck)
        remap(fr, {(255, 255, 255): c(66, 66, 80), (172, 189, 213): c(52, 52, 64), (82, 82, 82): c(40, 40, 50),
                   (57, 57, 57): c(30, 30, 38), (41, 41, 41): c(22, 22, 28), (205, 189, 32): OR, (57, 65, 131): c(40, 40, 50),
                   (41, 41, 98): c(30, 30, 38), (90, 115, 172): c(52, 52, 64), (98, 148, 222): c(66, 66, 80)},
              lambda x, y: y >= neck)
        remap(fr, {(255, 213, 189): c(48, 48, 58), (213, 156, 115): c(30, 30, 38), (123, 74, 49): c(22, 22, 28)},
              lambda x, y: y >= neck + 3)   # (gloves, boots)
        if fr.r in (0, 3):   # (orange at the shoulders and the knees)
            for x, y, p in list(fr.cells()):
                if p != K and ((neck + 1 <= y <= neck + 2 and (x <= 10 or x >= 21)) or y == fr.bottom - 2):
                    fr.set(x, y, OR if y != fr.bottom - 2 or x % 2 else ORD)
        # the goggles: an orange band across the hair, two dark lenses in front
        gy = fr.top + 3
        hx = [x for x in range(32) if fr.opaque(x, gy) and fr.get(x, gy) != K]
        for x in hx:
            fr.set(x, gy, OR)
            if fr.opaque(x, gy + 1) and fr.get(x, gy + 1) != K:
                fr.set(x, gy + 1, ORD)
        if hx and fr.r != 3:
            lens = [hx[1] + 1, hx[-2] - 2] if fr.r == 0 else ([hx[1]] if fr.r == 1 else [hx[-2] - 1])
            for x0 in lens:
                fr.set(x0, gy, c(70, 44, 24))
                fr.set(x0 + 1, gy, c(150, 200, 220))
                for dx in (0, 1):
                    if fr.get(x0 + dx, gy + 1) != K:
                        fr.set(x0 + dx, gy + 1, c(46, 30, 18))
    reoutline(im)
    return save(im, "cail")


JOBS["cail"] = cail


if __name__ == "__main__":
    for who in sys.argv[1:] or list(JOBS):
        print(JOBS[who]())
