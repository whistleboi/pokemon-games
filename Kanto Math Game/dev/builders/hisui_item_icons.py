"""Legends: Arceus's own item icons for the items Hisui's canon-gap batches add (12-14; ROADMAP_HISUI "Canon gaps").

The game keeps one picture per item in bin/appli/res_item/icon_item/item_<id>.bntx (128 x 128, BC7), the id being the
item's own number (its name: message common/itemname ITEMNAME_<id>). This copies the ones listed below from the unpacked
game (kanto_handoff/hisui_rom_tools/cache/romfs) to assets/graphics/sprites/items/<key-with-hyphens>.png at 64 x 64, the
name the Bag's picture look-up wants (assets.get_item_image). Pictures already there are left alone unless named with
--force.

    python dev/builders/hisui_item_icons.py [--force]
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(GAME, "assets", "graphics", "sprites", "items")
SIZE = 64

# our item key: the game's item number
ICONS = {
    "LOST_SATCHEL": 1765,
    "GRIT_DUST": 1759, "GRIT_GRAVEL": 1760, "GRIT_PEBBLE": 1761, "GRIT_ROCK": 1762,
    "SEED_OF_MASTERY": 1621,
    "STICKY_GLOB": 1690, "SPOILED_APRICORN": 1688, "BALL_OF_MUD": 1684, "CASTER_FERN": 1620,
}


def _tools():
    for up in range(10):
        d = os.path.join(GAME, *([".."] * up), "kanto_handoff", "hisui_rom_tools")
        if os.path.isfile(os.path.join(d, "bntx.py")):
            return os.path.normpath(d)
    sys.exit("kanto_handoff/hisui_rom_tools not found")


def main(argv):
    tools = _tools()
    sys.path.insert(0, tools)
    import bntx   # noqa: E402  (the game's texture reader)
    src = os.path.join(tools, "cache", "romfs", "bin", "appli", "res_item", "icon_item")
    force = "--force" in argv
    os.makedirs(OUT, exist_ok=True)
    made = 0
    for key, num in ICONS.items():
        out = os.path.join(OUT, key.lower().replace("_", "-") + ".png")
        if os.path.exists(out) and not force:
            continue
        tex = bntx.read(open(os.path.join(src, "item_%04d.bntx" % num), "rb").read())[0]
        img = Image.fromarray(np.ascontiguousarray(tex["rgba"])).convert("RGBA")
        img.resize((SIZE, SIZE), Image.LANCZOS).save(out)
        made += 1
        print("wrote", os.path.relpath(out, GAME))
    print("%d icons written (%d listed)" % (made, len(ICONS)))
    figures()


def figures():
    """The lost satchels on the field maps drawn as the Lost Satchel icon: dungeon_sprites "AREA:Lost Satchel" entries
    for every map dev/builders/town_maps/hisui.py puts them on (SATCHEL_MAPS). Run after the map build."""
    import json
    sys.path.insert(0, os.path.join(GAME, "dev", "builders"))
    from town_maps import hisui   # noqa: E402
    p = os.path.join(GAME, "assets", "data", "dungeon_sprites.json")
    raw = open(p, encoding="utf-8", newline="").read()
    fig = json.loads(raw).get("figures", {})
    eol = "\r\n" if "\r\n" in raw else "\n"
    new = [key + ":Lost Satchel" for key in hisui.SATCHEL_MAPS if key + ":Lost Satchel" not in fig]
    n = len(new)
    if n:   # (written in as lines of their own, so the rest of the shared file stays as it is)
        head = '  "figures": {' + eol
        at = raw.index(head) + len(head)
        raw = raw[:at] + "".join('    "%s": {"item": "LOST_SATCHEL"},%s' % (k, eol) for k in new) + raw[at:]
        json.loads(raw)
        open(p, "w", encoding="utf-8", newline="").write(raw)
    print("%d satchel figures added (%d maps)" % (n, len(hisui.SATCHEL_MAPS)))


if __name__ == "__main__":
    main(sys.argv[1:])
