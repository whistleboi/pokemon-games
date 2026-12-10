"""Copy the ride Pokemon's walking sheets into assets/graphics/dungeon/rides/ (12-02, the hub for Jordan: "Make riding sprite bases
for regions with riding pokemon"; src/world/rides.py draws you seated on them).

Sources (both already credited in CREDITS.md, both in Jordan's sources folder):
- Pokemon Everlasting X and Devastating Y (Beta v1.5), Graphics/Characters: its Ride Pager sheets - 4 x 4, 64 px cells, the
  Pokemon alone (rows down, left, right, up; columns the steps): Alola's seven rides and Kalos's Rhyhorn, Mamoswine, Gogoat.
- The Pokemon Legends Apotheosis Resource Pack (delusionsofgrandr), Characters/Followers: Hisui's five rides and Skiddo,
  the same layout.

    python dev/builders/import_ride_sheets.py
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
SOURCES = os.path.normpath(os.path.join(REPO, "..", "sources")) if os.path.isdir(os.path.join(REPO, "..", "sources")) else \
    r"C:\Users\Dad\Games\Python Games\pokemon-games\sources"
EXDY = os.path.join(SOURCES, "kalos", "(Beta v1.5) Pokemon Everlasting X Devastating Y", "(Beta v1.5) Pokemon Everlasting X Devastating Y",
                    "Graphics", "Characters")
APOTHEOSIS = os.path.join(SOURCES, "hisui", "Pokemon Legends Apotheosis Resource Pack", "Characters", "Followers")
SHEETS = {name: (EXDY, name) for name in ("TAUROS", "LAPRAS", "SHARPEDO", "MACHAMP", "MUDSDALE", "STOUTLAND", "CHARIZARD",
                                           "RHYHORN", "MAMOSWINE", "GOGOAT")}
SHEETS.update({name: (APOTHEOSIS, name) for name in ("WYRDEER", "BASCULEGION", "SNEASLER", "BRAVIARY", "URSALUNA", "SKIDDO")})
OUT = os.path.join(REPO, "assets", "graphics", "dungeon", "rides")


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, (folder, src) in SHEETS.items():
        shutil.copyfile(os.path.join(folder, src + ".png"), os.path.join(OUT, name.lower() + ".png"))
        print(name.lower() + ".png")


if __name__ == "__main__":
    main()
