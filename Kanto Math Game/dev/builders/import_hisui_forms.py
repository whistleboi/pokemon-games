"""Origin Forme Dialga / Palkia and Burmy's Sandy / Trash Cloaks (Jordan 12-02, Hisui's left-out pieces: "Origin Formes" as real
forms, "both Burmy cloaks"; his pick: the Revival fan game's set in pokemon-games/sources - credited in CREDITS.md).

Revival (Pokemon Essentials) keeps each form as <SPECIES>_<n>: DIALGA_1 / PALKIA_1 = the Origin Forme, BURMY_1 = Sandy,
BURMY_2 = Trash. Its battle sprites are strips of square frames (the first frame taken), at our scale: each is placed
1:1 on our 96 px canvas, bottom-centred. Its following sheets are our size already (copied). Our names, as Origin
Giratina's: altform/<id>_<form>.png (front), back/<id>-<form>.png, shiny/<id>-<form>.png, shiny/back/ and back/shiny/
<id>-<form>.png, dungeon/followers[/shiny]/<id>_<form>.png.

    python dev/builders/import_hisui_forms.py [<Revival's Graphics folder>]
"""
import os
import shutil
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))
A = os.path.join(GAME, "assets")


def _sources():
    """pokemon-games/sources: the nearest parent folder that holds it (a main checkout or a worktree)."""
    d = GAME
    while True:
        if os.path.isdir(os.path.join(d, "sources")):
            return os.path.join(d, "sources")
        up = os.path.dirname(d)
        if up == d:
            return os.path.join(GAME, "..", "..", "sources")
        d = up


SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(_sources(), "Revival CH3 ENG 1.11", "Revival CH3 ENG 1.11", "Graphics")
FORMS = {("DIALGA_1", 483, "origin"), ("PALKIA_1", 484, "origin"), ("BURMY_1", 412, "sandy"), ("BURMY_2", 412, "trash")}


def _find(d, name):
    return next((os.path.join(d, x) for x in os.listdir(d) if x.upper() == name + ".PNG"), None)


def _frame(src, out, size=96):
    if os.path.exists(out) and "412" in os.path.basename(out) and "altform" not in out:
        return   # (Burmy's cloaks already had back / shiny pictures: kept; only the missing fronts are added)
    im = Image.open(src).convert("RGBA")
    h = im.height
    im = im.crop((0, 0, h, h)) if im.width > h else im
    box = im.getbbox()
    im = im.crop(box)
    if im.width > size or im.height > size:   # (too big for our canvas: down by a whole step)
        k = max(-(-im.width // size), -(-im.height // size))
        im = im.resize((im.width // k, im.height // k), Image.NEAREST)
    can = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    can.alpha_composite(im, ((size - im.width) // 2, size - im.height - 4))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    can.save(out)


def main():
    P = os.path.join(SRC, "Pokemon")
    C = os.path.join(SRC, "Characters")
    for name, sid, form in sorted(FORMS):
        _frame(_find(os.path.join(P, "Front"), name), os.path.join(A, "graphics", "sprites", "pokemon", "altform", "%d_%s.png" % (sid, form)))
        _frame(_find(os.path.join(P, "Back"), name), os.path.join(A, "graphics", "sprites", "pokemon", "back", "%d-%s.png" % (sid, form)))
        _frame(_find(os.path.join(P, "Front shiny"), name), os.path.join(A, "graphics", "sprites", "pokemon", "shiny", "%d-%s.png" % (sid, form)))
        for sub in ("shiny/back", "back/shiny"):
            _frame(_find(os.path.join(P, "Back shiny"), name),
                   os.path.join(A, "graphics", "sprites", "pokemon", *sub.split("/"), "%d-%s.png" % (sid, form)))
        for sub, dst in (("Followers", ""), ("Followers shiny", "shiny")):
            out = os.path.join(A, "graphics", "dungeon", "followers", dst, "%d_%s.png" % (sid, form))
            os.makedirs(os.path.dirname(out), exist_ok=True)
            shutil.copyfile(_find(os.path.join(C, sub), name), out)
        print(sid, form)


if __name__ == "__main__":
    main()
