"""Hisui people's own Gen 5 walking sheets, drawn 12-09 from Jordan's pictures of each person (Legends: Arceus looks).

Every sheet we make is Gen 5 style (kanto_handoff/standin_sprites/README.md): 128x192, a 4x4 grid of 32x48 frames,
rows down / left / right / up. Each was repainted from one of Black 2's own sheets (b2_c*: same body, head size,
outline and shading), with the eye guard and the checks in dev/hisui/drawn_sheets/sheetkit.py (eyes, leftover colours,
hats centred and resting on the ears, headbands painted out). The finished sheets are kept in
sources/hisui/drawn/g5_<who>.png; the scripts that made them, outside git, are in dev/hisui/drawn_sheets.

These replace the older stand-ins: the generic villager / Security Corps sheets for the requests' people, and the
recoloured wardens and Miss Fortune sisters (hisui_wardens.py, hisui_portraits.py, hisui_zisu.py). Run last by
dev/builders/hisui_people.py, after hisui_gemini.py, so these win. Who uses which sheet: the "figures" entries of
assets/data/dungeon_sprites.json ("AREA:Name": {"sheet": "hi_<who>.png"}).

    python dev/builders/hisui_drawn.py
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.append(GAME)
from src.core.sprite_paths import char_at   # noqa: E402  (a sheet wherever it is under characters/)

CH = os.path.join(GAME, "assets", "graphics", "dungeon", "characters")

# who -> the Black 2 sheet it was repainted from ("from:<who>" = made from another drawn sheet)
WHO = {
    "iscan": "c25", "zeke": "c18", "dagero": "c69", "miller": "c19",
    "ingo": "c207", "morel": "c21", "radisa": "c43", "cogita": "c45",
    "sabi": "c16", "coin": "c15", "charm": "c26", "gaeric": "c230",
    "beauregard": "c46", "clover": "c47", "lian": "c13", "calaba": "c29",
    "brice": "c69", "gully": "c43", "andra": "c21", "wanda": "c47",
    "floaro": "c69", "palina": "c17", "zisu": "c47", "yeo": "c43",
    "belamy": "c73", "sho": "c8", "toshi": "c21", "kichi": "c46",
    "ward": "from:kichi", "bjorn": "from:kichi", "hiemo": "c13", "dominia": "c15",
    "asabei": "from:ward", "marli": "c43", "ceci": "c9", "berra": "c43",
    "risa": "c43", "anise": "c43", "ren": "c46", "dorian": "c46",
    "mani": "c48", "sanqua": "c31", "yota": "c13", "bonn": "c24",
    "almous": "c42", "leif": "c73", "odo": "c73",   # (Yojiro walks on Ren's sheet: the same corps look)
}


def _sources():
    d = GAME
    for _ in range(8):
        c = os.path.join(d, "sources", "hisui", "drawn")
        if os.path.isdir(c):
            return c
        d = os.path.dirname(d)
    raise FileNotFoundError("sources/hisui/drawn")


def main(out_dir=None):
    out_dir = out_dir or CH
    src = _sources()
    for who in WHO:
        dest = char_at(out_dir, "hi_%s.png" % who)
        if not os.path.exists(dest) and os.path.isdir(os.path.join(out_dir, "hisui")):
            dest = os.path.join(out_dir, "hisui", "hi_%s.png" % who)   # (a new sheet goes in Hisui's own folder)
        shutil.copyfile(os.path.join(src, "g5_%s.png" % who), dest)
    return list(WHO)


if __name__ == "__main__":
    print("wrote %d sheets" % len(main()))
