"""Legends: Arceus's own lock-on arrow, for the Noble dodge (Hisui canon gaps G7, 12-14): the field aiming screen's pieces
(bin/appli/pokeget/bin/pokeget_aim_00.arc) copied from the unpacked game to assets/graphics/hisui_dodge/ for
src/world/noble_dodge.py - the diamond frame, its two chevrons (turned to point the way to dodge), the closing ring
(the lock-on curve, four of them) and the red miss mark. Unpacked by the same rules as the crafting screen
(dev/builders/hisui_craft_ui.py).

    python dev/builders/hisui_dodge_ui.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hisui_craft_ui as _ui   # noqa: E402

OUT = os.path.join(_ui.GAME, "assets", "graphics", "hisui_dodge")
WANT = ("pokeget_lock_arrow_frame^t", "pokeget_lock_arrow_middle^t", "pokeget_lock_arrow_top^t", "pokeget_lock_curve^t",
        "pokeget_arrow_ng^q", "pokeget_center_battle_00^t")


def main():
    tools = _ui._tools()
    sys.path.insert(0, tools)
    import bntx   # noqa: E402
    data = open(os.path.join(tools, "cache", "romfs", "bin", "appli", "pokeget", "bin", "pokeget_aim_00.arc"), "rb").read()
    texs = {t["name"]: t for t in bntx.read(data[data.find(b"BNTX"):])}
    os.makedirs(OUT, exist_ok=True)
    for name in WANT:
        _ui.unpack(name, texs[name]["rgba"]).save(os.path.join(OUT, name.split("^")[0] + ".png"))
    print("%d pieces -> %s" % (len(WANT), os.path.relpath(OUT, _ui.GAME)))


if __name__ == "__main__":
    main()
