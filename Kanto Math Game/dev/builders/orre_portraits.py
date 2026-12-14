"""Orre battle pictures repainted from existing ones to Colosseum's and XD's own models (sprites branch 12-13; the
model renders: kanto_handoff/orre_rom_tools/hsd.py + render_obj.py). Same rules as the walking sheets
(orre_walkers.py): an existing picture with a like body, recoloured and edited, nothing drawn from scratch.

    python dev/builders/orre_portraits.py            all
    python dev/builders/orre_portraits.py teacher    some
Writes assets/graphics/sprites/trainers/orre_g5_<who>.png.
"""
import os
import sys

from PIL import Image

T = os.path.join("assets", "graphics", "sprites", "trainers")
K = (0, 0, 0, 255)


def c(r, g, b):
    return (r, g, b, 255)


def load(name):
    return Image.open(os.path.join(T, name)).convert("RGBA")


def save(im, who):
    p = os.path.join(T, "orre_g5_%s.png" % who)
    im.save(p)
    return p


def remap(im, mapping, where=lambda x, y: True):
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            p = px[x, y]
            if p[3] and p[:3] in mapping and where(x, y):
                q = mapping[p[:3]]
                px[x, y] = q if len(q) == 4 else q + (255,)


def teacher():
    """Orre's Teacher (Colosseum pkx_sensei_a1): HGSS's Teacher (teacher.png: a woman in a jacket and skirt with a
    school bag) with the model's purple hair, mustard jacket and skirt, navy bow and shoes, pink glasses."""
    im = load("teacher.png")
    HAIR = {(74, 65, 32): c(86, 42, 116), (115, 90, 57): c(140, 80, 172), (98, 74, 57): c(112, 60, 146)}
    remap(im, HAIR, lambda x, y: y < 26 and x < 54)
    JACKET = {(98, 74, 57): c(196, 156, 40), (57, 41, 32): c(138, 102, 18), (74, 65, 32): c(160, 122, 24),
              (115, 90, 57): c(222, 186, 66)}
    remap(im, JACKET, lambda x, y: 26 <= y < 72 and x < 50)
    remap(im, {(123, 74, 90): c(160, 122, 24)}, lambda x, y: 26 <= y < 72 and 28 <= x < 50)
    SKIRT = {(106, 106, 131): c(216, 178, 56), (90, 82, 106): c(182, 142, 36), (57, 57, 74): c(134, 100, 20)}
    remap(im, SKIRT, lambda x, y: 44 <= y < 72 and x < 48)
    remap(im, {(57, 57, 74): c(40, 52, 112), (90, 82, 106): c(60, 74, 140)}, lambda x, y: 26 <= y < 44 and 34 <= x < 48)   # (the bow)
    remap(im, {(98, 74, 57): c(36, 44, 96), (57, 41, 32): c(24, 28, 64), (74, 65, 32): c(36, 44, 96),
               (115, 90, 57): c(58, 70, 136)}, lambda x, y: y >= 72)   # (navy shoes)
    # pink glasses: a rim round each eye and a bridge between
    px = im.load()
    rim = c(214, 88, 150)
    for x0, x1 in ((34, 37), (40, 43)):
        for x in range(x0, x1 + 1):
            for y in (18, 21):
                if px[x, y][3]:
                    px[x, y] = rim
        for y in (19, 20):
            for x in (x0, x1):
                if px[x, y][3] and px[x, y][:3] != (0, 0, 0):
                    px[x, y] = rim
    for x in (38, 39):
        px[x, 19] = rim
    return save(im, "teacher")


JOBS = {"teacher": teacher}

def exol():
    """Cipher Commander Exol (XD pkx_agent2_m_0101): Colosseum's Cipher Peon picture (orre_cipher_peon.png: the same
    winged helmet, visor, armour and scarf) in the XD model's colours - silver armour, a red scarf, the black suit kept."""
    im = load("orre_cipher_peon.png")
    remap(im, {(109, 110, 119): c(196, 198, 208), (90, 89, 96): c(154, 156, 168), (86, 79, 96): c(140, 142, 154),
               (177, 182, 191): c(238, 240, 246), (86, 91, 99): c(154, 156, 168),
               (87, 99, 178): c(204, 46, 50), (58, 48, 104): c(132, 24, 32)})
    return save(im, "exol")


JOBS["exol"] = exol


def justy():
    """Justy, the Pre Gym's leader (XD pkx_seigi_0101: a young man, blue-violet hair, an off-white coat with a gold zip,
    plum trousers, dark shoes): HGSS's Ace Trainer (acetrainer_m.png: a young man in a zipped jacket) repainted."""
    im = load("acetrainer_m.png")
    remap(im, {(65, 74, 106): c(120, 116, 210), (49, 49, 82): c(86, 78, 170), (32, 32, 49): c(46, 38, 100)},
          lambda x, y: y < 24)
    remap(im, {(197, 74, 65): c(240, 240, 232), (148, 57, 90): c(206, 206, 196), (90, 41, 41): c(150, 150, 140),
               (189, 49, 49): c(240, 240, 232), (139, 65, 57): c(206, 206, 196), (139, 131, 139): c(222, 190, 86),
               (255, 255, 255): c(246, 222, 130)}, lambda x, y: 24 <= y < 48)
    remap(im, {(65, 74, 106): c(122, 60, 106), (49, 49, 82): c(86, 38, 76), (32, 32, 49): c(52, 20, 46)},
          lambda x, y: y >= 46)
    remap(im, {(197, 74, 65): c(84, 60, 48), (148, 57, 90): c(62, 44, 36), (90, 41, 41): c(40, 28, 22),
               (189, 49, 49): c(84, 60, 48), (139, 65, 57): c(62, 44, 36)}, lambda x, y: y >= 66)
    return save(im, "justy")


JOBS["justy"] = justy


def battlus():
    """Mt. Battle's master Battlus (XD pkx_battleyama_a1: a wild red mane, a tanned face, a pale muscled body, a navy
    apron with a red line, white trousers, bare feet): the fan game's Bodybuilder (orre_bodybuilder.png: the same
    muscled build and pose) repainted - the face kept tan, the body and vest the model's pale grey, the shorts his apron."""
    im = load("orre_bodybuilder.png")
    HAIR = {(96, 51, 58): c(168, 30, 40), (129, 49, 51): c(214, 50, 54), (81, 31, 31): c(110, 18, 26),
            (155, 86, 66): c(238, 92, 80)}
    head = lambda x, y: y < 34
    remap(im, HAIR, head)
    remap(im, {(255, 188, 137): c(236, 180, 134), (198, 129, 89): c(188, 122, 80)}, head)
    hands = lambda x, y: (x < 34 or x > 126) or y > 134
    remap(im, {(255, 188, 137): c(236, 180, 134), (198, 129, 89): c(188, 122, 80)}, lambda x, y: not head(x, y) and hands(x, y))
    BODY = {(255, 188, 137): c(232, 234, 238), (198, 129, 89): c(180, 184, 194), (86, 48, 32): c(98, 102, 116),
            (234, 126, 44): c(214, 216, 224), (186, 92, 48): c(164, 168, 180), (96, 51, 58): c(120, 124, 138),
            (155, 86, 66): c(150, 154, 166), (129, 49, 51): c(120, 124, 138), (81, 31, 31): c(80, 84, 96)}
    remap(im, BODY, lambda x, y: not head(x, y) and not hands(x, y))
    remap(im, {(234, 126, 44): c(236, 180, 134), (186, 92, 48): c(188, 122, 80)}, lambda x, y: y > 134)   # (bare feet)
    remap(im, {(234, 126, 44): c(214, 216, 224), (186, 92, 48): c(164, 168, 180)})   # (the shoulders)
    remap(im, {(28, 74, 61): c(46, 40, 100), (18, 48, 39): c(28, 24, 68)})   # (the apron)
    px = im.load()
    xs = [x for x in range(160) for y in range(70, 110) if px[x, y][:3] == (46, 40, 100)]
    if xs:   # (the apron's red line down its middle)
        mx = (min(xs) + max(xs)) // 2
        for y in range(76, 110):
            for x in (mx, mx + 1):
                if px[x, y][:3] in ((46, 40, 100), (28, 24, 68)):
                    px[x, y] = c(204, 52, 58)
    return save(im, "battlus")


JOBS["battlus"] = battlus


if __name__ == "__main__":
    for who in sys.argv[1:] or list(JOBS):
        print(JOBS[who]())
