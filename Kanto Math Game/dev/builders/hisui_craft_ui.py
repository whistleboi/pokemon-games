"""Legends: Arceus's own crafting screen pieces (Hisui canon gaps G4, 12-14): the textures of the game's crafting screen
(bin/appli/making/bin/making.arc, a SARC holding one BNTX) copied from the unpacked game to assets/graphics/hisui_craft/
for src/states/systems/hisui_craft_screen.py.

The game keeps its menu textures in packed forms, marked by the name's last letter: "^q" full colour (kept as it is),
"^t" two channels (grey in red, cover in green), "^s" one channel (a cover mask, drawn white: the screen tints it).

    python dev/builders/hisui_craft_ui.py
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(GAME, "assets", "graphics", "hisui_craft")
WANT = ("inventory_base_select^t", "inventory_base_unselect^q", "inventory_base_unset^q", "making_base_material_00^t",
        "making_base_material_shortage_00^s", "inventory_base_tab_00^s", "cursor_00^t", "common_item_info_base^q",
        "making_deco_storage_00^t", "icon_check^q", "popup_base_l^t", "popup_base_r^t", "popup_base_a_l_01^t")


def _tools():
    for up in range(10):
        d = os.path.join(GAME, *([".."] * up), "kanto_handoff", "hisui_rom_tools")
        if os.path.isfile(os.path.join(d, "bntx.py")):
            return os.path.normpath(d)
    sys.exit("kanto_handoff/hisui_rom_tools not found")


def unpack(name, rgba):
    a = np.ascontiguousarray(rgba).astype(np.uint8)
    kind = name.rsplit("^", 1)[-1]
    out = np.zeros_like(a)
    if kind == "t":
        out[..., 0] = out[..., 1] = out[..., 2] = a[..., 0]
        out[..., 3] = a[..., 1]
    elif kind == "s":
        out[..., :3] = 255
        out[..., 3] = a[..., 0]
    else:
        out = a
    return Image.fromarray(out, "RGBA")


def main():
    tools = _tools()
    sys.path.insert(0, tools)
    import bntx   # noqa: E402  (the game's texture reader)
    data = open(os.path.join(tools, "cache", "romfs", "bin", "appli", "making", "bin", "making.arc"), "rb").read()
    texs = {t["name"]: t for t in bntx.read(data[data.find(b"BNTX"):])}
    os.makedirs(OUT, exist_ok=True)
    for name in WANT:
        unpack(name, texs[name]["rgba"]).save(os.path.join(OUT, name.split("^")[0] + ".png"))
    print("%d pieces -> %s" % (len(WANT), os.path.relpath(OUT, GAME)))


if __name__ == "__main__":
    main()
