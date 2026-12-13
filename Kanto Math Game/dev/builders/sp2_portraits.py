"""python dev/builders/sp2_portraits.py [names] : SP2's battle pictures repainted from Black 2 pictures (12-13).

The method (Jordan 12-13): a Black 2 picture of a similar body, repainted to the real game's look (Bulbapedia's VS
pictures), with faces and small parts by hand; pairs laid out side by side at the 80 x 80 pictures' pixel size.
  daring_couple : Galar's Daring Couple (Shield): a waistcoat-and-tie man with a goatee (Black 2's Rich Boy) and a
                  woman in a red off-shoulder top, black belt and jeans (Black 2's Beauty). -> g5_daring_couple.png"""
import os
import sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
T = os.path.join(ROOT, "assets", "graphics", "sprites", "trainers")
OUT = (0, 0, 0)


def pic(name):
    return Image.open(os.path.join(T, name + ".png")).convert("RGBA")


def recolour(im, mapping, where=lambda x, y: True):
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            p = px[x, y]
            if p[3] and p[:3] in mapping and where(x, y):
                px[x, y] = mapping[p[:3]] + (255,)
    return im


def setpx(im, pts, col):
    for x, y in pts:
        im.putpixel((x, y), col + (255,))


def erase(im, pred):
    """Clears the pixels pred(x, y) picks, then outlines the cut edge in black."""
    px = im.load()
    gone = [(x, y) for y in range(im.height) for x in range(im.width) if px[x, y][3] and pred(x, y)]
    for x, y in gone:
        px[x, y] = (0, 0, 0, 0)
    for x, y in gone:
        for dx, dy in ((0, 1), (1, 0), (-1, 0), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < im.width and 0 <= ny < im.height and px[nx, ny][3] and px[nx, ny][:3] != OUT:
                px[nx, ny] = OUT + (255,)
    return im


def pair(back, front, dx_back, dx_front, w=112):
    out = Image.new("RGBA", (w, 80))
    out.alpha_composite(back, (dx_back, 0))
    out.alpha_composite(front, (dx_front, 0))
    return out


# ---------------------------------------------------------------------------------------------------- Daring Couple
def daring_man():
    im = pic("b2_rich_boy")
    HAIR = {(98, 65, 74): (49, 49, 57), (139, 106, 82): (82, 82, 90), (82, 49, 41): (24, 24, 32)}
    recolour(im, HAIR, lambda x, y: y <= 22)
    recolour(im, {(222, 164, 131): (82, 82, 90), (197, 131, 106): (49, 49, 57)}, lambda x, y: y <= 12)  # hair shine
    setpx(im, [(46, 20), (47, 21), (48, 21), (49, 21), (50, 20), (47, 20)], (49, 49, 57))      # the goatee
    SLEEVE = {(205, 197, 205): (238, 246, 246), (172, 148, 164): (189, 189, 205), (90, 82, 115): (123, 123, 148)}
    LEGS = {(205, 197, 205): (66, 74, 74), (172, 148, 164): (41, 49, 49), (90, 82, 115): (24, 28, 28),
            (238, 246, 246): (98, 106, 106)}
    body = lambda x, y: 23 <= y <= 47 and 43 <= x <= 57 and not (28 <= y <= 38 and x >= 55)
    recolour(im, SLEEVE, lambda x, y: 23 <= y <= 47 and not body(x, y))
    recolour(im, LEGS, lambda x, y: y >= 48)
    px = im.load()
    for y in range(23, 48):                         # the waistcoat, with a V of white shirt and a red tie down it
        for x in range(43, 58):
            p = px[x, y]
            if not p[3] or p[:3] == OUT or not body(x, y):
                continue
            half = max(0, 3 - (y - 23) // 3)
            if y <= 32 and abs(x - 49) <= half:
                px[x, y] = ((205, 49, 49) if x == 49 and y >= 24 else (238, 246, 246)) + (255,)
            elif y <= 32 and abs(x - 49) == half + 1:
                px[x, y] = (180, 41, 41, 255)       # the waistcoat's red piping
            else:
                lum = sum(p[:3])
                px[x, y] = ((57, 106, 90) if lum > 560 else (33, 74, 62) if lum > 380 else (16, 41, 33)) + (255,)
    return im


def daring_woman():
    """Black 2's Beauty's body; the head is Black 2's Waitress's (her full wavy bob, the maid cap turned to hair),
    as the model's curly bob."""
    im = pic("b2_beauty")
    erase(im, lambda x, y: y <= 21)
    head = pic("b2_waitress")
    CAP = {(255, 255, 255): (139, 90, 57), (189, 189, 197): (98, 57, 41), (131, 131, 139): (66, 41, 33),
           (90, 82, 82): (41, 24, 24)}
    HAIR = {(139, 90, 57): (98, 57, 41), (82, 65, 57): (66, 41, 33), (57, 41, 41): (41, 24, 24)}
    recolour(head, HAIR)
    recolour(head, CAP, lambda x, y: y <= 11)
    hp = head.load()
    HC = set(HAIR.values()) | set(CAP.values())
    for y in range(3, 10):                          # the cap's band line goes, inside the hair
        for x in range(40, 63):
            if hp[x, y][3] and hp[x, y][:3] == (41, 24, 24) and hp[x, y - 1][:3] in HC and hp[x, y + 1][:3] in HC \
                    and hp[x, y - 1][3] and hp[x, y + 1][3]:
                hp[x, y] = (66, 41, 33, 255)
    for y in range(2, 22):
        for x in range(40, 63):
            p = hp[x, y]
            if p[3] and p[:3] not in ((238, 172, 90), (197, 131, 57)):          # (not the dress's collar)
                im.putpixel((x - 13, y), p)
    SKIN = {(255, 222, 213): (213, 156, 115), (255, 213, 189): (213, 156, 115), (213, 164, 131): (180, 123, 82),
            (222, 164, 123): (180, 123, 82), (189, 123, 98): (148, 90, 57), (123, 74, 90): (98, 57, 41)}
    recolour(im, SKIN)
    recolour(im, {(222, 82, 90): (189, 57, 74)})                                                # lips
    recolour(im, {(0, 106, 205): (230, 189, 57), (49, 74, 90): (189, 139, 41)},
              lambda x, y: 34 <= y <= 38 and x <= 41)                                           # gold bangles
    TOP = {(0, 106, 205): (213, 57, 74), (49, 74, 90): (148, 33, 49), (49, 49, 57): (98, 24, 33)}
    recolour(im, TOP, lambda x, y: 22 <= y <= 38)
    JEANS = {(0, 106, 205): (74, 106, 172), (49, 74, 90): (49, 66, 115), (49, 49, 57): (33, 41, 82)}
    recolour(im, JEANS, lambda x, y: y >= 45)
    setpx(im, [(40, 41), (41, 41), (40, 42), (41, 42)], (230, 189, 57))                         # the belt's gold ring
    return im


def daring_couple():
    pair(daring_man(), daring_woman(), -14, 36).save(os.path.join(T, "g5_daring_couple.png"))


JOBS = {"daring_couple": daring_couple}

if __name__ == "__main__":
    for n in sys.argv[1:] or JOBS:
        JOBS[n]()
        print("written", n)
