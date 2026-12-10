"""USUM's seven cap Pikachu (forms 7045-7051, alola_area_data FORM_MAP): battle sprites, front and back, from Pokemon
Everlasting X / Devastating Y's EBDX battlers PIKACHU_8..14 (Essentials' numbers: 8 Original ... 14 Partner, 15 World
- Sword / Shield's, galar_area_data FORM_MAP 8008), as Oricorio's styles were (batch 17). Their walking sheets come through import_essentials_form_followers.py.
-> assets/graphics/sprites/pokemon/altform/25_<cap>_cap.png and back/ (loader.FORM_ART). 12-09.

    python -I dev/builders/import_cap_pikachu.py [<sources folder>]
"""
import os
import shutil
import sys

SRC = sys.argv[1] if len(sys.argv) > 1 else r"C:\Users\Dad\Games\Python Games\pokemon-games\sources"
EBDX = os.path.join(SRC, "kalos", "(Beta v1.5) Pokemon Everlasting X Devastating Y",
                    "(Beta v1.5) Pokemon Everlasting X Devastating Y", "Graphics", "EBDX", "Battlers")
CAPS = ["original", "hoenn", "sinnoh", "unova", "kalos", "alola", "partner", "world"]   # ("world": Sword / Shield's, Galar form 8008 - 12-09)
OUT = os.path.join("assets", "graphics", "sprites", "pokemon", "altform")

for i, cap in enumerate(CAPS):
    for side, sub in (("Front", ""), ("Back", "back")):
        out = os.path.join(OUT, sub, f"25_{cap}_cap.png")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        shutil.copyfile(os.path.join(EBDX, side, f"PIKACHU_{8 + i}.png"), out)
print(len(CAPS) * 2, "battle sprites")
