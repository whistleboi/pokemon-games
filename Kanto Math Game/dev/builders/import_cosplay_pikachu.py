"""Cosplay Pikachu's six Contest costumes (Hoenn, forms 2260-2265 in hoenn_area_data FORM_MAP; 12-14): the Pokemon
Essentials Generation 9 Pack v3.3.8's PIKACHU_2 to _7 (Graphics/Pokemon Front, Back and their shiny folders; matched
by eye: 2 Cosplay, 3 Belle, 4 Libre, 5 Ph.D., 6 Pop Star, 7 Rock Star) into assets/graphics/sprites/pokemon/<id>.png,
shiny/, back/ and back/shiny/ - where assets.get_pokemon_image looks for a FORM_MAP id's picture (the Pokedex too).
The pack draws fronts at 2x and backs at 3x: 96 px here, as the other form ids. Their walking sheets are
followers/25_<costume>.png (from the pack's Characters/Followers).

    python -I dev/builders/import_cosplay_pikachu.py      (PACK=<the pack's folder>, else Downloads)
"""
import os
from PIL import Image

GAME = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PACK = os.environ.get("PACK") or os.path.join(os.path.expanduser("~"), "Downloads", "Generation 9 Pack v3.3.8")
OUT = os.path.join(GAME, "assets", "graphics", "sprites", "pokemon")
PARTS = (("Front", ""), ("Front shiny", "shiny"), ("Back", "back"), ("Back shiny", os.path.join("back", "shiny")))
FORMS = {2260: 7, 2261: 3, 2262: 6, 2263: 5, 2264: 4, 2265: 2}   # rock_star, belle, pop_star, phd, libre, cosplay


def main():
    for fid, n in FORMS.items():
        for folder, sub in PARTS:
            im = Image.open(os.path.join(PACK, "Graphics", "Pokemon", folder, "PIKACHU_%d.png" % n)).convert("RGBA")
            im.resize((96, 96), Image.NEAREST).save(os.path.join(OUT, sub, "%d.png" % fid))
        print(fid, "<- PIKACHU_%d" % n)


if __name__ == "__main__":
    main()
