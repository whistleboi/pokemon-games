"""Hisui's missing battle portraits by Jordan's directions (12-02, via the hub; his references in
pokemon-games/sources/hisui/portrait_refs): colour swaps that keep each base's shape and proportions.

- Ress: Rye's battle sprite (rye_battle_sprite.png) - his straw hat kept; a maroon coat with the gold trim; darker skin;
  dark blue hair (ress_ref.jpg).
- Security Corps (generic, the request battles' guards): the same base in the corps' navy.
- Beni: Black 2's Ninja Boy (assets/graphics/sprites/trainers/ninja_boy.png) - a white cap, a blue-grey kimono, a navy apron, a
  yellow sash (beni_ref.png).
- Mai (12-02, the Hisui session: from a sprite we have): Black 2's Battle Girl in her walking sheet's colours - the
  Diamond Clan's blues, dark grey hair.
- Cogita: the Lady (cogita_base_lady.png) - a black wide hat and long black dress, white roses and trim, and short yellow
  hair (cogita_hair_ref.png): the Lady's long hair below her chin taken away (cogita_colours_ref.png).
Cogita's walking sheet, the elder stand-in recoloured to her colours (cogita_sheet).
Each swap maps the base's own palette colours (by the colour, so the shading steps stay); the 80 px canvas as the base.

    python dev/builders/hisui_portraits.py
"""
import colorsys
import os
import sys
sys.path.append(os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")))
from src.core.sprite_paths import char_at   # noqa: E402  (a sheet wherever it is under characters/: ROADMAP_SPRITES 3a)

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))
T = os.path.join(GAME, "assets", "graphics", "sprites", "trainers")


def _sources():
    """pokemon-games/sources: the nearest parent folder that holds it (a main checkout or a worktree)."""
    d = GAME
    while True:
        if os.path.isdir(os.path.join(d, "sources")):
            return os.path.join(d, "sources")
        up = os.path.dirname(d)
        if up == d:
            return os.path.join(GAME, "..", "..", "sources")
        d = up


REFS = os.path.join(_sources(), "hisui", "portrait_refs")


def _hls(c):
    return colorsys.rgb_to_hls(*(x / 255.0 for x in c[:3]))


def _tone(c, to, keep=1.0):
    """c's lightness on colour `to` (to's hue and saturation), scaled by keep."""
    h, l, s = _hls(c)
    th, tl, ts = _hls(to)
    r, g, b = colorsys.hls_to_rgb(th, max(0.0, min(1.0, l * keep)), ts)
    return int(r * 255), int(g * 255), int(b * 255)


def swap(src, out, rule, cut=None):
    im = Image.open(src).convert("RGBA")
    px = im.load()
    base = im.copy().load()
    for y in range(im.height):
        for x in range(im.width):
            c = px[x, y]
            if c[3] == 0:
                continue
            if cut and cut(x, y, c):
                px[x, y] = (0, 0, 0, 0)
                continue
            n = rule(c, x, y)
            if n:
                px[x, y] = (n[0], n[1], n[2], c[3])
    if cut:   # (the base's own outline that framed what was cut: left touching nothing but outline and air)
        line = {(x, y) for y in range(im.height) for x in range(im.width) if base[x, y][3] and max(base[x, y][:3]) < 55}
        for _ in range(3):
            gone = [(x, y) for (x, y) in line if px[x, y][3] and not any(
                0 <= x + dx < im.width and 0 <= y + dy < im.height and px[x + dx, y + dy][3] and (x + dx, y + dy) not in line
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
            for x, y in gone:
                px[x, y] = (0, 0, 0, 0)
    im.save(out)


def ress(c, x, y):
    h, l, s = _hls(c)
    if 0.03 <= h <= 0.1 and s > 0.4 and 0.2 < l < 0.58:   # (the orange / rust coat -> maroon)
        return _tone(c, (150, 30, 45), 1.0)
    if 0.03 <= h <= 0.1 and l >= 0.58 and s > 0.4:      # (skin -> darker skin)
        return _tone(c, (170, 112, 78), 0.86)
    if 0.55 <= h <= 0.7 and l < 0.45:                    # (the dark blue-greys: hair / leggings -> dark blue)
        return _tone(c, (40, 52, 110), 1.0)
    return None


def security(c, x, y):
    h, l, s = _hls(c)
    if 0.03 <= h <= 0.1 and s > 0.4 and 0.2 < l < 0.58:   # (the coat -> the corps' navy)
        return _tone(c, (44, 58, 120), 1.0)
    return None


def beni(c, x, y):
    h, l, s = _hls(c)
    r, g, b = c[:3]
    if 0.2 <= h <= 0.3 and s > 0.1:                      # (the olive cap -> white)
        return _tone(c, (236, 236, 242), 1.45)
    if (h < 0.05 or h > 0.95) and s > 0.45:              # (the red headband / scarf -> the yellow sash)
        return _tone(c, (236, 190, 50), 1.15)
    if 0.75 <= h <= 0.95 and l < 0.45:                   # (the purple-grey clothes -> blue-grey kimono)
        return _tone(c, (100, 125, 170), 1.15)
    return None


def cogita(c, x, y):
    h, l, s = _hls(c)
    r, g, b = c[:3]
    if l > 0.85 and s < 0.3:                             # (white hat / dress -> black)
        return (46, 44, 52)
    if 0.6 <= h <= 0.75 and l > 0.7 and s < 0.25:        # (the dress's light shading -> dark grey)
        return (74, 72, 84)
    if 0.85 <= h <= 0.97 and l > 0.45:                   # (the pink trim and ribbon -> white roses / trim)
        return _tone(c, (245, 245, 245), 1.05)
    if 0.6 <= h <= 0.72 and 0.12 < l < 0.5 and s > 0.15:   # (the purple hair -> short yellow hair)
        return _tone(c, (232, 196, 74), 1.9)
    return None


def mai(c, x, y):
    h, l, s = _hls(c)
    if (h < 0.04 or h > 0.93) and s > 0.3 and 0.15 < l < 0.62:   # (the red outfit -> the Diamond Clan's blues, as her sheet)
        return _tone(c, (75, 114, 183), 1.0)
    if 0.02 <= h <= 0.12 and l < 0.35 and s > 0.15:              # (the brown hair -> her dark grey)
        return _tone(c, (70, 70, 88), 1.0)
    if 0.12 <= h <= 0.2 and s > 0.4:                              # (the yellow shoes -> dark)
        return _tone(c, (56, 56, 64), 0.8)
    return None


def cogita_cut(x, y, c):
    """The Lady's long hair, below her chin: taken away (Cogita's is short)."""
    h, l, s = _hls(c)
    return (y > HAIR_LINE or x < HAIR_LEFT) and 0.6 <= h <= 0.72 and 0.12 < l < 0.5 and s > 0.15


HAIR_LINE, HAIR_LEFT = 28, 34   # (below her chin, or left of her face: the long hair falling behind her)


# Cogita's walking sheet (12-02, the hub: "if her walking sheet is still a stand-in, match its colours too"): the elder
# stand-in (hi_elder_f2.png) recoloured - her grey bun yellow, the pink top and olive skirt black.
COGITA_SHEET = {(192, 192, 200): (240, 212, 104), (136, 136, 144): (204, 164, 64), (80, 80, 96): (140, 100, 40),
                (232, 136, 168): (96, 94, 108), (160, 88, 104): (58, 56, 68), (120, 64, 64): (36, 34, 42),
                (144, 120, 24): (64, 62, 74), (80, 72, 32): (32, 30, 38)}


def cogita_sheet():
    src = char_at(os.path.join(GAME, "assets", "graphics", "dungeon", "characters"), "hi_elder_f2.png")
    im = Image.open(src).convert("RGBA")
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            c = px[x, y]
            if c[3] and c[:3] in COGITA_SHEET:
                px[x, y] = COGITA_SHEET[c[:3]] + (c[3],)
    im.save(char_at(os.path.join(GAME, "assets", "graphics", "dungeon", "characters"), "hi_cogita.png"))


def main():
    swap(os.path.join(REFS, "rye_battle_sprite.png"), os.path.join(T, "ress.png"), ress)
    swap(os.path.join(REFS, "rye_battle_sprite.png"), os.path.join(T, "security.png"), security)
    swap(os.path.join(T, "ninja_boy.png"), os.path.join(T, "beni.png"), beni)
    swap(os.path.join(REFS, "cogita_base_lady.png"), os.path.join(T, "cogita.png"), cogita, cut=cogita_cut)
    swap(os.path.join(T, "b2_battle_girl.png"), os.path.join(T, "mai.png"), mai)
    cogita_sheet()
    print("ress, security, beni, cogita (+ her walking sheet)")


if __name__ == "__main__":
    main()
