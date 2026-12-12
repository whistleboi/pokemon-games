"""Mega Delphox's and Mega Latias's walking sheets (Jordan 12-12).

Delphox: the Generation 9 Pack v3.3.8's (Jordan's download), as it comes. Latias: the "Mega Latios" sheet we had has
LATIAS's amber eyes, so it is hers; Latios gets his red ones. Both shinies in the official yellow-green (ours was green).
Read from git as it was at SOURCE, so a rerun is safe. Run from the game folder: python dev/builders/import_mega_followers.py
"""
import os

from PIL import Image

from fix_gmax_follower_rows import F, original

PACK = "C:/Users/Dad/Games/Python Games/pokemon-games/sources/shared/gen9_pack_followers"
GREEN = {"62cd64": "a5dc3c", "5aa45c": "8cc02e", "4ca54b": "78a828", "3f983f": "658f20", "2c6d2c": "48681a", "332c46": "2f3d18"}
EYES = {("latios", ""): {"a87c1c": "e0284c"}, ("latios", "shiny"): {"225d87": "e07818"}, ("latias", "shiny"): {"225d87": "1f8fa0"}}


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def recolour(im, table):
    table = {rgb(a): rgb(b) for a, b in table.items()}
    im.putdata([table.get(p[:3], p[:3]) + (p[3],) for p in im.get_flattened_data()])
    return im


def main():
    for shiny in ("", "shiny"):
        Image.open(os.path.join(PACK, shiny, "DELPHOX_1.png")).convert("RGBA").save(os.path.join(F, shiny, "655_mega.png"))
        for name, dex in (("latias", 380), ("latios", 381)):
            im = original("/".join(x for x in (F, shiny, "381_mega.png") if x))
            recolour(im, {**(GREEN if shiny else {}), **EYES.get((name, shiny), {})}).save(os.path.join(F, shiny, f"{dex}_mega.png"))
    print("655, 380, 381: normal and shiny")


if __name__ == "__main__":
    main()
