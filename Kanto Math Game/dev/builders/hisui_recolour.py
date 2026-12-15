"""Colour swaps of a fan sheet into a Hisui character (12-01): Jordan picks a template sheet, we swap its colours.

    python dev/builders/hisui_recolour.py        (run by dev/builders/hisui_people.py)

Kamado (Jordan 12-01: "kamado template. use color swaps"): sources/hisui/use for kamado.png - a grey-haired man in a
purple coat with a red sash - turned into the Commander's look: dark hair, the Galaxy Team's navy coat, a gold sash.
Each entry: source file, {(r, g, b): (r, g, b)} for the whole cell, and {..} only in the head (the top `head` rows of
each 64 px cell), so a colour shared by hair and clothes can differ."""
import os

from PIL import Image
import sys
sys.path.append(os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")))
from src.core.sprite_paths import char_at   # noqa: E402  (a sheet wherever it is under characters/: ROADMAP_SPRITES 3a)

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))

SWAPS = {
    "kamado": {
        "src": "use for kamado.png", "head": 42,   # (the hair reaches row 41 at the back; row 32-35 light grey = the collar, kept)
        "head_only": {(152, 160, 160): (70, 70, 80), (120, 120, 136): (44, 44, 54)},
        "all": {(80, 64, 88): (38, 50, 94), (120, 88, 128): (66, 86, 142), (48, 56, 80): (22, 28, 58),
                (146, 53, 37): (178, 134, 42), (207, 91, 71): (234, 190, 76), (168, 160, 200): (190, 196, 214)},
    },
}


def _sources():
    d = GAME
    for _ in range(8):
        c = os.path.join(d, "sources", "hisui")
        if os.path.isdir(c):
            return c
        d = os.path.dirname(d)
    raise SystemExit("sources/hisui not found")


def recolour(name, out):
    s = SWAPS[name]
    im = Image.open(os.path.join(_sources(), s["src"])).convert("RGBA")
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            c = px[x, y]
            if not c[3]:
                continue
            rgb = tuple(c[:3])
            new = (s["head_only"].get(rgb) if y % 64 < s["head"] else None) or s["all"].get(rgb)
            if new:
                px[x, y] = new + (c[3],)
    im.save(out)


def main(out_dir=None):
    out_dir = out_dir or os.path.join(GAME, "assets", "graphics", "dungeon", "characters")
    for name in SWAPS:
        recolour(name, char_at(out_dir, "hi_%s.png" % name))
    return list(SWAPS)


if __name__ == "__main__":
    print("wrote", main())
