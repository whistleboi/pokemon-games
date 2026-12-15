"""Galar G9 (12-15): Shield's own League Card art -> assets/graphics/galar_card/.
Reads kanto_handoff/galar_rom_tools/cache/lcard (swlcard.py's PNGs, from bin/appli/trlicence) and keeps the half-size
card (400 x 480): backgrounds bg_NN.jpg (0-81: the base game's 56 + the Isle's 26, in Bulbapedia's order), effects
fx_NN.png (0-25), frames fr_NN.png (0-27), coatings co_NN.png (0-8, the foil's pattern - the texture's green channel - as a grey mask).

    python -I dev/builders/galar_lcard.py
"""
import os
from PIL import Image

GAME = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(GAME, "assets", "graphics", "galar_card")
W, H = 400, 480


def source():
    d = GAME
    for _ in range(8):
        p = os.path.join(d, "kanto_handoff", "galar_rom_tools", "cache", "lcard")
        if os.path.isdir(p):
            return p
        d = os.path.dirname(d)
    raise SystemExit("no kanto_handoff/galar_rom_tools/cache/lcard: run swlcard.py first")


def main():
    src = source()
    os.makedirs(OUT, exist_ok=True)
    n = 0
    for kind, tag, count in (("bg1", "bg", 82), ("bg2", "fx", 26), ("frame", "fr", 28), ("hologram", "co", 9)):
        for i in range(count):
            im = Image.open(os.path.join(src, "%s_%02d.png" % (kind, i)))
            if tag == "bg":
                im.convert("RGB").resize((W, H), Image.LANCZOS).save(os.path.join(OUT, "bg_%02d.jpg" % i), quality=88)
            elif tag == "co":
                im.convert("RGBA").getchannel("G").resize((W // 2, H // 2), Image.LANCZOS).save(os.path.join(OUT, "co_%02d.png" % i), optimize=True)
            else:
                im.convert("RGBA").resize((W, H), Image.LANCZOS).save(os.path.join(OUT, "%s_%02d.png" % (tag, i)), optimize=True)
            n += 1
    print(n, "files ->", OUT)


if __name__ == "__main__":
    main()
