"""Legends: Arceus's own research-task screen pieces (Hisui canon gaps G11, 12-15): textures of the game's Pokedex detail
and task pages (bin/appli/pokedex/bin/pokedex_detail_00.arc and pokedex_detail_task_00.arc, inside
bin/archive/appli/poke_dex.gfpak) copied to assets/graphics/hisui_research/ for src/world/hisui_research.py's task page.

Packed forms as dev/builders/hisui_craft_ui.py: "^q" / "^u" / "^o" full colour, "^t" grey + cover, "^s" a cover mask.

    python dev/builders/hisui_research_ui.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from hisui_craft_ui import GAME, _tools, unpack   # noqa: E402

OUT = os.path.join(GAME, "assets", "graphics", "hisui_research")
WANT = {
    "pokedex_detail_00.arc": ("detail_base_research_00^q", "detail_list_select_00^q", "detail_list_unselect_00^q",
                              "detail_list_unset_00^q", "icon_list_complete^q", "icon_list_perfect^q",
                              "detail_icon_complete^u", "pokedex_icon_imp^u", "detail_base_header_00^s",
                              "detail_list_deco_line_00^t", "pokedex_stickynotes_00^q") + tuple(
                              "num_35pt_b_%d^t" % i for i in range(10)),
    "pokedex_detail_task_00.arc": ("task_base_00^s", "task_base_deco_00^s", "task_icon_check^s", "task_icon_imp^t",
                                   "task_icon_b^t", "task_base_unknown^q", "pokedex_base_lack_of_research_01^q"),
}
GLYPHS = ("task_icon_b", "task_icon_imp")   # (the double arrow of a 20-point task; the key of a request's task)


def main():
    tools = _tools()
    sys.path.insert(0, tools)
    import bntx   # noqa: E402  (the game's texture reader)
    import gfpak   # noqa: E402  (its packs)
    one = os.path.join(tools, "cache", "one")
    pack = os.path.join(tools, "cache", "romfs", "bin", "archive", "appli", "poke_dex.gfpak")
    os.makedirs(OUT, exist_ok=True)
    n = 0
    for arc, names in WANT.items():
        path = os.path.join(one, arc)
        if not os.path.isfile(path):
            gfpak.main(["gfpak.py", pack, "bin/appli/pokedex/bin/" + arc])
        data = open(path, "rb").read()
        texs = {t["name"]: t for t in bntx.read(data[data.find(b"BNTX"):])}
        for name in names:
            img = unpack(name, texs[name]["rgba"])
            if name.split("^")[0] in GLYPHS:   # (a white mark on a dark tile: the mark alone, white - the screen tints it)
                import numpy as np
                a = np.array(img)
                a[..., 3] = (a[..., 0].astype(np.uint16) * a[..., 3] // 255).astype(np.uint8)
                a[..., :3] = 255
                from PIL import Image
                img = Image.fromarray(a, "RGBA")
            img.save(os.path.join(OUT, name.split("^")[0] + ".png"))
            n += 1
    print("%d pieces -> %s" % (n, os.path.relpath(OUT, GAME)))


if __name__ == "__main__":
    main()
