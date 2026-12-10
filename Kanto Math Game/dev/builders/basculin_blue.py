"""python dev/builders/basculin_blue.py : Blue-Striped Basculin (id 5010, Unova's FORM_MAP) drawn from Black 2's own palettes (11-30).

Black 2's battle graphics (a/0/0/4, 20 files a Pokemon) hold Basculin's two palettes at 550 * 20 + 18 / 19 (normal / shiny) and the
Blue-Striped form's at 732 * 20 + 18 / 19. The two forms share one picture and differ only in those palettes (the stripe, fins
and eyes), so each of our red-striped pictures is recoloured: the battle sprites (front, back, shiny front, shiny back: Black 2's
own colours, one for one), and the follower sheets and menu icon (their shades of the red mapped onto the same shades of blue).
Writes assets/graphics/sprites/pokemon/5010.png, back/, shiny/, back/shiny/; assets/graphics/dungeon/followers/5010.png, shiny/; icons/5010.png."""
import colorsys
import os
import struct
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.dirname(os.path.dirname(HERE))
FORM_ID = 5010


def _tools():
    p = GAME
    for _ in range(6):
        cand = os.path.join(p, "kanto_handoff", "unova_map_tools")
        if os.path.isdir(cand):
            return cand
        p = os.path.dirname(p)
    raise SystemExit("kanto_handoff/unova_map_tools not found above the game folder")


def palette(d):
    """An NCLR's first 16 colours (BGR555 -> RGB, as our sprites store them)."""
    o = d.find(b"TTLP")
    size = struct.unpack_from("<I", d, o + 16)[0]
    data = d[o + 24:o + 24 + size]
    out = []
    for i in range(0, min(len(data), 32), 2):
        v = struct.unpack_from("<H", data, i)[0]
        out.append(((v & 31) * 255 // 31, ((v >> 5) & 31) * 255 // 31, ((v >> 10) & 31) * 255 // 31))
    return out


def exact(src, dst, red, blue):
    """A battle sprite in Black 2's own colours: each red-form palette colour becomes the blue form's."""
    swap = {r: b for r, b in zip(red, blue) if r != b}
    im = Image.open(src).convert("RGBA")
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            c = px[x, y]
            if c[3] and c[:3] in swap:
                px[x, y] = swap[c[:3]] + (c[3],)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im.save(dst)


def _reds(red, blue):
    return [(r, b) for r, b in zip(red, blue) if r != b]


def shaded(src, dst, red, blue):
    """A follower sheet / icon: any strongly red pixel takes the blue of the nearest red shade, scaled to its brightness."""
    pairs = _reds(red, blue)
    im = Image.open(src).convert("RGBA")
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            c = px[x, y]
            if not c[3]:
                continue
            h, s, v = colorsys.rgb_to_hsv(*(k / 255 for k in c[:3]))
            if s < 0.45 or not (h > 0.9 or h < 0.06) or v < 0.15:
                continue
            r0, b0 = min(pairs, key=lambda p: sum((a - b) ** 2 for a, b in zip(p[0], c[:3])))
            scale = v / max(max(r0) / 255, 1e-6)
            px[x, y] = tuple(max(0, min(255, round(k * scale))) for k in b0) + (c[3],)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im.save(dst)


def main():
    sys.path.insert(0, _tools())
    import nds5
    n = nds5.Rom().narc("a/0/0/4")
    red, red_s = palette(n[550 * 20 + 18]), palette(n[550 * 20 + 19])
    blue, blue_s = palette(n[732 * 20 + 18]), palette(n[732 * 20 + 19])
    assert red[1:11] == blue[1:11] and red_s[1:11] == blue_s[1:11], "732 is no longer Basculin's Blue-Striped form"
    sp = os.path.join(GAME, "assets", "graphics", "sprites", "pokemon")
    for sub, (r, b) in {"": (red, blue), "back": (red, blue), "shiny": (red_s, blue_s),
                        os.path.join("back", "shiny"): (red_s, blue_s)}.items():
        exact(os.path.join(sp, sub, "550.png"), os.path.join(sp, sub, "%d.png" % FORM_ID), r, b)
    fol = os.path.join(GAME, "assets", "graphics", "dungeon", "followers")
    shaded(os.path.join(fol, "550.png"), os.path.join(fol, "%d.png" % FORM_ID), red, blue)
    shaded(os.path.join(fol, "shiny", "550.png"), os.path.join(fol, "shiny", "%d.png" % FORM_ID), red_s, blue_s)
    ic = os.path.join(GAME, "assets", "graphics", "sprites", "icons")
    shaded(os.path.join(ic, "550.png"), os.path.join(ic, "%d.png" % FORM_ID), red, blue)
    print("wrote Blue-Striped Basculin's pictures as", FORM_ID)


if __name__ == "__main__":
    main()
