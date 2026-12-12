"""The battle pictures of the 18 Megas of Legends: Z-A that had none (Jordan 12-12): front, back and both shinies; and of the
three Mega Dimension adds to older Megas, Lucario Z, Garchomp Z and Absol Z, and its Mega Heatran and Darkrai, with their stones.

From the Generation 9 Pack v3.3.8 (Jordan's download; sources/shared/gen9_pack_megas), halved to our 96 x 96.
Its shinies are the official ones but for Emboar's blue and the inside of Dragalge's wings, put right here (RECOLOUR).
Run from the game folder: python dev/builders/import_mega_battle_pictures.py [output folder]
"""
import os
import sys

from PIL import Image

PACK = "C:/Users/Dad/Games/Python Games/pokemon-games/sources/shared/gen9_pack_megas"
OUT = "assets/graphics/sprites/pokemon/mega"
MEGAS = {500: "EMBOAR_1", 530: "EXCADRILL_1", 545: "SCOLIPEDE_1", 560: "SCRAFTY_1", 604: "EELEKTROSS_1", 609: "CHANDELURE_1",
         652: "CHESNAUGHT_1", 655: "DELPHOX_1", 658: "GRENINJA_3", 668: "PYROAR_1", 670: "FLOETTE_6", 687: "MALAMAR_1",
         689: "BARBARACLE_1", 691: "DRAGALGE_1", 701: "HAWLUCHA_1", 718: "ZYGARDE_4", 780: "DRAMPA_1", 870: "FALINKS_1",
         "448_mega_z": "LUCARIO_2", "445_mega_z": "GARCHOMP_2", "359_mega_z": "ABSOL_2",
         485: "HEATRAN_1", 491: "DARKRAI_1"}
STONES = {"lucarionite_z": "LUCARIONITEZ", "garchompite_z": "GARCHOMPITEZ", "absolite_z": "ABSOLITEZ",
          "heatranite": "HEATRANITE", "darkranite": "DARKRANITE"}
ITEMS = "assets/graphics/sprites/items"
VIEWS = {"Front": "", "Back": "back", "Front shiny": "shiny", "Back shiny": "back/shiny"}
RECOLOUR = {   # (shinies only)
    500: {"839ce6": "3fa2dc", "6273bd": "2c7ab6", "394152": "1c4560", "c5eeff": "96ecf8", "83d5ff": "66d0f0", "5abdee": "4cbbe0",
          "314194": "1d5c8c"},
    691: {"765675": "5c3c9e", "ba85c0": "7e58cc", "5d3e53": "3d2a72"},
}


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def picture(name, view, table):
    im = Image.open(os.path.join(PACK, view, name + ".png")).convert("RGBA")
    if im.size != (96, 96):
        half = im.resize((96, 96), Image.NEAREST)
        assert half.resize(im.size, Image.NEAREST).tobytes() == im.tobytes(), f"{view}/{name} isn't doubled 96 x 96"
        im = half
    table = {rgb(a): rgb(b) for a, b in table.items()}
    im.putdata([table.get(p[:3], p[:3]) + (p[3],) if p[3] else (0, 0, 0, 0) for p in im.get_flattened_data()])
    return im


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else OUT
    for view, folder in VIEWS.items():
        os.makedirs(os.path.join(out, folder), exist_ok=True)
        for dex, name in MEGAS.items():
            picture(name, view, RECOLOUR.get(dex, {}) if "shiny" in view else {}).save(os.path.join(out, folder, (dex if isinstance(dex, str) else f"{dex}_mega") + ".png"))
    if out == OUT:
        for stone, name in STONES.items():
            Image.open(os.path.join(PACK, "Items", name + ".png")).convert("RGBA").save(os.path.join(ITEMS, stone + ".png"))
    print("Megas:", len(MEGAS), "x", len(VIEWS), "pictures")


if __name__ == "__main__":
    main()
