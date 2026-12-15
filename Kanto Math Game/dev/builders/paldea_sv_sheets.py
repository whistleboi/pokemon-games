"""Paldea's Team Star Grunts, Mr. Jacq and Dendra as Gen 5 walking sheets (12-09): Black 2's own sheets repainted
(b2_c73 scientist -> Grunt M and Jacq, b2_c26 -> Grunt F, b2_c47 -> Dendra), the Grunts' motorcycle helmets drawn
as clean domes over the head, each garment on one shade ramp. Writes assets/graphics/dungeon/characters/g5_<who>.png.
    python dev/builders/paldea_sv_sheets.py            (all four)
    python dev/builders/paldea_sv_sheets.py jacq out.png
"""
import os
import subprocess
import sys
sys.path.append(os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")))
from src.core.sprite_paths import char_at   # noqa: E402  (a sheet wherever it is under characters/: ROADMAP_SPRITES 3a)
from PIL import Image

NAMES = {'grunt_m': 'g5_star_grunt_m', 'grunt_f': 'g5_star_grunt_f', 'jacq': 'g5_jacq', 'dendra': 'g5_dendra'}
if len(sys.argv) < 2:
    for _w, _f in NAMES.items():
        subprocess.check_call([sys.executable, __file__, _w, char_at(os.path.join('assets', 'graphics', 'dungeon', 'characters'), _f + '.png')])
    sys.exit()
WHO, OUT = sys.argv[1], sys.argv[2]
BASE = os.path.join('assets', 'graphics', 'dungeon', 'characters')   # (read through char_at: a b2_ sheet wherever it is under characters/)


def hx(s):
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


def key(p):
    return '%02x%02x%02x' % p[:3]


def frames():
    for r in range(4):
        for c in range(4):
            yield r, c, c * 32, r * 48


def head_top(px, ox, oy):
    return next(y for y in range(48) if any(px[ox + x, oy + y][3] for x in range(32)))


def remap(im, maps):
    """maps: list of (facings, dy_from, dy_to, x_from, x_to, {hex: hex}); first match wins per pixel."""
    src = im.copy().load()
    px = im.load()
    for r, c, ox, oy in frames():
        top = head_top(src, ox, oy)
        for y in range(48):
            for x in range(32):
                p = src[ox + x, oy + y]
                if not p[3]:
                    continue
                k = key(p)
                for fac, a, b, x0, x1, m in maps:
                    if r in fac and top + a <= y < top + b and x0 <= x <= x1 and k in m:
                        px[ox + x, oy + y] = hx(m[k])
                        break
    return im


ALL = (0, 1, 2, 3)

# ---- motorcycle helmet, drawn as a clean dome (not recoloured hair) ----
HCOL = {'O': '000000', 'W': 'fafafa', 'w': 'e2e2ea', 'g': 'bcbcca', 'G': '8a8a9c',
        'Y': 'f0c838', 'y': 'a87c18', 'K': '3c3c46'}
HELM_FRONT = [  # x 7..24
    '......OOOOOO......',
    '....OOWWWWWwOO....',
    '...OWWWWWWWWwwO...',
    '..OWWWWWYYWWwwgO..',
    '..OWWWWYYyYWwwgO..',
    '.OWWWWWWWwwwwwggO.',
    '.OWWwwwwwwwwwwggO.',
    'OwwwOOOOOOOOOOggGO',
    'OwwOffffffffffOgGO',
    'OwgOffffffffffOgGO',
    'OggOffffffffffOGGO',
    'OgGOffffffffffOGGO',
    '.OOOffffffffffOOO.',
]
HELM_LEFT = [  # x 8..24, faces left
    '......OOOOOO.....',
    '....OOWWWWWwOO...',
    '...OWWWWWWWWwwO..',
    '..OWWWWWWWYYwwgO.',
    '.OWWWWWWWYYywwgO.',
    '.OWWWWWWwwwwwwggO',
    'OWWwwwwwwwwwwggGO',
    'OOOOOwwwwwwwwggGO',
    '.ffffOwwwwwwgggGO',
    '.ffffOgwwwwggggGO',
    '.ffffOggggggggGGO',
    '.ffffOGgggggGGGGO',
    '.fffffOOOOOOOOOO.',
]
HELM_BACK = [  # x 7..24
    '......OOOOOO......',
    '....OOWWWWWwOO....',
    '...OWWWWWWWWwwO...',
    '..OWWWWWWWWWwwgO..',
    '..OWWWWWWWWwwwgO..',
    '.OWWWWWWWwwwwwggO.',
    '.OWWwwwwwwwwwwggO.',
    'OwwwwwwwwwwwwwggGO',
    'OwwwwwwwwwwwwgggGO',
    'OgwwwwwwwwwwggggGO',
    'OggggggggggggggGGO',
    'OGGGGGGGGGGGGGGGGO',
    '.OOOOOOOOOOOOOOOO.',
]


def stamp(px, ox, oy, top, rows, x0, mirror=False):
    for dy, line in enumerate(rows):
        for i, ch in enumerate(line):
            if ch in '.f':
                continue
            x = x0 + i
            if mirror:
                x = 31 - x
            px[ox + x, oy + top + dy] = hx(HCOL[ch])


def helmet(im):
    px = im.load()
    for r, c, ox, oy in frames():
        top = head_top(px, ox, oy)
        if r == 0:
            stamp(px, ox, oy, top, HELM_FRONT, 7)
        elif r == 1:
            stamp(px, ox, oy, top, HELM_LEFT, 8)
        elif r == 2:
            stamp(px, ox, oy, top, HELM_LEFT, 8, mirror=True)
        else:
            stamp(px, ox, oy, top, HELM_BACK, 7)


def star_glasses(im, dy, cols):
    """gold star-shaped shades; cols[facing] = lens x starts (2 px lenses)."""
    px = im.load()
    G, GS, L, LH = hx('f0c838'), hx('a87c18'), hx('3a2418'), hx('7a5a3c')
    for r, c, ox, oy in frames():
        top = head_top(px, ox, oy)
        y0 = top + dy
        for x0 in cols[r]:
            for y in range(y0 - 1, y0 + 3):
                for x in range(x0 - 1, x0 + 3):
                    ring = y in (y0 - 1, y0 + 2) or x in (x0 - 1, x0 + 2)
                    if ring:
                        col = GS if y == y0 + 2 else G
                    else:
                        col = LH if (y == y0 and x == x0) else L
                    px[ox + x, oy + y] = col
            px[ox + x0, oy + y0 - 2] = G       # star point up
            px[ox + x0 + 1, oy + y0 - 2] = G


def put(im, pts):
    px = im.load()
    for r, c, ox, oy in frames():
        if r not in pts:
            continue
        top = head_top(px, ox, oy)
        for x, dy, col in pts[r]:
            px[ox + x, oy + top + dy] = hx(col)


if WHO == 'grunt_m':
    im = Image.open(char_at(BASE, 'b2_c73.png')).convert('RGBA')
    skin = {'ffd5bd': 'f0c4a0', 'eebd9c': 'd8a47c', 'd59c73': 'b47c54', '7b4a31': '6e3e22'}
    hair = {'182031': '1e1612', '39414a': '3a2c24', '5a6a7b': '574236', '626a7b': '1e1612'}
    shirt = {'d5d5e6': 'd6e4f4', '9c94bd': '9cb2d0', '626a7b': '62789a', 'ffffff': 'f2f8ff',
             '204a7b': 'c8401a', '316ac5': 'f26a38', '39414a': '62789a', '182031': '3c4a66',
             '5a6a7b': '62789a'}
    # trousers: same shading steps as the coat they replace, one orange ramp
    trousers = {'ffffff': 'f88a50', 'd5d5e6': 'e8622c', '9c94bd': 'c04a1c', '626a7b': '8c3010',
                '5a6a7b': '8c3010', '39414a': 'c04a1c', '182031': '8c3010'}
    shoes = {'ffffff': 'ffffff', 'd5d5e6': 'f2f2f4', '9c94bd': 'c4c4cc', '626a7b': '8c8c98',
             '5a6a7b': '8c8c98', '39414a': 'e6e6ea', '182031': 'a8a8b4'}
    remap(im, [(ALL, 0, 48, 0, 31, skin),
               (ALL, 0, 15, 0, 31, hair),
               (ALL, 15, 21, 0, 31, shirt),
               (ALL, 21, 26, 0, 31, trousers),
               (ALL, 26, 30, 0, 31, shoes)])
    helmet(im)
    star_glasses(im, 11, [[12, 18], [11], [19], []])
    im.save(OUT)

elif WHO == 'grunt_f':
    im = Image.open(char_at(BASE, 'b2_c26.png')).convert('RGBA')
    skin = {'ffd5bd': 'f4ccac', 'd59c73': 'c8946c', '7b4a31': '7a4428'}
    hair = {'834a52': '3a2a22', '523939': '1e1612', 'b4626a': '5a4434', '392010': '1e1612'}
    shirt = {'ac7394': 'ececf2', '7b415a': 'b4b4c4', '392010': '8a8a9c',
             'f6d573': '5040b0', 'de8b18': '342a88', '834a52': 'ececf2', '523939': 'b4b4c4'}
    shorts = {'de8b18': '5248b8', '8b5210': '2e2678', 'ac7394': '5248b8', '7b415a': '3a3290',
              'f6d573': '5248b8'}
    shoes = {'ac7394': 'f4f4f6', '7b415a': 'c4c4cc', 'de8b18': 'f4f4f6', '8b5210': 'c4c4cc'}
    remap(im, [(ALL, 0, 48, 0, 31, skin),
               (ALL, 0, 16, 0, 31, hair),
               (ALL, 16, 22, 0, 31, shirt),
               (ALL, 22, 25, 0, 31, shorts),
               (ALL, 25, 30, 0, 31, shoes)])
    helmet(im)
    star_glasses(im, 12, [[12, 18], [11], [19], []])
    im.save(OUT)

elif WHO == 'jacq':
    im = Image.open(char_at(BASE, 'b2_c73.png')).convert('RGBA')
    skin = {'ffd5bd': 'd9a070', 'eebd9c': 'c08454', 'd59c73': 'a46a40', '7b4a31': '6a3a20'}
    hair = {'182031': '2c1c50', '39414a': '573c94', '5a6a7b': 'b8a0e6', '626a7b': '000000'}
    coat = {'d5d5e6': 'e0ecf2', '9c94bd': 'a6bccb', '626a7b': '6c8296', 'ffffff': 'f6fafc'}
    shirt = {'ffffff': 'a64cbc', '204a7b': '6a3c9e', '316ac5': '8a4cb4', '9c94bd': '6a3c9e'}
    pants = {'39414a': '5a4096', '182031': '2e2258', '5a6a7b': '7a5ab0'}
    remap(im, [(ALL, 0, 48, 0, 31, skin),
               (ALL, 0, 15, 0, 31, hair),
               ((0,), 15, 21, 14, 17, shirt),
               ((1, 2, 3), 15, 21, 0, 31, {'204a7b': '6a3c9e', '316ac5': 'a64cbc'}),
               (ALL, 15, 48, 0, 31, coat),
               (ALL, 15, 48, 0, 31, pants)])
    # stripes on the shirt (front)
    px = im.load()
    for r, c, ox, oy in frames():
        if r:
            continue
        top = head_top(px, ox, oy)
        for y in range(top + 16, top + 21, 2):
            for x in range(14, 18):
                if key(px[ox + x, oy + y]) == 'a64cbc':
                    px[ox + x, oy + y] = hx('7a3a9c')
    L, D, O = 'c8b0f0', '9a80d0', '000000'
    put(im, {
        0: [(20, -1, O), (21, -1, L), (21, -2, O), (22, -1, O), (20, 0, L), (21, 0, L), (19, 0, D), (22, 0, O)],
        1: [(17, -1, O), (18, -1, L), (18, -2, O), (19, -1, O), (17, 0, L), (18, 0, L), (19, 0, O)],
        2: [(14, -1, O), (13, -1, L), (13, -2, O), (12, -1, O), (14, 0, L), (13, 0, L), (12, 0, O)],
        3: [(11, -1, O), (10, -1, L), (10, -2, O), (9, -1, O), (11, 0, L), (10, 0, L), (12, 0, D), (9, 0, O)],
    })
    im.save(OUT)

elif WHO == 'dendra':
    im = Image.open(char_at(BASE, 'b2_c47.png')).convert('RGBA')
    hair = {'313131': '262848', '181818': '14142a', '525252': '3c3e6a', '7b7b7b': '5a5c90'}
    suit = {'7b2031': '232328', 'ee4a6a': '55555e', 'b4314a': '3a3a42', 'ffffff': 'f0c020',
            'acbdd5': 'b08c18', '9c6a29': 'f0c020', 'ac8320': 'ffe060'}
    remap(im, [(ALL, 0, 14, 0, 31, hair),
               (ALL, 14, 48, 0, 31, suit),
               (ALL, 14, 48, 0, 31, hair)])
    N, M, O = '3c3e6a', '262848', '000000'
    tuft = [(15, -1, O), (16, -1, O), (17, -1, O), (14, -2, O), (18, -2, O), (15, -2, M), (16, -2, N), (17, -2, M),
            (15, -3, O), (16, -3, M), (17, -3, N), (18, -3, O), (15, -4, O), (16, -4, N), (17, -4, M), (18, -4, O),
            (16, -5, O), (17, -5, N), (18, -5, O), (19, -5, O), (17, -6, O), (18, -6, O), (16, 0, M), (15, 0, N)]
    eye = 'd04a20'
    put(im, {0: tuft + [(14, 12, eye), (19, 12, eye)],
             1: [(x + 1, dy, c) for x, dy, c in tuft] + [(12, 12, eye)],
             2: [(30 - x, dy, c) for x, dy, c in tuft] + [(19, 12, eye)],
             3: tuft})
    im.save(OUT)
