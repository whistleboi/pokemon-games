"""Galar G9 (12-15, the hub's call for Jordan: male + female walkers only): the player's Gym Challenge uniform on the
generic walking sheets (trchar000_1 = male, trchar001 = female), one per Gym type of Sword and Shield plus the
Champion's. Sword / Shield's uniform (Gloria's and Victor's artwork, Bulbapedia): a white jersey with a coloured side
panel, white shorts, long socks - drawn here by recolouring the clothes only (hat, hair, face, bag left as they are):
jacket / top -> white with the type's colour where the sheet had its dark side colour, trousers / skirt -> white
shorts, lower legs -> grey socks. Rows are told by height in each 32 x 48 frame, offset by the walking bounce.

    python -I dev/builders/galar_uniforms.py   -> characters/galar/gl_uni_<male|female>_<type>.png
"""
import os
from PIL import Image

GAME = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHARS = os.path.join(GAME, "assets", "graphics", "dungeon", "characters")
OUT = os.path.join(CHARS, "galar")

TYPES = {"grass": (64, 168, 72), "water": (56, 120, 216), "fire": (232, 88, 40), "fighting": (200, 96, 40),
         "ghost": (112, 72, 160), "fairy": (232, 120, 176), "rock": (152, 120, 72), "ice": (96, 192, 224),
         "dark": (64, 60, 72), "dragon": (72, 64, 184), "champion": (200, 40, 48)}
WHITE, SHADE, SOCK = (240, 240, 248), (196, 196, 216), (176, 176, 196)
GOLD = (224, 184, 64)

NAVY, RED, LILAC, WHITE0 = (56, 56, 120), (192, 56, 56), (176, 176, 208), (232, 232, 248)
# who: (sheet, torso rows, shorts rows, sock rows: at the frame's own top row 8), clothes colour -> role
SHEETS = {
    "male": ("trchar000_1.png", (30, 37), (38, 39), (40, 41),
             {RED: "white", NAVY: "accent", LILAC: "shade", WHITE0: "white", (112, 160, 192): "white", (248, 104, 72): "accent"}),
    "female": ("trchar001.png", (32, 39), (38, 41), (42, 43),
               {NAVY: "accent", (64, 64, 208): "accent_lt", (248, 216, 88): "white", (184, 152, 56): "shade",
                (112, 160, 192): "shade", RED: "white", WHITE0: "white", LILAC: "shade", (248, 104, 72): "accent"}),
}


def colours(t):
    dark = tuple(round(c * 0.62) for c in t)
    lt = tuple(round(c + (255 - c) * 0.35) for c in t)
    shade = GOLD if t == TYPES["champion"] else SHADE
    return {"white": WHITE, "shade": shade, "accent": t, "accent_dk": dark, "accent_lt": lt}


def make(who, t):
    name, torso, shorts, socks, roles = SHEETS[who]
    im = Image.open(os.path.join(CHARS, name)).convert("RGBA")
    out = im.copy()
    src, px = im.load(), out.load()
    cols = colours(t)
    for cy in range(4):
        for cx in range(4):
            x0, y0 = cx * 32, cy * 48
            top = min((y for y in range(y0, y0 + 48) for x in range(x0, x0 + 32) if src[x, y][3]), default=y0 + 8) - y0
            off = top - 8
            for y in range(y0, y0 + 48):
                r = y - y0 - off
                for x in range(x0, x0 + 32):
                    p = src[x, y]
                    if not p[3]:
                        continue
                    c = p[:3]
                    if torso[0] <= r <= torso[1] and c in roles:
                        px[x, y] = cols[roles[c]] + (p[3],)
                    elif shorts[0] <= r <= shorts[1] and c in roles:
                        px[x, y] = (cols["accent"] if roles[c] == "accent" else WHITE) + (p[3],)
                    elif socks[0] <= r <= socks[1] and c in roles:
                        px[x, y] = SOCK + (p[3],)
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    for who in SHEETS:
        for ty, t in TYPES.items():
            make(who, t).save(os.path.join(OUT, "gl_uni_%s_%s.png" % (who, ty)))
    print("wrote %d sheets" % (len(SHEETS) * len(TYPES)))


if __name__ == "__main__":
    main()
