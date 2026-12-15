"""Crowned Zacian and Zamazenta's battle pictures (12-07, Jordan: "make ... the Rusted Sword and Shield work"): from
Pokemon Everlasting X and Devastating Y's Graphics/Pokemon (sources/kalos, a Pokemon Essentials fan game; form _1 is
the Crowned one) into assets/graphics/sprites/pokemon/mega/<id>_crowned.png (front), back/, shiny/ and back/shiny/ - where
src/pokemon/forms.py apply_form looks for a battle form's picture. Fronts are 96 px as ours; the backs are drawn at
double size (160 px), so they are halved to 80 px and stood at the bottom middle of a 96 px frame.

    python -I dev/builders/import_crowned_sprites.py      (from the game folder)
"""
import os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.abspath(os.path.join(HERE, "..", ".."))
EVX = os.path.join("sources", "kalos", "(Beta v1.5) Pokemon Everlasting X Devastating Y",
                   "(Beta v1.5) Pokemon Everlasting X Devastating Y", "Graphics", "Pokemon")
ROOT = GAME
while not os.path.isdir(os.path.join(ROOT, EVX)) and os.path.dirname(ROOT) != ROOT:   # (pokemon-games, from the main
    ROOT = os.path.dirname(ROOT)                                                     #  checkout or a worktree)
SRC = os.path.join(ROOT, EVX)
OUT = os.path.join(GAME, "assets", "graphics", "sprites", "pokemon", "mega")
NAMES = {888: "ZACIAN_1", 889: "ZAMAZENTA_1"}
PARTS = (("Front", ""), ("Front shiny", "shiny"), ("Back", "back"), ("Back shiny", os.path.join("back", "shiny")))


def main():
    for pid, name in NAMES.items():
        for folder, sub in PARTS:
            im = Image.open(os.path.join(SRC, folder, name + ".png")).convert("RGBA")
            if folder.startswith("Back"):
                half = im.resize((im.width // 2, im.height // 2), Image.NEAREST)
                im = Image.new("RGBA", (96, 96), (0, 0, 0, 0))
                im.alpha_composite(half, ((96 - half.width) // 2, 96 - half.height))
            dest = os.path.join(OUT, sub)
            os.makedirs(dest, exist_ok=True)
            im.save(os.path.join(dest, f"{pid}_crowned.png"))
            print(pid, folder, "->", os.path.relpath(os.path.join(dest, f"{pid}_crowned.png"), GAME))


if __name__ == "__main__":
    main()
