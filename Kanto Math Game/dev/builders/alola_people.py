"""Alola's people (ROADMAP_ALOLA step 0g, 11-30): fan-made 2D walking sheets standing in the games' 3D Alola, as Kalos.
Writes assets/graphics/dungeon/characters/al_<name>.png: Essentials 4 x 4 sheets of 64 px cells (rows down, left, right, up;
columns stand, step, stand, step), a figure about 44 px tall.

Source (credited in CREDITS.md): Zender1752's DeviantArt Sun / Moon overworld sheets, saved by Jordan in
pokemon-games/sources/alola. Each is a JPEG with a small 3 x 4 grid on the left and a big one on the right (rows up,
down, left, right; columns step, stand, step) on a flat background whose colour differs per sheet (green, orange,
purple, blue, grey): the big grid is found by its cell colour (the right half's most common colour) and cut into
3 x 4 cells between its grid lines (columns / rows with none of that colour); inside a cell only pixels of the cell's colour reachable from its edge are cleared (so a dress the
colour of the background keeps its pixels).

    python dev/builders/alola_people.py
"""
import os
from collections import Counter
import sys
sys.path.append(os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")))
from src.core.sprite_paths import char_at   # noqa: E402  (a sheet wherever it is under characters/: ROADMAP_SPRITES 3a)

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))

Z = "_overworld_sprite_by_zender1752_"
ZENDER = {
    "hero_m": "pokemon_sm_male_protagonist" + Z + "daa7ewa-fullview.jpg",
    "hero_f": "pokemon_usum_female_protagonist" + Z + "dbkuyxx-fullview.jpg",
    "hero_f_sm": "pokemon_sm_female_protagonist" + Z + "da7g85d-fullview.jpg",
    "hau": "pokemon_sm_hau" + Z.replace("_by", "_v_2_by") + "daujq7u-fullview.jpg",
    "lillie": "pokemon_sm_lillie" + Z.replace("_by", "_v2_by") + "ddvu2jj-fullview.jpg",   # (v2; v1 dajbj77 is older)
    "kukui": "pokemon_sm_prof_kukui" + Z + "dajq6vp-fullview.jpg",
    "hala": "pokemon_sm_hala" + Z + "dbv4z08-fullview.jpg",
    "ilima": "pokemon_sm_ilima" + Z + "db8i40s-fullview.jpg",
    "lana": "pokemon_sm_lana" + Z + "dakano0-fullview.jpg",
    "kiawe": "pokemon_sm_kiawe" + Z + "dak73ht-fullview.jpg",
    "mallow": "pokemon_sm_mallow" + Z + "dajn45o-fullview.jpg",
    "sophocles": "pokemon_sm_sophocles" + Z + "dakanob-fullview.jpg",
    "acerola": "pokemon_sm_acerola" + Z + "db2rp32-fullview.jpg",
    "mina": "pokemon_sm_mina" + Z + "db22oqr-fullview.jpg",
    "olivia": "pokemon_sm_olivia_overworld_sprite_commission__by_zender1752_ddus7l3-fullview.jpg",
    "wicke": "pokemon_sm_wicke_overworld_sprite_commission__by_zender1752_dds0asd-fullview.jpg",
    "gladion": "pokemon_sm_gladion" + Z + "datg4ic-fullview.jpg",
    "guzma": "pokemon_sm_guzma" + Z + "db2yp16-fullview.jpg",
    "plumeria": "pokemon_sm_plumeria" + Z + "daujq7x-fullview.jpg",
    "lusamine": "pokemon_sm_lusamine" + Z + "dat7ry2-fullview.jpg",
    "aether_f": "pokemon_sm_aeter_employee_f" + Z + "dbxdj8n-fullview.jpg",
    "aether_m": "pokemon_sm_aeter_employee_m" + Z + "dc7414b-fullview.jpg",
    "skull_f": "pokemon_sm_team_skull_grunt_f" + Z + "db25n8v-fullview.jpg",
    "skull_m": "pokemon_sm_team_skull_grunt_m" + Z + "db2bexk-fullview.jpg",
    "nurse": "pokemon_sm_pc_nurse" + Z + "dc7kkb5-fullview.jpg",
}


def _sources():
    d = GAME
    for _ in range(8):
        cand = os.path.join(d, "sources", "alola")
        if os.path.isdir(cand):
            return cand
        d = os.path.dirname(d)
    raise SystemExit("sources/alola not found above " + GAME)


def _mode(im, box, step=2):
    """The most common colour (quantised to 8) in box (x0, y0, x1, y1)."""
    c = Counter()
    x0, y0, x1, y1 = box
    for y in range(y0, y1, step):
        for x in range(x0, x1, step):
            p = im.get_at((x, y))
            c[(p[0] >> 3, p[1] >> 3, p[2] >> 3)] += 1
    return tuple(v * 8 + 4 for v in c.most_common(1)[0][0])


def _near(p, q, tol):
    return abs(p[0] - q[0]) + abs(p[1] - q[1]) + abs(p[2] - q[2]) < tol


def _cells(frac, n, start=0):
    """n cells between grid lines: the grid runs from the first index past start where frac rises to the last one;
    split into n equal parts, each inner boundary snapped to the nearest line (frac ~0) within 6 of where it should be
    (a dark figure can also drop frac to ~0, so lines are only looked for where a boundary is expected)."""
    on = [i for i in range(start, len(frac)) if frac[i] > 0.3]
    if len(on) < n * 20:
        return None
    a, b = on[0], on[-1] + 1
    step = (b - a) / float(n)
    cuts = [a]
    for k in range(1, n):
        want = a + k * step
        near = [i for i in range(int(want) - 6, int(want) + 7) if 0 <= i < len(frac) and frac[i] < 0.05]
        cuts.append(min(near, key=lambda i: abs(i - want)) if near else int(round(want)))
    cuts.append(b)
    return [(cuts[k] + (1 if k else 0), cuts[k + 1]) for k in range(n)]


def _big_start(frac):
    """Where the big grid starts: after the widest run of line / frame columns (~0) in the middle third."""
    w = len(frac)
    best, run = (0, 0), None
    for i in range(w // 6, w // 2 + w // 6):
        if frac[i] < 0.05:
            run = run if run is not None else i
            if i + 1 - run > best[1] - best[0]:
                best = (run, i + 1)
        else:
            run = None
    return best[1]


def zender(path, out):
    import pygame
    im = pygame.image.load(path)
    w, h = im.get_size()
    fill = _mode(im, (w // 2, 0, w, h))        # the big grid's cell colour
    colf = [sum(_near(im.get_at((x, y)), fill, 40) for y in range(0, h, 2)) / (h / 2) for x in range(w)]
    cols = _cells(colf, 3, _big_start(colf))
    if not cols:
        raise ValueError("%s: big grid not found" % os.path.basename(path))
    x0, x1 = cols[0][0], cols[-1][1]
    rowf = [sum(_near(im.get_at((x, y)), fill, 40) for x in range(x0, x1, 2)) / ((x1 - x0) / 2) for y in range(h)]
    rows = _cells(rowf, 4)
    if not rows:
        raise ValueError("%s: big grid rows not found" % os.path.basename(path))
    sheet = pygame.Surface((256, 256), pygame.SRCALPHA)
    order = {0: 3, 1: 0, 2: 1, 3: 2}      # their rows up, down, left, right -> ours down, left, right, up
    for r in range(4):
        for k, c in enumerate((1, 0, 1, 2)):   # ours: stand, step, stand, step
            cx0, cy0 = cols[c][0] + 1, rows[r][0] + 1
            W, H = cols[c][1] - cols[c][0] - 2, rows[r][1] - rows[r][0] - 2
            bgc = _mode(im, (cx0, cy0, cx0 + W, cy0 + H), 1)
            if not _near(bgc, fill, 60):   # a figure filling its cell (a back view's hair) outvotes the background
                bgc = fill
            bg = [[False] * W for _ in range(H)]
            band = range(3)   # seeds: a 3-pixel band round the cell's edge (its outermost row can be grid line)
            stack = ([(xx, d) for xx in range(W) for d in band] + [(xx, H - 1 - d) for xx in range(W) for d in band] +
                     [(d, yy) for yy in range(H) for d in band] + [(W - 1 - d, yy) for yy in range(H) for d in band])
            while stack:
                xx, yy = stack.pop()
                if 0 <= xx < W and 0 <= yy < H and not bg[yy][xx] and _near(im.get_at((cx0 + xx, cy0 + yy)), bgc, 48):
                    bg[yy][xx] = True
                    stack += [(xx + 1, yy), (xx - 1, yy), (xx, yy + 1), (xx, yy - 1)]
            cell = pygame.Surface((W, H), pygame.SRCALPHA)
            for yy in range(H):
                for xx in range(W):
                    if not bg[yy][xx]:
                        p = im.get_at((cx0 + xx, cy0 + yy))
                        cell.set_at((xx, yy), (p[0], p[1], p[2], 255))
            bb = cell.get_bounding_rect()
            if bb.h < 8:
                continue
            fig = cell.subsurface(bb)
            k_ = 44.0 / bb.h
            fig = pygame.transform.scale(fig, (max(1, round(bb.w * k_)), 44))
            sheet.blit(fig, (k * 64 + (64 - fig.get_width()) // 2, order[r] * 64 + 56 - 44))
    pygame.image.save(sheet, out)


def main():
    src = _sources()
    out = os.path.join(GAME, "assets", "graphics", "dungeon", "characters")
    bad = []
    for name, f in ZENDER.items():
        try:
            zender(os.path.join(src, f), char_at(out, "al_%s.png" % name))
        except ValueError as e:
            bad.append(str(e))
    print("wrote %d sheets%s" % (len(ZENDER) - len(bad), ("; failed: " + "; ".join(bad)) if bad else ""))


if __name__ == "__main__":
    main()
