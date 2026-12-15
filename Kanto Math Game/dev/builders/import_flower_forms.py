"""Flabebe, Floette and Florges in their five flower colours (Jordan 12-01: "Add the floette colors"). Red is the plain
form; Yellow, Orange, Blue and White are forms of their own (Kalos's FORM_MAP 6017-6028), with the Generation 9 Pack
(v3.3.8)'s art: battle sprites front / back / shiny (halved / cut to our 96 px), party icons, and following sheets
(Floette's own colour sheets Jordan put in the followers folder). X / Y's wild flower patches already name the colour
(the slots' form numbers: 0 red, 1 yellow, 2 orange, 3 blue, 4 white - src/world/wild_tables.py FORM_IDS), and each
colour evolves into its own colour (pokemon_evolutions.json).

    python dev/builders/import_flower_forms.py [<the pack's Graphics folder>] [<a folder holding 670_1..4.png>]
"""
import json
import os
import shutil
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))
ASSETS = os.path.join(GAME, "assets")
PACK = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.expanduser("~"), "Downloads", "Generation 9 Pack v3.3.8", "Graphics")
FLOETTE_DIR = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ASSETS, "graphics", "dungeon", "followers")

COLOURS = {1: "yellow", 2: "orange", 3: "blue", 4: "white"}   # (the pack's and X's form numbers; 0 is red, the plain form)
SPECIES = {669: "FLABEBE", 670: "FLOETTE", 671: "FLORGES"}
FIRST_ID = 6017


def form_id(sp, n):
    return FIRST_ID + (sp - 669) * 4 + (n - 1)


def _fit(src, out, size=96):
    """The pack's sprite (192 or 288 px, whole-pixel art) to our size, cut by a whole step."""
    im = Image.open(src).convert("RGBA")
    k = im.width // size
    im = im.resize((im.width // k, im.height // k), Image.NEAREST) if k > 1 else im
    if im.size != (size, size):
        can = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        can.alpha_composite(im, ((size - im.width) // 2, size - im.height))
        im = can
    im.save(out)


def main():
    sp_dir = os.path.join(ASSETS, "graphics", "sprites", "pokemon")
    fol = os.path.join(ASSETS, "graphics", "dungeon", "followers")
    names = json.load(open(os.path.join(ASSETS, "data", "pokemon_names.json"), encoding="utf-8"))
    form_map = {}
    for sp, pack_name in SPECIES.items():
        for n, colour in COLOURS.items():
            fid = form_id(sp, n)
            f = "%s_%d.png" % (pack_name, n)
            _fit(os.path.join(PACK, "Pokemon", "Front", f), os.path.join(sp_dir, "%d.png" % fid))
            _fit(os.path.join(PACK, "Pokemon", "Back", f), os.path.join(sp_dir, "back", "%d.png" % fid))
            _fit(os.path.join(PACK, "Pokemon", "Front shiny", f), os.path.join(sp_dir, "shiny", "%d.png" % fid))
            _fit(os.path.join(PACK, "Pokemon", "Back shiny", f), os.path.join(sp_dir, "back", "shiny", "%d.png" % fid))
            shutil.copyfile(os.path.join(PACK, "Pokemon", "Icons", f), os.path.join(ASSETS, "graphics", "sprites", "icons", "%d.png" % fid))
            walk = os.path.join(PACK, "Characters", "Followers", f)
            if sp == 670:
                walk = os.path.join(FLOETTE_DIR, "670_%d.png" % n)
            shutil.copyfile(walk, os.path.join(fol, "%d_%s.png" % (sp, colour)))
            shiny_walk = os.path.join(PACK, "Characters", "Followers shiny", f)
            if os.path.isfile(shiny_walk):
                shutil.copyfile(shiny_walk, os.path.join(fol, "shiny", "%d_%s.png" % (sp, colour)))
            # (named as the species, so its evolution key is FLABEBE_YELLOW; the game shows "YELLOW FLABEBE")
            form_map[str(fid)] = {"id": sp, "form": colour, "name": names[str(sp)].title()}
    print(json.dumps(form_map))


if __name__ == "__main__":
    main()
