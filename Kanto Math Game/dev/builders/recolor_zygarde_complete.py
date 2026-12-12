"""Zygarde Complete Forme's shiny walking sheet: its own sheet in the shiny colours of the model in Jordan's Ultra Moon
file (white body, teal, cream claws; the mask, mouth and core stay black):
python dev/builders/recolor_zygarde_complete.py [out file]"""
import os, sys

from PIL import Image

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../assets/graphics/dungeon/followers")
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
BODY = {"292424": "fcfcfc", "191616": "d6dce6", "110f0f": "bcc4d2", "080808": "8e98aa", "000000": "8e98aa"}
REST = {"52b832": "34b898", "4dac2f": "2ca488", "48a02c": "2ca488", "234c17": "14604e"}
CREAM = {"ffffff": "fff4b0", "f7f7f7": "fff4b0", "afafaf": "d8bc6c"}
RAINBOW = {"1e7bb8", "e27b1d", "d4741b", "d71e1d", "693a8c", "713e97"}
HEAD, BELT, CORE = range(0, 23), range(27, 34), range(33, 43)     # rows of a 60-pixel cell

if __name__ == "__main__":
    im = Image.open(F + "/718_complete.png").convert("RGBA"); out = im.copy(); p, q = im.load(), out.load(); W, H = im.size
    n = lambda x, y: "%02x%02x%02x" % p[x, y][:3] if 0 <= x < W and 0 <= y < H and p[x, y][3] > 99 else None
    near = lambda x, y, r: [n(x + i, y + j) for i in range(-r, r + 1) for j in range(-r, r + 1)]
    white = ("ffffff", "f7f7f7")
    for y in range(H):
        for x in range(W):
            c = n(x, y)
            if not c:
                continue
            row, col, view = y % 120 // 2, x % 120 // 2, y // 120
            head = row in HEAD
            core = view == 0 and row in CORE and 25 <= col <= 35
            belt = row in BELT and view != 3
            if c in BODY:
                rim = any(k is None for k in (n(x + 2, y), n(x - 2, y), n(x, y + 2), n(x, y - 2)))
                dark = rim or core or head and any(k in white for k in near(x, y, 4)) or belt and any(k in RAINBOW or k in white for k in near(x, y, 2))
                c = "101014" if dark else BODY[c]
            elif c in CREAM:
                c = c if head or core or belt else CREAM[c]
            else:
                c = REST.get(c, c)
            q[x, y] = (*rgb(c), 255)
    dest = sys.argv[1] if len(sys.argv) > 1 else F + "/shiny/718_complete.png"
    out.save(dest); print(dest)
