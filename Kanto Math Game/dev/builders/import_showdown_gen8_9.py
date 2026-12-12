"""python dev/builders/import_showdown_gen8_9.py : Gen 8-9's battle pictures from Showdown's set (Jordan 12-12).

One set for the front, the back and both shinies of 810-1025: the Smogon Sprite Project's Black / White-style sprites as
Pokemon Showdown serves them (sources/showdown_gen5_pokemon/{front,back,shiny,back_shiny}/<id>.png, from
play.pokemonshowdown.com/sprites/gen5, gen5-back, gen5-shiny, gen5-back-shiny; ids.json = number -> Showdown's name).
Before, 142 of them had no shiny front and showed their normal colours. #9 only gets the shiny front it lacked.

Showdown has no real back for Gen 9 yet: its "back" is the front flipped. Where ours is a real back, ours stays, with
its shiny back. And where it has no pixel art, only a shrunken 3D render (PIXEL), ours stays too: its "shiny" is then
often the normal render again. Rerun after a newer download: real art then takes ours' place.
(Pawmo, Naclstack, Toedscruel and Rabsca: our fronts' shinies come from recolor_shiny_fronts.py.)
Forms (altform/, mega/, gmax/, ids over 1025) are not touched."""
import os
import shutil

from PIL import Image, ImageChops, ImageOps

GAME = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(GAME, "assets", "graphics", "sprites", "pokemon")


def source():
    d = GAME
    while os.path.dirname(d) != d:
        p = os.path.join(d, "sources", "showdown_gen5_pokemon")
        if os.path.isdir(p):
            return p
        d = os.path.dirname(d)
    raise SystemExit("sources/showdown_gen5_pokemon not found")


PIXEL = 256   # more colours than this: a render, not pixel art (the set's sprites have under 64)


def render(path):
    return Image.open(path).convert("RGBA").getcolors(PIXEL) is None


def flipped(front, back):
    """True when the picture at `back` is the one at `front` mirrored (up to where it stands in the frame)."""
    a = ImageOps.mirror(Image.open(front).convert("RGBA"))
    b = Image.open(back).convert("RGBA")
    if not a.getbbox() or not b.getbbox():
        return False
    a, b = a.crop(a.getbbox()), b.crop(b.getbbox())
    if a.size != b.size:
        return False
    diff = ImageChops.difference(a.convert("RGB"), b.convert("RGB")).convert("L").point(lambda v: 255 if v > 10 else 0)
    return diff.histogram()[255] < a.width * a.height * 0.05


def main():
    src = source()
    sd = lambda view, n: os.path.join(src, view, f"{n}.png")
    ours = lambda *p: os.path.join(OUT, *p)
    kept, renders = [], []
    shutil.copyfile(sd("shiny", 9), ours("shiny", "9.png"))
    for n in range(810, 1026):
        name = f"{n}.png"
        back = ours("back", name)
        # (judged before the front is replaced: ours may be a flip of our old front, or of Showdown's)
        real = os.path.exists(back) and os.path.exists(ours("back", "shiny", name)) and not flipped(sd("front", n), back) \
            and not (os.path.exists(ours(name)) and flipped(ours(name), back))
        if render(sd("front", n)) or render(sd("shiny", n)):
            renders.append(n)
            continue
        shutil.copyfile(sd("front", n), ours(name))
        shutil.copyfile(sd("shiny", n), ours("shiny", name))
        if real and flipped(sd("front", n), sd("back", n)):
            kept.append(n)
            continue
        shutil.copyfile(sd("back", n), back)
        shutil.copyfile(sd("back_shiny", n), ours("back", "shiny", name))
    print("fronts and shinies:", 216 - len(renders), "\nrenders only, ours kept:", len(renders), renders,
          "\nno shiny front yet:", [n for n in range(810, 1026) if not os.path.exists(ours("shiny", f"{n}.png"))],
          "\nour own real backs kept:", len(kept), kept)


if __name__ == "__main__":
    main()
