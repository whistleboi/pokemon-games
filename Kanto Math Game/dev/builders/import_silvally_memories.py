"""Silvally's 17 type pictures (Alola gap G1, 12-14; Jordan: "Silvally's Memories set its type and Multi-Attack"): the
Pokemon Essentials Generation 9 Pack v3.3.8's SILVALLY_<n> (Graphics/Pokemon; n is the type's place in Essentials' type
order: 1 Fighting ... 8 Steel, 10 Fire ... 18 Fairy - 9 is the "???" type, none drawn) into
assets/graphics/sprites/pokemon/mega/773_<type>.png, back/, shiny/ and back/shiny/ - where src/pokemon/forms.py
apply_form looks for a battle form's picture. The pack draws fronts at 2x and backs at 3x: 96 px here, as Ash-Greninja.

    python -I dev/builders/import_silvally_memories.py      (PACK=<the pack's folder>, else Downloads)
"""
import os
from PIL import Image

GAME = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PACK = os.environ.get("PACK") or os.path.join(os.path.expanduser("~"), "Downloads", "Generation 9 Pack v3.3.8")
OUT = os.path.join(GAME, "assets", "graphics", "sprites", "pokemon", "mega")
PARTS = (("Front", ""), ("Front shiny", "shiny"), ("Back", "back"), ("Back shiny", os.path.join("back", "shiny")))
TYPES = {1: "fighting", 2: "flying", 3: "poison", 4: "ground", 5: "rock", 6: "bug", 7: "ghost", 8: "steel",
         10: "fire", 11: "water", 12: "grass", 13: "electric", 14: "psychic", 15: "ice", 16: "dragon", 17: "dark",
         18: "fairy"}


def main():
    for n, t in TYPES.items():
        for folder, sub in PARTS:
            im = Image.open(os.path.join(PACK, "Graphics", "Pokemon", folder, "SILVALLY_%d.png" % n)).convert("RGBA")
            im = im.resize((96, 96), Image.NEAREST)
            im.save(os.path.join(OUT, sub, "773_%s.png" % t))
        print(t, "<- SILVALLY_%d" % n)


if __name__ == "__main__":
    main()
