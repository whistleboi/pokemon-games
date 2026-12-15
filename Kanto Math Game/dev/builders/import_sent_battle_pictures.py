"""python dev/builders/import_sent_battle_pictures.py : battle pictures Jordan sent for Pokemon whose set was incomplete.

sources/battle_pictures_sent/<id>_<name>/{front,back,shiny,back_shiny}.png (any of the four), 192 x 192 with every pixel
doubled, or 96 x 96 -> assets/graphics/sprites/pokemon/<id>.png, back/, shiny/, back/shiny/. A shiny that is the front's
drawing a pixel or two aside is moved onto it, so the Pokemon doesn't shift. Run after import_showdown_gen8_9.py."""
import os
import re

from PIL import Image

GAME = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(GAME, "assets", "graphics", "sprites", "pokemon")
VIEWS = {"front": "", "back": "back", "shiny": "shiny", "back_shiny": os.path.join("back", "shiny")}


def source():
    d = GAME
    while os.path.dirname(d) != d:
        p = os.path.join(d, "sources", "battle_pictures_sent")
        if os.path.isdir(p):
            return p
        d = os.path.dirname(d)
    raise SystemExit("sources/battle_pictures_sent not found")


def load(path):
    im = Image.open(path).convert("RGBA")
    if im.size == (192, 192):
        half = im.resize((96, 96), Image.NEAREST)
        if half.resize(im.size, Image.NEAREST).tobytes() != im.tobytes():   # (tobytes: getbbox on RGBA sees only alpha)
            raise SystemExit(f"{path}: not a clean 2x picture")
        im = half
    if im.size != (96, 96):
        raise SystemExit(f"{path}: {im.size}, not 96 x 96")
    return im


def onto(im, ref):
    """im moved so its outline lies on ref's, when the two are the same drawing; else im as it is."""
    a, b = im.getbbox(), ref.getbbox()
    if not a or not b or (a[2] - a[0], a[3] - a[1]) != (b[2] - b[0], b[3] - b[1]):
        return im
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.paste(im.crop(a), b[:2])
    return out


def main():
    root = source()
    for folder in sorted(os.listdir(root)):
        m = re.match(r"(\d+)_", folder)
        if not m:
            continue
        name, done = f"{m.group(1)}.png", []
        for view, sub in VIEWS.items():
            path = os.path.join(root, folder, view + ".png")
            if os.path.exists(path):
                im = load(path)
                base = {"shiny": "", "back_shiny": "back"}.get(view)
                if base is not None and os.path.exists(os.path.join(OUT, base, name)):
                    im = onto(im, Image.open(os.path.join(OUT, base, name)).convert("RGBA"))
                im.save(os.path.join(OUT, sub, name))
                done.append(view)
        print(folder, done)


if __name__ == "__main__":
    main()
