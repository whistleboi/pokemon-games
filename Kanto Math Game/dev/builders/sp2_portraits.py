"""python dev/builders/sp2_portraits.py [names] : SP2's battle pictures repainted from Black 2 pictures (12-13).

The method (Jordan 12-13): a Black 2 picture of a similar body, repainted to the real game's look (Bulbapedia's VS
pictures), with faces and small parts by hand; pairs laid out side by side at the 80 x 80 pictures' pixel size.
  daring_couple : Galar's Daring Couple (Shield): a waistcoat-and-tie man with a goatee (Black 2's Office Worker) and a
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
    """Black 2's Office Worker: his waistcoat, tie and white shirtsleeves are the model's; the waistcoat goes dark
    green with red piping, the tie red, a goatee on the chin."""
    im = pic("b2_clerk_m")
    recolour(im, {(90, 90, 106): (49, 49, 57), (156, 156, 172): (82, 82, 98), (49, 57, 57): (24, 24, 32)},
             lambda x, y: y <= 14)                   # (his grey hair dark, as the model's)
    px = im.load()
    VEST = {(82, 65, 115): (49, 98, 82), (41, 32, 49): (24, 57, 49)}
    SHIRT = {(238, 238, 255), (197, 197, 222), (156, 156, 172)}
    recolour(im, {(156, 123, 57): (205, 49, 49), (98, 65, 57): (139, 33, 33)}, lambda x, y: 20 <= y <= 40 and 32 <= x <= 40)
    for y in range(20, 45):
        for x in range(im.width):
            p = px[x, y]
            if p[3] and p[:3] == (82, 65, 115) and any(px[x + dx, y][:3] in SHIRT and px[x + dx, y][3]
                                                       for dx in (-1, 1)) and y <= 32 and 30 <= x <= 42:
                px[x, y] = (180, 41, 41, 255)        # the piping, where the waistcoat meets the shirt
    recolour(im, VEST, lambda x, y: 20 <= y <= 44)
    recolour(im, {(82, 65, 115): (49, 57, 57), (57, 57, 74): (41, 49, 49)}, lambda x, y: y >= 45)
    setpx(im, [(36, 20), (37, 20), (38, 20), (37, 21)], (41, 41, 49))                  # the goatee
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
    pair(daring_man(), daring_woman(), -8, 36).save(os.path.join(T, "g5_daring_couple.png"))


# ------------------------------------------------------------------------------------------------- Team Flare Admins
WHITE = (238, 238, 246)
WHITE2 = (197, 197, 213)
WHITE3 = (148, 148, 164)
RED, RED2, RED3 = (230, 66, 57), (172, 41, 41), (106, 24, 33)
GOLD, GOLD2 = (238, 197, 74), (189, 139, 41)


LENS, LENS2, FRAME = (227, 75, 37), (179, 54, 23), (41, 41, 41)   # (Xerosic's own glasses, xerosic.png: Jordan 12-13)


def visor(im, eyes, cy):
    """Team Flare's red glasses as round lenses, one centred on each eye (eyes: the two eye centres' x, cy the eye
    row), in Xerosic's colours: a dark frame, orange-red lenses darker below, a bridge between."""
    for cx in eyes:
        for x in range(cx - 1, cx + 2):
            im.putpixel((x, cy - 1), FRAME + (255,))
            im.putpixel((x, cy), LENS + (255,))
            im.putpixel((x, cy + 1), LENS2 + (255,))
            im.putpixel((x, cy + 2), FRAME + (255,))
        for x in (cx - 2, cx + 2):
            im.putpixel((x, cy), FRAME + (255,))
            im.putpixel((x, cy + 1), FRAME + (255,))
    for x in range(min(eyes) + 3, max(eyes) - 2):
        im.putpixel((x, cy), FRAME + (255,))


def flare_admin_m():
    """X's male Admin: Black 2's Office Worker in a white suit with gold trim, a red shirt, red gloves, bald, the
    red visor."""
    im = pic("b2_clerk_m")
    px = im.load()
    SKIN = (255, 213, 189), (255, 230, 213), (222, 164, 123)
    recolour(im, {(90, 90, 106): SKIN[0], (156, 156, 172): SKIN[1], (49, 57, 57): SKIN[2], (98, 65, 57): SKIN[2]},
              lambda x, y: y <= 13)                                                     # bald
    head = [(x, y) for y in range(0, 12) for x in range(im.width) if px[x, y][3] and px[x, y][:3] != OUT]
    for x, y in head:                                # (one smooth scalp: lit top-left, shaded at the right and back)
        right = px[x + 1, y][:3] == OUT or px[x + 2, y][:3] == OUT
        lit = px[x - 2, y][:3] == OUT or px[x, y - 2][:3] == OUT or not px[x, y - 2][3]
        px[x, y] = (SKIN[2] if right else SKIN[1] if lit and y < 7 else SKIN[0]) + (255,)
    recolour(im, {(255, 213, 189): RED, (222, 164, 123): RED2, (172, 115, 123): RED3, (98, 65, 57): RED3},
              lambda x, y: y >= 23)                                                     # red gloves
    SHIRT = {(238, 238, 255), (197, 197, 222), (156, 156, 172)}
    recolour(im, {(238, 238, 255): RED, (197, 197, 222): RED2, (156, 156, 172): RED3, (156, 123, 57): RED2},
             lambda x, y: 20 <= y <= 30 and 31 <= x <= 41)                            # the red shirt and cravat
    for y in range(20, 45):
        for x in range(28, 46):
            p = px[x, y]
            if p[3] and p[:3] == (82, 65, 115) and any(px[x + dx, y][3] and px[x + dx, y][:3] in (RED, RED2, RED3)
                                                       for dx in (-1, 1)):
                px[x, y] = GOLD + (255,)                                               # gold trim down the front
    recolour(im, {(82, 65, 115): WHITE, (41, 32, 49): WHITE3, (57, 57, 74): WHITE2})
    recolour(im, {(238, 238, 255): WHITE, (197, 197, 222): WHITE2, (156, 156, 172): WHITE3}, lambda x, y: y >= 20)
    visor(im, (34, 40), 13)
    return im


def flare_admin_f():
    """X's female Admin: Black 2's Beauty (hand on hip) in a white jacket and skirt over red tights, the Waitress's
    bob in Team Flare red, the red visor."""
    im = pic("b2_beauty")
    erase(im, lambda x, y: y <= 21)
    head = pic("b2_waitress")
    recolour(head, {(255, 255, 255): (255, 123, 90), (189, 189, 197): (230, 74, 49), (131, 131, 139): (172, 41, 33),
                    (90, 82, 82): (106, 24, 24)}, lambda x, y: y <= 11)
    recolour(head, {(139, 90, 57): (230, 74, 49), (82, 65, 57): (172, 41, 33), (57, 41, 41): (106, 24, 24)})
    hp = head.load()
    for y in range(2, 22):
        for x in range(40, 63):
            p = hp[x, y]
            if p[3] and p[:3] not in ((238, 172, 90), (197, 131, 57)):
                im.putpixel((x - 13, y), p)
    TOP = {(0, 106, 205): WHITE, (49, 74, 90): WHITE2, (49, 49, 57): WHITE3}
    recolour(im, TOP, lambda x, y: 22 <= y <= 46)
    SLEEVE = {(255, 222, 213): WHITE, (213, 164, 131): WHITE2, (189, 123, 98): WHITE3, (123, 74, 90): WHITE3}
    recolour(im, SLEEVE, lambda x, y: 22 <= y <= 33 or (34 <= y <= 44 and x >= 46))   # long white sleeves
    recolour(im, {(0, 106, 205): RED, (49, 74, 90): RED2, (49, 49, 57): RED3}, lambda x, y: y > 46)
    visor(im, (37, 44), 15)
    return im


def flare_admins():
    flare_admin_m().save(os.path.join(T, "g5_flare_admin_m.png"))
    flare_admin_f().save(os.path.join(T, "g5_flare_admin_f.png"))


JOBS = {"daring_couple": daring_couple, "flare_admins": flare_admins}

if __name__ == "__main__":
    for n in sys.argv[1:] or JOBS:
        JOBS[n]()
        print("written", n)
