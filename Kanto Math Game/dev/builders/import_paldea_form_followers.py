"""The born forms' following sheets (12-12, src/pokemon/variants.py's 9002, 9004-9008): the Pokemon Legends Apotheosis Resource
Pack's (Jordan's copy in sources/hisui; the pack isn't redistributed, its follower artists are on its Full Sprites Credit
List: CREDITS.md), normal and shiny, copied as they are to assets/graphics/dungeon/followers/<species>_<form>.png. Each was
looked at beside the form's battle front: TATSUGIRI_1 is the pink Droopy one, TATSUGIRI_2 the yellow Stretchy.
Female Indeedee keeps her own (876_female, another artist's); the East Sea Shellos and Gastrodon are Sinnoh's.

    python -I dev/builders/import_paldea_form_followers.py <the pack's Characters folder>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "assets", "graphics", "dungeon", "followers"))
SHEETS = {"OINKOLOGNE_1": "916_female", "TOXTRICITY_1": "849_low_key", "DUDUNSPARCE_1": "982_three_segment",
          "MAUSHOLD_1": "925_family_of_three", "TATSUGIRI_1": "978_droopy", "TATSUGIRI_2": "978_stretchy"}

if __name__ == "__main__":
    for src, name in SHEETS.items():
        shutil.copyfile(os.path.join(sys.argv[1], "Followers", src + ".png"), os.path.join(OUT, name + ".png"))
        shutil.copyfile(os.path.join(sys.argv[1], "Followers shiny", src + ".png"), os.path.join(OUT, "shiny", name + ".png"))
    print(len(SHEETS), "forms, normal and shiny")
