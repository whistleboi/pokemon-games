"""Calem's and Serena's outfits and hair colours (Kalos gap G8, 12-15): the boutique sets and salon colours of X and Y
as recolours of their walking sheets (tobalcr's kxz_xy_calem / kxz_xy_serena, the ones the game serves for kx_calem /
kx_serena: src/core/sprite_paths.SWAP). Faces stay as drawn; outfits change only the clothes and hat, hair colours only
the hair. Each colour group is shaded off its own middle colour, so the sheet's light and shade carry over.

    python -I dev/builders/kalos_hero_outfits.py   -> characters/kalos/kxz_xy_<who>_o1..o5.png, _h1..h4.png and _o<n>_h<m>.png
"""
import os
from PIL import Image

GAME = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DIR = os.path.join(GAME, "assets", "graphics", "dungeon", "characters", "kalos")

# group: (middle colour, colours of the base sheet in it)
GROUPS = {
    "calem": {
        "hat": ((201, 76, 76), [(201, 76, 76), (127, 39, 51), (128, 55, 64), (86, 20, 29)]),
        "top": ((63, 81, 145), [(63, 81, 145), (94, 117, 188), (80, 103, 140), (30, 36, 68), (54, 66, 97),
                                (96, 104, 120), (42, 69, 76), (16, 19, 30)]),
        "hair": ((58, 58, 58), [(58, 58, 58), (92, 88, 89), (40, 40, 40)]),
    },
    "serena": {
        "hat": ((255, 127, 174), [(255, 127, 174), (188, 77, 127), (94, 35, 68)]),
        "top": ((36, 42, 48), [(36, 42, 48), (65, 63, 67)]),
        "skirt": ((188, 39, 26), [(234, 73, 37), (188, 39, 26), (86, 17, 24)]),
        "hair": ((232, 192, 128), [(232, 192, 128), (186, 132, 88), (112, 61, 42)]),
    },
}
# X / Y boutique colour sets: black, white, navy, red, green
OUTFITS = {
    "calem": [{"hat": (44, 44, 50), "top": (52, 52, 60)},
              {"hat": (236, 236, 240), "top": (200, 200, 208)},
              {"hat": (52, 64, 120), "top": (120, 150, 210)},
              {"hat": (210, 60, 60), "top": (176, 52, 56)},
              {"hat": (72, 140, 80), "top": (96, 112, 64)}],
    "serena": [{"hat": (52, 52, 58), "top": (36, 42, 48), "skirt": (70, 70, 80)},
               {"hat": (240, 240, 244), "top": (220, 220, 226), "skirt": (210, 210, 220)},
               {"hat": (64, 80, 150), "top": (36, 42, 48), "skirt": (52, 64, 130)},
               {"hat": (220, 56, 64), "top": (36, 42, 48), "skirt": (200, 40, 48)},
               {"hat": (88, 160, 96), "top": (236, 236, 228), "skirt": (64, 128, 72)}],
}
# X / Y salon colours
HAIRS = {
    "calem": [(220, 184, 104), (104, 68, 44), (150, 66, 40), (160, 160, 168)],    # blonde, dark brown, auburn, ash
    "serena": [(110, 72, 46), (52, 50, 56), (178, 176, 184), (176, 76, 44)],      # dark brown, black, ash, auburn
}


def lum(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def shade(c, mid, target):
    k = lum(c) / max(1.0, lum(mid))
    if k <= 1:
        return tuple(max(0, min(255, round(t * k))) for t in target)
    return tuple(max(0, min(255, round(t + (255 - t) * (k - 1) * 0.6))) for t in target)


def recolour(im, groups, targets, keep=None):
    """keep(px, x, y): hair-coloured pixels left as they are (Calem's goggles and shoes share his hair's greys); px is
    the base sheet's, so it still sees the cap when the cap is recoloured too."""
    table, hair = {}, set(groups["hair"][1])
    for g, t in targets.items():
        mid, cols = groups[g]
        for c in cols:
            table[c] = shade(c, mid, t)
    out = im.copy()
    src, px = im.load(), out.load()
    for y in range(out.height):
        for x in range(out.width):
            p = src[x, y]
            if p[3] and p[:3] in table and not (keep and p[:3] in hair and keep(src, x, y)):
                px[x, y] = table[p[:3]] + (p[3],)
    return out


def on_hat(hat):
    """Calem's goggles and shoes share his hair's greys: keep a grey with cap below it in its column (the goggles sit
    on the cap; hair never does), and the bottom 9 rows of each figure (the shoes)."""
    hat = set(hat)

    def keep(px, x, y):
        for dy in range(1, 8):
            try:
                q = px[x, y + dy]
            except IndexError:
                break
            if q[3] and q[:3] in hat:
                return True
        y0 = y // 64 * 64
        x0 = x // 64 * 64
        bottom = max((yy for yy in range(y0, y0 + 64) for xx in range(x0, x0 + 64) if px[xx, yy][3]), default=y0 + 63)
        return y > bottom - 9
    return keep


def main():
    for who, groups in GROUPS.items():
        base = Image.open(os.path.join(DIR, "kxz_xy_%s.png" % who)).convert("RGBA")
        for i, t in enumerate(OUTFITS[who], 1):
            recolour(base, groups, t).save(os.path.join(DIR, "kxz_xy_%s_o%d.png" % (who, i)))
        for i, h in enumerate(HAIRS[who], 1):
            keep = on_hat(groups["hat"][1]) if who == "calem" else None
            recolour(base, groups, {"hair": h}, keep).save(os.path.join(DIR, "kxz_xy_%s_h%d.png" % (who, i)))
            for j, t in enumerate(OUTFITS[who], 1):   # (every outfit with every hair colour: Kalos 12-15)
                recolour(base, groups, dict(t, hair=h), keep).save(os.path.join(DIR, "kxz_xy_%s_o%d_h%d.png" % (who, j, i)))
        print(who, "5 outfits, 4 hair colours, 20 outfit + hair")


if __name__ == "__main__":
    main()
