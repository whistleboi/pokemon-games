"""Jordan's own Gemini walking sheets for Hisui (12-08, the Stand-in Trainer Sprites page's Hisui overworld prompt 1).

Every sheet we make is Gen 5 style (Jordan 12-08, kanto_handoff/standin_sprites/README.md): 128x192, a 4x4 grid of
32x48 frames, rows down / left / right / up. Sources are sources/hisui/gemini_batch1_<n>.png:
    _1 Warden Arezu   (red hair, the Diamond Clan's navy wrap)            128x192, copied as it is
    _2 Choy           (purple hair, glasses, teal kimono, cloth apron)    832x1248, shrunk 6.5x
    _3 Warden Mai     (dark-blue hair, a white scarf, red boots)          832x1248, shrunk 6.5x
    _4 Commander Kamado (bearded, a fur-trimmed black-and-gold robe)       128x192, copied as it is
The shrink is a clean one (no keying: the big ones already have a see-through background); the edge is then made hard
(alpha 0 or 255) like the game's other Gen 5 sheets. These replace the older stand-ins hi_kamado (hisui_recolour.py),
hi_mai / hi_arezu (hisui_wardens.py) and Choy's generic villager sheet; run by dev/builders/hisui_people.py after those,
so these win.

    python dev/builders/hisui_gemini.py
"""
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))
CH = os.path.join(GAME, "assets", "dungeon", "characters")
SIZE = (128, 192)

SHEETS = {"arezu": "gemini_batch1_1.png", "choy": "gemini_batch1_2.png", "mai": "gemini_batch1_3.png",
          "kamado": "gemini_batch1_4.png"}


def _sources():
    d = GAME
    for _ in range(8):
        c = os.path.join(d, "sources", "hisui")
        if os.path.isdir(c):
            return c
        d = os.path.dirname(d)
    raise FileNotFoundError("sources/hisui")


def sheet(src):
    im = Image.open(src).convert("RGBA")
    if im.size != SIZE:
        if (im.width * SIZE[1]) != (im.height * SIZE[0]):
            raise ValueError("%s: %dx%d is not a 2:3 sheet" % (src, im.width, im.height))
        im = im.resize(SIZE, Image.LANCZOS)
        a = im.getchannel("A").point(lambda v: 255 if v >= 128 else 0)
        im.putalpha(a)
    clear = Image.new("RGBA", im.size, (0, 0, 0, 0))
    return Image.composite(im, clear, im.getchannel("A").point(lambda v: 255 if v else 0))   # (nothing under the see-through)


def main(out_dir=None):
    out_dir = out_dir or CH
    src = _sources()
    for name, f in SHEETS.items():
        sheet(os.path.join(src, f)).save(os.path.join(out_dir, "hi_%s.png" % name))
    return list(SHEETS)


if __name__ == "__main__":
    print("wrote", main())
