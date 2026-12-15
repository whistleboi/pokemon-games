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
    # (G4 crafting, 12-14: the materials, the crafted goods new to us, the Crafting Kit)
    "APRICORN": 1613, "TUMBLESTONE": 1628, "BLACK_TUMBLESTONE": 1681, "SKY_TUMBLESTONE": 1682,
    "IRON_CHUNK": 1679, "WOOD": 1637, "CAKE_LURE_BASE": 1709, "SPRINGY_MUSHROOM": 1635,
    "DAZZLING_HONEY": 1632, "HEARTY_GRAINS": 1633, "PLUMP_BEANS": 1634, "CRUNCHY_SALT": 1636,
    "SOOTFOOT_ROOT": 1687, "POP_POD": 1686, "MEDICINAL_LEEK": 1694, "VIVICHOKE": 1695,
    "PEP_UP_PLANT": 1696, "BUGWORT": 1651, "KINGS_LEAF": 1638, "SWORDCAP": 1701,
    "IRON_BARKTONGUE": 1702, "DIRESHROOM": 1704, "DOPPEL_BONNETS": 1703, "CANDY_TRUFFLE": 1708,
    "SAND_RADISH": 1705, "HOPO_BERRY": 1754, "REMEDY": 1630, "FINE_REMEDY": 1631,
    "SUPERB_REMEDY": 1755, "JUBILIFE_MUFFIN": 1614, "AUX_POWER": 1756, "AUX_GUARD": 1757,
    "AUX_EVASION": 1758, "AUX_POWERGUARD": 1615, "SALT_CAKE": 1728, "SWAP_SNACK": 1619,
    "CHOICE_DUMPLING": 1617, "TWICE_SPICED_RADISH": 1618, "CRAFTING_KIT": 1782,
    # (crafted goods with no picture till now - the Star Piece, Old Gateau and Max Elixir too: PLA's icons for every region)
    # (G5, 12-14: the ancient balls - S11 drew them from la... icons; the game's own, under our keys)
    "FEATHER_BALL": 1713, "WING_BALL": 1746, "JET_BALL": 1747, "HISUI_HEAVY_BALL": 1748, "LEADEN_BALL": 1749,
    "GIGATON_BALL": 1750,
    "SMOKE_BOMB": 1717, "SCATTER_BANG": 1716, "STAR_PIECE": 91, "MUSHROOM_CAKE": 1727,
    "HONEY_CAKE": 1724, "GRAIN_CAKE": 1725, "BEAN_CAKE": 1726, "OLD_GATEAU": 54,
    "MAX_ELIXIR": 41, "STEALTH_SPRAY": 1693,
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
    new = [(key + ":Lost Satchel", '{"item": "LOST_SATCHEL"}') for key in hisui.SATCHEL_MAPS if key + ":Lost Satchel" not in fig]
    # (G4: the camps' crafting benches, drawn as the Crafting Kit - their 3D bench is part of the camp's scenery, not a thing
    #  we can point at; the Craftworks' is Anvin's CRAFT)
    tm = json.load(open(os.path.join(GAME, "assets", "data", "town_maps.json"), encoding="utf-8"))
    for key, m in tm.items():
        if not isinstance(m, dict) or m.get("region", "HISUI") != "HISUI":
            continue
        for k2, mm in [(key, m)]:
            for o in mm.get("people", []):
                for c in (o if isinstance(o, list) else [o]):
                    if isinstance(c, dict) and (c.get("event") or {}).get("craft") and (c.get("event") or {}).get("world") == "hisui_craft":
                        name = key + ":Crafting bench"
                        if name not in fig and name not in dict(new):
                            new.append((name, '{"item": "CRAFTING_KIT"}'))
    n = len(new)
    if n:   # (written in as lines of their own, so the rest of the shared file stays as it is)
        head = '  "figures": {' + eol
        at = raw.index(head) + len(head)
        raw = raw[:at] + "".join('    "%s": %s,%s' % (k, v, eol) for k, v in new) + raw[at:]
        json.loads(raw)
        open(p, "w", encoding="utf-8", newline="").write(raw)
    print("%d satchel / bench figures added (%d satchel maps)" % (n, len(hisui.SATCHEL_MAPS)))


if __name__ == "__main__":
    main(sys.argv[1:])
