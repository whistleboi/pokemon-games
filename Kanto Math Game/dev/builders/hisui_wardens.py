"""Hisui's ten wardens (12-01, Jordan: "7 is pearl clan, 8 is diamond clan. their wardens can be extrapolated from those
bases. look for suitable copies for hair styles or other changes for individual wardens"). Each warden is their clan's
member sheet (hi_pearl_clan / hi_diamond_clan: Jordan's saves 7 and 8) with a head from a sheet whose hair style fits,
its hair recoloured to the warden's own (looks: Serebii's warden page + Bulbapedia's infoboxes, 12-01):
    Diamond: Mai (black bun, a red ornament), Arezu (red), Iscan (dark blue, big), Sabi (a child: green), Melli (Jordan's 6)
    Pearl:   Lian (a wide hat), Calaba (an elder: grey), Palina (a bandana), Ingo (grey), Gaeric (bright blue, long)
Head swap: the donor's rows above its chin (28 px over its feet) over the base's, lined up by feet and middle.
Writes assets/graphics/dungeon/characters/hisui/hi_<warden>.png; run by dev/builders/hisui_people.py (after the bases exist).

    python dev/builders/hisui_wardens.py
"""
import colorsys
import os

from PIL import Image
import sys
sys.path.append(os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")))
from src.core.sprite_paths import char_at   # noqa: E402  (a sheet wherever it is under characters/: ROADMAP_SPRITES 3a)

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))
CH = os.path.join(GAME, "assets", "graphics", "dungeon", "characters")
CHIN = 28   # (rows above the feet where the head ends: these Gen 4-style 64 px people)

WARDENS = {   # name: (clan base, head donor or None, hair colour or None[, coat colour])
    "mai": ("diamond_clan", "lady", None),            # (the Lady's black hair and red flower: Mai's bun and ornament)
    "arezu": ("diamond_clan", "townsfolk_16", (200, 40, 36)),
    "iscan": ("diamond_clan", "townsfolk_9", (40, 60, 132)),
    "sabi": ("girl", None, (70, 150, 60), (44, 70, 150), 14),   # (the youngest warden: the child sheet itself, green hair, a Diamond-blue coat)
    "lian": ("pearl_clan", "farmer", None),           # (the straw hat: Lian's wide hat)
    "calaba": ("pearl_clan", "elder_f", None),
    "palina": ("pearl_clan", "villager_f", (150, 96, 56)),
    "ingo": ("pearl_clan", "townsfolk_20", (150, 150, 158)),
    "gaeric": ("pearl_clan", "cyllene", (40, 120, 230)),
    # (Coin of the Miss Fortune sisters, Jordan 12-01: "use the pearl clan base and swap whatever is needed to match her
    #  look" - dark blue hair with bangs and pointed tufts, a cream jacket over a brown vest)
    "coin": ("pearl_clan", "woman", (46, 70, 150), (196, 150, 96)),
    # (her sisters, Jordan 12-02 with the game's pictures: Charm, the eldest - grey hair swept to one side, a purple coat
    #  with a cream fur collar; Clover - black hair in two long pigtails, a yellow coat over a blue vest. Jordan: hair that
    #  sits naturally over the head - Charm the Diamond member's swept bob; Clover, an ex-Diamond member, the same fuller
    #  head with its swept fringe, in black (the Pearl base's own head looked squished, Jordan 12-02))
    "charm": ("pearl_clan", "diamond_clan", (150, 140, 165), (98, 80, 152)),
    "clover": ("pearl_clan", "diamond_clan", (24, 24, 28), (214, 172, 60)),
}
PIGTAILS = {"clover": ((24, 24, 28), (52, 52, 58), (84, 84, 94), (60, 170, 180))}   # (outline, hair, shine, the ties)


def _pigtails(out, name):
    """Two long pigtails hanging from the sides of the head (Clover's): drawn on each frame, both sides facing you or
    away, the far side's only when turned (row 1 faces left, row 2 right)."""
    line, hair, shine, tie = PIGTAILS[name]
    for row in range(4):
        for col in range(4):
            cx, cy = col * 64, row * 64
            bb = _cell_box(out, cx, cy)
            if not bb:
                continue
            top = bb[1]
            xs = [x for y in range(top, top + 16) for x in range(64) if out.getpixel((cx + x, cy + y))[3]]
            left, right = min(xs), max(xs)
            y0 = top + 10
            sides = {0: (left - 2, right - 1), 3: (left - 2, right - 1), 1: (right - 2,), 2: (left - 1,)}[row]
            for sx in sides:
                for dy in range(15):
                    for dx in range(4):
                        x, y = sx + dx, y0 + dy
                        if not (0 <= x < 64 and 0 <= y < 64):
                            continue
                        if out.getpixel((cx + x, cy + y))[3] and row in (1, 2):
                            continue   # (a turned head's far tail stays behind it)
                        edge = dx in (0, 3) or dy == 14
                        c = tie if dy in (0, 1) and not edge else line if edge else shine if dx == 1 and dy % 4 < 2 else hair
                        out.putpixel((cx + x, cy + y), c + (255,))


def _skin(c):
    r, g, b = c[:3]
    return r > 170 and r > g > b and 35 <= r - b <= 120


def _hair(c):
    h, s, v = colorsys.rgb_to_hsv(*(x / 255.0 for x in c[:3]))
    return c[3] > 0 and v > 0.14 and not _skin(c) and not (s < 0.12 and v > 0.8)


def _hair_colours(im, cx, cy, bb):
    """A sheet's hair colours in one cell, with how many pixels of each: colours of its head (above the chin) that its
    body (low down) never uses."""
    head, body = {}, set()
    for y in range(bb[1], bb[3]):
        for x in range(64):
            p = im.getpixel((cx + x, cy + y))
            if p[3] and _hair(p):
                if y < bb[3] - CHIN:
                    head[p[:3]] = head.get(p[:3], 0) + 1
                elif y > bb[3] - CHIN + 14:
                    body.add(p[:3])
    return {c: n for c, n in head.items() if c not in body}


def _lum(c):
    return 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]


def _shade_map(old, new):
    """Each old hair colour -> the new hair colour at the same share of the hair, dark to light (by how many pixels of
    each shade the hair uses: the main shade maps to the main shade, not to a highlight). None when the new has none."""
    if not old or not new:
        return {}
    o, n = sorted(old, key=_lum), sorted(new, key=_lum)
    to, tn = sum(old.values()), sum(new.values())
    out, acc = {}, 0
    for c in o:
        mid = (acc + old[c] / 2) / to
        acc += old[c]
        run = 0
        for d in n:
            run += new[d]
            if run / tn >= mid:
                out[c] = d
                break
        else:
            out[c] = n[-1]
    return out


def _beside(im, cx, cy, x, y, avoid):
    """The nearest colour left or right of (x, y) that isn't hair (a gap in the coat filled with the coat), else clear."""
    for d in range(1, 8):
        for xx in (x - d, x + d):
            if 0 <= xx < 64:
                p = im.getpixel((cx + xx, cy + y))
                if p[3] and p[:3] not in avoid and _hair(p):
                    return p
    return (0, 0, 0, 0)


def _cell_box(im, cx, cy):
    return im.crop((cx, cy, cx + 64, cy + 64)).getbbox()


def make(name):
    base_n, donor_n, hair = WARDENS[name][:3]
    coat = WARDENS[name][3] if len(WARDENS[name]) > 3 else None
    chin = WARDENS[name][4] if len(WARDENS[name]) > 4 else CHIN   # (a child's hair reaches lower: Sabi's own line)
    base = Image.open(char_at(CH, "hi_%s.png" % base_n)).convert("RGBA")
    donor = Image.open(char_at(CH, "hi_%s.png" % donor_n)).convert("RGBA") if donor_n else None
    out = base.copy()
    for row in range(4):
        for col in range(4):
            cx, cy = col * 64, row * 64
            neck = set()   # (the neck / sideburn pixels turned to the new hair, for the hair recolour below)
            bb = _cell_box(base, cx, cy)
            if not bb:
                continue
            if donor is not None:
                db = _cell_box(donor, cx, cy)
                dy = bb[3] - db[3]
                dx = round((bb[0] + bb[2]) / 2 - (db[0] + db[2]) / 2)
                chin_b = bb[3] - CHIN
                # the base's head goes; the donor's head (its rows above its chin) comes in, feet and middles lined up
                for y in range(0, chin_b):
                    for x in range(64):
                        out.putpixel((cx + x, cy + y), (0, 0, 0, 0))
                for y in range(0, db[3] - CHIN):
                    for x in range(64):
                        p = donor.getpixel((cx + x, cy + y))
                        tx, ty = x + dx, y + dy
                        if p[3] and 0 <= tx < 64 and 0 <= ty < chin_b:
                            out.putpixel((cx + tx, cy + ty), p)
                # the back of the neck and the sideburns (Jordan 12-01: "just color match those few pixels"): the base's
                # own hair below the chin line keeps its pixels, each turned to the new hair's shade of the same rank
                b_hair, d_hair = _hair_colours(base, cx, cy, bb), _hair_colours(donor, cx, cy, db)
                shade = _shade_map(b_hair, d_hair)
                for y in range(chin_b, min(64, chin_b + 14)):
                    for x in range(64):
                        p = out.getpixel((cx + x, cy + y))
                        if p[3] and p[:3] in shade:
                            out.putpixel((cx + x, cy + y), shade[p[:3]] + (p[3],))
                            neck.add((x, y))
            if hair and donor is None:   # (the base's own hair: its neck and sideburn pixels go with it)
                own = _hair_colours(base, cx, cy, bb)
                for y in range(bb[3] - chin, min(64, bb[3] - chin + 14)):
                    for x in range(64):
                        if out.getpixel((cx + x, cy + y))[:3] in own:
                            neck.add((x, y))
            if hair:
                th, ts, tv = colorsys.rgb_to_hsv(*(x / 255.0 for x in hair))
                for y in range(0, min(64, bb[3] - chin + 14)):
                    for x in range(64):
                        p = out.getpixel((cx + x, cy + y))
                        if (y < bb[3] - chin or (x, y) in neck) and _hair(p):
                            h, s, v = colorsys.rgb_to_hsv(*(q / 255.0 for q in p[:3]))
                            r, g, b = colorsys.hsv_to_rgb(th, max(ts * 0.85, min(1, ts)), min(1, v * (0.55 + tv)))
                            out.putpixel((cx + x, cy + y), (int(r * 255), int(g * 255), int(b * 255), p[3]))
            if coat:   # (the clothes below the chin, by hue: skin and the outline kept)
                th, ts, tv = colorsys.rgb_to_hsv(*(x / 255.0 for x in coat))
                for y in range(bb[3] - chin, 64):
                    for x in range(64):
                        p = out.getpixel((cx + x, cy + y))
                        h, s_, v = colorsys.rgb_to_hsv(*(q / 255.0 for q in p[:3]))
                        if p[3] == 255 and v > 0.14 and s_ > 0.1 and not _skin(p):   # (pastels too: the Pearl outfit)
                            r, g, b = colorsys.hsv_to_rgb(th, ts, min(1, v * (0.45 + tv)))
                            out.putpixel((cx + x, cy + y), (int(r * 255), int(g * 255), int(b * 255), p[3]))
    if name in PIGTAILS:
        _pigtails(out, name)
    out.save(char_at(CH, "hi_%s.png" % name))


def main():
    for n in WARDENS:
        make(n)
    return list(WARDENS)


if __name__ == "__main__":
    print("wrote", main())
