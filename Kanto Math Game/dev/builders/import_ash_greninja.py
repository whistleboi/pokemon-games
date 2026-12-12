"""Ash-Greninja's battle pictures (12-12, Jordan: "send battlebond to alola for them to implement"): the Pokemon Essentials
Generation 9 Pack v3.3.8's GRENINJA_2 (Graphics/Pokemon; the same drawing as our altform/658_ash.png, with the official dark
shiny, front and back) into assets/graphics/sprites/pokemon/mega/658_ash.png, back/, shiny/ and back/shiny/ - where
src/pokemon/forms.py apply_form looks for a battle form's picture. The pack draws fronts at 2x and backs at 3x: 96 px here.

    python -I dev/builders/import_ash_greninja.py      (PACK=<the pack's folder>, else Downloads)
"""
import os
from PIL import Image

GAME = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PACK = os.environ.get("PACK") or os.path.join(os.path.expanduser("~"), "Downloads", "Generation 9 Pack v3.3.8")
OUT = os.path.join(GAME, "assets", "graphics", "sprites", "pokemon", "mega")
PARTS = (("Front", ""), ("Front shiny", "shiny"), ("Back", "back"), ("Back shiny", os.path.join("back", "shiny")))


def main():
    for folder, sub in PARTS:
        im = Image.open(os.path.join(PACK, "Graphics", "Pokemon", folder, "GRENINJA_2.png")).convert("RGBA")
        im = im.resize((96, 96), Image.NEAREST)
        dest = os.path.join(OUT, sub, "658_ash.png")
        im.save(dest)
        print(folder, "->", os.path.relpath(dest, GAME))


if __name__ == "__main__":
    main()
